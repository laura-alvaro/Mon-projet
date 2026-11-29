#!/usr/bin/env python3
"""Reel de Noël iad - Avis de valeur OFFERT (Laura Alvaro). 1080x1920, 15 s."""
import math, random, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS, DUR = 1080, 1920, 30, 15.0
OUT = sys.argv[1] if len(sys.argv) > 1 else "noel_avis_de_valeur_offert.mp4"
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
# ruban
f_rib = font("Inter-ExtraBold.otf", 44)
rib_txt = "OFFRE SPÉCIALE NOËL"
tmp = ImageDraw.Draw(Image.new("RGBA", (1, 1)))
rw = int(tmp.textlength(rib_txt, font=f_rib)) + 190
ribbon = Image.new("RGBA", (rw, 96), (0, 0, 0, 0)); dr = ImageDraw.Draw(ribbon)
dr.rounded_rectangle([0, 0, rw - 1, 95], 48, fill=WHITE)
dr.text((95, 20), rib_txt, font=f_rib, fill=BLUE_D)
star(dr, 52, 48, 26, GOLD); star(dr, rw - 52, 48, 26, GOLD)

# titre
f_t = font("InterDisplay-Black.otf", 168)
def title_line(txt):
    w = int(tmp.textlength(txt, font=f_t)) + 30
    im = Image.new("RGBA", (w, 210), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.text((10, 14), txt, font=f_t, fill=(0, 40, 90, 95))
    d.text((4, 4), txt, font=f_t, fill=WHITE)
    return im
t1, t2 = title_line("AVIS DE"), title_line("VALEUR")

# étiquette OFFERT
f_o = font("InterDisplay-Black.otf", 138)
ow = int(tmp.textlength("OFFERT", font=f_o)) + 120
tag = Image.new("RGBA", (ow, 200), (0, 0, 0, 0)); dt = ImageDraw.Draw(tag)
dt.rounded_rectangle([0, 0, ow - 1, 199], 40, fill=GOLD)
dt.rounded_rectangle([10, 10, ow - 11, 189], 32, outline=WHITE, width=5)
dt.text((60, 12), "OFFERT", font=f_o, fill=NAVY)
tag_mask = tag.getchannel("A")

def tag_with_shine(t):
    im = tag.copy()
    ph = (t * 0.55) % 1.6  # un reflet toutes les ~3 s
    if ph < 1:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
        x = -200 + ph * (ow + 400)
        ds.polygon([(x, 0), (x + 90, 0), (x - 20, 200), (x - 110, 200)], fill=(255, 255, 255, 150))
        sh.putalpha(Image.composite(sh.getchannel("A"), Image.new("L", im.size, 0), tag_mask))
        im.alpha_composite(sh)
    return im

# Laura
laura = Image.open("laura_cut.png").convert("RGBA")
LH = 1000
laura = laura.resize((int(laura.width * LH / laura.height), LH), Image.LANCZOS)
LX = W - laura.width + 70          # à droite, légèrement sortie du cadre
LY = H - LH + 10
halo = Image.new("RGBA", (900, 900), (0, 0, 0, 0))
ImageDraw.Draw(halo).ellipse([90, 90, 810, 810], fill=(255, 255, 255, 235))
halo = halo.filter(ImageFilter.GaussianBlur(40))

# bulles
f_b = font("Inter-Bold.otf", 46)
items = ["Gratuit", "Sans engagement", "Prix réel du marché", "Hussigny & alentours"]
def bubble(txt):
    w = int(tmp.textlength(txt, font=f_b)) + 150
    im = Image.new("RGBA", (w, 104), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, w - 1, 103], 52, fill=(255, 255, 255, 245))
    d.ellipse([18, 20, 82, 84], fill=BLUE)
    d.line([(34, 53), (46, 66), (68, 38)], fill=WHITE, width=9, joint="curve")
    d.text((104, 22), txt, font=f_b, fill=NAVY)
    return im
bubbles = [bubble(s) for s in items]

