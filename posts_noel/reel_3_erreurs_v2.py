#!/usr/bin/env python3
"""Reel iad - 3 erreurs à éviter pour vendre, v2 SANS CARTES : plein écran, typo géante, ouverture en cercle,
X et coches dessinés au trait. 1080x1920, 18 s + couverture. Charte : CHARTE_IAD.md"""
import math, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

W, H, FPS, DUR = 1080, 1920, 30, 18.0
OUT, COVER = "reel_3_erreurs_v2.mp4", "reel_3_erreurs_v2_couverture.png"
I = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(I + n, s)

BLUE, BLUE_D = (109, 178, 237), (89, 154, 220)
CORAL, CORAL_D = (224, 115, 95), (204, 96, 78)
WHITE, PAPER, INK = (255, 255, 255), (250, 248, 245), (38, 78, 128)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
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

def vgrad(c1, c2):
    g = Image.linear_gradient("L").resize((W, H))
    return Image.composite(Image.new("RGB", (W, H), c2), Image.new("RGB", (W, H), c1), g).convert("RGBA")
BG_BLUE, BG_CORAL, BG_PAPER = vgrad(BLUE, BLUE_D), vgrad(CORAL, CORAL_D), Image.new("RGBA", (W, H), (*PAPER, 255))

f_logo, f_logo2 = font("InterDisplay-Black.otf", 84), font("Inter-Bold.otf", 22)
def logo(c):
    im = Image.new("RGBA", (260, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im, "RGBA")
    d.text((0, -8), "iad", font=f_logo, fill=c); d.text((4, 96), "IMMOBILIER", font=f_logo2, fill=c)
    return im
LOGO_W, LOGO_B = logo(WHITE), logo(BLUE_D)

def reveal_line(im, s, f, col, x, y, p, align="left"):
    """Ligne de texte qui monte derrière un masque (révélation)."""
    if p <= 0: return
    w, h = int(tw(s, f)) + 20, int(f.size * 1.25)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    off = int((1 - ease_out(p)) * h)
    ImageDraw.Draw(lay).text((6, off), s, font=f, fill=col)
    xx = x - w / 2 if align == "center" else x
    im.alpha_composite(lay, (int(xx), int(y)))

def atext(im, xy, s, f, col, a=1.0):
    """Texte avec opacité réelle (calque séparé)."""
    if a <= 0.01: return
    lay = Image.new("RGBA", (int(tw(s, f)) + 20, int(f.size * 1.4)), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((0, 0), s, font=f, fill=(*col[:3], 255))
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lay, (int(xy[0]), int(xy[1])))

def spaced(im, s, f, col, x, y, sp, a=1.0):
    for c in s:
        atext(im, (x, y), c, f, col, a); x += tw(c, f) + sp

def stroke_path(d, pts, p, col, width):
    """Trace progressivement une polyligne (p de 0 à 1)."""
    segs = [(pts[i], pts[i + 1]) for i in range(len(pts) - 1)]
    lens = [math.dist(a, b) for a, b in segs]; total = sum(lens); left = p * total
    for (a, b), L in zip(segs, lens):
        if left <= 0: break
        k = min(1, left / L); e = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        d.line([a, e], fill=col, width=width)
        for q in (a, e): d.ellipse([q[0] - width / 2, q[1] - width / 2, q[0] + width / 2, q[1] + width / 2], fill=col)
        left -= L

# ---------- contenu ----------
ERRORS = [
    (["SURESTIMER", "SON PRIX"], "Fixer le prix sur les ventes réelles du secteur, pas sur l'émotion."),
    (["NÉGLIGER LA", "PRÉSENTATION"], "Désencombrer, ranger, éclairer : les photos font la première visite."),
    (["ATTENDRE POUR", "LES DIAGNOSTICS"], "Préparer le DPE et les diagnostics dès la mise en vente."),
]
def fit(lines, maxw=930, start=150):
    s = start
    while max(tw(l, font("InterDisplay-Black.otf", s)) for l in lines) > maxw: s -= 4
    return font("InterDisplay-Black.otf", s)
F_TITLE = [fit(e[0]) for e in ERRORS]
F_SOL = font("Inter-Bold.otf", 72)
F_LAB = font("Inter-ExtraBold.otf", 36)
F_GIANT = font("InterDisplay-Black.otf", 1000)
F_COUNT = font("Inter-ExtraBold.otf", 40)
MARK = (W / 2, 690)          # centre du X / de la coche (point d'ouverture du cercle)

# ---------- phases ----------
HOOK_END = 2.6; SEG = 3.5; HALF = 1.75
def s_i(i): return HOOK_END + i * SEG
T_END = s_i(3)

def hook(t):
    im = BG_PAPER.copy(); im.alpha_composite(LOGO_B, (80, 250)); d = ImageDraw.Draw(im, "RGBA")
    # un "3" géant corail qui tombe et rebondit
    p = ease_back(prog(t, .05, .5), 2.2)
    if p > 0:
        f3 = font("InterDisplay-Black.otf", int(620 * p))
        d.text((W / 2 - tw("3", f3) / 2, 860 - f3.size * .62), "3", font=f3, fill=CORAL)
    # "ERREURS" lettre par lettre
    fE = font("InterDisplay-Black.otf", 170); x = W / 2 - tw("ERREURS", fE) / 2
    for k, c in enumerate("ERREURS"):
        q = ease_out(prog(t, .5 + k * .06, .3))
        atext(im, (x, 1130 - (1 - q) * 120), c, fE, INK, q)
        x += tw(c, fE)
    f2 = font("Inter-ExtraBold.otf", 64)
    reveal_line(im, "à éviter pour vendre", f2, CORAL, W / 2, 1345, prog(t, 1.0, .4), "center")
    reveal_line(im, "votre bien", f2, CORAL, W / 2, 1430, prog(t, 1.15, .4), "center")
    return im

def err_front(t, i):
    lt = t - s_i(i)
    im = BG_CORAL.copy(); d = ImageDraw.Draw(im, "RGBA")
    n = str(i + 1)                                                          # numéro géant en filigrane
    atext(im, (W - tw(n, F_GIANT) + 60, 520 - (1 - ease_out(prog(lt, 0, .6))) * 200), n, F_GIANT, WHITE, .14)
    im.alpha_composite(LOGO_W, (80, 250))
    d.text((W - 190, 285), f"{i + 1}/3", font=F_COUNT, fill=WHITE)
    stroke_path(d, [(MARK[0] - 130, MARK[1] - 130), (MARK[0] + 130, MARK[1] + 130)], ease_io(prog(lt, .35, .25)), WHITE, 40)
    stroke_path(d, [(MARK[0] + 130, MARK[1] - 130), (MARK[0] - 130, MARK[1] + 130)], ease_io(prog(lt, .6, .25)), WHITE, 40)
    spaced(im, f"ERREUR N°{i + 1}", F_LAB, WHITE, 80, 960, 6, ease_out(prog(lt, .2, .3)))
    f = F_TITLE[i]
    for k, l in enumerate(ERRORS[i][0]):
        reveal_line(im, l, f, WHITE, 74, 1030 + k * f.size * 1.08, prog(lt, .3 + k * .15, .45))
    return im

def err_back(t, i):
    lt = t - s_i(i) - HALF
    im = BG_BLUE.copy(); d = ImageDraw.Draw(im, "RGBA")
    im.alpha_composite(LOGO_W, (80, 250))
    d.text((W - 190, 285), f"{i + 1}/3", font=F_COUNT, fill=WHITE)
    stroke_path(d, [(MARK[0] - 140, MARK[1] + 5), (MARK[0] - 40, MARK[1] + 105), (MARK[0] + 150, MARK[1] - 110)],
                ease_io(prog(lt, .25, .45)), WHITE, 40)
    spaced(im, "À FAIRE", F_LAB, WHITE, 80, 960, 6, ease_out(prog(lt, .2, .3)))
    for k, l in enumerate(wrap(ERRORS[i][1], F_SOL, 920)):
        reveal_line(im, l, F_SOL, WHITE, 74, 1030 + k * 92, prog(lt, .35 + k * .12, .4))
    return im

# écran final
laura = Image.open("laura_cut2.png").convert("RGBA"); laura = laura.crop(laura.getbbox())
LH = 860; laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)

