# SIGNATURE SHOT: Soviet factory yard — three T-34s being assembled/stripped beside a tractor. Blender/Cycles.
# usage: python yard.py still|frames [fast] [f0 f1]
import os, sys, math, random; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..', 'studio', 'toon3d'))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paths import out_dir
from core import *; import look, t34, tractor, env, character
from mathutils import Vector
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'; FAST = 'fast' in sys.argv
reset(); bpy_scene_persist = True; sun = look.setup(fast=FAST, samples=64, sun_elev=40, sun_azim=-50, strength=5.0)
OLIVE = '#4c5731'
# ---- ground, ruts, puddles
ruts = [(9, -12, 2.5, 4), (2.5, 4, -1.5, 16)]
puddles = [(1.9, -1.9, 1.15), (-1.4, 2.4, 1.1), (6.6, 3.4, 1.5), (-5.2, -6.2, 1.3), (1.2, 11.5, 1.2)]
env.yard_ground(ruts=ruts, puddles=puddles)
# grass corner (front-left) and along the factory wall
def grass(area, n, seed):
    random.seed(seed); bm = bmesh.new()
    for i in range(n):
        x = random.uniform(area[0], area[1]); y = random.uniform(area[2], area[3]); h = random.uniform(0.12, 0.32); z = env.height(x, y)
        a = random.random() * math.tau; lx, ly = math.cos(a) * 0.012, math.sin(a) * 0.012; tilt = Vector((random.uniform(-0.06, 0.06), random.uniform(-0.06, 0.06), 0))
        v1 = bm.verts.new((x - lx, y - ly, z)); v2 = bm.verts.new((x + lx, y + ly, z)); v3 = bm.verts.new(Vector((x, y, z + h)) + tilt); bm.faces.new((v1, v2, v3))
    o = obj_from_bm('grass', bm, flat('grass', '#5d7a32', 0.7, 0, 0.35, 3)); return o
grass((-9, -4.5, -11, -6.5), 5000, 1); grass((-14, 14, 14.0, 15.4), 4000, 2); grass((7, 13, -14, -9), 2500, 3)
# ---- factory and gantry
fac = env.factory(w=36, h=11, bays=6, depth=18, gate_bay=3); fac.location = (-2, 15.5, 0)
env.gantry('gantry', -4.6, 8.2, span=7.5, h=7.0)
# ---- T-34 #1 (left, back): assembled hull, turret hanging from the gantry
A = t34.t34('t34a', OLIVE, '214', 1); A['root'].location = (-4.6, 8.2, 0); A['root'].rotation_euler.z = math.radians(-12)
tu = t34.detach(A['turret']); tu.location.z += 1.6; tu.rotation_euler.z += 0.4
cab = metal('cable', '#2a2a2a', 0.4, 0.2)
hk = tu.location + Vector((0, 0, 0.85))
cyl('cable', 0.02, 7.2 - hk.z, (hk.x, hk.y, (7.0 + hk.z) / 2), cab, n=8, bev=0)
box('hookblock', (0.25, 0.18, 0.35), hk + Vector((0, 0, 0.2)), cab, bev=0.03)
for s in (-1, 1):
    d = Vector((s * 0.6, 0, -0.75)); c = cyl('chain', 0.012, d.length, hk + d / 2, cab, n=6, bev=0); c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
# ---- T-34 #2 (centre): on wooden blocks, near-side wheels off and stacked, tracks off and laid flat, deck lifted
B = t34.t34('t34b', OLIVE, '215', 2); B['root'].location = (1.6, 4.6, 0.32); B['root'].rotation_euler.z = math.radians(18)
for tr in B['tracks']:
    for c in tr.children_recursive: c.hide_render = True
for w in B['wheels'][5:7]: w.hide_render = True
for w in B['wheels']:
    if w.location.y < 0:
        for c in w.children_recursive: c.hide_render = True
