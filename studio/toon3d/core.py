# Tiger vs Tractor V3 asset library: core helpers (Blender 5.x, bpy).
# Every asset is original code. Builders return a root Empty with parented parts so they can be reused,
# instanced, animated or exported to GLB (export_glb) for the Three.js engine.
import bpy, bmesh, math, random
from mathutils import Vector, Matrix, Euler

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); _M.clear()
    try:
        import env; env._MUD.clear()
    except Exception: pass

def coll(name):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c

def link(o, c=None):
    (c or bpy.context.scene.collection).objects.link(o); return o

def empty(name, loc=(0, 0, 0), rot=(0, 0, 0), parent=None):
    e = bpy.data.objects.new(name, None); e.empty_display_size = 0.3
    link(e); e.location = loc; e.rotation_euler = rot
    if parent: e.parent = parent
    return e

def obj_from_bm(name, bm, mat=None, parent=None, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); link(o)
    if mat: me.materials.append(mat)
    if smooth:
        for p in me.polygons: p.use_smooth = True
    o.location = loc; o.rotation_euler = rot
    if parent: o.parent = parent
    return o

def bevel(o, w=0.02, seg=2, angle=40, harden=True):
    m = o.modifiers.new('bevel', 'BEVEL'); m.width = w; m.segments = seg; m.limit_method = 'ANGLE'
    m.angle_limit = math.radians(angle); m.harden_normals = harden
    for p in o.data.polygons: p.use_smooth = True
    return o

def subsurf(o, lv=2):
    m = o.modifiers.new('sub', 'SUBSURF'); m.levels = lv; m.render_levels = lv
    for p in o.data.polygons: p.use_smooth = True
    return o

# ---------------------------------------------------------------- primitives (bmesh)
def box(name, size, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), bev=0.015, seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    o = obj_from_bm(name, bm, mat, parent, loc, rot)
    if bev: bevel(o, bev, seg)
    return o

def cyl(name, r, h, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), n=24, r2=None, bev=0.01, cap=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=cap, cap_tris=False, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    o = obj_from_bm(name, bm, mat, parent, loc, rot)
    if bev: bevel(o, bev, 2, 35)
    else:
        for p in o.data.polygons: p.use_smooth = True
    return o

def sphere(name, r, loc=(0, 0, 0), mat=None, parent=None, scale=(1, 1, 1), seg=24):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * scale[0], v.co.y * scale[1], v.co.z * scale[2]))
    return obj_from_bm(name, bm, mat, parent, loc, smooth=True)

def prism(name, profile, depth, loc=(0, 0, 0), mat=None, parent=None, rot=(0, 0, 0), bev=0.015, axis='Y'):
    """Extrude a closed 2D profile [(a,b),...] (in X/Z plane) along Y by depth (centred)."""
    bm = bmesh.new(); vs = [bm.verts.new((a, -depth / 2, b)) for a, b in profile]
    f = bm.faces.new(vs); bmesh.ops.recalc_face_normals(bm, faces=[f])
    r = bmesh.ops.extrude_face_region(bm, geom=[f]); nv = [e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)]
    bmesh.ops.translate(bm, vec=(0, depth, 0), verts=nv); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mat, parent, loc, rot)
    if bev: bevel(o, bev, 2)
    return o

def hull_loft(name, sections, mat=None, parent=None, loc=(0, 0, 0), bev=0.02):
    """Loft closed cross-sections. sections: list of (x, [(y,z),...]) with equal point counts."""
    bm = bmesh.new(); rings = []
    for x, pts in sections: rings.append([bm.verts.new((x, y, z)) for y, z in pts])
    n = len(rings[0])
    for a, b in zip(rings, rings[1:]):
        for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(rings[0]); bm.faces.new(list(reversed(rings[-1])))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    o = obj_from_bm(name, bm, mat, parent, loc)
    if bev: bevel(o, bev, 2, 30)
    return o

def join(objs, name):
    ctx = bpy.context
    for o in ctx.view_layer.objects: o.select_set(False)
    for o in objs: o.select_set(True)
    ctx.view_layer.objects.active = objs[0]
    bpy.ops.object.join(); objs[0].name = name; return objs[0]

