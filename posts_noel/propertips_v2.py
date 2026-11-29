#!/usr/bin/env python3
"""Reel propertips v2 (style appli / texte cinétique) - Laura Alvaro. 1080x1920, 20 s.
Couleurs : orange propertips #E27435 + bleu iad #51B4ED."""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 20.0
OUT = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "propertips_v2.mp4"
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)

ORANGE, ORANGE_L, ORANGE_D = (226, 116, 53), (233, 138, 76), (212, 98, 42)
BLUE, BLUE_D = (81, 180, 237), (28, 120, 196)
INK = (30, 43, 60)
LIGHT = (243, 244, 249)
WHITE = (255, 255, 255)
GREEN = (46, 184, 114)
random.seed(3)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x ** 3
def ease_io(x): return 3 * x * x - 2 * x * x * x
def ease_back(x, s=1.9):
    x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2

TMP = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def tw(txt, f): return TMP.textlength(txt, font=f)

def paste(base, layer, sc, cx, cy, alpha=1.0, rot=0):
    if sc <= 0.01 or alpha <= 0.01: return
    l = layer.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else layer
    if abs(sc - 1) > 0.001:
        l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.BICUBIC)
    if alpha < 1:
        l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

def text_layer(txt, f, col, shadow=None):
    w, h = int(tw(txt, f)) + 24, int(f.size * 1.3)
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.text((10, 12), txt, font=f, fill=shadow)
    d.text((6, 4), txt, font=f, fill=col)
    return im

def grad(c1, c2, diag=True):
    im = Image.new("RGB", (W, H)); px = im.load()
    g = Image.linear_gradient("L").resize((W, H))
    if diag: g = g.rotate(-25, expand=False, fillcolor=255) if False else g
    return Image.composite(Image.new("RGB", (W, H), c2), Image.new("RGB", (W, H), c1), g).convert("RGBA")

# ---------- fonds ----------
bg_light = Image.new("RGBA", (W, H), (*LIGHT, 255))
bg_blue = grad(BLUE, BLUE_D)
bg_orange = grad(ORANGE_L, ORANGE_D)
dots = [(random.uniform(0, W), random.uniform(0, H), random.uniform(4, 10), random.choice([ORANGE, BLUE])) for _ in range(40)]

def floating_dots(im, t, alpha=60):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for x, y, r, c in dots:
        yy = (y - t * 40 * r / 6) % H
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(*c, alpha))
    im.alpha_composite(lay)

# ---------- transitions en bandes diagonales ----------
TR = [2.9, 7.4, 14.9]; TD = 0.8; SK = 400
L = 2 * W + 1900
PSW = (W + 1300) / L
SW = [a + PSW * TD for a in TR]       # instants de changement de scène

def sweep(im, t):
    for a in TR:
        p = (t - a) / TD
        if 0 <= p <= 1:
            lead = -400 + ease_io(p) * L
            d = ImageDraw.Draw(im)
            d.polygon([(lead - W - 1100, 0), (lead - 300, 0), (lead - 300 - SK, H), (lead - W - 1100 - SK, H)], fill=BLUE)
            d.polygon([(lead - 300, 0), (lead, 0), (lead - SK, H), (lead - 300 - SK, H)], fill=ORANGE)

# ---------- SCÈNE 1 : accroche cinétique ----------
f1 = font("InterDisplay-Black.otf", 124)
s1_lines = [text_layer("Tu connais", f1, INK), text_layer("quelqu'un qui", f1, INK), text_layer("veut", f1, INK)]
f_v = font("InterDisplay-Black.otf", 150)
vendre = text_layer("VENDRE ?", f_v, WHITE)
f_small = font("Inter-SemiBold.otf", 46)
s1_sub = text_layer("Une maison, un appart, un terrain…", f_small, BLUE_D)

