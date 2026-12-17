// usage: CHROME=1 NODE_PATH=<playwright node_modules> node render.js <epDir> <outDir> <fps> [t1 t2 ...]
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
(async () => {
  const [,, ep, outDir, fps, ...times] = process.argv;
  const tl = JSON.parse(fs.readFileSync(path.join(ep, 'timeline.json'))); fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ channel: process.env.CHROME ? 'chrome' : undefined, args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  p.on('pageerror', e => console.error('PAGE ERROR', e.message)); p.on('console', m => m.type() === 'error' && console.error('CONSOLE', m.text()));
  await p.goto('file://' + path.resolve(ep, 'scene.html')); await p.evaluate(() => window.ready); await p.evaluate(t => window.setTimeline(t), tl);
  fs.writeFileSync(path.join(ep, 'cues.json'), JSON.stringify(await p.evaluate(() => window.CUEOUT || [])));
  const list = times.length ? times.map(Number) : Array.from({ length: Math.round((await p.evaluate(() => window.DUR)) * fps) }, (_, i) => i / fps);
  let n = 0;
  for (const t of list) { const b64 = await p.evaluate(t => window.render(t), t); fs.writeFileSync(path.join(outDir, times.length ? `t_${t}.jpg` : `f_${String(n).padStart(5, '0')}.jpg`), Buffer.from(b64, 'base64')); n++; }
  await b.close();
})();
