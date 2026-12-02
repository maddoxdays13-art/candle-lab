"""Fetch and parse PriceCharting's free public pages (standard library only).

Three page types give everything the card app needs:

* ``/console/<set>``      one row per card: ungraded (raw), Grade 9 and PSA 10 prices
* ``/pop/set/<set>``      one row per card: graded population for grades 6-10 and the total
                          (PSA + CGC combined)
* ``/game/<set>/<card>``  one card: PSA-only population for grades 1-10 and monthly price history

Both set pages show 150 rows at a time; the next 150 come from POSTing ``cursor=150``.
"""
from __future__ import annotations

import html
import json
import random
import re
import time
import urllib.error
import urllib.parse
import urllib.request

BASE = "https://www.pricecharting.com"
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/124.0 Safari/537.36")
PAGE_ROWS = 150


class Fetcher:
    """Polite HTTP client: one request at a time, a pause between requests, retries with backoff."""

    def __init__(self, delay: float = 1.5, timeout: float = 30, retries: int = 4):
        self.delay, self.timeout, self.retries = delay, timeout, retries
        self._last = 0.0
        self.requests = 0

    def get(self, path: str, form: dict | None = None) -> str | None:
        """Return the page's HTML, or None for a 404."""
        url = path if path.startswith("http") else BASE + path
        data = urllib.parse.urlencode(form).encode() if form else None
        for attempt in range(self.retries + 1):
            wait = self.delay - (time.monotonic() - self._last)
            if wait > 0:
                time.sleep(wait)
            self._last = time.monotonic()
            self.requests += 1
            req = urllib.request.Request(url, data=data, headers={
                "User-Agent": UA, "Accept": "text/html", "Accept-Language": "en-US,en;q=0.9"})
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as r:
                    return r.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    return None
                if attempt == self.retries or e.code not in (429, 500, 502, 503, 504):
                    raise
            except (urllib.error.URLError, TimeoutError, ConnectionError):
                if attempt == self.retries:
                    raise
            time.sleep((2 ** attempt) * 5 + random.random() * 3)
        return None


# ------------------------------------------------------------------ parsing helpers

_ROW = re.compile(r'<tr id="product-(\d+)"[^>]*>(.*?)</tr>', re.S)
_TITLE = re.compile(r'<td class="title"[^>]*>\s*<a href="/(?:game|pop/item)/([^/"]+)/([^"]+)">(.*?)</a>', re.S)
_PRICE = re.compile(r'<td class="price numeric (used|cib|new)_price">\s*(?:<span class="js-price">\s*([^<]*)</span>)?', re.S)
_POP = re.compile(r'<td class="pop-value"[^>]*>\s*([\d,\-]*)\s*</td>', re.S)
_IMG = re.compile(r'<img class="photo"[^>]*src="https://storage\.googleapis\.com/images\.pricecharting\.com/([^/"]+)/')
_NEXT_FORM = re.compile(r'<form method="POST" action="" class="next_page[^"]*">(.*?)</form>', re.S)
_HIDDEN = re.compile(r'<input type="hidden" name="([^"]+)" value="([^"]*)"')


def money(s: str | None) -> float | None:
    """'$1,234.50' -> 1234.5; blanks and dashes -> None."""
    if not s:
        return None
    s = s.strip().replace("$", "").replace(",", "")
    try:
        v = float(s)
    except ValueError:
        return None
    return v if v > 0 else None


def count(s: str) -> int:
    s = s.strip().replace(",", "")
    return int(s) if s.isdigit() else 0


def clean_text(s: str) -> str:
    return html.unescape(re.sub(r"<[^>]+>", "", s)).strip()


def next_form(page: str) -> dict | None:
    """Hidden fields of the "more results" form (includes the cursor), or None on the last page."""
    m = _NEXT_FORM.search(page)
    if not m:
        return None
    form = {k: html.unescape(v) for k, v in _HIDDEN.findall(m.group(1))}
    return form if "cursor" in form else None


