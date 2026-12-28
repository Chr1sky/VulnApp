import sqlite3

DB_PATH = "data/vulnapp.db"

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def get_user_by_credentials(username, password):
    conn = get_db()
    query = f"SELECT * FROM users WHERE username='{username}' AND password='{password}'"
    user = conn.execute(query).fetchone()
    conn.close()
    return user

def get_user_by_username(username):
    conn = get_db()
    query = f"SELECT * FROM users WHERE username='{username}'"
    user = conn.execute(query).fetchone()
    conn.close()
    return user

def create_user(username, password):
    conn = get_db()
    query = f"INSERT INTO users (username, password, role) VALUES ('{username}', '{password}', 'user')"
    conn.execute(query)
    conn.commit()
    conn.close()

def get_notes_for_user(user_id):
    conn = get_db()
    notes = conn.execute("SELECT * FROM notes WHERE user_id=?", (user_id,)).fetchall()
    conn.close()
    return notes

def get_note_by_id(note_id):
    # CELOWA PODATNOŚĆ: IDOR
    conn = get_db()
    note = conn.execute("SELECT * FROM notes WHERE id=?", (note_id,)).fetchone()
    conn.close()
    return note

def create_note(user_id, title, content):
    conn = get_db()
    conn.execute(
        "INSERT INTO notes (user_id, title, content) VALUES (?, ?, ?)",
        (user_id, title, content)
    )
    conn.commit()
    conn.close()

def search_notes(query):
    conn = get_db()
    sql = f"SELECT * FROM notes WHERE title LIKE '%{query}%'"
    notes = conn.execute(sql).fetchall()
    conn.close()
    return notes

def get_all_users():
    conn = get_db()
    users = conn.execute("SELECT id, username, role FROM users").fetchall()
    conn.close()
    return users