def apply_mods(o):
    dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
    o.modifiers.clear(); o.data = me; return o

# ---------------------------------------------------------------- materials (procedural, stylized PBR)
_M = {}
def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); bs = nt.nodes.new('ShaderNodeBsdfPrincipled')
    nt.links.new(bs.outputs[0], out.inputs['Surface']); return m, nt, bs, out

def _noise(nt, scale, detail=6, rough=0.6, coord='Object'):
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise')
    nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = detail; nz.inputs['Roughness'].default_value = rough
    nt.links.new(tc.outputs[coord], nz.inputs['Vector']); return nz

def _ramp(nt, src, stops):
    r = nt.nodes.new('ShaderNodeValToRGB'); cr = r.color_ramp
    cr.elements[0].position, cr.elements[0].color = stops[0][0], stops[0][1]
    cr.elements[1].position, cr.elements[1].color = stops[-1][0], stops[-1][1]
    for p, c in stops[1:-1]: e = cr.elements.new(p); e.color = c
    nt.links.new(src, r.inputs[0]); return r

def rgb(h, a=1.0):
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple((x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4) for x in c) + (a,)

def mix(nt, a, b, fac, mode='MIX'):
    m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = mode
    nt.links.new(fac, m.inputs['Factor']) if not isinstance(fac, float) else None
    if isinstance(fac, float): m.inputs['Factor'].default_value = fac
    for sock, v in ((m.inputs[6], a), (m.inputs[7], b)):
        if isinstance(v, tuple): sock.default_value = v
        else: nt.links.new(v, sock)
    return m.outputs[2]

