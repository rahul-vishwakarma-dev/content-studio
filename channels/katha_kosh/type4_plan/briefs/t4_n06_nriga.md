# लाखों गाय दान कीं, फिर भी गिरगिट बना

| | |
|---|---|
| Video ID | `t4_n06_nriga` |
| Target slot | Mon 28 Dec 2026, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Film finished. Waits for Rahul's voice choice, then it is queued |
| Existing episode | none, new story |
| Core topic and summary | King Nriga becomes a lizard in a well over one wrongly given cow, until Krishna lifts him out |
| Opening hook | लाखों गायों का दानी राजा, कुएँ में गिरगिट बन गया! |
| Narrative structure | Unfair fate, discovery, touch, backstory, lesson |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 33 s, 77 words, 7 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 3.8 s | लाखों गायों का दानी राजा, कुएँ में गिरगिट बन गया! | The giant lizard fills the well, one human-looking eye turned up to the light. | well | 3% push-in to the eye | छिपकली |
| 2 | 3.8 to 7.7 s | श्रीकृष्ण के बेटे उसे निकालने लगे, पर हिला न सके। | Boys at the rim pull a rope; the lizard does not move. | well | slow tilt from rim to bottom | कोई न निकाल सका |
| 3 | 7.7 to 12.3 s | श्रीकृष्ण ने बाएँ हाथ से उठाया, और वह राजा नृग बन गया। | Krishna's hand touches the scales; light runs along them and a crowned king kneels there. | well | push to the hand | राजा नृग |
| 4 | 12.3 to 17.3 s | नृग बोले, भूल से मैंने एक ही गाय, दो लोगों को दे दी। | Two brahmins hold one rope with one calm cow between them. | court | slow pan across the three | एक गाय |
| 5 | 17.3 to 21.5 s | बदले में लाख गायें भी देनी चाहीं, पर दोनों नहीं माने। | A painted herd stretches to the horizon; both men turn away from it. | court | slow pull-out | लाख गायें |
| 6 | 21.5 to 25.4 s | उस भूल का फल, हज़ार साल कुएँ में काटना पड़ा। | Nriga bows to Krishna and rises in dawn light; the empty well stays behind. | river | gentle tilt up, hold 1.5 s | एक भूल |
| 7 | 25.4 to 32.6 s | श्रीकृष्ण के छूते ही श्राप मिटा, और नृग स्वर्ग चले गए। | Free, he bows to Krishna and rises on a cloud. | river | slow pull-out, then hold | श्राप स्वर्ग |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| well | creepers over the well mouth | round brick well seen from above and in section | shaft of day at the top | daylight falling into the dark | #2c261b brick, #48633d creeper, cream shaft |
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **lizard** (ready): Huge chameleon-like lizard, moss green and brown, blinking eye, slow curling tail.
- **krishna** (ready): Krishna on the king rig: dusk-blue skin #5d7893, ochre dhoti, single peacock feather, no weapon unless the shot names it. Calm half smile.
- **king_story** (ready): The story's own king on the king rig, with a cloth colour and crown shape used only in this film.
- **cow** (ready): White cow with a small bell, walking and standing, painted horns.
- **sage** (ready): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.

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
- Props: rope that fails, two brahmins from the sage rig
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Anushasana (sacred-texts m13b035) and Bhagavata 10.64: one cow given twice, both brahmins refuse a hundred thousand cows, Krishna frees the lizard.

- <https://sacred-texts.com/hin/m13/m13b035.htm>
- <https://vedabase.io/en/library/kb/64/>

**Take care:** It was an honest mistake, so the tone is sympathy. 'युग' is story language; the texts say a long time.

## Render

```bash
# after productions/t4_n06_nriga/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n06_nriga /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n06_nriga out t4_n06_nriga 978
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
