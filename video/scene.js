/* Vidéo de Noël « Et si votre plus beau cadeau était une maison ? »
 * Laura Alvaro, conseillère indépendante en immobilier iad France.
 * Rendu déterministe : render(t) dessine l'image exacte à l'instant t (secondes).
 * Format 1080 x 1920, 28 s. Le rendu MP4 est piloté par render.js (Playwright + ffmpeg).
 */
'use strict';
const W = 1080, H = 1920, DUREE = 28;
const main = document.getElementById('c');
let ctx = main.getContext('2d');

/* ---------- configuration (injectée par render.js) ---------- */
let CFG = {
  biens: [],
  contact: { nom: 'Laura Alvaro', titre: 'Conseillère indépendante en immobilier', reseau: 'iad France',
             tel: '', mail: '', insta: '' },
  logo: null, portrait: null,
};
const IMG = { biens: [], logo: null, portrait: null, silhouette: null };

/* ---------- outils ---------- */
const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const lerp = (a, b, t) => a + (b - a) * t;
const seg = (t, a, b) => clamp((t - a) / (b - a));
const eIO = t => t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
const eOut = t => 1 - Math.pow(1 - t, 3);
const eIn = t => t * t * t;
const sm = t => t * t * (3 - 2 * t);
function rng(seed) {
  return function () {
    seed |= 0; seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}
function hex(h) { h = h.replace('#', ''); return [0, 2, 4].map(i => parseInt(h.substr(i, 2), 16)); }
function rgb(c, k = 1, a = 1) {
  return `rgba(${Math.round(clamp(c[0] * k, 0, 255))},${Math.round(clamp(c[1] * k, 0, 255))},${Math.round(clamp(c[2] * k, 0, 255))},${a})`;
}
function newCanvas(w = W, h = H) { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; }
function withCtx(canvas, fn) { const old = ctx; ctx = canvas.getContext('2d'); ctx.save(); fn(); ctx.restore(); ctx = old; }

/* Palette : bleu iad pastel, blanc neige, doré champagne, beige chaleureux */
const C = {
  navy: '#163a5f', iad: '#51B4ED', iadD: '#1f7fc0', pastel: '#a9d8f5',
  gold: '#d9bd84', goldL: '#f6e7c1', goldD: '#9c7533', beige: '#efe2cf', snow: '#f7fbff',
};

/* ---------- sprites lumineux pré-calculés ---------- */
function sprite(r, stops) {
  const c = newCanvas(r * 2, r * 2), g = c.getContext('2d');
  const gr = g.createRadialGradient(r, r, 0, r, r, r);
  stops.forEach(s => gr.addColorStop(s[0], s[1]));
  g.fillStyle = gr; g.fillRect(0, 0, r * 2, r * 2); return c;
}
const SP = {
  snow: sprite(32, [[0, 'rgba(255,255,255,1)'], [0.35, 'rgba(255,255,255,0.8)'], [1, 'rgba(255,255,255,0)']]),
  gold: sprite(64, [[0, 'rgba(255,250,232,1)'], [0.14, 'rgba(255,228,160,0.9)'], [0.42, 'rgba(232,184,96,0.25)'], [1, 'rgba(232,184,96,0)']]),
  bokehW: sprite(128, [[0, 'rgba(255,255,255,0.30)'], [0.72, 'rgba(255,255,255,0.22)'], [0.86, 'rgba(255,255,255,0.10)'], [1, 'rgba(255,255,255,0)']]),
  bokehG: sprite(128, [[0, 'rgba(255,214,140,0.42)'], [0.72, 'rgba(255,214,140,0.28)'], [0.88, 'rgba(255,214,140,0.10)'], [1, 'rgba(255,214,140,0)']]),
  warm: sprite(256, [[0, 'rgba(255,244,214,1)'], [0.25, 'rgba(255,218,140,0.6)'], [0.6, 'rgba(255,200,110,0.15)'], [1, 'rgba(255,200,110,0)']]),
  white: sprite(256, [[0, 'rgba(255,253,245,1)'], [0.5, 'rgba(255,245,220,0.7)'], [1, 'rgba(255,240,210,0)']]),
};
function spr(s, x, y, size, alpha) {
  if (alpha <= 0.002 || size <= 0) return;
  ctx.globalAlpha = Math.min(alpha, 1);
  ctx.drawImage(s, x - size / 2, y - size / 2, size, size);
  ctx.globalAlpha = 1;
}
/* éclat en étoile à 4 branches */
function glint(x, y, size, alpha, rot = 0) {
  if (alpha <= 0.01) return;
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 2; k++) {
    ctx.rotate(Math.PI / 2 * k);
    const g = ctx.createLinearGradient(-size, 0, size, 0);
    g.addColorStop(0, 'rgba(255,240,200,0)'); g.addColorStop(0.5, `rgba(255,248,226,${alpha})`); g.addColorStop(1, 'rgba(255,240,200,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(-size, 0); ctx.quadraticCurveTo(0, -size * 0.06, size, 0); ctx.quadraticCurveTo(0, size * 0.06, -size, 0); ctx.fill();
  }
  ctx.restore();
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; spr(SP.gold, x, y, size * 0.9, alpha); ctx.restore();
}

/* ---------- neige et bokeh ---------- */
const R = rng(7);
const flakes = [];
for (let i = 0; i < 180; i++) {
  const z = R();
  flakes.push({ x: R() * W, y: R() * H, z, sp: 35 + z * 95, sz: 4 + z * z * 22, ph: R() * 6.28, dr: 10 + R() * 30 });
}
function drawSnow(t, alpha, dens = 1) {
  const n = Math.floor(flakes.length * dens);
  for (let i = 0; i < n; i++) {
    const f = flakes[i];
    const y = (f.y + f.sp * t) % (H + 60) - 30;
    let x = f.x + Math.sin(t * 0.6 + f.ph) * f.dr + t * 8 * f.z;
    x = ((x % W) + W) % W;
    spr(SP.snow, x, y, f.sz, alpha * (0.3 + 0.6 * f.z));
  }
}
const bok = [];
for (let i = 0; i < 24; i++) bok.push({ x: R() * W, y: 150 + R() * 1400, s: 90 + R() * 220, g: R() < 0.6, ph: R() * 6.28, a: 0.4 + R() * 0.6 });
function drawBokeh(t, alpha, par = 1) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const b of bok) {
    const tw = 0.7 + 0.3 * Math.sin(t * 1.3 + b.ph);
    const x = W / 2 + (b.x + Math.sin(t * 0.2 + b.ph) * 20 - W / 2) * par;
    const y = H / 2 + (b.y - t * 6 - H / 2) * par;
    spr(b.g ? SP.bokehG : SP.bokehW, x, y, b.s * par, alpha * b.a * tw);
  }
  ctx.restore();
}

/* guirlande lumineuse drapée */
function drawGarland(t, y0, alpha, sag = 60, anchors = [-40, 370, 710, 1120], seed = 3) {
  if (alpha <= 0) return;
  const r = rng(seed);
  ctx.save();
  ctx.strokeStyle = `rgba(250,235,205,${0.28 * alpha})`; ctx.lineWidth = 2.5;
  for (let a = 0; a < anchors.length - 1; a++) {
    const x0 = anchors[a], x1 = anchors[a + 1];
    ctx.beginPath(); ctx.moveTo(x0, y0); ctx.quadraticCurveTo((x0 + x1) / 2, y0 + sag * 2, x1, y0); ctx.stroke();
    const n = Math.round((x1 - x0) / 46);
    for (let k = 1; k < n; k++) {
      const u = k / n, x = lerp(x0, x1, u), y = y0 + sag * 2 * 2 * u * (1 - u) * 1 + 10;
      const tw = 0.55 + 0.45 * Math.sin(t * (2 + r() * 2) + r() * 6.28);
      ctx.globalCompositeOperation = 'lighter';
      spr(SP.gold, x, y, 64, alpha * tw * 0.9);
      ctx.globalCompositeOperation = 'source-over';
      ctx.fillStyle = `rgba(255,246,222,${alpha * (0.6 + 0.4 * tw)})`;
      ctx.beginPath(); ctx.arc(x, y, 4.5, 0, 6.283); ctx.fill();
    }
  }
  ctx.restore();
}

