# Stylized cartoon cast for the Tiger vs Tractor film (original design, our own code).
# Look: big round head with a drawn-on but sculpted 3D face, ink outlines (Freestyle, INK collection),
# soft "toon" shading (diffuse + self-lit mix so shadows stay colourful), compact body ~3.3 heads tall.
# Rig: a hierarchy of pivot empties (joints); every part is rigid-parented, so posing is just rotations.
# Character faces -Y. Joint rotation convention: arm/leg +X swings BACK, -X swings forward.
import bpy, bmesh, math
from mathutils import Vector, Euler, Matrix
from core import *
from core import _M, _nodes, _noise, _ramp

INK = '#1b1512'

def ink_coll():
    return coll('INK')

def toon(name, color, k=0.42, rough=0.85, bump=0.0, bscale=30, sheen=0.0):
    """Soft toon material: mix of diffuse-ish principled and flat emission of the same colour."""
    key = ('toon', name)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    em = nt.nodes.new('ShaderNodeEmission'); mx = nt.nodes.new('ShaderNodeMixShader')
    c = rgb(color); bs.inputs['Base Color'].default_value = c; bs.inputs['Roughness'].default_value = rough
    try: bs.inputs['Specular IOR Level'].default_value = 0.25
    except Exception: pass
    if sheen:
        try: bs.inputs['Sheen Weight'].default_value = sheen
        except Exception: pass
    em.inputs['Color'].default_value = c; em.inputs['Strength'].default_value = 0.55
    mx.inputs['Fac'].default_value = k
    nt.links.new(bs.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    if bump:
        nz = _noise(nt, bscale, 4, 0.6); b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump
        nt.links.new(nz.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs[0], bs.inputs['Normal'])
    _M[key] = m; return m

def flat_ink(name='ink', color=INK):
    key = ('ink', name, color)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = rgb(color); em.inputs['Strength'].default_value = 1.0
    nt.links.new(em.outputs[0], out.inputs['Surface']); _M[key] = m; return m

def quilt(name, color):
    key = ('tquilt', name)
    if key in _M: return _M[key]
    m = toon(name + '_base', color, k=0.38, sheen=0.3); m = m.copy(); m.name = name; nt = m.node_tree
    bs = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'
    wv.wave_profile = 'SIN'; wv.inputs['Scale'].default_value = 9; nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.9
    nt.links.new(wv.outputs['Fac'], b.inputs['Height']); nt.links.new(b.outputs[0], bs.inputs['Normal'])
    _M[key] = m; return m

# ------------------------------------------------------------------ geometry helpers
def lathe(name, prof, mat, parent, loc=(0, 0, 0), n=40, sy=1.0, smooth=True, close=True):
    """Revolve [(r, z)] around Z; sy squashes depth (front/back)."""
    bm = bmesh.new(); rings = []
    for r, z in prof:
        ring = [bm.verts.new((r * math.cos(2 * math.pi * i / n), r * sy * math.sin(2 * math.pi * i / n), z)) for i in range(n)]
        rings.append(ring)
    for a, b in zip(rings, rings[1:]):
        for i in range(n):
            j = (i + 1) % n
            try: bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError: pass
    if close:
        for ring, rev in ((rings[0], True), (rings[-1], False)):
            if ring[0].co.xy.length > 1e-4:
                try: bm.faces.new(ring[::-1] if rev else ring)
                except ValueError: pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, mat, parent, loc, smooth=smooth)

def tube(name, a, b, r1, r2, mat, parent, n=20):
    """Tapered capsule from a to b (local to parent)."""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    o = lathe(name, [(0.0001, -r1), (r1 * 0.7, -r1 * 0.7), (r1, 0), (r2, L), (r2 * 0.7, L + r2 * 0.7), (0.0001, L + r2)], mat, parent, n=n)
    o.location = a; o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); return o

def ball(name, r, loc, mat, parent, scale=(1, 1, 1), seg=32):
    o = sphere(name, r, loc, mat, parent, scale, seg)
    for p in o.data.polygons: p.use_smooth = True
    return o

