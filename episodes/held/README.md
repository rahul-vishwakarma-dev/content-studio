# Held episodes

Taken out of the Katha Kosh queue without being deleted. Nothing reads this folder: `run.py` and `tools/kk_topics.py` only read `episodes/*.json` and `episodes/parked/*.json`. Each file says why in `held_reason`. To use one, move it back to `episodes/` with a free `date` and `slot`.

## Finished films in the new storybook look

`n01_pippalada_shani`, `n09_agastya`, `n03_mandhata`, `n16_dadhichi` and `n05_mainaka` are ready. They wait only for the choice of voice (22 Dec 2026). The key `storybook` names a folder in `productions/`; `run.py` renders that film with the voice saved there, so no voice service is called at posting time. To queue one: remove `held_reason`, check `date` and `slot`, move the file to `episodes/`, and move the old-look episode of the same slot to a free later date. If the voice is changed first, replace `productions/<id>/voice/` and review the film again, because cuts and captions follow the voice.
