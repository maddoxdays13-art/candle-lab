"""Pure-python synth: moody music bed + SFX from cues.json + voice lines (if recorded) -> audio.wav (44.1k stereo 16-bit).
usage: python3 -I sfx.py <ep_dir>"""
import json, math, os, random, struct, subprocess, sys, wave
d = sys.argv[1]; SR = 44100
TL = json.load(open(os.path.join(d, 'timeline.json'))); CUES = json.load(open(os.path.join(d, 'cues.json')))
N = int(TL['dur'] * SR); buf = [0.0] * N; random.seed(7); TAU = 2 * math.pi
def add(t0, samples, g=1.0):
    i0 = int(t0 * SR)
    for i, v in enumerate(samples):
        j = i0 + i
        if 0 <= j < N: buf[j] += v * g
def env(n, a=.005, r=.3):
    return [min(1, i / max(1, a * SR)) * math.exp(-i / (r * SR)) for i in range(n)]
def noise(n): return [random.uniform(-1, 1) for _ in range(n)]
def lp(x, k):  # one-pole lowpass, k 0..1
    y = 0.0; o = []
    for v in x: y += k * (v - y); o.append(y)
    return o
def hp(x, k):
    y = 0.0; o = []
    for v in x: y += k * (v - y); o.append(v - y)
    return o
def sweep_noise(dur, k0, k1):
    n = int(dur * SR); y = 0.0; o = []
    for i in range(n):
        k = k0 + (k1 - k0) * i / n; y += k * (random.uniform(-1, 1) - y); o.append(y)
    return o
def tone(f, dur, shape='sine', f2=None, r=.25, a=.004):
    n = int(dur * SR); e = env(n, a, r); ph = 0.0; o = []
    for i in range(n):
        ff = f if f2 is None else f + (f2 - f) * i / n; ph += TAU * ff / SR
        v = math.sin(ph) if shape == 'sine' else (1 if math.sin(ph) > 0 else -1) * .5 if shape == 'sq' else ((ph / TAU) % 1) * 2 - 1
        o.append(v * e[i])
    return o
def sfx(kind):
    if kind == 'hit':
        n = int(.45 * SR); e = env(n, .001, .09); b = [v * e[i] for i, v in enumerate(lp(noise(n), .35))]; t = tone(70, .45, 'sine', 38, .12); return [b[i] * .9 + t[i] * 1.2 for i in range(n)]
    if kind == 'whoosh':
        w = sweep_noise(.55, .02, .5); n = len(w); return [v * math.sin(math.pi * i / n) ** 2 * 1.6 for i, v in enumerate(w)]
    if kind == 'zap':
        t = tone(180, .5, 'saw', 2400, .35, .01); n = len(t); return [v * .5 for v in t]
    if kind == 'chime':
        o = [0.0] * int(1.4 * SR)
        for f, g in ((880, 1), (1320, .6), (1760, .35), (2640, .15)):
            for i, v in enumerate(tone(f, 1.4, 'sine', None, .5)): o[i] += v * g * .35
        return o
    if kind == 'ping': return [v * .6 for v in tone(1500, .25, 'sine', None, .06)]
    if kind == 'horn':
        a = tone(311, .9, 'sq', 300, .6, .03); b = tone(392, .9, 'sq', 380, .6, .03); return [(a[i] + b[i]) * .35 for i in range(len(a))]
    if kind == 'truck':
        n = int(2.0 * SR); r = lp(noise(n), .03); e = [math.sin(math.pi * i / n) ** 2 for i in range(n)]; w = tone(55, 2.0, 'saw', 70, 5, .3); return [(r[i] * 9 + w[i] * .5) * e[i] * .8 for i in range(n)]
    if kind == 'drop': return [v * .8 for v in tone(900, 1.0, 'sine', 45, .45, .005)]
    if kind == 'scratch':
        n = int(.9 * SR); h = hp(noise(n), .2); return [v * (.5 + .5 * math.sin(i / SR * 38)) * math.sin(math.pi * i / n) * .45 for i, v in enumerate(h)]
    if kind == 'heart':
        o = [0.0] * int(.8 * SR)
        for off, g in ((0, 1), (.22, .7)):
            for i, v in enumerate(tone(58, .3, 'sine', 40, .1, .004)): o[int(off * SR) + i] += v * g * 1.3
        return o
    if kind == 'tick': return [v * .5 for v in hp(tone(1800, .03, 'sine', None, .008, .0005), .1)]
    if kind == 'bell':
        o = [0.0] * int(1.6 * SR)
        for k in range(8):
            for i, v in enumerate(tone(1750 if k % 2 else 1500, .22, 'sine', None, .12, .001)): o[int(k * .14 * SR) + i] += v * .5
        return o
    if kind == 'lullaby':
        notes = [(440, .55), (523, .55), (659, .9), (587, .55), (523, .55), (440, 1.1)]; o = []
        for f, dd in notes:
            o += [v * .5 + 0 for v in tone(f, dd + .2, 'sine', None, .6, .02)][: int((dd + .2) * SR)]
        return o
    return []