def paint(name, base, wear=0.6, dirt=0.7, mud=0.5, rough=0.55, edge='#8a8278'):
    """Painted steel: base paint, mottled tone, worn edges (bevel-normal vs. true normal), dirt in crevices (AO), mud low."""
    key = ('paint', name)
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name)
    nz = _noise(nt, 3.0, 8, 0.55); tone = _ramp(nt, nz.outputs['Fac'], [(0.3, rgb(base)), (0.7, tuple(c * 0.68 for c in rgb(base)[:3]) + (1,))])
    # edge wear: difference between bevel-smoothed normal and geometric normal
    bvl = nt.nodes.new('ShaderNodeBevel'); bvl.inputs['Radius'].default_value = 0.025
    geo = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    nt.links.new(bvl.outputs[0], dot.inputs[0]); nt.links.new(geo.outputs['Normal'], dot.inputs[1])
    nz2 = _noise(nt, 18, 4, 0.7)
    em = nt.nodes.new('ShaderNodeMath'); em.operation = 'SUBTRACT'; em.inputs[0].default_value = 1.0; nt.links.new(dot.outputs['Value'], em.inputs[1])
    em2 = nt.nodes.new('ShaderNodeMath'); em2.operation = 'MULTIPLY'; nt.links.new(em.outputs[0], em2.inputs[0]); nt.links.new(nz2.outputs['Fac'], em2.inputs[1])
    edgeR = _ramp(nt, em2.outputs[0], [(0.01 * (1.2 - wear), (0, 0, 0, 1)), (0.03 * (1.2 - wear) + 0.005, (1, 1, 1, 1))])
    col = mix(nt, tone.outputs[0], rgb(edge), edgeR.outputs[0])
    # crevice dirt
    ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.25; ao.samples = 8
    aoR = _ramp(nt, ao.outputs['AO'], [(0.35, (1, 1, 1, 1)), (0.85, (0, 0, 0, 1))])
    dirtF = nt.nodes.new('ShaderNodeMath'); dirtF.operation = 'MULTIPLY'; dirtF.inputs[1].default_value = dirt; nt.links.new(aoR.outputs[0], dirtF.inputs[0])
    col = mix(nt, col, rgb('#3b2f24'), dirtF.outputs[0])
    # mud splash: world height gradient broken by noise
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    geo2 = nt.nodes.new('ShaderNodeNewGeometry'); sepw = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo2.outputs['Position'], sepw.inputs[0])
    nz3 = _noise(nt, 6, 6, 0.65, 'Object'); add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'
    nt.links.new(sepw.outputs['Z'], add.inputs[0]); sc = nt.nodes.new('ShaderNodeMath'); sc.operation = 'MULTIPLY'; sc.inputs[1].default_value = 0.6
    nt.links.new(nz3.outputs['Fac'], sc.inputs[0]); nt.links.new(sc.outputs[0], add.inputs[1])
    mudR = _ramp(nt, add.outputs[0], [(0.75, (1, 1, 1, 1)), (1.25, (0, 0, 0, 1))])
    mf = nt.nodes.new('ShaderNodeMath'); mf.operation = 'MULTIPLY'; mf.inputs[1].default_value = mud; nt.links.new(mudR.outputs[0], mf.inputs[0])
    col = mix(nt, col, rgb('#4a3a28'), mf.outputs[0])
    nt.links.new(col, bs.inputs['Base Color'])
    rr = nt.nodes.new('ShaderNodeMath'); rr.operation = 'MULTIPLY_ADD'; rr.inputs[1].default_value = 0.35; rr.inputs[2].default_value = rough
    nt.links.new(edgeR.outputs[0], rr.inputs[0]); nt.links.new(rr.outputs[0], bs.inputs['Roughness'])
    mt = nt.nodes.new('ShaderNodeMath'); mt.operation = 'MULTIPLY'; mt.inputs[1].default_value = 0.8; nt.links.new(edgeR.outputs[0], mt.inputs[0]); nt.links.new(mt.outputs[0], bs.inputs['Metallic'])
    # tiny surface bump (cast steel texture)
    bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.12; nz4 = _noise(nt, 40, 3, 0.6)
    nt.links.new(nz4.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
    _M[key] = m; return m

def flat(name, color, rough=0.6, metal=0.0, noise=0.15, scale=8):
    key = ('flat', name)
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name)
    nz = _noise(nt, scale, 5, 0.6); c = rgb(color)
    r = _ramp(nt, nz.outputs['Fac'], [(0.3, c), (0.7, tuple(x * (1 - noise) for x in c[:3]) + (1,))])
    nt.links.new(r.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough; bs.inputs['Metallic'].default_value = metal
    _M[key] = m; return m

def metal(name, color='#6d6a66', rough=0.38, rust=0.3):
    key = ('metal', name)
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name)
    nz = _noise(nt, 5, 8, 0.65); r = _ramp(nt, nz.outputs['Fac'], [(0.45, rgb(color)), (0.45 + 0.4 * (1 - rust), rgb('#6b3a1e'))])
    nt.links.new(r.outputs[0], bs.inputs['Base Color']); bs.inputs['Metallic'].default_value = 0.85
    rr = _ramp(nt, nz.outputs['Fac'], [(0.4, (rough,) * 3 + (1,)), (0.8, (0.85,) * 3 + (1,))]); nt.links.new(rr.outputs[0], bs.inputs['Roughness'])
    _M[key] = m; return m

def rubber():
    return flat('rubber', '#1d1b1a', 0.85, 0, 0.2)

