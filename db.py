"""SQLite layer. Every project belongs to one user."""
import os, sqlite3
from flask import g
PATH = os.getenv("DB_PATH", "reportforge.db")
SCHEMA = """
CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, pw TEXT);
CREATE TABLE IF NOT EXISTS projects(id INTEGER PRIMARY KEY, user_id INT, title TEXT, author TEXT,
  size INT DEFAULT 12, spacing REAL DEFAULT 1.5, margin INT DEFAULT 25);
-- memory: chat messages and uploaded file text
CREATE TABLE IF NOT EXISTS memory(id INTEGER PRIMARY KEY, project_id INT, role TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS sections(project_id INT, name TEXT, body TEXT, PRIMARY KEY(project_id,name));
"""
def q(sql, *args):
    """Run one statement, commit, and return the cursor."""
    if "db" not in g:
        g.db = sqlite3.connect(PATH); g.db.row_factory = sqlite3.Row
        g.db.executescript(SCHEMA)
        for col in ("outline", "latex", "guide"):  # upgrade older databases
            try: g.db.execute(f"ALTER TABLE projects ADD COLUMN {col} TEXT")
            except sqlite3.OperationalError: pass
    cur = g.db.execute(sql, args); g.db.commit(); return cur
