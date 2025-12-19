import sqlite3
import os
from flask import session
from data_fetch import get_prices, get_coin_data

DB_PATH = os.path.join("data", "portfolio.db")


def _get_conn():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_portfolio_db():
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            symbol TEXT NOT NULL,
            quantity REAL NOT NULL,
            avg_buy_price REAL NOT NULL
        )
    """)
    conn.commit()
    conn.close()


def load_portfolio(user_id):
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT symbol, quantity, avg_buy_price FROM portfolio WHERE user_id = ?",
        (user_id,)
    )
    rows = cur.fetchall()
    conn.close()

    portfolio = []
    for row in rows:
        portfolio.append({
            "symbol": row[0],
            "quantity": row[1],
            "avg_buy_price": row[2]
        })

    return portfolio


def save_coin_to_portfolio(user_id, symbol, quantity, avg_buy_price):
    symbol = symbol.lower().strip()
    conn = _get_conn()
    cur = conn.cursor()

    # Check if already exists
    cur.execute(
        "SELECT id FROM portfolio WHERE user_id=? AND symbol=?",
        (user_id, symbol)
    )
    row = cur.fetchone()

    if row:
        cur.execute(
            "UPDATE portfolio SET quantity=?, avg_buy_price=? WHERE id=?",
            (quantity, avg_buy_price, row[0])
        )
    else:
        cur.execute(
            "INSERT INTO portfolio (user_id, symbol, quantity, avg_buy_price) VALUES (?, ?, ?, ?)",
            (user_id, symbol, quantity, avg_buy_price)
        )

    conn.commit()
    conn.close()


def delete_coin_from_portfolio(user_id, symbol):
    symbol = symbol.lower().strip()
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        "DELETE FROM portfolio WHERE user_id=? AND symbol=?",
        (user_id, symbol)
    )
    conn.commit()
    conn.close()


def calculate_portfolio_summary(portfolio, prices):
    enhanced = []
    total_value = 0
    total_invested = 0

    for item in portfolio:
        symbol = item["symbol"]
        qty = item["quantity"]
        buy_price = item["avg_buy_price"]

        coin_info = prices.get(symbol.lower(), {})
        current_price = coin_info.get("price", 0)
        name = coin_info.get("name", symbol.upper())
        icon = coin_info.get("icon", "/static/default_icon.png")
        change_24h = coin_info.get("change_24h", 0)

        invested = qty * buy_price
        value = qty * current_price
        pl = value - invested


        total_value += value
        total_invested += invested

        # ROI (%) per coin
        if invested > 0:
            roi_percent = ((value - invested) / invested) * 100
        else:
            roi_percent = 0

        # Volatility (% based on 24h change)
        volatility = abs(change_24h)

        enhanced.append({
            "symbol": symbol.upper(),
            "name": name,
            "icon": icon,
            "quantity": qty,
            "avg_buy_price": buy_price,
            "current_price": current_price,
            "current_value": value,
            "invested_amount": invested,
            "profit_loss": pl,
            "change_24h": change_24h,
            "roi_percent": (pl / invested * 100) if invested > 0 else 0,
            "volatility": volatility
        })


    # Allocation %
    for coin in enhanced:
        coin["allocation_percent"] = (coin["current_value"] / total_value * 100) if total_value else 0

    summary = {
        "total_value": total_value,
        "total_invested": total_invested,
        "total_profit_loss": total_value - total_invested,
        "total_profit_loss_percent":
            ((total_value - total_invested) / total_invested * 100) if total_invested else 0
    }
    # Portfolio ROI
    if total_invested > 0:
        summary["roi_percent"] = ((total_value - total_invested) / total_invested) * 100
    else:
        summary["roi_percent"] = 0

    # Diversification Score
    alloc_squares = [(coin["allocation_percent"] / 100) ** 2 for coin in enhanced]
    summary["diversification_score"] = round(1 - sum(alloc_squares), 4)

    enhanced.sort(key=lambda x: x["allocation_percent"], reverse=True)
    return enhanced, summary
