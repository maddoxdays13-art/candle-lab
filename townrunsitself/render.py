"""Free media renderer: Pillow draws the cards, espeak-ng (if installed) speaks them, ffmpeg stitches the video."""
import os
import shutil
import subprocess
import wave

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from .config import BRAND

PALETTES = {  # (top colour, bottom colour, accent)
    "townlog": ((20, 28, 52), (60, 40, 110), (255, 211, 107)),
    "explainers": ((10, 40, 60), (20, 90, 110), (130, 240, 220)),
    "memes": ((70, 20, 60), (150, 50, 90), (255, 220, 120)),
    "stories": ((25, 20, 40), (70, 30, 50), (255, 160, 120)),
    "news": ((15, 20, 30), (40, 60, 90), (255, 120, 100)),
}
FONTS = ["/System/Library/Fonts/Supplemental/Arial Bold.ttf", "/Library/Fonts/Arial Bold.ttf",
         "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf"]


def _font(size):
    for f in FONTS:
        if os.path.exists(f):
            return ImageFont.truetype(f, size)
    try:
        return ImageFont.load_default(size)      # Pillow >= 10.1: scalable built-in font
    except TypeError:
        return ImageFont.load_default()


def _wrap(draw, text, font, width):
    lines, cur = [], ""
    for w in text.split():
        t = (cur + " " + w).strip()
        if draw.textlength(t, font=font) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def card(text, district, idx, total, size):
    W, H = size
    top, bot, accent = PALETTES.get(district, PALETTES["townlog"])
    t = np.linspace(0, 1, H)[:, None, None]
    grad = np.array(top)[None, None, :] + (np.array(bot) - np.array(top))[None, None, :] * t
    img = Image.fromarray(np.repeat(grad, W, axis=1).astype("uint8"))
    d = ImageDraw.Draw(img)
    fs = 84 if len(text) < 90 else 68 if len(text) < 170 else 56
    font = _font(fs)
    lines = _wrap(d, text, font, W - 160)
    lh = int(fs * 1.3)
    y = (H - lh * len(lines)) // 2
    for ln in lines:
        w = d.textlength(ln, font=font)
        d.text(((W - w) / 2 + 3, y + 3), ln, font=font, fill=(0, 0, 0))
        d.text(((W - w) / 2, y), ln, font=font, fill=(255, 255, 255))
        y += lh
    d.rectangle([80, H - 150, 80 + (W - 160) * (idx + 1) / total, H - 140], fill=accent)   # progress bar
    small = _font(40)
    d.text((80, 90), f"@{BRAND}", font=small, fill=accent)
    d.text((80, H - 110), "made by AI agents", font=_font(34), fill=(200, 205, 220))
    return img


MAC_VOICES = ("Samantha", "Alex", "Daniel")
ESPEAK_VOICES = ("en-us", "en-us+m3", "en-us+f3")


def tts(text, path, voice=0):
    say = shutil.which("say")          # macOS built-in voice: free and much better than espeak
    if say:
        aiff = path[:-4] + ".aiff"
        for v in (["-v", MAC_VOICES[voice % 3]], []):      # fall back to the default voice if that one is missing
            if subprocess.run([say, *v, "-o", aiff, text], capture_output=True).returncode == 0 and os.path.exists(aiff):
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", aiff, "-ar", "44100", path], capture_output=True)
                os.remove(aiff)
                if os.path.exists(path):
                    return True
                break
    exe = shutil.which("espeak-ng") or shutil.which("espeak")
    if not exe:
        return False
    r = subprocess.run([exe, "-v", ESPEAK_VOICES[voice % 3], "-s", "160", "-w", path, text], capture_output=True)
    return r.returncode == 0 and os.path.exists(path)


def _dur(wav):
    with wave.open(wav) as w:
        return w.getnframes() / w.getframerate()


def _ff(*args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-400:])


def render_video(texts, district, outdir):
    """texts: narration lines. Returns (mp4 path, has_voice)."""
    os.makedirs(outdir, exist_ok=True)
    clips, voiced = [], False
    for i, t in enumerate(texts):
        png, wav, mp4 = (os.path.join(outdir, f"s{i}.{e}") for e in ("png", "wav", "mp4"))
        card(t, district, i, len(texts), (1080, 1920)).save(png)
        has = tts(t, wav)
        voiced |= has
        dur = (_dur(wav) + 0.5) if has else max(2.5, len(t.split()) / 2.6)
        dur = max(dur, 2.0)
        audio = ["-i", wav, "-af", "apad"] if has else ["-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo"]
        _ff("-loop", "1", "-framerate", "30", "-i", png, *audio, "-t", f"{dur:.2f}", "-c:v", "libx264",
            "-tune", "stillimage", "-pix_fmt", "yuv420p", "-r", "30", "-c:a", "aac", "-ar", "44100", "-ac", "2", mp4)
        clips.append(mp4)
    lst = os.path.join(outdir, "list.txt")
    with open(lst, "w") as f:
        f.writelines(f"file '{os.path.abspath(c)}'\n" for c in clips)
    out = os.path.join(outdir, "video.mp4")
    _ff("-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out)
    for fn in os.listdir(outdir):                # keep only the final file
        if fn != "video.mp4":
            os.remove(os.path.join(outdir, fn))
    return out, voiced


def render_carousel(texts, district, outdir):
    os.makedirs(outdir, exist_ok=True)
    paths = []
    for i, t in enumerate(texts):
        p = os.path.join(outdir, f"slide{i + 1}.png")
        card(t, district, i, len(texts), (1080, 1350)).save(p)
        paths.append(p)
    return paths