/* ---------- texte animé (révélation mot par mot, flou → net) ---------- */
function revealText(t, lines, o) {
  const { x = 540, y, lh, font, color = '#fff', start, stagger = 0.08, dur = 0.7, out = null, outDur = 0.45,
          shadow = null, ls = '0px', align = 'center', rise = 22 } = o;
  if (t < start) return;
  const aOut = out != null ? 1 - seg(t, out, out + outDur) : 1;
  if (aOut <= 0) return;
  ctx.save(); ctx.font = font; ctx.letterSpacing = ls; ctx.textBaseline = 'alphabetic';
  let wi = 0;
  lines.forEach((line, li) => {
    const words = line.split(' ');
    const space = ctx.measureText(' ').width;
    const widths = words.map(w => ctx.measureText(w).width);
    const total = widths.reduce((a, b) => a + b, 0) + space * (words.length - 1);
    let cx = align === 'center' ? x - total / 2 : x;
    words.forEach((w, k) => {
      const p = eOut(seg(t, start + wi * stagger, start + wi * stagger + dur));
      if (p > 0) {
        ctx.globalAlpha = p * aOut;
        const blur = (1 - p) * 9 + (1 - aOut) * 6;
        ctx.filter = blur > 0.3 ? `blur(${blur.toFixed(1)}px)` : 'none';
        if (shadow) { ctx.shadowColor = shadow.c; ctx.shadowBlur = shadow.b; ctx.shadowOffsetY = shadow.y || 0; }
        ctx.fillStyle = color;
        ctx.fillText(w, cx, y + li * lh + (1 - p) * rise - (1 - aOut) * 14);
      }
      cx += widths[k] + space; wi++;
    });
  });
  ctx.restore();
}
/* filet doré qui se dessine depuis le centre */
function goldRule(t, y, start, out, half = 120, col = '220,190,130') {
  const p = eIO(seg(t, start, start + 0.9)) * (out != null ? 1 - seg(t, out, out + 0.45) : 1);
  if (p <= 0) return;
  ctx.save();
  const g = ctx.createLinearGradient(540 - half, 0, 540 + half, 0);
  g.addColorStop(0, `rgba(${col},0)`); g.addColorStop(0.5, `rgba(${col},${0.95 * p})`); g.addColorStop(1, `rgba(${col},0)`);
  ctx.fillStyle = g; ctx.fillRect(540 - half * p, y - 1.5, 2 * half * p, 3);
  ctx.restore();
  glint(540 - half * p * 0.82, y, 26, 0.6 * p * (0.6 + 0.4 * Math.sin(t * 5)));
  glint(540 + half * p * 0.82, y, 26, 0.6 * p * (0.6 + 0.4 * Math.cos(t * 5)));
}

/* ============================================================
 * SCÈNES 1 à 3 : sapin, cadeau, ouverture, maison miniature
 * ============================================================ */
const CAM_KEYS = [
  { t: 0.0, s: 1.00, fx: 560, fy: 1230, px: 560, py: 1230 },
  { t: 4.0, s: 1.14, fx: 565, fy: 1200, px: 552, py: 1215 },
  { t: 7.4, s: 1.20, fx: 565, fy: 1130, px: 545, py: 1185 },
  { t: 10.0, s: 1.10, fx: 565, fy: 960, px: 545, py: 1050 },
  { t: 12.0, s: 1.13, fx: 565, fy: 950, px: 545, py: 1045 },
];
function camAt(t) {
  let a = CAM_KEYS[0], b = CAM_KEYS[CAM_KEYS.length - 1];
  for (let i = 0; i < CAM_KEYS.length - 1; i++) if (t >= CAM_KEYS[i].t && t <= CAM_KEYS[i + 1].t) { a = CAM_KEYS[i]; b = CAM_KEYS[i + 1]; break; }
  if (t > b.t) a = b;
  const u = a === b ? 0 : sm(seg(t, a.t, b.t));
  const o = {};
  for (const k of ['s', 'fx', 'fy', 'px', 'py']) o[k] = lerp(a[k], b[k], u);
  return o;
}
const toScreen = (cam, x, y) => [cam.px + (x - cam.fx) * cam.s, cam.py + (y - cam.fy) * cam.s];

function drawSky(t) {
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#0f2846'); g.addColorStop(0.38, '#25588a'); g.addColorStop(0.68, '#5d9fd0'); g.addColorStop(1, '#a8d6f3');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
}

/* sapin élégant givré */
function scallop(cx, hw, yB, n, dip) {
  for (let j = n; j > 0; j--) {
    const x0 = cx - hw + 2 * hw * (j / n), x1 = cx - hw + 2 * hw * ((j - 1) / n);
    ctx.quadraticCurveTo((x0 + x1) / 2, yB + dip, x1, yB);
  }
}
function drawTree(t, cx, top, h, w, seed, lightA = 1) {
  const r = rng(seed);
  ctx.fillStyle = '#4c3b2f'; ctx.fillRect(cx - w * 0.05, top + h * 0.9, w * 0.1, h * 0.1);
  const tiers = 5;
  const bulbs = [];
  for (let i = 0; i < tiers; i++) {
    const yA = top + h * (i * 0.165), yB = top + h * (0.27 + i * 0.165);
    const hw = w * 0.5 * (0.3 + 0.7 * ((i + 1) / tiers));
    const n = 4 + i, dip = h * 0.028;
    const g = ctx.createLinearGradient(cx - hw, 0, cx + hw, 0);
    g.addColorStop(0, '#4f8b7e'); g.addColorStop(0.45, '#346b61'); g.addColorStop(1, '#1b443f');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.moveTo(cx, yA);
    ctx.quadraticCurveTo(cx + hw * 0.4, yA + (yB - yA) * 0.6, cx + hw, yB);
    scallop(cx, hw, yB, n, dip);
    ctx.quadraticCurveTo(cx - hw * 0.4, yA + (yB - yA) * 0.6, cx, yA);
    ctx.fill();
    // ombre intérieure sous le palier
    ctx.save(); ctx.clip();
    const sh = ctx.createLinearGradient(0, yA, 0, yB);
    sh.addColorStop(0, 'rgba(10,30,30,0.35)'); sh.addColorStop(0.3, 'rgba(10,30,30,0)');
    ctx.fillStyle = sh; ctx.fillRect(cx - hw, yA, hw * 2, yB - yA + dip);
    ctx.restore();
    // givre sur le bord
    ctx.beginPath(); ctx.moveTo(cx + hw, yB); scallop(cx, hw, yB, n, dip);
    ctx.strokeStyle = 'rgba(240,248,255,0.85)'; ctx.lineWidth = h * 0.011; ctx.lineCap = 'round'; ctx.stroke();
    // guirlande : arc d'ampoules
    const gy0 = yA + (yB - yA) * 0.62, ghw = hw * 0.78;
    for (let k = 0; k <= 7 + i; k++) {
      const u = k / (7 + i);
      bulbs.push([cx - ghw + 2 * ghw * u + (r() - 0.5) * 6, gy0 + Math.sin(u * Math.PI) * h * 0.035 + (u - 0.5) * h * 0.03, r() * 6.28, 2 + r() * 2.5]);
    }
  }
  // ampoules scintillantes
  ctx.save();
  for (const b of bulbs) {
    const tw = 0.55 + 0.45 * Math.sin(t * b[3] + b[2]);
    ctx.globalCompositeOperation = 'lighter';
    spr(SP.gold, b[0], b[1], 46, lightA * tw);
    ctx.globalCompositeOperation = 'source-over';
    ctx.fillStyle = `rgba(255,244,214,${lightA * (0.6 + 0.4 * tw)})`;
    ctx.beginPath(); ctx.arc(b[0], b[1], 4, 0, 6.283); ctx.fill();
  }
  ctx.restore();
  // étoile dorée
  drawStar(cx, top - h * 0.012, h * 0.055, t, lightA);
}
function drawStar(x, y, r, t, a) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  spr(SP.warm, x, y, r * 9 * (0.92 + 0.08 * Math.sin(t * 2.2)), 0.55 * a);
  ctx.restore();
  ctx.save(); ctx.translate(x, y);
  const g = ctx.createLinearGradient(-r, -r, r, r);
  g.addColorStop(0, '#fff3cf'); g.addColorStop(0.5, '#e2c27f'); g.addColorStop(1, '#b8904a');
  ctx.fillStyle = g; ctx.beginPath();
  for (let i = 0; i < 10; i++) {
    const rr = i % 2 ? r * 0.45 : r, an = -Math.PI / 2 + i * Math.PI / 5;
    ctx[i ? 'lineTo' : 'moveTo'](Math.cos(an) * rr, Math.sin(an) * rr);
  }
  ctx.closePath(); ctx.fill(); ctx.restore();
  glint(x, y, r * 2.6, 0.7 * a, t * 0.3);
}

/* sol enneigé */
function drawFloor() {
  const g = ctx.createLinearGradient(0, 1360, 0, 1900);
  g.addColorStop(0, 'rgba(214,236,250,0)'); g.addColorStop(0.08, '#d8ecf8'); g.addColorStop(0.5, '#eef6fc'); g.addColorStop(1, '#f8fbfe');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.moveTo(-800, 1400);
  ctx.bezierCurveTo(100, 1375, 900, 1385, 1900, 1400);
  ctx.lineTo(1900, 2600); ctx.lineTo(-800, 2600); ctx.fill();
}

