# ChTZ S-65 "Stalinets"-style crawler tractor — original stylized model (Chelyabinsk Tractor Plant, 1937-41).
# ~4.1 m long, ~2.4 m wide; long engine bonnet, honeycomb radiator, open cab with a flat roof on four posts,
# large raised rear sprocket, front idler, small road wheels and two return rollers per side.
import bpy, bmesh, math
from mathutils import Vector
from core import *
from t34 import lathe

def tractor(name='tractor', body_hex='#3d4b55', wheel_hex='#8e2418', seed=3, missing_idler=False):
    pm = paint(f'paint_{body_hex}', body_hex, wear=0.75, dirt=0.8, mud=0.7, rough=0.6)
    red = paint(f'paint_{wheel_hex}', wheel_hex, wear=0.8, dirt=0.8, mud=0.8, rough=0.55)
    dark = metal('darksteel', '#3b3a37', 0.45, 0.35); tm = metal('trackmetal', '#4b4540', 0.6, 0.55)
    root = empty(name); H = {'root': root}
    # frame + engine bonnet (rounded) with louvred side panels
    box(name + '_frame', (3.6, 1.0, 0.25), (0.1, 0, 0.75), dark, root, bev=0.02)
    hood = box(name + '_hood', (1.9, 0.95, 0.72), (0.95, 0, 1.36), pm, root, bev=0.12, seg=4)
    for s in (-1, 1):
        for i in range(10): box(f'{name}_lv{s}{i}', (0.05, 0.02, 0.38), (0.25 + i * 0.13, s * 0.48, 1.36), dark, root, (0, 0.0, 0), bev=0.006)
    # radiator shell with honeycomb grille, filler cap, crank
    rad = box(name + '_rad', (0.22, 1.05, 1.05), (2.0, 0, 1.38), pm, root, bev=0.05, seg=3)
    gm = flat('grille', '#1f1d1b', 0.7)
    for i in range(9):
        box(f'{name}_gv{i}', (0.03, 0.02, 0.8), (2.115, -0.36 + i * 0.09, 1.38), gm, root, bev=0)
    for j in range(9):
        box(f'{name}_gh{j}', (0.03, 0.78, 0.02), (2.115, 0, 1.02 + j * 0.09), gm, root, bev=0)
    cyl(name + '_cap', 0.06, 0.08, (2.0, 0, 1.94), dark, root, n=14)
    cyl(name + '_crank', 0.02, 0.4, (2.25, 0, 0.92), dark, root, (0, math.pi / 2, 0), 8, bev=0)
    plate = box(name + '_plate', (0.02, 0.5, 0.12), (2.12, 0, 1.86), flat('plate_red', '#b3261e', 0.5), root, bev=0.004)
    decal_text(name + '_platetxt', 'СТАЛИНЕЦ', 0.07, (2.135, 0, 1.86), (math.pi / 2, 0, math.pi / 2), root)
    for s in (-1, 1):
        cyl(f'{name}_lamp{s}', 0.09, 0.14, (2.0, s * 0.62, 1.98), dark, root, (0, math.pi / 2, 0), 16)
        cyl(f'{name}_lens{s}', 0.07, 0.02, (2.08, s * 0.62, 1.98), glass('lamp', '#c8c4a0'), root, (0, math.pi / 2, 0), 16, bev=0)
    # exhaust stack + air cleaner
    cyl(name + '_stack', 0.06, 1.0, (1.4, 0.25, 2.1), dark, root, n=14); cyl(name + '_stacktop', 0.075, 0.08, (1.4, 0.25, 2.62), dark, root, n=14)
    cyl(name + '_air', 0.11, 0.45, (0.7, -0.25, 1.92), pm, root, n=18)
    # fuel tank behind the bonnet, cab floor, seat, levers, roof on four posts
    cyl(name + '_tank', 0.3, 1.2, (-0.25, 0, 1.6), red, root, (math.pi / 2, 0, 0), 24)
    box(name + '_floor', (1.2, 1.9, 0.06), (-0.8, 0, 1.0), wood('cabwood', '#7a5a3a'), root, bev=0.01)
    box(name + '_seat', (0.45, 0.7, 0.12), (-1.05, 0, 1.45), flat('leather', '#4a3324', 0.6), root, bev=0.04)
    box(name + '_seatback', (0.1, 0.7, 0.45), (-1.3, 0, 1.7), flat('leather', '#4a3324', 0.6), root, bev=0.04)
    box(name + '_seatpost', (0.12, 0.12, 0.42), (-1.05, 0, 1.2), dark, root, bev=0.01)
    for s in (-1, 1):
        lv = cyl(f'{name}_lever{s}', 0.018, 0.7, (-0.55, s * 0.18, 1.35), dark, root, (0, -0.35, 0), 8, bev=0)
        sphere(f'{name}_knob{s}', 0.04, (-0.43, s * 0.18, 1.68), flat('knob', '#1a1a1a', 0.4), root)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cyl(f'{name}_post{sx}{sy}', 0.03, 1.45, (-0.8 + sx * 0.62, sy * 0.88, 1.75), dark, root, n=10, bev=0)
    box(name + '_roof', (1.55, 2.0, 0.07), (-0.8, 0, 2.5), pm, root, bev=0.025)
    box(name + '_back', (0.05, 1.8, 0.7), (-1.45, 0, 1.4), pm, root, bev=0.01)
    # drawbar / hitch
    box(name + '_hitch', (0.5, 0.2, 0.12), (-1.85, 0, 0.7), dark, root, bev=0.02)
    # crawler units: frame, 5 road wheels, 2 return rollers, raised rear sprocket, front idler (red)
    gear = empty(name + '_gear', parent=root); H['idlers'] = []
    for s in (-1, 1):
        y = s * 0.9
        box(f'{name}_tf{s}', (2.6, 0.18, 0.28), (0.05, y * 0.92, 0.55), dark, gear, bev=0.02)
        box(f'{name}_fender{s}', (2.9, 0.58, 0.03), (0.1, y, 1.08), pm, gear, bev=0.008)
        for i in range(5):
            cyl(f'{name}_rw{s}{i}', 0.17, 0.2, (-0.85 + i * 0.47, y, 0.25), red, gear, (math.pi / 2, 0, 0), 24, bev=0.02)
            cyl(f'{name}_rwh{s}{i}', 0.06, 0.24, (-0.85 + i * 0.47, y, 0.25), dark, gear, (math.pi / 2, 0, 0), 12)
        for i in range(2): cyl(f'{name}_ret{s}{i}', 0.08, 0.22, (-0.5 + i * 0.9, y, 0.98), red, gear, (math.pi / 2, 0, 0), 14)
        spr = empty(f'{name}_spr{s}', (-1.32, y, 0.65), parent=gear)
        lathe(f'{name}_sprd{s}', [(0.38, -0.12), (0.38, 0.12), (0.12, 0.14), (0.12, -0.14)], red, spr, (0, 0, 0), n=32)
        for i in range(12):
            a = i * math.tau / 12; box(f'{name}_tooth{s}{i}', (0.07, 0.26, 0.08), (math.cos(a) * 0.4, 0, math.sin(a) * 0.4), red, spr, (0, -a, 0), bev=0.01)
        cyl(f'{name}_sprhub{s}', 0.1, 0.36, (0, 0, 0), dark, spr, (math.pi / 2, 0, 0), 14)
        idl = empty(f'{name}_idler{s}', (1.45, y, 0.58), parent=gear); H['idlers'].append(idl)
        lathe(f'{name}_idd{s}', [(0.36, -0.11), (0.36, 0.11), (0.32, 0.13), (0.1, 0.08), (0.1, -0.08), (0.32, -0.13)], red, idl, (0, 0, 0), n=32)
        for i in range(6):
            a = i * math.tau / 6; cyl(f'{name}_idh{s}{i}', 0.055, 0.28, (math.cos(a) * 0.21, 0, math.sin(a) * 0.21), flat('hole', '#141210', 0.9), idl, (math.pi / 2, 0, 0), 12, bev=0)
        cyl(f'{name}_idhub{s}', 0.07, 0.3, (0, 0, 0), dark, idl, (math.pi / 2, 0, 0), 12)
        # track: chain of plates around sprocket, idler, wheels
        circles = [(-1.32, 0.65, 0.45), (1.45, 0.58, 0.42)] + [(-0.85 + i * 0.47, 0.25, 0.22) for i in range(5)] + [(-0.5 + i * 0.9, 0.98, 0.12) for i in range(2)]
        pts = []
        for cx, cz, r in circles:
            for i in range(120): a = i * math.tau / 120; pts.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
        pts = sorted(set(pts))
        def cr(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
        lo, up = [], []
        for p in pts:
            while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0: lo.pop()
            lo.append(p)
        for p in reversed(pts):
            while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0: up.pop()
            up.append(p)
        hull = lo[:-1] + up[:-1]; hull.append(hull[0])
        L = [0]
        for a, b in zip(hull, hull[1:]): L.append(L[-1] + math.dist(a, b))
        n = int(L[-1] / 0.16); pitch = L[-1] / n
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector((v.co.x * pitch * 0.9, v.co.y * 0.46, v.co.z * 0.035))
        r = bmesh.ops.create_cube(bm, size=1)['verts']
        for v in r: v.co = Vector((v.co.x * 0.03, v.co.y * 0.44, v.co.z * 0.04 - 0.035))
        me = bpy.data.meshes.new('tlink'); bm.to_mesh(me); bm.free(); me.materials.append(tm)
        j = 0
        for i in range(n):
            d = i * pitch
            while L[j + 1] < d: j += 1
            a, b = hull[j], hull[j + 1]; t = (d - L[j]) / max(1e-6, L[j + 1] - L[j])
            o = bpy.data.objects.new(f'{name}_tl{s}{i}', me); link(o); o.parent = gear
            o.location = (a[0] + (b[0] - a[0]) * t, y, a[1] + (b[1] - a[1]) * t); o.rotation_euler = (0, -math.atan2(b[1] - a[1], b[0] - a[0]), 0); o.scale = (1, 1, -1)
    if missing_idler:
        for c in list(H['idlers'][1].children_recursive): c.hide_render = True
    return H
