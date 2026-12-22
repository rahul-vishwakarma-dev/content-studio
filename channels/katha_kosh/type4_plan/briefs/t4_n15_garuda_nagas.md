# साँप की जीभ दो हिस्सों में क्यों है?

| | |
|---|---|
| Video ID | `t4_n15_garuda_nagas` |
| Target slot | Mon 18 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Garuda brings amrita to free his mother; the snakes lick sharp grass and split their tongues |
| Opening hook | साँप की जीभ दो हिस्सों में है, क्योंकि वह अमृत चाटने गया था! |
| Narrative structure | Everyday question, slavery, impossible price, trick, answer |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 33 s, 63 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | साँप की जीभ दो हिस्सों में है, क्योंकि वह अमृत चाटने गया था! | A snake, very large, flicks its forked tongue over shining blades of grass. | forest | 3% push-in to the tongue | अमृत |
| 2 | 6.5 to 13.5 s | छल से हारी शर्त में, गरुड़ की माँ साँपों की दासी बन गई थीं। | Vinata carries water, head bowed, past three coiled snakes. | hermitage | slow pan | दासी |
| 3 | 13.5 to 17.0 s | साँप बोले, अमृत लाओ, तो माँ आज़ाद। | Garuda's gold wings fill the frame as he climbs to a far light. | sky | tilt up with him | माँ आज़ाद |
| 4 | 17.0 to 21.5 s | गरुड़ ने अमृत लाकर कुशा घास पर रख दिया। | He sets the pot on the grass; his mother's bowed head lifts. | forest | 2% push-in | कुशा घास |
| 5 | 21.5 to 26.0 s | साँप नहाने गए, और इंद्र अमृत उठा ले गए। | Snakes slide into the water; a pale hand lifts the pot behind them. | river | slow pan from river to pot | इंद्र |
| 6 | 26.0 to 33.0 s | साँप खाली घास चाटते रहे, और धार से जीभ कट गई। | Three snakes lick the bright blades; each tongue parts into two with a small spark. Garuda and Vinata walk free behind. | forest | slow pull-out, hold 1.5 s | जीभ |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| forest | dark ferns | tall trunks, path, fallen log | olive haze with light gaps | slanting light between trunks | #242115 trunks, #597848 leaves, #a88b60 haze |
| hermitage | tulsi pots and reeds | thatched hut, fire altar, drying cloth | forest trunks in haze | altar fire and low morning sun | #6f5d4c huts, #597848 trees, #f0a53c fire |
| sky | torn cloud edge | open air with layered clouds | sun disc or star field | sun disc or moon halo | #19202e to #857665 sky, #d9b13f disc |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |

## Characters

- **bird_king** (to build): Great bird rig used for Garuda, Sampati and Jatayu: layered feather wings, spline neck, human-like eyes. Garuda in gold, Sampati in grey, Jatayu in brown.
- **nagas** (to build): Three dark olive snakes with spline bodies, small hoods and flicking tongues.
- **queen** (to build): Base standing woman rig built from devotee(): full-height sari, covered head option, walk and fold-hands poses.
- **indra** (to build): Indra on the king rig: taller crown, pale gold cloth, vajra held upright at the side.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: none
- New costumes or faces on an existing rig: none
- New sets: none
- Props: pot of amrita, kusha grass mat
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Mahabharata, Adi Parva 34 (sacred-texts m01035): amrita on kusha grass, Indra takes it while the snakes bathe, their tongues are divided and the grass becomes sacred.

- <https://www.sacred-texts.com/hin/m01/m01035.htm>
- <https://en.wikipedia.org/wiki/Garuda>

**Take care:** 'पुराण कथा' on the cover. No blood on the tongues.

## Render

```bash
# after productions/t4_n15_garuda_nagas/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n15_garuda_nagas /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n15_garuda_nagas out t4_n15_garuda_nagas 990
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
