#!/usr/bin/env python3
"""Bande son originale du Reel 2 (composée et synthétisée ici, aucun échantillon externe).
Sol majeur, 120 BPM en 4/4 (1 mesure = 2 s, calée sur les scènes), un peu plus rythmée que le Reel 1,
+ bruitages : enveloppe, papier, plume, tintements des cases cochées, scintillements, clés.
Usage : python3 audio.py config.json sortie.wav
"""
import json, sys, wave
import numpy as np

SR = 48000
cfg = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
DUR = float(cfg.get("duree", 30))
NS = int(SR * (DUR + 0.5))
rng = np.random.default_rng(1225)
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


# ---------- partition ----------
mus = Track()
CH = [["G3", "B3", "D4", "F#4"], ["E3", "G3", "B3", "D4"], ["C3", "E3", "G3", "B3"], ["D3", "F#3", "A3", "C4"],
      ["G3", "B3", "D4", "G4"], ["B2", "D3", "F#3", "A3"], ["C3", "E3", "G3", "B3"], ["D3", "F#3", "A3", "D4"],
      ["E3", "G3", "B3", "D4"], ["C3", "E3", "G3", "B3"], ["G3", "B3", "D4", "G4"], ["D3", "F#3", "A3", "C4"],
      ["C3", "E3", "G3", "B3"], ["D3", "F#3", "A3", "D4"], ["G3", "B3", "D4", "A4"]]
ROOT = ["G2", "E2", "C2", "D2", "G2", "B1", "C2", "D2", "E2", "C2", "G2", "D2", "C2", "D2", "G2"]
MEL = [  # (mesure, temps, note, durée en temps) - mélodie originale
    (0, 0, "B5", 1), (0, 1, "D6", 1), (0, 2, "G6", 2),
    (1, 0, "E6", 1.5), (1, 1.5, "D6", .5), (1, 2, "B5", 2),
    (2, 0, "C6", 1), (2, 1, "E6", 1), (2, 2, "G6", 1), (2, 3, "E6", 1),
    (3, 0, "F#6", 2), (3, 2, "A5", 1), (3, 3, "D6", 1),
    (4, 0, "G6", 1.5), (4, 1.5, "F#6", .5), (4, 2, "D6", 1), (4, 3, "B5", 1),
    (5, 0, "D6", 2), (5, 2, "B5", 1), (5, 3, "A5", 1),
    (6, 0, "G5", 1), (6, 1, "C6", 1), (6, 2, "E6", 1), (6, 3, "G6", 1),
    (7, 0, "F#6", 3), (7, 3, "A5", 1),
    (8, 0, "G5", 1), (8, 1, "B5", 1), (8, 2, "E6", 2),
    (9, 0, "E6", 1), (9, 1, "G6", 1), (9, 2, "E6", 1), (9, 3, "C6", 1),
    (10, 0, "D6", 1.5), (10, 1.5, "B5", .5), (10, 2, "G5", 2),
    (11, 0, "A5", 1), (11, 1, "D6", 1), (11, 2, "F#6", 2),
    (12, 0, "E6", 1), (12, 1, "G6", 1), (12, 2, "B6", 2),
    (13, 0, "A6", 2), (13, 2, "F#6", 2),
    (14, 0, "G6", 4),
]
for b, beat, n, d in MEL:
    t = b * BAR + beat * BEAT
    mus.add(music_box(F(n), 2.0), t, .28, -.15)
    if 4 <= b <= 12:
        mus.add(celesta(F(n) / 2), t, .12, .2)
mus.add(bell(F("D7"), 3.5), 14 * BAR + .02, .09, .35)
mus.add(bell(F("B6"), 3.5), 14 * BAR + .5, .07, -.35)

for b, ch in enumerate(CH):
    t = b * BAR; fr = [F(n) for n in ch]
    lvl = .11 if b < 2 else .14
    mus.add(pad(fr, BAR, att=.4, rel=1.0), t, lvl * 1.3)
    # arpège de célesta en croches
    arp = [fr[0] * 2, fr[2] * 2, fr[1] * 2, fr[3] * 2, fr[2] * 2, fr[1] * 2, fr[3] * 2, fr[2] * 2]
    for k in range(0, 8, 2 if b < 1 else 1):
        mus.add(celesta(arp[k] * (2 if k in (3, 6) and b >= 4 else 1), 1.0), t + k * BEAT / 2, .06, .4 * (1 if k % 2 else -1))
    if b >= 1:
        rf = F(ROOT[b]) * 2
        mus.add(pluck(rf), t, .22); mus.add(pluck(rf * 1.5, .6), t + 2 * BEAT, .1)
        if 4 <= b <= 12:
            mus.add(pluck(rf, .5), t + 3.5 * BEAT, .08)
    # pulsation légère : grelots + shaker + petit coup sourd
    if 2 <= b <= 12:
        for k in range(8):
            mus.add(sleigh() if k % 2 == 0 else shaker(), t + k * BEAT / 2, .07 if k % 2 == 0 else .05, .45)
    if 4 <= b <= 11:
        for k in (0, 2):
            mus.add(soft_kick(), t + k * BEAT, .22)

# ---------- bruitages ----------
sfx = Track()


def shimmer(t, base="G6", n=8, gap=.045, gain=.09):
    sc = [0, 4, 7, 11, 12, 16, 19, 23, 24]
    for k in range(n):
        sfx.add(bell(mtof(nn(base) + sc[k % len(sc)]), 1.4), t + k * gap, gain * (.7 + .3 * rng.random()), k / n * 1.2 - .6)


