# Beachview: how it is made again

Python 3.13; `pip install bpy==5.3.1 numpy pillow`; ffmpeg; for the stills Node with Playwright. All of it is our own code, no outside models, textures or pictures. `W` is any empty working folder (about 1 GB).

1. **The circles:** `sh render/round.sh W`. About 3 hours with 2 threads and no graphics card (measured: about 32 minutes for a place, the posts 45), about 4.5 GB of memory. It can be stopped and started; finished pieces stay in `W/round`. One place only: `sh render/round.sh W "pier"`. A quick look: `SIZE=2048 SPP=12 DENSE=.45 sh render/round.sh W2` (3 minutes a place). After a change in the scene delete the pieces of that place and its mark (`W/round/.pier`); after a change in the sky also `W/env_*.exr`.
2. **Join them:** `python3 render/pack.py W/round W/pack` (6 to 10 minutes a place, 1.5 GB). The result lies in `layers/`, so words and page can be changed without steps 1 and 2.
3. **The page:** `python3 page/build.py layers STILLS OUT.html 60` (first time about 3 minutes; the folder must be writable, the packed pictures are kept in it). STILLS may be empty the first time.
4. **The stills**, photographed from the page: `node page/stills.mjs OUT.html STILLS`, then step 3 again.

`page/`: `page.html` (words), `page.css`, `scene.js` (turning, movement, the glide), `build.py` (also: which way each page looks first, `LOOK`), `EMBED.md` (as a background behind another page).

## Files
- `common.py`: cameras with their hour and exposure, sun, shoreline, noise, tone and grade, shader helpers. `place(u, s)`: u metres along the beach (the car is at 7, the pier at -27, the posts from -58, the kiosk at -109), s metres out from the water's edge.
- `sky.py`: a colour for each direction and hour. `bands` are the stripes: nine thin drifts of cloud (`LAYERS`).
- `beach.py`: `ground(x, y)` gives the sand's height anywhere. Ripples, tyre tracks along the whole beach to the car, water film, breakers, foam, glitter.
- `car.py`: the car, from the measures in `sf-city-demo/src/city/coupe.ts`. Seams, trim and glass edges are distances kept per vertex.
- `props.py`: pier (`PROJECTS` = number of lamps), marker posts (`STEPS`: done, half, todo), kiosk, coat (cloth falling on the seat), cup.
- `palms.py`, `scene.py`, `layers.py` (the pieces of a circle), `round.sh` (makes them all), `pack.py` (joins them). `roughs.sh`, `sheet.py`, `full.sh`, `compose.py`: the flat pictures before the circles, not needed any more.

## Not true to nature, on purpose
The sun is about 30 times its real width and dimmer than its light. A second lamp makes the road of light on the sea alone, and the glitter is drawn as small flecks by angle. Two soft lamps shine on the car alone. The cyan light under the game's car and the orange lines along its edges are left out.

## Good to know
- The faint haze over far things is a glow. `scene.py` tells Blender not to count it as a lamp; without that the sand alone needs more than 8 GB.
- A circle is made in eight upright pieces: smoothing the whole of it at once needs more than 8 GB. Run nothing heavy beside it.
