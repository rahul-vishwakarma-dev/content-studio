# v6 stick-hybrid character test: 4 views + expressions, neutral studio.
import sys, os, math; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d')))
from paths import out_dir
import bpy
from core import *; import look, toon, hybrid
reset()
sun = look.setup(samples=int(os.environ.get('SPP', 24)), sun_elev=35, sun_azim=-60, strength=4.0, exposure=0.5)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sun_obj = [o for o in bpy.data.objects if o.type == 'LIGHT'][0]; hybrid.set_sun(sun_obj)
w = sc.world.node_tree; bg = w.nodes['Background']
for n in list(w.nodes):
    if n.type == 'TEX_SKY': w.nodes.remove(n)
bg.inputs[0].default_value = rgb('#cfe2ee'); bg.inputs[1].default_value = 0.9
sc.cycles.transparent_max_bounces = 16
box('floor', (30, 30, 0.1), (0, 0, -0.05), toon.toon('floor', '#e8d7bf', k=0.35), bev=0)
views = [('front', 0, 'happy', {}), ('three_quarter', 35, 'confident', {}), ('side', 90, 'surprised', {}), ('back', 180, 'neutral', {})]
P = {'shoulder.R': (-10, 0, -12), 'elbow.R': (-25, 0, 0), 'shoulder.L': (-6, 0, 12), 'elbow.L': (-20, 0, 0)}
for i, (nm, ang, ex, kw) in enumerate(views):
    R = hybrid.petya(f'p_{nm}', ((i - 1.5) * 1.05, 0, 0), math.radians(ang)); hybrid.pose(R, P); hybrid.set_face(R, expr=ex)
    hybrid.hand(R, 'L', 'open' if i == 0 else 'fist'); hybrid.hand(R, 'R', 'thumb' if i == 1 else 'fist')
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
look.camera((0, -5.5, 1.0), (0, 0, 0.92), lens=40)
look.render(os.path.join(out_dir('tiger_vs_tractor'), 'v6_turn.png'))
