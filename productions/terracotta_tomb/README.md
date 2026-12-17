# Terracotta Army: "Farmers Dug a Well and Found 8,000 Clay Soldiers" (Big Head Tales, daily run 16 Dec 2026)
Script, facts with quoted proof: `episode.json` (source: https://en.wikipedia.org/wiki/Terracotta_Army).
Film: `film.py` (sets field / hole / pit, 10 shots), `render_all.sh`, `assemble.py`. Final: 30.3 s, 910 frames, 1080x1920 30 fps.
Render notes: SPP 8 with LITE settings (1 diffuse bounce, no light tree, OIDN balanced) ~20-28 s/frame on 4 CPU cores.
QA lesson: shot 05's camera started inside the pit's front wall (82 blank frames) - check the first AND last frame of every shot.
