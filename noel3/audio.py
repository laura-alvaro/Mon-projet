#!/usr/bin/env python3
"""Bande son originale du Reel 3 « Le lutin grincheux » (composée et synthétisée ici, aucun échantillon externe).
Ré mineur facétieux en pizzicato (120 BPM, 1 mesure = 2 s), qui s'éclaire en Ré majeur sur l'écran final,
+ bruitages humoristiques : boing, étiquette qui gonfle, déclencheur et flash, pelletées, papiers, boule de neige, grognement.
Usage : python3 audio.py config.json sortie.wav
"""
import json, sys, wave
import numpy as np

SR = 48000
cfg = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
DUR = float(cfg.get("duree", 30))
NS = int(SR * (DUR + 0.5))
rng = np.random.default_rng(2412)
BEAT = 0.5
BAR = 4 * BEAT


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def nn(n):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    b, i = names[n[0]], 1
    if len(n) > 2 and n[1] in "#b":
        b += 1 if n[1] == "#" else -1; i = 2
    return 12 * (int(n[i:]) + 1) + b


def F(n):
    return mtof(nn(n))


class Track:
    def __init__(self):
        self.l = np.zeros(NS); self.r = np.zeros(NS)

    def add(self, sig, t, gain=1.0, pan=0.0):
        i0 = int(t * SR)
        if i0 >= NS or i0 < 0:
            return
        sig = sig[: NS - i0]
        self.l[i0:i0 + len(sig)] += sig * gain * np.sqrt((1 - pan) / 2)
        self.r[i0:i0 + len(sig)] += sig * gain * np.sqrt((1 + pan) / 2)


def tt(d):
    return np.arange(int(d * SR)) / SR


def music_box(f, d=2.0):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .8) + .35 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .3)
            + .16 * np.sin(2 * np.pi * 5.4 * f * t) * np.exp(-t / .1)) * np.minimum(1, t / .003)


def celesta(f, d=1.4):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) * np.exp(-t / .55) + .25 * np.sin(2 * np.pi * 4 * f * t) * np.exp(-t / .15)) * np.minimum(1, t / .004)


def bell(f, d=2.5):
    t = tt(d)
    parts = [(1, 1, 1.4), (2.0, .5, .8), (2.76, .35, .6), (5.4, .2, .25), (8.93, .1, .12)]
    return sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / dc) for k, a, dc in parts) * np.minimum(1, t / .002)


def pad(freqs, d, att=.5, rel=1.0):
    t = tt(d + rel); s = np.zeros_like(t)
    for f in freqs:
        for det in (-.12, 0, .11):
            ff = f * 2 ** (det / 12); ph = rng.random() * 6.28
            for h, a in ((1, 1), (2, .3), (3, .12), (4, .05)):
                s += a * np.sin(2 * np.pi * ff * h * t + ph * h)
    e = np.minimum(1, t / att) * np.where(t > d, np.exp(-(t - d) / (rel / 3)), 1)
    return s * e * (1 + .05 * np.sin(2 * np.pi * 5 * t)) / (len(freqs) * 3)


def pluck(f, d=.9):  # basse pincée (pizzicato)
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + .4 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / .12)) * np.exp(-t / .35) * np.minimum(1, t / .006)


def noise(d):
    return rng.standard_normal(int(d * SR))


def hp(x):
    return np.diff(np.concatenate([[0], x]))


def bandpass_sweep(x, f0, f1, q=2.0):
    n = len(x); fc = f0 * (f1 / f0) ** (np.arange(n) / max(1, n - 1)); y = np.zeros(n)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(n):
        w0 = 2 * np.pi * fc[i] / SR; al = np.sin(w0) / (2 * q)
        a0, a1, a2 = 1 + al, -2 * np.cos(w0), 1 - al
        yi = (al * x[i] - al * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1, y2, y1 = x1, x[i], y1, yi; y[i] = yi
    return y


def sleigh(d=.16):
    t = tt(d)
    tone = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (5300, 7100, 8400, 9900))
    return (.5 * hp(noise(d)) + .35 * tone * rng.random()) * np.exp(-t / .045)


def shaker(d=.08):
    t = tt(d)
    return hp(hp(noise(d))) * np.exp(-t / .025)


def soft_kick(d=.35):
    t = tt(d); f = 110 * np.exp(-t * 18) + 48
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .12)


