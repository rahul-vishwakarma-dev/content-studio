# T-34/76 (1942 "hex turret" pattern) — original stylized model built in Blender from published dimensions:
# hull 5.92 m long, 3.0 m wide, ~2.45 m high; 60deg glacis; 40deg upper sides; 5 x 830 mm road wheels per side,
# rear drive sprocket with rollers, front idler, no return rollers; 550 mm cast tracks with a guide horn on every other link.
# Axes: +X forward, +Y left, +Z up. Units metres.
import bpy, bmesh, math
from mathutils import Vector
from core import *

WHEEL_X = [-1.70, -0.86, -0.02, 0.82, 1.66]
WHEEL_R, WHEEL_Z = 0.415, 0.475
SPROCKET = (-2.56, 0.66, 0.31)
IDLER = (2.52, 0.64, 0.30)
TRACK_Y = 1.225
TRACK_W = 0.55

def _bool(target, cutter, op='INTERSECT'):
    m = target.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.object = cutter; m.solver = 'EXACT'
    bpy.context.view_layer.objects.active = target; bpy.ops.object.modifier_apply(modifier=m.name)
    bpy.data.objects.remove(cutter, do_unlink=True)

def lathe(name, prof, mat, parent, loc, rot=(math.pi / 2, 0, 0), n=32):
    """Spin profile [(r, y)] around local Z (after rot, around world Y axis)."""
    bm = bmesh.new(); vs = [bm.verts.new((r, 0, y)) for r, y in prof]
    es = [bm.edges.new((a, b)) for a, b in zip(vs, vs[1:])]
    bmesh.ops.spin(bm, geom=vs + es, axis=(0, 0, 1), cent=(0, 0, 0), steps=n, angle=math.tau, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mat, parent, loc, rot, smooth=True); return o

def road_wheel(name, parent, loc, side, pm, rub, dark):
    """Stamped dished road wheel with rubber tyre, hub cap, bolt ring and lightening holes."""
    g = empty(name, loc, parent=parent)
    s = 1 if side > 0 else -1
    tyre = lathe(name + '_tyre', [(0.36, -0.075), (0.405, -0.075), (0.415, -0.05), (0.415, 0.05), (0.405, 0.075), (0.36, 0.075)], rub, g, (0, 0, 0))
    dish = lathe(name + '_dish', [(0.365, 0.07 * s), (0.30, 0.07 * s), (0.24, 0.1 * s), (0.12, 0.12 * s), (0.11, 0.17 * s), (0.0, 0.17 * s)], pm, g, (0, 0, 0))
    inner = lathe(name + '_in', [(0.365, -0.07 * s), (0.16, -0.09 * s), (0.0, -0.09 * s)], pm, g, (0, 0, 0))
    hub = cyl(name + '_hub', 0.085, 0.07, (0, 0.2 * s, 0), dark, g, (math.pi / 2, 0, 0), 16, r2=0.07)
    for i in range(8):
        a = i * math.tau / 8
        cyl(name + f'_b{i}', 0.014, 0.03, (math.cos(a) * 0.115, 0.13 * s, math.sin(a) * 0.115), dark, g, (math.pi / 2, 0, 0), 6, bev=0)
    for i in range(6):
        a = i * math.tau / 6 + 0.3
        cyl(name + f'_h{i}', 0.045, 0.02, (math.cos(a) * 0.2, 0.105 * s, math.sin(a) * 0.2), flat('hole', '#141210', 0.9), g, (math.pi / 2, 0, 0), 14, bev=0)
    return g

