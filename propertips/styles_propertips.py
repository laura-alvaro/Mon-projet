#!/usr/bin/env python3
"""3 autres styles de reels propertips (Noel, POV conversation, FAQ) + couvertures.

Usage : python3 styles_propertips.py [noel|pov|faq ...]   (sans argument : les 3)
Reutilise les outils graphiques de reel_propertips.py.
"""
import math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFilter
from reel_propertips import (W, H, FPS, HERE, F, F_BLACK, F_XB, F_B, F_M, F_R, F_BI, emoji, layer,
                             shadow, band, text_img, hcat, laura_card, logo_propertips, ease, El,
                             ORANGE, BLUE, WHITE, ID_PARRAIN, PRENOM, INSTA)

FOOT = ("*Rémunération moyenne constatée en 2025 pour la recommandation d'un bien à vendre, "
        "versée uniquement si la vente aboutit.")
RED, DARKRED, GOLD, GREEN = (196, 22, 40), (110, 10, 22), (242, 193, 78), (20, 110, 60)
LIGHT, GREY = (243, 245, 250), (228, 231, 238)


# ---------- briques communes ----------
def step_row(num, text, bold, y, t0, fsz=50, circle=WHITE, numcol=ORANGE, fg=WHITE, x=90):
    c = layer(110, 110)
    d = ImageDraw.Draw(c); d.ellipse([0, 0, 109, 109], fill=circle)
    nf = F(F_BLACK, 64); d.text(((110 - d.textlength(num, font=nf)) / 2, 10), num, font=nf, fill=numcol)
    parts = [text_img(text, F(F_M, fsz), fill=fg, maxw=760, align="left", spacing=1.2)]
    if bold:
        parts.append(text_img(bold, F(F_XB, fsz + 4), fill=fg, maxw=760, align="left", spacing=1.2))
    col = layer(max(p.width for p in parts), sum(p.height for p in parts)); yy = 0
    for p in parts:
        col.alpha_composite(p, (0, yy)); yy += p.height
    return El(hcat(c, col, gap=34), x, y, t0, "left")


def id_card(bg=WHITE, label=ORANGE, value=BLUE, angle=-2):
    card = layer(900, 330); d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, 899, 329], 40, fill=bg)
    d.text((60, 36), "ID parrain", font=F(F_B, 40), fill=label)
    d.text((60, 82), ID_PARRAIN, font=F(F_BLACK, 120), fill=value)
    d.text((60, 236), "+ prénom :", font=F(F_B, 50), fill=label)
    d.text((330, 222), PRENOM, font=F(F_BLACK, 70), fill=value)
    card = card.rotate(angle, resample=Image.BICUBIC, expand=True)
    return shadow(card, r=16, op=80)


def money_box(main="500 €", top="En moyenne*", bottom="si la vente aboutit", bg=WHITE, c1=ORANGE,
              c2=BLUE, angle=3, w=760):
    box = layer(w, 400); d = ImageDraw.Draw(box)
    d.rounded_rectangle([0, 0, w - 1, 399], 44, fill=bg)
    for txt, f, col, y in ((top, F(F_XB, 54), c1, 34), (main, F(F_BLACK, 200), c2, 92),
                           (bottom, F(F_XB, 48), c1, 316)):
        d.text(((w - d.textlength(txt, font=f)) / 2, y), txt, font=f, fill=col)
    box = box.rotate(angle, resample=Image.BICUBIC, expand=True)
    return shadow(box, r=18, op=90)


def bubble(text, side, name=None, bg=WHITE, fg=(20, 20, 30), maxw=700):
    f = F(F_M, 50)
    t = text_img(text, f, fill=fg, maxw=maxw - 80, align="left", spacing=1.2)
    nh = 46 if name else 0
    w, h = max(t.width, 200) + 80, t.height + 56 + nh
    im = layer(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 42, fill=bg)
    r = 42  # coin "queue" de bulle
    if side == "l":
        d.rectangle([0, h - r, r, h - 1], fill=bg)
    else:
        d.rectangle([w - r, h - r, w - 1, h - 1], fill=bg)
    if name:
        d.text((40, 22), name, font=F(F_B, 36), fill=ORANGE if side == "l" else (220, 235, 255))
    im.alpha_composite(t, (40, 28 + nh))
    im, pad = shadow(im, r=10, off=(0, 6), op=40)
    return im, pad


