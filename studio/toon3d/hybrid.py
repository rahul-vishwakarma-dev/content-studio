# Hybrid 2.5D characters for Cycles (our own design, own code). Petya = the locked V6 hero; more presets in CHARACTERS.
#  - smooth 3D head + ushanka; face = 2D illustrated artwork (faceart.py) projected on the head front, swapped per frame
#  - simple graphic costume (jacket, scarf, belt, pockets, buttons) with 2-band cel shading
#  - thin dark stick limbs, dark mitt hands with swappable hand shapes (fist / open / thumbs-up / grip)
#  - inverted-hull ink outline (no Freestyle): same ink on every part, shadows still cast and received
import bpy, bmesh, math, os
from mathutils import Vector
from core import empty, box, cyl, obj_from_bm, rgb, _M
from toon import lathe, tube, ball, sweep
import faceart

INK = '#1d1820'
SUN_DIR = Vector((0.0, -0.5, 0.86)).normalized()      # overwritten by set_sun()

def set_sun(sun_obj):
    global SUN_DIR
    SUN_DIR = (sun_obj.matrix_world.to_quaternion() @ Vector((0, 0, 1))).normalized()

# ------------------------------------------------------------------ materials
def cel(name, color, shade=0.72, k=0.3, face=False):
    """2-band cel look in Cycles: emission of colour*band(N.sun) mixed with a little diffuse (so cast shadows land)."""
    key = ('cel', name)
    if key in _M: return _M[key]
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    geo = nt.nodes.new('ShaderNodeNewGeometry'); dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = SUN_DIR; L.new(geo.outputs['Normal'], dot.inputs[0])
    band = nt.nodes.new('ShaderNodeMapRange'); band.interpolation_type = 'SMOOTHSTEP'
    band.inputs['From Min'].default_value = -0.08; band.inputs['From Max'].default_value = 0.08; L.new(dot.outputs['Value'], band.inputs['Value'])
    c = rgb(color)
    base = nt.nodes.new('ShaderNodeRGB'); base.outputs[0].default_value = c
    col_out = base.outputs[0]
    if face:   # face artwork over skin: object-space planar projection on the head front
        tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'], sep.inputs[0])
        comb = nt.nodes.new('ShaderNodeCombineXYZ'); L.new(sep.outputs['X'], comb.inputs['X']); L.new(sep.outputs['Z'], comb.inputs['Y'])
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (face, face, 1); mp.inputs['Location'].default_value = (0.5, 0.5, 0)
        L.new(comb.outputs[0], mp.inputs['Vector'])
        img = nt.nodes.new('ShaderNodeTexImage'); img.name = 'FACE'; img.extension = 'CLIP'; img.interpolation = 'Cubic'
        L.new(mp.outputs[0], img.inputs['Vector'])
        front = nt.nodes.new('ShaderNodeMath'); front.operation = 'LESS_THAN'; front.inputs[1].default_value = -0.02; L.new(sep.outputs['Y'], front.inputs[0])
        a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY'; L.new(img.outputs['Alpha'], a.inputs[0]); L.new(front.outputs[0], a.inputs[1])
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; L.new(a.outputs[0], mx.inputs['Factor'])
        L.new(base.outputs[0], mx.inputs[6]); L.new(img.outputs['Color'], mx.inputs[7]); col_out = mx.outputs[2]
    dark = nt.nodes.new('ShaderNodeMix'); dark.data_type = 'RGBA'; dark.blend_type = 'MULTIPLY'; dark.inputs['Factor'].default_value = 1.0
    L.new(col_out, dark.inputs[6]); dark.inputs[7].default_value = (shade, shade * 0.98, min(1.0, shade * 1.08), 1)
    lit = nt.nodes.new('ShaderNodeMix'); lit.data_type = 'RGBA'; L.new(band.outputs[0], lit.inputs['Factor'])
    L.new(dark.outputs[2], lit.inputs[6]); L.new(col_out, lit.inputs[7])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 0.78; L.new(lit.outputs[2], em.inputs['Color'])
    em.label = 'CEL_EMIT'; em['base'] = 0.78
    bs = nt.nodes.new('ShaderNodeBsdfPrincipled'); bs.inputs['Roughness'].default_value = 0.9; L.new(col_out, bs.inputs['Base Color'])
    try: bs.inputs['Specular IOR Level'].default_value = 0.1
    except Exception: pass
    sh = nt.nodes.new('ShaderNodeMixShader'); sh.inputs['Fac'].default_value = 1 - k
    L.new(bs.outputs[0], sh.inputs[1]); L.new(em.outputs[0], sh.inputs[2]); L.new(sh.outputs[0], out.inputs['Surface'])
    _M[key] = m; return m

def hull_mat():
    key = ('hull',)
    if key in _M: return _M[key]
    m = bpy.data.materials.new('ink_hull'); m.use_nodes = True; nt = m.node_tree; L = nt.links
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); geo = nt.nodes.new('ShaderNodeNewGeometry'); lp = nt.nodes.new('ShaderNodeLightPath')
    notcam = nt.nodes.new('ShaderNodeMath'); notcam.operation = 'SUBTRACT'; notcam.inputs[0].default_value = 1.0; L.new(lp.outputs['Is Camera Ray'], notcam.inputs[1])
    mx_ = nt.nodes.new('ShaderNodeMath'); mx_.operation = 'MAXIMUM'; L.new(geo.outputs['Backfacing'], mx_.inputs[0]); L.new(notcam.outputs[0], mx_.inputs[1])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = rgb(INK); em.inputs['Strength'].default_value = 1.0
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); sh = nt.nodes.new('ShaderNodeMixShader'); L.new(mx_.outputs[0], sh.inputs['Fac'])
    L.new(em.outputs[0], sh.inputs[1]); L.new(tr.outputs[0], sh.inputs[2]); L.new(sh.outputs[0], out.inputs['Surface'])
    _M[key] = m; return m

def stick_mat():
    key = ('stick',)
    if key in _M: return _M[key]
    m = cel('stick', '#2a2530', shade=0.75, k=0.15); return m

HULLS = []
def hull(o, t=0.016):
    """Inverted-hull ink: solidify outward with flipped normals, shell uses the ink material (camera rays only)."""
    if not o.data.materials: o.data.materials.append(stick_mat())
    o.data.materials.append(hull_mat())
    s = o.modifiers.new('ink', 'SOLIDIFY'); s.thickness = t; s.offset = 1.0; s.use_flip_normals = True
    s.material_offset = len(o.data.materials) - 1; s.use_rim = False; s.use_even_offset = True
    HULLS.append((o, t)); return o

