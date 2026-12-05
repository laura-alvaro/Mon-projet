/* Reel 3 de la collection « La magie de Noël rencontre l'immobilier » :
 * « Le lutin grincheux qui gâche une vente » : 4 erreurs qui empêchent de vendre. 1080x1920, 30 s.
 * Personnage original. S'appuie sur les moteurs des Reels 1 et 2 (même identité graphique).
 */
'use strict';
const C3 = window.CONFIG;
const ERR = [
  { titre: 'Un prix trop élevé', tip: ['Le bon prix dès le départ,', 'fondé sur le marché local.'] },
  { titre: 'De mauvaises photos', tip: ['Des photos lumineuses et soignées', 'donnent envie de visiter.'] },
  { titre: 'Un manque de visibilité', tip: ['Une diffusion large : portails,', 'réseaux sociaux, fichier acquéreurs.'] },
  { titre: 'Un dossier incomplet', tip: ['Diagnostics et documents prêts', 'avant les premières visites.'] },
];
const ES = i => 3 + i * 5; // début de l'erreur i
const HOUSE_X = 540, HOUSE_Y = 1235, HOUSE_S = 185;
const SIGN = { x: 205, y: 1470 };

/* ---------- décor ---------- */
function stage(t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const g = ctx.createLinearGradient(0, 0, 0, H);
  g.addColorStop(0, COL.skyTop); g.addColorStop(.33, COL.skyMid); g.addColorStop(.6, COL.skyLow); g.addColorStop(.72, COL.horizon); g.addColorStop(1, '#EAF5FC');
  ctx.fillStyle = g; ctx.fillRect(0, 0, W, H);
  const r = rng(31);
  for (let i = 0; i < 18; i++) { const x = r() * W, y = lerp(150, 1150, r()), s = lerp(60, 180, r()), ph = r() * 6.28; spr(r() < .55 ? SPR.bokehGold : SPR.bokeh, x + Math.sin(t * .25 + ph) * 12, y, s, .1 + .07 * Math.sin(t * .7 + ph), 'screen'); }
  garland(t, -80, 170, 1160, 200, 90, 18, 12);
  // sapins au loin
  ctx.save(); ctx.globalAlpha = .55; drawTree(t, 70, 1330, 520, 300, 21, false); drawTree(t, 1010, 1320, 600, 330, 22, false); ctx.restore();
  // sol enneigé
  const fg = ctx.createLinearGradient(0, 1290, 0, 1950); fg.addColorStop(0, 'rgba(255,255,255,0)'); fg.addColorStop(.1, 'rgba(250,253,255,.97)'); fg.addColorStop(1, '#DDEDF9');
  ctx.fillStyle = fg; ctx.beginPath(); ctx.moveTo(-50, 1320); ctx.bezierCurveTo(300, 1285, 800, 1300, 1130, 1320); ctx.lineTo(1130, 1960); ctx.lineTo(-50, 1960); ctx.fill();
}
function drawSign(t, buried = 0) {
  const { x, y } = SIGN;
  ctx.save();
  ctx.fillStyle = '#7A5C40'; ctx.fillRect(x - 8, y - 300, 16, 300);
  ctx.translate(x, y - 260 + Math.sin(t * 1.3) * 1.5);
  ctx.shadowColor = 'rgba(20,45,80,.3)'; ctx.shadowBlur = 16; ctx.shadowOffsetY = 6;
  roundRect(-125, 0, 250, 125, 12); ctx.fillStyle = '#FFFFFF'; ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.strokeStyle = '#C9A766'; ctx.lineWidth = 4; roundRect(-117, 8, 234, 109, 8); ctx.stroke();
  ctx.fillStyle = NAVY; ctx.textAlign = 'center'; setFont('800 {s} Montserrat', 44); ctx.fillText('À VENDRE', 0, 78);
  ctx.restore();
  // tas de neige qui l'ensevelit
  if (buried > 0) {
    const hgt = 360 * buried;
    ctx.save(); ctx.shadowColor = 'rgba(60,100,140,.25)'; ctx.shadowBlur = 20;
    ctx.fillStyle = '#FBFDFF'; ctx.beginPath(); ctx.moveTo(x - 210, y + 10);
    ctx.bezierCurveTo(x - 190, y - hgt * .7, x - 90, y - hgt * 1.02, x + 10, y - hgt);
    ctx.bezierCurveTo(x + 110, y - hgt * .98, x + 190, y - hgt * .6, x + 220, y + 10); ctx.closePath(); ctx.fill(); ctx.restore();
    ctx.strokeStyle = 'rgba(150,190,220,.5)'; ctx.lineWidth = 3; ctx.beginPath(); ctx.moveTo(x - 120, y - hgt * .55); ctx.quadraticCurveTo(x, y - hgt * .7, x + 120, y - hgt * .5); ctx.stroke();
  }
}

