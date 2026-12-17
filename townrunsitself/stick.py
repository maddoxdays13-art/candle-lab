"""Stick Figure Studio renderer: animated stick-figure skits with captions and per-character voices. Free: Pillow + ffmpeg."""
import math
import os
import random
import subprocess

from PIL import Image, ImageDraw

from .config import BRAND
from .render import _dur, _ff, _font, _wrap, tts

W, H, FPS, FIG, SS = 1080, 1920, 15, 560, 2      # canvas, frames/s, figure height px, supersampling
POSES = ("idle", "wave", "shock", "think", "point", "run", "laugh", "sad")
BGS = ("plain", "room", "street", "office", "space")
TINTS = [(255, 200, 195), (195, 220, 255), (200, 240, 210)]
FEET = int(H * 0.63)


def _pose(name, t, speaking):
    s = math.sin
    p = dict(arm_b=(-12 + 6 * s(2 * t), -8), arm_f=(12 - 6 * s(2 * t + 1), 8), leg_b=(-6, -3), leg_f=(6, 3),
             dy=-(0.012 * abs(s(9 * t)) if speaking else 0.0), head=(0.0, 0.0), mouth="smile", eyes="dot")
    if name == "wave":
        p["arm_f"] = (140, 165 + 30 * s(10 * t))
    elif name == "shock":
        p.update(arm_b=(-150, -170), arm_f=(150, 170), dy=-0.03 * abs(s(6 * t)), mouth="o", eyes="wide")
    elif name == "think":
        p.update(arm_f=(35, -150), mouth="flat")
    elif name == "point":
        p["arm_f"] = (90, 90)
    elif name == "run":
        l = 45 * s(10 * t)
        p.update(leg_f=(l, l - 35), leg_b=(-l, -l - 35), arm_f=(-l, -l + 50), arm_b=(l, l + 50),
                 dy=-0.02 * abs(s(10 * t)), mouth="open")
    elif name == "laugh":
        p.update(arm_b=(25, -70), arm_f=(25, -70), dy=-0.02 * abs(s(14 * t)), head=(0.008 * s(18 * t), 0.0),
                 mouth="open", eyes="closed")
    elif name == "sad":
        p.update(arm_b=(-4, -4), arm_f=(4, 4), head=(0.02, 0.035), mouth="sad")
    if speaking and name in ("idle", "wave", "point", "think", "sad") and s(14 * t) > 0:
        p["mouth"] = "open"
    return p


