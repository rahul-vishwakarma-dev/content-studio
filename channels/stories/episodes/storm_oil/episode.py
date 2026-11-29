"""Storm Oil — shot direction for the 2.5D engine (studio.scene25d).
python channels/stories/episodes/storm_oil/episode.py OUT.mp4          # estimated timing, no voice
python channels/stories/episodes/storm_oil/episode.py OUT.mp4 --voice   # uses voice.mp3 + words.json next to this file
"""
import json, math, os, sys
import numpy as np, cairo
from scipy.ndimage import gaussian_filter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE)))))
from studio.scene25d.config import W, H, FPS, SW, SH, INK
from studio.scene25d.core import Cam, cam_at, shake_cam, smooth
from studio.scene25d.ocean import make_waves, ocean, sky, ocean_h, STORM, STORM_PAL, calm_pal, ship_pose
from studio.scene25d.sets import hull_plane, deck_floor
from studio.scene25d.draw import draw_ship, draw_char, railing, mast, barrel, lantern, bolt, rain, ellipse
from studio.scene25d.frame import to_np, np_to_surf, up, post
from studio.scene25d.captions import captions
from studio.scene25d.encode import render_video, load_audio, write_wav

EP = json.load(open(os.path.join(HERE, "episode.json")))
SCRIPT = EP["script"]

def estimate_words():
    """Placeholder timing (~2.7 words/s) until the ElevenLabs timestamps arrive."""
    out, t = [], 0.25
    for s in SCRIPT:
        for w in s.split():
            d = 0.2 + 0.034 * len(w.strip(".,?!'"))
            out.append([w, t, t + d]); t += d
            if w.endswith(("...",)): t += 0.3
            elif w.endswith((".", "?", "!")): t += 0.22
            elif w.endswith(","): t += 0.08
    return out

def sentence_times(words):
    res, i = [], 0
    for s in SCRIPT:
        n = len(s.split()); res.append((words[i][1], words[i + n - 1][2])); i += n
    return res

class Timeline:
    def __init__(s, words):
        s.words = words; st = sentence_times(words); s.st = st; s.dur = words[-1][2] + 1.4
        s.tA = 0.0; s.tB = st[2][0] - 0.15; s.tC = st[4][0] - 0.1; s.tD = st[6][0] - 0.2
        s.whip = st[3][0] - 0.05
        s.flashes = [0.9, st[1][0] + 0.4, st[1][1] - 0.3, s.tB + 0.6, s.tC + 1.6]

def flash_amt(t, fl):
    return max(math.exp(-((t - f) / 0.06) ** 2) + 0.55 * math.exp(-((t - f - 0.17) / 0.05) ** 2) for f in fl)

