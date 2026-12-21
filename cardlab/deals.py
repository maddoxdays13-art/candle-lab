"""Auction deal alerts: eBay auctions ending soon that are well below the card's comps.

    python -m cardlab.deals                 # one check (needs EBAY_CLIENT_ID / EBAY_CLIENT_SECRET)
    python -m cardlab.deals --dry-run       # print deals instead of sending notifications
    python -m cardlab.deals --title "1999 Pokemon Base Set Charizard 4/102 Holo PSA 8" --price 900

Every run reads the auctions ending in the next few hours from eBay's official Browse
API (free developer keys; 5,000 calls a day), matches each listing title to a card in
results/cards/sets (name, card number, set, 1st edition / reverse / shadowless, language), reads the
grade from the title, and compares the current bid plus shipping with that card's comp:

    PSA 10 -> PSA 10 price, PSA 9 -> PSA 9 price, PSA 1-8 -> median PSA sales of that grade,
    raw -> PriceCharting's ungraded price (the NM sale price only when the title says NM).

A listing is a deal when bid + shipping <= comp x (1 - discount) and the comp is at least
min_comp. Deals are sent once each to a phone through ntfy (https://ntfy.sh, free app):
set NTFY_TOPIC to a long random topic name and subscribe to it in the app.

Only titles that clearly name one card are used. BGS/CGC/SGC slabs, lots, proxies,
damaged or played cards and anything ambiguous are skipped.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import re
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

from .scrape import CONFIG, ROOT, SETS_DIR, load_json, pretty_set
from .sales import _COND, card_number

STATE = ROOT / "results" / "cards" / "deals_state.json"
EBAY = "https://api.ebay.com"
# eBay category: Toys & Hobbies > Collectible Card Games (all games, singles included).
CATEGORIES = ["183454", "183050"]  # eBay: CCG Individual Cards, Non-Sport Trading Card Singles

_WORD = re.compile(r"[a-z0-9]+")
STOP = {"the", "of", "and", "a", "to", "from", "on", "in", "card", "cards", "pokemon", "tcg", "holo",
        "rare", "promo", "promos", "foil", "set", "series"}
# Words that mean the listing isn't one clean copy of one card.
JUNK = re.compile(r"\b(lot|lots|bundle|proxy|custom|orica|fan ?art|replica|reprint|fake|digital|code card|"
                  r"online code|jumbo|oversize[d]?|empty|sleeve[s]?|binder|repack|mystery|choose|pick|"
                  r"you pick|x\s?[2-9]\b|[2-9]\s?x\b|set of|complete set|poor|read|see desc|"
                  r"candidate|potential|worthy|ready|possible|grade it|"
                  r"misprint|miscut|sealed|booster|booster box|etb|tin)\b", re.I)
GRADER = re.compile(r"\b(PSA|BGS|CGC|SGC|TAG|ACE|BECKETT|HGA|CSG|ARS|PCA)\s*(?:GEM\s*(?:MT|MINT)?\s*)?"
                    r"(10|[1-9](?:\.5)?)(?![.\d])", re.I)
VARIANTS = {"1st": re.compile(r"\b1st\b|first edition", re.I),
            "reverse": re.compile(r"\breverse\b|\brev holo\b", re.I),
            "shadowless": re.compile(r"\bshadowless\b", re.I),
            "staff": re.compile(r"\bstaff\b", re.I),
            "prerelease": re.compile(r"\bpre-?release\b", re.I)}
LANGS = {"jp": re.compile(r"\b(japanese|japan|jpn|jp)\b", re.I),
         "zh": re.compile(r"\b(chinese|china|simplified|traditional)\b", re.I),
         "kr": re.compile(r"\b(korean|korea|kor)\b", re.I)}
VARIANT_WORDS = {"1st", "edition", "first", "reverse", "holo", "rev", "shadowless", "staff", "prerelease", "pre", "release"}


def lang_of(text: str) -> str | None:
    """The language a title or set slug names: jp, zh, kr, or None for English."""
    found = [k for k, rx in LANGS.items() if rx.search(text.replace("-", " "))]
    return found[0] if len(found) == 1 else ("?" if found else None)


def words(s: str) -> set[str]:
    return set(_WORD.findall(s.lower()))


def number_keys(title: str) -> set[str]:
    """Card numbers a title names: '#4', '4/102', '004/102', 'SV107', 'OP01-016', 'SWSH050'."""
    t = title.upper()
    out = {m.lstrip("0") or "0" for m in re.findall(r"#\s*0*(\d+)", t)}
    out |= {a.lstrip("0") or "0" for a in re.findall(r"(?<![\d.])0*(\d{1,3})\s*/\s*(?:[A-Z]*\d{1,3}\b|[A-Z][A-Z-]*P\b)", t)}
    out |= set(re.findall(r"\b([A-Z]{1,5}\d{1,3}-\d{2,3})\b", t))
    out |= set(re.findall(r"\b((?:SV|TG|GG|RC|SWSH|SM|XY|BW|H)\d{1,3})\b", t))
    return out


class Index:
    """Cards with a comp worth alerting on, keyed by card number."""

    def __init__(self, min_comp: float):
        cfg = json.loads(CONFIG.read_text())
        self.by_num: dict[str, list[dict]] = {}
        sales = {}
        for key, c in cfg["categories"].items():
            sales[key] = load_json(ROOT / "results" / "cards" / "sales" / f"{key}.json", {}) or {}
            folder = SETS_DIR / key
            if not folder.exists():
                continue
            for fp in sorted(folder.glob("*.json")):
                if fp.name.startswith("_"):
                    continue
                d = load_json(fp) or {}
                set_name = pretty_set(d.get("set", ""), c.get("prefix", ""))
                for card in d.get("cards", []):
                    self._add(card, key, d.get("set", ""), set_name, sales[key].get(str(card.get("id"))), min_comp)

    def _add(self, card, cat, set_slug, set_name, sale, min_comp):
        comps = {"raw": card.get("raw"), 9: card.get("psa9"), 10: card.get("psa10")}
        if sale:
            for g, v in enumerate(sale.get("psa") or [], 1):
                if v and v[1] >= 2 and g not in (9, 10):
                    comps[g] = v[0]
            if sale.get("p8"):
                comps[8] = sale["p8"]
            nm = (sale.get("cond") or {}).get("nm")
            if nm and nm[1] >= 2:
                comps["nm"] = nm[0]
        if max((v or 0) for v in comps.values()) < min_comp:
            return
        name = card.get("name") or ""
        num, _ = card_number(name)
        if not num:
            return
        base = re.sub(r"\[.*?\]|#.*$", " ", name)
        variant = name.lower()
        rec = {"id": card.get("id"), "name": name, "cat": cat, "set": set_name, "slug": card.get("slug"), "set_slug": set_slug,
               # words in [brackets] (e.g. "Black Dot Error") must be in the title too
               "need": (words(base) | words(" ".join(re.findall(r"\[(.*?)\]", name))) - VARIANT_WORDS) - STOP,
               "set_words": words(set_name) - STOP - {"japanese", "chinese", "korean"},
               "lang": lang_of(set_slug), "variants": {k for k in VARIANTS if VARIANTS[k].search(variant)},
               "comps": {k: v for k, v in comps.items() if v}}
        if not rec["need"]:
            return
        key = num.lstrip("0") or "0" if num.isdigit() else num.upper()
        self.by_num.setdefault(key, []).append(rec)

    def match(self, title: str) -> dict | None:
        """The one card a title names, or None when unsure."""
        tw = words(title)
        lang = lang_of(title)
        tv = {k for k, rx in VARIANTS.items() if rx.search(title)}
        cands = []
        for n in number_keys(title):
            for r in self.by_num.get(n, []):
                if not r["need"] <= tw or r["lang"] != lang or r["variants"] != tv:
                    continue
                if r["set_words"]:
                    overlap = len(r["set_words"] & tw) / len(r["set_words"])
                else:  # a promo set with no name of its own: the title must say promo
                    overlap = 0.5 if tw & {"promo", "promos"} else 0
                cands.append((overlap, r))
        if not cands:
            return None
        # best set overlap first; then the most specific name ("Charizard [Black Dot Error]" over "Charizard")
        cands.sort(key=lambda c: (-c[0], -len(c[1]["need"])))
        best_ov, best = cands[0]
        if best_ov < 0.34:
            return None
        rivals = [r for ov, r in cands[1:] if ov >= best_ov - 1e-9 and len(r["need"]) == len(best["need"])
                  and r["id"] != best["id"]]
        if rivals:  # two cards fit equally well; only trust it if their prices agree
            ref = best["comps"].get(10) or best["comps"].get("raw") or 0
            for r in rivals:
                other = r["comps"].get(10) or r["comps"].get("raw") or 0
                if not ref or not other or abs(ref - other) / max(ref, other) > 0.2:
                    return None
        return best


def grade_of(title: str):
    """('PSA', 9) for a PSA 9 slab, ('raw', None) for an ungraded card, None for other slabs."""
    m = GRADER.search(title)
    if not m:
        return ("raw", None)
    co, g = m.group(1).upper(), float(m.group(2))
    if co != "PSA" or g != int(g):
        return None
    return ("PSA", int(g))


def comp_for(card: dict, grade, title: str = "") -> tuple[float | None, str]:
    co, g = grade
    c = card["comps"]
    if co == "PSA":
        return c.get(g), f"PSA {g}"
    # an ungraded listing only gets the (higher) near-mint price when it says NM
    if c.get("nm") and _COND["nm"].search(title):
        return c["nm"], "NM raw sales"
    if c.get("raw") and c.get("nm"):
        return min(c["raw"], c["nm"]), "raw average"
    return c.get("raw") or c.get("nm"), "raw average"


def check(index: Index, item: dict, min_comp: float, discount: float):
    """A deal dict for one eBay item summary, or None."""
    title = item.get("title") or ""
    if JUNK.search(title) or any(_COND[k].search(title) for k in ("lp", "mp", "hp", "dmg")):
        return None
    grade = grade_of(title)
    if not grade:
        return None
    card = index.match(title)
    if not card:
        return None
    comp, basis = comp_for(card, grade, title)
    if not comp or comp < min_comp:
        return None
    bid = float((item.get("currentBidPrice") or item.get("price") or {}).get("value") or 0)
    ship = min((float((o.get("shippingCost") or {}).get("value") or 0) for o in item.get("shippingOptions") or []), default=0.0)
    cost = bid + ship
    limit = comp * (1 - discount)
    if not bid or cost > limit:
        return None
    return {"id": item.get("itemId"), "title": title, "url": item.get("itemWebUrl"), "end": item.get("itemEndDate"),
            "bids": item.get("bidCount", 0), "bid": bid, "ship": ship, "comp": comp, "basis": basis,
            "card": card["name"], "set": card["set"], "max_bid": round(limit - ship, 2),
            "off": 1 - cost / comp}


# ------------------------------------------------------------------ eBay + notifications

def ebay_token(cid: str, secret: str) -> str:
    req = urllib.request.Request(f"{EBAY}/identity/v1/oauth2/token", method="POST",
                                 data=urllib.parse.urlencode({"grant_type": "client_credentials",
                                                              "scope": "https://api.ebay.com/oauth/api_scope"}).encode(),
                                 headers={"Authorization": "Basic " + base64.b64encode(f"{cid}:{secret}".encode()).decode(),
                                          "Content-Type": "application/x-www-form-urlencoded"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)["access_token"]


def ending_auctions(token: str, hours: float, max_pages: int):
    end = (datetime.now(timezone.utc) + timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%M:%SZ")
    calls = 0
    for cat in CATEGORIES:
        for page in range(max_pages):
            q = urllib.parse.urlencode({
                "category_ids": cat, "limit": 200, "offset": page * 200, "sort": "endingSoonest",
                "filter": f"buyingOptions:{{AUCTION}},itemEndDate:[..{end}],deliveryCountry:US,priceCurrency:USD"})
            req = urllib.request.Request(f"{EBAY}/buy/browse/v1/item_summary/search?{q}",
                                         headers={"Authorization": f"Bearer {token}", "X-EBAY-C-MARKETPLACE-ID": "EBAY_US"})
            try:
                with urllib.request.urlopen(req, timeout=30) as r:
                    data = json.load(r)
            except urllib.error.HTTPError as e:  # log the status only: never the token
                print(f"eBay search failed for category {cat}: HTTP {e.code}")
                break
            calls += 1
            items = data.get("itemSummaries") or []
            yield from items
            if len(items) < 200 or not data.get("next"):
                break
    print(f"{calls} eBay calls")


def notify(topic: str, d: dict) -> None:
    ends = datetime.strptime(d["end"][:19], "%Y-%m-%dT%H:%M:%S").replace(tzinfo=timezone.utc)
    mins = max(0, int((ends - datetime.now(timezone.utc)).total_seconds() // 60))
    body = (f"{d['title']}\n"
            f"Bid ${d['bid']:.2f} + ${d['ship']:.2f} ship ({d['bids']} bids), comp ${d['comp']:.2f} ({d['basis']}): "
            f"{d['off'] * 100:.0f}% under.\nBid up to ${d['max_bid']:.2f} to stay at your discount. Ends in {mins // 60}h {mins % 60}m.\n"
            f"Matched: {d['card']} · {d['set']}")
    req = urllib.request.Request(f"https://ntfy.sh/{topic}", data=body.encode(), method="POST",
                                 headers={"Title": f"{d['off'] * 100:.0f}% under comp: {d['card']}"[:200].encode("latin-1", "replace").decode("latin-1"),
                                          "Click": d["url"] or "", "Tags": "moneybag", "Priority": "high" if d["off"] >= 0.4 else "default"})
    urllib.request.urlopen(req, timeout=20).read()


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=3)
    ap.add_argument("--discount", type=float, default=0.25, help="0.25 = alert at 25%% or more under comp")
    ap.add_argument("--min-comp", type=float, default=20)
    ap.add_argument("--max-pages", type=int, default=20, help="per category, 200 listings per page")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--title", help="test one listing title")
    ap.add_argument("--price", type=float, default=0)
    ap.add_argument("--test-notify", action="store_true", help="send one sample notification to NTFY_TOPIC")
    a = ap.parse_args(argv)
    if a.test_notify:
        topic = os.environ.get("NTFY_TOPIC")
        if not topic:
            print("NTFY_TOPIC not set.")
            return
        end = (datetime.now(timezone.utc) + timedelta(hours=1, minutes=12)).strftime("%Y-%m-%dT%H:%M:%SZ")
        notify(topic, {"title": "TEST: alerts are working. This is a sample, not a real auction.", "url": "https://www.ebay.com",
                       "end": end, "bids": 3, "bid": 180.0, "ship": 5.0, "comp": 300.0, "basis": "PSA 9",
                       "card": "Sample Card #1", "set": "Test", "max_bid": 220.0, "off": 1 - 185 / 300})
        print("Test notification sent.")
        return
    t0 = time.time()
    index = Index(a.min_comp)
    print(f"{sum(map(len, index.by_num.values()))} cards with a comp of ${a.min_comp:.0f}+ ({time.time() - t0:.0f}s)")
    if a.title:
        card, grade = index.match(a.title), grade_of(a.title)
        print("grade:", grade, "| card:", card and f"{card['name']} · {card['set']}", "| comps:", card and card["comps"])
        print("deal:", check(index, {"title": a.title, "currentBidPrice": {"value": a.price}, "itemEndDate": "2099-01-01T00:00:00Z"},
                                 a.min_comp, a.discount))
        return
    cid, secret, topic = os.environ.get("EBAY_CLIENT_ID"), os.environ.get("EBAY_CLIENT_SECRET"), os.environ.get("NTFY_TOPIC")
    if not (cid and secret):
        print("EBAY_CLIENT_ID / EBAY_CLIENT_SECRET not set: nothing to check.")
        return
    state = load_json(STATE, {}) or {}
    now = time.time()
    state = {k: v for k, v in state.items() if now - v < 2 * 86400}
    seen = matched = 0
    deals = []
    for item in ending_auctions(ebay_token(cid, secret), a.hours, a.max_pages):
        seen += 1
        d = check(index, item, a.min_comp, a.discount)
        if d:
            matched += 1
            if d["id"] not in state:
                deals.append(d)
    deals.sort(key=lambda d: -d["off"])
    print(f"{seen} auctions ending within {a.hours:g}h, {matched} under comp, {len(deals)} new")
    for d in deals[:15]:
        print(f"  {d['off'] * 100:3.0f}% under  ${d['bid'] + d['ship']:.2f} vs ${d['comp']:.2f}  {d['card']} · {d['set']}")
        if topic and not a.dry_run:
            try:
                notify(topic, d)
                state[d["id"]] = now
            except Exception as e:
                print(f"  notify failed: {e}")
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(state))


if __name__ == "__main__":
    main()
