"""Per-card detail: PSA-only population and price trend for a chosen group of sets.

    python -m cardlab.detail --group jp-vintage --min-psa10 100

Reads the set files written by cardlab.scrape, fetches each qualifying card's own page
(about 1 MB each, so keep the group small), and writes
docs/cards/data/<group>.json for the site.
"""
from __future__ import annotations

import argparse
import json
import time
from datetime import datetime, timezone

from . import pricecharting as pc
from .scrape import SETS_DIR, SITE_DATA, load_json, now, safe_name, write_json

GROUPS = {
    # Japanese WOTC-era and early e-Card era sets (1996-2003).
    "jp-vintage": {
        "label": "Japanese vintage (1996–2003)",
        "category": "pokemon",
        "sets": [
            "pokemon-japanese-1996-carddass", "pokemon-japanese-1997-carddass",
            "pokemon-japanese-expansion-pack", "pokemon-japanese-jungle",
            "pokemon-japanese-mystery-of-the-fossils", "pokemon-japanese-rocket-gang",
            "pokemon-japanese-yamabuki-city-gym", "pokemon-japanese-leaders'-stadium",
            "pokemon-japanese-challenge-from-the-darkness", "pokemon-japanese-gold-silver-new-world",
            "pokemon-japanese-crossing-the-ruins", "pokemon-japanese-awakening-legends",
            "pokemon-japanese-darkness-and-to-light", "pokemon-japanese-neo-premium-file",
            "pokemon-japanese-southern-islands", "pokemon-japanese-vending",
            "pokemon-japanese-cd-promo", "pokemon-japanese-topsun", "pokemon-japanese-old-maid",
            "pokemon-japanese-player's-club", "pokemon-japanese-vs",
            "pokemon-japanese-expedition-expansion-pack", "pokemon-japanese-mysterious-mountains",
            "pokemon-japanese-split-earth", "pokemon-japanese-wind-from-the-sea",
            "pokemon-japanese-2002-mcdonald's",
        ],
    },
}

# Card-page chart series: used=ungraded, cib=Grade 7, new=Grade 8, graded=Grade 9,
# boxonly=Grade 9.5, manualonly=PSA 10.
SERIES = {"used": "raw", "graded": "psa9", "manualonly": "psa10"}


def value_at(points: list, months_ago: int) -> float | None:
    """Price (dollars) of the monthly point nearest to `months_ago` before the last point."""
    pts = [(t, v) for t, v in points if v]
    if not pts:
        return None
    target = pts[-1][0] - months_ago * 30.44 * 86400 * 1000
    t, v = min(pts, key=lambda p: abs(p[0] - target))
    if abs(t - target) > 45 * 86400 * 1000:
        return None
    return v / 100


def trends(history: dict) -> dict:
    out = {}
    for src, name in SERIES.items():
        pts = history.get(src) or []
        cur = value_at(pts, 0)
        out[name] = {"now": cur}
        for label, m in (("m6", 6), ("y1", 12), ("y3", 36)):
            past = value_at(pts, m)
            out[name][label] = round(cur / past - 1, 4) if cur and past else None
        # compact monthly series for sparklines: last 36 months, dollars
        out[name]["spark"] = [round(v / 100, 2) if v else None for _, v in pts[-36:]]
    return out


def save(out_file, group, g, cards):
    write_json(out_file, {"group": group, "label": g["label"], "built_at": now(), "cards": cards}, compact=True)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--group", default="jp-vintage", choices=GROUPS)
    ap.add_argument("--min-psa10", type=float, default=100, help="skip cards whose PSA 10 is below this")
    ap.add_argument("--min-graded", type=int, default=20, help="skip cards with fewer graded copies (set pop page)")
    ap.add_argument("--max-minutes", type=float, default=120)
    ap.add_argument("--delay", type=float, default=2.0)
    a = ap.parse_args(argv)
    g = GROUPS[a.group]
    f = pc.Fetcher(delay=a.delay)
    deadline = time.monotonic() + a.max_minutes * 60

    out_file = SITE_DATA / f"{a.group}.json"
    prev = {c["id"]: c for c in (load_json(out_file, {}) or {}).get("cards", [])}
    cards = []
    for s in g["sets"]:
        d = load_json(SETS_DIR / g["category"] / f"{safe_name(s)}.json")
        if not d:
            print(f"{s}: no set data yet (run cardlab.scrape first)")
            continue
        for c in d["cards"]:
            if (c.get("psa10") or 0) < a.min_psa10 or (c.get("pop") or [0] * 6)[5] < a.min_graded:
                continue
            cards.append((s, c))
    print(f"{len(cards)} cards to detail")

    result = []
    for i, (s, c) in enumerate(cards):
        old = prev.get(c["id"])
        fresh = old and old.get("fetched_at", "")[:7] == now()[:7]
        if fresh or time.monotonic() > deadline:
            if old:
                result.append(old)
            continue
        page = f.get(f"/game/{s}/{c['slug']}")
        if not page:
            continue
        info = pc.parse_card_page(page)
        psa = (info.get("pop") or {}).get("psa") or []
        total = sum(psa)
        setpop = c.get("pop") or [0] * 6  # set page: grades 6-10 + total, PSA and CGC combined
        if not total and setpop[5]:
            psa = [0] * 5 + setpop[:5]
            psa[0] = setpop[5] - sum(setpop[:5])  # grades 1-5 lumped together
            total = setpop[5]
        result.append({
            "id": c["id"], "set": s, "name": c["name"], "slug": c["slug"], "img": c.get("img"),
            "raw": c.get("raw"), "psa9": c.get("psa9"), "psa10": c.get("psa10"),
            "psa_pop": psa, "psa_total": total,
            "gem": round(psa[9] / total, 4) if total and len(psa) == 10 else None,
            "nine": round(psa[8] / total, 4) if total and len(psa) == 10 else None,
            "trend": trends(info.get("history") or {}),
            "fetched_at": now(),
        })
        if i % 100 == 0:
            print(f"  {i}/{len(cards)}  {c['name']}  ({f.requests} requests)")
            save(out_file, a.group, g, result + [o for k, o in prev.items() if k not in {r["id"] for r in result}])
    save(out_file, a.group, g, result)
    print(f"wrote {len(result)} cards to {out_file}")


if __name__ == "__main__":
    main()
