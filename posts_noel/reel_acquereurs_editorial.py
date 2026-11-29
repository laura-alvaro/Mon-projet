#!/usr/bin/env python3
"""Reel iad - recherches d'acquéreurs, style ÉDITORIAL (Laura Alvaro). 1080x1920, 15 s + photo de couverture.
Charte : CHARTE_IAD.md (bleu #6DB2ED/#599ADC, corail #E0735F, blanc)."""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 15.0
OUT = "reel_acquereurs_editorial.mp4"
COVER = "reel_acquereurs_editorial_couverture.png"
I = "/usr/share/fonts/opentype/inter/"; LS = "/usr/share/fonts/truetype/liberation/"
def inter(n, s): return ImageFont.truetype(I + n, s)
def serif(s, bold=True): return ImageFont.truetype(LS + ("LiberationSerif-BoldItalic.ttf" if bold else "LiberationSerif-Italic.ttf"), s)

BLUE, BLUE_D = (109, 178, 237), (89, 154, 220)
CORAL = (224, 115, 95)
WHITE = (255, 255, 255)
PAPER = (250, 248, 245)
INK = (38, 78, 128)
random.seed(9)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_io(x): return 3 * x * x - 2 * x ** 3
def ease_back(x, s=1.6):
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

def txt(s, f, col, spacing=0):
    """Texte en calque ; spacing = interlettrage (petits labels en capitales)."""
    if spacing:
        w = int(sum(tw(c, f) + spacing for c in s)) + 20
        im = Image.new("RGBA", (w, int(f.size * 1.4)), (0, 0, 0, 0)); d = ImageDraw.Draw(im); x = 6
        for c in s: d.text((x, 4), c, font=f, fill=col); x += tw(c, f) + spacing
        return im
    im = Image.new("RGBA", (int(tw(s, f)) + 24, int(f.size * 1.35)), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((8, 4), s, font=f, fill=col)
    return im

def reveal_up(base, layer, p, cx, cy):
    """Révélation par masque : le texte monte depuis une ligne invisible (effet magazine)."""
    if p <= 0: return
    h = layer.height; off = int((1 - ease_out(p)) * h)
    crop = Image.new("RGBA", layer.size, (0, 0, 0, 0)); crop.alpha_composite(layer.crop((0, 0, layer.width, h - off)), (0, off))
    base.alpha_composite(crop, (int(cx - layer.width / 2), int(cy - h / 2)))

def solid(c): return Image.new("RGBA", (W, H), (*c, 255))
g = Image.linear_gradient("L").resize((W, H))
BG_BLUE = Image.composite(Image.new("RGB", (W, H), BLUE_D), Image.new("RGB", (W, H), BLUE), g).convert("RGBA")
BG_PAPER = solid(PAPER)

f_label = inter("Inter-Bold.otf", 30)
f_logo, f_logo2 = inter("InterDisplay-Black.otf", 84), inter("Inter-Bold.otf", 22)
def logo(col):
    im = Image.new("RGBA", (260, 140), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((0, -8), "iad", font=f_logo, fill=col); d.text((4, 96), "IMMOBILIER", font=f_logo2, fill=col)
    return im
LOGO_W, LOGO_B = logo(WHITE), logo(BLUE_D)

# ---------- transitions : bandes verticales ----------
TR = [3.5, 7.5, 10.8]; NB = 6
SWITCH = [a + .5 for a in TR]
def stripes(im, t):
    d = ImageDraw.Draw(im); bw = W / NB
    for a in TR:
        if not (a <= t <= a + 1.0): continue
        for i in range(NB):
            c = CORAL if i % 2 else BLUE_D
            p1 = ease_io(prog(t, a + i * .04, .3)); p2 = ease_io(prog(t, a + .5 + i * .04, .3))
            top, bot = p2 * H, p1 * H
            if bot > top: d.rectangle([i * bw - 1, top, (i + 1) * bw + 1, bot], fill=c)

# ---------- ÉCRAN 1 : carte + texte qui s'écrit ----------
lab1 = txt("LA QUESTION DU JOUR", f_label, CORAL, spacing=7)
CW, CH = 900, 760
f_s1, f_b1 = serif(92), inter("InterDisplay-Black.otf", 104)
LINES1 = [("Si vous pouviez", f_s1), ("choisir votre", f_s1), ("PROCHAIN", f_b1), ("CHEZ-VOUS…", f_b1)]
N1 = sum(len(s) for s, _ in LINES1)

def scene1(im, t):
    im.alpha_composite(LOGO_B, (80, 250))
    reveal_up(im, lab1, prog(t, .1, .5), W / 2, 520)
    p = ease_out(prog(t, .25, .55))
    if p <= 0: return
    card = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); d = ImageDraw.Draw(card)
    d.rectangle([0, 0, CW - 1, CH - 1], fill=BLUE)
    d.rectangle([0, 0, 18, CH - 1], fill=CORAL)                         # filet corail à gauche
    n = int(clamp((t - .8) / 2.2) * N1); y = 70; cur = None
    for s, f in LINES1:
        k = min(len(s), max(0, n)); n -= len(s)
        if k: d.text((80, y), s[:k], font=f, fill=WHITE); cur = (80 + tw(s[:k], f) + 8, y, f.size)
        y += int(f.size * 1.22) + (14 if f is f_b1 else 0)
    if cur and (t < 3.0 or int(t * 3) % 2 == 0):
        d.rectangle([cur[0], cur[1] + 12, cur[0] + 7, cur[1] + cur[2]], fill=CORAL)
    pu = ease_out(prog(t, 3.0, .4))                                      # soulignement corail
    if pu > 0: d.rectangle([80, CH - 92, 80 + 700 * pu, CH - 78], fill=CORAL)
    # la carte s'ouvre verticalement depuis sa ligne centrale
    hh = max(2, int(CH * p))
    card = card.crop((0, (CH - hh) // 2, CW, (CH + hh) // 2))
    sh = Image.new("RGBA", (CW + 80, hh + 80), (0, 0, 0, 0))
    ImageDraw.Draw(sh).rectangle([40, 56, CW + 40, hh + 56], fill=(20, 60, 110, 60))
    im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(16)), (int(W / 2 - CW / 2 - 40), int(980 - hh / 2 - 40)))
    im.alpha_composite(card, (int(W / 2 - CW / 2), int(980 - hh / 2)))

# ---------- ÉCRAN 2 : liste éditoriale + cases ----------
lab2 = txt("POUR VOUS TROUVER LE BON BIEN", f_label, WHITE, spacing=6)
f_num, f_row = serif(96), inter("Inter-ExtraBold.otf", 60)
ROWS = [("01", ["Votre commune"]), ("02", ["Votre budget max"]), ("03", ["Votre critère", "indispensable"])]
ROW_Y = [700, 930, 1160]

def checkbox(d, x, y, s, p):
    if p <= 0:
        d.rectangle([x, y, x + s, y + s], outline=WHITE, width=7); return
    d.rectangle([x, y, x + s, y + s], fill=WHITE)
    a, b = clamp(p * 2), clamp(p * 2 - 1)
    p1, p2, p3 = (x + s * .2, y + s * .52), (x + s * .42, y + s * .74), (x + s * .82, y + s * .28)
    d.line([p1, (p1[0] + (p2[0] - p1[0]) * a, p1[1] + (p2[1] - p1[1]) * a)], fill=CORAL, width=12)
    if b > 0: d.line([p2, (p2[0] + (p3[0] - p2[0]) * b, p2[1] + (p3[1] - p2[1]) * b)], fill=CORAL, width=12)

def scene2(im, t):
    im.alpha_composite(LOGO_W, (80, 250))
    lt = t - SWITCH[0]
    reveal_up(im, lab2, prog(lt, .05, .45), W / 2, 520)
    d = ImageDraw.Draw(im)
    for i, (num, lines) in enumerate(ROWS):
        y = ROW_Y[i]; a = .3 + i * .7
        pl = ease_out(prog(lt, a - .15, .5))                              # filet blanc qui se trace
        if pl > 0: d.line([(90, y - 40), (90 + (W - 180) * pl, y - 40)], fill=(255, 255, 255, 150), width=3)
        pr = prog(lt, a, .45)
        if pr <= 0: continue
        lay = Image.new("RGBA", (W, 200), (0, 0, 0, 0)); ld = ImageDraw.Draw(lay)
        checkbox(ld, 90, 30, 92, prog(lt, a + .4, .35))
        ld.text((225, 8), num, font=f_num, fill=(255, 255, 255, 140))
        for k, l in enumerate(lines):
            ld.text((380, 34 + k * 74 - (20 if len(lines) > 1 else 0)), l, font=f_row, fill=WHITE)
        dx = (1 - ease_out(pr)) * 120
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * ease_out(pr))))
        im.alpha_composite(lay, (int(dx), y))

