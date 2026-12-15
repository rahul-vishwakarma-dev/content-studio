# Mangalyaan (India's Mars Orbiter Mission) - toon3d film. Gate 1 = stills of shots 1, 4, 7, 8 (see README shot plan).
#   python productions/mangalyaan/scene.py still <shot> [t]      e.g. still 7 1.0   (fast check: SPP=8 PCT=25)
# Sets: 'space' (shots 1, 4: starfield, Mars, Earth, orbit trails, our own probe) and 'room' (shots 7, 8: night control room).
# Characters: Asha + Dev (fictional scientists, hybrid.CHARACTERS). No real people, no real agency logos or mission patches.
import os, sys, math, random
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
from core import *; import look, toon, hybrid, space
from paths import out_dir
import screens

FILM = 'mangalyaan'
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
# 4.5 s SAMPLE (gate 2): countdown tension -> the burn at Mars -> capture + cheer. (shot, first global frame, end frame)
SAMPLE = [(7, 0, 45), (5, 45, 75), (8, 75, 135)]
if MODE == 'sample':          # python scene.py sample <f0> <f1>   (range must sit inside one shot; see SAMPLE)
    F0, F1 = int(sys.argv[2]), int(sys.argv[3])
    SHOT, S0, S1 = next((sh, a, b) for sh, a, b in SAMPLE if a <= F0 < b); F1 = min(F1, S1); T = 0.0
else:
    SHOT = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    T = float(sys.argv[3]) if len(sys.argv) > 3 else 1.0
SET = 'space' if SHOT in (1, 4, 5, 6, 9) else 'room'

def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)

reset()
if SET == 'space':
    sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=22, sun_azim=-130, strength=5.0, exposure=0.55)
else:
    sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=12, sun_azim=170, strength=0.5, exposure=0.35)
    sun.data.color = rgb('#9fb8ff')[:3]
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = 30
sc.cycles.transparent_max_bounces = 16
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])

# ===================================================================== SPACE SET
def build_space():
    hybrid.set_sun(sun); space.space_world(stars=1.0)
    W = {}
    if SHOT in (1, 5):
        W['mars'] = space.planet('mars', 36.0, 'mars', (22.0, 44.0, -46.0), rot=(math.radians(-55), 0, 0))
        W['probe'] = space.probe('probe', (0, 0, 0), (math.radians(8), math.radians(-12), math.radians(32)), s=1.0)
        W['probe']['flame'].hide_render = SHOT == 1
    else:   # shot 4: Earth and the orbit-raising rings (perigee fixed, apogee grows each loop)
        W['earth'] = space.planet('earth', 5.0, 'earth', (0, 0, 0), clouds=True, rot=(math.radians(-50), 0, math.radians(30)))
        rp = 6.0; rings = []
        for i, ra in enumerate((8.5, 11.5, 15.5, 21.0, 28.0)):      # apogee grows towards +Y, perigee stays at -Y
            a = (rp + ra) / 2; c = a - rp; b = math.sqrt(rp * ra)
            col = '#ffd27a' if i < 4 else '#ffef9a'
            o = space.orbit_ring(f'ring{i}', a, b, col, thick=0.035 + 0.01 * i, loc=(0, c, 0), rot=(0, 0, math.radians(90)), strength=1.2 + 1.6 * i)
            rings.append(o)
        W['rings'] = rings
        pr = space.probe('probe', (0.4, -rp - 0.05, 0.35), (0, math.radians(90), math.radians(-8)), s=0.6)
        pr['flame'].scale = (1.2, 1.2, 1.6); W['probe'] = pr
    return W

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

