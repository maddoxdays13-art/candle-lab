/* Procedural 3D-look backdrops (world 1200x960, characters stand with feet near y=735). Needs lib.js + fx.js. */
const R = n => { const x = Math.sin(n * 127.1 + 311.7) * 43758.5453; return x - Math.floor(x); };
function poly(pts, fill, stroke, lw = 4) { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } if (stroke) { ctx.strokeStyle = stroke; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke(); } }
function box(x, y, w, h, fill, r = 6, lw = 5) { rr(x, y, w, h, r); ctx.fillStyle = fill; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = lw; ctx.lineJoin = 'round'; ctx.stroke(); }
function neon(label, x, y, w, h, col, t, seed = 0) {
  const on = (Math.sin(t * 7 + seed * 9) > -.92) ? 1 : .35; ctx.save(); ctx.globalAlpha = on;
  ctx.shadowColor = col; ctx.shadowBlur = 26; ctx.strokeStyle = col; ctx.lineWidth = 5; rr(x, y, w, h, 12); ctx.stroke(); ctx.shadowBlur = 12; txt(label, x + w / 2, y + h / 2 + 2, h * .52, '#fff'); ctx.restore(); glow(x + w / 2, y + h / 2, w * .9, col === '#ff3b9a' ? 'rgba(255,59,154,A)' : col === '#35e0ff' ? 'rgba(53,224,255,A)' : 'rgba(255,170,40,A)', .28 * on);
}
function skyline(y0, p, col1, col2, seed, lit = true, t = 0) { // far city silhouette with lit windows
  let x = -40; while (x < 1300) { const w = 60 + R(seed + x) * 90, h = 120 + R(seed + x * 3) * 260; vgrad(x, y0 - h, w, h + 400, [[0, col1], [1, col2]]);
    if (lit) for (let wy = y0 - h + 16; wy < y0 - 10; wy += 24) for (let wx = x + 10; wx < x + w - 14; wx += 20) if (R(wx * 7 + wy * 13 + seed) > .62) { ctx.fillStyle = R(wx + wy) > .5 ? '#ffc86b' : '#9fe3ee'; ctx.fillRect(wx, wy, 8, 12); }
    x += w + 4; }
}

