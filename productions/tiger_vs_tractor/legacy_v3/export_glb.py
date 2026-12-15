import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d'))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out_dir
from core import *; import t34, tractor, character
for nm, fn in [('t34_76', lambda: t34.t34('t34', '#4c5731', '214')['root']), ('tractor_s65', lambda: tractor.tractor()['root']), ('ivan', lambda: character.ivan()['root'])]:
    reset(); r = fn(); export_glb(r, os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), f'glb/{nm}.glb'))