/* petit cadeau décoratif */
function smallGift(x, y, w, h, body, ribbon) {
  ctx.fillStyle = body; ctx.fillRect(x, y, w, h);
  ctx.fillStyle = 'rgba(0,0,0,0.08)'; ctx.fillRect(x + w * 0.8, y, w * 0.2, h);
  ctx.fillStyle = ribbon; ctx.fillRect(x + w * 0.44, y, w * 0.12, h); ctx.fillRect(x, y + h * 0.42, w, h * 0.12);
  ctx.fillStyle = body; ctx.fillRect(x - 6, y - h * 0.16, w + 12, h * 0.18);
  ctx.fillStyle = ribbon; ctx.fillRect(x + w * 0.44, y - h * 0.16, w * 0.12, h * 0.18);
  ctx.beginPath(); ctx.ellipse(x + w * 0.38, y - h * 0.2, w * 0.13, h * 0.08, -0.5, 0, 6.283);
  ctx.ellipse(x + w * 0.62, y - h * 0.2, w * 0.13, h * 0.08, 0.5, 0, 6.283); ctx.fill();
}

/* ---------- le grand cadeau ---------- */
const GB = { x0: 350, x1: 730, yT: 1150, yB: 1440, dx: 60, dy: -35 };  // corps
function goldGrad(x0, y0, x1, y1) {
  const g = ctx.createLinearGradient(x0, y0, x1, y1);
  g.addColorStop(0, '#f8ebc8'); g.addColorStop(0.35, '#dcc08a'); g.addColorStop(0.6, '#b8914f'); g.addColorStop(0.8, '#e8d3a2'); g.addColorStop(1, '#c49b58');
  return g;
}
function poly(pts) { ctx.beginPath(); pts.forEach((p, i) => ctx[i ? 'lineTo' : 'moveTo'](p[0], p[1])); ctx.closePath(); }

function drawGiftOpening(L) {
  // intérieur du cadeau, illuminé
  const { x0, x1, yT, dx, dy } = GB;
  poly([[x0, yT], [x1, yT], [x1 + dx, yT + dy], [x0 + dx, yT + dy]]);
  const g = ctx.createLinearGradient(0, yT + dy, 0, yT);
  g.addColorStop(0, rgb([255, 236, 190], 1, 1)); g.addColorStop(1, rgb([230, 190, 120], 1, 1));
  ctx.fillStyle = '#5d8fb8'; ctx.fill();
  ctx.globalAlpha = clamp(L * 1.3); ctx.fillStyle = g; ctx.fill(); ctx.globalAlpha = 1;
}
function drawGiftBody(rib) {
  const { x0, x1, yT, yB, dx, dy } = GB;
  // face latérale
  poly([[x1, yT], [x1 + dx, yT + dy], [x1 + dx, yB + dy], [x1, yB]]);
  let g = ctx.createLinearGradient(x1, 0, x1 + dx, 0);
  g.addColorStop(0, '#5ea6d6'); g.addColorStop(1, '#4b93c4'); ctx.fillStyle = g; ctx.fill();
  // face avant
  g = ctx.createLinearGradient(x0, yT, x1, yB);
  g.addColorStop(0, '#b9e2f8'); g.addColorStop(0.55, '#8ccbf0'); g.addColorStop(1, '#73bae6');
  ctx.fillStyle = g; ctx.fillRect(x0, yT, x1 - x0, yB - yT);
  // reflet satiné
  g = ctx.createLinearGradient(x0, 0, x1, 0);
  g.addColorStop(0, 'rgba(255,255,255,0.0)'); g.addColorStop(0.18, 'rgba(255,255,255,0.22)'); g.addColorStop(0.32, 'rgba(255,255,255,0)');
  ctx.fillStyle = g; ctx.fillRect(x0, yT, x1 - x0, yB - yT);
  // ruban : bande verticale (glisse vers le bas en se détachant) + bande horizontale
  if (rib.a > 0) {
    ctx.save(); ctx.globalAlpha = rib.a;
    const vx = 520, vw = 42, top = lerp(yT, yB + 40, rib.slide);
    ctx.save(); ctx.beginPath(); ctx.rect(x0 - 5, yT, x1 - x0 + dx + 10, yB - yT + 5); ctx.clip();
    ctx.fillStyle = goldGrad(vx, 0, vx + vw, 0); ctx.fillRect(vx, top, vw, yB - top + 40);
    const hy = 1272, hh = 42, sh = rib.slide * 120;
    ctx.fillStyle = goldGrad(0, hy, 0, hy + hh);
    ctx.fillRect(x0 - sh, hy + rib.slide * 40, x1 - x0, hh);
    poly([[x1, hy], [x1 + dx, hy + dy], [x1 + dx, hy + dy + hh], [x1, hy + hh]]);
    ctx.globalAlpha = rib.a * (1 - rib.slide); ctx.fillStyle = '#b48c4c'; ctx.fill();
    ctx.restore(); ctx.restore();
  }
  // liseré lumineux de l'arête
  ctx.strokeStyle = 'rgba(255,255,255,0.35)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(x1, yT); ctx.lineTo(x1, yB); ctx.stroke();
}
function drawLid(lid, rib, t) {
  if (lid.a <= 0) return;
  const { x0, x1, yT, dx, dy } = GB;
  const lx0 = x0 - 16, lx1 = x1 + 16, ly = yT - 62, lh = 70;
  const cx = (lx0 + lx1) / 2 + dx / 2, cy = ly + lh / 2;
  ctx.save(); ctx.globalAlpha = lid.a;
  ctx.translate(cx + lid.dx, cy + lid.dy); ctx.rotate(lid.rot); ctx.translate(-cx, -cy);
  // dessus
  poly([[lx0, ly], [lx1, ly], [lx1 + dx, ly + dy], [lx0 + dx, ly + dy]]);
  let g = ctx.createLinearGradient(0, ly + dy, 0, ly); g.addColorStop(0, '#d6effc'); g.addColorStop(1, '#a5d6f4');
  ctx.fillStyle = g; ctx.fill();
  // côté
  poly([[lx1, ly], [lx1 + dx, ly + dy], [lx1 + dx, ly + dy + lh], [lx1, ly + lh]]); ctx.fillStyle = '#5a9fd0'; ctx.fill();
  // face
  g = ctx.createLinearGradient(0, ly, 0, ly + lh); g.addColorStop(0, '#a6d8f5'); g.addColorStop(1, '#7fc0ea');
  ctx.fillStyle = g; ctx.fillRect(lx0, ly, lx1 - lx0, lh);
  ctx.fillStyle = 'rgba(20,60,100,0.15)'; ctx.fillRect(lx0, ly + lh - 6, lx1 - lx0, 6);
  // ruban sur le couvercle
  if (rib.a > 0) {
    ctx.globalAlpha = lid.a * rib.a;
    ctx.fillStyle = goldGrad(520, 0, 562, 0); ctx.fillRect(520 - 16 + 16, ly, 42, lh);
    poly([[520, ly], [562, ly], [562 + dx, ly + dy], [520 + dx, ly + dy]]); ctx.fillStyle = goldGrad(520, ly, 600, ly + dy); ctx.fill();
  }
  ctx.restore();
}
/* nœud doré : deux boucles, deux pans, un cœur */
function drawBow(rib, t) {
  if (rib.bowA <= 0) return;
  const bx = 571, by = 1078;
  ctx.save(); ctx.globalAlpha = rib.bowA;
  ctx.translate(bx + rib.bowDx, by + rib.bowDy); ctx.rotate(rib.bowRot); ctx.scale(rib.bowS, rib.bowS);
  const loop = (dir) => {
    ctx.save(); ctx.scale(dir, 1);
    ctx.beginPath(); ctx.moveTo(0, 0);
    ctx.bezierCurveTo(40, -95, 150, -100, 130, -30);
    ctx.bezierCurveTo(120, 5, 50, 10, 0, 0);
    ctx.fillStyle = goldGrad(0, -100, 140, 10); ctx.fill();
    ctx.beginPath(); ctx.moveTo(10, -6); ctx.bezierCurveTo(45, -60, 110, -70, 108, -32);
    ctx.bezierCurveTo(95, -12, 50, -8, 10, -6); ctx.fillStyle = 'rgba(120,86,40,0.35)'; ctx.fill();
    // pan
    ctx.beginPath(); ctx.moveTo(4, 4); ctx.bezierCurveTo(30, 40, 50 + rib.tail * 10, 70 + rib.tail * 40, 70, 105 + rib.tail * 60);
    ctx.lineTo(96, 88 + rib.tail * 60); ctx.bezierCurveTo(70, 60, 40, 30, 18, 0); ctx.closePath();
    ctx.fillStyle = goldGrad(0, 0, 90, 100); ctx.fill();
    ctx.restore();
  };
  loop(1); loop(-1);
  ctx.beginPath(); ctx.ellipse(0, -2, 24, 20, 0, 0, 6.283); ctx.fillStyle = goldGrad(-24, -20, 24, 20); ctx.fill();
  ctx.restore();
  glint(bx + rib.bowDx + 60, by + rib.bowDy - 70, 40, rib.bowA * (0.5 + 0.5 * Math.sin(t * 3.1)) * 0.8);
}

