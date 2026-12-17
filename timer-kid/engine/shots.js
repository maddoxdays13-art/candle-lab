/* shared shot helpers: character presets, timer pill alias, palm close-up, dark backdrop. Needs lib.js + fx.js + bg.js */
const clock = s => { s = Math.max(0, Math.floor(s)); return `${String(Math.floor(s / 3600)).padStart(2, '0')}:${String(Math.floor(s % 3600 / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`; };
function hand(t, g1, g2, y = 400, z = .92) { // palm close-up, drawn on screen
  ctx.save(); ctx.translate(W / 2, y); ctx.scale(z, z); const SK = '#fff';
  outRR(-90, 205, 180, 190, 28, OUT.eli);
  [[-128, -205, 46, 175, -.14], [-64, -268, 48, 225, -.04], [4, -280, 48, 236, .02], [70, -250, 46, 205, .11]].forEach(([x, yy, w, h, r]) => { ctx.save(); ctx.translate(x + w / 2, yy + h); ctx.rotate(r); outRR(-w / 2, -h, w, h, 23, SK); ctx.strokeStyle = '#bbb'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(-8, -h * .55); ctx.lineTo(8, -h * .55); ctx.stroke(); ctx.restore(); });
  ctx.save(); ctx.translate(-104, 70); ctx.rotate(-.95); outRR(-26, -120, 52, 150, 26, SK); ctx.restore();
  outRR(-115, -100, 230, 300, 66, SK);
  const sh = ctx.createLinearGradient(-115, -100, 115, 200); sh.addColorStop(0, 'rgba(255,255,255,0)'); sh.addColorStop(1, 'rgba(120,120,160,.18)'); ctx.fillStyle = sh; rr(-115, -100, 230, 300, 66); ctx.fill();
  ctx.strokeStyle = '#aaa'; ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(-72, 14); ctx.quadraticCurveTo(-10, 40, 70, 20); ctx.stroke(); ctx.beginPath(); ctx.moveTo(-62, 138); ctx.quadraticCurveTo(0, 160, 62, 142); ctx.stroke();
  if (g1 > 0) { ctx.save(); ctx.translate(0, 70); palmLine(g1, t); ctx.restore(); }
  if (g2 > 0) { ctx.save(); ctx.translate(0, 100); palmLine(g2, t); ctx.restore(); }
  ctx.restore();
}
const darkBG = () => { vgrad(0, 0, W, H, [[0, '#120a2a'], [1, '#2a1244']]); glow(W / 2, 480, 380, 'rgba(120,80,255,A)', .35); };


const ELI = (o = {}) => ({ aviator: true, scarf: true, outfit: OUT.eli, ...o });
const NOAH = (o = {}) => ({ cap: true, outfit: '#e07a2a', ...o });
const DAD = (o = {}) => ({ buttons: true, beard: true, cap: true, outfit: OUT.dad, ...o });
const COUR = (o = {}) => ({ hat: true, outfit: '#ff6a2a', ...o });
const pill = (x, y, label, o) => timer(x, y, label, o);

const HALE = (o = {}) => ({ hat: true, beard: true, outfit: OUT.man, ...o });
const MOM = (o = {}) => ({ skirt: true, hair: 'long', outfit: OUT.mom, ...o });
const JON = (o = {}) => ({ hair: 'spiky', outfit: '#4a8a5a', ...o });
const WREN = (o = {}) => ({ hair: 'bun', outfit: '#7a5aa6', ...o });