def house_icon(sz, roof, body, win):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(sz * .5, sz * .06), (sz * .97, sz * .48), (sz * .03, sz * .48)], fill=roof)
    d.rectangle([sz * .14, sz * .45, sz * .86, sz * .95], fill=body)
    d.rectangle([sz * .42, sz * .64, sz * .58, sz * .95], fill=win)
    d.rectangle([sz * .2, sz * .55, sz * .34, sz * .69], fill=win)
    d.rectangle([sz * .66, sz * .55, sz * .8, sz * .69], fill=win)
    return im
houses = [house_icon(150, ORANGE, BLUE, WHITE), house_icon(120, BLUE, ORANGE, WHITE), house_icon(100, ORANGE, INK, WHITE)]

def scene1(im, t):
    floating_dots(im, t)
    ys = [520, 680, 840]
    for i, l in enumerate(s1_lines):
        p = ease_out(prog(t, 0.1 + i * 0.25, 0.45))
        if p > 0: paste(im, l, 1, W / 2, ys[i] + (1 - p) * 80, alpha=p)
    # surligneur orange qui se déroule puis le mot
    ph = ease_out(prog(t, 0.9, 0.4))
    if ph > 0:
        bw, bh = vendre.width + 70, 210
        d = ImageDraw.Draw(im)
        x0 = W / 2 - bw / 2
        d.rounded_rectangle([x0, 1050 - bh / 2, x0 + bw * ph, 1050 + bh / 2], 30, fill=ORANGE)
        pv = ease_back(prog(t, 1.15, 0.4))
        paste(im, vendre, pv, W / 2, 1050, rot=-3 * pv)
    ps = ease_out(prog(t, 1.6, 0.5))
    if ps > 0: paste(im, s1_sub, 1, W / 2, 1250 + (1 - ps) * 40, alpha=ps)
    for i, (hx, hy, dl) in enumerate([(190, 1460, 1.9), (540, 1490, 2.05), (890, 1460, 2.2)]):
        p = ease_back(prog(t, dl, 0.45))
        hop = abs(math.sin(t * 4 + i)) * 18 * p
        paste(im, houses[i], p, hx, hy - hop)

# ---------- SCÈNE 2 : compteur 500 € ----------
f2a = font("InterDisplay-Black.otf", 100)
s2_top1 = text_layer("Recommande-le-moi", font("InterDisplay-Black.otf", 92), WHITE, (0, 40, 90, 90))
s2_top2 = text_layer("et gagne", f2a, WHITE, (0, 40, 90, 90))
f_num = font("InterDisplay-Black.otf", 270)
f_moy = font("Inter-Bold.otf", 52)
s2_moy = text_layer("en moyenne", f_moy, WHITE)
f_pill = font("Inter-ExtraBold.otf", 46)
def pill(txt, f, fg, bgc, h=100, pad=50):
    w = int(tw(txt, f)) + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bgc)
    d.text((pad, (h - f.size) / 2 - 6), txt, font=f, fill=fg)
    return im
s2_pill = pill("si la vente aboutit", f_pill, ORANGE_D, WHITE)
confetti = [dict(a=random.uniform(0, 6.28), v=random.uniform(500, 1300), c=random.choice([ORANGE, WHITE, (255, 214, 120), BLUE_D]),
                 s=random.uniform(14, 28), r=random.uniform(-8, 8)) for _ in range(80)]
BURST = 5.25

