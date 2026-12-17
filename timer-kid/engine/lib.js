const W = 540, H = 960;
const cv = document.getElementById('c'), ctx = cv.getContext('2d');
const FONT = "'Arial Black','DejaVu Sans',Arial,sans-serif";
const RED = '#ff3b3b', INK = '#15151c', GREEN = '#18a957';
const OUT = { eli: '#2a8c96', mom: '#d9578a', dad: '#4a6fa5', man: '#d9a441' };
let curT = 0;

const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const prog = (t, a, b) => clamp((t - a) / (b - a));
const ease = x => 1 - Math.pow(1 - x, 3);
const eio = x => x < .5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2;
const back = x => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(x - 1, 3) + c1 * Math.pow(x - 1, 2); };
function rr(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
function fillRR(x, y, w, h, r, c) { rr(x, y, w, h, r); ctx.fillStyle = c; ctx.fill(); }
function circ(x, y, r, c) { ctx.beginPath(); ctx.arc(x, y, r, 0, 7); ctx.fillStyle = c; ctx.fill(); }
function txt(s, x, y, size, color, align = 'center', stroke) {
  ctx.font = `900 ${size}px ${FONT}`; ctx.textAlign = align; ctx.textBaseline = 'middle';
  if (stroke) { ctx.lineWidth = stroke[1]; ctx.strokeStyle = stroke[0]; ctx.lineJoin = 'round'; ctx.strokeText(s, x, y); }
  ctx.fillStyle = color; ctx.fillText(s, x, y);
}
function outRR(x, y, w, h, r, fill = '#fff', lw = 9) { rr(x, y, w, h, r); ctx.fillStyle = fill; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke(); }

/* ---- timer pill ---- */
function timer(x, y, label, o = {}) {
  const s = o.scale ?? 1, a = o.alpha ?? 1, col = o.color ?? RED, size = o.size ?? 26;
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.scale(s, s);
  ctx.font = `900 ${size}px ${FONT}`;
  const w = ctx.measureText(label).width + 36, h = size + 22;
  if (o.glow) { ctx.shadowColor = col; ctx.shadowBlur = o.glow; }
  fillRR(-w / 2, -h / 2, w, h, h / 2, '#101018');
  ctx.shadowBlur = 0; ctx.lineWidth = 3; ctx.strokeStyle = col; rr(-w / 2, -h / 2, w, h, h / 2); ctx.stroke();
  txt(label, 0, 2, size, col);
  ctx.beginPath(); ctx.moveTo(-8, h / 2 - 1); ctx.lineTo(0, h / 2 + 9); ctx.lineTo(8, h / 2 - 1); ctx.fillStyle = '#101018'; ctx.fill();
  ctx.restore();
}
function fmt(sec) {
  sec = Math.max(0, Math.floor(sec));
  const d = Math.floor(sec / 86400), h = Math.floor(sec % 86400 / 3600), m = Math.floor(sec % 3600 / 60), s = sec % 60;
  return `${d}d ${String(h).padStart(2, '0')}h ${String(m).padStart(2, '0')}m ${String(s).padStart(2, '0')}s`;
}
const rnd3 = () => String(Math.floor(Math.random() * 365)).padStart(3, '0');

/* ---- inked cartoon characters (hand-drawn look: line boil, clothes, mitten hands) ---- */
const K = 1.65, HY = 246, SH = 186, PANTS = '#2e3552', SKIN = '#ffffff';
function wob(k) { return Math.sin(k * 12.9898 + Math.floor(curT * 8) * 1.713) * 1.2; }
function mixHex(h, g) { const n = parseInt(h.slice(1), 16), r = n >> 16, gg = (n >> 8) & 255, b = n & 255, m = 150; const f = v => Math.round(v + (m - v) * g); return `rgb(${f(r)},${f(gg)},${f(b)})`; }
function inkEllipse(cx, cy, rx, ry, fill, lw, seed = 0) {
  ctx.beginPath(); const n = 32;
  for (let i = 0; i <= n; i++) { const an = i / n * 6.2832, r = 1 + wob(seed + i) * .014; const x = cx + Math.cos(an) * rx * r, y = cy + Math.sin(an) * ry * r; i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
  ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke();
}
function limb(x1, y1, x2, y2, w = 9, c = INK) { ctx.strokeStyle = c; ctx.lineWidth = w; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(x1, y1); ctx.lineTo(x2, y2); ctx.stroke(); }
function fat(x1, y1, x2, y2, w, fill) { // outlined capsule
  x1 += wob(x1 + y1) * .5; y2 += wob(x2 * 3 + y2) * .5;
  limb(x1, y1, x2, y2, w + 7, INK); limb(x1, y1, x2, y2, w, fill);
}
function arm(sx, sy, a1, a2, fill) {
  const r1 = a1 * Math.PI / 180, r2 = (a1 + a2) * Math.PI / 180, L = 48;
  const ex = sx + Math.sin(r1) * L, ey = sy + Math.cos(r1) * L, hx = ex + Math.sin(r2) * L, hy = ey + Math.cos(r2) * L;
  fat(sx, sy, ex, ey, 17, fill); fat(ex, ey, hx, hy, 15, fill);
  inkEllipse(hx, hy, 11, 12, SKIN, 5, hx);
  return [hx, hy];
}
// feet at (x,y); returns {top (incl. hair/hat), hand coordinates, S}
function stick(x, y, s, p = {}) {
  s *= K;
  const f = p.flip ? -1 : 1, walk = p.walk ?? 0, rot = p.rot ?? 0, seed = p.seed ?? x * .013, g = p.gray ?? 0;
  const G = h => g ? mixHex(h, g) : h, skin = G(SKIN), outfit = G(p.outfit ?? '#8a8f9c'), pants = G(PANTS);
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s * f * (1 + (p.sq ?? 0)), s * (1 - (p.sq ?? 0)));
  if (!p.noShadow) { ctx.fillStyle = 'rgba(20,20,60,.30)'; ctx.beginPath(); ctx.ellipse(0, 4, 62, 13, 0, 0, 7); ctx.fill(); }
  const bob = Math.abs(Math.sin(walk)) * (p.walkAmp ?? 0) * 6, lean = p.lean ?? 0;
  const idle = (p.walkAmp ? 0 : Math.sin(curT * 2.6 + seed * 5) * 2.2);
  ctx.translate(0, -bob - Math.max(0, idle));
  const sw = Math.sin(walk) * (p.walkAmp ?? 0) * 30;
  // legs + shoes
  [[-14, -1], [14, 1]].forEach(([hx, sgn]) => { const fx = hx * 1.2 + sgn * -sw; fat(hx, -124, fx, -10, 17, pants); inkEllipse(fx + sgn * 4, -4, 19, 9, INK, 3, hx); });
  // torso (pill) + shading + buttons
  fat(0, -132, lean, -186, 58, outfit);
  ctx.save(); ctx.globalAlpha = .13; limb(18, -138, lean + 18, -182, 20, '#000'); ctx.restore();
  if (p.buttons) [-150, -164, -178].forEach(by => { circ(lean * (by + 132) / -54 * 0 + lean * .5, by, 3.6, INK); });
  if (p.skirt) { ctx.fillStyle = outfit; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-26, -140); ctx.lineTo(26, -140); ctx.lineTo(46, -88); ctx.lineTo(-46, -88); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  // neck
  fat(lean * .95, -192, lean, -206, 10, skin);
  if (p.scarf) { const sc = G('#f2b01e'); fat(lean * .95, -194, lean, -200, 34, sc); ctx.save(); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.fillStyle = sc; ctx.beginPath(); ctx.roundRect(lean + 8, -200, 17, 56, 7); ctx.fill(); ctx.stroke(); ctx.strokeStyle = 'rgba(120,70,0,.5)'; ctx.lineWidth = 3; [-186, -172, -158].forEach(yy => { ctx.beginPath(); ctx.moveTo(lean + 10, yy); ctx.lineTo(lean + 23, yy); ctx.stroke(); }); ctx.restore(); }
  // arms (far arm first)
  const A = p.arms ?? [[12, 10], [-12, -10]];
  const hr = arm(lean - 24, -SH, A[1][0] - Math.sin(walk) * (p.walkAmp ?? 0) * 30, A[1][1], outfit);
  const hl = arm(lean + 24, -SH, A[0][0] + Math.sin(walk) * (p.walkAmp ?? 0) * 30, A[0][1], outfit);
  // head
  const hx = lean * 1.1 + (p.headX ?? 0), hy = -HY;
  ctx.save(); ctx.translate(hx, hy); ctx.rotate((p.tilt ?? 0) * Math.PI / 180); ctx.scale(1.1, 1.1);
  if (p.hair === 'long') { ctx.fillStyle = G('#3a2418'); ctx.strokeStyle = INK; ctx.lineWidth = 5; [-1, 1].forEach(sg => { ctx.beginPath(); ctx.moveTo(sg * 30, -30); ctx.quadraticCurveTo(sg * 56, -4, sg * 52, 34); ctx.quadraticCurveTo(sg * 48, 56, sg * 36, 50); ctx.quadraticCurveTo(sg * 34, 20, sg * 30, -4); ctx.closePath(); ctx.fill(); ctx.stroke(); }); ctx.beginPath(); ctx.arc(0, -4, 42, Math.PI, 0); ctx.fill(); ctx.stroke(); }
  inkEllipse(0, 0, 36, 37, skin, 5, hx);
  ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 36, 37, 0, 0, 7); ctx.clip(); const hg = ctx.createLinearGradient(-30, -30, 34, 36); hg.addColorStop(0, 'rgba(30,30,70,0)'); hg.addColorStop(.6, 'rgba(30,30,70,0)'); hg.addColorStop(1, 'rgba(30,30,70,.16)'); ctx.fillStyle = hg; ctx.fillRect(-40, -40, 80, 80); ctx.restore();
  if (p.beard) { ctx.save(); ctx.beginPath(); ctx.ellipse(0, 0, 36, 37, 0, 0, 7); ctx.clip(); const bgr = ctx.createLinearGradient(0, 4, 0, 30); bgr.addColorStop(0, 'rgba(40,40,55,0)'); bgr.addColorStop(1, 'rgba(40,40,55,.24)'); ctx.fillStyle = bgr; ctx.fillRect(-40, 4, 80, 40); ctx.restore(); }
  const e = p.look ?? 0, ly = p.lookY ?? 0, ex = [-13 + e, 13 + e];
  const blink = ((curT + seed * 3) % 3.4) < .12;
  if (p.eyes === 'shut' || (blink && !p.eyes)) { ex.forEach(v => limb(v - 7, ly, v + 7, ly, 4, INK)); }
  else if (p.eyes === 'wide') { ex.forEach(v => { inkEllipse(v, -4 + ly, 10, 11, '#fff', 3.5, v); circ(v + e * .3, -4 + ly, 3.8, INK); }); }
  else { const lids = p.lids ?? (!p.brow && p.hair !== 'long'); ex.forEach(v => { inkEllipse(v, -3 + ly, 8, 9, '#fff', 3, v); circ(v + e * .4, -1 + ly + (lids ? 0 : -1), 3.6, INK); if (lids) limb(v - 9, -8 + ly, v + 9, -6 + ly - (v < 0 ? 1 : -1), 4, INK); }); }
  if (p.brow === 'sad') { limb(-22, -17, -6, -23, 5, INK); limb(22, -17, 6, -23, 5, INK); }
  else if (p.brow === 'up') { limb(-21, -24, -6, -26, 5, INK); limb(21, -24, 6, -26, 5, INK); }
  else if (p.brow === 'angry') { limb(-22, -24, -6, -15, 5, INK); limb(22, -24, 6, -15, 5, INK); }
  const m = (p.talk ?? 0) > .05 ? 'talk' : (p.mouth ?? 'flat'); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.lineCap = 'round';
  if (m === 'talk') { ctx.fillStyle = INK; ctx.beginPath(); ctx.ellipse(e * .5, 17, 5 + 6 * p.talk, 3 + 10 * p.talk, 0, 0, 7); ctx.fill(); }
  else if (m === 'o') { ctx.fillStyle = INK; ctx.beginPath(); ctx.ellipse(e * .5, 17, 7, 9, 0, 0, 7); ctx.fill(); }
  else if (m === 'sad') { ctx.beginPath(); ctx.arc(e * .5, 26, 11, Math.PI * 1.15, Math.PI * 1.85); ctx.stroke(); }
  else if (m === 'smile') { ctx.beginPath(); ctx.arc(e * .5, 9, 14, .2 * Math.PI, .8 * Math.PI); ctx.stroke(); }
  else if (m === 'big') { ctx.fillStyle = INK; ctx.beginPath(); ctx.arc(e * .5, 11, 14, 0, Math.PI); ctx.fill(); }
  else { limb(-8 + e * .5, 18, 8 + e * .5, 18, 4, INK); }
  if (p.beard) { ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-15 + e * .5, 13); ctx.quadraticCurveTo(0, 7, 15 + e * .5, 13); ctx.stroke(); }
  if (p.tear) { const k = p.tear; ctx.fillStyle = '#4aa8ff'; [-14, 14].forEach(v => { ctx.beginPath(); ctx.ellipse(v + e, 9 + k * 28, 4.5, 9, 0, 0, 7); ctx.fill(); }); }
  if (p.sweat) { ctx.fillStyle = '#4aa8ff'; ctx.beginPath(); ctx.ellipse(38, -6 + (p.sweat * 24), 5.5, 10, .3, 0, 7); ctx.fill(); }
  // hair / hats as filled, inked shapes
  if (p.hair === 'long') { ctx.fillStyle = G('#3a2418'); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(-37, -2); ctx.quadraticCurveTo(-40, -44, 0, -44); ctx.quadraticCurveTo(40, -44, 37, -2); ctx.quadraticCurveTo(30, -26, 14, -22); ctx.quadraticCurveTo(-6, -14, -22, -24); ctx.quadraticCurveTo(-32, -22, -37, -2); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  if (p.hair === 'spiky') { ctx.fillStyle = G('#2a1d16'); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-34, -14); [[-30, -52], [-18, -34], [-10, -62], [0, -38], [12, -62], [20, -34], [32, -52], [34, -14]].forEach(([px, py]) => ctx.lineTo(px, py)); ctx.quadraticCurveTo(0, -30, -34, -14); ctx.closePath(); ctx.fill(); ctx.stroke(); }
  if (p.hair === 'bun') { ctx.fillStyle = G('#9a9aa8'); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, -50, 16, 0, 7); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.arc(0, -4, 40, Math.PI * 1.0, Math.PI * 2.0); ctx.lineTo(30, -8); ctx.quadraticCurveTo(0, -30, -30, -8); ctx.closePath(); ctx.fill(); ctx.stroke(); circ(-37, 15, 5.5, '#f2b01e'); circ(37, 15, 5.5, '#2ec4b6'); }
  if (p.aviator) { ctx.fillStyle = G('#7a4a2a'); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, -4, 40, Math.PI * 1.0, Math.PI * 2.0); ctx.lineTo(40, 10); ctx.quadraticCurveTo(44, 26, 34, 28); ctx.lineTo(30, -2); ctx.lineTo(-30, -2); ctx.lineTo(-34, 28); ctx.quadraticCurveTo(-44, 26, -40, 10); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.fillStyle = G('#5c3519'); ctx.beginPath(); ctx.roundRect(-38, -22, 76, 9, 4); ctx.fill(); ctx.stroke(); [-15, 15].forEach(gx => { circ(gx, -30, 13, '#2c2c34'); circ(gx, -30, 13, '#9fe3ee'); ctx.beginPath(); ctx.arc(gx, -30, 13, 0, 7); ctx.strokeStyle = '#d9a441'; ctx.lineWidth = 5; ctx.stroke(); circ(gx - 4, -34, 4, 'rgba(255,255,255,.85)'); }); }
  if (p.cap) { ctx.fillStyle = G('#b5483e'); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(0, -6, 38, Math.PI * 1.03, Math.PI * 1.97); ctx.closePath(); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.ellipse(30, -10, 22, 7, .1, 0, 7); ctx.fillStyle = G('#8f362e'); ctx.fill(); ctx.stroke(); ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, -42); ctx.lineTo(0, -8); ctx.stroke(); }
  if (p.hat) { ctx.fillStyle = G('#c9a45a'); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(0, -34, 50, 11, 0, 0, 7); ctx.fill(); ctx.stroke(); ctx.beginPath(); ctx.roundRect(-27, -66, 54, 36, 10); ctx.fill(); ctx.stroke(); ctx.fillStyle = G('#6b4a22'); ctx.fillRect(-27, -42, 54, 8); }
  ctx.restore();
  ctx.restore();
  const pt = (px, py) => { const cs = Math.cos(rot), sn = Math.sin(rot); const qx = px * f * s, qy = (py - bob) * s; return [x + qx * cs - qy * sn, y + qx * sn + qy * cs]; };
  const extra = (p.cap || p.hat || p.aviator || p.hair === 'spiky') ? 22 : 0;
  return { top: y - (HY + 40 + extra + bob) * s, head: pt(hx, hy), handL: pt(hl[0], hl[1]), handR: pt(hr[0], hr[1]), S: s };
}
