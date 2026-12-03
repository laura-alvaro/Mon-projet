/* Reel 2 de la collection « La magie de Noël rencontre l'immobilier » :
 * « La liste au Père Noël des acquéreurs ». 1080x1920, 30 s.
 * S'appuie sur le moteur du Reel 1 (../noel/scene.js) : palette, sprites, neige, maison 3D, clés, textes animés.
 */
'use strict';
const C2 = window.CONFIG;
const eob = t => { const c1 = 1.5, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };
const NAVY = '#16365C', GOLD_INK = '#A8854A', PAPER = '#FCF8F0';
window.ready = window.ready.then(async () => { await document.fonts.load('80px GreatVibes'); await document.fonts.ready; return true; });

/* ---------- caméra du bureau ---------- */
function deskCam(t) {
  const u = eio(prog(t, 0, 1.9));
  return { fx: 540, fy: lerp(1250, 1330, u), s: lerp(1.0, 1.3, u) };
}
const ENV = { x: 540, y: 1330, w: 700, h: 460 };

/* ---------- décor : mur, bureau, objets ---------- */
function drawWall(t, c) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, COL.skyTop); g.addColorStop(.35, COL.skyMid); g.addColorStop(.62, COL.skyLow); g.addColorStop(1, COL.horizon);
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  applyCam(c, .35);
  const r = rng(15);
  for (let i = 0; i < 20; i++) {
    const x = r() * W, y = lerp(120, 1000, r()), s = lerp(60, 180, r()), gold = r() < .6, ph = r() * 6.28;
    spr(gold ? SPR.bokehGold : SPR.bokeh, x + Math.sin(t * .25 + ph) * 12, y, s, .11 + .07 * Math.sin(t * .7 + ph), 'screen');
  }
  applyCam(c, .3); garland(t, -80, 200, 1160, 240, 110, 18, 6); applyCam(c);
}
function drawDesk(t) {
  // plateau en bois clair
  const top = 1040;
  const g = ctx.createLinearGradient(0, top, 0, 2200);
  g.addColorStop(0, '#E9D9C2'); g.addColorStop(.25, '#E2CFB3'); g.addColorStop(1, '#CDB592');
  ctx.fillStyle = g; ctx.fillRect(-400, top, 1900, 1400);
  ctx.save(); ctx.globalAlpha = .18; ctx.strokeStyle = '#B79A72'; ctx.lineWidth = 2;
  const r = rng(3);
  for (let i = 0; i < 26; i++) {
    const y = top + 20 + i * 40 + r() * 10; ctx.beginPath(); ctx.moveTo(-400, y);
    for (let x = -400; x <= 1500; x += 100) ctx.lineTo(x, y + Math.sin(x * .004 + i) * 6 + (r() - .5) * 3);
    ctx.stroke();
  }
  ctx.restore();
  ctx.fillStyle = 'rgba(255,255,255,.55)'; ctx.fillRect(-400, top, 1900, 4);
  const sh = ctx.createLinearGradient(0, top, 0, top + 60); sh.addColorStop(0, 'rgba(90,70,40,.18)'); sh.addColorStop(1, 'rgba(90,70,40,0)');
  ctx.fillStyle = sh; ctx.fillRect(-400, top + 4, 1900, 60);
}
function drawBranch(t, x0, y0, rot, sc) {
  ctx.save(); ctx.translate(x0, y0); ctx.rotate(rot); ctx.scale(sc, sc);
  ctx.save(); ctx.globalAlpha = .18; ctx.fillStyle = '#4A3A20'; ctx.beginPath(); ctx.ellipse(170, 40, 200, 40, 0, 0, 7); ctx.fill(); ctx.restore();
  const pts = []; for (let i = 0; i <= 30; i++) { const u = i / 30; pts.push([u * 360, -Math.sin(u * 2.4) * 40]); }
  ctx.strokeStyle = '#5E4630'; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); ctx.stroke();
  const r = rng(9);
  for (let i = 2; i < pts.length; i++) {
    const [x, y] = pts[i], len = 70 * (1 - i / 40);
    for (const s of [-1, 1]) for (let k = 0; k < 3; k++) {
      const a = s * (0.9 + k * .25) + (r() - .5) * .2 - .3;
      ctx.strokeStyle = ['#2B5A5E', '#356B6E', '#21494D'][k]; ctx.lineWidth = 4;
      ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + Math.cos(a) * len * .5 + 10, y + Math.sin(a) * len); ctx.stroke();
    }
  }
  // petites boules dorées et neige
  for (const [x, y, rr] of [[150, 10, 16], [265, -30, 13], [60, 30, 11]]) {
    const gg = ctx.createRadialGradient(x - rr * .3, y - rr * .3, 1, x, y, rr); gg.addColorStop(0, '#FFF6DA'); gg.addColorStop(.5, '#D8B676'); gg.addColorStop(1, '#9A783E');
    ctx.fillStyle = gg; ctx.beginPath(); ctx.arc(x, y, rr, 0, 7); ctx.fill();
  }
  ctx.restore();
}
function drawQuill(x, y, rot, len, alpha = 1, shadow = true) {
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.rotate(rot);
  if (shadow) { ctx.save(); ctx.globalAlpha = alpha * .2; ctx.fillStyle = '#4A3A20'; ctx.beginPath(); ctx.ellipse(len * .5, 14, len * .5, 12, 0, 0, 7); ctx.fill(); ctx.restore(); }
  // plume : x = 0 la pointe, x = len le bout
  ctx.beginPath(); ctx.moveTo(len * .18, 0);
  ctx.bezierCurveTo(len * .4, -len * .14, len * .85, -len * .12, len, -len * .02);
  ctx.bezierCurveTo(len * .85, len * .07, len * .45, len * .08, len * .18, 0); ctx.closePath();
  ctx.fillStyle = goldGrad(len * .2, -len * .1, len, len * .08); ctx.fill();
  ctx.strokeStyle = 'rgba(140,105,55,.5)'; ctx.lineWidth = 1.2;
  for (let i = 1; i < 14; i++) { const u = .22 + i * .055; ctx.beginPath(); ctx.moveTo(len * u, 0); ctx.lineTo(len * (u + .06), -len * .09 * Math.sin(Math.PI * (u - .1) / .95)); ctx.stroke(); }
  ctx.strokeStyle = '#8E6D3A'; ctx.lineWidth = 2.5; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(len * .98, -len * .015); ctx.stroke();
  ctx.fillStyle = '#5A4528'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(len * .1, -4); ctx.lineTo(len * .1, 4); ctx.closePath(); ctx.fill();
  ctx.restore();
}
function drawDeskLights(t) {
  // guirlande posée sur le bureau
  const pt = u => [lerp(-60, 1140, u), 1700 + Math.sin(u * 6.5) * 50 + u * 40];
  ctx.save(); ctx.strokeStyle = 'rgba(120,100,70,.5)'; ctx.lineWidth = 2.5; ctx.beginPath();
  for (let i = 0; i <= 60; i++) { const [x, y] = pt(i / 60); i ? ctx.lineTo(x, y) : ctx.moveTo(x, y); } ctx.stroke(); ctx.restore();
  for (let i = 0; i < 14; i++) {
    const [x, y] = pt((i + .5) / 14), tw = .6 + .4 * Math.sin(t * 2.6 + i * 1.9);
    spr(SPR.warm, x, y, 90, .6 * tw); ctx.fillStyle = '#FFF3D2'; ctx.beginPath(); ctx.arc(x, y, 6, 0, 7); ctx.fill();
  }
}
function drawDeskScene(t, c, withEnvelope) {
  drawWall(t, c);
  applyCam(c);
  drawDesk(t);
  drawBranch(t, 70, 1120, -.12, 1.05);
  drawSmallGift(930, 1150, 120, 100, '#F7FBFE', '#D9B979', 26);
  drawQuill(760, 1600, -1.05, 420);
  drawDeskLights(t);
  for (const [x, y, rr, gold] of [[200, 1590, 26, 1], [262, 1630, 20, 0], [930, 1500, 22, 1]]) {
    const g = ctx.createRadialGradient(x - rr * .35, y - rr * .4, 2, x, y, rr);
    if (gold) { g.addColorStop(0, '#FFF7DE'); g.addColorStop(.45, '#DDBD80'); g.addColorStop(1, '#8F6D36'); } else { g.addColorStop(0, '#FFFFFF'); g.addColorStop(.5, '#BFE2F8'); g.addColorStop(1, '#5E9CC6'); }
    ctx.save(); ctx.globalAlpha = .2; ctx.fillStyle = '#4A3A20'; ctx.beginPath(); ctx.ellipse(x + 8, y + rr, rr, rr * .3, 0, 0, 7); ctx.fill(); ctx.restore();
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(x, y, rr, 0, 7); ctx.fill();
  }
}