/* ---------- le lutin grincheux (personnage original) ---------- */
// o : { aL, aR (angles des bras, rad), lean, squash, eyes: 'sly'|'angry'|'shock'|'dizzy', mouth: 'grin'|'frown'|'o', hatDown, blink, walk }
function lutin(t, x, y, s, o = {}) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * (o.flip ? -1 : 1), s);
  const sq = o.squash || 0;
  ctx.rotate(o.lean || 0); ctx.scale(1 + sq * .12, 1 - sq * .12);
  const walk = o.walk || 0, st = Math.sin(walk);
  // ombre
  ctx.save(); ctx.globalAlpha = .18; ctx.fillStyle = '#20406A'; ctx.beginPath(); ctx.ellipse(0, 4, 70, 12, 0, 0, 7); ctx.fill(); ctx.restore();
  // jambes + chaussures pointues
  for (const [lx, ph] of [[-18, 0], [18, Math.PI]]) {
    const lift = Math.max(0, Math.sin(walk + ph)) * 14;
    ctx.strokeStyle = '#24462F'; ctx.lineWidth = 12; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(lx, -58); ctx.lineTo(lx + st * 6, -12 - lift); ctx.stroke();
    ctx.fillStyle = goldGrad(lx - 20, -20, lx + 30, 0); ctx.beginPath();
    ctx.moveTo(lx - 12 + st * 6, -18 - lift); ctx.quadraticCurveTo(lx + 30, -16 - lift, lx + 34 + st * 6, -34 - lift); ctx.quadraticCurveTo(lx + 26, -2 - lift, lx - 14 + st * 6, -2 - lift); ctx.closePath(); ctx.fill();
  }
  // bras (derrière le corps pour le gauche)
  const arm = (side, a) => {
    ctx.save(); ctx.translate(side * 40, -118); ctx.rotate(a);
    ctx.strokeStyle = '#3D7550'; ctx.lineWidth = 15; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 62); ctx.stroke();
    ctx.fillStyle = '#F1D2B6'; ctx.beginPath(); ctx.arc(0, 68, 10, 0, 7); ctx.fill();
    ctx.restore();
  };
  arm(-1, o.aL ?? .35);
  // corps (manteau)
  ctx.beginPath(); ctx.moveTo(-34, -150); ctx.bezierCurveTo(-64, -120, -66, -60, -50, -50); ctx.lineTo(50, -50); ctx.bezierCurveTo(66, -60, 64, -120, 34, -150); ctx.closePath();
  const cg = ctx.createLinearGradient(-60, 0, 60, 0); cg.addColorStop(0, '#4E8A5F'); cg.addColorStop(1, '#2C5E3E'); ctx.fillStyle = cg; ctx.fill();
  ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-52, -58, 104, 10);
  ctx.fillStyle = goldGrad(-50, -100, 50, -86); ctx.fillRect(-55, -98, 110, 12);
  ctx.fillStyle = '#F6E7C1'; ctx.fillRect(-9, -99, 18, 14);
  for (const by of [-130, -116]) { ctx.fillStyle = '#E2C487'; ctx.beginPath(); ctx.arc(0, by, 4, 0, 7); ctx.fill(); }
  // écharpe beige
  ctx.fillStyle = '#EADBC8'; roundRect(-36, -160, 72, 18, 9); ctx.fill(); ctx.fillRect(14, -150, 14, 40);
  arm(1, o.aR ?? -.35);
  // tête
  ctx.save(); ctx.translate(0, -196 + Math.sin(t * 3) * 1.5);
  ctx.fillStyle = '#F1D2B6';
  for (const sd of [-1, 1]) { ctx.beginPath(); ctx.moveTo(sd * 36, -6); ctx.lineTo(sd * 66, -22); ctx.lineTo(sd * 38, 10); ctx.closePath(); ctx.fill(); }
  ctx.beginPath(); ctx.ellipse(0, 0, 42, 44, 0, 0, 7); ctx.fill();
  ctx.fillStyle = 'rgba(230,150,140,.35)'; ctx.beginPath(); ctx.arc(-24, 14, 9, 0, 7); ctx.arc(24, 14, 9, 0, 7); ctx.fill();
  // yeux
  const ey = -4, blink = o.blink ? .15 : 1, eyes = o.eyes || 'sly';
  ctx.fillStyle = '#1B2B40';
  if (eyes === 'dizzy') {
    ctx.strokeStyle = '#1B2B40'; ctx.lineWidth = 3;
    for (const ex of [-15, 15]) { ctx.beginPath(); for (let a = 0; a < 12; a += .3) ctx.lineTo(ex + Math.cos(a + t * 8) * a * .7, ey + Math.sin(a + t * 8) * a * .7); ctx.stroke(); }
  } else {
    const er = eyes === 'shock' ? 8 : 6, eh = eyes === 'sly' ? .55 : 1;
    for (const ex of [-15, 15]) { ctx.beginPath(); ctx.ellipse(ex + (o.look || 0) * 3, ey, er, er * eh * blink, 0, 0, 7); ctx.fill(); }
  }
  // sourcils broussailleux
  ctx.strokeStyle = '#5A4630'; ctx.lineWidth = 7; ctx.lineCap = 'round';
  const bAng = eyes === 'angry' ? .45 : eyes === 'shock' ? -.25 : .3;
  for (const sd of [-1, 1]) { ctx.save(); ctx.translate(sd * 16, -18 - (eyes === 'shock' ? 6 : 0)); ctx.rotate(sd * bAng); ctx.beginPath(); ctx.moveTo(-11, 0); ctx.lineTo(11, 0); ctx.stroke(); ctx.restore(); }
  // nez
  ctx.fillStyle = '#E8B99A'; ctx.beginPath(); ctx.moveTo(-6, 0); ctx.quadraticCurveTo(4, 22, 16, 26); ctx.quadraticCurveTo(6, 12, 6, 0); ctx.closePath(); ctx.fill();
  // bouche
  ctx.strokeStyle = '#6B3B2E'; ctx.lineWidth = 4; ctx.beginPath();
  const m = o.mouth || 'grin';
  if (m === 'grin') { ctx.moveTo(-16, 26); ctx.quadraticCurveTo(2, 38, 20, 22); }
  else if (m === 'frown') { ctx.moveTo(-14, 34); ctx.quadraticCurveTo(0, 26, 14, 34); }
  else { ctx.ellipse(2, 32, 6, 8, 0, 0, 7); }
  ctx.stroke();
  // bonnet pointu qui tombe sur les yeux (hatDown)
  const hd = o.hatDown || 0;
  ctx.save(); ctx.translate(0, hd * 30);
  ctx.fillStyle = '#2C5E3E'; ctx.beginPath(); ctx.moveTo(-46, -26);
  const tipx = 70 + Math.sin(t * 2.5) * 8, tipy = -100 + hd * 60;
  ctx.bezierCurveTo(-30, -90, 10, -120, tipx, tipy); ctx.bezierCurveTo(20, -80, 40, -50, 46, -26); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#FFFFFF'; roundRect(-50, -34, 100, 20, 10); ctx.fill();
  ctx.fillStyle = goldGrad(tipx - 10, tipy - 10, tipx + 10, tipy + 10); ctx.beginPath(); ctx.arc(tipx, tipy + 6, 11, 0, 7); ctx.fill();
  ctx.restore();
  ctx.restore();
  ctx.restore();
  return { hand: (side) => { const a = side > 0 ? (o.aR ?? -.35) : (o.aL ?? .35); return [x + s * (side * 40 * (o.flip ? -1 : 1) - Math.sin(a) * 68 * (o.flip ? -1 : 1)), y + s * (-118 + Math.cos(a) * 68)]; } };
}

