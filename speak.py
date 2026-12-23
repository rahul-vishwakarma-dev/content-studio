"""Speaks lines.json with ELEVENLABS_API_KEY_2. Prints names, lengths and credits only, never the key or the text."""
import json, os, sys, requests

API = 'https://api.elevenlabs.io/v1'
s = requests.Session()
s.headers['xi-api-key'] = os.environ['ELEVENLABS_API_KEY_2'].strip()
VOICES = [('Yugandhar', 'jTY1PtbtZ1Tq4CAuXjpt'), ('Viraj Energetic', 'FmBhnvP58BK0vz65OOj7')]


def left():
    j = s.get(f'{API}/user/subscription', timeout=30).json()
    print(j['tier'], j['status'], j['character_limit'] - j['character_count'], 'credits left')
    return j['status'] == 'active' and j['character_limit'] - j['character_count']


lines = json.load(open('lines.json'))
assert sum(len(l['text']) for l in lines) < 1000 and left() > 2000
os.makedirs('voice', exist_ok=True)
for i, line in enumerate(lines):
    body = {'text': line['text'], 'model_id': 'eleven_multilingual_v2',
            'previous_text': lines[i - 1]['text'] if i else None, 'next_text': lines[i + 1]['text'] if i + 1 < len(lines) else None,
            'voice_settings': {'stability': .45, 'similarity_boost': .8, 'style': .3, 'use_speaker_boost': True}}
    while True:
        r = s.post(f'{API}/text-to-speech/{VOICES[0][1]}?output_format=mp3_44100_128', json=body, timeout=90)
        if r.ok: break
        print(VOICES[0][0], 'refused:', r.status_code)
        if i or len(VOICES) == 1: sys.exit(r.text[:300])
        VOICES.pop(0)
    open(f"voice/{line['name']}.mp3", 'wb').write(r.content)
    print(line['name'], VOICES[0][0], f'{len(r.content) / 16000:.2f} s')
left()
