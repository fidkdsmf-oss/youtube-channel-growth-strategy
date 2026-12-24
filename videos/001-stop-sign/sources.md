# Video 001: research and sources log

Each claim in the script is listed below with how it was verified. The checks were done on 2026-12-20, through web-search summaries of the sources listed; direct page fetches were blocked by this environment's network.

| # | Claim in script | Sources | Status / handling |
|---|---|---|---|
| 1 | US stop signs were yellow for roughly 30 years (c. 1924 to 1954) | FHWA MUTCD history; 99% Invisible; Mental Floss | Consistent across sources |
| 2 | Early Detroit stop sign, about 1915, a 2 ft metal square with black letters on white | Wikipedia "Stop sign"; AAA Northeast; SlashGear | Sources split between 1914 and 1915 → script says "around 1915" and "most accounts say" |
| 3 | 1922 trip by three state highway engineers (Minnesota, Wisconsin, Indiana: W. F. Rosenwald, J. T. Donaghey, A. H. Hinkle) | FHWA history; 99% Invisible | Consistent; the route on screen is labelled "illustrative" |
| 4 | "More sides = more danger"; circle for railroad crossings, octagon next, diamond for warnings, square/rectangle for information | FHWA history; Mental Floss; Jalopnik | Consistent |
| 5 | Mississippi Valley Association of State Highway Departments adopted the system in 1923 | FHWA history | Script says "a group of Midwestern state highway departments" |
| 6 | Shape is readable when the sign isn't (no retroreflection, dirt, snow) | FHWA; Mental Floss | Consistent |
| 7 | Back of the octagon is recognizable from the cross street | Commonly cited; motive debated | Script says "Historians debate whether that was planned" |
| 8 | Red paint/pigments of the era faded; yellow was durable and visible | FHWA; 99% Invisible; Mental Floss | Consistent |
| 9 | 1935 first national MUTCD: stop sign is a yellow octagon | FHWA MUTCD 1935 edition | Consistent |
| 10 | California used red porcelain-enamel stop signs before 1954 | KJRH; SlashGear; AAA Northeast | Given as an example ("for example") |
| 11 | 1954 MUTCD revision: red background, white letters. Quote: "The Stop sign shall be octagonal in shape, shall have red background, and shall carry the word STOP in white letters at least one-third the height of the sign." | FHWA MUTCD 1954 revision text (as quoted by secondary sources) | Quoted verbatim on screen; narration paraphrases it slightly |
| 12 | Yield sign: Tulsa, 1950, Officer Clinton Riggs, keystone shape; entered the MUTCD in 1954; later became the downward triangle | Wikipedia "Yield sign"; Tulsa local history coverage | Consistent; the triangle date (1971) is left out of the script to keep it simple |
| 13 | 1968 Vienna Convention on Road Signs and Signals adopted the red octagon as its stop sign | UN treaty text; Wikipedia | The convention allows both octagon and triangle-in-circle designs, but the octagon is the main model and the world's most common. The script says "adopted the red octagon as its standard stop sign" (simplified). |
| 14 | Mexico: ALTO; Brazil: PARE; Quebec: ARRÊT | Wikipedia "Stop sign" (international variations) | Consistent |
| 15 | The United States has not ratified the Vienna Convention on Road Signs and Signals | UN Treaty Collection status page | Consistent (the US is not a party) |
| 16 | US railroad advance-warning sign is round | MUTCD sign W10-1 | Consistent |

## Assets
- Maps: US states GeoJSON (PublicaMundi, public data derived from US Census boundaries) and world GeoJSON (johan/world.geo.json, public domain/ODbL-compatible Natural Earth derivative). Both are redrawn as flat vector shapes.
- Fonts: Inter (SIL OFL), Overpass (SIL OFL).
- Voice: Kokoro TTS v1.0 (Apache-2.0 open weights), voice "af_heart". This is a synthetic voice.
- Music and SFX: synthesized procedurally in `tools/mix.py`. Original, with no samples.
- All animation and illustrations: original vector drawing code (`scenes.py`, `tools/gfx.py`).