def build_room(state='wait'):
    W = {}
    # room shell: dark blue-grey floor, back wall with the big status screen, ceiling light strips
    flo = toon.toon('room_floor', '#27303f', k=0.35); wall = toon.toon('room_wall', '#2e3a52', k=0.35); trim = hybrid.cel('trim', '#3d4c6b', shade=0.7)
    box('floor', (24, 24, 0.1), (0, 0, -0.05), flo, bev=0)
    box('backwall', (24, 0.2, 7), (0, 6.0, 3.5), wall, bev=0)
    for x in (-7.5, 7.5): box(f'sidewall{x}', (0.2, 24, 7), (x, 0, 3.5), wall, bev=0)
    box('ceiling', (24, 24, 0.1), (0, 0, 5.2), wall, bev=0)
    for i in range(4):
        st = box(f'lightstrip{i}', (3.2, 0.18, 0.04), (-4.5 + i * 3, 1.5, 5.12), emissive('strip', '#cfe0ff', 4.0), bev=0)
    sw = 'done' if state == 'done' else 'wait'
    big = screens.wall(countdown='00:00:00' if sw == 'done' else 'T-00:00:12', status='ORBIT ACHIEVED' if sw == 'done' else 'MARS ORBIT INSERTION', state=sw)
    frame = box('bigscreen_frame', (6.7, 0.12, 3.95), (0, 5.85, 2.9), trim, bev=0.03); hybrid.hull(frame, 0.02)
    W['big'] = panel('bigscreen', 6.4, 3.6, (0, 5.78, 2.9), (0, 0, 0), screen_mat('big_m', big, 2.0))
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
    area('monitor_glow', (0.2, -1.2, 1.25), (math.radians(80), 0, 0), (3.0, 0.4), 160 if state != 'done' else 220, '#7fd8ff')
    area('bigscreen_glow', (0, 5.4, 2.9), (math.radians(-90), 0, 0), (6.0, 3.4), 500, '#ffc46a' if state != 'done' else '#7dffb0')
    area('lamp', (-2.2, -0.2, 2.6), (0, 0, 0), (0.8, 0.8), 120, '#ffcf8a')
    # world: deep night blue
    w = sc.world.node_tree
    for n in list(w.nodes):
        if n.type == 'TEX_SKY': w.nodes.remove(n)
    w.nodes['Background'].inputs[0].default_value = rgb('#0b1222'); w.nodes['Background'].inputs[1].default_value = 0.5
    # cel band direction = the monitors in front of the characters (slightly from screen left)
    sun.rotation_euler = (math.radians(70), 0, math.radians(200)); hybrid.set_sun(sun)
    return W

# ===================================================================== CHARACTERS + ACTING
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
# Dev leans on the console, both hands gripping its edge; Asha's hands pressed together at her chin
P_GRIP = {'spine': (-14, 0, 0), 'neck': (8, 0, 0), 'shoulder.L': (-58, 0, 8), 'elbow.L': (-28, 0, 0), 'shoulder.R': (-58, 0, -8), 'elbow.R': (-28, 0, 0)}
P_PRAY = {'shoulder.L': (-62, 0, -24), 'elbow.L': (-105, 0, 0), 'shoulder.R': (-62, 0, 24), 'elbow.R': (-105, 0, 0), 'neck': (-4, 0, 0)}
P_CHEER = {'spine': (6, 0, 0), 'shoulder.L': (-150, 0, 48), 'elbow.L': (-10, 0, 0), 'shoulder.R': (-150, 0, -48), 'elbow.R': (-10, 0, 0),
           'hip.L': (-8, 0, 4), 'hip.R': (6, 0, -4)}
P_CROUCH = {'spine': (-12, 0, 0), 'shoulder.L': (25, 0, 14), 'elbow.L': (-30, 0, 0), 'shoulder.R': (25, 0, -14), 'elbow.R': (-30, 0, 0),
            'hip.L': (-35, 0, 4), 'hip.R': (-35, 0, -4), 'knee.L': (60, 0, 0), 'knee.R': (60, 0, 0)}
P_FIST = {'spine': (4, 0, 0), 'shoulder.L': (-35, 0, -10), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-120, 0, -70), 'elbow.R': (-60, 0, 0)}

def build_cast(state):
    C = {}
    if state == 'wait':
        C['dev'] = hybrid.character('dev', (0.35, -0.12, 0), math.radians(-8), 'dev')
        C['asha'] = hybrid.character('asha', (-0.42, 0.5, 0), math.radians(12), 'asha')
    else:
        C['dev'] = hybrid.character('dev', (0.45, -0.05, 0.0), math.radians(-14), 'dev')
        C['asha'] = hybrid.character('asha', (-0.6, 0.35, 0), math.radians(16), 'asha')
        paper = hybrid.cel('paper', '#f4f1e8', shade=0.82); rnd = random.Random(7); C['papers'] = []
        for i in range(14):   # thrown from the desk at the cheer (positions set per frame in act())
            x = rnd.choice((-1, 1)) * rnd.uniform(0.3, 1.9)
            p = box(f'flying{i}', (0.21, 0.297, 0.003), (x, -0.8, 0.78), paper, bev=0)
            C['papers'].append((p, dict(x=x, y=rnd.uniform(-0.9, -0.5), vx=rnd.uniform(-0.6, 0.6) + 0.25 * math.copysign(1, x),
                                        vy=rnd.uniform(0.2, 1.0), vz=rnd.uniform(3.6, 4.8), t0=rnd.uniform(0.42, 0.6),
                                        spin=(rnd.uniform(-6, 6), rnd.uniform(-6, 6), rnd.uniform(-4, 4)))))
    return C

