# Mangalyaan (India's Mars Orbiter Mission) - the full ~50 s toon3d Short. One file: sets, cast, acting, cameras, edit list.
#   python productions/mangalyaan/film.py still <shot> [t]         one frame of a shot (fast check: SPP=8 PCT=25)
#   python productions/mangalyaan/film.py shot <shot> [f0 f1]      render a shot's frames -> out/toon3d/mangalyaan/frames/<shot>/
#   python productions/mangalyaan/film.py list                     print the edit list (shot, set, seconds, frames)
# Sets: mars / earth / deep (space kit), pad (launch pad, day), room (night control room). Cast: Asha + Dev (fictional,
# hybrid.CHARACTERS). No real people, no real agency logos or mission patches. Shot lengths include ~0.3 s handle; the
# edit (assemble.py) trims every shot to the voice timings from voice/words.json.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# (shot, set, seconds, script line it covers). Seconds = voice cut points (voice at 1.08x) + 0.3 s handle; see assemble.py
EDL = [('01', 'mars', 5.0, 'India reached Mars... for less than the cost of a Hollywood movie about space.'),
       ('02', 'pad', 7.3, "In 2013, India's big rocket had failed twice. The smaller one wasn't strong enough to throw a probe to Mars."),
       ('03', 'room', 2.2, 'So ISRO got clever.'),
       ('04', 'earth', 7.7, 'The probe circled Earth and fired its engine again and again, each loop wider than the last, like a slingshot.'),
       ('05', 'earth', 3.2, 'Then one big push, and it was off to Mars.'),
       ('06', 'deep', 1.8, 'Ten months in the dark.'),
       ('07', 'room', 3.9, 'September 2014. One last engine burn. If it failed, the probe would fly right past Mars.'),
       ('07b', 'mars', 3.7, '(the burn)'),
       ('08', 'room', 4.4, 'It worked.'),
       ('09', 'room', 3.8, 'India became the first Asian country to orbit Mars, and the first nation ever to do it on its very first try.'),
       ('10', 'room', 5.3, 'Total cost? About seventy-three million dollars. Less than the movie Gravity.'),
       ('11', 'room', 4.0, 'It was built for six months. It lasted almost eight years.'),
       ('12', 'mars', 3.1, 'Follow for more stories like this.')]
SHOTS = {s: dict(set=st, dur=d, line=l) for s, st, d, l in EDL}
FPS = 30
MODE = sys.argv[1] if len(sys.argv) > 1 else 'list'
if MODE == 'list':
    tot = 0
    for s, st, d, l in EDL: print(f'{s:4s} {st:6s} {d:4.1f}s {round(d * FPS):4d}f  {l}'); tot += d
    print(f'total {tot:.1f}s {round(tot * FPS)} frames'); sys.exit(0)
SHOT = sys.argv[2]; SET = SHOTS[SHOT]['set']; DUR = SHOTS[SHOT]['dur']; NF = round(DUR * FPS)

import bpy, bmesh
from mathutils import Vector, Euler
from core import *; import look, toon, hybrid, space
from toon import lathe, ball, tube
from paths import out_dir
import screens

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a))
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)

reset()
if SET in ('mars', 'earth', 'deep'):
    sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=22, sun_azim=-130, strength=5.0, exposure=0.55)
elif SET == 'pad':
    sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=34, sun_azim=-60, strength=5.0, exposure=0.5)
else:
    sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=12, sun_azim=170, strength=0.5, exposure=0.35)
    sun.data.color = rgb('#9fb8ff')[:3]
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])