/* ================= BEDROOM ================= */
const BED = { px: 985, py: 560 }; // pillow centre, where Eli's head rests
function bedroom(t, mood = 'dawn') {
  const dawn = mood === 'dawn';
  layer(.35, () => { // wall + window (far)
    vgrad(-200, 0, 1600, 700, [[0, dawn ? '#6a3f8f' : '#2a2058'], [1, dawn ? '#b0568a' : '#4a3a86']]);
    ctx.globalAlpha = .1; for (let x = -200; x < 1500; x += 70) { ctx.fillStyle = '#fff'; ctx.fillRect(x, 0, 28, 700); } ctx.globalAlpha = 1;
    // window with sky + skyline + sun
    ctx.save(); rr(110, 120, 250, 320, 10); ctx.clip(); vgrad(110, 120, 250, 320, [[0, dawn ? '#ffd27a' : '#1c1b4a'], [.6, dawn ? '#ff9a5a' : '#5a3a86'], [1, dawn ? '#d65a6a' : '#7a4a9a']]);
    glow(250, 380, 220, 'rgba(255,230,150,A)', dawn ? .9 : .0); skyline(430, 1, dawn ? '#6e3a6e' : '#1a1740', dawn ? '#4a2a5a' : '#120f30', 5, true, t); ctx.restore();
    ctx.strokeStyle = INK; ctx.lineWidth = 8; rr(110, 120, 250, 320, 10); ctx.stroke(); ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(235, 120); ctx.lineTo(235, 440); ctx.moveTo(110, 280); ctx.lineTo(360, 280); ctx.stroke();
    box(96, 436, 278, 22, '#d9b88a', 5);
    // curtains
    poly([[84, 100], [150, 100], [135, 470], [70, 470]], '#d9578a', INK, 5); poly([[320, 100], [386, 100], [400, 470], [335, 470]], '#d9578a', INK, 5);
    // posters + shelf
    box(470, 140, 110, 150, '#2a8c96', 6); txt('✈', 525, 215, 60, '#fff'); box(610, 170, 90, 120, '#f2b01e', 6); circ(655, 230, 26, '#fff'); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(655, 230, 26, 0, 7); ctx.stroke();
    box(760, 250, 230, 14, '#9a6a3a', 4); ['#d9578a', '#2a8c96', '#f2b01e', '#4a6fa5', '#7aa88a'].forEach((c, i) => box(772 + i * 26, 205 + (i % 2) * 6, 22, 45 - (i % 2) * 6, c, 3, 3)); circ(955, 226, 22, '#4a6fa5'); ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(955, 226, 22, 0, 7); ctx.stroke();
  });
  layer(.8, () => { // hanging plane, swinging
    ctx.save(); ctx.translate(560, 0); ctx.rotate(Math.sin(t * 1.4) * .06); ctx.strokeStyle = INK; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 70); ctx.stroke(); ctx.translate(0, 70);
    poly([[-46, 0], [30, -8], [52, 2], [30, 10], [-46, 8]], '#f2b01e', INK, 4); poly([[-8, 2], [-30, 28], [8, 28], [14, 4]], '#d9578a', INK, 4); poly([[-46, 0], [-60, -18], [-52, 0]], '#d9578a', INK, 3); ctx.restore();
  });
  layer(1, () => { // floor + furniture
    poly([[-300, 640], [1500, 640], [1500, 1100], [-300, 1100]], null);
    vgrad(-300, 640, 1800, 460, [[0, '#4a2b26'], [1, '#1d1018']]);
    ctx.strokeStyle = 'rgba(0,0,0,.35)'; ctx.lineWidth = 3; for (let i = -12; i <= 12; i++) { ctx.beginPath(); ctx.moveTo(600 + i * 60, 640); ctx.lineTo(600 + i * 190, 1100); ctx.stroke(); }
    ctx.fillStyle = INK; ctx.fillRect(-300, 636, 1800, 8);
    ctx.save(); ctx.fillStyle = 'rgba(60,150,170,.9)'; ctx.beginPath(); ctx.ellipse(500, 790, 260, 52, 0, 0, 7); ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.stroke(); ctx.fillStyle = 'rgba(255,255,255,.25)'; ctx.beginPath(); ctx.ellipse(500, 790, 190, 34, 0, 0, 7); ctx.fill(); ctx.restore();
    // nightstand + lamp
    box(450, 566, 110, 130, '#8a5a34', 8); box(462, 590, 86, 36, '#6d4526', 5); circ(505, 608, 5, '#f2b01e'); box(462, 636, 86, 36, '#6d4526', 5); circ(505, 654, 5, '#f2b01e');
    poly([[490, 566], [520, 566], [532, 510], [478, 510]], '#ffd27a', INK, 5); glow(505, 530, 190, 'rgba(255,190,90,A)', .55);
    // bed (side view): frame, mattress, headboard, blanket
    box(1040, 400, 70, 290, '#8a5a34', 14); box(600, 618, 470, 34, '#8a5a34', 8); box(600, 650, 26, 46, '#6d4526', 4); box(1044, 650, 26, 46, '#6d4526', 4);
    box(612, 580, 440, 46, '#f3ead8', 20);
    ctx.save(); ctx.translate(BED.px, BED.py + 26); ctx.fillStyle = '#fff'; ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.ellipse(0, 0, 70, 24, -.08, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
    ctx.restore && 0;
  });
  // window light shafts across the floor (additive)
  layer(1, () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.fillStyle = dawn ? 'rgba(255,170,80,.14)' : 'rgba(120,120,255,.08)'; poly([[130, 130], [350, 130], [700, 760], [380, 800]], 'rgba(255,170,80,0)'); const g = ctx.createLinearGradient(240, 130, 520, 780); g.addColorStop(0, dawn ? 'rgba(255,190,100,.32)' : 'rgba(140,140,255,.14)'); g.addColorStop(1, 'rgba(255,190,100,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(130, 130); ctx.lineTo(350, 130); ctx.lineTo(820, 860); ctx.lineTo(380, 900); ctx.closePath(); ctx.fill(); ctx.restore();
    for (let i = 0; i < 26; i++) { const x = 220 + R(i) * 360 + Math.sin(t * .4 + i) * 20, y = 200 + ((R(i + 9) * 560 + t * (8 + R(i) * 14)) % 560); ctx.fillStyle = 'rgba(255,230,170,.65)'; ctx.beginPath(); ctx.arc(x, y, 1.5 + R(i + 3) * 1.8, 0, 7); ctx.fill(); } });
}
function bedroomFore(t, breath = 0) { // blanket over Eli (drawn after him)
  layer(1, () => { const b = BED.py + 20 + breath; ctx.beginPath(); ctx.moveTo(640, 640); ctx.quadraticCurveTo(700, b + 40, 800, b + 20); ctx.quadraticCurveTo(900, b - 4 + breath, 1030, b + 6); ctx.lineTo(1050, 640); ctx.closePath(); ctx.fillStyle = '#2a8c96'; ctx.fill(); ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,.3)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(700, b + 46); ctx.quadraticCurveTo(820, b + 20, 1000, b + 28); ctx.stroke(); ctx.fillStyle = '#f2b01e'; ctx.fillRect(630, 610, 18, 34); });
}

