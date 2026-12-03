/* Noël iad - « Et si votre plus beau cadeau était une maison ? »
 * Animation 1080x1920 rendue image par image : window.renderFrame(t) dessine l'instant t (s).
 * Tout est déterministe (aucun état entre deux images), ce qui permet un rendu exact et répétable.
 */
'use strict';
const W = 1080, H = 1920;
const cv = document.getElementById('c');
const ctx = cv.getContext('2d');
const CFG = window.CONFIG || { biens: [], contact: {} };

/* ---------- outils ---------- */
const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
const lerp = (a, b, t) => a + (b - a) * t;
const prog = (t, a, b) => clamp((t - a) / (b - a));
const eio = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const eo = t => 1 - Math.pow(1 - t, 3);
const eoq = t => 1 - Math.pow(1 - t, 5);
const ei = t => t * t * t;
const esine = t => -(Math.cos(Math.PI * t) - 1) / 2;
const bump = (t, a, b, c, d) => prog(t, a, b) * (1 - prog(t, c, d)); // monte a->b, descend c->d
function rng(seed) {
  return function () {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function off(w, h) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }

/* ---------- palette ---------- */
const COL = {
  skyTop: '#2C6A9C', skyMid: '#4C92C6', skyLow: '#93CBEE', horizon: '#D3ECFA',
  pastel: '#A9DBF7', pastelLight: '#DDF1FC', blue: '#51B4ED', blueDeep: '#2A78B0',
  navy: '#16365C', navy2: '#2B4D70',
  gold: '#D9B979', goldLight: '#F6E7C1', goldDeep: '#A8854A', champagne: '#EBD3A0',
  beige: '#EADBC8', beigeDeep: '#CDB89C', snow: '#FFFFFF',
};

/* ---------- timeline ---------- */
const N = Math.max(1, CFG.biens.length);
const B0 = 12, B1 = 22, BD = (B1 - B0) / N;
const bienStart = i => B0 + i * BD;
window.TIMELINE = { biens: CFG.biens.map((_, i) => bienStart(i)), BD };

/* ---------- sprites ---------- */
function radialSprite(size, stops) {
  const c = off(size, size), g = c.getContext('2d');
  const gr = g.createRadialGradient(size / 2, size / 2, 0, size / 2, size / 2, size / 2);
  stops.forEach(([o, col]) => gr.addColorStop(o, col));
  g.fillStyle = gr; g.fillRect(0, 0, size, size); return c;
}
const SPR = {
  gold: radialSprite(256, [[0, 'rgba(255,246,222,1)'], [.18, 'rgba(250,224,165,.75)'], [.45, 'rgba(232,192,120,.22)'], [1, 'rgba(225,180,110,0)']]),
  warm: radialSprite(256, [[0, 'rgba(255,236,190,1)'], [.25, 'rgba(255,205,120,.55)'], [1, 'rgba(255,190,100,0)']]),
  white: radialSprite(256, [[0, 'rgba(255,255,255,1)'], [.3, 'rgba(255,255,255,.45)'], [1, 'rgba(255,255,255,0)']]),
  dot: radialSprite(64, [[0, 'rgba(255,255,255,1)'], [.45, 'rgba(255,255,255,.85)'], [1, 'rgba(255,255,255,0)']]),
  bokeh: radialSprite(256, [[0, 'rgba(255,255,255,.55)'], [.7, 'rgba(255,255,255,.42)'], [.85, 'rgba(255,255,255,.18)'], [1, 'rgba(255,255,255,0)']]),
  bokehGold: radialSprite(256, [[0, 'rgba(255,226,170,.55)'], [.7, 'rgba(250,215,150,.4)'], [.85, 'rgba(245,205,140,.15)'], [1, 'rgba(240,200,130,0)']]),
};
SPR.star = (() => {
  const s = 128, c = off(s, s), g = c.getContext('2d'); g.translate(s / 2, s / 2);
  g.globalCompositeOperation = 'lighter';
  for (const [len, wid, a] of [[62, 3.2, 1], [34, 2.2, .7]]) {
    for (let k = 0; k < (len > 40 ? 2 : 2); k++) {
      g.save(); g.rotate(k * Math.PI / 2 + (len > 40 ? 0 : Math.PI / 4));
      const gr = g.createLinearGradient(-len, 0, len, 0);
      gr.addColorStop(0, 'rgba(255,240,200,0)'); gr.addColorStop(.5, `rgba(255,250,235,${a})`); gr.addColorStop(1, 'rgba(255,240,200,0)');
      g.fillStyle = gr; g.beginPath(); g.ellipse(0, 0, len, wid, 0, 0, Math.PI * 2); g.fill(); g.restore();
    }
  }
  g.drawImage(SPR.gold, -40, -40, 80, 80);
  return c;
})();
SPR.grain = (() => {
  const s = 384, c = off(s, s), g = c.getContext('2d'), d = g.createImageData(s, s), r = rng(7);
  for (let i = 0; i < d.data.length; i += 4) { const v = 128 + (r() - .5) * 120; d.data[i] = d.data[i + 1] = d.data[i + 2] = v; d.data[i + 3] = 255; }
  g.putImageData(d, 0, 0); return c;
})();
function spr(img, x, y, size, alpha = 1, comp = 'lighter') {
  if (alpha <= 0.003) return;
  ctx.save(); ctx.globalAlpha = Math.min(1, alpha); ctx.globalCompositeOperation = comp;
  ctx.drawImage(img, x - size / 2, y - size / 2, size, size); ctx.restore();
}

/* ---------- images (photos, logo, portrait) ---------- */
const IMGS = {};
function loadImg(src) {
  return new Promise(res => { if (!src) return res(null); const im = new Image(); im.onload = () => res(im); im.onerror = () => res(null); im.src = src; });
}
window.ready = (async () => {
  await Promise.all([
    document.fonts.load('italic 600 80px Playfair'), document.fonts.load('600 80px Playfair'),
    document.fonts.load('italic 400 80px Playfair'), document.fonts.load('700 80px Playfair'),
    document.fonts.load('500 40px Montserrat'), document.fonts.load('600 40px Montserrat'), document.fonts.load('700 40px Montserrat'),
  ]);
  await document.fonts.ready;
  for (let i = 0; i < CFG.biens.length; i++) {
    const im = await loadImg(CFG.biens[i].photo); IMGS['b' + i] = im;
    if (im) { // fond flouté pré-calculé (pour les photos horizontales montrées en entier)
      const sm = off(54, 96), g = sm.getContext('2d'), r = Math.max(54 / im.width, 96 / im.height);
      g.filter = 'blur(2px)'; g.drawImage(im, (54 - im.width * r) / 2, (96 - im.height * r) / 2, im.width * r, im.height * r);
      IMGS['bb' + i] = sm;
    }
  }
  IMGS.logo = await loadImg(CFG.logo);
  IMGS.portrait = await loadImg(CFG.portrait);
  return true;
})();

/* ---------- texte animé ---------- */
// lines : [{segs:[[texte, couleur]], font, size, y}] ; apparition lettre par lettre douce
function setFont(f, size) { ctx.font = f.replace('{s}', size + 'px'); }
function fitSize(segs, f, size, maxW, ls = 0) {
  const txt = segs.map(s => s[0]).join('');
  for (let s = size; s > 18; s -= 2) { setFont(f, s); ctx.letterSpacing = ls + 'px'; if (ctx.measureText(txt).width <= maxW) return s; }
  return 18;
}
function revealLines(lines, t, t0, tOut, opt = {}) {
  const stagger = opt.stagger ?? 0.028, dur = opt.dur ?? 0.7, rise = opt.rise ?? 26;
  const outA = tOut != null ? 1 - eio(prog(t, tOut, tOut + 0.45)) : 1;
  if (t < t0 || outA <= 0) return;
  const outDy = tOut != null ? -24 * eio(prog(t, tOut, tOut + 0.45)) : 0;
  let k = 0;
  ctx.save();
  ctx.textBaseline = 'alphabetic';
  for (const L of lines) {
    const ls = L.ls || 0;
    const size = L.fit ? fitSize(L.segs, L.font, L.size, L.fit, ls) : L.size;
    setFont(L.font, size); ctx.letterSpacing = ls + 'px';
    const full = L.segs.map(s => s[0]).join('');
    const totalW = ctx.measureText(full).width;
    const align = L.align || 'center';
    let x0 = align === 'center' ? (L.x ?? W / 2) - totalW / 2 : (L.x ?? 0);
    let prefix = '';
    for (const [txt, col] of L.segs) {
      for (const ch of txt) {
        const x = x0 + ctx.measureText(prefix).width;
        prefix += ch;
        const p = eo(prog(t, t0 + k * stagger, t0 + k * stagger + dur));
        k++;
        if (ch === ' ' || p <= 0) continue;
        ctx.globalAlpha = p * outA * (L.alpha ?? 1);
        if (L.shadow !== false) {
          ctx.shadowColor = L.shadowCol || 'rgba(8,36,70,0.55)';
          ctx.shadowBlur = L.shadowBlur ?? 22; ctx.shadowOffsetY = L.shadowY ?? 3;
        }
        ctx.fillStyle = col;
        ctx.fillText(ch, x, L.y + (1 - p) * rise + outDy);
      }
    }
  }
  ctx.restore();
}

/* ---------- neige & particules (espace écran) ---------- */
const FLAKES = (() => {
  const r = rng(11), a = [];
  const layers = [[90, 1.4, 3.0, 55, .55], [45, 3.0, 5.5, 95, .8], [9, 9, 16, 170, .32]];
  layers.forEach(([n, r0, r1, sp, al], li) => {
    for (let i = 0; i < n; i++) a.push({ x: r() * W, y: r() * (H + 200), rad: lerp(r0, r1, r()), sp: sp * lerp(.75, 1.25, r()),
      sway: lerp(15, 45, r()), ph: r() * 6.28, fq: lerp(.3, .8, r()), al: al * lerp(.6, 1, r()), layer: li, crystal: li === 1 && r() < .35, rot: r() * 6.28 });
  });
  return a;
})();
function drawCrystal(x, y, r, rot, a) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.globalAlpha = a;
  ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(1, r * .16); ctx.lineCap = 'round';
  ctx.shadowColor = 'rgba(255,255,255,.8)'; ctx.shadowBlur = 4;
  ctx.beginPath();
  for (let k = 0; k < 6; k++) {
    const an = k * Math.PI / 3, c = Math.cos(an), s = Math.sin(an);
    ctx.moveTo(0, 0); ctx.lineTo(c * r * 1.6, s * r * 1.6);
    const bx = c * r * .9, by = s * r * .9;
    for (const d of [-1, 1]) { const a2 = an + d * .7; ctx.moveTo(bx, by); ctx.lineTo(bx + Math.cos(a2) * r * .55, by + Math.sin(a2) * r * .55); }
  }
  ctx.stroke(); ctx.restore();
}
function drawSnow(t, density = 1, layersMax = 2) {
  ctx.save();
  for (let i = 0; i < FLAKES.length; i++) {
    const f = FLAKES[i];
    if (f.layer > layersMax) continue;
    if ((i * 0.6180339) % 1 > density) continue;
    const y = ((f.y + f.sp * t) % (H + 200)) - 100;
    const x = f.x + Math.sin(t * f.fq + f.ph) * f.sway + t * 6 * (f.layer + 1);
    const xx = ((x % (W + 60)) + W + 60) % (W + 60) - 30;
    if (f.crystal) drawCrystal(xx, y, f.rad * 1.2, f.rot + t * .4 * (i % 2 ? 1 : -1), f.al * .9);
    else spr(SPR.dot, xx, y, f.rad * 2.6, f.al, 'source-over');
  }
  ctx.restore();
}
const DUST = (() => { const r = rng(23), a = []; for (let i = 0; i < 70; i++) a.push({ x: r() * W, y: r() * H, sp: lerp(10, 40, r()), ph: r() * 6.28, s: lerp(6, 18, r()), tw: lerp(1.5, 4, r()) }); return a; })();
function drawDust(t, alpha = 1) {
  for (const d of DUST) {
    const y = ((d.y - d.sp * t) % H + H) % H;
    const x = d.x + Math.sin(t * .5 + d.ph) * 20;
    const tw = .45 + .55 * Math.pow(Math.max(0, Math.sin(t * d.tw + d.ph)), 3);
    spr(SPR.gold, x, y, d.s * 2.2, alpha * tw * .55);
    if (tw > .85) spr(SPR.star, x, y, d.s * 2.4, alpha * (tw - .85) * 4);
  }
}