# ---------- ÉCRAN 3 : appel à l'action ----------
lab3 = txt("ACQUÉREURS", f_label, CORAL, spacing=8)
f_s3, f_b3 = serif(84), inter("InterDisplay-Black.otf", 120)
s3a, s3b = txt("Vous cherchez à acheter", f_s3, INK), txt("autour de", f_s3, INK)
s3c, s3d = txt("HUSSIGNY-", f_b3, CORAL), txt("GODBRANGE ?", f_b3, CORAL)
f_pill = inter("Inter-ExtraBold.otf", 50)
_pw = int(tw("Dites-moi en commentaire", f_pill)) + 100
pill3 = Image.new("RGBA", (_pw, 104), (0, 0, 0, 0))
ImageDraw.Draw(pill3).rectangle([0, 0, _pw - 1, 103], fill=BLUE)
ImageDraw.Draw(pill3).text((50, 20), "Dites-moi en commentaire", font=f_pill, fill=WHITE)
s3e = txt("ce que vous cherchez.", serif(72), INK)

def scene3(im, t):
    im.alpha_composite(LOGO_B, (80, 250))
    lt = t - SWITCH[1]
    reveal_up(im, lab3, prog(lt, .05, .4), W / 2, 500)
    reveal_up(im, s3a, prog(lt, .15, .45), W / 2, 610)
    reveal_up(im, s3b, prog(lt, .35, .45), W / 2, 715)
    for k, (l, y) in enumerate([(s3c, 870), (s3d, 1030)]):              # glisse depuis les côtés
        p = ease_out(prog(lt, .6 + k * .2, .5)); x = W / 2 + (1 - p) * (-W if k == 0 else W)
        paste(im, l, 1, x, y)
    paste(im, pill3, ease_back(prog(lt, 1.4, .45)), W / 2, 1210, rot=-2)
    reveal_up(im, s3e, prog(lt, 1.7, .45), W / 2, 1335)

