# storybook2d
Hand-inked 2D cut-out storybook engine (Canvas 2D in headless Chromium). Separate from `toon3d`, `scene25d` and `katha-puppet`; it imports nothing from them.

| File | Holds |
|---|---|
| `ink.js` | Seeded noise, curves, limbs, two-bone IK, `shape()` (fill + soft edge + contour) |
| `light.js` | Puppet halo, diyas, glow, aged-page grade, captions |
| `nature.js` | Sky, clouds, hills, Peepal tree and leaves, ferns, grass |
| `village.js` | House, wall, well, plinth, rangoli, shrine, bells |
| `puppets.js` | `shani`, `devotee`, `boy`: drawn from a pose object |
| `voice.py` / `mix.py` | `script.json` to a free stand-in voice with word times (runs in the "Storybook · voice" workflow; by hand with voice = viraj it uses the paid ElevenLabs plan) / voice, the story's tune (`assets/story_music/`, made by `music.py`) and soft effects to `voice/track.json` and `mix.m4a`, measured against the sound standard |
| `filmkit.js` | `run(here, make)`: shots, cuts and captions from `voice/track.json`; start new films here |
| `play.js` | The short way to write a film: `film(id, w => [scene…])`, one `scene()` per spoken line, plus poses, places, props and 60 extra looks. Captions come from the script. Example: `productions/t4_n21_vatapi/film.js` |
| `cast.js` | `figure()` adult rig with looks (sage, king, Indra, Agni, Varuna, Dadhichi, Hanuman, villager), asura, newborn, vajra, mace |
| `sea.js`, `ashram.js` | Waves, sea bed, moon path, fish; hut, fire, water jar, royal hall, throne |
| `beasts.js`, `lanka.js`, `kuan.js` | Python, giant chameleon, cow; night Lanka and its gate, spear; old brick well from outside and in section |
| `render.mjs` / `build.sh` | Frames in parallel / encode, contact sheet and FFprobe checks |

**Output size lives in `render_config.js`** (1080 × 1920, 100%). `W` and `H` in `ink.js` are drawing coordinates, not pixels. Paper mottling, glow and blur layers are soft by nature and use smaller buffers; ink, leaves, type and grain are rasterised at full size. Every frame depends only on its number, so any frame can be rendered alone.

    node studio/storybook2d/render.mjs productions/shani_storybook_test /tmp/f --only 0,130,280   # stills
    bash studio/storybook2d/build.sh productions/shani_storybook_test out reference_style_10s_iteration_04

Film with sound: `productions/t4_n01_pippalada_shani/` (cuts, captions and actions follow `voice/track.json`; Hindi captions use letter spacing 0).
New film: copy `productions/t4_n03_mandhata/`, keep `index.html`, write `script.json`, push to a `claude/**` branch for the voice, then write the shots in `film.js`.
To post a film: an episode file with `"storybook": "productions/<id>"` (see `episodes/held/README.md`). `run.py` renders and posts it.
On GitHub: the "Storybook · render sample (silent)" workflow.
