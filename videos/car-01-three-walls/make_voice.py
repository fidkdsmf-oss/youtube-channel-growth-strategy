import json, os, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro
M = os.environ["KOKORO_DIR"]; HERE = os.path.dirname(os.path.abspath(__file__))
k = Kokoro(f"{M}/kokoro-v1.0.onnx", f"{M}/voices-v1.0.bin")
voice = sys.argv[1] if len(sys.argv) > 1 else "am_michael"
for key, txt in json.load(open(os.path.join(HERE, "lines.json"))).items():
    sp = 1.0 if key in ("c3", "c2", "c1", "go") else 1.1
    s, sr = k.create(txt, voice=voice, speed=sp, lang="en-us")
    idx = np.where(np.abs(s) > 0.01)[0]; s = s[max(0, idx[0] - 240): idx[-1] + 1200]
    sf.write(os.path.join(HERE, "audio", key + ".wav"), s, sr)
    print(key, round(len(s) / sr, 2))