def sprocket(name, parent, loc, side, pm, dark):
    g = empty(name, loc, parent=parent); r = SPROCKET[2]; s = 1 if side > 0 else -1
    for k in (-1, 1):
        lathe(f'{name}_d{k}', [(r, 0.012), (r, -0.012), (0.08, -0.012), (0.08, 0.012)], pm, g, (0, k * 0.12, 0))
    for i in range(6):
        a = i * math.tau / 6; cyl(f'{name}_roll{i}', 0.05, 0.24, (math.cos(a) * (r - 0.04), 0, math.sin(a) * (r - 0.04)), dark, g, (math.pi / 2, 0, 0), 12)
    cyl(name + '_hub', 0.1, 0.3, (0, 0.05 * s, 0), dark, g, (math.pi / 2, 0, 0), 16)
    return g

def idler(name, parent, loc, side, pm, dark):
    g = empty(name, loc, parent=parent); r = IDLER[2]
    lathe(name + '_disc', [(r, -0.11), (r, 0.11), (r - 0.04, 0.12), (0.1, 0.06), (0.1, -0.06), (r - 0.04, -0.12)], pm, g, (0, 0, 0))
    for i in range(5):
        a = i * math.tau / 5; cyl(f'{name}_h{i}', 0.05, 0.26, (math.cos(a) * 0.17, 0, math.sin(a) * 0.17), flat('hole', '#141210', 0.9), g, (math.pi / 2, 0, 0), 12, bev=0)
    cyl(name + '_hub', 0.08, 0.3, (0, 0, 0), dark, g, (math.pi / 2, 0, 0), 14)
    return g

def track_path(sag=0.025):
    """Belt around idler, sprocket and the road wheels (convex hull), resampled uniformly. Returns [(x,z,angle)]."""
    th = 0.035
    circles = [(x, WHEEL_Z, WHEEL_R + th) for x in WHEEL_X] + [(SPROCKET[0], SPROCKET[1], SPROCKET[2] + th + 0.03), (IDLER[0], IDLER[1], IDLER[2] + th + 0.03)]
    pts = []
    for cx, cz, r in circles:
        for i in range(180): a = i * math.tau / 180; pts.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
    pts = sorted(set(pts))
    def cross(o, a, b): return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0: lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0: up.pop()
        up.append(p)
    hull = lo[:-1] + up[:-1]
    # sag the top run between wheels
    out = []
    for x, z in hull:
        if z > 0.85 and IDLER[0] - 0.2 > x > SPROCKET[0] + 0.2:
            d = min(abs(x - wx) for wx in WHEEL_X); z -= sag * min(1, (d / 0.42)) ** 2
        out.append((x, z))
    out.append(out[0])
    L = [0]
    for a, b in zip(out, out[1:]): L.append(L[-1] + math.dist(a, b))
    return out, L

def track(name, parent, side, tm, pitch=0.172):
    pts, L = track_path(); total = L[-1]; n = int(total / pitch); pitch = total / n
    # two link meshes: plain + with guide horn
    def link_mesh(horn):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector((v.co.x * pitch * 0.92, v.co.y * TRACK_W, v.co.z * 0.04))
        for k in (-1, 0, 1):  # grousers
            r = bmesh.ops.create_cube(bm, size=1)['verts']
            for v in r: v.co = Vector((v.co.x * 0.035, v.co.y * TRACK_W * 0.96, v.co.z * 0.03 - 0.03)) + Vector((k * 0.05, 0, 0))
        if horn:
            r = bmesh.ops.create_cube(bm, size=1)['verts']
            for v in r: v.co = Vector((v.co.x * 0.1, v.co.y * 0.05, v.co.z * 0.11 + 0.07))
        me = bpy.data.meshes.new(f'link_{horn}'); bm.to_mesh(me); bm.free()
        for p in me.polygons: p.use_smooth = False
        me.materials.append(tm); return me
    meshes = [link_mesh(False), link_mesh(True)]
    g = empty(name, (0, side * TRACK_Y, 0), parent=parent)
    j = 0
    for i in range(n):
        d = i * pitch
        while L[j + 1] < d: j += 1
        a, b = pts[j], pts[j + 1]; t = (d - L[j]) / max(1e-6, L[j + 1] - L[j])
        x, z = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; ang = math.atan2(b[1] - a[1], b[0] - a[0])
        o = bpy.data.objects.new(f'{name}_l{i}', meshes[i % 2]); link(o); o.parent = g
        o.location = (x, 0, z); o.rotation_euler = (0, -ang, 0)
        # links point their grousers outward: flip local z so grouser faces away from the wheel
        o.scale = (1, 1, -1)
    return g

