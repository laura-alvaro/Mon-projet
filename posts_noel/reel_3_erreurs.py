#!/usr/bin/env python3
"""Reel iad - 3 erreurs à éviter pour vendre (Laura Alvaro). Style CARTES QUI SE RETOURNENT. 1080x1920, 18 s + couverture."""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 18.0
OUT, COVER = "reel_3_erreurs.mp4", "reel_3_erreurs_couverture.png"
I = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(I + n, s)

BLUE, BLUE_D, BLUE_DD = (109, 178, 237), (89, 154, 220), (52, 112, 186)
CORAL = (224, 115, 95)
WHITE = (255, 255, 255)
INK = (38, 78, 128)
random.seed(4)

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

def paste(base, layer, sc, cx, cy, alpha=1.0, rot=0, sx=None):
    if sc <= 0.01 or alpha <= 0.01: return
    l = layer.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else layer
    w = int(l.width * sc * (sx if sx is not None else 1)); h = int(l.height * sc)
    if w < 2: return
    if (w, h) != l.size: l = l.resize((w, h), Image.BICUBIC)
    if alpha < 0.999:
        l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

def text_layer(s, f, col=WHITE, shadow=True):
    im = Image.new("RGBA", (int(tw(s, f)) + 30, int(f.size * 1.32)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.text((10, 11), s, font=f, fill=(20, 60, 110, 80))
    d.text((7, 4), s, font=f, fill=col)
    return im

# ---------- fond : dégradé bleu + quadrillage façon cahier ----------
g = Image.linear_gradient("L").resize((W, H))
BG = Image.composite(Image.new("RGB", (W, H), BLUE_D), Image.new("RGB", (W, H), BLUE), g).convert("RGBA")
_d = ImageDraw.Draw(BG)
for x in range(0, W, 60): _d.line([(x, 0), (x, H)], fill=(255, 255, 255, 16), width=2)
for y in range(0, H, 60): _d.line([(0, y), (W, y)], fill=(255, 255, 255, 16), width=2)
f_logo, f_logo2 = font("InterDisplay-Black.otf", 84), font("Inter-Bold.otf", 22)
LOGO = Image.new("RGBA", (260, 140), (0, 0, 0, 0)); _l = ImageDraw.Draw(LOGO)
_l.text((0, -8), "iad", font=f_logo, fill=WHITE); _l.text((4, 96), "IMMOBILIER", font=f_logo2, fill=WHITE)

# ---------- contenu ----------
ERRORS = [
    ("Surestimer son prix", "Fixer le prix sur les ventes réelles du secteur, pas sur l'émotion."),
    ("Négliger la présentation", "Désencombrer, ranger, éclairer : les photos font la première visite."),
    ("Attendre pour les diagnostics", "Préparer le DPE et les diagnostics dès la mise en vente."),
]
T_HOOK_END = 2.6
SEG = 3.5
def seg_start(i): return T_HOOK_END + i * SEG          # 2.6 / 6.1 / 9.6
T_END = seg_start(3)                                    # 13.1 : écran final

CW, CH = 860, 920
f_lab = font("Inter-ExtraBold.otf", 40)
f_num = font("InterDisplay-Black.otf", 300)
f_title = font("InterDisplay-Black.otf", 92)
f_back = font("Inter-Bold.otf", 74)

def label_pill(s, fg, bg, check=False):
    w = int(tw(s, f_lab)) + (130 if check else 70)
    im = Image.new("RGBA", (w, 84), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 83], 42, fill=bg)
    x = 35
    if check:
        d.line([(34, 44), (50, 60), (78, 28)], fill=fg, width=9, joint="curve"); x = 96
    d.text((x, 16), s, font=f_lab, fill=fg)
    return im

def card_front(i):
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], 56, fill=WHITE)
    n = f"0{i + 1}"
    d.text((CW - tw(n, f_num) - 40, CH - 360), n, font=f_num, fill=(236, 242, 250))
    lab = label_pill(f"ERREUR N°{i + 1}", WHITE, CORAL); im.alpha_composite(lab, (60, 70))
    y = 220
    for l in wrap(ERRORS[i][0], f_title, CW - 120):
        d.text((60, y), l, font=f_title, fill=INK); y += 112
    return im

def card_back(i):
    im = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CW - 1, CH - 1], 56, fill=BLUE_DD)
    lab = label_pill("À FAIRE", BLUE_DD, WHITE, check=True); im.alpha_composite(lab, (60, 70))
    lines = wrap(ERRORS[i][1], f_back, CW - 120)
    y = 190 + (CH - 190 - len(lines) * 98) / 2
    for l in lines:
        d.text((60, y), l, font=f_back, fill=WHITE); y += 98
    return im