def parse_price_rows(page: str) -> dict[int, dict]:
    """Rows of /console/<set>: {product_id: {slug, name, img, raw, psa9, psa10}}."""
    out = {}
    for pid, body in _ROW.findall(page):
        t = _TITLE.search(body)
        if not t:
            continue
        prices = {k: money(v) for k, v in _PRICE.findall(body)}
        img = _IMG.search(body)
        out[int(pid)] = {
            "slug": t.group(2),
            "name": clean_text(t.group(3)),
            "img": img.group(1) if img else None,
            "raw": prices.get("used"),
            "psa9": prices.get("cib"),
            "psa10": prices.get("new"),
        }
    return out


def parse_pop_rows(page: str) -> dict[int, dict]:
    """Rows of /pop/set/<set>: {product_id: {slug, name, pop: [g6, g7, g8, g9, g10, total]}}."""
    out = {}
    for pid, body in _ROW.findall(page):
        t = _TITLE.search(body)
        vals = [count(v) for v in _POP.findall(body)]
        if not t or len(vals) != 6:
            continue
        out[int(pid)] = {"slug": t.group(2), "name": clean_text(t.group(3)), "pop": vals}
    return out


def parse_set_list(page: str, prefix: str = "") -> list[str]:
    """Set slugs linked from a /category/<name> page (the "all sets" box, not the site menu)."""
    i = page.find('class="home-box all"')
    if i >= 0:
        page = page[i:]
    slugs = re.findall(r'href="/console/([^"?#]+)"', page)
    seen, out = set(), []
    for s in slugs:
        s = html.unescape(urllib.parse.unquote(s))
        if s not in seen and s.startswith(prefix):
            seen.add(s)
            out.append(s)
    return out


def parse_card_page(page: str) -> dict:
    """A single card page: PSA-only pop (grades 1-10), CGC pop, and monthly price history.

    History is {series: [[ms_timestamp, cents], ...]}. On card pages the series are
    used=ungraded, cib=Grade 7, new=Grade 8, graded=Grade 9, boxonly=Grade 9.5, manualonly=PSA 10.
    """
    out: dict = {}
    m = re.search(r"VGPC\.pop_data\s*=\s*(\{.*?\});", page)
    if m:
        try:
            out["pop"] = json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    m = re.search(r"VGPC\.chart_data\s*=\s*(\{.*?\});", page, re.S)
    if m:
        try:
            out["history"] = json.loads(m.group(1))
        except json.JSONDecodeError:
            pass
    return out


# ------------------------------------------------------------------ fetchers

def _paged(f: Fetcher, path: str, parse, max_pages: int = 60) -> dict[int, dict]:
    rows: dict[int, dict] = {}
    page = f.get(path)
    for _ in range(max_pages):
        if page is None:
            break
        got = parse(page)
        new = {k: v for k, v in got.items() if k not in rows}
        rows.update(new)
        form = next_form(page)
        if not new or form is None or len(got) < PAGE_ROWS:
            break
        page = f.get(path, form)
    return rows


def fetch_set(f: Fetcher, set_slug: str) -> list[dict]:
    """Every card in a set with prices and population merged by product id."""
    q = urllib.parse.quote(set_slug, safe="-&'")
    prices = _paged(f, f"/console/{q}", parse_price_rows)
    pops = _paged(f, f"/pop/set/{q}", parse_pop_rows)
    cards = []
    for pid in prices.keys() | pops.keys():
        p, pop = prices.get(pid, {}), pops.get(pid, {})
        cards.append({
            "id": pid,
            "slug": p.get("slug") or pop.get("slug"),
            "name": p.get("name") or pop.get("name"),
            "img": p.get("img"),
            "raw": p.get("raw"), "psa9": p.get("psa9"), "psa10": p.get("psa10"),
            "pop": pop.get("pop"),
        })
    cards.sort(key=lambda c: c["id"])
    return cards


def fetch_set_list(f: Fetcher, category: str, prefix: str = "") -> list[str]:
    page = f.get(f"/category/{category}")
    return parse_set_list(page or "", prefix)


def parse_sitemap_sets(xml: str) -> list[str]:
    """Every /console/<set> slug in the sitemap (category pages stop at 300 sets)."""
    found = re.findall(r"<loc>https?://www\.pricecharting\.com/console/([^<?#]+)</loc>", xml)
    return sorted({html.unescape(urllib.parse.unquote(s)) for s in found})