# ===================================================================== CONTROL ROOM SET
def screen_mat(name, path, strength=2.2):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links
    for n in list(nt.nodes): nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tc = nt.nodes.new('ShaderNodeTexCoord')
    img = nt.nodes.new('ShaderNodeTexImage'); img.image = bpy.data.images.load(path, check_existing=True); img.name = 'IMG'
    L.new(tc.outputs['UV'], img.inputs['Vector'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = strength; L.new(img.outputs['Color'], em.inputs['Color'])
    L.new(em.outputs[0], out.inputs['Surface']); return m

def panel(name, w, h, loc, rot, mat, parent=None):
    """Flat UV-mapped plane (w x h) facing -Y in its own space, for screens."""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new()
    vs = [bm.verts.new((x, 0, z)) for x, z in ((-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2))]
    f = bm.faces.new(vs)
    for lp, c in zip(f.loops, ((0, 0), (1, 0), (1, 1), (0, 1))): lp[uv].uv = c
    bmesh.ops.recalc_face_normals(bm, faces=[f])
    if f.normal.y > 0: bmesh.ops.reverse_faces(bm, faces=[f])
    return obj_from_bm(name, bm, mat, parent, loc, rot)

def monitor(name, loc, rot_z, img, parent=None, size=(0.5, 0.32)):
    """Desk monitor; the screen faces local +Y (towards whoever sits at the desk)."""
    r = empty(name, loc, (0, 0, rot_z), parent); case = hybrid.cel('monitor_case', '#2a3140', shade=0.7, k=0.3)
    b = box(name + '_case', (size[0] + 0.04, 0.04, size[1] + 0.04), (0, 0, 0.26), case, r, bev=0.01); hybrid.hull(b, 0.008)
    s = box(name + '_stand', (0.05, 0.05, 0.2), (0, 0.02, 0.1), case, r, bev=0.005)
    s = box(name + '_foot', (0.2, 0.14, 0.02), (0, 0.02, 0.01), case, r, bev=0.005)
    scr = panel(name + '_scr', size[0], size[1], (0, 0.021, 0.26), (0, 0, math.pi), screen_mat(name + '_m', img, 1.6), r)
    return r

def build_room(screen_img, glow='#ffc46a', mon=160, whiteboard=False):
    W = {}
    # room shell: dark blue-grey floor, back wall with the big status screen, ceiling light strips
    flo = toon.toon('room_floor', '#27303f', k=0.35); wall = toon.toon('room_wall', '#2e3a52', k=0.35); trim = hybrid.cel('trim', '#3d4c6b', shade=0.7)
    box('floor', (24, 24, 0.1), (0, 0, -0.05), flo, bev=0)
    box('backwall', (24, 0.2, 7), (0, 6.0, 3.5), wall, bev=0)
    for x in (-7.5, 7.5): box(f'sidewall{x}', (0.2, 24, 7), (x, 0, 3.5), wall, bev=0)
    box('ceiling', (24, 24, 0.1), (0, 0, 5.2), wall, bev=0)
    for i in range(4):
        st = box(f'lightstrip{i}', (3.2, 0.18, 0.04), (-4.5 + i * 3, 1.5, 5.12), emissive('strip', '#cfe0ff', 4.0), bev=0)
    frame = box('bigscreen_frame', (6.7, 0.12, 3.95), (0, 5.85, 2.9), trim, bev=0.03); hybrid.hull(frame, 0.02)
    W['big'] = panel('bigscreen', 6.4, 3.6, (0, 5.78, 2.9), (0, 0, 0), screen_mat('big_m', screen_img, 2.0))
    # small side screens on the back wall
    for sx in (-1, 1):
        fr = box(f'side_frame{sx}', (2.3, 0.1, 1.45), (sx * 5.0, 5.86, 3.2), trim, bev=0.02); hybrid.hull(fr, 0.015)
        panel(f'side_scr{sx}', 2.1, 1.3, (sx * 5.0, 5.8, 3.2), (0, 0, 0), screen_mat(f'side_m{sx}', screens.console(0 if sx < 0 else 2), 1.6))
    # wall clock
    ck = cyl('clock', 0.35, 0.06, (-5.0, 5.85, 4.45), hybrid.cel('clockface', '#f2efe6', shade=0.8), rot=(math.radians(90), 0, 0), n=40); hybrid.hull(ck, 0.012)
    # consoles: hero desk in front of the characters (monitors face them, i.e. +Y), two more rows behind with glowing screens
    desk = toon.toon('desk', '#5b6b86', k=0.35); deskt = hybrid.cel('desktop', '#8796b0', shade=0.75)
    def desk_row(name, y, x0, x1, face_y=+1, mons=True, seed=0, gap=0.0):
        rnd = random.Random(seed)
        b = box(name, (x1 - x0, 0.75, 0.72), ((x0 + x1) / 2, y, 0.36), desk, bev=0.03); hybrid.hull(b, 0.014)
        t = box(name + '_top', (x1 - x0 + 0.08, 0.85, 0.05), ((x0 + x1) / 2, y, 0.745), deskt, bev=0.015); hybrid.hull(t, 0.01)
        if mons:
            n = int((x1 - x0) / 0.62)
            for i in range(n):
                x = x0 + 0.31 + i * (x1 - x0 - 0.62) / max(1, n - 1)
                if abs(x) < gap: continue
                monitor(f'{name}_mon{i}', (x, y - 0.1 * face_y, 0.77), 0 if face_y > 0 else math.pi, screens.console(rnd.randrange(3)))
    desk_row('desk_hero', -0.85, -2.2, 2.2, seed=1, gap=1.2)
    desk_row('desk_row2', 2.4, -4.5, 4.5, seed=2)
    desk_row('desk_row3', 4.2, -6.0, 6.0, seed=3)
    # desk props: coffee mugs, papers, a little probe model (our own probe asset, scaled down)
    mug = hybrid.cel('mug', '#e0574a', shade=0.75)
    for i, (x, y) in enumerate(((-1.25, -0.75), (1.05, -0.95))):
        m = cyl(f'mug{i}', 0.045, 0.1, (x, y, 0.82), mug, n=20); hybrid.hull(m, 0.006)
    paper = hybrid.cel('paper', '#f4f1e8', shade=0.82)
    for i in range(5):
        p = box(f'paper{i}', (0.21, 0.297, 0.003), (-0.9 + i * 0.32, -0.95 + 0.05 * (i % 2), 0.775), paper, rot=(0, 0, 0.3 * math.sin(i * 2.1)), bev=0)
    mp = space.probe('probe_model', (1.35, -0.7, 0.92), (0, 0, math.radians(-30)), s=0.07); mp['flame'].hide_render = True
    # light: cool glow from the hero monitors onto the faces, warm practical lamp, soft fill from the big screen
    def area(name, loc, rot, size, energy, col):
        ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size, ld.size_y = size; ld.energy = energy; ld.color = rgb(col)[:3]
        o = bpy.data.objects.new(name, ld); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot; return o
    area('monitor_glow', (0.2, -1.2, 1.25), (math.radians(80), 0, 0), (3.0, 0.4), mon, '#7fd8ff')
    area('bigscreen_glow', (0, 5.4, 2.9), (math.radians(-90), 0, 0), (6.0, 3.4), 500, glow)
    area('lamp', (-2.2, -0.2, 2.6), (0, 0, 0), (0.8, 0.8), 120, '#ffcf8a')
    if whiteboard:   # rolling whiteboard with the marker sketch (shot 03)
        fr = hybrid.cel('wb_frame', '#9aa6b8', shade=0.75)
        b = box('wb_board', (1.5, 0.05, 1.0), (-1.05, 0.25, 1.65), fr, rot=(0, 0, math.radians(18)), bev=0.02); hybrid.hull(b, 0.012)
        panel('wb_art', 1.42, 0.92, (0, -0.03, 0), (0, 0, 0), screen_mat('wb_m', screens.whiteboard(), 0.9), b)
        for sx in (-0.6, 0.6):
            l = box(f'wb_leg{sx}', (0.04, 0.04, 1.15), (sx, 0, -1.0), fr, b, bev=0.005); hybrid.hull(l, 0.006)
        W['wb'] = b
    # world: deep night blue
    w = sc.world.node_tree
    for n in list(w.nodes):
        if n.type == 'TEX_SKY': w.nodes.remove(n)
    w.nodes['Background'].inputs[0].default_value = rgb('#0b1222'); w.nodes['Background'].inputs[1].default_value = 0.5
    # cel band direction = the monitors in front of the characters (slightly from screen left)
    sun.rotation_euler = (math.radians(70), 0, math.radians(200)); hybrid.set_sun(sun)
    return W

# ===================================================================== SPACE SETS
def probe_aim(pr, vel):
    """Point the probe's engine (-Z) backwards along its velocity."""
    pr['root'].rotation_euler = Vector(vel).normalized().to_track_quat('Z', 'Y').to_euler()

def flame(pr, k, t):
    f = 1.0 + 0.12 * math.sin(t * 70) + 0.08 * math.sin(t * 113); k = max(0.0, k)
    pr['flame'].scale = (max(0.01, k * f),) * 2 + (max(0.01, k * (1 + 0.25 * (f - 1)) * 1.4),); pr['flame'].hide_render = k <= 0.02

RP = 6.0; APO = (8.5, 11.5, 15.5, 21.0, 28.0)
def ring_geo(i):
    a = (RP + APO[i]) / 2; c = a - RP; b = math.sqrt(RP * APO[i]); return a, b, c
def ring_pos(i, th):            # world position on ring i (rings: rotated 90 deg about Z, centre (0, c, 0)); th=pi -> perigee
    a, b, c = ring_geo(i); return Vector((-b * math.sin(th), a * math.cos(th) + c, 0.0))

def build_space():
    hybrid.set_sun(sun); space.space_world(stars=1.0); W = {}
    if SET == 'mars':
        W['mars'] = space.planet('mars', 36.0, 'mars', (22.0, 44.0, -46.0), rot=(math.radians(-55), 0, 0))
        W['probe'] = space.probe('probe', (0, 0, 0), (math.radians(8), math.radians(-12), math.radians(32)), s=1.0)
        W['probe']['flame'].hide_render = True
    elif SET == 'earth':
        W['earth'] = space.planet('earth', 5.0, 'earth', (0, 0, 0), clouds=True, rot=(math.radians(-50), 0, math.radians(30)))
        W['rings'] = []
        for i in range(len(APO)):
            a, b, c = ring_geo(i)
            o = space.orbit_ring(f'ring{i}', a, b, '#ffd27a' if i < 4 else '#ffef9a', thick=0.035 + 0.01 * i, loc=(0, c, 0),
                                 rot=(0, 0, math.radians(90)), strength=1.2 + 1.6 * i, start=math.pi)
            W['rings'].append(o)
        W['probe'] = space.probe('probe', (0, -RP, 0), (0, 0, 0), s=0.6)
        if SHOT == '05':
            W['mars'] = space.planet('mars_far', 3.0, 'mars', (60.0, 170.0, 8.0), ink=False)
    else:   # deep space: the probe alone, Mars a small dot ahead
        W['probe'] = space.probe('probe', (0, 0, 0), (0, 0, 0), s=1.0); W['probe']['flame'].hide_render = True
        W['mars'] = space.planet('mars_far', 2.0, 'mars', (-14.0, 90.0, 6.0), ink=False)
    return W

# ===================================================================== LAUNCH PAD SET (day)
def rocket(name, loc, big=True):
    """Our own stylised launchers (no logos): big = fat 3-stage with 2 side boosters, small = slim with 4 strap-ons."""
    root = empty(name, loc); H, R = (9.0, 0.95) if big else (7.0, 0.55)
    white = hybrid.cel('rk_white', '#f2f0ea', shade=0.72); band = hybrid.cel('rk_band', '#e2702c' if big else '#d9a338', shade=0.72)
    dark = hybrid.cel('rk_dark', '#4a4f5c', shade=0.7)
    body = lathe(f'{name}_body', [(0.0, 0.0), (R, 0.0), (R, H * 0.72), (R * 0.92, H * 0.78), (R * 0.6, H * 0.9), (R * 0.2, H * 0.98), (0.0, H)], white, root, n=48)
    hybrid.hull(body, 0.03)
    for z in (H * 0.25, H * 0.55): b = lathe(f'{name}_band{z:.1f}', [(R * 1.01, z), (R * 1.01, z + 0.5)], band, root, n=48, close=False)
    for i in range(2 if big else 4):
        a = math.pi / 2 + i * math.tau / (2 if big else 4); r2 = R * (0.55 if big else 0.4)
        bx = empty(f'{name}_boost{i}', (math.cos(a) * (R + r2 * 0.95), math.sin(a) * (R + r2 * 0.95), 0), (0, 0, 0), root)
        bb = lathe(f'{name}_bst{i}', [(0.0, 0.0), (r2, 0.0), (r2, H * 0.38), (r2 * 0.5, H * 0.45), (0.0, H * 0.47)], white, bx, n=32); hybrid.hull(bb, 0.02)
        lathe(f'{name}_bstb{i}', [(r2 * 1.02, H * 0.2), (r2 * 1.02, H * 0.25)], dark, bx, n=32, close=False)
    for i in range(4):   # fins
        f = box(f'{name}_fin{i}', (0.06, 0.6 * R, 1.0), (0, 0, 0.5), dark, root, bev=0.01); f.rotation_euler = (0, 0, i * math.pi / 2 + math.pi / 4)
        f.location = (math.cos(i * math.pi / 2 + math.pi / 4) * R * 1.15, math.sin(i * math.pi / 2 + math.pi / 4) * R * 1.15, 0.5); hybrid.hull(f, 0.01)
    noz = lathe(f'{name}_noz', [(R * 0.35, 0.0), (R * 0.55, -0.5), (R * 0.5, -0.52), (R * 0.3, -0.02)], dark, root, n=32); hybrid.hull(noz, 0.01)
    fm = bpy.data.materials.get('rk_flame_m')
    if not fm:
        fm = bpy.data.materials.new('rk_flame_m'); fm.use_nodes = True; nt = fm.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        out = nt.nodes.new('ShaderNodeOutputMaterial'); lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.4
        from core import _ramp
        col = _ramp(nt, lw.outputs['Facing'], [(0.0, rgb('#fff6d8')), (0.5, rgb('#ffb347')), (1.0, rgb('#ff5a1f'))])
        em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Strength'].default_value = 7; nt.links.new(col.outputs[0], em.inputs['Color'])
        nt.links.new(em.outputs[0], out.inputs['Surface'])
    fl = lathe(f'{name}_flame', [(0.0, -0.45), (R * 0.5, -0.55), (R * 0.6, -1.4), (R * 0.35, -2.6), (0.0, -3.4)], fm, root, n=32)
    fl.visible_shadow = False
    return dict(root=root, flame=fl, H=H, R=R)

def puff_mat(): return hybrid.cel('smoke', '#e9e5dc', shade=0.78, k=0.25)

def build_pad():
    W = {}
    hybrid.set_sun(sun)
    ground = toon.toon('pad_ground', '#c9b48a', k=0.3); conc = hybrid.cel('concrete', '#b9b6ae', shade=0.75); steel = hybrid.cel('tower', '#c2452f', shade=0.72)
    box('ground', (300, 300, 0.1), (0, 0, -0.05), ground, bev=0)
    for nm, x in (('big', -4.0), ('small', 4.5)):
        p = box(f'pad_{nm}', (5.0, 5.0, 0.6), (x, 6.0, 0.3), conc, bev=0.05); hybrid.hull(p, 0.02)
        tw = empty(f'tower_{nm}', (x + 2.6, 6.0, 0.6))
        for dx, dy in ((-0.5, -0.5), (0.5, -0.5), (-0.5, 0.5), (0.5, 0.5)):
            c = box(f'tw_{nm}{dx}{dy}', (0.12, 0.12, 9.5), (dx, dy, 4.75), steel, tw, bev=0.01); hybrid.hull(c, 0.008)
        for k in range(9):
            for dy in (-0.5, 0.5):
                c = box(f'tw_{nm}h{k}{dy}', (1.1, 0.08, 0.08), (0, dy, 0.6 + k * 1.05), steel, tw, bev=0.005)
    W['big'] = rocket('rk_big', (-4.0, 6.0, 1.1), True); W['small'] = rocket('rk_small', (4.5, 6.0, 1.1), False)
    for r in (W['big'], W['small']): r['flame'].hide_render = True
    # sign: "MARS ->" pointing far away, our own art
    from PIL import Image, ImageDraw, ImageFont
    sp = os.path.join(os.environ.get('TOON3D_CACHE', '/tmp/toon3d_cache'), 'screens', 'sign_mars.png'); os.makedirs(os.path.dirname(sp), exist_ok=True)
    if not os.path.exists(sp):
        im = Image.new('RGB', (900, 300), (245, 236, 210)); d = ImageDraw.Draw(im)
        d.text((60, 60), 'MARS', font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 150), fill=(180, 50, 30))
        d.polygon([(560, 100), (760, 100), (760, 50), (860, 150), (760, 250), (760, 200), (560, 200)], fill=(180, 50, 30)); im.save(sp)
    wood = hybrid.cel('signwood', '#8a5f3c', shade=0.72)
    post = box('sign_post', (0.12, 0.12, 2.2), (7.6, 2.6, 1.1), wood, bev=0.01); hybrid.hull(post, 0.01)
    bd = box('sign_board', (1.8, 0.08, 0.6), (7.6, 2.55, 2.1), wood, bev=0.02); hybrid.hull(bd, 0.012)
    panel('sign_art', 1.7, 0.55, (7.6, 2.5, 2.1), (0, 0, 0), screen_mat('sign_m', sp, 0.85))
    # bushes + clouds for depth
    bush = hybrid.cel('bush', '#5f9a48', shade=0.7); cloud = hybrid.cel('cloud', '#ffffff', shade=0.85, k=0.2); rnd = random.Random(3)
    for i in range(14):
        x = rnd.uniform(-16, 16); y = rnd.uniform(9, 30)
        b = ball(f'bush{i}', rnd.uniform(0.5, 1.2), (x, y, 0.3), bush, None, scale=(1.3, 1, 0.8)); hybrid.hull(b, 0.02)
    for i in range(6):
        cx, cy, cz = rnd.uniform(-30, 30), rnd.uniform(60, 90), rnd.uniform(14, 30)
        for k in range(4):
            ball(f'cloud{i}_{k}', rnd.uniform(2.5, 4.5), (cx + k * 3.2 - 5, cy, cz + rnd.uniform(-0.8, 0.8)), cloud, None, scale=(1.4, 1, 0.8))
    W['puffs'] = []
    pm = puff_mat()
    for i in range(10):
        p = ball(f'puff{i}', 0.42, (0, 0, -50), pm, None, seg=24); hybrid.hull(p, 0.03); W['puffs'].append(p)
    return W

def puffs(W, rk, t, t0, rate=0.12, n=10, life=1.4, grow=1.6):
    """Smoke puffs from a rocket's base after t0: each grows, drifts out and up, then is parked away."""
    base = rk['root'].location
    for i, p in enumerate(W['puffs'][:n]):
        born = t0 + i * rate; u = (t - born) / life
        if u < 0 or u > 1: p.location = (0, 0, -50); continue
        a = i * 2.39996; r = 0.6 + 2.2 * ease(u)
        p.location = (base.x + math.cos(a) * r, base.y + math.sin(a) * r * 0.6 - 0.5, base.z - 0.2 + 1.2 * u)
        s = (0.5 + grow * ease(min(1, u * 1.6))) * (1 - 0.6 * max(0, u - 0.7) / 0.3); p.scale = (s, s, s * 0.85)

# ===================================================================== CAST + POSES
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_GRIP = {'spine': (-14, 0, 0), 'neck': (8, 0, 0), 'shoulder.L': (-58, 0, 8), 'elbow.L': (-28, 0, 0), 'shoulder.R': (-58, 0, -8), 'elbow.R': (-28, 0, 0)}
P_PRAY = {'shoulder.L': (-62, 0, -24), 'elbow.L': (-105, 0, 0), 'shoulder.R': (-62, 0, 24), 'elbow.R': (-105, 0, 0), 'neck': (-4, 0, 0)}
P_CHEER = {'spine': (6, 0, 0), 'shoulder.L': (-150, 0, 48), 'elbow.L': (-10, 0, 0), 'shoulder.R': (-150, 0, -48), 'elbow.R': (-10, 0, 0),
           'hip.L': (-8, 0, 4), 'hip.R': (6, 0, -4)}
P_CROUCH = {'spine': (-12, 0, 0), 'shoulder.L': (25, 0, 14), 'elbow.L': (-30, 0, 0), 'shoulder.R': (25, 0, -14), 'elbow.R': (-30, 0, 0),
            'hip.L': (-35, 0, 4), 'hip.R': (-35, 0, -4), 'knee.L': (60, 0, 0), 'knee.R': (60, 0, 0)}
P_FIST = {'spine': (4, 0, 0), 'shoulder.L': (-35, 0, -10), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-120, 0, -70), 'elbow.R': (-60, 0, 0)}
P_LOOKUP = dict(P_IDLE, **{'neck': (16, 0, 0), 'spine': (4, 0, 0)})
P_FACEPALM = dict(P_IDLE, **{'shoulder.R': (-100, 0, 28), 'elbow.R': (-118, 0, 0), 'neck': (-12, 0, 0), 'spine': (-6, 0, 0)})
P_SHRUG = {'shoulder.L': (-30, 0, 42), 'elbow.L': (-80, 0, 0), 'shoulder.R': (-30, 0, -42), 'elbow.R': (-80, 0, 0), 'neck': (0, 0, 8)}
P_HIPS = {'shoulder.L': (12, 0, 40), 'elbow.L': (-95, 0, 0), 'shoulder.R': (12, 0, -40), 'elbow.R': (-95, 0, 0), 'spine': (3, 0, 0)}
P_THUMB = dict(P_IDLE, **{'shoulder.R': (-125, 0, 18), 'elbow.R': (-115, 0, 0)})
P_IDEA = dict(P_IDLE, **{'shoulder.R': (-165, 0, -12), 'elbow.R': (-25, 0, 0)})

