#!/usr/bin/env python3
"""Reel iad - récolter des recherches d'acquéreurs (Laura Alvaro). 1080x1920, 12 s. Charte : CHARTE_IAD.md"""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 12.0
OUT = "reel_recherche_acquereurs.mp4"
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)

BLUE, BLUE_D = (109, 178, 237), (89, 154, 220)   # #6DB2ED -> #599ADC
CORAL = (224, 115, 95)                          # #E0735F
WHITE = (255, 255, 255)
INK = (38, 78, 128)                             # bleu foncé pour texte sur blanc
random.seed(5)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_back(x, s=1.7):
    x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
TMP = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def tw(s, f): return TMP.textlength(s, font=f)

def paste(base, layer, sc, cx, cy, alpha=1.0, rot=0):
    if sc <= 0.01 or alpha <= 0.01: return
    l = layer.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else layer
    if abs(sc - 1) > 0.001:
        l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.BICUBIC)
    if alpha < 0.999:
        l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * alpha)))
    base.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

def text_layer(s, f, col=WHITE, shadow=True):
    im = Image.new("RGBA", (int(tw(s, f)) + 30, int(f.size * 1.32)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if shadow: d.text((10, 11), s, font=f, fill=(20, 60, 110, 80))
    d.text((7, 4), s, font=f, fill=col)
    return im

def pill(s, f, fg, bg, h=None, pad=48):
    h = h or int(f.size * 1.75)
    w = int(tw(s, f)) + 2 * pad
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bg)
    d.text((pad, (h - f.size) / 2 - f.size * .12), s, font=f, fill=fg)
    return im

# ---------- fond ----------
g = Image.linear_gradient("L").resize((W, H))
BG = Image.composite(Image.new("RGB", (W, H), BLUE_D), Image.new("RGB", (W, H), BLUE), g).convert("RGBA")
f_logo, f_logo2 = font("InterDisplay-Black.otf", 104), font("Inter-Bold.otf", 26)
LOGO = Image.new("RGBA", (300, 170), (0, 0, 0, 0)); _d = ImageDraw.Draw(LOGO)
_d.text((0, -10), "iad", font=f_logo, fill=WHITE); _d.text((4, 118), "IMMOBILIER", font=f_logo2, fill=WHITE)

def outline_house(sz, a):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = (255, 255, 255, a)
    d.line([(sz * .08, sz * .5), (sz * .5, sz * .12), (sz * .92, sz * .5)], fill=c, width=6, joint="curve")
    d.rectangle([sz * .2, sz * .45, sz * .8, sz * .9], outline=c, width=6)
    d.rectangle([sz * .42, sz * .62, sz * .58, sz * .9], outline=c, width=6)
    return im
deco = [(random.uniform(60, W - 60), random.uniform(200, H - 100), outline_house(random.choice([70, 90, 120]), 45),
         random.uniform(0, 6.28), random.uniform(8, 20)) for _ in range(9)]
dots = [(random.uniform(0, W), random.uniform(0, H), random.uniform(3, 6)) for _ in range(35)]

def background(t):
    im = BG.copy(); d = ImageDraw.Draw(im)
    for x, y, r in dots:
        yy = (y - 25 * t) % H
        d.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 70))
    for x, y, hs, ph, v in deco:
        paste(im, hs, 1, x + 10 * math.sin(t * .6 + ph), (y - v * t) % H, rot=6 * math.sin(t * .8 + ph))
    im.alpha_composite(LOGO, (80, 250))
    return im

# ---------- ÉCRAN 1 : la carte qui s'écrit ----------
CW, CH = 860, 640
f_card = font("Inter-ExtraBold.otf", 72)
CARD_LINES = ["Si vous pouviez", "choisir votre", "prochain chez-vous…"]
card_bg = Image.new("RGBA", (CW + 80, CH + 80), (0, 0, 0, 0))
ImageDraw.Draw(card_bg).rounded_rectangle([40, 56, CW + 40, CH + 56], 48, fill=(20, 60, 110, 70))
card_bg = card_bg.filter(ImageFilter.GaussianBlur(18))
cd = ImageDraw.Draw(card_bg)
cd.rounded_rectangle([40, 40, CW + 39, CH + 39], 48, fill=WHITE)
# petite clé corail en haut de la carte
kx, ky = 40 + CW / 2, 40 + 115
cd.ellipse([kx - 95, ky - 40, kx - 15, ky + 40], outline=CORAL, width=14)
cd.rounded_rectangle([kx - 22, ky - 8, kx + 95, ky + 8], 6, fill=CORAL)
cd.rectangle([kx + 50, ky + 4, kx + 64, ky + 32], fill=CORAL)
cd.rectangle([kx + 76, ky + 4, kx + 90, ky + 26], fill=CORAL)
TOTAL = sum(len(l) for l in CARD_LINES)