/* ---------- enveloppe & cachet de cire ---------- */
function drawSeal(r, split, alpha, stamp = 0) {
  if (alpha <= 0) return;
  const half = (side) => {
    ctx.save();
    if (split > 0) { ctx.translate(side * split * 34, split * 18); ctx.rotate(side * split * .35); }
    ctx.beginPath(); if (split > 0) { ctx.rect(side < 0 ? -r * 1.4 : 0, -r * 1.4, r * 1.4, r * 2.8); ctx.clip(); }
    ctx.beginPath();
    for (let i = 0; i < 28; i++) { const a = i / 28 * Math.PI * 2, rr = r * (1 + .07 * Math.sin(a * 5) + .04 * Math.sin(a * 11 + 1)); ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
    ctx.closePath();
    const g = ctx.createRadialGradient(-r * .3, -r * .35, 2, 0, 0, r * 1.1);
    g.addColorStop(0, '#F3DDA6'); g.addColorStop(.45, '#C9A05A'); g.addColorStop(1, '#8C6731');
    ctx.fillStyle = g; ctx.shadowColor = 'rgba(60,40,10,.35)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4; ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(110,80,35,.6)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(0, 0, r * .68, 0, 7); ctx.stroke();
    ctx.strokeStyle = 'rgba(255,240,205,.5)'; ctx.lineWidth = 1.5; ctx.beginPath(); ctx.arc(-1, -1, r * .68, Math.PI, Math.PI * 1.6); ctx.stroke();
    // étoile en relief
    ctx.beginPath();
    for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? r * .17 : r * .42; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
    ctx.closePath(); ctx.fillStyle = 'rgba(120,88,40,.55)'; ctx.fill();
    ctx.restore();
  };
  ctx.save(); ctx.globalAlpha *= alpha; ctx.scale(1 + stamp * .5, 1 + stamp * .5);
  half(-1); if (split > 0) half(1);
  ctx.restore();
}
// flap : 0 fermé, 1 ouvert ; out : sortie de la lettre (0..1)
function drawEnvelope(t, x, y, sc, rot, alpha, flap, out, seal, showLetter = true) {
  if (alpha <= 0) return;
  const w = ENV.w, h = ENV.h;
  ctx.save(); ctx.globalAlpha = alpha; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc);
  // ombre
  ctx.save(); ctx.globalAlpha = alpha * .25; ctx.fillStyle = '#3A2A10'; ctx.filter = 'none';
  roundRect(-w / 2 + 14, -h / 2 + 22, w, h, 10); ctx.fill(); ctx.restore();
  // fond (intérieur)
  roundRect(-w / 2, -h / 2, w, h, 10); ctx.fillStyle = '#93C7EA'; ctx.fill();
  const fy = Math.cos(Math.PI * flap); // 1 fermé -> -1 ouvert
  const flapPath = () => { ctx.beginPath(); ctx.moveTo(-w / 2, -h / 2); ctx.lineTo(w / 2, -h / 2); ctx.lineTo(0, -h / 2 + h * .58 * fy); ctx.closePath(); };
  if (fy < 0) { flapPath(); ctx.fillStyle = '#D6ECFB'; ctx.fill(); ctx.strokeStyle = 'rgba(80,130,170,.25)'; ctx.lineWidth = 2; ctx.stroke(); }
  // lettre
  if (showLetter && out > 0) {
    const lw = w * .88, lh = h * .8, cy = .05 * h - .62 * h * out;
    ctx.fillStyle = PAPER; ctx.shadowColor = 'rgba(40,60,90,.2)'; ctx.shadowBlur = 8;
    ctx.fillRect(-lw / 2, cy - lh / 2, lw, lh); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(205,170,105,.8)'; ctx.lineWidth = 2; ctx.strokeRect(-lw / 2 + 14, cy - lh / 2 + 14, lw - 28, lh - 28);
  }
  // poche avant
  ctx.beginPath(); ctx.moveTo(-w / 2, -h / 2); ctx.lineTo(0, h * .08); ctx.lineTo(w / 2, -h / 2); ctx.lineTo(w / 2, h / 2 - 10);
  ctx.quadraticCurveTo(w / 2, h / 2, w / 2 - 10, h / 2); ctx.lineTo(-w / 2 + 10, h / 2); ctx.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - 10); ctx.closePath();
  const pg = ctx.createLinearGradient(-w / 2, -h / 2, w / 2, h / 2); pg.addColorStop(0, '#CBE9FB'); pg.addColorStop(1, '#A6D6F4');
  ctx.fillStyle = pg; ctx.fill();
  ctx.strokeStyle = 'rgba(70,120,165,.22)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(-w / 2, h / 2); ctx.lineTo(-w * .08, h * .02); ctx.moveTo(w / 2, h / 2); ctx.lineTo(w * .08, h * .02); ctx.stroke();
  // rabat fermé
  if (fy >= 0) {
    flapPath(); const fg = ctx.createLinearGradient(0, -h / 2, 0, -h / 2 + h * .58); fg.addColorStop(0, '#BFE3F9'); fg.addColorStop(1, '#9ED0F1');
    ctx.fillStyle = fg; ctx.shadowColor = 'rgba(30,70,110,.25)'; ctx.shadowBlur = 12; ctx.shadowOffsetY = 4; ctx.fill(); ctx.shadowColor = 'transparent';
  }
  // ruban doré fin autour
  ctx.fillStyle = goldGrad(-w / 2, 0, w / 2, 0); ctx.globalAlpha = alpha * .9;
  ctx.fillRect(-w / 2, h * .22, w, 10);
  ctx.globalAlpha = alpha;
  if (seal) { ctx.save(); ctx.translate(0, -h / 2 + h * .58 * Math.max(fy, 0) - (fy < 0 ? 0 : 6)); drawSeal(52, seal.split, seal.alpha, seal.stamp || 0); ctx.restore(); }
  ctx.restore();
}

