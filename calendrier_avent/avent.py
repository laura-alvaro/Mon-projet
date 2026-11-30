#!/usr/bin/env python3
"""Calendrier de l'avent de l'immobilier - Laura Alvaro (iad). Modèle FIXE pour les 24 jours.

Usage : python3 avent.py jours/jour01.json [--png t1 t2 ...]
Produit : sorties/jourXX_reel.mp4 + sorties/jourXX_couverture.png

JSON :
  {"jour": 1, "type": "conseil" | "question" | "bien",
   "titre": "Texte principal (gros)",
   "texte": ["ligne ou phrase 1", "phrase 2"],          # conseil / question
   "cta": "Répondez en commentaire",                    # optionnel
   "couverture": "Titre court pour la couverture",      # optionnel (sinon titre)
   # type bien :
   "photos": ["photos/x.jpg", ...], "bien": {"type": "Maison 5 pièces", "ville": "...", "prix": "289 000 €",
                                               "details": "120 m² · 4 chambres · terrain 600 m²"}}
Charte : ../CHARTE_IAD.md (bleu iad, corail, blanc) + touches de Noël (or, vert sapin, paillettes légères).
"""
import json, math, os, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
W, H, FPS, DUR = 1080, 1920, 30, 15.0
I = "/usr/share/fonts/opentype/inter/"; LS = "/usr/share/fonts/truetype/liberation/"
def font(n, s): return ImageFont.truetype(I + n, s)
def serif(s): return ImageFont.truetype(LS + "LiberationSerif-BoldItalic.ttf", s)

BLUE, BLUE_D, BLUE_DD = (109, 178, 237), (89, 154, 220), (46, 100, 172)
CORAL, WHITE, INK = (224, 115, 95), (255, 255, 255), (38, 78, 128)
GOLD, GOLD_L, GREEN = (240, 196, 92), (255, 228, 150), (47, 143, 107)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x ** 3
def ease_io(x): return 3 * x * x - 2 * x ** 3
def ease_back(x, s=1.7):
    x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
TMP = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def tw(s, f): return TMP.textlength(s, font=f)
def wrap(s, f, maxw):
    out, cur = [], ""
    for w in s.split():
        t = (cur + " " + w).strip()
        if tw(t, f) <= maxw: cur = t
        else: out.append(cur); cur = w
    return out + [cur]

def atext(im, xy, s, f, col, a=1.0, shadow=True):
    if a <= .01: return
    w, h = int(tw(s, f)) + 30, int(f.size * 1.4)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if shadow: d.text((5, 8), s, font=f, fill=(15, 50, 100, 90))
    d.text((2, 2), s, font=f, fill=(*col[:3], 255))
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lay, (int(xy[0]), int(xy[1])))
def ctext(im, y, s, f, col, a=1.0, shadow=True, cx=W / 2):
    atext(im, (cx - tw(s, f) / 2 - 2, y), s, f, col, a, shadow)

def star(d, cx, cy, r, fill):
    pts = [(cx + (r if i % 2 == 0 else r * .3) * math.cos(i * math.pi / 4 - math.pi / 2),
            cy + (r if i % 2 == 0 else r * .3) * math.sin(i * math.pi / 4 - math.pi / 2)) for i in range(8)]
    d.polygon(pts, fill=fill)

# ---------- fond commun : bleu iad + paillettes dorées discrètes + neige légère ----------
g = Image.linear_gradient("L").resize((W, H))
BG = Image.composite(Image.new("RGB", (W, H), BLUE_D), Image.new("RGB", (W, H), BLUE), g).convert("RGBA")
_v = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(_v).ellipse([-300, 300, W + 300, 1500], fill=(255, 255, 255, 45))
BG.alpha_composite(_v.filter(ImageFilter.GaussianBlur(180)))
rnd = random.Random(2026)
GLITTER = [(rnd.uniform(20, W - 20), rnd.uniform(20, H - 20), rnd.uniform(6, 16), rnd.uniform(0, 6.28), rnd.uniform(1.5, 3)) for _ in range(26)]
SNOW = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(2.5, 5.5), rnd.uniform(30, 80)) for _ in range(40)]

def background(t):
    im = BG.copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, v in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 150))
    for x, y, r, ph, f in GLITTER:
        k = max(0, math.sin(t * f + ph))
        if k > .1: star(d, x, y, r * k, (*GOLD_L, int(220 * k)))
    return im

# ---------- fonds variés pour l'écran du contenu et l'écran de fin (le calendrier, lui, ne change pas) ----------
def _grad(c1, c2, diag=False):
    g_ = Image.linear_gradient("L").resize((W, H))
    if diag: g_ = g_.rotate(-30, resample=Image.BICUBIC, expand=False, fillcolor=128)
    return Image.composite(Image.new("RGB", (W, H), c2), Image.new("RGB", (W, H), c1), g_).convert("RGBA")
def _soft(im, shapes, blur):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for kind, box, col in shapes: getattr(d, kind)(box, fill=col)
    im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur))); return im
def _theme_bgs():
    out = {}
    out["ciel"] = BG.copy()
    nuit = _grad((44, 92, 160), (18, 42, 88)); out["nuit"] = _soft(nuit, [("ellipse", [-200, 500, W + 200, 1400], (109, 178, 237, 70))], 160)
    cor = _grad((236, 136, 112), (200, 92, 74)); out["corail"] = _soft(cor, [("ellipse", [-300, 400, W + 300, 1400], (255, 255, 255, 40))], 170)
    dia = BG.copy(); d = ImageDraw.Draw(dia)
    d.polygon([(0, 1740), (W, 1590), (W, H), (0, H)], fill=(52, 112, 186)); d.line([(0, 1740), (W, 1590)], fill=GOLD, width=8)
    d.polygon([(0, 0), (W, 0), (W, 110), (0, 215)], fill=(52, 112, 186)); d.line([(0, 215), (W, 110)], fill=GOLD, width=8)
    out["diagonale"] = dia
    hal = BG.copy()
    out["halo"] = _soft(hal, [("ellipse", [-160, 140, 300, 600], (255, 228, 150, 70)), ("ellipse", [780, 1380, 1240, 1840], (255, 228, 150, 70)),
                              ("ellipse", [820, 260, 1160, 600], (255, 255, 255, 55)), ("ellipse", [-100, 1380, 260, 1740], (255, 255, 255, 50)),
                              ("ellipse", [880, 900, 1060, 1080], (255, 228, 150, 60)), ("ellipse", [30, 820, 170, 960], (255, 255, 255, 50))], 22)
    ray = BG.copy(); lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for k in range(18):
        a0 = k * math.pi * 2 / 18; a1 = a0 + math.pi / 30
        d.polygon([(W / 2, 260), (W / 2 + 2600 * math.cos(a0), 260 + 2600 * math.sin(a0)), (W / 2 + 2600 * math.cos(a1), 260 + 2600 * math.sin(a1))], fill=(255, 255, 255, 26))
    ray.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3))); out["rayons"] = ray
    return out
