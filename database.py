import sqlite3

def create_database():
    conn = sqlite3.connect("employee.db")
    cursor = conn.cursor()

    # Employee Table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS employee(
        employee_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE,
        phone TEXT,
        department TEXT,
        salary REAL,
        joining_date TEXT
    )
    """)

    conn.commit()
    conn.close()

create_database()