/* ---------- la lettre ---------- */
const LET = { x: 110, y: 300, w: 860, h: 1260, my0: 720, my1: 1140 };
function drawPaperRect(x, y, w, h, deco = 1) {
  ctx.save();
  ctx.shadowColor = 'rgba(20,45,80,.35)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16;
  const g = ctx.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#FFFDF8'); g.addColorStop(1, '#F6EFE2');
  ctx.fillStyle = g; ctx.fillRect(x, y, w, h); ctx.shadowColor = 'transparent';
  if (deco > 0) {
    ctx.globalAlpha *= deco;
    ctx.strokeStyle = 'rgba(205,170,105,.95)'; ctx.lineWidth = 2.5; ctx.strokeRect(x + 26, y + 26, w - 52, h - 52);
    ctx.lineWidth = 1; ctx.strokeRect(x + 34, y + 34, w - 68, h - 68);
  }
  ctx.restore();
}
function drawLetterFull(t, unfold, contentA) {
  const { x, y, w, h, my0, my1 } = LET;
  const u = Math.sin(unfold * Math.PI / 2), ext = (my0 - y) * u;
  ctx.save(); ctx.beginPath(); ctx.rect(x - 60, my0 - ext - 60, w + 120, (my1 - my0) + 2 * ext + 120); ctx.clip();
  // ombre seulement sur la partie visible : on dessine le papier puis on recadre
  ctx.restore();
  ctx.save();
  ctx.shadowColor = 'rgba(20,45,80,.35)'; ctx.shadowBlur = 40; ctx.shadowOffsetY = 16;
  ctx.fillStyle = '#FCF8F0'; ctx.fillRect(x, my0 - ext, w, (my1 - my0) + 2 * ext); ctx.restore();
  ctx.save(); ctx.beginPath(); ctx.rect(x, my0 - ext, w, (my1 - my0) + 2 * ext); ctx.clip();
  drawPaperRect(x, y, w, h, 1);
  // ornement en haut
  const oy = y + 92;
  ctx.strokeStyle = 'rgba(190,155,90,.9)'; ctx.lineWidth = 2;
  ctx.beginPath(); ctx.moveTo(W / 2 - 150, oy); ctx.lineTo(W / 2 - 30, oy); ctx.moveTo(W / 2 + 30, oy); ctx.lineTo(W / 2 + 150, oy); ctx.stroke();
  ctx.save(); ctx.translate(W / 2, oy); ctx.beginPath();
  for (let k = 0; k < 10; k++) { const a = -Math.PI / 2 + k * Math.PI / 5, rr = k % 2 ? 7 : 17; ctx.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); }
  ctx.closePath(); ctx.fillStyle = goldGrad(-17, -17, 17, 17); ctx.fill(); ctx.restore();
  // petite branche en coin
  drawBranch(t, x + w - 300, y + h - 70, -.08, .62);
  // plis
  const fold = (yy) => { const g = ctx.createLinearGradient(0, yy - 14, 0, yy + 14); g.addColorStop(0, 'rgba(120,100,70,0)'); g.addColorStop(.5, 'rgba(120,100,70,.12)'); g.addColorStop(1, 'rgba(255,255,255,0)'); ctx.fillStyle = g; ctx.fillRect(x, yy - 14, w, 28); };
  fold(my0); fold(my1);
  // ombrage des volets pendant le dépliage
  if (unfold < 1) {
    ctx.fillStyle = `rgba(120,100,70,${.22 * (1 - u)})`; ctx.fillRect(x, my0 - ext, w, ext); ctx.fillRect(x, my1, w, ext);
  }
  ctx.restore();
}
// écriture manuscrite : révélation de gauche à droite + plume qui suit
function writeLine(t, txt, size, x, y, t0, t1, col = NAVY, quill = true) {
  const p = prog(t, t0, t1);
  if (p <= 0) return;
  ctx.save(); setFont('{s} GreatVibes', size); ctx.letterSpacing = '0px'; ctx.textAlign = 'left';
  const wd = ctx.measureText(txt).width;
  const pe = esine(p);
  if (p < 1) { ctx.beginPath(); ctx.rect(x - 40, y - size * 1.4, wd * pe + 40, size * 2.2); ctx.clip(); }
  ctx.fillStyle = col; ctx.fillText(txt, x, y);
  ctx.restore();
  if (quill && p > 0 && p < 1) {
    const px = x + wd * pe, py = y - size * .25 + Math.sin(p * 40) * 6;
    drawQuill(px, py, -1.0, 230, Math.min(1, p * 6, (1 - p) * 6), false);
    spr(SPR.gold, px, py, 50, .7);
  }
}

/* ---------- icônes animées des critères (traits dorés) ---------- */
function icon(k, cx, cy, s, t, a) {
  if (a <= 0) return;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(cx, cy); ctx.scale(s, s);
  ctx.strokeStyle = '#B08D4F'; ctx.fillStyle = 'rgba(217,185,121,.2)'; ctx.lineWidth = 3.4; ctx.lineJoin = 'round'; ctx.lineCap = 'round';
  const P = (pts, close = true, fill = true) => { ctx.beginPath(); pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y)); if (close) ctx.closePath(); if (fill) ctx.fill(); ctx.stroke(); };
  if (k === 0) { // maison + fumée
    P([[-24, 2], [0, -20], [24, 2]], false, false); P([[-18, -3], [18, -3], [18, 24], [-18, 24]]);
    P([[-5, 24], [-5, 10], [5, 10], [5, 24]], false, false); P([[10, -12], [10, -20], [16, -20], [16, -7]], false, false);
    for (let i = 0; i < 3; i++) { const q = (t * .8 + i / 3) % 1; ctx.globalAlpha = a * (1 - q) * .8; ctx.beginPath(); ctx.arc(13 + Math.sin(q * 6) * 3, -24 - q * 22, 2.5 + q * 4, 0, 7); ctx.stroke(); }
  } else if (k === 1) { // lit + « 3+ »
    P([[-26, 18], [-26, -8]], false, false); P([[-26, 6], [26, 6], [26, 18]], false, false);
    P([[-20, 6], [-20, -3], [-6, -3], [-6, 6]]); P([[-26, 0], [26, 0], [26, 6]], false, false);
    ctx.fillStyle = '#B08D4F'; setFont('700 {s} Montserrat', 18); ctx.textAlign = 'center'; ctx.fillText('3+', 12 + Math.sin(t * 3) * 1.5, -10);
  } else if (k === 2) { // jardin : arbre, fleur, soleil
    ctx.save(); ctx.translate(16, -16); ctx.rotate(t * .8);
    for (let i = 0; i < 8; i++) { ctx.rotate(Math.PI / 4); ctx.beginPath(); ctx.moveTo(9, 0); ctx.lineTo(13, 0); ctx.stroke(); }
    ctx.restore(); ctx.beginPath(); ctx.arc(16, -16, 6, 0, 7); ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(-10, -2, 13, 0, 7); ctx.fill(); ctx.stroke(); P([[-10, 11], [-10, 24]], false, false);
    P([[-28, 24], [28, 24]], false, false);
    const sw = Math.sin(t * 2.5) * .15; ctx.save(); ctx.translate(14, 24); ctx.rotate(sw); P([[0, 0], [0, -14]], false, false); ctx.beginPath(); ctx.arc(0, -17, 4, 0, 7); ctx.fill(); ctx.stroke(); ctx.restore();
  } else if (k === 3) { // garage : porte qui se lève
    P([[-26, -2], [0, -22], [26, -2]], false, false); P([[-22, -4], [22, -4], [22, 24], [-22, 24]], true, false);
    const lift = (Math.sin(t * 1.6) * .5 + .5) * 12;
    ctx.save(); ctx.beginPath(); ctx.rect(-16, 2, 32, 22); ctx.clip();
    for (let i = 0; i < 4; i++) { const yy = 4 + i * 6 - lift; ctx.beginPath(); ctx.moveTo(-16, yy); ctx.lineTo(16, yy); ctx.stroke(); }
    ctx.restore(); P([[-16, 2], [16, 2], [16, 24], [-16, 24]], true, false);
  } else if (k === 4) { // cuisine : marmite + vapeur
    P([[-20, -2], [20, -2], [17, 22], [-17, 22]]); P([[-26, -2], [26, -2]], false, false);
    P([[-6, -6], [6, -6]], false, false);
    for (let i = 0; i < 3; i++) {
      const q = (t * .9 + i / 3) % 1, xx = -10 + i * 10; ctx.globalAlpha = a * Math.sin(q * Math.PI);
      ctx.beginPath(); ctx.moveTo(xx, -10 - q * 8); ctx.bezierCurveTo(xx - 5, -16 - q * 10, xx + 5, -22 - q * 10, xx, -28 - q * 10); ctx.stroke();
    }
  } else { // budget : pièce € qui tourne
    const sx = Math.cos(t * 2.4);
    ctx.save(); ctx.scale(Math.max(.12, Math.abs(sx)), 1);
    ctx.beginPath(); ctx.arc(0, 0, 22, 0, 7); ctx.fillStyle = 'rgba(217,185,121,.35)'; ctx.fill(); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, 0, 16, 0, 7); ctx.stroke();
    if (Math.abs(sx) > .3) { ctx.fillStyle = '#B08D4F'; setFont('700 {s} Montserrat', 22); ctx.textAlign = 'center'; ctx.fillText('€', 0, 8); }
    ctx.restore();
  }
  ctx.restore();
}