FRONTS = [card_front(i) for i in range(3)]
BACKS = [card_back(i) for i in range(3)]
CARD_SH = Image.new("RGBA", (CW + 120, CH + 120), (0, 0, 0, 0))
ImageDraw.Draw(CARD_SH).rounded_rectangle([60, 84, CW + 60, CH + 84], 56, fill=(20, 50, 100, 80))
CARD_SH = CARD_SH.filter(ImageFilter.GaussianBlur(24))

f_stamp = font("InterDisplay-Black.otf", 74)
STAMP = Image.new("RGBA", (560, 170), (0, 0, 0, 0)); _s = ImageDraw.Draw(STAMP)
_s.rounded_rectangle([4, 4, 555, 165], 26, outline=CORAL, width=12)
_s.text(((560 - tw("À ÉVITER", f_stamp)) / 2, 34), "À ÉVITER", font=f_stamp, fill=CORAL)
_n = Image.effect_noise((560, 170), 60).point(lambda v: 255 if v > 70 else 120)    # aspect tampon encré
STAMP.putalpha(Image.composite(STAMP.getchannel("A"), Image.new("L", STAMP.size, 0), _n))

CARD_Y = 1010

def error_scene(im, t, i):
    lt = t - seg_start(i)
    pin = ease_out(prog(lt, 0, .45))                          # arrive de la droite en tournant
    pout = ease_in(prog(lt, SEG - .4, .4))                    # repart à gauche
    x = W / 2 + (1 - pin) * 900 - pout * 1000
    rot = (1 - pin) * -12 + pout * 14
    fl = prog(lt, 1.75, .5)                                   # retournement
    sx = abs(math.cos(math.pi * ease_io(fl)))
    face = FRONTS[i] if fl < .5 else BACKS[i]
    lift = math.sin(math.pi * fl) * .06                       # la carte "se soulève" pendant le flip
    paste(im, CARD_SH, 1 + lift, x, CARD_Y + 20, sx=max(sx, .02), rot=rot)
    paste(im, face, 1 + lift, x, CARD_Y, sx=max(sx, .02), rot=rot)
    # tampon
    ps = prog(lt, .75, .28)
    if ps > 0 and fl < .5:
        sc = 2.2 - 1.2 * ease_out(ps); a = ease_out(ps)
        shake = (math.sin(lt * 70) * 8 * (1 - prog(lt, 1.03, .2))) if lt > 1.03 else 0
        paste(im, STAMP, sc * max(sx, .02) if fl > 0 else sc, x + shake, CARD_Y + 270, alpha=a, rot=-9 + rot)

def progress(im, t):
    """Barre de progression façon story, en haut : 3 segments."""
    d = ImageDraw.Draw(im); x0, w, gap, y = 340, 120, 20, 300
    a = clamp((t - T_HOOK_END + .3) / .3) * (1 - prog(t, T_END - .2, .3))
    if a <= 0: return
    for i in range(3):
        xs = x0 + 50 + i * (w + gap)
        d.rounded_rectangle([xs, y, xs + w, y + 14], 7, fill=(20, 60, 120, int(80 * a)))
        p = prog(t, seg_start(i), SEG)
        if p > 0: d.rounded_rectangle([xs, y, xs + max(14, w * p), y + 14], 7, fill=(255, 255, 255, int(255 * a)))

# ---------- accroche ----------
f_h1 = font("InterDisplay-Black.otf", 380)
f_h2 = font("InterDisplay-Black.otf", 150)
f_h3 = font("Inter-ExtraBold.otf", 62)
BIG3 = Image.new("RGBA", (520, 520), (0, 0, 0, 0)); _b = ImageDraw.Draw(BIG3)
_b.ellipse([0, 0, 519, 519], fill=WHITE)
_b.text(((520 - tw("3", f_h1)) / 2, 20), "3", font=f_h1, fill=CORAL)
h2 = text_layer("ERREURS", f_h2)
h3a, h3b = text_layer("à éviter pour vendre", f_h3), text_layer("votre bien", f_h3)

def hook(im, t):
    a = 1 - prog(t, T_HOOK_END - .3, .3)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    paste(lay, BIG3, ease_back(prog(t, .05, .5), 2.4), W / 2, 760, rot=8 * (1 - prog(t, .05, .5)))
    p = ease_out(prog(t, .45, .4)); paste(lay, h2, 1, W / 2 + (1 - p) * 300, 1120, alpha=p)
    p = ease_out(prog(t, .8, .4)); paste(lay, h3a, 1, W / 2, 1270 + (1 - p) * 40, alpha=p)
    p = ease_out(prog(t, .95, .4)); paste(lay, h3b, 1, W / 2, 1350 + (1 - p) * 40, alpha=p)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    im.alpha_composite(lay)