def pizz(f, d=.45, bright=.5):
    """Pizzicato par Karplus-Strong (vectorisé par blocs)."""
    N = max(2, int(SR / f)); n = int(d * SR)
    y = np.zeros(n + N + 1); y[:N + 1] = rng.uniform(-1, 1, N + 1) * np.hanning(N + 1)
    k = .5 + .48 * bright
    i = N + 1
    while i < len(y):
        j = min(len(y), i + N)
        y[i:j] = .996 * (k * y[i - N:j - N] + (1 - k) * y[i - N - 1:j - N - 1])
        i = j
    out = y[N + 1:N + 1 + n]
    return out * np.minimum(1, (d - tt(d)[:len(out)]) / .03)


def woodblock(f=1200, d=.09):
    t = tt(d)
    return (np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.3 * t)) * np.exp(-t / .018)


# ---------- partition ----------
mus = Track()
E8 = BEAT / 2
# grille : 13 mesures facétieuses en ré mineur (0–26 s) puis 2 mesures en ré majeur (écran final)
BASS = ["D2", "D2", "Bb1", "A1", "D2", "G1", "Bb1", "A1", "D2", "G1", "Bb1", "A1", "E2"]
# motif « sur la pointe des pieds » en croches (None = silence), transposé selon la mesure
MOTIF_A = ["D5", None, "F5", None, "A5", "G#5", "A5", None]
MOTIF_B = ["Bb5", None, "A5", None, "G5", None, "F5", "E5"]
MOTIF_C = ["D5", "E5", "F5", None, "E5", None, "C#5", None]
PHR = [MOTIF_A, MOTIF_B, MOTIF_A, MOTIF_C]
for b in range(13):
    t = b * BAR
    r = F(BASS[b])
    # basse pizzicato marchée : fondamentale / quinte, staccato
    for k, m in enumerate((1, 1.5, 1, 1.5)):
        mus.add(pizz(r * m * 2, .35, .35), t + k * BEAT, .30 if k % 2 == 0 else .2, -.2)
    # contretemps : petit accord pincé
    if b >= 1:
        for k in (1, 3):
            for iv in (3, 7):
                mus.add(pizz(r * 4 * 2 ** (iv / 12), .2, .7), t + k * BEAT + E8, .07, .3)
    # mélodie (absente pendant l'accroche, plus discrète sous les textes)
    if b >= 1 and b != 11:
        ph = PHR[(b - 1) % 4]
        for k, n in enumerate(ph):
            if n:
                mus.add(pizz(F(n), .3, .8), t + k * E8, .16, .15)
                if b >= 5 and k % 2 == 0:
                    mus.add(celesta(F(n) * 2, .6), t + k * E8, .035, .35)
    # woodblock « tic-tac » malicieux
    if 1 <= b <= 10:
        for k in range(8):
            if k in (0, 3, 6) or (b % 2 and k == 7):
                mus.add(woodblock(1500 if k else 1100), t + k * E8, .05, .5)
# accroche : gamme chromatique montante qui « monte un mauvais coup »
for k, n in enumerate(["A4", "A#4", "B4", "C5", "C#5", "D5"]):
    mus.add(pizz(F(n), .25, .7), .9 + k * .12, .12, .1)
# mesure 11 (22–24 s) : suspense, trémolo pizzicato sur la dominante
for k in range(16):
    mus.add(pizz(F("A4") * (1 if k % 2 else 2 ** (1 / 12)), .15, .8), 22 + k * E8 / 2, .08 + k * .004, .1)
# le pizzicato Karplus-Strong est plus discret que les autres timbres : on le remonte
mus.l *= 2.6; mus.r *= 2.6
# écran final (26–30 s) : ré majeur chaleureux, boîte à musique + pad
FIN = [(26, ["D3", "F#3", "A3", "D4"]), (28, ["G3", "B3", "D4", "F#4"])]
for t0, ch in FIN:
    mus.add(pad([F(n) for n in ch], BAR, att=.3, rel=1.2), t0, .11)
    mus.add(pizz(F(ch[0]) / 2, .8, .3), t0, .5)
for b, beat, n, d in [(13, 0, "F#5", 1), (13, 1, "A5", 1), (13, 2, "D6", 2), (14, 0, "B5", 1), (14, 1, "A5", 1), (14, 2, "D6", 2)]:
    mus.add(music_box(F(n), 2.0), b * BAR + beat * BEAT, .13, -.1)
mus.add(bell(F("D7"), 3.0), 28 + 1.0, .07, .3)

# ---------- bruitages ----------
sfx = Track()


def shimmer(t, base="D6", n=8, gap=.045, gain=.07):
    sc = [0, 4, 7, 11, 12, 16, 19, 23, 24]
    for k in range(n):
        sfx.add(bell(mtof(nn(base) + sc[k % len(sc)]), 1.4), t + k * gap, gain * (.7 + .3 * rng.random()), k / n * 1.2 - .6)


