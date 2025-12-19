import sys
import os

sys.path.append(os.path.dirname(__file__))

from flask import Response
from flask import session
from portfolio_service import init_portfolio_db
from wallet_service import init_wallet_db, get_db, load_wallet_portfolio, add_or_update_coin, remove_coin_from_wallet
from watchlist_service import init_watchlist_db



init_portfolio_db()
init_wallet_db()
init_watchlist_db()

from flask import (
    Flask, render_template, request, redirect,
    url_for, send_file, flash, session
)
from functools import wraps

from data_fetch import get_prices, normalize_coin_id, get_top_50_coins, get_market_pulse

from portfolio_service import (
    load_portfolio,
    save_coin_to_portfolio,
    delete_coin_from_portfolio,
    calculate_portfolio_summary
)

from visualization import create_portfolio_pie_chart, create_value_line_chart, save_portfolio_history, create_roi_chart, create_daily_pl_chart
from user_auth import init_db, create_user, verify_user, update_last_login, _get_conn
from alerts_service import init_alerts_db, add_alert, remove_alert, list_alerts
from watchlist_service import add_to_watchlist, remove_from_watchlist, load_watchlist


BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

app = Flask(__name__,template_folder=os.path.join(BASE_DIR, "frontend", "templates"),
    static_folder=os.path.join(BASE_DIR, "frontend", "static"))
from flask_mail import Mail, Message

app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True

# Use your Gmail App Password (Not your normal password)
app.config['MAIL_USERNAME'] = "your-email@gmail.com"
app.config['MAIL_PASSWORD'] = "your-app-password"

mail = Mail(app)

app.secret_key = "you-can-change-this-key-later"

init_db()
init_alerts_db()