THEME_ORDER = ["ciel", "nuit", "corail", "diagonale", "halo", "rayons"]
THEME_BG = _theme_bgs()
THEME = "ciel"
ACC = CORAL                      # couleur d'accent (pastilles, numéros, badge) : bleu foncé sur fond corail
def set_theme(day, name=None):
    global THEME, ACC
    THEME = name or THEME_ORDER[(max(day, 1) - 1) % len(THEME_ORDER)]
    ACC = BLUE_DD if THEME == "corail" else CORAL

def tbackground(t):
    """Fond de l'écran contenu / fin selon le thème de la case."""
    im = THEME_BG[THEME].copy(); d = ImageDraw.Draw(im, "RGBA")
    for x, y, r, v in SNOW:
        yy = (y + v * t) % H; d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 140))
    n = 40 if THEME == "nuit" else 26
    for x, y, r, ph, f in (GLITTER + GLITTER2)[:n]:
        k = max(0, math.sin(t * f + ph))
        if k > .1: star(d, x, y, r * k, (*GOLD_L, int(220 * k)))
    return im
GLITTER2 = [(rnd.uniform(20, W - 20), rnd.uniform(20, H - 20), rnd.uniform(5, 12), rnd.uniform(0, 6.28), rnd.uniform(1.5, 3)) for _ in range(14)]

f_logo, f_logo2 = font("InterDisplay-Black.otf", 72), font("Inter-Bold.otf", 19)
LOGO = Image.new("RGBA", (230, 120), (0, 0, 0, 0)); _l = ImageDraw.Draw(LOGO)
_l.text((0, -6), "iad", font=f_logo, fill=WHITE); _l.text((3, 82), "IMMOBILIER", font=f_logo2, fill=WHITE)

# ---------- le calendrier (toujours le même) ----------
COLS, ROWS = 4, 6
DW, DH, GAP = 210, 142, 20
GX0 = (W - (COLS * DW + (COLS - 1) * GAP)) // 2
GY0 = 620
ORDER = list(range(1, 25)); random.Random(24).shuffle(ORDER)      # numéros dispersés, comme un vrai calendrier
PALETTE = [BLUE_DD, CORAL, WHITE, BLUE_DD, GREEN, CORAL, WHITE, BLUE_DD]
def door_rect(n, s=1):
    k = ORDER.index(n); c, r = k % COLS, k // COLS
    x, y = GX0 + c * (DW + GAP), GY0 + r * (DH + GAP)
    return (x * s, y * s, (x + DW) * s, (y + DH) * s)
def door_color(n): return PALETTE[(ORDER.index(n) * 5 + n) % len(PALETTE)]

f_num = font("InterDisplay-Black.otf", 84)
f_t1, f_t2 = font("InterDisplay-Black.otf", 74), serif(84)

def draw_door(d, n, s, state="closed", glow=0.0):
    x0, y0, x1, y1 = door_rect(n, s); col = door_color(n)
    fN = font("InterDisplay-Black.otf", int(84 * s))
    if state == "open":                                               # case déjà ouverte
        d.rounded_rectangle([x0, y0, x1, y1], 18 * s, fill=(28, 66, 120))
        star(d, (x0 + x1) / 2, (y0 + y1) / 2, 34 * s, GOLD)
        d.rounded_rectangle([x0, y0, x0 + 22 * s, y1], 8 * s, fill=col)   # porte rabattue
        return
    d.rounded_rectangle([x0, y0, x1, y1], 18 * s, fill=col)
    d.rounded_rectangle([x0 + 7 * s, y0 + 7 * s, x1 - 7 * s, y1 - 7 * s], 13 * s,
                        outline=(255, 255, 255, 120) if col != WHITE else (*BLUE_D, 140), width=int(3 * s))
    num = str(n); tc = BLUE_DD if col == WHITE else WHITE
    d.text(((x0 + x1) / 2 - TMP.textlength(num, font=fN) / 2, (y0 + y1) / 2 - fN.size * .62), num, font=fN, fill=tc)
    if n % 3 == 0: star(d, x1 - 26 * s, y0 + 26 * s, 12 * s, GOLD)

