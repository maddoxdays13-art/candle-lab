"""Town configuration. Safe defaults: mock LLM, dry-run publishing, human approval on, spend caps on."""
import os
from dataclasses import dataclass, field
from typing import Optional

BRAND = "townrunsitself"
PLATFORMS = ("youtube", "tiktok", "instagram")
ROLES = ("researcher", "writer", "producer", "editor", "qa")

# pos = (x, y) on the 1000x600 town map used by the dashboard.
DISTRICTS = {
    "sticks": dict(
        name="Stick Figure Studio", pos=(500, 90),
        brief="Short animated stick-figure skits and explainers: 1-3 characters, one idea, captions on screen, "
              "a punchline or twist at the end. Fast, funny, loopable."),
    "explainers": dict(
        name="Explainer Studio", pos=(140, 170),
        brief="Faceless 30-60 second explainer shorts about one surprising idea. Script, voice-over, visuals."),
    "memes": dict(
        name="Meme Works", pos=(860, 170),
        brief="Original, relatable meme images and carousels built on current formats. Fast and funny."),
    "stories": dict(
        name="Story House", pos=(140, 450),
        brief="Serialized short fiction narrated by an AI voice. Every episode ends on a hook."),
    "news": dict(
        name="Newsroom", pos=(860, 450),
        brief="Trend and news commentary. Every claim sourced and fact-checked. Neutral tone, no rumours."),
}

HALL_POS = (500, 300)
BANK_POS = (500, 520)


def _f(name, default):
    return float(os.environ.get(name, default))


@dataclass
class Config:
    db_path: str = os.path.join(os.path.dirname(__file__), "data", "town.db")
    monthly_cap_usd: float = 50.0     # hard stop: no LLM call is made once this would be exceeded
    daily_cap_usd: float = 3.0
    require_approval: bool = True     # every post waits for a human until this is turned off
    llm: str = "mock"                 # "mock" (free, offline) or "claude"
    worker_model: str = "claude-haiku-5-5"
    mayor_model: str = "claude-sonnet-5-5"
    # USD per million tokens (input, output). ASSUMED values, verify against current pricing and override via env.
    prices: dict = field(default_factory=lambda: {
        "claude-haiku-5-5": (1.0, 5.0),
        "claude-sonnet-5-5": (3.0, 15.0),
    })
    seed: Optional[int] = None
    out_dir: str = os.path.join(os.path.dirname(__file__), "out")

    @classmethod
    def from_env(cls):
        c = cls()
        c.db_path = os.environ.get("TOWN_DB", c.db_path)
        c.monthly_cap_usd = _f("TOWN_MONTHLY_CAP", c.monthly_cap_usd)
        c.daily_cap_usd = _f("TOWN_DAILY_CAP", c.daily_cap_usd)
        c.require_approval = os.environ.get("TOWN_REQUIRE_APPROVAL", "1") != "0"
        c.llm = os.environ.get("TOWN_LLM", c.llm)
        c.worker_model = os.environ.get("TOWN_WORKER_MODEL", c.worker_model)
        c.mayor_model = os.environ.get("TOWN_MAYOR_MODEL", c.mayor_model)
        c.out_dir = os.environ.get("TOWN_OUT", c.out_dir)
        if c.llm == "free":            # free mode can never spend: caps are forced to zero
            c.monthly_cap_usd = c.daily_cap_usd = 0.0
        return c

    @property
    def free(self):
        return self.llm == "free"