def _sprite(tint, pose, t, speaking, facing, ink):
    P = _pose(pose, t, speaking)
    s = FIG * SS
    Ws, Hs = int(1.3 * s), int(1.4 * s)
    img = Image.new("RGBA", (Ws, Hs), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    ox, oy = Ws / 2, 1.32 * s
    lw = max(4, int(0.032 * s))

    def pt(x, y):
        return (ox + facing * x * s, oy + (y + P["dy"]) * s)

    def limb(x, y, a1, l1, a2, l2):
        a1, a2 = math.radians(a1), math.radians(a2)
        p1 = (x + math.sin(a1) * l1, y + math.cos(a1) * l1)
        p2 = (p1[0] + math.sin(a2) * l2, p1[1] + math.cos(a2) * l2)
        d.line([pt(x, y), pt(*p1), pt(*p2)], fill=ink, width=lw, joint="curve")
        for q in ((x, y), p1, p2):
            cx, cy = pt(*q)
            d.ellipse([cx - lw / 2, cy - lw / 2, cx + lw / 2, cy + lw / 2], fill=ink)

    limb(0, -0.45, *P["leg_b"][:1], 0.225, P["leg_b"][1], 0.225)
    limb(0, -0.45, *P["leg_f"][:1], 0.225, P["leg_f"][1], 0.225)
    d.line([pt(0, -0.45), pt(0, -0.73)], fill=ink, width=lw)
    limb(0, -0.72, *P["arm_b"][:1], 0.15, P["arm_b"][1], 0.15)
    limb(0, -0.72, *P["arm_f"][:1], 0.15, P["arm_f"][1], 0.15)
    hx, hy = P["head"]
    d.line([pt(0, -0.73), pt(hx, -0.76 + hy)], fill=ink, width=lw)
    cx, cy = pt(hx, -0.87 + hy)
    R = 0.11 * s
    d.ellipse([cx - R, cy - R, cx + R, cy + R], fill=tint, outline=ink, width=lw)
    look = 0.015 * facing * s
    mw = max(3, lw // 2)
    for sx in (-1, 1):
        ex, ey = cx + sx * 0.04 * s + look, cy - 0.015 * s
        if P["eyes"] == "wide":
            r = 0.026 * s
            d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=(255, 255, 255), outline=ink, width=mw)
            d.ellipse([ex - r / 3, ey - r / 3, ex + r / 3, ey + r / 3], fill=ink)
        elif P["eyes"] == "closed":
            d.arc([ex - 0.022 * s, ey - 0.012 * s, ex + 0.022 * s, ey + 0.03 * s], 200, 340, fill=ink, width=mw)
        else:
            r = 0.013 * s
            d.ellipse([ex - r, ey - r, ex + r, ey + r], fill=ink)
    mx, my = cx + look, cy + 0.05 * s
    m = P["mouth"]
    if m == "open":
        d.ellipse([mx - 0.03 * s, my - 0.018 * s, mx + 0.03 * s, my + 0.035 * s], fill=ink)
    elif m == "o":
        d.ellipse([mx - 0.02 * s, my - 0.02 * s, mx + 0.02 * s, my + 0.025 * s], outline=ink, width=mw)
    elif m == "sad":
        d.arc([mx - 0.035 * s, my, mx + 0.035 * s, my + 0.05 * s], 200, 340, fill=ink, width=mw)
    elif m == "flat":
        d.line([mx - 0.03 * s, my + 0.01 * s, mx + 0.03 * s, my + 0.01 * s], fill=ink, width=mw)
    else:
        d.arc([mx - 0.04 * s, my - 0.04 * s, mx + 0.04 * s, my + 0.03 * s], 20, 160, fill=ink, width=mw)
    return img.reduce(SS), (ox / SS, oy / SS)


def _backdrop(bg):
    ink = (25, 25, 30)
    if bg == "space":
        img = Image.new("RGB", (W, H), (14, 14, 34))
        d, rng = ImageDraw.Draw(img), random.Random(7)
        for _ in range(140):
            x, y, r = rng.randrange(W), rng.randrange(H), rng.choice((1, 2, 2, 3))
            d.ellipse([x, y, x + r, y + r], fill=(235, 235, 255))
        return img, (240, 240, 250)
    img = Image.new("RGB", (W, H), (250, 246, 235))
    d = ImageDraw.Draw(img)
    if bg == "room":
        d.rectangle([690, 330, 990, 700], fill=(190, 225, 250), outline=ink, width=8)
        d.line([840, 330, 840, 700], fill=ink, width=6)
        d.line([690, 515, 990, 515], fill=ink, width=6)
        d.rectangle([0, FEET, W, H], fill=(224, 202, 172))
    elif bg == "street":
        d.rectangle([0, 0, W, FEET], fill=(200, 225, 245))
        for i, (x, h) in enumerate([(30, 520), (250, 380), (460, 600), (700, 450), (900, 340)]):
            d.rectangle([x, FEET - h, x + 190, FEET], fill=(150 + i * 8, 155 + i * 6, 170), outline=ink, width=5)
        d.rectangle([0, FEET, W, H], fill=(150, 150, 155))
    elif bg == "office":
        d.rectangle([0, 0, W, FEET], fill=(236, 238, 242))
        d.rectangle([90, 250, 560, 560], fill=(255, 255, 255), outline=ink, width=8)
        d.ellipse([780, 270, 960, 450], fill=(255, 255, 255), outline=ink, width=8)
        d.line([870, 360, 870, 305], fill=ink, width=7)
        d.line([870, 360, 910, 375], fill=ink, width=7)
        d.rectangle([0, FEET, W, H], fill=(203, 208, 218))
    else:
        d.rectangle([0, FEET, W, H], fill=(236, 231, 216))
    return img, ink


def _scene_base(text, bg):
    img, ink = _backdrop(bg)
    d = ImageDraw.Draw(img)
    f = _font(72 if len(text) < 60 else 60)
    lines = _wrap(d, text, f, W - 140)
    y = int(H * 0.77)
    for ln in lines:
        w = d.textlength(ln, font=f)
        d.text(((W - w) / 2, y), ln, font=f, fill=(255, 255, 255), stroke_width=7, stroke_fill=(0, 0, 0))
        y += 92
    d.text((60, 70), f"@{BRAND}", font=_font(38), fill=ink)
    return img, ink


def _positions(n):
    return {1: [0.5], 2: [0.27, 0.73], 3: [0.2, 0.5, 0.8]}[n]


def _clip(beat, chars, outdir, i):
    names = [c["name"] for c in chars]
    who = beat.get("who")
    wav, mp4 = os.path.join(outdir, f"b{i}.wav"), os.path.join(outdir, f"b{i}.mp4")
    voice = names.index(who) if who in names else 0
    has = tts(beat["say"], wav, voice)
    dur = max(2.0, (_dur(wav) + 0.45) if has else len(beat["say"].split()) / 2.6 + 0.5)
    base, ink = _scene_base(beat["say"], beat.get("bg", "plain"))
    xs = _positions(len(chars))
    audio = ["-i", wav, "-af", "apad"] if has else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
         "-i", "-", *audio, "-t", f"{dur:.2f}", "-c:v", "libx264", "-preset", "veryfast", "-pix_fmt", "yuv420p",
         "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", mp4],
        stdin=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        for f in range(int(dur * FPS)):
            t = f / FPS
            frame = base.copy()
            for k, c in enumerate(chars):
                speaking = c["name"] == who
                pose = beat.get("pose", "idle") if speaking else beat.get("react", "idle")
                if who not in names and k == 0:          # narrator beat (hook / call to action): first character waves
                    pose = "wave"
                spr, (ax, ay) = _sprite(TINTS[k % 3], pose if pose in POSES else "idle", t, speaking,
                                        1 if xs[k] < 0.5 or len(chars) == 1 else -1, ink)
                frame.paste(spr, (int(xs[k] * W - ax), int(FEET - ay)), spr)
            proc.stdin.write(frame.tobytes())
        proc.stdin.close()
        err = proc.stderr.read().decode()
        if proc.wait():
            raise RuntimeError(err[-400:])
    finally:
        if proc.poll() is None:
            proc.kill()
    return mp4, has


def render_stick(pkg, outdir):
    """pkg: hook, characters [{name}], skit [{who, say, pose, react, bg}], cta. Returns (mp4 path, has_voice)."""
    os.makedirs(outdir, exist_ok=True)
    chars = pkg["characters"][:3]
    skit = pkg["skit"]
    first_bg = skit[0].get("bg", "plain")
    beats = [{"who": None, "say": pkg["hook"], "bg": first_bg}] + skit + \
            [{"who": None, "say": pkg["cta"], "bg": skit[-1].get("bg", first_bg)}]
    clips, voiced = [], False
    bg = first_bg
    for i, b in enumerate(beats):
        bg = b.get("bg", bg)
        b = {**b, "bg": bg}
        mp4, has = _clip(b, chars, outdir, i)
        clips.append(mp4)
        voiced |= has
    lst = os.path.join(outdir, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    out = os.path.join(outdir, "video.mp4")
    _ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    for fn in os.listdir(outdir):
        if fn != "video.mp4":
            os.remove(os.path.join(outdir, fn))
    return out, voiced