def render_frame(args):
    i, tl = args; t = i / FPS
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); ctx = cairo.Context(surf)
    fa = flash_amt(t, tl.flashes); storm_left = 1.0
    if t < tl.tB or t >= tl.tD:                                         # ---------- wide shots
        calm = 0.0 if t < tl.tD else smooth((t - tl.tD) / 3.0)
        lt = t if t < tl.tB else t - tl.tD
        if t < tl.tB:
            keys = [(0, (-20, 9.5, 8), (0, 3.5, 70), 0.0, 50, "s"), (tl.tB, (-8, 6.5, 40), (0, 4.0, 70), 0.04, 46, "s")]
            cam = shake_cam(cam_at(lt, keys), t, 0.45)
        else:
            keys = [(0, (10, 6.0, 22), (0, 4, 70), 0.0, 46, "s"), (3.0, (6, 7.5, 12), (0, 4.0, 70), 0.0, 48, "s"), (tl.dur - tl.tD, (-12, 9, 8), (0, 3, 70), 0.0, 52, "s")]
            cam = shake_cam(cam_at(lt, keys), t, 0.08)
        pal = STORM_PAL if calm == 0 else calm_pal(calm); fa *= (1 - calm)
        oil = None if calm == 0 else (0.0, 70.0, 6 + 34 * calm, 1.0)
        waves = make_waves(1.0 - 0.25 * calm)
        sk = sky(cam, t, pal); sk += fa * 0.9 * np.array([0.6, 0.65, 1.0])
        oc, tt, m = ocean(cam, t, waves, oil, pal)
        oc = oc + fa * 0.35 * np.array([0.5, 0.6, 1.0])
        img = np.where(m[..., None], oc, sk)
        pose = ship_pose(cam, t, waves, oil)
        full = up(img); tfull = up(np.where(m, tt, 1e4)); mfull = up(m.astype(np.float32))
        np_to_surf((np.clip(full, 0, 1) * 255).astype(np.uint8), surf)
        if fa > 0.3: bolt(ctx, 260 + 500 * ((int(t * 3) * 0.37) % 1), 80, int(t * 3), 1.4)
        if pose:
            cx, cy, s, ang, sd = pose
            draw_ship(ctx, t, cx, cy, s, ang, lit=1 + 0.8 * fa, spray=1 - 0.8 * calm)
            surf.flush(); cur = to_np(surf)[..., [2, 1, 0]].astype(np.float32) / 255
            near = np.clip((sd - 4 - tfull) / 3, 0, 1) * mfull
            xs = np.arange(W)[None, :]; span = (np.abs(xs - cx) < 380 * s)
            foamline = np.exp(-((tfull - (sd - 5)) / 2.5) ** 2) * span * mfull * (0.6 + 0.4 * calm * 0)
            out = cur * (1 - near[..., None]) + np.clip(full, 0, 1) * near[..., None]
            out = out * (1 - foamline[..., None] * 0.7) + foamline[..., None] * 0.7 * np.array([0.85, 0.92, 1.0])
            np_to_surf((np.clip(out, 0, 1) * 255).astype(np.uint8), surf)
        storm_left = 1 - calm
    elif t < tl.tC:                                                       # ---------- deck
        lt = t - tl.tB; w0 = tl.whip - tl.tB
        keys = [(0, (0.1, 1.55, -1.6), (-0.4, 1.2, 3.3), 0.0, 50, "s"), (w0, (-0.5, 1.45, 0.7), (-0.85, 1.15, 3.3), 0.0, 46, "s"),
                (w0 + 0.42, (0.62, 1.5, 0.95), (0.95, 1.12, 3.5), 0.0, 46, "back"), (tl.tC - tl.tB, (0.66, 1.48, 1.15), (0.95, 1.1, 3.5), 0.0, 45, "s")]
        cam = shake_cam(cam_at(lt, keys), t, 0.05 if lt < w0 else 0.015)
        rollsea = 0.09 * math.sin(t * 1.9)
        csea = Cam(cam.pos + np.array([0, 4.5, 0]), cam.pos + np.array([0, 4.5, 0]) + cam.f * 10, rollsea, math.degrees(math.atan(cam.tv)) * 2)
        sk = sky(csea, t, STORM_PAL) + fa * 0.8 * np.array([0.6, 0.65, 1.0])
        oc, tt, m = ocean(csea, t, STORM, None, STORM_PAL)
        bg = np.where(m[..., None], oc + fa * 0.3, sk)
        bg = gaussian_filter(bg, (2.2, 2.2, 0))                        # depth of field
        fl, ftt, fv = deck_floor(cam, t, flash=fa, lamp_k=1.0 + 0.05 * math.sin(t * 17))
        img = np.where(fv[..., None], fl, bg)
        np_to_surf((np.clip(up(img), 0, 1) * 255).astype(np.uint8), surf)
        rimc = (0.65, 0.78, 1.0)
        railing(ctx, cam, 6.0, 0.0, lit=1 + 0.6 * fa)
        barrel(ctx, cam, -2.6, 4.6, lit=0.8 + 0.6 * fa)
        mast(ctx, cam, -1.6, 4.25, lit=1 + 0.5 * fa); lantern(ctx, cam, (-1.25, 2.25, 4.1), t)
        items = []
        pc = cam.project((-0.85, 0, 3.3)); cc = cam.project((0.95, 0, 3.5))
        panic = 1 if lt < w0 + 0.6 else 0.5
        if pc: items.append((pc[3], lambda: draw_char(ctx, pc[0] + 6 * math.sin(t * 47) * panic, pc[1] + 4 * math.sin(t * 61) * panic, pc[2] / 270, "captain", "panic", t,
                                                 arms=(-2.5 - 0.45 * math.sin(t * 17), 2.5 + 0.45 * math.sin(t * 17 + 1)), lean=0.05 * math.sin(t * 9), rim=rimc)))
        if cc: items.append((cc[3], lambda: draw_char(ctx, cc[0], cc[1], cc[2] / 240 * (1 + 0.008 * math.sin(t * 2.4)), "chef", "calm", t, arms=(0.15, 0.75), pot=-0.75, rim=(1, 0.8, 0.55))))
        for _, fn in sorted(items, key=lambda x: -x[0]): fn()
        barrel(ctx, cam, 1.9, 1.6, lit=0.9 + 0.6 * fa)
    else:                                                                 # ---------- pour
        lt = t - tl.tC; dur = tl.tD - tl.tC
        keys = [(0, (1.4, 5.5, 4.4), (0.5, 4.4, 9.3), 0.0, 46, "s"), (1.6, (1.3, 5.3, 5.1), (0.6, 4.3, 9.3), 0.0, 44, "s"),
                (3.3, (2.6, 5.0, 1.5), (1.5, 0.4, 8.4), 0.0, 50, "s"), (dur, (5.0, 8.0, -7.0), (1.4, 0.5, 8.4), 0.0, 54, "s")]
        cam = shake_cam(cam_at(lt, keys), t, 0.05)
        pt = smooth((lt - 0.5) / 0.9)
        hitx, hitz = 1.6, 8.3
        r_oil = 0.5 + 11 * smooth((lt - 2.2) / (dur - 2.2)); st_oil = smooth((lt - 2.0) / 0.6)
        oil = (hitx, hitz, r_oil, st_oil)
        waves = make_waves(0.75)
        sk = sky(cam, t, STORM_PAL) + fa * 0.8 * np.array([0.6, 0.65, 1.0])
        oc, tt, m = ocean(cam, t, waves, oil, STORM_PAL)
        hc, ht, hv = hull_plane(cam, t, 9.0, flash=fa)
        img = np.where(m[..., None], oc, sk)
        hull_front = hv & ((~m) | (ht < tt))
        img = np.where(hull_front[..., None], hc, img)
        dz = cam.rays(SW, SH)[..., 2]; zw = cam.pos[2] + tt * dz
        foam_h = hv & m & (np.abs(zw - 9.0) < 0.18) & (tt < ht + 0.5)
        img = np.where(foam_h[..., None], img * 0.65 + 0.3 * np.array([0.85, 0.92, 1.0]), img)
        np_to_surf((np.clip(up(img), 0, 1) * 255).astype(np.uint8), surf)
        cc = cam.project((0.4, 3.55, 9.3)); lip = None
        if cc: lip = draw_char(ctx, cc[0], cc[1], cc[2] / 240, "chef", "calm", t, arms=(0.2, 1.95), lean=0.1 * pt, pot=1.75 * pt - 0.2, rim=(0.65, 0.78, 1.0))
        railing(ctx, cam, 9.0, 3.5, lit=1 + 0.6 * fa, h=0.95)
        hp = cam.project((hitx, 0.1, hitz))
        if lip and hp and lt > 1.0:
            L = smooth((lt - 1.0) / 1.1); n = 46; mcount = max(2, int(n * L))
            p0 = lip; p3 = (hp[0], hp[1]); p1 = (lip[0] + 40, lip[1] - 10); p2 = (p3[0] + 10, lip[1] + (p3[1] - lip[1]) * 0.35)
            pts = []
            for k in range(mcount):
                u = k / (n - 1); a = (1 - u) ** 3; b = 3 * u * (1 - u) ** 2; c = 3 * u * u * (1 - u); d = u ** 3
                pts.append((a * p0[0] + b * p1[0] + c * p2[0] + d * p3[0] + 2 * math.sin(t * 25 + k * 0.7), a * p0[1] + b * p1[1] + c * p2[1] + d * p3[1]))
            wid = max(6, hp[2] * 0.09)
            for wdt, col, al in ((wid + 6, INK, 0.9), (wid, (0.82, 0.86, 0.25), 1), (wid * 0.35, (1, 1, 0.75), 0.9)):
                ctx.move_to(*pts[0])
                for p in pts[1:]: ctx.line_to(*p)
                ctx.set_source_rgba(*col, al); ctx.set_line_width(wdt); ctx.set_line_cap(cairo.LINE_CAP_ROUND); ctx.stroke()
            if L >= 1:
                for k in range(3):
                    ph = (t * 1.3 + k / 3) % 1
                    ellipse(ctx, hp[0], hp[1], hp[2] * (0.3 + 2.5 * ph), hp[2] * (0.08 + 0.6 * ph))
                    ctx.set_source_rgba(1, 0.95, 0.6, 0.7 * (1 - ph)); ctx.set_line_width(4); ctx.stroke()
    rain(ctx, t, 140, 0.55 * storm_left)
    post(surf, fa)
    captions(ctx, t, tl.words)
    surf.flush()
    return bytes(surf.get_data())


