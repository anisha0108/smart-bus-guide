
from flask import Flask, render_template, request
import sqlite3

app = Flask(__name__)

# Connect to SQLite database
def get_db_connection():
    conn = sqlite3.connect("bus.db")
    conn.row_factory = sqlite3.Row
    return conn


# Create database and bus table
def create_database():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS buses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bus_name TEXT NOT NULL,
            source TEXT NOT NULL,
            destination TEXT NOT NULL,
            departure TEXT NOT NULL,
            arrival TEXT NOT NULL
        )
    """)

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    destination = request.args.get("destination", "").strip()

    conn = get_db_connection()

    if destination:
        buses = conn.execute(
            "SELECT * FROM buses WHERE destination LIKE ?",
            ('%' + destination + '%',)
        ).fetchall()
    else:
        buses = conn.execute(
            "SELECT * FROM buses"
        ).fetchall()

    conn.close()

    return render_template(
        "index.html",
        buses=buses,
        destination=destination
    )


if __name__ == "__main__":
    create_database()
    app.run(debug=True)
