"""Sales in the past 12 months and PSA 8 prices, from each card's own PriceCharting page.

    python -m cardlab.sales --max-minutes 120          # stalest cards first
    python -m cardlab.sales --only pokemon --max-minutes 30

A card page lists its sold listings per grade with the sale date, newest first, capped
at 30 per grade (60 ungraded). Counting the rows dated in the last 365 days gives an
exact count when the list reaches back past a year, and a lower bound ("30+") when it
is capped inside the year. PSA 8 / PSA 9 rows are told apart from BGS/CGC/SGC by
the listing title. Only cards worth looking at are fetched (see `wanted`).

Saved: results/cards/sales/<category>.json  {card_id: record}
Merged into docs/cards/data/<category>.json by cardlab.scrape's build step.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import statistics
import time
from datetime import date, timedelta

from . import pricecharting as pc
from .scrape import CONFIG, ROOT, SETS_DIR, age_days, load_json, now, safe_name, write_json

SALES_DIR = ROOT / "results" / "cards" / "sales"

# PriceCharting section names on a card page.
SECTIONS = {"used": "raw", "new": "g8", "graded": "g9", "manual-only": "p10",
            # Sold listings for grades 1-7 (any company; PSA picked out by title).
            "loose-and-manual": "s1", "box-and-manual": "s2", "grade-three": "s3",
            "grade-four": "s4", "grade-five": "s5", "grade-six": "s6", "cib": "s7"}
GRADE_SECTIONS = ("s1", "s2", "s3", "s4", "s5", "s6", "s7", "g8", "g9")  # grades 1-9
_SEC = re.compile(r'<div class="completed-auctions-([a-z-]+)"')
_ROW = re.compile(r'<td class="date">(\d{4}-\d\d-\d\d)</td>(.*?)</tr>', re.S)
_TITLE = re.compile(r'class="js-ebay-completed-sale"[^>]*>(.*?)</a>|<td class="title">(.*?)</td>', re.S)
_PRICE = re.compile(r'<span class="js-price"[^>]*>\$([\d,]+\.?\d*)</span>')
_PSA = {"g8": re.compile(r"\bPSA\s*8(?![.\d])", re.I), "g9": re.compile(r"\bPSA\s*9(?![.\d])", re.I)}


def parse_sales(page: str) -> dict[str, list[tuple[str, str, float | None]]]:
    """{section: [(date, title, price), ...]} for ungraded, grade 8, grade 9 and PSA 10."""
    marks = [(m.group(1), m.start()) for m in _SEC.finditer(page)]
    out: dict[str, list] = {}
    for i, (name, start) in enumerate(marks):
        if name not in SECTIONS:
            continue
        end = marks[i + 1][1] if i + 1 < len(marks) else len(page)
        rows = []
        for d, body in _ROW.findall(page[start:end]):
            t = _TITLE.search(body)
            title = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", (t.group(1) or t.group(2)) if t else ""))).strip()
            p = _PRICE.search(body)
            rows.append((d, title, float(p.group(1).replace(",", "")) if p else None))
        out[SECTIONS[name]] = rows
    return out


_CODE = re.compile(r"\b(SVP|SV-P|SM-P|XY-P|BW-P|DP-P|DPt-P|L-P|PCG-P|ADV-P|S-P|SWSH|SM|XY|BW)\b", re.I)


# The card page's "Full Price Guide": market price per grade (any grading company
# below 10, mostly PSA) and the set's release date.
GRADES = ("1", "2", "3", "4", "5", "6", "7", "8", "9", "9.5")
_FULL = re.compile(r'<td>\s*(Grade [\d.]+)\s*</td>\s*<td class="price js-price">\s*([^<]*?)\s*</td>')
_DATE = re.compile(r'itemprop="datePublished">\s*([^<]*?)\s*</td>')


def parse_grades(page: str) -> list | None:
    """[Grade 1, Grade 2, ..., Grade 9, Grade 9.5] market prices (None where unpriced)."""
    i = page.find('id="full-prices"')
    if i < 0:
        return None
    got = {m.group(1)[6:]: pc.money(m.group(2)) for m in _FULL.finditer(page[i:i + 10000])}
    return [got.get(g) for g in GRADES] if got else None


def release_year(page: str) -> int | None:
    m = _DATE.search(page)
    y = re.search(r"\b(19[5-9]\d|20\d\d)\b", m.group(1)) if m else None
    return int(y.group(1)) if y else None


def card_number(name: str) -> tuple[str | None, str | None]:
    """('108', 'BW-P') from 'Pikachu [Holo] #108/BW-P'; ('OP01-016', None) from '... OP01-016'."""
    m = re.search(r"#\s*([A-Za-z]*\d+[A-Za-z]?)(?:/([A-Za-z0-9-]+))?", name)
    if m:
        num = m.group(1)
        code = m.group(2) if m.group(2) and not m.group(2).isdigit() else None
        return num, code
    m = re.search(r"\b([A-Z]{1,5}\d{1,3}-\d{2,3})\b", name)
    return (m.group(1), None) if m else (None, None)


def matches(title: str, num: str | None, code: str | None) -> bool:
    """The listing names this card's number and no other promo code."""
    t = title.replace("[eBay]", "")
    if num:
        core = num.lstrip("0") if num.isdigit() else num
        if num.isdigit():
            # Card numbers the title names ("#067", "67/82", "108/BW-P"). A title that names
            # none can't contradict us; the price check below still applies to it.
            named = {(a or b).lstrip("0") for a, b in re.findall(r"#\s*(\d+)|(?<![\d.])(\d+)\s*/\s*[A-Za-z0-9-]+", t)}
            if named and core not in named:
                return False
        elif not re.search(rf"(?i){re.escape(core)}", t):
            return False
    if code:
        others = {c.upper().replace("SV-P", "SVP") for c in _CODE.findall(t)}
        mine = code.upper().replace("SV-P", "SVP")
        if others and mine not in others and not any(o in mine or mine in o for o in others):
            return False
    return True


