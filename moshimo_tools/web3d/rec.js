// 使い方: node rec.js stills "k:t,k:t" out.jpg  /  node rec.js clip k dur outdir
const { chromium } = require('playwright'); const fs = require('fs'); const { execFileSync } = require('child_process');
const D = process.env.DUR ? process.env.DUR.split(',').map(Number) : [6.0,7.3,7.0,6.8,5.8,5.0,6.2,4.9,5.2,6.7,8.1,6.4,4.5,5.2,4.7,5.7];
(async () => {
  const b = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
  const w = process.argv[2] === 'stills' ? 360 : 720;
  const p = await b.newPage({ viewport: { width: w, height: w * 16 / 9 } });
  p.on('pageerror', e => console.log('E', e.message)); p.on('console', m => { if (!/GL Driver|GPU stall/.test(m.text())) console.log('C', m.text()); });
  await p.goto(`http://localhost:8124/${process.env.PAGE || 'itadaki.html'}?w=${w}`); await p.waitForFunction('window.ready', { timeout: 60000 });
  await p.evaluate(() => document.fonts.ready);
  if (process.argv[2] === 'stills') {
    const items = process.argv[3].split(','); fs.mkdirSync('st', { recursive: true }); const files = [];
    for (const [i, it] of items.entries()) { const [k, t] = it.split(':').map(Number); const d = await p.evaluate(([k, t, dd]) => window.renderAt(k, t, dd), [k, t, D[k]]); const f = `st/${i}.jpg`; fs.writeFileSync(f, Buffer.from(d.split(',')[1], 'base64')); files.push(f); }
    execFileSync('ffmpeg', ['-loglevel', 'error', '-y', ...files.flatMap(f => ['-i', f]), '-filter_complex', files.map((_, i) => `[${i}:v]scale=180:320[v${i}]`).join(';') + ';' + files.map((_, i) => `[v${i}]`).join('') + `hstack=inputs=${files.length}`, process.argv[4]]);
  } else {
    const k = +process.argv[3], dur = D[k] + 0.3, out = process.argv[4]; const n = Math.round(dur * 30);
    const ff = require('child_process').spawn('ffmpeg', ['-loglevel', 'error', '-y', '-f', 'image2pipe', '-framerate', '30', '-i', '-', '-vf', 'scale=1080:1920:flags=lanczos', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', out]);
    const t0 = Date.now();
    for (let i = 0; i < n; i++) { const d = await p.evaluate(([k, t, dd]) => window.renderAt(k, t, dd), [k, i / 30, D[k]]); ff.stdin.write(Buffer.from(d.split(',')[1], 'base64')); }
    ff.stdin.end(); await new Promise(r => ff.on('close', r)); console.log('done', out, ((Date.now() - t0) / n).toFixed(0), 'ms/f');
  }
  await b.close();
})();