def ambience(tl, voice=None, sr=44100):
    """Storm bed: sea swell, rain, thunder on flashes, whoosh on the whip zoom, pour glug, calm pad; voice on top."""
    from scipy.signal import lfilter, butter
    n = int(tl.dur * sr); t = np.arange(n) / sr; rng = np.random.default_rng(5); white = rng.standard_normal(n)
    b, a = butter(2, 400 / (sr / 2)); sea = lfilter(b, a, white); sea /= np.abs(sea).max()
    sea_env = (0.5 + 0.5 * np.sin(2 * np.pi * t / 3.3) ** 2) * np.clip(1 - (t - tl.tD) / 4, 0.2, 1)
    b, a = butter(2, [3000 / (sr / 2), 9000 / (sr / 2)], "band"); rainn = lfilter(b, a, white)
    rainn *= np.clip(1 - (t - tl.tD) / 3, 0, 1); rainn /= max(1e-6, np.abs(rainn).max()) / 0.35
    b, a = butter(2, 90 / (sr / 2)); rum = lfilter(b, a, rng.standard_normal(n)); rum /= np.abs(rum).max()
    thunder = sum(rum * np.where(t > f + 0.12, np.exp(-(t - f - 0.12) / 1.6), 0) * np.clip((t - f - 0.12) / 0.04, 0, 1) for f in tl.flashes if f < tl.tD)
    b, a = butter(2, [500 / (sr / 2), 3000 / (sr / 2)], "band")
    whoosh = lfilter(b, a, white) * np.exp(-((t - tl.whip - 0.2) / 0.13) ** 2) * 2.5
    pt = tl.tC + 1.1
    glug = np.sin(2 * np.pi * (180 + 60 * np.sin(2 * np.pi * 9 * t)) * t) * np.where((t > pt) & (t < pt + 1.4), 0.12, 0)
    pad = sum(np.sin(2 * np.pi * f * t) * (0.5 + 0.5 * np.sin(2 * np.pi * t / 5 + f)) for f in (110, 138.6, 164.8, 220)) * 0.03 * np.clip((t - tl.tD + 1) / 3, 0, 1)
    amb = sea * sea_env * 0.55 + rainn + thunder * 0.9 + whoosh + glug + pad
    amb = amb / np.abs(amb).max() * (0.3 if voice is not None else 0.8)
    if voice is None: return amb
    v = np.zeros(n); m = min(n, len(voice)); v[:m] = voice[:m]
    mix = amb + v * 0.95
    return mix / max(1.0, np.abs(mix).max() / 0.95)


def main(out, use_voice=False):
    vmp3, wjs = os.path.join(HERE, "voice.mp3"), os.path.join(HERE, "words.json")
    words = json.load(open(wjs)) if use_voice else estimate_words()
    tl = Timeline(words)
    wav = os.path.splitext(out)[0] + ".wav"
    write_wav(wav, ambience(tl, load_audio(vmp3) if use_voice else None))
    render_video(out, render_frame, [(i, tl) for i in range(int(tl.dur * FPS))], wav)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "storm_oil.mp4", "--voice" in sys.argv)