def set_emit(k):
    """Scale the self-lit part of every cel material (1.0 = daylight look). Night / interior shots use ~0.4-0.6 and let
    real lights (screens, lamps) add colour through the diffuse part."""
    for m in bpy.data.materials:
        if not m.node_tree: continue
        for n in m.node_tree.nodes:
            if n.label == 'CEL_EMIT': n.inputs['Strength'].default_value = n['base'] * k

def set_ink_scale(k):
    for o, t in HULLS: o.modifiers['ink'].thickness = t * k

# ------------------------------------------------------------------ geometry helpers
def stick(name, length, r, parent, mat=None):
    """Limb segment along local -Z from the joint: a thin capsule."""
    o = tube(name, (0, 0, 0), (0, 0, -length), r, r * 0.92, mat or stick_mat(), parent, n=14)
    ball(name + '_j', r * 1.02, (0, 0, 0), mat or stick_mat(), parent, seg=16)
    return o

# ------------------------------------------------------------------ character specs (the asset library)
# A character = one spec dict. New characters are data, not new code: copy a preset, change colours / hat / face.
#   colours: jacket, jacket_d (placket/pockets), scarf (None = no scarf), belt, brass, trouser, boot, glove, skin
#   hat: 'ushanka' | 'cap' (peaked cap) | 'helmet' | 'none' (hair cap in hair colour); hat_main, hat_band, badge
#   face: kwargs passed to faceart.face for this character every frame (moustache, brow_col, lashes)
#   badge: chest badge colour (None = no badge); scale: overall size (1.0 = Petya, ~1.76 m to the top of the ushanka)
PETYA = dict(id='petya', mat_suffix='6', jacket='#3f7d8c', jacket_d='#2f5f6b', scarf='#f0b93a', belt='#6b4326', brass='#e0b04e',
             trouser='#2f3448', boot='#4a2f22', glove='#2b2a33', skin='#fdeede', hat='ushanka', hat_main='#6b7a4a',
             hat_band='#8a5f3c', hat_star='#d23a2c', badge='#d23a2c', face=dict(), scale=1.0)
