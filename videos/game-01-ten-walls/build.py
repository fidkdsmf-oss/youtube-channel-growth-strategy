#!/usr/bin/env python3
"""Join the rendered parts and mix narration + licensed SFX from the game's EVENT log -> final.mp4
usage: build.py PARTS_DIR KOKORO_DIR [VIDEO_DIR]   (PARTS_DIR holds <part>.avi, <part>.log and sfx/*.mp3;
VIDEO_DIR, default: next to this file, holds lines.json and receives final.mp4)"""
import json, os, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

SRC, KOKORO = sys.argv[1], sys.argv[2]
HERE = os.path.abspath(sys.argv[3] if len(sys.argv) > 3 else os.path.dirname(__file__))
PARTS = json.load(open(f"{HERE}/lines.json")).get("_parts", ["hook", "mini", "taxi", "super", "monster", "bus"])
SR, FPS = 48000, 30

def run(*cmd):
    return subprocess.run(cmd, capture_output=True, check=True).stdout

# ---- timeline from the frame counts and the EVENT lines of every part
events, offset = [], 0.0
for part in PARTS:
    frames = int(run("ffprobe", "-v", "error", "-select_streams", "v", "-count_packets",
                     "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", f"{SRC}/{part}.avi"))
    for line in open(f"{SRC}/{part}.log"):
        if line.startswith("EVENT "):
            f = line.split()
            events.append((offset + float(f[1]), f[2], f[3] if len(f) > 3 else "", part))
    offset += frames / FPS
DUR, N = offset, int(offset * SR)

