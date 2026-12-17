"""Build timeline.json (line + word timings) from script.json.
If vo/<id>.(wav|mp3|m4a|aiff|aif|caf) exists, that line's length comes from the real recording (word timings are spread by word length).
Otherwise the length is estimated. usage: python3 -I timing.py <ep_dir> [tail_seconds]"""
import json, os, re, subprocess, sys
d = sys.argv[1]; tail = float(sys.argv[2]) if len(sys.argv) > 2 else 6.0
S = json.load(open(os.path.join(d, 'script.json')))
def vo_file(i):
    for e in ('wav', 'mp3', 'm4a', 'aiff', 'aif', 'caf'):
        p = os.path.join(d, 'vo', f'{i}.{e}')
        if os.path.exists(p): return p
def real_len(p):
    o = subprocess.run(['afinfo', p], capture_output=True, text=True).stdout
    m = re.search(r'estimated duration: ([\d.]+)', o); return float(m.group(1)) if m else None
def est(w):  # seconds for one spoken word
    syl = max(1, len(re.findall(r'[aeiouy]+', w.lower())))
    return 0.11 + 0.085 * syl + (0.28 if re.search(r'[.?!]$', w) else 0.14 if re.search(r'[,:]$', w) else 0)
t = 0.0; out = []
for L in S['lines']:
    words = L['text'].split(); f = vo_file(L['id']); dur_est = sum(est(w) for w in words)
    dur = (real_len(f) if f else None) or dur_est; k = dur / dur_est
    start = t + L.get('gap', .3); cur = start; ws = []
    for w in words:
        e = est(w) * k; ws.append([w, round(cur, 3), round(cur + e - .03, 3)]); cur += e
    out.append({'id': L['id'], 'who': L['who'], 'text': L['text'], 'start': round(start, 3), 'end': round(cur, 3), 'words': ws, 'file': f, 'quote': bool(L.get('quote'))})
    t = cur
dur = round(t + tail, 2)
json.dump({'lines': out, 'dur': dur, 'title': S['title'], 'ep': S['ep'], 'narrator': S.get('narrator', 'ELI'), 'vote': S['vote'], 'vote_intro': S['vote_intro']}, open(os.path.join(d, 'timeline.json'), 'w'), indent=1)
print('lines', len(out), 'dur', dur, 'voiced', sum(1 for o in out if o['file']))