def clean(rows: list, spread: float) -> list:
    """Drop sales far from the median (a mismatched card, a lot, a damaged copy)."""
    prices = [r[2] for r in rows if r[2]]
    if len(prices) < 3:
        return rows
    med = statistics.median(prices)
    return [r for r in rows if r[2] and med / spread <= r[2] <= med * spread]


def summarize(sales: dict, name: str = "", today: date | None = None) -> dict:
    """Counts for the last 365 days per grade (with a capped flag) and the PSA 8 price.

    Rows must name the card's number (and no other promo code) and sit within a sane
    range of that grade's median price. n_* is the count; cap_* is True when the site's
    list stops inside the year, so the true count is at least n_*. p8 is the median of
    up to the 5 latest PSA 8 sales in the last year.
    """
    cutoff = ((today or date.today()) - timedelta(days=365)).isoformat()
    num, code = card_number(name)
    rec: dict = {}
    for key in ("raw", "g8", "g9", "p10"):
        rows = sales.get(key, [])
        if key == "raw":
            rec["cond"] = conditions([r for r in rows if matches(r[1], num, code)], cutoff)
        listed_cap = len(rows) >= 30 and min((r[0] for r in rows), default="9999") >= cutoff
        if key in _PSA:
            rows = [r for r in rows if _PSA[key].search(r[1])]
        rows = clean([r for r in rows if matches(r[1], num, code)], 4 if key == "raw" else 2.5)
        recent = [r for r in rows if r[0] >= cutoff]
        rec[f"n_{key}"] = len(recent)
        rec[f"cap_{key}"] = bool(listed_cap)
        if key == "g8":
            prices = [r[2] for r in sorted(recent, reverse=True)[:5] if r[2]]
            rec["p8"] = round(statistics.median(prices), 2) if prices else None
    return rec


def psa_grades(sales: dict, name: str = "", today: date | None = None) -> list:
    """Per PSA grade 1-9: [median of the 5 latest sales, sales count] over the last 365
    days, or None with no PSA sale of that grade. Half grades (PSA 1.5) are left out."""
    cutoff = ((today or date.today()) - timedelta(days=365)).isoformat()
    num, code = card_number(name)
    out = []
    for g, key in enumerate(GRADE_SECTIONS, 1):
        psa = re.compile(rf"\bPSA\s*{g}(?![.\d])", re.I)
        rows = clean([r for r in sales.get(key, []) if r[2] and psa.search(r[1]) and matches(r[1], num, code)], 2.5)
        recent = sorted((r for r in rows if r[0] >= cutoff), reverse=True)
        out.append([round(statistics.median(r[2] for r in recent[:5]), 2), len(recent)] if recent else None)
    return out


# Ungraded condition named in a listing title. "HP" next to a number is hit points.
_COND = {
    "nm": re.compile(r"\b(NM(?:[-/ ]?M(?:INT)?)?|near[- ]mint)\b", re.I),
    "lp": re.compile(r"\b(LP|lightly[- ]played|light(?:ly)?[- ]play(?:ed)?)\b", re.I),
    "mp": re.compile(r"\b(MP|moderately[- ]played|moderate[- ]play(?:ed)?)\b", re.I),
    "hp": re.compile(r"(?<!\d)(?<!\d )\b(HP|heavily[- ]played|heavy[- ]play(?:ed)?)\b(?!\s*\d)", re.I),
    "dmg": re.compile(r"\b(DMG|damaged|creased?|torn|water[- ]damage)\b", re.I),
}
CONDS = tuple(_COND)