/* rayons dorés jaillissant de la boîte */
function drawRays(t, L, ox, oy) {
  if (L <= 0) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  spr(SP.warm, ox, oy - 120, 1100 * L, 0.75 * L);
  for (let i = 0; i < 11; i++) {
    const an = -Math.PI / 2 + (i - 5) * 0.15 + 0.05 * Math.sin(t * 0.7 + i * 1.7);
    const len = (700 + 260 * Math.sin(i * 2.3)) * L, wd = 0.035 + 0.02 * Math.sin(i * 3.1);
    const g = ctx.createRadialGradient(ox, oy, 0, ox, oy, len);
    g.addColorStop(0, `rgba(255,236,190,${0.32 * L})`); g.addColorStop(1, 'rgba(255,220,150,0)');
    ctx.fillStyle = g; ctx.beginPath(); ctx.moveTo(ox, oy);
    ctx.lineTo(ox + Math.cos(an - wd) * len, oy + Math.sin(an - wd) * len);
    ctx.lineTo(ox + Math.cos(an + wd) * len, oy + Math.sin(an + wd) * len); ctx.closePath(); ctx.fill();
  }
  ctx.restore();
}

/* particules dorées émises par la boîte */
const PR = rng(99);
const parts = [];
for (let i = 0; i < 260; i++) parts.push({ tb: 5.3 + PR() * 6.6, vx: (PR() - 0.5) * 260, vy: -(160 + PR() * 320), life: 1.6 + PR() * 2.2, s: 10 + PR() * 34, ph: PR() * 6.28, ox: (PR() - 0.5) * 300 });
function drawParticles(t, ox, oy, a) {
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const p of parts) {
    const age = t - p.tb; if (age < 0 || age > p.life) continue;
    const k = age / p.life;
    const x = ox + p.ox * 0.5 + p.vx * age + Math.sin(age * 2.5 + p.ph) * 22;
    const y = oy + p.vy * age + 40 * age * age;
    const al = Math.sin(Math.PI * k) * (0.6 + 0.4 * Math.sin(t * 9 + p.ph)) * a;
    spr(SP.gold, x, y, p.s * (1 - 0.4 * k), al);
  }
  ctx.restore();
}

/* ---------- maison miniature en 3D (symbolique) ---------- */
function houseParams(t) {
  const r = eOut(seg(t, 7.8, 9.8));
  return {
    on: t >= 7.8, r,
    cx: 568, by: lerp(1290, 1020, r) + Math.sin(t * 1.8) * 6 * r,
    S: lerp(95, 150, r),
    yaw: lerp(-0.75, -0.18, eIO(seg(t, 7.8, 12))) + 0.04 * Math.sin(t * 0.9),
    pitch: 0.32,
    glow: clamp(seg(t, 8.6, 10.0) + seg(t, 11.0, 11.8) * 0.8, 0, 1.6),
  };
}
function rot(p, yaw, pitch) {
  const x = p[0] * Math.cos(yaw) + p[2] * Math.sin(yaw);
  const z = -p[0] * Math.sin(yaw) + p[2] * Math.cos(yaw);
  const y = p[1];
  return [x, y * Math.cos(pitch) - z * Math.sin(pitch), y * Math.sin(pitch) + z * Math.cos(pitch)];
}
function proj(p, hp) {
  const q = rot(p, hp.yaw, hp.pitch), f = 8 / (8 - q[2]);
  return [hp.cx + q[0] * hp.S * f, hp.by - q[1] * hp.S * f, q[2]];
}
const LIGHT = (() => { const v = [-0.55, 0.75, 0.65], n = Math.hypot(...v); return v.map(x => x / n); })();
function shadeK(n, hp) {
  const q = rot(n, hp.yaw, 0);
  return 0.62 + 0.42 * Math.max(0, q[0] * LIGHT[0] + q[1] * LIGHT[1] + q[2] * LIGHT[2]);
}
function visible(n, hp) { return rot(n, hp.yaw, hp.pitch)[2] > 0.02; }
function bil(c, u, v) { // c = [p00, p10, p11, p01]
  const a = c[0].map((x, i) => lerp(x, c[1][i], u)), b = c[3].map((x, i) => lerp(x, c[2][i], u));
  return a.map((x, i) => lerp(x, b[i], v));
}
function quad3(c, u0, u1, v0, v1, hp) { return [bil(c, u0, v0), bil(c, u1, v0), bil(c, u1, v1), bil(c, u0, v1)].map(p => proj(p, hp)); }
function fillPts(pts, style) { poly(pts); ctx.fillStyle = style; ctx.fill(); }

