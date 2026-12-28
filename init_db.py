import sqlite3
import os

DB_PATH = "data/vulnapp.db"

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)

    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()

    c.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user'
        )
    """)

    c.execute("""
        CREATE TABLE notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
              ("admin", "admin123", "admin"))
    c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
              ("user1", "pass1", "user"))
    c.execute("INSERT INTO users (username, password, role) VALUES (?, ?, ?)",
              ("user2", "pass2", "user"))

    c.execute("INSERT INTO notes (user_id, title, content) VALUES (?, ?, ?)",
              (1, "Notatka admina", "To jest tajna notatka administratora."))
    c.execute("INSERT INTO notes (user_id, title, content) VALUES (?, ?, ?)",
              (2, "Notatka user1", "Notatka użytkownika user1."))
    c.execute("INSERT INTO notes (user_id, title, content) VALUES (?, ?, ?)",
              (3, "Notatka user2", "Notatka użytkownika user2."))

    conn.commit()
    conn.close()
    print("[OK] Baza zainicjalizowana.")

if __name__ == "__main__":
    init_db()