/* ---------- caméra (scènes 1 à 3) ---------- */
const CAM = [[0, 540, 1150, 1.0], [4, 540, 1185, 1.12], [7.6, 540, 1165, 1.19], [10.4, 540, 930, 1.04], [12.5, 540, 930, 1.09]];
function cam(t) {
  for (let i = 0; i < CAM.length - 1; i++) {
    const a = CAM[i], b = CAM[i + 1];
    if (t <= b[0] || i === CAM.length - 2) { const u = eio(prog(t, a[0], b[0])); return { fx: lerp(a[1], b[1], u), fy: lerp(a[2], b[2], u), s: lerp(a[3], b[3], u) }; }
  }
}
function applyCam(c, par = 1) {
  const s = 1 + (c.s - 1) * par;
  ctx.setTransform(s, 0, 0, s, 540 - c.fx * s + (c.fx - 540) * (1 - par) * s, 1150 - c.fy * s + (c.fy - 1150) * (1 - par) * s);
}
const w2s = (c, x, y) => [(x - c.fx) * c.s + 540, (y - c.fy) * c.s + 1150];

/* ---------- décor ---------- */
function drawBackdrop(t, c) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, COL.skyTop); g.addColorStop(.32, COL.skyMid); g.addColorStop(.6, COL.skyLow); g.addColorStop(.74, COL.horizon); g.addColorStop(1, '#EAF5FC');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  // bokeh de fond (parallaxe)
  applyCam(c, .35);
  const r = rng(5);
  for (let i = 0; i < 22; i++) {
    const x = r() * W, y = lerp(150, 1250, r()), s = lerp(60, 190, r()), gold = r() < .55, ph = r() * 6.28;
    const a = (.10 + .08 * Math.sin(t * .7 + ph)) * (gold ? 1 : .8);
    spr(gold ? SPR.bokehGold : SPR.bokeh, x + Math.sin(t * .2 + ph) * 12, y, s, a, 'screen');
  }
  applyCam(c);
  // halo chaud derrière le cadeau
  spr(SPR.warm, 560, 1180, 1100, .28, 'screen');
  // sol enneigé
  ctx.save();
  const fg = ctx.createLinearGradient(0, 1330, 0, 1950);
  fg.addColorStop(0, 'rgba(255,255,255,0)'); fg.addColorStop(.12, 'rgba(250,253,255,.95)'); fg.addColorStop(1, '#E3F0FA');
  ctx.fillStyle = fg;
  ctx.beginPath(); ctx.moveTo(-300, 1360);
  ctx.bezierCurveTo(200, 1320, 800, 1335, 1400, 1355); ctx.lineTo(1400, 2300); ctx.lineTo(-300, 2300); ctx.closePath(); ctx.fill();
  ctx.restore();
}

function goldGrad(x0, y0, x1, y1, k = 1) {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, shade('#F7E8C4', k)); g.addColorStop(.35, shade('#D7B677', k)); g.addColorStop(.55, shade('#F3DFAE', k)); g.addColorStop(1, shade('#B08D50', k));
  return g;
}
function shade(hex, k) {
  const n = parseInt(hex.slice(1), 16); let r = n >> 16, g = n >> 8 & 255, b = n & 255;
  r = clamp(Math.round(r * k), 0, 255); g = clamp(Math.round(g * k), 0, 255); b = clamp(Math.round(b * k), 0, 255);
  return `rgb(${r},${g},${b})`;
}

// Guirlande lumineuse (chaînette) entre deux points
function garland(t, x0, y0, x1, y1, sag, n, seed, size = 1, wire = 'rgba(40,60,80,.35)') {
  const pt = u => [lerp(x0, x1, u), lerp(y0, y1, u) + sag * 4 * u * (1 - u)];
  ctx.save(); ctx.strokeStyle = wire; ctx.lineWidth = 2 * size; ctx.beginPath();
  for (let i = 0; i <= 40; i++) { const [x, y] = pt(i / 40); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); }
  ctx.stroke(); ctx.restore();
  const r = rng(seed);
  for (let i = 0; i < n; i++) {
    const u = (i + .5) / n, [x, y] = pt(u), ph = r() * 6.28;
    const tw = .65 + .35 * Math.sin(t * 2.4 + ph);
    spr(SPR.warm, x, y + 6 * size, 70 * size, .55 * tw);
    ctx.save(); ctx.fillStyle = '#FFF4D6'; ctx.globalAlpha = .8 + .2 * tw; ctx.beginPath(); ctx.arc(x, y + 6 * size, 5 * size, 0, 7); ctx.fill(); ctx.restore();
  }
}

function drawTree(t, cx, base, h, wBase, seed = 3, lights = true) {
  const r = rng(seed);
  const tiers = 6, top = base - h;
  // tronc
  ctx.fillStyle = '#6D5644'; ctx.fillRect(cx - 22, base - 40, 44, 50);
  for (let i = 0; i < tiers; i++) {
    const u0 = i / tiers, u1 = (i + 1.25) / tiers;
    const yTop = top + h * u0 * .92, yBot = top + h * Math.min(1, u1) * .96;
    const hw = wBase * (0.18 + 0.82 * Math.min(1, u1)) / 2;
    const g = ctx.createLinearGradient(cx - hw, 0, cx + hw, 0);
    g.addColorStop(0, '#3E7486'); g.addColorStop(.45, '#2B5A6C'); g.addColorStop(1, '#1D4252');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(cx, yTop - (i ? 10 : 0));
    ctx.quadraticCurveTo(cx - hw * .45, yTop + (yBot - yTop) * .55, cx - hw, yBot);
    const sc = 5;
    for (let k = 0; k < sc; k++) { const xa = cx - hw + (2 * hw) * (k + 1) / sc; ctx.quadraticCurveTo(xa - hw / sc, yBot + 20, xa, yBot); }
    ctx.quadraticCurveTo(cx + hw * .45, yTop + (yBot - yTop) * .55, cx, yTop - (i ? 10 : 0));
    ctx.fill();
    // neige sur le bord inférieur
    ctx.save(); ctx.strokeStyle = 'rgba(255,255,255,.9)'; ctx.lineWidth = 7; ctx.lineCap = 'round';
    ctx.beginPath(); ctx.moveTo(cx - hw, yBot);
    for (let k = 0; k < sc; k++) { const xa = cx - hw + (2 * hw) * (k + 1) / sc; ctx.quadraticCurveTo(xa - hw / sc, yBot + 16, xa, yBot); }
    ctx.stroke(); ctx.restore();
  }
  // boules
  for (let i = 0; i < 16; i++) {
    const u = .18 + .78 * r(), y = top + h * u * .95, hw = wBase * (0.18 + 0.82 * u) / 2 * .8;
    const x = cx + (r() * 2 - 1) * hw, gold = r() < .6, rad = lerp(11, 17, r());
    const g = ctx.createRadialGradient(x - rad * .35, y - rad * .35, 1, x, y, rad);
    if (gold) { g.addColorStop(0, '#FFF6DA'); g.addColorStop(.5, '#D8B676'); g.addColorStop(1, '#9A783E'); }
    else { g.addColorStop(0, '#FFFFFF'); g.addColorStop(.6, '#CFE9FA'); g.addColorStop(1, '#86B9DA'); }
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, rad, 0, 7); ctx.fill();
  }
  // guirlande lumineuse en spirale
  if (lights) {
    for (let k = 0; k < 5; k++) {
      const yA = top + h * (.2 + k * .16), yB = yA + h * .1;
      const hwA = wBase * (0.18 + 0.82 * ((yA - top) / h)) / 2 * .85, hwB = wBase * (0.18 + 0.82 * ((yB - top) / h)) / 2 * .85;
      for (let j = 0; j < 9; j++) {
        const u = j / 8, x = lerp(cx - hwA, cx + hwB, u), y = lerp(yA, yB, u) + Math.sin(u * Math.PI) * 18;
        const tw = .6 + .4 * Math.sin(t * 2.2 + j * 1.7 + k * 2.3);
        spr(SPR.warm, x, y, 58, .6 * tw);
        ctx.fillStyle = '#FFF2CF'; ctx.beginPath(); ctx.arc(x, y, 4, 0, 7); ctx.fill();
      }
    }
  }
  // étoile
  const sy = top - 18, rot = Math.sin(t * .8) * .05;
  spr(SPR.gold, cx, sy, 260, .55 + .15 * Math.sin(t * 2));
  ctx.save(); ctx.translate(cx, sy); ctx.rotate(rot);
  ctx.beginPath();
  for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? 17 : 42; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
  ctx.closePath(); ctx.fillStyle = goldGrad(-40, -40, 40, 40, 1.05); ctx.fill(); ctx.restore();
  spr(SPR.star, cx, sy, 150 + 30 * Math.sin(t * 3), .7);
}

