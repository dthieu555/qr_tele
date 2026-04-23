import sqlite3

DB_FILE = "qr.db"


def get_conn():
    return sqlite3.connect(DB_FILE)


def init_db():
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        """
        CREATE TABLE IF NOT EXISTS qr_codes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT,
            name TEXT,
            content TEXT,
            message_id INTEGER,
            UNIQUE(user_id, name)
        )
    """
    )
    conn.commit()
    conn.close()


def insert_qr(user_id, name, content, message_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "INSERT INTO qr_codes (user_id, name, content, message_id) VALUES (?, ?, ?, ?)",
        (user_id, name, content, message_id),
    )
    conn.commit()
    conn.close()


def get_qr_by_user(user_id):
    conn = get_conn()
    c = conn.cursor()
    c.execute(
        "SELECT name, content, message_id FROM qr_codes WHERE user_id = ?", (user_id,)
    )
    rows = c.fetchall()
    conn.close()

    return [{"name": r[0], "content": r[1], "message_id": r[2]} for r in rows]

def qr_name_exists(user_id, name):
    conn = get_conn()
    c = conn.cursor()

    c.execute("SELECT 1 FROM qr_codes WHERE user_id=? AND name=?", (user_id, name))

    exists = c.fetchone() is not None
    conn.close()
    return exists

def rename_qr(user_id, old_name, new_name):
    conn = get_conn()
    c = conn.cursor()

    c.execute(
        "UPDATE qr_codes SET name=? WHERE user_id=? AND name=?",
        (new_name, user_id, old_name),
    )

    conn.commit()
    conn.close()

def delete_qr(user_id, name):
    conn = get_conn()
    c = conn.cursor()

    c.execute("DELETE FROM qr_codes WHERE user_id=? AND name=?", (user_id, name))

    conn.commit()
    conn.close()
