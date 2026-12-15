import sys, os, math; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d')))
from paths import out_dir
import bpy
from core import *; import look, toon
reset()
look.setup(samples=int(os.environ.get('SPP', 32)), sun_elev=32, sun_azim=-40, strength=4.5)
bpy.context.scene.render.resolution_percentage = int(os.environ.get('PCT', 50))
gm = toon.toon('ground', '#8a6a4a', k=0.2)
box('ground', (20, 20, 0.1), (0, 0, -0.05), gm, bev=0)
R = toon.engineer('petya', (0, 0, 0), float(os.environ.get('ROT', -0.45)))
toon.pose(R, toon.POSES[os.environ.get('POSE','wrench_down')])
w = toon.wrench('wrench', R['J']['wrist.R'], (0, -0.03, -0.09), tuple(float(x) for x in os.environ.get('WROT', '3.64,0,0').split(',')), toon.ink_coll())
toon.freestyle(float(os.environ.get('INKW', 3.0)))
shot = os.environ.get('SHOT', 'close')
if shot == 'close': look.camera((-0.9, -2.3, 1.7), (0.0, 0, 1.45), lens=60, fstop=2.8)
else: look.camera((-1.6, -4.6, 1.3), (0, 0, 0.95), lens=45)
look.render(os.path.join(out_dir('tiger_vs_tractor'), f'test_{shot}.png'))
