"""Math helpers, procedural noise and the 3D camera (pinhole, look-at, keyframes, shake)."""
import math
import numpy as np
from scipy.ndimage import map_coordinates
from .config import W, H

def nz(v): return v / np.linalg.norm(v)
def clamp(x, a=0.0, b=1.0): return max(a, min(b, x))
def smooth(x): x = clamp(x); return x * x * (3 - 2 * x)
def out_back(x, s=1.4): x = clamp(x) - 1; return 1 + x * x * ((s + 1) * x + s)
def sstep(a, b, x): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)
def lerp(a, b, k): return a + (b - a) * k

def fbm_tile(n, seed, beta=2.0):
    rng = np.random.default_rng(seed)
    fx = np.fft.fftfreq(n)[:, None]; fy = np.fft.fftfreq(n)[None, :]
    f = np.sqrt(fx ** 2 + fy ** 2); f[0, 0] = 1
    spec = (rng.standard_normal((n, n)) + 1j * rng.standard_normal((n, n))) / f ** (beta / 2)
    spec[0, 0] = 0
    a = np.real(np.fft.ifft2(spec)); a = (a - a.min()) / (a.max() - a.min())
    return a.astype(np.float32)

NOISE = fbm_tile(256, 3, 2.2)
CLOUD = fbm_tile(512, 11, 2.6)

def tex(tile, u, v):
    n = tile.shape[0]
    return map_coordinates(tile, [np.mod(v, n), np.mod(u, n)], order=1, mode="wrap", prefilter=False)

# ------------------------------------------------------------------ camera
class Cam:
    def __init__(s, pos, target, roll=0.0, fov=50.0, w=W, h=H):
        s.pos = np.array(pos, float); s.f = nz(np.array(target, float) - s.pos)
        r = nz(np.cross([0, 1, 0], s.f)); u = np.cross(s.f, r)
        s.r = r * math.cos(roll) + u * math.sin(roll); s.u = u * math.cos(roll) - r * math.sin(roll)
        s.tv = math.tan(math.radians(fov) / 2); s.th = s.tv * W / H
    def rays(s, w, h):
        sx = (np.arange(w) + 0.5) / w * 2 - 1; sy = (np.arange(h) + 0.5) / h * 2 - 1
        SX, SY = np.meshgrid(sx, sy)
        d = (s.f[None, None] + s.r[None, None] * (SX * s.th)[..., None] - s.u[None, None] * (SY * s.tv)[..., None])
        return d / np.linalg.norm(d, axis=-1, keepdims=True)
    def project(s, P):
        v = np.array(P, float) - s.pos; z = v @ s.f
        if z <= 0.05: return None
        x, y = v @ s.r, v @ s.u
        return ((x / (z * s.th) + 1) / 2 * W, (-y / (z * s.tv) + 1) / 2 * H, (H / 2) / (z * s.tv), z)

def cam_at(t, keys):
    """keys: [(t, pos, target, roll, fov, ease)]"""
    if t <= keys[0][0]: k = keys[0]; return Cam(k[1], k[2], k[3], k[4])
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            x = (t - a[0]) / (b[0] - a[0]); x = out_back(x) if b[5] == "back" else smooth(x)
            L = lambda p, q: [p[i] + (q[i] - p[i]) * x for i in range(3)]
            return Cam(L(a[1], b[1]), L(a[2], b[2]), lerp(a[3], b[3], x), lerp(a[4], b[4], x))
    k = keys[-1]; return Cam(k[1], k[2], k[3], k[4])

def shake_cam(c, t, amp):
    if amp <= 0: return c
    dx = amp * (math.sin(t * 13.1) + 0.5 * math.sin(t * 27.3 + 1))
    dy = amp * (math.cos(t * 11.7) + 0.5 * math.sin(t * 23.9 + 2))
    tgt = c.pos + c.f * 10 + c.r * dx + c.u * dy
    roll = math.atan2(-c.r[1], c.u[1]) if abs(c.u[1]) > 1e-6 else 0
    return Cam(c.pos, tgt, roll + amp * 0.02 * math.sin(t * 7.3), math.degrees(math.atan(c.tv)) * 2)