CHARACTERS = {
    'petya': PETYA,
    # factory mechanic: blue overalls, peaked cap, no scarf, clean-shaven
    'mechanic': dict(PETYA, id='mechanic', mat_suffix='_mech', jacket='#3a5f9e', jacket_d='#2c4a7c', scarf=None, belt='#3b2f2a',
                     trouser='#33456e', hat='cap', hat_main='#3a4a6a', hat_band='#2a2f3a', hat_star=None, badge=None,
                     face=dict(moustache='none', brow_col=(40, 30, 26, 255))),
    # commander: olive tunic, red-banded peaked cap, thin moustache, a touch taller
    'commander': dict(PETYA, id='commander', mat_suffix='_cmd', jacket='#6b6f3a', jacket_d='#53572c', scarf=None, belt='#5a3a22',
                      trouser='#3d3f2a', boot='#2e2420', hat='cap', hat_main='#6b6f3a', hat_band='#b8322a', hat_star='#e8c04a',
                      badge='#e8c04a', face=dict(moustache='thin'), scale=1.06),
    # engineer: helmet, orange scarf, light-blue jacket, lashes, no moustache
    'engineer': dict(PETYA, id='engineer', mat_suffix='_eng', jacket='#7fb2c9', jacket_d='#5e8fa6', scarf='#ee8a3a',
                     trouser='#3b3550', hat='helmet', hat_main='#7a8a5a', hat_band='#5f6d44', hat_star=None, badge=None,
                     face=dict(moustache='none', lashes=True, brow_col=(60, 36, 24, 255))),
    # villager / civilian: no hat (hair cap), red jacket, walrus moustache
    'villager': dict(PETYA, id='villager', mat_suffix='_vil', jacket='#b5473a', jacket_d='#8e3329', scarf='#efe2c0',
                     trouser='#4a3a2e', hat='none', hat_main='#4a3324', hat_band=None, hat_star=None, badge=None, face=dict()),
    # Mangalyaan film (fictional scientists, no real people): Asha = mission engineer, Dev = flight controller
    'asha': dict(PETYA, id='asha', mat_suffix='_asha', jacket='#f1ede4', jacket_d='#cfc8b8', scarf='#d4463a', belt='#8a5a3a',
                 brass='#e3b54a', trouser='#2f3a5a', boot='#3a2a24', skin='#c68b63', hat='bun', hat_main='#231915', hat_band='#d4463a',
                 hat_star=None, badge='#2e7fb8', outfit='labcoat', inner='#7aa6c8',
                 face=dict(moustache='none', lashes=True, brow_col=(36, 24, 20, 255), skin=(198, 139, 99),
                           nose_col=(170, 98, 74, 255), nose_hi=(222, 160, 128, 255), blush_col=(214, 96, 86))),
    'dev': dict(PETYA, id='dev', mat_suffix='_dev', jacket='#86acd6', jacket_d='#6489b5', scarf=None, belt='#3a2c26',
                brass='#d9d4c8', trouser='#3a3632', boot='#2a211d', skin='#a8714e', hat='short', hat_main='#1b1513', hat_band=None,
                hat_star=None, badge=None, outfit='shirt', tie='#b8322a',
                face=dict(moustache='thin', brow_col=(28, 20, 18, 255), skin=(168, 113, 78), nose_col=(140, 80, 58, 255),
                          nose_hi=(196, 136, 104, 255), blush_col=(196, 86, 76), glasses=(29, 24, 32, 255))),
    # 1500s Europe (Big Head Tales "dancing_plague": generic fictional townsfolk, no real people)
    'eu_woman': dict(PETYA, id='eu_woman', mat_suffix='_euw', jacket='#c0452f', jacket_d='#9a3424', scarf=None, belt='#5a3a26',
                     brass='#e0b04e', trouser='#c0452f', boot='#5a3a26', glove='#e8b48c', skin='#e8b48c', hat='coif', hat_main='#f6f1e4',
                     hat_band='#d9cfb8', hat_star=None, badge=None, outfit='gown',
                     face=dict(moustache='none', lashes=True, brow_col=(80, 50, 30, 255))),
    'eu_woman2': dict(PETYA, id='eu_woman2', mat_suffix='_euw2', jacket='#3f6f9a', jacket_d='#2f5578', scarf=None, belt='#5a3a26',
                      brass='#e0b04e', trouser='#3f6f9a', boot='#4a3224', glove='#f0c49c', skin='#f0c49c', hat='coif', hat_main='#efe6cf',
                      hat_band='#d0c4a8', hat_star=None, badge=None, outfit='gown',
                      face=dict(moustache='none', lashes=True, brow_col=(60, 40, 26, 255))),
    'eu_man': dict(PETYA, id='eu_man', mat_suffix='_eum', jacket='#8a5a36', jacket_d='#6e4528', scarf=None, belt='#3a2a20',
                   brass='#d9b45a', trouser='#4a5a3a', boot='#3a2a20', glove='#e6b08a', skin='#e6b08a', hat='beret', hat_main='#2e2a30',
                   hat_band='#1c181c', hat_star=None, badge=None, face=dict(moustache='walrus', brow_col=(70, 44, 28, 255))),
    'eu_man2': dict(PETYA, id='eu_man2', mat_suffix='_eum2', jacket='#4f7a3a', jacket_d='#3d602c', scarf=None, belt='#5a3a26',
                    brass='#d9b45a', trouser='#6a4a30', boot='#3a2a20', glove='#d9a07c', skin='#d9a07c', hat='short', hat_main='#5a3a22',
                    hat_band=None, hat_star=None, badge=None, face=dict(moustache='none', brow_col=(70, 44, 28, 255))),
    'eu_musician': dict(PETYA, id='eu_musician', mat_suffix='_eumu', jacket='#e0a83a', jacket_d='#b8862a', scarf='#c0452f', belt='#3a2a20',
                        brass='#e0b04e', trouser='#c0452f', boot='#3a2a20', glove='#e6b08a', skin='#e6b08a', hat='beret', hat_main='#c0452f',
                        hat_band='#8e2f20', hat_star=None, badge=None, face=dict(moustache='thin', brow_col=(70, 44, 28, 255))),
    'eu_council': dict(PETYA, id='eu_council', mat_suffix='_euc', jacket='#a8282c', jacket_d='#7e1c20', scarf=None, belt='#1c181c',
                       brass='#e0b04e', trouser='#1c181c', boot='#1c181c', glove='#ecb896', skin='#ecb896', hat='beret', hat_main='#1c181c',
                       hat_band='#e0b04e', hat_star=None, badge=None, outfit='labcoat', inner='#1c181c',
                       face=dict(moustache='walrus', brow_col=(90, 80, 74, 255))),
    # Ancient Egypt (Big Head Tales, generic fictional villagers, no real people): tomb worker, scribe, worker's wife
    'eg_worker': dict(PETYA, id='eg_worker', mat_suffix='_egw', jacket='#b5794f', jacket_d='#9a6440', scarf=None, belt='#c0452f',
                      brass='#e0b04e', trouser='#f3ecdc', boot='#a8774a', glove='#8f5d3c', skin='#b5794f', hat='short', hat_main='#1b1513',
                      hat_band=None, hat_star=None, badge=None, outfit='kilt', collar='#2f8f8a', collar_b='#e0b04e',
                      face=dict(moustache='none', brow_col=(30, 20, 16, 255), skin=(181, 121, 79), nose_col=(150, 92, 60, 255),
                                nose_hi=(206, 150, 112, 255), blush_col=(200, 90, 72))),
    'eg_scribe': dict(PETYA, id='eg_scribe', mat_suffix='_egs', jacket='#a86d47', jacket_d='#8d5a3a', scarf=None, belt='#2f6fb0',
                      brass='#e0b04e', trouser='#f6f1e4', boot='#a8774a', glove='#82543a', skin='#a86d47', hat='none', hat_main='#1b1513',
                      hat_band=None, hat_star=None, badge=None, outfit='kilt', collar='#2f6fb0', collar_b='#e8c04a',
                      face=dict(moustache='thin', brow_col=(26, 18, 14, 255), skin=(168, 109, 71), nose_col=(138, 82, 54, 255),
                                nose_hi=(196, 140, 104, 255), blush_col=(190, 84, 70))),
    'eg_wife': dict(PETYA, id='eg_wife', mat_suffix='_egf', jacket='#f3ecdc', jacket_d='#ddd3bd', scarf=None, belt='#c0452f',
                    brass='#e0b04e', trouser='#f3ecdc', boot='#a8774a', glove='#946040', skin='#bf8458', hat='bun', hat_main='#16110f',
                    hat_band='#c0452f', hat_star=None, badge=None, outfit='dress', collar='#c0452f', collar_b='#2f8f8a',
                    face=dict(moustache='none', lashes=True, brow_col=(26, 18, 14, 255), skin=(191, 132, 88), nose_col=(158, 98, 66, 255),
                              nose_hi=(214, 158, 120, 255), blush_col=(206, 92, 80))),
    # Gupta-era India (Big Head Tales iron_pillar_delhi, generic fictional smiths): white dhoti (the 'kilt' outfit), bare chest, cloth collar
    'in_smith': dict(PETYA, id='in_smith', mat_suffix='_ins', jacket='#9c6440', jacket_d='#82532f', scarf=None, belt='#d0662e',
                     brass='#d8a640', trouser='#f3ecdc', boot='#8a5a38', glove='#7a4b2e', skin='#9c6440', hat='short', hat_main='#15100e',
                     hat_band=None, hat_star=None, badge=None, outfit='kilt', linen='#f1ead8', collar='#d0662e', collar_b='#d8a640',
                     face=dict(moustache='thin', brow_col=(24, 16, 12, 255), skin=(156, 100, 64), nose_col=(128, 76, 48, 255),
                               nose_hi=(186, 128, 92, 255), blush_col=(186, 80, 62))),
    'in_smith2': dict(PETYA, id='in_smith2', mat_suffix='_ins2', jacket='#a8704a', jacket_d='#8d5c3a', scarf=None, belt='#2f7f86',
                      brass='#d8a640', trouser='#efe6cf', boot='#8a5a38', glove='#82533a', skin='#a8704a', hat='bun', hat_main='#15100e',
                      hat_band='#2f7f86', hat_star=None, badge=None, outfit='kilt', linen='#ede3cb', collar='#2f7f86', collar_b='#d8a640',
                      face=dict(moustache='none', brow_col=(24, 16, 12, 255), skin=(168, 112, 74), nose_col=(140, 84, 56, 255),
                                nose_hi=(196, 140, 104, 255), blush_col=(190, 84, 66))),
    # present-day visitor (generic, fictional): orange shirt, short hair
    'visitor': dict(PETYA, id='visitor', mat_suffix='_vis', jacket='#ee8a3a', jacket_d='#cf6f24', scarf=None, belt='#3a2c26',
                    brass='#d9d4c8', trouser='#33415e', boot='#2a211d', skin='#b07a52', hat='short', hat_main='#1b1513', hat_band=None,
                    hat_star=None, badge=None, outfit='shirt', tie=None,
                    face=dict(moustache='none', brow_col=(28, 20, 18, 255), skin=(176, 122, 82), nose_col=(146, 88, 60, 255),
                              nose_hi=(204, 146, 108, 255), blush_col=(198, 88, 76))),
    # 20th-century scientists (Big Head Tales, generic fictional): white lab coat, glasses
    'scientist': dict(PETYA, id='scientist', mat_suffix='_sci', jacket='#f4f1ea', jacket_d='#d3cdc0', scarf=None, belt='#3a2c26',
                      brass='#d9d4c8', trouser='#3e4a5e', boot='#2a211d', skin='#e2b48c', hat='short', hat_main='#4a3324', hat_band=None,
                      hat_star=None, badge=None, outfit='labcoat', inner='#8fb0d0',
                      face=dict(moustache='thin', brow_col=(60, 40, 28, 255), skin=(226, 180, 140), glasses=(29, 24, 32, 255))),
    'scientist2': dict(PETYA, id='scientist2', mat_suffix='_sci2', jacket='#f4f1ea', jacket_d='#d3cdc0', scarf=None, belt='#3a2c26',
                       brass='#d9d4c8', trouser='#5a3a4a', boot='#2a211d', skin='#f0c49c', hat='bun', hat_main='#6a3a22', hat_band='#c0452f',
                       hat_star=None, badge=None, outfit='labcoat', inner='#d98a7a',
                       face=dict(moustache='none', lashes=True, brow_col=(80, 46, 30, 255), skin=(240, 196, 156))),
}

