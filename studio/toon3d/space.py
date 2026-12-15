# Space kit for toon3d: starry world, cel-shaded planets (Mars, Earth) with atmosphere rims, orbit trails,
# and our own stylized Mars-orbiter-type probe. Same grammar as the characters: 2-band cel light that follows the
# real sun, ink hulls on hero objects. All original code; no real logos or mission patches.
import bpy, bmesh, math
from mathutils import Vector
from core import empty, box, cyl, rgb, _M, _noise, _ramp
from toon import lathe, tube, ball
import hybrid

# ------------------------------------------------------------------ world
def space_world(stars=1.0, nebula='#1c1838', base='#03040a'):
    """Deep-space background: near-black blue, two star layers (voronoi points), faint nebula haze."""
    sc = bpy.context.scene
    if sc.world is None: sc.world = bpy.data.worlds.new('space')
    w = sc.world; w.use_nodes = True; nt = w.node_tree; L = nt.links
    if not any(n.type == 'OUTPUT_WORLD' for n in nt.nodes): nt.nodes.new('ShaderNodeOutputWorld')
    for n in list(nt.nodes):
        if n.type != 'OUTPUT_WORLD': nt.nodes.remove(n)
    out = next(n for n in nt.nodes if n.type == 'OUTPUT_WORLD')
    bg = nt.nodes.new('ShaderNodeBackground'); tc = nt.nodes.new('ShaderNodeTexCoord')
    def starlayer(scale, size, bright):
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = scale; vo.inputs['Randomness'].default_value = 1.0
        L.new(tc.outputs['Generated'], vo.inputs['Vector'])
        r = _ramp(nt, vo.outputs['Distance'], [(0.0, (bright,) * 3 + (1,)), (size, (0, 0, 0, 1))])
        # only some cells get a star
        rnd = _ramp(nt, vo.outputs['Color'], [(0.0, (0, 0, 0, 1)), (0.55, (0, 0, 0, 1)), (0.56, (1, 1, 1, 1))])
        m = nt.nodes.new('ShaderNodeMix'); m.data_type = 'RGBA'; m.blend_type = 'MULTIPLY'; m.inputs['Factor'].default_value = 1
        L.new(r.outputs[0], m.inputs[6]); L.new(rnd.outputs[0], m.inputs[7]); return m.outputs[2]
    s1 = starlayer(260, 0.07, 3.0 * stars); s2 = starlayer(80, 0.05, 6.0 * stars)
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 4
    L.new(tc.outputs['Generated'], nz.inputs['Vector'])
    neb = _ramp(nt, nz.outputs['Fac'], [(0.45, rgb(base)), (0.75, rgb(nebula))])
    a = nt.nodes.new('ShaderNodeMix'); a.data_type = 'RGBA'; a.blend_type = 'ADD'; a.inputs['Factor'].default_value = 1
    L.new(neb.outputs[0], a.inputs[6]); L.new(s1, a.inputs[7])
    b = nt.nodes.new('ShaderNodeMix'); b.data_type = 'RGBA'; b.blend_type = 'ADD'; b.inputs['Factor'].default_value = 1
    L.new(a.outputs[2], b.inputs[6]); L.new(s2, b.inputs[7])
    L.new(b.outputs[2], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0; L.new(bg.outputs[0], out.inputs['Surface'])
    return w

# ------------------------------------------------------------------ cel material with a procedural colour
def _cel_from(nt, col_socket, shade=0.22, k=0.12, emit=0.9):
    """2-band cel response (same rule as hybrid.cel) around any colour socket; returns the shader output."""
    L = nt.links
    geo = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = hybrid.SUN_DIR; L.new(geo.outputs['Normal'], dot.inputs[0])
    band = nt.nodes.new('ShaderNodeMapRange'); band.interpolation_type = 'SMOOTHSTEP'
    band.inputs['From Min'].default_value = -0.12; band.inputs['From Max'].default_value = 0.12; L.new(dot.outputs['Value'], band.inputs['Value'])
    dark = nt.nodes.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'; dark.inputs['Factor'].default_value = 1
    L.new(col_socket, dark.inputs[6]); dark.inputs[7].default_value = (shade, shade, min(1, shade * 1.5), 1)
    lit = nt.nodes.new('ShaderNodeMix'); lit.data_type = 'RGBA'; L.new(band.outputs[0], lit.inputs['Factor'])
    L.new(dark.outputs[2], lit.inputs[6]); L.new(col_socket, lit.inputs[7])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = emit; L.new(lit.outputs[2], em.inputs['Color'])
    em.label = 'CEL_EMIT'; em['base'] = emit
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.9; L.new(col_socket, bs.inputs['Base Color'])
    sh = nt.nodes.new('ShaderNodeMixShader'); sh.inputs['Fac'].default_value = 1 - k
    L.new(bs.outputs[0], sh.inputs[1]); L.new(em.outputs[0], sh.inputs[2]); return sh.outputs[0]

def _newmat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree
    for n in list(nt.nodes): nt.nodes.remove(n)
    return m, nt, nt.nodes.new('ShaderNodeOutputMaterial')

PALETTES = {
    'mars':  dict(stops=[(0.3, '#8e3b1f'), (0.45, '#c2582b'), (0.58, '#e07a3e'), (0.7, '#f0a060')], cap='#fff4ea', rim='#ffb27a', scale=2.2,
                  patch='#6a2a16', craters=True),
    'earth': dict(stops=[(0.48, '#1f5fb8'), (0.5, '#2e86d8'), (0.52, '#5aa84a'), (0.62, '#8fbf55'), (0.7, '#c9a66b')], cap='#ffffff', rim='#7cc4ff', scale=1.6),
}

def planet(name, r, kind='mars', loc=(0, 0, 0), ink=True, rim=True, clouds=None, rot=(0, 0, 0)):
    """Cel-shaded planet: noise-painted surface, polar caps, ink silhouette, glowing atmosphere rim. Returns its root empty."""
    P = PALETTES[kind]; root = empty(name, loc, rot)
    m, nt, out = _newmat(f'{name}_surface'); L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord'); unit = nt.nodes.new('ShaderNodeVectorMath'); unit.operation = 'NORMALIZE'
    L.new(tc.outputs['Object'], unit.inputs[0])          # unit direction: textures independent of the planet's size
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = P['scale']; nz.inputs['Detail'].default_value = 7
    nz.inputs['Roughness'].default_value = 0.62; L.new(unit.outputs[0], nz.inputs['Vector'])
    col = _ramp(nt, nz.outputs['Fac'], [(p, rgb(c)) for p, c in P['stops']])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(unit.outputs[0], sep.inputs[0])
    absz = nt.nodes.new('ShaderNodeMath'); absz.operation = 'ABSOLUTE'; L.new(sep.outputs['Z'], absz.inputs[0])
    capm = nt.nodes.new('ShaderNodeMapRange'); capm.inputs['From Min'].default_value = 0.86; capm.inputs['From Max'].default_value = 0.9
    L.new(absz.outputs[0], capm.inputs['Value'])
    surf = col.outputs[0]
    if P.get('patch'):      # big dark albedo regions
        pn = nt.nodes.new('ShaderNodeTexNoise'); pn.inputs['Scale'].default_value = 1.1; pn.inputs['Detail'].default_value = 4
        L.new(unit.outputs[0], pn.inputs['Vector']); pr = _ramp(nt, pn.outputs['Fac'], [(0.55, (0, 0, 0, 1)), (0.62, (0.75, 0.75, 0.75, 1))])
        pm = nt.nodes.new('ShaderNodeMix'); pm.data_type = 'RGBA'; L.new(pr.outputs[0], pm.inputs['Factor'])
        L.new(surf, pm.inputs[6]); pm.inputs[7].default_value = rgb(P['patch']); surf = pm.outputs[2]
    if P.get('craters'):    # cartoon craters: voronoi cells -> dark ring + light floor
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 7.0; vo.inputs['Randomness'].default_value = 1.0
        L.new(unit.outputs[0], vo.inputs['Vector'])
        keep = _ramp(nt, vo.outputs['Color'], [(0.0, (0, 0, 0, 1)), (0.6, (0, 0, 0, 1)), (0.61, (1, 1, 1, 1))])
        ring = _ramp(nt, vo.outputs['Distance'], [(0.0, (0, 0, 0, 1)), (0.16, (0, 0, 0, 1)), (0.18, (1, 1, 1, 1)), (0.22, (0, 0, 0, 1))])
        k = nt.nodes.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; L.new(keep.outputs[0], k.inputs[0]); L.new(ring.outputs[0], k.inputs[1])
        k2 = nt.nodes.new('ShaderNodeMath'); k2.operation = 'MULTIPLY'; k2.inputs[1].default_value = 0.6; L.new(k.outputs[0], k2.inputs[0])
        cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'; L.new(k2.outputs[0], cm.inputs['Factor'])
        L.new(surf, cm.inputs[6]); cm.inputs[7].default_value = rgb('#5a2212'); surf = cm.outputs[2]
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(capm.outputs[0], mx.inputs['Factor'])
    L.new(surf, mx.inputs[6]); mx.inputs[7].default_value = rgb(P['cap'])
    L.new(_cel_from(nt, mx.outputs[2]), out.inputs['Surface'])
    s = ball(f'{name}_globe', r, (0, 0, 0), m, root, seg=96)
    if ink: hybrid.hull(s, r * 0.012)
    if clouds:
        cm, cnt, cout = _newmat(f'{name}_clouds'); cL = cnt.links
        ctc = cnt.nodes.new('ShaderNodeTexCoord'); cu_ = cnt.nodes.new('ShaderNodeVectorMath'); cu_.operation = 'NORMALIZE'
        cL.new(ctc.outputs['Object'], cu_.inputs[0]); cz = cnt.nodes.new('ShaderNodeTexNoise'); cz.inputs['Scale'].default_value = 3.5
        cz.inputs['Detail'].default_value = 6; cL.new(cu_.outputs[0], cz.inputs['Vector'])
        ca = _ramp(cnt, cz.outputs['Fac'], [(0.55, (0, 0, 0, 1)), (0.62, (1, 1, 1, 1))])
        white = cnt.nodes.new('ShaderNodeRGB'); white.outputs[0].default_value = (1, 1, 1, 1)
        shd = _cel_from(cnt, white.outputs[0], shade=0.3)
        tr = cnt.nodes.new('ShaderNodeBsdfTransparent'); mix = cnt.nodes.new('ShaderNodeMixShader')
        cL.new(ca.outputs[0], mix.inputs['Fac']); cL.new(tr.outputs[0], mix.inputs[1]); cL.new(shd, mix.inputs[2]); cL.new(mix.outputs[0], cout.inputs['Surface'])
        ball(f'{name}_clouds', r * 1.012, (0, 0, 0), cm, root, seg=96)
    if rim:   # fresnel glow shell, camera-only, additive look
        am, ant, aout = _newmat(f'{name}_atmo'); aL = ant.links
        lw = ant.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.2
        ramp = _ramp(ant, lw.outputs['Facing'], [(0.7, (0, 0, 0, 1)), (0.97, (1, 1, 1, 1))])
        em = ant.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = rgb(P['rim']); em.inputs['Strength'].default_value = 2.2
        tr = ant.nodes.new('ShaderNodeBsdfTransparent'); add = ant.nodes.new('ShaderNodeAddShader')
        mix = ant.nodes.new('ShaderNodeMixShader'); aL.new(ramp.outputs[0], mix.inputs['Fac']); aL.new(tr.outputs[0], mix.inputs[1])
        aL.new(em.outputs[0], add.inputs[0]); aL.new(tr.outputs[0], add.inputs[1]); aL.new(add.outputs[0], mix.inputs[2])
        aL.new(mix.outputs[0], aout.inputs['Surface'])
        a = ball(f'{name}_atmo', r * 1.035, (0, 0, 0), am, root, seg=96); a.visible_shadow = False
    return root

# ------------------------------------------------------------------ orbit trail
def orbit_ring(name, a, b, color='#ffd27a', thick=0.02, loc=(0, 0, 0), rot=(0, 0, 0), strength=4.0, start=0.0):
    """Glowing ellipse (semi-axes a, b), points from angle `start` (pi = the -X end). Animate obj.data.bevel_factor_end
    (0..1) to 'draw' it. ellipse_point(a, b, theta) gives the matching local position."""
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); n = 160
    sp.points.add(n)
    for i in range(n + 1):
        t = start + math.tau * i / n; sp.points[i].co = (a * math.cos(t), b * math.sin(t), 0, 1)
    cu.bevel_depth = thick; cu.bevel_resolution = 3; cu.use_fill_caps = True
    cu.bevel_factor_mapping_end = 'SPLINE'
    key = ('glow', color)
    if key not in _M:
        m, nt, out = _newmat(f'glow_{color}'); em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = rgb(color)
        em.inputs['Strength'].default_value = strength; nt.links.new(em.outputs[0], out.inputs['Surface']); _M[key] = m
    cu.materials.append(_M[key])
    o = bpy.data.objects.new(name, cu); bpy.context.scene.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
    o.visible_shadow = False; return o

