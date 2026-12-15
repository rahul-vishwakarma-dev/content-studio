# NEW PRODUCTION TEMPLATE (copy this folder to productions/<film_name>/ and edit).
# Shows the toon3d contract every film follows: world -> characters (specs) -> state(t) acting timeline -> shot(t) cameras
# -> render frames. Read the Notion "Production Bible" first; follow the stills -> 4.5 s sample -> full film gates.
#   python productions/<film>/scene.py still 45          one frame (fast check: SPP=8 PCT=25)
#   python productions/<film>/scene.py frames 0 135      frame range (or tools/render_parallel.py for N workers)
#   python studio/toon3d/tools/finish.py out/toon3d/<film>/frames out/toon3d/<film>/<film>_1080x1920_30fps.mp4 --cuts 45,90
import os, sys, math
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'studio', 'toon3d')))
import bpy
from mathutils import Vector
from core import *; import look, toon, hybrid
from paths import out_dir
FILM = os.path.basename(os.path.dirname(os.path.abspath(__file__)))
MODE = sys.argv[1] if len(sys.argv) > 1 else 'still'
reset()
sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=32, sun_azim=-95, strength=5.5, exposure=0.55)
sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = 30          # native 9:16, 30 fps
sc.cycles.transparent_max_bounces = 16; hybrid.set_sun(sun)
if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])

# ---- 1. WORLD: foreground / midground / background layers (replace with the film's own set)
box('ground', (40, 40, 0.1), (0, 0, -0.05), toon.toon('ground', '#a27a52', k=0.3), bev=0)
for i in range(6): hybrid.hull(box(f'crate{i}', (0.6, 0.6, 0.6), (-2.5 + i * 1.1, 2.0 + (i % 2) * 1.5, 0.3), toon.toon('crate', '#b0793e', k=0.3), bev=0.03), 0.012)

# ---- 2. CHARACTERS: one spec each (hybrid.CHARACTERS presets, or dict(hybrid.PETYA, id=..., mat_suffix=..., ...))
hero = hybrid.character('hero', (0, 0, 0), 0.0, 'petya')

# ---- 3. ACTING TIMELINE: every beat = anticipation -> action -> contact -> reaction -> settle; face changes per beat
P_IDLE = {'shoulder.L': (-6, 0, 12), 'shoulder.R': (-6, 0, -12), 'elbow.L': (-20, 0, 0), 'elbow.R': (-20, 0, 0)}
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -20), 'elbow.R': (-30, 0, 0)})
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def state(t):
    if t < 1.0:  return P_IDLE, dict(expr='neutral', gaze=(0.3, 0.0)), ('fist', 'fist')
    if t < 1.6:  return hybrid.blend(P_IDLE, P_WAVE, ease((t - 1.0) / 0.4)), dict(expr='surprised'), ('fist', 'open')
    return P_WAVE, dict(expr='happy', wink='L' if 2.4 < t < 2.8 else None), ('fist', 'open')
def apply(t):
    P, face, hands = state(t); hybrid.pose(hero, P); hybrid.set_face(hero, **face)
    hybrid.hand(hero, 'L', hands[0]); hybrid.hand(hero, 'R', hands[1])

# ---- 4. SHOTS: 2-3 purposeful shots per 4.5 s, one lens per shot, camera always moving
cam = look.camera((0, -6, 1.5), (0, 0, 1.0), lens=30, fstop=4.0, focus=6.0)
def shot(t):
    if t < 1.5:   u = ease(t / 1.5); p = Vector((3, -7, 2.4)).lerp(Vector((2.4, -6, 2.1)), u); lk, lens, ink = Vector((0, 0, 0.9)), 26, 1.4
    elif t < 3.0: u = ease((t - 1.5) / 1.5); p = Vector((-1.2, -3.2, 1.2)).lerp(Vector((-1.0, -2.9, 1.2)), u); lk, lens, ink = Vector((0, 0, 1.1)), 35, 1.0
    else:         u = ease((t - 3.0) / 1.5); p = Vector((0.4, -2.2, 1.25)).lerp(Vector((0.3, -1.9, 1.25)), u); lk, lens, ink = Vector((0, 0, 1.2)), 45, 0.75
    look.aim(cam, p, lk); cam.data.lens = lens; cam.data.dof.focus_distance = (p - Vector((0, 0, 1.2))).length; hybrid.set_ink_scale(ink)

# ---- 5. RENDER
FR = os.environ.get('OUTDIR', out_dir(FILM, 'frames'))
frames = [int(sys.argv[2]) if len(sys.argv) > 2 else 45] if MODE == 'still' else range(int(sys.argv[2]), int(sys.argv[3]))
for f in frames:
    t = f / 30.0; apply(t); shot(t); sc.frame_set(f)
    if not os.environ.get('DRY'): look.render(os.path.join(FR, f'{f:04d}.png'))
    print('FRAME', f, flush=True)