# ---------- écran final : Laura en entier + coordonnées ----------
laura = Image.open("laura_cut2.png").convert("RGBA"); laura = laura.crop(laura.getbbox())
LH = 1060; laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)
f_e1 = font("InterDisplay-Black.otf", 84); f_e2 = font("Inter-Bold.otf", 50)
e1 = text_layer("Vous vendez ?", f_e1)
_cta = "Écrivez-moi VENDRE"
_w = int(tw(_cta, f_e2)) + 90
e2 = Image.new("RGBA", (_w, 104), (0, 0, 0, 0)); _e = ImageDraw.Draw(e2)
_e.rounded_rectangle([0, 0, _w - 1, 103], 52, fill=CORAL)
_e.text((45, 20), _cta, font=f_e2, fill=WHITE)
e3 = text_layer("en commentaire pour un avis de valeur offert", font("Inter-SemiBold.otf", 38))
# carte contact
KW, KH = 520, 470
KARD = Image.new("RGBA", (KW, KH), (0, 0, 0, 0)); _k = ImageDraw.Draw(KARD)
_k.rounded_rectangle([0, 0, KW - 1, KH - 1], 40, fill=WHITE)
_k.rounded_rectangle([0, 0, KW - 1, 24], 12, fill=CORAL); _k.rectangle([0, 12, KW - 1, 30], fill=WHITE)
def kt(y, s, f, c): _k.text(((KW - tw(s, f)) / 2, y), s, font=f, fill=c)
kt(56, "Laura Alvaro", font("InterDisplay-Black.otf", 58), INK)
kt(132, "Conseillère en immobilier iad", font("Inter-Medium.otf", 28), (100, 115, 135))
kt(196, "07 50 40 80 37", font("InterDisplay-Black.otf", 60), CORAL)
_k.line([(70, 290), (KW - 70, 290)], fill=(225, 230, 238), width=3)
kt(318, "laura.alvaro@iadfrance.fr", font("Inter-SemiBold.otf", 30), INK)
kt(372, "@laura.alvaro.iadfrance", font("Inter-SemiBold.otf", 30), INK)

def ending(im, t):
    lt = t - T_END
    p = ease_out(prog(lt, .05, .45)); paste(im, e1, 1, W / 2, 470 + (1 - p) * 40, alpha=p)
    paste(im, e2, ease_back(prog(lt, .3, .45)), W / 2, 590, rot=-2)
    p = ease_out(prog(lt, .55, .4)); paste(im, e3, 1, W / 2, 700, alpha=p)
    pl = ease_out(prog(lt, .2, .8))
    im.alpha_composite(laura, (int(-70 - (1 - pl) * 700), H - LH + 10))
    paste(im, KARD, ease_back(prog(lt, .7, .5)), W - 40 - KW / 2, 1150, rot=3 * (1 - prog(lt, .7, .5)))

def frame(t):
    im = BG.copy()
    im.alpha_composite(LOGO, (80, 250))
    if t < T_HOOK_END: hook(im, t)
    for i in range(3):
        if seg_start(i) <= t < seg_start(i) + SEG: error_scene(im, t, i)
    progress(im, t)
    if t >= T_END: ending(im, t)
    return im.convert("RGB")

def cover():
    im = BG.copy(); im.alpha_composite(LOGO, (80, 300))
    paste(im, BIG3, .78, W / 2, 620)
    paste(im, STAMP, .72, 790, 430, rot=-12)
    paste(im, text_layer("ERREURS", font("InterDisplay-Black.otf", 160)), 1, W / 2, 930)
    paste(im, text_layer("à éviter pour vendre", font("Inter-ExtraBold.otf", 68)), 1, W / 2, 1065)
    paste(im, text_layer("votre bien", font("Inter-ExtraBold.otf", 68)), 1, W / 2, 1150)
    lc = laura.resize((int(laura.width * .64), int(LH * .64)), Image.LANCZOS)
    im.alpha_composite(lc, (int(W / 2 - lc.width / 2), H - lc.height + 10))
    im.convert("RGB").save(COVER)

if __name__ == "__main__":
    if "--png" in sys.argv:
        for x in sys.argv[2:]: frame(float(x)).save(f"tv_{x}.png")
        cover(); sys.exit()
    cover()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT, COVER)