def scene2(im, t):
    d = ImageDraw.Draw(im)
    # grand disque orange qui respire
    r = 560 + 20 * math.sin(t * 2)
    d.ellipse([W / 2 - r, 900 - r, W / 2 + r, 900 + r], fill=(*ORANGE, 255))
    r2 = r - 70
    d.ellipse([W / 2 - r2, 900 - r2, W / 2 + r2, 900 + r2], outline=(255, 255, 255, 90), width=6)
    p = ease_back(prog(t, SW[0] + 0.05, 0.45)); paste(im, s2_top1, p, W / 2, 420)
    p = ease_back(prog(t, SW[0] + 0.25, 0.45)); paste(im, s2_top2, p, W / 2, 540)
    pm = ease_out(prog(t, 3.9, 0.4)); paste(im, s2_moy, 1, W / 2, 700, alpha=pm)
    pc = prog(t, 4.0, 1.25)
    if pc > 0:
        val = int(round(ease_out(pc) * 500 / 10) * 10)
        num = text_layer(f"{val} €", f_num, WHITE, (120, 50, 10, 110))
        sc = 1 + 0.12 * math.exp(-8 * max(0, t - BURST)) * math.sin(max(0, t - BURST) * 18) if t > BURST else 1
        paste(im, num, sc, W / 2, 900)
    pp = ease_back(prog(t, 5.5, 0.45)); paste(im, s2_pill, pp, W / 2, 1115)
    # confettis
    dt = t - BURST
    if 0 < dt < 2.2:
        d = ImageDraw.Draw(im)
        for c in confetti:
            x = W / 2 + math.cos(c["a"]) * c["v"] * dt
            y = 900 + math.sin(c["a"]) * c["v"] * dt + 900 * dt * dt
            s = c["s"]; ang = c["r"] * dt
            pts = [(x + s * math.cos(ang + k * math.pi / 2 + .5) * (1 if k % 2 else .5),
                    y + s * math.sin(ang + k * math.pi / 2 + .5) * (1 if k % 2 else .5)) for k in range(4)]
            d.polygon(pts, fill=(*c["c"], 255))

# ---------- SCÈNE 3 : le téléphone ----------
PW, PH = 560, 1080
PX, PY = (W - PW) // 2, 520
PS = 1.15  # échelle d'affichage du téléphone
SX, SY, SWD, SHT = 26, 26, PW - 52, PH - 52   # écran dans le cadre
f_step = font("Inter-ExtraBold.otf", 50)
f_stepn = font("InterDisplay-Black.otf", 54)
def step_pill(n, txt):
    w = int(tw(txt, f_step)) + 170
    im = Image.new("RGBA", (w, 110), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 109], 55, fill=INK)
    d.ellipse([14, 14, 96, 96], fill=ORANGE)
    d.text((55 - tw(n, f_stepn) / 2, 20), n, font=f_stepn, fill=WHITE)
    d.text((120, 22), txt, font=f_step, fill=WHITE)
    return im
step_pills = [step_pill("1", "Télécharge propertips"), step_pill("2", "Crée ton compte"), step_pill("3", "Rattache-toi à moi")]
STEP_T = [SW[1] + 0.1, 10.5, 12.6]
f_eyebrow = font("Inter-Bold.otf", 44)
eyebrow = text_layer("C'est simple :", f_eyebrow, ORANGE_D)

fA = font("Inter-ExtraBold.otf", 46); fB = font("Inter-Medium.otf", 32); fC = font("Inter-Bold.otf", 38)
fField = font("Inter-SemiBold.otf", 44); fLab = font("Inter-Medium.otf", 30)

