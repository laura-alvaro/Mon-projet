#!/usr/bin/env python3
"""Story Instagram Noël - rendez-vous d'estimation (Laura Alvaro, iad). 1080x1920, 12 s, 3 écrans de 4 s."""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 12.0
OUT = "story_estimation_noel_v2.mp4"
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)

BLUE, BLUE_D = (109, 178, 237), (89, 154, 220)   # charte iad #6DB2ED -> #599ADC
CORAL = (224, 115, 95)                              # corail iad #E0735F
ENV, ENV_L, ENV_D = (62, 135, 210), (150, 205, 245), (44, 110, 185)
NAVY = (40, 80, 130)
GOLD, GOLD_L = (240, 196, 92), (255, 226, 150)
WHITE = (255, 255, 255)
random.seed(11)

def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_io(x): return 3 * x * x - 2 * x ** 3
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
    if shadow: d.text((11, 12), s, font=f, fill=(0, 40, 90, 85))
    d.text((7, 4), s, font=f, fill=col)
    return im

# ---------- fond : dégradé bleu iad + lumières dorées ----------
g = Image.linear_gradient("L").resize((W, H))
BG = Image.composite(Image.new("RGB", (W, H), BLUE_D), Image.new("RGB", (W, H), BLUE), g).convert("RGBA")
vig = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(vig).ellipse([-250, 350, W + 250, 1550], fill=(255, 255, 255, 40))
BG.alpha_composite(vig.filter(ImageFilter.GaussianBlur(170)))

def bokeh(r):
    s = int(r * 4); a = Image.new("L", (s, s), 0)
    ImageDraw.Draw(a).ellipse([s / 2 - r, s / 2 - r, s / 2 + r, s / 2 + r], fill=255)
    im = Image.new("RGBA", (s, s), (*GOLD_L, 0)); im.putalpha(a.filter(ImageFilter.GaussianBlur(r * 0.45)))
    return im
lights = []
for _ in range(22):
    r = random.choice([8, 12, 16, 24, 34])
    # surtout en haut et en bas, pour laisser le centre lisible
    y = random.choice([random.uniform(80, 420), random.uniform(1500, 1860), random.uniform(80, 1860)])
    lights.append(dict(x=random.uniform(30, W - 30), y=y, sp=bokeh(r), ph=random.uniform(0, 6.28),
                       f=random.uniform(1.2, 2.6), v=random.uniform(6, 18), a=random.uniform(.35, .8)))

def star(d, cx, cy, r, fill):
    pts = [(cx + (r if i % 2 == 0 else r * .28) * math.cos(i * math.pi / 4 - math.pi / 2),
            cy + (r if i % 2 == 0 else r * .28) * math.sin(i * math.pi / 4 - math.pi / 2)) for i in range(8)]
    d.polygon(pts, fill=fill)

f_logo = font("InterDisplay-Black.otf", 104); f_logo2 = font("Inter-Bold.otf", 26)
LOGO = Image.new("RGBA", (300, 170), (0, 0, 0, 0)); _ld = ImageDraw.Draw(LOGO)
_ld.text((0, -10), "iad", font=f_logo, fill=WHITE)
_ld.text((4, 118), "IMMOBILIER", font=f_logo2, fill=WHITE)
snow = [(random.uniform(0, W), random.uniform(0, H), random.uniform(3, 7), random.uniform(40, 110)) for _ in range(45)]
def flake(d, cx, cy, r, a):
    for k in range(3):
        ang = k * math.pi / 3
        dx, dy = r * math.cos(ang), r * math.sin(ang)
        d.line([(cx - dx, cy - dy), (cx + dx, cy + dy)], fill=(255, 255, 255, a), width=4)
