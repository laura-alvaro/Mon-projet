#!/usr/bin/env python3
"""Bande-son originale (composée et synthétisée ici, donc sans droits tiers) + effets sonores.

Tempo 120 BPM : 1 mesure = 2 s, chaque scène (4 s) = 2 mesures, la musique suit le découpage.
Ré majeur. Célesta en arpèges, glockenspiel pour la mélodie, nappe de cordes, basse douce,
grelots discrets à partir de la scène 4, accord final tenu.
Sortie : output/bande_son.wav (48 kHz stéréo).

Usage : python3 music.py [nombre_de_biens]   (cale les transitions de la scène 4)
"""
import sys, os
import numpy as np

SR = 48000
DUR = 28.0
N = int(SR * DUR)
rng = np.random.default_rng(2026)
L = np.zeros(N); Rr = np.zeros(N)
NB = int(sys.argv[1]) if len(sys.argv) > 1 else 3


def mtof(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def add(sig, t0, pan=0.0, gain=1.0):
    i = int(t0 * SR)
    if i >= N:
        return
    sig = sig[: N - i] * gain
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + len(sig)] += sig * gl * 1.414
    Rr[i:i + len(sig)] += sig * gr * 1.414


def tt(d):
    return np.arange(int(d * SR)) / SR


def bell(f, d=2.5, decay=2.2, bright=1.0):
    """timbre de cloche / célesta : partiels légèrement inharmoniques"""
    t = tt(d)
    s = np.zeros_like(t)
    for ratio, amp, dk in ((1, 1, 1), (2.0, .38 * bright, 1.7), (3.01, .16 * bright, 2.6), (4.17, .09 * bright, 3.6), (5.43, .05 * bright, 4.5)):
        if f * ratio < SR / 2.2:
            s += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-t * decay * dk)
    att = np.minimum(1, t / 0.004)
    return s * att


def pad(freqs, d, att=0.8, rel=1.0):
    t = tt(d)
    s = np.zeros_like(t)
    for f in freqs:
        for det in (-0.12, 0.12):
            ff = f * 2 ** (det / 12)
            vib = 1 + 0.0025 * np.sin(2 * np.pi * 5.2 * t + f)
            ph = 2 * np.pi * np.cumsum(ff * vib) / SR
            s += np.sin(ph) + 0.18 * np.sin(2 * ph) + 0.06 * np.sin(3 * ph)
    env = np.minimum(1, t / att) * np.minimum(1, (d - t) / rel)
    return s * np.clip(env, 0, 1) / (len(freqs) * 2)


def noise_burst(d, decay, hp=True):
    t = tt(d)
    n = rng.standard_normal(len(t))
    if hp:
        n = np.diff(n, prepend=0)
        n = np.diff(n, prepend=0)
    return n * np.exp(-t * decay)


def lowpass(x, a):
    """filtre passe-bas 1 pôle (a scalaire ou tableau entre 0 et 1)"""
    y = np.empty_like(x)
    acc = 0.0
    a = np.broadcast_to(a, x.shape)
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


# ---------------- harmonie (une entrée par mesure de 2 s) ----------------
D, E, Fs, G, A, B, Cs = 62, 64, 66, 67, 69, 71, 73
CH = [
    [D, Fs, A, Cs + 12 - 12, E + 12],       # 0  Dmaj9
    [B - 12, D, Fs, A],                     # 1  Bm7
    [G - 12, B - 12, D, Fs],                # 2  Gmaj7
    [A - 12, D, E, A],                      # 3  Asus4
    [B - 12, D, Fs, A],                     # 4  Bm7
    [G - 12, B - 12, D, Fs],                # 5  Gmaj7 -> A
    [D, Fs, A, D + 12],                     # 6  D
    [B - 12, D, Fs, B],                     # 7  Bm
    [G - 12, B - 12, D, G],                 # 8  G
    [A - 12, Cs, E, A],                     # 9  A
    [G - 12, B - 12, D, Fs],                # 10 Gmaj7
    [D, Fs, A, E + 12],                     # 11 Dadd9
    [G - 12, B - 12, D, G],                 # 12 G/D
    [D, Fs, A, D + 12],                     # 13 D
]
BASS = [D - 24, B - 36, G - 36, A - 36, B - 36, G - 36, D - 24, B - 36, G - 36, A - 36, G - 36, D - 24, G - 36, D - 24]