def face_disc(name, head, center_dir, rx, rz, mat, parent, n=40, offset=0.004, rot=0.0, cut=None):
    """A flat ellipse 'drawn' on the head sphere: built in front of the head, then shrink-wrapped onto it.
    cut: (y_min) keeps only part above a line (for eyelids) in local disc coords."""
    bm = bmesh.new(); c = bm.verts.new((0, 0, 0)); ring = []
    for i in range(n):
        t = 2 * math.pi * i / n; x, z = rx * math.cos(t), rz * math.sin(t)
        if cut is not None and z < cut: z = cut
        xr, zr = x * math.cos(rot) - z * math.sin(rot), x * math.sin(rot) + z * math.cos(rot)
        ring.append(bm.verts.new((xr, 0, zr)))
    for i in range(n): bm.faces.new((c, ring[i], ring[(i + 1) % n]))
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=2, use_grid_fill=True)
    o = obj_from_bm(name, bm, mat, parent); _onto(o, head, center_dir, offset); return o

def face_poly(name, head, center_dir, pts, mat, parent, offset=0.004):
    """Arbitrary 2D outline (x, z) 'drawn' on the head."""
    bm = bmesh.new(); vs = [bm.verts.new((x, 0, z)) for x, z in pts]; f = bm.faces.new(vs)
    bmesh.ops.triangulate(bm, faces=[f]); bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=3, use_grid_fill=True)
    o = obj_from_bm(name, bm, mat, parent); _onto(o, head, center_dir, offset); return o

def _onto(o, head, center_dir, offset):
    # place disc tangent to the head at direction center_dir (head-local), then shrinkwrap with offset
    d = Vector(center_dir).normalized(); R = head['r']
    o.location = Vector(head['c']) + d * (R + 0.05)
    o.rotation_euler = (-d).to_track_quat('Y', 'Z').to_euler()
    m = o.modifiers.new('wrap', 'SHRINKWRAP'); m.target = head['obj']; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.offset = offset
    m.wrap_mode = 'OUTSIDE_SURFACE'
    for p in o.data.polygons: p.use_smooth = True

def sdir(yaw_deg, pitch_deg):
    """Direction on the head: yaw 0 = straight forward (-Y); +yaw to character's left (+X); +pitch up."""
    y, p = math.radians(yaw_deg), math.radians(pitch_deg)
    return (math.sin(y) * math.cos(p), -math.cos(y) * math.cos(p), math.sin(p))


def sweep(name, pts, radii, mat, parent, normals=None, n=14, flat=1.0, loc=(0, 0, 0)):
    """Tube swept along pts (local to parent) with per-point radius; flat<1 squashes along 'normals'."""
    P = [Vector(p) for p in pts]; bm = bmesh.new(); rings = []
    for i, p in enumerate(P):
        t = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized()
        u = Vector(normals[i]).normalized() if normals else Vector((0, 0, 1))
        sd = t.cross(u).normalized(); u2 = sd.cross(t).normalized(); r = radii[i]
        rings.append([bm.verts.new(p + r * (math.cos(2 * math.pi * k / n) * sd + flat * math.sin(2 * math.pi * k / n) * u2)) for k in range(n)])
    for a, b in zip(rings, rings[1:]):
        for k in range(n): bm.faces.new((a[k], a[(k + 1) % n], b[(k + 1) % n], b[k]))
    for ring, end, rev in ((rings[0], P[0] - (P[1] - P[0]).normalized() * radii[0] * 0.6, True), (rings[-1], P[-1] + (P[-1] - P[-2]).normalized() * radii[-1] * 0.6, False)):
        c = bm.verts.new(end)
        for k in range(n):
            f = (c, ring[(k + 1) % n], ring[k]) if rev else (c, ring[k], ring[(k + 1) % n])
            bm.faces.new(f)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mat, parent, loc, smooth=True); return o