def icon_phone(d, x, y, c):
    d.rounded_rectangle([x + 8, y, x + 36, y + 46], 7, outline=c, width=5); d.line([(x + 17, y + 39), (x + 27, y + 39)], fill=c, width=4)
def icon_mail(d, x, y, c):
    d.rounded_rectangle([x, y + 6, x + 46, y + 40], 6, outline=c, width=5); d.line([(x + 3, y + 10), (x + 23, y + 26), (x + 43, y + 10)], fill=c, width=5)
def icon_insta(d, x, y, c):
    d.rounded_rectangle([x, y, x + 46, y + 46], 13, outline=c, width=5); d.ellipse([x + 12, y + 12, x + 34, y + 34], outline=c, width=5)
    d.ellipse([x + 33, y + 7, x + 39, y + 13], fill=c)

def ending(t):
    lt = t - T_END
    im = BG_BLUE.copy(); d = ImageDraw.Draw(im, "RGBA")
    im.alpha_composite(LOGO_W, (80, 250))
    fA, fB = font("InterDisplay-Black.otf", 110), font("InterDisplay-Black.otf", 92)
    reveal_line(im, "Vous vendez ?", fA, WHITE, W / 2, 440, prog(lt, .05, .45), "center")
    # "VENDRE" surligné corail (surligneur qui se déroule)
    fC = font("Inter-ExtraBold.otf", 56)
    l1 = "Écrivez-moi"; reveal_line(im, l1, fC, WHITE, W / 2, 600, prog(lt, .3, .4), "center")
    ph = ease_out(prog(lt, .55, .4))
    if ph > 0:
        vw = tw("VENDRE", fB) + 60; x0 = W / 2 - vw / 2
        d.rectangle([x0, 690, x0 + vw * ph, 810], fill=CORAL)
        if ph > .5: d.text((x0 + 30, 692), "VENDRE", font=fB, fill=WHITE)
    reveal_line(im, "en commentaire pour", fC, WHITE, W / 2, 835, prog(lt, .75, .4), "center")
    reveal_line(im, "un avis de valeur offert", fC, WHITE, W / 2, 905, prog(lt, .85, .4), "center")
    pl = ease_out(prog(lt, .3, .8))
    im.alpha_composite(laura, (int(W - laura.width - 10 + (1 - pl) * 700), H - LH + 10))
    # coordonnées posées directement sur le fond, colonne de gauche
    fN, fT, fK = font("InterDisplay-Black.otf", 62), font("Inter-Medium.otf", 30), font("Inter-Bold.otf", 34)
    a = ease_out(prog(lt, 1.0, .5)); dx = (1 - a) * -60
    atext(im, (70 + dx, 1020), "Laura Alvaro", fN, WHITE, a)
    atext(im, (72 + dx, 1105), "Conseillère en immobilier iad", fT, WHITE, a)
    if a > .05: d.line([(72 + dx, 1162), (72 + dx + 100 * a, 1162)], fill=CORAL, width=6)
    for k, (ic, s) in enumerate([(icon_phone, "07 50 40 80 37"), (icon_mail, "laura.alvaro@iadfrance.fr"),
                                 (icon_insta, "@laura.alvaro.iadfrance")]):
        b = ease_out(prog(lt, 1.2 + k * .15, .4)); y = 1195 + k * 72; xx = 72 + (1 - b) * -60
        if b <= .01: continue
        il = Image.new("RGBA", (60, 60), (0, 0, 0, 0)); ic(ImageDraw.Draw(il), 4, 4, WHITE)
        il.putalpha(il.getchannel("A").point(lambda v: int(v * b))); im.alpha_composite(il, (int(xx) - 4, y - 4))
        atext(im, (xx + 66, y + 2), s, fK if k else font("Inter-ExtraBold.otf", 40), WHITE, b)
    return im