def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)

def act(C, t):
    """Per-frame acting (local shot time t). Every beat: anticipation -> action -> reaction -> settle."""
    if SHOT == 7:     # T-3 .. T-1: Dev grips and trembles, eyes dart; Asha blinks, then leans in, jaw clenched
        n = 3 if t < 0.5 else (2 if t < 1.0 else 1)
        img = bpy.data.images.load(screens.wall(countdown=f'T-00:00:0{n}', status='MARS ORBIT INSERTION', state='wait'), check_existing=True)
        bpy.data.materials['big_m'].node_tree.nodes['IMG'].image = img
        d = C['dev']; P = dict(P_GRIP); tr = wobble(t, 47, 1.2)
        P['shoulder.L'] = (-58 + tr, 0, 8); P['shoulder.R'] = (-58 - tr, 0, -8); P['spine'] = (-14 - 4 * ease((t - 0.9) / 0.5), 0, 0)
        hybrid.pose(d, P); hybrid.hand(d, 'L', 'fist'); hybrid.hand(d, 'R', 'fist')
        gz = (0.35, -0.35) if t < 0.55 else ((-0.35, -0.3) if t < 1.05 else (0.0, -0.1))
        hybrid.set_face(d, expr='surprised', mouth='grit' if t < 1.1 else 'O', gaze=gz, blink=1.0 if 0.6 < t < 0.68 else 0.0)
        a = C['asha']; P = dict(P_PRAY); lean = ease((t - 0.95) / 0.4)
        P['spine'] = (-7 * lean, 0, 0); P['neck'] = (-4 + 6 * lean, 0, 0)
        hybrid.pose(a, P); hybrid.hand(a, 'L', 'open'); hybrid.hand(a, 'R', 'open')
        hybrid.set_face(a, expr='confused' if t < 0.95 else 'surprised', mouth=None if t < 0.95 else 'grit',
                        gaze=(0.25, -0.2) if t < 0.95 else (0.1, -0.35), blink=1.0 if 0.4 < t < 0.48 else 0.0)
    elif SHOT == 8:   # 00:00:00 - freeze, crouch, JUMP, papers fly, fist pumps, wink, settle into laughter
        d, a = C['dev'], C['asha']
        if t < 0.3:   Pd = dict(P_IDLE); fd = dict(expr='surprised', mouth='O', gaze=(0, 0.2)); dz = 0.0
        elif t < 0.42:   # anticipation: crouch
            k = ease((t - 0.3) / 0.12); Pd = hybrid.blend(P_IDLE, P_CROUCH, k); fd = dict(expr='surprised', mouth='grit'); dz = -0.07 * k
        elif t < 0.82:   # jump: arc up and down
            k = (t - 0.42) / 0.4; Pd = hybrid.blend(P_CROUCH, P_CHEER, ease(k / 0.4)); fd = dict(expr='happy', mouth='shout'); dz = 0.22 * math.sin(math.pi * k)
        elif t < 0.95:   # land: squash
            k = (t - 0.82) / 0.13; Pd = hybrid.blend(P_CHEER, dict(P_CHEER, **{'hip.L': (-20, 0, 4), 'hip.R': (-20, 0, -4), 'knee.L': (35, 0, 0), 'knee.R': (35, 0, 0)}), math.sin(math.pi * k))
            fd = dict(expr='happy', mouth='shout'); dz = -0.05 * math.sin(math.pi * k)
        else:            # settle: arms waving, laughing
            Pd = dict(P_CHEER); w = 10 * math.sin((t - 0.95) * 11)
            Pd['shoulder.L'] = (-150, 0, 48 + w); Pd['shoulder.R'] = (-150, 0, -48 + w)
            fd = dict(expr='happy', mouth='A' if int(t * 9) % 2 else 'E'); dz = 0.0
        hybrid.pose(d, Pd); d['root'].location.z = dz; hybrid.set_face(d, **fd)
        hybrid.hand(d, 'L', 'open' if t >= 0.42 else 'fist'); hybrid.hand(d, 'R', 'open' if t >= 0.42 else 'fist')
        if t < 0.35:  Pa = dict(P_PRAY); fa = dict(expr='surprised', mouth='O', gaze=(0.1, 0.2))
        else:
            k = ease((t - 0.35) / 0.18); pump = max(0.0, math.sin((t - 0.53) * 16)) if t > 0.53 and t < 1.3 else 0.0
            Pa = hybrid.blend(P_PRAY, P_FIST, k); Pa['elbow.R'] = (-55 - 40 * pump, 0, 0)
            fa = dict(expr='happy', wink='L') if 0.95 < t < 1.35 else dict(expr='happy', mouth='grin' if t < 1.4 else ('A' if int(t * 8) % 2 else 'E'))
        hybrid.pose(a, Pa); hybrid.set_face(a, **fa)
        hybrid.hand(a, 'L', 'fist' if t >= 0.35 else 'open'); hybrid.hand(a, 'R', 'fist' if t >= 0.35 else 'open')
        for p, q in C['papers']:   # thrown up, slowed by air, tumbling
            u = max(0.0, t - q['t0'])
            p.location = (q['x'] + q['vx'] * u, q['y'] + q['vy'] * u, 0.78 + q['vz'] * u - 3.2 * u * u if u > 0 else 0.776)
            p.location.z = max(p.location.z, 0.776) if u < 0.3 else p.location.z
            p.rotation_euler = tuple(w * u for w in q['spin'])
            p.hide_render = u > 0 and p.location.z < 0.5

