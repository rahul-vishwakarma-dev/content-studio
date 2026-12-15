# 1. Art direction, as code rules

Notion's Production Bible is the source of truth for style. This page turns it into checks you can apply in code.

## Locked (approved) look
- **Hero:** Petya.
  - Cream round head with a drawn face and moustache.
  - Olive ushanka with a fur band and red star.
  - Teal jacket `#3f7d8c`, yellow scarf `#f0b93a`, brass buttons, dark trousers, brown boots.
  - Defined in `hybrid.PETYA`; never change its values.
- **World:** warm, saturated, sunny factory yard.
  - Blue gradient sky with cel clouds.
  - Sun `#ffe2b8`, about 32° elevation.
  - AgX "Punchy" view transform.
  - Bloom and vignette in `post_grade.py`.
- **Cameras:** eye-level or low 3/4 cinematic angles. Overhead only as a deliberate establishing shot.
- **Approved on 14 Dec 2026:** the stylized cartoon direction.
- **V6 hybrid grammar:** awaiting approval (status in Notion).

## Checks per element
| Element | Must | Must not |
|---|---|---|
| Character | Use `hybrid.character()` with a spec, cel material, ink hull, and the drawn face via `set_face` | Photoreal skin or eyes, sculpted 3D faces, a different head size per shot |
| Outline | `hull()` on every character part; vehicles and hero props get thinner hulls; `set_ink_scale(k)` per shot (wide about 1.5, medium 1.0, close about 0.75) | Freestyle on V6+ characters (single-core and slow); missing outline on any character piece |
| World | Three depth layers in every frame; story props near the action; a distant ring of buildings, trees and fence so no camera sees an empty horizon | Empty ground planes, one repeating texture, placeholder cubes in a final |
| Light | One sun shared by world and `hybrid.set_sun()`; the cel band follows it | Extra lights that only light the character (it will look pasted on) |
| Motion | Eased curves (`ease`, `ease5`, `easein`, `easeout`); anticipation → action → contact → reaction → settle; a face change on every beat | Linear moves, frozen frames, the same zoom on every shot |
| Contact | Measure it (e.g. `TIPCHECK` = 0.0 m, feet z ≈ 0.08) | Hands or tools floating near their target |

## Experimental (allowed in tests, not in finals until approved)
- Presets `mechanic`, `commander`, `engineer`, `villager`.
- Cap, helmet and hair hat styles.
- The thin moustache and lash face styles.

Show them to Rahul as stills before using them in a film.