def background(t):
    im = BG.copy()
    d0 = ImageDraw.Draw(im)
    for x, y, r, v in snow:
        yy = (y + v * t) % H
        d0.ellipse([x - r, yy - r, x + r, yy + r], fill=(255, 255, 255, 200))
    flake(d0, 360, 300 + 8 * math.sin(t), 34, 220); flake(d0, 1000, 1560, 26, 180)
    im.alpha_composite(LOGO, (80, 250))
    for L in lights:
        k = L["a"] * (0.55 + 0.45 * math.sin(t * L["f"] + L["ph"]))
        paste(im, L["sp"], 1, L["x"] + 12 * math.sin(t * .5 + L["ph"]), L["y"] - L["v"] * t, alpha=k)
    d = ImageDraw.Draw(im)
    for i, (x, y) in enumerate([(150, 330), (930, 420), (120, 1560), (960, 1640)]):
        k = max(0, math.sin(t * 1.8 + i * 1.7))
        if k > .05: star(d, x, y, 26 * k, (*GOLD_L, int(230 * k)))
    return im

# visibilité de chaque écran (fondu 0,35 s)
def vis(t, a, b, fin=True):
    v = prog(t, a, .35)
    if fin: v *= 1 - prog(t, b - .35, .35)
    return v

# ---------- ÉCRAN 1 : enveloppe ----------
EW, EH = 780, 500
EX0, EY0 = (W - EW) / 2, 880           # haut de l'enveloppe
CW, CH = 700, 440
fq = font("Inter-ExtraBold.otf", 66)
card = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
dc.rounded_rectangle([0, 0, CW - 1, CH - 1], 36, fill=CORAL)
dc.rounded_rectangle([18, 18, CW - 19, CH - 19], 26, outline=WHITE, width=5)
star(dc, CW / 2, 80, 30, WHITE)
for i, l in enumerate(["Vous pensez", "vendre en 2027 ?"]):
    dc.text(((CW - tw(l, fq)) / 2, 140 + i * 92), l, font=fq, fill=WHITE)

def envelope_layers(open_s):
    """open_s : 1 = rabat fermé (vers le bas), -1 = ouvert (vers le haut)."""
    back = Image.new("RGBA", (W, H), (0, 0, 0, 0)); front = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    db, df = ImageDraw.Draw(back), ImageDraw.Draw(front)
    x0, y0, x1, y1 = EX0, EY0, EX0 + EW, EY0 + EH
    cx = W / 2
    db.rounded_rectangle([x0, y0, x1, y1], 26, fill=ENV_D)
    flap = [(x0, y0), (x1, y0), (cx, y0 + EH * .58 * open_s)]
    if open_s < 0: db.polygon(flap, fill=ENV_L)
    # poche avant (V)
    df.polygon([(x0, y0 + 14), (cx, y0 + EH * .55), (x1, y0 + 14), (x1, y1 - 26), (x0, y1 - 26)], fill=ENV)
    df.rounded_rectangle([x0, y1 - 60, x1, y1], 26, fill=ENV)
    df.line([(x0 + 6, y1 - 10), (cx, y0 + EH * .55), (x1 - 6, y1 - 10)], fill=ENV_D, width=4)
    if open_s >= 0:
        df.polygon(flap, fill=ENV_L)
        if open_s > .6:   # sceau doré
            sy = y0 + EH * .58 * open_s - 40
            df.ellipse([cx - 46, sy - 46, cx + 46, sy + 46], fill=CORAL)
            star(df, cx, sy, 26, WHITE)
    return back, front

