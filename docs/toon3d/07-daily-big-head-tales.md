# 07 · Big Head Tales: automatic daily Shorts (prep runs + render runs)

The work is split so Claude's thinking (tokens) is spent once, up front, and the long render needs no decisions:

| Run | Scheduled task | Does | Token cost |
| --- | --- | --- | --- |
| **Prep** | "Big Head Tales prep" (every 4 h) | topic → facts → script → voice → film code → checked stills → thumbnail → `READY` | high (once per film) |
| **Render** | GitHub workflow "Big Head Tales · render on GitHub" (every 2 h; see below). The old Claude render task / `render_next.py` still works | none on GitHub |

Both start in a fresh cloud container. Prep runs keep up to 5 films READY; render runs turn READY films into
finished Shorts (max 5 renders at once, each in its own container). Every finished Short gets the next free 7:00 PM
IST slot and waits on its `publish/big-head-tales/<id>` branch (the stock). Shorts due within 6 days go into Buffer
at once; the rest are released by the upload workflow's daily schedule (Buffer free plan: max 10 queued posts).
So if Claude runs stop for a while (limits, outages), the stock keeps posting on its own.

## Facts
- Channel: Big Head Tales (@BigHeadTalesTV), **English only** (titles, captions, descriptions), US/UK audience.
  Style: toon3d V6 hybrid (cream round heads, drawn faces, ink outline, warm 3D world). Never photoreal. Long-dead
  historical people may be cartoon characters; no living people, no real logos.
- Format: true story from ancient times or the recent past. Hook in the first 1-2 s, story beats, the twist, a
  satisfying ending. **No fixed length**: each story gets the length it needs to be complete (see "Story rules").
  Hard limit: under 3 min (YouTube Shorts), so script ≤ ~380 words. One voice take (Adam via the voice workflow),
  soft music, end card "Follow for more stories like this."