function drawSmallGift(x, base, w, h, body, ribbon, d = 30) {
  const top = base - h;
  ctx.fillStyle = body; ctx.fillRect(x - w / 2, top, w, h);
  ctx.fillStyle = shade(body, .82); ctx.beginPath(); ctx.moveTo(x + w / 2, top); ctx.lineTo(x + w / 2 + d, top - d * .7); ctx.lineTo(x + w / 2 + d, base - d * .7); ctx.lineTo(x + w / 2, base); ctx.fill();
  ctx.fillStyle = shade(body, 1.08); ctx.beginPath(); ctx.moveTo(x - w / 2, top); ctx.lineTo(x + w / 2, top); ctx.lineTo(x + w / 2 + d, top - d * .7); ctx.lineTo(x - w / 2 + d, top - d * .7); ctx.fill();
  ctx.fillStyle = ribbon; ctx.fillRect(x - 8, top, 16, h);
  ctx.beginPath(); ctx.moveTo(x - 8, top); ctx.lineTo(x + 8, top); ctx.lineTo(x + 8 + d, top - d * .7); ctx.lineTo(x - 8 + d, top - d * .7); ctx.fill();
  ctx.save(); ctx.translate(x + d / 2, top - d * .35); ctx.fillStyle = ribbon;
  for (const s of [-1, 1]) { ctx.beginPath(); ctx.ellipse(s * 16, -8, 18, 10, s * -.5, 0, 7); ctx.fill(); }
  ctx.restore();
}

function drawBauble(t, x, len, rad, ph, col = 'gold') {
  const sw = Math.sin(t * 1.1 + ph) * .05;
  ctx.save(); ctx.translate(x, -60); ctx.rotate(sw);
  ctx.strokeStyle = 'rgba(235,215,170,.8)'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, len); ctx.stroke();
  ctx.fillStyle = goldGrad(-10, len, 10, len + 16); ctx.fillRect(-10, len, 20, 16);
  const cy = len + 16 + rad;
  const g = ctx.createRadialGradient(-rad * .35, cy - rad * .4, 2, 0, cy, rad);
  if (col === 'gold') { g.addColorStop(0, '#FFF7DE'); g.addColorStop(.45, '#DDBD80'); g.addColorStop(1, '#8F6D36'); }
  else { g.addColorStop(0, '#FFFFFF'); g.addColorStop(.5, '#BFE2F8'); g.addColorStop(1, '#5E9CC6'); }
  ctx.fillStyle = g; ctx.beginPath(); ctx.arc(0, cy, rad, 0, 7); ctx.fill();
  ctx.globalAlpha = .7; ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(-rad * .38, cy - rad * .42, rad * .18, rad * .1, -.6, 0, 7); ctx.fill();
  ctx.restore();
  spr(SPR.star, x - rad * .38 + Math.sin(t * 1.1 + ph) * -len * .05, -60 + len + 16 + rad * .58, 60, .35 + .3 * Math.sin(t * 2 + ph));
}

/* ---------- le cadeau ---------- */
const G = { cx: 540, by: 1400, hw: 200, h: 270, dx: 56, dy: -38, lidH: 80, lidO: 14 };
G.top = G.by - G.h;                        // 1130
const sidePt = (u, v) => [G.cx + G.hw + G.dx * u, G.top + G.dy * u + v * G.h];
function poly(pts, fill) { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.closePath(); if (fill) { ctx.fillStyle = fill; ctx.fill(); } }

