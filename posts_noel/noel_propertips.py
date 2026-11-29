#!/usr/bin/env python3
"""Reel de Noël iad - Apporteurs d'affaires propertips (Laura Alvaro). 1080x1920, 18 s."""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 18.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "noel_propertips_apporteurs.mp4"
F = "/usr/share/fonts/opentype/inter/"
def font(n, s): return ImageFont.truetype(F + n, s)

BLUE = (81, 180, 237)        # bleu iad #51B4ED
BLUE_D = (28, 120, 196)
NAVY = (12, 52, 96)
GOLD = (247, 201, 72)
WHITE = (255, 255, 255)
random.seed(7)

# ---------- utilitaires ----------
def clamp(x, a=0, b=1): return max(a, min(b, x))
def prog(t, a, d): return clamp((t - a) / d)
def ease_out(x): return 1 - (1 - x) ** 3
def ease_back(x, s=1.9):
    x -= 1; return 1 + (s + 1) * x ** 3 + s * x ** 2
def ease_in(x): return x ** 3

def centered(d, y, txt, f, fill, x0=0, w=W, shadow=True):
    tw = d.textlength(txt, font=f)
    x = x0 + (w - tw) / 2
    if shadow:
        d.text((x + 4, y + 6), txt, font=f, fill=(0, 40, 80, 90))
    d.text((x, y), txt, font=f, fill=fill)

def paste_scaled(base, layer, sc, cx, cy, alpha=1.0, rot=0):
    if sc <= 0.01 or alpha <= 0.01: return
    l = layer
    if rot: l = l.rotate(rot, resample=Image.BICUBIC, expand=True)
    if abs(sc - 1) > 0.001:
        l = l.resize((max(1, int(l.width * sc)), max(1, int(l.height * sc))), Image.BICUBIC)
    if alpha < 1:
        a = l.getchannel("A").point(lambda v: int(v * alpha)); l = l.copy(); l.putalpha(a)
    base.alpha_composite(l, (int(cx - l.width / 2), int(cy - l.height / 2)))

# ---------- fond fixe ----------
bg = Image.new("RGB", (W, H))
dbg = ImageDraw.Draw(bg)
for y in range(H):
    k = y / H
    dbg.line([(0, y), (W, y)], fill=tuple(int(BLUE[i] * (1 - k) + BLUE_D[i] * k) for i in range(3)))
bg = bg.convert("RGBA")
glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
ImageDraw.Draw(glow).ellipse([-200, 200, W + 200, 1100], fill=(255, 255, 255, 55))
bg.alpha_composite(glow.filter(ImageFilter.GaussianBlur(160)))

# guirlande : fil + positions des ampoules
garland_pts = [(x, 150 + 45 * math.sin(x / W * math.pi * 3)) for x in range(-20, W + 21, 6)]
dg = ImageDraw.Draw(bg)
dg.line(garland_pts, fill=(20, 70, 120, 255), width=5)
bulbs = []
for i, x in enumerate(range(30, W, 85)):
    y = 150 + 45 * math.sin(x / W * math.pi * 3)
    bulbs.append((x, y + 22, [GOLD, WHITE, (255, 120, 120)][i % 3], random.random() * 6.28))

# ---------- neige ----------
flakes = [dict(x=random.uniform(0, W), y=random.uniform(-H, H), v=random.uniform(60, 190),
               r=random.uniform(2.5, 9), ph=random.uniform(0, 6.28), a=random.randint(120, 240))
          for _ in range(170)]

def snow(base, t, front):
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for f in flakes:
        if (f["r"] > 6.5) != front: continue
        y = (f["y"] + f["v"] * t) % (H + 40) - 20
        x = f["x"] + 30 * math.sin(t * 1.3 + f["ph"])
        d.ellipse([x - f["r"], y - f["r"], x + f["r"], y + f["r"]], fill=(255, 255, 255, f["a"]))
    if front: lay = lay.filter(ImageFilter.GaussianBlur(1.2))
    base.alpha_composite(lay)

def star(d, cx, cy, r, fill):
    pts = []
    for i in range(8):
        rr = r if i % 2 == 0 else r * 0.28
        a = i * math.pi / 4 - math.pi / 2
        pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a)))
    d.polygon(pts, fill=fill)

sparkles = [(random.uniform(60, W - 60), random.uniform(260, 900), random.uniform(14, 30),
             random.uniform(0, 6.28)) for _ in range(14)]

# ---------- éléments pré-rendus ----------
tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))