def brick(name='brick', color='#b5482c', mortar='#e6dccb', scale=1.0):
    key = ('brick', name)
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale, scale, scale)
    nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
    # bricks laid in the wall plane: use X (along wall) and Z (up) -> feed (X, Z, 0)
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); comb = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(mp.outputs[0], sep.inputs[0])
    addxy = nt.nodes.new('ShaderNodeMath'); addxy.operation = 'ADD'; nt.links.new(sep.outputs['X'], addxy.inputs[0]); nt.links.new(sep.outputs['Y'], addxy.inputs[1])
    nt.links.new(addxy.outputs[0], comb.inputs['X']); nt.links.new(sep.outputs['Z'], comb.inputs['Y'])
    bk = nt.nodes.new('ShaderNodeTexBrick'); nt.links.new(comb.outputs[0], bk.inputs['Vector'])
    bk.inputs['Scale'].default_value = 1.0; bk.inputs['Brick Width'].default_value = 0.25; bk.inputs['Row Height'].default_value = 0.075
    bk.inputs['Mortar Size'].default_value = 0.012; bk.inputs['Mortar Smooth'].default_value = 0.2; bk.offset = 0.5
    c = rgb(color); bk.inputs['Color1'].default_value = c; bk.inputs['Color2'].default_value = tuple(x * 0.72 for x in c[:3]) + (1,)
    bk.inputs['Mortar'].default_value = rgb(mortar)
    nz = _noise(nt, 2.5, 6, 0.6); col = mix(nt, bk.outputs['Color'], rgb('#6e3a26'), nz.outputs['Fac'], 'MULTIPLY')
    nt.links.new(col, bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 0.85
    bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.5; bmp.inputs['Distance'].default_value = 0.02; bmp.invert = True
    nt.links.new(bk.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
    _M[key] = m; return m

def wood(name='wood', color='#8a6a45', rough=0.75, grain=6):
    key = ('wood', name)
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name)
    tc = nt.nodes.new('ShaderNodeTexCoord'); wv = nt.nodes.new('ShaderNodeTexWave'); wv.wave_type = 'BANDS'
    wv.inputs['Scale'].default_value = grain; wv.inputs['Distortion'].default_value = 9; wv.inputs['Detail'].default_value = 4
    nt.links.new(tc.outputs['Object'], wv.inputs['Vector'])
    c = rgb(color); r = _ramp(nt, wv.outputs['Fac'], [(0.2, c), (0.8, tuple(x * 0.62 for x in c[:3]) + (1,))])
    nz = _noise(nt, 4, 5, 0.6); col = mix(nt, r.outputs[0], rgb('#4a3a2a'), nz.outputs['Fac'], 'MULTIPLY')
    nt.links.new(col, bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = rough
    bmp = nt.nodes.new('ShaderNodeBump'); bmp.inputs['Strength'].default_value = 0.15; nt.links.new(wv.outputs['Fac'], bmp.inputs['Height']); nt.links.new(bmp.outputs[0], bs.inputs['Normal'])
    _M[key] = m; return m

def emissive(name, color, strength=3):
    m, nt, bs, out = _nodes(name); bs.inputs['Base Color'].default_value = rgb(color)
    bs.inputs['Emission Color'].default_value = rgb(color); bs.inputs['Emission Strength'].default_value = strength; return m

def glass(name='glass', color='#2a3c4c'):
    key = ('glass', name)
    if key in _M: return _M[key]
    m, nt, bs, out = _nodes(name); bs.inputs['Base Color'].default_value = rgb(color); bs.inputs['Roughness'].default_value = 0.08
    bs.inputs['Metallic'].default_value = 0.0; bs.inputs['Specular IOR Level'].default_value = 0.8
    _M[key] = m; return m

def decal_text(name, text, size, loc, rot, parent, color='#f2efe6'):
    cu = bpy.data.curves.new(name, 'FONT'); cu.body = text; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'; cu.size = size; cu.extrude = 0.002
    o = bpy.data.objects.new(name, cu); link(o); o.location = loc; o.rotation_euler = rot; o.parent = parent
    cu.materials.append(flat('decal_' + color, color, 0.6, 0, 0.1)); return o

def star(name, r, loc, rot, parent, color='#b3261e', outline='#f2efe6'):
    pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = r if i % 2 == 0 else r * 0.4
        pts.append((math.cos(a) * rr, math.sin(a) * rr))
    out = []
    for k, (rad, col, dz) in enumerate(((1.18, outline, 0.0), (1.0, color, 0.002))):
        bm = bmesh.new(); vs = [bm.verts.new((x * rad, y * rad, dz)) for x, y in pts]; bm.faces.new(vs)
        o = obj_from_bm(name + str(k), bm, flat('star_' + col, col, 0.55), parent, loc, rot); out.append(o)
    return out

def export_glb(root, path):
    for o in bpy.context.view_layer.objects: o.select_set(False)
    def sel(o):
        o.select_set(True)
        for c in o.children: sel(c)
    sel(root)
    bpy.ops.export_scene.gltf(filepath=path, use_selection=True, export_apply=True, export_format='GLB')
