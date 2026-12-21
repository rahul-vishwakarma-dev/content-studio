"""Kabhi Socha sample (Big Head Tales format): split the film's frames into up to N job ranges for the GitHub matrix."""
import json, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'studio', 'toon3d'))
import bht
S = bht.Story(sys.argv[1]); N = int(sys.argv[2]) if len(sys.argv) > 2 else 16
items = [(s, f) for s in S.order for f in range(S.nframes(s))]
per = -(-len(items) // N); jobs = []
for i in range(0, len(items), per):
    part = items[i:i + per]; rng = []
    for s, f in part:
        if rng and rng[-1][0] == s and rng[-1][2] == f: rng[-1][2] = f + 1
        else: rng.append([s, f, f + 1])
    jobs.append({'idx': len(jobs), 'ranges': ' '.join(f'{s}:{a}:{b}' for s, a, b in rng)})
print(json.dumps({'include': jobs}))
