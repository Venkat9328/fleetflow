import sqlite3
import os

# Store the DB file in the project root
DB_PATH = os.path.join(os.path.dirname(__file__), "..", "fleetflow.db")


def get_connection():
    """Open a connection to the SQLite database."""
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row  # lets us access columns by name like a dict
    conn.execute("PRAGMA foreign_keys = ON")  # enforce FK constraints
    return conn


def init_db():
    """Create all tables if they don't already exist."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
        CREATE TABLE IF NOT EXISTS vehicles (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            make_model  TEXT    NOT NULL,
            plate_number TEXT   NOT NULL UNIQUE,
            capacity_kg REAL    NOT NULL,
            status      TEXT    NOT NULL DEFAULT 'Available'
                         CHECK(status IN ('Available', 'InService'))
        );

        CREATE TABLE IF NOT EXISTS drivers (
            id              INTEGER PRIMARY KEY AUTOINCREMENT,
            name            TEXT    NOT NULL,
            license_number  TEXT    NOT NULL UNIQUE,
            status          TEXT    NOT NULL DEFAULT 'Active'
                             CHECK(status IN ('Active', 'Inactive')),
            vehicle_id      INTEGER REFERENCES vehicles(id) ON DELETE SET NULL
        );

        CREATE TABLE IF NOT EXISTS customers (
            id               INTEGER PRIMARY KEY AUTOINCREMENT,
            name             TEXT    NOT NULL,
            email            TEXT    NOT NULL UNIQUE,
            delivery_address TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS deliveries (
            id                INTEGER PRIMARY KEY AUTOINCREMENT,
            driver_id         INTEGER NOT NULL REFERENCES drivers(id),
            customer_id       INTEGER NOT NULL REFERENCES customers(id),
            package_weight_kg REAL    NOT NULL,
            status            TEXT    NOT NULL DEFAULT 'Pending'
                               CHECK(status IN ('Pending', 'InTransit', 'Delivered')),
            delivery_date     TEXT    NOT NULL
        );

        CREATE TABLE IF NOT EXISTS notifications (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            delivery_id INTEGER NOT NULL REFERENCES deliveries(id),
            message     TEXT    NOT NULL,
            type        TEXT    NOT NULL DEFAULT 'Email'
                         CHECK(type IN ('Email', 'SMS')),
            sent_status TEXT    NOT NULL DEFAULT 'Pending'
                         CHECK(sent_status IN ('Pending', 'Sent'))
        );
    """)

    conn.commit()
    conn.close()


def reset_db():
    """Wipe all rows from every table — used in tests to get a clean slate."""
    conn = get_connection()
    try:
        # Disable FK checks so we can truncate in any order
        conn.execute("PRAGMA foreign_keys = OFF")
        conn.executescript("""
            DELETE FROM notifications;
            DELETE FROM deliveries;
            DELETE FROM customers;
            DELETE FROM drivers;
            DELETE FROM vehicles;
            -- Reset auto-increment counters
            DELETE FROM sqlite_sequence WHERE name IN
                ('notifications','deliveries','customers','drivers','vehicles');
        """)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.commit()
    finally:
        conn.close()
