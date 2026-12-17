const { chromium } = require('playwright');
const fs = require('fs'), path = require('path');
(async () => {
  const [,, outDir, fps, ...times] = process.argv;
  const words = JSON.parse(fs.readFileSync(path.join(__dirname, process.env.WORDS || 'words.json')));
  fs.mkdirSync(outDir, { recursive: true });
  const b = await chromium.launch({ channel: process.env.CHROME ? 'chrome' : undefined, args: ['--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1080, height: 1920 } });
  await p.goto('file://' + path.join(__dirname, process.env.SCENE || 'scene.html'));
  await p.evaluate(() => window.ready);
  await p.evaluate(w => window.setWords(w), words);
  const list = times.length ? times.map(Number) : Array.from({ length: Math.round((await p.evaluate(() => window.DUR)) * fps) }, (_, i) => i / fps);
  let n = 0;
  for (const t of list) {
    const b64 = await p.evaluate(t => window.render(t), t);
    fs.writeFileSync(path.join(outDir, times.length ? `t_${t}.jpg` : `f_${String(n).padStart(5, '0')}.jpg`), Buffer.from(b64, 'base64')); n++;
  }
  await b.close();
})();
