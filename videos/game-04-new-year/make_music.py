"""Our own synthesised arrangement of "Jingle Bells" (J. Pierpont, 1857, public domain).

16 bars at 138 BPM = 27.8 s, the length of the video. Usage: python make_music.py music.wav
"""
import sys
import wave

import numpy as np

RATE = 48000
BEAT = 60 / 138
rng = np.random.default_rng(2027)

C4, D4, E4, F4, G4 = 261.63, 293.66, 329.63, 349.23, 392.00
C5, D5, E5, F5, G5 = (2 * f for f in (C4, D4, E4, F4, G4))

# (note, beats)
MELODY = [
    (E5, 1), (E5, 1), (E5, 2), (E5, 1), (E5, 1), (E5, 2),
    (E5, 1), (G5, 1), (C5, 1.5), (D5, .5), (E5, 4),
    (F5, 1), (F5, 1), (F5, 1.5), (F5, .5), (F5, 1), (E5, 1), (E5, 1), (E5, .5), (E5, .5),
    (E5, 1), (D5, 1), (D5, 1), (E5, 1), (D5, 2), (G5, 2),
    (E5, 1), (E5, 1), (E5, 2), (E5, 1), (E5, 1), (E5, 2),
    (E5, 1), (G5, 1), (C5, 1.5), (D5, .5), (E5, 4),
    (F5, 1), (F5, 1), (F5, 1.5), (F5, .5), (F5, 1), (E5, 1), (E5, 1), (E5, .5), (E5, .5),
    (G5, 1), (G5, 1), (F5, 1), (D5, 1), (C5, 4),
]
CHORDS = {"C": (C4 / 2, C4, E4, G4), "F": (F4 / 2, C4, F4, 440.0),
          "D7": (D4 / 2, C4, D4, 369.99), "G7": (G4 / 2, D4, F4, G4)}
BARS = "C C C C F C D7 G7 C C C C F C G7 C".split()

song = np.zeros(int((64 * BEAT + 1.5) * RATE))


def add(start, sound, gain):
    i = int(start * RATE)
    j = min(len(song), i + len(sound))
    song[i:j] += sound[:j - i] * gain


def tone(freq, seconds, decay, partials):
    t = np.arange(int(seconds * RATE)) / RATE
    wave_ = sum(a * np.sin(2 * np.pi * freq * m * t) * np.exp(-t * decay * m ** .5) for m, a in partials)
    return wave_ * np.minimum(1, t * 250) * np.minimum(1, (seconds - t) * 40)


beat = 0.0
for freq, length in MELODY:  # glockenspiel an octave of shimmer above a soft lead
    add(beat * BEAT, tone(freq * 2, 1.1, 5.0, [(1, 1), (2.76, .3), (5.4, .08)]), .16)
    add(beat * BEAT, tone(freq, length * BEAT + .08, 2.2, [(1, 1), (2, .35), (3, .18)]), .20)
    beat += length

for bar, name in enumerate(BARS):
    root, *notes = CHORDS[name]
    for n in range(4):
        at = (bar * 4 + n) * BEAT
        bass = root if n % 2 == 0 else root * 1.5
        add(at, tone(bass, BEAT * .9, 5.0, [(1, 1), (2, .3)]), .22)
        t = np.arange(int(.18 * RATE)) / RATE
        if n % 2 == 0:  # kick
            add(at, np.sin(2 * np.pi * (50 * t + 4 * (1 - np.exp(-t * 30)))) * np.exp(-t * 22), .40)
        else:  # chord stab and clap
            for f in notes:
                add(at, tone(f, .25, 12.0, [(1, 1), (2, .4)]), .07)
            add(at, np.diff(rng.standard_normal(len(t) + 1)) * np.exp(-t * 40), .07)
        for half in (0, .5):  # sleigh shaker
            s = np.arange(int(.09 * RATE)) / RATE
            jingle = sum(np.sin(2 * np.pi * f * s) for f in (4100, 5300, 6700, 8200)) / 4
            add(at + half * BEAT, jingle * np.exp(-s * 45), .07 if half == 0 else .045)

song *= .8 / np.abs(song).max()
with wave.open(sys.argv[1], "wb") as out:
    out.setnchannels(1)
    out.setsampwidth(2)
    out.setframerate(RATE)
    out.writeframes((song * 32767).astype("<i2").tobytes())