/* ================= KITCHEN ================= */
function kitchen(t) {
  layer(.35, () => { vgrad(-200, 0, 1600, 660, [[0, '#f3c26a'], [1, '#e08f55']]);
    for (let y = 340; y < 660; y += 44) for (let x = -200 + ((y / 44) % 2) * 22; x < 1500; x += 44) { ctx.fillStyle = 'rgba(255,255,255,.12)'; ctx.fillRect(x, y, 42, 42); }
    // window with sun
    ctx.save(); rr(430, 110, 300, 260, 12); ctx.clip(); vgrad(430, 110, 300, 260, [[0, '#9fe3ee'], [1, '#ffe9a8']]); glow(580, 250, 200, 'rgba(255,255,220,A)', 1); skyline(370, 1, '#8a9ec0', '#6a7ea0', 21, false); ctx.restore();
    ctx.strokeStyle = INK; ctx.lineWidth = 8; rr(430, 110, 300, 260, 12); ctx.stroke(); ctx.beginPath(); ctx.moveTo(580, 110); ctx.lineTo(580, 370); ctx.stroke();
    box(40, 90, 330, 200, '#c8693e', 10); [40, 150, 260].forEach(x => { ctx.strokeStyle = INK; ctx.lineWidth = 4; ctx.strokeRect(x + 14, 104, 96, 172); box(x + 98, 180, 8, 28, '#f2b01e', 3, 3); });
    box(800, 130, 300, 140, '#c8693e', 10); box(830, 150, 110, 100, '#f3ead8', 8); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(885, 200, 30, 0, 7); ctx.moveTo(885, 200); ctx.lineTo(885, 178); ctx.moveTo(885, 200); ctx.lineTo(900, 206); ctx.stroke();
  });
  layer(1, () => { vgrad(-300, 640, 1800, 460, [[0, '#5a3a4a'], [1, '#26151c']]); for (let r = 0; r < 8; r++) for (let c = -10; c < 20; c++) { if ((r + c) % 2) continue; const y0 = 640 + r * r * 9 + r * 6, y1 = 640 + (r + 1) * (r + 1) * 9 + (r + 1) * 6; ctx.fillStyle = 'rgba(255,255,255,.09)'; ctx.beginPath(); ctx.moveTo(600 + (c - 6) * (60 + r * 22), y0); ctx.lineTo(600 + (c - 5) * (60 + r * 22), y0); ctx.lineTo(600 + (c - 5) * (60 + (r + 1) * 22), y1); ctx.lineTo(600 + (c - 6) * (60 + (r + 1) * 22), y1); ctx.fill(); }
    ctx.fillStyle = INK; ctx.fillRect(-300, 636, 1800, 8);
    // counter + kettle (steam)
    box(30, 520, 380, 150, '#6a7ea0', 10); box(20, 500, 400, 30, '#e9e3d4', 8); box(250, 450, 80, 54, '#c9c9d6', 14); ctx.fillStyle = INK; ctx.fillRect(330, 462, 14, 34);
    for (let i = 0; i < 4; i++) { const p = (t * .5 + i / 4) % 1; ctx.fillStyle = `rgba(255,255,255,${.4 * (1 - p)})`; ctx.beginPath(); ctx.arc(250 + Math.sin(p * 6 + i) * 10, 440 - p * 90, 10 + p * 14, 0, 7); ctx.fill(); }
    // fridge
    box(960, 330, 200, 370, '#dfe6ee', 20); ctx.strokeStyle = INK; ctx.lineWidth = 5; ctx.beginPath(); ctx.moveTo(960, 480); ctx.lineTo(1160, 480); ctx.stroke(); box(1130, 380, 10, 70, '#9aa', 4, 3); box(1130, 510, 10, 90, '#9aa', 4, 3);
    ['#d9578a', '#2a8c96', '#f2b01e'].forEach((c, i) => circ(1010 + i * 36, 400 + (i % 2) * 20, 11, c)); box(1000, 540, 70, 50, '#fff7c9', 3, 3);
    glow(580, 300, 400, 'rgba(255,200,120,A)', .25);
  });
}
function kitchenFore(t) { layer(1, () => { box(380, 690, 520, 40, '#a8703c', 10); box(400, 728, 24, 160, '#8a5a34', 4); box(856, 728, 24, 160, '#8a5a34', 4);
  box(470, 664, 120, 28, '#fff', 12, 4); ctx.fillStyle = '#e8c27a'; ctx.beginPath(); ctx.ellipse(530, 668, 46, 9, 0, 0, 7); ctx.fill(); box(690, 664, 120, 28, '#fff', 12, 4); ctx.fillStyle = '#e8c27a'; ctx.beginPath(); ctx.ellipse(750, 668, 46, 9, 0, 0, 7); ctx.fill();
  for (let i = 0; i < 3; i++) { const p = (t * .6 + i / 3) % 1; ctx.fillStyle = `rgba(255,255,255,${.35 * (1 - p)})`; ctx.beginPath(); ctx.arc(750 + Math.sin(p * 7 + i) * 8, 650 - p * 60, 7 + p * 9, 0, 7); ctx.fill(); } }); }

