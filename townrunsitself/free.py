"""Free mode: no LLM calls. `brief` writes today's assignment, Claude Code (your plan) writes the packages,
`ingest` checks them (rule-based QA), renders free media and queues them for human approval."""
import json
import os
import re

from .config import BRAND, DISTRICTS, PLATFORMS
from .render import render_carousel, render_video
from .stick import BGS, POSES, render_stick

FORMATS = {"memes": "carousel"}                      # everything else is a vertical video
PLATFORMS_BY_FORMAT = {"video": PLATFORMS, "carousel": ("instagram", "tiktok")}
BANNED = ["guaranteed", "make money fast", "get rich", "doctors hate", "you won't believe", "miracle cure"]
SCHEMA = {
    "district": "one of: " + ", ".join(DISTRICTS),
    "idea": "one sentence",
    "hook": "first line, spoken/shown in the first 2 seconds (max 14 words)",
    "scenes": "list of 3-6 short narration lines (video) or 2-8 slide texts (carousel)",
    "cta": "last line, e.g. follow for tomorrow",
    "title": "10-100 chars",
    "caption": "1-3 sentences",
    "hashtags": "3-8 tags starting with #",
    "sources": "list of source names/URLs (REQUIRED for news; use for any factual claim)",
    "characters": "sticks only: 1-3 objects like {\"name\": \"Alex\"}",
    "skit": "sticks only (replaces scenes): 3-12 beats {who: character name, say: <=25 words, pose: " + "/".join(POSES) + ", react: pose for the others, bg: " + "/".join(BGS) + "}",
}


def brief(town):
    day = town.day_number()
    best = town.s.q("SELECT district, SUM(v) v FROM (SELECT p.district, COALESCE((SELECT views FROM metrics m WHERE m.post_id=p.id "
                    "ORDER BY id DESC LIMIT 1),0) v FROM posts p) GROUP BY district ORDER BY v DESC LIMIT 1")
    note = f" Best district so far: {DISTRICTS[best[0]['district']]['name']}." if best and best[0]["v"] else ""
    out = {"day": day, "brand": BRAND, "schema": SCHEMA, "districts": []}
    out["directive"] = (f"Day {day}. One original, accurate piece per district. Hook in 2 seconds. No unverified claims.{note}")
    for k, d in DISTRICTS.items():
        titles = [r["title"] for r in town.s.q("SELECT DISTINCT title FROM posts WHERE district=? ORDER BY id DESC LIMIT 15", (k,))]
        out["districts"].append(dict(district=k, name=d["name"], brief=d["brief"], format=FORMATS.get(k, "video"),
                                     avoid_repeating=titles))
    return out


def qa_check(pkg, recent_titles=()):
    """Rule-based QA. Returns (score 0-10, notes). Score >= 7 passes."""
    score, notes = 10.0, []
    fmt = FORMATS.get(pkg.get("district"), "video")
    skit = pkg.get("skit") or []
    scenes = pkg.get("scenes") or [b.get("say", "") for b in skit]
    text = " ".join([pkg.get("hook", "")] + scenes + [pkg.get("cta", ""), pkg.get("caption", "")]).lower()

    def hit(pen, note):
        nonlocal score
        score -= pen
        notes.append(note)
    if pkg.get("district") not in DISTRICTS:
        return 0.0, ["unknown district"]
    if len(pkg.get("hook", "").split()) > 14 or not pkg.get("hook"):
        hit(2, "hook missing or over 14 words")
    n = len(scenes)
    if pkg.get("district") == "sticks":
        names = [c.get("name") for c in pkg.get("characters") or []]
        if not 1 <= len(names) <= 3 or not all(names):
            hit(4, "sticks needs 1-3 named characters")
        if not 3 <= len(skit) <= 12:
            hit(3, "sticks needs 3-12 skit beats")
        for b in skit:
            if b.get("who") not in names or len(b.get("say", "").split()) > 25 or not b.get("say"):
                hit(2, "each beat needs a known 'who' and a 'say' of at most 25 words")
                break
        if any(b.get("pose", "idle") not in POSES or b.get("react", "idle") not in POSES or b.get("bg", "plain") not in BGS for b in skit):
            hit(1, "unknown pose or bg")
    elif fmt == "video" and not 3 <= n <= 6:
        hit(2, "video needs 3-6 scenes")
    if fmt == "carousel" and not 2 <= n <= 8:
        hit(2, "carousel needs 2-8 slides")
    words = len((pkg.get("hook", "") + " " + " ".join(scenes) + " " + pkg.get("cta", "")).split())
    if fmt == "video" and not 35 <= words <= (190 if pkg.get("district") == "sticks" else 170):
        hit(2, f"script is {words} words, want 35-170 (about 15-60 s)")
    if not 10 <= len(pkg.get("title", "")) <= 100:
        hit(1, "title must be 10-100 chars")
    if not 3 <= len(pkg.get("hashtags") or []) <= 8 or not all(h.startswith("#") for h in pkg.get("hashtags") or []):
        hit(1, "need 3-8 hashtags starting with #")
    if any(b in text for b in BANNED):
        hit(4, "contains hype/misleading phrasing")
    if pkg.get("district") == "news" and not pkg.get("sources"):
        hit(5, "news requires sources")
    if pkg.get("title", "").strip().lower() in {t.strip().lower() for t in recent_titles}:
        hit(5, "duplicate of a recent title")
    return max(score, 0.0), notes or ["clean"]


