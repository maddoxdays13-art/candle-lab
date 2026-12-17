/* Timer Kid engine: timeline, lip-sync, camera, FX, captions, popups. Needs lib.js first. */
const clamp01 = clamp;
let TL = { lines: [], dur: 30 }, KICKS = [], CUES = [], SHOTS = [];
window.CUES = CUES;
window.setTimeline = tl => { TL = tl; window.DUR = tl.dur; };
const lineStart = id => TL.lines.find(l => l.id === id).start;
const lineEnd = id => TL.lines.find(l => l.id === id).end;
const wordT = (id, n) => TL.lines.find(l => l.id === id).words[n][1];   // start of n-th word in a line

/* lip-sync: mouth opens on each word, flaps with syllable-ish rhythm. who: 'ELI' | 'DAD' ... */
function talk(who, t) {
  for (const l of TL.lines) {
    if (l.who !== who || t < l.start || t > l.end) continue;
    for (const [w, a, b] of l.words) if (t >= a && t <= b) { const k = (t - a) * Math.max(2, w.replace(/[^aeiouy]/gi, '').length) / Math.max(.12, b - a); return .35 + .65 * Math.abs(Math.sin(k * Math.PI)); }
    return 0;
  }
  return 0;
}
const speaking = t => { const l = TL.lines.find(l => t >= l.start && t <= l.end); return l ? l.who : null; };

/* ---- camera: screen = (world - c) * z around the screen anchor; layers get parallax p (1 = locked to the camera) ---- */
function kickOff(t) { let ox = 0, oy = 0; for (const b of KICKS) { const d = t - b; if (d >= 0 && d < .13) { const a = 1 - d / .13, sgn = Math.round(d * 30) % 2 ? -1 : 1; ox += sgn * 16 * a; oy += sgn * 9 * a; } } return [ox, oy]; }
let CAM = { cx: 600, cy: 520, z: 1, sy: 480 };
function camera(t, c0, c1, a, b) { // c = [cx, cy, z]; eased move between two cam keys over [a,b]
  const k = eio(prog(t, a, b));
  CAM = { cx: c0[0] + (c1[0] - c0[0]) * k, cy: c0[1] + (c1[1] - c0[1]) * k, z: c0[2] + (c1[2] - c0[2]) * k, sy: 480 };
  // handheld drift so nothing is ever perfectly still
  CAM.cx += Math.sin(t * .9) * 5; CAM.cy += Math.cos(t * 1.3) * 3;
}
function beginWorld(p = 1) {
  const ks = kickOff(curT), cx = 600 + (CAM.cx - 600) * p, cy = 520 + (CAM.cy - 520) * p, z = 1 + (CAM.z - 1) * (p * .5 + .5);
  ctx.save(); ctx.translate(W / 2 + ks[0], CAM.sy + ks[1]); ctx.scale(z, z); ctx.translate(-cx, -cy);
}
const endWorld = () => ctx.restore();
const layer = (p, fn) => { beginWorld(p); fn(); endWorld(); };
const toScreen = (x, y) => [(x - CAM.cx) * CAM.z + W / 2, (y - CAM.cy) * CAM.z + CAM.sy];

/* ---- glow / light helpers ---- */
function glow(x, y, r, col, a = 1) { const g = ctx.createRadialGradient(x, y, 0, x, y, r); g.addColorStop(0, col.replace('A', a)); g.addColorStop(1, col.replace('A', 0)); ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = g; ctx.fillRect(x - r, y - r, r * 2, r * 2); ctx.restore(); }
function vgrad(x, y, w, h, stops) { const g = ctx.createLinearGradient(0, y, 0, y + h); stops.forEach(([o, c]) => g.addColorStop(o, c)); ctx.fillStyle = g; ctx.fillRect(x, y, w, h); }
function tint(col, a) { ctx.fillStyle = col.replace('A', a); ctx.fillRect(0, 0, W, H); }
function vignette(a = .55) { const g = ctx.createRadialGradient(W / 2, H / 2, 200, W / 2, H / 2, 640); g.addColorStop(0, 'rgba(0,0,0,0)'); g.addColorStop(1, `rgba(4,2,12,${a})`); ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); }
function grade(col, a) { ctx.save(); ctx.globalCompositeOperation = 'multiply'; ctx.fillStyle = col; ctx.globalAlpha = a; ctx.fillRect(0, 0, W, H); ctx.restore(); }

