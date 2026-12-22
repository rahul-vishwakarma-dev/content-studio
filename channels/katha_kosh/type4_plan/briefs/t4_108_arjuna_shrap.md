# अर्जुन का अपने बेटे से मरना क्यों ज़रूरी था?

| | |
|---|---|
| Video ID | `t4_108_arjuna_shrap` |
| Target slot | Thu 24 Dec 2026, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Scheduled, not published (old look). Type 4 remake brief ready |
| Existing episode | `108_arjuna_s_second_son` |
| Core topic and summary | Why Arjuna had to fall to his son Babhruvahana: the Vasus' curse for Bhishma, softened for Ulupi |
| Opening hook | अर्जुन का अपने ही बेटे के हाथों मरना, एक श्राप का इलाज था! |
| Narrative structure | Known shock with a new question, hidden cause, plan, death, return |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 34 s, 65 words, 6 shots (estimate, voice sets the final timing) |

> The queued old-look episode keeps this slot. Use this brief for a remake, or if Rahul asks to hold the old version. A remake gets its own new date.

## What changed from the old brief

The queued episode retells 93_arjuna_was_killed, posted on 16 Dec, and ends on a general moral. The brief keeps the topic but answers a new question: why it had to happen.

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | अर्जुन का अपने ही बेटे के हाथों मरना, एक श्राप का इलाज था! | Arjuna kneels, large, one hand on his bow. Behind him his young son lowers his own bow in horror. | battlefield | 3% push-in | अपने ही बेटे |
| 2 | 6.5 to 13.0 s | अर्जुन ने भीष्म को छल से गिराया, इसलिए वसु श्राप देने वाले थे। | Dusk. Bhishma's silhouette on the arrow bed; eight pale lights gather above him. | battlefield | slow tilt up to the lights | वसु |
| 3 | 13.0 to 17.0 s | नागकन्या उलूपी के पिता ने उनसे दया माँगी। | Night river. Ulupi and her father fold hands before the eight lights reflected in the water. | river | 2% push-in | दया |
| 4 | 17.0 to 23.0 s | वसु बोले, बेटा उसे युद्ध में गिरा दे, तो दोष मिट जाएगा। | The lights drop into one single flame on the water. Ulupi looks up, afraid. | river | still, only water and flame move | दोष मिट जाएगा |
| 5 | 23.0 to 26.5 s | बभ्रुवाहन के बाण से अर्जुन गिर पड़े। | Wide shot in dust. One arrow of light, then Arjuna's bow lies on the ground. The son runs to him. | battlefield | slow pull-out | बभ्रुवाहन |
| 6 | 26.5 to 34.0 s | फिर उलूपी की नागमणि ने उन्हें जीवित कर दिया, श्राप से मुक्त। | The son places the gem on Arjuna's chest. Warm light opens; Arjuna's hand closes over his son's. | battlefield | push to the two hands, hold 1.5 s | श्राप से मुक्त |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **arjuna** (to build): Arjuna on the warrior rig: white cloth, bronze armour, Gandiva bow vertical.
- **babhruvahana** (to build): Babhruvahana on the warrior rig: young king, dark red cloth.
- **ulupi** (to build): Ulupi on the queen rig: river-green sari, small serpent hood ornament, glowing gem.
- **bhishma** (to build): Bhishma on the warrior rig: long white beard, white cloth, silver armour. Lying pose on the arrow bed, no blood.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- Not drawn today: arjuna, babhruvahana, ulupi, bhishma; sets battlefield, river. Some will exist by the time a remake is made.
- Props: glowing Naga gem, arrow bed silhouette
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Vasus' curse for Bhishma's fall, commuted at the request of Ulupi's father; revival by the Naga gem (Mahabharata, Ashvamedhika Parva).

- <https://en.wikipedia.org/wiki/Babruvahana>

**Take care:** No wound or blood. Say 'दोष' for the fall of Bhishma, not an insult to Arjuna.

## Render

```bash
# after productions/t4_108_arjuna_shrap/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_108_arjuna_shrap /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_108_arjuna_shrap out t4_108_arjuna_shrap 1020
```

The build script accepts silent films only today, so the audio step has to be added first.

## Dependencies and approvals

- [ ] Rahul signs off the Type 4 look (10 s sample) and the Hindi lettering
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