def _caption(pkg, platform):
    tags = pkg["hashtags"][: {"youtube": 3, "tiktok": 4, "instagram": 8}[platform]]
    return f"{pkg['caption'].strip()}\n\nMade by the AI agents of {BRAND}.\n{' '.join(tags)}"


def ingest(town, packages, render=True):
    """Validate, render and queue packages. Returns list of result dicts."""
    results = []
    for pkg in packages:
        d = pkg.get("district")
        recent = [r["title"] for r in town.s.q("SELECT title FROM posts WHERE district=?", (d,))]
        score, notes = qa_check(pkg, recent)
        if d not in DISTRICTS:
            results.append(dict(district=d, ok=False, score=score, notes=notes))
            continue
        if d == "sticks" and not pkg.get("scenes"):
            pkg = {**pkg, "scenes": [b["say"] for b in pkg.get("skit", [])]}
        names = {r: town._agent(d, r).name for r in ("researcher", "writer", "producer", "editor", "qa")}
        script = "\n".join([pkg.get("hook", "")] + pkg.get("scenes", []) + [pkg.get("cta", "")])
        send = lambda a, b, kind, text: town.bus.send(names[a], names[b] if b in names else b, d, kind, text)
        send("researcher", "writer", "idea", pkg.get("idea", ""))
        send("writer", "producer", "script", script)
        fmt = FORMATS.get(d, "video")
        send("producer", "editor", "spec", f"{fmt}, {len(pkg.get('scenes', []))} scenes, free renderer"
             + (f", sources: {', '.join(pkg['sources'])}" if pkg.get("sources") else ""))
        send("editor", "qa", "package", f"{pkg.get('title', '')}\n{pkg.get('caption', '')}")
        for r in ("researcher", "writer", "producer", "editor", "qa"):
            town._set(town._agent(d, r), "idle", {"researcher": pkg.get("idea", ""), "writer": pkg.get("hook", ""),
                                                  "producer": f"{fmt} render", "editor": pkg.get("title", ""),
                                                  "qa": f"score {score:g}"}[r])
        if score < 7:
            send("qa", "writer", "reject", f"Rejected ({score:g}/10): " + "; ".join(notes))
            results.append(dict(district=d, ok=False, score=score, notes=notes))
            continue
        send("qa", "Postmaster", "approve", f"QA passed ({score:g}/10): " + "; ".join(notes))
        media = []
        if render:
            stem = os.path.join(town.cfg.out_dir, "media", f"day{town.day_number()}-{d}-{re.sub(r'[^a-z0-9]+', '-', pkg['title'].lower())[:30]}")
            texts = [pkg["hook"]] + pkg["scenes"] + [pkg["cta"]]
            if d == "sticks":
                path, voiced = render_stick(pkg, stem)
                media = [path]
            elif fmt == "video":
                path, voiced = render_video(texts, d, stem)
                media = [path]
            else:
                media = render_carousel(texts, d, stem)
        ids = []
        for p in PLATFORMS_BY_FORMAT[fmt]:
            ids.append(town.pub.submit(d, p, pkg["title"], _caption(pkg, p), script,
                                       json.dumps({"format": fmt, "media": media, "sources": pkg.get("sources", [])}), score))
        waiting = "waiting for your approval" if town.cfg.require_approval else "approved"
        town.bus.send("Postmaster", "Mayor Nova", d, "queued", f"Queued '{pkg['title']}' for {len(ids)} platform(s), {waiting}.")
        results.append(dict(district=d, ok=True, score=score, notes=notes, post_ids=ids, media=media))
    return results


def report(town):
    """Weekly scorecard: what was made, posted, and how it did, per district."""
    rows = []
    for k, d in DISTRICTS.items():
        r = town.s.one(
            "SELECT COUNT(*) made, SUM(status='published') posted, SUM(status='rejected') rejected, AVG(qa_score) qa FROM posts WHERE district=?", (k,))
        m = town.s.one(
            "SELECT COALESCE(SUM(v),0) views, COALESCE(SUM(l),0) likes, COALESCE(SUM(c),0) comments FROM ("
            "SELECT (SELECT views FROM metrics WHERE post_id=p.id ORDER BY id DESC LIMIT 1) v,"
            "(SELECT likes FROM metrics WHERE post_id=p.id ORDER BY id DESC LIMIT 1) l,"
            "(SELECT comments FROM metrics WHERE post_id=p.id ORDER BY id DESC LIMIT 1) c FROM posts p WHERE p.district=? AND p.status='published')", (k,))
        posted = r["posted"] or 0
        rows.append(dict(district=k, name=d["name"], made=r["made"], posted=posted, rejected=r["rejected"] or 0,
                         qa=round(r["qa"] or 0, 1), views=m["views"], likes=m["likes"], comments=m["comments"],
                         views_per_post=round(m["views"] / posted, 1) if posted else 0))
    return rows
