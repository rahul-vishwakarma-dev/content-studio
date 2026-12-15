import os, sys, time; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d'))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out_dir
from core import *; import look, character
reset(); look.setup(fast=True, samples=32)
box('ground', (20, 20, 0.1), (0, 0, -0.05), flat('g', '#6b5440', 0.9), bev=0)
I = character.ivan(); character.pose(I, character.POSES['hammer_down'])
I2 = character.ivan('ivan2'); I2['root'].location = (1.2, 0.4, 0); character.pose(I2, character.POSES['stand'])
c = look.camera((0.9, -4.2, 1.6), (0.6, 0, 1.1), lens=50)
look.render(os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), 'test_ivan.png'))
