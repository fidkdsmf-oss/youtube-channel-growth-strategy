# Claude self-edit

A 38 s vertical (2160x3840, 30 fps) "character edit" in which Claude introduces itself by doing things.
All visuals are drawn by the code here. The music is a track you supply; typing, hit and blip effects are synthesised.
The track is not part of the repository: it belongs to its owner.

Cuts sit on an 88 BPM grid. The track (12 bars) is extended by repeating two bars (`audio.looped`).
Black/white word cards open each scene.

Scenes: intro, reason (real sudoku search), build (real app screenshots), imagine, see (measured on the edit
itself), organise (example notes), explain, listen (sample chat), word montage, finale.

## Render

    pip install skia-python numpy     # also needs ffmpeg, Node Playwright, Inter and JetBrains Mono fonts
    python3 render.py --track song.mp4   # -> render/claude-self-edit-v2-4k.mp4 (--track is needed once)
    python3 render.py --stills 5 22   # preview frames in render/stills/

Delete `render/score.wav` or `render/stills/site/` after changing the audio or the demo page.
Instrument Serif (`fonts/`) is under the SIL Open Font License.