/* ---------- liste de critères ---------- */
const ROWS = (C2.criteres || []).map((txt, i) => ({ txt, y: 705 + i * 113, t0: 8.7 + i * 1.0 }));
let ROW_SIZE = null;
function drawList(t, dim) {
  if (t < 8.5) return;
  if (ROW_SIZE == null) { ROW_SIZE = 42; setFont('500 {s} Montserrat', 42); for (const r of ROWS) { while (ctx.measureText(r.txt).width > 600 && ROW_SIZE > 30) { ROW_SIZE -= 1; setFont('500 {s} Montserrat', ROW_SIZE); } } }
  for (let i = 0; i < ROWS.length; i++) {
    const r = ROWS[i], a = eo(prog(t, r.t0, r.t0 + .35)) * dim;
    if (a <= 0) continue;
    const dx = (1 - eo(prog(t, r.t0, r.t0 + .4))) * 40;
    // case à cocher
    const bx = 168 + dx, by = r.y - 27, cp = prog(t, r.t0 + .55, r.t0 + .82);
    ctx.save(); ctx.globalAlpha = a;
    roundRect(bx, by, 52, 52, 10); ctx.fillStyle = cp > 0 ? `rgba(246,231,193,${cp})` : 'rgba(255,255,255,.6)'; ctx.fill();
    ctx.strokeStyle = '#C9A766'; ctx.lineWidth = 3; ctx.stroke();
    if (cp > 0) { // coche tracée
      const p1 = [bx + 12, by + 27], p2 = [bx + 22, by + 38], p3 = [bx + 41, by + 13];
      ctx.strokeStyle = '#9C7A3C'; ctx.lineWidth = 6; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
      ctx.beginPath(); ctx.moveTo(...p1);
      const q = esine(cp);
      if (q < .35) ctx.lineTo(lerp(p1[0], p2[0], q / .35), lerp(p1[1], p2[1], q / .35));
      else { ctx.lineTo(...p2); const k = (q - .35) / .65; ctx.lineTo(lerp(p2[0], p3[0], k), lerp(p2[1], p3[1], k)); }
      ctx.stroke();
    }
    ctx.restore();
    const sp = bump(t, r.t0 + .78, r.t0 + .88, r.t0 + .95, r.t0 + 1.5);
    if (sp > 0) { spr(SPR.gold, bx + 26, by + 26, 140, sp * dim * .7); spr(SPR.star, bx + 46, by + 6, 80, sp * dim); spr(SPR.star, bx + 8, by + 46, 50, sp * dim * .8); }
    // icône
    const ip = prog(t, r.t0 + .05, r.t0 + .5);
    icon(i, 274 + dx, r.y, 1.15 * eob(ip), t, a);
    // texte (écrit de gauche à droite)
    const wp = esine(prog(t, r.t0 + .1, r.t0 + .62));
    ctx.save(); ctx.globalAlpha = a; setFont('500 {s} Montserrat', ROW_SIZE); ctx.fillStyle = NAVY; ctx.textAlign = 'left'; ctx.letterSpacing = '0px';
    const tw = ctx.measureText(r.txt).width;
    ctx.beginPath(); ctx.rect(330 + dx, r.y - 50, tw * wp + 4, 80); ctx.clip();
    ctx.fillText(r.txt, 330 + dx, r.y + ROW_SIZE * .36);
    ctx.restore();
  }
  // mention : exemple
  const ea = eo(prog(t, 14.2, 14.8)) * dim;
  if (ea > 0) { ctx.save(); ctx.globalAlpha = ea; ctx.fillStyle = 'rgba(43,77,112,.75)'; setFont('italic 500 {s} Montserrat', 26); ctx.textAlign = 'left'; ctx.fillText('Exemple de liste', 170, 1462); ctx.restore(); }
}

