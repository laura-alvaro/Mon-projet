#!/usr/bin/env python3
"""Reel iad - « Je ne lâche rien jusqu'à la signature » : l'image de Laura animée. 1080x1920, 12 s + couverture.
Style : photo plein écran + typo qui claque + éclat VENDU + confettis. Charte : CHARTE_IAD.md"""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 12.0
OUT, COVER = "reel_vendu.mp4", "reel_vendu_couverture.png"
I = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(I + n, s)
BLUE, CORAL, WHITE, GOLD = (109, 178, 237), (224, 115, 95), (255, 255, 255), (247, 201, 72)
random.seed(21)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_in(x): return x ** 3
def ease_io(x): return 3 * x * x - 2 * x ** 3
def ease_back(x, s=1.7):
    x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
TMP = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
def tw(s, f): return TMP.textlength(s, font=f)

SRC = Image.open("vendu_ciel_propre.png").convert("RGB")
S = W / SRC.width                                   # 941 -> 1080
BIG = SRC.resize((int(SRC.width * S * 1.12), int(SRC.height * S * 1.12)), Image.LANCZOS).convert("RGBA")

def photo(t):
    """Zoom arrière d'entrée puis très lente poussée (effet caméra)."""
    z = 1.12 - .12 * ease_out(prog(t, 0, 1.2)) + .035 * prog(t, 1.2, DUR - 1.2)
    w, h = int(W * z), int(H * z)
    im = BIG.resize((w, h), Image.BICUBIC) if abs(z - 1.12) > .001 else BIG
    x, y = (w - W) // 2, int((h - H) * .55)
    return im.crop((x, y, x + W, y + H)), z

def shadow_text(s, f, col=WHITE):
    w, h = int(tw(s, f)) + 40, int(f.size * 1.35)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    sh = Image.new("RGBA", (w, h), (0, 0, 0, 0)); ImageDraw.Draw(sh).text((14, 14), s, font=f, fill=(10, 40, 90, 120))
    lay.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    ImageDraw.Draw(lay).text((10, 6), s, font=f, fill=col)
    return lay

def put(base, lay, x, y, a=1.0, rot=0, sc=1.0):
    if a <= .01 or sc <= .01: return
    l = lay.rotate(rot, resample=Image.BICUBIC, expand=True) if rot else lay
    if sc != 1: l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.BICUBIC)
    if a < 1: l = l.copy(); l.putalpha(l.getchannel("A").point(lambda v: int(v * a)))
    base.alpha_composite(l, (int(x - l.width / 2), int(y - l.height / 2)))

# ---------- titre (réécrit en animé, incliné comme sur l'image) ----------
ROT = 4
def fit(txt, maxw, start):
    sz = start
    while tw(txt, font("InterDisplay-Black.otf", sz)) > maxw: sz -= 2
    return font("InterDisplay-Black.otf", sz)
_fb = fit("JUSQU'À LA SIGNATURE", 900, 110)
T1 = shadow_text("ACHAT - VENTE", font("InterDisplay-Black.otf", int(_fb.size * .64)))
T2 = shadow_text("JE NE LÂCHE RIEN", _fb)
T3 = shadow_text("JUSQU'À LA SIGNATURE", _fb)
LX = 70                                         # alignement à gauche
POS = [(T1, LX + T1.width / 2, 320), (T2, LX + T2.width / 2, 420), (T3, LX + T3.width / 2, 520)]
UL_X0 = LX + T3.width * .48; UL_LEN = T3.width * .5; UL_Y = 595
def headline(im, t):
    out = ease_in(prog(t, 8.2, .5))                                   # sortie vers le haut
    for k, ((L, x, y), d0) in enumerate(zip(POS, (.5, .8, 1.15))):
        p = ease_back(prog(t, d0, .45), 1.4)
        if p <= 0: continue
        put(im, L, x - (1 - p) * 900, y - out * 500, a=min(1, p) * (1 - out), rot=ROT)
    # trait corail qui souligne "SIGNATURE"
    pu = ease_out(prog(t, 1.7, .45)) * (1 - out)
    if pu > 0:
        d = ImageDraw.Draw(im); x0, y0 = UL_X0, UL_Y - out * 500
        x1 = x0 + UL_LEN * pu; dy = -math.tan(math.radians(ROT)) * (x1 - x0)
        d.line([(x0, y0), (x1, y0 + dy)], fill=CORAL, width=16)

# ---------- éclat sur le panneau VENDU + confettis ----------
def sx(p): return [(x * S, y * S) for x, y in p]
SIGN = sx([(150, 1290), (870, 985), (941, 1010), (941, 1672), (115, 1672)])
SIGN_MASK = Image.new("L", (W, H), 0); ImageDraw.Draw(SIGN_MASK).polygon(SIGN, fill=255)
BAND = sx([(110, 1600), (941, 1360), (941, 1500), (120, 1672)])        # bandeau « Contactez-moi »
BAND_MASK = Image.new("L", (W, H), 0); ImageDraw.Draw(BAND_MASK).polygon(BAND, fill=255)
BAND_MASK = BAND_MASK.filter(ImageFilter.GaussianBlur(8))