def sparkle(t, d=.6, n=8, gain=.035):
    for k in range(n):
        sfx.add(bell(rng.uniform(2800, 6500), .5), t + rng.uniform(0, d), gain, rng.uniform(-.8, .8))


def whoosh(t, d=.8, f0=300, f1=5000, gain=.25, pan=0):
    x = bandpass_sweep(noise(d), f0, f1, 1.2); e = np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 2
    sfx.add(x[: len(e)] * e, t, gain, pan)


def boing(t, f=180, d=.6, gain=.22, pan=.3):
    tq = tt(d); fr = f * (1 + .9 * np.exp(-tq * 5) * np.sin(2 * np.pi * 11 * tq)) * (1 + tq * .8)
    sfx.add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.exp(-tq / .22) * np.minimum(1, tq / .004), t, gain, pan)


def snicker(t, n=6, gain=.07, pan=.35):  # ricanement « hé hé hé » (voyelle synthétique, pas de voix)
    for k in range(n):
        d = .09; tq = tt(d); f0 = 520 + 40 * (k % 2) - k * 8
        saw = sum(np.sin(2 * np.pi * f0 * h * tq) / h for h in range(1, 12))
        v = bandpass_sweep(saw, 1700, 1500, 3) + .5 * bandpass_sweep(saw, 700, 650, 3)
        sfx.add(v * np.sin(np.pi * tq / d) ** .7, t + k * .13, gain, pan)


def inflate(t, d=1.9, gain=.13, pan=.2):  # l'étiquette gonfle : sifflement qui monte
    tq = tt(d); fr = 260 * 3.2 ** (tq / d) * (1 + .03 * np.sin(2 * np.pi * 14 * tq))
    tone = np.sin(2 * np.pi * np.cumsum(fr) / SR) + .3 * np.sin(4 * np.pi * np.cumsum(fr) / SR)
    air = bandpass_sweep(noise(d), 900, 2600, 1.5) * .6
    e = np.minimum(1, tq / .1) * np.minimum(1, (d - tq) / .05)
    sfx.add((tone * .6 + air) * e, t, gain, pan)


def tick(t, f=2400, gain=.07, pan=.25):
    sfx.add(woodblock(f, .06), t, gain, pan)


def shutter(t, gain=.3, pan=.3):
    for dt, f in ((0, 3000), (.07, 2200)):
        d = .04; x = bandpass_sweep(noise(d), f, f * .7, 2) * np.exp(-tt(d) / .008)
        sfx.add(x, t + dt, gain, pan)


def flash_whine(t, d=.45, gain=.05, pan=.3):
    tq = tt(d); fr = 1800 + 6000 * (tq / d) ** 1.5
    sfx.add(np.sin(2 * np.pi * np.cumsum(fr) / SR) * np.minimum(1, tq / .05), t, gain, pan)


def thud(t, gain=.25, d=.25, f0=500, f1=120, pan=-.3):  # neige qui retombe
    x = bandpass_sweep(noise(d), f0, f1, 1.0) * np.exp(-tt(d) / (d / 4))
    sfx.add(x, t, gain, pan)


def paper(t, d=.5, gain=.2, pan=0):
    x = bandpass_sweep(noise(d), 2500, 4500, 1.5)
    tr = np.abs(np.convolve(rng.standard_normal(len(x)), np.ones(400) / 400, 'same')) * 6
    e = np.sin(np.pi * tt(d)[: len(x)] / d)
    sfx.add(x * e * np.clip(tr, 0, 1.5), t, gain, pan)


def ding(t, f, gain=.1):
    sfx.add(bell(f, 1.8), t, gain, .15); sfx.add(bell(f * 2, 1.0), t + .01, gain * .35, -.2)


def growl(t, d=.65, gain=.16, pan=.2):  # grognement de dessin animé (synthétique)
    tq = tt(d); fr = 95 * (1 + .12 * np.sin(2 * np.pi * 6 * tq)) * (1 - .15 * tq / d)
    ph = np.cumsum(fr) / SR; saw = 2 * (ph % 1) - 1
    v = bandpass_sweep(saw, 650, 420, 2.5) * (1 + .7 * np.sin(2 * np.pi * 28 * tq))
    sfx.add(v * np.minimum(1, tq / .05) * np.minimum(1, (d - tq) / .12), t, gain, pan)


def keys_jingle(t, gain=.1, hits=5):
    for k in range(hits):
        dt = t + k * rng.uniform(.02, .06)
        for _ in range(3):
            f = rng.uniform(2500, 7500); d = .25; tq = tt(d)
            s = (np.sin(2 * np.pi * f * tq) + .5 * np.sin(2 * np.pi * f * 2.7 * tq)) * np.exp(-tq / rng.uniform(.04, .12))
            sfx.add(s, dt, gain * rng.uniform(.5, 1), rng.uniform(-.6, .6))