def login_required(view_func):
    @wraps(view_func)
    def wrapped(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login to access this page.", "warning")
            return redirect(url_for("login"))
        return view_func(*args, **kwargs)
    return wrapped



@app.route("/")
def home():
    curr = session.get("currency", "inr")
    market_pulse = get_market_pulse(curr)
    return render_template("home.html", market_pulse=market_pulse)


@app.route("/wallet/create", methods=["POST"])
@login_required
def create_wallet():
    name = request.form.get("name")
    wtype = request.form.get("type", "general")
    user_id = session["user_id"]

    conn = get_db()
    c = conn.cursor()

    c.execute(
        "INSERT INTO wallets (user_id, name, type) VALUES (?, ?, ?)",
        (user_id, name, wtype)
    )
    conn.commit()

    wallet_id = c.lastrowid
    session["wallet_id"] = wallet_id

    conn.close()

    flash("New wallet created!", "success")
    return redirect("/dashboard")


   


@app.route("/dashboard")
@login_required
def dashboard():

    user_id = session["user_id"]

    # Load all wallets for this user
    conn = get_db()
    c = conn.cursor()
    c.execute("SELECT id, name FROM wallets WHERE user_id = ?", (user_id,))
    wallets = c.fetchall()

    # If no wallet exists yet → create default wallet
    if not wallets:
        c.execute("INSERT INTO wallets (user_id, name) VALUES (?, ?)", (user_id, "Main Wallet") )
        conn.commit()
        wallet_id = c.lastrowid
        session["wallet_id"] = wallet_id

        # Reload wallets
        c.execute("SELECT id, name FROM wallets WHERE user_id = ?", (user_id,))
        wallets = c.fetchall()

    top_coins = get_top_50_coins(session.get("currency", "inr"))

    # Get active wallet
    wallet_id = session.get("wallet_id", wallets[0]["id"])

    # Load coins for active wallet
    portfolio = load_wallet_portfolio(wallet_id)


    # Load watchlist
    watchlist = load_watchlist(session["user_id"])
    watchlist_prices = get_prices(watchlist, currency=session.get("currency", "inr"))



    # Fetch live prices
    coin_ids = [item["symbol"] for item in portfolio]
    currency = session.get("currency", "inr")
    prices = get_prices(coin_ids, currency)
    


    # Summary + charts
    portfolio_with_values, summary = calculate_portfolio_summary(portfolio, prices)
    save_portfolio_history(summary["total_value"])
    trend_chart = create_value_line_chart()
    create_portfolio_pie_chart(portfolio_with_values)
    roi_chart = create_roi_chart(portfolio_with_values)
    daily_pl_chart = create_daily_pl_chart()



    # Return page
    return render_template(
        "dashboard.html",
        title="Dashboard",
        wallets=wallets,    
        portfolio=portfolio_with_values,
        watchlist=watchlist,
        watchlist_prices=watchlist_prices,
        summary=summary,
        trend_chart=trend_chart,
        roi_chart=roi_chart,
        daily_pl_chart=daily_pl_chart,
        top_coins=top_coins
    )


@app.route("/watchlist/add", methods=["POST"])
@login_required
def add_watchlist():
    symbol = request.form.get("symbol")
    user_id = session["user_id"]

    if not symbol:
        return redirect(url_for("dashboard"))

    conn = get_db()
    c = conn.cursor()   

    # prevent duplicates
    c.execute(
        "SELECT id FROM watchlist WHERE user_id = ? AND symbol = ?",
        (user_id, symbol.lower())
    )
    exists = c.fetchone()

    if not exists:
        c.execute(
            "INSERT INTO watchlist (user_id, symbol) VALUES (?, ?)",
            (user_id, symbol.lower())
        )

    conn.commit()
    conn.close()

    flash(f"{symbol.upper()} added to watchlist ⭐", "success")
    return redirect(url_for("dashboard"))


@app.route("/watchlist/remove", methods=["POST"])
@login_required
def remove_from_watchlist():
    symbol = request.form.get("symbol")
    user_id = session["user_id"]

    conn = get_db()
    c = conn.cursor()
    c.execute(
        "DELETE FROM watchlist WHERE user_id = ? AND symbol = ?",
        (user_id, symbol.lower())
    )
    conn.commit()
    conn.close()

    flash(f"{symbol.upper()} removed from watchlist", "info")
    return redirect(url_for("dashboard"))





@app.route("/add", methods=["POST"])
@login_required
def add_coin():
    raw_symbol = request.form.get("symbol")
    symbol = normalize_coin_id(raw_symbol)   # ✅ FIX 3

    quantity = request.form.get("quantity")
    avg_buy_price = request.form.get("avg_buy_price")

    if symbol and quantity and avg_buy_price:
        try:
            wallet_id = session.get("wallet_id")

            if not wallet_id:
                flash("Please select or create a wallet first", "danger")
                return redirect(url_for("dashboard"))

            from wallet_service import add_or_update_coin
            add_or_update_coin(
                wallet_id,
                symbol,
                float(quantity),
                float(avg_buy_price)
            )

            flash(f"{symbol.upper()} saved successfully!", "success")

        except ValueError:
            flash("Invalid input values!", "danger")
        except Exception as e:
            flash(f"Error: {str(e)}", "danger")

    return redirect(url_for("dashboard"))

@app.route("/api/top-coins")
@login_required
def api_top_coins():
    from data_fetch import get_top_50_coins
    currency = session.get("currency", "inr")
    coins = get_top_50_coins(currency)
    return {"coins": coins}


@app.route("/remove", methods=["POST"])
@login_required
def remove():
    symbol = request.form.get("symbol")
    wallet_id = session.get("wallet_id")

    remove_coin_from_wallet(wallet_id, symbol)
    flash(f"{symbol.upper()} removed successfully!", "warning")

    return redirect(url_for("dashboard"))




# List page
@app.route("/alerts")
@login_required
def alerts_page():
    user_id = session["user_id"]
    alerts = list_alerts(user_id)
    return render_template("alerts.html", alerts=alerts)

# Create alert (POST from form)
@app.route("/alerts/create", methods=["POST"])
@login_required
def alerts_create():
    user_id = session["user_id"]
    symbol = request.form.get("symbol", "").strip().lower()
    target = request.form.get("target_price")
    direction = request.form.get("direction")  # expected "above" or "below"
    try:
        target_f = float(target)
        if direction not in ("above", "below"):
            raise ValueError("direction")
        add_alert(user_id, symbol, target_f, direction)
        flash(f"Alert saved for {symbol.upper()} {direction} {target_f}", "success")
    except Exception as e:
        flash("Invalid alert parameters.", "danger")
    return redirect(url_for("alerts_page"))

# Delete alert
@app.route("/alerts/delete", methods=["POST"])
@login_required
def alerts_delete():
    user_id = session["user_id"]
    alert_id = request.form.get("alert_id")
    try:
        remove_alert(int(alert_id), user_id)
        flash("Alert deleted.", "info")
    except:
        flash("Could not delete alert.", "danger")
    return redirect(url_for("alerts_page"))

# API: return user's alerts as JSON (used by client-side checker)
@app.route("/api/alerts")
@login_required
def api_alerts():
    user_id = session["user_id"]
    alerts = list_alerts(user_id)
    return {"alerts": alerts}

@app.route("/set_alert", methods=["POST"])
@login_required
def set_alert():
    user_id = session["user_id"]
    symbol = request.form.get("symbol", "").strip().lower()
    price = request.form.get("price")
    direction = request.form.get("direction")

    try:
        price_f = float(price)
        add_alert(user_id, symbol, price_f, direction)
        flash(f"Alert created for {symbol.upper()} when price is {direction} {price_f}", "success")
    except Exception as e:
        flash("Invalid alert input!", "danger")

    return redirect("/dashboard")
   



@app.route("/export")
@login_required
def export_csv():
    import csv
    from io import StringIO

    portfolio = load_portfolio(session["user_id"])

    # Convert DB records into CSV
    output = StringIO()
    writer = csv.writer(output)
    writer.writerow(["symbol", "quantity", "avg_buy_price"])  # header

    for item in portfolio:
        writer.writerow([item["symbol"], item["quantity"], item["avg_buy_price"]])

    output.seek(0)

    return Response(
        output.getvalue(),
        mimetype="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=portfolio_{session.get('currency', 'inr')}.csv"
        }
    )