function boxColors() {
  const front = ctx.createLinearGradient(G.cx - G.hw, G.top, G.cx + G.hw, G.by);
  front.addColorStop(0, '#C4E6FA'); front.addColorStop(.55, '#9FD4F4'); front.addColorStop(1, '#84C3EC');
  return front;
}
function drawBoxInterior(t, glow) {
  const { cx, hw, dx, dy, top } = G;
  poly([[cx - hw, top], [cx + hw, top], [cx + hw + dx, top + dy], [cx - hw + dx, top + dy]], '#6FA9D3');
  if (glow > 0) {
    ctx.save(); ctx.globalAlpha = glow;
    const g = ctx.createRadialGradient(cx + dx / 2, top + dy / 2, 5, cx + dx / 2, top + dy / 2, 260);
    g.addColorStop(0, '#FFFBEA'); g.addColorStop(.4, '#FBE3A6'); g.addColorStop(1, '#E3BC74');
    poly([[cx - hw, top], [cx + hw, top], [cx + hw + dx, top + dy], [cx - hw + dx, top + dy]], g);
    ctx.restore();
  }
}
function drawBoxBody(t, rib) {
  const { cx, hw, dx, dy, top, by, h } = G;
  // ombre au sol
  ctx.save(); const sg = ctx.createRadialGradient(cx + 20, by + 6, 10, cx + 20, by + 6, 330);
  sg.addColorStop(0, 'rgba(40,80,120,.32)'); sg.addColorStop(1, 'rgba(40,80,120,0)');
  ctx.fillStyle = sg; ctx.beginPath(); ctx.ellipse(cx + 20, by + 4, 330, 46, 0, 0, 7); ctx.fill(); ctx.restore();
  poly([[cx - hw, top], [cx + hw, top], [cx + hw, by], [cx - hw, by]], boxColors());
  const sideG = ctx.createLinearGradient(cx + hw, 0, cx + hw + dx, 0); sideG.addColorStop(0, '#6EAFDB'); sideG.addColorStop(1, '#5C9DCB');
  poly([sidePt(0, 0), sidePt(1, 0), sidePt(1, 1), sidePt(0, 1)], sideG);
  // reflet satiné
  ctx.save(); ctx.globalAlpha = .25; const hl = ctx.createLinearGradient(cx - hw, top, cx - hw + 160, top + 220);
  hl.addColorStop(0, '#fff'); hl.addColorStop(1, 'rgba(255,255,255,0)'); poly([[cx - hw, top], [cx + hw, top], [cx + hw, by], [cx - hw, by]], hl); ctx.restore();
  // ruban (rib = 0 posé, 1 retiré) : les bandes remontent vers le haut
  if (rib < 1) {
    const L = h * (1 - rib);
    poly([[cx - 26, top], [cx + 26, top], [cx + 26, top + L], [cx - 26, top + L]], goldGrad(cx - 26, 0, cx + 26, 0));
    ctx.fillStyle = 'rgba(120,90,40,.25)'; ctx.fillRect(cx - 26, top, 3, L); ctx.fillRect(cx + 23, top, 3, L);
    poly([sidePt(.41, 0), sidePt(.59, 0), sidePt(.59, 1 - rib), sidePt(.41, 1 - rib)], goldGrad(cx + hw, 0, cx + hw + dx, 0, .82));
  }
}
// couvercle, dessiné autour de son centre (pour pouvoir le soulever/pivoter)
function drawLid(t, rib, lift, rot, alpha) {
  if (alpha <= 0) return;
  const { cx, hw, dx, dy, top, lidH, lidO } = G;
  const fx0 = cx - hw - lidO, fx1 = cx + hw + lidO, fy0 = top - lidH + 10, fy1 = top + 10;
  const pcx = cx + dx / 2, pcy = (fy0 + fy1) / 2 + dy / 2;
  ctx.save(); ctx.globalAlpha = alpha;
  ctx.translate(pcx + lift * .25, pcy - lift); ctx.rotate(rot); ctx.translate(-pcx, -pcy);
  const topF = [[fx0, fy0], [fx1, fy0], [fx1 + dx, fy0 + dy], [fx0 + dx, fy0 + dy]];
  const frontF = [[fx0, fy0], [fx1, fy0], [fx1, fy1], [fx0, fy1]];
  const sideF = [[fx1, fy0], [fx1 + dx, fy0 + dy], [fx1 + dx, fy1 + dy], [fx1, fy1]];
  const tg = ctx.createLinearGradient(fx0, fy0 + dy, fx1, fy0); tg.addColorStop(0, '#E2F3FD'); tg.addColorStop(1, '#B5DFF7');
  poly(topF, tg);
  const fg = ctx.createLinearGradient(0, fy0, 0, fy1); fg.addColorStop(0, '#B7E0F8'); fg.addColorStop(1, '#8CC8EE');
  poly(frontF, fg);
  poly(sideF, '#679FCC');
  // ombre du couvercle sur la boîte
  if (lift < 2) { ctx.fillStyle = 'rgba(30,70,110,.18)'; ctx.fillRect(cx - hw, fy1, hw * 2, 14); }
  if (rib < 1) {
    const k = 1 - rib; // bandes du couvercle qui se rétractent vers le centre
    const P = (u, v) => [lerp(fx0, fx1, u) + dx * v, fy0 + dy * v];
    const mid = .5 + 26 / (fx1 - fx0) * 0, bw = 26 / (fx1 - fx0);
    poly([P(.5 - bw, 0), P(.5 + bw, 0), P(.5 + bw, 1), P(.5 - bw, 1)].map(([x, y], i) => [x, y]), goldGrad(cx - 30, 0, cx + 30, 0, 1.05));
    // bande gauche-droite sur le dessus
    const hv = .5, hwv = .13;
    poly([P(.5 - .5 * k, hv - hwv), P(.5 + .5 * k, hv - hwv), P(.5 + .5 * k, hv + hwv), P(.5 - .5 * k, hv + hwv)], goldGrad(fx0, 0, fx1, 0, 1.08));
    poly([[cx - 26, fy0], [cx + 26, fy0], [cx + 26, fy0 + (fy1 - fy0) * Math.min(1, k * 1.2)], [cx - 26, fy0 + (fy1 - fy0) * Math.min(1, k * 1.2)]], goldGrad(cx - 26, 0, cx + 26, 0));
    const sp = (u, v) => [fx1 + dx * u, fy0 + dy * u + (fy1 - fy0) * v];
    poly([sp(.41, 0), sp(.59, 0), sp(.59, k), sp(.41, k)], goldGrad(fx1, 0, fx1 + dx, 0, .82));
  }
  ctx.restore();
  return [pcx + lift * .25, pcy - lift + dy / 2 - 6];
}
// noeud doré
function drawBow(x, y, sc, rot, alpha, loosen) {
  if (alpha <= 0 || sc <= 0) return;
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc);
  for (const s of [-1, 1]) {
    // pans
    ctx.beginPath(); ctx.moveTo(0, 0);
    ctx.bezierCurveTo(s * 20, 30, s * 40, 60 + loosen * 20, s * 62, 92 + loosen * 30);
    ctx.lineTo(s * 40, 98 + loosen * 30); ctx.bezierCurveTo(s * 26, 62, s * 12, 30, 0, 6); ctx.closePath();
    ctx.fillStyle = goldGrad(0, 0, s * 60, 100, .92); ctx.fill();
    // boucles
    const ow = 1 + loosen * .25;
    ctx.beginPath(); ctx.moveTo(0, 0);
    ctx.bezierCurveTo(s * 50 * ow, -70 * ow, s * 125 * ow, -50 * ow, s * 108 * ow, -6);
    ctx.bezierCurveTo(s * 95 * ow, 22, s * 40, 16, 0, 0); ctx.closePath();
    ctx.fillStyle = goldGrad(s * 20, -60, s * 110, 10, 1.02); ctx.fill();
    ctx.beginPath(); ctx.moveTo(s * 6, -2);
    ctx.bezierCurveTo(s * 45 * ow, -46 * ow, s * 95 * ow, -34 * ow, s * 88 * ow, -6);
    ctx.bezierCurveTo(s * 70 * ow, 6, s * 35, 6, s * 6, -2); ctx.closePath();
    ctx.fillStyle = 'rgba(140,105,50,.35)'; ctx.fill();
  }
  ctx.beginPath(); ctx.ellipse(0, -2, 22, 17, 0, 0, 7); ctx.fillStyle = goldGrad(-20, -18, 20, 16, 1.05); ctx.fill();
  ctx.restore();
}
// ruban qui s'envole (ondulation torsadée)
function drawFlyingRibbon(t, x, y, p, alpha) {
  if (alpha <= 0) return;
  const L = 200 + 900 * p, n = 60;
  const pts = [];
  for (let i = 0; i <= n; i++) {
    const s = i / n;
    const px = x + Math.sin(s * 5 + t * 3) * 110 * s + 60 * s * Math.sin(t * 1.3);
    const py = y - 300 * p - L * s + 40 * Math.sin(s * 3 + t * 2);
    const tw = Math.cos(s * 9 - t * 5);
    pts.push([px, py, tw]);
  }
  ctx.save(); ctx.globalAlpha = alpha;
  for (let i = 0; i < n; i++) {
    const [x0, y0, t0] = pts[i], [x1, y1, t1] = pts[i + 1];
    const w0 = 15 * Math.abs(t0) + 2, w1 = 15 * Math.abs(t1) + 2;
    const k = t0 > 0 ? 1.08 : .78;
    ctx.fillStyle = shade(t0 > 0 ? '#EFD9A3' : '#C9A764', k);
    ctx.beginPath(); ctx.moveTo(x0 - w0, y0); ctx.lineTo(x1 - w1, y1); ctx.lineTo(x1 + w1, y1); ctx.lineTo(x0 + w0, y0); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
  for (let i = 0; i < 6; i++) { const q = pts[Math.floor(n * (i + .5) / 6)]; spr(SPR.star, q[0], q[1], 40, alpha * .5 * (.5 + .5 * Math.sin(t * 6 + i))); }
}

/* ---------- maison miniature 3D (illustration symbolique) ---------- */
const HOUSE = (() => {
  const F = [];
  const wall = '#F3E9DA', wall2 = '#EADBC8';
  const win = (x0, x1, y0, y1, z) => [[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]];
  const winX = (z0, z1, y0, y1, x) => [[x, y0, z0], [x, y0, z1], [x, y1, z1], [x, y1, z0]];
  F.push({ p: [[-1, 0, .8], [1, 0, .8], [1, 1.2, .8], [-1, 1.2, .8]], c: wall, ctr: [0, 1, 0],
    win: [win(-.78, -.36, .52, .96, .8), win(.36, .78, .52, .96, .8)], door: win(-.17, .17, 0, .78, .8) });
  F.push({ p: [[1, 0, -.8], [-1, 0, -.8], [-1, 1.2, -.8], [1, 1.2, -.8]], c: wall, ctr: [0, 1, 0], win: [win(-.6, -.2, .52, .96, -.8), win(.2, .6, .52, .96, -.8)] });
  F.push({ p: [[1, 0, .8], [1, 0, -.8], [1, 1.2, -.8], [1, 2.0, 0], [1, 1.2, .8]], c: wall2, ctr: [0, 1, 0], win: [winX(-.24, .24, .5, .92, 1)], round: [1, 1.52, 0] });
  F.push({ p: [[-1, 0, -.8], [-1, 0, .8], [-1, 1.2, .8], [-1, 2.0, 0], [-1, 1.2, -.8]], c: wall2, ctr: [0, 1, 0], win: [winX(-.24, .24, .5, .92, -1)], round: [-1, 1.52, 0] });
  F.push({ p: [[-1.14, 1.04, .96], [1.14, 1.04, .96], [1.14, 2.06, 0], [-1.14, 2.06, 0]], c: '#F7FBFE', ctr: [0, 1, 0], roof: 1 });
  F.push({ p: [[1.14, 1.04, -.96], [-1.14, 1.04, -.96], [-1.14, 2.06, 0], [1.14, 2.06, 0]], c: '#F7FBFE', ctr: [0, 1, 0], roof: 1 });
  const cx0 = .42, cx1 = .7, cz0 = -.6, cz1 = -.32, cy0 = 1.3, cy1 = 2.32, cc = [.56, 1.8, -.46], ch = '#C9B396';
  F.push({ p: [[cx0, cy0, cz1], [cx1, cy0, cz1], [cx1, cy1, cz1], [cx0, cy1, cz1]], c: ch, ctr: cc, chim: 1 });
  F.push({ p: [[cx1, cy0, cz0], [cx0, cy0, cz0], [cx0, cy1, cz0], [cx1, cy1, cz0]], c: ch, ctr: cc, chim: 1 });
  F.push({ p: [[cx1, cy0, cz1], [cx1, cy0, cz0], [cx1, cy1, cz0], [cx1, cy1, cz1]], c: ch, ctr: cc, chim: 1 });
  F.push({ p: [[cx0, cy0, cz0], [cx0, cy0, cz1], [cx0, cy1, cz1], [cx0, cy1, cz0]], c: ch, ctr: cc, chim: 1 });
  F.push({ p: [[cx0 - .03, cy1, cz1 + .03], [cx1 + .03, cy1, cz1 + .03], [cx1 + .03, cy1, cz0 - .03], [cx0 - .03, cy1, cz0 - .03]], c: '#FFFFFF', ctr: [.56, 1.0, -.46], chim: 1 });
  return F;
})();
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const norm = a => { const l = Math.hypot(...a) || 1; return [a[0] / l, a[1] / l, a[2] / l]; };
const LIGHT = norm([-.55, .75, .65]);

function makeProj(th, tilt, S, ox, oy, D = 7) {
  const c = Math.cos(th), s = Math.sin(th), ct = Math.cos(tilt), st = Math.sin(tilt);
  const view = ([x, y, z]) => { const x1 = x * c + z * s, z1 = -x * s + z * c; return [x1, y * ct - z1 * st, y * st + z1 * ct]; };
  const scr = v => { const k = D / (D - v[2]); return [ox + v[0] * S * k, oy - v[1] * S * k]; };
  return { view, scr, P: p => scr(view(p)) };
}
function drawMiniTree(x, y, s) {
  ctx.fillStyle = '#2E5E70';
  for (let i = 0; i < 3; i++) { const yy = y - s * (.25 + i * .32), w = s * (.42 - i * .1); ctx.beginPath(); ctx.moveTo(x, yy - s * .5); ctx.lineTo(x - w, yy); ctx.lineTo(x + w, yy); ctx.fill(); }
  ctx.fillStyle = 'rgba(255,255,255,.9)';
  for (let i = 0; i < 3; i++) { const yy = y - s * (.25 + i * .32), w = s * (.42 - i * .1); ctx.fillRect(x - w * .8, yy - 3, w * 1.6, 4); }
}
function drawHouse(t, ox, oy, S, th, alpha, glow) {
  if (alpha <= 0 || S <= 1) return;
  const tilt = .28, pr = makeProj(th, tilt, S, ox, oy);
  ctx.save(); ctx.globalAlpha = alpha;
  // socle enneigé
  const ring = (rad, y) => { const a = []; for (let i = 0; i < 48; i++) { const an = i / 48 * Math.PI * 2; a.push(pr.P([Math.cos(an) * rad, y, Math.sin(an) * rad])); } return a; };
  poly(ring(1.75, -.16), '#CFE3F2');
  const top = ring(1.75, 0);
  const bg = ctx.createLinearGradient(ox - S * 1.7, oy, ox + S * 1.7, oy); bg.addColorStop(0, '#FFFFFF'); bg.addColorStop(1, '#E4F0FA');
  poly(top, bg);
  // petits sapins sur le socle, triés par profondeur
  const trees = [[-1.42, .55, .55], [1.4, -.55, .6], [1.25, .95, .42], [-1.25, -.9, .48]].map(([x, z, h]) => { const v = pr.view([x, 0, z]); return { v, h, s: pr.scr(v) }; });
  trees.filter(o => o.v[2] < 0).forEach(o => drawMiniTree(o.s[0], o.s[1], o.h * S * 1.1));
  // faces
  const faces = HOUSE.map(f => {
    const V = f.p.map(pr.view);
    let n = norm(cross(sub(V[1], V[0]), sub(V[2], V[0])));
    const cen = V.reduce((a, v) => [a[0] + v[0] / V.length, a[1] + v[1] / V.length, a[2] + v[2] / V.length], [0, 0, 0]);
    if (dot(n, sub(cen, pr.view(f.ctr))) < 0) n = n.map(x => -x);
    const vis = dot(n, sub([0, 0, 7], cen)) > 0;
    return { f, V, n, cen, vis, depth: cen[2] };
  }).filter(o => o.vis).sort((a, b) => a.depth - b.depth);
  const glows = [];
  for (const o of faces) {
    const lum = Math.min(1.06, .8 + .3 * Math.max(0, dot(o.n, LIGHT)));
    const pts = o.V.map(pr.scr);
    poly(pts, shade(o.f.c, lum));
    if (o.f.roof) { // dégradé de neige + bord de toit
      const m0 = [(pts[0][0] + pts[1][0]) / 2, (pts[0][1] + pts[1][1]) / 2], m1 = [(pts[2][0] + pts[3][0]) / 2, (pts[2][1] + pts[3][1]) / 2];
      const rg = ctx.createLinearGradient(m0[0], m0[1], m1[0], m1[1]);
      rg.addColorStop(0, 'rgba(160,195,225,.35)'); rg.addColorStop(.25, 'rgba(255,255,255,0)'); rg.addColorStop(.8, 'rgba(255,255,255,0)'); rg.addColorStop(1, 'rgba(150,185,215,.3)');
      poly(pts, rg);
      ctx.strokeStyle = 'rgba(120,160,200,.45)'; ctx.lineWidth = Math.max(1, S * .015); ctx.beginPath(); ctx.moveTo(...pts[2]); ctx.lineTo(...pts[3]); ctx.stroke();
      ctx.strokeStyle = 'rgba(70,110,150,.55)'; ctx.lineWidth = Math.max(1.5, S * .025);
      ctx.beginPath(); ctx.moveTo(...pts[0]); ctx.lineTo(...pts[1]); ctx.stroke();
    }
    const winFill = (q) => {
      const ps = q.map(pr.P), cxw = ps.reduce((a, p) => a + p[0], 0) / 4, cyw = ps.reduce((a, p) => a + p[1], 0) / 4;
      const g = ctx.createRadialGradient(cxw, cyw, 1, cxw, cyw, S * .35);
      g.addColorStop(0, '#FFF6D2'); g.addColorStop(.6, '#FFD27E'); g.addColorStop(1, '#E9A853');
      poly(ps, g); ctx.strokeStyle = 'rgba(255,255,255,.95)'; ctx.lineWidth = Math.max(1.5, S * .03); ctx.stroke();
      ctx.beginPath(); ctx.moveTo((ps[0][0] + ps[1][0]) / 2, (ps[0][1] + ps[1][1]) / 2); ctx.lineTo((ps[2][0] + ps[3][0]) / 2, (ps[2][1] + ps[3][1]) / 2);
      ctx.moveTo((ps[0][0] + ps[3][0]) / 2, (ps[0][1] + ps[3][1]) / 2); ctx.lineTo((ps[1][0] + ps[2][0]) / 2, (ps[1][1] + ps[2][1]) / 2);
      ctx.lineWidth = Math.max(1, S * .018); ctx.stroke();
      glows.push([cxw, cyw]);
    };
    (o.f.win || []).forEach(winFill);
    if (o.f.door) {
      const ps = o.f.door.map(pr.P); poly(ps, shade('#2E5F86', lum));
      const kn = pr.P([.1, .4, .801]); ctx.fillStyle = '#E9CF95'; ctx.beginPath(); ctx.arc(kn[0], kn[1], Math.max(1.5, S * .028), 0, 7); ctx.fill();
      // couronne sur la porte
      const wr = pr.P([0, .6, .805]); ctx.strokeStyle = '#3F7A62'; ctx.lineWidth = Math.max(2, S * .05); ctx.beginPath(); ctx.arc(wr[0], wr[1], S * .08, 0, 7); ctx.stroke();
      ctx.fillStyle = '#D9B979'; ctx.beginPath(); ctx.arc(wr[0], wr[1] + S * .08, S * .025, 0, 7); ctx.fill();
    }
    if (o.f.round) {
      const [x, y, z] = o.f.round, ps = [];
      for (let i = 0; i < 20; i++) { const a = i / 20 * Math.PI * 2; ps.push(pr.P([x, y + Math.sin(a) * .13, z + Math.cos(a) * .13])); }
      poly(ps, '#FFE3A3'); ctx.strokeStyle = '#fff'; ctx.lineWidth = Math.max(1.2, S * .025); ctx.stroke();
      glows.push(pr.P(o.f.round));
    }
  }
  trees.filter(o => o.v[2] >= 0).forEach(o => drawMiniTree(o.s[0], o.s[1], o.h * S * 1.1));
  ctx.restore();
  for (const [x, y] of glows) spr(SPR.warm, x, y, S * 1.1, .55 * glow * alpha);
}

/* ---------- photos des biens ---------- */
function coverDraw(img, sc, panX, panY) {
  const r = Math.max(W / img.width, H / img.height) * sc;
  const w = img.width * r, h = img.height * r;
  ctx.drawImage(img, (W - w) / 2 + panX, (H - h) / 2 + panY, w, h);
}
function drawPlaceholder(i, sc) {
  ctx.save(); ctx.translate(W / 2, H / 2); ctx.scale(sc, sc); ctx.translate(-W / 2, -H / 2);
  const g = ctx.createLinearGradient(0, 0, W, H);
  g.addColorStop(0, ['#8FA9BF', '#A79C8C', '#8E9FB0'][i % 3]); g.addColorStop(1, ['#3F5E78', '#5E5446', '#41566B'][i % 3]);
  ctx.fillStyle = g; ctx.fillRect(-40, -40, W + 80, H + 80);
  ctx.strokeStyle = 'rgba(255,255,255,.55)'; ctx.setLineDash([18, 14]); ctx.lineWidth = 4; ctx.strokeRect(110, 620, W - 220, 460); ctx.setLineDash([]);
  ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.textAlign = 'center';
  setFont('600 {s} Montserrat', 46); ctx.fillText(`PHOTO DU BIEN ${i + 1}`, W / 2, 830);
  setFont('500 {s} Montserrat', 32); ctx.fillText('à remplacer par votre photo', W / 2, 890);
  ctx.restore();
}
function roundRect(x, y, w, h, r) { ctx.beginPath(); ctx.roundRect(x, y, w, h, r); }
const DPE_COL = { A: '#009C6D', B: '#52B153', C: '#A5CC74', D: '#F4E70F', E: '#F0B50F', F: '#EB8235', G: '#D7221F' };
function drawBienCard(b, i, t, s0, s1) {
  const pin = eoq(prog(t, s0 + .35, s0 + 1.0)), pout = eio(prog(t, s1 - .45, s1 - .05));
  const a = pin * (1 - pout);
  if (a <= 0) return;
  const extra = b.atouts ? 50 : 0;               // ligne optionnelle d'atouts fournis par Laura
  const hC = 376 + extra, base = 1524 - hC;      // le bas de la fiche reste au-dessus de la zone d'interface
  const x = 76, wC = 868, y0 = base + (1 - pin) * 70 - pout * 30;
  ctx.save(); ctx.globalAlpha = a;
  ctx.shadowColor = 'rgba(10,30,60,.35)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 14;
  roundRect(x, y0, wC, hC, 34); ctx.fillStyle = 'rgba(255,255,255,.94)'; ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.strokeStyle = 'rgba(205,170,105,.9)'; ctx.lineWidth = 2.5; roundRect(x + 10, y0 + 10, wC - 20, hC - 20, 26); ctx.stroke();
  ctx.restore();
  const L = x + 54, maxW = wC - 108, oy = y0 - 1148;
  const line = (segs, font, size, y, d, ex = {}) => revealLines([{ segs, font, size, y: oy + y, align: 'left', x: L, fit: maxW, shadow: false, alpha: a, ...ex }], t, s0 + d, null, { stagger: .012, dur: .5, rise: 14 });
  line([[b.commune.toUpperCase(), COL.blueDeep]], '700 {s} Montserrat', 30, 1222, .55, { ls: 5 });
  line([[b.type, COL.navy]], '600 {s} Playfair', 60, 1298, .65);
  if (b.atouts) line([[b.atouts, COL.goldDeep]], '600 {s} Montserrat', 34, 1350, .72);
  line([[b.surface, COL.navy2]], '500 {s} Montserrat', 36, 1356 + extra, .78);
  // filet doré
  const lw = maxW * eo(prog(t, s0 + .85, s0 + 1.4));
  ctx.save(); ctx.globalAlpha = a; ctx.fillStyle = goldGrad(L, 0, L + maxW, 0); ctx.fillRect(L, oy + 1388 + extra, lw, 3); ctx.restore();
  line([[b.prix, COL.navy]], '700 {s} Montserrat', 66, 1470 + extra, .9, { fit: b.dpe ? maxW - 190 : maxW });
  if (b.dpe) { // étiquette DPE (mention obligatoire dans une annonce)
    const da = a * eo(prog(t, s0 + 1.0, s0 + 1.5)), bx = L + maxW - 150, by = oy + 1414 + extra;
    const k = String(b.dpe).toUpperCase();
    ctx.save(); ctx.globalAlpha = da;
    roundRect(bx, by, 150, 76, 16); ctx.fillStyle = '#F2F5F8'; ctx.fill();
    ctx.fillStyle = COL.navy2; setFont('600 {s} Montserrat', 24); ctx.textAlign = 'left'; ctx.letterSpacing = '2px'; ctx.fillText('DPE', bx + 16, by + 48);
    ctx.letterSpacing = '0px';
    roundRect(bx + 86, by + 10, 56, 56, 12); ctx.fillStyle = DPE_COL[k] || '#999'; ctx.fill();
    ctx.fillStyle = 'ABCD'.includes(k) && k !== 'A' ? COL.navy : '#FFFFFF'; if (k === 'A') ctx.fillStyle = '#fff';
    setFont('700 {s} Montserrat', 38); ctx.textAlign = 'center'; ctx.fillText(k, bx + 114, by + 52);
    ctx.restore();
  }
}
function drawBiens(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const XF = .7;
  for (let i = 0; i < N; i++) {
    const s0 = bienStart(i), s1 = s0 + BD;
    if (t < s0 - XF / 2 - (i === 0 ? 1 : 0) || t > s1 + XF / 2 + (i === N - 1 ? 1 : 0)) continue;
    let a = 1;
    if (i > 0) a = esine(prog(t, s0 - XF / 2, s0 + XF / 2));
    ctx.save(); ctx.globalAlpha = a;
    const u = prog(t, s0 - 1, s1 + .6), dir = i % 2 ? -1 : 1;
    const sc = i % 2 ? lerp(1.16, 1.05, eio(u)) : lerp(1.05, 1.16, eio(u));
    const img = IMGS['b' + i];
    const mode = CFG.biens[i].cadrage || 'auto';
    if (img && (mode === 'entier' || (mode === 'auto' && img.width / img.height > .8))) {
      // photo montrée en entier (rien n'est coupé), sur fond flouté de la même photo
      ctx.imageSmoothingQuality = 'high'; ctx.drawImage(IMGS['bb' + i], -60, -60, W + 120, H + 120);
      ctx.fillStyle = 'rgba(14,40,72,.25)'; ctx.fillRect(0, 0, W, H);
      const k = lerp(1.0, 1.06, eio(u)), r = img.height / img.width, ph = Math.min(W * r, 760) * k, pw = ph / r, cy = 815;
      ctx.save(); ctx.shadowColor = 'rgba(5,20,40,.45)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 18;
      ctx.drawImage(img, (W - pw) / 2 + dir * lerp(-10, 10, u), cy - ph / 2, pw, ph); ctx.restore();
    } else if (img) coverDraw(img, sc, dir * lerp(-18, 18, u), lerp(10, -10, u)); else drawPlaceholder(i, sc);
    ctx.restore();
  }
  // dégradés de lisibilité
  const gt = ctx.createLinearGradient(0, 0, 0, 640); gt.addColorStop(0, 'rgba(14,40,72,.72)'); gt.addColorStop(.6, 'rgba(14,40,72,.28)'); gt.addColorStop(1, 'rgba(14,40,72,0)');
  ctx.fillStyle = gt; ctx.fillRect(0, 0, W, 640);
  const gb = ctx.createLinearGradient(0, 1000, 0, H); gb.addColorStop(0, 'rgba(14,40,72,0)'); gb.addColorStop(1, 'rgba(14,40,72,.55)');
  ctx.fillStyle = gb; ctx.fillRect(0, 1000, W, H - 1000);
  // balayage lumineux entre deux biens
  for (let i = 1; i < N; i++) {
    const s0 = bienStart(i), p = prog(t, s0 - .45, s0 + .45);
    if (p <= 0 || p >= 1) continue;
    ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = Math.sin(p * Math.PI) * .75;
    const xC = lerp(-500, W + 500, eio(p));
    const g = ctx.createLinearGradient(xC - 320, 0, xC + 320, 0);
    g.addColorStop(0, 'rgba(255,240,205,0)'); g.addColorStop(.5, 'rgba(255,244,220,1)'); g.addColorStop(1, 'rgba(255,240,205,0)');
    ctx.translate(W / 2, H / 2); ctx.rotate(.32); ctx.translate(-W / 2, -H / 2);
    ctx.fillStyle = g; ctx.fillRect(-600, -600, W + 1200, H + 1200); ctx.restore();
    const r = rng(100 + i);
    for (let k = 0; k < 18; k++) spr(SPR.star, xC - 200 + r() * 400 + (r() - .5) * 300, r() * H, lerp(30, 70, r()), Math.sin(p * Math.PI) * .9);
  }
  for (let i = 0; i < N; i++) drawBienCard(CFG.biens[i], i, t, bienStart(i), bienStart(i) + BD);
  // titre de la scène 4
  revealLines([
    { segs: [['Découvrez les biens qui pourraient', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 50, y: 330, fit: 880 },
    { segs: [['devenir votre ', '#FFFFFF'], ['nouveau chez-vous.', COL.goldLight]], font: 'italic 500 {s} Playfair', size: 50, y: 400, fit: 880 },
  ], t, 12.5, 21.45, { stagger: .011, dur: .6 });
}

/* ---------- scène 5 : clés dorées & contact ---------- */
function keyPath() {
  const p = new Path2D();
  p.arc(0, 0, 46, 0, Math.PI * 2, false);
  p.moveTo(24, 0); p.arc(0, 0, 24, 0, Math.PI * 2, true);
  for (const a of [0, 1, 2, 3]) { const an = a * Math.PI / 2 + Math.PI / 4, cx = Math.cos(an) * 46, cy = Math.sin(an) * 46; p.moveTo(cx + 11, cy); p.arc(cx, cy, 11, 0, Math.PI * 2); }
  p.rect(-8, 44, 16, 186);
  p.rect(-8, 76, 26, 8); p.rect(-8, 92, 22, 6);
  p.rect(8, 186, 30, 14); p.rect(8, 206, 22, 12); p.rect(8, 222, 34, 10);
  return p;
}
const KEY = keyPath();
function drawKey(x, y, rot, sc, t, ph) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc);
  ctx.shadowColor = 'rgba(30,70,110,.35)'; ctx.shadowBlur = 24; ctx.shadowOffsetY = 10;
  ctx.fillStyle = goldGrad(-50, -50, 50, 240); ctx.fill(KEY, 'nonzero');
  ctx.shadowColor = 'transparent';
  ctx.strokeStyle = 'rgba(140,105,55,.55)'; ctx.lineWidth = 2; ctx.stroke(KEY);
  // reflet qui glisse
  ctx.save(); ctx.clip(KEY, 'nonzero');
  const gy = -120 + ((t * 160 + ph) % 520);
  const g = ctx.createLinearGradient(0, gy - 50, 40, gy + 50);
  g.addColorStop(0, 'rgba(255,255,255,0)'); g.addColorStop(.5, 'rgba(255,253,240,.85)'); g.addColorStop(1, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(-60, -60, 120, 320); ctx.restore();
  ctx.restore();
}
function drawKeys(t, cx, cy, sc, alpha) {
  if (alpha <= 0) return;
  ctx.save(); ctx.globalAlpha = alpha;
  const sw = Math.sin(t * 2.2) * .06;
  ctx.translate(cx, cy); ctx.rotate(sw); ctx.scale(sc, sc);
  // anneau
  ctx.strokeStyle = goldGrad(-30, -30, 30, 30); ctx.lineWidth = 9; ctx.beginPath(); ctx.arc(0, 0, 34, 0, 7); ctx.stroke();
  drawKey(-12, 70, .32, .95, t, 0);
  drawKey(12, 66, -.24, 1.0, t, 260);
  // petit noeud de ruban bleu pastel
  ctx.save(); ctx.translate(0, -30);
  for (const s of [-1, 1]) {
    ctx.beginPath(); ctx.moveTo(0, 0); ctx.bezierCurveTo(s * 30, -36, s * 70, -20, s * 58, 6); ctx.bezierCurveTo(s * 46, 18, s * 20, 10, 0, 0);
    ctx.fillStyle = s < 0 ? '#BFE4FA' : '#9FD3F3'; ctx.fill();
    ctx.beginPath(); ctx.moveTo(0, 2); ctx.lineTo(s * 26, 52); ctx.lineTo(s * 12, 56); ctx.closePath(); ctx.fillStyle = '#8CC8EE'; ctx.fill();
  }
  ctx.beginPath(); ctx.ellipse(0, 0, 12, 10, 0, 0, 7); ctx.fillStyle = '#7DBDE8'; ctx.fill();
  ctx.restore();
  ctx.restore();
  spr(SPR.star, cx - 40 * sc, cy + 120 * sc, 90 * sc, alpha * (.4 + .4 * Math.sin(t * 3)));
  spr(SPR.star, cx + 50 * sc, cy + 230 * sc, 70 * sc, alpha * (.4 + .4 * Math.sin(t * 2.3 + 2)));
}
function drawFinal(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#CDEAFB'); g.addColorStop(.5, '#B3DDF6'); g.addColorStop(1, '#93CCEF');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  spr(SPR.white, W / 2, 760, 1500, .55, 'screen');
  const r = rng(77);
  for (let i = 0; i < 16; i++) {
    const x = r() * W, y = r() * H, s = lerp(70, 200, r()), ph = r() * 6.28;
    spr(r() < .6 ? SPR.bokehGold : SPR.bokeh, x + Math.sin(t * .3 + ph) * 15, y, s, .16 + .08 * Math.sin(t + ph), 'screen');
  }
  garland(t, -40, 70, W + 40, 90, 150, 16, 9, 1.1, 'rgba(120,140,160,.45)');
  drawSnow(t, .45, 1);

  // phase A (22.3-24.1) : grand titre centré ; phase B : remonte et laisse place au contact
  const m = eio(prog(t, 24.15, 24.95));
  const kY = lerp(470, 315, m), kS = lerp(1.0, .74, m);
  drawKeys(t, W / 2, kY, kS, eo(prog(t, 22.25, 23.0)));
  const hY = lerp(980, 720, m), hS = lerp(1, .84, m);
  ctx.save(); ctx.translate(W / 2, hY); ctx.scale(hS, hS); ctx.translate(-W / 2, -hY);
  revealLines([
    { segs: [['Et si nous trouvions ensemble', COL.navy]], font: 'italic 500 {s} Playfair', size: 56, y: hY - 40, fit: 900, shadow: false },
    { segs: [['votre futur ', COL.navy], ['chez-vous ?', COL.goldDeep]], font: '600 {s} Playfair', size: 82, y: hY + 64, fit: 920, shadow: false },
  ], t, 22.35, null, { stagger: .015 });
  ctx.restore();

  // bloc contact
  const c = CFG.contact; let y = 885;
  const a0 = 24.65;
  const dv = eo(prog(t, a0, a0 + .7));
  ctx.save(); ctx.globalAlpha = dv; ctx.fillStyle = goldGrad(W / 2 - 160, 0, W / 2 + 160, 0); ctx.fillRect(W / 2 - 160 * dv, y - 20, 320 * dv, 3);
  spr(SPR.star, W / 2, y - 19, 70, dv * .8); ctx.restore();
  if (IMGS.portrait) {
    const pa = eo(prog(t, a0, a0 + .8)), R = 92, cy = y + 90;
    ctx.save(); ctx.globalAlpha = pa; ctx.beginPath(); ctx.arc(W / 2, cy, R, 0, 7); ctx.clip();
    const im = IMGS.portrait, sc = Math.max(2 * R / im.width, 2 * R / im.height);
    ctx.drawImage(im, W / 2 - im.width * sc / 2, cy - im.height * sc / 2, im.width * sc, im.height * sc); ctx.restore();
    ctx.save(); ctx.globalAlpha = pa; ctx.strokeStyle = goldGrad(W / 2 - R, cy - R, W / 2 + R, cy + R); ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(W / 2, cy, R + 3, 0, 7); ctx.stroke(); ctx.restore();
    y += 200;
  }
  const L = (segs, font, size, dy, d, extra = {}) => { y += dy; revealLines([{ segs, font, size, y, fit: 880, shadow: false, ...extra }], t, a0 + d, null, { stagger: .014, dur: .55, rise: 16 }); };
  L([[c.nom, COL.navy]], '600 {s} Playfair', 88, 95, .15);
  L([[c.titre, COL.navy2]], '500 {s} Montserrat', 37, 62, .35);
  if (IMGS.logo) {
    const la = eo(prog(t, a0 + .5, a0 + 1.1)), lh = 70, lw = IMGS.logo.width * lh / IMGS.logo.height;
    ctx.save(); ctx.globalAlpha = la; ctx.drawImage(IMGS.logo, W / 2 - lw / 2, y + 22, lw, lh); ctx.restore(); y += 92;
  } else {
    L([[c.reseau, COL.blueDeep]], '700 {s} Montserrat', 40, 64, .5, { ls: 3 });
  }
  L([[c.tel, COL.navy]], '600 {s} Montserrat', 56, 102, .7, { ls: 1 });
  L([[c.mail, COL.navy2]], '500 {s} Montserrat', 35, 58, .8);
  L([[c.insta, COL.navy2]], '500 {s} Montserrat', 35, 50, .9);
  // pastille d'appel à l'action
  const pa = eoq(prog(t, 25.75, 26.45)), py = y + 52;
  if (pa > 0) {
    const pw = 860, ph = 132;
    ctx.save(); ctx.globalAlpha = pa; ctx.translate(W / 2, py + ph / 2); ctx.scale(lerp(.92, 1, pa), lerp(.92, 1, pa)); ctx.translate(-W / 2, -(py + ph / 2));
    ctx.shadowColor = 'rgba(20,50,90,.35)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10;
    roundRect(W / 2 - pw / 2, py, pw, ph, ph / 2); ctx.fillStyle = COL.navy; ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(217,185,121,.9)'; ctx.lineWidth = 2.5; roundRect(W / 2 - pw / 2 + 8, py + 8, pw - 16, ph - 16, ph / 2 - 8); ctx.stroke();
    // reflet qui traverse la pastille
    ctx.save(); roundRect(W / 2 - pw / 2, py, pw, ph, ph / 2); ctx.clip();
    const sx = lerp(W / 2 - pw, W / 2 + pw, prog(t, 26.3, 27.3));
    const sg = ctx.createLinearGradient(sx - 120, 0, sx + 120, 0); sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(.5, 'rgba(255,245,220,.35)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = sg; ctx.fillRect(W / 2 - pw / 2, py, pw, ph); ctx.restore();
    ctx.fillStyle = '#FFFFFF'; ctx.textAlign = 'center';
    setFont('600 {s} Montserrat', 36); ctx.fillText('Contactez-moi pour découvrir', W / 2, py + 56);
    setFont('600 {s} Montserrat', 36); ctx.fillStyle = COL.goldLight; ctx.fillText('mes biens disponibles.', W / 2, py + 100);
    ctx.restore();
  }
  drawDust(t, .5);
}

/* ---------- scènes 1 à 3 ---------- */
function drawStory(t) {
  const c = cam(t);
  drawBackdrop(t, c);
  applyCam(c);
  applyCam(c, .3); garland(t, -80, 190, 1160, 230, 110, 18, 4); applyCam(c);
  drawTree(t, 245, 1395, 930, 600, 3);
  drawSmallGift(165, 1415, 130, 105, '#EADBC8', '#FFFFFF');
  drawSmallGift(905, 1420, 120, 140, '#F7FBFE', '#D9B979');
  drawSmallGift(820, 1440, 90, 80, '#BFE2F8', '#D9B979', 24);
  drawBauble(t, 905, 380, 34, 0);
  drawBauble(t, 1000, 600, 28, 2, 'blue');
  drawBauble(t, 120, 180, 26, 4, 'blue');

  // --- chronologie du cadeau ---
  const loosen = eo(prog(t, 4.0, 4.7));
  const bowUp = eio(prog(t, 4.55, 5.5));
  const rib = eio(prog(t, 4.75, 5.75));
  const lidP = prog(t, 5.85, 7.2);
  const lift = eio(lidP) * 420 + eo(prog(t, 5.85, 6.25)) * 30;
  const lidRot = -.42 * eio(lidP);
  const lidA = 1 - prog(t, 6.6, 7.25);
  const open = prog(t, 5.95, 6.6);
  const glowI = eo(open) * (1 - .25 * prog(t, 9, 11)) * (1 - prog(t, 11.6, 12.3));

  drawBoxInterior(t, eo(open));
  // rayons de lumière
  if (glowI > 0) {
    const ox = G.cx + G.dx / 2, oy = G.top + G.dy / 2;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    for (let k = 0; k < 9; k++) {
      const a = -Math.PI / 2 + (k - 4) * .17 + Math.sin(t * .6 + k) * .05;
      const len = 900 + 150 * Math.sin(t * 1.3 + k * 2), wd = 40 + 30 * Math.sin(k * 3.1 + t);
      ctx.save(); ctx.translate(ox, oy); ctx.rotate(a + Math.PI / 2);
      const g = ctx.createLinearGradient(0, 0, 0, -len);
      g.addColorStop(0, `rgba(255,235,185,${.32 * glowI})`); g.addColorStop(1, 'rgba(255,230,170,0)');
      ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-wd * .3, 0); ctx.lineTo(-wd, -len); ctx.lineTo(wd, -len); ctx.lineTo(wd * .3, 0); ctx.fill(); ctx.restore();
    }
    ctx.restore();
    spr(SPR.gold, ox, oy - 20, 700, .6 * glowI);
    spr(SPR.white, ox, oy, 260, .42 * glowI);
  }

  // maison : sort du cadeau
  const rise = eio(prog(t, 7.95, 10.6));
  const hS = lerp(48, 160, eio(prog(t, 7.95, 10.3)));
  const baseY = lerp(1230, 905, rise) + Math.sin(t * 1.6) * 6 * rise;
  const th = -.75 + .34 * (t - 8) + .25 * eio(prog(t, 11, 12.5));
  const hx = G.cx + G.dx / 2;
  const hA = prog(t, 7.85, 8.15);
  // particules en spirale (derrière)
  const spiral = (front) => {
    const r = rng(41), I = bump(t, 8.0, 8.8, 11.4, 12.4);
    if (I <= 0) return;
    for (let k = 0; k < 46; k++) {
      const a0 = r() * 6.28, rr = lerp(1.6, 2.4, r()), hh = r(), sp = lerp(.9, 1.6, r()), sz = lerp(10, 26, r());
      const an = a0 + sp * (t - 8) * 1.6;
      const isFront = Math.sin(an) > 0;
      if (isFront !== front) continue;
      const hy = ((hh + (t - 8) * .18 * sp) % 1) * 2.6;
      const x = hx + Math.cos(an) * rr * hS, y = baseY - hy * hS + Math.sin(an) * rr * hS * .28;
      spr(SPR.gold, x, y, sz * 2.2, I * .8);
      if (k % 4 === 0) spr(SPR.star, x, y, sz * 2.6, I * .7 * (.5 + .5 * Math.sin(t * 5 + k)));
    }
  };
  spiral(false);
  // la maison est masquée sous le bord du cadeau tant qu'elle est dedans
  ctx.save();
  ctx.beginPath(); ctx.rect(-500, -2000, 2200, G.top + G.dy / 2 + 2000 + 2 + (rise > .97 ? 400 : 0)); ctx.clip();
  drawHouse(t, hx, baseY, hS, th, hA, 1);
  ctx.restore();
  drawBoxBody(t, rib);
  spiral(true);

  // couvercle + noeud
  const lidTop = drawLid(t, rib, lift, lidRot, lidA);
  const bx = G.cx + G.dx / 2 + 4, by = G.top - G.lidH + 10 + G.dy / 2 - 4;
  drawBow(bx, by - bowUp * 260, 1 - .5 * bowUp, Math.sin(t * 9) * .05 * loosen * (1 - bowUp) + bowUp * .8, 1 - prog(t, 5.0, 5.5), loosen);
  drawFlyingRibbon(t, bx, by, eio(prog(t, 4.8, 6.6)), bump(t, 4.85, 5.25, 6.0, 6.7));

  // éclats dorés à l'ouverture
  {
    const r = rng(61), tb = 6.0;
    if (t > tb && t < tb + 3) for (let k = 0; k < 80; k++) {
      const an = -Math.PI / 2 + (r() - .5) * 2.2, sp = lerp(250, 900, r()), life = lerp(1.2, 2.6, r()), sz = lerp(8, 22, r());
      const dt = t - tb; if (dt > life) continue;
      const q = dt / life, d = sp * (1 - Math.pow(1 - q, 2)) * life * .55;
      const x = G.cx + G.dx / 2 + Math.cos(an) * d, y = G.top + G.dy / 2 + Math.sin(an) * d + 60 * q * q;
      const al = Math.sin(q * Math.PI) * (.6 + .4 * Math.sin(t * 9 + k));
      spr(SPR.gold, x, y, sz * 2.2, al); if (k % 3 === 0) spr(SPR.star, x, y, sz * 3, al);
    }
  }
  // poussière magique pendant que la maison s'élève
  {
    const r = rng(71), I = bump(t, 7.9, 8.3, 10.2, 11.0);
    if (I > 0) for (let k = 0; k < 40; k++) {
      const ph = r(), x0 = (r() - .5) * 300, sp = lerp(.6, 1.2, r());
      const q = ((t - 7.9) * .7 * sp + ph) % 1;
      spr(SPR.gold, hx + x0 * (1 - q * .5) + Math.sin(q * 8 + k) * 20, G.top - q * 700, lerp(14, 30, r()), I * Math.sin(q * Math.PI) * .9);
    }
  }

  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // vignette
  const vg = ctx.createRadialGradient(W / 2, H * .55, H * .3, W / 2, H * .55, H * .78);
  vg.addColorStop(0, 'rgba(10,30,60,0)'); vg.addColorStop(1, 'rgba(10,30,60,.32)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);

  // textes
  if (window.COVER) return;
  const TY = 500;
  revealLines([{ segs: [['Et si cette année…', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 96, y: TY, fit: 900 }], t, .55, 3.65, { stagger: .045, dur: .9 });
  revealLines([
    { segs: [['Votre plus beau', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 92, y: TY - 50, fit: 900 },
    { segs: [['cadeau…', COL.goldLight]], font: 'italic 600 {s} Playfair', size: 104, y: TY + 66, fit: 900, shadowCol: 'rgba(8,36,70,.65)' },
  ], t, 4.3, 7.55, { stagger: .04, dur: .85 });
  revealLines([
    { segs: [['Était votre futur', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 92, y: TY - 120, fit: 900 },
    { segs: [['chez-vous ?', COL.goldLight]], font: 'italic 600 {s} Playfair', size: 108, y: TY - 2, fit: 900, shadowCol: 'rgba(8,36,70,.65)' },
  ], t, 8.45, 11.25, { stagger: .04, dur: .85 });
}

/* ---------- rendu d'une image ---------- */
window.renderFrame = function (t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  ctx.letterSpacing = '0px'; ctx.textAlign = 'left';

  if (t < 12.6) drawStory(t);
  // transition magique : iris lumineux depuis la maison vers la 1re photo
  const irisP = prog(t, 11.45, 12.6);
  if (t >= 11.45 && t < 21.9) {
    const c = cam(Math.min(t, 12.5));
    const hy = 905 - 1.0 * 160;
    const [sx, sy] = w2s(c, G.cx + G.dx / 2, hy);
    const R = eio(irisP) * 2300;
    ctx.save();
    if (irisP < 1) { ctx.beginPath(); ctx.arc(sx, sy, Math.max(1, R), 0, 7); ctx.clip(); }
    drawBiens(t);
    ctx.restore();
    if (irisP > 0 && irisP < 1) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter';
      ctx.lineWidth = 60; ctx.strokeStyle = `rgba(255,228,170,${.55 * Math.sin(irisP * Math.PI)})`;
      ctx.shadowColor = 'rgba(255,220,150,1)'; ctx.shadowBlur = 60;
      ctx.beginPath(); ctx.arc(sx, sy, Math.max(1, R), 0, 7); ctx.stroke(); ctx.restore();
      const r = rng(91);
      for (let k = 0; k < 36; k++) { const an = r() * 6.28, rr = R + (r() - .5) * 80; spr(SPR.star, sx + Math.cos(an) * rr, sy + Math.sin(an) * rr, lerp(30, 70, r()), Math.sin(irisP * Math.PI)); }
      spr(SPR.white, sx, sy, 900 * (1 - irisP) + 200, Math.sin(irisP * Math.PI) * .9);
    }
    drawSnow(t, .45, 1);
  }
  // transition vers l'écran final
  if (t >= 21.4) {
    const p = prog(t, 21.4, 22.25);
    if (t >= 21.9) {
      ctx.save(); ctx.globalAlpha = eio(prog(t, 21.9, 22.35)); drawFinal(t); ctx.restore();
    }
    const fl = Math.sin(p * Math.PI);
    if (fl > 0) {
      ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = fl * .85;
      const g = ctx.createRadialGradient(W / 2, H * .45, 10, W / 2, H * .45, H * .9);
      g.addColorStop(0, '#FFFFFF'); g.addColorStop(.4, '#FFF1D6'); g.addColorStop(1, 'rgba(220,240,252,.6)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
      const r = rng(97);
      for (let k = 0; k < 40; k++) { const an = r() * 6.28, d = eo(p) * lerp(200, 1100, r()); spr(SPR.star, W / 2 + Math.cos(an) * d, H * .45 + Math.sin(an) * d, lerp(30, 80, r()), fl); }
    }
  }
  // poussière dorée & neige (scènes 1-3)
  if (t < 12.2) { drawSnow(t, 1, 2); drawDust(t, .7 * (1 - prog(t, 11.4, 12.2))); }

  // grain filmique léger (évite aussi les aplats en bandes après compression)
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .07;
  const r = rng(Math.floor(t * 30) + 1), ox = -Math.floor(r() * 384), oy = -Math.floor(r() * 384);
  for (let y = oy; y < H; y += 384) for (let x = ox; x < W; x += 384) ctx.drawImage(SPR.grain, x, y);
  ctx.restore();
};

/* ---------- photo de couverture (1080x1920, contenu clé dans le 4:5 central) ---------- */
window.renderCover = function (t = 10.7) {
  window.COVER = true;
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over';
  drawStory(t); drawSnow(t, 1, 2); drawDust(t, .8);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // voile en haut pour la lisibilité du titre
  const g = ctx.createLinearGradient(0, 200, 0, 760); g.addColorStop(0, 'rgba(14,40,72,.45)'); g.addColorStop(1, 'rgba(14,40,72,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 760);
  const T = 1e3;
  revealLines([
    { segs: [['Et si votre plus beau', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 80, y: 372, fit: 940 },
    { segs: [['cadeau', COL.goldLight], [' était', '#FFFFFF']], font: 'italic 600 {s} Playfair', size: 92, y: 476, fit: 940, shadowCol: 'rgba(8,36,70,.65)' },
    { segs: [['une maison\u00A0?', COL.goldLight]], font: 'italic 600 {s} Playfair', size: 104, y: 588, fit: 940, shadowCol: 'rgba(8,36,70,.65)' },
  ], T, 0, null);
  // pastille
  const pw = 640, ph = 104, px = W / 2 - pw / 2, py = 1470;
  ctx.save(); ctx.shadowColor = 'rgba(20,50,90,.4)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 10;
  roundRect(px, py, pw, ph, ph / 2); ctx.fillStyle = COL.navy; ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.strokeStyle = 'rgba(217,185,121,.95)'; ctx.lineWidth = 2.5; roundRect(px + 7, py + 7, pw - 14, ph - 14, ph / 2 - 7); ctx.stroke();
  ctx.fillStyle = '#fff'; ctx.textAlign = 'center'; ctx.letterSpacing = '1px';
  setFont('600 {s} Montserrat', 38); ctx.fillText(N + ' maisons à découvrir', W / 2, py + 66);
  ctx.restore();
  ctx.save(); ctx.textAlign = 'center'; ctx.fillStyle = '#FFFFFF'; ctx.shadowColor = 'rgba(8,36,70,.5)'; ctx.shadowBlur = 14;
  setFont('600 {s} Montserrat', 32); ctx.letterSpacing = '3px'; ctx.fillStyle = COL.navy; ctx.shadowColor = 'rgba(255,255,255,.8)';
  ctx.fillText((CFG.contact.nom || '').toUpperCase() + '  ·  ' + (CFG.contact.reseau || ''), W / 2, 1765);
  ctx.restore();
};
