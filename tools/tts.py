"""Narration builder: script.json -> narration.wav + timeline.json (sentence-level timings).
Uses Kokoro (Apache-2.0, open weights) via kokoro-onnx, running locally."""
import json, re, sys, os
import numpy as np
import soundfile as sf
from kokoro_onnx import Kokoro

MODELS = os.environ.get("KOKORO_DIR", os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "models"))
SR = 24000

# pronunciation overrides (TTS only; captions keep the real spelling)
SAY = {
    "arret": "ah ray",
    "pare.": "pahreh.",
    "Riggs": "Riggs",
}
# caption rewrites (spoken years -> numerals)
YEARS = {
    "nineteen tens": "1910s", "nineteen fifteen": "1915", "nineteen twenty-two": "1922",
    "nineteen twenty-three": "1923", "mid nineteen twenties": "mid-1920s",
    "nineteen thirty-five": "1935", "early nineteen fifties": "early 1950s",
    "nineteen fifty-four": "1954", "nineteen fifty": "1950", "nineteen sixty-eight": "1968",
    "arret": "arrêt",
}

def split_sentences(t):
    parts = re.split(r'(?<=[.!?])\s+', t.strip())
    return [p for p in parts if p]

def caption_text(s):
    for k, v in YEARS.items():
        s = s.replace(k, v)
    return s

def main(script_path, out_dir, speed=1.0):
    sc = json.load(open(script_path))
    SAY.update(sc.get("say", {})); YEARS.update(sc.get("caption_fix", {}))
    k = Kokoro(f"{MODELS}/kokoro-v1.0.onnx", f"{MODELS}/voices-v1.0.bin")
    voice = sc.get("voice", "af_heart")
    audio, t = [], 0.0
    timeline = []
    gap_sent, gap_seg = 0.22, 0.45
    for i, seg in enumerate(sc["segments"]):
        seg_start = t
        sents = []
        for s in split_sentences(seg["text"]):
            say = s
            for a, b in SAY.items():
                say = say.replace(a, b)
            samples, sr = k.create(say, voice=voice, speed=speed, lang="en-us")
            assert sr == SR
            # trim leading/trailing near-silence
            amp = np.abs(samples)
            idx = np.where(amp > 0.01)[0]
            if len(idx):
                samples = samples[max(0, idx[0] - 240): idx[-1] + 1200]
            d = len(samples) / SR
            sents.append({"start": round(t, 3), "end": round(t + d, 3), "text": caption_text(s)})
            audio.append(samples)
            t += d
            audio.append(np.zeros(int(gap_sent * SR), dtype=np.float32)); t += gap_sent
        audio.append(np.zeros(int((gap_seg - gap_sent) * SR), dtype=np.float32)); t += gap_seg - gap_sent
        timeline.append({"scene": seg["scene"], "start": round(seg_start, 3), "end": round(t, 3), "sentences": sents})
        print(f"{i:02d} {seg['scene']:<14} {seg_start:7.2f}-{t:7.2f}", flush=True)
    wav = np.concatenate(audio).astype(np.float32)
    wav = wav / (np.max(np.abs(wav)) + 1e-9) * 0.89
    sf.write(f"{out_dir}/narration.wav", wav, SR)
    json.dump({"duration": round(t, 3), "segments": timeline}, open(f"{out_dir}/timeline.json", "w"), indent=1)
    print("total", round(t, 2), "s")

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], float(sys.argv[3]) if len(sys.argv) > 3 else 1.0)
