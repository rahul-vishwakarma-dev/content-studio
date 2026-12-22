# Held episodes

Taken out of the Katha Kosh queue without being deleted. Nothing reads this folder: `run.py` and `tools/kk_topics.py` only read `episodes/*.json` and `episodes/parked/*.json`. Each file says why in `held_reason`. To use one, move it back to `episodes/` with a free `date` and `slot`.

## Old-look episodes

`106_jaya_vijaya`, `107_ashtavakra`, `50_ganga_avtaran` and `108_arjuna_s_second_son` are in the retired 2D puppet look. Their ready-made videos were removed from R2 on 22 Dec 2026. Do not queue them as they are; the stories can be remade as storybook films.

## Finished films in the new storybook look

`n01_pippalada_shani`, `n09_agastya`, `n03_mandhata`, `n16_dadhichi`, `n05_mainaka`, `n17_nachiketa`, `n02_kakudmi`, `n10_nahusha`, `n18_lankini` and `n06_nriga` are ready. Rahul chose the Viraj voice on a paid ElevenLabs plan (22 Dec 2026), so they wait for that voice: run the workflow "Storybook · voice" with voice = viraj. When `n17_nachiketa` is queued, move `episodes/parked/52_nachiketa.json` here (and `57_hanuman_lanka_pravesh.json` for `n18_lankini`), or the same story can go out twice. The key `storybook` names a folder in `productions/`; `run.py` renders that film with the voice saved there, so no voice service is called at posting time. To queue one: remove `held_reason`, check `date` and `slot`, move the file to `episodes/`, and move the old-look episode of the same slot to a free later date. If the voice is changed first, replace `productions/<id>/voice/` and review the film again, because cuts and captions follow the voice.
