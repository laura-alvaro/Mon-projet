// Rendu image par image de scene.html avec Chromium (Playwright), encodage MP4 par ffmpeg.
// Usage :
//   node render.js config.json                  -> vidéo muette output/video_sans_son.mp4
//   node render.js config.json --stills 1,5,9   -> captures PNG dans output/stills/
'use strict';
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const fs = require('fs');
const path = require('path');

const DIR = __dirname;
const FPS = 30;
const cfgPath = path.resolve(process.argv[2] || path.join(DIR, 'config.json'));
const stillsArg = process.argv.indexOf('--stills');
const WORKERS = 4;

function toUrl(p, base) {
  if (!p) return null;
  const abs = path.isAbsolute(p) ? p : path.join(base, p);
  if (!fs.existsSync(abs)) { console.warn('Fichier absent, ignoré : ' + abs); return null; }
  const ext = path.extname(abs).slice(1).toLowerCase().replace('jpg', 'jpeg');
  return `data:image/${ext};base64,` + fs.readFileSync(abs).toString('base64');  // data URL : évite le canvas « tainted »
}

async function newPage(browser, cfg) {
  const page = await browser.newPage({ viewport: { width: 1080, height: 1920 } });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[page]', e.message));
  await page.goto('file://' + path.join(DIR, 'scene.html'));
  const info = await page.evaluate(c => window.setup(c), cfg);
  return { page, info };
}

async function grab(page, t, type = 'image/jpeg') {
  const data = await page.evaluate(([t, type]) => { window.render(t); return document.getElementById('c').toDataURL(type, 0.95); }, [t, type]);
  return Buffer.from(data.split(',')[1], 'base64');
}

(async () => {
  const raw = JSON.parse(fs.readFileSync(cfgPath, 'utf8'));
  const base = path.dirname(cfgPath);
  const cfg = {
    biens: (raw.biens || []).map(b => ({ ...b, photo: toUrl(b.photo, base) })),
    contact: raw.contact || {},
    logo: toUrl(raw.logo, base),
    portrait: toUrl(raw.portrait, base),
    silhouette: toUrl(raw.silhouette, base),
  };
  const out = path.join(DIR, 'output');
  fs.mkdirSync(out, { recursive: true });
  const browser = await chromium.launch();

  if (stillsArg > 0) {
    const times = process.argv[stillsArg + 1].split(',').map(Number);
    fs.mkdirSync(path.join(out, 'stills'), { recursive: true });
    const { page, info } = await newPage(browser, cfg);
    console.log('assets :', JSON.stringify(info));
    for (const t of times) {
      fs.writeFileSync(path.join(out, 'stills', `t${t.toFixed(2).padStart(5, '0')}.png`), await grab(page, t, 'image/png'));
    }
    await browser.close();
    console.log('captures :', times.join(', '));
    return;
  }

  const DUR = 28;
  const total = Math.round(DUR * FPS);
  const per = Math.ceil(total / WORKERS);
  const t0 = Date.now();
  const parts = [];
  await Promise.all([...Array(WORKERS).keys()].map(async w => {
    const a = w * per, b = Math.min(total, a + per);
    const file = path.join(out, `part${w}.mp4`);
    parts[w] = file;
    const { page, info } = await newPage(browser, cfg);
    if (w === 0) console.log('assets :', JSON.stringify(info));
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(FPS), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', '-r', String(FPS), file], { stdio: ['pipe', 'inherit', 'inherit'] });
    for (let f = a; f < b; f++) {
      const buf = await grab(page, f / FPS);
      if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
      if (w === 0 && f % 30 === 0) process.stdout.write(`\r${Math.round((f - a) / (b - a) * 100)} %  `);
    }
    ff.stdin.end();
    await new Promise(r => ff.on('close', r));
    await page.close();
  }));
  await browser.close();
  const list = path.join(out, 'parts.txt');
  fs.writeFileSync(list, parts.map(p => `file '${p}'`).join('\n'));
  execFileSync('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', list, '-c', 'copy', path.join(out, 'video_sans_son.mp4')]);
  parts.forEach(p => fs.unlinkSync(p)); fs.unlinkSync(list);
  console.log(`\nOK output/video_sans_son.mp4 (${total} images, ${((Date.now() - t0) / 1000).toFixed(0)} s)`);
})().catch(e => { console.error(e); process.exit(1); });
