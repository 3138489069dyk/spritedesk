"""Persistent memory on the Sprite's own disk (SQLite).

Survives sleep/wake and checkpoints — this is the 'lives on its own
computer' part of the demo.
"""
import os
import sqlite3
import time

DB = os.environ.get("SPRITEDESK_DB",
                    os.path.join(os.path.dirname(__file__), "..", "data.db"))


def _db():
    conn = sqlite3.connect(DB)
    conn.execute("CREATE TABLE IF NOT EXISTS notes"
                 "(id INTEGER PRIMARY KEY, ts REAL, text TEXT)")
    conn.execute("CREATE TABLE IF NOT EXISTS log"
                 "(id INTEGER PRIMARY KEY, ts REAL, kind TEXT, detail TEXT)")
    return conn


def remember(text):
    with _db() as c:
        c.execute("INSERT INTO notes(ts,text) VALUES(?,?)", (time.time(), text))


def recall(limit=20):
    with _db() as c:
        rows = c.execute("SELECT text FROM notes ORDER BY id DESC LIMIT ?",
                         (limit,)).fetchall()
    return [r[0] for r in rows]


def log(kind, detail):
    with _db() as c:
        c.execute("INSERT INTO log(ts,kind,detail) VALUES(?,?,?)",
                  (time.time(), kind, detail))


def recent_log(limit=20):
    with _db() as c:
        rows = c.execute("SELECT kind,detail FROM log ORDER BY id DESC LIMIT ?",
                         (limit,)).fetchall()
    return [{"kind": k, "detail": d} for k, d in rows]
