from wallet_service import get_db
def init_watchlist_db():
    conn = get_db()
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS watchlist (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            symbol TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()

def add_to_watchlist(user_id, symbol):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "INSERT INTO watchlist (user_id, symbol) VALUES (?, ?)",
        (user_id, symbol.lower())
    )
    conn.commit()
    conn.close()


def remove_from_watchlist(user_id, symbol):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "DELETE FROM watchlist WHERE user_id = ? AND symbol = ?",
        (user_id, symbol.lower())
    )
    conn.commit()
    conn.close()


def load_watchlist(user_id):
    conn = get_db()
    c = conn.cursor()
    c.execute(
        "SELECT symbol FROM watchlist WHERE user_id = ?",
        (user_id,)
    )
    rows = c.fetchall()
    conn.close()
    return [r["symbol"] for r in rows]