/* ---------- intérieur chaleureux (scène 2) ---------- */
function drawInterior(t) {
  // mur
  const g = ctx.createLinearGradient(0, 0, 0, 1380); g.addColorStop(0, '#F3E8D8'); g.addColorStop(1, '#E6D5BE');
  ctx.fillStyle = g; ctx.fillRect(-100, -100, W + 200, 1500);
  // soubassement
  ctx.fillStyle = '#F7F1E7'; ctx.fillRect(-100, 1090, W + 200, 290);
  ctx.strokeStyle = 'rgba(180,160,130,.35)'; ctx.lineWidth = 3;
  for (let x = 20; x < W; x += 210) { ctx.strokeRect(x, 1120, 170, 230); }
  ctx.fillStyle = '#E9DECD'; ctx.fillRect(-100, 1086, W + 200, 10);
  // sol en parquet
  const fg = ctx.createLinearGradient(0, 1380, 0, 2000); fg.addColorStop(0, '#C9A27A'); fg.addColorStop(1, '#A57E58');
  ctx.fillStyle = fg; ctx.fillRect(-100, 1380, W + 200, 700);
  ctx.strokeStyle = 'rgba(90,60,30,.25)'; ctx.lineWidth = 2;
  for (let i = -12; i <= 12; i++) { ctx.beginPath(); ctx.moveTo(540 + i * 50, 1380); ctx.lineTo(540 + i * 260, 2000); ctx.stroke(); }
  for (let y = 1430; y < 2000; y += 70 + (y - 1380) * .2) { ctx.beginPath(); ctx.moveTo(-100, y); ctx.lineTo(W + 100, y); ctx.stroke(); }
  // grande fenêtre sur la neige
  const wx = 110, wy = 470, ww = 420, wh = 560;
  ctx.save(); ctx.beginPath(); ctx.rect(wx, wy, ww, wh); ctx.clip();
  const sg = ctx.createLinearGradient(0, wy, 0, wy + wh); sg.addColorStop(0, '#1F4A74'); sg.addColorStop(1, '#5E98C4');
  ctx.fillStyle = sg; ctx.fillRect(wx, wy, ww, wh);
  spr(SPR.white, wx + 300, wy + 110, 220, .35, 'screen');
  ctx.fillStyle = '#EAF4FB'; ctx.beginPath(); ctx.moveTo(wx, wy + wh - 70); ctx.quadraticCurveTo(wx + 200, wy + wh - 120, wx + ww, wy + wh - 80); ctx.lineTo(wx + ww, wy + wh); ctx.lineTo(wx, wy + wh); ctx.fill();
  drawMiniTree(wx + 90, wy + wh - 80, 120); drawMiniTree(wx + 330, wy + wh - 90, 90);
  const r = rng(33);
  for (let i = 0; i < 40; i++) { const x = wx + r() * ww, y = wy + ((r() * wh + t * lerp(40, 90, r())) % wh); ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.beginPath(); ctx.arc(x + Math.sin(t + i) * 6, y, lerp(1.5, 3.5, r()), 0, 7); ctx.fill(); }
  ctx.restore();
  ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 18; ctx.strokeRect(wx, wy, ww, wh);
  ctx.lineWidth = 9; ctx.beginPath(); ctx.moveTo(wx + ww / 2, wy); ctx.lineTo(wx + ww / 2, wy + wh); ctx.moveTo(wx, wy + wh * .42); ctx.lineTo(wx + ww, wy + wh * .42); ctx.stroke();
  ctx.fillStyle = '#F3EEE6'; ctx.fillRect(wx - 30, wy + wh + 6, ww + 60, 22);
  // guirlande au-dessus de la fenêtre
  garland(t, wx - 20, wy - 30, wx + ww + 20, wy - 30, 70, 10, 21, .9, 'rgba(90,110,80,.6)');
  // sapin
  drawTree(t, 800, 1450, 980, 500, 8);
  drawSmallGift(700, 1480, 110, 90, '#BFE2F8', '#D9B979', 22);
  drawSmallGift(900, 1500, 130, 110, '#F7FBFE', '#D9B979', 24);
  // tapis
  ctx.fillStyle = 'rgba(240,228,210,.9)'; ctx.beginPath(); ctx.ellipse(380, 1640, 380, 110, 0, 0, 7); ctx.fill();
  ctx.strokeStyle = 'rgba(205,170,105,.6)'; ctx.lineWidth = 4; ctx.beginPath(); ctx.ellipse(380, 1640, 340, 92, 0, 0, 7); ctx.stroke();
  // canapé
  ctx.save(); ctx.shadowColor = 'rgba(60,40,20,.3)'; ctx.shadowBlur = 30; ctx.shadowOffsetY = 12;
  roundRect(70, 1230, 560, 230, 50); ctx.fillStyle = '#8EC4E8'; ctx.fill(); ctx.restore();
  roundRect(90, 1350, 520, 140, 36); ctx.fillStyle = '#A3D2F0'; ctx.fill();
  roundRect(40, 1300, 90, 220, 40); ctx.fillStyle = '#7FB8E0'; ctx.fill();
  roundRect(570, 1300, 90, 220, 40); ctx.fill();
  roundRect(150, 1270, 130, 110, 28); ctx.fillStyle = '#EADBC8'; ctx.fill();
  roundRect(430, 1270, 130, 110, 28); ctx.fillStyle = '#F6E7C1'; ctx.fill();
  ctx.fillStyle = '#6F5641'; ctx.fillRect(110, 1518, 16, 30); ctx.fillRect(574, 1518, 16, 30);
  // table basse + bougie
  ctx.fillStyle = '#8A6A4A'; ctx.beginPath(); ctx.ellipse(380, 1610, 150, 34, 0, 0, 7); ctx.fill();
  ctx.fillStyle = '#6F5641'; ctx.fillRect(320, 1610, 12, 60); ctx.fillRect(428, 1610, 12, 60);
  ctx.fillStyle = '#FBF5EA'; ctx.fillRect(366, 1550, 28, 56);
  const fl = .8 + .2 * Math.sin(t * 13) * Math.sin(t * 7.3);
  spr(SPR.warm, 380, 1540, 220 * fl, .8); ctx.fillStyle = '#FFE6A8'; ctx.beginPath(); ctx.ellipse(380, 1538, 6, 13 * fl, 0, 0, 7); ctx.fill();
  // lampadaire
  ctx.strokeStyle = '#B08D4F'; ctx.lineWidth = 6; ctx.beginPath(); ctx.moveTo(1000, 1560); ctx.lineTo(1000, 860); ctx.stroke();
  ctx.fillStyle = '#F6E7C1'; ctx.beginPath(); ctx.moveTo(950, 860); ctx.lineTo(1050, 860); ctx.lineTo(1030, 790); ctx.lineTo(970, 790); ctx.fill();
  spr(SPR.warm, 1000, 880, 520, .55);
  // lumière chaude globale
  spr(SPR.warm, 760, 1100, 1300, .22, 'screen');
}

/* ---------- scènes ---------- */
function letterScene(t, opts = {}) {
  // fond : bureau (caméra finale), légèrement assombri pour détacher la lettre
  const c = deskCam(t);
  drawDeskScene(t, c, false);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.fillStyle = 'rgba(14,40,72,.22)'; ctx.fillRect(0, 0, W, H);
  const u = opts.unfold ?? 1;
  drawLetterFull(t, u, 1);
  if (u >= 1) {
    const ga = opts.greetA ?? 1;
    ctx.save(); ctx.globalAlpha = ga;
    writeLine(t, 'Cher Père Noël,', 88, 172, 482, 3.3, 3.9, NAVY, opts.quill !== false);
    writeLine(t, 'cette année, j’aimerais…', 78, 214, 588, 3.9, 4.6, NAVY, opts.quill !== false);
    ctx.restore();
  }
}

