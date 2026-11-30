#!/usr/bin/env python3
"""Jingle de Noël original (synthèse) sur l'air de « Jingle Bells / Vive le vent » (J. L. Pierpont, 1857,
domaine public). Boîte à musique + grelots + basse douce + nappe. Aucun échantillon externe.

Usage : python3 jingle.py [durée_s] [sortie.wav]
"""
import sys, wave
import numpy as np

SR = 44100
DUR = float(sys.argv[1]) if len(sys.argv) > 1 else 22.0
OUT = sys.argv[2] if len(sys.argv) > 2 else "jingle.wav"
BPM = 150; BEAT = 60 / BPM
rng = np.random.default_rng(7)

def hz(n):  # n : nom de note type "E5"
    names = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}
    semis = names[n[0]] + (1 if "#" in n else 0); octv = int(n[-1])
    return 440 * 2 ** ((semis + 12 * (octv - 4) - 9) / 12)

# mélodie du refrain (note, durée en temps)
A = [("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("E5", 1), ("E5", 2), ("E5", 1), ("G5", 1), ("C5", 1.5), ("D5", .5), ("E5", 4)]
B1 = [("F5", 1), ("F5", 1), ("F5", 1.5), ("F5", .5), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", .5), ("E5", .5),
      ("E5", 1), ("D5", 1), ("D5", 1), ("E5", 1), ("D5", 2), ("G5", 2)]
B2 = [("F5", 1), ("F5", 1), ("F5", 1), ("F5", 1), ("F5", 1), ("E5", 1), ("E5", 1), ("E5", .5), ("E5", .5),
      ("G5", 1), ("G5", 1), ("F5", 1), ("D5", 1), ("C5", 4)]
MELODY = A + B1 + A + B2
# accords par mesure (4 temps)
CHORDS = ["C", "C", "C", "C", "F", "C", "G", "G", "C", "C", "C", "C", "F", "C", "G", "C"]
ROOT = {"C": ("C3", "G3", "E4"), "F": ("F3", "C4", "A4"), "G": ("G2", "D3", "B3")}

N = int(DUR * SR); mix = np.zeros(N); t_all = np.arange(N) / SR
START = .35                                                     # petite respiration au début

def add(sig, at):
    i = int(at * SR)
    if i >= N: return
    j = min(N, i + len(sig)); mix[i:j] += sig[: j - i]

def musicbox(f, dur, vel=1.0):
    n = int((dur + 1.2) * SR); t = np.arange(n) / SR
    env = np.exp(-t * 3.2) * (1 - np.exp(-t * 400))
    s = (np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 5)
         + .25 * np.sin(2 * np.pi * 3.01 * f * t) * np.exp(-t * 8) + .12 * np.sin(2 * np.pi * 4.2 * f * t) * np.exp(-t * 12))
    return .22 * vel * s * env

def bass(f, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.minimum(1, t * 30) * np.exp(-t * 2.2)
    return .16 * (np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)) * env

def pad(freqs, dur):
    n = int(dur * SR); t = np.arange(n) / SR
    env = np.minimum(1, t / .4) * np.minimum(1, (dur - t) / .5).clip(0)
    s = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * .3 * t) * .4) for f in freqs)
    return .035 * s * env

def sleigh(vel=1.0):
    n = int(.18 * SR); t = np.arange(n) / SR
    noise = rng.standard_normal(n)
    hp = np.diff(np.concatenate([[0], noise]))                   # passe-haut simple : grelots brillants
    ring = sum(np.sin(2 * np.pi * f * t) for f in (5200, 6800, 8100)) * .3
    return .045 * vel * (hp * .18 + ring) * np.exp(-t * 38)

def triangle(vel=1.0):
    n = int(1.2 * SR); t = np.arange(n) / SR
    return .05 * vel * sum(np.sin(2 * np.pi * f * t) for f in (2637, 3951, 5274)) * np.exp(-t * 4)

# mélodie
tt = START
for note, b in MELODY:
    add(musicbox(hz(note), b * BEAT), tt)
    add(musicbox(hz(note[0] + str(int(note[-1]) + 1)), b * BEAT, .18), tt + .012)   # octave fine en écho
    tt += b * BEAT
# accompagnement
for m, ch in enumerate(CHORDS):
    t0 = START + m * 4 * BEAT
    r, fifth, third = ROOT[ch]
    add(bass(hz(r), 2 * BEAT), t0); add(bass(hz(fifth), 2 * BEAT), t0 + 2 * BEAT)
    add(pad([hz(r) * 2, hz(fifth) * 2, hz(third)], 4 * BEAT), t0)
    for k in range(8):                                            # grelots en croches
        add(sleigh(1.0 if k % 2 == 0 else .55), t0 + k * BEAT / 2)
    if m % 4 == 0: add(triangle(), t0)

# fondu de fin + normalisation + petit écho d'ambiance
d = int(.11 * SR); echo = np.zeros(N); echo[d:] = mix[:-d] * .22; mix += echo
fade = np.ones(N); fl = int(2.2 * SR); fade[-fl:] = np.linspace(1, 0, fl) ** 1.5
fade[: int(.05 * SR)] = np.linspace(0, 1, int(.05 * SR))
mix *= fade
mix = mix / np.max(np.abs(mix)) * .85
st = np.stack([mix, np.concatenate([[0] * 40, mix[:-40]])], axis=1)   # léger élargissement stéréo
with wave.open(OUT, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((st * 32767).astype(np.int16).tobytes())
print("OK", OUT, f"{DUR:.1f} s")
