# 4. Characters and faces reference

## Character spec (hybrid.py)
```python
dict(id='petya', mat_suffix='6',                 # mat_suffix must be unique per palette (material cache key)
     jacket='#3f7d8c', jacket_d='#2f5f6b',        # jacket + darker placket/pockets
     scarf='#f0b93a',                             # None = plain collar
     belt='#6b4326', brass='#e0b04e', trouser='#2f3448', boot='#4a2f22', glove='#2b2a33', skin='#fdeede',
     hat='ushanka',                               # 'ushanka' | 'cap' | 'helmet' | 'none' (hair in hat_main colour)
     hat_main='#6b7a4a', hat_band='#8a5f3c', hat_star='#d23a2c',   # hat_star None = no star
     badge='#d23a2c',                             # None = no chest badge
     face=dict(),                                 # faceart style kwargs: moustache, brow_col, lashes
     scale=1.0)                                   # 1.0 ≈ 1.76 m to the top of the ushanka
```
Presets in `hybrid.CHARACTERS`:
- `petya`: locked hero.
- `mechanic`, `commander`, `engineer`, `villager`: experimental.

**New character:** `NINA = dict(hybrid.PETYA, id='nina', mat_suffix='_nina', jacket='#8a3a6a', hat='none', hat_main='#2a1a14', face=dict(moustache='none', lashes=True))`.
**Several of one character in a scene:** use different `name` values with the same spec. The skin material is per name, so each face swaps on its own.

## Rig returned by `character()`
`R = {'root', 'J' (joint empties by name), 'head', 'hands', 'HR' (head radius 0.275), 'face' (style), 'spec'}`

| Call | Does |
|---|---|
| `hybrid.pose(R, {'shoulder.R': (-40, 0, -10), ...})` | Sets joints in degrees (x, y, z); joints not listed reset to 0 |
| `hybrid.blend(A, B, k)` | Interpolates two pose dicts |
| `hybrid.hand(R, 'L', 'fist' \| 'open' \| 'thumb')` | Swaps the hand shape |
| `hybrid.set_face(R, expr=..., mouth=..., gaze=(x, z), blink=0..1, wink='L'\|'R', lid=..., ...)` | Swaps the face art for this frame |
| `R['J']['hips'].location.z = 0.6 + lift` | Crouch or bounce |
| `R['root'].location / rotation_euler.z` | Places the character in the world |

Joints: `hips, spine, neck, head, shoulder.L/R, elbow.L/R, wrist.L/R, hip.L/R, knee.L/R, ankle.L/R`.

## Faces (faceart.py)
- **Expressions (`EXPR`):** neutral, happy, angry, confident, surprised, confused, talking, smiling.
- Each preset sets these fields together: brow (raise), tilt, asym, lid, lidb (lower lid), pup (pupil size), mouth, blush, red (anger flush). Any of them can be overridden per frame: `set_face(R, expr='angry', red=0.0, lid=0.45)`.
- **Mouths:** rest, M, A, E, O, U, F, L (the visemes), plus grin, shout, grit, smirk, smile, frown, wavy.
- **Eyes:**
  - `gaze=(x, z)` runs from −1 to 1;
  - `blink` 0–1 closes both eyes;
  - `wink='L'/'R'` closes one.
- **Styles (per character):**
  - `moustache='walrus'|'thin'|'none'`;
  - `brow_col=(r, g, b, a)`;
  - `lashes=True`.
- **Sheet for review:** `python3 studio/toon3d/faceart.py` writes `out/toon3d/engine_checks/face_sheet.png`.

## Extending
| Want | Where | How |
|---|---|---|
| New expression | `faceart.EXPR` | Add a dict with all fields; check it on the face sheet |
| New mouth shape | `faceart.draw_mouth` | Add an entry to `shapes` (top curve, bottom curve, teeth, tongue) |
| New hat | `hybrid.hat()` | Add a branch built from `lathe`, `ball` and `box` in head space (head centre z=0.29, radius 0.275), with `hull()` on each part |
| New hand shape | `character()` hands block | Add an empty under the wrist with mitt parts, store it in `hs['name']`; `hand()` switches by key |
| New costume part | `character()` | Gate it on a new spec key with a default that keeps Petya unchanged |

After any change, run the Petya regression (rule 2 in the README) and the lineup.
