# vespasian_urine_tax edit (shared assembler; titles/hits/captions come from episode.json "edit").
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.abspath(os.path.join(HERE, '..', '..', 'studio', 'toon3d')))
from bht_assemble import assemble, YELLOW, WHITE
E = json.load(open(os.path.join(HERE, 'episode.json'))).get('edit', {})
C = {'Y': YELLOW, 'W': WHITE}
assemble(__file__, cap_y=E.get('cap_y', {}), titles=[(s, t, x, z, C[c], y) for s, t, x, z, c, y in E.get('titles', [])],
         hits=[tuple(h) for h in E.get('hits', [])])