def pill(txt, f, fg, bgc, padx=95, h=96, stars=True):
    w = int(tmp.textlength(txt, font=f)) + 2 * padx
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, h - 1], h // 2, fill=bgc)
    d.text((padx, (h - f.size) // 2 - 6), txt, font=f, fill=fg)
    if stars: star(d, padx / 2 + 4, h / 2, 26, GOLD); star(d, w - padx / 2 - 4, h / 2, 26, GOLD)
    return im
ribbon = pill("BON PLAN DE NOËL", font("Inter-ExtraBold.otf", 44), BLUE_D, WHITE)

f_t = font("InterDisplay-Black.otf", 122)
def title_line(txt, f=f_t, col=WHITE):
    w = int(tmp.textlength(txt, font=f)) + 30
    im = Image.new("RGBA", (w, int(f.size * 1.25)), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((10, 14), txt, font=f, fill=(0, 40, 90, 95)); d.text((4, 4), txt, font=f, fill=col)
    return im
t1, t2 = title_line("TU CONNAIS"), title_line("UN VENDEUR ?")

# étiquette 500 €
f_g = font("Inter-Bold.otf", 44); f_o = font("InterDisplay-Black.otf", 150); f_s = font("Inter-SemiBold.otf", 34)
ow = int(tmp.textlength("500 €", font=f_o)) + 360
tag = Image.new("RGBA", (ow, 250), (0, 0, 0, 0)); dt = ImageDraw.Draw(tag)
dt.rounded_rectangle([0, 0, ow - 1, 249], 40, fill=GOLD)
dt.rounded_rectangle([10, 10, ow - 11, 239], 32, outline=WHITE, width=5)
centered(dt, 18, "Gagne en moyenne", f_g, NAVY, w=ow, shadow=False)
centered(dt, 62, "500 €", f_o, NAVY, w=ow, shadow=False)
tag_mask = tag.getchannel("A")
sub = pill("par vente aboutie", f_s, WHITE, (*NAVY, 235), padx=40, h=66, stars=False)

def tag_with_shine(t):
    im = tag.copy(); ph = (t * 0.55) % 1.6
    if ph < 1:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        x = -200 + ph * (ow + 400)
        ds.polygon([(x, 0), (x + 90, 0), (x - 30, 250), (x - 120, 250)], fill=(255, 255, 255, 150))
        sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", im.size, 0), tag_mask))
        im.alpha_composite(sh)
    return im

# Laura (détourage fourni)
laura = Image.open("laura_cut2.png").convert("RGBA")
laura = laura.crop(laura.getbbox())
LH = 960
laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)
LX = W - laura.width + 120
LY = H - LH + 10
halo = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
ImageDraw.Draw(halo).ellipse([90, 90, 810, 810], fill=(255, 255, 255, 235))
halo = halo.filter(ImageFilter.GaussianBlur(40))

# étapes
f_n = font("InterDisplay-Black.otf", 52); f_a = font("Inter-Bold.otf", 38); f_b = font("Inter-Medium.otf", 32)
SW = 560
def step(n, a, b):
    im = Image.new("RGBA", (SW, 132), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, SW - 1, 131], 34, fill=(255, 255, 255, 245))
    d.ellipse([18, 26, 98, 106], fill=BLUE)
    d.text((58 - d.textlength(n, font=f_n) / 2, 30), n, font=f_n, fill=WHITE)
    d.text((118, 22), a, font=f_a, fill=NAVY)
    d.text((118, 74), b, font=f_b, fill=BLUE_D)
    return im
steps = [step("1", "Télécharge l'app", "propertips"),
         step("2", "Va sur", "« Créer mon compte »"),
         step("3", "Rattache-toi à moi", "ID 1203353 + Laura")]
f_h = font("Inter-ExtraBold.otf", 40)
steps_title = pill("Comment faire ?", f_h, NAVY, GOLD, padx=36, h=74, stars=False)

# petite maison + pièces
def house(sz):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.polygon([(sz * .5, sz * .08), (sz * .96, sz * .48), (sz * .04, sz * .48)], fill=GOLD)
    d.rectangle([sz * .14, sz * .46, sz * .86, sz * .94], fill=WHITE)
    d.rectangle([sz * .42, sz * .64, sz * .58, sz * .94], fill=BLUE_D)
    d.rectangle([sz * .2, sz * .56, sz * .34, sz * .7], fill=BLUE)
    d.rectangle([sz * .66, sz * .56, sz * .8, sz * .7], fill=BLUE)
    return im
house_im = house(190)
coins = [(random.uniform(80, W - 80), random.uniform(0, 6.28), random.uniform(0.8, 1.3)) for _ in range(10)]
f_c = font("InterDisplay-Black.otf", 34)
def coin(d, x, y, r):
    d.ellipse([x - r, y - r, x + r, y + r], fill=GOLD, outline=(214, 160, 30), width=4)
    d.text((x - d.textlength("€", font=f_c) / 2, y - 22), "€", font=f_c, fill=(150, 105, 10))

# carte finale
CW, CH = 560, 560
f_k = font("Inter-ExtraBold.otf", 40); f_id = font("InterDisplay-Black.otf", 92)
f_l = font("Inter-Bold.otf", 40); f_m = font("Inter-Medium.otf", 30); f_p = font("Inter-ExtraBold.otf", 50)
card = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
dc.rounded_rectangle([0, 0, CW - 1, CH - 1], 40, fill=(255, 255, 255, 250))
dc.rounded_rectangle([0, 0, CW - 1, 250], 40, fill=GOLD)
dc.rectangle([0, 180, CW - 1, 250], fill=GOLD)
centered(dc, 20, "Mon ID propertips", f_k, NAVY, w=CW, shadow=False)
centered(dc, 72, "1203353", f_id, NAVY, w=CW, shadow=False)
centered(dc, 186, "Prénom : Laura", f_l, NAVY, w=CW, shadow=False)
centered(dc, 276, "Une question ?", f_m, (80, 100, 125), w=CW, shadow=False)
centered(dc, 318, "07 50 40 80 37", f_p, BLUE_D, w=CW, shadow=False)
centered(dc, 398, "Écris « PROPERTIPS »", f_l, NAVY, w=CW, shadow=False)
centered(dc, 448, "en commentaire", f_l, NAVY, w=CW, shadow=False)
centered(dc, 506, "@laura.alvaro.iadfrance", f_m, (80, 100, 125), w=CW, shadow=False)

# ---------- rendu ----------
def frame(t):
    im = bg.copy(); d = ImageDraw.Draw(im)
    for x, y, c, ph in bulbs:
        k = 0.55 + 0.45 * math.sin(t * 4 + ph)
        g = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([25, 25, 65, 65], fill=(*c, int(110 * k)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)), (int(x - 45), int(y - 45)))
        d.ellipse([x - 13, y - 17, x + 13, y + 17], fill=(*c, 255))
        d.rectangle([x - 7, y - 25, x + 7, y - 15], fill=(20, 70, 120))
    snow(im, t, front=False)
    d = ImageDraw.Draw(im)
    for x, y, r, ph in sparkles:
        k = max(0, math.sin(t * 2.2 + ph))
        if k > 0.05: star(d, x, y, r * k, (255, 255, 255, int(230 * k)))

    # pluie de pièces quand le 500 € arrive
    pr = prog(t, 1.1, 1.6)
    if 0 < pr < 1:
        for x, ph, sp in coins:
            y = -60 + ease_in(pr) * 1400 * sp + 40 * math.sin(ph)
            coin(d, x + 30 * math.sin(t * 3 + ph), y, 26)

    paste_scaled(im, ribbon, 1, W / 2, -80 + ease_back(prog(t, 0, .7)) * 400, alpha=clamp(t / .3))
    paste_scaled(im, t1, ease_back(prog(t, .35, .55)), W / 2, 495)
    paste_scaled(im, t2, ease_back(prog(t, .6, .55)), W / 2, 640)
    po = prog(t, 1.1, .6)
    if po > 0:
        sc = ease_back(po, 2.6) * (1 + .03 * math.sin(t * 5))
        paste_scaled(im, tag_with_shine(t), sc, W / 2, 870, rot=-4 + 2 * math.sin(t * 2))
        paste_scaled(im, sub, ease_back(prog(t, 1.5, .5)), W / 2, 1015)

    pl = ease_out(prog(t, 2.0, .9))
    if pl > 0:
        dy = (1 - pl) * 700
        paste_scaled(im, halo, 1, LX + laura.width / 2, LY + 420 + dy, alpha=pl)
        im.alpha_composite(laura, (LX, int(LY + dy)))

    # étapes (3 s -> 11 s)
    pt = ease_back(prog(t, 3.0, .5)); ptout = ease_in(prog(t, 11.0, .45))
    if pt > 0 and ptout < 1:
        im.alpha_composite(steps_title, (int(-300 + pt * 340 - ptout * 700), 1085))
    for i, s_ in enumerate(steps):
        pin = ease_back(prog(t, 3.4 + i * .9, .5)); pout = ease_in(prog(t, 11.0 + i * .08, .45))
        if pin <= 0 or pout >= 1: continue
        x = -SW + pin * (SW + 36) - pout * (SW + 100)
        im.alpha_composite(s_, (int(x), int(1180 + i * 150 + 5 * math.sin(t * 2 + i))))

    # maison qui sautille
    pg = prog(t, 2.6, .5) * (1 - prog(t, 10.8, .4))
    if pg > 0:
        hop = abs(math.sin(t * 3.2)) * 24
        paste_scaled(im, house_im, ease_back(pg), 140, 1720 - hop, rot=5 * math.sin(t * 3.2))

    pc = ease_back(prog(t, 11.5, .6))
    if pc > 0:
        paste_scaled(im, card, pc, 36 + CW / 2, 1340, rot=2 * (1 - prog(t, 11.5, .6)))
    snow(im, t, front=True)
    return im.convert("RGB")

if __name__ == "__main__":
    if "--png" in sys.argv:
        for tt in (1.6, 8.0, 16.0): frame(tt).save(f"preview_{tt}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium",
                          "-crf", "19", "-pix_fmt", "yuv420p", "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        f = frame(i / FPS)
        if i == n - 1: f.save("noel_propertips_apporteurs_cover.png")
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); print("OK", OUT)
