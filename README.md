# Katha Kosh bot (कथा कोश)

> Making a video for any channel? Start with [`docs/video-types/`](docs/video-types/README.md): the four video formats and the AI agent guide.

Makes one Hindi Ramayan Short/Reel a day and posts it automatically.

Twice a day, at **9:00 AM** and **7:00 PM IST**, GitHub Actions:
1. picks the episode in `episodes/` whose `date` is today and whose `slot` (`am` / `pm`) matches the run,
2. generates the Hindi narration (Kokoro TTS, offline), tanpura/bell music, illustrated scenes and karaoke captions,
3. posts it via the **Upload-Post** API (Instagram Reels, plus YouTube Shorts when enabled),
4. records it in `state/posted.json` and keeps the MP4 as a downloadable artifact for 14 days.

## One-time setup
1. **Secret:** Settings → Secrets and variables → Actions → *New repository secret*
   `UPLOAD_POST_API_KEY` = your key from app.upload-post.com → API Keys.
2. **Variables** (same page, *Variables* tab), optional:
   - `KK_PLATFORMS` = `instagram` (default) or `instagram,youtube` once YouTube is connected in Upload-Post.
   - `UPLOAD_POST_USER` = Upload-Post profile name (default `default`).
3. **Test:** Actions → *Katha Kosh daily post* → *Run workflow* → pick an episode from the dropdown, tick *dry run*. Download the artifact and check it.

## Adding episodes
Copy any file in `episodes/`, change `id`, `date`, texts and scenes. Each segment has:
- `text` — Hindi narration (one or two sentences)
- `bg` — `sea`, `night`, `palace`, `forest`, `river`, `mountain`, `divine`, `dusk_sky`, `cta`
- `icon` — `diya`, `gada`, `bow`, `bow_broken`, `arrow`, `paduka`, `crown`, `lotus`, `tulsi`, `berries`, `thali`, `thali_empty`, `footprints`, `stone`, `serpent`, `bird`, `boat`, `squirrel`
- props — `hook` (first segment, shows title), `label` (big word on screen), `fly`, `grow`, `shrink`, `wounded`, `glow`, `hut`, `herbs`, `lift`, `lights`, `lights_grow`, `bridge`, `bridge_grow`, `bell`

Rules: divine figures appear only as light, bow, footprints or gada, never drawn as people; folk stories use “कहते हैं”; no film/TV footage.

## Local preview
```
pip install -r requirements.txt   # plus ffmpeg + fonts-noto-core
python run.py --episode 03_hanuman_bhookh --stills 3 20 40
python run.py --episode 03_hanuman_bhookh --dry-run
```

Upload-Post free plan = 10 uploads/month; daily posting needs Basic.

When you add a new episode file, also add its id to the `options` list in `.github/workflows/daily.yml` so it shows in the dropdown. (Daily runs pick episodes by date automatically, so this is only for manual runs.)

## YouTube
Providers are tried in order until one works (repo variables `KK_YT_PROVIDERS`, default `zernio,upload-post`, and `KK_IG_PROVIDERS`, default `upload-post,zernio`). Options:
- `zernio`: Zernio free plan, 20 posts/month (secret `ZERNIO_API_KEY`).
- `upload-post`: posts through Upload-Post (an audited app, so videos go public). Free plan = 10 uploads/month.
- `api`: free direct YouTube Data API (about 100 uploads/day). One-time setup: run `python tools/yt_auth.py` (instructions inside) and add secrets `YT_CLIENT_ID`, `YT_CLIENT_SECRET`, `YT_REFRESH_TOKEN`.
  Google locks uploads from unaudited API projects to **private**, so first submit the free YouTube API compliance audit for your Google Cloud project; until it's approved don't put `api` first, or test with `KK_YT_PRIVACY=private`. After approval set `KK_YT_PROVIDERS` = `api,zernio,upload-post`.

Turn YouTube on by setting `KK_PLATFORMS` = `instagram,youtube`. To post an old episode to YouTube only, run the workflow manually: pick the episode, platforms = `youtube`.

## Instagram format (17 Dec 2026, from per-reel data)
- **Two reels a day on Instagram, 9 AM and 7 PM, from 23 Dec 2026** (`KK_IG_SLOTS` in `daily.yml`; `am` = morning only). It was 9 AM only from 17 to 22 Dec, because on Nov 22–28 the 9 AM reels averaged ~1,040 views and the 7 PM ones ~390. Evening reels dated before `KK_IG_PM_SINCE` are not posted late.
- **Only rare stories on Instagram.** Famous stories (Eklavya, Govardhan, Ram Setu…) got 100–250 views and dragged the account's reach down from ~1,100 to ~130 per reel. Fill-ins that `tools/kk_topics.py` brings back from `episodes/parked/` are marked `"famous": true` and go to YouTube/Telegram only (`KK_IG_FAMOUS=1` to allow).
- **Recurring series (`theme`)**: छुपे रिश्ते, एक श्राप, भगवान ने भी चुकाया, असली पहचान — one complete story per reel, rotating by day. Shown in the top strip of the video and cover, and in the caption.
- **Hook rules** in the generator: line 1 = a famous name + the shocking fact, a statement (no question), max 12 words; the AI rates how many of 10 viewers already know the story and anything above 3 is dropped.
- **Instagram caption** opens with the Hindi hook line and the English hook (no "कथा #N ·"), and teases the next reel Instagram will really get.
