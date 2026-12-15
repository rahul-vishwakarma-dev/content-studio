# Character catalogue + engine smoke test: every preset in hybrid.CHARACTERS side by side, each with its own expression.
#   python studio/toon3d/examples/lineup.py            (env SPP=24, PCT=100 -> 1920x1080 PNG in out/toon3d/engine_checks/)
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')))
import bpy
from core import *; import look, toon, hybrid
from paths import out_dir
reset()
look.setup(samples=int(os.environ.get('SPP', 24)), sun_elev=35, sun_azim=-60, strength=4.0, exposure=0.5)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
hybrid.set_sun([o for o in bpy.data.objects if o.type == 'LIGHT'][0])
w = sc.world.node_tree
for n in list(w.nodes):
    if n.type == 'TEX_SKY': w.nodes.remove(n)
w.nodes['Background'].inputs[0].default_value = rgb('#cfe2ee'); w.nodes['Background'].inputs[1].default_value = 0.9
sc.cycles.transparent_max_bounces = 16
box('floor', (30, 30, 0.1), (0, 0, -0.05), toon.toon('floor', '#e8d7bf', k=0.35), bev=0)
EXPR = ['happy', 'confident', 'surprised', 'smiling', 'angry', 'confused', 'neutral', 'talking']
names = [n for n in os.environ.get('ONLY', ','.join(hybrid.CHARACTERS)).split(',') if n]
for i, nm in enumerate(names):
    x = (i - (len(names) - 1) / 2) * 0.95
    R = hybrid.character(nm, (x, 0, 0), math.radians(12 * (i - 2)), nm)
    hybrid.pose(R, {'shoulder.R': (-10, 0, -12), 'elbow.R': (-25, 0, 0), 'shoulder.L': (-6, 0, 12), 'elbow.L': (-20, 0, 0)})
    hybrid.set_face(R, expr=EXPR[i % len(EXPR)]); hybrid.hand(R, 'R', 'thumb' if i % 2 else 'fist')
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
look.camera((0, -max(3.2, 1.2 * len(names)), 1.0), (0, 0, 0.9), lens=38)
p = os.path.join(out_dir('engine_checks'), os.environ.get('NAME', 'character_lineup') + '.png'); look.render(p); print(p)
