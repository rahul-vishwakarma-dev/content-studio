# Video Types

Five independent video formats, three of them in use. Pick one, read its page, and never mix styles, characters, engines or lettering between them.

**AI agents: start with [AI_AGENT_VIDEO_PRODUCTION_GUIDE.md](AI_AGENT_VIDEO_PRODUCTION_GUIDE.md).**

| # | Format | Channel | Look | Engine | Language | Status |
|---|---|---|---|---|---|---|
| 1 | [Katha Kosh: Original](katha-kosh-original.md) | Katha Kosh | Flat 2D puppets on dark glowing backdrops | `katha-puppet/` (Remotion) | Hindi | Retired 22 Dec 2026, replaced by Type 4 |
| 2 | [Kabhi Socha](kabhi-socha.md) | Kabhi Socha? | Photoreal picture per line, fast edit | `kabhi-socha/` (Remotion) | Hindi | Retired for new videos 23 Dec 2026, replaced by Type 5 |
| 3 | [Big Head Tales 3D](big-head-tales-3d.md) | Big Head Tales | Big-headed cartoon people in a 3D world | `studio/toon3d/` (Blender) | English | Live |
| 4 | [Katha Kosh: Illustrated 2D Storybook](katha-kosh-illustrated-2d.md) | Katha Kosh | Hand-inked, painted, lamp-lit storybook | `studio/storybook2d/` (Canvas) | Hindi | **Live**, every Katha Kosh post |
| 5 | [Kabhi Socha: 3D Cutaway](kabhi-socha-3d-cutaway.md) | Kabhi Socha? | Glossy toy-like 3D that opens an object and shows the inside | `studio/cutaway3d/` (Blender) | Hindi | **Approved** 23 Dec 2026, every new Kabhi Socha? post |

## Shared pages
| Page | Use |
|---|---|
| [production-workflow.md](production-workflow.md) | Steps, commands and safety for all formats |
| [quality-control.md](quality-control.md) | Checks and FFprobe commands before delivery |
| [iteration-history.md](iteration-history.md) | How the formats developed, mainly Type 4 |

## Decision labels
| Label | Meaning |
|---|---|
| APPROVED | Rahul said yes. Do not change without asking |
| EXPERIMENTAL | Allowed in tests, not in published videos |
| NOT APPROVED | Rejected or not allowed yet |
| DEPRECATED | Old; kept for history |
| UNKNOWN | Nobody has tested or decided it; needs validation |

Reference pictures are in [`reference/`](reference/). Each Notion page also has a reference video (files up to 5 MB, uploaded from a public link).

Notion holds the same pages in Content Studio, under [**Video Types**](https://app.notion.com/p/43e75ba8649e81a9b015c18be3555008). When a rule changes, update the Notion page and the file here together. If they differ, Rahul's newest decision wins; for commands and paths, the code wins.

## Experimental: cartoon-shorts-kit (2D card characters in a painted 3D world)

Status: EXPERIMENTAL, one sample made on 23 Dec 2026, not a channel format yet.

- Skill: `.claude/skills/cartoon-shorts-kit/` (third-party, MIT, github.com/WinkLore/cartoon-shorts-kit at 168c535). Do not edit it; copy the pattern of the sample.
- Sample film: `productions/kela_ashubh/` (script, acting, camera, props, sound, checks).
- Render: change `productions/<film>/render.json` on a `claude/` branch and push. Workflow "Cartoon kit · film (never posts)" makes the voice, stills or the film on GitHub runners and commits the result to `out/`. Remove `out/` from git before merging.