# petit cadeau
def gift(sz):
    im = Image.new("RGBA", (sz, sz), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    b = int(sz * 0.3)
    d.rounded_rectangle([sz * .08, b, sz * .92, sz * .98], 14, fill=WHITE)
    d.rounded_rectangle([sz * .02, b - sz * .1, sz * .98, b + sz * .1], 12, fill=WHITE, outline=BLUE_D, width=4)
    d.rectangle([sz * .44, b - sz * .1, sz * .56, sz * .98], fill=GOLD)
    d.ellipse([sz * .2, b - sz * .32, sz * .5, b - sz * .06], outline=GOLD, width=12)
    d.ellipse([sz * .5, b - sz * .32, sz * .8, b - sz * .06], outline=GOLD, width=12)
    return im
gift_im = gift(200)

# carte finale (à gauche, à côté de Laura)
CW, CH = 540, 500
f_h = font("Inter-ExtraBold.otf", 50)
f_n = font("Inter-Bold.otf", 42)
f_p = font("Inter-ExtraBold.otf", 54)
f_s = font("Inter-Medium.otf", 30)
card = Image.new("RGBA", (CW, CH), (0, 0, 0, 0)); dc = ImageDraw.Draw(card)
dc.rounded_rectangle([0, 0, CW - 1, CH - 1], 40, fill=(255, 255, 255, 250))
dc.rounded_rectangle([0, 0, CW - 1, 160], 40, fill=GOLD)
dc.rectangle([0, 100, CW - 1, 160], fill=GOLD)
centered(dc, 22, "Écris « NOËL »", f_h, NAVY, w=CW, shadow=False)
centered(dc, 86, "en commentaire", f_h, NAVY, w=CW, shadow=False)
centered(dc, 188, "Laura Alvaro", f_n, NAVY, w=CW, shadow=False)
centered(dc, 244, "Conseillère iad France", f_s, (80, 100, 125), w=CW, shadow=False)
centered(dc, 312, "07 50 40 80 37", f_p, BLUE_D, w=CW, shadow=False)
centered(dc, 394, "@laura.alvaro.iadfrance", f_s, NAVY, w=CW, shadow=False)
centered(dc, 438, "laura.alvaro@iadfrance.fr", f_s, (80, 100, 125), w=CW, shadow=False)

# ---------- rendu ----------
def frame(t):
    im = bg.copy()
    d = ImageDraw.Draw(im)
    for x, y, c, ph in bulbs:          # ampoules qui scintillent
        k = 0.55 + 0.45 * math.sin(t * 4 + ph)
        g = Image.new("RGBA", (90, 90), (0, 0, 0, 0))
        ImageDraw.Draw(g).ellipse([25, 25, 65, 65], fill=(*c, int(110 * k)))
        im.alpha_composite(g.filter(ImageFilter.GaussianBlur(10)), (int(x - 45), int(y - 45)))
        d.ellipse([x - 13, y - 17, x + 13, y + 17], fill=(*c, 255))
        d.rectangle([x - 7, y - 25, x + 7, y - 15], fill=(20, 70, 120))
    snow(im, t, front=False)
    d = ImageDraw.Draw(im)
    for x, y, r, ph in sparkles:       # étoiles scintillantes
        k = max(0, math.sin(t * 2.2 + ph))
        if k > 0.05: star(d, x, y, r * k, (255, 255, 255, int(230 * k)))

    # ruban
    p = ease_back(prog(t, 0.0, 0.7))
    paste_scaled(im, ribbon, 1, W / 2, -80 + p * 400, alpha=clamp(t / 0.3))
    # titre
    paste_scaled(im, t1, ease_back(prog(t, 0.35, 0.55)), W / 2, 500)
    paste_scaled(im, t2, ease_back(prog(t, 0.6, 0.55)), W / 2, 670)
    # OFFERT (pop + léger balancement)
    po = prog(t, 1.1, 0.6)
    if po > 0:
        sc = ease_back(po, 2.6) * (1 + 0.03 * math.sin(t * 5))
        paste_scaled(im, tag_with_shine(t), sc, W / 2, 875, rot=-5 + 2 * math.sin(t * 2))

    # Laura + halo
    pl = ease_out(prog(t, 1.9, 0.9))
    if pl > 0:
        dy = (1 - pl) * 700
        paste_scaled(im, halo, 1, LX + laura.width / 2, LY + 430 + dy, alpha=pl)
        im.alpha_composite(laura, (LX, int(LY + dy)))

    # bulles (entrée à 3 s, sortie à 10 s)
    for i, b in enumerate(bubbles):
        pin = ease_back(prog(t, 3.0 + i * 0.7, 0.5))
        pout = ease_in(prog(t, 10.0 + i * 0.08, 0.45))
        if pin <= 0 or pout >= 1: continue
        x = -b.width + pin * (b.width + 45) - pout * (b.width + 100)
        y = 1040 + i * 128 + 6 * math.sin(t * 2 + i)
        im.alpha_composite(b, (int(x), int(y)))

    # cadeau qui sautille (de 3 s à 10 s)
    pg = prog(t, 2.6, 0.5) * (1 - prog(t, 9.8, 0.4))
    if pg > 0:
        hop = abs(math.sin(t * 3.2)) * 26
        paste_scaled(im, gift_im, ease_back(pg), 150, 1700 - hop, rot=6 * math.sin(t * 3.2))

    # carte finale
    pc = ease_back(prog(t, 10.5, 0.6))
    if pc > 0:
        paste_scaled(im, card, pc, 40 + CW / 2, 1280, rot=2 * (1 - prog(t, 10.5, 0.6)))
    snow(im, t, front=True)
    return im.convert("RGB")

if __name__ == "__main__":
    if "--png" in sys.argv:
        for tt in (1.5, 6.5, 13.5):
            frame(tt).save(f"preview_{tt}.png")
        sys.exit()
    n = int(DUR * FPS)
    p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                          "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                          "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p",
                          "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    for i in range(n):
        f = frame(i / FPS)
        if i == n - 1: f.save("noel_avis_de_valeur_offert_cover.png")
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait()
    print("OK", OUT)
