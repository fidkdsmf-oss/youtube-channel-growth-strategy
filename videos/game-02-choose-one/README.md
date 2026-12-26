# Choose One #1 — 4 cars, 10 walls

Filmed from the Godot game with `--autorun=choose --seed=5`: cells on top, flyover of the walls, cars 1-4 filmed from
above and behind. Result: mini 4, taxi 6, monster truck 9, bus 10. Vehicle strength is a game setting, so this is a game,
not a real-world crash test.

## Build
```
# parts and their --done: lineup ""  mini ""  taxi 4  monster 4,6  bus 4,6,9
godot --write-movie PARTS/<part>.avi --fixed-fps 30 --resolution 1080x1920 -- --autorun=choose --seed=5 --part=<part> --done=... > PARTS/<part>.log
cp voice/*.mp3 PARTS/voice/
python ../game-01-ten-walls/build.py PARTS KOKORO_DIR .
```

## Publishing package (publish only after owner approval)
**Title:** Choose One! Which Car Breaks All 10 Walls? 🚗💥 #shorts

**Description:**
```
Mini, taxi, monster truck or bus: which one did you pick? Comment your number 👇
A crash game I built in Godot. The narrator is an AI voice.
#shorts #chooseone #carcrash #cargame

3D models (CC BY 4.0, modified):
"Mazda 3 Hatchback vector" by Antonis_zks - https://sketchfab.com/3d-models/4a169a5dec9f4407a47aa9b74f6bf5e4
"Volvo 240 styled sedan car downloadable" by Libau Media - https://sketchfab.com/3d-models/66697669831b47cea7874fc8c4544e74
"[Monster Truck Game] Bootleg Bigfoot" by Jorma Rysky (Joona Venäläinen) - https://sketchfab.com/3d-models/33098ac994d7437f83c235033b849bc6
"indonesian bus Ecoline" by agungkuncoro13021986 - https://sketchfab.com/3d-models/fda12812ab1147b79c1a6c7aa3adc5f8
"Pine tree" by Andriy Shekh - https://sketchfab.com/3d-models/e52769d653cd4e52a4acff3041961e65
"Spruce" and "Pine Tree" by evolveduk - https://sketchfab.com/evolveduk
"Tree For Games" by Daniel Gryningstjerna - https://sketchfab.com/3d-models/f91d3c3c527d47fdb217c291e4c7df4b
"Guard Rail" by Evan Hiltz - https://sketchfab.com/3d-models/a3998ee806264420b00c245df7c46f2f
"Worn Traffic Cone" by Kuutti Siitonen - https://sketchfab.com/3d-models/1cbffb4169684e5a84ba186882bd55d7
```
**Tags:** choose one, which car survives, car vs wall, monster truck, bus crash, car crash game, godot, shorts
**Category:** Gaming. **Made for kids:** No.

## Sources & rights
- Game, scene, camera, overlays: this repository. 3D models CC BY 4.0 (credits above); textures and sky Poly Haven CC0.
- Voice: ElevenLabs (model eleven_v4, voice "James – Authentic Content Creator"), generated on the owner's Starter plan.
- Sound effects: Epidemic Sound via Higgsfield, downloaded for this video (same list as Ten Walls #1). No music.