def screen1(t):
    s = Image.new("RGBA", (SWD, SHT), (*WHITE, 255)); d = ImageDraw.Draw(s)
    d.text((40, 80), "Rechercher", font=fB, fill=(150, 160, 175))
    d.rounded_rectangle([30, 130, SWD - 30, 200], 20, fill=(240, 241, 245))
    d.text((60, 145), "propertips", font=fB, fill=INK)
    # icône app (maison orange, pas le logo officiel)
    d.rounded_rectangle([40, 270, 220, 450], 40, fill=ORANGE)
    s.alpha_composite(house_icon(120, WHITE, WHITE, ORANGE), (70, 295))
    d.text((245, 290), "propertips", font=fA, fill=INK)
    d.text((245, 350), "Immobilier", font=fB, fill=(130, 140, 155))
    # bouton Obtenir -> chargement -> Ouvrir
    tap = 9.2
    bx0, by0, bx1, by1 = 245, 400, 445, 460
    if t < tap:
        d.rounded_rectangle([bx0, by0, bx1, by1], 30, fill=BLUE_D)
        d.text((bx0 + 100 - tw("Obtenir", fC) / 2, by0 + 8), "Obtenir", font=fC, fill=WHITE)
    elif t < tap + 0.9:
        c = (bx0 + 100, by0 + 30); r = 26; p = (t - tap) / 0.9
        d.ellipse([c[0] - r, c[1] - r, c[0] + r, c[1] + r], outline=(220, 224, 232), width=7)
        d.arc([c[0] - r, c[1] - r, c[0] + r, c[1] + r], -90, -90 + 360 * p, fill=BLUE_D, width=7)
    else:
        d.rounded_rectangle([bx0, by0, bx1, by1], 30, fill=ORANGE)
        d.text((bx0 + 100 - tw("Ouvrir", fC) / 2, by0 + 8), "Ouvrir", font=fC, fill=WHITE)
    for i in range(3):
        y = 540 + i * 150
        d.rounded_rectangle([40, y, SWD - 40, y + 120], 24, fill=(246, 247, 250))
        d.rounded_rectangle([60, y + 25, 130, y + 95], 18, fill=[(255, 226, 205), (210, 236, 252), (255, 226, 205)][i])
        d.rounded_rectangle([150, y + 35, 150 + [260, 200, 300][i], y + 55], 10, fill=(225, 228, 235))
        d.rounded_rectangle([150, y + 70, 150 + [180, 240, 150][i], y + 86], 8, fill=(236, 238, 243))
    return s, ((bx0 + bx1) / 2, (by0 + by1) / 2), tap

def screen2(t):
    s = Image.new("RGBA", (SWD, SHT), (*LIGHT, 255)); d = ImageDraw.Draw(s)
    hdr = grad(ORANGE_L, ORANGE_D).resize((SWD, 420))
    s.alpha_composite(hdr, (0, 0))
    d.rounded_rectangle([SWD / 2 - 70, 90, SWD / 2 + 70, 230], 36, fill=WHITE)
    s.alpha_composite(house_icon(100, ORANGE, ORANGE, WHITE), (int(SWD / 2 - 50), 108))
    d.text((SWD / 2 - tw("Bienvenue !", fA) / 2, 270), "Bienvenue !", font=fA, fill=WHITE)
    d.text((SWD / 2 - tw("Recommande, gagne.", fB) / 2, 340), "Recommande, gagne.", font=fB, fill=(255, 235, 220))
    d.rounded_rectangle([40, 560, SWD - 40, 660], 50, outline=INK, width=4)
    d.text((SWD / 2 - tw("Se connecter", fC) / 2, 588), "Se connecter", font=fC, fill=INK)
    tap = 11.5
    pr = 1 - 0.06 * math.exp(-((t - tap) * 8) ** 2)
    bw = (SWD - 80) * pr; bh = 100 * pr; cx, cy = SWD / 2, 760
    d.rounded_rectangle([cx - bw / 2, cy - bh / 2, cx + bw / 2, cy + bh / 2], 50, fill=ORANGE)
    d.text((cx - tw("Créer mon compte", fC) / 2, cy - 24), "Créer mon compte", font=fC, fill=WHITE)
    return s, (cx, cy), tap