ES = lambda i: 3 + 5 * i
# accroche
boing(.38, 170, .7, .2)
snicker(.95, 7, .06)
for i in range(4):  # transitions + pastille + coche de la solution
    s = ES(i)
    whoosh(s - .3, .6, 600, 5000, .12); sparkle(s - .1, .4, 5, .03)
    sfx.add(woodblock(900, .1), s + .1, .08, 0)
    whoosh(s + 2.5, .45, 1500, 5000, .06)
    ding(s + 3.0, F(["A6", "B6", "C#7", "D7"][i]), .1); sparkle(s + 3.05, .3, 4, .03)
# erreur 1 : l'étiquette gonfle, les acquéreurs fuient
s = ES(0)
inflate(s + .3, 1.9)
for k in range(1, 6):
    tick(s + .3 + 1.9 * k / 6, 2000 + k * 200)
for k in range(2):
    t0 = s + 1.6 + k * .3
    sfx.add(woodblock(700, .12), t0 + .95, .07, -.5)          # « ?! »
    sfx.add(woodblock(950, .12), t0 + 1.05, .06, -.5)
    whoosh(t0 + 1.4, .7, 2500, 400, .1, -.6)                  # ils repartent
# erreur 2 : photo ratée au flash, puis photo soignée
s = ES(1)
flash_whine(s + .35); shutter(s + .83); thud(s + .9, .12, .15, 3000, 1500, .3)
boing(s + 1.0, 260, .4, .1, -.2)                              # la carte surgit
whoosh(s + 1.9, .5, 800, 3500, .1, -.2)                       # retournement
ding(s + 2.4, F("E7"), .06); sparkle(s + 2.4, .4, 6, .03)
# erreur 3 : pelletées de neige sur le panneau
s = ES(2)
for k in range(7):
    whoosh(s + .4 + k * .27, .3, 500, 1500, .07, .1)
    thud(s + .9 + k * .27, .14)
boing(s + 2.15, 330, .45, .09, -.4)                           # loupe « ? »
# erreur 4 : le dossier s'envole
s = ES(3)
whoosh(s + .4, 2.6, 250, 2500, .18, -.3)                      # bourrasque
for k in range(6):
    paper(s + .6 + k * .18, .45, .12, -.3 + k * .05)
# fin : boule de neige, grognement, fuite
whoosh(22.95, .45, 700, 2500, .14, -.3)
thud(23.36, .4, .35, 900, 150, .2); sparkle(23.4, .3, 5, .03)
for k in range(4):                                            # petits oiseaux du vertige
    sfx.add(bell(F(["E7", "G7", "E7", "G7"][k]), .4), 23.55 + k * .17, .03, .4)
growl(23.6, .7, .17)
for k in range(10):                                           # il déguerpit sur la pointe des pieds
    sfx.add(pizz(F("D5") * 2 ** ((k % 5) / 12), .12, .8), 24.35 + k * .12, .07, .3 + k * .05)
whoosh(25.6, 1.0, 300, 6500, .22)                             # transition finale
shimmer(26.0, "D6", 8, .045, .06)
keys_jingle(26.2, .06, 4)
shimmer(27.6, "A6", 6, .06, .045)                             # signature de la collection


# ---------- mix ----------

def reverb(x, sec=2.2, seed=1):
    r = np.random.default_rng(seed); n = int(sec * SR); t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t / (sec / 6.5)); ir[: int(.02 * SR)] = 0; ir /= np.sqrt(np.sum(ir ** 2))
    nf = 1 << (len(x) + n - 1).bit_length()
    return np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[: len(x)]


L = mus.l + sfx.l; R = mus.r + sfx.r
L = L + .28 * reverb(L, seed=1); R = R + .28 * reverb(R, seed=2)
n = int(DUR * SR); L, R = L[:n], R[:n]
fo = int(.8 * SR); L[-fo:] *= np.linspace(1, 0, fo) ** 2; R[-fo:] *= np.linspace(1, 0, fo) ** 2
fi = int(.05 * SR); L[:fi] *= np.linspace(0, 1, fi); R[:fi] *= np.linspace(0, 1, fi)
st = np.stack([L, R]); st = np.tanh(st / np.max(np.abs(st)) * 1.2) / np.tanh(1.2) * 10 ** (-1 / 20)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st.T * 32767).astype(np.int16).tobytes())
print("OK", OUT, f"{DUR:.1f} s")