function sceneOpening(t) {
  const c = deskCam(t);
  drawDeskScene(t, c, true);
  // accroche immédiate (signature de la collection + titre manuscrit)
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  {
    const a = eo(prog(t, .1, .6)) * (1 - eio(prog(t, 1.75, 2.2)));
    if (a > 0) {
      ctx.save(); ctx.globalAlpha = a; ctx.textAlign = 'center'; ctx.fillStyle = COL.goldLight;
      ctx.shadowColor = 'rgba(8,36,70,.5)'; ctx.shadowBlur = 16;
      setFont('600 {s} Montserrat', 28); ctx.letterSpacing = '6px'; ctx.fillText('LA MAGIE DE NOËL RENCONTRE L’IMMOBILIER', W / 2, 420);
      ctx.letterSpacing = '0px'; ctx.restore();
      ctx.save(); ctx.globalAlpha = a; ctx.shadowColor = 'rgba(8,36,70,.55)'; ctx.shadowBlur = 22;
      let fs = 130; ctx.save(); setFont('{s} GreatVibes', fs); while (ctx.measureText('Ma liste au Père Noël').width > 900) { fs -= 2; setFont('{s} GreatVibes', fs); } const tw = ctx.measureText('Ma liste au Père Noël').width; ctx.restore();
      writeLine(t, 'Ma liste au Père Noël', fs, W / 2 - tw / 2, 570, .25, 1.5, '#FFFFFF', false);
      ctx.restore();
      spr(SPR.star, W / 2 + tw / 2 * (esine(prog(t, .25, 1.5)) * 2 - 1), 535, 90, a * bump(t, .25, .4, 1.4, 1.6));
    }
  }
  applyCam(c);
  const seal = { split: eo(prog(t, 1.0, 1.45)), alpha: 1 - prog(t, 1.3, 1.6) };
  const flap = eio(prog(t, 1.3, 1.95));
  const out = eio(prog(t, 1.85, 2.5));
  const leave = eio(prog(t, 2.45, 3.0));
  drawEnvelope(t, ENV.x, ENV.y + leave * 520, 1, -.03, 1 - leave, flap, out, seal, t < 2.45);
  if (t > 1.0 && t < 2.6) { // éclats du cachet
    const r = rng(5), q = prog(t, 1.0, 2.2);
    for (let k = 0; k < 26; k++) { const an = r() * 6.28, d = eo(q) * lerp(60, 260, r()); spr(SPR.star, ENV.x + Math.cos(an) * d, ENV.y - ENV.h / 2 + ENV.h * .58 + Math.sin(an) * d, lerp(26, 60, r()), Math.sin(q * Math.PI)); }
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t >= 2.45) {
    // la lettre quitte l'enveloppe, se place puis se déplie
    const m = eio(prog(t, 2.45, 2.95));
    const lw = ENV.w * .88, lh = ENV.h * .8, cyL = ENV.y + .05 * ENV.h - .62 * ENV.h;
    const [sx, sy] = w2s(c, ENV.x, cyL);
    const r0 = { x: sx - lw * c.s / 2, y: sy - lh * c.s / 2, w: lw * c.s, h: lh * c.s };
    const r1 = { x: LET.x, y: LET.my0, w: LET.w, h: LET.my1 - LET.my0 };
    if (t < 2.95) {
      ctx.fillStyle = 'rgba(14,40,72,' + (.22 * m) + ')'; ctx.fillRect(0, 0, W, H);
      drawPaperRect(lerp(r0.x, r1.x, m), lerp(r0.y, r1.y, m), lerp(r0.w, r1.w, m), lerp(r0.h, r1.h, m), 1);
    } else {
      letterScene(t, { unfold: eio(prog(t, 2.95, 3.35)) });
    }
  }
}

function drawLetterHouse(t) {
  const p = prog(t, 4.0, 5.2);
  const S = 150 * eob(Math.min(1, p * 1.1)), th = -.6 + .55 * (t - 4), oy = 1290 - 40 * eio(p) + Math.sin(t * 1.8) * 5;
  if (p <= 0) return null;
  spr(SPR.gold, 540, oy - 150, 900 * eo(p), .45 * eo(p));
  const r = rng(51);
  for (let k = 0; k < 40; k++) {
    const an = r() * 6.28 + t * lerp(.6, 1.4, r()), rr = lerp(180, 300, r()), hy = ((r() + (t - 4) * .25) % 1) * 380;
    spr(SPR.gold, 540 + Math.cos(an) * rr, oy - hy + Math.sin(an) * 40, lerp(12, 26, r()), eo(p) * .8);
    if (k % 4 === 0) spr(SPR.star, 540 + Math.cos(an) * rr, oy - hy + Math.sin(an) * 40, 50, eo(p) * .7 * (.5 + .5 * Math.sin(t * 5 + k)));
  }
  drawHouse(t, 540, oy, S, th, Math.min(1, p * 3), 1);
  return makeProj(th, .28, S, 540, oy).P([.57, .74, .8]);
}

function sceneHouseInterior(t) {
  letterScene(t, { quill: false });
  const win = drawLetterHouse(t) || [540, 1100];
  // iris depuis la fenêtre de la maison vers l'intérieur
  const ip = prog(t, 5.45, 6.2);
  if (ip > 0) {
    const R = eio(ip) * 2300;
    ctx.save(); ctx.beginPath(); ctx.arc(win[0], win[1], Math.max(1, R), 0, 7); ctx.clip();
    const z = lerp(1.0, 1.1, eio(prog(t, 5.6, 8.0)));
    ctx.translate(540, 1000); ctx.scale(z, z); ctx.translate(-540, -1000);
    drawInterior(t);
    ctx.restore();
    if (ip < 1) {
      ctx.save(); ctx.globalCompositeOperation = 'lighter'; ctx.lineWidth = 50; ctx.strokeStyle = `rgba(255,228,170,${.55 * Math.sin(ip * Math.PI)})`;
      ctx.shadowColor = 'rgba(255,220,150,1)'; ctx.shadowBlur = 50; ctx.beginPath(); ctx.arc(win[0], win[1], Math.max(1, R), 0, 7); ctx.stroke(); ctx.restore();
      spr(SPR.white, win[0], win[1], 700 * (1 - ip) + 150, Math.sin(ip * Math.PI) * .9);
    }
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    drawDust(t, .6 * ip);
    revealLines([
      { segs: [['Un véritable ', NAVY], ['cocon', GOLD_INK]], font: 'italic 600 {s} Playfair', size: 84, y: 320, fit: 920, shadow: false },
      { segs: [['pour ma famille.', NAVY]], font: 'italic 500 {s} Playfair', size: 78, y: 418, fit: 920, shadow: false },
    ], t, 6.15, 7.55, { stagger: .03, dur: .7 });
  }
}

function sceneList(t) {
  letterScene(t, { quill: false });
  // l'intérieur se replie dans la lettre (7.6 -> 8.3)
  if (t < 8.35) {
    const q = eio(prog(t, 7.6, 8.3));
    ctx.save(); ctx.globalAlpha = 1 - q;
    const z = lerp(1.1, .35, q);
    ctx.translate(540, lerp(1000, 1050, q)); ctx.scale(z, z); ctx.translate(-540, -1000);
    roundRect(0, 0, W, H, 60 * q); ctx.clip();
    drawInterior(t); ctx.restore();
  }
  drawList(t, 1);
}

function keysOnLetter(t) {
  const p = prog(t, 16.0, 16.85);
  if (p <= 0) return;
  const fall = eo(p), bounce = Math.sin(prog(t, 16.85, 17.25) * Math.PI) * 14;
  const glow = bump(t, 16.8, 17.2, 17.6, 19.5) * .9 + .25 * prog(t, 17.2, 17.8);
  spr(SPR.gold, 545, 1250, 620, glow * .7);
  const r = rng(13);
  for (let k = 0; k < 24; k++) { const an = r() * 6.28 + t * .5, rr = lerp(150, 230, r()); spr(SPR.star, 545 + Math.cos(an) * rr, 1250 + Math.sin(an) * rr * .55, lerp(26, 56, r()), glow * (.5 + .5 * Math.sin(t * 4 + k))); }
  const y0 = lerp(-300, 1110, fall) - bounce;
  drawKey(470, y0, lerp(2.2, .55, fall), 1.15, t, 0);
  drawKey(610, y0 + 30, lerp(-2.0, -.35, fall), 1.2, t, 200);
}

