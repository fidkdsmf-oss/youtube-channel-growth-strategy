# Car Test #1 — Which Car Breaks All 3 Walls?

Channel concept: **Brainrot Choice — CHOOSE. SURVIVE. CRASH.** Rubric: Impossible Car Tests.

Original Blender 4.0 scene (`tools/car_scene.py`): 4 lanes, a 22° ramp, three breakable walls per lane
(WOOD, BRICK, CONCRETE). Real rigid-body physics simulation (`tools/car_sim.py`, Bullet, 60 steps/s) —
the result was **not scripted**: only the bus (12 t) broke all three walls; the mini and taxi stopped
at the brick wall, the monster truck after it.

| Car | Mass | Result |
|---|---|---|
| Mini | 0.9 t | stopped at brick wall |
| Taxi | 1.5 t | stopped at brick wall |
| Monster truck | 3.2 t | broke brick, stopped before concrete |
| Bus | 12 t | broke all 3 ✅ |

## Build
```
blender -b -P tools/car_sim.py -- car_sim.npz 12 1.0
blender -b -P tools/car_render.py -- car_sim.npz videos/car-01-three-walls/plan.json OUT_JSON 1 930 json
blender -b -P tools/car_render.py -- car_sim.npz videos/car-01-three-walls/plan.json FRAMES 1 930
python make_voice.py am_puck          # Kokoro TTS
python build_audio.py SFX_DIR         # needs the Epidemic Sound mp3s (not committed)
python compose.py FRAMES OUT_JSON/overlay.json OVL
ffmpeg ... -af loudnorm=I=-14:TP=-2
```

## Publishing package (draft — publish only after owner approval)
- **Title:** Which Car Breaks All 3 Walls? 🚗💥 #shorts
- **Description:** Wood, brick, concrete. 4 cars, 1 ramp, real physics. Which one did you pick? Comment your car 👇
  All 3D and physics are original (Blender simulation). #carcrash #physics #whichcar #shorts
- **Tags:** car crash test, which car survives, physics simulation, blender, car vs wall, crash or save, shorts
- **Category:** Gaming. **Made for kids:** No (general audience, honest setting). **Altered/synthetic content:** voice is AI (TTS); disclose.

## Sources & rights
- 3D scene, cars, animation, physics: original (this repo).
- Voice: Kokoro TTS (Apache-2.0), voice am_puck.
- Sound effects: Epidemic Sound via Higgsfield (licensed download for this video):
  Car Crash Heavy 01 & 03; Bricks Wall Small Fall; Big Blocks Structure Collapse; Drag Race Revs High RPM;
  Stadium Crowd Shocked Reaction; Stadium Pass Success Cheer. Files are not stored in the repo.
- Beat, whooshes, ticks: synthesized in `build_audio.py`. Font: DejaVu Sans Bold.