def screen1(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    p = ease_back(prog(t, .15, .6))
    if p <= 0: return lay
    c = card_bg.copy(); d = ImageDraw.Draw(c)
    n = int(clamp((t - .8) / 2.3) * TOTAL)       # écriture lettre par lettre 0,8 s -> 3,1 s
    y = 40 + 230
    cur_xy = None
    for l in CARD_LINES:
        k = min(len(l), max(0, n)); n -= len(l)
        part = l[:k]
        x0 = 40 + (CW - tw(l, f_card)) / 2       # lignes centrées sur leur longueur finale
        d.text((x0, y), part, font=f_card, fill=INK)
        if k > 0:
            cur_xy = (x0 + tw(part, f_card) + 6, y)   # curseur après la dernière lettre écrite
        y += 100
    if cur_xy and (t < 3.1 or int(t * 3) % 2 == 0):
        d.rectangle([cur_xy[0], cur_xy[1] + 10, cur_xy[0] + 6, cur_xy[1] + 84], fill=CORAL)
    paste(lay, c, p, W / 2, 900, rot=(1 - p) * 8)
    return lay

# ---------- ÉCRAN 2 : les cases à cocher ----------
f_row = font("Inter-ExtraBold.otf", 56)
f_hd = font("Inter-ExtraBold.otf", 64)
head2 = pill("Dites-moi :", f_hd, WHITE, CORAL, pad=56)
ROWS = ["Votre commune", "Votre budget max", "Votre critère indispensable"]
RW, RH = 900, 150
def row(s, checked):
    im = Image.new("RGBA", (RW, RH), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, RW - 1, RH - 1], 40, fill=WHITE)
    bx, by, bs = 34, (RH - 82) / 2, 82
    if checked <= 0:
        d.rounded_rectangle([bx, by, bx + bs, by + bs], 18, outline=CORAL, width=7)
    else:
        d.rounded_rectangle([bx, by, bx + bs, by + bs], 18, fill=CORAL)
        # coche dessinée progressivement
        p1 = (bx + 18, by + 43); p2 = (bx + 35, by + 60); p3 = (bx + 65, by + 24)
        a = clamp(checked * 2); b = clamp(checked * 2 - 1)
        m1 = (p1[0] + (p2[0] - p1[0]) * a, p1[1] + (p2[1] - p1[1]) * a)
        d.line([p1, m1], fill=WHITE, width=11)
        if b > 0:
            m2 = (p2[0] + (p3[0] - p2[0]) * b, p2[1] + (p3[1] - p2[1]) * b)
            d.line([p2, m2], fill=WHITE, width=11)
    fs = f_row if tw(s, f_row) < RW - 190 else font("Inter-ExtraBold.otf", 46)
    d.text((150, (RH - fs.size) / 2 - fs.size * .12), s, font=fs, fill=INK)
    return im