ROOM = {'03': dict(img=lambda: screens.plan(), glow='#7fd8ff', mon=160, emit=0.6),
        '07': dict(img=lambda: screens.wall(countdown='T-00:00:05', status='MARS ORBIT INSERTION', state='wait'), glow='#ffc46a', mon=160, emit=0.55),
        '08': dict(img=lambda: screens.wall(countdown='00:00:00', status='ORBIT ACHIEVED', state='done'), glow='#7dffb0', mon=220, emit=0.7),
        '09': dict(img=lambda: screens.message(['FIRST ASIAN NATION AT MARS', 'FIRST TRY'], tick=True), glow='#7dffb0', mon=220, emit=0.7),
        '10': dict(img=lambda: screens.bars('MISSION COST', [('MARS MISSION', 0.55, screens.GREEN, '$73M'), ('SPACE MOVIE "GRAVITY"', 0.85, screens.AMBER, 'MORE')]),
                   glow='#ffd98a', mon=220, emit=0.7),
        '11': dict(img=lambda: screens.bars('HOW LONG IT LASTED', [('BUILT FOR', 0.07, screens.AMBER, '6 MONTHS'), ('LASTED', 0.8, screens.GREEN, '~8 YEARS')]),
                   glow='#7dffb0', mon=220, emit=0.7)}