def notif(title, body, icon="📲"):
    w, h = 900, 190
    im = layer(w, h); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=(255, 255, 255, 245))
    sq = layer(110, 110); ImageDraw.Draw(sq).rounded_rectangle([0, 0, 109, 109], 26, fill=ORANGE)
    e = emoji(icon, 64); sq.alpha_composite(e, ((110 - e.width) // 2, (110 - e.height) // 2))
    im.alpha_composite(sq, (36, 40))
    d.text((176, 38), title, font=F(F_XB, 42), fill=(20, 20, 30))
    d.text((176, 98), body, font=F(F_M, 38), fill=(70, 75, 90))
    return shadow(im, r=16, op=70)


# ---------- fonds ----------
random.seed(7)
FLAKES = [(random.uniform(0, W), random.uniform(0, H), random.uniform(60, 170),
           random.uniform(3, 9), random.uniform(0, 6.28)) for _ in range(90)]


def bg_noel(t, seed=0):
    base = Image.new("RGBA", (W, H), (*RED, 255))
    g = layer(W // 4, H // 4); d = ImageDraw.Draw(g)
    d.rectangle([0, H // 8, W // 4, H // 4], fill=(*DARKRED, 200))
    cx = W // 8 + int(60 * math.sin(t * 0.7 + seed))
    d.ellipse([cx - 110, 40, cx + 110, 260], fill=(235, 60, 60, 120))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(45)).resize((W, H), Image.BILINEAR))
    d = ImageDraw.Draw(base)
    for x, y, sp, s, ph in FLAKES:  # neige qui tombe
        yy = (y + sp * t) % (H + 40) - 20
        xx = x + 25 * math.sin(t * 1.2 + ph)
        d.ellipse([xx - s, yy - s, xx + s, yy + s], fill=(255, 255, 255, 170))
    return base


def bg_light(t, seed=0):
    base = Image.new("RGBA", (W, H), (*LIGHT, 255))
    g = layer(W // 4, H // 4); d = ImageDraw.Draw(g)
    cx = W // 6 + int(50 * math.sin(t * 0.6 + seed))
    d.ellipse([cx - 120, 300, cx + 120, 520], fill=(255, 180, 120, 70))
    d.ellipse([20, 20, 200, 200], fill=(140, 200, 240, 60))
    base.alpha_composite(g.filter(ImageFilter.GaussianBlur(50)).resize((W, H), Image.BILINEAR))
    return base


def bg_white(t, seed=0):
    base = Image.new("RGBA", (W, H), (*WHITE, 255))
    d = ImageDraw.Draw(base)
    o = int(t * 30) % 80  # trame de points qui glisse doucement
    for y in range(-80, H, 80):
        for x in range(-80, W, 80):
            d.ellipse([x + o - 4, y + o - 4, x + o + 4, y + o + 4], fill=(255, 111, 0, 40))
    d.rectangle([0, 0, W, 18], fill=ORANGE); d.rectangle([0, H - 18, W, H], fill=ORANGE)
    return base


def foot(fill=WHITE, y=1400):
    return El(text_img(FOOT, F(F_M, 30), fill=fill, maxw=W - 180), "c", y, 0.9)


# ---------- VIDEO 1 : NOEL ----------
def noel():
    S = []
    els = [El(band("Au repas de Noël,", F(F_BLACK, 74), fg=RED, angle=2), 100, 270, 0, "left"),
           El(band("on parle immobilier ?", F(F_BLACK, 74), fg=RED, angle=-2), "c", 390, 0.25, "right"),
           El(emoji("🎄", 120), W - 190, 230, 0.5, "pop"),
           El(text_img("« On va vendre la maison l'an prochain... »", F(F_BI, 46)), "c", 590, 0.7)]
    c, p = shadow(laura_card(1020), r=22, op=120)
    els.append(El(c, (W - c.width) // 2, 780 - p, 0.35, "up", 0.6))
    S.append((els, 3.6))
    m, p = money_box(bg=WHITE, c1=RED, c2=DARKRED)
    els = [El(band("Et si c'était", F(F_BLACK, 80), fg=RED, angle=-2), "c", 270, 0, "pop"),
           El(band("ton cadeau ?", F(F_BLACK, 96), bg=GOLD, fg=DARKRED, angle=2), "c", 400, 0.25, "pop"),
           El(emoji("🎁", 130), 70, 380, 0.5, "pop"),
           El(m, (W - m.width) // 2, 620 - p, 0.7, "pop", 0.5),
           El(text_img("pour un bien à vendre recommandé", F(F_XB, 52)), "c", 1110, 1.2),
           El(text_img(FOOT, F(F_M, 30), maxw=W - 180), "c", 1250, 1.4)]
    S.append((els, 4.2))
    k = dict(circle=GOLD, numcol=DARKRED)
    els = [El(band("Ton cadeau en 3 étapes", F(F_BLACK, 72), fg=RED, angle=-2), "c", 270, 0, "pop"),
           step_row("1", "Tu signales le projet dans", "l'appli propertips", 520, 0.4, **k),
           step_row("2", "Un conseiller iad", "s'occupe de tout", 760, 0.9, **k),
           step_row("3", "La vente aboutit ?", "Tu touches ta part", 1000, 1.4, **k),
           El(emoji("🎅", 130), W - 230, 1220, 1.9, "pop")]
    S.append((els, 4.0))
    c, p = id_card(label=RED, value=DARKRED)
    els = [El(band("Rejoins mon équipe", F(F_BLACK, 80), fg=RED, angle=2), "c", 270, 0, "pop"),
           step_row("1", "Installe l'appli", "propertips", 470, 0.35, 48, **k),
           step_row("2", "Clique sur", "Créer mon compte", 660, 0.75, 48, **k),
           step_row("3", "Renseigne mon code", None, 850, 1.15, 48, **k),
           El(c, (W - c.width) // 2, 1000 - p, 1.45, "pop", 0.5)]
    S.append((els, 4.4))
    c, p = shadow(laura_card(860), r=22, op=120)
    els = [El(c, (W - c.width) // 2, 270 - p, 0, "up", 0.5),
           El(emoji("✨", 90), 120, 300, 0.4, "pop"), El(emoji("🎄", 100), W - 210, 980, 0.5, "pop"),
           El(band("Joyeuses fêtes !", F(F_BLACK, 70), bg=GOLD, fg=DARKRED, angle=-2), "c", 1150, 0.3, "pop"),
           El(text_img("Inscription en légende 👇".replace(" 👇", ""), F(F_XB, 54)), "c", 1290, 0.6),
           El(text_img(f"ID {ID_PARRAIN} · prénom {PRENOM}", F(F_XB, 48)), "c", 1380, 0.7),
           El(text_img(f"Laura Alvaro · {INSTA}", F(F_M, 36)), "c", 1455, 0.85)]
    S.append((els, 3.8))
    return S, bg_noel


def cover_noel():
    b = bg_noel(2.0)
    for im, y in ((band("Ton cadeau de Noël ?", F(F_BLACK, 74), fg=RED, angle=2), 300),
                  (band("Une simple info", F(F_BLACK, 74), bg=GOLD, fg=DARKRED, angle=-2), 420)):
        b.alpha_composite(im, ((W - im.width) // 2, y))
    c, p = shadow(laura_card(820), r=22, op=120); b.alpha_composite(c, ((W - c.width) // 2 - 150, 600 - p))
    m, p = money_box(bg=WHITE, c1=RED, c2=DARKRED, angle=4, w=600)
    m = m.resize((int(m.width * 0.85), int(m.height * 0.85)), Image.LANCZOS)
    b.alpha_composite(m, (W - m.width + 20, 1040))
    b.alpha_composite(emoji("🎁", 120), (W - 200, 930)); b.alpha_composite(emoji("🎄", 120), (70, 1330))
    lg = logo_propertips(70); b.alpha_composite(lg, ((W - lg.width) // 2, 1470))
    fn = text_img(FOOT, F(F_M, 26), maxw=W - 200); b.alpha_composite(fn, ((W - fn.width) // 2, 1650))
    return b


# ---------- VIDEO 2 : POV CONVERSATION ----------
def pov():
    S = []
    blue = (0, 122, 255)
    b1, p1 = bubble("On met la maison en vente au printemps 🏡".replace(" 🏡", ""), "l", "Tonton Michel")
    b2, p2 = bubble("Attends... j'ai peut-être mieux pour toi", "r", "Toi", bg=blue, fg=WHITE)
    b3, p3 = bubble("Ah bon ?", "l", "Tonton Michel")
    n, pn = notif("propertips", "Recommandation envoyée", "📲")
    els = [El(band("POV", F(F_BLACK, 90), fg=WHITE, bg=ORANGE, angle=-3), 90, 270, 0, "pop"),
           El(text_img("ton oncle annonce qu'il vend sa maison", F(F_XB, 52), fill=BLUE, maxw=820, align="left"),
              90, 420, 0.2, "left"),
           El(b1, 70 - p1, 640 - p1, 0.8, "up"), El(b2, W - b2.width + p2 - 70, 900 - p2, 1.8, "up"),
           El(b3, 70 - p3, 1150 - p3, 2.7, "up"), El(n, (W - n.width) // 2, 1340 - pn, 3.5, "pop")]
    S.append((els, 5.0))
    n2, pn2 = notif("propertips", "La vente a abouti", "🎉")
    m, p = money_box(bg=ORANGE, c1=WHITE, c2=WHITE)
    els = [El(band("Quelques mois plus tard...", F(F_BLACK, 66), fg=WHITE, bg=BLUE, angle=2), "c", 270, 0, "pop"),
           El(n2, (W - n2.width) // 2, 450 - pn2, 0.5, "pop"),
           El(m, (W - m.width) // 2, 700 - p, 1.1, "pop", 0.5),
           El(text_img("pour un seul contact vendeur", F(F_XB, 52), fill=BLUE), "c", 1180, 1.6),
           foot(BLUE, 1270)]
    S.append((els, 4.4))
    k = dict(circle=ORANGE, numcol=WHITE, fg=BLUE)
    els = [El(band("Comment faire pareil ?", F(F_BLACK, 74), fg=WHITE, bg=ORANGE, angle=-2), "c", 270, 0, "pop"),
           step_row("1", "Tu repères un projet de vente", "et tu le signales dans l'appli", 520, 0.4, **k),
           step_row("2", "Un conseiller iad", "s'occupe de tout", 760, 0.9, **k),
           step_row("3", "La vente aboutit ?", "Tu touches ta part", 1000, 1.4, **k)]
    S.append((els, 3.8))
    c, p = id_card(bg=ORANGE, label=WHITE, value=WHITE)
    els = [El(band("Inscris-toi avec mon code", F(F_BLACK, 66), fg=WHITE, bg=BLUE, angle=2), "c", 270, 0, "pop"),
           step_row("1", "Installe l'appli", "propertips", 470, 0.35, 48, **k),
           step_row("2", "Clique sur", "Créer mon compte", 660, 0.75, 48, **k),
           step_row("3", "Renseigne mon code", None, 850, 1.15, 48, **k),
           El(c, (W - c.width) // 2, 1000 - p, 1.45, "pop", 0.5)]
    S.append((els, 4.4))
    c, p = shadow(laura_card(880), r=22, op=90)
    els = [El(c, (W - c.width) // 2, 270 - p, 0, "up", 0.5),
           El(band("Le lien est en légende", F(F_BLACK, 62), fg=WHITE, bg=ORANGE, angle=-2), "c", 1180, 0.3, "pop"),
           El(text_img(f"ID {ID_PARRAIN} · prénom {PRENOM}", F(F_XB, 50), fill=BLUE), "c", 1330, 0.6),
           El(text_img(f"Laura Alvaro · {INSTA}", F(F_M, 36), fill=BLUE), "c", 1410, 0.8)]
    S.append((els, 3.6))
    return S, bg_light


def cover_pov():
    b = bg_light(1.0)
    t = band("POV", F(F_BLACK, 100), fg=WHITE, bg=ORANGE, angle=-3); b.alpha_composite(t, (90, 300))
    tt = text_img("ton oncle vend sa maison et c'est toi qui es payé", F(F_BLACK, 62), fill=BLUE,
                  maxw=900, align="left")
    b.alpha_composite(tt, (90, 460))
    c, p = shadow(laura_card(780), r=22, op=90); b.alpha_composite(c, (60 - p + 40, 700 - p))
    bb, pb = bubble("Attends... j'ai peut-être mieux pour toi", "r", "Toi", bg=(0, 122, 255), fg=WHITE, maxw=560)
    b.alpha_composite(bb, (W - bb.width + pb - 40, 820 - pb))
    m, p = money_box(bg=ORANGE, c1=WHITE, c2=WHITE, w=560)
    m = m.resize((int(m.width * 0.8), int(m.height * 0.8)), Image.LANCZOS)
    b.alpha_composite(m, (W - m.width - 30, 1160))
    fn = text_img(FOOT, F(F_M, 26), fill=BLUE, maxw=W - 200); b.alpha_composite(fn, ((W - fn.width) // 2, 1650))
    return b


# ---------- VIDEO 3 : FAQ ----------
def qa(q, a, num, extra=None):
    els = [El(text_img(f"Question {num}/4", F(F_B, 40), fill=ORANGE), "c", 280, 0),
           El(band(q, F(F_BLACK, 72), fg=WHITE, bg=ORANGE, angle=-2), "c", 360, 0.15, "pop"),
           El(text_img(a, F(F_XB, 60), fill=BLUE, maxw=880, spacing=1.3), "c", 600, 0.6)]
    return els + (extra or [])


def faq():
    S = []
    c, p = shadow(laura_card(980), r=22, op=90)
    els = [El(band("propertips", F(F_BLACK, 92), fg=WHITE, bg=ORANGE, angle=-2), "c", 280, 0, "pop"),
           El(text_img("les 4 questions qu'on me pose le plus", F(F_XB, 56), fill=BLUE, maxw=880), "c", 450, 0.3),
           El(c, (W - c.width) // 2, 640 - p, 0.4, "up", 0.6)]
    S.append((els, 3.2))
    S.append((qa("C'est quoi ?", "Une appli pour recommander un bien à vendre à un conseiller iad.", 1,
                 [El(emoji("📲", 150), "c", 1000, 1.2, "pop")]), 3.6))
    m, p = money_box()
    S.append((qa("Combien je touche ?", "", 2, [El(m, (W - m.width) // 2, 560 - p, 0.5, "pop", 0.5),
                                                 El(text_img("par bien à vendre recommandé", F(F_XB, 52), fill=BLUE), "c", 1040, 1.0),
                                                 foot(BLUE, 1150)]), 4.2))
    S.append((qa("Je dois faire quoi ?", "Juste transmettre le contact, avec l'accord du propriétaire. "
                 "Le conseiller iad fait tout le reste.", 3, [El(emoji("🤝", 150), "c", 1050, 1.3, "pop")]), 4.0))
    c, p = id_card(bg=BLUE, label=WHITE, value=WHITE)
    k = dict(circle=ORANGE, numcol=WHITE, fg=BLUE)
    S.append(([El(text_img("Question 4/4", F(F_B, 40), fill=ORANGE), "c", 280, 0),
               El(band("Je m'inscris comment ?", F(F_BLACK, 66), fg=WHITE, bg=ORANGE, angle=-2), "c", 360, 0.15, "pop"),
               step_row("1", "Installe l'appli", "propertips", 540, 0.4, 48, **k),
               step_row("2", "Clique sur", "Créer mon compte", 720, 0.75, 48, **k),
               El(c, (W - c.width) // 2, 920 - p, 1.15, "pop", 0.5)], 4.2))
    c, p = shadow(laura_card(880), r=22, op=90)
    S.append(([El(c, (W - c.width) // 2, 270 - p, 0, "up", 0.5),
               El(band("Une autre question ?", F(F_BLACK, 62), fg=WHITE, bg=ORANGE, angle=-2), "c", 1170, 0.3, "pop"),
               El(text_img("Écris-moi en commentaire, le lien est en légende", F(F_XB, 46), fill=BLUE, maxw=900), "c", 1300, 0.6),
               El(text_img(f"ID {ID_PARRAIN} · prénom {PRENOM}", F(F_XB, 46), fill=BLUE), "c", 1440, 0.8)], 3.8))
    return S, bg_white


def cover_faq():
    b = bg_white(0)
    t = band("propertips", F(F_BLACK, 96), fg=WHITE, bg=ORANGE, angle=-2); b.alpha_composite(t, ((W - t.width) // 2, 300))
    tt = text_img("tes questions, mes réponses", F(F_BLACK, 64), fill=BLUE, maxw=900)
    b.alpha_composite(tt, ((W - tt.width) // 2, 470))
    c, p = shadow(laura_card(820), r=22, op=90); b.alpha_composite(c, ((W - c.width) // 2 - 150, 660 - p))
    for i, q in enumerate(("C'est quoi ?", "Combien ?", "Comment ?")):
        im = band(q, F(F_BLACK, 52), fg=WHITE, bg=BLUE if i % 2 else ORANGE, angle=3 if i % 2 else -3)
        b.alpha_composite(im, (W - im.width - 50, 800 + i * 170))
    m = text_img("500 €* en moyenne si la vente aboutit", F(F_XB, 46), fill=ORANGE, maxw=900)
    b.alpha_composite(m, ((W - m.width) // 2, 1500))
    fn = text_img(FOOT, F(F_M, 26), fill=BLUE, maxw=W - 200); b.alpha_composite(fn, ((W - fn.width) // 2, 1650))
    return b


# ---------- rendu ----------
def render(name, builder, cover_fn, XF=0.3):
    scenes, bg = builder()
    starts, t = [], 0.0
    for _, d in scenes:
        starts.append(t); t += d - XF
    total = t + XF
    out = os.path.join(HERE, f"reel_propertips_{name}.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-f", "lavfi", "-i",
                           "anullsrc=r=48000:cl=stereo", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                           "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)

    def fr(i, tt):
        im = bg(tt + starts[i], i)
        for e in scenes[i][0]:
            e.draw(im, tt)
        return im

    for k in range(int(total * FPS)):
        tt = k / FPS
        act = [i for i in range(len(scenes)) if starts[i] <= tt < starts[i] + scenes[i][1]]
        if len(act) == 2:
            a, b = act
            im = Image.blend(fr(a, tt - starts[a]), fr(b, tt - starts[b]), (tt - starts[b]) / XF)
        else:
            i = act[0] if act else len(scenes) - 1
            im = fr(i, tt - starts[i])
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    cov = os.path.join(HERE, f"couverture_propertips_{name}.jpg")
    cover_fn().convert("RGB").save(cov, quality=94)
    print(f"OK {out} {total:.1f}s + {cov}")


VIDEOS = {"noel": (noel, cover_noel), "pov": (pov, cover_pov), "faq": (faq, cover_faq)}

if __name__ == "__main__":
    for n in sys.argv[1:] or VIDEOS:
        render(n, *VIDEOS[n])