def calendar_layer(day, s=1, today_closed=True):
    """Calendrier complet à l'échelle s (s=2 pour les zooms nets). Cases < day ouvertes."""
    im = Image.new("RGBA", (W * s, H * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    # cadre doré fin autour de la grille
    gx1 = GX0 + COLS * DW + (COLS - 1) * GAP; gy1 = GY0 + ROWS * DH + (ROWS - 1) * GAP
    d.rounded_rectangle([(GX0 - 30) * s, (GY0 - 30) * s, (gx1 + 30) * s, (gy1 + 30) * s], 34 * s,
                        fill=(255, 255, 255, 38), outline=(*GOLD, 255), width=int(4 * s))
    for n in range(1, 25):
        if n == day and not today_closed: continue
        draw_door(d, n, s, "open" if n < day else "closed")
    return im

def title_block(im, a=1.0):
    im.alpha_composite(LOGO, (80, 250)) if a >= 1 else None
    ctext(im, 380, "LE CALENDRIER DE L'AVENT", font("InterDisplay-Black.otf", 70), WHITE, a)
    ctext(im, 462, "de l'immobilier", serif(84), GOLD_L, a)

# ---------- ouverture de la case ----------
def door_open_anim(d, day, s, p, t):
    """p : 0 fermé -> 1 grand ouvert (charnière à gauche, perspective)."""
    x0, y0, x1, y1 = door_rect(day, s); col = door_color(day); w = x1 - x0
    # intérieur lumineux doré
    d.rounded_rectangle([x0, y0, x1, y1], 18 * s, fill=(255, 214, 120))
    for k in range(14):                                               # lumière dorée douce
        r = k * 4.5 * s; c = (255, min(255, 214 + k * 3), min(250, 120 + k * 9))
        d.rounded_rectangle([x0 + r, y0 + r * .62, x1 - r, y1 - r * .62], 14 * s, fill=c)
    ang = p * math.radians(105)
    c, sn = math.cos(ang), math.sin(ang)
    far = x0 + w * c; bulge = 22 * s * sn
    if c > -0.98:
        pts = [(x0, y0), (far, y0 - bulge), (far, y1 + bulge), (x0, y1)]
        shade = tuple(int(v * (0.75 + 0.25 * abs(c))) for v in (col if c > 0 else (28, 66, 120)))
        d.polygon(pts, fill=shade)
        if c > .25:
            fN = font("InterDisplay-Black.otf", int(84 * s))
            num = str(day); tc = BLUE_DD if col == WHITE else WHITE
            # chiffre écrasé avec la porte
            numl = Image.new("RGBA", (int(w), int(y1 - y0)), (0, 0, 0, 0))
            ImageDraw.Draw(numl).text((w / 2 - TMP.textlength(num, font=fN) / 2, (y1 - y0) / 2 - fN.size * .62), num, font=fN, fill=tc)
            return numl.resize((max(1, int(w * c)), int(y1 - y0))), (x0, y0)
    return None, None

def calendar_scene(t, day):
    """0-1 s : calendrier ; 1-2,2 s : zoom sur la case ; 2,2-3,1 s : la case s'ouvre."""
    S2 = 2
    im = background(t)
    a_in = ease_out(prog(t, 0, .5))
    zp = ease_io(prog(t, 1.0, 1.2)); z = 1 + 1.25 * zp
    cal = calendar_layer(day, S2, today_closed=False)
    d = ImageDraw.Draw(cal, "RGBA")
    po = ease_io(prog(t, 2.2, .8))
    # halo doré qui pulse autour de la case du jour
    x0, y0, x1, y1 = door_rect(day, S2)
    pulse = .5 + .5 * math.sin(t * 6)
    glow = Image.new("RGBA", cal.size, (0, 0, 0, 0))
    ImageDraw.Draw(glow).rounded_rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 26], 40, fill=(*GOLD_L, int(130 + 90 * pulse)))
    cal.alpha_composite(glow.filter(ImageFilter.GaussianBlur(22)))
    if po <= 0:
        draw_door(d, day, S2, "closed")
    else:
        numl, pos = door_open_anim(d, day, S2, po, t)
        if numl: cal.alpha_composite(numl, (int(pos[0]), int(pos[1])))
        # paillettes qui jaillissent de la case
        rr = random.Random(day)
        for k in range(26):
            a = rr.uniform(0, 6.28); v = rr.uniform(120, 420) * S2; q = po
            px = (x0 + x1) / 2 + math.cos(a) * v * q; py = (y0 + y1) / 2 + math.sin(a) * v * q - 60 * q * S2
            star(d, px, py, rr.uniform(8, 18) * S2 * (1 - q * .5), (*GOLD_L, int(255 * (1 - q * .6))))
    # caméra : zoom centré sur la case
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    fx = W * S2 / 2 + (cx - W * S2 / 2) * zp; fy = H * S2 / 2 + (cy - H * S2 / 2) * zp
    cw, ch = W * S2 / z, H * S2 / z
    box = (int(fx - cw / 2), int(fy - ch / 2), int(fx + cw / 2), int(fy + ch / 2))
    view = cal.crop(box).resize((W, H), Image.BICUBIC)
    # le titre part avec le zoom
    if a_in < 1: view.putalpha(view.getchannel("A").point(lambda v: int(v * a_in)))
    im.alpha_composite(view)
    ta = a_in * (1 - ease_out(prog(t, 1.0, .5)))
    if ta > 0:
        ctext(im, 380 - zp * 200, "LE CALENDRIER DE L'AVENT", font("InterDisplay-Black.otf", 70), WHITE, ta)
        ctext(im, 462 - zp * 200, "de l'immobilier", serif(84), GOLD_L, ta)
    im.alpha_composite(LOGO, (80, 250))
    return im

def launch_scene(t, day=0):
    """Lancement : les cases apparaissent en vague, reflet doré sur tout le calendrier, rien ne s'ouvre."""
    im = background(t)
    a = ease_out(prog(t, 0, .4))
    title_a = a
    ctext(im, 380 + (1 - a) * 40, "LE CALENDRIER DE L'AVENT", font("InterDisplay-Black.otf", 70), WHITE, title_a)
    ctext(im, 462 + (1 - a) * 40, "de l'immobilier", serif(84), GOLD_L, ease_out(prog(t, .2, .4)))
    im.alpha_composite(LOGO, (80, 250))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay, "RGBA")
    gx1 = GX0 + COLS * DW + (COLS - 1) * GAP; gy1 = GY0 + ROWS * DH + (ROWS - 1) * GAP
    fa = ease_out(prog(t, .2, .4))
    d.rounded_rectangle([GX0 - 30, GY0 - 30, gx1 + 30, gy1 + 30], 34, fill=(255, 255, 255, int(38 * fa)), outline=(*GOLD, int(255 * fa)), width=4)
    im.alpha_composite(lay)
    for k in range(24):                                  # vague d'apparition (ordre de la grille)
        n = ORDER[k]; c, r = k % COLS, k // COLS
        p = ease_back(prog(t, .35 + (c + r) * .09, .4), 2.0)
        if p <= 0: continue
        x0, y0, x1, y1 = door_rect(n)
        # dessine la case dans un petit calque recentré
        tmp = Image.new("RGBA", (W, H), (0, 0, 0, 0)); draw_door(ImageDraw.Draw(tmp, "RGBA"), n, 1, "closed")
        piece = tmp.crop((int(x0) - 20, int(y0) - 20, int(x1) + 20, int(y1) + 20))
        piece = piece.resize((max(1, int(piece.width * p)), max(1, int(piece.height * p))), Image.BICUBIC)
        im.alpha_composite(piece, (int((x0 + x1) / 2 - piece.width / 2), int((y0 + y1) / 2 - piece.height / 2)))
    # reflet doré qui balaie le calendrier
    ps = prog(t, 2.05, .8)
    if 0 < ps < 1:
        sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        x = -400 + ps * (W + 800)
        ds.polygon([(x, GY0 - 40), (x + 160, GY0 - 40), (x - 240, gy1 + 40), (x - 400, gy1 + 40)], fill=(*GOLD_L, 110))
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).rounded_rectangle([GX0 - 30, GY0 - 30, gx1 + 30, gy1 + 30], 34, fill=255)
        sh.putalpha(Image.composite(sh.filter(ImageFilter.GaussianBlur(10)).getchannel("A"), Image.new("L", (W, H), 0), m))
        im.alpha_composite(sh)
    return im