def build_cast():
    C = {}
    if SET == 'pad':
        C['dev'] = hybrid.character('dev', (-1.5, -1.0, 0), math.radians(-15), 'dev')
    elif SHOT == '03':
        C['asha'] = hybrid.character('asha', (-0.15, 0.25, 0), math.radians(8), 'asha')
        bulb_m = emissive('bulb', '#ffe27a', 6.0); C['bulb'] = empty('bulb', (-0.15, 0.25, 2.18))
        b = ball('bulb_glass', 0.11, (0, 0, 0.05), bulb_m, C['bulb']); hybrid.hull(b, 0.008)
        s = cyl('bulb_base', 0.05, 0.07, (0, 0, -0.07), hybrid.cel('bulbbase', '#8a8f9c', shade=0.7), C['bulb'], n=16); hybrid.hull(s, 0.006)
        for i in range(6):   # little "ping" lines around the bulb
            a = i * math.pi / 3 + 0.3
            r = box(f'ping{i}', (0.012, 0.012, 0.07), (math.cos(a) * 0.2, 0, 0.05 + math.sin(a) * 0.2), bulb_m, C['bulb'], rot=(0, -a + math.pi / 2, 0), bev=0)
    elif SHOT == '07':
        C['dev'] = hybrid.character('dev', (0.35, -0.12, 0), math.radians(-8), 'dev')
        C['asha'] = hybrid.character('asha', (-0.42, 0.5, 0), math.radians(12), 'asha')
    else:
        C['dev'] = hybrid.character('dev', (0.45, -0.05, 0.0), math.radians(-14), 'dev')
        C['asha'] = hybrid.character('asha', (-0.6, 0.35, 0), math.radians(16), 'asha')
        if SHOT == '08':
            paper = hybrid.cel('paper', '#f4f1e8', shade=0.82); rnd = random.Random(7); C['papers'] = []
            for i in range(14):
                x = rnd.choice((-1, 1)) * rnd.uniform(0.3, 1.9)
                p = box(f'flying{i}', (0.21, 0.297, 0.003), (x, -0.8, 0.78), paper, bev=0)
                C['papers'].append((p, dict(x=x, y=rnd.uniform(-0.9, -0.5), vx=rnd.uniform(-0.6, 0.6) + 0.25 * math.copysign(1, x),
                                            vy=rnd.uniform(0.2, 1.0), vz=rnd.uniform(3.6, 4.8), t0=rnd.uniform(0.42, 0.6),
                                            spin=(rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-4, 4)))))
    return C

