"""Make voice.mp3 + words.json for a production (skips if they exist: never makes or pays for a voice twice).
    python studio/toon3d/tools/make_voice.py productions/<film> [--force]
    python studio/toon3d/tools/make_voice.py productions/<film> --engine    (only prints which voice it gets: kokoro, elevenlabs or skip)
    python studio/toon3d/tools/make_voice.py productions/_credits   (only prints the ElevenLabs key's credits left, spends nothing)
Reads <film>/episode.json: script (list of lines) and voice. Writes into <film>/voice/.
Big Head Tales always gets the free English voice (studio/voice/kokoro_en.py; Rahul, 31 Dec 2026), also when an older episode.json still names Adam.
Other films use ElevenLabs with voice {voice_ids, model, settings, key_env}, only on the key named in key_env, unless voice.engine is "kokoro".
"""
import json, os, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
sys.path.insert(0, ROOT)
prod = os.path.abspath(sys.argv[1]); FORCE = '--force' in sys.argv; CREDITS = os.path.basename(prod) == '_credits'
ep = {} if CREDITS else json.load(open(os.path.join(prod, 'episode.json')))
v = ep.get('voice') or {}
FREE = v.get('engine') == 'kokoro' or ep.get('channel') == 'Big Head Tales'
out = os.path.join(prod, 'voice')
mp3_p, words_p = os.path.join(out, 'voice.mp3'), os.path.join(out, 'words.json')
have = os.path.exists(mp3_p) and os.path.exists(words_p) and not FORCE
if '--engine' in sys.argv:
    print('skip' if have else 'kokoro' if FREE else 'elevenlabs'); sys.exit(0)
if have:
    print('voice exists, skipping'); sys.exit(0)
os.makedirs(out, exist_ok=True)


def save(mp3, words, meta):
    open(mp3_p, 'wb').write(mp3); json.dump(words, open(words_p, 'w'), indent=1)
    json.dump(meta, open(os.path.join(out, 'voice_meta.json'), 'w'), indent=1, ensure_ascii=False)


if FREE:
    from studio.voice import kokoro_en
    mp3, words, meta = kokoro_en.synth(ep['script'], names=v.get('names'))
    save(mp3, words, meta)
    print(f"voice ok: free {meta['voice_id']}, {words[-1][2]:.1f}s, {len(words)} words, {meta['words_per_s']} words/s, {meta['lufs']} LUFS")
    print(f"guessed words (fix with voice.names): {json.dumps(meta['guessed_words'], ensure_ascii=False)}")
    print(f"heard differently: {meta['word_error']:.0%}: {meta['heard']}")
    sys.exit(0)

os.environ.setdefault('KEYS_ELEVENLABS_ANIM', v.get('key_env', 'ELEVENLABS_API_KEY_2'))   # this film's key only: no rotation over other free accounts
from studio.voice import eleven


def credits():
    """Prints the ElevenLabs credits left on every key of the pool (free call, no credits spent)."""
    for c in eleven.credits('ANIM'):
        print(f"credits: {c['key']}: {c['left']} left of {c['limit']}, tier {c['tier']}, status {c['status']}")


if CREDITS:
    credits(); sys.exit(0)
text = ' '.join(ep['script'])
mp3, words, meta = eleven.synth(text, v['voice_ids'], task='ANIM', model=v['model'], settings=v.get('settings'))
save(mp3, words, meta)
print(f"voice ok: {meta['voice_id']} via {meta['key']}, {meta['chars']} chars, {words[-1][2]:.1f}s, {len(words)} words")
credits()