# ===================================================================== SHOTS (t = local shot time)
def shot(t, W=None):
    if SHOT == 1:     # hook: our probe swings in over a huge Mars, low 3/4 angle
        u = ease(t / 3.0); p = Vector((-3.6, -7.0, -0.7)).lerp(Vector((-3.2, -6.3, -0.6)), u)
        cam = look.camera(p, (0.3, 0.0, 0.5), lens=30); ink = 1.2
    elif SHOT == 5:   # the burn at Mars: side-on, flame flickers on, slight camera shake
        u = ease(t / 1.0); sh = Vector((wobble(t, 31, 0.03), 0, wobble(t, 37, 0.03))) * ease((t - 0.15) / 0.2)
        p = Vector((-5.2, -3.2, 0.4)).lerp(Vector((-4.7, -2.9, 0.35)), u) + sh
        cam = look.camera(p, (0.4, 0.4, -0.3), lens=34); ink = 1.2
        if W:
            fl = W['probe']['flame']; k = ease((t - 0.1) / 0.15); f = 1.0 + 0.12 * math.sin(t * 70) + 0.08 * math.sin(t * 113)
            fl.scale = (max(0.01, k) * f, max(0.01, k) * f, max(0.01, k) * (1.0 + 0.25 * (f - 1)) * 1.4); fl.hide_render = k <= 0.0
    elif SHOT == 4:   # orbit raising: behind the probe, the rings sweep away around Earth
        u = ease(t / 3.0); p = Vector((3.4, -12.5, 11.0)).lerp(Vector((3.1, -11.8, 10.4)), u)
        cam = look.camera(p, (-0.3, 4.5, -1.0), lens=26); ink = 1.3
    elif SHOT == 7:   # the countdown: faces lit by monitors, big screen behind them, slow push
        u = ease(t / 1.5); p = Vector((0.28, -3.15, 1.4)).lerp(Vector((0.18, -2.75, 1.42)), u)
        cam = look.camera(p, (-0.1, 5.8, 2.45), lens=36, fstop=4.0, focus=3.0); ink = 0.95
    else:             # capture! wide, slightly low; small upward push on the jump
        u = ease((t - 0.35) / 0.6); p = Vector((-0.3, -2.8, 1.18)).lerp(Vector((-0.25, -2.5, 1.12)), u)
        cam = look.camera(p, (0.05, 3.0, 2.05 + 0.15 * u), lens=30, fstop=4.0, focus=2.9); ink = 1.0
    hybrid.set_ink_scale(ink); return cam

# ===================================================================== BUILD + RENDER
C = {}
if SET == 'space':
    W = build_space(); hybrid.set_emit(1.0)
else:
    st = 'wait' if SHOT == 7 else 'done'
    W = build_room(st); C = build_cast(st); hybrid.set_emit(0.55 if st == 'wait' else 0.7)
if MODE == 'sample':
    FR = os.environ.get('OUTDIR', out_dir(FILM, 'sample_frames'))
    cam = None
    for f in range(F0, F1):
        t = (f - S0) / 30.0
        if C: act(C, t)
        if cam: bpy.data.objects.remove(cam)
        cam = shot(t, W); sc.frame_set(f)
        if not os.environ.get('DRY'): look.render(os.path.join(FR, f'{f:04d}.png'))
        print('FRAME', f, 'SHOT', SHOT, 't', round(t, 3), flush=True)
else:
    if C: act(C, T)
    shot(T, W)
    FR = os.environ.get('OUTDIR', out_dir(FILM, 'stills'))
    if not os.environ.get('DRY'): look.render(os.path.join(FR, f'shot{SHOT:02d}_t{T:.2f}.png'))
    print('SHOT', SHOT, 'T', T, flush=True)