def put(R, P, hands=('fist', 'fist'), **face):
    hybrid.pose(R, P); hybrid.hand(R, 'L', hands[0]); hybrid.hand(R, 'R', hands[1]); hybrid.set_face(R, **face)

def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]

# ===================================================================== ACTING (t = seconds into the shot)
def act(C, W, t):
    if SHOT in ('01', '12'):
        pr = W['probe']['root']; pr.rotation_euler = (math.radians(8 + 3 * math.sin(t * 0.7)), math.radians(-12), math.radians(32 + 6 * t))
        if SHOT == '12': pr.location = (-1.5 + 0.6 * t, 2.0, 0.6)
    elif SHOT == '07b':
        flame(W['probe'], seg(t, 0.15, 0.35), t)
    elif SHOT == '04':
        slot = (DUR - 0.3) / len(APO); i = min(len(APO) - 1, int(t / slot)); u = min(1.0, (t - i * slot) / slot)
        for k, o in enumerate(W['rings']):
            o.data.bevel_factor_end = 1.0 if k < i else (u if k == i else 0.0); o.hide_render = k > i or (k == i and u < 0.01)
        th = math.pi + math.tau * u; p = ring_pos(i, th); v = ring_pos(i, th + 0.01) - p
        W['probe']['root'].location = p + Vector((0, 0, 0.25)); probe_aim(W['probe'], v)
        d = abs(((th - math.pi) + math.pi) % math.tau - math.pi); flame(W['probe'], 1.0 - seg(d, 0.35, 0.7), t)
    elif SHOT == '05':
        for o in W['rings']: o.data.bevel_factor_end = 1.0
        dist = 3.0 * t + 3.0 * t * t; dirv = Vector((1.0, 0.45, 0.06)).normalized()
        W['probe']['root'].location = Vector((0, -RP, 0.25)) + dirv * dist; probe_aim(W['probe'], dirv)
        flame(W['probe'], 1.0, t); W['probe']['flame'].scale = tuple(x * 1.5 for x in W['probe']['flame'].scale)
    elif SHOT == '06':
        W['probe']['root'].rotation_euler = (math.radians(70), math.radians(10 * t), math.radians(40 + 4 * t))
    elif SHOT == '02':
        d = C['dev']; big, small = W['big'], W['small']
        if t < 3.7:   # big rocket: lights, coughs, dies, tilts; Dev hopeful -> shocked -> facepalm
            on = seg(t, 0.35, 0.5) * (1 - seg(t, 1.45, 1.6)) * (0.6 + 0.4 * abs(math.sin(t * 23)))
            big['root'].hide_render = False; small['root'].location.z = 1.1
            big['flame'].hide_render = on < 0.05; big['flame'].scale = (max(on, 0.01),) * 3
            sh = wobble(t, 41, 0.012) * seg(t, 0.8, 0.9) * (1 - seg(t, 1.6, 1.7)); tilt = math.radians(3.5) * seg(t, 1.6, 2.2)
            big['root'].rotation_euler = (sh, tilt + sh, 0)
            puffs(W, big, t, 0.4, rate=0.13, n=10, life=1.6, grow=2.2)
            if t < 2.3:   put(d, P_LOOKUP, ('fist', 'fist'), expr='smiling', gaze=(0.2, 0.9))
            elif t < 2.6: put(d, P_LOOKUP, ('open', 'open'), expr='surprised', gaze=(0.0, 0.8))
            else:         put(d, hybrid.blend(P_LOOKUP, P_FACEPALM, seg(t, 2.6, 2.85)), ('fist', 'open'), expr='confused', blink=1.0 if t > 2.85 else 0.0)
        else:         # small rocket: lights, strains up a little, sinks back; Dev shrugs
            u = t - 3.7
            on = seg(u, 0.2, 0.4) * (1 - seg(u, 3.0, 3.3)) * (0.85 + 0.15 * abs(math.sin(u * 29)))
            small['flame'].hide_render = on < 0.05; small['flame'].scale = (max(on, 0.01),) * 3
            lift = 0.45 * seg(u, 0.6, 1.8) * (1 - seg(u, 2.4, 3.2))
            small['root'].location.z = 1.1 + lift + wobble(u, 37, 0.02) * on
            small['root'].rotation_euler = (wobble(u, 23, 0.02) * on, wobble(u, 31, 0.02) * on, 0)
            puffs(W, small, u, 0.25, rate=0.18, n=10, life=1.8, grow=1.6)
            d['root'].location = (2.0, -1.2, 0); d['root'].rotation_euler = (0, 0, math.radians(18))
            if u < 1.9:   put(d, P_LOOKUP, ('fist', 'fist'), expr='neutral', gaze=(-0.3, 0.8))
            elif u < 2.4: put(d, P_LOOKUP, ('fist', 'fist'), expr='confused', gaze=(-0.2, 0.6))
            else:         put(d, hybrid.blend(P_IDLE, P_SHRUG, seg(u, 2.4, 2.7)), ('open', 'open'), expr='confused', gaze=(0.0, 0.0), mouth='grit' if u > 3.0 else None)
    elif SHOT == '03':
        a = C['asha']; pop = seg(t, 0.55, 0.75); over = 1 + 0.25 * math.sin(min(1, max(0, (t - 0.55) / 0.35)) * math.pi)
        C['bulb'].scale = (max(0.001, pop * over),) * 3; C['bulb'].hide_render = pop <= 0.001
        for ch in C['bulb'].children: ch.hide_render = pop <= 0.001
        if t < 0.5:   put(a, dict(P_IDLE, **{'neck': (6, 0, 0)}), ('fist', 'fist'), expr='confused', gaze=(0.4, 0.5))
        elif t < 0.8: put(a, hybrid.blend(P_IDLE, P_IDEA, seg(t, 0.5, 0.7)), ('fist', 'open'), expr='surprised', gaze=(0.0, 0.6))
        else:         put(a, P_IDEA, ('fist', 'open'), expr='happy', mouth='grin')
    elif SHOT == '07':   # T-5 .. T-1: Dev grips and trembles, eyes dart; Asha blinks, then leans in, jaw clenched
        n = max(1, 5 - int(t / 0.84))
        img = bpy.data.images.load(screens.wall(countdown=f'T-00:00:0{n}', status='MARS ORBIT INSERTION', state='wait'), check_existing=True)
        bpy.data.materials['big_m'].node_tree.nodes['IMG'].image = img
        d = C['dev']; P = dict(P_GRIP); tr = wobble(t, 47, 1.2)
        P['shoulder.L'] = (-58 + tr, 0, 8); P['shoulder.R'] = (-58 - tr, 0, -8); P['spine'] = (-14 - 5 * seg(t, 3.0, 3.6), 0, 0)
        gz = ((0.35, -0.35), (-0.35, -0.3), (0.3, -0.25), (0.0, -0.1))[min(3, int(t / 1.0))]
        put(d, P, ('fist', 'fist'), expr='surprised', mouth='grit' if t < 3.5 else 'O', gaze=gz, blink=1.0 if 1.6 < t < 1.68 else 0.0)
        a = C['asha']; P = dict(P_PRAY); lean = seg(t, 2.6, 3.1); P['spine'] = (-7 * lean, 0, 0); P['neck'] = (-4 + 6 * lean, 0, 0)
        put(a, P, ('open', 'open'), expr='confused' if t < 2.6 else 'surprised', mouth=None if t < 2.6 else 'grit',
            gaze=(0.25, -0.2) if t < 2.6 else (0.1, -0.35), blink=1.0 if (0.9 < t < 0.98 or 2.2 < t < 2.28) else 0.0)
    elif SHOT == '08':   # 00:00:00 - freeze, crouch, JUMP, papers fly, fist pumps, wink, settle into laughter
        d, a = C['dev'], C['asha']
        if t < 0.3:    Pd = dict(P_IDLE); fd = dict(expr='surprised', mouth='O', gaze=(0, 0.2)); dz = 0.0
        elif t < 0.42: k = seg(t, 0.3, 0.42); Pd = hybrid.blend(P_IDLE, P_CROUCH, k); fd = dict(expr='surprised', mouth='grit'); dz = -0.07 * k
        elif t < 0.82: k = (t - 0.42) / 0.4; Pd = hybrid.blend(P_CROUCH, P_CHEER, ease(k / 0.4)); fd = dict(expr='happy', mouth='shout'); dz = 0.22 * math.sin(math.pi * k)
        elif t < 0.95:
            k = (t - 0.82) / 0.13; Pd = hybrid.blend(P_CHEER, dict(P_CHEER, **{'hip.L': (-20, 0, 4), 'hip.R': (-20, 0, -4), 'knee.L': (35, 0, 0), 'knee.R': (35, 0, 0)}), math.sin(math.pi * k))
            fd = dict(expr='happy', mouth='shout'); dz = -0.05 * math.sin(math.pi * k)
        else:
            Pd = dict(P_CHEER); w = 10 * math.sin((t - 0.95) * 11); Pd['shoulder.L'] = (-150, 0, 48 + w); Pd['shoulder.R'] = (-150, 0, -48 + w)
            fd = dict(expr='happy', mouth=talk(t, 8)); dz = 0.0
        put(d, Pd, ('open', 'open') if t >= 0.42 else ('fist', 'fist'), **fd); d['root'].location.z = dz
        if t < 0.35: put(a, P_PRAY, ('open', 'open'), expr='surprised', mouth='O', gaze=(0.1, 0.2))
        else:
            k = seg(t, 0.35, 0.53); pump = max(0.0, math.sin((t - 0.53) * 16)) if 0.53 < t < 1.3 else 0.0
            Pa = hybrid.blend(P_PRAY, P_FIST, k); Pa['elbow.R'] = (-55 - 40 * pump, 0, 0)
            fa = dict(expr='happy', wink='L') if 0.95 < t < 1.35 else dict(expr='happy', mouth='grin' if t < 1.4 else talk(t, 7))
            put(a, Pa, ('fist', 'fist'), **fa)
        for p, q in C['papers']:
            u = max(0.0, t - q['t0'])
            z = 0.776 if u <= 0 else 0.78 + q['vz'] * u - 3.2 * u * u
            p.location = (q['x'] + q['vx'] * u, q['y'] + q['vy'] * u, z)
            p.rotation_euler = tuple(w * u for w in q['spin']); p.hide_render = u > 0.3 and z < 0.5
    elif SHOT == '09':   # FIRST ASIAN NATION / FIRST TRY: Dev thumbs back at the screen, Asha hands on hips, nodding
        d, a = C['dev'], C['asha']
        put(d, hybrid.blend(P_IDLE, P_THUMB, seg(t, 0.3, 0.6)), ('fist', 'thumb'), expr='happy', mouth='grin' if t < 3.5 else talk(t, 6), blink=1.0 if 2.4 < t < 2.48 else 0.0)
        Pa = dict(P_HIPS); Pa['neck'] = (6 * math.sin(t * 7) * (1 - seg(t, 2.0, 2.6)), 0, 0)
        put(a, hybrid.blend(P_IDLE, Pa, seg(t, 0.2, 0.5)), ('fist', 'fist'), expr='confident' if t < 3.0 else 'happy', blink=1.0 if 1.3 < t < 1.38 or 4.6 < t < 4.68 else 0.0)
    elif SHOT == '10':   # cost: Dev double-take at the bars, then laughs; Asha shrugs, wink
        d, a = C['dev'], C['asha']
        if t < 3.3:   put(d, P_IDLE, ('fist', 'fist'), expr='smiling', gaze=(-0.3, 0.6) if t < 1.5 else (0.2, 0.2))
        elif t < 3.7: put(d, P_IDLE, ('open', 'open'), expr='surprised', mouth='O', gaze=(0.0, 0.3))
        else:         put(d, dict(P_IDLE, spine=(-6 * abs(math.sin(t * 5)), 0, 0)), ('fist', 'fist'), expr='happy', mouth=talk(t, 10))
        put(a, hybrid.blend(P_IDLE, P_SHRUG, seg(t, 2.0, 2.4)), ('fist', 'fist') if t < 2.0 else ('open', 'open'),
            **(dict(expr='confident', wink='R') if 3.9 < t < 4.4 else dict(expr='smiling' if t < 2.0 else 'confident')))
    elif SHOT == '11':   # 6 months -> 8 years: Asha proud, Dev wipes a happy tear (hand to face), they grin at each other
        d, a = C['dev'], C['asha']
        put(a, hybrid.blend(P_IDLE, P_HIPS, seg(t, 0.2, 0.5)), ('fist', 'fist'), expr='smiling' if t < 1.8 else 'happy', gaze=(0.0, 0.0) if t < 3.3 else (0.8, 0.0))
        Pd = hybrid.blend(P_IDLE, P_FACEPALM, 0.65 * seg(t, 1.8, 2.1) * (1 - seg(t, 3.0, 3.3)))
        put(d, Pd, ('fist', 'open'), expr='happy', blink=1.0 if 2.1 < t < 3.0 else 0.0, gaze=(0.0, 0.0) if t < 3.3 else (-0.8, 0.0))

