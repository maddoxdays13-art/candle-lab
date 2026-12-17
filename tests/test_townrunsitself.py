import pytest

from townrunsitself.config import Config, DISTRICTS, PLATFORMS
from townrunsitself.llm import MockLLM
from townrunsitself.ledger import BudgetExceeded
from townrunsitself.store import Store
from townrunsitself.town import Town


def make(**kw):
    cfg = Config(db_path=":memory:", seed=1, **kw)
    return Town(cfg, store=Store(":memory:"))


def test_tick_queues_posts_for_approval_not_published():
    t = make()
    for _ in range(3):
        t.tick()
    st = t.state()
    assert st["pending"], "QA-passed posts should wait for approval"
    assert not st["published"], "nothing may publish without approval"
    assert {p["platform"] for p in st["pending"]} <= set(PLATFORMS)
    assert {p["district"] for p in st["pending"]} <= set(DISTRICTS)


def test_approve_then_publish_is_dry_run():
    t = make()
    t.tick()
    pid = t.pub.pending()[0]["id"]
    assert t.pub.approve(pid)
    t.pub.publish_due()
    row = t.s.one("SELECT * FROM posts WHERE id=?", (pid,))
    assert row["status"] == "published" and row["dry_run"] == 1 and row["url"].startswith("dryrun://")


def test_unapproved_and_rejected_never_publish():
    t = make()
    t.tick()
    pend = t.pub.pending()
    t.pub.reject(pend[0]["id"])
    assert t.pub.publish_due() == []
    assert t.s.one("SELECT status FROM posts WHERE id=?", (pend[0]["id"],))["status"] == "rejected"


def test_cannot_approve_twice_or_approve_rejected():
    t = make()
    t.tick()
    a, b = (r["id"] for r in t.pub.pending()[:2])
    assert t.pub.approve(a) and not t.pub.approve(a)
    t.pub.reject(b)
    assert not t.pub.approve(b)


class PaidMock(MockLLM):
    """Mock that pretends every call costs $0.50."""
    def complete(self, *a, **k):
        text, _ = super().complete(*a, **k)
        return text, 0.50


def test_daily_cap_stops_the_town_and_is_never_exceeded():
    cfg = Config(db_path=":memory:", seed=1, daily_cap_usd=2.0, monthly_cap_usd=100.0)
    t = Town(cfg, llm=PaidMock(1), store=Store(":memory:"))
    out = t.tick()
    assert out["stopped"] and "daily cap" in out["stopped"]
    assert t.ledger.spent_today() <= 2.0 + 0.5   # at most the one call that tripped it
    with pytest.raises(BudgetExceeded):
        t.ledger.check(10)


def test_state_has_everything_the_dashboard_needs():
    t = make()
    t.tick()
    st = t.state()
    assert set(st["districts"]) == set(DISTRICTS)
    assert all(len(d["agents"]) == 5 for d in st["districts"].values())
    assert st["messages"] and st["budget"]["monthly_cap"] == 50.0 and st["require_approval"] is True
