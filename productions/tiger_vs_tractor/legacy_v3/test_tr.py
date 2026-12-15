import os, sys, time; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d'))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out_dir
from core import *; import look, t34, tractor
reset(); look.setup(fast=True)
box('ground', (40, 40, 0.1), (0, 0, -0.05), flat('g', '#6b5440', 0.9), bev=0)
H = t34.t34(paint_hex='#4f5a33'); H['root'].location = (-1.5, 4, 0)
T = tractor.tractor(); T['root'].location = (1.5, -2.5, 0); T['root'].rotation_euler.z = 0.5
c = look.camera((8.5, -10.5, 5.2), (0, 0.5, 1.0), lens=38)
t = time.time(); look.render(os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), 'test_tr.png')); print('T', time.time() - t)