# ---------- contenu du jour ----------
LABELS = {"lancement": "C'EST PARTI !", "devinette": "LA DEVINETTE DU JOUR", "vraifaux": "VRAI OU FAUX ?", "conseil": "LE CONSEIL DU JOUR", "question": "LA QUESTION DU JOUR", "bien": "LE BIEN DU JOUR"}

def badge(day, sc=1.0):
    s = 170; im = Image.new("RGBA", (s + 40, s + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([20, 20, s + 20, s + 20], 34, fill=ACC, outline=GOLD, width=6)
    if day == 0:
        star(d, 20 + s / 2, 20 + s / 2, 62, WHITE)
    else:
        f = font("InterDisplay-Black.otf", 104 if day < 10 else 88); num = str(day)
        d.text((20 + s / 2 - TMP.textlength(num, font=f) / 2, 20 + s / 2 - f.size * .62), num, font=f, fill=WHITE)
    star(d, s + 4, 36, 22, GOLD_L)
    return im

def content_scene(t, cfg, t0):
    lt = t - t0; im = tbackground(t); day = cfg["jour"]
    im.alpha_composite(LOGO, (80, 250))
    b = ease_back(prog(lt, .05, .5))
    if b > 0:
        bd = badge(day); bd = bd.resize((int(bd.width * b * 1.15), int(bd.height * b * 1.15)), Image.BICUBIC)
        im.alpha_composite(bd, (int(W / 2 - bd.width / 2), int(470 - bd.height / 2)))
    ctext(im, 600, (f"JOUR {day}  ·  " if day else "") + LABELS[cfg["type"]], font("Inter-ExtraBold.otf", 40), GOLD_L, ease_out(prog(lt, .3, .4)))
    if cfg["type"] == "bien":
        return bien_scene(im, lt, cfg)
    if cfg.get("liste"):
        return liste_scene(im, lt, cfg)
    if cfg["type"] == "vraifaux":
        return vraifaux_scene(im, lt, cfg)
    if cfg["type"] == "devinette":
        return devinette_scene(im, lt, cfg, t)
    # titre (gros) puis texte, révélés ligne par ligne, bloc centré verticalement
    # taille automatique : le bloc doit tenir entre y=680 et y=1540 (zones sûres story/réel)
    for k_ in range(12):
        sT, sX = 104 - k_ * 6, 58 - k_ * 2.5
        fT = font("InterDisplay-Black.otf", int(sT)); fX = font("Inter-SemiBold.otf", int(sX))
        LT, LX_ = int(sT * 1.16), int(sX * 1.35)
        tl = wrap(cfg["titre"], fT, 950)
        paras = [wrap(p_, fX, 940) for p_ in cfg.get("texte", [])]
        hh = len(tl) * LT + 90 + sum(len(p_) * LX_ + 26 for p_ in paras) + (150 if cfg.get("cta") else 0)
        if hh <= 860: break
    cs = 52
    while cfg.get("cta") and tw(cfg["cta"], font("Inter-ExtraBold.otf", cs)) > 860: cs -= 2
    fC = font("Inter-ExtraBold.otf", cs)
    y = max(680, 680 + (1530 - 680 - hh) / 2)
    for k, l in enumerate(tl):
        p = ease_out(prog(lt, .5 + k * .18, .45)); ctext(im, y + (1 - p) * 40, l, fT, WHITE, p); y += LT
    y += 25
    pl = ease_out(prog(lt, 1.1, .4))
    if pl > 0: ImageDraw.Draw(im).rounded_rectangle([W / 2 - 90 * pl, y, W / 2 + 90 * pl, y + 12], 6, fill=ACC)
    y += 65; k = 0
    for lines in paras:
        for l in lines:
            p = ease_out(prog(lt, 1.4 + k * .22, .4)); ctext(im, y + (1 - p) * 30, l, fX, WHITE, p); y += LX_; k += 1
        y += 26
    if cfg.get("cta"):
        w = tw(cfg["cta"], fC) + 90
        p = ease_back(prog(lt, 1.6 + k * .22, .45))
        if p > 0:
            pill = Image.new("RGBA", (int(w), 104), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
            dp.rounded_rectangle([0, 0, w - 1, 103], 52, fill=ACC); dp.text((45, (104 - cs) / 2 - cs * .12), cfg["cta"], font=fC, fill=WHITE)
            pill = pill.resize((max(1, int(pill.width * p)), max(1, int(104 * p))), Image.BICUBIC)
            im.alpha_composite(pill, (int(W / 2 - pill.width / 2), int(y + 30 + 52 - pill.height / 2)))
    return im

def cta_block(im, txt, y, p, maxw=940):
    """Pastille corail multi-lignes (appel à l'action)."""
    cs = 44
    fC = font("Inter-ExtraBold.otf", cs); lines = wrap(txt, fC, maxw)
    lh = int(cs * 1.3); w = max(tw(l, fC) for l in lines) + 90; h = len(lines) * lh + 50
    if p <= 0: return y + h
    pill = Image.new("RGBA", (int(w), int(h)), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
    dp.rounded_rectangle([0, 0, w - 1, h - 1], 40, fill=ACC)
    for k, l in enumerate(lines): dp.text(((w - tw(l, fC)) / 2, 22 + k * lh), l, font=fC, fill=WHITE)
    pill = pill.resize((max(1, int(w * p)), max(1, int(h * p))), Image.BICUBIC)
    im.alpha_composite(pill, (int(W / 2 - pill.width / 2), int(y + h / 2 - pill.height / 2)))
    return y + h

def liste_scene(im, lt, cfg):
    """Question en gros, puis réponse courte, puis critères révélés un par un, puis appel à l'action.
    cfg["rythme"] (défaut 1) : >1 = révélations plus espacées (stories plus longues)."""
    R = float(cfg.get("rythme", 1))
    # deux gabarits : grand si ça tient, sinon compact ; bloc centré entre 650 et 1540
    for (q, lq, ri, ii, si, sp, nr) in [(72, 84, 120, 58, 40, 150, 50), (62, 74, 110, 50, 36, 112, 44), (58, 70, 104, 46, 33, 100, 40)]:
        fQ = font("InterDisplay-Black.otf", q); fR = font("Inter-ExtraBold.otf", 50)
        fI = font("Inter-ExtraBold.otf", ii); fS = font("Inter-Medium.otf", si); fN = font("InterDisplay-Black.otf", nr + 8)
        ql = wrap(cfg["titre"], fQ, 990)
        fC_ = font("Inter-ExtraBold.otf", 44); cl = wrap(cfg["cta"], fC_, 940)
        hh = len(ql) * lq + 22 + (ri if cfg.get("reponse") else 0) + len(cfg["liste"]) * sp + 14 + len(cl) * 57 + 50
        if hh <= 950: break
    y = 650 + max(0, (950 - hh) / 2)
    for k, l in enumerate(ql):
        p = ease_out(prog(lt, .4 + k * .15, .45)); ctext(im, y + (1 - p) * 40, l, fQ, WHITE, p); y += lq
    y += 22
    if cfg.get("reponse"):
        p = ease_back(prog(lt, 1.2 + .8 * R, .45))
        if p > 0:
            w = tw(cfg["reponse"], fR) + 70
            pl = Image.new("RGBA", (int(w), 86), (0, 0, 0, 0)); dp = ImageDraw.Draw(pl)
            dp.rounded_rectangle([0, 0, w - 1, 85], 43, fill=WHITE); dp.text((35, 14), cfg["reponse"], font=fR, fill=ACC)
            pl = pl.resize((max(1, int(w * p)), max(1, int(86 * p))), Image.BICUBIC).rotate(-2, expand=True, resample=Image.BICUBIC)
            im.alpha_composite(pl, (int(W / 2 - pl.width / 2), int(y + 43 - pl.height / 2)))
        y += ri
    for i, it in enumerate(cfg["liste"]):
        a = 1.9 + .8 * R + i * .9 * R; p = ease_out(prog(lt, a, .45))
        if p > 0:
            dx = (1 - p) * 140; d = ImageDraw.Draw(im, "RGBA")
            cx, cy = 110 + dx, y + nr + 2
            r = nr * ease_back(prog(lt, a, .45))
            if r > 1:
                d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=ACC, outline=GOLD, width=4)
                n = str(i + 1); d.text((cx - tw(n, fN) / 2, cy - fN.size * .62), n, font=fN, fill=WHITE)
            atext(im, (185 + dx, y + 2), it[0], fI, WHITE, p)
            if len(it) > 1: atext(im, (187 + dx, y + ii * 1.25), it[1], fS, GOLD_L, p, shadow=False)
        y += sp
    y += 14
    cta_block(im, cfg["cta"], y, ease_back(prog(lt, 1.9 + .8 * R + len(cfg["liste"]) * .9 * R + .3, .5)))
    return im

# ---------- devinette : porte de Noël -> indices -> la porte s'ouvre -> révélation photo ----------
DOOR_W, DOOR_H, DOOR_CX, DOOR_Y = 300, 430, W / 2, 1010
def xmas_door(im, p_open, t):
    """Porte corail avec moulures, poignée dorée, couronne de Noël. p_open : 0 fermée -> 1 ouverte."""
    d = ImageDraw.Draw(im, "RGBA")
    x0, y0 = DOOR_CX - DOOR_W / 2, DOOR_Y; x1, y1 = x0 + DOOR_W, y0 + DOOR_H
    d.rounded_rectangle([x0 - 26, y0 - 26, x1 + 26, y1 + 6], 20, fill=WHITE)            # encadrement
    # intérieur : lumière chaude qui sort
    d.rectangle([x0, y0, x1, y1], fill=(255, 214, 120))
    for k in range(16):
        r = k * 5; d.rectangle([x0 + r, y0 + r * 1.3, x1 - r, y1 - r * .3], fill=(255, min(255, 214 + k * 2), min(245, 120 + k * 8)))
    ang = p_open * math.radians(100); c = math.cos(ang); bulge = 40 * math.sin(ang)
    if c <= -.95: return
    far = x0 + DOOR_W * c
    col = ACC if c > 0 else tuple(int(v * .65) for v in ACC)
    d.polygon([(x0, y0), (far, y0 - bulge), (far, y1 + bulge), (x0, y1)], fill=col)
    if c > .3:                                                                      # détails visibles porte fermée / entrouverte
        def X(u): return x0 + (far - x0) * u
        for (u0, v0, u1, v1) in [(.14, .08, .86, .44), (.14, .54, .86, .92)]:
            d.rounded_rectangle([X(u0), y0 + DOOR_H * v0, X(u1), y0 + DOOR_H * v1], 10, outline=(255, 255, 255, 110), width=5)
        hx, hy = X(.84), y0 + DOOR_H * .52
        d.ellipse([hx - 14, hy - 14, hx + 14, hy + 14], fill=GOLD)
        # couronne de Noël
        cx, cy, R = X(.5), y0 + DOOR_H * .26, 74 * c
        if R > 8:
            for k in range(28):
                a = k / 28 * 6.283
                px, py = cx + math.cos(a) * R * .82, cy + math.sin(a) * R * .82
                d.ellipse([px - 22 * c, py - 22, px + 22 * c, py + 22], fill=(GREEN if k % 2 else (36, 118, 86)))
            for k in range(6):
                a = k / 6 * 6.283 + .3
                px, py = cx + math.cos(a) * R * .82, cy + math.sin(a) * R * .82
                d.ellipse([px - 8, py - 8, px + 8, py + 8], fill=GOLD)
            d.polygon([(cx, cy + R * .8), (cx - 30 * c, cy + R * .8 + 38), (cx - 8 * c, cy + R * .8 + 34)], fill=(200, 40, 50))
            d.polygon([(cx, cy + R * .8), (cx + 30 * c, cy + R * .8 + 38), (cx + 8 * c, cy + R * .8 + 34)], fill=(200, 40, 50))
            d.ellipse([cx - 14 * c, cy + R * .8 - 12, cx + 14 * c, cy + R * .8 + 12], fill=(220, 50, 60))

def devinette_scene(im, lt, cfg, t):
    T_OPEN, T_REVEAL = 6.0, 6.9
    if lt < T_REVEAL:
        fQ = font("InterDisplay-Black.otf", 66); y = 650
        for k, l in enumerate(wrap(cfg["titre"], fQ, 980)):
            p = ease_out(prog(lt, .35 + k * .15, .45)); ctext(im, y + (1 - p) * 40, l, fQ, WHITE, p); y += 78
        # indices : chacun arrive en pastille, l'un sous l'autre
        y += 14; fI = font("Inter-ExtraBold.otf", 40)
        for i, ind in enumerate(cfg["indices"]):
            p = ease_back(prog(lt, 1.6 + i * 1.1, .45))
            if p > 0:
                s_ = f"Indice {i + 1} : {ind}"; w = tw(s_, fI) + 70
                pl = Image.new("RGBA", (int(w), 72), (0, 0, 0, 0)); dp = ImageDraw.Draw(pl)
                dp.rounded_rectangle([0, 0, w - 1, 71], 36, fill=(255, 255, 255, 235))
                dp.text((35, 12), s_, font=fI, fill=INK)
                pl = pl.resize((max(1, int(w * p)), max(1, int(72 * p))), Image.BICUBIC)
                im.alpha_composite(pl, (int(W / 2 - pl.width / 2), int(y + 36 - pl.height / 2)))
            y += 86
        global DOOR_Y
        DOOR_Y = max(y + 30, 1010)
        DOOR_Y = min(DOOR_Y, 1565 - DOOR_H)
        po = ease_io(prog(lt, T_OPEN - .9, .8))
        pin = ease_back(prog(lt, .2, .5))
        if pin < 1:
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); xmas_door(lay, 0, t)
            lay = lay.resize((W, H)); a = clamp(pin)
            lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); im.alpha_composite(lay)
        else:
            xmas_door(im, po, t)
        # plongée dans la porte ouverte
        zp = ease_in(prog(lt, T_OPEN, T_REVEAL - T_OPEN))
        if zp > 0:
            z = 1 + 5 * zp; cx, cy = DOOR_CX, DOOR_Y + DOOR_H / 2
            cw, ch = W / z, H / z
            bx = min(max(cx - cw / 2, 0), W - cw); by = min(max(cy - ch / 2, 0), H - ch)
            im = im.crop((int(bx), int(by), int(bx + cw), int(by + ch))).resize((W, H), Image.BICUBIC)
            if zp > .6:
                im.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(255 * (zp - .6) / .4))))
        return im
    return reveal_scene(lt - T_REVEAL, cfg, t)