const HM = { hw: 1, hd: 0.75, wh: 1.1, ridge: 1.85, oh: 0.13 };
function drawHouse(t, hp, alpha) {
  if (!hp.on || alpha <= 0) return;
  const { hw, hd, wh, ridge, oh } = HM;
  const wall = hex('#f1e4d0'), roofC = hex('#eef5fb'), trim = hex('#5f9cc9');
  ctx.save(); ctx.globalAlpha = alpha;
  // halo doré sous la maison
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  spr(SP.warm, hp.cx, hp.by - hp.S * 0.6, hp.S * 6.5, 0.45 * hp.r);
  ctx.restore();
  const walls = [
    { n: [0, 0, 1], c: [[-hw, 0, hd], [hw, 0, hd], [hw, wh, hd], [-hw, wh, hd]], kind: 'front' },
    { n: [0, 0, -1], c: [[hw, 0, -hd], [-hw, 0, -hd], [-hw, wh, -hd], [hw, wh, -hd]], kind: 'back' },
    { n: [1, 0, 0], c: [[hw, 0, hd], [hw, 0, -hd], [hw, wh, -hd], [hw, wh, hd]], kind: 'side', gable: [hw, ridge, 0] },
    { n: [-1, 0, 0], c: [[-hw, 0, -hd], [-hw, 0, hd], [-hw, wh, hd], [-hw, wh, -hd]], kind: 'side', gable: [-hw, ridge, 0] },
  ].filter(f => visible(f.n, hp));
  walls.sort((a, b) => rot(a.n, hp.yaw, hp.pitch)[2] - rot(b.n, hp.yaw, hp.pitch)[2]);
  const winGlow = [];
  for (const f of walls) {
    const k = shadeK(f.n, hp);
    const pts = f.c.map(p => proj(p, hp));
    if (f.gable) { pts.splice(3, 0, proj(f.gable, hp)); }
    fillPts(pts, rgb(wall, k));
    // soubassement
    fillPts(quad3(f.c, 0, 1, 0, 0.07, hp), rgb([200, 185, 165], k));
    const win = (u0, u1, v0, v1) => {
      const q = quad3(f.c, u0, u1, v0, v1, hp);
      fillPts(quad3(f.c, u0 - 0.025, u1 + 0.025, v0 - 0.035, v1 + 0.035, hp), rgb([255, 255, 255], k));
      const cx = q.reduce((s, p) => s + p[0], 0) / 4, cy = q.reduce((s, p) => s + p[1], 0) / 4;
      const g = ctx.createRadialGradient(cx, cy, 0, cx, cy, hp.S * 0.35);
      g.addColorStop(0, '#fff3cc'); g.addColorStop(1, '#f2be62');
      fillPts(q, g);
      // croisillons
      const m1 = quad3(f.c, (u0 + u1) / 2 - 0.006, (u0 + u1) / 2 + 0.006, v0, v1, hp), m2 = quad3(f.c, u0, u1, (v0 + v1) / 2 - 0.01, (v0 + v1) / 2 + 0.01, hp);
      fillPts(m1, 'rgba(255,255,255,0.9)'); fillPts(m2, 'rgba(255,255,255,0.9)');
      winGlow.push([cx, cy]);
    };
    if (f.kind === 'front') {
      win(0.1, 0.3, 0.42, 0.8); win(0.7, 0.9, 0.42, 0.8);
      // porte bleu iad, poignée dorée
      fillPts(quad3(f.c, 0.4, 0.6, 0.07, 0.68, hp), rgb([255, 255, 255], k));
      fillPts(quad3(f.c, 0.415, 0.585, 0.07, 0.655, hp), rgb(hex(C.iad), k * 0.95));
      fillPts(quad3(f.c, 0.43, 0.57, 0.38, 0.62, hp), rgb(hex('#7cc6f2'), k));
      const kn = proj(bil(f.c, 0.555, 0.33), hp);
      ctx.fillStyle = '#e8cd8e'; ctx.beginPath(); ctx.arc(kn[0], kn[1], hp.S * 0.025, 0, 6.283); ctx.fill();
      // couronne de Noël sur la porte
      const wr = proj(bil(f.c, 0.5, 0.53), hp);
      ctx.strokeStyle = '#3c7366'; ctx.lineWidth = hp.S * 0.035; ctx.beginPath(); ctx.arc(wr[0], wr[1], hp.S * 0.05, 0, 6.283); ctx.stroke();
      ctx.fillStyle = '#e1c27f'; ctx.beginPath(); ctx.arc(wr[0], wr[1] + hp.S * 0.05, hp.S * 0.018, 0, 6.283); ctx.fill();
    } else if (f.kind === 'side') {
      win(0.33, 0.67, 0.42, 0.8);
    } else {
      win(0.2, 0.42, 0.42, 0.8); win(0.58, 0.8, 0.42, 0.8);
    }
  }
  // toit (deux pans enneigés), toujours au-dessus des murs vus d'en haut
  const rf = [
    { n: [0, hd + oh, ridge - wh + 0.1], c: [[-hw - oh, wh - 0.06, hd + oh], [hw + oh, wh - 0.06, hd + oh], [hw + oh, ridge + 0.04, 0], [-hw - oh, ridge + 0.04, 0]] },
    { n: [0, hd + oh, -(ridge - wh + 0.1)], c: [[hw + oh, wh - 0.06, -hd - oh], [-hw - oh, wh - 0.06, -hd - oh], [-hw - oh, ridge + 0.04, 0], [hw + oh, ridge + 0.04, 0]] },
  ];
  rf.sort((a, b) => rot(a.n, hp.yaw, hp.pitch)[2] - rot(b.n, hp.yaw, hp.pitch)[2]);
  // cheminée (sur le pan arrière) dessinée avant le pan avant
  const drawChimney = () => {
    const x0 = 0.42, x1 = 0.68, z0 = -0.5, z1 = -0.24, y0 = 1.3, y1 = 2.12;
    const fs = [
      { n: [0, 0, 1], c: [[x0, y0, z1], [x1, y0, z1], [x1, y1, z1], [x0, y1, z1]] },
      { n: [1, 0, 0], c: [[x1, y0, z1], [x1, y0, z0], [x1, y1, z0], [x1, y1, z1]] },
      { n: [-1, 0, 0], c: [[x0, y0, z0], [x0, y0, z1], [x0, y1, z1], [x0, y1, z0]] },
      { n: [0, 0, -1], c: [[x1, y0, z0], [x0, y0, z0], [x0, y1, z0], [x1, y1, z0]] },
      { n: [0, 1, 0], c: [[x0, y1, z1], [x1, y1, z1], [x1, y1, z0], [x0, y1, z0]], top: true },
    ].filter(f => visible(f.n, hp));
    for (const f of fs) fillPts(f.c.map(p => proj(p, hp)), f.top ? '#ffffff' : rgb(hex('#d9c3a6'), shadeK(f.n, hp)));
  };
  rf.forEach((f, i) => {
    if (i === 1) drawChimney();
    if (!visible(f.n, hp) && i === 0) return;
    const pts = f.c.map(p => proj(p, hp));
    const k = shadeK(f.n, hp);
    fillPts(pts, rgb(roofC, k));
    // bordure bleue (rive) et neige
    ctx.strokeStyle = rgb(trim, k); ctx.lineWidth = hp.S * 0.05; ctx.lineJoin = 'round';
    ctx.beginPath(); ctx.moveTo(pts[0][0], pts[0][1]); ctx.lineTo(pts[1][0], pts[1][1]); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,255,255,0.9)'; ctx.lineWidth = hp.S * 0.03;
    ctx.beginPath(); ctx.moveTo(pts[3][0], pts[3][1]); ctx.lineTo(pts[2][0], pts[2][1]); ctx.stroke();
  });
  // guirlande lumineuse sous l'avant-toit (façade)
  const fr = rf.find(f => f.n[2] > 0);
  if (visible(fr.n, hp)) {
    for (let i = 0; i <= 12; i++) {
      const u = i / 12, p = proj([lerp(-hw - oh * 0.6, hw + oh * 0.6, u), wh - 0.1 - Math.sin(u * Math.PI * 6) * 0.03, hd + oh * 0.7], hp);
      const tw = 0.6 + 0.4 * Math.sin(t * 3 + i * 1.3);
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; spr(SP.gold, p[0], p[1], hp.S * 0.32, tw * hp.r); ctx.restore();
    }
  }
  // lueur chaude des fenêtres
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (const [x, y] of winGlow) spr(SP.warm, x, y, hp.S * (1.1 + hp.glow * 0.8), 0.45 * hp.glow);
  ctx.restore();
  ctx.restore();
}
/* spirale de particules autour de la maison */
function houseSparkles(t, hp, a) {
  if (!hp.on) return;
  ctx.save(); ctx.globalCompositeOperation = 'lighter';
  for (let k = 0; k < 70; k++) {
    const ph = (k * 0.618) % 1;
    const life = ((t * 0.32 + ph) % 1);
    const an = k * 2.399 + t * 1.4;
    const rad = hp.S * (1.5 + 0.5 * Math.sin(k)) * (0.8 + 0.4 * life);
    const x = hp.cx + Math.cos(an) * rad;
    const y = hp.by + hp.S * 0.6 - life * hp.S * 3.6 + Math.sin(an) * hp.S * 0.25;
    const al = Math.sin(Math.PI * life) * a * hp.r * (0.5 + 0.5 * Math.sin(t * 7 + k));
    spr(SP.gold, x, y, 12 + (k % 5) * 6, al);
  }
  ctx.restore();
}

function giftState(t) {
  const p = seg(t, 4.0, 5.4);
  const q = seg(t, 5.35, 6.7);
  return {
    rib: {
      a: 1 - eIn(seg(t, 4.5, 5.6)), slide: eIO(p),
      bowA: 1 - seg(t, 4.6, 5.5), bowS: 1 + 0.25 * eOut(p), bowRot: -0.5 * eIO(p),
      bowDx: 110 * eIO(p), bowDy: -220 * eOut(p), tail: eOut(p),
    },
    lid: { a: 1 - seg(t, 6.2, 6.8), dx: -170 * eOut(q), dy: -360 * eOut(q), rot: -0.42 * eOut(q) },
    L: eOut(seg(t, 5.25, 6.6)) * (0.92 + 0.08 * Math.sin(t * 3)),
  };
}

function drawWorld(t) {
  const st = giftState(t);
  const hp = houseParams(t);
  drawFloor();
  // sapins : un en arrière-plan flou, le principal à gauche
  ctx.save(); ctx.filter = 'blur(5px)'; ctx.globalAlpha = 0.75;
  drawTree(t, 935, 830, 560, 360, 21, 0.8);
  ctx.restore();
  drawTree(t, 280, 560, 860, 540, 11, 1);
  // petits cadeaux décoratifs
  smallGift(120, 1372, 120, 88, '#efe2cf', '#d5b77c');
  smallGift(820, 1388, 110, 74, '#f7fbff', '#c9a964');
  // ombre du grand cadeau
  const sg = ctx.createRadialGradient(560, 1440, 10, 560, 1440, 300);
  sg.addColorStop(0, 'rgba(20,50,90,0.35)'); sg.addColorStop(1, 'rgba(20,50,90,0)');
  ctx.fillStyle = sg; ctx.beginPath(); ctx.ellipse(575, 1440, 300, 46, 0, 0, 6.283); ctx.fill();
  const ox = 570, oy = 1135;
  drawRays(t, st.L, ox, oy);
  if (t > 5.3) drawGiftOpening(st.L);
  drawHouse(t, hp, 1);
  drawGiftBody(st.rib);
  drawLid(st.lid, st.rib, t);
  drawBow(st.rib, t);
  drawParticles(t, ox, oy, 1);
  houseSparkles(t, hp, 1);
}

function scene123(t) {
  const cam = camAt(t);
  // zoom final dans la fenêtre lumineuse de la maison (transition vers les vrais biens)
  const hp = houseParams(t);
  const door = proj([0, 0.55, HM.hd], hp);
  const [tx, ty] = toScreen(cam, door[0], door[1]);
  const Z = 1 + 2.6 * eIn(seg(t, 11.1, 12.05));
  drawSky(t);
  drawBokeh(t, 0.9, 1 + (cam.s - 1) * 0.3);
  ctx.save();
  ctx.translate(tx, ty); ctx.scale(Z, Z); ctx.translate(-tx, -ty);
  ctx.translate(cam.px, cam.py); ctx.scale(cam.s, cam.s); ctx.translate(-cam.fx, -cam.fy);
  drawWorld(t);
  ctx.restore();
  drawGarland(t, 150, 0.9);
  drawSnow(t, 0.9, 1);
  // vignettage cinéma
  const v = ctx.createRadialGradient(540, 960, 500, 540, 960, 1250);
  v.addColorStop(0, 'rgba(5,15,35,0)'); v.addColorStop(1, 'rgba(5,15,35,0.45)');
  ctx.fillStyle = v; ctx.fillRect(0, 0, W, H);
  // voile sombre en haut pour la lisibilité des textes
  const tg = ctx.createLinearGradient(0, 220, 0, 760);
  tg.addColorStop(0, 'rgba(10,30,60,0.35)'); tg.addColorStop(1, 'rgba(10,30,60,0)');
  ctx.fillStyle = tg; ctx.fillRect(0, 220, W, 540);

  const sh = { c: 'rgba(6,22,48,0.75)', b: 22, y: 3 };
  const F = 'italic 500 86px PF';
  revealText(t, ['Et si cette année…'], { y: 470, lh: 100, font: F, start: 0.7, out: 3.55, shadow: sh });
  goldRule(t, 535, 1.3, 3.55);
  revealText(t, ['Votre plus beau', 'cadeau…'], { y: 420, lh: 104, font: F, start: 4.45, out: 7.55, shadow: sh });
  goldRule(t, 590, 5.0, 7.55);
  revealText(t, ['Était votre futur', 'chez-vous ?'], { y: 420, lh: 104, font: F, start: 8.45, out: 11.1, shadow: sh });
  goldRule(t, 590, 9.0, 11.1);
  // éclair de lumière chaude
  const fl = eIn(seg(t, 11.25, 11.85)) * (1 - seg(t, 12.05, 12.7));
  if (fl > 0) {
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    spr(SP.white, tx, ty, 3200 * (0.4 + fl), fl * 1.2);
    ctx.restore();
    ctx.fillStyle = `rgba(255,246,228,${eIO(fl)})`; ctx.fillRect(0, 0, W, H);
  }
}

