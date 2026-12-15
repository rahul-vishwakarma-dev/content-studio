# Ivan, the Soviet engineer — reusable stylized character with a real armature (Blender bones, auto-weighted body).
# Body: skin-modifier skeleton -> subdivided organic mesh (one piece, clothing by material zones).
# Head, hands and accessories are rigid parts parented to bones. Pose with pose(rig, {bone: (x,y,z) degrees}).
import bpy, bmesh, math
from mathutils import Vector, Euler
from core import *

SKEL = {  # name: (pos, radius)
    'pelvis': ((0, 0, 0.95), (0.19, 0.15)), 'belly': ((0, 0, 1.12), (0.21, 0.17)), 'chest': ((0, 0, 1.36), (0.23, 0.17)),
    'neck': ((0, 0, 1.56), (0.075, 0.075)),
    'sh.L': ((0.23, 0, 1.44), (0.085, 0.085)), 'el.L': ((0.33, 0.02, 1.18), (0.07, 0.07)), 'wr.L': ((0.36, 0.0, 0.96), (0.05, 0.05)),
    'sh.R': ((-0.23, 0, 1.44), (0.085, 0.085)), 'el.R': ((-0.33, 0.02, 1.18), (0.07, 0.07)), 'wr.R': ((-0.36, 0.0, 0.96), (0.05, 0.05)),
    'hip.L': ((0.11, 0, 0.9), (0.11, 0.11)), 'kn.L': ((0.12, 0, 0.5), (0.085, 0.085)), 'an.L': ((0.12, 0.02, 0.12), (0.075, 0.075)), 'toe.L': ((0.12, -0.16, 0.06), (0.07, 0.06)),
    'hip.R': ((-0.11, 0, 0.9), (0.11, 0.11)), 'kn.R': ((-0.12, 0, 0.5), (0.085, 0.085)), 'an.R': ((-0.12, 0.02, 0.12), (0.075, 0.075)), 'toe.R': ((-0.12, -0.16, 0.06), (0.07, 0.06)),
}
EDGES = [('pelvis', 'belly'), ('belly', 'chest'), ('chest', 'neck'), ('chest', 'sh.L'), ('sh.L', 'el.L'), ('el.L', 'wr.L'), ('chest', 'sh.R'), ('sh.R', 'el.R'), ('el.R', 'wr.R'),
         ('pelvis', 'hip.L'), ('hip.L', 'kn.L'), ('kn.L', 'an.L'), ('an.L', 'toe.L'), ('pelvis', 'hip.R'), ('hip.R', 'kn.R'), ('kn.R', 'an.R'), ('an.R', 'toe.R')]
BONES = [  # name, head joint, tail joint, parent
    ('root', 'pelvis', 'belly', None), ('spine', 'belly', 'chest', 'root'), ('chest', 'chest', 'neck', 'spine'), ('head', 'neck', None, 'chest'),
    ('upper_arm.L', 'sh.L', 'el.L', 'chest'), ('forearm.L', 'el.L', 'wr.L', 'upper_arm.L'), ('hand.L', 'wr.L', None, 'forearm.L'),
    ('upper_arm.R', 'sh.R', 'el.R', 'chest'), ('forearm.R', 'el.R', 'wr.R', 'upper_arm.R'), ('hand.R', 'wr.R', None, 'forearm.R'),
    ('thigh.L', 'hip.L', 'kn.L', 'root'), ('shin.L', 'kn.L', 'an.L', 'thigh.L'), ('foot.L', 'an.L', 'toe.L', 'shin.L'),
    ('thigh.R', 'hip.R', 'kn.R', 'root'), ('shin.R', 'kn.R', 'an.R', 'thigh.R'), ('foot.R', 'an.R', 'toe.R', 'shin.R'),
]