def petya(name='petya', loc=(0, 0, 0), rot_z=0.0):
    """The locked hero (V6). Identical to character(name, loc, rot_z, PETYA)."""
    return character(name, loc, rot_z, PETYA)

def character(name, loc=(0, 0, 0), rot_z=0.0, spec=PETYA):
    """Build a hybrid character from a spec (see CHARACTERS). Returns the rig dict used by pose/hand/set_face."""
    S = spec if isinstance(spec, dict) else CHARACTERS[spec]; X = S['mat_suffix']
    root = empty(name, loc, (0, 0, rot_z)); J = {}
    if S.get('scale', 1.0) != 1.0: root.scale = (S['scale'],) * 3
    def joint(n, p, parent): J[n] = empty(f'{name}.{n}', p, (0, 0, 0), parent); return J[n]
    hips = joint('hips', (0, 0, 0.6), root); spine = joint('spine', (0, 0, 0.04), hips)
    neck = joint('neck', (0, 0, 0.5), spine); head = joint('head', (0, 0, 0.0), neck)
    for s, sx in (('L', 1), ('R', -1)):
        sh = joint('shoulder.' + s, (sx * 0.2, 0, 0.4), spine); el = joint('elbow.' + s, (0, 0, -0.24), sh); joint('wrist.' + s, (0, 0, -0.22), el)
        hp = joint('hip.' + s, (sx * 0.085, 0, -0.02), hips); kn = joint('knee.' + s, (0, 0, -0.25), hp); joint('ankle.' + s, (0, 0, -0.25), kn)
    jk = cel('jacket' + X, S['jacket']); jkd = cel('jacketd' + X, S['jacket_d']); bl = cel('belt' + X, S['belt'])
    sc = cel('scarf' + X, S['scarf'], shade=0.78) if S['scarf'] else None
    br = cel('brass' + X, S['brass'], shade=0.8); tr = cel('trouser' + X, S['trouser']); bt = cel('boot' + X, S['boot'])
    skin = cel(f'skin{X}_{name}', S['skin'], shade=0.86, k=0.2, face=0.5 / 0.275)
    cap = cel('cap' + X, S['hat_main']); fur = cel('fur' + X, S['hat_band']) if S.get('hat_band') else cap
    star = cel('star' + X, S['hat_star'], shade=0.8) if S.get('hat_star') else None
    badge_m = cel('badge' + X, S['badge'], shade=0.8) if S.get('badge') else None; ink = stick_mat()
    # torso: graphic tapered jacket, slightly flattened front-to-back
    outfit = S.get('outfit', 'tunic')
    if outfit == 'tunic':
        t = lathe('torso', [(0.0, 0.47), (0.1, 0.475), (0.165, 0.43), (0.18, 0.3), (0.185, 0.12), (0.2, 0.0), (0.205, -0.06), (0.0, -0.065)], jk, spine, n=40)
        t.scale = (1.0, 0.78, 1.0); hull(t)
        pl = box('placket', (0.03, 0.02, 0.5), (0.0, -0.14, 0.2), jkd, spine, bev=0.008); hull(pl, 0.006)
        for i, z in enumerate((0.36, 0.25, 0.14)): b = ball(f'button{i}', 0.022, (0.0, -0.155, z), br, spine, scale=(1, 0.5, 1)); hull(b, 0.005)
        for sx in (1, -1):
            p = box(f'pocket{sx}', (0.1, 0.025, 0.085), (sx * 0.095, -0.13, 0.3), jkd, spine, bev=0.01); p.rotation_euler = (0.12, 0, 0); hull(p, 0.006)
            f = box(f'flap{sx}', (0.105, 0.03, 0.03), (sx * 0.095, -0.138, 0.345), jk, spine, bev=0.008); f.rotation_euler = (0.12, 0, 0); hull(f, 0.005)
        belt = lathe('belt', [(0.192, 0.02), (0.21, 0.025), (0.212, 0.085), (0.19, 0.09)], bl, spine, n=40); belt.scale = (1.0, 0.8, 1.0); hull(belt, 0.01)
        bk = box('buckle', (0.07, 0.02, 0.06), (0, -0.172, 0.055), br, spine, bev=0.008); hull(bk, 0.006)
        if badge_m:
            badge = box('badge', (0.05, 0.01, 0.05), (-0.095, -0.145, 0.405), badge_m, spine, bev=0.006); badge.rotation_euler = (0.12, 0, 0.785); hull(badge, 0.004)
    else:
        _outfit(outfit, S, X, spine, jk, jkd, bl, br, badge_m)
    # trousers: short rounded volume under the jacket, then stick legs into boots
    egypt = S.get('outfit') in ('kilt', 'dress')
    seat = lathe('seat', [(0.0, 0.03), (0.17, 0.03), (0.172, -0.03), (0.12, -0.075), (0.0, -0.08)], tr, hips, n=32); seat.scale = (1, 0.8, 1); hull(seat)
    for s in ('L', 'R'):
        lg = lathe('pantleg.' + s, [(0.0, 0.02), (0.07, 0.02), (0.072, -0.08), (0.06, -0.13), (0.0, -0.132)], tr, J['hip.' + s], n=24); hull(lg, 0.009)
    for s in ('L', 'R'):
        stick('thigh.' + s, 0.25, 0.024, J['hip.' + s]); stick('shin.' + s, 0.25, 0.024, J['knee.' + s])
        b = lathe('boot.' + s, [(0.0, -0.065), (0.055, -0.063), (0.062, -0.03), (0.055, 0.03), (0.045, 0.06), (0.0, 0.062)], bt, J['ankle.' + s], n=24)
        b.location = (0, -0.035, -0.0); b.scale = (0.95, 1.55, 1.0); hull(b, 0.012)
    # scarf + neck
    stick('neck', 0.1, 0.035, neck, ink).location = (0, 0, 0.1)
    if sc:
        s1 = lathe('scarf', [(0.07, -0.02), (0.13, -0.01), (0.14, 0.03), (0.1, 0.06), (0.06, 0.05)], sc, neck, n=32); s1.scale = (1, 0.9, 1); hull(s1, 0.012)
        tail = box('scarf_tail', (0.07, 0.025, 0.16), (0.07, -0.12, -0.05), sc, neck, bev=0.015); tail.rotation_euler = (0.2, 0.25, 0.1); hull(tail, 0.01)
    else:   # plain collar in jacket colour
        s1 = lathe('collar', [(0.08, -0.02), (0.125, -0.01), (0.13, 0.025), (0.09, 0.04)], jk, neck, n=32); s1.scale = (1, 0.9, 1); hull(s1, 0.01)
    # arms: puffy sleeve cap, then ink sticks, mitt hands
    hands = {}
    for s, sx in (('L', 1), ('R', -1)):
        sl = ball('sleeve.' + s, 0.075 if not egypt else 0.062, (0, 0, -0.03), jk, J['shoulder.' + s], scale=(1, 1, 1.25)); hull(sl, 0.013)
        stick('upper.' + s, 0.24, 0.02, J['shoulder.' + s]); stick('fore.' + s, 0.22, 0.02, J['elbow.' + s])
        W = J['wrist.' + s]; hs = {}
        g = cel('glove' + X, S['glove'], shade=0.7, k=0.2)
        fist = empty(f'hand_fist.{s}', (0, 0, 0), (0, 0, 0), W)
        o = ball('fist.' + s, 0.045, (0, -0.005, -0.045), g, fist, scale=(0.95, 0.85, 1.0)); hull(o, 0.01)
        o = ball('fthumb.' + s, 0.018, (sx * -0.03, -0.03, -0.03), g, fist); hull(o, 0.008)
        hs['fist'] = fist
        opn = empty(f'hand_open.{s}', (0, 0, 0), (0, 0, 0), W)
        o = ball('palm.' + s, 0.05, (0, 0, -0.055), g, opn, scale=(1.0, 0.45, 1.15)); hull(o, 0.01)
        for i, a in enumerate((-0.35, -0.12, 0.12, 0.35)):
            o = tube(f'fing{i}.{s}', (0.022 * math.sin(a) * 2, 0, -0.08), (0.06 * math.sin(a) * 1.4, 0, -0.13 - 0.01 * math.cos(a * 3)), 0.012, 0.011, g, opn, n=10); hull(o, 0.007)
        o = tube('othumb.' + s, (sx * -0.035, -0.01, -0.04), (sx * -0.08, -0.02, -0.07), 0.013, 0.012, g, opn, n=10); hull(o, 0.007)
        hs['open'] = opn
        tu = empty(f'hand_thumb.{s}', (0, 0, 0), (0, 0, 0), W)
        o = ball('tfist.' + s, 0.045, (0, -0.005, -0.045), g, tu, scale=(0.95, 0.85, 1.0)); hull(o, 0.01)
        o = tube('tthumb.' + s, (sx * -0.015, -0.035, -0.035), (sx * -0.02, -0.105, -0.045), 0.016, 0.014, g, tu, n=10); hull(o, 0.007)
        hs['thumb'] = tu
        hands[s] = hs
    # head: smooth sphere, face artwork projected on the front
    HR = 0.275
    hd = ball('head', HR, (0, 0, 0.29), skin, head, seg=64); hull(hd, 0.018)
    hat(S['hat'], head, cap, fur, star)
    R = {'root': root, 'J': J, 'head': hd, 'hands': hands, 'HR': HR, 'face': dict(S.get('face', {})), 'spec': S['id']}
    hand(R, 'L', 'fist'); hand(R, 'R', 'fist'); set_face(R); return R