/* ---------- accessoires ---------- */
function priceTag(x, y, sc, rot, n, a = 1) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(sc, sc);
  ctx.shadowColor = 'rgba(40,40,20,.3)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 6;
  ctx.beginPath(); ctx.moveTo(-70, -42); ctx.lineTo(60, -42); ctx.lineTo(92, 0); ctx.lineTo(60, 42); ctx.lineTo(-70, 42); ctx.closePath();
  ctx.fillStyle = goldGrad(-70, -42, 92, 42, 1.05); ctx.fill(); ctx.shadowColor = 'transparent';
  ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(66, 0, 8, 0, 7); ctx.fill();
  ctx.fillStyle = NAVY; ctx.textAlign = 'center'; setFont('800 {s} Montserrat', 40 - Math.min(14, n * 2)); ctx.fillText('€'.repeat(n), -8, 13);
  ctx.restore();
}
function buyer(x, y, s, dir, walk, col, bubble) {
  ctx.save(); ctx.translate(x, y); ctx.scale(s * dir, s);
  const b = Math.abs(Math.sin(walk)) * 6;
  ctx.fillStyle = col;
  ctx.beginPath(); ctx.arc(0, -150 - b, 24, 0, 7); ctx.fill();
  roundRect(-30, -122 - b, 60, 82, 24); ctx.fill();
  ctx.strokeStyle = col; ctx.lineWidth = 12; ctx.lineCap = 'round';
  ctx.beginPath(); ctx.moveTo(-10, -45 - b); ctx.lineTo(-10 + Math.sin(walk) * 14, -2); ctx.moveTo(10, -45 - b); ctx.lineTo(10 - Math.sin(walk) * 14, -2); ctx.stroke();
  ctx.restore();
  if (bubble > 0) {
    ctx.save(); ctx.globalAlpha = bubble; ctx.translate(x, y - 210 * s); ctx.scale(eob(Math.min(1, bubble)), eob(Math.min(1, bubble)));
    ctx.fillStyle = '#fff'; ctx.beginPath(); ctx.ellipse(0, 0, 40, 32, 0, 0, 7); ctx.fill(); ctx.beginPath(); ctx.moveTo(-8, 26); ctx.lineTo(-16, 44); ctx.lineTo(6, 28); ctx.fill();
    ctx.fillStyle = NAVY; ctx.textAlign = 'center'; setFont('800 {s} Montserrat', 34); ctx.fillText('?!', 0, 12); ctx.restore();
  }
}
function camera(x, y, s, rot) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  roundRect(-46, -30, 92, 62, 10); ctx.fillStyle = '#2E3A48'; ctx.fill();
  ctx.fillStyle = '#3C4A5A'; ctx.fillRect(-20, -42, 34, 14);
  ctx.fillStyle = '#C9D6E2'; ctx.beginPath(); ctx.arc(4, 2, 20, 0, 7); ctx.fill(); ctx.fillStyle = '#1C2530'; ctx.beginPath(); ctx.arc(4, 2, 13, 0, 7); ctx.fill();
  ctx.fillStyle = '#FFF'; ctx.fillRect(-40, -24, 14, 8);
  ctx.restore();
}
function photoCard(x, y, w, rot, scx, good, a) {
  if (a <= 0) return;
  const h = w * .75;
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(scx, 1);
  ctx.shadowColor = 'rgba(20,40,70,.35)'; ctx.shadowBlur = 26; ctx.shadowOffsetY = 10;
  ctx.fillStyle = '#FFFFFF'; ctx.fillRect(-w / 2 - 14, -h / 2 - 14, w + 28, h + 70); ctx.shadowColor = 'transparent';
  ctx.save(); ctx.beginPath(); ctx.rect(-w / 2, -h / 2, w, h); ctx.clip();
  if (good) {
    const g = ctx.createLinearGradient(0, -h / 2, 0, h / 2); g.addColorStop(0, '#8FCBEE'); g.addColorStop(1, '#EAF5FC'); ctx.fillStyle = g; ctx.fillRect(-w / 2, -h / 2, w, h);
    drawHouse(0, 0, h * .38, w * .16, -.4, 1, 1);
    spr(SPR.warm, w * .3, -h * .3, w * .6, .35, 'screen');
  } else {
    ctx.fillStyle = '#3B4652'; ctx.fillRect(-w / 2, -h / 2, w, h);
    ctx.save(); ctx.filter = 'blur(5px) brightness(.5)'; ctx.rotate(.22); drawHouse(0, -20, h * .38, w * .16, -.4, 1, 0); ctx.restore();
    ctx.fillStyle = 'rgba(255,255,255,.12)'; ctx.fillRect(-w / 2, -h / 2, w * .35, h);
    // doigt devant l'objectif
    ctx.fillStyle = 'rgba(230,180,150,.85)'; ctx.beginPath(); ctx.ellipse(w * .42, -h * .3, w * .14, h * .32, -.4, 0, 7); ctx.fill();
  }
  ctx.restore();
  ctx.fillStyle = good ? '#3A8A5C' : '#B4513F'; ctx.textAlign = 'center'; setFont('700 {s} Montserrat', 26);
  ctx.fillText(good ? '✓ Photo soignée' : '✗ Photo ratée', 0, h / 2 + 42);
  ctx.restore();
}
function shovel(x, y, rot, s) {
  ctx.save(); ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.strokeStyle = '#7A5C40'; ctx.lineWidth = 8; ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 120); ctx.stroke();
  ctx.fillStyle = '#9FB3C5'; ctx.beginPath(); ctx.moveTo(-28, 112); ctx.lineTo(28, 112); ctx.lineTo(22, 160); ctx.lineTo(-22, 160); ctx.closePath(); ctx.fill();
  ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.ellipse(0, 110, 26, 12, 0, 0, 7); ctx.fill();
  ctx.restore();
}
const PAPERS = ['DPE', 'Diagnostics', 'Taxe foncière', 'Titre de propriété', 'Plans', 'Charges'];
function paperSheet(x, y, rot, s, label, a) {
  ctx.save(); ctx.globalAlpha = a; ctx.translate(x, y); ctx.rotate(rot); ctx.scale(s, s);
  ctx.shadowColor = 'rgba(20,40,70,.25)'; ctx.shadowBlur = 10; ctx.shadowOffsetY = 4;
  ctx.fillStyle = '#FFFDF8'; ctx.fillRect(-60, -78, 120, 156); ctx.shadowColor = 'transparent';
  ctx.fillStyle = NAVY; ctx.textAlign = 'center'; setFont('700 {s} Montserrat', label.length > 10 ? 15 : 20); ctx.fillText(label, 0, -44);
  ctx.fillStyle = 'rgba(43,77,112,.25)'; for (let i = 0; i < 5; i++) ctx.fillRect(-42, -20 + i * 18, 84 - (i % 2) * 20, 5);
  ctx.restore();
}

