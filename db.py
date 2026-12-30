"""Data Access package: the only place that knows where data is stored."""
import sqlite3

SCHEMA = """
CREATE TABLE IF NOT EXISTS users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  uni_id TEXT NOT NULL UNIQUE,
  name TEXT NOT NULL,
  password_hash TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS items(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  seller_id INTEGER NOT NULL REFERENCES users(id),
  title TEXT NOT NULL,
  category TEXT NOT NULL,
  course_code TEXT NOT NULL,
  item_condition TEXT NOT NULL,
  price REAL NOT NULL CHECK(price >= 0),
  photo TEXT NOT NULL,
  status TEXT NOT NULL DEFAULT 'available');
"""


class Database:
    def __init__(self, path):
        self.path = path
        self.run(SCHEMA, script=True)

    def run(self, sql, args=(), script=False):
        """Run one statement (or a script) and return (rows, last_id)."""
        con = sqlite3.connect(self.path)
        con.row_factory = sqlite3.Row
        con.execute("PRAGMA foreign_keys = ON")
        try:
            with con:  # commits, or rolls back on error
                if script:
                    con.executescript(sql)
                    return [], None
                cur = con.execute(sql, args)
                return cur.fetchall(), cur.lastrowid
        finally:
            con.close()
