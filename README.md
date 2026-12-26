# youtube-channel-growth-strategy

Research, strategy and production pipeline for a faceless educational YouTube channel ("The Obvious Question": the hidden stories behind ordinary things), aimed at US and English-speaking viewers.

## Contents

| Path | What it is |
|---|---|
| `godot/vehicle-destruction/` | Wreck Trials: the game that films "choose your car" Shorts by itself (see its README) |
| `strategy/30_DAY_PLAN.md` | 30-day publishing plan for those Shorts; `strategy/plan.json` drives the game |
| `report/index.html` | Launch plan: market research, ranked niches, 30 ranked video ideas, channel identity, 5 production plans |
| `tools/` | Shared pipeline: `tts.py` (narration), `gfx.py` (drawing library), `render.py` (frames → video), `mix.py` (original music, SFX, ducking) |
| `brand/fonts/` | Overpass font (SIL Open Font License) |
| `videos/001-stop-sign/` | "Stop Signs Used to Be Yellow. Here's Why They Changed": published at https://youtu.be/h8kJcalTTnE |
| `videos/002-metric-pirates/` | "Pirates Stole America's Kilogram. That's Not Why the US Isn't Metric": published at https://youtu.be/ytNlq_7ALbc |

Each video folder holds `script.json`, `scenes.py`, `thumbnail.py`, `seo.md` (title, description, tags), `sources.md` (claim-by-claim fact check), `chapters.txt`, `captions.srt`, `audio/timeline.json`, thumbnails (`thumbs/*.jpg`) and `shorts/make_shorts.sh`.

Rendered media (`*.mp4`, `*.wav`, frame stills) is not committed: it is rebuilt by the scripts, and the final videos exceed GitHub's file-size limit.

## Rebuilding a video

Requirements: Python 3, ffmpeg, the Inter font (`fonts-inter`, read from `/usr/share/fonts/opentype/inter/`), and
`pip install kokoro-onnx soundfile numpy scipy skia-python faster-whisper`.
Put `kokoro-v1.0.onnx` and `voices-v1.0.bin` (Kokoro TTS, Apache-2.0) in `models/`, or set `KOKORO_DIR`.

```bash
cd videos/002-metric-pirates
python ../../tools/tts.py script.json audio        # narration.wav + timeline.json
VENV=/path/to/venv bash render/run_parts.sh        # render/video_noaudio.mp4
python ../../tools/mix.py .                        # audio/mix.wav
ffmpeg -i render/video_noaudio.mp4 -i audio/mix.wav -af "loudnorm=I=-14:TP=-2:LRA=11" -ar 48000 -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart final.mp4
cd shorts && bash make_shorts.sh                   # vertical Shorts
```

All artwork, music and sound effects are generated procedurally and are original; narration is synthetic.
