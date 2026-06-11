import sqlite3
from datetime import datetime

base = sqlite3.connect('db.sqlite', check_same_thread=False)
cur = base.cursor()

cur.execute('''
    CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        uid INTEGER,
        dt TEXT,
        rate INTEGER,
        hours REAL,
        rest REAL,
        txt TEXT
    )
''')
base.commit()

def save(uid, rate, hours, rest, txt):
    today = datetime.now().strftime('%Y-%m-%d')
    cur.execute('DELETE FROM logs WHERE uid=? AND dt=?', (uid, today))
    cur.execute('INSERT INTO logs VALUES (NULL,?,?,?,?,?,?)', (uid, today, rate, hours, rest, txt))
    base.commit()

def get_last7(uid):
    cur.execute('SELECT rate, hours, rest FROM logs WHERE uid=? ORDER BY dt DESC LIMIT 7', (uid,))
    return cur.fetchall()

def get_history(uid):
    cur.execute('SELECT dt, rate, hours, rest FROM logs WHERE uid=? ORDER BY dt DESC LIMIT 10', (uid,))
    return cur.fetchall()

def clear(uid):
    cur.execute('DELETE FROM logs WHERE uid=?', (uid,))
    base.commit()