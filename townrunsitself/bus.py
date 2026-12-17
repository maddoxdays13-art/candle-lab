"""Message bus. Every line of agent-to-agent talk is stored, so the dashboard shows real messages."""
import time

from .store import today


class Bus:
    def __init__(self, store):
        self.s = store

    def send(self, sender, recipient, district, kind, text):
        cur = self.s.exec(
            "INSERT INTO messages(ts,day,sender,recipient,district,kind,text) VALUES(?,?,?,?,?,?,?)",
            (time.time(), today(), sender, recipient, district, kind, text))
        return cur.lastrowid

    def since(self, after_id=0, limit=60):
        return self.s.q("SELECT * FROM messages WHERE id>? ORDER BY id DESC LIMIT ?", (after_id, limit))[::-1]

    def for_district(self, district, limit=40):
        return self.s.q("SELECT * FROM messages WHERE district=? ORDER BY id DESC LIMIT ?", (district, limit))[::-1]
