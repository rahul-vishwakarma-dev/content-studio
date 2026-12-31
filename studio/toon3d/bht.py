# Big Head Tales film kit: the parts every Short shares, so a film's own film.py is only its sets, cast, acting and cameras.
#
#   Story   the edit list (beats) from episode.json, timed to voice/words.json; before the voice exists it estimates the
#           timing, so a film can be written, checked and marked VOICE-PENDING, and the voice made later on GitHub.
#   scene   Blender setup used by every film (V6 hybrid look, LITE render settings, 1080x1920, 30 fps).
#   run     the still / shot render loop (same CLI as earlier films: still <shot> [t] | shot <shot> [f0 f1] | list).
#   helpers ease/seg/back/wobble, put(), talk(), a pose library, Cam (one camera, aimed per frame).
#
# episode.json "beats": [[shot, set, line], ...] in edit order. The script is the lines joined with spaces, so word i of
# the voice belongs to the beat whose line holds word i: no phrase matching, the cut list can never drift from the voice.
import json, math, os, sys

FPS = 30
HANDLE = 0.3          # render each shot this much longer than its cut (assemble trims)
RAW_WPS = 2.7         # the free voice (Kokoro am_fenrir) reads ~2.7 words/s before the tempo change (Adam, before 2027: 2.42)
PAUSE = 0.32          # extra pause after a sentence end in the estimate


def _words(line):
    return line.split()


class Story:
    def __init__(self, here, tempo=None):
        self.here = here
        ep = json.load(open(os.path.join(here, 'episode.json')))
        self.ep = ep
        self.id = ep['id']
        self.tempo = tempo or ep.get('tempo', 1.08)
        self.beats = [tuple(b) for b in ep['beats']]
        script = ' '.join(ep['script']).split()
        beat_words = ' '.join(b[2] for b in self.beats).split()
        if script != beat_words:
            raise SystemExit('episode.json: script and beats differ (the beats must be the script, word for word)')
        wp = os.path.join(here, 'voice', 'words.json')
        self.voiced = os.path.exists(wp)
        if self.voiced:
            self.words = json.load(open(wp))
            if len(self.words) != len(script):
                raise SystemExit(f'voice has {len(self.words)} words, script {len(script)}: remake the voice')
        else:
            self.words = self._estimate(script)
        # cut points (seconds in the sped-up edit): start of each beat's first word, 0 for the first
        starts, i = [], 0
        for b in self.beats:
            starts.append(0.0 if i == 0 else max(0.0, self.words[i][1] - 0.12) / self.tempo)
            i += len(_words(b[2]))
        self.end = (self.words[-1][2] + 0.9) / self.tempo
        bounds = [round(s * FPS) for s in starts] + [round(self.end * FPS)]
        self.cuts = {b[0]: (bounds[k], bounds[k + 1]) for k, b in enumerate(self.beats)}
        self.order = [b[0] for b in self.beats]
        self.sets = {b[0]: b[1] for b in self.beats}
        self.lines = {b[0]: b[2] for b in self.beats}
        self.starts = {b[0]: starts[k] for k, b in enumerate(self.beats)}
        self.total = bounds[-1]

    @staticmethod
    def _estimate(script):
        out, t = [], 0.05
        for w in script:
            d = (0.12 + 0.055 * len(w.strip('.,?!;:'))) * (2.42 / RAW_WPS) * 0.95
            out.append([w, t, t + d]); t += d + 0.06
            if w[-1] in '.?!': t += PAUSE
            elif w[-1] in ',;:': t += PAUSE * 0.45
        k = (len(script) / RAW_WPS) / out[-1][2]    # scale so the whole read matches the measured rate
        return [[w, a * k, b * k] for w, a, b in out]

    def cut_len(self, shot):
        a, b = self.cuts[shot]; return (b - a) / FPS

    def dur(self, shot):
        """Render length of a shot in seconds (cut + handle)."""
        return self.cut_len(shot) + HANDLE

    def nframes(self, shot):
        return round(self.dur(shot) * FPS)

    def word_times(self, shot):
        """[(word, start, end)] of this shot's line, in seconds from the shot's own start (edit timeline)."""
        i = 0
        for b in self.beats:
            n = len(_words(b[2]))
            if b[0] == shot:
                s0 = self.cuts[shot][0] / FPS
                return [(w, a / self.tempo - s0, e / self.tempo - s0) for w, a, e in self.words[i:i + n]]
            i += n

    def word_at(self, shot, word):
        """Seconds into the shot when `word` (first match, punctuation ignored) is spoken; for timing an action to a word."""
        norm = lambda s: s.strip('.,?!;:"\'').lower()
        for w, a, e in self.word_times(shot):
            if norm(w) == norm(word): return max(0.0, a)
        raise KeyError(f'{word} not in shot {shot}')

    def list(self):
        tot = 0
        for s in self.order:
            d = self.dur(s); print(f'{s:4s} {self.sets[s]:8s} {d:4.2f}s {self.nframes(s):4d}f  {self.lines[s]}'); tot += self.cut_len(s)
        print(f'total {tot:.1f}s {self.total} frames' + ('' if self.voiced else '  (ESTIMATED: no voice yet)'))