# nappe (cordes douces), plus présente à partir de la scène 3
for bar, ch in enumerate(CH):
    t0 = bar * 2.0
    lvl = [0.10, 0.10, 0.12, 0.13, 0.16, 0.18, 0.2, 0.2, 0.2, 0.2, 0.2, 0.18, 0.16, 0.15][bar]
    d = 2.9 if bar < 13 else 4.6
    add(pad([mtof(m) for m in ch], d, att=0.9, rel=1.0), t0 - 0.2 if bar else 0, 0, lvl)

# célesta : arpèges en croches
for bar, ch in enumerate(CH):
    notes = sorted(set([m + 12 for m in ch] + [ch[1] + 24, ch[2] + 24]))
    patt = [0, 1, 2, 3, 4, 3, 2, 1] if bar % 2 == 0 else [1, 2, 3, 4, 5 % len(notes), 4, 3, 2]
    lvl = 0.10 if bar < 6 else 0.075
    if bar == 13:
        patt = patt[:4]
    for k, p in enumerate(patt):
        m = notes[p % len(notes)]
        add(bell(mtof(m), 1.6, 3.2, 0.6), bar * 2 + k * 0.25, -0.35 + 0.1 * (k % 3), lvl * (1 if k % 2 == 0 else 0.75))

# mélodie (glockenspiel), originale, à partir de la scène 2
MEL = {  # mesure: [(note, durée en temps)]
    2: [(Fs + 12, 1), (E + 12, 1), (D + 12, 1), (B, 1)],
    3: [(Cs + 12 - 12 + 12, 1), (D + 12, 1), (E + 12, 2)],
    4: [(Fs + 12, 1), (A + 12, 1), (Fs + 12, 1), (E + 12, 1)],
    5: [(D + 12, 1), (B, 1), (Cs + 12, 2)],
    6: [(A + 12, 1.5), (Fs + 12, .5), (D + 12, 1), (Fs + 12, 1)],
    7: [(E + 12, 1), (D + 12, 1), (B, 2)],
    8: [(D + 12, 1), (E + 12, 1), (Fs + 12, 1), (G + 12, 1)],
    9: [(A + 12, 2), (E + 12, 2)],
    10: [(B + 12, 1), (A + 12, 1), (G + 12, 1), (E + 12, 1)],
    11: [(Fs + 12, 2), (A + 12, 2)],
    12: [(B + 12, 1), (A + 12, 1), (G + 12, 1), (Fs + 12, 1)],
    13: [(A + 12, 1), (D + 24, 3)],
}
for bar, notes in MEL.items():
    pos = 0.0
    for m, d in notes:
        add(bell(mtof(m), 3.0, 1.4, 1.0), bar * 2 + pos * 0.5, 0.2, 0.2 if bar < 6 else 0.24)
        add(bell(mtof(m) * 2, 1.0, 4.0, 0.4), bar * 2 + pos * 0.5, 0.3, 0.035)
        pos += d

# basse douce (scène 3 et suivantes)
for bar in range(4, 14):
    f = mtof(BASS[bar])
    for k in (0, 1):
        if bar == 13 and k:
            continue
        t = tt(2.2 if bar < 13 else 4.0)
        s = (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)) * np.exp(-t * 1.4) * np.minimum(1, t / 0.01)
        add(s, bar * 2 + k * 1.0, 0, 0.15 if bar >= 6 else 0.1)

# grelots discrets en croches (scène 4)
for i in range(int(12 / 0.25), int(22 / 0.25)):
    t0 = i * 0.25
    acc = 1.0 if i % 2 == 0 else 0.55
    s = noise_burst(0.12, 38) * acc
    for fq in (6200, 7400, 8900):
        s[:len(s)] += 0.25 * np.sin(2 * np.pi * fq * tt(0.12)) * np.exp(-tt(0.12) * 45) * acc
    add(s, t0, 0.3 * np.sin(i), 0.011)

# ---------------- effets sonores ----------------
def chime(t0, base=D + 24, gain=0.22, up=True):
    seq = [0, 4, 7, 12, 16, 19] if up else [19, 16, 12, 7]
    for k, iv in enumerate(seq):
        add(bell(mtof(base + iv), 2.5, 1.8, 0.8), t0 + k * 0.055, -0.6 + 0.25 * k, gain * (1 - k * 0.08))


def shimmer(t0, d, gain=0.1, n=40, rise=True):
    for k in range(n):
        u = k / n
        tk = t0 + (u if rise else rng.random()) * d
        f = (2400 + (5200 * u if rise else 0) + rng.random() * 2200)
        add(bell(f, 0.8, 5, 0.3), tk, rng.uniform(-0.8, 0.8), gain * (0.4 + 0.6 * (u if rise else 1)))


