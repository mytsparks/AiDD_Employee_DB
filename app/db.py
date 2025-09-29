import os
import sqlite3


DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'employees.db')
DB_PATH = os.path.abspath(DB_PATH)


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    """Ensure required tables exist (no destructive changes)."""
    connection = get_connection()
    try:
        cursor = connection.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS departments (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL
            );
            """
        )
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS employees (
                id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                department_id INTEGER,
                salary REAL,
                hire_date TEXT,
                FOREIGN KEY(department_id) REFERENCES departments(id)
            );
            """
        )
        connection.commit()
    finally:
        connection.close()