def story_from_argv(here):
    """Parse the film CLI; `list` prints the edit list and exits before Blender is imported."""
    S = Story(here)
    mode = sys.argv[1] if len(sys.argv) > 1 else 'list'
    if mode == 'list':
        S.list(); sys.exit(0)
    shot = sys.argv[2]
    return S, mode, shot


# ----------------------------------------------------------------------------- motion helpers
def ease(u): u = min(max(u, 0.0), 1.0); return u * u * (3 - 2 * u)
def seg(t, a, b): return ease((t - a) / (b - a)) if b > a else float(t >= a)
def wobble(t, f, a): return a * math.sin(t * f) + 0.5 * a * math.sin(t * f * 2.3 + 1.0)
def back(u):
    u = min(max(u, 0.0), 1.0); s = 1.9; u -= 1; return u * u * ((s + 1) * u + s) + 1
def talk(t, rate=9): return ('A', 'E', 'O', 'E')[int(t * rate) % 4]
def blink(t, at=(0.8, 2.9, 5.1, 7.4)): return 1.0 if any(a < t < a + 0.07 for a in at) else 0.0

# pose library (degrees per joint; same rig as every hybrid character)
P_IDLE = {'shoulder.L': (-6, 0, 12), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-6, 0, -12), 'elbow.R': (-20, 0, 0)}
P_SHOCK = {'spine': (6, 0, 0), 'shoulder.L': (-30, 0, 40), 'elbow.L': (-60, 0, 0), 'shoulder.R': (-30, 0, -40), 'elbow.R': (-60, 0, 0)}
P_CHEEKS = {'shoulder.L': (-95, 0, 30), 'elbow.L': (-120, 0, 0), 'shoulder.R': (-95, 0, -30), 'elbow.R': (-120, 0, 0), 'spine': (4, 0, 0)}
P_POINT = dict(P_IDLE, **{'shoulder.R': (-80, 0, -35), 'elbow.R': (-10, 0, 0)})
P_WAVE = dict(P_IDLE, **{'shoulder.R': (-160, 0, -25), 'elbow.R': (-30, 0, 0)})
P_SHRUG = {'shoulder.L': (-20, 0, 55), 'elbow.L': (-95, 0, 0), 'shoulder.R': (-20, 0, -55), 'elbow.R': (-95, 0, 0), 'neck': (0, 0, 8)}
P_THINK = dict(P_IDLE, **{'shoulder.R': (-100, 0, 28), 'elbow.R': (-125, 0, 0), 'neck': (6, 0, -8)})
P_PROUD = {'spine': (6, 0, 0), 'shoulder.L': (-20, 0, 35), 'elbow.L': (-100, 0, 0), 'shoulder.R': (-20, 0, -35), 'elbow.R': (-100, 0, 0)}
P_CHEER = {'shoulder.L': (-150, 0, 60), 'elbow.L': (-20, 0, 0), 'shoulder.R': (-150, 0, -60), 'elbow.R': (-20, 0, 0), 'spine': (6, 0, 0)}
P_HOLD = {'shoulder.L': (-55, 0, 18), 'elbow.L': (-70, 0, 0), 'shoulder.R': (-55, 0, -18), 'elbow.R': (-70, 0, 0)}  # both hands out front
P_FACEPALM = dict(P_IDLE, **{'shoulder.R': (-100, 0, 28), 'elbow.R': (-118, 0, 0), 'neck': (-12, 0, 0), 'spine': (-6, 0, 0)})
P_SLUMP = {'spine': (-14, 0, 0), 'neck': (-14, 0, 0), 'shoulder.L': (-2, 0, 8), 'elbow.L': (-8, 0, 0), 'shoulder.R': (-2, 0, -8), 'elbow.R': (-8, 0, 0)}
P_ARMS_OUT = {'shoulder.L': (-80, 0, 70), 'elbow.L': (-10, 0, 0), 'shoulder.R': (-80, 0, -70), 'elbow.R': (-10, 0, 0)}