/* ---------- textes ---------- */
function errorTexts(t, i) {
  const s = ES(i), a = eo(prog(t, s + .05, s + .4)) * (1 - eio(prog(t, s + 4.55, s + 4.85)));
  if (a <= 0) return;
  // pastille « ERREUR N°x »
  ctx.save(); ctx.globalAlpha = a; const pw = 300, py = 282;
  roundRect(W / 2 - pw / 2, py, pw, 56, 28); ctx.fillStyle = NAVY; ctx.fill();
  ctx.strokeStyle = 'rgba(217,185,121,.95)'; ctx.lineWidth = 2; roundRect(W / 2 - pw / 2 + 5, py + 5, pw - 10, 46, 23); ctx.stroke();
  ctx.fillStyle = COL.goldLight; ctx.textAlign = 'center'; setFont('700 {s} Montserrat', 26); ctx.letterSpacing = '5px'; ctx.fillText('ERREUR N°' + (i + 1), W / 2 + 2, py + 37); ctx.letterSpacing = '0px';
  ctx.restore();
  revealLines([{ segs: [[ERR[i].titre, '#FFFFFF']], font: 'italic 600 {s} Playfair', size: 84, y: 440, fit: 940 }], t, s + .15, s + 4.55, { stagger: .02, dur: .55 });
  // carte « la solution »
  const c = eoq(prog(t, s + 2.55, s + 3.05)) * (1 - eio(prog(t, s + 4.55, s + 4.85)));
  if (c > 0) {
    const y0 = 560 + (1 - c) * 40, x0 = 70, wC = 880, hC = 182;
    ctx.save(); ctx.globalAlpha = c;
    ctx.shadowColor = 'rgba(10,30,60,.3)'; ctx.shadowBlur = 36; ctx.shadowOffsetY = 12;
    roundRect(x0, y0, wC, hC, 30); ctx.fillStyle = 'rgba(255,255,255,.96)'; ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(205,170,105,.9)'; ctx.lineWidth = 2.5; roundRect(x0 + 9, y0 + 9, wC - 18, hC - 18, 22); ctx.stroke();
    // pastille dorée avec coche
    ctx.fillStyle = goldGrad(x0 + 40, y0 + 50, x0 + 120, y0 + 130); ctx.beginPath(); ctx.arc(x0 + 82, y0 + hC / 2, 38, 0, 7); ctx.fill();
    ctx.strokeStyle = '#FFFFFF'; ctx.lineWidth = 7; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
    const cp = esine(prog(t, s + 2.85, s + 3.15)), P1 = [x0 + 66, y0 + 92], P2 = [x0 + 78, y0 + 104], P3 = [x0 + 100, y0 + 78];
    ctx.beginPath(); ctx.moveTo(...P1);
    if (cp < .35) ctx.lineTo(lerp(P1[0], P2[0], cp / .35), lerp(P1[1], P2[1], cp / .35)); else { ctx.lineTo(...P2); const k = (cp - .35) / .65; ctx.lineTo(lerp(P2[0], P3[0], k), lerp(P2[1], P3[1], k)); }
    ctx.stroke();
    ctx.textAlign = 'left'; ctx.fillStyle = COL.goldDeep; setFont('700 {s} Montserrat', 24); ctx.letterSpacing = '4px'; ctx.fillText('LA SOLUTION', x0 + 148, y0 + 52); ctx.letterSpacing = '0px';
    let fs = 36; setFont('600 {s} Montserrat', fs); while (Math.max(...ERR[i].tip.map(l => ctx.measureText(l).width)) > wC - 190 && fs > 26) { fs--; setFont('600 {s} Montserrat', fs); }
    ctx.fillStyle = NAVY; ERR[i].tip.forEach((l, k) => ctx.fillText(l, x0 + 148, y0 + 102 + k * (fs + 10)));
    ctx.restore();
    spr(SPR.star, x0 + 112, y0 + 50, 70, bump(t, s + 3.0, s + 3.15, s + 3.25, s + 3.7));
  }
}