## Story rules (Rahul, 17 Dec: "har ek context clear ho, user hooked rahe, hard 30 sec limit mat do")
A complete story beats a short one. The Terracotta Short (30 s) felt incomplete: it never named the emperor, never
said why he wanted an army, and stopped on a paint fact instead of an ending (e.g. his tomb is still unopened).
1. **Hook (first line, ≤2 s):** the most surprising true thing, as a picture or a question. No "Did you know".
2. **Context, nothing assumed:** who, where, when and why it matters, in plain words for a US/UK viewer who has never
   heard of it. Name every key person; explain every unusual word or place in a few words (e.g. "Qin Shi Huang,
   China's first emperor").
3. **Keep them hooked:** every beat opens a small question that the next beat answers; no filler, no lists of facts.
4. **Satisfying ending:** pay off the hook, answer every question you opened, end on the twist / consequence / "and
   that's why…" line. Never stop mid-story or on a side fact.
5. **Length check before voice:** read the script as a viewer with zero background. Write down each question it raises;
   if any is left unanswered, add the line. Then cut every line that doesn't serve hook, context, tension or ending.
   Typical result 35-90 s (≈ 80-200 words; Adam reads ~2.3 words/s). Longer is fine if the story truly needs it.
6. **Cost:** voice credits scale with length (≈1k ElevenLabs credits per 30 s; key 2 has little left) and render time
   too (~5-6 h per minute at SPP 4). So: as long as needed, never padded.
- Slot: **13:30 UTC daily (7:00 PM IST = 8:30 AM US Eastern)**, since 17 Dec (Rahul: "daily shaam 7 baje, 24 ghante ki window kabhi break na ho"). Buffer free plan: 1 YouTube post/day (its day is not UTC, so every post stays 24 h from every other), ≤10 queued.
- Queue: `channels/big_head_tales/topics.json` in order, a source page per topic.

## Film kit + voice later on GitHub (since 17 Dec: "60 days ready")
Rahul (17 Dec): keep 60 days of Shorts stocked so posting goes on even if Claude is not available.
- **Kit:** `studio/toon3d/bht.py` (Story timing, scene setup, render loop, poses, Cam), `studio/toon3d/bht_assemble.py`
  (captions, titles, end card, music, finish), `studio/toon3d/sets/` (egypt village, lab, ...), `tools/bht_thumb.py`.
  A film is `episode.json` with `"beats": [[shot, set, line], ...]` (the script word for word) + a short `film.py`
  (sets, cast, acting, cameras) + a 15-line `assemble.py`. Template: `productions/egypt_pregnancy_test/`.
- **Timing:** shot lengths come from `voice/words.json` by word count (no phrase matching). With no voice yet, bht
  estimates the timing (Adam ~2.42 words/s), so film code and stills can be finished before the voice exists. Time
  actions as fractions of `DUR` or with `S.word_at(shot, word)`, not fixed seconds near a shot's end.
- **Voice credits:** check free with a push of branch `voice/_credits` (prints credits left; also printed after every voice).
  If the credits don't cover a film's script (multilingual v2: 1 credit per character), finish everything else and commit
  `VOICE-PENDING: <id> (...)` instead of READY. Workflow "Big Head Tales · voice for VOICE-PENDING films" (daily
  01:41 UTC) voices them oldest first as soon as the key has credits (free plan resets monthly), commits `READY:`,
  and the render workflow takes over. Prep runs may therefore keep up to 60 films READY or VOICE-PENDING.

## Prep run (one film per run; a second only if the first finished in under 2 h)
0. **Gate.** `git ls-remote origin 'refs/heads/film/*' 'refs/heads/publish/big-head-tales/*'`. Count films whose
   `film/<id>` last commit starts with `READY` and that have no publish branch. 5 or more → exit with one line.
1. **Pick + claim.** First `planned` topic with no `film/<id>` branch. `git checkout -b film/<id> && git push -u origin
   film/<id>` at once (if it exists, take the next). Push again at least every 60 min while working.
2. **Facts + script.** Read the source page (`/wiki/<Title>`, not the API) and 1 more reliable source if a claim needs
   it. Write `productions/<id>/episode.json` like `productions/mangalyaan/episode.json`, following "Story rules" (length = what
   the story needs, set `length_target_s` to match), each claim in
   `facts` with the quoted proof line + URL. Drop anything you can't prove; "legend says" / "ancient writers say" for
   the rest. English only.
3. **Voice.** Commit, push branch `voice/<id>`; the "Animation · voice (ElevenLabs key 2)" workflow commits
   `productions/<id>/voice/{voice.mp3,words.json}` back. Poll `git fetch origin voice/<id>` every 60 s (max 15 min).
   Credit error → stop, commit `HOLD: voice credits`, report. Then merge that voice commit into `film/<id>`.
4. **Film code.** Start from `productions/mangalyaan/{film.py,render_all.sh,assemble.py}`. Build the topic's `set` from
   studio/toon3d parts; reuse sets other films made (move reusable ones into `studio/toon3d/sets/`). One shot per story
   beat (~6-9 for 30 s, more for longer stories; a new picture at least every ~4-5 s),
   eye-level 3/4 cameras, constant expression changes. `assemble.py` must write
   `out/toon3d/<id>/<id>_1080x1920_30fps.mp4` and run finish.py. `render_all.sh` must print `== all done` at the end.
5. **Check stills** (`SPP=8 PCT=25 ~/bpyenv/bin/python productions/<id>/film.py still <shot> <t>`) for every shot and
   look at them: topic clear from the picture, captions below faces, nothing cut at the edge. Fix, re-check.
6. **Thumbnail + publish.json.** Render one full-size still (SPP 8) of the best moment, design
   `productions/<id>/thumbnail.jpg` 1080x1920 like `/mnt/project-files/mangalyaan/thumbnail_1080x1920.jpg` (2-line
   English headline, one number/badge). `productions/<id>/publish.json`: {"title" ≤70 chars ending "#shorts",
   "description" (story, source URL, 3-5 hashtags), "privacy": "public"} with no due_at.
7. **Ready.** Set the topic `done` in topics.json, commit with a message starting `READY: <id>` and push `film/<id>`.
   Anything uncertain → commit `HOLD: <reason>` instead and report.

## Render run
Call `python channels/big_head_tales/render_next.py` repeatedly (each call ≤ ~9 min) until its last line is
`STATUS: IDLE`, `DONE` or `ERROR`. It claims a READY film (branch `render/<id>`), renders at SPP 4 (16 Dec tests: same look as 8/20, mean pixel
diff ~0.5/255, no extra flicker; ~10.5 s/frame vs ~20 s at SPP 8, so a 30 s Short is ~2.5-3 h, a 60 s one ~5-6 h; render_next resumes across calls/sessions), assembles, adds the thumbnail as the first 0.5 s,
picks the next free 7:00 PM IST slot and pushes `publish/big-head-tales/<id>`; the upload workflow schedules it in
Buffer. Never use background jobs (killed at 2 h).

## Render on GitHub (default since 17 Dec 2026)
Rahul (17 Dec): renders move off Claude sessions and his laptop onto free GitHub runners (public repo: no minute
limit, 4 vCPU, 6 h per job). Workflow `.github/workflows/big_head_tales_render.yml`, script
`channels/big_head_tales/gh_render.py`:
- **When:** every 2 h, on a push of a `READY` commit to `film/*`, or by hand (Actions tab; `film`, `force`,
  `publish` off for a test, `test_frames` for a quick check).
- **plan** takes the oldest READY film nobody rendered in the last 2 h (same `render/<id>` claims as render_next.py,
  commits start `gh:`), one film on GitHub at a time, and cuts all its frames into up to 16 equal ranges.
- **render** jobs run `film.py shot <shot> <f0> <f1>` at SPP 4 (~8-10 s a frame), retry a crash twice, heartbeat the
  claim every 40 min and hand their PNGs on as artifacts.
- **finish** checks that every frame exists (else nothing is published), then `render_next.finish()`: assemble,
  thumbnail, next free 7:00 PM IST slot 24 h from every other post, `publish/big-head-tales/<id>`, and starts the
  upload workflow. A 60-70 s film takes about 1-1.5 h from start to publish branch.
- A failed job leaves the claim to go stale; the film is rendered again from scratch 2 h later. After 2 failed tries
  the film gets `HOLD:` and the queue moves on. An assemble or length problem also commits `HOLD:` on `render/<id>`.
- Prep (topic, script, film code, stills) still needs a Claude prep run: GitHub only renders and uploads what is READY.
bpy venv (the script installs it if missing): `python3.13 -m venv ~/bpyenv && ~/bpyenv/bin/pip install -r studio/toon3d/requirements.txt`.

## 22 Dec 2026 rules: GitHub runners only, key 2 only, music per story
- **Nothing renders in Claude's cloud**, not even stills (Rahul, 22 Dec). Prep checks run on GitHub: push the film to a
  branch `stills/<film>`; workflow "Big Head Tales · stills check (prep)" commits `productions/<film>/review/stills_sheet.jpg`
  back (two small stills a shot). Put `shots: 03 07` in the commit message to redo only those shots. Then push the same
  commit as `film/<film>` with a `READY:` commit; the render workflow does the rest.
- **Voice uses ElevenLabs key 2 only** (`KEYS_ELEVENLABS_ANIM=ELEVENLABS_API_KEY_2`): no rotation over other free accounts.
  When key 2 runs out, finished films wait as `VOICE-PENDING` until its monthly reset (~29th, 23:37 UTC).
- **Music fits the story**: episode.json `"music": {"mood": "comic" | "curious" | "mystery" | "epic" | "warm" | "sad"}`.
  Soft sine pad + mallet/bell notes (no guitar-like plucks), mixed low under the voice. Samples: project files
  `big-head-tales/music-moods/`.
- New sets on main: `sets/museum.py` (gallery + case), `sets/mesopotamia.py` (Ur city, stall, tablet, ingots), `sets/rome.py`
  (street, fullery, palace hall, `roman()` costumes).
- **Renders: Colab GPU first, GitHub runners as fallback** (Rahul, 22 Dec). The render workflow's `colab` job sends the whole
  film to one Colab GPU (`channels/big_head_tales/colab_render.py`, studio/colab), frames come back as quality-95 JPEGs and
  are turned back into PNGs for the usual finish step. If Colab fails (no GPU, sign-in, a missing frame), the 16-runner
  GitHub matrix renders the film as before. Old film branches get main's `look.py` for the Colab run (GPU denoise).

## 2 PM IST post straight to YouTube (since 22 Dec 2026)
Big Head Tales posts twice a day: 7 PM IST through Buffer (one a day is Buffer's limit, not YouTube's) and 2 PM IST
another way. Until the direct route works, the 2 PM post goes through Upload-Post (free plan: 10 uploads a month).
Direct route: run "Big Head Tales · 2 PM post straight to YouTube" with the film and `publish_at` (e.g.
`2026-12-23T08:30:00Z`). It needs secrets `BHT_YT_REFRESH_TOKEN` (Rahul signs in once as the Big Head Tales channel)
and `YT_CLIENT_ID`/`YT_CLIENT_SECRET` (the Katha Kosh OAuth client; `BHT_YT_CLIENT_*` override). It refuses a token for
any other channel, and fails with "LOCKED PRIVATE" while Google's free API audit for the project is pending.
After an upload it deletes the film's Buffer post (cancel_post.py).

## Storyboard films: a new film is data only (since 22 Dec 2026)
To save Claude usage, new films need no film code. Write one spec (script beats, facts, a shot list per beat, titles,
thumbnail) and run `python channels/big_head_tales/new_film.py specs.json`; it writes productions/<id>/ with a 3-line
film.py that calls `studio/toon3d/storyboard.py`. The shot spec (sets, cast, poses, props, camera) is documented at the
top of storyboard.py. Then push stills/<id> and voice/<id> as usual, check the one stills sheet, merge the voice branch,
and push READY to film/<id>. Sets so far: egypt_village, meso_city, meso_tablet, meso_stall, rome_street, greek_street,
rome_fullery, rome_palace, museum, lab, dig, courtyard, egypt_night.