def shine(im, t, start, mask, alpha=120, width=140):
    p = prog(t, start, .7)
    if not 0 < p < 1: return
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    x = -300 + p * (W + 600)
    d.polygon([(x, 900), (x + width, 900), (x + width - 400, H), (x - 400, H)], fill=(255, 255, 255, alpha))
    lay = lay.filter(ImageFilter.GaussianBlur(14))
    lay.putalpha(Image.composite(lay.getchannel("A"), Image.new("L", (W, H), 0), mask))
    im.alpha_composite(lay)

BURST = 2.6
CONF = [dict(x=random.uniform(0, W), y0=random.uniform(-700, -30), v=random.uniform(380, 650),
             c=random.choice([CORAL, WHITE, BLUE, GOLD, (52, 112, 186)]), s=random.uniform(12, 22),
             r=random.uniform(0, 6.28), sw=random.uniform(20, 60)) for _ in range(140)]
def confetti(im, t):
    dt = t - BURST
    if not 0 < dt < 5.5: return
    d = ImageDraw.Draw(im)
    for c in CONF:
        y = c["y0"] + c["v"] * dt
        if y < -30 or y > H + 30: continue
        x = c["x"] + c["sw"] * math.sin(dt * 2.5 + c["r"])
        s, ang = c["s"], c["r"] + dt * 3
        sq = abs(math.cos(dt * 6 + c["r"]))
        pts = [(x + s * math.cos(ang + k * math.pi / 2 + .6) * (sq if k % 2 else .55),
                y + s * math.sin(ang + k * math.pi / 2 + .6) * (sq if k % 2 else .55)) for k in range(4)]
        d.polygon(pts, fill=c["c"])

# ---------- fin : coordonnées dans le ciel (sans encadré) ----------
f_nm, f_tt = font("InterDisplay-Black.otf", 96), font("Inter-SemiBold.otf", 40)
f_tel, f_ct = font("InterDisplay-Black.otf", 88), font("Inter-Bold.otf", 40)
E = [(shadow_text("Laura Alvaro", f_nm), 330, 8.6), (shadow_text("Conseillère en immobilier iad", f_tt), 425, 8.8),
     (shadow_text("07 50 40 80 37", f_tel), 545, 9.05), (shadow_text("laura.alvaro@iadfrance.fr", f_ct), 655, 9.3),
     (shadow_text("@laura.alvaro.iadfrance", f_ct), 712, 9.45)]
def ending(im, t):
    # léger voile bleu en haut pour la lisibilité
    a = ease_out(prog(t, 8.4, .6))
    if a > 0:
        v = Image.new("RGBA", (W, 900), (0, 0, 0, 0)); dv = ImageDraw.Draw(v)
        for y in range(900): dv.line([(0, y), (W, y)], fill=(40, 100, 180, int(110 * a * (1 - y / 900))))
        im.alpha_composite(v)
    for L, y, d0 in E:
        p = ease_out(prog(t, d0, .45)); put(im, L, W / 2, y + (1 - p) * 50, a=p)
    pl = ease_out(prog(t, 9.2, .4))
    if pl > 0:
        d = ImageDraw.Draw(im); w = 330 * pl
        d.rounded_rectangle([W / 2 - w / 2, 600, W / 2 + w / 2, 612], 6, fill=CORAL)

def frame(t):
    im, z = photo(t)
    shine(im, t, BURST - .1, SIGN_MASK)                                 # éclat sur VENDU
    for k in range(3): shine(im, t, 4.3 + k * 1.6, BAND_MASK, alpha=150, width=110)   # le bandeau brille
    # flash blanc bref au moment du VENDU
    f = max(0, 1 - abs(t - BURST) / .18)
    if f > 0: im.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, int(90 * f))))
    headline(im, t)
    confetti(im, t)
    ending(im, t)
    return im.convert("RGB")

def cover():
    im, _ = photo(DUR)                                                  # image propre + titre net
    im = SRC.resize((W, H), Image.LANCZOS).convert("RGBA")
    for L, x, y in POS: put(im, L, x, y, rot=ROT)
    d = ImageDraw.Draw(im); d.line([(UL_X0, UL_Y), (UL_X0 + UL_LEN, UL_Y - math.tan(math.radians(ROT)) * UL_LEN)], fill=CORAL, width=16)
    im.convert("RGB").save(COVER)

if __name__ == "__main__":
    if "--png" in sys.argv:
        for x in sys.argv[2:]: frame(float(x)).save(f"wv_{x}.png")
        cover(); sys.exit()
    cover()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT, COVER)