def load(name):
    raw = run("ffmpeg", "-v", "error", "-i", f"{SRC}/sfx/{name}.mp3", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-")
    a = np.frombuffer(raw, np.float32).reshape(-1, 2).astype(np.float64)
    a = a / np.abs(a).max()
    onset = int(np.argmax(np.abs(a).max(1) > 0.2))  # skip the quiet lead-in
    return a[max(0, onset - 480):]

S = {n: load(n) for n in ["crash01", "crash03", "bricks", "collapse", "revs", "cheer", "whoosh", "glass", "boom"]}
sfx = np.zeros((N, 2))
voice = np.zeros(N)

def put(buf, a, t, gain=1.0, length=None, fade=0.25, speed=1.0):
    if speed != 1.0:
        idx = np.arange(0, len(a) - 1, speed)
        a = np.stack([np.interp(idx, np.arange(len(a)), a[:, c]) for c in range(a.shape[1])], 1)
    a = a[: int(length * SR)].copy() if length else a.copy()
    n = min(len(a), int(fade * SR))
    if n:
        a[-n:] *= np.linspace(1, 0, n)[:, None] if a.ndim > 1 else np.linspace(1, 0, n)
    i = int(t * SR)
    j = min(len(buf), i + len(a))
    if j > i:
        buf[i:j] += a[: j - i] * gain

# ---- narration (Kokoro TTS, AI voice)
lines = json.load(open(f"{HERE}/lines.json"))
kokoro = None
free_at = 0.0  # a line never starts before the previous one has ended

def say(key, t, speed=1.15):
    """Narration line: PARTS_DIR/voice/<key>.mp3 if it exists, otherwise the local Kokoro TTS."""
    global kokoro, free_at
    recorded = f"{SRC}/voice/{key}.mp3"
    if os.path.exists(recorded):
        tempo = ["-filter:a", "atempo=1.25"] if key.startswith("t_") else []  # the wall names come fast
        raw = run("ffmpeg", "-v", "error", "-i", recorded, *tempo, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-")
        s, sr = np.frombuffer(raw, np.float32).astype(np.float64), SR
    else:
        kokoro = kokoro or Kokoro(f"{KOKORO}/kokoro-v1.0.onnx", f"{KOKORO}/voices-v1.0.bin")
        s, sr = kokoro.create(lines[key], voice="am_puck", speed=speed, lang="en-us")
    idx = np.where(np.abs(s) > 0.01)[0]
    s = s[max(0, idx[0] - 200): idx[-1] + 900]
    s = np.interp(np.arange(0, len(s), sr / SR), np.arange(len(s)), s)
    s = s / np.abs(s).max()
    t = max(t, free_at)
    free_at = t + len(s) / SR
    put(voice, s, t, 1.0, fade=0.03)
    print(f"  {t:6.2f}  {lines[key]}  ({len(s) / SR:.2f}s{', recorded' if os.path.exists(recorded) else ''})")

rng = np.random.default_rng(4)
picks = iter(PARTS[1:])
starts, rev_at = {}, 1.0
for t, name, arg, part in events:
    if name == "teaser":
        say("hook", t + 0.05, 1.2)
        put(sfx, S["revs"][int(2 * SR):], t, 0.35, 1.7)
    elif name == "lineup":
        say("hook", t + 0.05, 1.05)
        put(sfx, S["revs"][int(2 * SR):], t, 0.3, 4.2, 0.6)
        put(sfx, S["boom"], t, 0.5, 1.2, 0.5)
    elif name == "teaser_hit":
        put(sfx, S["crash01"], t, 0.9, 2.2, 0.8)
        put(sfx, S["bricks"], t + 0.05, 0.7, 2.0, 0.6)
    elif name == "pick":
        car = next(picks)
        put(sfx, S["whoosh"], max(0.0, t - 0.08), 0.35, 0.6)
        if "p_" + car in lines:
            say("p_" + car, t + 0.04, 1.3)
    elif name == "tier":
        put(sfx, S["whoosh"], max(0.0, t - 0.1), 0.45, 0.6)
        say("t_" + arg, t, 1.25)
    elif name.startswith("start_"):
        starts[part] = t
        put(sfx, S["whoosh"], max(0.0, t - 0.1), 0.4, 0.7)
        say("s_" + part, t + 0.05, 1.2)
    elif name == "wall":
        a = S["crash03" if int(arg) % 2 else "crash01"]
        put(sfx, a, t, 0.55, 0.9, 0.4, speed=rng.uniform(0.9, 1.18))
        put(sfx, S["bricks"], t + 0.03, 0.45, 0.8, 0.3, speed=rng.uniform(0.85, 1.15))
    elif name in ("wreck", "win"):
        engine_len = t - starts[part]
        put(sfx, S["revs"][int(rev_at * SR):], starts[part], 0.28, engine_len + 0.2, 0.4)
        rev_at += 5.0
        put(sfx, S["boom"], t, 0.7, 1.6, 0.6)
        if name == "wreck":
            put(sfx, S["crash01"], t, 0.9, 1.5, 0.5)
            put(sfx, S["glass"], t + 0.1, 0.55, 1.2, 0.4)
        else:
            put(sfx, S["collapse"], t, 0.5, 3.0, 1.5)
            put(sfx, S["cheer"], t + 0.15, 0.7, DUR - t - 0.15, 1.2)
        say("r_" + part, t + 0.18, 1.1)
    elif name == "endcard":
        say("cta", t + 0.1, 1.15)

# ---- mix: effects duck under the voice
env = np.convolve(np.abs(voice), np.ones(2400) / 2400, "same")
duck = 1 - 0.5 * np.clip(env * 8, 0, 1)
mix = np.tanh(sfx * duck[:, None] * 0.75) * 0.85 + voice[:, None] * 0.8
mix *= 0.95 / max(1e-9, np.abs(mix).max())
sf.write(f"{SRC}/mix.wav", mix.astype(np.float32), SR)

open(f"{SRC}/concat.txt", "w").write("".join(f"file '{SRC}/{p}.avi'\n" for p in PARTS))
run("ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", f"{SRC}/concat.txt", "-i", f"{SRC}/mix.wav",
    "-map", "0:v", "-map", "1:a", "-c:v", "libx264", "-preset", "slow", "-crf", "21", "-maxrate", "9M", "-bufsize", "18M", "-pix_fmt", "yuv420p",
    "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-shortest",
    "-movflags", "+faststart", f"{HERE}/final.mp4")
print("final.mp4", round(DUR, 2), "s")
