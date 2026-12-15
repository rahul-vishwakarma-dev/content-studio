import os, sys, time; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d'))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out_dir
from core import *; import look, t34
reset(); look.setup(fast=True)
g = box('ground', (40, 40, 0.1), (0, 0, -0.05), flat('g', '#6b5440', 0.9), bev=0)
H = t34.t34()
c = look.camera((7.5, -8.5, 4.2), (0, 0, 1.0), lens=40)
t = time.time(); look.render(os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), 'test_t34.png')); print('T', time.time() - t)
