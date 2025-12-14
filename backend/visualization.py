import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import os
from datetime import datetime, timedelta

CHARTS_DIR = os.path.join("static", "charts")
PIE_CHART_PATH = os.path.join(CHARTS_DIR, "portfolio_pie.png")



def create_portfolio_pie_chart(portfolio_with_values):
    os.makedirs(CHARTS_DIR, exist_ok=True)

    labels = []
    sizes = []

    # group less than 2% → Others
    total_value = sum(item["current_value"] for item in portfolio_with_values)
    other_value = 0
    for item in portfolio_with_values:
        percent = (item["current_value"] / total_value) * 100 if total_value > 0 else 0
        if percent < 2:
            other_value += item["current_value"]
        else:
            labels.append(item["symbol"].upper())
            sizes.append(item["current_value"])

    if other_value > 0:
        labels.append("OTHERS")
        sizes.append(other_value)

    if not sizes:
        return PIE_CHART_PATH

    pastel_colors = [
        "#82AAE3", "#91D8E4", "#EAFDFC",
        "#FFE7CC", "#FFCCCB", "#B9F8D3", "#D0B8A8"
    ]

    plt.figure(figsize=(6, 5))
    wedges, texts, autotexts = plt.pie(
        sizes, labels=labels, autopct="%1.1f%%",
        colors=pastel_colors[:len(sizes)],
        startangle=140, pctdistance=0.8
    )

    # Make donut hole
    centre = plt.Circle((0, 0), 0.55, fc='white')
    plt.gca().add_artist(centre)

    # Title & layout
    plt.title("Portfolio Value Trend")
    plt.subplots_adjust(left=0.1, right=0.9)

    plt.savefig(PIE_CHART_PATH, bbox_inches="tight")
    plt.close()
    return PIE_CHART_PATH

# ROI Chart 📊
def create_roi_chart(portfolio):
    import matplotlib.pyplot as plt

    symbols = [coin["symbol"].upper() for coin in portfolio]
    roi_values = [coin["roi_percent"] for coin in portfolio]

    plt.figure(figsize=(8, 4))
    plt.bar(symbols, roi_values)
    plt.title("ROI (%) by Coin")
    plt.ylabel("ROI %")
    plt.tight_layout()

    path = "static/charts/roi_chart.png"
    plt.savefig(path)
    plt.close()
    return path


# Fake History generation 📈
def generate_fake_history(current_value):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)

    if os.path.exists(HISTORY_FILE):
        return

    date_today = datetime.now().date()
    fake_values = []

    for i in range(7, -1, -1):  # 8 days including today
        day = date_today - timedelta(days=i)
        variation = (1 + ((i - 4) * 0.015))  # ±1.5% movement
        fake_values.append([day.strftime("%Y-%m-%d"), round(current_value * variation, 2)])

    with open(HISTORY_FILE, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerows(fake_values)


def save_portfolio_history(total_value):
    import sqlite3
    from datetime import datetime
    import os

    os.makedirs("data", exist_ok=True)
    conn = sqlite3.connect("data/history.db")
    c = conn.cursor()

    # ✅ CREATE TABLE IF NOT EXISTS (THIS FIXES YOUR ERROR)
    c.execute("""
        CREATE TABLE IF NOT EXISTS portfolio_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            value REAL
        )
    """)

    today = datetime.utcnow().strftime("%Y-%m-%d")

    # insert daily snapshot
    c.execute(
        "INSERT INTO portfolio_history (date, value) VALUES (?, ?)",
        (today, total_value)
    )

    conn.commit()
    conn.close()



def create_value_line_chart():
    import sqlite3
    import matplotlib.pyplot as plt
    import os

    conn = sqlite3.connect("data/history.db")
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    c.execute("SELECT date, value FROM portfolio_history ORDER BY date")
    rows = c.fetchall()
    conn.close()

    if not rows or len(rows) < 2:
        return None

    dates = [r["date"] for r in rows]
    values = [r["value"] for r in rows]

    path = "static/charts/value_trend.png"
    os.makedirs(os.path.dirname(path), exist_ok=True)

    plt.figure(figsize=(8, 4))
    plt.plot(dates, values, marker="o", linewidth=2)
    plt.title("Portfolio Value Trend")
    plt.xlabel("Date")
    plt.ylabel("Value")
    plt.xticks(rotation=45)
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.savefig(path)
    plt.close()

    return path


# Daily P/L Chart 📉
def create_daily_pl_chart():
    import matplotlib.pyplot as plt
    import sqlite3

    conn = sqlite3.connect("data/history.db")
    conn.row_factory = sqlite3.Row
    c = conn.cursor()

    # Load historical values in date order
    c.execute("SELECT date, value FROM portfolio_history ORDER BY date")
    rows = c.fetchall()
    conn.close()

    if not rows or len(rows) < 2:
        return None  # Not enough data

    # Extract values
    dates = [r["date"] for r in rows]
    values = [r["value"] for r in rows]

    # Calculate daily P/L
    daily_pl = [0]  # first day is zero
    for i in range(1, len(values)):
        diff = values[i] - values[i - 1]
        daily_pl.append(diff)

    # Plot chart
    plt.figure(figsize=(9, 4))
    plt.plot(dates, daily_pl, marker="o")
    plt.axhline(0, color="gray", linewidth=1)
    plt.title("Daily Profit / Loss Trend")
    plt.xlabel("Date")
    plt.ylabel("P/L Value")
    plt.xticks(rotation=45)
    plt.tight_layout()

    path = "static/charts/daily_pl_chart.png"
    plt.savefig(path)
    plt.close()
    return path