_PHOTO_CACHE = {}
def reveal_scene(lt, cfg, t):
    path = os.path.join(HERE, cfg["photo"])
    if path not in _PHOTO_CACHE:
        ph = Image.open(path).convert("RGB")
        blur = ph.resize((int(ph.width * H / ph.height), H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(40))
        x = (blur.width - W) // 2; blur = blur.crop((x, 0, x + W, H)).convert("RGBA")
        blur.alpha_composite(Image.new("RGBA", (W, H), (20, 50, 100, 150)))
        _PHOTO_CACHE[path] = (ph, blur)
    ph, blur = _PHOTO_CACHE[path]
    im = blur.copy()
    # photo nette en grand avec zoom lent + cadre doré
    PW = 1000; PH_ = int(PW * ph.height / ph.width); z = 1 + .07 * clamp(lt / 6)
    big = ph.resize((int(PW * z), int(PH_ * z)), Image.BICUBIC)
    x, y = (big.width - PW) // 2, (big.height - PH_) // 2
    crop = big.crop((x, y, x + PW, y + PH_)).convert("RGBA")
    py = 520
    d = ImageDraw.Draw(im); d.rounded_rectangle([(W - PW) / 2 - 8, py - 8, (W + PW) / 2 + 8, py + PH_ + 8], 30, fill=GOLD)
    m = Image.new("L", (PW, PH_), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, PW - 1, PH_ - 1], 24, fill=255)
    im.paste(crop, (int((W - PW) / 2), py), m)
    if lt < .4: im.alpha_composite(Image.new("RGBA", (W, H), (255, 240, 200, int(255 * (1 - lt / .4)))))
    im.alpha_composite(LOGO, (80, 250))
    y = py + PH_ + 40
    p = ease_back(prog(lt, .3, .5)); ctext(im, y + (1 - p) * 30, cfg["reponse"], font("InterDisplay-Black.otf", 84), WHITE, clamp(p)); y += 110
    b = cfg.get("bien", {})
    p = ease_out(prog(lt, .8, .4)); ctext(im, y, b.get("ligne", ""), font("Inter-SemiBold.otf", 46), WHITE, p); y += 76
    p = ease_back(prog(lt, 1.1, .45))
    if p > 0 and b.get("prix"):
        fP = font("InterDisplay-Black.otf", 78); w = tw(b["prix"], fP) + 90
        pill = Image.new("RGBA", (int(w), 116), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
        dp.rounded_rectangle([0, 0, w - 1, 115], 58, fill=ACC); dp.text((45, 12), b["prix"], font=fP, fill=WHITE)
        pill = pill.resize((max(1, int(w * p)), max(1, int(116 * p))), Image.BICUBIC)
        im.alpha_composite(pill, (int(W / 2 - pill.width / 2), int(y + 58 - pill.height / 2)))
    y += 140
    if cfg.get("cta"): ctext(im, y, cfg["cta"], font("Inter-ExtraBold.otf", 44), GOLD_L, ease_out(prog(lt, 1.6, .4)))
    return im

def vraifaux_scene(im, lt, cfg):
    """« Vrai ou faux ? » : affirmation entre guillemets -> tampon VRAI/FAUX -> explication -> appel à l'action."""
    R = float(cfg.get("rythme", 1))
    for (q, lq, e, le) in [(74, 88, 50, 66), (64, 76, 44, 58), (58, 70, 40, 54)]:
        fQ = font("InterDisplay-Black.otf", q); fE = font("Inter-SemiBold.otf", e); fC_ = font("Inter-ExtraBold.otf", 44)
        ql = wrap("« " + cfg["titre"] + " »", fQ, 980); el = []
        for para in cfg.get("texte", []): el += wrap(para, fE, 960) + [""]
        cl = wrap(cfg["cta"], fC_, 940) if cfg.get("cta") else []
        hh = len(ql) * lq + 200 + len(el) * le + (len(cl) * 57 + 60 if cl else 0)
        if hh <= 950: break
    y = 650 + max(0, (950 - hh) / 2)
    for k, l in enumerate(ql):
        p = ease_out(prog(lt, .4 + k * .15, .45)); ctext(im, y + (1 - p) * 40, l, fQ, WHITE, p); y += lq
    # tampon VRAI / FAUX
    verdict = cfg.get("verdict", "FAUX")
    ps = prog(lt, 1.0 + 1.2 * R, .3)
    if ps > 0:
        fS = font("InterDisplay-Black.otf", 110); w = tw(verdict, fS) + 110
        st = Image.new("RGBA", (int(w), 170), (0, 0, 0, 0)); ds = ImageDraw.Draw(st)
        col = GREEN if verdict == "VRAI" else ACC
        ds.rounded_rectangle([0, 0, w - 1, 169], 30, fill=WHITE, outline=col, width=12)
        ds.text((55, 12), verdict, font=fS, fill=col)
        sc = 1.9 - .9 * ease_out(ps)
        st = st.rotate(-6, expand=True, resample=Image.BICUBIC)
        st = st.resize((int(st.width * sc * .82), int(st.height * sc * .82)), Image.BICUBIC)
        if ps < 1: st.putalpha(st.getchannel("A").point(lambda v: int(v * ease_out(ps))))
        shake = math.sin(lt * 60) * 6 * (1 - prog(lt, 1.3 + 1.2 * R, .25)) if ps >= 1 else 0
        im.alpha_composite(st, (int(W / 2 - st.width / 2 + shake), int(y + 100 - st.height / 2)))
    y += 200
    k = 0
    for l in el:
        if l:
            p = ease_out(prog(lt, 1.6 + 1.2 * R + k * .3 * R, .4)); ctext(im, y + (1 - p) * 30, l, fE, WHITE, p); k += 1
            y += le
        else:
            y += le * .35
    if cl:
        cta_block(im, cfg["cta"], y + 20, ease_back(prog(lt, 1.9 + 1.2 * R + k * .3 * R + .4, .5)))
    return im

def bien_scene(im, lt, cfg):
    """Photos du bien en fondu + zoom lent dans un grand cadre, infos en dessous."""
    photos = [Image.open(os.path.join(HERE, p)).convert("RGB") for p in cfg["photos"]]
    FW, FH, FY = 940, 760, 660
    n = len(photos); per = 6.8 / max(1, n)
    k = min(n - 1, int(max(0, lt - .4) / per)); local = (max(0, lt - .4) - k * per) / per
    def cover_fit(ph, z):
        r = max(FW / ph.width, FH / ph.height) * z
        p2 = ph.resize((int(ph.width * r), int(ph.height * r)), Image.BICUBIC)
        x, y = (p2.width - FW) // 2, (p2.height - FH) // 2
        return p2.crop((x, y, x + FW, y + FH)).convert("RGBA")
    frame_ = cover_fit(photos[k], 1.0 + .08 * local)
    if k > 0 and local < .15:
        prev = cover_fit(photos[k - 1], 1.08); frame_ = Image.blend(prev, frame_, local / .15)
    m = Image.new("L", (FW, FH), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, FW - 1, FH - 1], 36, fill=255)
    a = ease_out(prog(lt, .35, .4))
    m = m.point(lambda v: int(v * a))
    d = ImageDraw.Draw(im); d.rounded_rectangle([(W - FW) / 2 - 8, FY - 8, (W + FW) / 2 + 8, FY + FH + 8], 42, fill=(*GOLD, int(255 * a)))
    im.paste(frame_, (int((W - FW) / 2), FY), m)
    b = cfg["bien"]; y = FY + FH + 40
    for k2, (s_, f, c) in enumerate([(b.get("type", ""), font("InterDisplay-Black.otf", 66), WHITE),
                                     (b.get("ville", ""), font("Inter-SemiBold.otf", 44), WHITE)]):
        p = ease_out(prog(lt, .8 + k2 * .2, .4)); ctext(im, y, s_, f, c, p); y += int(f.size * 1.3)
    p = ease_back(prog(lt, 1.3, .45))
    if p > 0 and b.get("prix"):
        fP = font("InterDisplay-Black.otf", 80); w = tw(b["prix"], fP) + 90
        pill = Image.new("RGBA", (int(w), 120), (0, 0, 0, 0)); dp = ImageDraw.Draw(pill)
        dp.rounded_rectangle([0, 0, w - 1, 119], 60, fill=ACC); dp.text((45, 12), b["prix"], font=fP, fill=WHITE)
        pill = pill.resize((max(1, int(pill.width * p)), max(1, int(120 * p))), Image.BICUBIC)
        im.alpha_composite(pill, (int(W / 2 - pill.width / 2), int(y + 10 + 60 - pill.height / 2)))
    if b.get("details"): ctext(im, y + 145, b["details"], font("Inter-SemiBold.otf", 40), WHITE, ease_out(prog(lt, 1.6, .4)))
    return im

