import sqlite3

def get_db():
    conn = sqlite3.connect("data/app.db")
    conn.row_factory = sqlite3.Row
    return conn


# ---------------------------------------
# INIT WALLET DATABASE
# ---------------------------------------
def init_wallet_db():
    conn = get_db()
    c = conn.cursor()

    # Wallet table
    c.execute("""
        CREATE TABLE IF NOT EXISTS wallets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            name TEXT NOT NULL
        )
    """)

    # Add TYPE column (safe)
    try:
        c.execute("ALTER TABLE wallets ADD COLUMN type TEXT DEFAULT 'general'")
    except:
        pass  # already exists

    # Wallet portfolio table
    c.execute("""
        CREATE TABLE IF NOT EXISTS wallet_portfolio (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            wallet_id INTEGER NOT NULL,
            symbol TEXT,
            quantity REAL,
            avg_buy_price REAL
        )
    """)

    conn.commit()
    conn.close()


# ---------------------------------------
# LOAD WALLET PORTFOLIO
# ---------------------------------------
def load_wallet_portfolio(wallet_id):
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        SELECT symbol, quantity, avg_buy_price
        FROM wallet_portfolio
        WHERE wallet_id = ?
    """, (wallet_id,))

    rows = c.fetchall()
    conn.close()

    portfolio = []
    for r in rows:
        portfolio.append({
            "symbol": r["symbol"],
            "quantity": r["quantity"],
            "avg_buy_price": r["avg_buy_price"]
        })

    return portfolio


# ---------------------------------------
# ADD OR UPDATE COIN IN WALLET
# ---------------------------------------
def add_or_update_coin(wallet_id, symbol, quantity, avg_buy_price):
    conn = get_db()
    c = conn.cursor()

    symbol = symbol.lower()

    # Check if exists
    c.execute("""
        SELECT id FROM wallet_portfolio
        WHERE wallet_id = ? AND symbol = ?
    """, (wallet_id, symbol))

    row = c.fetchone()

    if row:
        # Update
        c.execute("""
            UPDATE wallet_portfolio
            SET quantity = ?, avg_buy_price = ?
            WHERE id = ?
        """, (quantity, avg_buy_price, row["id"]))
    else:
        # Insert
        c.execute("""
            INSERT INTO wallet_portfolio (wallet_id, symbol, quantity, avg_buy_price)
            VALUES (?, ?, ?, ?)
        """, (wallet_id, symbol, quantity, avg_buy_price))

    conn.commit()
    conn.close()


# ---------------------------------------
# REMOVE COIN
# ---------------------------------------
def remove_coin_from_wallet(wallet_id, symbol):
    conn = get_db()
    c = conn.cursor()

    c.execute("""
        DELETE FROM wallet_portfolio
        WHERE wallet_id = ? AND symbol = ?
    """, (wallet_id, symbol.lower()))

    conn.commit()
    conn.close()