def _quilt(name, color):
    """Quilted telogreika jacket: horizontal stitched bands as bump + slight colour variation."""
    key = ('quilt', name)
    from core import _M, _nodes, _noise, _ramp
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'Z'
    wv.inputs['Scale'].default_value = 9; wv.inputs['Distortion'].default_value = 0.4; nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    c = rgb(color); r = _ramp(nt, wv.outputs['Fac'], [(0.05, tuple(x * 0.55 for x in c[:3]) + (1,)), (0.25, c)])
    nz = _noise(nt, 10, 4, 0.6); col = mix(nt, r.outputs[0], tuple(x * 0.8 for x in c[:3]) + (1,), nz.outputs['Fac'])
    nt.links.new(col, bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.9
    try: bs.inputs['Sheen Weight'].default_value = 0.3
    except Exception: pass
    bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.6; nt.links.new(wv.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
    _M[key] = m; return m

def skin_mat():
    from core import _M, _nodes, _noise, _ramp
    if ('skin',) in _M: return _M[('skin',)]
    m, nt, bs, out = _nodes('skin'); bs.inputs['Base Color'].default_value = rgb('#e8b896'); bs.inputs['Roughness'].default_value = 0.55
    try:
        bs.inputs['Subsurface Weight'].default_value = 0.25; bs.inputs['Subsurface Radius'].default_value = (1.0, 0.35, 0.2)
    except Exception: pass
    _M[('skin',)] = m; return m

def ivan(name='ivan'):
    jacket = _quilt('telogreika', '#4f5c3a'); trousers = flat('trousers', '#3a3f4a', 0.85, 0, 0.15, 12)
    boots = flat('boots', '#1e1815', 0.45, 0, 0.1); skin = skin_mat()
    hair = flat('hair', '#5a3a24', 0.8); red = flat('kerchief', '#b8281c', 0.7, 0, 0.1)
    cap = flat('cap', '#3b3833', 0.85, 0, 0.2, 20)
    root = empty(name)
    # ---- body mesh from skin skeleton
    me = bpy.data.meshes.new(name + '_body'); names = list(SKEL)
    me.from_pydata([SKEL[n][0] for n in names], [(names.index(a), names.index(b)) for a, b in EDGES], [])
    body = bpy.data.objects.new(name + '_body', me); link(body); body.parent = root
    sk = body.modifiers.new('skin', 'SKIN'); body.data.skin_vertices[0].data[names.index('pelvis')].use_root = True
    for i, n in enumerate(names): body.data.skin_vertices[0].data[i].radius = SKEL[n][1]
    sub = body.modifiers.new('sub', 'SUBSURF'); sub.levels = 2; sub.render_levels = 2
    apply_mods(body)
    for p in body.data.polygons: p.use_smooth = True
    for mtl in (jacket, trousers, boots): body.data.materials.append(mtl)
    for p in body.data.polygons:
        z = p.center.z; p.material_index = 2 if z < 0.3 else (1 if z < 0.86 else 0)
    # cuffs + belt
    belt = cyl(name + '_belt', 0.215, 0.07, (0, 0, 0.9), flat('belt', '#3a2618', 0.5), root, n=32); belt.scale = (1, 0.82, 1)
    cyl(name + '_buckle', 0.04, 0.03, (0, -0.18, 0.9), metal('brass', '#a08040', 0.3, 0.1), root, (math.pi / 2, 0, 0), 14)
    for i in range(4): sphere(f'{name}_btn{i}', 0.017, (0, -0.185, 1.02 + i * 0.12), flat('btn', '#2a2420', 0.4), root)
    # ---- armature
    ad = bpy.data.armatures.new(name + '_rig'); rig = bpy.data.objects.new(name + '_rig', ad); link(rig); rig.parent = root
    bpy.context.view_layer.objects.active = rig; bpy.ops.object.mode_set(mode='EDIT')
    for bn, a, b, par in BONES:
        e = ad.edit_bones.new(bn); e.head = SKEL[a][0]
        e.tail = SKEL[b][0] if b else (Vector(SKEL[a][0]) + Vector((0, 0, 0.12)) if bn in ('head',) else Vector(SKEL[a][0]) + Vector((0, 0, -0.1)) if bn.startswith('hand') else Vector(SKEL[a][0]) + Vector((0, -0.1, 0)))
        if par: e.parent = ad.edit_bones[par]; e.use_connect = False
    bpy.ops.object.mode_set(mode='OBJECT')
    for o in bpy.context.view_layer.objects: o.select_set(False)
    body.select_set(True); rig.select_set(True); bpy.context.view_layer.objects.active = rig
    bpy.ops.object.parent_set(type='ARMATURE_AUTO')
    body.parent = rig
    # ---- head (rigid, parented to head bone)
    def to_bone(o, bone):
        from mathutils import Matrix
        b = rig.data.bones[bone]
        o.parent = rig; o.parent_type = 'BONE'; o.parent_bone = bone
        o.matrix_parent_inverse = (rig.matrix_world @ b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
        return o
    hz = 1.75
    parts = []
    hd = sphere(name + '_head', 0.17, (0, -0.01, hz), skin, None, (1, 0.95, 1.08), 40); parts.append(hd)
    parts.append(sphere(name + '_jaw', 0.15, (0, -0.03, hz - 0.07), skin, None, (1.02, 0.95, 0.85), 32))
    parts.append(sphere(name + '_nose', 0.045, (0, -0.175, hz - 0.01), flat('nose', '#d9897a', 0.5), None, (1, 1, 1.15), 20))
    for s in (-1, 1):
        parts.append(sphere(f'{name}_ear{s}', 0.04, (s * 0.168, 0, hz - 0.01), skin, None, (0.45, 1, 1.2), 16))
        parts.append(sphere(f'{name}_eye{s}', 0.03, (s * 0.06, -0.145, hz + 0.04), flat('eyewhite', '#f4efe6', 0.3), None, (1, 0.6, 1.15), 20))
        parts.append(sphere(f'{name}_pupil{s}', 0.016, (s * 0.058, -0.165, hz + 0.038), flat('pupil', '#1b1410', 0.2), None, (1, 0.5, 1.2), 16))
        parts.append(sphere(f'{name}_glint{s}', 0.005, (s * 0.052, -0.172, hz + 0.048), emissive('glint', '#ffffff', 2), None))
        br = box(f'{name}_brow{s}', (0.075, 0.025, 0.022), (s * 0.062, -0.152, hz + 0.095), hair, None, (0, s * -0.15, 0), bev=0.008); parts.append(br)
        # walrus moustache: two drooping capsules
        mu = sphere(f'{name}_mous{s}', 0.05, (s * 0.05, -0.17, hz - 0.065), hair, None, (1.4, 0.55, 0.55), 20); mu.rotation_euler = (0, s * -0.45, 0); parts.append(mu)
    parts.append(sphere(name + '_mouth', 0.02, (0, -0.158, hz - 0.11), flat('mouth', '#6e2f2b', 0.5), None, (1.6, 0.5, 0.6), 12))
    # kepka flat cap: crown + brim
    parts.append(sphere(name + '_capc', 0.19, (0, -0.01, hz + 0.105), cap, None, (1.02, 1.08, 0.42), 40))
    br = cyl(name + '_brim', 0.12, 0.02, (0, -0.17, hz + 0.075), cap, None, (0.25, 0, 0), 24, bev=0.008); br.scale = (1.15, 0.8, 1); parts.append(br)
    parts.append(sphere(name + '_hairback', 0.165, (0, 0.02, hz + 0.0), hair, None, (1.02, 0.98, 0.85), 24))
    hc = Vector((0, 0, hz - 0.12))
    for o in parts:
        o.location = hc + (o.location - hc) * 1.22; o.scale = o.scale * 1.22
        to_bone(o, 'head')
    # red kerchief at the neck (on chest bone)
    k = bpy.data.meshes.new('ker'); bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=False, segments=24, radius1=0.12, radius2=0.09, depth=0.08)
    bm.to_mesh(k); bm.free(); ko = bpy.data.objects.new(name + '_kerchief', k); link(ko); k.materials.append(red); ko.location = (0, 0, 1.55); to_bone(ko, 'chest')
    for p in k.polygons: p.use_smooth = True
    tri = sphere(name + '_kertip', 0.045, (0, -0.16, 1.47), red, None, (1, 0.4, 1.2), 16); to_bone(tri, 'chest')
    # ---- hands (mitten palm + 4 fingers + thumb) parented to hand bones
    for s, side in ((1, 'L'), (-1, 'R')):
        w = Vector(SKEL['wr.' + side][0]); hp = []
        hp.append(sphere(f'{name}_palm{side}', 0.055, w + Vector((0, 0, -0.07)), skin, None, (0.55, 0.95, 1.0), 20))
        for f in range(4):
            fg = cyl(f'{name}_f{side}{f}', 0.016, 0.075, w + Vector((0, -0.035 + f * 0.024, -0.15)), skin, None, (0, 0, 0), 10, bev=0.012); hp.append(fg)
        th = cyl(f'{name}_th{side}', 0.018, 0.06, w + Vector((s * -0.02, -0.05, -0.08)), skin, None, (0.7, s * 0.4, 0), 10, bev=0.012); hp.append(th)
        cuff = cyl(f'{name}_cuff{side}', 0.058, 0.06, w + Vector((0, 0, 0.02)), jacket, None, (0, 0, 0), 20); hp.append(cuff)
        for o in hp:
            o.location = w + (o.location - w) * 1.45; o.scale = o.scale * 1.45
            to_bone(o, 'hand.' + side)
    return {'root': root, 'rig': rig, 'body': body}

def pose(H, P):
    rig = H['rig']
    for b in rig.pose.bones: b.rotation_mode = 'XYZ'; b.rotation_euler = (0, 0, 0)
    for bn, (x, y, z) in P.items(): rig.pose.bones[bn].rotation_euler = (math.radians(x), math.radians(y), math.radians(z))

POSES = {  # rig convention: arms/thighs +X swings BACK (use negative to swing forward); shins +X bends the knee; spine/head +X leans forward
    'stand': {'upper_arm.L': (0, 0, -4), 'upper_arm.R': (0, 0, 4)},
    'kneel_work': {'spine': (25, 0, 0), 'chest': (10, 0, 0), 'head': (-15, 0, 0),
                   'thigh.L': (-95, 0, 0), 'shin.L': (95, 0, 0), 'thigh.R': (5, 0, 0), 'shin.R': (95, 0, 0), 'foot.R': (-60, 0, 0),
                   'upper_arm.L': (-70, 0, -10), 'forearm.L': (-40, 0, 0), 'upper_arm.R': (-60, 0, 15), 'forearm.R': (-55, 0, 0)},
    'hammer_up': {'spine': (8, 0, 0), 'upper_arm.R': (-160, 0, 8), 'forearm.R': (-55, 0, 0), 'upper_arm.L': (-50, 0, -12), 'forearm.L': (-45, 0, 0), 'head': (12, 0, 0),
                  'thigh.L': (-18, 0, 0), 'shin.L': (14, 0, 0), 'thigh.R': (8, 0, 0)},
    'hammer_down': {'spine': (26, 0, 0), 'chest': (8, 0, 0), 'upper_arm.R': (-70, 0, 8), 'forearm.R': (-20, 0, 0), 'upper_arm.L': (-50, 0, -12), 'forearm.L': (-45, 0, 0), 'head': (18, 0, 0),
                    'thigh.L': (-18, 0, 0), 'shin.L': (14, 0, 0), 'thigh.R': (8, 0, 0)},
}
