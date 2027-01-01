"""Big Head Tales: write a storyboard film's files from one compact spec (JSON), so a new film is data only.

    python channels/big_head_tales/new_film.py specs.json        # a list of film specs (or one)

Spec: {id, title, yt_title, description, sources:[url], mood, tempo, cast_note, dropped:[], facts:[{claim,source,proof}],
       beats:[[shot, set, line, {shot spec}]], titles:[[shot, t|word, text, size, "Y"|"W", y]], hits:[[shot, t|word, kind]],
       thumb:{shot, t, lines, badge} (optional; it is also the first 0.5 s), signoff:false = no "Follow for more" line and end card,
       manual:true = made but never posted by itself, cap_y:{shot:y}, names:{word: sounds}}
Writes productions/<id>/ episode.json, film.py (storyboard stub), assemble.py, publish.json, thumb.json, render_all.sh, and
adds the topic to topics.json as in_prep. The shot spec format is in studio/toon3d/storyboard.py.
"""
import json, os, shutil, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VOICE = {"engine": "kokoro", "voice": "am_fenrir"}      # free English voice, no credits (Rahul, 31 Dec 2026); spec "names" = {word: sounds} for names it would say wrong
FILM = '''# Big Head Tales: "{title}" (storyboard film: every shot is described in episode.json).
#   python productions/{id}/film.py list | still <shot> [t ...] | shot <shot> [f0 f1]
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
import storyboard
storyboard.main(HERE)
'''
ASM = '''# {id} edit (shared assembler; titles/hits/captions come from episode.json "edit").
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, YELLOW, WHITE
E = json.load(open(os.path.join(HERE, 'episode.json'))).get('edit', {{}})
C = {{'Y': YELLOW, 'W': WHITE}}
assemble(__file__, cap_y=E.get('cap_y', {{}}), titles=[(s, t, x, z, C[c], y) for s, t, x, z, c, y in E.get('titles', [])],
         hits=[tuple(h) for h in E.get('hits', [])])
'''


def write(sp):
    fid = sp['id']; d = os.path.join(ROOT, 'productions', fid); os.makedirs(d, exist_ok=True)
    beats = [list(b) for b in sp['beats']]
    if sp.get('signoff', True) and beats[-1][2] != 'Follow for more stories like this.':
        last = beats[-1]; beats.append([f'{len(beats) + 1:02d}', last[1], 'Follow for more stories like this.', dict(last[3]) if len(last) > 3 else {}])
    ep = {"id": fid, "channel": "Big Head Tales", "title": sp['title'], "length_target_s": sp.get('length', 55), "tempo": sp.get('tempo', 1.08),
          "music": {"mood": sp.get('mood', 'curious')}, "beats": beats, "script": [b[2] for b in beats], "voice": {**VOICE, **({"names": sp["names"]} if sp.get("names") else {})},
          "facts": sp['facts'], "dropped": sp.get('dropped', []), "cast_note": sp.get('cast_note', 'Generic cartoon people only.'),
          "edit": {"titles": sp.get('titles', []), "hits": sp.get('hits', []), "cap_y": sp.get('cap_y', {})}}
    json.dump(ep, open(os.path.join(d, 'episode.json'), 'w'), indent=1, ensure_ascii=False)
    open(os.path.join(d, 'film.py'), 'w').write(FILM.format(title=sp['title'], id=fid))
    open(os.path.join(d, 'assemble.py'), 'w').write(ASM.format(id=fid))
    src = '\n'.join(sp['sources'])
    pub = {**({'manual': True} if sp.get('manual') else {}), "title": (sp.get('yt_title') or sp['title'])[:90] + ' #shorts', "privacy": "public",
           "description": sp['description'] + f"\n\nSource{'s' if len(sp['sources']) > 1 else ''}: {src}\n\n" + sp.get('tags', '#history #didyouknow #truestory #shorts')}
    json.dump(pub, open(os.path.join(d, 'publish.json'), 'w'), indent=1, ensure_ascii=False)
    if sp.get('thumb'): json.dump(sp['thumb'], open(os.path.join(d, 'thumb.json'), 'w'), ensure_ascii=False)
    tpl = os.path.join(ROOT, 'productions', '_template_bht', 'render_all.sh')
    if os.path.exists(tpl): shutil.copy(tpl, os.path.join(d, 'render_all.sh'))
    tp = os.path.join(ROOT, 'channels', 'big_head_tales', 'topics.json'); T = json.load(open(tp))
    T['topics'] = [t for t in T['topics'] if t['id'] != fid] + [{"id": fid, "title": sp['title'], "story": sp['description'][:240],
                                                                   "source": sp['sources'][0], "set": "storyboard", "status": "in_prep"}]
    json.dump(T, open(tp, 'w'), indent=1, ensure_ascii=False)
    print(fid, sum(len(b[2]) for b in beats), 'chars', len(beats), 'beats')


if __name__ == '__main__':
    data = json.load(open(sys.argv[1]))
    for sp in (data if isinstance(data, list) else [data]): write(sp)
