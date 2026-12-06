"""Rolling scraper: refresh the stalest sets within a time budget, then rebuild the site data.

    python -m cardlab.scrape                      # all categories, 300-minute budget
    python -m cardlab.scrape --only pokemon --max-minutes 30
    python -m cardlab.scrape --build-only         # just rebuild docs/cards/data from saved sets

Saved per set:   results/cards/sets/<category>/<set>.json
Built for site:  docs/cards/data/<category>.json  +  docs/cards/data/index.json
"""
from __future__ import annotations

import argparse
import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

from . import pricecharting as pc

ROOT = Path(__file__).resolve().parent.parent
CONFIG = ROOT / "config" / "cards.json"
SETS_DIR = ROOT / "results" / "cards" / "sets"
SITE_DATA = ROOT / "docs" / "cards" / "data"


def now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def age_days(stamp: str | None) -> float:
    if not stamp:
        return 1e9
    t = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - t).total_seconds() / 86400


def safe_name(slug: str) -> str:
    return "".join(ch if ch.isalnum() or ch in "-_" else "_" for ch in slug)


def load_json(p: Path, default=None):
    try:
        return json.loads(p.read_text())
    except (OSError, json.JSONDecodeError):
        return default


def write_json(p: Path, obj, compact=False):
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, separators=(",", ":")) if compact
                   else json.dumps(obj, ensure_ascii=False, indent=1))
    os.replace(tmp, p)


# ------------------------------------------------------------------ scraping

def scrape(cfg: dict, only: list[str] | None, max_minutes: float, refresh_days: float) -> None:
    f = pc.Fetcher(delay=cfg.get("delay_seconds", 1.5))
    deadline = time.monotonic() + max_minutes * 60
    cats = {k: v for k, v in cfg["categories"].items() if not only or k in only}

    # 1. Discover sets for each category (cached in a list file, refreshed each run).
    todo = []
    try:
        sitemap = pc.parse_sitemap_sets(f.get("/sitemap.xml") or "")
    except Exception as e:
        print(f"sitemap failed: {e}")
        sitemap = []
    for key, c in cats.items():
        list_file = SETS_DIR / key / "_sets.json"
        try:
            slugs = pc.fetch_set_list(f, c["category"], c.get("prefix", ""))
        except Exception as e:  # keep going with the last known list
            print(f"[{key}] set list failed: {e}")
            slugs = []
        sp = c.get("sitemap_prefix")
        if sp and sitemap:
            slugs = slugs + [x for x in sitemap if x.startswith(sp) and x not in set(slugs)]
        if slugs:
            write_json(list_file, slugs)
        else:
            slugs = load_json(list_file, [])
        print(f"[{key}] {len(slugs)} sets")
        for s in slugs:
            saved = load_json(SETS_DIR / key / f"{safe_name(s)}.json", {})
            todo.append((age_days(saved.get("fetched_at")), key, s))

    # 2. Refresh stalest first until the budget runs out.
    todo.sort(key=lambda t: -t[0])
    done = 0
    for age, key, s in todo:
        if age < refresh_days:
            break
        if time.monotonic() > deadline:
            print("Time budget used up; the rest refresh next run.")
            break
        try:
            cards = pc.fetch_set(f, s)
        except Exception as e:
            print(f"[{key}] {s}: failed ({e})")
            continue
        write_json(SETS_DIR / key / f"{safe_name(s)}.json",
                   {"set": s, "category": key, "fetched_at": now(), "cards": cards})
        done += 1
        print(f"[{key}] {s}: {len(cards)} cards  ({f.requests} requests so far)")
    print(f"Refreshed {done} sets with {f.requests} requests.")


# ------------------------------------------------------------------ site data

def pretty_set(slug: str, prefix: str) -> str:
    s = slug[len(prefix):] if prefix and slug.startswith(prefix) else slug
    return " ".join(w.capitalize() if w not in ("&", "and", "of", "the", "to", "from", "on", "in") else w
                    for w in s.replace("-", " ").split()) or slug


ALL_MIN_GRADED = 25


