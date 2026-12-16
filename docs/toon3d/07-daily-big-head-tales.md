# 07 · Daily Big Head Tales run (one Short per scheduled session)

A scheduled Claude session fires every 3 hours in a fresh cloud container. It makes ONE finished Short for the
next free morning slot, unless another run is still working or the buffer is full (step 0). So films are made back to
back, one after another, and a stock of ready, pre-scheduled Shorts builds up. This file is the whole runbook: follow it top to bottom. Read `README.md`,
`01-art-direction.md` and `03-making-a-film.md` first, and the Notion Production Bible if you can reach it.

## Facts
- Channel: Big Head Tales (@BigHeadTalesTV), English, global audience. Style: toon3d V6 hybrid (cream round heads,
  drawn faces, ink outline, warm 3D world). Never photoreal. Historical people long dead may be cartoon characters;
  no living people, no real logos.
- Format: true story from ancient times or the recent past. Hook in the first 1-2 s, story beats, the twist/payoff,
  25-35 s total, one voice take (Adam via the voice workflow), soft music, end card "Follow for more stories like this."
- Slot: **00:30 UTC daily (6:00 AM IST = 7:30 PM US Eastern)**. Buffer free plan: 1 YouTube post/day for this channel.
- Queue: `channels/big_head_tales/topics.json` (in order). Source page per topic; check every fact on it.
  Wording for unproven parts: "legend says", "ancient writers say".

## Steps
0. **Gate (exit quietly if either is true).**
   - Busy: another run is working = some `film/<id>` branch has no `publish/big-head-tales/<id>` branch, is not marked
     `HOLD` in its last commit message, and its last commit is under 2 h old
     (`git for-each-ref --format='%(committerdate:unix) %(refname) %(subject)' refs/remotes/origin/film`). A run that
     stopped without publishing must make its last commit message start with `HOLD:` and give the reason.
   - Full: 7 or more Shorts already scheduled in the future (count `due_at` later than now on the publish branches).
     Buffer free plan holds max 10 queued posts.
   While working, push the film branch at least every 60 min (a heartbeat commit, e.g. render progress in
   `productions/<id>/progress.txt`) so the next run sees you are busy.
1. **Pick + claim.** `git ls-remote origin 'refs/heads/film/*' 'refs/heads/publish/big-head-tales/*'`. Take the first
   `planned` topic with no `film/<id>` and no `publish/big-head-tales/<id>` branch. Claim it at once:
   `git checkout -b film/<id> && git push -u origin film/<id>`. If the push fails because it exists, take the next.
2. **Slot.** Find the latest `due_at` in `productions/*/publish.json` on all `publish/big-head-tales/*` branches
   (`git fetch origin 'refs/heads/publish/big-head-tales/*:refs/remotes/origin/publish/big-head-tales/*'`).
   Your slot = the next 00:30 UTC after that which is at least 3 h from your estimated finish. Never two films on one day.
3. **Script.** Read the source page (normal `/wiki/<Title>` fetch, not the API). Write `productions/<id>/episode.json`
   like `productions/mangalyaan/episode.json`: 70-90 words, every claim listed in `facts` with the quoted proof line
   and URL. Drop any claim you can't prove.
4. **Voice.** Commit the episode, push branch `voice/<id>`; the "Animation · voice (ElevenLabs key 2)" workflow commits
   `productions/<id>/voice/{voice.mp3,words.json}` back. Poll `git fetch origin voice/<id>` every 60 s (max 15 min).
   If it fails with a credit error, stop and report (no paid steps without Rahul).
5. **Film.** Copy `productions/mangalyaan/{film.py,render_all.sh,assemble.py}` as the starting point. Build the set
   named in the topic (`set`) from studio/toon3d parts; reuse sets other films already made under `productions/*/`
   (move reusable ones into `studio/toon3d/sets/`). 6-9 shots, eye-level 3/4 cameras, constant expression changes.
   Check 3-4 stills (`SPP=8 PCT=25 ... still <shot> <t>`) and look at them yourself before rendering: the topic must
   be clear from the picture, captions below faces, nothing cut at the frame edge.
6. **Render** in foreground chunks: `SPP=8 BUDGET=570 PY=~/bpyenv/bin/python bash productions/<id>/render_all.sh`,
   repeated until "all done". SPP 8 matched SPP 20 by eye (mean pixel diff 0.5/255) at ~half the time:
   ~15-18 s/frame, so a 30 s Short is ~4-4.5 h. Never use background jobs (killed at 2 h) or GitHub Actions for frames.
   bpy venv: `python3.13 -m venv ~/bpyenv && ~/bpyenv/bin/pip install -r studio/toon3d/requirements.txt`.
7. **Assemble** → `studio/toon3d/tools/finish.py` must pass (H.264 1080x1920 30 fps). Watch 6+ stills from the final
   MP4. Make a thumbnail like `/mnt/project-files/mangalyaan/thumbnail_1080x1920.jpg` (frame + big 2-line text) and
   overlay it on the first 0.5 s (`ffmpeg overlay enable='lt(t,0.5)'`, crf 18, audio copy).
8. **Publish.** Branch `publish/big-head-tales/<id>` from the branch that holds `channels/big_head_tales/publish.py`
   and `.github/workflows/big_head_tales_upload.yml` (main once PR #9 is merged, else `claude/project-thread-q5zqm3`).
   Add `productions/<id>/publish.json` {video, title (≤70 chars, ends "#shorts"), description (story, source URL,
   3-5 hashtags), privacy "public", due_at "<slot ISO UTC>"} + `upload.mp4` + `thumbnail.jpg`. Push. The workflow
   schedules it in Buffer and commits `publish_result.json`; check it shows a Buffer post id. Copy the MP4 and thumbnail
   to `/mnt/project-files/big-head-tales/<id>/` if that folder is mounted.
9. **Report.** Set the topic `done` in topics.json on the film branch; note in the final message: title, slot, Buffer
   id, render time, anything that failed. If anything is uncertain (facts, look), do NOT publish: push the film branch
   and report instead.