def screen1(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    pe = ease_back(prog(t, 0.1, .55))                      # enveloppe arrive
    fo = ease_io(prog(t, 0.8, .55))                         # rabat s'ouvre
    open_s = 1 - 2 * fo
    rise = ease_out(prog(t, 1.35, .8))                      # carte sort
    lift = ease_io(prog(t, 2.2, .65))                       # carte se détache et grandit
    back, front = envelope_layers(open_s)
    env = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    env.alpha_composite(back)
    card_y = EY0 + 40 + CH / 2 - rise * 330                 # centre de la carte
    if lift == 0:
        env.alpha_composite(card, (int(W / 2 - CW / 2), int(card_y - CH / 2)))
    env.alpha_composite(front)
    # l'enveloppe descend et s'efface pendant que la carte monte
    ev_dy = lift * 260
    paste(lay, env, pe, W / 2, H / 2 + ev_dy, alpha=1 - lift)
    if lift > 0:
        cy = card_y + (860 - card_y) * lift
        paste(lay, card, 1 + .2 * lift, W / 2, cy, rot=-2 * math.sin(lift * math.pi))
    return lay

# ---------- ÉCRAN 2 : la maison ----------
def house_layer(t):
    s = 460; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rectangle([300, 70, 350, 170], fill=(240, 244, 250))                     # cheminée
    d.polygon([(230, 40), (452, 220), (8, 220)], fill=CORAL)                   # toit
    d.polygon([(230, 40), (300, 97), (250, 110), (210, 95), (160, 97)], fill=WHITE)  # neige
    d.rounded_rectangle([20, 205, 440, 225], 10, fill=WHITE)
    d.rectangle([55, 220, 405, 440], fill=(244, 247, 252))                     # murs
    glow = 0.75 + 0.25 * math.sin(t * 3)
    for x0 in (90, 290):                                                       # fenêtres éclairées
        d.rounded_rectangle([x0, 265, x0 + 80, 345], 10, fill=(255, int(200 + 30 * glow), int(90 + 40 * glow)))
        d.line([(x0 + 40, 265), (x0 + 40, 345)], fill=NAVY, width=5)
        d.line([(x0, 305), (x0 + 80, 305)], fill=NAVY, width=5)
    d.rounded_rectangle([190, 320, 270, 440], 12, fill=BLUE_D)                  # porte
    d.ellipse([249, 375, 261, 387], fill=GOLD)
    for i in range(9):                                                         # guirlande
        x = 40 + i * 47; y = 232 + 10 * math.sin(i * 1.1)
        k = .5 + .5 * math.sin(t * 5 + i * 1.3)
        d.ellipse([x - 7, y - 7, x + 7, y + 7], fill=(*GOLD, int(140 + 115 * k)))
    return im

def pin_layer():
    im = Image.new("RGBA", (120, 160), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([10, 4, 110, 104], fill=CORAL)
    d.polygon([(18, 74), (102, 74), (60, 154)], fill=CORAL)
    d.ellipse([38, 32, 82, 76], fill=WHITE)
    return im
PIN = pin_layer()
f2 = font("Inter-ExtraBold.otf", 74)
s2 = [text_layer("À Hussigny-Godbrange", f2), text_layer("ou aux alentours ?", f2)]

def screen2(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - 4
    ph = ease_back(prog(lt, .15, .55))
    shadow = Image.new("RGBA", (520, 80), (0, 0, 0, 0))
    ImageDraw.Draw(shadow).ellipse([0, 0, 519, 79], fill=(0, 40, 90, 70))
    paste(lay, shadow.filter(ImageFilter.GaussianBlur(14)), ph, W / 2, 1105)
    paste(lay, house_layer(t), ph, W / 2, 870 + (1 - ph) * 60)
    # épingle qui tombe sur la maison
    pp = prog(lt, .7, .5)
    if pp > 0:
        bounce = abs(math.sin(pp * math.pi * 1.5)) * (1 - pp) * 60
        y = 520 - (1 - ease_out(pp)) * 400 - bounce
        paste(lay, PIN, 1, W / 2, y)
    for i, l in enumerate(s2):
        p = ease_out(prog(lt, 1.1 + i * .3, .5))
        paste(lay, l, 1, W / 2, 1260 + i * 104 + (1 - p) * 50, alpha=p)
    return lay

# ---------- ÉCRAN 3 : appel à l'action ----------
f3a = font("Inter-Bold.otf", 70)
f3b = font("InterDisplay-Black.otf", 112)
f3c = font("Inter-SemiBold.otf", 50)
f3d = font("Inter-Medium.otf", 34)
_w = int(tw("Écrivez-moi", f3a)) + 100
s3_a = Image.new("RGBA", (_w, 124), (0, 0, 0, 0)); _d = ImageDraw.Draw(s3_a)
_d.rounded_rectangle([0, 0, _w - 1, 123], 62, fill=WHITE)
_d.text((50, 14), "Écrivez-moi", font=f3a, fill=CORAL)
EST_W = int(tw("ESTIMATION", f3b)) + 110
estim = Image.new("RGBA", (EST_W, 200), (0, 0, 0, 0)); de = ImageDraw.Draw(estim)
de.rounded_rectangle([0, 0, EST_W - 1, 199], 100, fill=CORAL)
de.text((55, 18), "ESTIMATION", font=f3b, fill=WHITE)
s3_c = [text_layer("Indiquez-moi votre commune", f3c), text_layer("pour un avis de valeur offert.", f3c)]
sig = text_layer("Laura Alvaro · Conseillère en immobilier iad", f3d, shadow=False)
# petit portrait rond
lau = Image.open("laura_cut2.png").convert("RGBA"); lau = lau.crop(lau.getbbox())
sq = lau.crop((int(lau.width * .22), 0, int(lau.width * .22) + int(lau.width * .62), int(lau.width * .62)))
AV = 120
ava = Image.new("RGBA", (AV, AV), (*WHITE, 255)); ava.alpha_composite(sq.resize((AV, AV), Image.LANCZOS))
m = Image.new("L", (AV, AV), 0); ImageDraw.Draw(m).ellipse([0, 0, AV - 1, AV - 1], fill=255)
avatar = Image.new("RGBA", (AV + 12, AV + 12), (0, 0, 0, 0))
ImageDraw.Draw(avatar).ellipse([0, 0, AV + 11, AV + 11], fill=WHITE)
avatar.paste(ava, (6, 6), m)

def screen3(t):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    lt = t - 8
    p = ease_out(prog(lt, .15, .45)); paste(lay, s3_a, 1, W / 2, 630 + (1 - p) * 40, alpha=p, rot=-3)
    pe = ease_back(prog(lt, .45, .55), 2.2)
    if pe > 0:
        pulse = 1 + .025 * math.sin(max(0, lt - 1) * 3.2)      # léger battement, reste à l'écran
        paste(lay, estim, pe * pulse, W / 2, 800, rot=-3)
        # reflet doré qui passe une fois
        sh = prog(lt, 1.1, .7)
        if 0 < sh < 1:
            r = Image.new("RGBA", estim.size, (0, 0, 0, 0)); dr = ImageDraw.Draw(r)
            x = -150 + sh * (EST_W + 300)
            dr.polygon([(x, 0), (x + 80, 0), (x - 20, 200), (x - 100, 200)], fill=(255, 255, 255, 110))
            r.putalpha(Image.composite(r.getchannel("A"), Image.new("L", r.size, 0), estim.getchannel("A")))
            paste(lay, r, pe * pulse, W / 2, 800, rot=-3)
    for i, l in enumerate(s3_c):
        p = ease_out(prog(lt, 1.4 + i * .3, .5))
        paste(lay, l, 1, W / 2, 1010 + i * 76 + (1 - p) * 40, alpha=p)
    p = ease_out(prog(lt, 2.4, .5))
    paste(lay, avatar, ease_back(prog(lt, 2.4, .5)), W / 2, 1270)
    paste(lay, sig, 1, W / 2, 1385, alpha=p)
    return lay

def frame(t):
    im = background(t)
    for fn, v in [(screen1, 1 - prog(t, 3.65, .35)),
                  (screen2, prog(t, 4, .35) * (1 - prog(t, 7.65, .35))),
                  (screen3, prog(t, 8, .35))]:
        if v > 0:
            lay = fn(t)
            if v < 1: lay.putalpha(lay.getchannel("A").point(lambda x: int(x * v)))
            im.alpha_composite(lay)
    return im.convert("RGB")

if __name__ == "__main__":
    if "--png" in sys.argv:
        for tt in [float(x) for x in sys.argv[2:]]: frame(tt).save(f"sv_{tt}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        p.stdin.write(frame(i / FPS).tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT)