def t34(name='t34', paint_hex='#5b6a3a', number='214', seed=1):
    random.seed(seed)
    pm = paint(f'paint_{paint_hex}', paint_hex, wear=0.7, dirt=0.75, mud=0.6)
    dark = metal('darksteel', '#3b3a37', 0.45, 0.35); rub = rubber(); tm = metal('trackmetal', '#4b4540', 0.6, 0.55)
    root = empty(name)
    H = {'root': root}
    body = empty(name + '_hull', parent=root); H['hull'] = body
    # --- upper hull: side profile (X,Z) extruded across width, intersected with front-view trapezoid
    side_prof = [(-2.97, 0.95), (-2.62, 1.66), (1.78, 1.72), (2.98, 1.02), (2.98, 0.98), (-2.97, 0.88)]
    up = prism(name + '_upper', side_prof, 3.0, (0, 0, 0), pm, None, bev=0)
    front_prof = [(-1.5, 0.86), (1.5, 0.86), (1.5, 1.12), (1.0, 1.73), (-1.0, 1.73), (-1.5, 1.12)]
    cutter = prism(name + '_cut', [(y, z) for y, z in front_prof], 7.0, (0, 0, 0), None, None, (0, 0, math.pi / 2), bev=0)
    _bool(up, cutter); up.parent = body; bevel(up, 0.025, 2, 30)
    low_prof = [(-2.96, 0.95), (-2.62, 0.42), (2.42, 0.42), (2.98, 1.0)]
    low = prism(name + '_lower', low_prof, 1.9, (0, 0, 0), pm, body, bev=0.02)
    # fenders (track guards) with front/rear mud flaps
    for s in (-1, 1):
        box(f'{name}_fender{s}', (5.6, 0.6, 0.03), (0.05, s * 1.24, 1.115), pm, body, bev=0.008)
        box(f'{name}_flap{s}', (0.35, 0.58, 0.03), (2.92, s * 1.24, 1.06), pm, body, (0, -0.5, 0), bev=0.008)
    # weld beads along the glacis/side and roof seams
    bead = metal('weld', '#55503f', 0.7, 0.5)
    for s in (-1, 1):
        for (x0, z0, y0), (x1, z1, y1) in [((1.78, 1.72, 1.0), (2.98, 1.02, 1.42)), ((-2.62, 1.66, 1.0), (1.78, 1.72, 1.0))]:
            p0, p1 = Vector((x0, s * y0, z0)), Vector((x1, s * y1, z1)); mid = (p0 + p1) / 2; d = p1 - p0
            b = cyl(f'{name}_weld', 0.012, d.length, mid, bead, body, n=6, bev=0)
            b.rotation_mode = 'QUATERNION'; b.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d)
    # glacis: driver hatch with two vision blocks, bow MG ball, headlight, tow hooks, spare track links
    gl_ang = math.atan2(1.72 - 1.02, 2.98 - 1.78)
    def on_glacis(u, y):  # u 0..1 from top edge down
        x = 1.78 + u * 1.2; z = 1.72 - u * 0.7; return Vector((x, y, z))
    p = on_glacis(0.32, 0.35); hatch = box(name + '_dhatch', (0.5, 0.62, 0.07), p, pm, body, (0, gl_ang, 0), bev=0.02)
    for k in (-1, 1): box(f'{name}_vis{k}', (0.06, 0.12, 0.05), p + Vector((-0.12, k * 0.17, 0.16)), dark, body, (0, gl_ang, 0), bev=0.008)
    p = on_glacis(0.45, -0.55); sphere(name + '_mgball', 0.1, p, pm, body, (1, 1, 0.9)); cyl(name + '_mg', 0.018, 0.35, p + Vector((0.18, 0, -0.06)), dark, body, (0, math.pi / 2 + 0.25, 0), 8, bev=0)
    p = on_glacis(0.62, 0.95); cyl(name + '_lamp', 0.09, 0.12, p + Vector((0.05, 0, 0.08)), dark, body, (0, math.pi / 2, 0), 16)
    cyl(name + '_lens', 0.07, 0.02, p + Vector((0.12, 0, 0.08)), glass('lamp', '#c8c4a0'), body, (0, math.pi / 2, 0), 16, bev=0)
    for s in (-1, 1):
        cyl(f'{name}_hook{s}', 0.045, 0.12, (3.0, s * 0.8, 0.82), dark, body, (math.pi / 2, 0, 0), 12)
    for k in range(3):
        p = on_glacis(0.75, -0.25 + k * 0.0) + Vector((0, 0, 0))
    # spare track links on the glacis (3 links)
    for k in range(3):
        p = on_glacis(0.78, 0.0) + Vector((0.0, -0.55 + k * 0.0, 0)); o = box(f'{name}_spare{k}', (0.17, 0.55, 0.05), on_glacis(0.7 + k * 0.1, -0.2) + Vector((0.02, 0, 0.03)), tm, body, (0, gl_ang, 0), bev=0.006)
    # grab rails on hull sides
    for s in (-1, 1):
        for x in (-1.6, -0.4, 0.8):
            r = cyl(f'{name}_rail{s}{x}', 0.014, 0.42, (x, s * 1.28, 1.42), dark, body, (0, math.pi / 2, 0), 8, bev=0)
            r.rotation_euler = (s * 0.7, math.pi / 2, 0)
    # engine deck: louvre grille, access hatch, radiator grilles, rear plate exhausts + external fuel tanks
    deck = empty(name + '_deck', (-1.55, 0, 1.69), parent=body); H['deck'] = deck
    box(name + '_deckplate', (1.9, 1.7, 0.05), (0, 0, 0.0), pm, deck, bev=0.01)
    box(name + '_eng_hatch', (0.7, 0.85, 0.06), (0.15, 0, 0.045), pm, deck, bev=0.015)
    for s in (-1, 1):
        for i in range(9):
            box(f'{name}_louv{s}{i}', (0.06, 0.38, 0.025), (-0.55 + i * 0.13, s * 0.62, 0.05), dark, deck, (0, 0.5, 0), bev=0.004)
    for i in range(7):
        box(f'{name}_grill{i}', (0.05, 1.3, 0.03), (-0.85 + 0.0, 0, 0.03), dark, deck, bev=0.004).location.x = -0.85 + i * 0.02
    rp = Vector((-2.8, 0, 1.3)); rang = math.atan2(1.66 - 0.95, -2.62 + 2.97)
    for s in (-1, 1):
        cyl(f'{name}_exh{s}', 0.07, 0.25, (-2.86, s * 0.48, 1.1), dark, body, (0, math.pi / 2 - 0.3, 0), 14)
        box(f'{name}_exhguard{s}', (0.12, 0.26, 0.22), (-2.88, s * 0.48, 1.12), pm, body, (0, -rang + math.pi / 2, 0), bev=0.02)
        cyl(f'{name}_fuel{s}', 0.2, 0.62, (-2.2, s * 1.33, 1.42), pm, body, (0, math.pi / 2, 0), 20)
        for x in (-2.4, -2.0): cyl(f'{name}_band{s}{x}', 0.205, 0.03, (x, s * 1.33, 1.42), dark, body, (0, math.pi / 2, 0), 20, bev=0)
    # toolbox on the left fender, tow cable coiled on the right side
    box(name + '_toolbox', (0.7, 0.3, 0.25), (0.2, 1.33, 1.26), pm, body, bev=0.015)
    for i in range(4):
        t = bpy.data.curves.new('cable', 'CURVE'); t.dimensions = '3D'; t.bevel_depth = 0.015
        sp = t.splines.new('POLY'); sp.points.add(1); sp.points[0].co = (-1.2, -1.3, 1.25 + i * 0.03, 1); sp.points[1].co = (0.9, -1.3, 1.25 + i * 0.03, 1)
        co = bpy.data.objects.new('cable', t); link(co); co.parent = body; t.materials.append(dark)
    # --- running gear
    gear = empty(name + '_gear', parent=root); H['gear'] = gear; H['wheels'] = []
    for s in (-1, 1):
        for i, x in enumerate(WHEEL_X):
            w = road_wheel(f'{name}_rw{s}{i}', gear, (x, s * TRACK_Y, WHEEL_Z), s, pm, rub, dark); H['wheels'].append(w)
            # swing arm stub
            box(f'{name}_arm{s}{i}', (0.32, 0.08, 0.08), (x + 0.12, s * 0.98, WHEEL_Z + 0.08), dark, gear, (0, 0.35, 0), bev=0.01)
        sprocket(f'{name}_spr{s}', gear, (SPROCKET[0], s * TRACK_Y, SPROCKET[1]), s, pm, dark)
        idler(f'{name}_idl{s}', gear, (IDLER[0], s * TRACK_Y, IDLER[1]), s, pm, dark)
    H['tracks'] = [track(f'{name}_trk{s}', root, s, tm) for s in (-1, 1)]
    # --- turret (1942 hexagonal) on its ring, 76 mm F-34 gun
    tur = empty(name + '_turret', (0.72, 0, 1.73), parent=root); H['turret'] = tur
    plan_lo = [(1.02, 0.55), (0.55, 0.98), (-0.75, 0.98), (-1.0, 0.6), (-1.0, -0.6), (-0.75, -0.98), (0.55, -0.98), (1.02, -0.55)]
    plan_hi = [(0.78, 0.42), (0.38, 0.72), (-0.62, 0.72), (-0.82, 0.46), (-0.82, -0.46), (-0.62, -0.72), (0.38, -0.72), (0.78, -0.42)]
    bm = bmesh.new(); r0 = [bm.verts.new((x, y, 0.0)) for x, y in plan_lo]; r1 = [bm.verts.new((x, y, 0.72)) for x, y in plan_hi]
    for i in range(8): bm.faces.new((r0[i], r0[(i + 1) % 8], r1[(i + 1) % 8], r1[i]))
    bm.faces.new(list(reversed(r0))); bm.faces.new(r1); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    tb = obj_from_bm(name + '_turret_body', bm, pm, tur); bevel(tb, 0.035, 3, 25)
    cyl(name + '_ring', 0.98, 0.08, (0, 0, -0.02), dark, tur, n=40)
    for i in range(24):
        a = i * math.tau / 24; cyl(f'{name}_rv{i}', 0.018, 0.02, (math.cos(a) * 0.99, math.sin(a) * 0.99, 0.02), dark, tur, n=6, bev=0)
    # twin round hatches ("Mickey Mouse ears") with hinges and handles
    for s in (-1, 1):
        cyl(f'{name}_hatch{s}', 0.26, 0.06, (-0.18, s * 0.33, 0.75), pm, tur, n=32)
        cyl(f'{name}_hatchring{s}', 0.28, 0.03, (-0.18, s * 0.33, 0.725), dark, tur, n=32)
        box(f'{name}_hinge{s}', (0.12, 0.05, 0.05), (-0.18, s * 0.6, 0.77), dark, tur, bev=0.008)
        cyl(f'{name}_vent{s}', 0.07, 0.05, (0.35, 0, 0.75), dark, tur, n=16)
        box(f'{name}_peri{s}', (0.1, 0.07, 0.1), (0.15, s * 0.6, 0.6), dark, tur, (0, 0, s * 0.6), bev=0.01)
        # turret lifting hooks and side vision ports
        box(f'{name}_hookt{s}', (0.06, 0.04, 0.12), (0.55, s * 0.68, 0.7), dark, tur, bev=0.008)
        cyl(f'{name}_port{s}', 0.045, 0.06, (-0.1, s * 0.92, 0.3), dark, tur, (math.pi / 2, 0, 0), 12)
    gun = empty(name + '_gun', (1.0, 0, 0.36), parent=tur); H['gun'] = gun
    cyl(name + '_mantlet', 0.24, 0.78, (0.0, 0, 0), pm, gun, (math.pi / 2, 0, 0), 32, bev=0.04); box(name + '_mantlet_b', (0.2, 0.7, 0.36), (-0.1, 0, 0), pm, gun, bev=0.04)
    cyl(name + '_sleeve', 0.11, 0.55, (0.45, 0, 0), pm, gun, (0, math.pi / 2, 0), 24)
    cyl(name + '_barrel', 0.058, 2.75, (1.9, 0, 0), dark, gun, (0, math.pi / 2, 0), 24, bev=0.004)
    cyl(name + '_muzzle', 0.066, 0.14, (3.22, 0, 0), dark, gun, (0, math.pi / 2, 0), 24)
    cyl(name + '_coax', 0.02, 0.2, (0.25, 0.22, 0.05), dark, gun, (0, math.pi / 2, 0), 8, bev=0)
    # markings: white number and red star with white outline on both turret sides
    for s in (-1, 1):
        rot = (math.pi / 2 - s * 0.36, 0, 0 if s > 0 else math.pi)
        decal_text(f'{name}_num{s}', number, 0.26, (-0.2, s * 0.85, 0.36), (math.pi / 2, 0, math.pi if s > 0 else 0), tur)
        st = star(f'{name}_star{s}', 0.14, (0.38, s * 0.84, 0.36), (math.pi / 2, 0, 0 if s > 0 else math.pi), tur)
    # decals need tilting to follow the 25deg turret wall
    for o in tur.children:
        if o.name.startswith((name + '_num', name + '_star')):
            s = 1 if o.location.y > 0 else -1; o.rotation_euler.x += -s * 0.38; o.location.y += s * 0.035
    return H

