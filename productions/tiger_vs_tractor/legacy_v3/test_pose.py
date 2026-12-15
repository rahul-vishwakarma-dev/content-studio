import os, sys; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d'))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out_dir
from core import *; import look, character, math
reset(); look.setup(fast=True, samples=16)
box('ground', (20, 20, 0.1), (0, 0, -0.05), flat('g', '#6b5440', 0.9), bev=0)
tests = [{'upper_arm.R': (60, 0, 0)}, {'upper_arm.R': (-60, 0, 0)}, {'upper_arm.R': (0, 0, 60)}, {'spine': (25, 0, 0), 'forearm.R': (60, 0, 0)}]
for i, P in enumerate(tests):
    I = character.ivan(f'iv{i}'); I['root'].location = (i * 1.0 - 1.5, 0, 0); I['root'].rotation_euler.z = math.radians(-90)
    character.pose(I, P)
look.camera((0, -6, 1.3), (0, 0, 1.0), lens=35)
look.render(os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), 'test_pose.png'))