def screen2(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lt = t - 4
    paste(lay, head2, ease_back(prog(lt, .1, .45)), W / 2, 600, rot=-3)
    for i, s in enumerate(ROWS):
        pin = ease_out(prog(lt, .35 + i * .7, .45))
        if pin <= 0: continue
        chk = prog(lt, .75 + i * .7, .35)
        sc = 1 + .05 * math.sin(math.pi * chk) if chk < 1 else 1
        x = W / 2 + (1 - pin) * 700
        paste(lay, row(s, chk), sc, x, 820 + i * 190, alpha=pin)
    return lay

# ---------- ÉCRAN 3 : appel à l'action (grand espace libre en bas) ----------
f3 = font("Inter-ExtraBold.otf", 70)
f3c = font("InterDisplay-Black.otf", 72)
l1 = text_layer("Vous cherchez à acheter", f3)
l2 = text_layer("autour de", f3)
l3 = pill("Hussigny-Godbrange ?", f3c, WHITE, CORAL, pad=48)
l4 = pill("Dites-moi", f3, CORAL, WHITE, pad=44)
l5 = text_layer("ce que vous cherchez.", f3)

def screen3(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); lt = t - 8
    for l, y, d0 in [(l1, 585, .1), (l2, 680, .3)]:
        p = ease_out(prog(lt, d0, .45)); paste(lay, l, 1, W / 2, y + (1 - p) * 40, alpha=p)
    paste(lay, l3, ease_back(prog(lt, .55, .5)), W / 2, 805, rot=-3)
    paste(lay, l4, ease_back(prog(lt, 1.3, .5)), W / 2, 960, rot=-2)
    p = ease_out(prog(lt, 1.55, .45)); paste(lay, l5, 1, W / 2, 1062 + (1 - p) * 40, alpha=p)
    # petite flèche vers la zone du sticker (zone ~1150-1650 laissée vide)
    pa = ease_out(prog(lt, 2.2, .4))
    if pa > 0:
        d = ImageDraw.Draw(lay); y = 1155 + 12 * math.sin(lt * 4)
        d.line([(W / 2 - 30, y - 14), (W / 2, y + 16), (W / 2 + 30, y - 14)], fill=(255, 255, 255, int(230 * pa)), width=9, joint="curve")
    return lay

# ---------- photo + coordonnées (visibles toute la vidéo) ----------
lau = Image.open("laura_cut2.png").convert("RGBA"); lau = lau.crop(lau.getbbox())
_s = int(lau.width * .62); _x = int(lau.width * .22)
AV = 160
_face = Image.new("RGBA", (AV, AV), (*WHITE, 255)); _face.alpha_composite(lau.crop((_x, 0, _x + _s, _s)).resize((AV, AV), Image.LANCZOS))
_m = Image.new("L", (AV, AV), 0); ImageDraw.Draw(_m).ellipse([0, 0, AV - 1, AV - 1], fill=255)
AVATAR = Image.new("RGBA", (AV + 16, AV + 16), (0, 0, 0, 0))
ImageDraw.Draw(AVATAR).ellipse([0, 0, AV + 15, AV + 15], fill=WHITE)
ImageDraw.Draw(AVATAR).ellipse([3, 3, AV + 12, AV + 12], outline=CORAL, width=5)
AVATAR.paste(_face, (8, 8), _m)
f_nm = font("Inter-ExtraBold.otf", 28)
NAME = text_layer("Laura Alvaro", f_nm)
BW, BH = 940, 140
BAR = Image.new("RGBA", (BW, BH), (0, 0, 0, 0)); _b = ImageDraw.Draw(BAR)
_b.rounded_rectangle([0, 0, BW - 1, BH - 1], 36, fill=WHITE)
_b.rounded_rectangle([0, 0, 22, BH - 1], 11, fill=CORAL)
_f1, _f2 = font("Inter-ExtraBold.otf", 50), font("Inter-SemiBold.otf", 30)
_t1 = "07 50 40 80 37"; _t2 = "laura.alvaro@iadfrance.fr  ·  @laura.alvaro.iadfrance"
_b.text(((BW - tw(_t1, _f1)) / 2, 14), _t1, font=_f1, fill=CORAL)
_b.text(((BW - tw(_t2, _f2)) / 2, 84), _t2, font=_f2, fill=INK)

def identity(im, t):
    p = ease_back(prog(t, .3, .5))
    paste(im, AVATAR, p, W - 80 - AV / 2, 250 + AV / 2)
    paste(im, NAME, 1, W - 80 - AV / 2, 250 + AV + 40, alpha=clamp((t - .5) / .4))
    pb = ease_out(prog(t, .5, .5))
    paste(im, BAR, 1, W / 2, 1675 + (1 - pb) * 250, alpha=pb)

def frame(t):
    im = background(t)
    for fn, v in [(screen1, 1 - prog(t, 3.65, .35)),
                  (screen2, prog(t, 4, .35) * (1 - prog(t, 7.65, .35))),
                  (screen3, prog(t, 8, .35))]:
        if v > 0:
            lay = fn(t)
            if v < 1: lay.putalpha(lay.getchannel("A").point(lambda x: int(x * v)))
            im.alpha_composite(lay)
    identity(im, t)
    return im.convert("RGB")

if __name__ == "__main__":
    if "--png" in sys.argv:
        for tt in [float(x) for x in sys.argv[2:]]: frame(tt).save(f"rv_{tt}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT)
