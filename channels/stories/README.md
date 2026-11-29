# Stories (English 2.5D Shorts) — working name

Wild true stories (sea, survival, history) as 25–35 s English Shorts in a 2.5D cartoon style.
Status: **pilot, not posting yet.** Runs only on `stories/**` branches or manually; never touches Katha Kosh / Kabhi Socha.

- `episodes/<id>/episode.json` — script (fact-checked, with sources), voice settings
- `episodes/<id>/episode.py`   — shot direction only (cameras, who stands where, timing); all drawing comes from `studio/scene25d`
- `make_voice.py`              — ElevenLabs voice + word timings via the key pool (`studio/keys.py`), never re-pays if the voice exists

Keys: `ELEVENLABS_API_KEY_STORIES` (own account) first, then `ELEVENLABS_API_KEY` as fallback. Order can be set with repo variable `KEYS_ELEVENLABS_STORIES`.