# ---------- fin : Laura en entier + coordonnées + rendez-vous demain ----------
laura = Image.open(os.path.join(HERE, "laura_cut2.png")).convert("RGBA"); laura = laura.crop(laura.getbbox())
LH = 860; laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)
def icon(d, kind, x, y):
    c = WHITE
    if kind == "tel": d.rounded_rectangle([x + 8, y, x + 36, y + 46], 7, outline=c, width=5); d.line([(x + 17, y + 39), (x + 27, y + 39)], fill=c, width=4)
    if kind == "mail": d.rounded_rectangle([x, y + 6, x + 46, y + 40], 6, outline=c, width=5); d.line([(x + 3, y + 10), (x + 23, y + 26), (x + 43, y + 10)], fill=c, width=5)
    if kind == "insta":
        d.rounded_rectangle([x, y, x + 46, y + 46], 13, outline=c, width=5); d.ellipse([x + 12, y + 12, x + 34, y + 34], outline=c, width=5)
        d.ellipse([x + 33, y + 7, x + 39, y + 13], fill=c)

def ending(t, cfg, t0):
    lt = t - t0; im = tbackground(t); day = cfg["jour"]
    im.alpha_composite(LOGO, (80, 250))
    if day == 0:
        l1, l2 = "La case n°1", "vous attend dès maintenant"
    elif day < 24:
        l1, l2 = "Rendez-vous demain", f"pour la case n°{day + 1}"
    else:
        l1, l2 = "Joyeux Noël !", "Merci d'avoir suivi le calendrier"
    p = ease_out(prog(lt, .05, .45)); ctext(im, 430 + (1 - p) * 40, l1, font("InterDisplay-Black.otf", 84), WHITE, p)
    p = ease_out(prog(lt, .25, .45)); ctext(im, 530 + (1 - p) * 40, l2, serif(80), GOLD_L, p)
    # mini case cadeau
    pb = ease_back(prog(lt, .45, .5))
    if pb > 0 and day < 24:
        bd = badge(day + 1); bd = bd.resize((int(bd.width * .8 * pb), int(bd.height * .8 * pb)), Image.BICUBIC)
        im.alpha_composite(bd, (int(W / 2 - bd.width / 2), int(720 - bd.height / 2)))
    pl = ease_out(prog(lt, .3, .8))
    im.alpha_composite(laura, (int(W - laura.width - 10 + (1 - pl) * 700), H - LH + 10))
    a = ease_out(prog(lt, .9, .5)); dx = (1 - a) * -60
    atext(im, (70 + dx, 1030), "Laura Alvaro", font("InterDisplay-Black.otf", 60), WHITE, a)
    atext(im, (72 + dx, 1110), "Conseillère en immobilier iad", font("Inter-Medium.otf", 30), WHITE, a)
    if a > .05: ImageDraw.Draw(im).line([(72 + dx, 1166), (72 + dx + 100 * a, 1166)], fill=ACC, width=6)
    for k, (kind, s_) in enumerate([("tel", "07 50 40 80 37"), ("mail", "laura.alvaro@iadfrance.fr"), ("insta", "@laura.alvaro.iadfrance")]):
        b = ease_out(prog(lt, 1.1 + k * .15, .4)); y = 1200 + k * 72; xx = 72 + (1 - b) * -60
        if b <= .01: continue
        il = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); icon(ImageDraw.Draw(il), kind, 4, 4)
        il.putalpha(il.getchannel("A").point(lambda v: int(v * b))); im.alpha_composite(il, (int(xx) - 4, y - 4))
        atext(im, (xx + 66, y + 2), s_, font("Inter-ExtraBold.otf", 40) if k == 0 else font("Inter-Bold.otf", 34), WHITE, b)
    return im