/* ============================================================
 * SCÈNE 4 : les biens (photos réelles fournies par Laura)
 * ============================================================ */
const S4 = { a: 12.0, b: 22.0 };
function coverDraw(img, s, ox, oy) {
  const r = Math.max(W / img.width, H / img.height) * s;
  const w = img.width * r, h = img.height * r;
  ctx.drawImage(img, (W - w) / 2 + ox, (H - h) / 2 + oy, w, h);
}
function placeholder(i, s) {
  const g = ctx.createLinearGradient(0, 0, W, H);
  g.addColorStop(0, '#dcecf7'); g.addColorStop(0.55, '#efe6d8'); g.addColorStop(1, '#c9e3f4');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  ctx.save(); ctx.translate(540, 760); ctx.scale(s, s);
  ctx.strokeStyle = '#b8914f'; ctx.lineWidth = 6; ctx.lineJoin = 'round';
  ctx.beginPath(); ctx.moveTo(-150, -10); ctx.lineTo(0, -140); ctx.lineTo(150, -10); ctx.moveTo(-110, -40); ctx.lineTo(-110, 130); ctx.lineTo(110, 130); ctx.lineTo(110, -40); ctx.stroke();
  ctx.strokeRect(-30, 40, 60, 90);
  ctx.restore();
  ctx.textAlign = 'center'; ctx.fillStyle = C.navy;
  ctx.font = 'italic 500 58px PF'; ctx.fillText(`Photo du bien n°${i + 1}`, 540, 1000);
  ctx.font = '400 32px PP'; ctx.fillStyle = 'rgba(22,58,95,0.7)'; ctx.fillText('à remplacer par votre photo', 540, 1060);
  ctx.textAlign = 'start';
}
function infoCard(t, b, lt, a) {
  const p = eOut(seg(lt, 0.25, 1.0));
  if (p <= 0 || a <= 0) return;
  const x0 = 90, x1 = 990;
  const hasMention = !!b.mention;
  const h = hasMention ? 384 : 350, y0 = 1515 - h + (1 - p) * 50;
  ctx.save(); ctx.globalAlpha = a * p;
  ctx.shadowColor = 'rgba(8,25,50,0.35)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 12;
  ctx.beginPath(); ctx.roundRect(x0, y0, x1 - x0, h, 34); ctx.fillStyle = 'rgba(255,255,255,0.94)'; ctx.fill();
  ctx.shadowColor = 'transparent';
  ctx.strokeStyle = 'rgba(201,165,100,0.85)'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.roundRect(x0 + 12, y0 + 12, x1 - x0 - 24, h - 24, 26); ctx.stroke();
  ctx.restore();
  const st = (k) => eOut(seg(lt, 0.45 + k * 0.12, 1.15 + k * 0.12)) * a;
  const txt = (s, y, font, col, k, ls = '0px') => {
    const q = st(k); if (q <= 0) return;
    ctx.save(); ctx.globalAlpha = q; ctx.font = font; ctx.letterSpacing = ls; ctx.fillStyle = col; ctx.textAlign = 'center';
    let fs = font; // réduit la taille si le texte dépasse
    while (ctx.measureText(s).width > 800) { const m = fs.match(/(\d+)px/); fs = fs.replace(/\d+px/, (+m[1] - 2) + 'px'); ctx.font = fs; }
    ctx.fillText(s, 540, y + (1 - q) * 16 + (1 - p) * 50); ctx.restore();
  };
  let y = 1515 - h;
  txt((b.commune || '').toUpperCase(), y + 76, '500 30px PP', C.goldD, 0, '6px');
  txt(b.type || '', y + 148, '600 54px PF', C.navy, 1);
  txt(b.surface || '', y + 202, '400 34px PP', 'rgba(22,58,95,0.85)', 2);
  const q = st(3);
  if (q > 0) {
    ctx.save(); ctx.globalAlpha = q;
    const gr = ctx.createLinearGradient(400, 0, 680, 0);
    gr.addColorStop(0, 'rgba(201,165,100,0)'); gr.addColorStop(0.5, 'rgba(201,165,100,1)'); gr.addColorStop(1, 'rgba(201,165,100,0)');
    ctx.fillStyle = gr; ctx.fillRect(400, y + 232 + (1 - p) * 50, 280, 2.5); ctx.restore();
  }
  txt(b.prix || '', y + 302, '600 68px PF', C.iadD, 3);
  if (hasMention) txt(b.mention, y + 346, '300 24px PP', 'rgba(22,58,95,0.75)', 4);
}
const BUF = [newCanvas(), newCanvas()];
function drawBien(t, i, lt, D) {
  const b = CFG.biens[i];
  const img = IMG.biens[i];
  const dir = i % 2 ? -1 : 1;
  const k = clamp(lt / (D + 0.8));
  const s = dir > 0 ? lerp(1.04, 1.14, k) : lerp(1.14, 1.04, k);
  if (img) coverDraw(img, s, dir * lerp(-18, 18, k), lerp(10, -10, k));
  else placeholder(i, lerp(0.96, 1.04, k));
  // dégradés de lisibilité (haut : titre, bas : fiche)
  let g = ctx.createLinearGradient(0, 0, 0, 640);
  g.addColorStop(0, 'rgba(10,32,62,0.62)'); g.addColorStop(1, 'rgba(10,32,62,0)');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, 640);
  g = ctx.createLinearGradient(0, 1000, 0, H);
  g.addColorStop(0, 'rgba(10,32,62,0)'); g.addColorStop(1, 'rgba(10,32,62,0.55)');
  ctx.fillStyle = g; ctx.fillRect(0, 1000, W, H - 1000);
  infoCard(t, b, lt, 1);
}
function scene4(t) {
  const N = Math.max(1, CFG.biens.length), D = (S4.b - S4.a) / N, X = 0.7;
  ctx.fillStyle = '#0f2846'; ctx.fillRect(0, 0, W, H);
  for (let i = 0; i < N; i++) {
    const a = S4.a + i * D, lt = t - a;
    if (t < a - X / 2 || t > a + D + X / 2) continue;
    const alpha = i === 0 ? 1 : eIO(seg(t, a - X / 2, a + X / 2));
    withCtx(BUF[i % 2], () => { ctx.clearRect(0, 0, W, H); drawBien(t, i, lt + X / 2, D); });
    ctx.save(); ctx.globalAlpha = alpha; ctx.drawImage(BUF[i % 2], 0, 0); ctx.restore();
  }
  // balayage lumineux doré à chaque changement de bien
  for (let i = 1; i < N; i++) {
    const tb = S4.a + i * D, u = seg(t, tb - 0.45, tb + 0.45);
    if (u <= 0 || u >= 1) continue;
    ctx.save(); ctx.globalCompositeOperation = 'lighter';
    const x = lerp(-500, 1600, eIO(u));
    ctx.translate(x, 960); ctx.rotate(0.35);
    const g = ctx.createLinearGradient(-260, 0, 260, 0);
    g.addColorStop(0, 'rgba(255,225,160,0)'); g.addColorStop(0.5, `rgba(255,236,200,${0.55 * Math.sin(Math.PI * u)})`); g.addColorStop(1, 'rgba(255,225,160,0)');
    ctx.fillStyle = g; ctx.fillRect(-260, -1400, 520, 2800);
    ctx.restore();
    for (let k = 0; k < 14; k++) {
      const yy = 200 + k * 120, xx = x + (yy - 960) * -0.36 + Math.sin(k * 7) * 90;
      glint(xx, yy, 18 + (k % 3) * 10, Math.sin(Math.PI * u) * 0.8, k);
    }
  }
  drawSnow(t, 0.55, 0.45);
  // titre de la séquence
  const sh = { c: 'rgba(6,22,48,0.8)', b: 20, y: 3 };
  revealText(t, ['Découvrez les biens', 'qui pourraient devenir', 'votre nouveau chez-vous.'],
    { y: 360, lh: 74, font: 'italic 500 60px PF', start: 12.45, stagger: 0.06, out: 21.55, shadow: sh });
  // sortie de l'éclair de la scène 3
  const fl = 1 - seg(t, 12.05, 12.7);
  if (fl > 0) { ctx.fillStyle = `rgba(255,246,228,${eIO(fl)})`; ctx.fillRect(0, 0, W, H); }
}