def whoosh(t0, d, gain=0.18, up=True):
    t = tt(d)
    n = rng.standard_normal(len(t))
    u = t / d
    a = (0.02 + 0.25 * u) if up else (0.27 - 0.25 * u)
    s = lowpass(n, a) - lowpass(n, a * 0.15)
    env = np.sin(np.pi * np.clip(u, 0, 1)) ** 2
    add(s * env, t0, 0, gain)


def thump(t0, gain=0.3, f0=110, f1=45, d=1.2):
    t = tt(d)
    f = f1 + (f0 - f1) * np.exp(-t * 6)
    s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2) * np.minimum(1, t / 0.005)
    add(s, t0, 0, gain)


def jingle_keys(t0, gain=0.12):
    for k in range(9):
        tk = t0 + rng.random() * 0.45
        for _ in range(3):
            f = rng.uniform(3200, 8500)
            t = tt(0.25)
            add(np.sin(2 * np.pi * f * t) * np.exp(-t * rng.uniform(18, 30)), tk, rng.uniform(-0.5, 0.5), gain / 3)


chime(0.55, gain=0.18)                      # tintement magique d'ouverture
shimmer(0.7, 1.2, 0.05, 20)                  # apparition du premier texte
whoosh(3.6, 0.8, 0.08)                       # fin de plan
shimmer(4.0, 1.2, 0.06, 24)                  # le ruban se dénoue
whoosh(5.05, 0.6, 0.16)                      # le couvercle s'envole
thump(5.3, 0.12, 180, 90, 0.5)               # ouverture du cadeau (souffle sourd)
add(noise_burst(0.35, 14, hp=True), 5.3, -0.2, 0.018)  # froissement du papier
chime(5.4, D + 24, 0.2)                      # lumière dorée
shimmer(5.4, 2.0, 0.07, 46)                  # scintillement
shimmer(7.8, 2.0, 0.08, 50)                  # la maison émerge
whoosh(7.8, 1.9, 0.1)
chime(9.7, A + 12, 0.16)                     # la maison se pose
whoosh(10.8, 1.3, 0.16)                      # transition lumineuse
shimmer(10.9, 1.2, 0.09, 40)
thump(12.0, 0.32)                            # impact doux, entrée des biens
chime(12.0, D + 24, 0.14, up=False)
dur4 = 10.0 / NB
for i in range(1, NB):                       # balayages entre biens
    whoosh(12.0 + i * dur4 - 0.45, 0.9, 0.12)
    shimmer(12.0 + i * dur4 - 0.2, 0.5, 0.05, 14, rise=False)
whoosh(21.1, 0.9, 0.14)                      # transition vers l'écran final
shimmer(21.4, 0.8, 0.08, 30)
thump(22.0, 0.22)
jingle_keys(22.65, 0.14)                     # les clés
chime(23.7, Fs + 12, 0.1)                    # nom
shimmer(25.5, 0.9, 0.04, 16)                 # reflet sur le bouton

# ---------------- réverbération (convolution) ----------------
ir_t = tt(2.6)
irl = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.55)
irr = rng.standard_normal(len(ir_t)) * np.exp(-ir_t / 0.55)
irl[:int(0.012 * SR)] = 0; irr[:int(0.017 * SR)] = 0
irl /= np.sqrt(np.sum(irl ** 2)); irr /= np.sqrt(np.sum(irr ** 2))


def conv(x, h):
    n = 1 << int(np.ceil(np.log2(len(x) + len(h))))
    return np.fft.irfft(np.fft.rfft(x, n) * np.fft.rfft(h, n), n)[:len(x)]


wet = 0.32
outL = L + wet * conv(L, irl)
outR = Rr + wet * conv(Rr, irr)
st = np.stack([outL, outR], 1)
# fondu de fin
t = np.arange(N) / SR
st *= np.clip((DUR - t) / 1.2, 0, 1)[:, None] ** 0.7
st[: int(0.02 * SR)] *= np.linspace(0, 1, int(0.02 * SR))[:, None]
st /= np.max(np.abs(st)) / 0.89

os.makedirs(os.path.join(os.path.dirname(__file__) or '.', 'output'), exist_ok=True)
out = os.path.join(os.path.dirname(__file__) or '.', 'output', 'bande_son.wav')
pcm = (st * 32767).astype('<i2')
import wave
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(pcm.tobytes())
print('OK', out)