dk = t34.detach(B['deck']); dk.location = (6.4, 0.4, 0.06); dk.rotation_euler = (0, 0, 0.6)
wd = wood('blocks', '#7c5c3a')
for i, x in enumerate((-1.8, 0.0, 1.8)):
    p = B['root'].matrix_world @ Vector((x, 0, -0.32)); box(f'block{i}', (0.5, 2.0, 0.38), p + Vector((0, 0, 0.19)), wd, None, (0, 0, math.radians(18)), bev=0.02)
t34.straight_track('trackrun1', 30, (-1.2, 1.3, env.height(-1, 1.3) + 0.07), math.radians(15))
t34.straight_track('trackrun2', 26, (3.8, -1.6, env.height(4, -1.6) + 0.09), math.radians(80))
# ---- T-34 #3 (right, back): turret lifted off and set on blocks beside it, engine deck open
C = t34.t34('t34c', OLIVE, '216', 3); C['root'].location = (7.6, 9.6, 0); C['root'].rotation_euler.z = math.radians(-28)
tc = t34.detach(C['turret']); tc.location = (4.6, 10.4, 0.42); tc.rotation_euler = (0, 0, 2.3)
for i, d in enumerate((-0.6, 0.6)): box(f'tblock{i}', (1.6, 0.4, 0.4), (4.6 + d * 0.6, 10.4 + d, 0.2), wd, None, (0, 0, 2.3), bev=0.02)
dc = t34.detach(C['deck']); dc.location = (9.9, 6.4, 0.32); dc.rotation_euler = (0.35, 0, 0.9)
# ---- wheels: stacks and loose
def wf(n, g, loc): return t34.loose_wheel(n, g, loc, OLIVE)
env.wheel_stack('stackA', (-0.6, -0.2, env.height(-0.6, -0.2)), 4, wf)
env.wheel_stack('stackB', (0.4, -1.3, env.height(0.4, -1.3)), 3, wf)
for i, (x, y, rz) in enumerate([(2.8, 1.7, 0.3), (-1.8, 4.2, 1.2)]):
    w = t34.loose_wheel(f'lean{i}', None, (x, y, 0.42 + env.height(x, y))); w.rotation_euler = (0.18, 0, rz)
# ---- tractor in the foreground left, being refuelled
T = tractor.tractor('tractor'); T['root'].location = (-3.0, -1.6, env.height(-3.0, -1.6)); T['root'].rotation_euler.z = math.radians(35)
# ---- props
env.crate('crate1', (-7.6, 3.6, 0), 0.2, 1.0, 'ЧТЗ'); env.crate('crate2', (-8.8, 4.1, 0), -0.1); env.crate('crate3', (-8.2, 3.9, 1.0), 0.5, 0.9)
env.crate('crate4', (2.6, -6.6, 0), 0.4, 1.0, 'ЧТЗ'); env.crate('crate5', (3.7, -7.0, 0), -0.2, 0.9)
for i, (x, y, c) in enumerate([(-7.2, 0.8, '#3f5a3a'), (-6.6, 1.3, '#8a3324'), (-7.6, 1.6, '#3f5a3a'), (4.6, -5.2, '#8a3324'), (-2.6, -6.2, '#3f5a3a')]):
    env.barrel(f'barrel{i}', (x, y, env.height(x, y)), c)
env.barrel('barrelT', (5.0, -4.2, env.height(5.0, -4.2)), '#3f5a3a', tipped=True)
env.crate('crate6', (-1.6, -7.2, 0), 0.7, 0.8); env.barrel('barrel9', (-2.6, -7.6, env.height(-2.6, -7.6)), '#8a3324')
t34.straight_track('trackrun3', 22, (-4.8, -6.0, env.height(-4.8, -6.0) + 0.07), math.radians(-20))
env.wheel_stack('stackC', (-1.0, -4.6, env.height(-1.0, -4.6)), 5, wf)
env.scrap('scrap1', (9.5, 6.0, 0.0), 22, 4, 1.8); env.scrap('scrap2', (-9.0, 9.5, 0.0), 16, 5, 1.4)
# workbench with tools
bench = empty('bench', (-2.6, 1.0, 0), (0, 0, 0.3))
box('bench_top', (2.0, 0.8, 0.08), (0, 0, 0.9), wood('benchwood', '#8a6a45'), bench, bev=0.01)
for sx in (-1, 1):
    for sy in (-1, 1): box('leg', (0.08, 0.08, 0.9), (sx * 0.9, sy * 0.33, 0.45), wood('benchwood', '#8a6a45'), bench, bev=0.005)
