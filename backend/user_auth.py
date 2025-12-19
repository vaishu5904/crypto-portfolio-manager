import sqlite3
import os
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

DB_PATH = os.path.join("data", "users.db")


def _get_conn():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    """Create users table if it doesn't exist."""
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            created_at TEXT NOT NULL,
            last_login TEXT
        )
        """
    )

    # Price alerts per user
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            coin_symbol TEXT NOT NULL,
            target_price REAL NOT NULL,
            direction TEXT NOT NULL,     -- 'above' or 'below'
            created_at TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
        """
    )

        # Track failed login attempts
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS login_attempts (
            email TEXT PRIMARY KEY,
            attempts INTEGER NOT NULL DEFAULT 0,
            last_attempt TEXT
        )
        """
    )

        # Login logs (IP tracking)
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS login_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT,
            ip TEXT,
            status TEXT,
            timestamp TEXT
        )
        """
    )



    conn.commit()
    conn.close()



def create_user(name: str, email: str, password: str):
    """Register a new user. Returns (ok, error_message_or_None)."""
    conn = _get_conn()
    cur = conn.cursor()
    try:
        cur.execute(
            """
            INSERT INTO users (name, email, password_hash, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (
                name.strip(),
                email.strip().lower(),
                generate_password_hash(password),
                datetime.utcnow().isoformat(),
            ),
        )
        conn.commit()
        return True, None
    except sqlite3.IntegrityError:
        return False, "Email already registered."
    finally:
        conn.close()


def verify_user(email: str, password: str):
    """
    Check email + password.
    Returns dict {id, name, email, last_login} or None if invalid.
    """
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        "SELECT id, name, email, password_hash, last_login FROM users WHERE email = ?",
        (email.strip().lower(),),
    )
    row = cur.fetchone()
    conn.close()

    if not row:
        return None

    user_id, name, email_db, pw_hash, last_login = row
    if not check_password_hash(pw_hash, password):
        return None

    return {
        "id": user_id,
        "name": name,
        "email": email_db,
        "last_login": last_login,
    }


def update_last_login(user_id: int):
    """Update last_login timestamp for a user."""
    conn = _get_conn()
    cur = conn.cursor()
    cur.execute(
        "UPDATE users SET last_login = ? WHERE id = ?",
        (datetime.utcnow().isoformat(), user_id),
    )
    conn.commit()
    conn.close()
