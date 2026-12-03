#!/usr/bin/env python3
"""Reel 9:16 propertips pour Laura Alvaro + photo de couverture.

Usage : python3 reel_propertips.py
Sorties : reel_propertips.mp4 (1080x1920, ~22 s) et couverture_propertips.jpg
"""
import math, os, subprocess
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H, FPS = 1080, 1920, 30
HERE = os.path.dirname(os.path.abspath(__file__))
FD = "/usr/share/fonts/opentype/inter/"
F_BLACK, F_XB, F_B, F_M, F_R, F_BI = (FD + n for n in (
    "Inter-Black.otf", "Inter-ExtraBold.otf", "Inter-Bold.otf", "Inter-Medium.otf",
    "Inter-Regular.otf", "Inter-BlackItalic.otf"))
EMOJI = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

ORANGE = (255, 111, 0)
BLUE = (6, 90, 140)
WHITE = (255, 255, 255)

ID_PARRAIN = "1203353"
PRENOM = "Laura"
INSTA = "@laura.alvaro.iadfrance"
FOOTNOTE = "*Rémunération moyenne constatée en 2025 pour la recommandation d'un bien à vendre : 500 €."
FOOT2 = "propertips by iad, nom commercial de NosRezo SAS, filiale du groupe iad."


def F(path, size):
    return ImageFont.truetype(path, size)