def condition(title: str) -> str | None:
    """The one condition a raw listing title names; None for none or a mix ("NM-LP", "LP/MP")."""
    found = {k for k, rx in _COND.items() if rx.search(title)}
    if "nm" in found and re.search(r"\bNM[-/ ]?(LP|EX)\b", title, re.I):
        return None
    return found.pop() if len(found) == 1 else None


def conditions(rows: list, cutoff: str) -> dict:
    """{cond: [median price, sales]} from the last year's raw sales that name one condition."""
    by: dict = {}
    for d, title, price in rows:
        k = condition(title)
        if k and price and d >= cutoff:
            by.setdefault(k, []).append((d, title, price))
    out = {}
    for k in CONDS:
        got = [r[2] for r in clean(by.get(k, []), 3)]
        if got:
            out[k] = [round(statistics.median(got), 2), len(got)]
    return out


TCGS = ("pokemon", "onepiece", "lorcana", "yugioh", "magic", "dragonball", "digimon", "othertcg")


def wanted(cfg: dict, only: list[str] | None, min_graded: int, min_gem: float, min_p10: float,
           min_raw_tcg: float = 30):
    """(category, set, card) for every card worth a page fetch: enough graded, a decent
    gem rate and a PSA 10 price worth grading for, or a trading card game card worth
    min_raw_tcg ungraded (for LP/MP/HP/damaged prices)."""
    for key in cfg["categories"]:
        if only and key not in only:
            continue
        folder = SETS_DIR / key
        if not folder.exists():
            continue
        for fp in sorted(folder.glob("*.json")):
            if fp.name.startswith("_"):
                continue
            d = load_json(fp) or {}
            for c in d.get("cards", []):
                pop = c.get("pop") or [0] * 6
                grade = pop[5] >= min_graded and pop[4] / pop[5] >= min_gem and (c.get("psa10") or 0) >= min_p10
                cond = key in TCGS and (c.get("raw") or 0) >= min_raw_tcg
                if (grade or cond) and c.get("slug"):
                    yield key, d["set"], c


def run(cfg, only, max_minutes, refresh_days, min_graded, min_gem, min_p10, min_raw_tcg=30):
    f = pc.Fetcher(delay=cfg.get("delay_seconds", 1.5))
    deadline = time.monotonic() + max_minutes * 60
    store = {}
    todo = []
    for key, s, c in wanted(cfg, only, min_graded, min_gem, min_p10, min_raw_tcg):
        if key not in store:
            store[key] = load_json(SALES_DIR / f"{key}.json", {}) or {}
        old = store[key].get(str(c["id"]), {})
        # Records from before grade prices are due after cards never read.
        age = age_days(old.get("at")) if "psa" in old else (1e6 if "cond" in old else 1e9)
        todo.append((age, key, s, c))
    # Stalest first; among equals, the cards most likely to matter (gem rate x PSA 10 price).
    def worth(c):
        pop = c.get("pop") or [0] * 6
        return max((pop[4] / pop[5] if pop[5] else 0) * (c.get("psa10") or 0), c.get("raw") or 0)
    todo.sort(key=lambda t: (-t[0], -worth(t[3])))
    print(f"{len(todo)} cards qualify; {sum(1 for t in todo if t[0] >= refresh_days)} due")
    done = 0
    try:
        for age, key, s, c in todo:
            if age < refresh_days or time.monotonic() > deadline:
                break
            try:
                page = f.get(f"/game/{pc.urllib.parse.quote(s, safe='-&')}/{pc.urllib.parse.quote(c['slug'], safe='-&')}")
            except Exception as e:
                print(f"[{key}] {c['name']}: failed ({e})")
                continue
            if not page:
                continue
            sold = parse_sales(page)
            store[key][str(c["id"])] = {"at": now(), **summarize(sold, c.get("name") or ""),
                                      "psa": psa_grades(sold, c.get("name") or ""),
                                      "grades": parse_grades(page), "year": release_year(page)}
            done += 1
            if done % 100 == 0:
                print(f"{done} cards ({f.requests} requests)", flush=True)
                for k, v in store.items():
                    write_json(SALES_DIR / f"{k}.json", v, compact=True)
    finally:
        for k, v in store.items():
            write_json(SALES_DIR / f"{k}.json", v, compact=True)
    print(f"Updated sales for {done} cards.")


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--max-minutes", type=float, default=120)
    ap.add_argument("--refresh-days", type=float, default=14)
    ap.add_argument("--min-graded", type=int, default=50)
    ap.add_argument("--min-gem", type=float, default=0.3)
    ap.add_argument("--min-psa10", type=float, default=50)
    ap.add_argument("--min-raw-tcg", type=float, default=30)
    a = ap.parse_args(argv)
    cfg = json.loads(CONFIG.read_text())
    run(cfg, a.only, a.max_minutes, a.refresh_days, a.min_graded, a.min_gem, a.min_psa10, a.min_raw_tcg)


if __name__ == "__main__":
    main()