/* ================= STREET ================= */
const ROAD_Y = 760;
function street(t) {
  layer(.12, () => { vgrad(-300, -100, 1800, 760, [[0, '#3a2a7a'], [.45, '#c85a8a'], [.8, '#ff9a5a'], [1, '#ffd27a']]); glow(300, 520, 360, 'rgba(255,225,140,A)', .85); ctx.fillStyle = '#ffe9a8'; ctx.beginPath(); ctx.arc(300, 500, 46, 0, 7); ctx.fill(); });
  layer(.25, () => { skyline(640, 1, '#5a3a8a', '#2a1a5a', 41, true, t); });
  layer(.55, () => { skyline(690, 1, '#2e1f66', '#150d3a', 77, true, t);
    neon('RAMEN', 150, 380, 170, 60, '#ff3b9a', t, 1); neon('OPEN', 820, 330, 130, 50, '#35e0ff', t, 2); neon('PIZZA', 1010, 450, 150, 56, '#ffb22e', t, 3); });
  layer(1, () => { // shop fronts, sidewalk, road, crosswalk
    box(-60, 470, 330, 250, '#3a2a6e', 6); box(30, 540, 150, 180, '#ffd27a', 6); glow(105, 630, 170, 'rgba(255,190,90,A)', .6); box(300, 520, 290, 200, '#2a2058', 6); box(330, 560, 230, 120, '#9fe3ee', 6); glow(445, 620, 200, 'rgba(120,220,255,A)', .35);
    vgrad(-300, 700, 1800, 70, [[0, '#6a5a8a'], [1, '#4a3a6a']]); ctx.fillStyle = INK; ctx.fillRect(-300, 696, 1800, 6); ctx.fillStyle = '#2a2040'; ctx.fillRect(-300, 764, 1800, 10);
    vgrad(-300, 774, 1800, 330, [[0, '#2f2a44'], [1, '#14101f']]);
    ctx.fillStyle = 'rgba(255,255,255,.88)'; for (let i = 0; i < 7; i++) { const x = 430 + i * 62; poly([[x, 786], [x + 44, 786], [x + 44 + (x - 600) * .12 + 8, 940], [x + (x - 600) * .12 - 8, 940]], 'rgba(255,255,255,.88)'); }
    ctx.fillStyle = 'rgba(255,230,120,.7)'; for (let i = 0; i < 6; i++) ctx.fillRect(40 + i * 220, 1010, 120, 10);
    // traffic light pole
    box(358, 330, 14, 380, '#3a3a4a', 4); box(334, 300, 62, 120, '#14141c', 12); circ(365, 330, 15, t % 6 < 3 ? '#ff3b3b' : '#552222'); circ(365, 365, 15, '#553f10'); circ(365, 400, 15, t % 6 >= 3 ? '#38e08a' : '#144a30'); glow(365, 330, 90, 'rgba(255,60,60,A)', t % 6 < 3 ? .6 : 0);
    // street lamp
    box(870, 300, 12, 410, '#3a3a4a', 4); box(830, 290, 90, 20, '#3a3a4a', 8); glow(860, 330, 200, 'rgba(255,210,120,A)', .45);
  });
}
function truck(x, y = 880) { // side view box truck, wheels spin
  ctx.save(); ctx.translate(x, y);
  box(-250, -230, 300, 190, '#e9e3d4', 14); box(50, -170, 120, 130, '#d9578a', 14); poly([[60, -160], [150, -160], [162, -110], [60, -110]], '#9fe3ee', INK, 4);
  txt('FAST·FREIGHT', -100, -135, 34, '#d9578a');
  ctx.fillStyle = INK; ctx.fillRect(-250, -44, 420, 20);
  [-170, 110].forEach(wx => { circ(wx, -12, 40, INK); circ(wx, -12, 24, '#777'); ctx.save(); ctx.translate(wx, -12); ctx.rotate(x * .05); ctx.strokeStyle = '#ccc'; ctx.lineWidth = 5; for (let i = 0; i < 3; i++) { ctx.rotate(Math.PI / 3 * 2); ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(18, 0); ctx.stroke(); } ctx.restore(); });
  glow(190, -70, 130, 'rgba(255,240,170,A)', .6); ctx.restore();
}
function bike(x, y, rot = 0, spin = 0) { // courier bike + rider silhouette parts are drawn by the scene via stick()
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); [-58, 58].forEach(wx => { circ(wx, -34, 34, 'rgba(0,0,0,0)'); ctx.strokeStyle = INK; ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(wx, -34, 34, 0, 7); ctx.stroke(); ctx.save(); ctx.translate(wx, -34); ctx.rotate(spin); ctx.lineWidth = 3; for (let i = 0; i < 4; i++) { ctx.rotate(Math.PI / 4); ctx.beginPath(); ctx.moveTo(-32, 0); ctx.lineTo(32, 0); ctx.stroke(); } ctx.restore(); });
  ctx.strokeStyle = '#ff6a2a'; ctx.lineWidth = 8; ctx.beginPath(); ctx.moveTo(-58, -34); ctx.lineTo(-10, -84); ctx.lineTo(40, -84); ctx.lineTo(58, -34); ctx.moveTo(-10, -84); ctx.lineTo(0, -34); ctx.lineTo(-58, -34); ctx.stroke(); ctx.restore();
}

