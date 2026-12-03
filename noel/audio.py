#!/usr/bin/env python3
"""Bande son originale (composée et synthétisée ici, aucun échantillon externe) :
valse de Noël féerique en ré majeur, 90 BPM en 3/4 (1 mesure = 2 s, calée sur les scènes),
+ bruitages synchronisés (tintement magique, ruban, ouverture du cadeau, scintillements, transitions).
Usage : python3 audio.py config.json sortie.wav
"""
import json, sys, wave
import numpy as np

SR = 48000
cfg = json.load(open(sys.argv[1]))
OUT = sys.argv[2]
DUR = float(cfg.get("duree", 28))
NS = int(SR * (DUR + 0.5))
rng = np.random.default_rng(2026)
BEAT = 60 / 90  # 0,667 s
BAR = 3 * BEAT  # 2 s


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def note_name(n):
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    base = names[n[0]]
    i = 1
    if len(n) > 2 and n[1] in "#b":
        base += 1 if n[1] == "#" else -1
        i = 2
    return 12 * (int(n[i:]) + 1) + base


class Track:
    def __init__(self):
        self.l = np.zeros(NS)
        self.r = np.zeros(NS)

    def add(self, sig, t, gain=1.0, pan=0.0):
        i0 = int(t * SR)
        if i0 >= NS:
            return
        sig = sig[: NS - i0]
        gl, gr = gain * np.sqrt((1 - pan) / 2), gain * np.sqrt((1 + pan) / 2)
        self.l[i0:i0 + len(sig)] += sig * gl
        self.r[i0:i0 + len(sig)] += sig * gr


def env_t(d):
    return np.arange(int(d * SR)) / SR


# ---------- instruments ----------
def music_box(f, d=2.2):
    t = env_t(d)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.9)
         + 0.35 * np.sin(2 * np.pi * f * 2.0 * t) * np.exp(-t / 0.35)
         + 0.18 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t / 0.12)
         + 0.08 * np.sin(2 * np.pi * f * 8.9 * t) * np.exp(-t / 0.05))
    att = np.minimum(1, t / 0.003)
    return s * att


def celesta(f, d=1.8):
    t = env_t(d)
    s = (np.sin(2 * np.pi * f * t) * np.exp(-t / 0.7)
         + 0.25 * np.sin(2 * np.pi * f * 4 * t) * np.exp(-t / 0.18)
         + 0.1 * np.sin(2 * np.pi * f * 3 * t) * np.exp(-t / 0.3))
    return s * np.minimum(1, t / 0.004)


def bell(f, d=3.0):
    t = env_t(d)
    parts = [(1, 1, 1.6), (2.0, .5, .9), (2.76, .35, .7), (5.4, .2, .3), (8.93, .1, .15)]
    s = sum(a * np.sin(2 * np.pi * f * k * t) * np.exp(-t / dec) for k, a, dec in parts)
    return s * np.minimum(1, t / 0.002)


def pad(freqs, d, att=0.8, rel=1.0):
    t = env_t(d + rel)
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0, 0.11):
            ff = f * 2 ** (det / 12)
            ph = rng.random() * 6.28
            for h, a in ((1, 1), (2, .32), (3, .14), (4, .06)):
                s += a * np.sin(2 * np.pi * ff * h * t + ph * h)
    e = np.minimum(1, t / att) * np.where(t > d, np.exp(-(t - d) / (rel / 3)), 1)
    trem = 1 + 0.05 * np.sin(2 * np.pi * 4.5 * t)
    return s * e * trem / (len(freqs) * 3)


def bass(f, d=1.6):
    t = env_t(d)
    s = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t / 0.3)
    return s * np.exp(-t / 0.8) * np.minimum(1, t / 0.01)


def noise(d):
    return rng.standard_normal(int(d * SR))


def bandpass_sweep(x, f0, f1, q=2.0):
    """Biquad passe-bande à fréquence centrale variable (balayage exponentiel)."""
    n = len(x)
    fc = f0 * (f1 / f0) ** (np.arange(n) / max(1, n - 1))
    y = np.zeros(n)
    x1 = x2 = y1 = y2 = 0.0
    for i in range(n):
        w0 = 2 * np.pi * fc[i] / SR
        al = np.sin(w0) / (2 * q)
        b0, b2 = al, -al
        a0, a1, a2 = 1 + al, -2 * np.cos(w0), 1 - al
        yi = (b0 * x[i] + b2 * x2 - a1 * y1 - a2 * y2) / a0
        x2, x1 = x1, x[i]
        y2, y1 = y1, yi
        y[i] = yi
    return y


