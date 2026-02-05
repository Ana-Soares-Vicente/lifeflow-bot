import sqlite3

def criar_banco():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS usuarios (
        chat_id INTEGER PRIMARY KEY
    )
    """)


    cursor.execute("""
    CREATE TABLE IF NOT EXISTS tarefas (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        chat_id INTEGER,
        nome TEXT,
        concluida INTEGER DEFAULT 0,
        data TEXT
    )
    """)


    cursor.execute("""
CREATE TABLE IF NOT EXISTS lembretes (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER,
    texto TEXT,
    horario TEXT
)
""")

    cursor.execute("""
CREATE TABLE IF NOT EXISTS humor (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id INTEGER,
    nivel INTEGER,
    data TEXT
)
""")


    conn.commit()
    conn.close()

criar_banco()
