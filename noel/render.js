// Rendu : node render.js [--stills 1,5,9] [--out video.mp4]
// Charge index.html dans Chromium, appelle renderFrame(t) pour chaque image et envoie les PNG à ffmpeg.
const { chromium } = require('playwright');
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');

const dir = __dirname;
const cfg = JSON.parse(fs.readFileSync(path.join(dir, 'config.json'), 'utf8'));
const args = process.argv.slice(2);
const opt = k => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : null; };
const FPS = cfg.fps || 30, DUR = cfg.duree || 28;

(async () => {
  const browser = await chromium.launch({ args: ['--allow-file-access-from-files', '--force-color-profile=srgb'] });
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 }, deviceScaleFactor: 1 });
  page.on('console', m => console.log('[page]', m.text()));
  page.on('pageerror', e => { console.error('[page error]', e.message); process.exitCode = 1; });
  // chemins relatifs des images -> relatifs au dossier noel/
  await page.addInitScript(c => { window.CONFIG = c; }, cfg);
  await page.goto('file://' + path.join(dir, 'index.html'));
  await page.evaluate(() => window.ready);
  const canvas = await page.$('#c');
  const shot = async t => { await page.evaluate(t => window.renderFrame(t), t); return canvas.screenshot({ type: 'png' }); };

  if (args.includes('--cover')) {
    fs.mkdirSync(path.join(dir, 'sortie'), { recursive: true });
    await page.evaluate(() => window.renderCover());
    const f = path.join(dir, 'sortie', 'couverture_1080x1920.png');
    fs.writeFileSync(f, await canvas.screenshot({ type: 'png' }));
    console.log('OK', f); await browser.close(); return;
  }
  const stills = opt('--stills');
  if (stills) {
    const outDir = opt('--dir') || path.join(dir, 'apercus');
    fs.mkdirSync(outDir, { recursive: true });
    for (const s of stills.split(',')) {
      const t = parseFloat(s);
      fs.writeFileSync(path.join(outDir, `t${t.toFixed(2).padStart(5, '0')}.png`), await shot(t));
    }
    console.log('apercus ->', outDir);
    await browser.close(); return;
  }

  const out = opt('--out') || path.join(dir, 'build', 'video_seule.mp4');
  fs.mkdirSync(path.dirname(out), { recursive: true });
  const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-pix_fmt', 'yuv420p', '-tune', 'film',
    '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  const n = Math.round(FPS * DUR), t0 = Date.now();
  for (let i = 0; i < n; i++) {
    const buf = await shot(i / FPS);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
    if (i % 60 === 0) console.log(`image ${i}/${n}  (${((Date.now() - t0) / 1000).toFixed(0)} s)`);
  }
  ff.stdin.end();
  await new Promise(r => ff.on('close', r));
  await browser.close();
  console.log('OK', out);
})();
