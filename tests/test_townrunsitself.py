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


# ---------------- free mode ----------------
import json
import os
import shutil

from townrunsitself import free

GOOD = dict(district="explainers", idea="x", hook="Why is the sky blue at noon?",
            scenes=["Sunlight is every colour at once, mixed together.", "Air scatters short blue wavelengths far more than red ones.",
                    "So blue light reaches your eyes from every direction overhead."],
            cta="Follow for one fact a day.", title="Why the sky is blue", caption="Short answer inside.",
            hashtags=["#a", "#b", "#c"], sources=["textbook"])


def free_town(tmp_path):
    cfg = Config(db_path=":memory:", llm="free", monthly_cap_usd=0, daily_cap_usd=0, out_dir=str(tmp_path))
    return Town(cfg, store=Store(":memory:"))


def test_free_mode_never_calls_llm_and_caps_are_zero(tmp_path):
    t = free_town(tmp_path)
    t.tick()   # housekeeping only; would raise if it tried an LLM call
    assert t.state()["budget"]["monthly_cap"] == 0 and t.state()["free"] is True
    with pytest.raises(RuntimeError):
        t.llm.complete("writer", "memes", "", "")


def test_qa_rules():
    assert free.qa_check(GOOD)[0] >= 7
    assert free.qa_check({**GOOD, "district": "news", "sources": []})[0] < 7          # news needs sources
    assert free.qa_check({**GOOD, "hook": "You won't believe this guaranteed trick"})[0] < 7
    assert free.qa_check(GOOD, recent_titles=["why the sky is blue"])[0] < 7          # duplicate


def test_free_flow_approve_post_and_report(tmp_path):
    t = free_town(tmp_path)
    res = free.ingest(t, [GOOD, {**GOOD, "district": "news", "sources": [], "title": "A news title here"}], render=False)
    assert res[0]["ok"] and not res[1]["ok"]
    ids = res[0]["post_ids"]
    assert len(ids) == 3                                   # video -> youtube, tiktok, instagram
    assert t.pub.publish_due() == []                       # nothing leaves unapproved
    assert t.pub.approve(ids[0]) and t.pub.publish_due() == [ids[0]]
    row = t.s.one("SELECT * FROM posts WHERE id=?", (ids[0],))
    assert row["status"] == "ready_to_post" and os.path.exists(os.path.join(row["url"], "caption.txt"))
    assert "Made by the AI agents" in row["caption"]
    assert t.pub.mark_posted(ids[0], "https://example.com/p")
    assert t.pub.record_metrics(ids[0], views=120, likes=9, comments=2)
    rep = {r["district"]: r for r in free.report(t)}
    assert rep["explainers"]["views"] == 120 and rep["explainers"]["posted"] == 1


def test_carousel_skips_youtube(tmp_path):
    t = free_town(tmp_path)
    meme = {**GOOD, "district": "memes", "title": "Quick tasks, ever", "scenes": ["a b c", "d e f"], "sources": []}
    r = free.ingest(t, [meme], render=False)[0]
    plats = {p["platform"] for p in t.pub.pending()}
    assert r["ok"] and plats == {"instagram", "tiktok"}


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_real_render_makes_a_vertical_video(tmp_path):
    from townrunsitself.render import render_video
    path, _ = render_video(["Hello town.", "Second line here."], "explainers", str(tmp_path / "v"))
    assert os.path.getsize(path) > 10_000


# ---------------- stick figure studio ----------------
SKIT = dict(district="sticks", idea="x", hook="Every morning I negotiate with my alarm clock.",
            characters=[{"name": "Alex"}, {"name": "Alarm"}],
            skit=[dict(who="Alarm", say="Good morning! It is six thirty.", pose="wave", bg="room"),
                  dict(who="Alex", say="Five more minutes please.", pose="sad"),
                  dict(who="Alarm", say="You said that five minutes ago.", pose="point"),
                  dict(who="Alex", say="That was a different five minutes.", pose="think"),
                  dict(who="Alarm", say="I have no counter to that logic.", pose="shock")],
            cta="Follow for more stick figure chaos.", title="I negotiate with my alarm clock",
            caption="Five more minutes is a lifestyle.", hashtags=["#townrunsitself", "#stickfigure", "#funny"], sources=[])


def test_sticks_qa_and_queue(tmp_path):
    assert free.qa_check(SKIT)[0] >= 7
    assert free.qa_check({**SKIT, "characters": []})[0] < 7
    bad = {**SKIT, "skit": [{**SKIT["skit"][0], "who": "Nobody"}] + SKIT["skit"][1:]}
    assert free.qa_check(bad)[0] < 10
    t = free_town(tmp_path)
    r = free.ingest(t, [SKIT], render=False)[0]
    assert r["ok"] and len(r["post_ids"]) == 3            # video lane: all three platforms
    assert "townlog" not in t.state()["districts"] and "sticks" in t.state()["districts"]


@pytest.mark.skipif(not shutil.which("ffmpeg"), reason="ffmpeg not installed")
def test_stick_render_is_a_vertical_video(tmp_path):
    from townrunsitself.stick import render_stick
    short = {**SKIT, "skit": SKIT["skit"][:2]}
    path, _ = render_stick(short, str(tmp_path / "s"))
    assert os.path.getsize(path) > 20_000
