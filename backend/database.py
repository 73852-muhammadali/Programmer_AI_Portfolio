
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_DIR = BASE_DIR / "database"
DATABASE_PATH = DATABASE_DIR / "portfolio.db"


def get_connection():
    DATABASE_DIR.mkdir(exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row

    return connection


def init_db():

    connection = get_connection()

    connection.execute("""
        CREATE TABLE IF NOT EXISTS contacts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_message(name, email, message):

    connection = get_connection()

    connection.execute("""
        INSERT INTO contacts (name, email, message)
        VALUES (?, ?, ?)
    """, (name, email, message))

    connection.commit()
    connection.close()


def get_messages():

    connection = get_connection()

    messages = connection.execute("""
        SELECT * FROM contacts
        ORDER BY id DESC
    """).fetchall()

    connection.close()

    return [dict(message) for message in messages]


def delete_message(message_id):

    connection = get_connection()

    cursor = connection.execute("""
        DELETE FROM contacts
        WHERE id = ?
    """, (message_id,))

    connection.commit()

    deleted = cursor.rowcount > 0

    connection.close()

    return deleted
