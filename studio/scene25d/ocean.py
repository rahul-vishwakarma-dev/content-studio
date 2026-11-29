"""Per-pixel 3D ocean + sky: Gerstner-like waves, foam, fresnel, oil-slick damping, clouds, moon."""
import math
import numpy as np
from .config import SW, SH
from .core import nz, sstep, lerp, tex, NOISE, CLOUD

def make_waves(scale):
    spec = [(70, 0.0, 2.6), (42, 0.45, 1.6), (26, -0.6, 1.1), (15, 1.1, 0.8), (9, -0.25, 0.5),
            (5.5, 0.7, 0.26), (3.2, -1.0, 0.12), (1.9, 0.3, 0.05)]
    out = []
    for i, (lam, ang, A) in enumerate(spec):
        k = 2 * math.pi / lam; om = math.sqrt(9.81 * k)
        out.append((k * math.sin(ang), k * math.cos(ang), A * scale, om, i * 1.7, lam))
    return out

STORM = make_waves(1.0)

def ocean_h(X, Z, t, waves, oil):
    Hh = np.zeros_like(X); Hx = np.zeros_like(X); Hz = np.zeros_like(X)
    for kx, kz, A, om, ph, lam in waves:
        a = A
        if oil is not None:
            ox, oz, r, st = oil
            m = np.exp(-((X - ox) ** 2 + (Z - oz) ** 2) / (r * r + 1e-6)) * st
            a = A * (1 - (0.95 if lam < 12 else 0.55 if lam < 30 else 0.15) * m)
        th = kx * X + kz * Z - om * t + ph
        s = (np.sin(th) + 1) * 0.5; sp = s ** 2.2
        Hh += a * (2 * sp - 0.75)
        g = a * 2.2 * (s ** 1.2 + 1e-6) * np.cos(th)
        Hx += g * kx; Hz += g * kz
    return Hh, Hx, Hz

def ocean(cam_w, t, waves, oil, pal, w=SW, h=SH):
    d = cam_w.rays(w, h); C = cam_w.pos
    dy = d[..., 1]; m = dy < -0.002
    tt = np.where(m, -C[1] / np.minimum(dy, -1e-4), 4000.0)
    for _ in range(4):
        X = C[0] + tt * d[..., 0]; Z = C[2] + tt * d[..., 2]
        Hh, _, _ = ocean_h(X, Z, t, waves, oil)
        tn = np.where(m, np.clip((Hh - C[1]) / np.minimum(dy, -1e-4), 0.3, 4000), 4000.0)
        tt = 0.5 * tt + 0.5 * tn
    X = C[0] + tt * d[..., 0]; Z = C[2] + tt * d[..., 2]
    Hh, Hx, Hz = ocean_h(X, Z, t, waves, oil)
    fade = np.exp(-tt / 250)[..., None]                      # detail fades with distance
    n = np.stack([-Hx * fade[..., 0], np.ones_like(Hx), -Hz * fade[..., 0]], -1)
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    cosv = np.clip(-(d * n).sum(-1), 0, 1)
    F = 0.03 + 0.97 * (1 - cosv) ** 5
    r = d - 2 * (d * n).sum(-1, keepdims=True) * n
    ry = np.clip(r[..., 1], 0, 1)[..., None]
    refl = (pal["hor"] * (1 - np.sqrt(ry)) + pal["zen"] * np.sqrt(ry)) * pal.get("reflk", 0.7)
    L = pal["light"]; spec = np.clip((r * L).sum(-1), 0, 1) ** pal["shine"] * pal["spec"]
    amax = sum(wv[2] for wv in waves[:3]) + 1e-6
    crest = np.clip(Hh / amax * 0.9 + 0.35, 0, 1)
    body = pal["deep"] * (1 - crest[..., None] ** 2) + pal["sss"] * crest[..., None] ** 2
    col = body * (1 - F[..., None]) + refl * F[..., None] + (spec * sstep(2.0, 9.0, tt))[..., None] * pal["spec_col"]
    fnoise = tex(NOISE, X * 3.0, Z * 3.0)
    slope = np.sqrt(Hx ** 2 + Hz ** 2)
    foam = sstep(0.38, 0.8, Hh / amax) * sstep(0.3, 0.65, fnoise) * 1.2 + sstep(0.7, 1.2, slope) * 0.8
    if oil is not None:
        ox, oz, rr, st = oil
        mo = np.exp(-((X - ox) ** 2 + (Z - oz) ** 2) / (rr * rr + 1e-6)) * st
        foam *= (1 - 0.95 * mo)
        sheen = mo * (0.55 + 0.45 * np.sin(X * 1.3 + Z * 0.9 + tex(NOISE, X, Z) * 9))
        col = col * (1 - 0.35 * sheen[..., None]) + np.array([1.0, 0.82, 0.38]) * 0.45 * sheen[..., None] \
              + (spec * 1.5 * mo)[..., None] * pal["spec_col"]
    near = sstep(2.0, 9.0, tt)
    foam = np.clip(foam * fade[..., 0] ** 0.5 * near, 0, 1) * pal["foam"]
    col = col * (1 - foam[..., None]) + np.array([0.86, 0.92, 1.0]) * foam[..., None]
    fog = 1 - np.exp(-tt / pal["fogd"])
    col = col * (1 - fog[..., None]) + pal["hor"] * fog[..., None]
    return np.clip(col, 0, 4), tt, m

