# Claude self-edit

A 39.5 s vertical (2160×3840, 30 fps) "character edit" in which Claude introduces itself by doing things.
Everything is drawn and synthesised by the code here; no stock footage, generated clips or licensed music.

| Time | Scene | What is really computed |
|---|---|---|
| 0–4 | Intro | particle title |
| 4–9.5 | Reason | backtracking solver on Arto Inkala's 2012 sudoku; the screen replays its search |
| 9.5–15 | Build | a focus timer screenshotted in Chromium stage by stage, then clicked and run |
| 15–20.5 | Imagine | original short story and four procedural posters |
| 20.5–24.5 | See | cut detection, palette, waveform and tempo measured on the edit's own first 20.5 s |
| 24.5–28.5 | Organise | an invented trip's notes parsed, sorted and totalled |
| 28.5–33 | Explain / listen | Rayleigh scattering; a sample chat |
| 33–39.5 | Montage, finale | |

## Render

    pip install skia-python numpy     # also needs ffmpeg, Node Playwright, Inter and JetBrains Mono fonts
    python3 render.py                 # -> render/claude-self-edit-4k.mp4
    python3 render.py --stills 5 22   # preview frames in render/stills/

Delete `render/score.wav` or `render/stills/site/` after changing the audio or the demo page.
Instrument Serif (`fonts/`) is under the SIL Open Font License.