def sparkle(t, d=.6, n=8, gain=.04):
    for k in range(n):
        sfx.add(bell(rng.uniform(2800, 6500), .5), t + rng.uniform(0, d), gain, rng.uniform(-.8, .8))


def whoosh(t, d=.8, f0=300, f1=5000, gain=.3):
    x = bandpass_sweep(noise(d), f0, f1, 1.2); e = np.sin(np.pi * np.clip(tt(d) / d, 0, 1)) ** 2
    sfx.add(x[: len(e)] * e, t, gain)


def paper(t, d=.5, gain=.25):  # froissement / glissement de papier
    x = bandpass_sweep(noise(d), 2500, 4500, 1.5)
    tr = np.abs(np.convolve(rng.standard_normal(len(x)), np.ones(400) / 400, 'same')) * 6
    e = np.sin(np.pi * tt(d)[: len(x)] / d)
    sfx.add(x * e * np.clip(tr, 0, 1.5), t, gain, .1)


def crack(t, gain=.35):  # cachet de cire qui cède
    for k, dt in enumerate((0, .03, .07)):
        d = .05; x = bandpass_sweep(noise(d), 1800, 900, 2.5) * np.exp(-tt(d) / .012)
        sfx.add(x, t + dt, gain * (1 - k * .25))


def quill(t, d, gain=.12):  # plume qui gratte le papier
    n = int(d * SR); x = bandpass_sweep(noise(d), 4000, 6000, 2.0)
    strokes = (np.sin(2 * np.pi * 9 * tt(d)[:n] + rng.random() * 6) > -.2).astype(float)
    strokes = np.convolve(strokes, np.ones(300) / 300, 'same')
    e = np.minimum(1, tt(d)[:n] / .05) * np.minimum(1, (d - tt(d)[:n]) / .08)
    sfx.add(x * strokes * e, t, gain, -.1)


def ding(t, f, gain=.12):
    sfx.add(bell(f, 1.8), t, gain, .15); sfx.add(bell(f * 2, 1.0), t + .01, gain * .35, -.2)


def keys_jingle(t, gain=.13, hits=6):
    for k in range(hits):
        dt = t + k * rng.uniform(.02, .06)
        for _ in range(3):
            f = rng.uniform(2500, 7500); d = .25; tq = tt(d)
            s = (np.sin(2 * np.pi * f * tq) + .5 * np.sin(2 * np.pi * f * 2.7 * tq)) * np.exp(-tq / rng.uniform(.04, .12))
            sfx.add(s, dt, gain * rng.uniform(.5, 1), rng.uniform(-.6, .6))


def thump(t, gain=.35):
    d = .4; tq = tt(d); f = 140 * np.exp(-tq * 6) + 60
    sfx.add(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tq / .09), t, gain)


shimmer(.2, "D6", 7, .06, .06)                 # accroche
quill(.3, 1.2, .07)                            # le titre s'écrit
crack(1.0)                                     # cachet de cire
sparkle(1.05, .8, 10, .04)
paper(1.3, .65, .22)                           # ouverture de l'enveloppe
paper(1.85, .6, .25)                           # la lettre sort
paper(2.5, .45, .18); paper(2.95, .45, .2)     # dépliage
quill(3.3, .6, .12); quill(3.9, .7, .12)       # « Cher Père Noël, cette année, j'aimerais… »
shimmer(4.0, "G6", 9, .045, .08)               # la maison prend vie
sparkle(4.3, 1.2, 12, .035)
whoosh(5.35, 1.0, 300, 6500, .28)              # entrée dans l'intérieur
whoosh(7.55, .8, 4000, 600, .18)               # retour à la lettre
notes = ["G6", "A6", "B6", "D7", "E7", "G7"]
for i in range(len(cfg.get("criteres", []))):  # cases cochées
    t0 = 8.7 + i * 1.0
    paper(t0 + .1, .45, .08)
    ding(t0 + .8, F(notes[i % len(notes)]), .11)
    sparkle(t0 + .82, .35, 4, .03)
keys_jingle(16.0, .05, 3)                      # clés qui tombent
keys_jingle(16.82, .15, 7)                     # clés qui se posent
keys_jingle(17.1, .06, 3)
shimmer(16.9, "D6", 10, .04, .08)              # halo lumineux
for k, t0 in enumerate((18.9, 19.7, 20.5)):    # questions
    whoosh(t0 - .1, .5, 800, 4000, .08); sfx.add(bell(F(["B6", "D7", "G7"][k]), .8), t0 + .3, .05, .3)
paper(21.85, .5, .2); paper(22.5, .5, .22)     # repliage, la lettre rentre
paper(22.85, .4, .18)                          # rabat
thump(23.15, .3); sparkle(23.18, .4, 6, .04)   # cachet apposé
whoosh(23.4, 1.2, 250, 7000, .32)              # envol dans le tourbillon
shimmer(23.5, "G6", 11, .05, .07)
sparkle(24.6, .8, 8, .035)                     # appel à l'action
whoosh(25.6, 1.0, 300, 6500, .25)              # transition finale
shimmer(26.0, "D6", 8, .045, .07)
keys_jingle(26.2, .06, 4)
shimmer(27.6, "B6", 6, .06, .05)               # signature de la collection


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