def screen3(t):
    s = Image.new("RGBA", (SWD, SHT), (*WHITE, 255)); d = ImageDraw.Draw(s)
    d.text((40, 90), "Créer mon compte", font=fA, fill=INK)
    d.rounded_rectangle([40, 160, 160, 168], 4, fill=ORANGE)
    def field(y, label, val, start, speed, active_until):
        d.text((40, y), label, font=fLab, fill=(120, 130, 145))
        n = int(clamp((t - start) / speed) * len(val)) if t > start else 0
        on = start - 0.3 < t < active_until
        d.rounded_rectangle([40, y + 45, SWD - 40, y + 145], 22, fill=(246, 247, 250),
                            outline=ORANGE if on else (225, 228, 235), width=4)
        txt = val[:n]
        d.text((70, y + 70), txt, font=fField, fill=INK)
        if on and int(t * 3) % 2 == 0:
            x = 70 + tw(txt, fField) + 4
            d.rectangle([x, y + 72, x + 4, y + 124], fill=ORANGE)
    field(260, "ID de ton parrain / ta marraine", "1203353", 13.0, 0.9, 14.0)
    field(470, "Son prénom", "Laura", 14.15, 0.55, 14.9)
    if t > 14.75:
        p = ease_back(prog(t, 14.75, 0.35))
        box = Image.new("RGBA", (SWD - 80, 110), (0, 0, 0, 0)); bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([0, 0, SWD - 81, 109], 30, fill=(225, 246, 235))
        bd.ellipse([22, 22, 88, 88], fill=GREEN)
        bd.line([(38, 56), (51, 69), (73, 42)], fill=WHITE, width=8, joint="curve")
        bd.text((110, 30), "Rattaché à Laura", font=fC, fill=(20, 110, 65))
        paste(s, box, p, SWD / 2, 760)
    else:
        d.rounded_rectangle([40, 705, SWD - 40, 815], 55, fill=(235, 237, 242))
        d.text((SWD / 2 - tw("Valider", fC) / 2, 735), "Valider", font=fC, fill=(160, 168, 180))
    return s, None, None

phone_frame = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
ImageDraw.Draw(phone_frame).rounded_rectangle([0, 0, PW - 1, PH - 1], 80, fill=INK)
screen_mask = Image.new("L", (SWD, SHT), 0)
ImageDraw.Draw(screen_mask).rounded_rectangle([0, 0, SWD - 1, SHT - 1], 58, fill=255)
shadow = Image.new("RGBA", (PW + 200, PH + 200), (0, 0, 0, 0))
ImageDraw.Draw(shadow).rounded_rectangle([100, 120, PW + 100, PH + 120], 80, fill=(30, 43, 60, 90))
shadow = shadow.filter(ImageFilter.GaussianBlur(40))

def scene3(im, t):
    floating_dots(im, t, 45)
    pe = ease_out(prog(t, SW[1], 0.4)); paste(im, eyebrow, 1, W / 2, 290, alpha=pe)
    # pastille d'étape
    k = 0 if t < STEP_T[1] else (1 if t < STEP_T[2] else 2)
    p = ease_back(prog(t, STEP_T[k], 0.45))
    paste(im, step_pills[k], p, W / 2, 400)
    # téléphone
    pp = ease_out(prog(t, SW[1] + 0.05, 0.6))
    dy = (1 - pp) * 900
    ph = Image.new("RGBA", (PW, PH), (0, 0, 0, 0)); ph.alpha_composite(phone_frame)
    screens = [screen1, screen2, screen3]
    cur, tap_xy, tap_t = screens[k](t)
    # glissement horizontal entre écrans
    if k > 0 and t < STEP_T[k] + 0.4:
        q = ease_io(prog(t, STEP_T[k], 0.4))
        prev, _, _ = screens[k - 1](t)
        comp = Image.new("RGBA", (SWD, SHT), (0, 0, 0, 0))
        comp.alpha_composite(prev, (int(-q * SWD), 0)); comp.alpha_composite(cur, (int((1 - q) * SWD), 0))
        cur = comp
    scr = Image.new("RGBA", (SWD, SHT), (0, 0, 0, 0)); scr.paste(cur, (0, 0), screen_mask)
    ph.alpha_composite(scr, (SX, SY))
    d = ImageDraw.Draw(ph)
    d.rounded_rectangle([PW / 2 - 80, SY + 14, PW / 2 + 80, SY + 50], 18, fill=INK)  # encoche
    # doigt (cercle de tap)
    if tap_xy and tap_t - 0.6 < t < tap_t + 0.5:
        a = 1 - abs(t - tap_t) / 0.6 if t < tap_t else 1 - (t - tap_t) / 0.5
        r = 44 - 10 * math.exp(-((t - tap_t) * 8) ** 2)
        x, y = SX + tap_xy[0], SY + tap_xy[1]
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(150 * a)), outline=(30, 43, 60, int(120 * a)), width=4)
    big = Image.new("RGBA", shadow.size, (0, 0, 0, 0)); big.alpha_composite(shadow); big.alpha_composite(ph, (100, 100))
    paste(im, big, PS, W / 2, 490 + PH * PS / 2 + dy)

