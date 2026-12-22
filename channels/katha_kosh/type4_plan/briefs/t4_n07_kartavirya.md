# रावण को किसने कैद किया था?

| | |
|---|---|
| Video ID | `t4_n07_kartavirya` |
| Target slot | Fri 08 Jan 2027, 09:00 IST (Instagram, YouTube, Telegram) |
| Video type | 4, illustrated 2D mythological storybook |
| Status | Planned (new story). Brief ready for Type 4 |
| Existing episode | none, new story |
| Core topic and summary | Kartavirya Arjuna, king of a thousand arms, ties up Ravana and frees him only at his grandfather's request |
| Opening hook | राम से पहले, एक राजा ने रावण को बाँधकर कैद कर लिया था! |
| Narrative structure | Villain humbled, provocation, river stopped, capture, plea |
| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |
| Expected length | about 32 s, 60 words, 6 shots (estimate, voice sets the final timing) |

## Storyboard and script

| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |
|---|---|---|---|---|---|---|
| 1 | 0.0 to 6.5 s | राम से पहले, एक राजा ने रावण को बाँधकर कैद कर लिया था! | Ravana sits roped to a pillar, furious, very large; a calm king with many arms stands behind him. | court | 3% push-in on Ravana | कैद |
| 2 | 6.5 to 11.5 s | हज़ार भुजाओं वाला कार्तवीर्य, नर्मदा में स्नान कर रहा था। | The king stands in the river; his fan of arms holds the whole flow back. | river | slow pan across the arms | हज़ार भुजाएँ |
| 3 | 11.5 to 17.0 s | रुकी हुई नदी ने, रावण की पूजा के फूल बहा दिए। | Upstream, water climbs the bank and takes the flowers. Ravana's eyes open. | river | slow tilt with the water | फूल बहा दिए |
| 4 | 17.0 to 20.5 s | क्रोधित रावण लड़ने आया, और हार गया। | Two huge silhouettes meet in dust; one drops to its knees. | battlefield | still, dust moves | हार गया |
| 5 | 20.5 to 25.5 s | कार्तवीर्य ने उसे बाँधकर अपने नगर में बंद कर दिया। | City people line the way as the roped king of Lanka walks past, eyes down. | court | follow pan | बंद कर दिया |
| 6 | 25.5 to 31.5 s | आखिर दादा पुलस्त्य ने विनती की, तब रावण छूटा। | An old sage folds his hands; the rope falls to the floor. | court | push to the falling rope, hold 1.5 s | दादा पुलस्त्य |

All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।

## Visual direction, colour and light

Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. One warm source per shot against a cool background, and a soft halo behind the main figure.

| Set | Foreground | Middle | Background | Light | Key colours |
|---|---|---|---|---|---|
| court | shadowed pillar edge and lamp stand | carved pillars, stepped throne, hanging bells | arched window with dusk sky | tall brass lamps | #43352b pillars, #8e2f27 cloth, #b98a2c gold |
| river | reeds and lotus leaves | sand bank, steps, flowing water strips | far bank trees in mist | dawn sun low over the water | #5b6064 water, #a98f66 sand, #597848 trees |
| battlefield | broken wheel and grass | chariot, banners | dust haze, distant army line | low red-brown sun | #625c56 dust, #816644 ground, #8e2f27 banners |

## Characters

- **ravana** (to build): Ravana: broad build, dark bronze skin, one main face with four smaller faces each side as a fan, dark red cloth. Proud, not comic.
- **kartavirya** (to build): Kartavirya Arjuna on the king rig with a fan of many painted arms behind the two working arms.
- **sage** (to build): Base sage rig, standing, seated and walking: matted topknot, grey-white beard, bark-brown cloth, rudraksha beads, wooden staff.
- **queen** (to build): Base standing woman rig built from devotee(): full-height sari, covered head option, walk and fold-hands poses.

## Animation

- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.
- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.
- Parallax between the layers on every camera move. No shake, whip pan or dissolve.

## On-screen text

- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).
- Test font: Noto Serif Devanagari Bold (in the repo). **Needs validation and Rahul's approval.**
- No box, never on a face, inside the safe area above the app buttons.

## Assets

- New rigs to draw for this film: ravana
- New costumes or faces on an existing rig: kartavirya
- New sets: none
- Props: river held back by arms, rope, flowers from Ravana's worship floating away
- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.

## Facts and sources

Valmiki Ramayana, Uttara 31 to 33: Kartavirya Arjuna blocks the Narmada, captures and binds Ravana, frees him at Pulastya's request.

- <https://www.wisdomlib.org/hinduism/book/the-ramayana-of-valmiki/d/doc424798.html>
- <https://en.wikipedia.org/wiki/Kartavirya_Arjuna>

**Take care:** Say 'कार्तवीर्य', not 'अर्जुन', to avoid confusion with the Pandava.

## Render

```bash
# after productions/t4_n07_kartavirya/ (index.html, film.js) exists
node studio/storybook2d/render.mjs productions/t4_n07_kartavirya /tmp/f --only 0,150,300,450,600,750
bash studio/storybook2d/build.sh productions/t4_n07_kartavirya out t4_n07_kartavirya 945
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
