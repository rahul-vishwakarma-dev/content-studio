# Katha Kosh: 30-day plan in Video Type 4

Tue 22 Dec 2026 to Wed 20 Jan 2027, all times Asia/Kolkata (IST). Status as of Tue 22 Dec 2026.

**This folder is planning only.** `run.py` reads `episodes/`, not this folder, so nothing here can be posted. A finished and checked film moves to `episodes/`, which posts it at its slot.

Format rules: `docs/video-types/katha-kosh-illustrated-2d.md` and [Notion](https://app.notion.com/p/43e75ba8649e8134987bf96ab7a05f6e). Edit `plan.json`, then run `python3 channels/katha_kosh/type4_plan/build_plan.py`; the README and briefs are generated.

## In short

- 42 full briefs: 1 scheduled episodes, 1 held episode, 15 parked drafts, 25 new stories.
- **Changed on 22 Dec:** Rahul asked for the new look from now on, not from 28 Dec. Every slot from 23 Dec, 9 AM is planned in Type 4.
- 40 films are planned; 38 are finished: एक बच्चे ने शनिदेव को गिरा दिया, जब ऋषि पूरा समुद्र पी गए, जब एक राजा ने बच्चे को जन्म दिया, इंद्र का वज्र हड्डियों से बना था, जब पहाड़ उड़ा करते थे, यमराज ने एक बच्चे के सामने हाथ जोड़े, कुछ पल रुके, धरती पर युग बीत गए, स्वर्ग का राजा अजगर कैसे बना?, एक मुक्का, और लंका का अंत तय हो गया, लाखों गाय दान कीं, फिर भी गिरगिट बना, शिव जी ने अपनी ही बुराई की, चाँद घटता-बढ़ता क्यों है?, कैकेयी ने पहले दशरथ की जान बचाई थी, सूर्य के सारथी के पैर क्यों नहीं हैं?, साँप-बिच्छू में ज़हर कहाँ से आया?, रावण को किसने कैद किया था?, जब हनुमान श्री राम के सामने खड़े हो गए, भगवान मिले, फिर भी ध्रुव पछताए, भाई के लिए जला दिए अपने पंख, साँप की जीभ दो हिस्सों में क्यों है?, सावित्री को मौत की तारीख पता थी, जिसे जगाया, वही भस्म, वे फूल जो कभी नहीं मुरझाए, सुग्रीव ने श्री राम की परीक्षा ली थी, एक कौरव द्रौपदी के लिए बोला था, युद्ध जीतते ही अर्जुन का रथ जल गया, एक ऋषि पूरी गंगा पी गए, राम ने अपनी कहानी अपने ही बेटों से सुनी, राम के अभिषेक का जल कहाँ से आया?, जो अपने भाई को पकाकर खिलाता था, शुक्राचार्य अपने ही शिष्य को पी गए, गर्भ में ही मिला श्राप, रावण कभी विष्णु का द्वारपाल था, आधे सोने का नेवला, मिट्टी के ढेर में दो आँखें, जिन्होंने स्वर्ग जाने से मना किया, जिस पानी को ठुकराया, वह अमृत था, रेत से गंगा पर बाँध.
- **Voice rule (Rahul, 22 Dec):** always Viraj, in the version that fits the story (`narrator` in script.json: devotional, suspense, expressive or energetic), on the paid key `ELEVENLABS_API_KEY_2`. No other voice stands in: a film without it is not posted. Dates of films still to make are targets, not promises.
- **Film rules (Rahul, 22 Dec):** the story reaches a clear ending, the music is light and chosen for the story (`sound.music`, nothing plucked), and every film has its own thumbnail (`thumb`).
- 18 later slots have no film yet and stay with the pipeline until new stories are written.

## Calendar

| Date | IST | Working title | Look | Status |
|---|---|---|---|---|
| Tue 22 Dec 2026 | 09:00 | `104_surpanakha_pati` | old look | Already published, untouched |
| Tue 22 Dec 2026 | 19:00 | `105_abhimanyu_chandra` ([remake brief](briefs/t4_105_abhimanyu_chandra.md)) | old look (exception) | Scheduled, not published |
| Wed 23 Dec 2026 | 09:00 | [एक बच्चे ने शनिदेव को गिरा दिया](briefs/t4_n01_pippalada_shani.md) | **Type 4** | **Film finished**, queued |
| Wed 23 Dec 2026 | 19:00 | [जब ऋषि पूरा समुद्र पी गए](briefs/t4_n09_agastya.md) | **Type 4** | **Film finished**, queued |
| Thu 24 Dec 2026 | 09:00 | [जब एक राजा ने बच्चे को जन्म दिया](briefs/t4_n03_mandhata.md) | **Type 4** | **Film finished**, queued |
| Thu 24 Dec 2026 | 19:00 | [इंद्र का वज्र हड्डियों से बना था](briefs/t4_n16_dadhichi.md) | **Type 4** | **Film finished**, queued |
| Fri 25 Dec 2026 | 09:00 | [जब पहाड़ उड़ा करते थे](briefs/t4_n05_mainaka.md) | **Type 4** | **Film finished**, queued |
| Fri 25 Dec 2026 | 19:00 | [यमराज ने एक बच्चे के सामने हाथ जोड़े](briefs/t4_52_nachiketa.md) | **Type 4** | **Film finished**, queued |
| Sat 26 Dec 2026 | 09:00 | [कुछ पल रुके, धरती पर युग बीत गए](briefs/t4_n02_kakudmi.md) | **Type 4** | **Film finished**, queued |
| Sat 26 Dec 2026 | 19:00 | [स्वर्ग का राजा अजगर कैसे बना?](briefs/t4_n10_nahusha.md) | **Type 4** | **Film finished**, queued |
| Sun 27 Dec 2026 | 09:00 | [एक मुक्का, और लंका का अंत तय हो गया](briefs/t4_57_lankini.md) | **Type 4** | **Film finished**, queued |
| Sun 27 Dec 2026 | 19:00 | [लाखों गाय दान कीं, फिर भी गिरगिट बना](briefs/t4_n06_nriga.md) | **Type 4** | **Film finished**, queued |
| Mon 28 Dec 2026 | 09:00 | [शिव जी ने अपनी ही बुराई की](briefs/t4_61_parvati.md) | **Type 4** | **Film finished**, queued |
| Mon 28 Dec 2026 | 19:00 | [चाँद घटता-बढ़ता क्यों है?](briefs/t4_n04_moon_somnath.md) | **Type 4** | **Film finished**, queued |
| Tue 29 Dec 2026 | 09:00 | [कैकेयी ने पहले दशरथ की जान बचाई थी](briefs/t4_53_kaikeyi.md) | **Type 4** | **Film finished**, queued |
| Tue 29 Dec 2026 | 19:00 | [सूर्य के सारथी के पैर क्यों नहीं हैं?](briefs/t4_n14_aruna.md) | **Type 4** | **Film finished**, queued |
| Wed 30 Dec 2026 | 09:00 | [साँप-बिच्छू में ज़हर कहाँ से आया?](briefs/t4_49_neelkanth.md) | **Type 4** | **Film finished**, queued |
| Wed 30 Dec 2026 | 19:00 | [रावण को किसने कैद किया था?](briefs/t4_n07_kartavirya.md) | **Type 4** | **Film finished**, queued |
| Thu 31 Dec 2026 | 09:00 | [जब हनुमान श्री राम के सामने खड़े हो गए](briefs/t4_58_ram_naam.md) | **Type 4** | **Film finished**, queued |
| Thu 31 Dec 2026 | 19:00 | [भगवान मिले, फिर भी ध्रुव पछताए](briefs/t4_48_dhruva.md) | **Type 4** | **Film finished**, queued |
| Fri 01 Jan 2027 | 09:00 | [भाई के लिए जला दिए अपने पंख](briefs/t4_54_sampati.md) | **Type 4** | **Film finished**, queued |
| Fri 01 Jan 2027 | 19:00 | [साँप की जीभ दो हिस्सों में क्यों है?](briefs/t4_n15_garuda_nagas.md) | **Type 4** | **Film finished**, queued |
| Sat 02 Jan 2027 | 09:00 | [सावित्री को मौत की तारीख पता थी](briefs/t4_51_savitri.md) | **Type 4** | **Film finished**, queued |
| Sat 02 Jan 2027 | 19:00 | [जिसे जगाया, वही भस्म](briefs/t4_n11_muchukunda.md) | **Type 4** | **Film finished**, queued |
| Sun 03 Jan 2027 | 09:00 | [वे फूल जो कभी नहीं मुरझाए](briefs/t4_59_shabari.md) | **Type 4** | **Film finished**, queued |
| Sun 03 Jan 2027 | 19:00 | [सुग्रीव ने श्री राम की परीक्षा ली थी](briefs/t4_56_sugriva.md) | **Type 4** | **Film finished**, queued |
| Mon 04 Jan 2027 | 09:00 | [एक कौरव द्रौपदी के लिए बोला था](briefs/t4_60_vikarna.md) | **Type 4** | **Film finished**, queued |
| Mon 04 Jan 2027 | 19:00 | [युद्ध जीतते ही अर्जुन का रथ जल गया](briefs/t4_n13_arjuna_rath.md) | **Type 4** | **Film finished**, queued |
| Tue 05 Jan 2027 | 09:00 | [एक ऋषि पूरी गंगा पी गए](briefs/t4_50_ganga_jahnu.md) | **Type 4** | **Film finished**, queued |
| Tue 05 Jan 2027 | 19:00 | [राम ने अपनी कहानी अपने ही बेटों से सुनी](briefs/t4_55_luv_kush.md) | **Type 4** | **Film finished**, queued |
| Wed 06 Jan 2027 | 09:00 | [राम के अभिषेक का जल कहाँ से आया?](briefs/t4_62_rajyabhishek.md) | **Type 4** | **Film finished**, queued |
| Wed 06 Jan 2027 | 19:00 | [जो अपने भाई को पकाकर खिलाता था](briefs/t4_n21_vatapi.md) | **Type 4** | **Film finished**, queued |
| Thu 07 Jan 2027 | 09:00 | [शुक्राचार्य अपने ही शिष्य को पी गए](briefs/t4_n22_kacha.md) | **Type 4** | **Film finished**, queued |
| Thu 07 Jan 2027 | 19:00 | [गर्भ में ही मिला श्राप](briefs/t4_107_ashtavakra.md) | **Type 4** | **Film finished**, queued |
| Fri 08 Jan 2027 | 09:00 | [रावण कभी विष्णु का द्वारपाल था](briefs/t4_106_jaya_vijaya.md) | **Type 4** | **Film finished**, queued |
| Fri 08 Jan 2027 | 19:00 | [आधे सोने का नेवला](briefs/t4_n23_nevla.md) | **Type 4** | **Film finished**, queued |
| Sat 09 Jan 2027 | 09:00 | [मिट्टी के ढेर में दो आँखें](briefs/t4_n24_sukanya.md) | **Type 4** | **Film finished**, queued |
| Sat 09 Jan 2027 | 19:00 | [जिन्होंने स्वर्ग जाने से मना किया](briefs/t4_n25_mudgala.md) | **Type 4** | **Film finished**, queued |
| Sun 10 Jan 2027 | 09:00 | [जिस पानी को ठुकराया, वह अमृत था](briefs/t4_n26_uttanka.md) | **Type 4** | **Film finished**, queued |
| Sun 10 Jan 2027 | 19:00 | [रेत से गंगा पर बाँध](briefs/t4_n27_yavakrita.md) | **Type 4** | **Film finished**, queued |
| Mon 11 Jan 2027 | 09:00 | [कर्ण के कवच का पिछला जन्म](briefs/t4_n08_sahasrakavacha.md) | **Type 4** | To make |
| Mon 11 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Tue 12 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Tue 12 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Wed 13 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Wed 13 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Thu 14 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Thu 14 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Fri 15 Jan 2027 | 09:00 | [भीष्म ने उत्तरायण का इंतज़ार क्यों किया?](briefs/t4_n12_bhishma_uttarayan.md) | **Type 4** | To make |
| Fri 15 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Sat 16 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Sat 16 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Sun 17 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Sun 17 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Mon 18 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Mon 18 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Tue 19 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Tue 19 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Wed 20 Jan 2027 | 09:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |
| Wed 20 Jan 2027 | 19:00 | Automatic pick by the pipeline | old look (exception) | Not chosen yet |

## Open points

| Point | Who | State |
|---|---|---|
| Base look, iteration 04 | Taken as accepted from Rahul's message of 22 Dec, open to correction | Done |
| Hindi lettering: Noto Serif Devanagari Bold | Rahul chose it on 22 Dec | Done |
| Voice, music and captions in a full film | Claude | Done in three films |
| Voice for posting: Viraj on the paid Starter plan | Rahul bought the plan on 22 Dec | Done |

## How a finished film is queued

1. The film is in `productions/<id>/` with its voice. Its episode file waits in `episodes/held/`, which nothing reads.
2. After the checks: move that file to `episodes/` and move the old-look episode of the same slot to a later free date. The `storybook` key makes `run.py` render the film on the runner, ahead of time, and post it like any other reel.
3. The posting run takes an episode 20 hours before its slot, so the move must be merged before that.

## Work on each film

| When | Step |
|---|---|
| Step 1 | Script and facts locked, posted list checked for a repeat, voice made on the runner |
| Step 2 | New characters and sets drawn in `studio/storybook2d/`, stills reviewed |
| Step 3 | Full render, every shot reviewed, sound measured |
| At least 21 hours before the slot | Episode file merged. Otherwise the slot stays empty |

## Audit of upcoming content (22 Dec)

| Class | Items | Action |
|---|---|---|
| Already published | 01 to 47 and 63 to 104 | Untouched |
| Scheduled, not published | 105, 106, 107 | 105 went to the scheduler before the voice rule; 107 and 106 moved to 7 and 8 Jan because they have no Viraj voice |
| Held | 108 | Repeats 93; replaced by 50 (now on 9 Jan, 09:00), file kept in `episodes/held/` |
| Draft (parked) | 48 to 62 | Briefs revised, new dates proposed |
| In production | The 10 s storybook sample | Separate thread, silent, never for publishing |

## Changes to the queue

| Slot | Now | Was | Reason |
|---|---|---|---|

## Known risks

- `tools/kk_topics.py` no longer brings parked episodes back into empty slots (22 Dec). Check `state/posted.json` before making any film from 48 to 62.
- Films 48 to 62 use a new angle, so a remake is still a new video if the old one was posted.
- 8 new rigs, 25 costume variants and 4 new sets are needed over the month.
- The Sahasrakavacha film rests on folk tradition and has the weakest source.
- Sources were checked on 22 Dec, mostly as translations or encyclopedia pages. Some chapter numbers come from general reference and are rechecked at script lock.

## What has to be drawn, in order

| Film | New rigs | New costumes | New sets |
|---|---|---|---|
| Wed 23 Dec AM · एक बच्चे ने शनिदेव को गिरा दिया | - | - | - |
| Wed 23 Dec PM · जब ऋषि पूरा समुद्र पी गए | - | - | - |
| Thu 24 Dec AM · जब एक राजा ने बच्चे को जन्म दिया | - | - | - |
| Thu 24 Dec PM · इंद्र का वज्र हड्डियों से बना था | - | - | battlefield |
| Fri 25 Dec AM · जब पहाड़ उड़ा करते थे | - | - | - |
| Fri 25 Dec PM · यमराज ने एक बच्चे के सामने हाथ जोड़े | - | - | - |
| Sat 26 Dec AM · कुछ पल रुके, धरती पर युग बीत गए | - | - | river |
| Sat 26 Dec PM · स्वर्ग का राजा अजगर कैसे बना? | - | - | - |
| Sun 27 Dec AM · एक मुक्का, और लंका का अंत तय हो गया | - | - | - |
| Sun 27 Dec PM · लाखों गाय दान कीं, फिर भी गिरगिट बना | - | - | - |
| Mon 28 Dec AM · शिव जी ने अपनी ही बुराई की | shiva | parvati | mountain |
| Mon 28 Dec PM · चाँद घटता-बढ़ता क्यों है? | - | chandra | - |
| Tue 29 Dec AM · कैकेयी ने पहले दशरथ की जान बचाई थी | horses | kaikeyi, dasharatha | - |
| Tue 29 Dec PM · सूर्य के सारथी के पैर क्यों नहीं हैं? | - | aruna, surya | - |
| Wed 30 Dec AM · साँप-बिच्छू में ज़हर कहाँ से आया? | nagas | - | - |
| Wed 30 Dec PM · रावण को किसने कैद किया था? | ravana | kartavirya | - |
| Thu 31 Dec AM · जब हनुमान श्री राम के सामने खड़े हो गए | warrior | ram | - |
| Thu 31 Dec PM · भगवान मिले, फिर भी ध्रुव पछताए | vishnu | dhruva | - |
| Fri 01 Jan AM · भाई के लिए जला दिए अपने पंख | bird_king | vanaras | - |
| Fri 01 Jan PM · साँप की जीभ दो हिस्सों में क्यों है? | - | - | - |
| Sat 02 Jan AM · सावित्री को मौत की तारीख पता थी | - | savitri, satyavan | - |
| Sat 02 Jan PM · जिसे जगाया, वही भस्म | - | kalayavana | cave |
| Sun 03 Jan AM · वे फूल जो कभी नहीं मुरझाए | - | shabari, lakshman | - |
| Sun 03 Jan PM · सुग्रीव ने श्री राम की परीक्षा ली थी | - | sugriva | - |
| Mon 04 Jan AM · एक कौरव द्रौपदी के लिए बोला था | attendants | vikarna, draupadi | - |
| Mon 04 Jan PM · युद्ध जीतते ही अर्जुन का रथ जल गया | - | arjuna | - |
| Tue 05 Jan AM · एक ऋषि पूरी गंगा पी गए | - | ganga | - |
| Tue 05 Jan PM · राम ने अपनी कहानी अपने ही बेटों से सुनी | - | luv_kush | - |
| Wed 06 Jan AM · राम के अभिषेक का जल कहाँ से आया? | - | - | - |
| Wed 06 Jan PM · जो अपने भाई को पकाकर खिलाता था | - | - | - |
| Thu 07 Jan AM · शुक्राचार्य अपने ही शिष्य को पी गए | - | - | - |
| Thu 07 Jan PM · गर्भ में ही मिला श्राप | - | ashtavakra | - |
| Fri 08 Jan AM · रावण कभी विष्णु का द्वारपाल था | - | doorkeepers, kumaras | - |
| Fri 08 Jan PM · आधे सोने का नेवला | - | - | - |
| Sat 09 Jan AM · मिट्टी के ढेर में दो आँखें | - | - | - |
| Sat 09 Jan PM · जिन्होंने स्वर्ग जाने से मना किया | - | - | - |
| Sun 10 Jan AM · जिस पानी को ठुकराया, वह अमृत था | - | - | - |
| Sun 10 Jan PM · रेत से गंगा पर बाँध | - | - | - |
| Mon 11 Jan AM · कर्ण के कवच का पिछला जन्म | - | - | - |
| Fri 15 Jan AM · भीष्म ने उत्तरायण का इंतज़ार क्यों किया? | - | bhishma | - |
