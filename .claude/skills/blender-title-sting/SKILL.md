---
name: blender-title-sting
description: Render a 3D road-sign title card, thumbnail or short animated intro for "The Obvious Question" videos and Shorts with Blender (bpy), headless on CPU. Use when a video needs a 3D thumbnail concept or an intro sting from its title.
---

# Blender title sting

`scripts/title_sting.py` builds the whole scene from code (yellow road sign with a "?", extruded Overpass
title in the channel colours from `tools/gfx.py`) and renders it with Cycles. No GPU, display or Blender
install is needed.

## Setup (once per machine)

The `bpy` wheel is tied to one Python version: 5.3.1 is used here with Python 3.13.

```bash
uv venv -p 3.13 .venv
uv pip install -p .venv/bin/python bpy==5.3.1 fonttools
```

`ffmpeg` is required for `--video`.

## Use

Run from the repository root:

```bash
S=.claude/skills/blender-title-sting/scripts/title_sting.py
# 1280x720 thumbnail.png
.venv/bin/python $S videos/001-stop-sign/render/sting --line "STOP SIGNS" --line "USED TO BE" --line "YELLOW"
# 1080x1920 for Shorts, light theme
.venv/bin/python $S OUT --portrait --theme paper --line "WHY ISN'T" --line "THE US" --line "METRIC?"
# thumbnail.png plus intro.mp4 (3 s, 30 fps, silent)
.venv/bin/python $S OUT --video --line "STOP SIGNS" --line "USED TO BE" --line "YELLOW"
```

The last `--line` gets the accent colour. Use 1 to 4 short lines; long lines are shrunk to fit.
Other options: `--kicker`, `--seconds`, `--samples`, `--font`.

## Notes

- A still takes seconds. A 3 s 1080p video took about 30 minutes on 4 CPU cores, so run it in the background
  and check one still first. `--samples 8` is faster for drafts.
- Always open the PNG and check line breaks and contrast before using it.
- `intro.mp4` has no audio; add music or a whoosh with `tools/mix.py` or ffmpeg.
- When changing the script: Blender loads only the thin default of a variable font, which is why it
  cuts a Black (900) instance with fontTools. Motion is set per frame in `pose()`, not with keyframes.
- For Blender API questions, read the source: sparse-clone `https://github.com/blender/blender`
  (`scripts/templates_py`, `source/blender/makesrna/intern`, `intern/cycles/blender/addon`).