def explode(H, k=1.0):
    """Disassembled yard state: turret lifted off and set aside, deck off, tracks off, wheels removed."""
    pass

def detach(o):
    """Re-parent to world keeping the current world transform (for moving parts off a vehicle)."""
    bpy.context.view_layer.update(); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw; return o

def straight_track(name, n, loc, rot_z=0.0, parent=None):
    """A flat run of track links lying on the ground (track removed from a tank)."""
    tm = metal('trackmetal', '#4b4540', 0.6, 0.55); g = empty(name, loc, (0, 0, rot_z), parent)
    pitch = 0.172
    for i in range(n):
        b = box(f'{name}_{i}', (pitch * 0.92, TRACK_W, 0.04), (i * pitch, 0, 0.03), tm, g, bev=0.006)
        for k in (-1, 1): box(f'{name}_{i}g{k}', (0.035, TRACK_W * 0.96, 0.03), (i * pitch + k * 0.05, 0, 0.005), tm, g, bev=0)
        if i % 2: box(f'{name}_{i}h', (0.1, 0.05, 0.11), (i * pitch, 0, 0.1), tm, g, bev=0.006)
    return g

def loose_wheel(name, parent, loc, pm_hex='#4f5a33'):
    pm = paint(f'paint_{pm_hex}', pm_hex, wear=0.7, dirt=0.75, mud=0.6)
    return road_wheel(name, parent, loc, 1, pm, rubber(), metal('darksteel', '#3b3a37', 0.45, 0.35))
