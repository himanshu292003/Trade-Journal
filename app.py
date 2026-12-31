import os
import time

from flask import Flask, redirect, render_template, request, url_for
from flask_mysqldb import MySQL

app = Flask(__name__)
app.config.update(
    MYSQL_HOST=os.environ.get("MYSQL_HOST", "localhost"),
    MYSQL_USER=os.environ.get("MYSQL_USER", "journal"),
    MYSQL_PASSWORD=os.environ.get("MYSQL_PASSWORD", "journal"),
    MYSQL_DB=os.environ.get("MYSQL_DB", "journal"),
)
mysql = MySQL(app)

# Dollars per 1 point of price movement, per contract
POINT_VALUE = {"NQ": 20, "MNQ": 2, "ES": 50, "MES": 5, "BTC": 1}


def calc_pnl(symbol, side, qty, entry, exit_price):
    move = exit_price - entry if side == "long" else entry - exit_price
    return round(move * qty * POINT_VALUE[symbol], 2)


def init_db(retries=30):
    for attempt in range(retries):
        try:
            with app.app_context():
                cur = mysql.connection.cursor()
                cur.execute("""
                    CREATE TABLE IF NOT EXISTS trades (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        symbol VARCHAR(8) NOT NULL,
                        side VARCHAR(5) NOT NULL,
                        qty DECIMAL(10,4) NOT NULL,
                        entry DECIMAL(12,2) NOT NULL,
                        exit_price DECIMAL(12,2) NOT NULL,
                        pnl DECIMAL(14,2) NOT NULL,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                mysql.connection.commit()
                cur.close()
            return
        except Exception as error:
            print(f"Waiting for MySQL ({attempt + 1}/{retries}): {error}", flush=True)
            time.sleep(2)
    raise RuntimeError("Could not connect to MySQL")


@app.route("/")
def index():
    cur = mysql.connection.cursor()
    cur.execute("SELECT id, symbol, side, qty, entry, exit_price, pnl FROM trades ORDER BY id DESC")
    trades = cur.fetchall()
    cur.close()
    total = sum(t[6] for t in trades)
    wins = sum(1 for t in trades if t[6] > 0)
    win_rate = round(100 * wins / len(trades)) if trades else 0
    return render_template("index.html", trades=trades, total=total,
                           win_rate=win_rate, symbols=POINT_VALUE)


@app.route("/add", methods=["POST"])
def add():
    try:
        symbol = request.form["symbol"]
        side = request.form["side"]
        qty, entry, exit_price = (float(request.form[k]) for k in ("qty", "entry", "exit"))
        if side not in ("long", "short") or qty <= 0:
            raise ValueError
        pnl = calc_pnl(symbol, side, qty, entry, exit_price)
    except (KeyError, ValueError):
        return "Invalid trade: check symbol, side and numbers.", 400
    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO trades (symbol, side, qty, entry, exit_price, pnl) VALUES (%s,%s,%s,%s,%s,%s)",
        (symbol, side, qty, entry, exit_price, pnl),
    )
    mysql.connection.commit()
    cur.close()
    return redirect(url_for("index"))


@app.route("/delete/<int:trade_id>", methods=["POST"])
def delete(trade_id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM trades WHERE id = %s", (trade_id,))
    mysql.connection.commit()
    cur.close()
    return redirect(url_for("index"))


@app.route("/health")
def health():
    try:
        cur = mysql.connection.cursor()
        cur.execute("SELECT 1")
        cur.close()
        return {"status": "ok"}
    except Exception:
        return {"status": "database unreachable"}, 503


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)