# ---------- SCÈNE 4 : Laura + carte ----------
laura = Image.open("laura_cut2.png").convert("RGBA"); laura = laura.crop(laura.getbbox())
LH = 1150
laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)
LX, LY = W - laura.width + 140, H - LH + 10
f4 = font("InterDisplay-Black.otf", 92)
s4_t1 = text_layer("Tu recommandes,", f4, WHITE, (0, 40, 90, 90))
s4_t2 = text_layer("je m'occupe du reste.", font("InterDisplay-Black.otf", 80), WHITE, (0, 40, 90, 90))
CW, CH = 560, 600
card = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
dc.rounded_rectangle([0, 0, CW - 1, CH - 1], 44, fill=WHITE)
hdr = grad(ORANGE_L, ORANGE_D).resize((CW, 270))
m = Image.new("L", (CW, 270), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, CW - 1, 330], 44, fill=255)
card.paste(hdr, (0, 0), m); dc = ImageDraw.Draw(card)
def ctext(y, txt, f, col):
    dc.text(((CW - tw(txt, f)) / 2, y), txt, font=f, fill=col)
ctext(24, "Mon ID propertips", font("Inter-ExtraBold.otf", 40), WHITE)
ctext(76, "1203353", font("InterDisplay-Black.otf", 104), WHITE)
ctext(200, "Prénom : Laura", font("Inter-Bold.otf", 42), WHITE)
ctext(296, "Écris « PROPERTIPS »", font("Inter-ExtraBold.otf", 40), INK)
ctext(346, "en commentaire", font("Inter-ExtraBold.otf", 40), INK)
ctext(420, "ou appelle-moi", font("Inter-Medium.otf", 30), (110, 120, 135))
ctext(458, "07 50 40 80 37", font("Inter-ExtraBold.otf", 52), BLUE_D)
ctext(536, "@laura.alvaro.iadfrance", font("Inter-Medium.otf", 30), (110, 120, 135))

def scene4(im, t):
    d = ImageDraw.Draw(im)
    # grande forme orange en bas à gauche
    pr = ease_out(prog(t, SW[2], 0.6))
    d.polygon([(0, H), (0, H - 900 * pr), (900 * pr, H)], fill=ORANGE)
    floating_dots(im, t, 35)
    p = ease_back(prog(t, SW[2] + 0.05, 0.45)); paste(im, s4_t1, p, W / 2, 330)
    p = ease_back(prog(t, SW[2] + 0.3, 0.45)); paste(im, s4_t2, p, W / 2, 445)
    pl = ease_out(prog(t, SW[2] + 0.2, 0.8))
    if pl > 0:
        halo = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
        ImageDraw.Draw(halo).ellipse([90, 90, 810, 810], fill=(255, 255, 255, int(200 * pl)))
        im.alpha_composite(halo.filter(ImageFilter.GaussianBlur(50)), (int(LX + laura.width / 2 - 450), int(LY - 20 + (1 - pl) * 600)))
        im.alpha_composite(laura, (LX, int(LY + (1 - pl) * 700)))
    pc = ease_back(prog(t, SW[2] + 0.7, 0.55))
    if pc > 0: paste(im, card, pc, 36 + CW / 2, 1210, rot=3 * (1 - pc))

def frame(t):
    if t < SW[0]:   im = bg_light.copy(); scene1(im, t)
    elif t < SW[1]: im = bg_blue.copy(); scene2(im, t)
    elif t < SW[2]: im = bg_light.copy(); scene3(im, t)
    else:           im = bg_blue.copy(); scene4(im, t)
    sweep(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if "--png" in sys.argv:
        for tt in [float(x) for x in sys.argv[2:]]: frame(tt).save(f"pv_{tt}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        f = frame(i / FPS)
        if i == n - 1: f.save("propertips_v2_cover.png")
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT)
