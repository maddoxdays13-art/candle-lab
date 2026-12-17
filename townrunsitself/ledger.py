"""Spend ledger with hard caps. Every paid call is charged here BEFORE it counts as done."""
import time

from .store import today


class BudgetExceeded(Exception):
    pass


class Ledger:
    def __init__(self, store, daily_cap, monthly_cap):
        self.s, self.daily_cap, self.monthly_cap = store, daily_cap, monthly_cap

    def spent_today(self):
        r = self.s.one("SELECT COALESCE(SUM(usd),0) t FROM ledger WHERE direction='cost' AND day=?", (today(),))
        return r["t"]

    def spent_month(self):
        r = self.s.one("SELECT COALESCE(SUM(usd),0) t FROM ledger WHERE direction='cost' AND day LIKE ?",
                       (today()[:7] + "%",))
        return r["t"]

    def revenue_total(self):
        return self.s.one("SELECT COALESCE(SUM(usd),0) t FROM ledger WHERE direction='revenue'")["t"]

    def check(self, usd=0.0):
        """Raise BudgetExceeded if spending `usd` more would break a cap."""
        if self.spent_today() + usd > self.daily_cap:
            raise BudgetExceeded(f"daily cap ${self.daily_cap:.2f} reached")
        if self.spent_month() + usd > self.monthly_cap:
            raise BudgetExceeded(f"monthly cap ${self.monthly_cap:.2f} reached")

    def charge(self, agent, kind, usd, note=""):
        self.s.exec("INSERT INTO ledger(ts,day,direction,agent,kind,usd,note) VALUES(?,?,?,?,?,?,?)",
                    (time.time(), today(), "cost", agent, kind, usd, note))

    def revenue(self, source, usd, note=""):
        self.s.exec("INSERT INTO ledger(ts,day,direction,agent,kind,usd,note) VALUES(?,?,?,?,?,?,?)",
                    (time.time(), today(), "revenue", source, "revenue", usd, note))

    def summary(self):
        return dict(today=round(self.spent_today(), 4), month=round(self.spent_month(), 4),
                    daily_cap=self.daily_cap, monthly_cap=self.monthly_cap,
                    revenue=round(self.revenue_total(), 2))