def build(cfg: dict) -> None:
    """Compact per-category files: column names once, then one array per card."""
    cols = ["id", "set", "name", "slug", "img", "raw", "psa9", "psa10",
            "g6", "g7", "g8", "g9", "g10", "total",
            # From cardlab.sales (null until a card's page has been read). Sale counts are
            # for the past 12 months; a negative count -n means "n or more" (list capped).
            "psa8", "s_raw", "s8", "s9", "s10", "s_at",
            # Ungraded price by the condition named in eBay titles, last 12 months:
            # [[median, sales] or null for nm, lp, mp, hp, dmg], or null if not read.
            "cond",
            # Market price per grade from the card page's price guide: [Grade 1, ..., Grade 9,
            # Grade 9.5] (any company, mostly PSA), and the set's release year.
            "grades", "year",
            # PSA-only sold prices per grade 1-9: [median of the 5 latest, sales in 12 months]
            # or null where no PSA copy of that grade sold.
            "psa"]
    index = {"built_at": now(), "columns": cols, "categories": []}
    set_rows: list = []
    # "All cards": every category's cards that have prices and enough graded copies to
    # judge, in one file small enough for a phone (the full set is ~95 MB).
    all_sets: list = []
    all_rows: list = []
    for key, c in cfg["categories"].items():
        folder = SETS_DIR / key
        files = sorted(folder.glob("*.json")) if folder.exists() else []
        sets, rows, oldest = [], [], None
        sales = load_json(ROOT / "results" / "cards" / "sales" / f"{key}.json", {}) or {}
        for fp in files:
            if fp.name.startswith("_"):
                continue
            d = load_json(fp)
            if not d:
                continue
            si = len(sets)
            sets.append([d["set"], pretty_set(d["set"], c.get("prefix", ""))])
            oldest = min(oldest or d["fetched_at"], d["fetched_at"])
            for card in d["cards"]:
                pop = card.get("pop") or [0, 0, 0, 0, 0, 0]
                if not (card.get("raw") or card.get("psa10")) and not pop[5]:
                    continue  # nothing useful
                rows.append([card["id"], si, card["name"], card["slug"], card.get("img"),
                             card.get("raw"), card.get("psa9"), card.get("psa10"), *pop,
                             *sales_cols(sales.get(str(card["id"])), card.get("psa9"), card.get("psa10"))])
        if not rows:
            continue
        write_json(SITE_DATA / f"{key}.json", {"sets": sets, "rows": rows}, compact=True)
        index["categories"].append({"key": key, "label": c["label"], "cards": len(rows),
                                    "sets": len(sets), "oldest": oldest})
        print(f"built {key}: {len(rows)} cards in {len(sets)} sets")
        set_rows.extend(set_summary(key, c["label"], sets, rows))
        base = len(all_sets)
        all_sets.extend([*s, c["label"]] for s in sets)
        all_rows.extend([r[0], r[1] + base, *r[2:]] for r in rows
                        if r[5] and ((r[7] and (r[13] or 0) >= ALL_MIN_GRADED) or r[20] or under_raw(r)))
    write_json(SITE_DATA / "all.json", {"sets": all_sets, "rows": all_rows}, compact=True)
    index["all"] = {"cards": len(all_rows), "min_graded": ALL_MIN_GRADED}
    print(f"built all: {len(all_rows)} cards")
    write_json(SITE_DATA / "index.json", index)
    extra = load_json(CONFIG.parent / "sports_sets.json", {}) or {}
    for s in extra.get("sets", []):
        set_rows.append({**s, "category": "sports", "label": "Sports", "source": extra.get("source")})
    write_json(SITE_DATA / "sets.json", {"built_at": now(), "sets": set_rows}, compact=True)
    print(f"built sets: {len(set_rows)} sets")


def under_raw(row: list) -> bool:
    """Some graded copy sells for less than the ungraded average."""
    return bool(row[5] and row[23] and "#" in row[2] and any(g and g[0] < row[5] for g in row[23]))


def sales_cols(r: dict | None, psa9=None, psa10=None) -> list:
    if not r:
        return [None] * 10
    n = lambda k: -r[f"n_{k}"] if r.get(f"cap_{k}") else r[f"n_{k}"]
    p8 = r.get("p8")
    if p8 and ((psa9 and p8 > psa9 * 1.2) or (psa10 and p8 > psa10)):
        p8 = None  # PSA 8 sales of another printing with the same number
    cond = r.get("cond")
    cond = [cond.get(k) for k in ("nm", "lp", "mp", "hp", "dmg")] if cond else None
    return [p8, n("raw"), n("g8"), n("g9"), n("p10"), r["at"][:10], cond, r.get("grades"), r.get("year"), r.get("psa")]


def set_summary(key: str, label: str, sets: list, rows: list, keep: int = 8) -> list:
    """One record per set: pooled gem / 9 rate over every graded card, plus the
    cards with the best gem rate (at least 10 graded), best first."""
    out = []
    by_set: dict[int, list] = {}
    for r in rows:
        by_set.setdefault(r[1], []).append(r)
    for si, rs in by_set.items():
        total = sum(r[13] or 0 for r in rs)
        if total < 1:
            continue
        g10 = sum(r[12] or 0 for r in rs)
        g9 = sum(r[11] or 0 for r in rs)
        best = sorted((r for r in rs if (r[13] or 0) >= 10),
                      key=lambda r: (-(r[12] / r[13]), -r[13]))[:keep]
        med = lambda vals: (sorted(vals)[len(vals) // 2] if vals else None)
        out.append({
            "category": key, "label": label, "set": sets[si][0], "name": sets[si][1],
            "cards": len(rs), "graded": total, "g10": g10, "g9": g9,
            "med_raw": med([r[5] for r in rs if r[5]]), "med_p10": med([r[7] for r in rs if r[7]]),
            "best": [[r[2], r[3], r[12], r[11], r[13], r[5], r[7]] for r in best],
        })
    return out


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*", help="category keys from config/cards.json")
    ap.add_argument("--max-minutes", type=float, default=300)
    ap.add_argument("--refresh-days", type=float, default=None)
    ap.add_argument("--build-only", action="store_true")
    a = ap.parse_args(argv)
    cfg = json.loads(CONFIG.read_text())
    if not a.build_only:
        scrape(cfg, a.only, a.max_minutes,
               a.refresh_days if a.refresh_days is not None else cfg.get("refresh_days", 7))
    build(cfg)


if __name__ == "__main__":
    main()