def walk_pose(t, rate=2.2, amp=1.0):
    """Arm swing + bob for a walking character (legs are short stubs; arms and bob sell the walk)."""
    s = math.sin(t * rate * math.tau)
    P = {'shoulder.L': (-6 + 28 * s * amp, 0, 12), 'elbow.L': (-25, 0, 0), 'shoulder.R': (-6 - 28 * s * amp, 0, -12), 'elbow.R': (-25, 0, 0),
         'hip.L': (25 * s * amp, 0, 0), 'hip.R': (-25 * s * amp, 0, 0), 'spine': (3, 0, 2 * s)}
    return P, 0.03 * abs(math.sin(t * rate * math.tau))


# ----------------------------------------------------------------------------- Blender scene + render loop
def scene(sun_elev=36, sun_azim=-30, strength=5.0, exposure=0.5, world=None):
    import bpy, look, hybrid
    from core import reset
    reset()
    sun = look.setup(samples=int(os.environ.get('SPP', 20)), sun_elev=sun_elev, sun_azim=sun_azim, strength=strength, exposure=exposure)
    sc = bpy.context.scene; sc.render.resolution_percentage = int(os.environ.get('PCT', 100))
    sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; sc.render.fps = FPS
    if os.environ.get('LITE', '1') == '1':      # cel look is mostly self-lit: same look, much faster
        sc.cycles.diffuse_bounces = int(os.environ.get('DIFB', 1)); sc.cycles.glossy_bounces = 0; sc.cycles.max_bounces = 3
        sc.cycles.caustics_reflective = sc.cycles.caustics_refractive = False
        sc.cycles.denoising_quality = 'BALANCED'
        sc.cycles.use_light_tree = False
    if os.environ.get('THREADS'): sc.render.threads_mode = 'FIXED'; sc.render.threads = int(os.environ['THREADS'])
    if world:   # sky colour override (night, interiors): (r, g, b) 0-1
        bg = sc.world.node_tree.nodes.get('Background')
        if bg:
            for l in list(bg.inputs[0].links): sc.world.node_tree.links.remove(l)   # the sky texture would win over the colour
            bg.inputs[0].default_value = tuple(world) + (1.0,)
    hybrid.set_sun(sun)
    return sc, sun


class Cam:
    """One camera; call it every frame with position, target, lens (and optional depth of field / ink scale)."""
    def __init__(self):
        self.cam = None

    def __call__(self, p, lk, lens=28, fstop=None, focus=None, ink=1.0):
        import look, hybrid
        from mathutils import Vector
        p, lk = Vector(p), Vector(lk)
        if self.cam is None: self.cam = look.camera(p, lk, lens=lens)
        look.aim(self.cam, p, lk); self.cam.data.lens = lens
        if fstop:
            self.cam.data.dof.use_dof = True; self.cam.data.dof.aperture_fstop = fstop
            self.cam.data.dof.focus_distance = focus if focus else (lk - p).length
        else:
            self.cam.data.dof.use_dof = False
        hybrid.set_ink_scale(ink)


def lerp3(a, b, u):
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def run(S, mode, shot, act, camera):
    """Render loop: still <shot> [t] -> out/toon3d/<id>/stills/<shot>_NNNN.png ; shot <shot> [f0 f1] -> frames/<shot>/NNNN.png."""
    import bpy, look, time
    from paths import out_dir
    sc = bpy.context.scene; NF = S.nframes(shot)
    if os.environ.get('PROBE'):
        act(1.0); camera(1.0); exec(open(os.environ['PROBE']).read()); sys.exit(0)
    if mode == 'still':
        ts = [float(x) for x in sys.argv[3:]] or [1.0]
        frames = [min(NF - 1, round(T * FPS)) if T >= 0 else max(0, NF + round(T * FPS)) for T in ts]
        FR = os.environ.get('OUTDIR', out_dir(S.id, 'stills'))
    else:
        f0 = int(sys.argv[3]) if len(sys.argv) > 3 else 0; f1 = int(sys.argv[4]) if len(sys.argv) > 4 else NF
        frames = range(f0, min(f1, NF)); FR = os.environ.get('OUTDIR', out_dir(S.id, 'frames', shot))
    DEADLINE = float(os.environ.get('DEADLINE', 0)); last_dt = 0.0
    for f in frames:
        p = os.path.join(FR, f'{shot}_{f:04d}.png' if mode == 'still' else f'{f:04d}.png')
        if mode == 'shot' and os.path.exists(p) and not os.environ.get('FORCE'): continue
        if DEADLINE and time.time() + last_dt * 1.2 > DEADLINE: print('DEADLINE', shot, f, flush=True); break
        t0 = time.time(); t = f / FPS; act(t); camera(t); sc.frame_set(f)
        if not os.environ.get('DRY'): look.render(p)
        last_dt = time.time() - t0
        print('FRAME', shot, f, 't', round(t, 3), 'dt', round(last_dt, 1), flush=True)
    else:
        if mode == 'shot' and len(frames) == NF: open(os.path.join(FR, '.done'), 'w').write('ok')
