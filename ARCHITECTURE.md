# Content Studio — architecture (one repo, many channels)

**Non-negotiable:** a change for one channel must never break another. Live channels (Katha Kosh, Kabhi Socha) keep running
from their current paths until each piece has been migrated *and* verified.

## Target layout
```
studio/                    shared, channel-agnostic library (never imports a channel)
  keys.py                  API key pools per service/task with fallback          ✅
  voice/eleven.py          ElevenLabs TTS + word timings (voice + key fallback)   ✅
  scene25d/                2.5D engine: 3D camera, ocean/sky, sets, billboards,   ✅
                           post, captions, parallel encode
  toon3d/                  hybrid 2.5D cartoon engine (Blender/Cycles): drawn-face  ✅
                           characters from specs, cel + ink, vehicles, sets, finish/QA
  voice/edge.py, gemini.py from kk/tts.py                                          ⏳ phase 2
  llm/gemini.py            from kk/gem.py (auto model pick)                        ⏳ phase 2
  publish/                 buffer, bundle, zernio, upload_post, youtube, meta,     ⏳ phase 3
                           telegram, media hosts (from kk/)
  data/supabase.py         one client for every channel (channels table keyed)     ⏳ phase 3
  assets/                  shared fonts, music beds, SFX (small files only)
productions/               one folder per animated film on toon3d (_template = start here)
channels/
  stories/                 English 2.5D Shorts (pilot)                             ✅
  katha_kosh/              ← kk/ channel logic + katha-puppet/ + run.py            ⏳ phase 4
  kabhi_socha/             ← kabhi-socha/                                          ⏳ phase 4
.github/workflows/<channel>.yml   one file per channel; own concurrency group + path filters
```

## Isolation rules
1. Each channel has its own workflow, concurrency group, state files and requirements.
2. Workflows of a channel only trigger on its own paths (`channels/<name>/**`) plus `studio/**` changes
   that are covered by its golden-frame check.
3. Shared code changes are additive: new function or new optional parameter with the old default. Breaking change =
   new name, old one kept until every caller moved.
4. Secrets per task (`ELEVENLABS_API_KEY_<TASK>`), resolved through `studio/keys.py`; existing secret names keep working.

## Migration gates (every phase)
- **Golden frames:** render fixed frames of a pinned episode before/after, compare (PSNR > 40 dB) — `tools/golden.py` (to add).
- **Dry run:** each channel's workflow in test-render mode must pass on the branch before merging to `main`.
- One module per PR; old import path re-exports the new one (`kk/tts.py` → `from studio.voice... import *`) until all callers moved.

## Audit of the current repo (29 Nov 2026)
| Finding | Risk | Fix (phase) |
|---|---|---|
| `kk/` mixes shared code (publishers, TTS, Gemini) with Katha Kosh logic; other folders import it via `sys.path` hacks | a KK change can break KS | split into `studio/*` + `channels/katha_kosh` (2–4) |
| ~140 MB of binaries in git (`assets/`, `videos/`, `kabhi-socha/out`) | slow clones/checkouts, repo bloat | move rendered media to `katha-kosh-media`/Releases; keep only source art (3) |
| One `ELEVENLABS_API_KEY` for every channel | one channel can drain another | per-task keys via `studio/keys.py` (1 ✅, adopt in KK/KS in 2) |
| README describes the old Kokoro/Upload-Post flow | onboarding confusion | rewrite README as index of channels (2) |
| One shared `requirements.txt` | an upgrade for one channel affects all | per-channel requirements + shared `studio/requirements.txt` (2) |
| No automated checks | regressions found live | golden frames + dry-run job on PRs (2) |

## Key pools & multiple accounts
`studio/keys.py` takes any number of keys per service and a per-task order (repo variable `KEYS_<SERVICE>_<TASK>`).
On quota/429/401 it moves to the next key and logs only the env-var name.
Use it with **paid accounts you own** (each with its own commercial licence). Several *free* ElevenLabs accounts to
stack free credits is against their terms and free-plan audio has no commercial licence — don't do it.
