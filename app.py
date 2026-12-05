
from flask import Flask, render_template, request, redirect, url_for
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

    # Insert sample buses only if the database is empty
    count = conn.execute(
        "SELECT COUNT(*) FROM buses"
    ).fetchone()[0]

    if count == 0:
        sample_buses = [
            ("MSRTC Bus 101", "Baramati", "Pune", "06:00 AM", "09:00 AM"),
            ("MSRTC Bus 102", "Baramati", "Pune", "08:00 AM", "11:00 AM"),
            ("MSRTC Bus 103", "Baramati", "Indapur", "07:30 AM", "08:30 AM"),
            ("MSRTC Bus 104", "Baramati", "Daund", "09:00 AM", "10:00 AM"),
            ("MSRTC Bus 105", "Baramati", "Phaltan", "10:00 AM", "11:30 AM"),
            ("MSRTC Bus 106", "Baramati", "Pune", "02:00 PM", "05:00 PM")
        ]

        conn.executemany("""
            INSERT INTO buses
            (bus_name, source, destination, departure, arrival)
            VALUES (?, ?, ?, ?, ?)
        """, sample_buses)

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

# Admin Dashboard
@app.route("/admin")
def admin():
    conn = get_db_connection()

    buses = conn.execute(
        "SELECT * FROM buses ORDER BY id DESC"
    ).fetchall()

    conn.close()

    return render_template("admin.html", buses=buses)


# Add new bus
@app.route("/add_bus", methods=["POST"])
def add_bus():

    bus_name = request.form["bus_name"]
    source = request.form["source"]
    destination = request.form["destination"]
    departure = request.form["departure"]
    arrival = request.form["arrival"]

    conn = get_db_connection()

    conn.execute("""
        INSERT INTO buses
        (bus_name, source, destination, departure, arrival)
        VALUES (?, ?, ?, ?, ?)
    """, (bus_name, source, destination, departure, arrival))

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))
# Delete bus
@app.route("/delete_bus/<int:bus_id>", methods=["POST"])
def delete_bus(bus_id):

    conn = get_db_connection()

    conn.execute(
        "DELETE FROM buses WHERE id = ?",
        (bus_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("admin"))

if __name__ == "__main__":
    create_database()
    app.run(debug=True)