# ---------- montage ----------
T_CONTENT, T_END = 3.2, 11.0   # T_END recalculé si "duree" est donné
def frame(t, cfg):
    day = cfg["jour"]
    scene = launch_scene if day == 0 else calendar_scene
    if t < T_CONTENT:
        return scene(t, day).convert("RGB")
    if t < T_CONTENT + .45:                                             # ouverture en cercle depuis la case
        base = scene(T_CONTENT - .01, day); new = content_scene(t, cfg, T_CONTENT)
        R = ease_io(prog(t, T_CONTENT, .45)) * 1150
        m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([W / 2 - R, H / 2 - R, W / 2 + R, H / 2 + R], fill=255)
        base.paste(new, (0, 0), m); return base.convert("RGB")
    if t < T_END:
        return content_scene(t, cfg, T_CONTENT).convert("RGB")
    im = ending(t, cfg, T_END)
    if t < T_END + .35:
        old = content_scene(t, cfg, T_CONTENT); im = Image.blend(old, im, prog(t, T_END, .35))
    return im.convert("RGB")

def cover(cfg, path):
    """Couverture : toujours la photo du calendrier, case du jour ouverte et dorée + titre du jour."""
    day = cfg["jour"]; im = background(1.3)
    title_block(im)
    if day == 0:
        cal = calendar_layer(0, 1)
    else:
        cal = calendar_layer(day, 1, today_closed=False); d = ImageDraw.Draw(cal, "RGBA")
        x0, y0, x1, y1 = door_rect(day)
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).rounded_rectangle([x0 - 16, y0 - 16, x1 + 16, y1 + 16], 26, fill=(*GOLD_L, 220))
        cal.alpha_composite(glow.filter(ImageFilter.GaussianBlur(14)))
        numl, pos = door_open_anim(d, day, 1, .78, 0)
        if numl: cal.alpha_composite(numl, (int(pos[0]), int(pos[1])))
    im.alpha_composite(cal)
    # bandeau titre du jour posé sur le calendrier
    txt = cfg.get("couverture", cfg["titre"])
    fT = font("InterDisplay-Black.otf", 66); lines = wrap(txt, fT, 860)
    bh = 150 + len(lines) * 80; by = 1580 - bh
    band = Image.new("RGBA", (W, bh), (0, 0, 0, 0)); db = ImageDraw.Draw(band)
    db.rectangle([0, 0, W, bh], fill=(*CORAL, 240))
    db.rectangle([0, 0, W, 8], fill=GOLD); db.rectangle([0, bh - 8, W, bh], fill=GOLD)
    im.alpha_composite(band, (0, by))
    ctext(im, by + 26, (f"JOUR {day}  ·  " if day else "") + LABELS[cfg["type"]], font("Inter-ExtraBold.otf", 34), WHITE, shadow=False)
    for k, l in enumerate(lines): ctext(im, by + 86 + k * 80, l, fT, WHITE)
    im.convert("RGB").save(path)

