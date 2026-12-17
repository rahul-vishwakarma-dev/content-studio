# toon3d bible: hybrid 2.5D cartoon film engine

> **Read this first in every new session that touches animation.** It is the code-side twin of the Notion page
> *"Tadka Byte — Master Visual Style & Animation Production Bible"* (Rahul Vishwakarma's Notion → Content Studio → Art Style).
> - **Notion** owns the art direction, the approvals and the learning journey.
> - **These docs** own the code: how to use it, how it works, and how to grow it.
>
> If the two disagree on style, Notion wins. Fix the code, then update both.

## What toon3d is
toon3d is a code-only film engine. It renders 9:16 Shorts at 1080×1920 and 30 fps on **Blender 5.3 (`bpy` pip module) + Cycles**.
The look is "hybrid 2.5D", which we also call "4.5D":
- **Characters are illustrated:**
  - a round head with a drawn 2D face (expressions, lip-sync, blinks) projected onto it;
  - a thick ink outline;
  - thin stick limbs;
  - graphic cel-shaded costumes.
- **The world is real 3D:** a dense diorama with foreground, midground and background layers, warm sun, depth of field and living details (flags, smoke, dust, swaying weeds).
- **Both share one sun, one grade and real contact.** Feet touch the ground, tools hit their targets, and shadows land on both.

Every asset is our own code. No downloaded models, textures or non-commercial code.

## The documents
| # | Doc | Read it when |
|---|---|---|
| 1 | [Art direction (code rules)](01-art-direction.md) | Before changing anything visual |
| 2 | [Architecture](02-architecture.md) | You need to know where something lives or how a part works |
| 3 | [Making a film](03-making-a-film.md) | You start a new film or a new shot (step by step, with commands) |
| 4 | [Characters & faces reference](04-characters-and-faces.md) | You add or change a character, an expression, a hat or a hand |
| 5 | [Scaling roadmap](05-scaling.md) | You want to make more films, faster, or grow the library |
| 6 | [Troubleshooting & hard-won lessons](06-troubleshooting.md) | Something crashes, is slow, or looks wrong |
| 7 | [Daily Big Head Tales run](07-daily-big-head-tales.md) | A scheduled session making the day's Short |
| – | [CHANGELOG](CHANGELOG.md) | Every significant engine change, dated |

## Quick start
```
python3.13 -m venv ~/bpyenv && ~/bpyenv/bin/pip install -r studio/toon3d/requirements.txt   # once
SPP=12 PCT=50 ~/bpyenv/bin/python studio/toon3d/examples/lineup.py      # smoke test: all character presets
cp -r productions/_template productions/my_film                         # new film
SPP=8 PCT=25 ~/bpyenv/bin/python productions/my_film/scene.py still 45  # fast check of one frame
```
Output goes to `out/toon3d/<film>/`, which is git-ignored.

## The five rules that never bend
1. **Never restart the art direction.** Refine the locked look; don't redesign it.
2. **Petya stays pixel-identical.** Any engine change must leave `productions/tiger_vs_tractor/tests/hybrid_test.py` unchanged (mean abs diff < 0.1).
3. **Approval gates:** stills → 4.5 s sample → full film. Never render a full film before the sample is approved.
4. **Verified output only.** `tools/finish.py` must pass: H.264, exactly 1080×1920, 30/1 fps, every frame. A low-res preview is never "final".
5. **No paid credits or paid assets without Rahul's approval.** Original or properly licensed assets only.