/* ---------- scène principale ---------- */
function mainScene(t) {
  stage(t);
  // panneau (avec la neige de l'erreur 3)
  const buried = t < ES(2) ? 0 : t < ES(3) ? eo(prog(t, ES(2) + .5, ES(2) + 2.4)) : 1 - eio(prog(t, ES(3), ES(3) + .6));
  // la maison (même maison miniature que les Reels 1 et 2)
  drawHouse(t, HOUSE_X, HOUSE_Y + Math.sin(t * 1.4) * 4, HOUSE_S, -.42 + Math.sin(t * .5) * .08, 1, 1);
  drawSign(t, buried);

  // ---- position et pose du lutin selon le moment ----
  let lx = 850, ly = 1560, ls = 1.25, pose = { eyes: 'sly', mouth: 'grin' };
  const blink = (t * 1.3) % 3 < .12;
  if (t < 3) { // accroche : il surgit derrière le panneau et ricane
    const up = eob(prog(t, .35, .85));
    lx = 840; ly = 1560 + (1 - up) * 400;
    const sn = bump(t, .9, 1.0, 2.5, 2.7);
    pose = { eyes: 'sly', mouth: 'grin', aL: .9 + Math.sin(t * 22) * .25 * sn, aR: -.9 - Math.sin(t * 22) * .25 * sn, squash: Math.abs(Math.sin(t * 22)) * .25 * sn };
  } else if (t < ES(1)) { // erreur 1 : il gonfle l'étiquette de prix
    const s = ES(0), p = prog(t, s + .3, s + 2.2);
    lx = 870; pose = { eyes: 'sly', mouth: p > 0 && p < 1 ? 'o' : 'grin', aL: .3, aR: -2.3, squash: Math.sin(t * 12) * .12 * (p > 0 && p < 1) };
  } else if (t < ES(2)) { // erreur 2 : la photo au flash
    const s = ES(1); lx = 860; pose = { eyes: t > s + .85 && t < s + 1.25 ? 'shock' : 'sly', mouth: 'grin', aL: -1.4, aR: -1.6, look: -1 };
  } else if (t < ES(3)) { // erreur 3 : il pelle la neige sur le panneau
    const s = ES(2), dig = Math.sin((t - s) * 7.5); lx = 560; ly = 1580; pose = { eyes: 'sly', mouth: 'grin', flip: true, aL: .2, aR: -1.2 + dig * .7, lean: dig * .08 };
  } else if (t < 23) { // erreur 4 : le dossier s'envole
    const s = ES(3); lx = 800; pose = { eyes: t > s + .8 ? 'sly' : 'angry', mouth: 'grin', aL: -2.6, aR: -2.4 + Math.sin(t * 9) * .2 };
  } else { // fin : boule de neige, il déguerpit
    const hit = prog(t, 23.35, 23.5), dz = prog(t, 23.4, 24.3), run = eio(prog(t, 24.3, 25.6));
    lx = 800 + run * 520; pose = { eyes: dz > 0 && dz < 1 ? 'dizzy' : 'angry', mouth: 'frown', hatDown: hit > 0 ? 1 - prog(t, 24.0, 24.3) : 0, aL: .4 + run * Math.sin(t * 16) * .6, aR: -.4 - run * Math.sin(t * 16) * .6, walk: run > 0 ? t * 16 : 0, squash: hit > 0 ? (1 - hit) * .5 * (1 - dz) : 0 };
  }
  pose.blink = blink && pose.eyes !== 'dizzy';

  // ---- accessoires derrière / devant ----
  if (t >= ES(0) && t < ES(1)) { // étiquette + acquéreurs
    const s = ES(0), p = eio(prog(t, s + .3, s + 2.2)), n = 1 + Math.floor(p * 5.99);
    const tx = 690, ty = 1180 - p * 220, sc = (1 + p * 1.3) * (1 + Math.sin(t * 9) * .02 * (p < 1)), a = 1 - prog(t, s + 4.5, s + 4.8);
    ctx.strokeStyle = 'rgba(120,100,70,.7)'; ctx.lineWidth = 2; ctx.beginPath(); ctx.moveTo(870 - 40, 1560 - 1.25 * 200); ctx.lineTo(tx + 40, ty + 10); ctx.stroke();
    priceTag(tx, ty, sc, -.15 + Math.sin(t * 2) * .05, n, a);
    // acquéreurs qui arrivent, voient le prix et repartent
    for (let k = 0; k < 2; k++) {
      const t0 = s + 1.6 + k * .3, comeIn = eo(prog(t, t0, t0 + .9)), back = eio(prog(t, t0 + 1.4, t0 + 2.3));
      const bx = lerp(-120, 230 + k * 120, comeIn) - back * 520;
      if (bx > -150) buyer(bx, 1600 + k * 30, 1.0, back > 0 ? -1 : 1, t * 10, ['#5E7D9C', '#8BA5BE'][k], bump(t, t0 + .9, t0 + 1.05, t0 + 1.5, t0 + 1.8));
    }
  }
  if (t >= ES(3) && t < 23) { // papiers qui s'envolent
    const s = ES(3);
    for (let k = 0; k < PAPERS.length; k++) {
      const t0 = s + .6 + k * .18, f = prog(t, t0, t0 + 2.6);
      if (f <= 0) { if (k === 0) paperSheet(700, 1290, -.1, 1.1, 'Dossier', 1); continue; }
      const x = 690 - f * 900 + Math.sin(f * 9 + k) * 60, y = 1290 - f * 900 - Math.sin(f * 3) * 120 + k * 20, rot = f * (5 + k) * (k % 2 ? 1 : -1);
      paperSheet(x, y, rot, 1.05 - f * .3, PAPERS[k], 1 - prog(t, s + 4.4, s + 4.8) * (f < 1 ? 1 : 1));
    }
  }

  const L = lutin(t, lx, ly, ls, pose);

  if (t >= ES(1) && t < ES(2)) { // appareil photo + cartes avant / après
    const s = ES(1);
    camera(lx - 70, ly - 300, 1.1, -.1);
    const fl = bump(t, s + .85, s + .9, s + .95, s + 1.25);
    if (fl > 0) { spr(SPR.white, lx - 80, ly - 300, 900, fl); ctx.save(); ctx.globalAlpha = fl * .55; ctx.fillStyle = '#FFF'; ctx.fillRect(0, 0, W, H); ctx.restore(); }
    const ap = eob(prog(t, s + 1.0, s + 1.4)), a = 1 - prog(t, s + 4.5, s + 4.8);
    const flip = prog(t, s + 1.9, s + 2.4), scx = Math.abs(Math.cos(flip * Math.PI));
    photoCard(380, 1000, 440 * ap, lerp(-.18, 0, eio(flip)), Math.max(.02, scx), flip > .5, a * Math.min(1, ap * 3));
  }
  if (t >= ES(2) && t < ES(3)) { // pelle + jets de neige + loupe « introuvable »
    const s = ES(2), dig = Math.sin((t - s) * 7.5);
    shovel(lx - 30, ly - 190, 2.3 + dig * .6, 1.2);
    const r = rng(9);
    for (let k = 0; k < 7; k++) {
      const t0 = s + .4 + k * .27, f = prog(t, t0, t0 + .5);
      if (f > 0 && f < 1) for (let j = 0; j < 6; j++) {
        const sx = lx - 150, ex = SIGN.x + (r() - .5) * 140, x = lerp(sx, ex, f), y = lerp(ly - 230, SIGN.y - 200, f) - Math.sin(f * Math.PI) * 160 + (r() - .5) * 40;
        ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(x, y, lerp(8, 16, r()), 0, 7); ctx.fill();
      }
    }
    const la = eob(prog(t, s + 2.1, s + 2.5)) * (1 - prog(t, s + 4.5, s + 4.8));
    if (la > 0) {
      ctx.save(); ctx.translate(SIGN.x + 40, SIGN.y - 470 + Math.sin(t * 3) * 6); ctx.scale(la, la);
      ctx.strokeStyle = NAVY; ctx.lineWidth = 10; ctx.fillStyle = 'rgba(255,255,255,.85)'; ctx.beginPath(); ctx.arc(0, 0, 46, 0, 7); ctx.fill(); ctx.stroke();
      ctx.lineCap = 'round'; ctx.beginPath(); ctx.moveTo(32, 32); ctx.lineTo(70, 70); ctx.stroke();
      ctx.fillStyle = NAVY; ctx.textAlign = 'center'; setFont('800 {s} Montserrat', 46); ctx.fillText('?', 0, 16);
      ctx.restore();
    }
  }
  if (t >= 22.95 && t < 24) { // boule de neige
    const f = prog(t, 22.95, 23.38);
    if (f < 1) { const x = lerp(-60, 790, f), y = lerp(1100, 1330, f) - Math.sin(f * Math.PI) * 140; ctx.fillStyle = '#FFF'; ctx.shadowColor = 'rgba(60,100,140,.4)'; ctx.shadowBlur = 10; ctx.beginPath(); ctx.arc(x, y, 30, 0, 7); ctx.fill(); ctx.shadowColor = 'transparent'; }
    const b = prog(t, 23.38, 23.9);
    if (b > 0 && b < 1) { const r = rng(4); for (let k = 0; k < 18; k++) { const an = r() * 6.28, d = eo(b) * lerp(40, 150, r()); ctx.globalAlpha = 1 - b; ctx.fillStyle = '#FFF'; ctx.beginPath(); ctx.arc(800 + Math.cos(an) * d, 1330 + Math.sin(an) * d + b * b * 80, lerp(5, 12, r()), 0, 7); ctx.fill(); } ctx.globalAlpha = 1; }
    // petit nuage « grrr »
    const g = bump(t, 23.6, 23.75, 24.2, 24.4);
    if (g > 0) { ctx.save(); ctx.globalAlpha = g; ctx.fillStyle = NAVY; ctx.textAlign = 'center'; setFont('italic 800 {s} Montserrat', 44); ctx.fillText('Grrr !', 860 + Math.sin(t * 30) * 3, 1080); ctx.restore(); }
  }

  drawSnow(t, .7, 2);
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  const vg = ctx.createRadialGradient(W / 2, H * .5, H * .32, W / 2, H * .5, H * .8); vg.addColorStop(0, 'rgba(10,30,60,0)'); vg.addColorStop(1, 'rgba(10,30,60,.25)');
  ctx.fillStyle = vg; ctx.fillRect(0, 0, W, H);

  // ---- textes ----
  { // accroche
    const a = eo(prog(t, .1, .4)) * (1 - eio(prog(t, 2.7, 2.95)));
    if (a > 0) {
      ctx.save(); ctx.globalAlpha = a; const pw = 380, py = 282;
      roundRect(W / 2 - pw / 2, py, pw, 56, 28); ctx.fillStyle = NAVY; ctx.fill();
      ctx.strokeStyle = 'rgba(217,185,121,.95)'; ctx.lineWidth = 2; roundRect(W / 2 - pw / 2 + 5, py + 5, pw - 10, 46, 23); ctx.stroke();
      ctx.fillStyle = COL.goldLight; ctx.textAlign = 'center'; setFont('700 {s} Montserrat', 26); ctx.letterSpacing = '5px'; ctx.fillText('SPÉCIAL VENDEURS', W / 2 + 2, py + 37); ctx.letterSpacing = '0px';
      ctx.restore();
    }
    revealLines([
      { segs: [['4 erreurs qui peuvent', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 78, y: 450, fit: 940 },
      { segs: [['gâcher ', '#FFFFFF'], ['votre vente', COL.goldLight]], font: 'italic 600 {s} Playfair', size: 92, y: 556, fit: 940, shadowCol: 'rgba(8,36,70,.65)' },
    ], t, .2, 2.7, { stagger: .022, dur: .55 });
    revealLines([{ segs: [['(et le lutin grincheux adore ça)', COL.pastelLight]], font: 'italic 500 {s} Montserrat', size: 36, y: 640, fit: 900 }], t, 1.3, 2.7, { stagger: .012, dur: .4 });
  }
  for (let i = 0; i < 4; i++) errorTexts(t, i);
  // fin
  revealLines([
    { segs: [['Ne laissez pas un lutin', '#FFFFFF']], font: 'italic 500 {s} Playfair', size: 76, y: 420, fit: 940 },
    { segs: [['gâcher ', '#FFFFFF'], ['votre vente !', COL.goldLight]], font: 'italic 600 {s} Playfair', size: 88, y: 524, fit: 940, shadowCol: 'rgba(8,36,70,.65)' },
  ], t, 23.45, null, { stagger: .022, dur: .55 });
  const pa = eoq(prog(t, 24.4, 24.95));
  if (pa > 0) {
    const pw = 860, ph = 140, px = W / 2 - pw / 2, py = 610;
    ctx.save(); ctx.globalAlpha = pa; ctx.translate(W / 2, py + ph / 2); ctx.scale(lerp(.9, 1, pa), lerp(.9, 1, pa)); ctx.translate(-W / 2, -(py + ph / 2));
    ctx.shadowColor = 'rgba(20,50,90,.4)'; ctx.shadowBlur = 34; ctx.shadowOffsetY = 12;
    roundRect(px, py, pw, ph, ph / 2); ctx.fillStyle = NAVY; ctx.fill(); ctx.shadowColor = 'transparent';
    ctx.strokeStyle = 'rgba(217,185,121,.95)'; ctx.lineWidth = 2.5; roundRect(px + 8, py + 8, pw - 16, ph - 16, ph / 2 - 8); ctx.stroke();
    ctx.textAlign = 'center'; ctx.fillStyle = '#FFFFFF'; setFont('600 {s} Montserrat', 38); ctx.fillText('Vous vendez ? Parlons-en', W / 2, py + 60);
    ctx.fillStyle = COL.goldLight; ctx.fillText('en message privé.', W / 2, py + 106);
    ctx.restore();
  }
}

/* ---------- rendu ---------- */
window.renderFrame = function (t) {
  ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.globalAlpha = 1; ctx.globalCompositeOperation = 'source-over'; ctx.letterSpacing = '0px'; ctx.textAlign = 'left';
  if (t < 26.2) mainScene(t);
  // transition rapide entre deux erreurs (petit éclat de neige dorée)
  for (let i = 0; i < 4; i++) {
    const p = prog(t, ES(i) - .25, ES(i) + .35);
    if (p > 0 && p < 1) { const r = rng(200 + i); for (let k = 0; k < 26; k++) spr(SPR.star, lerp(-100, W + 100, eio(p)) + (r() - .5) * 300, r() * 1300 + 200, lerp(30, 70, r()), Math.sin(p * Math.PI) * .9); }
  }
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
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.save(); ctx.globalCompositeOperation = 'overlay'; ctx.globalAlpha = .07;
  const r = rng(Math.floor(t * 30) + 1), ox = -Math.floor(r() * 384), oy = -Math.floor(r() * 384);
  for (let y = oy; y < H; y += 384) for (let x = ox; x < W; x += 384) ctx.drawImage(SPR.grain, x, y);
  ctx.restore();
};

/* ---------- couverture ---------- */
window.renderCover = function () {
  const t = 2.45;
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  window.renderFrame(t);
};
