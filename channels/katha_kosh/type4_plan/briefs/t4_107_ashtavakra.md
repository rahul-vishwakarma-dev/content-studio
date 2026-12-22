# गर्भ में ही मिला श्राप: अष्टावक्र

| | |
|---|---|
| Video ID | `t4_107_ashtavakra` |
| Target slot | Wed 23 Dec 2026, 19:00 IST (YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Scheduled, not published (old look). Type 4 remake brief ready |
| Existing episode | `107_ashtavakra` |
| Core topic and summary | A child corrects his father's recitation from the womb, is born bent in eight places, and later frees that father by defeating Vandin |
| Opening hook | एक पिता ने बच्चे को जन्म से पहले ही श्राप दे दिया! |
| Narrative structure | Impossible opening, wound, laughter reversed, rescue of the one who cursed |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 66 words, 6 shots (estimate, voice sets the final timing) |

> The queued old-look episode keeps this slot. Use this brief for a remake, or if Rahul asks to hold the old version. A remake gets its own new date.

## What changed from the old brief

The old script ends on the cure. The stronger turn is that the cursed son saves the father who cursed him, so that is now the pay-off.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.0 s | एक पिता ने बच्चे को जन्म से पहले ही श्राप दे दिया! | Kahoda, large, stops reading and turns sharply to his seated wife, who covers her belly with both hands. | hermitage | 3% push-in | जन्म से पहले |
| 2 | 6.0 to 12.5 s | बच्चे ने गर्भ से ही उनके वेद पाठ की गलती बता दी थी। | The manuscript leaves tremble. A soft amber glow pulses at the mother's sari. | hermitage | slow pan from manuscript to mother | गलती |
| 3 | 12.5 to 17.0 s | बालक आठ जगह से टेढ़ा जन्मा, नाम पड़ा अष्टावक्र। | The boy walks away from camera with his staff, each step planted, the hut small behind him. | hermitage | slow follow | अष्टावक्र |
| 4 | 17.0 to 23.0 s | पिता विद्वान वंदी से हारे, और जल में डुबो दिए गए थे। | Janaka's court. Vandin stands tall by the throne; a painted ripple of dark water moves behind him. | court | 2% push-in on Vandin | वंदी |
| 5 | 23.0 to 28.0 s | उसी बालक ने भरी सभा में वंदी को हरा दिया। | Ashtavakra is small in the centre, one hand raised in calm argument. Vandin's head slowly bows. | court | pull-out to show the whole court | हरा दिया |
| 6 | 28.0 to 34.5 s | जिसने श्राप दिया, बेटे ने उसी पिता को छुड़ा लिया। | Dawn. The father kneels to his son's height. The boy steps from the river standing straighter. | river | gentle push, hold 1.5 s | उसी पिता को |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **ashtavakra** (to build): Ashtavakra: the standing boy with a bent posture and staff, drawn with dignity, never as a joke.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **devotee** (ready): Kneeling woman, sari #a63a35, blouse #47744e, long braid. Reused as mother or attendant when seated.
- **king** (to build): Base king rig, standing and seated: lean build, dusty cream dhoti, antique gold crown, one shoulder cloth in muted olive. Two-bone arms, turnable head, kneel pose.
- **attendants** (to build): Crowd strip: five overlapping courtiers or soldiers in shadow tones, heads and shoulders only, each breathing off-beat.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- Not drawn today: ashtavakra, sage, king, attendants; sets hermitage, court, river. Some will exist by the time a remake is made.
- Props: palm-leaf manuscript, river Samanga reeds
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata Vana Parva: Kahoda's curse, Kahoda drowned after losing to Vandin, Vandin's defeat in Janaka's court, release of the father, the Samanga river. Hand-checked on 17 Dec for the existing episode.

- <https://en.wikipedia.org/wiki/Ashtavakra>

**Take care:** Disability is drawn with dignity. No laughing at him in the sound or acting.

## Render

```bash
# after productions/t4_107_ashtavakra/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_107_ashtavakra /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_107_ashtavakra out t4_107_ashtavakra 1035
```

The build script accepts silent films only today, so the audio step has to be added first.

## Dependencies and approvals

- [ ] Rahul approves the Hindi lettering (the iteration 04 look is the accepted base)
- [ ] Voice source settled (ElevenLabs credits or the stand-in voice)
- [ ] New rigs and sets above drawn and approved as stills
- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile
- [ ] Chapter references rechecked at script lock
- [ ] Rahul approves the finished film. Only then is it added to `episodes/`

## Quality check

- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look
- [ ] Hook subject large and clear in the first frame, hook text readable at once
- [ ] Same face, costume and proportions in every shot; weapons and hands correct
- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut
- [ ] Captions correct in Hindi, never on a face, readable on a phone
- [ ] Picture matches the spoken line in every shot; the story is complete in one film
- [ ] Whole MP4 watched with sound, not only stills
- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count