# ------------------------------------------------------------------ civilian outfits (spec['outfit']; 'tunic' = Petya's, built inline)
def _outfit(kind, S, X, spine, jk, jkd, bl, br, badge_m):
    """'shirt': tucked office shirt + belt (+ tie if spec['tie']); 'labcoat': long open coat over a shirt (spec['inner'])."""
    white = cel('button_w' + X, '#f4f1ea', shade=0.8)
    pen = cel('pen' + X, S.get('pen', '#2f5fb0'), shade=0.75)
    def pocket(sx, z, w=0.09, h=0.08, y=-0.13, with_pen=False):
        p = box(f'pocket{sx}_{z}', (w, 0.02, h), (sx * 0.095, y, z), jkd, spine, bev=0.008); p.rotation_euler = (0.12, 0, 0); hull(p, 0.005)
        if with_pen:
            q = tube(f'pen{sx}', (sx * 0.075, y - 0.012, z + 0.02), (sx * 0.072, y - 0.015, z + 0.085), 0.008, 0.008, pen, spine, n=10); hull(q, 0.004)
    if kind == 'shirt':
        t = lathe('torso', [(0.0, 0.47), (0.1, 0.475), (0.165, 0.43), (0.18, 0.3), (0.182, 0.12), (0.19, 0.0), (0.195, -0.06), (0.0, -0.065)], jk, spine, n=40)
        t.scale = (1.0, 0.78, 1.0); hull(t)
        pl = box('placket', (0.018, 0.015, 0.42), (0.0, -0.142, 0.22), jkd, spine, bev=0.005); hull(pl, 0.004)
        for i, z in enumerate((0.34, 0.24, 0.14)): b = ball(f'button{i}', 0.013, (0.0, -0.152, z), white, spine, scale=(1, 0.5, 1))
        pocket(1, 0.3, with_pen=True)
        if S.get('tie'):
            tie = cel('tie' + X, S['tie'], shade=0.75); bm = bmesh.new()
            pts = [bm.verts.new(c) for c in ((0, 0, 0.0), (0.03, 0, -0.03), (0.04, 0, -0.26), (0, 0, -0.31), (-0.04, 0, -0.26), (-0.03, 0, -0.03))]
            bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
            for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y -= 0.014
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            o = obj_from_bm('tie', bm, tie, spine, (0, -0.158, 0.455)); o.rotation_euler = (0.1, 0, 0); hull(o, 0.005)
            k = ball('tie_knot', 0.028, (0, -0.15, 0.455), tie, spine, scale=(1.1, 0.7, 0.9)); hull(k, 0.005)
        belt = lathe('belt', [(0.18, 0.0), (0.198, 0.004), (0.2, 0.045), (0.18, 0.05)], bl, spine, n=40); belt.scale = (1.0, 0.8, 1.0); hull(belt, 0.008)
        bk = box('buckle', (0.045, 0.016, 0.035), (0, -0.162, 0.025), br, spine, bev=0.006); hull(bk, 0.005)
    elif kind == 'gown':
        # 1500s Europe: fitted bodice (jacket colour) with front lacing, full skirt to the ankles, optional apron (spec['apron'])
        t = lathe('torso', [(0.0, 0.47), (0.1, 0.472), (0.155, 0.43), (0.16, 0.3), (0.15, 0.12), (0.16, 0.02), (0.0, 0.0)], jk, spine, n=40)
        t.scale = (1.0, 0.8, 1.0); hull(t)
        sk = lathe('skirt', [(0.0, 0.06), (0.165, 0.06), (0.2, -0.05), (0.25, -0.3), (0.28, -0.56), (0.0, -0.57)], jk, spine, n=40)
        sk.scale = (1.0, 0.86, 1.0); hull(sk, 0.012)
        if S.get('apron'):
            ap = cel('apron' + X, S['apron'], shade=0.8)
            a = box('apron', (0.2, 0.02, 0.36), (0.0, -0.205, -0.2), ap, spine, rot=(-0.17, 0, 0), bev=0.012); hull(a, 0.006)
        for i, z in enumerate((0.4, 0.31, 0.22, 0.13)):
            l = box(f'lace{i}', (0.07, 0.01, 0.012), (0.0, -0.13, z), bl, spine, rot=(0, 0.5 if i % 2 else -0.5, 0), bev=0.003)
        w = lathe('waist', [(0.158, 0.03), (0.17, 0.035), (0.17, 0.075), (0.158, 0.08)], bl, spine, n=40); w.scale = (1.0, 0.8, 1.0); hull(w, 0.008)
    elif kind in ('kilt', 'dress'):
        # ancient Egypt: 'kilt' = bare chest (jacket colour = skin) + white linen kilt + broad bead collar;
        # 'dress' = long linen sheath (jacket colour = linen) to the ankles + bead collar. spec['collar'], spec['linen']
        linen = cel('linen' + X, S.get('linen', '#f3ecdc'), shade=0.8)
        col_a = cel('collar_a' + X, S.get('collar', '#2f8f8a'), shade=0.78); col_b = cel('collar_b' + X, S.get('collar_b', '#e0b04e'), shade=0.8)
        t = lathe('torso', [(0.0, 0.47), (0.1, 0.475), (0.16, 0.43), (0.17, 0.3), (0.165, 0.12), (0.17, 0.0), (0.175, -0.06), (0.0, -0.065)], jk, spine, n=40)
        t.scale = (1.0, 0.78, 1.0); hull(t)
        # broad bead collar: a shallow cone over the shoulders, then two bead rows at its rim
        c = lathe('collar0', [(0.085, 0.49), (0.15, 0.468), (0.2, 0.425), (0.205, 0.41), (0.16, 0.44), (0.085, 0.47)], col_a, spine, n=48)
        c.scale = (1.0, 0.85, 1.0); hull(c, 0.008)
        for i, (r0, z0) in enumerate(((0.168, 0.455), (0.207, 0.418))):
            b = lathe(f'collar{i + 1}', [(r0 - 0.012, z0 + 0.012), (r0 + 0.006, z0 + 0.004), (r0 + 0.008, z0 - 0.008), (r0 - 0.012, z0 - 0.002)], col_b, spine, n=48)
            b.scale = (1.0, 0.85, 1.0)
        if kind == 'kilt':
            k = lathe('kilt', [(0.0, 0.03), (0.178, 0.035), (0.19, -0.02), (0.235, -0.2), (0.225, -0.215), (0.0, -0.22)], linen, spine, n=40)
            k.scale = (1.0, 0.82, 1.0); hull(k, 0.012)
            f = box('kilt_fold', (0.09, 0.02, 0.2), (0.04, -0.17, -0.09), linen, spine, rot=(0.2, 0, 0.18), bev=0.01); hull(f, 0.006)
        else:
            k = lathe('dress', [(0.0, 0.45), (0.15, 0.45), (0.172, 0.3), (0.168, 0.1), (0.19, -0.1), (0.205, -0.35), (0.215, -0.56), (0.0, -0.57)], linen, spine, n=40)
            k.scale = (1.0, 0.82, 1.0); hull(k, 0.012)
        sash = lathe('sash', [(0.172, 0.0), (0.19, 0.004), (0.192, 0.05), (0.172, 0.055)], bl, spine, n=40); sash.scale = (1.0, 0.82, 1.0); hull(sash, 0.008)
        k = box('sash_knot', (0.05, 0.02, 0.07), (0.05, -0.16, 0.0), bl, spine, rot=(0.1, 0, 0.3), bev=0.008); hull(k, 0.005)
    elif kind == 'labcoat':
        inner = cel('inner' + X, S.get('inner', '#8fb0d0'))
        sh = lathe('shirt_in', [(0.0, 0.47), (0.1, 0.472), (0.16, 0.43), (0.17, 0.3), (0.172, 0.05), (0.0, 0.0)], inner, spine, n=40)
        sh.scale = (1.0, 0.76, 1.0)
        # open coat: torso shell with the front wedge removed (|angle from -Y| < gap, narrowing towards the neck), longer hem
        prof = [(0.105, 0.475), (0.17, 0.43), (0.185, 0.3), (0.192, 0.12), (0.205, -0.02), (0.222, -0.16), (0.232, -0.25)]
        bm = bmesh.new(); n = 48; rings = []
        for r, z in prof:
            gap = 0.12 + 0.3 * max(0.0, min(1.0, (z - 0.05) / 0.4))
            ring = []
            for i in range(n + 1):
                a = -math.pi / 2 + gap + (2 * math.pi - 2 * gap) * i / n
                ring.append(bm.verts.new((r * math.cos(a), 0.8 * r * math.sin(a), z)))
            rings.append(ring)
        for a, b in zip(rings, rings[1:]):
            for i in range(n): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        coat = obj_from_bm('coat', bm, jk, spine, smooth=True)
        th = coat.modifiers.new('thick', 'SOLIDIFY'); th.thickness = 0.014; th.offset = 1.0; hull(coat, 0.012)
        for sx in (1, -1):   # lapels: flat folded strips along the opening
            bm = bmesh.new(); pts = [bm.verts.new(c) for c in ((0.0, 0, 0.0), (sx * 0.065, 0, 0.03), (sx * 0.075, 0, -0.06), (sx * 0.012, 0, -0.26))]
            bm.faces.new(pts if sx > 0 else pts[::-1]); ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
            for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y -= 0.012
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
            o = obj_from_bm(f'lapel{sx}', bm, jkd, spine, (sx * 0.05, -0.135, 0.44)); o.rotation_euler = (0.08, 0, 0); hull(o, 0.005)
            pocket(sx, -0.12, w=0.1, h=0.09, y=-0.175)
        pocket(1, 0.3, w=0.075, h=0.07, y=-0.15, with_pen=True)
        if badge_m:
            card = box('id_card', (0.06, 0.008, 0.08), (-0.11, -0.152, 0.3), white, spine, bev=0.006); card.rotation_euler = (0.12, 0, 0); hull(card, 0.004)
            strip = box('id_strip', (0.062, 0.01, 0.022), (-0.11, -0.156, 0.325), badge_m, spine, bev=0.003); strip.rotation_euler = (0.12, 0, 0)