# ---------- ÉCRAN 4 : Laura en entier + coordonnées ----------
laura = Image.open("laura_cut2.png").convert("RGBA"); laura = laura.crop(laura.getbbox())
LH = 1010; laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)
f_nm, f_tt = serif(96), inter("Inter-SemiBold.otf", 36)
nm = txt("Laura Alvaro", f_nm, WHITE)
tt = txt("Conseillère en immobilier iad", f_tt, WHITE)
f_tel = inter("InterDisplay-Black.otf", 74)
_tw = int(tw("07 50 40 80 37", f_tel)) + 90
tel = Image.new("RGBA", (_tw, 124), (0, 0, 0, 0))
ImageDraw.Draw(tel).rectangle([0, 0, _tw - 1, 123], fill=CORAL)
ImageDraw.Draw(tel).text((45, 14), "07 50 40 80 37", font=f_tel, fill=WHITE)
f_ct = inter("Inter-SemiBold.otf", 36)
mail, insta = txt("laura.alvaro@iadfrance.fr", f_ct, WHITE), txt("@laura.alvaro.iadfrance", f_ct, WHITE)

def scene4(im, t):
    lt = t - SWITCH[2]
    d = ImageDraw.Draw(im)
    # grand disque blanc derrière Laura
    r = 470 * ease_out(prog(lt, .1, .7))
    if r > 2: d.ellipse([W / 2 - r, 1480 - r, W / 2 + r, 1480 + r], fill=(255, 255, 255, 60))
    im.alpha_composite(LOGO_W, (80, 250))
    reveal_up(im, nm, prog(lt, .1, .5), W / 2, 470)
    reveal_up(im, tt, prog(lt, .3, .45), W / 2, 560)
    paste(im, tel, ease_back(prog(lt, .55, .45)), W / 2, 680, rot=-2)
    reveal_up(im, mail, prog(lt, .8, .4), W / 2, 790)
    reveal_up(im, insta, prog(lt, .95, .4), W / 2, 845)
    pl = ease_out(prog(lt, .25, .9))
    if pl > 0:
        im.alpha_composite(laura, (int(W / 2 - laura.width / 2 + 30), int(H - LH + 10 + (1 - pl) * 900)))

def frame(t):
    if t < SWITCH[0]:   im = BG_PAPER.copy(); scene1(im, t)
    elif t < SWITCH[1]: im = BG_BLUE.copy(); scene2(im, t)
    elif t < SWITCH[2]: im = BG_PAPER.copy(); scene3(im, t)
    else:               im = BG_BLUE.copy(); scene4(im, t)
    stripes(im, t)
    return im.convert("RGB")

# ---------- photo de couverture ----------
def cover():
    im = BG_PAPER.copy(); d = ImageDraw.Draw(im)
    d.rectangle([0, 1030, W, H], fill=BLUE)                               # bloc bleu bas
    d.ellipse([W / 2 - 430, 1080, W / 2 + 430, 1940], fill=BLUE_D)
    im.alpha_composite(LOGO_B, (80, 300))
    paste(im, txt("ACQUÉREURS", f_label, CORAL, spacing=8), 1, W / 2, 470)
    paste(im, txt("Vous cherchez", serif(96), INK), 1, W / 2, 575)
    paste(im, txt("à acheter autour de", serif(80), INK), 1, W / 2, 675)
    paste(im, txt("HUSSIGNY-", inter("InterDisplay-Black.otf", 118), CORAL), 1, W / 2, 815)
    paste(im, txt("GODBRANGE ?", inter("InterDisplay-Black.otf", 118), CORAL), 1, W / 2, 955)
    lc = laura.resize((int(laura.width * 0.86), int(LH * 0.86)), Image.LANCZOS)
    im.alpha_composite(lc, (int(W / 2 - lc.width / 2 + 30), 1080))
    im.convert("RGB").save(COVER)

if __name__ == "__main__":
    if "--png" in sys.argv:
        for tt_ in [float(x) for x in sys.argv[2:]]: frame(tt_).save(f"ev_{tt_}.png")
        cover(); sys.exit()
    cover()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT, COVER)