function sceneKeys(t) {
  const k = eio(prog(t, 16.0, 16.6)), dimList = 1 - .92 * k;
  letterScene(t, { quill: false, greetA: 1 - k });
  drawList(t, dimList);
  keysOnLetter(t);
  revealLines([
    { segs: [['Et si votre liste', NAVY]], font: 'italic 500 {s} Playfair', size: 80, y: 530, fit: 800, shadow: false },
    { segs: [['devenait ', NAVY], ['réalité ?', GOLD_INK]], font: 'italic 600 {s} Playfair', size: 88, y: 635, fit: 800, shadow: false },
  ], t, 17.1, null, { stagger: .028, dur: .7 });
  // questions : typographie dynamique
  const Q = [
    [['Maison ', 0], ['ou', 1], [' appartement ?', 0]],
    [['Jardin ', 0], ['ou', 1], [' terrasse ?', 0]],
    [['Quel est votre ', 0], ['budget', 1], [' ?', 0]],
  ];
  Q.forEach((segs, i) => {
    const t0 = 18.9 + i * .8, p = prog(t, t0, t0 + .55);
    if (p <= 0) return;
    const y = 790 + i * 108, dir = i % 2 ? 1 : -1, k = eob(p);
    ctx.save(); ctx.globalAlpha = Math.min(1, p * 2.5);
    ctx.translate(W / 2 + dir * (1 - eo(p)) * 260, y); ctx.scale(lerp(.8, 1, k), lerp(.8, 1, k));
    // mesure
    const fnt = j => segs[j][1] ? 'italic 600 54px Playfair' : '600 50px Montserrat';
    let tw = 0; segs.forEach((s, j) => { ctx.font = fnt(j); tw += ctx.measureText(s[0]).width; });
    let x = -tw / 2; ctx.textAlign = 'left';
    segs.forEach((s, j) => { ctx.font = fnt(j); ctx.fillStyle = s[1] ? GOLD_INK : NAVY; ctx.fillText(s[0], x, 18); x += ctx.measureText(s[0]).width; });
    const lw = tw * eo(prog(t, t0 + .25, t0 + .8));
    ctx.fillStyle = goldGrad(-tw / 2, 0, tw / 2, 0); ctx.globalAlpha *= .8; ctx.fillRect(-lw / 2, 36, lw, 3);
    ctx.restore();
    spr(SPR.star, W / 2 + tw / 2 + 20, y - 20, 60, bump(t, t0 + .3, t0 + .5, t0 + .6, t0 + 1));
  });
}