def sleigh(d=0.18):
    t = env_t(d)
    n = noise(d)
    hp = np.diff(np.concatenate([[0], n]))  # passe-haut simple
    tone = sum(np.sin(2 * np.pi * f * t + rng.random() * 6) for f in (5200, 6900, 8300, 9700))
    return (0.5 * hp + 0.4 * tone * rng.random()) * np.exp(-t / 0.05)


# ---------- partition ----------
music = Track()
CH = [  # accords par mesure (2 s chacune)
    ["D3", "F#3", "A3", "C#4"], ["B2", "D3", "F#3", "A3"], ["G2", "B2", "D3", "F#3"], ["A2", "D3", "E3", "G3"],
    ["B2", "D3", "F#3", "A3"], ["G2", "B2", "D3", "F#3"],
    ["D3", "F#3", "A3", "D4"], ["C#3", "E3", "A3", "C#4"], ["B2", "D3", "F#3", "A3"], ["G2", "B2", "D3", "F#3"],
    ["E3", "G3", "B3", "D4"], ["G2", "B2", "D3", "F#3"], ["A2", "C#3", "E3", "G3"], ["D3", "F#3", "A3", "E4"],
]
ROOT = ["D2", "B1", "G1", "A1", "B1", "G1", "D2", "C#2", "B1", "G1", "E2", "G1", "A1", "D2"]
# mélodie originale (mesure, temps, note, durée en temps)
MEL = [
    (0, 1, "F#5", 1), (0, 2, "A5", 1),
    (1, 0, "D6", 2), (1, 2, "C#6", 1),
    (2, 0, "B5", 1), (2, 1, "A5", 1), (2, 2, "G5", 1),
    (3, 0, "A5", 3),
    (4, 0, "F#5", 1), (4, 1, "B5", 1), (4, 2, "D6", 1),
    (5, 0, "C#6", 2), (5, 2, "B5", 1),
    (6, 0, "A5", 1), (6, 1, "D6", 1), (6, 2, "F#6", 1),
    (7, 0, "E6", 2), (7, 2, "C#6", 1),
    (8, 0, "D6", 1), (8, 1, "B5", 1), (8, 2, "F#5", 1),
    (9, 0, "G5", 2), (9, 2, "B5", 1),
    (10, 0, "E6", 1), (10, 1, "D6", 1), (10, 2, "C#6", 1),
    (11, 0, "B5", 2), (11, 2, "D6", 1),
    (12, 0, "A5", 2), (12, 2, "C#6", 1),
    (13, 0, "D6", 3),
]
for bar, beat, n, d in MEL:
    t = bar * BAR + beat * BEAT
    f = mtof(note_name(n))
    music.add(music_box(f, 2.4), t, 0.30, -0.15)
    if bar >= 6:  # doublure celesta à l'octave inférieure dans la partie « biens »
        music.add(celesta(f / 2, 1.5), t, 0.14, 0.2)
music.add(bell(mtof(note_name("A6")), 4), 13 * BAR + 0.02, 0.10, 0.35)
music.add(bell(mtof(note_name("D7")), 4), 13 * BAR + BEAT, 0.07, -0.35)

for b, ch in enumerate(CH):
    t = b * BAR
    fr = [mtof(note_name(n)) for n in ch]
    lvl = [0.10, 0.11, 0.12, 0.13, 0.15, 0.16, 0.15, 0.15, 0.15, 0.16, 0.17, 0.15, 0.16, 0.16][b]
    music.add(pad(fr, BAR, att=0.6, rel=1.2), t, lvl * 1.4)
    # arpège de célesta (croches) ; plus léger au début
    arp = [fr[0] * 2, fr[1] * 2, fr[2] * 2, fr[3] * 2, fr[2] * 2, fr[1] * 2]
    step = 2 if b < 2 else 1
    for k in range(0, 6, step):
        music.add(celesta(arp[k] * (2 if b in (6, 7, 8, 9) and k % 2 else 1), 1.2), t + k * BEAT / 2, 0.07, 0.4 * (1 if k % 2 else -1))
    if b >= 2:
        rf = mtof(note_name(ROOT[b])) * 2
        music.add(bass(rf), t, 0.2)
        if 6 <= b <= 11:  # pulsation de valse « oom-pah-pah »
            for k in (1, 2):
                music.add(bass(rf * 1.5, 0.5), t + k * BEAT, 0.06)
    # grelots discrets pendant la présentation des biens
    if 6 <= b <= 11:
        for k in range(6):
            music.add(sleigh(), t + k * BEAT / 2, 0.05 if k % 2 else 0.09, 0.5)

# ---------- bruitages ----------
sfx = Track()


