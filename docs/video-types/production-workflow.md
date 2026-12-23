# Production workflow

## The steps, for every format
1. **Identify** the channel and the Video Type. In use: Katha Kosh 4, Kabhi Socha? 5, Big Head Tales 3. Never guess from an old video.
2. **Read** the format page here and its Notion page, then the linked technical docs.
3. **Research** the story and record sources. Check the queue for duplicates.
4. **Script**, then a shot table: line, picture, action, camera, caption position.
5. **Reuse** existing characters, sets and code. List what is missing before building it.
6. **Stills** first. Fix problems while they are cheap.
7. **Short sample** for a new look or character, then the full video.
8. **Quality control** on the exported file: [quality-control.md](quality-control.md).
9. **Approval** from Rahul where the format page asks for it.
10. **Publish** through the channel's own workflow, inside its slot and limits.
11. **Record** what was learned in the format page, in the repo and in Notion.

## Commands
| Type | Preview | Full render without posting |
|---|---|---|
| 1 | `python katha-puppet/prep.py <id> --no-voice` | `python run.py --episode <id> --dry-run` |
| 2 | `python kabhi-socha/ks_run.py --check` (due list only) | `python kabhi-socha/ks_run.py --episode <id> --dry-run` |
| 3 | `film.py still <shot> <t>` with `SPP=8 PCT=25` | `film.py shot <shot> <f0> <f1>`, then `assemble.py` |
| 4 | `node studio/storybook2d/render.mjs productions/<id> /tmp/f --only 0,130` | `bash studio/storybook2d/build.sh productions/<id> out <name> <frames>` |
| 5 | `job.json` with `"mode": "stills"`, pushed to a `claude/**` branch | `job.json` with `"mode": "film"`, pushed; posts nothing |
| 6 | `render.json` with `"mode": "stills"`, pushed to a `claude/**` branch | `render.json` with `"mode": "film"`, pushed; posts nothing |

## What can go public by accident
| Action | Effect |
|---|---|
| `run.py --episode` or `ks_run.py --episode` without `--dry-run` | Posts at once |
| Adding a dated JSON file to `episodes/` or `kabhi-socha/episodes/` | Enters the automatic queue |
| Commit starting `READY:` on a `film/<id>` branch | Renders and schedules a public post |
| Pushing to `publish/big-head-tales/<id>` | Schedules a public post |

A Katha Kosh episode file needs the key `storybook`; the pipeline refuses to post one without it, so the old look can't go out. Keep unfinished plans out of `episodes/`.

A Kabhi Socha? film is posted once its episode file and its name in `kabhi-socha/plan.json` are on `main`. Types 4 and 5 are rendered on GitHub only.

## Money and keys
Use free tiers. Paid credits need Rahul's approval. API keys exist only in GitHub Secrets. Rahul does logins, legal steps and payments himself.

## Git
Fetch `main` first and keep any uncommitted work. Use a branch and a pull request, never a force-push. The engines are separate: a change for one channel must not affect another ([ARCHITECTURE.md](../../ARCHITECTURE.md)).