# ===================================================================== CAMERAS (one lens per shot, always moving)
CAM = None
def camera(t):
    global CAM
    def put_cam(p, lk, lens, fstop=None, focus=None, ink=1.0):
        global CAM
        if CAM is None: CAM = look.camera(p, lk, lens=lens, fstop=fstop, focus=focus)
        look.aim(CAM, p, lk); CAM.data.lens = lens
        if fstop: CAM.data.dof.use_dof = True; CAM.data.dof.aperture_fstop = fstop; CAM.data.dof.focus_distance = focus
        hybrid.set_ink_scale(ink)
    V = Vector
    if SHOT == '01':
        if t < 2.9: u = seg(t, 0, 2.9); put_cam(V((-3.6, -7.0, -0.7)).lerp(V((-3.1, -6.1, -0.55)), u), (0.3, 0.0, 0.5), 30, ink=1.2)
        else:       u = seg(t, 2.9, DUR); put_cam(V((5.6, -6.6, -0.3)).lerp(V((5.0, -6.0, -0.4)), u), (0.0, 0.3, -0.2), 32, ink=1.1)
    elif SHOT == '07b':
        u = seg(t, 0, DUR); sh = V((wobble(t, 31, 0.03), 0, wobble(t, 37, 0.03))) * seg(t, 0.15, 0.35)
        put_cam(V((-5.2, -3.2, 0.4)).lerp(V((-4.6, -2.8, 0.35)), u) + sh, (0.4, 0.4, -0.3), 34, ink=1.2)
    elif SHOT == '12':
        u = seg(t, 0, DUR); put_cam(V((-9.0, -15.0, 1.2)).lerp(V((-8.2, -13.8, 1.0)), u), (1.5, 6.0, -2.5), 30, ink=1.2)
    elif SHOT == '04':
        u = seg(t, 0, DUR); put_cam(V((3.4, -12.5, 11.0)).lerp(V((4.6, -17.5, 15.5)), u), V((-0.3, 4.5, -1.0)).lerp(V((-0.3, 7.5, -1.0)), u), 26, ink=1.3)
    elif SHOT == '05':
        p = W['probe']['root'].location.copy(); put_cam(p + V((5.5, -5.5, 2.4)) + V((0.0, 0.0, 0.3 * t)), p + V((-2.5, 1.5, -0.8)), 26, ink=1.2)
    elif SHOT == '06':
        a = math.radians(-40 + 12 * t); put_cam(V((math.sin(a) * 6.5, -math.cos(a) * 6.5, 1.5)), (0, 0, 0), 32, ink=1.1)
    elif SHOT == '02':
        if t < 1.9:   u = seg(t, 0, 1.9); put_cam(V((-8.5, -9.5, 1.0)).lerp(V((-8.0, -8.8, 1.1)), u), (-4.0, 6.0, 4.6), 24, ink=1.3)
        elif t < 3.7: u = seg(t, 1.9, 3.7); put_cam(V((-0.6, -4.6, 1.35)).lerp(V((-0.7, -4.2, 1.4)), u), (-2.2, 6.0, 3.0), 30, 4.0, 3.7, ink=1.0)
        else:         u = seg(t, 3.7, DUR); put_cam(V((0.6, -5.2, 1.3)).lerp(V((0.9, -4.7, 1.35)), u), (4.0, 6.0, 3.4), 28, 4.0, 4.4, ink=1.0)
    elif SHOT == '03':
        u = seg(t, 0, DUR); put_cam(V((0.55, -2.7, 1.45)).lerp(V((0.45, -2.4, 1.48)), u), (-0.55, 1.5, 1.55), 32, 4.0, 2.9, ink=0.95)
    elif SHOT == '07':
        u = seg(t, 0, DUR); put_cam(V((0.28, -3.15, 1.4)).lerp(V((0.16, -2.6, 1.42)), u), (-0.1, 5.8, 2.45), 36, 4.0, 3.0, ink=0.95)
    elif SHOT == '08':
        u = seg(t, 0.35, 0.95); put_cam(V((-0.3, -2.8, 1.18)).lerp(V((-0.25, -2.5, 1.12)), u), (0.05, 3.0, 2.05 + 0.15 * u), 30, 4.0, 2.9, ink=1.0)
    elif SHOT == '09':
        u = seg(t, 0, DUR); put_cam(V((0.1, -3.6, 1.3)).lerp(V((0.0, -3.0, 1.35)), u), (-0.05, 5.8, 2.7), 32, 4.0, 3.3, ink=1.0)
    elif SHOT == '10':
        u = seg(t, 0, DUR); put_cam(V((-0.75, -3.0, 1.38)).lerp(V((-0.65, -2.65, 1.4)), u), (0.5, 5.8, 2.6), 34, 4.0, 3.2, ink=0.95)
    elif SHOT == '11':
        u = seg(t, 0, DUR); put_cam(V((0.7, -3.0, 1.38)).lerp(V((0.6, -2.65, 1.4)), u), (-0.7, 5.8, 2.6), 34, 4.0, 3.2, ink=0.95)

