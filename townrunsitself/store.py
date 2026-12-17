"""SQLite store shared by the bus, ledger, publisher and dashboard."""
import os
import sqlite3
import threading
import time

SCHEMA = """
CREATE TABLE IF NOT EXISTS messages(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, day TEXT, sender TEXT, recipient TEXT,
  district TEXT, kind TEXT, text TEXT);
CREATE TABLE IF NOT EXISTS ledger(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, day TEXT, direction TEXT,
  agent TEXT, kind TEXT, usd REAL, note TEXT);
CREATE TABLE IF NOT EXISTS posts(
  id INTEGER PRIMARY KEY AUTOINCREMENT, ts REAL, district TEXT, platform TEXT, title TEXT,
  caption TEXT, script TEXT, asset_spec TEXT, qa_score REAL, status TEXT,
  approved_at REAL, published_at REAL, url TEXT, dry_run INTEGER DEFAULT 1);
CREATE TABLE IF NOT EXISTS metrics(
  id INTEGER PRIMARY KEY AUTOINCREMENT, post_id INTEGER, ts REAL, views INTEGER, likes INTEGER, comments INTEGER);
CREATE TABLE IF NOT EXISTS agents(
  name TEXT PRIMARY KEY, district TEXT, role TEXT, status TEXT, last_action TEXT, ts REAL);
CREATE TABLE IF NOT EXISTS kv(k TEXT PRIMARY KEY, v TEXT);
"""


def today():
    return time.strftime("%Y-%m-%d", time.gmtime())


class Store:
    def __init__(self, path):
        if path != ":memory:":
            os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        self.lock = threading.RLock()
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.row_factory = sqlite3.Row
        self.db.executescript(SCHEMA)

    def exec(self, sql, args=()):
        with self.lock:
            cur = self.db.execute(sql, args)
            self.db.commit()
            return cur

    def q(self, sql, args=()):
        with self.lock:
            return [dict(r) for r in self.db.execute(sql, args).fetchall()]

    def one(self, sql, args=()):
        rows = self.q(sql, args)
        return rows[0] if rows else None

    def get(self, k, default=None):
        r = self.one("SELECT v FROM kv WHERE k=?", (k,))
        return r["v"] if r else default

    def put(self, k, v):
        self.exec("INSERT INTO kv(k,v) VALUES(?,?) ON CONFLICT(k) DO UPDATE SET v=excluded.v", (k, str(v)))
