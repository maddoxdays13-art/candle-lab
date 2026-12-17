// usage: node sheet.js <framesDir> <out.png> <cols> [thumbW]  -> contact sheet of every jpg in the dir (sorted), labelled
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [,, dir, out, cols = 6, tw = 270] = process.argv; const th = tw * 16 / 9;
  const files = fs.readdirSync(dir).filter(f => f.endsWith('.jpg')).sort((a, b) => parseFloat(a.replace(/\D*/, '')) - parseFloat(b.replace(/\D*/, '')) || a.localeCompare(b));
  const html = `<body style="margin:0;background:#111;display:grid;grid-template-columns:repeat(${cols},${tw}px);gap:4px">` + files.map(f => `<div style="position:relative"><img src="file://${path.resolve(dir, f)}" width=${tw} height=${th}><span style="position:absolute;left:4px;top:4px;font:bold 14px Arial;color:#0f0;background:#000a;padding:1px 4px">${f.replace('.jpg', '')}</span></div>`).join('') + '</body>';
  fs.writeFileSync('/tmp/_sheet.html', html);
  const b = await chromium.launch({ channel: 'chrome', args: ['--allow-file-access-from-files'] }); const p = await b.newPage({ viewport: { width: cols * (+tw + 4), height: Math.ceil(Math.ceil(files.length / cols) * (th + 4)) } });
  await p.goto('file:///tmp/_sheet.html'); await p.waitForTimeout(800); await p.screenshot({ path: out, fullPage: true }); await b.close();
})();