# ===================================================================== BUILD + RENDER
C = {}
if SET in ('mars', 'earth', 'deep'): W = build_space(); hybrid.set_emit(1.0)
elif SET == 'pad': W = build_pad(); C = build_cast(); hybrid.set_emit(1.0)
else:
    R_ = ROOM[SHOT]; W = build_room(R_['img'](), R_['glow'], R_['mon'], whiteboard=SHOT == '03'); C = build_cast(); hybrid.set_emit(R_['emit'])
if MODE == 'still':
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0; frames = [round(T * FPS)]
    FR = os.environ.get('OUTDIR', out_dir('mangalyaan', 'stills'))
else:
    f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF
    frames = range(f0, min(f1, NF)); FR = os.environ.get('OUTDIR', out_dir('mangalyaan', 'frames', SHOT))
import time
DEADLINE = float(os.environ.get('DEADLINE', 0))      # epoch s: stop cleanly before a frame that would overrun it
last_dt = 0.0
for f in frames:
    p = os.path.join(FR, f'{SHOT}_{f:04d}.png' if MODE == 'still' else f'{f:04d}.png')
    if MODE == 'shot' and os.path.exists(p) and not os.environ.get('FORCE'): continue      # resumable
    if DEADLINE and time.time() + last_dt * 1.2 > DEADLINE:
        print('DEADLINE', SHOT, f, flush=True); break
    t0 = time.time()
    t = f / FPS; act(C, W, t); camera(t); sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(p)
    last_dt = time.time() - t0
    print('FRAME', SHOT, f, 't', round(t, 3), flush=True)
else:
    if MODE == 'shot' and len(frames) == NF: open(os.path.join(FR, '.done'), 'w').write('ok')
