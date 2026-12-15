"""Make voice.mp3 + words.json for a toon3d production (skips if they exist: never pays twice).
    python studio/toon3d/tools/make_voice.py productions/<film> [--force]
Reads <film>/episode.json: script (list of lines), voice {voice_ids, model, settings, key_env}.
Uses ONLY the key named in voice.key_env (animation shorts have their own ElevenLabs key: ELEVENLABS_API_KEY_2),
so this never spends another channel's credits. Writes into <film>/voice/.
"""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, ROOT)
prod = os.path.abspath(sys.argv[1]); ep = json.load(open(os.path.join(prod, 'episode.json'))); v = ep['voice']
os.environ['KEYS_ELEVENLABS_ANIM'] = v.get('key_env', 'ELEVENLABS_API_KEY_2')       # explicit pool = that key only
from studio.voice import eleven
out = os.path.join(prod, 'voice'); os.makedirs(out, exist_ok=True)
mp3_p, words_p = os.path.join(out, 'voice.mp3'), os.path.join(out, 'words.json')
if os.path.exists(mp3_p) and os.path.exists(words_p) and '--force' not in sys.argv:
    print('voice exists, skipping'); sys.exit(0)
text = ' '.join(ep['script'])
mp3, words, meta = eleven.synth(text, v['voice_ids'], task='ANIM', model=v['model'], settings=v.get('settings'))
open(mp3_p, 'wb').write(mp3); json.dump(words, open(words_p, 'w'), indent=1)
json.dump(meta, open(os.path.join(out, 'voice_meta.json'), 'w'), indent=1)
print(f"voice ok: {meta['voice_id']} via {meta['key']}, {meta['chars']} chars, {words[-1][2]:.1f}s, {len(words)} words")