/* ============================================================
 * SCÈNE 5 : écran final
 * ============================================================ */
function drawKey(len, sc) {
  // clé dorée : anneau, tige, panneton
  ctx.save(); ctx.scale(sc, sc);
  const g = ctx.createLinearGradient(-40, 0, 40, len);
  g.addColorStop(0, '#fbefcf'); g.addColorStop(0.3, '#dcc08a'); g.addColorStop(0.55, '#b48a47'); g.addColorStop(0.8, '#ecd8a8'); g.addColorStop(1, '#bf9652');
  ctx.fillStyle = g;
  ctx.beginPath(); ctx.arc(0, 0, 46, 0, 6.283); ctx.arc(0, 0, 24, 0, 6.283, true); ctx.fill('evenodd');
  // motif décoratif dans l'anneau
  ctx.strokeStyle = 'rgba(255,250,230,0.55)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(0, 0, 36, -2.4, -0.6); ctx.stroke();
  ctx.beginPath(); ctx.roundRect(-9, 40, 18, len - 40, 6); ctx.fill();
  ctx.beginPath(); ctx.ellipse(0, 52, 16, 8, 0, 0, 6.283); ctx.fill();
  ctx.beginPath(); ctx.moveTo(9, len - 70); ctx.lineTo(44, len - 70); ctx.lineTo(44, len - 52); ctx.lineTo(30, len - 52);
  ctx.lineTo(30, len - 40); ctx.lineTo(48, len - 40); ctx.lineTo(48, len - 14); ctx.lineTo(9, len - 14); ctx.closePath(); ctx.fill();
  ctx.fillStyle = 'rgba(255,255,255,0.35)'; ctx.fillRect(-5, 60, 4, len - 90);
  ctx.restore();
}
function scene5(t) {
  const lt = t - 22.0;
  const g = ctx.createRadialGradient(540, 760, 80, 540, 900, 1400);
  g.addColorStop(0, '#f1f9ff'); g.addColorStop(0.45, '#cde9fb'); g.addColorStop(1, '#93ccef');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  drawBokeh(t, 0.3, 1);
  drawGarland(t, 140, 0.85, 55);
  // halo derrière les clés
  ctx.save(); ctx.globalCompositeOperation = 'lighter'; spr(SP.warm, 540, 720, 900, 0.35 * eOut(seg(lt, 0.6, 1.6))); ctx.restore();

  const SIL = !!IMG.silhouette;
  const p1 = SIL ? 1 - eIO(seg(t, 23.9, 24.5)) : 1;   // avec silhouette : question + clés, puis Laura en buste
  revealText(t, ['Et si nous trouvions', 'ensemble votre', 'futur chez-vous ?'],
    { y: 345, lh: 84, font: 'italic 500 68px PF', color: C.navy, start: 22.3, stagger: 0.07, rise: 18, out: SIL ? 23.9 : null, outDur: 0.5 });

  // clés dorées suspendues à un ruban, balancement amorti
  const ka = eOut(seg(lt, 0.6, 1.5)) * p1;
  if (ka > 0) {
    const sw = 0.22 * Math.sin(2.4 * (lt - 0.6)) * Math.exp(-0.5 * Math.max(0, lt - 0.6)) + 0.03 * Math.sin(t * 1.3);
    ctx.save(); ctx.globalAlpha = ka;
    ctx.translate(540, 560 - (1 - ka) * 60); ctx.rotate(sw);
    // nœud de ruban bleu
    ctx.fillStyle = C.iad;
    ctx.beginPath(); ctx.ellipse(-28, 0, 30, 14, -0.35, 0, 6.283); ctx.ellipse(28, 0, 30, 14, 0.35, 0, 6.283); ctx.fill();
    ctx.beginPath(); ctx.moveTo(-6, 4); ctx.lineTo(-22, 46); ctx.lineTo(-10, 42); ctx.lineTo(0, 8); ctx.moveTo(6, 4); ctx.lineTo(22, 46); ctx.lineTo(10, 42); ctx.lineTo(0, 8); ctx.fill();
    ctx.fillStyle = '#3d9ad6'; ctx.beginPath(); ctx.arc(0, 0, 10, 0, 6.283); ctx.fill();
    // anneau
    ctx.strokeStyle = '#d2b26f'; ctx.lineWidth = 7; ctx.beginPath(); ctx.arc(0, 52, 30, 0, 6.283); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,248,225,0.7)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.arc(0, 52, 30, -2.6, -1.2); ctx.stroke();
    ctx.save(); ctx.translate(-22, 70); ctx.rotate(0.5 + sw * 0.6); ctx.translate(0, 46 * 1.12); drawKey(235, 1.12); ctx.restore();
    ctx.save(); ctx.translate(22, 70); ctx.rotate(-0.42 - sw * 0.4); ctx.translate(0, 46 * 0.98); drawKey(210, 0.98); ctx.restore();
    ctx.restore();
    // scintillements autour des clés
    for (let k = 0; k < 7; k++) {
      const an = k * 0.9 + lt * 0.6, rr = 140 + 40 * Math.sin(k * 3);
      glint(540 + Math.cos(an) * rr, 720 + Math.sin(an) * rr * 0.8, 24 + (k % 3) * 8, ka * 0.75 * (0.5 + 0.5 * Math.sin(t * 4 + k * 2)), k);
    }
  }

  if (SIL) {
    endSilhouette(t); drawSnow(t, 0.95, 0.55);
    const fa = 1 - seg(t, 21.95, 22.5);
    if (fa > 0) { ctx.fillStyle = `rgba(255,248,235,${eIO(fa)})`; ctx.fillRect(0, 0, W, H); }
    return;
  }
  // bloc identité
  const c = CFG.contact;
  const hasPhoto = !!IMG.portrait;
  const blockA = eOut(seg(t, 23.7, 24.6));
  if (hasPhoto) {
    // portrait rond à gauche du nom
    const a = blockA; if (a > 0) {
      ctx.save(); ctx.globalAlpha = a;
      const cx = 200, cy = 990, r = 92;
      ctx.beginPath(); ctx.arc(cx, cy, r + 6, 0, 6.283); ctx.fillStyle = '#d9bd84'; ctx.fill();
      ctx.save(); ctx.beginPath(); ctx.arc(cx, cy, r, 0, 6.283); ctx.clip();
      const im = IMG.portrait, s = Math.max(2 * r / im.width, 2 * r / im.height);
      ctx.drawImage(im, cx - im.width * s / 2, cy - im.height * s / 2, im.width * s, im.height * s); ctx.restore();
      ctx.restore();
    }
    revealText(t, [c.nom], { x: 320, align: 'left', y: 975, lh: 0, font: '600 66px PF', color: C.navy, start: 23.7, stagger: 0.1 });
    revealText(t, [c.titre], { x: 322, align: 'left', y: 1022, lh: 0, font: '400 26px PP', color: C.navy, start: 24.0, stagger: 0.03 });
    if (IMG.logo) { const a2 = eOut(seg(t, 24.2, 24.9)); if (a2 > 0) { ctx.save(); ctx.globalAlpha = a2; const lh = 56, lw = IMG.logo.width * lh / IMG.logo.height; ctx.drawImage(IMG.logo, 322, 1040, lw, lh); ctx.restore(); } }
    else revealText(t, [c.reseau], { x: 322, align: 'left', y: 1078, lh: 0, font: '600 36px PP', color: C.iadD, start: 24.2, ls: '1px' });
  } else {
    revealText(t, [c.nom], { y: 985, lh: 0, font: '600 76px PF', color: C.navy, start: 23.7, stagger: 0.1 });
    revealText(t, [c.titre], { y: 1040, lh: 0, font: '400 33px PP', color: C.navy, start: 24.0, stagger: 0.035 });
    if (IMG.logo) { const a2 = eOut(seg(t, 24.2, 24.9)); if (a2 > 0) { ctx.save(); ctx.globalAlpha = a2; const lh = 62, lw = IMG.logo.width * lh / IMG.logo.height; ctx.drawImage(IMG.logo, 540 - lw / 2, 1060, lw, lh); ctx.restore(); } }
    else revealText(t, [c.reseau], { y: 1098, lh: 0, font: '600 40px PP', color: C.iadD, start: 24.2, ls: '2px' });
  }
  goldRule(t, 1140, 24.3, null, 170, '190,150,80');

  // appel à l'action
  const ca = eOut(seg(t, 24.9, 25.6));
  if (ca > 0) {
    ctx.save(); ctx.globalAlpha = ca;
    const y0 = 1172 + (1 - ca) * 20;
    ctx.shadowColor = 'rgba(20,60,100,0.18)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 8;
    ctx.beginPath(); ctx.roundRect(110, y0, 860, 136, 68); ctx.fillStyle = 'rgba(255,255,255,0.9)'; ctx.fill();
    ctx.shadowColor = 'transparent'; ctx.strokeStyle = 'rgba(201,165,100,0.9)'; ctx.lineWidth = 2.5; ctx.stroke();
    ctx.fillStyle = C.navy; ctx.textAlign = 'center'; ctx.font = '500 36px PP';
    ctx.fillText('Contactez-moi pour découvrir', 540, y0 + 58);
    ctx.fillText('mes biens disponibles.', 540, y0 + 104);
    ctx.restore();
    // reflet qui traverse le bouton
    const u = seg(t, 25.5, 26.4);
    if (u > 0 && u < 1) {
      ctx.save(); ctx.beginPath(); ctx.roundRect(110, y0, 860, 136, 68); ctx.clip(); ctx.globalCompositeOperation = 'lighter';
      const x = lerp(0, 1080, eIO(u)), gg = ctx.createLinearGradient(x - 120, 0, x + 120, 0);
      gg.addColorStop(0, 'rgba(255,240,200,0)'); gg.addColorStop(0.5, 'rgba(255,240,200,0.55)'); gg.addColorStop(1, 'rgba(255,240,200,0)');
      ctx.fillStyle = gg; ctx.fillRect(x - 120, y0, 240, 136); ctx.restore();
    }
  }
  // coordonnées
  const lines = [];
  if (c.tel) lines.push([c.tel, '600 46px PP', C.navy, 58]);
  if (c.mail) lines.push([c.mail, '400 31px PP', C.navy, 46]);
  if (c.insta) lines.push([c.insta, '500 31px PP', C.iadD, 46]);
  let yy = 1378;
  lines.forEach((l, k) => {
    revealText(t, [l[0]], { y: yy, lh: 0, font: l[1], color: l[2], start: 25.5 + k * 0.18, stagger: 0.05, rise: 12 });
    yy += l[3];
  });
  drawSnow(t, 0.95, 0.55);
  // ouverture depuis la scène 4
  const fa = 1 - seg(t, 21.95, 22.5);
  if (fa > 0) { ctx.fillStyle = `rgba(255,248,235,${eIO(fa)})`; ctx.fillRect(0, 0, W, H); }
}

