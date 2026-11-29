"""Per-pixel 3D set pieces (ray-plane): ship hull side, wooden deck floor."""
import numpy as np
from .config import SW, SH
from .core import sstep, tex, NOISE

def hull_plane(cam, t, zh, w=SW, h=SH, flash=0.0):
    d = cam.rays(w, h); C = cam.pos
    tt = (zh - C[2]) / np.maximum(d[..., 2], 1e-4)
    P = C[None, None] + tt[..., None] * d
    X, Y = P[..., 0], P[..., 1]
    valid = (d[..., 2] > 1e-3) & (Y < 3.55) & (Y > -3) & (np.abs(X) < 60)
    plank = np.floor(Y / 0.32); fy = Y / 0.32 - plank
    tone = 0.85 + 0.15 * np.sin(plank * 12.9898 + np.floor(X / 3.1) * 4.1)
    grain = tex(NOISE, X * 2.0, Y * 25.0) * 0.25 + 0.85
    base = np.array([0.55, 0.12, 0.11])[None, None] * (tone * grain)[..., None]
    groove = sstep(0.0, 0.06, fy) * sstep(0.0, 0.06, 1 - fy)
    col = base * (0.45 + 0.55 * groove)[..., None]
    stripe = (Y > 2.75) & (Y < 3.05)
    col = np.where(stripe[..., None], np.array([0.93, 0.84, 0.66]) * grain[..., None], col)
    top = (Y > 3.4)
    col = np.where(top[..., None], np.array([0.42, 0.24, 0.12]) * grain[..., None], col)
    px = np.mod(X + 1.1, 2.6) - 1.3; py = Y - 1.9; rr = np.sqrt(px ** 2 + py ** 2)
    ring = (rr < 0.33) & (rr > 0.24); glass = rr <= 0.24
    col = np.where(ring[..., None], np.array([0.85, 0.62, 0.25]), col)
    col = np.where(glass[..., None], np.array([1.0, 0.72, 0.35]) * (1.25 - rr / 0.3)[..., None], col)
    shade = (0.55 + 0.45 * sstep(-1.0, 3.6, Y)) * (1 + 1.5 * flash)
    col = col * shade[..., None]
    wet = tex(NOISE, X * 1.5, Y * 4) ** 3 * 0.25
    col = col + wet[..., None] * np.array([0.5, 0.6, 0.9])
    return col, tt, valid

def deck_floor(cam, t, w=SW, h=SH, lamp=(-1.25, 2.25, 4.1), lamp_k=1.0, flash=0.0):
    d = cam.rays(w, h); C = cam.pos
    tt = -C[1] / np.minimum(d[..., 1], -1e-4)
    P = C[None, None] + tt[..., None] * d
    X, Z = P[..., 0], P[..., 2]
    valid = (d[..., 1] < -1e-3) & (Z < 6.25) & (Z > -30)
    plank = np.floor(X / 0.24); fx = X / 0.24 - plank
    seg = np.floor(Z / 2.7 + plank * 0.37)
    tone = 0.82 + 0.18 * np.sin(plank * 7.31 + seg * 3.3)
    grain = 0.78 + 0.32 * tex(NOISE, X * 14, Z * 1.2)
    base = np.array([0.80, 0.55, 0.28])[None, None] * (tone * grain)[..., None]
    groove = sstep(0.0, 0.07, fx) * sstep(0.0, 0.07, 1 - fx)
    joint = 1 - 0.6 * (np.abs(np.mod(Z / 2.7 + plank * 0.37, 1)) < 0.012)
    col = base * (0.35 + 0.65 * groove * joint)[..., None]
    lx, ly, lz = lamp
    dl = np.stack([lx - X, ly - np.zeros_like(X), lz - Z], -1); dist = np.linalg.norm(dl, axis=-1)
    diff = (ly / dist) / (1 + 0.12 * dist ** 2) * lamp_k
    r = d.copy(); r[..., 1] *= -1
    spec = np.clip((r * dl / dist[..., None]).sum(-1), 0, 1) ** 60 * 1.6 * lamp_k
    amb = np.array([0.30, 0.36, 0.62]) * (1 + 2.0 * flash)
    col = col * (amb + np.array([1.4, 0.85, 0.4]) * diff[..., None]) + spec[..., None] * np.array([1.0, 0.8, 0.5])
    skyr = sstep(0.55, 0.8, tex(NOISE, X * 1.2 + 5, Z * 0.6)) * 0.18
    col = col + skyr[..., None] * np.array([0.35, 0.45, 0.8])
    col = col * (1 - 0.55 * sstep(4.6, 6.25, Z))[..., None]
    return col, tt, valid