def partial_ball(name, r, center, keep, mat, parent, seg=48, scale=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not keep(v.co)], context='VERTS')
    o = obj_from_bm(name, bm, mat, parent, center, smooth=True); return o

def ellipse_cap(name, R, center, ax, cz, az, mat, parent, ys=1.0, rings=14, seg=96):
    """Hair patch on the back of a sphere whose rim is a smooth ellipse (x/ax)^2+((z-cz)/az)^2=1 (no grid stair-steps)."""
    bm = bmesh.new(); grid = []
    for i in range(1, rings + 1):
        r = i / rings; row = []
        for j in range(seg):
            a = 2 * math.pi * j / seg; x = ax * r * math.cos(a); z = cz + az * r * math.sin(a)
            row.append(bm.verts.new((x, math.sqrt(max(R * R - x * x - z * z, 1e-6)) * ys, z)))
        grid.append(row)
    c = bm.verts.new((0, math.sqrt(R * R - cz * cz) * ys, cz))
    for j in range(seg): bm.faces.new((c, grid[0][(j + 1) % seg], grid[0][j]))
    for i in range(rings - 1):
        for j in range(seg):
            k = (j + 1) % seg; bm.faces.new((grid[i][j], grid[i][k], grid[i + 1][k], grid[i + 1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return obj_from_bm(name, bm, mat, parent, center, smooth=True)

def surf(H, yaw, pitch, lift=0.0):
    d = Vector(sdir(yaw, pitch)); return Vector(H['c']) + d * (H['r'] + lift), d

def pivot_on(name, H, yaw, pitch, depth, parent):
    """Empty inside/on the head whose local -Y points out of the face at (yaw, pitch)."""
    p, d = surf(H, yaw, pitch, -depth)
    e = empty(name, p, (0, 0, 0), parent); e.rotation_euler = (-d).to_track_quat('Y', 'Z').to_euler(); return e

# ------------------------------------------------------------------ the engineer (Pyotr "Petya" Zaitsev, our own design)
SKIN, BLUSH, NOSE = '#ffcfa8', '#eea79a', '#e58f7c'
JACKET, TROUSER, BOOT, FUR, CAP, SCARF = '#3f6470', '#33384a', '#3b2a20', '#7a5638', '#5d6b48', '#e2b23c'

def engineer(name='petya', loc=(0, 0, 0), rot_z=0.0):
    C = ink_coll(); before = set(bpy.data.objects)
    skin = toon('skin', SKIN, k=0.62); blush = toon('blush', BLUSH, k=0.55); nose_m = toon('nose', NOSE, k=0.45)
    ink = flat_ink(); white = toon('eyewhite', '#fbf8f2', k=0.7, rough=0.3)
    jacket = quilt('jacket', JACKET); trous = toon('trousers', TROUSER, k=0.35); boot = toon('boots', BOOT, k=0.3, rough=0.45)
    fur = toon('fur', FUR, k=0.35, bump=0.8, bscale=60, sheen=0.6); capm = toon('hatcloth', CAP, k=0.38)
    red = toon('star', '#c8322a', k=0.5, rough=0.35); brass = toon('brass', '#d6a54a', k=0.35, rough=0.25)
    scarf = toon('scarf', SCARF, k=0.45); belt = toon('belt', '#5a3a22', k=0.3, rough=0.5); hair = toon('hair', '#4a3326', k=0.35)
    teeth = toon('teeth', '#fffaf0', k=0.75); mouth_in = toon('mouth', '#6e2a26', k=0.6); tongue = toon('tongue', '#d86a62', k=0.55)

    root = empty(name, loc, (0, 0, rot_z))
    J = {}
    def joint(n, p, parent): J[n] = empty(f'{name}.{n}', p, (0, 0, 0), parent); return J[n]
    hips = joint('hips', (0, 0, 0.74), root)
    spine = joint('spine', (0, 0, 0.12), hips)
    neck = joint('neck', (0, 0, 0.52), spine)          # world z ~1.38
    head = joint('head', (0, 0, 0.02), neck)
    for s, sx in (('L', 1), ('R', -1)):
        sh = joint('shoulder.' + s, (sx * 0.235, 0, 0.4), spine)
        el = joint('elbow.' + s, (0, 0, -0.29), sh)
        wr = joint('wrist.' + s, (0, 0, -0.27), el)
        hp = joint('hip.' + s, (sx * 0.095, 0, 0.0), hips)
        kn = joint('knee.' + s, (0, 0, -0.34), hp)
        an = joint('ankle.' + s, (0, 0, -0.32), kn)

    # ---- torso: quilted jacket (lathe), collar scarf, belt, buttons, pockets
    lathe('jacket', [(0.0, -0.22), (0.205, -0.21), (0.215, -0.12), (0.215, 0.0), (0.245, 0.2), (0.25, 0.33), (0.215, 0.43), (0.12, 0.5), (0.0, 0.51)],
          jacket, spine, sy=0.8)
    lathe('pelvis', [(0.0, -0.06), (0.18, -0.05), (0.2, 0.05), (0.19, 0.12)], trous, hips, sy=0.8)
    lathe('scarf', [(0.1, 0.43), (0.165, 0.45), (0.17, 0.5), (0.13, 0.54), (0.09, 0.535)], scarf, spine, sy=0.85)
    cyl('belt', 0.232, 0.06, (0, 0, -0.05), belt, spine, n=48, bev=0.008).scale = (1, 0.8, 1)
    box('buckle', (0.07, 0.02, 0.05), (0, -0.19, -0.05), brass, spine, bev=0.006)
    for i, z in enumerate((0.05, 0.16, 0.27)):
        cyl(f'btn{i}', 0.016, 0.012, (0, -0.195 - 0.004 * i, z), toon('btn', '#2b2a28', k=0.3), spine, rot=(math.pi / 2, 0, 0), n=16, bev=0.003)
    for s in (1, -1):
        p = box(f'pocket{s}', (0.1, 0.02, 0.09), (s * 0.12, -0.18, 0.04), jacket, spine, bev=0.01); p.rotation_euler = (0, 0, s * 0.35)
    # tool: rag in pocket, pencil
    box('rag', (0.05, 0.02, 0.06), (0.13, -0.2, 0.11), toon('rag', '#c9452f', k=0.45), spine, rot=(0, 0.3, 0.4), bev=0.012)

    # ---- head
    HR = 0.3; hc = (0, 0, 0.27)
    hd = ball('head', HR, hc, skin, head, scale=(1.0, 0.95, 1.0), seg=64)
    H = {'obj': hd, 'c': hc, 'r': HR * 0.97}
    ball('ear.L', 0.07, (HR * 0.96, 0.02, 0.25), skin, head, scale=(0.45, 0.9, 1.0))
    ball('ear.R', 0.07, (-HR * 0.96, 0.02, 0.25), skin, head, scale=(0.45, 0.9, 1.0))
    # nose: soft bulb, the face's 3D anchor
    ball('nose', 0.058, (0, -HR * 0.985, 0.255), nose_m, head, scale=(1.0, 0.85, 0.9))
    # eyes: large whites, pupils, glints, eyelids (separate objects so we can blink / emote)
    eyes = {}; brows = {}
    RE = 0.068
    for s, yaw in (('L', 19), ('R', -19)):
        pv = pivot_on('eye.' + s, H, yaw, 6, RE - 0.03, head)            # eyeball centre, local -Y = gaze out
        eb = ball('eyeball.' + s, RE, (0, 0, 0), white, pv, scale=(0.9, 1.0, 1.18))
        gz = empty(f'{name}.gaze.' + s, (0, 0, 0), (0, 0, 0), pv)
        pu = ball('pupil.' + s, 0.026, (0, -RE * 0.94, -0.004), ink, gz, scale=(0.95, 0.42, 1.15))
        gl = ball('glint.' + s, 0.0095, (0.011 if s == 'L' else 0.006, -RE * 1.02, 0.012), toon('glintw', '#ffffff', k=0.9), gz)
        lidp = empty(f'{name}.lid.' + s, (0, 0, 0), (0, 0, 0), pv)
        partial_ball('lid.' + s, RE * 1.08, (0, 0, 0), lambda v: v.z > RE * 1.08 * 1.18 * 0.15, skin, lidp, scale=(0.92, 1.0, 1.18))
        eyes[s] = (pv, gz, lidp, eb)
    # brows: sculpted 3D hair tufts, on pivots so they can rise / tilt for expressions
    for s, sx in (('L', 1), ('R', -1)):
        bp_, d_ = surf(H, sx * 19, 26, 0.0)
        bpv = empty(f'{name}.brow.' + s, bp_, (0, 0, 0), head)
        pts, nrm, rad = [], [], []
        for i in range(9):
            u = i / 8; yaw = sx * (6 + 26 * u); pitch = 24.0 + 4.0 * math.sin(math.pi * (0.15 + 0.85 * u)) - 2.0 * u
            p_, d2 = surf(H, yaw, pitch, 0.012); pts.append(p_ - bp_); nrm.append(d2); rad.append(0.017 + 0.011 * math.sin(math.pi * (0.2 + 0.7 * u)) - 0.008 * u)
        sweep('brow.' + s, pts, rad, hair, bpv, nrm, flat=0.6)
        brows[s] = bpv
    # cheeks: soft 3D apples (blushed), ears with inner bowl, chin
    for s, yaw in (('L', 33), ('R', -33)):
        p_, d_ = surf(H, yaw, -9, -0.035); ball('cheek.' + s, 0.062, p_, blush, head, scale=(1.0, 0.8, 0.75))
    for s, sx in (('L', 1), ('R', -1)):
        ball('ear_in.' + s, 0.045, (sx * (HR * 0.96 + 0.018), 0.005, 0.25), toon('earin', '#e7a08c', k=0.5), head, scale=(0.3, 0.7, 0.8))
    p_, d_ = surf(H, 0, -44, -0.05); ball('chin', 0.075, p_, skin, head, scale=(1.3, 0.8, 0.8))
    # moustache: two sculpted bushy sweeps from under the nose, curling out
    moust = toon('moustache', '#5a3a26', k=0.35)
    for s, sx in (('L', 1), ('R', -1)):
        pts, nrm, rad = [], [], []
        for i in range(10):
            u = i / 9; yaw = sx * (1.5 + 27 * u); pitch = -9.5 - 6 * math.sin(math.pi * u * 0.9) + 6 * u ** 3
            p_, d2 = surf(H, yaw, pitch, 0.02 + 0.012 * math.sin(math.pi * u)); pts.append(p_); nrm.append(d2)
            rad.append(0.02 + 0.016 * math.sin(math.pi * (0.1 + 0.8 * u)) - 0.01 * u)
        sweep('moustache.' + s, pts, rad, moust, head, nrm, flat=0.75)
    # back of the head: short hair at the nape (so side and back views read as a real head)
    ellipse_cap('nape', HR * 1.012 * 0.95 / 0.95, hc, 0.25, 0.06, 0.17, hair, head, ys=0.95)
    # mouths: grin (open, teeth) and talk/oh variants, switch with set_mouth()
    mouths = {}
    grin = [(0.085 * math.cos(math.pi * (1 + i / 20)), 0.05 * math.sin(math.pi * (1 + i / 20))) for i in range(21)]
    mouths['grin'] = [face_poly('mouth.grin', H, sdir(0, -30), grin, mouth_in, head, offset=0.008),
                      face_poly('teeth.grin', H, sdir(0, -27.4), [(-0.07, 0.0), (0.07, 0.0), (0.06, -0.016), (-0.06, -0.016)], teeth, head, offset=0.011),
                      face_disc('tongue.grin', H, sdir(0, -35.5), 0.035, 0.014, tongue, head, offset=0.011)]
    mouths['oh'] = [face_disc('mouth.oh', H, sdir(0, -30), 0.035, 0.045, mouth_in, head, offset=0.008)]
    mouths['smile'] = [face_poly('mouth.smile', H, sdir(0, -30), [(-0.07, 0.012), (-0.03, -0.012), (0.03, -0.012), (0.07, 0.012), (0.065, 0.0), (0.03, -0.024), (-0.03, -0.024), (-0.065, 0.0)], ink, head, offset=0.008)]
    # ushanka: fur band + cloth crown + tied-up flaps + red star
    lathe('hat_crown', [(0.0, 0.685), (0.12, 0.675), (0.22, 0.635), (0.27, 0.575), (0.278, 0.535), (0.268, 0.505)], capm, head, n=48)
    lathe('hat_band', [(0.25, 0.425), (0.3, 0.427), (0.32, 0.465), (0.31, 0.51), (0.285, 0.525)], fur, head, n=48)
    for s in (1, -1):
        f = lathe(f'hat_flap{s}', [(0.0, -0.02), (0.1, -0.016), (0.115, 0.0), (0.095, 0.022), (0.0, 0.028)], fur, head, n=28)
        f.location = (s * 0.13, 0.03, 0.635); f.rotation_euler = (0, s * 0.5, 0); f.scale = (0.85, 1.15, 0.8)
    tie = tube('hat_tie', (-0.05, 0.03, 0.675), (0.05, 0.03, 0.675), 0.012, 0.012, toon('tie', '#3a2a1e', k=0.3), head)
    _star(head, red, brass)
    # hair tufts at temples
    # V5.1: one sculpted sideburn per side (3 loose balls read as a second 'eye' in profile)
    for s in (1, -1):
        pts, nrm, rad = [], [], []
        for i in range(8):
            u = i / 7; yaw = s * (84 - 5 * u); pitch = 40 - 28 * u
            p_, d2 = surf(H, yaw, pitch, 0.006); pts.append(p_); nrm.append(d2); rad.append(0.046 - 0.014 * u)
        sweep(f'sideburn{s}', pts, rad, hair, head, nrm, flat=0.35)

    # ---- arms (sleeves quilted) and mitten-ish hands with thumb
    for s, sx in (('L', 1), ('R', -1)):
        tube('upper_arm.' + s, (0, 0, 0), (0, 0, -0.29), 0.068, 0.058, jacket, J['shoulder.' + s])
        ball('shoulder_cap.' + s, 0.075, (0, 0, 0), jacket, J['shoulder.' + s])
        tube('forearm.' + s, (0, 0, 0), (0, 0, -0.24), 0.056, 0.05, jacket, J['elbow.' + s])
        lathe('cuff.' + s, [(0.056, -0.27), (0.062, -0.265), (0.062, -0.22), (0.052, -0.21)], jacket, J['elbow.' + s], n=24)
        hd_ = ball('hand.' + s, 0.06, (0, -0.01, -0.07), skin, J['wrist.' + s], scale=(0.9, 0.78, 1.15))
        th = tube('thumb.' + s, (sx * -0.035, -0.03, -0.04), (sx * -0.05, -0.06, -0.08), 0.022, 0.02, skin, J['wrist.' + s])
        ball('mitt.' + s, 0.05, (0, -0.02, -0.12), skin, J['wrist.' + s], scale=(0.95, 0.8, 1.0))
    # ---- legs and chunky boots
    for s in ('L', 'R'):
        tube('thigh.' + s, (0, 0, 0), (0, 0, -0.34), 0.085, 0.07, trous, J['hip.' + s])
        tube('shin.' + s, (0, 0, 0), (0, 0, -0.26), 0.07, 0.072, trous, J['knee.' + s])
        lathe('boot_top.' + s, [(0.08, -0.3), (0.086, -0.2), (0.08, -0.12), (0.074, -0.1)], boot, J['knee.' + s], n=24)
        b = lathe('boot.' + s, [(0.0, -0.1), (0.09, -0.095), (0.1, -0.06), (0.095, 0.0), (0.075, 0.03), (0.0, 0.035)], boot, J['ankle.' + s], sy=1.0, n=28)
        b.location = (0, -0.05, -0.0); b.scale = (0.85, 1.45, 1.0)
        box('sole.' + s, (0.17, 0.27, 0.03), (0, -0.05, -0.1), toon('sole', '#221812', k=0.2), J['ankle.' + s], bev=0.012)

    # everything new goes into the INK collection (outlined by Freestyle)
    for o in set(bpy.data.objects) - before:
        for c in list(o.users_collection): c.objects.unlink(o)
        C.objects.link(o)
    R = {'root': root, 'J': J, 'eyes': eyes, 'mouths': mouths, 'brows': brows}
    set_mouth(R, 'grin'); blink(R, 0); gaze(R, 0, 0); return R

def _star(head, red, brass):
    bm = bmesh.new(); pts = []
    for i in range(10):
        r = 0.05 if i % 2 == 0 else 0.02; t = math.pi / 2 + i * math.pi / 5
        pts.append(bm.verts.new((r * math.cos(t), 0, r * math.sin(t))))
    f = bm.faces.new(pts); r_ = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in r_['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y -= 0.012
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm('hat_star', bm, red, head, (0, -0.323, 0.475)); o.rotation_euler = (-0.12, 0, 0)
    return o

def set_mouth(R, which):
    for k, objs in R['mouths'].items():
        for o in objs: o.hide_render = o.hide_viewport = (k != which)

LID = {0: -48, 1: 5, 2: 62}   # lid rotation (deg): open, sleepy/half, closed
def blink(R, k, side=None):
    """k: 0 open, 1 half, 2 closed; or a float angle in degrees. side 'L'/'R' for a wink."""
    ang = LID[k] if isinstance(k, int) else k
    for s, (pv, gz, lidp, eb) in R['eyes'].items():
        if side and s != side: continue
        lidp.rotation_euler = (math.radians(ang), 0, 0)

EYE_OFF = float(__import__('os').environ.get('EYE_OFF', 5))
def gaze(R, yaw=0.0, pitch=0.0):
    """Look direction relative to the face (deg): +yaw toward the character's left."""
    for s, (pv, gz, lidp, eb) in R['eyes'].items():
        off = EYE_OFF if s == 'L' else -EYE_OFF
        gz.rotation_euler = (math.radians(pitch), 0, math.radians(-yaw + off))

def brow(R, raise_=0.0, tilt=0.0):
    """raise_ in metres (+ up), tilt deg (+ = inner ends up / worried, - = angry)."""
    for s, bp in R['brows'].items():
        sx = 1 if s == 'L' else -1
        if 'z0' not in bp: bp['z0'] = bp.location.z
        bp.location.z = bp['z0'] + raise_; bp.rotation_euler = (0, math.radians(-tilt * sx), 0)

POSES = {  # joint: (x, y, z) degrees
    'stand': {},
    'wrench_down': {'shoulder.R': (-12, 0, -8), 'elbow.R': (-35, 0, 0), 'wrist.R': (0, 0, 0),
                    'shoulder.L': (-10, 0, 14), 'elbow.L': (-50, 0, 0), 'head': (2, 0, -6), 'hip.L': (0, 0, 6), 'hip.R': (0, 0, -6)},
    'wrench_shoulder': {'shoulder.R': (-35, 0, -25), 'elbow.R': (-115, 0, 0), 'wrist.R': (0, 0, 0),
                        'shoulder.L': (8, 0, 12), 'elbow.L': (-20, 0, 0), 'head': (4, 0, 8), 'hips': (0, 0, 0)},
    'proud_point': {'shoulder.R': (-35, 0, -25), 'elbow.R': (-115, 0, 0),
                    'shoulder.L': (-75, 0, 25), 'elbow.L': (-15, 0, 0), 'head': (-4, 0, 18), 'spine': (-3, 0, 6)},
    'hand_on_hip': {'shoulder.L': (5, 10, 35), 'elbow.L': (-80, 0, -60)},
    'shoulder_wrench': {'shoulder.R': (-25, 0, -12), 'elbow.R': (-145, 0, 8), 'wrist.R': (0, 0, 0),
                        'shoulder.L': (0, -20, 38), 'elbow.L': (-35, 0, -70), 'wrist.L': (0, 0, 0),
                        'spine': (-3, 4, 0), 'head': (-4, -6, 10), 'hip.L': (0, 0, 8), 'hip.R': (2, 0, -10), 'knee.R': (-4, 0, 0)},
    'wave_hello': {'shoulder.R': (-12, 0, -8), 'elbow.R': (-35, 0, 0),
                   'shoulder.L': (-15, -125, 0), 'elbow.L': (0, 0, 0), 'spine': (-2, -4, 0), 'head': (-5, 8, 12)},
    'wave_up': {'shoulder.L': (-15, -140, 0), 'elbow.L': (-30, 0, 0), 'wrist.L': (0, 0, -20)},
}

def pose(R, P, blend=None, t=0.0):
    J = R['J']
    for n, j in J.items(): j.rotation_euler = (0, 0, 0)
    keys = set(P) | set(blend or {})
    for n in keys:
        a = Vector(P.get(n, (0, 0, 0))); b = Vector((blend or {}).get(n, P.get(n, (0, 0, 0))))
        v = a.lerp(b, t) if blend else a
        J[n].rotation_euler = Euler([math.radians(x) for x in v])

def wrench(name, parent, loc=(0, 0, 0), rot=(0, 0, 0), C=None):
    """Big cartoon spanner: flat handle, open jaw (two prongs), ring end. Long axis = local Z."""
    steel = toon('steel', '#8d979e', k=0.28, rough=0.28)
    g = empty(name, loc, rot, parent)
    box(name + '_handle', (0.05, 0.018, 0.44), (0, 0, 0), steel, g, bev=0.007)
    for s_ in (-1, 1):
        p = box(f'{name}_prong{s_}', (0.04, 0.024, 0.11), (s_ * 0.045, 0, 0.27), steel, g, bev=0.01); p.rotation_euler = (0, s_ * -0.35, 0)
    box(name + '_jawbase', (0.13, 0.024, 0.05), (0, 0, 0.22), steel, g, bev=0.01)
    ring = lathe(name + '_ring', [(0.028, -0.012), (0.052, -0.012), (0.056, 0.0), (0.052, 0.012), (0.028, 0.012), (0.026, 0.0), (0.028, -0.012)], steel, g, n=32, close=False)
    ring.location = (0, 0, -0.25); ring.rotation_euler = (math.pi / 2, 0, 0)
    if C:
        for o in [g] + list(g.children_recursive):
            for c in list(o.users_collection): c.objects.unlink(o)
            C.objects.link(o)
    return g

def freestyle(thickness=3.0, color=INK):
    sc = bpy.context.scene; sc.render.use_freestyle = True; sc.render.line_thickness_mode = 'ABSOLUTE'; sc.render.line_thickness = thickness
    vl = sc.view_layers[0]; vl.use_freestyle = True; fs = vl.freestyle_settings
    fs.crease_angle = math.radians(120); fs.as_render_pass = False
    for ls in list(fs.linesets): fs.linesets.remove(ls)
    ls = fs.linesets.new('ink'); ls.select_by_collection = True; ls.collection = bpy.data.collections['INK']
    ls.select_by_visibility = True; ls.visibility = 'VISIBLE'
    ls.select_silhouette = True; ls.select_border = True; ls.select_crease = False; ls.select_contour = True; ls.select_external_contour = True
    st = ls.linestyle; st.color = rgb(color)[:3]; st.thickness = thickness; st.caps = 'ROUND'

    try: st.chaining = 'PLAIN'
    except Exception: pass
    return ls