def emoji(ch, size):
    f = ImageFont.truetype(EMOJI, 109)
    im = Image.new("RGBA", (140, 140), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((0, 0), ch, font=f, embedded_color=True)
    im = im.crop(im.getbbox())
    return im.resize((round(im.width * size / im.height), size), Image.LANCZOS)


def layer(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def shadow(im, r=18, off=(0, 14), op=90):
    """Ajoute une ombre portee douce sous un calque."""
    pad = r * 3
    out = layer(im.width + pad * 2, im.height + pad * 2)
    a = im.split()[3].point(lambda v: v * op // 255)
    sh = Image.new("RGBA", im.size, (0, 0, 0, 255)); sh.putalpha(a)
    out.alpha_composite(sh, (pad + off[0], pad + off[1]))
    out = out.filter(ImageFilter.GaussianBlur(r))
    out.alpha_composite(im, (pad, pad))
    return out, pad


def band(text, font, fg=BLUE, bg=WHITE, padx=34, pady=18, angle=0):
    """Bandeau blanc legerement penche facon visuel propertips."""
    d = ImageDraw.Draw(layer(1, 1))
    l, t, r, b = d.textbbox((0, 0), text, font=font)
    im = layer(r - l + padx * 2, b - t + pady * 2)
    dd = ImageDraw.Draw(im)
    dd.rectangle([0, 0, im.width, im.height], fill=bg)
    dd.text((padx - l, pady - t), text, font=font, fill=fg)
    if angle:
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
    return im


def text_img(text, font, fill=WHITE, maxw=W - 160, align="center", spacing=1.25, stroke=0):
    d = ImageDraw.Draw(layer(1, 1))
    words, lines, cur = text.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if d.textlength(t, font=font) <= maxw:
            cur = t
        else:
            lines.append(cur); cur = w_
    lines.append(cur)
    asc, desc = font.getmetrics()
    lh = int((asc + desc) * spacing)
    wmax = max(int(d.textlength(l, font=font)) for l in lines) + stroke * 2 + 4
    im = layer(wmax, lh * len(lines) + stroke * 2)
    dd = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        tw = dd.textlength(l, font=font)
        x = (wmax - tw) / 2 if align == "center" else 0
        dd.text((x + stroke, i * lh + stroke), l, font=font, fill=fill,
                stroke_width=stroke, stroke_fill=BLUE if stroke else None)
    return im


def hcat(*ims, gap=14):
    w = sum(i.width for i in ims) + gap * (len(ims) - 1)
    h = max(i.height for i in ims)
    out = layer(w, h); x = 0
    for i in ims:
        out.alpha_composite(i, (x, (h - i.height) // 2)); x += i.width + gap
    return out


# ---------- photo de Laura dans une carte blanche (fond blanc d'origine = raccord invisible) ----------
def laura_card(h, crop=(120, 260, 1370, 2180), radius=46):
    src = Image.open(os.path.join(HERE, "laura.jpg")).convert("RGB").crop(crop)
    w = round(src.width * h / src.height)
    src = src.resize((w, h), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (w, h), 0)
    ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], radius, fill=255)
    src.putalpha(m)
    return src


def logo_propertips(size=96, color=WHITE, sub=True):
    """Wordmark texte 'propertips by iad' (pas de logo officiel modifie)."""
    t = text_img("propertips", F(F_XB, size), fill=color)
    if not sub:
        return t
    s = text_img("by iad", F(F_B, int(size * 0.42)), fill=color)
    out = layer(max(t.width, s.width), t.height + s.height - 6)
    out.alpha_composite(t, ((out.width - t.width) // 2, 0))
    out.alpha_composite(s, ((out.width - s.width) // 2, t.height - 6))
    return out


# ---------- animation ----------
def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back(x):
    x = max(0.0, min(1.0, x))
    c = 1.9
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


class El:
    """Element anime : apparait a t0 (glisse + fondu, ou 'pop' en zoom)."""
    def __init__(self, im, x, y, t0=0.0, kind="up", dur=0.45):
        self.im, self.x, self.y, self.t0, self.kind, self.dur = im, x, y, t0, kind, dur
        if x == "c":
            self.x = (W - im.width) // 2

    def draw(self, base, t):
        p = (t - self.t0) / self.dur
        if p <= 0:
            return
        a = ease(p)
        im, x, y = self.im, self.x, self.y
        if self.kind == "pop":
            s = max(0.05, back(p))
            if abs(s - 1) > 0.002:
                im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BILINEAR)
                x += (self.im.width - im.width) // 2; y += (self.im.height - im.height) // 2
        elif self.kind == "up":
            y += int((1 - a) * 70)
        elif self.kind == "left":
            x -= int((1 - a) * 120)
        elif self.kind == "right":
            x += int((1 - a) * 120)
        if a < 1:
            im = im.copy(); al = im.split()[3].point(lambda v: int(v * a)); im.putalpha(al)
        base.alpha_composite(im, (int(x), int(y)))


def bg_orange(t, seed=0):
    """Fond orange avec deux halos qui bougent lentement (evite l'image figee)."""
    base = Image.new("RGBA", (W, H), (*ORANGE, 255))
    glow = layer(W // 4, H // 4)
    g = ImageDraw.Draw(glow)
    cx = W // 8 + int(70 * math.sin(t * 0.8 + seed)); cy = H // 10 + int(40 * math.cos(t * 0.6 + seed))
    g.ellipse([cx - 120, cy - 120, cx + 120, cy + 120], fill=(255, 150, 40, 120))
    cx2 = W // 6 + int(60 * math.cos(t * 0.7 + seed)); cy2 = H // 5 + int(50 * math.sin(t * 0.5))
    g.ellipse([cx2 - 140, cy2 - 140, cx2 + 140, cy2 + 140], fill=(235, 90, 0, 110))
    glow = glow.filter(ImageFilter.GaussianBlur(40)).resize((W, H), Image.BILINEAR)
    base.alpha_composite(glow)
    return base


# ---------- scenes ----------
def scene_hook():
    els = []
    q = band("Quelqu'un vend", F(F_BLACK, 78), angle=2)
    els.append(El(q, 110, 270, 0.0, "left"))
    q2 = band("autour de toi ?", F(F_BLACK, 92), angle=-2)
    els.append(El(q2, W - q2.width - 90, 395, 0.25, "right"))
    ear = emoji("🏡", 110)
    els.append(El(ear, 90, 410, 0.55, "pop"))
    sub = text_img("Cette info peut te rapporter de l'argent", F(F_B, 46))
    els.append(El(sub, "c", 600, 0.7))
    card, pad = shadow(laura_card(1060), r=22, op=110)
    els.append(El(card, (W - card.width) // 2, 790 - pad, 0.35, "up", 0.6))
    return els, 3.4, 0


def scene_money():
    els = []
    top = band("RECORD", F(F_BLACK, 120))
    rem = band("DU MOIS", F(F_BLACK, 120))
    fire = emoji("🔥", 120)
    els.append(El(top, (W - rem.width) // 2 + 60, 270, 0.0, "left"))
    els.append(El(fire, (W - rem.width) // 2 + 60 + top.width + 10, 262, 0.35, "pop"))
    els.append(El(rem, "c", 270 + top.height - 4, 0.15, "right"))
    nov = text_img("Novembre 2026", F(F_XB, 64)).rotate(4, resample=Image.BICUBIC, expand=True)
    els.append(El(nov, 150, 620, 0.4))
    brut = text_img("BRUT", F(F_BI, 80)).rotate(4, resample=Image.BICUBIC, expand=True)
    els.append(El(brut, W - brut.width - 130, 1010, 1.4, "pop"))
    l1 = text_img("touchés par un tipser", F(F_XB, 56))
    l2 = text_img("pour un seul contact vendeur*", F(F_XB, 56))
    els.append(El(l1, "c", 1150, 1.6)); els.append(El(l2, "c", 1225, 1.75))
    fn = text_img(FOOTNOTE, F(F_M, 30), maxw=W - 180)
    els.append(El(fn, "c", 1350, 1.9))
    return els, 4.4, 1


def money_counter(base, t):
    """Montant qui defile de 0 a 3 100 EUR dans un bandeau blanc penche."""
    if t < 0.55:
        return
    p = ease((t - 0.55) / 1.0)
    v = int(round(3100 * p / 10) * 10) if p < 1 else 3100
    s = f"{v:,}".replace(",", " ") + " €"
    f = F(F_BLACK, 200)
    box = layer(860, 300)
    d = ImageDraw.Draw(box)
    d.rectangle([0, 0, 860, 300], fill=WHITE)
    tw = d.textlength(s, font=f)
    d.text(((860 - tw) / 2, 30), s, font=f, fill=BLUE)
    box = box.rotate(4, resample=Image.BICUBIC, expand=True)
    a = ease((t - 0.55) / 0.3)
    if a < 1:
        al = box.split()[3].point(lambda x: int(x * a)); box.putalpha(al)
    base.alpha_composite(box, ((W - box.width) // 2, 720))


def step_row(num, text, bold, y, t0, fsz=50):
    c = layer(110, 110)
    ImageDraw.Draw(c).ellipse([0, 0, 109, 109], fill=WHITE)
    nf = F(F_BLACK, 64)
    d = ImageDraw.Draw(c); tw = d.textlength(num, font=nf)
    d.text(((110 - tw) / 2, 10), num, font=nf, fill=ORANGE)
    t1 = text_img(text, F(F_M, fsz), maxw=760, align="left", spacing=1.2)
    t2 = text_img(bold, F(F_XB, fsz + 4), maxw=760, align="left", spacing=1.2) if bold else None
    col = t1 if not t2 else layer(max(t1.width, t2.width), t1.height + t2.height)
    if t2:
        col.alpha_composite(t1, (0, 0)); col.alpha_composite(t2, (0, t1.height))
    row = hcat(c, col, gap=34)
    return El(row, 90, y, t0, "left")


def scene_how():
    els = [El(band("C'est simple", F(F_BLACK, 84), angle=-2), "c", 270, 0.0, "pop")]
    els.append(step_row("1", "Tu repères un projet de vente", "et tu le signales dans l'app", 520, 0.4))
    els.append(step_row("2", "Un conseiller iad", "s'occupe de tout", 760, 0.9))
    els.append(step_row("3", "Le bien est vendu ?", "Tu touches ta part", 1020, 1.4))
    m = emoji("💰", 120)
    els.append(El(m, W - 220, 1240, 1.9, "pop"))
    return els, 4.0, 2


def scene_join():
    els = [El(band("Rejoins mon équipe", F(F_BLACK, 80), angle=2), "c", 270, 0.0, "pop")]
    els.append(step_row("1", "Installe l'appli", "propertips", 470, 0.35, 48))
    els.append(step_row("2", "Clique sur", "Créer mon compte", 660, 0.75, 48))
    els.append(step_row("3", "Renseigne mon code", None, 850, 1.15, 48))
    # gros encart ID + prenom
    card = layer(900, 330)
    d = ImageDraw.Draw(card)
    d.rounded_rectangle([0, 0, 899, 329], 40, fill=WHITE)
    d.text((60, 36), "ID parrain", font=F(F_B, 40), fill=ORANGE)
    d.text((60, 82), ID_PARRAIN, font=F(F_BLACK, 120), fill=BLUE)
    d.text((60, 236), "+ prénom :", font=F(F_B, 50), fill=ORANGE)
    d.text((330, 222), PRENOM, font=F(F_BLACK, 70), fill=BLUE)
    card = card.rotate(-2, resample=Image.BICUBIC, expand=True)
    card, pad = shadow(card, r=16, op=80)
    els.append(El(card, (W - card.width) // 2, 1000 - pad, 1.45, "pop", 0.5))
    note = text_img("et je t'accompagne pour ta 1re reco", F(F_B, 44))
    els.append(El(note, "c", 1370, 2.0))
    return els, 4.6, 3


def scene_outro():
    els = []
    card, pad = shadow(laura_card(880), r=22, op=110)
    els.append(El(card, (W - card.width) // 2, 255 - pad + 20, 0.0, "up", 0.5))
    l = band("Inscription en légende", F(F_BLACK, 62), angle=-2)
    els.append(El(l, "c", 1160, 0.3, "pop"))
    pt = emoji("👇", 80)
    els.append(El(pt, "c", 1290, 0.6, "pop"))
    idl = text_img(f"ID {ID_PARRAIN} · prénom {PRENOM}", F(F_XB, 50))
    els.append(El(idl, "c", 1395, 0.7))
    ins = text_img(f"Laura Alvaro · {INSTA}", F(F_M, 36))
    els.append(El(ins, "c", 1470, 0.85))
    return els, 3.8, 4


def render_scene(spec, t):
    els, d, seed = spec
    base = bg_orange(t, seed)
    for e in els:
        e.draw(base, t)
    return base


def main():
    scenes = [scene_hook(), scene_money(), scene_how(), scene_join(), scene_outro()]
    extras = {1: money_counter}
    XF = 0.3
    starts, t = [], 0.0
    for s in scenes:
        starts.append(t); t += s[1] - XF
    total = t + XF
    out = os.path.join(HERE, "reel_propertips.mp4")
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24",
                           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo",
                           "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-c:a", "aac", "-shortest", "-movflags", "+faststart", out],
                          stdin=subprocess.PIPE)
    n = int(total * FPS)

    def frame_of(i, tt):
        im = render_scene(scenes[i], tt)
        if i in extras:
            extras[i](im, tt)
        return im

    for k in range(n):
        tt = k / FPS
        act = [i for i, s in enumerate(scenes) if starts[i] <= tt < starts[i] + s[1]]
        if len(act) == 2:
            a, b = act
            fa = frame_of(a, tt - starts[a]); fb = frame_of(b, tt - starts[b])
            im = Image.blend(fa, fb, (tt - starts[b]) / XF)
        else:
            i = act[0] if act else len(scenes) - 1
            im = frame_of(i, tt - starts[i])
        ff.stdin.write(im.convert("RGB").tobytes())
    ff.stdin.close(); ff.wait()
    print(f"OK {out} {total:.1f}s")
    cover()


def cover():
    """Couverture 1080x1920, contenu clé dans le carré central 1080x1350 (aperçu de la grille)."""
    base = bg_orange(1.0, 0)
    t = band("Ton entourage vend ?", F(F_BLACK, 72), angle=2)
    base.alpha_composite(t, ((W - t.width) // 2, 300))
    t2 = band("Fais-toi payer l'info", F(F_BLACK, 72), angle=-2)
    base.alpha_composite(t2, ((W - t2.width) // 2, 420))
    card = laura_card(820)
    card, pad = shadow(card, r=22, op=110)
    base.alpha_composite(card, ((W - card.width) // 2 - 150, 600 - pad))
    # pastille montant
    pill = layer(560, 300)
    d = ImageDraw.Draw(pill)
    d.rounded_rectangle([0, 0, 559, 299], 40, fill=WHITE)
    d.text((40, 30), "Novembre 2026", font=F(F_XB, 44), fill=ORANGE)
    d.text((36, 82), "3 100 €", font=F(F_BLACK, 128), fill=BLUE)
    d.text((40, 228), "brut* record du mois", font=F(F_XB, 42), fill=ORANGE)
    pill = pill.rotate(4, resample=Image.BICUBIC, expand=True)
    pill, pp = shadow(pill, r=16, op=90)
    base.alpha_composite(pill, (W - pill.width + pp - 40, 1080 - pp))
    fire = emoji("🔥", 110)
    base.alpha_composite(fire, (W - 170, 1000))
    lg = logo_propertips(70)
    base.alpha_composite(lg, ((W - lg.width) // 2, 1460))
    fn = text_img(FOOTNOTE, F(F_M, 26), maxw=W - 200)
    base.alpha_composite(fn, ((W - fn.width) // 2, 1650))
    out = os.path.join(HERE, "couverture_propertips.jpg")
    base.convert("RGB").save(out, quality=94)
    print("OK", out)


if __name__ == "__main__":
    main()