/* ---- 3D extruded yellow text ---- */
function ext3d(s, x, y, size, k) {
  if (k <= 0) return; const sc = back(clamp(k)); ctx.save(); ctx.translate(x, y); ctx.scale(sc, sc); ctx.rotate(-.05);
  ctx.font = `900 ${size}px ${FONT}`;
  for (let i = 18; i > 0; i--) txt(s, i * .8, i * 1.1, size, i > 12 ? '#6e4d00' : '#a87b00', 'center', ['#2a1d00', 6]);
  txt(s, 0, 0, size, '#ffd23f', 'center', ['#2a1d00', 8]);
  ctx.globalAlpha = .55; txt(s, -2, -3, size, '#fff3b0', 'center'); ctx.restore();
}
/* ---- speed lines ---- */
function speed(t) {
  for (const b of KICKS) { const d = t - b; if (d < 0 || d > .3) continue; const a = 1 - d / .3; ctx.save(); ctx.translate(W / 2, 480); ctx.strokeStyle = `rgba(255,255,255,${.55 * a})`; ctx.lineCap = 'round';
    for (let i = 0; i < 34; i++) { const an = i / 34 * 6.2832 + (i % 3) * .05, r0 = 230 + (i * 37 % 90) + d * 400, r1 = r0 + 160 + (i * 53 % 120); ctx.lineWidth = 2 + (i % 4); ctx.beginPath(); ctx.moveTo(Math.cos(an) * r0, Math.sin(an) * r0 * 1.5); ctx.lineTo(Math.cos(an) * r1, Math.sin(an) * r1 * 1.5); ctx.stroke(); } ctx.restore(); }
}
/* ---- item popups: stacked below the quote area, never over timer pills (pills sit in the middle band) ---- */
let ITEMS = [];
function items(t) {
  ITEMS.forEach(([a, b, n, sub, c], i) => { if (t < a || t > b) return; const k = ease(prog(t, a, a + .25)) * (1 - prog(t, b - .25, b));
    ctx.save(); ctx.translate(-260 * (1 - k) + 12, 690); fillRR(0, 0, 250, 42, 8, 'rgba(22,26,60,.94)'); ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; rr(0, 0, 250, 42, 8); ctx.stroke();
    txt(n, 12, 21, 19, c, 'left'); ctx.font = `900 19px ${FONT}`; const w = ctx.measureText(n).width; txt(sub, 12 + w + 6, 22, 12, '#aab4e8', 'left'); ctx.restore(); });
}
/* ---- scene chip ---- */
let EPNO = 2;
function chip(t) {
  const i = SHOTS.findIndex(s => t >= s.a && t < s.b); if (i < 0 || !SHOTS[i].chip) return; const n = SHOTS[i].chip, x = 14, y = 86;
  ctx.font = `900 15px ${FONT}`; const w = Math.max(150, ctx.measureText(n).width + 28), tot = SHOTS.filter(s => s.chip).length, idx = SHOTS.slice(0, i + 1).filter(s => s.chip).length - 1;
  ctx.save(); fillRR(x, y, w, 46, 6, 'rgba(14,20,52,.92)'); ctx.strokeStyle = '#3a4a8a'; ctx.lineWidth = 2; rr(x, y, w, 46, 6); ctx.stroke();
  txt('EP ' + String(EPNO).padStart(2, '0') + ' · ' + String(idx + 1).padStart(2, '0') + '/' + String(tot).padStart(2, '0'), x + 10, y + 13, 9, '#9fb0e8', 'left');
  txt(n, x + 10, y + 32, 17, '#fff', 'left');
  for (let k = 0; k < tot; k++) fillRR(x + w - 6 - (tot - k) * 5.5, y + 8, 4, 4, 1, k <= idx ? '#ffd23f' : '#33406e');
  ctx.restore();
}
/* ---- captions: speaker-tagged big quote on top, subtitle box at the bottom (inside the Instagram safe zone) ---- */
function wrapLines(str, maxW, size) { ctx.font = `900 ${size}px ${FONT}`; const out = []; let cur = ''; for (const w of str.split(' ')) { const n = cur ? cur + ' ' + w : w; if (ctx.measureText(n).width > maxW && cur) { out.push(cur); cur = w; } else cur = n; } if (cur) out.push(cur); return out; }
const SPK = { ELI: '#7fe3ee', DAD: '#8fb4ff', NOAH: '#ffb86b', COURIER: '#ff8a8a', MOM: '#ff9ac6', WREN: '#d9b3ff', JONAH: '#9fe3a0' };
function captions(t) {
  const l = TL.lines.find(l => t >= l.start - .02 && t <= l.end + .25); if (!l) return;
  if (l.who !== (TL.narrator || 'ELI') || l.quote) { // dialogue: tagged quote at top
    const pop = back(prog(t, l.start, l.start + .18)); ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
    ctx.translate(W / 2, 200); ctx.scale(pop, pop);
    ctx.font = `900 13px ${FONT}`; const tw = ctx.measureText(l.who).width + 22; fillRR(-tw / 2, -62, tw, 22, 5, 'rgba(14,20,52,.95)'); txt(l.who, 0, -51, 13, SPK[l.who] || '#fff');
    const q = '"' + l.text.replace(/\[[^\]]*\]\s*/g, '') + '"', fs = wrapLines(q, 470, 46).length > 2 ? 36 : 46, L = wrapLines(q, 470, fs); L.forEach((s, n) => txt(s, 0, -12 + n * (fs + 6), fs, n === L.length - 1 ? '#ffd23f' : '#fff', 'center', ['#07070d', 12])); ctx.restore();
  } else { // narration: word-chunk pops, last word yellow
    const ws = l.words, vis = ws.filter(w => w[1] <= t); if (!vis.length) return;
    let e = ws.indexOf(vis[vis.length - 1]), s = e; while (s > 0 && e - s < 2 && !/[.,?!:]$/.test(ws[s - 1][0])) s--;
    const grp = ws.slice(s, e + 1).map(w => w[0].replace(/^"/, '')), d0 = t - ws[s][1], pop = 1 + (d0 < .12 ? .1 * (1 - d0 / .12) : 0);
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
    const str = grp.join(' '); ctx.font = `900 50px ${FONT}`; const fit = Math.min(1, 480 / ctx.measureText(str).width);
    ctx.translate(W / 2, 205); ctx.scale(fit * pop, fit * pop); let x = -ctx.measureText(str).width / 2;
    grp.forEach((w, n) => { const ww = ctx.measureText(w).width; txt(w, x + ww / 2, 0, 50, n === grp.length - 1 ? '#ffd23f' : '#fff', 'center', ['#07070d', 12]); x += ww + ctx.measureText(' ').width; });
    ctx.restore();
  }
  // bottom subtitle box (above the 150px app UI zone)
  const all = l.words.filter(w => w[1] <= t).map(w => w[0]).join(' '); if (!all) return;
  const L = wrapLines(all, 400, 19), h = 18 + L.length * 24; ctx.save(); ctx.globalAlpha = .88; fillRR(40, 790 - h / 2, 460, h, 8, 'rgba(24,26,38,.92)'); ctx.restore();
  L.forEach((s, n) => txt(s, 56, 790 - h / 2 + 15 + n * 24, 19, '#e9ebf5', 'left'));
}
/* ---- A/B ending card ---- */
function voteCard(t, t0, A, B, foot) {
  const a = ease(prog(t, t0, t0 + .4)); ctx.save(); ctx.globalAlpha = a; ctx.shadowColor = 'rgba(0,0,0,.6)'; ctx.shadowBlur = 12;
  txt('WHAT WOULD', W / 2, 170, 56, '#fff', 'center', ['#07070d', 14]); txt('YOU DO?', W / 2, 232, 66, '#ffd23f', 'center', ['#07070d', 14]); ctx.restore();
  const btn = (label, letter, col, y, start) => { const k = back(prog(t, start, start + .35)); if (k <= 0) return; ctx.save(); ctx.translate(W / 2, y); ctx.scale(k, k);
    fillRR(-225, -42, 450, 84, 14, col); ctx.strokeStyle = '#fff'; ctx.lineWidth = 4; rr(-225, -42, 450, 84, 14); ctx.stroke();
    circ(-185, 0, 27, '#fff'); txt(letter, -185, 2, 32, col); const L = wrapLines(label, 330, 24); L.forEach((s, n) => txt(s, 25, 2 + (n - (L.length - 1) / 2) * 28, 24, '#fff', 'center', ['rgba(0,0,0,.35)', 6])); ctx.restore(); };
  btn(A, 'A', '#2c63e0', 330, t0 + .5); btn(B, 'B', '#1f9d55', 440, t0 + 1.2);
  ctx.save(); ctx.globalAlpha = ease(prog(t, t0 + 1.8, t0 + 2.2)); txt(foot, W / 2, 530, 26, '#fff', 'center', ['#07070d', 8]); ctx.restore();
}
function palmLine(g, t) { // wobbly gray line scratching across a palm drawn at origin
  const pts = [[-74, 0], [-40, -4], [-8, 3], [26, -4], [58, 2]], n = g * (pts.length - 1), whole = Math.floor(n), fr = n - whole;
  ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); for (let i = 1; i <= whole; i++) ctx.lineTo(pts[i][0], pts[i][1]);
  let tip = pts[Math.min(whole, 4)]; if (whole < 4) { tip = [pts[whole][0] + (pts[whole + 1][0] - pts[whole][0]) * fr, pts[whole][1] + (pts[whole + 1][1] - pts[whole][1]) * fr]; ctx.lineTo(tip[0], tip[1]); }
  ctx.save(); ctx.lineCap = 'round'; ctx.shadowColor = '#9aa'; ctx.shadowBlur = 16 * g; ctx.strokeStyle = '#4a4a55'; ctx.lineWidth = 11; ctx.stroke(); ctx.shadowBlur = 0;
  ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 3; ctx.translate(0, -3); ctx.stroke(); ctx.restore();
  if (g < 1) for (let i = 0; i < 5; i++) { const an = (i / 5) * 6.28 + t * 20; circ(tip[0] + Math.cos(an) * (10 + 8 * ((i * 7) % 3) / 2), tip[1] + Math.sin(an) * (10 + 8 * ((i * 5) % 3) / 2), 2.5, '#fff'); }
}
/* ---- master loop ---- */
function flash(t, a, col = '255,255,255', d = .1) { if (t >= a && t - a < d) { ctx.fillStyle = `rgba(${col},${.5 * (1 - (t - a) / d)})`; ctx.fillRect(0, 0, W, H); } }
window.render = function (t) {
  curT = t; ctx.setTransform(2, 0, 0, 2, 0, 0); ctx.globalAlpha = 1; ctx.shadowBlur = 0; ctx.lineCap = 'butt'; ctx.clearRect(0, 0, W, H);
  const s = SHOTS.find(s => t >= s.a && t < s.b); if (s) { s.fn(t, (t - s.a) / (s.b - s.a)); if (s.a > 0) flash(t, s.a, '255,255,255', .07); }
  if (window.overlay) window.overlay(t);
  speed(t); chip(t); items(t); captions(t);
  return cv.toDataURL('image/jpeg', .9).split(',')[1];
};