/* écran final avec Laura en buste (photo détourée) */
function endSilhouette(t) {
  const c = CFG.contact, im = IMG.silhouette;
  const a = eOut(seg(t, 24.15, 25.0));
  if (a > 0) {
    const h = 770, w = im.width * h / im.height, x = 540 - w / 2, y = 262 + (1 - a) * 70;
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; spr(SP.warm, 540, 640, 1100, 0.32 * a); ctx.restore();
    ctx.save(); ctx.globalAlpha = a * 0.9;
    const g = ctx.createRadialGradient(540, 620, 60, 540, 640, 420);
    g.addColorStop(0, 'rgba(255,255,255,0.85)'); g.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = g; ctx.fillRect(0, 200, W, 900); ctx.restore();
    ctx.save(); ctx.globalAlpha = a; ctx.drawImage(im, x, y, w, h); ctx.restore();
    for (let k = 0; k < 6; k++) {
      const an = k * 1.05 + t * 0.5, rr = 360 + 30 * Math.sin(k * 2);
      glint(540 + Math.cos(an) * rr, 640 + Math.sin(an) * rr * 0.75, 22 + (k % 3) * 8, a * 0.7 * (0.5 + 0.5 * Math.sin(t * 4 + k * 2)), k);
    }
  }
  revealText(t, [c.nom], { y: 1100, lh: 0, font: '600 72px PF', color: C.navy, start: 24.55, stagger: 0.1 });
  revealText(t, [c.titre], { y: 1150, lh: 0, font: '400 32px PP', color: C.navy, start: 24.75, stagger: 0.03 });
  const la = eOut(seg(t, 24.95, 25.6));
  if (la > 0) {
    ctx.save(); ctx.globalAlpha = la;
    if (IMG.logo) { const lh = 58, lw = IMG.logo.width * lh / IMG.logo.height; ctx.drawImage(IMG.logo, 540 - lw / 2, 1170, lw, lh); }
    else { ctx.font = '600 38px PP'; ctx.fillStyle = C.iadD; ctx.textAlign = 'center'; ctx.fillText(c.reseau, 540, 1212); }
    ctx.restore();
  }
  const ca = eOut(seg(t, 25.3, 26.0));
  if (ca > 0) {
    const y0 = 1250 + (1 - ca) * 20;
    ctx.save(); ctx.globalAlpha = ca;
    ctx.shadowColor = 'rgba(20,60,100,0.18)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 8;
    ctx.beginPath(); ctx.roundRect(120, y0, 840, 122, 61); ctx.fillStyle = 'rgba(255,255,255,0.93)'; ctx.fill();
    ctx.shadowColor = 'transparent'; ctx.strokeStyle = 'rgba(201,165,100,0.9)'; ctx.lineWidth = 2.5; ctx.stroke();
    ctx.fillStyle = C.navy; ctx.textAlign = 'center'; ctx.font = '500 34px PP';
    ctx.fillText('Contactez-moi pour découvrir', 540, y0 + 52); ctx.fillText('mes biens disponibles.', 540, y0 + 95);
    ctx.restore();
    const u = seg(t, 26.1, 26.9);
    if (u > 0 && u < 1) {
      ctx.save(); ctx.beginPath(); ctx.roundRect(120, y0, 840, 122, 61); ctx.clip(); ctx.globalCompositeOperation = 'lighter';
      const x = lerp(0, 1080, eIO(u)), gg = ctx.createLinearGradient(x - 120, 0, x + 120, 0);
      gg.addColorStop(0, 'rgba(255,240,200,0)'); gg.addColorStop(0.5, 'rgba(255,240,200,0.55)'); gg.addColorStop(1, 'rgba(255,240,200,0)');
      ctx.fillStyle = gg; ctx.fillRect(x - 120, y0, 240, 122); ctx.restore();
    }
  }
  const lines = [];
  if (c.tel) lines.push([c.tel, '600 44px PP', C.navy, 46]);
  if (c.mail) lines.push([c.mail, '400 30px PP', C.navy, 40]);
  if (c.insta) lines.push([c.insta, '500 30px PP', C.iadD, 40]);
  let yy = 1428;
  lines.forEach((l, k) => { revealText(t, [l[0]], { y: yy, lh: 0, font: l[1], color: l[2], start: 25.8 + k * 0.15, stagger: 0.05, rise: 12 }); yy += l[3]; });
}

/* ============================================================ */
const BUFX = newCanvas();
function render(t) {
  ctx = main.getContext('2d');
  ctx.save();
  ctx.clearRect(0, 0, W, H);
  if (t < 12.05) scene123(t);
  else if (t < 21.95) scene4(t);
  else scene5(t);
  // transition lumineuse scène 4 → 5
  if (t >= 21.5 && t < 21.95) {
    const u = eIO(seg(t, 21.5, 21.95));
    ctx.save(); ctx.globalCompositeOperation = 'lighter'; spr(SP.white, 540, 960, 3000 * u, u); ctx.restore();
    ctx.fillStyle = `rgba(255,248,235,${u})`; ctx.fillRect(0, 0, W, H);
  }
  ctx.restore();
}

function loadImg(src) {
  return new Promise((res) => {
    if (!src) return res(null);
    const im = new Image(); im.onload = () => res(im); im.onerror = () => { console.error('image introuvable : ' + src); res(null); }; im.src = src;
  });
}
async function setup(cfg) {
  CFG = Object.assign(CFG, cfg);
  CFG.contact = Object.assign({ nom: 'Laura Alvaro', titre: 'Conseillère indépendante en immobilier', reseau: 'iad France' }, cfg.contact || {});
  IMG.biens = await Promise.all((CFG.biens || []).map(b => loadImg(b.photo)));
  IMG.logo = await loadImg(CFG.logo);
  IMG.portrait = await loadImg(CFG.portrait);
  IMG.silhouette = await loadImg(CFG.silhouette);
  await Promise.all(['500 40px PF', '600 40px PF', 'italic 500 40px PF', '300 40px PP', '400 40px PP', '500 40px PP', '600 40px PP'].map(f => document.fonts.load(f)));
  await document.fonts.ready;
  return { biens: IMG.biens.map(x => !!x), logo: !!IMG.logo, portrait: !!IMG.portrait, silhouette: !!IMG.silhouette };
}
window.render = render; window.setup = setup; window.DUREE = DUREE;