box('vice', (0.2, 0.25, 0.18), (0.7, 0, 1.03), metal('vice', '#3a4a6a', 0.4, 0.2), bench, bev=0.02)
cyl('oilcan', 0.1, 0.22, (-0.5, 0.1, 1.05), paint('oil', '#9b2a1e', 0.8, 0.5, 0.2), bench, n=18)
box('wrench', (0.35, 0.04, 0.02), (0.0, -0.1, 0.95), metal('tool', '#8a8a88', 0.3, 0.1), bench, (0, 0, 0.4), bev=0.005)
# ---- Ivan, kneeling at the wheel stack, hammering a hub
I = character.ivan('ivan'); IX, IY, IR = 0.1, -3.6, math.radians(55)
I['root'].location = (IX, IY, env.height(IX, IY)); I['root'].rotation_euler.z = IR
fx, fy = math.sin(IR), -math.cos(IR)
lw = t34.loose_wheel('workwheel', None, (IX + fx * 0.75, IY + fy * 0.75, env.height(IX + fx * 0.75, IY + fy * 0.75) + 0.1)); lw.rotation_euler = (math.pi / 2, 0, 0.3)
character.pose(I, character.POSES['hammer_down'])
hm = empty('hammer'); cyl('hammer_h', 0.018, 0.42, (0, 0, -0.18), wood('handle', '#9a7a50'), hm, n=10, bev=0); box('hammer_head', (0.16, 0.06, 0.06), (0, 0, -0.4), metal('tool', '#8a8a88', 0.3, 0.1), hm, bev=0.008)
from mathutils import Matrix
b = I['rig'].data.bones['hand.R']; hm.parent = I['rig']; hm.parent_type = 'BONE'; hm.parent_bone = 'hand.R'
hm.matrix_parent_inverse = Matrix.Identity(4); hm.location = (0, -0.06, -0.02); hm.rotation_euler = (math.pi / 2, 0, 0)
# ---- camera
CAM_A = ((5.8, -14.0, 9.6), (-0.2, 3.2, 0.6)); CAM_B = ((4.2, -11.6, 7.6), (-0.4, 2.8, 0.9))
cam = look.camera(*CAM_A, lens=30)
import bpy
if MODE != 'still': bpy.context.scene.cycles.samples = 20
def ease(u): return u * u * (3 - 2 * u)
bpy.context.scene.render.use_persistent_data = True
if MODE == 'still':
    look.render(os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), f'yard_still{"_fast" if FAST else ""}.png'))
else:
    f0, f1 = int(sys.argv[-2]), int(sys.argv[-1]); N = 135
    for f in range(f0, f1):
        u = ease(f / (N - 1)); p = Vector(CAM_A[0]).lerp(Vector(CAM_B[0]), u); l = Vector(CAM_A[1]).lerp(Vector(CAM_B[1]), u)
        look.aim(cam, p, l)
        # hammer swing: 2 strikes over 4.5 s
        k = 0.5 - 0.5 * math.cos(f / N * 2 * math.tau)
        P = {kk: tuple(a + (b - a) * k for a, b in zip(character.POSES['hammer_up'].get(kk, (0, 0, 0)), character.POSES['hammer_down'].get(kk, (0, 0, 0)))) for kk in set(character.POSES['hammer_up']) | set(character.POSES['hammer_down'])}
        character.pose(I, P)
        bpy.context.scene.frame_set(f)
        look.render(os.path.join(out_dir('tiger_vs_tractor', 'legacy_v3'), f'frames/{f:04d}.png'))