/* ================= CLASSROOM ================= */
const BOARD = { x: 520, y: 130, w: 560, h: 300 };
function classroom(t) {
  layer(.35, () => { vgrad(-200, 0, 1600, 660, [[0, '#f0d9a8'], [1, '#d9a86a']]); ctx.fillStyle = 'rgba(255,255,255,.1)'; for (let y = 440; y < 660; y += 44) ctx.fillRect(-200, y, 1600, 3);
    // windows with sun
    [60, 250].forEach(x => { ctx.save(); rr(x, 110, 160, 300, 8); ctx.clip(); vgrad(x, 110, 160, 300, [[0, '#9fe3ee'], [1, '#ffe9a8']]); glow(x + 80, 300, 160, 'rgba(255,255,200,A)', .9); ctx.restore(); ctx.strokeStyle = INK; ctx.lineWidth = 7; rr(x, 110, 160, 300, 8); ctx.stroke(); ctx.beginPath(); ctx.moveTo(x + 80, 110); ctx.lineTo(x + 80, 410); ctx.moveTo(x, 260); ctx.lineTo(x + 160, 260); ctx.stroke(); });
    // chalkboard
    box(BOARD.x - 14, BOARD.y - 14, BOARD.w + 28, BOARD.h + 28, '#9a6a3a', 8); rr(BOARD.x, BOARD.y, BOARD.w, BOARD.h, 6); ctx.fillStyle = '#25443a'; ctx.fill(); vgrad(BOARD.x, BOARD.y, BOARD.w, BOARD.h, [[0, 'rgba(255,255,255,.08)'], [1, 'rgba(0,0,0,.18)']]);
    box(BOARD.x + 20, BOARD.y + BOARD.h + 12, BOARD.w - 40, 12, '#9a6a3a', 4, 3); ctx.fillStyle = '#fff'; ctx.fillRect(BOARD.x + 60, BOARD.y + BOARD.h + 4, 40, 8);
    // clock, flag, shelf
    circ(1120, 160, 46, '#fff'); ctx.strokeStyle = INK; ctx.lineWidth = 6; ctx.beginPath(); ctx.arc(1120, 160, 46, 0, 7); ctx.stroke(); ctx.lineWidth = 5; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(1120, 160); ctx.lineTo(1120, 128); ctx.moveTo(1120, 160); ctx.lineTo(1142, 168); ctx.stroke();
    box(1100, 300, 170, 14, '#9a6a3a', 4); ['#d9578a', '#2a8c96', '#f2b01e', '#4a6fa5'].forEach((c, i) => box(1110 + i * 36, 250 + (i % 2) * 8, 30, 50 - (i % 2) * 8, c, 3, 3));
  });
  layer(1, () => { vgrad(-300, 640, 1800, 460, [[0, '#b07a46'], [1, '#5a3a22']]); ctx.strokeStyle = 'rgba(0,0,0,.25)'; ctx.lineWidth = 3; for (let i = -12; i <= 12; i++) { ctx.beginPath(); ctx.moveTo(600 + i * 60, 640); ctx.lineTo(600 + i * 190, 1100); ctx.stroke(); } ctx.fillStyle = INK; ctx.fillRect(-300, 636, 1800, 8);
    // back-row desks
    [300, 520, 740, 960].forEach((x, i) => { box(x, 676, 110, 14, '#c9904e', 4, 3); box(x + 10, 690, 8, 40, '#6a6a7a', 2, 3); box(x + 92, 690, 8, 40, '#6a6a7a', 2, 3); });
  });
  layer(1, () => { ctx.save(); ctx.globalCompositeOperation = 'lighter'; const g = ctx.createLinearGradient(160, 110, 560, 800); g.addColorStop(0, 'rgba(255,225,150,.30)'); g.addColorStop(1, 'rgba(255,225,150,0)'); ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(60, 110); ctx.lineTo(410, 110); ctx.lineTo(900, 880); ctx.lineTo(380, 920); ctx.closePath(); ctx.fill(); ctx.restore();
    for (let i = 0; i < 22; i++) { const x = 160 + R(i) * 380 + Math.sin(t * .4 + i) * 20, y = 180 + ((R(i + 9) * 560 + t * (8 + R(i) * 12)) % 560); ctx.fillStyle = 'rgba(255,240,190,.7)'; ctx.beginPath(); ctx.arc(x, y, 1.5 + R(i + 3) * 1.6, 0, 7); ctx.fill(); } });
}
function chalk(s, x, y, size, a = 1) { ctx.save(); ctx.globalAlpha = a * .92; ctx.font = `${size}px 'Comic Sans MS','Marker Felt',cursive`; ctx.fillStyle = '#f4f4ea'; ctx.textAlign = 'left'; ctx.textBaseline = 'middle'; ctx.fillText(s, x, y); ctx.restore(); }
function deskFore() { layer(1, () => { box(500, 722, 190, 22, '#c9904e', 6); box(516, 744, 10, 120, '#6a6a7a', 2, 3); box(664, 744, 10, 120, '#6a6a7a', 2, 3); }); }
function notes(t, x, y, n = 6) { ctx.save(); for (let i = 0; i < n; i++) { const p = ((t * .35) + i / n) % 1; ctx.globalAlpha = Math.sin(Math.PI * p) * .9; txt(i % 2 ? '♪' : '♫', x + Math.sin(p * 7 + i) * 40 + i * 12, y - p * 140, 30, i % 2 ? '#ffd27a' : '#fff', 'center', ['#2a1d3a', 5]); } ctx.restore(); }