# ------------------------------------------------------------------ probe (our own stylized orbiter)
def _foil(name='foil_gold'):
    key = ('foil', name)
    if key in _M: return _M[key]
    m, nt, out = _newmat(name); L = nt.links
    nz = _noise(nt, 3, 2, 0.5); col = _ramp(nt, nz.outputs['Fac'], [(0.3, rgb('#d9a02e')), (0.7, rgb('#f4c552'))])
    sh = _cel_from(nt, col.outputs[0], shade=0.45, k=0.3, emit=0.85)
    gl = nt.nodes.new('ShaderNodeBsdfPrincipled'); gl.inputs['Metallic'].default_value = 1.0; gl.inputs['Roughness'].default_value = 0.25
    L.new(col.outputs[0], gl.inputs['Base Color'])
    b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.15; L.new(nz.outputs['Fac'], b.inputs['Height']); L.new(b.outputs[0], gl.inputs['Normal'])
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs['Fac'].default_value = 0.3
    L.new(sh, mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs['Surface'])
    _M[key] = m; return m

def _panel_mat():
    key = ('solarpanel',)
    if key in _M: return _M[key]
    m, nt, out = _newmat('solar_panel'); L = nt.links
    tc = nt.nodes.new('ShaderNodeTexCoord'); br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Scale'].default_value = 6
    br.inputs['Mortar Size'].default_value = 0.03; br.inputs['Color1'].default_value = rgb('#1d3f8f'); br.inputs['Color2'].default_value = rgb('#2a55b0')
    br.inputs['Mortar'].default_value = rgb('#c9d3e6'); br.offset = 0.0; L.new(tc.outputs['UV'], br.inputs['Vector'])
    L.new(_cel_from(nt, br.outputs['Color'], shade=0.5, k=0.25), out.inputs['Surface']); _M[key] = m; return m