if __name__ == "__main__":
    cfg = json.load(open(sys.argv[1]))
    set_theme(cfg["jour"], cfg.get("fond"))
    DUR = float(cfg.get("duree", 15)); T_END = DUR - 4.0
    os.makedirs(os.path.join(HERE, "sorties"), exist_ok=True)
    base = os.path.join(HERE, "sorties", f"jour{cfg['jour']:02d}")
    cover(cfg, base + "_couverture.png")
    if "--png" in sys.argv:
        for x in sys.argv[sys.argv.index("--png") + 1:]: frame(float(x), cfg).save(f"{base}_t{x}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", base + "_reel.mp4"], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS, cfg).tobytes())
    p.stdin.close(); p.wait()
    if cfg.get("musique", False):                    # jingle original (seulement si "musique": true)
        wav = os.path.join(HERE, "musique", f"jingle_{int(DUR)}s.wav")
        if not os.path.exists(wav):
            subprocess.run([sys.executable, os.path.join(HERE, "musique", "jingle.py"), str(DUR), wav], check=True)
        tmpv = base + "_muet.mp4"; os.replace(base + "_reel.mp4", tmpv)
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmpv, "-i", wav, "-map", "0:v", "-map", "1:a",
                        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-af", "volume=0.8", "-shortest",
                        "-movflags", "+faststart", base + "_reel.mp4"], check=True)
        os.remove(tmpv)
    print("OK", base + "_reel.mp4", base + "_couverture.png")
