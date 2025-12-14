# alerts_service.py
import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join("data", "alerts.db")

def _get_conn():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)

def init_alerts_db():
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            symbol TEXT NOT NULL,
            target_price REAL NOT NULL,
            direction TEXT NOT NULL, -- "above" or "below"
            created_at TEXT NOT NULL
        );
        """
    )
    conn.commit()
    conn.close()

def add_alert(user_id: int, symbol: str, target_price: float, direction: str):
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO alerts (user_id, symbol, target_price, direction, created_at) VALUES (?, ?, ?, ?, ?)",
        (user_id, symbol.lower().strip(), float(target_price), direction, datetime.utcnow().isoformat())
    )
    conn.commit()
    conn.close()
    return True

def remove_alert(alert_id: int, user_id: int):
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM alerts WHERE id = ? AND user_id = ?", (alert_id, user_id))
    conn.commit()
    conn.close()

def list_alerts(user_id: int):
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute("SELECT id, symbol, target_price, direction, created_at FROM alerts WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
    rows = cur.fetchall()
    conn.close()
    alerts = []
    for r in rows:
        alerts.append({
            "id": r[0],
            "symbol": r[1],
            "target_price": r[2],
            "direction": r[3],
            "created_at": r[4]
        })
    return alerts