def probe(name='probe', loc=(0, 0, 0), rot=(0, 0, 0), s=1.0):
    """Gold-foil box body, one 3-panel solar wing, a white high-gain dish, main engine nozzle and an engine flame
    (root['flame'] object: scale it / hide it). Size ~1.5 m body. Returns dict(root, flame, dish, wing)."""
    root = empty(name, loc, rot); root.scale = (s, s, s)
    foil = _foil(); white = hybrid.cel('probe_white', '#eef0f2', shade=0.6, k=0.3); dark = hybrid.cel('probe_dark', '#3a3d46', shade=0.6, k=0.2)
    body = box(f'{name}_body', (1.5, 1.5, 1.4), (0, 0, 0), foil, root, bev=0.05); hybrid.hull(body, 0.02)
    for i, (x, z) in enumerate(((0.45, 0.72), (-0.4, 0.72), (0.0, 0.72))):
        b = box(f'{name}_inst{i}', (0.32, 0.3, 0.12 + 0.05 * i), (x, 0.2 - 0.25 * i, z + 0.05), white if i % 2 else dark, root, bev=0.02); hybrid.hull(b, 0.01)
    # thermal-blanket seams on the body (thin dark strips) + a star sensor and a small low-gain antenna
    seam = hybrid.cel('foil_seam', '#8a5a16', shade=0.6, k=0.2)
    for i, (sx, sy) in enumerate(((1.52, 0.02), (0.02, 1.52))):
        box(f'{name}_seam{i}', (sx, sy, 1.36), (0, 0, 0), seam, root, bev=0)
    for z in (-0.25, 0.3):
        box(f'{name}_band{z}', (1.53, 1.53, 0.025), (0, 0, z), seam, root, bev=0)
    ss = cyl(f'{name}_sensor', 0.09, 0.22, (-0.5, -0.5, 0.82), white, root, bev=0.01); hybrid.hull(ss, 0.008)
    lg = lathe(f'{name}_lga', [(0.0, 0.0), (0.06, 0.02), (0.1, 0.1), (0.11, 0.14), (0.0, 0.12)], white, root, n=24)
    lg.location = (0.55, 0.55, -0.7); lg.rotation_euler = (math.pi, 0, 0); hybrid.hull(lg, 0.006)
    # solar wing on a short boom (+X side)
    boom = tube(f'{name}_boom', (0.75, 0, 0.1), (1.25, 0, 0.1), 0.04, 0.04, dark, root); hybrid.hull(boom, 0.008)
    wing = empty(f'{name}_wing', (1.25, 0, 0.1), (0, 0, 0), root)
    pm = _panel_mat()
    for k in range(3):
        p = box(f'{name}_panel{k}', (1.15, 0.05, 1.3), (0.62 + k * 1.2, 0, 0), pm, wing, bev=0.01); hybrid.hull(p, 0.012)
    # high-gain dish on top, tilted
    dish = empty(f'{name}_dishmount', (0, -0.1, 0.75), (math.radians(-18), 0, 0), root)
    st = tube(f'{name}_mast', (0, 0, 0), (0, 0, 0.35), 0.05, 0.05, dark, dish); hybrid.hull(st, 0.008)
    d = lathe(f'{name}_dish', [(0.0, 0.35), (0.35, 0.4), (0.7, 0.52), (0.98, 0.7), (1.0, 0.74), (0.9, 0.73), (0.62, 0.58), (0.3, 0.47), (0.0, 0.44)], white, dish, n=64)
    hybrid.hull(d, 0.012)
    feed = tube(f'{name}_feed', (0, 0, 0.42), (0, 0, 0.95), 0.03, 0.02, dark, dish); hybrid.hull(feed, 0.006)
    # main engine underneath + small thrusters
    noz = lathe(f'{name}_nozzle', [(0.12, -0.7), (0.16, -0.78), (0.28, -1.05), (0.3, -1.08), (0.26, -1.08), (0.0, -0.75)], dark, root, n=40); hybrid.hull(noz, 0.01)
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2; t = cyl(f'{name}_rcs{i}', 0.05, 0.12, (0.7 * math.cos(a), 0.7 * math.sin(a), -0.72), dark, root, bev=0.005)
    fm, fnt, fout = _newmat(f'{name}_flame_m'); fL = fnt.links
    lw = fnt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
    col = _ramp(fnt, lw.outputs['Facing'], [(0.0, rgb('#fff6d8')), (0.5, rgb('#ffb347')), (1.0, rgb('#ff5a1f'))])
    em = fnt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 8; fL.new(col.outputs[0], em.inputs['Color'])
    fL.new(em.outputs[0], fout.inputs['Surface'])
    flame = lathe(f'{name}_flame', [(0.0, -1.0), (0.26, -1.08), (0.3, -1.4), (0.2, -2.1), (0.0, -2.7)], fm, root, n=32)
    flame.visible_shadow = False
    return dict(root=root, flame=flame, dish=dish, wing=wing, body=body)
