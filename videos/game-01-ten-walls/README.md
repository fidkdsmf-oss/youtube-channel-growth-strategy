# Ten Walls #1 — Which One Breaks All 10 Walls?

First Short filmed directly from the Godot game (`godot/vehicle-destruction`), seed 5, normal mode.
Result in the game: mini 4, taxi 6, supercar 7, monster truck 9, bus 10. How strong each vehicle is, is a
game setting (`vehicle_catalog.gd`), so the video is a game, not a real-world crash test — don't present it as one.

## Build
```
# one call per part; --done lists the walls broken by the earlier cars: ""  ""  4  4,6  4,6,7  4,6,7,9
godot --write-movie PARTS/<part>.avi --fixed-fps 30 --resolution 1080x1920 -- --autorun=short --seed=5 --part=<part> --done=... > PARTS/<part>.log
python build.py PARTS KOKORO_DIR
```
PARTS/sfx holds the licensed effects (not committed). Download them again for any new video.

## Publishing package (publish only after owner approval)
**Title:** Which One Breaks All 10 Walls? 🚗💥 #shorts

**Description:**
```
Mini, taxi, supercar, monster truck or bus: which one did you pick? Comment your number 👇
A crash game I built in Godot. The narrator is an AI voice.
#shorts #carcrash #cargame #whichone

3D models (CC BY 4.0, modified):
"Mazda 3 Hatchback vector" by Antonis_zks - https://sketchfab.com/3d-models/4a169a5dec9f4407a47aa9b74f6bf5e4
"Volvo 240 styled sedan car downloadable" by Libau Media - https://sketchfab.com/3d-models/66697669831b47cea7874fc8c4544e74
"[Monster Truck Game] Bootleg Bigfoot" by Jorma Rysky (Joona Venäläinen) - https://sketchfab.com/3d-models/33098ac994d7437f83c235033b849bc6
"indonesian bus Ecoline" by agungkuncoro13021986 - https://sketchfab.com/3d-models/fda12812ab1147b79c1a6c7aa3adc5f8
"Car Concept" by Eric Chadwick, (c) 2024 Darmstadt Graphics Group GmbH - https://github.com/KhronosGroup/glTF-Sample-Assets
"Pine tree" by Andriy Shekh - https://sketchfab.com/3d-models/e52769d653cd4e52a4acff3041961e65
"Spruce" and "Pine Tree" by evolveduk - https://sketchfab.com/evolveduk
"Tree For Games" by Daniel Gryningstjerna - https://sketchfab.com/3d-models/f91d3c3c527d47fdb217c291e4c7df4b
"Guard Rail" by Evan Hiltz - https://sketchfab.com/3d-models/a3998ee806264420b00c245df7c46f2f
"Worn Traffic Cone" by Kuutti Siitonen - https://sketchfab.com/3d-models/1cbffb4169684e5a84ba186882bd55d7
```
**Tags:** car crash game, which car survives, car vs wall, monster truck, bus crash, destruction game, godot, shorts
**Category:** Gaming. **Made for kids:** No.

## Sources & rights
- Game, scene, camera, overlays: this repository. 3D models CC BY 4.0 (credits above); textures and sky Poly Haven CC0.
- Voice: Kokoro TTS (Apache-2.0), voice am_puck.
- Sound effects: Epidemic Sound via Higgsfield, downloaded for this video: Car Crash Heavy 01 and 03;
  Bricks Wall Small Fall; Big Blocks Structure Collapse; Drag Race Revs High RPM; Stadium Pass Success Cheer;
  Designed Whoosh Medium Transition; Glass Break Window Large Smash; Designed Boom Big Hit 02.
- No music.