function sceneSend(t) {
  // la lettre se replie et rentre dans l'enveloppe, qui se ferme et s'envole
  const c = deskCam(30);
  const fold = eio(prog(t, 21.85, 22.3));
  if (t < 22.3) {
    const fade = 1 - prog(t, 21.85, 22.05);
    letterScene(t, { quill: false, unfold: 1 - fold, greetA: 0 });
    if (fade > 0) { ctx.save(); ctx.globalAlpha = fade; drawList(t, .08); keysOnLetter(t);
      revealLines([{ segs: [['Et si votre liste', NAVY]], font: 'italic 500 {s} Playfair', size: 80, y: 530, fit: 800, shadow: false },
        { segs: [['devenait ', NAVY], ['réalité ?', GOLD_INK]], font: 'italic 600 {s} Playfair', size: 88, y: 635, fit: 800, shadow: false }], 99, 17.1, null);
      ctx.restore(); }
    return;
  }
  drawDeskScene(t, c, true);
  applyCam(c);
  const back = 1 - eio(prog(t, 22.1, 22.55));   // l'enveloppe remonte
  const inL = 1 - eio(prog(t, 22.55, 22.9));      // la lettre rentre
  const flap = 1 - eio(prog(t, 22.85, 23.2));
  const stampP = prog(t, 23.15, 23.4);
  const fly = eio(prog(t, 23.45, 24.5));
  const seal = stampP > 0 ? { split: 0, alpha: Math.min(1, stampP * 3), stamp: 1 - eo(stampP) } : null;
  const ex = ENV.x + fly * 760, ey = ENV.y + back * 520 - fly * 1700, rot = -.03 + fly * .7, sc = 1 - .45 * fly;
  // tourbillon doré qui suit l'enveloppe
  if (fly > 0) {
    const r = rng(77);
    for (let k = 0; k < 70; k++) {
      const lag = r() * .35, f = eio(prog(t, 23.45 + lag, 24.6 + lag)), an = r() * 6.28 + t * 6 * (r() < .5 ? 1 : -1), rr = lerp(60, 260, r()) * (1 - f * .3);
      const x = ENV.x + f * 760 + Math.cos(an) * rr, y = ENV.y - f * 1700 + Math.sin(an) * rr * .5;
      spr(SPR.gold, x, y, lerp(14, 30, r()), .8 * Math.sin(Math.min(1, f * 1.2) * Math.PI));
      if (k % 3 === 0) spr(SPR.star, x, y, 50, .8 * Math.sin(Math.min(1, f * 1.2) * Math.PI));
    }
  }
  drawEnvelope(t, ex, ey, sc, rot, 1 - back * .99, flap, inL, seal, true);
  if (stampP > 0 && stampP < 1) spr(SPR.white, ENV.x, ENV.y - ENV.h / 2 + ENV.h * .58, 300, Math.sin(stampP * Math.PI) * .8);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  // repliage visible en surimpression (avant d'entrer)
  if (t < 22.9) {
    const m = eio(prog(t, 22.3, 22.75));
    const lw = ENV.w * .88, lh = ENV.h * .8, cyL = ENV.y + .05 * ENV.h - .62 * ENV.h;
    const [sx, sy] = w2s(c, ENV.x, cyL);
    const r0 = { x: LET.x, y: LET.my0, w: LET.w, h: LET.my1 - LET.my0 }, r1 = { x: sx - lw * c.s / 2, y: sy - lh * c.s / 2, w: lw * c.s, h: lh * c.s };
    if (m < 1) drawPaperRect(lerp(r0.x, r1.x, m), lerp(r0.y, r1.y, m), lerp(r0.w, r1.w, m), lerp(r0.h, r1.h, m), 1);
  }
  drawSnow(t, 1, 2);
  // textes
  revealLines([
    { segs: [['Confiez-moi votre liste,', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 76, y: 470, fit: 900 },
    { segs: [['je m’occupe de la ', '#FFFFFF'], ['recherche !', COL.goldLight]], font: 'italic 600 {s} Playfair', size: 76, y: 570, fit: 920, shadowCol: 'rgba(8,36,70,.65)' },
  ], t, 23.7, null, { stagger: .022, dur: .7 });
  const pa = eoq(prog(t, 24.6, 25.2));
  if (pa > 0) {
    const pw = 880, ph = 140, px = W / 2 - pw / 2, py = 1230;
    ctx.save(); ctx.globalAlpha = pa; ctx.translate(W / 2, py + ph / 2); ctx.scale(lerp(.9, 1, pa), lerp(.9, 1, pa)); ctx.translate(-W / 2, -(py + ph / 2));
    ctx.shadowColor = 'rgba(20,50,90,.4)'; ctx.shadowBlur = 34; ctx.shadowOffsetY = 12;
    roundRect(px, py, pw, ph, ph / 2); ctx.fillStyle = NAVY; ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(217,185,121,.95)'; ctx.lineWidth = 2.5; roundRect(px + 8, py + 8, pw - 16, ph - 16, ph / 2 - 8); ctx.stroke();
    ctx.save(); roundRect(px, py, pw, ph, ph / 2); ctx.clip();
    const sx = lerp(px - 200, px + pw + 200, prog(t, 25.0, 25.9));
    const sg = ctx.createLinearGradient(sx - 120, 0, sx + 120, 0); sg.addColorStop(0, 'rgba(255,255,255,0)'); sg.addColorStop(.5, 'rgba(255,245,220,.35)'); sg.addColorStop(1, 'rgba(255,255,255,0)');
    ctx.fillStyle = sg; ctx.fillRect(px, py, pw, ph); ctx.restore();
    ctx.textAlign = 'center'; ctx.fillStyle = '#FFFFFF'; setFont('600 {s} Montserrat', 37); ctx.fillText('Envoyez-moi vos critères', W / 2, py + 60);
    ctx.fillStyle = COL.goldLight; ctx.fillText('en message privé.', W / 2, py + 106);
    ctx.restore();
  }
}

function drawFinal2(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, '#CDEAFB'); g.addColorStop(.5, '#B3DDF6'); g.addColorStop(1, '#93CCEF');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  spr(SPR.white, W / 2, 800, 1500, .55, 'screen');
  const r = rng(78);
  for (let i = 0; i < 16; i++) { const x = r() * W, y = r() * H, s = lerp(70, 200, r()), ph = r() * 6.28; spr(r() < .6 ? SPR.bokehGold : SPR.bokeh, x + Math.sin(t * .3 + ph) * 15, y, s, .16 + .08 * Math.sin(t + ph), 'screen'); }
  garland(t, -40, 70, W + 40, 90, 150, 16, 9, 1.1, 'rgba(120,140,160,.45)');
  drawSnow(t, .45, 1);
  const a0 = 26.3;
  drawKeys(t, W / 2, 300, .9, eo(prog(t, 26.1, 26.8)));
  const c = C2.contact; let y = IMGS.portrait ? 590 : 650;
  const dv = eo(prog(t, a0, a0 + .7));
  ctx.save(); ctx.globalAlpha = dv; ctx.fillStyle = goldGrad(W / 2 - 160, 0, W / 2 + 160, 0); ctx.fillRect(W / 2 - 160 * dv, y, 320 * dv, 3); spr(SPR.star, W / 2, y + 1, 70, dv * .8); ctx.restore();
  if (IMGS.portrait) {
    const pa = eo(prog(t, a0, a0 + .8)), R = 92, cy = y + 120;
    ctx.save(); ctx.globalAlpha = pa; ctx.beginPath(); ctx.arc(W / 2, cy, R, 0, 7); ctx.clip();
    const im = IMGS.portrait, sc = Math.max(2 * R / im.width, 2 * R / im.height);
    ctx.drawImage(im, W / 2 - im.width * sc / 2, cy - im.height * sc / 2, im.width * sc, im.height * sc); ctx.restore();
    ctx.save(); ctx.globalAlpha = pa; ctx.strokeStyle = goldGrad(W / 2 - R, cy - R, W / 2 + R, cy + R); ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(W / 2, cy, R + 3, 0, 7); ctx.stroke(); ctx.restore();
    y += 220;
  }
  const L = (segs, font, size, dy, d, extra = {}) => { y += dy; revealLines([{ segs, font, size, y, fit: 880, shadow: false, ...extra }], t, a0 + d, null, { stagger: .012, dur: .5, rise: 16 }); };
  L([[c.nom, NAVY]], '600 {s} Playfair', 88, 110, .1);
  L([[c.titre, COL.navy2]], '500 {s} Montserrat', 37, 62, .25);
  if (IMGS.logo) {
    const la = eo(prog(t, a0 + .4, a0 + 1)), lh = 70, lw = IMGS.logo.width * lh / IMGS.logo.height;
    ctx.save(); ctx.globalAlpha = la; ctx.drawImage(IMGS.logo, W / 2 - lw / 2, y + 22, lw, lh); ctx.restore(); y += 92;
  } else L([[c.reseau, COL.blueDeep]], '700 {s} Montserrat', 40, 64, .4, { ls: 3 });
  (c.zone || []).forEach((z, i) => L([[z, COL.navy2]], 'italic 500 {s} Montserrat', 34, i ? 46 : 70, .55 + i * .08));
  L([[c.tel, NAVY]], '600 {s} Montserrat', 56, 100, .75, { ls: 1 });
  L([[c.mail, COL.navy2]], '500 {s} Montserrat', 35, 58, .85);
  L([[c.insta, COL.navy2]], '500 {s} Montserrat', 35, 50, .92);
  // signature de la collection
  const sa = eo(prog(t, 27.5, 28.3));
  if (sa > 0) {
    y += 70;
    ctx.save(); ctx.globalAlpha = sa; ctx.fillStyle = goldGrad(W / 2 - 220, 0, W / 2 + 220, 0); ctx.fillRect(W / 2 - 220 * sa, y - 10, 440 * sa, 2); ctx.restore();
  }
  writeLine(t, 'La magie de Noël rencontre l’immobilier', 70, (() => { ctx.save(); setFont('{s} GreatVibes', 70); const w = ctx.measureText('La magie de Noël rencontre l’immobilier').width; ctx.restore(); return W / 2 - w / 2; })(), y + 70, 27.6, 28.6, GOLD_INK, false);
  drawDust(t, .5);
}

/* ---------- rendu ---------- */
window.renderFrame = function (t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.letterSpacing = '0px'; ctx.textAlign = 'left';
  if (t < 4.0) sceneOpening(t);
  else if (t < 7.6) sceneHouseInterior(t);
  else if (t < 16.0) sceneList(t);
  else if (t < 21.85) sceneKeys(t);
  else if (t < 26.2) sceneSend(t);
  if (t >= 25.75) {
    if (t >= 26.0) { ctx.save(); ctx.globalAlpha = eio(prog(t, 26.0, 26.4)); drawFinal2(t); ctx.restore(); }
    const p = prog(t, 25.75, 26.45), fl = Math.sin(p * Math.PI);
    if (fl > 0) {
      ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = fl * .85;
      const g = ctx.createRadialGradient(W / 2, H * .45, 10, W / 2, H * .45, H * .9);
      g.addColorStop(0, '#FFFFFF'); g.addColorStop(.4, '#FFF1D6'); g.addColorStop(1, 'rgba(220,240,252,.6)');
      ctx.fillStyle = g; ctx.fillRect(0, 0, W, H); ctx.restore();
    }
  }
  if (t < 25.9) { ctx.setTransform(1, 0, 0, 1, 0, 0); drawSnow(t, t > 2.9 && t < 22.3 ? .35 : 1, t > 2.9 && t < 22.3 ? 1 : 2); drawDust(t, .45); }
  // vignette douce + grain
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  if (t < 26) { const vg = ctx.createRadialGradient(W / 2, H * .5, H * .32, W / 2, H * .5, H * .8); vg.addColorStop(0, 'rgba(10,30,60,0)'); vg.addColorStop(1, 'rgba(10,30,60,.28)'); ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H); }
  ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .07;
  const r = rng(Math.floor(t * 30) + 1), ox = -Math.floor(r() * 384), oy = -Math.floor(r() * 384);
  for (let y = oy; y < H; y += 384) for (let x = ox; x < W; x += 384) ctx.drawImage(SPR.grain, x, y);
  ctx.restore();
};

/* ---------- couverture ---------- */
window.renderCover = function () {
  const t = 15.71; // pièce € vue de face
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  letterScene(t, { quill: false });
  drawList(t, 1);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  drawSnow(t, .35, 1);
};