# ------------------------------------------------------------------ hats (one function per style, all in head space)
def hat(style, head, main, band, star):
    if style == 'ushanka':      # olive crown, fur band, tied flaps, star
        crown = lathe('hat_crown', [(0.0, 0.62), (0.11, 0.612), (0.2, 0.575), (0.245, 0.52), (0.255, 0.485), (0.245, 0.46)], main, head, n=48); hull(crown, 0.016)
        b = lathe('hat_band', [(0.24, 0.39), (0.285, 0.392), (0.3, 0.425), (0.292, 0.465), (0.262, 0.478)], band, head, n=48); hull(b, 0.016)
        for sx in (1, -1):
            f = lathe(f'hat_flap{sx}', [(0.0, -0.018), (0.09, -0.014), (0.105, 0.0), (0.085, 0.02), (0.0, 0.025)], band, head, n=24)
            f.location = (sx * 0.12, 0.03, 0.578); f.rotation_euler = (0, sx * 0.5, 0); f.scale = (0.85, 1.15, 0.8); hull(f, 0.012)
        if star: _star(head, star, (0, -0.296, 0.432), -0.12)
    elif style == 'cap':        # peaked cap: wide flat top, band, stiff visor
        top = lathe('cap_top', [(0.0, 0.6), (0.2, 0.6), (0.3, 0.585), (0.315, 0.56), (0.27, 0.53)], main, head, n=48); top.scale = (1.0, 1.08, 1.0); hull(top, 0.014)
        b = lathe('cap_band', [(0.262, 0.44), (0.268, 0.44), (0.272, 0.535), (0.262, 0.54)], band, head, n=48); hull(b, 0.012)
        bm = bmesh.new(); pts = [bm.verts.new((0.2 * math.cos(a), -0.2 * math.sin(a) * 0.9 - 0.12, 0)) for a in [math.pi * i / 16 for i in range(17)]]
        bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=bm.faces[:])
        for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z -= 0.016
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        v = obj_from_bm('cap_visor', bm, _visor_mat(), head, (0, -0.06, 0.45)); v.rotation_euler = (0.32, 0, 0); hull(v, 0.006)
        if star: _star(head, star, (0, -0.285, 0.49), -0.05, s=0.7)
    elif style == 'helmet':     # rounded dome with a flared rim
        d = lathe('helmet', [(0.0, 0.64), (0.14, 0.625), (0.24, 0.57), (0.29, 0.48), (0.31, 0.41), (0.345, 0.385), (0.33, 0.375)], main, head, n=48); hull(d, 0.016)
        r = lathe('helmet_rim', [(0.3, 0.38), (0.35, 0.38), (0.352, 0.392), (0.31, 0.4)], band, head, n=48); hull(r, 0.01)
    elif style == 'none':       # hair cap with a soft side parting, in hat_main (hair) colour
        h = lathe('hair', [(0.0, 0.575), (0.14, 0.565), (0.23, 0.52), (0.28, 0.43), (0.285, 0.35), (0.27, 0.33)], main, head, n=48)
        h.scale = (1.02, 1.04, 1.0); h.location = (0, 0.035, 0); hull(h, 0.014)
        q = ball('quiff', 0.09, (0.07, -0.21, 0.5), main, head, scale=(1.4, 0.6, 0.55)); q.rotation_euler = (0.3, 0, -0.25); hull(q, 0.01)
    elif style == 'coif':       # 1500s white linen coif: cloth shell over the hair, a band at the brow, a short drape at the back
        c = _hair_shell(head, main, front=0.17, back=-0.19, r=0.3)
        b = lathe('coif_band', [(0.292, -0.018), (0.312, -0.012), (0.318, 0.0), (0.312, 0.012), (0.292, 0.018)], band, head, n=48)
        b.location = (0, 0.0, 0.29); b.rotation_euler = (math.radians(-33), 0, 0); hull(b, 0.008)
        d = box('coif_drape', (0.34, 0.05, 0.22), (0, 0.24, 0.2), main, head, rot=(0.25, 0, 0), bev=0.03); hull(d, 0.01)
    elif style == 'beret':      # 1500s flat cap: hair shell + a wide soft disc tilted to one side, with a band
        _hair_shell(head, cel('beret_hair', '#5a3a22'), front=0.19, back=0.0)
        top = lathe('beret_top', [(0.0, 0.035), (0.2, 0.03), (0.32, 0.0), (0.3, -0.03), (0.2, -0.02), (0.0, -0.01)], main, head, n=48)
        top.location = (0.02, 0.02, 0.58); top.rotation_euler = (0.12, -0.18, 0); hull(top, 0.012)
        b = lathe('beret_band', [(0.245, -0.03), (0.26, -0.03), (0.262, 0.0), (0.248, 0.005)], band, head, n=48)
        b.location = (0.02, 0.02, 0.555); b.rotation_euler = (0.12, -0.18, 0); hull(b, 0.008)
    elif style == 'straw':      # wide shallow straw hat (farmer): hair shell underneath, cone brim, band
        _hair_shell(head, cel('hair_straw', '#1b1513'), front=0.19, back=0.02)
        c = lathe('straw_hat', [(0.0, 0.74), (0.12, 0.66), (0.3, 0.56), (0.46, 0.48), (0.48, 0.468), (0.465, 0.455), (0.3, 0.53), (0.0, 0.6)], main, head, n=48)
        c.location = (0, 0.01, 0)
        e = lathe('straw_edge', [(0.462, 0.478), (0.488, 0.467), (0.462, 0.456)], stick_mat(), head, n=48); e.location = (0, 0.01, 0)
        b = lathe('straw_band', [(0.255, 0.56), (0.275, 0.56), (0.262, 0.605), (0.24, 0.605)], band, head, n=48); hull(b, 0.006)
    elif style == 'topknot':    # Qin soldier: hair shell + knot on top, set to the right, with a tie
        _hair_shell(head, main, front=0.2, back=-0.04)
        k = ball('topknot', 0.085, (-0.09, 0.03, 0.6), main, head, scale=(1.0, 0.9, 0.85)); hull(k, 0.01)
        t = lathe('topknot_tie', [(0.06, -0.01), (0.07, 0.0), (0.06, 0.01)], band, head, n=24); t.location = (-0.075, 0.03, 0.545); hull(t, 0.005)
    elif style in ('bun', 'short'):   # real hairline: shell over the skull, high at the forehead, low at the nape
        _hair_shell(head, main, front=0.21 if style == 'bun' else 0.19, back=-0.02 if style == 'bun' else 0.02)
        if style == 'bun':      # centre parting sweeps + round bun at the back (band = hair tie colour)
            for sx in (1, -1):
                w = ball(f'hair_sweep{sx}', 0.1, (sx * 0.1, -0.2, 0.49), main, head, scale=(1.25, 0.38, 0.4)); w.rotation_euler = (0.55, 0, sx * 0.4); hull(w, 0.01)
            b = ball('hair_bun', 0.11, (0, 0.27, 0.5), main, head, scale=(1.0, 0.9, 0.95)); hull(b, 0.012)
            t = lathe('hair_tie', [(0.07, -0.012), (0.08, 0.0), (0.07, 0.012)], band, head, n=32)
            t.location = (0, 0.2, 0.49); t.rotation_euler = (math.radians(-75), 0, 0); hull(t, 0.006)
        else:                   # short side-parted hair with a soft front wave
            q = ball('quiff', 0.085, (0.05, -0.2, 0.5), main, head, scale=(1.4, 0.42, 0.42)); q.rotation_euler = (0.55, 0, -0.2); hull(q, 0.01)