@app.route("/import", methods=["POST"])
@login_required
def import_csv():
    file = request.files.get("file")
    if not file:
        flash("No file selected", "danger")
        return redirect(url_for("dashboard"))

    import csv
    import io

    stream = io.StringIO(file.stream.read().decode("UTF8"), newline=None)
    reader = csv.DictReader(stream)

    wallet_id = session.get("wallet_id")

    for row in reader:
        symbol = row["symbol"]
        quantity = float(row["quantity"])
        avg_price = float(row["avg_buy_price"])
        add_or_update_coin(wallet_id, symbol, quantity, avg_price)

    flash("CSV imported successfully", "success")
    return redirect(url_for("dashboard"))



@app.route("/share", methods=["POST"])
@login_required
def share_portfolio():
    email = request.form.get("email")

    # Simulated Email Sending (NO SMTP, NO ERRORS)
    flash(f"Portfolio summary sent successfully to {email} ✔ (Mock Email Sent)", "success")

    return redirect("/dashboard")
   

@app.route("/api/prices")
@login_required
def api_prices():
    currency = request.args.get("currency", session.get("currency", "inr"))

    portfolio = load_portfolio(session["user_id"])  # FIXED
    prices = get_prices([coin["symbol"] for coin in portfolio], currency)

    return prices


@app.route("/api/coin/<symbol>")
@login_required
def coin_details(symbol):
    portfolio = load_portfolio(session["user_id"])  # FIXED
    prices = get_prices([symbol], session.get("currency", "inr"))
    enhanced, _ = calculate_portfolio_values(portfolio, prices)
    
    for coin in enhanced:
        if coin["symbol"].lower() == symbol.lower():
            return coin

    return {"error": "not found"}, 404




@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name")
        email = request.form.get("email")
        password = request.form.get("password")

        if not name or not email or not password:
            flash("All fields are required!", "danger")
            return redirect(url_for("register"))

        ok, error = create_user(name, email, password)
        if ok:
            flash("🎉 Account created successfully! Please log in.", "success")
            return redirect(url_for("login"))
        else:
            flash(error, "danger")

    return render_template("register.html", title="Register")