def shimmer(t, base="D6", n=9, gap=0.045, gain=0.11):
    scale = [0, 4, 7, 11, 12, 16, 19, 23, 24, 28, 31]
    for k in range(n):
        f = mtof(note_name(base) + scale[k % len(scale)])
        sfx.add(bell(f, 1.6), t + k * gap, gain * (0.7 + 0.3 * rng.random()), (k / n) * 1.2 - 0.6)


def sparkle(t, d=0.8, n=10, gain=0.05):
    for k in range(n):
        f = rng.uniform(2500, 6000)
        sfx.add(bell(f, 0.6), t + rng.uniform(0, d), gain, rng.uniform(-0.8, 0.8))


def whoosh(t, d=0.9, f0=300, f1=5000, gain=0.35):
    x = bandpass_sweep(noise(d), f0, f1, 1.2)
    tt = env_t(d)
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** 2
    sfx.add(x * e, t, gain)


def swish(t, d=0.7, gain=0.25):  # ruban de soie
    x = bandpass_sweep(noise(d), 1800, 5500, 3.0)
    tt = env_t(d)
    sfx.add(x * np.sin(np.pi * tt / d) ** 1.5, t, gain, 0.2)


def whoomp(t, gain=0.5):  # coup sourd doux
    tt = env_t(0.9)
    f = 130 * np.exp(-tt * 1.0)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt / 0.3) * np.minimum(1, tt / 0.02)
    sfx.add(s, t, gain)


shimmer(0.25, "A5", 7, 0.06, 0.07)        # tintement magique d'ouverture
sparkle(1.0, 2.5, 8, 0.03)
swish(4.05, 0.6, 0.2)                      # le noeud se desserre
swish(4.8, 0.9, 0.28)                      # le ruban se détache
whoosh(5.6, 0.5, 600, 3000, 0.12)          # le couvercle se soulève
whoomp(5.95, 0.42)                         # ouverture du cadeau
shimmer(6.0, "D6", 11, 0.035, 0.10)        # lumière dorée
sparkle(6.1, 1.4, 16, 0.045)
shimmer(7.95, "A5", 11, 0.06, 0.09)        # la maison émerge
sparkle(8.6, 2.6, 18, 0.035)
whoosh(11.2, 1.3, 250, 7000, 0.35)         # transition lumineuse vers les photos
shimmer(11.9, "D6", 8, 0.04, 0.08)
N = max(1, len(cfg.get("biens", [])))
BD = 10 / N
for i in range(1, N):                      # balayage lumineux entre deux biens
    tb = 12 + i * BD
    whoosh(tb - 0.45, 0.8, 500, 6000, 0.2)
    sparkle(tb - 0.1, 0.5, 6, 0.035)
whoosh(21.3, 1.1, 300, 6500, 0.3)          # transition vers l'écran final
shimmer(21.95, "D6", 9, 0.045, 0.08)
sparkle(22.4, 1.5, 10, 0.035)              # clés dorées
shimmer(24.65, "F#6", 5, 0.05, 0.06)       # apparition du contact
sparkle(25.8, 1.0, 8, 0.04)                # appel à l'action

# ---------- mix, réverbération, mastering ----------
def reverb(x, sec=2.4, seed=1):
    r = np.random.default_rng(seed)
    n = int(sec * SR)
    t = np.arange(n) / SR
    ir = r.standard_normal(n) * np.exp(-t / (sec / 6.5))
    ir[: int(0.02 * SR)] = 0
    ir /= np.sqrt(np.sum(ir ** 2))
    m = len(x) + n
    nf = 1 << (m - 1).bit_length()
    y = np.fft.irfft(np.fft.rfft(x, nf) * np.fft.rfft(ir, nf), nf)[: len(x)]
    return y


L = music.l + sfx.l
R = music.r + sfx.r
wet = 0.32
L = L + wet * reverb(L, seed=1)
R = R + wet * reverb(R, seed=2)
# fondu de sortie
n = int(DUR * SR)
L, R = L[:n], R[:n]
fo = int(0.8 * SR)
L[-fo:] *= np.linspace(1, 0, fo) ** 2
R[-fo:] *= np.linspace(1, 0, fo) ** 2
fi = int(0.05 * SR)
L[:fi] *= np.linspace(0, 1, fi)
R[:fi] *= np.linspace(0, 1, fi)
# normalisation douce (crête à -1 dBFS) + légère compression
st = np.stack([L, R])
st = np.tanh(st / np.max(np.abs(st)) * 1.4) / np.tanh(1.4)
st *= 10 ** (-1 / 20)
pcm = (st.T * 32767).astype(np.int16)
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(pcm.tobytes())
print("OK", OUT, f"{DUR:.1f} s")