def _hair_shell(head, mat, front=0.18, back=-0.1, r=0.29):
    """Hair = skull shell cut by one tilted plane (clean, smooth hairline): high at the forehead, low at the nape."""
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=96, v_segments=48, radius=r)
    m, k = (front + back) / 2, (front - back) / 2          # keep z > m - k * y / r
    no = Vector((0, k / r, 1)).normalized(); co = Vector((0, 0, m))
    bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=co, plane_no=no, clear_inner=True)
    h = obj_from_bm('hair', bm, mat, head, (0, 0.005, 0.29), smooth=True)
    th = h.modifiers.new('thick', 'SOLIDIFY'); th.thickness = 0.02; th.offset = -1.0
    hull(h, 0.012); return h

def _visor_mat():
    return cel('visor', '#1f1d24', shade=0.7, k=0.15)

def _star(parent, mat, loc, tilt, s=1.0):
    bm = bmesh.new(); pts = []
    for i in range(10):
        r = (0.048 if i % 2 == 0 else 0.02) * s; a = math.pi / 2 + i * math.pi / 5; pts.append(bm.verts.new((r * math.cos(a), 0, r * math.sin(a))))
    fc = bm.faces.new(pts); ex = bmesh.ops.extrude_face_region(bm, geom=[fc])
    for v in [e for e in ex['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.y -= 0.014
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    st = obj_from_bm('hat_star', bm, mat, parent, loc); st.rotation_euler = (tilt, 0, 0); hull(st, 0.004); return st

def hand(R, side, shape):
    for k, e in R['hands'][side].items():
        for o in e.children: o.hide_render = o.hide_viewport = (k != shape)

def set_face(R, **kw):
    """Swap the face artwork: expression / mouth / gaze / blink / wink for this frame, plus the character's own face style."""
    p = faceart.face_file(**dict(R.get('face', {}), **kw))
    img = bpy.data.images.load(p, check_existing=True)
    R['head'].active_material.node_tree.nodes['FACE'].image = img

def pose(R, P):
    for n, j in R['J'].items(): j.rotation_euler = (0, 0, 0)
    for n, v in P.items():
        if n in R['J']: R['J'][n].rotation_euler = tuple(math.radians(a) for a in v)

def blend(A, B, k):
    keys = set(A) | set(B); out = {}
    for n in keys:
        a = Vector(A.get(n, (0, 0, 0))); b = Vector(B.get(n, (0, 0, 0))); out[n] = tuple(a.lerp(b, k))
    return out