@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        ip = request.remote_addr
        email = request.form.get("email").strip().lower()
        password = request.form.get("password")

        from datetime import datetime, timedelta
        conn = _get_conn()
        cur = conn.cursor()

        # 1️⃣ Check login attempts
        cur.execute("SELECT attempts, last_attempt FROM login_attempts WHERE email = ?", (email,))
        row = cur.fetchone()

        if row:
            attempts, last_time = row
            last_dt = datetime.fromisoformat(last_time)

            # If 5+ attempts AND within 5 minutes → block
            if attempts >= 5 and datetime.utcnow() - last_dt < timedelta(minutes=5):
                conn.close()
                flash("❌ Too many failed attempts. Try again in 5 minutes.", "danger")
                return redirect(url_for("login"))

        # 2️⃣ Validate user credentials
        user = verify_user(email, password)

        if user:
            # 3️⃣ Successful login → reset attempts
            cur.execute("DELETE FROM login_attempts WHERE email = ?", (email,))
            conn.commit()
            conn.close()

            update_last_login(user["id"])
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]

            flash(f"Welcome back, {user['name']} 👋", "success")
            # Log successful login
            conn2 = _get_conn()
            c2 = conn2.cursor()
            c2.execute("""
                INSERT INTO login_logs (email, ip, status, timestamp)
                VALUES (?, ?, 'success', ?)
            """, (email, ip, datetime.utcnow().isoformat()))
            conn2.commit()
            conn2.close()
            return redirect(url_for("dashboard"))

        else:
            # 4️⃣ Login failed → increase attempts
            cur.execute("""
                INSERT INTO login_attempts (email, attempts, last_attempt)
                VALUES (?, 1, ?)
                ON CONFLICT(email) DO UPDATE SET
                    attempts = attempts + 1,
                    last_attempt = excluded.last_attempt
            """, (email, datetime.utcnow().isoformat()))
            conn.commit()
            # Log failed attempt
            cur.execute("""
            INSERT INTO login_logs (email, ip, status, timestamp)
            VALUES (?, ?, 'failed', ?)
            """, (email, ip, datetime.utcnow().isoformat()))

            conn.close()

            flash("❌ Invalid email or password!", "danger")
            return redirect(url_for("login"))

    return render_template("login.html", title="Login")



@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for("login"))


@app.route("/set_currency", methods=["POST"])
def set_currency():
    currency = request.form.get("currency", "inr")
    session["currency"] = currency
    flash(f"Currency updated to {currency.upper()} 🌍", "info")
    return redirect(request.referrer or url_for("dashboard"))

@app.route("/wallet/select", methods=["POST"])
@login_required
def select_wallet():
    wallet_id = request.form.get("wallet_id")

    if not wallet_id:     # prevents TypeError
        return redirect("/dashboard")

    session["wallet_id"] = int(wallet_id)
    return redirect("/dashboard")

@app.route("/wallet/rename", methods=["POST"])
@login_required
def rename_wallet():
    new_name = request.form.get("new_name")
    wallet_id = session.get("wallet_id")

    conn = get_db()
    c = conn.cursor()
    c.execute("UPDATE wallets SET name = ? WHERE id = ?", (new_name, wallet_id))
    conn.commit()
    conn.close()

    flash("Wallet renamed successfully!", "success")
    return redirect("/dashboard")

@app.route("/wallet/delete", methods=["POST"])
@login_required
def delete_wallet():
    wallet_id = session.get("wallet_id")

    conn = get_db()
    c = conn.cursor()

    # delete coins inside wallet
    c.execute("DELETE FROM wallet_portfolio WHERE wallet_id = ?", (wallet_id,))

    # delete wallet
    c.execute("DELETE FROM wallets WHERE id = ?", (wallet_id,))

    conn.commit()
    conn.close()

    session.pop("wallet_id", None)

    flash("Wallet deleted successfully!", "danger")
    return redirect("/dashboard")

@app.route("/api/summary")
@login_required
def api_summary():
    wallet_id = session.get("wallet_id")
    portfolio = load_wallet_portfolio(wallet_id)

    prices = get_prices([c["symbol"] for c in portfolio], session.get("currency", "inr"))
    _, summary = calculate_portfolio_summary(portfolio, prices)

    return {
        "total_value": summary["total_value"]
    }



if __name__ == "__main__":
    app.run(debug=True)
