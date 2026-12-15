# Character turnaround: front, 3/4, side, back of Petya on a neutral studio floor (same look/palette as the film).
import sys, os, math; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d')))
from paths import out_dir
import bpy
from mathutils import Vector
from core import *; import look, toon
reset()
look.setup(samples=int(os.environ.get('SPP', 48)), sun_elev=35, sun_azim=-60, strength=4.0, exposure=0.5)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
w = sc.world.node_tree; bg = w.nodes['Background']
for n in list(w.nodes):
    if n.type == 'TEX_SKY': w.nodes.remove(n)
bg.inputs[0].default_value = rgb('#cfe2ee'); bg.inputs[1].default_value = 0.9
box('floor', (30, 30, 0.1), (0, 0, -0.05), toon.toon('floor', '#e8d7bf', k=0.35), bev=0)
VIEW = os.environ.get('VIEW', 'sheet')
angles = {'front': 0, 'three_quarter': 35, 'side': 90, 'back': 180}
names = list(angles) if VIEW == 'sheet' else [VIEW]
for i, nm in enumerate(names):
    x = (i - (len(names) - 1) / 2) * 1.05
    R = toon.engineer(f'petya_{nm}', (x, 0, 0), math.radians(angles[nm]))
    toon.wrench(f'wrench_{nm}', R['J']['wrist.R'], (0, -0.03, -0.09), (math.pi + 0.15, 0, 0), toon.ink_coll())
    toon.pose(R, {'shoulder.R': (-8, 0, -6), 'elbow.R': (-20, 0, 0), 'shoulder.L': (-4, 0, 8), 'elbow.L': (-15, 0, 0)})
    toon.set_mouth(R, 'smile'); toon.blink(R, 0)
toon.freestyle(3.0)
if VIEW == 'sheet':
    sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
    look.camera((0, -5.5, 1.02), (0, 0, 0.98), lens=40)
else:
    look.camera((0, -3.4, 1.1), (0, 0, 0.98), lens=40)
look.render(os.path.join(out_dir('tiger_vs_tractor'), f'turn_{VIEW}.png'))