PHASES = [(0, hook, None)]
for i in range(3):
    PHASES.append((s_i(i), lambda t, i=i: err_front(t, i), (W / 2, H / 2)))
    PHASES.append((s_i(i) + HALF, lambda t, i=i: err_back(t, i), MARK))
PHASES.append((T_END, ending, (W / 2, H / 2)))

def frame(t):
    k = max(j for j, (st, _, _) in enumerate(PHASES) if t >= st)
    st, fn, c = PHASES[k]
    p = prog(t, st, .5)
    if k == 0 or p >= 1: return fn(t).convert("RGB")
    base = PHASES[k - 1][1](t); new = fn(t)
    R = ease_io(p) * math.hypot(max(c[0], W - c[0]), max(c[1], H - c[1]))
    m = Image.new("L", (W, H), 0); ImageDraw.Draw(m).ellipse([c[0] - R, c[1] - R, c[0] + R, c[1] + R], fill=255)
    base.paste(new, (0, 0), m)
    return base.convert("RGB")

def cover():
    im = BG_CORAL.copy(); d = ImageDraw.Draw(im, "RGBA")
    d.polygon([(0, 1250), (W, 1000), (W, H), (0, H)], fill=BLUE)            # diagonale bleue
    im.alpha_composite(LOGO_W, (80, 300))
    f3 = font("InterDisplay-Black.otf", 560)
    d.text((80, 330), "3", font=f3, fill=WHITE)
    fE = font("InterDisplay-Black.otf", 150)
    d.text((440, 470), "ERREURS", font=font("InterDisplay-Black.otf", 118), fill=WHITE)
    stroke_path(d, [(470, 640), (590, 760)], 1, WHITE, 26); stroke_path(d, [(590, 640), (470, 760)], 1, WHITE, 26)
    f2 = font("Inter-ExtraBold.otf", 60)
    d.text((640, 640), "à éviter", font=f2, fill=WHITE)
    d.text((640, 715), "pour vendre", font=f2, fill=WHITE)
    d.text((80, 930), "votre bien", font=font("InterDisplay-Black.otf", 120), fill=WHITE)
    lc = laura.resize((int(laura.width * .78), int(LH * .78)), Image.LANCZOS)
    im.alpha_composite(lc, (int(W / 2 - lc.width / 2), H - lc.height + 10))
    im.convert("RGB").save(COVER)

if __name__ == "__main__":
    if "--png" in sys.argv:
        for x in sys.argv[2:]: frame(float(x)).save(f"uv_{x}.png")
        cover(); sys.exit()
    cover()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT, COVER)