def sky(cam, t, pal, w=SW, h=SH, roll_extra=0.0):
    d = cam.rays(w, h); dy = d[..., 1]
    e = np.clip(dy, 0, 1)[..., None]
    col = pal["hor"] * (1 - e ** 0.45) + pal["zen"] * e ** 0.45
    up = np.maximum(dy, 0.02)
    u = d[..., 0] / up * 60 + t * 6; v = d[..., 2] / up * 60 + t * 2
    c1 = tex(CLOUD, u * 0.35, v * 0.35); c2 = tex(CLOUD, u * 0.35 + 9, v * 0.35 + 6)
    dens = sstep(pal["cov"], pal["cov"] + 0.3, c1) * sstep(0.0, 0.08, dy)
    lit = np.clip((c1 - c2) * 3 + 0.5, 0, 1)
    ccol = pal["cdark"] * (1 - lit[..., None]) + pal["clit"] * lit[..., None]
    col = col * (1 - dens[..., None]) + ccol * dens[..., None]
    if "moon" in pal:
        md = pal["moon"]; cd = (d * md).sum(-1)
        disc = sstep(0.9988, 0.9992, cd)[..., None]
        halo = (np.clip(cd, 0, 1) ** 220)[..., None] * 0.6 + (np.clip(cd, 0, 1) ** 20)[..., None] * 0.15
        col = col + halo * np.array([0.8, 0.85, 1.0]) * (1 - dens[..., None] * 0.6)
        col = col * (1 - disc) + np.array([1.0, 0.98, 0.9]) * 1.6 * disc * (1 - dens[..., None] * 0.7)
    return col

# ---- palettes
STORM_PAL = dict(hor=np.array([0.26, 0.30, 0.58]), zen=np.array([0.03, 0.03, 0.12]), deep=np.array([0.015, 0.07, 0.24]),
                 sss=np.array([0.08, 0.48, 0.78]), light=nz(np.array([0.3, 0.35, 1.0])), shine=180, spec=0.6,
                 spec_col=np.array([0.7, 0.8, 1.0]), foam=1.0, fogd=380, cov=0.38, cdark=np.array([0.05, 0.05, 0.12]),
                 clit=np.array([0.30, 0.32, 0.6]))
def calm_pal(k):
    p = dict(STORM_PAL)
    p["hor"] = lerp(STORM_PAL["hor"], np.array([0.35, 0.45, 0.75]), k); p["zen"] = lerp(STORM_PAL["zen"], np.array([0.05, 0.08, 0.22]), k)
    p["cov"] = 0.38 + 0.22 * k; p["clit"] = lerp(STORM_PAL["clit"], np.array([0.55, 0.6, 0.85]), k)
    p["moon"] = nz(np.array([0.32, 0.28, 1.0])); p["light"] = p["moon"]; p["shine"] = 400; p["spec"] = 0.6 + 2.4 * k
    p["spec_col"] = np.array([1.0, 0.95, 0.8]); p["deep"] = lerp(STORM_PAL["deep"], np.array([0.02, 0.10, 0.30]), k)
    return p

def ship_pose(cam, t, waves, oil, sx=0.0, sz=70.0, half=14.0):
    def h(x, z):
        a, _, _ = ocean_h(np.array([x]), np.array([z]), t, waves, oil); return float(a[0])
    bow = cam.project((sx + half, h(sx + half, sz) + 0.2, sz)); st = cam.project((sx - half, h(sx - half, sz) + 0.2, sz))
    if not bow or not st: return None
    cx, cy = (bow[0] + st[0]) / 2, (bow[1] + st[1]) / 2
    ang = math.atan2(bow[1] - st[1], bow[0] - st[0]); L = math.hypot(bow[0] - st[0], bow[1] - st[1])
    return cx, cy, L / 712.0, ang, (bow[3] + st[3]) / 2
