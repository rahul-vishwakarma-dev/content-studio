# जब एक राजा ने बच्चे को जन्म दिया

| | |
|---|---|
| Video ID | `t4_n03_mandhata` |
| Target slot | Thu 24 Dec 2026, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished. Waits for Rahul's voice choice, then it is queued |
| Existing episode | none, new story |
| Core topic and summary | King Yuvanashva drinks water meant for his queen and bears Mandhata |
| Opening hook | एक राजा ने खुद अपने बेटे को जन्म दिया था! |
| Narrative structure | Impossible fact, thirst, mistake, birth, hunger, name |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 31 s, 73 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 3.8 s | एक राजा ने खुद अपने बेटे को जन्म दिया था! | King Yuvanashva, large, looks down in wonder at a warm glow in his folded arms. | hermitage | 3% push-in to the glow | खुद जन्म दिया |
| 2 | 3.8 to 8.5 s | ऋषियों ने संतान के लिए, रानी का मंत्र वाला जल रखा था। | A lidded jar by the altar, chants as drifting gold motes. Sages sit asleep around it. | hermitage | slow pan to the jar | रानी का |
| 3 | 8.5 to 12.7 s | रात को प्यासे राजा ने, अनजाने में वही जल पी लिया। | Moonlit king lifts the jar and drinks; the motes follow the water. | hermitage | 2% push-in | अनजाने में |
| 4 | 12.7 to 16.9 s | फिर राजा की बाईं ओर से, एक तेजस्वी बालक प्रकट हुआ। | The king sits calm; light opens at his left side and becomes a child. No body detail. | court | still, light grows | तेजस्वी बालक |
| 5 | 16.9 to 20.8 s | इसे दूध कौन पिलाएगा? इंद्र ने अपनी उँगली दे दी। | Indra leans in; the child holds his glowing finger. | court | push to the small hand | इंद्र |
| 6 | 20.8 to 24.6 s | इंद्र बोले, यह मुझे पिएगा। इसी से नाम पड़ा मान्धाता। | The child sits up on the king's lap like a small king, between both men. | court | slow pull-out, hold 1.5 s | मान्धाता |
| 7 | 24.6 to 31.1 s | वही बालक बड़ा होकर, पूरी पृथ्वी का राजा बना। | The grown king stands above his land at sunrise. | court | slow pull-out, then hold | पृथ्वी राजा |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |

## Characters

- **king** (ready): Base king rig, standing and seated: lean build, dusty cream dhoti, antique gold crown, one shoulder cloth in muted olive. Two-bone arms, turnable head, kneel pose.
- **sage** (ready): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **indra** (ready): Indra on the king rig: taller crown, pale gold cloth, vajra held upright at the side.
- **boy** (ready): Small seated boy, cloth #d8c79c, soft amber halo. Reused as any young child who sits.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). Chosen by Rahul on 22 Dec.
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: none
- New costumes or faces on an existing rig: none
- New sets: none
- Props: consecrated water jar, cradle cloth
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Vana Parva 126 (Ganguli): the king drinks the consecrated jar, the son comes from his left side, Indra offers his forefinger, and the name comes from Indra's words.

- <https://sacred-texts.com/hin/m03/m03126.htm>

**Take care:** Birth is only light. The tone is wonder, not comedy about a pregnant man.

## Render

```bash
# after productions/t4_n03_mandhata/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n03_mandhata /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n03_mandhata out t4_n03_mandhata 932
```

The build script mixes the sound when the film folder has a `voice/` folder.

## Dependencies and approvals

- [x] Hindi lettering: Noto Serif Devanagari Bold, chosen by Rahul on 22 Dec
- [ ] Voice source settled (ElevenLabs credits or the stand-in voice)
- [ ] New rigs and sets above drawn and approved as stills
- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile
- [ ] Chapter references rechecked at script lock
- [ ] Voice settled by Rahul. Only then is it added to `episodes/`

## Quality check

- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look
- [ ] Hook subject large and clear in the first frame, hook text readable at once
- [ ] Same face, costume and proportions in every shot; weapons and hands correct
- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut
- [ ] Captions correct in Hindi, never on a face, readable on a phone
- [ ] Picture matches the spoken line in every shot; the story is complete in one film
- [ ] Whole MP4 watched with sound, not only stills
- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