GAIN = {'bell': .5, 'lullaby': .16, 'hit': .8, 'whoosh': .5, 'zap': .45, 'chime': .5, 'ping': .5, 'horn': .45, 'truck': .55, 'drop': .55, 'scratch': .55, 'heart': .7, 'tick': .25}
cache = {}
for t, k in CUES:
    if k not in cache: cache[k] = sfx(k)
    add(t, cache[k], GAIN.get(k, .5))
# ---- music bed: A-minor pad + slow pulse + sparse plucks; ducks under voice
speak = [(l['start'] - .1, l['end'] + .2) for l in TL['lines']]
def duck(t): return .45 if any(a <= t <= b for a, b in speak) else 1.0
music = [0.0] * N; chords = [(110, 130.8, 164.8), (87.3, 130.8, 174.6), (98, 123.5, 146.8), (82.4, 123.5, 164.8)]
bar = 4.0
for i in range(N):
    t = i / SR; ch = chords[int(t / bar) % 4]; v = 0.0
    for f in ch: v += math.sin(TAU * f * t + 2 * math.sin(t * .5)) * .5 + math.sin(TAU * f * 1.004 * t) * .3
    music[i] = v * (.07 + .03 * math.sin(t * .8)) + math.sin(TAU * 41 * t) * .06 * (.5 + .5 * math.sin(TAU * t * 1.2)) ** 3
pen = [220, 261.6, 329.6, 392, 329.6, 261.6]; k = 0; t = 1.0
while t < TL['dur'] - 1:
    f = pen[k % 6] * (2 if (k // 6) % 2 else 1); p = tone(f, .9, 'sine', None, .35, .005); j0 = int(t * SR)
    for i, v in enumerate(p):
        if j0 + i < N: music[j0 + i] += v * .05
    k += 1; t += .5 if t > TL['dur'] - 9 else .75
fade = lambda t: min(1, t / 1.0) * min(1, (TL['dur'] - t) / 2.0)
for i in range(N): buf[i] += music[i] * duck(i / SR) * fade(i / SR) * 1.6
# ---- voices
nv = 0
for l in TL['lines']:
    f = l.get('file')
    if not f: continue
    tmp = f'/tmp/_vo_{l["id"]}.wav'; subprocess.run(['afconvert', '-f', 'WAVE', '-d', 'LEI16@44100', '-c', '1', f, tmp], check=True)
    w = wave.open(tmp); raw = w.readframes(w.getnframes()); sm = struct.unpack('<%dh' % (len(raw) // 2), raw); add(l['start'], [v / 32768 for v in sm], 1.0); nv += 1
peak = max(abs(v) for v in buf) or 1; g = min(1.0, .92 / peak)
w = wave.open(os.path.join(d, 'audio.wav'), 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes(b''.join(struct.pack('<hh', *(2 * [int(max(-1, min(1, v * g)) * 32767)])) for v in buf)); w.close()
print('audio.wav', round(TL['dur'], 1), 's, cues', len(CUES), 'voices', nv)
