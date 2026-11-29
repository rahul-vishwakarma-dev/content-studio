"""Frame buffer helpers (numpy <-> cairo), upscaling and the shared post stack (bloom, flash, vignette)."""
import numpy as np
from scipy.ndimage import gaussian_filter, zoom
from .config import W, H


def to_np(surf):
    return np.ndarray((H, W, 4), np.uint8, surf.get_data())


def np_to_surf(img, surf):
    a = to_np(surf); a[..., 0] = img[..., 2]; a[..., 1] = img[..., 1]; a[..., 2] = img[..., 0]; a[..., 3] = 255
    surf.mark_dirty()


def up(a):
    return zoom(a, (H / a.shape[0], W / a.shape[1]) + ((1,) if a.ndim == 3 else ()), order=1)


_VIG = None
def post(surf, flash=0.0, bloom_k=1.4, vignette=0.55):
    """In-place: bloom on highlights, lightning flash, vignette."""
    global _VIG
    surf.flush()
    img = to_np(surf)[..., [2, 1, 0]].astype(np.float32) / 255
    br = np.clip(img[::4, ::4] - 0.7, 0, 1)
    img = img + up(gaussian_filter(br, (6, 6, 0))) * bloom_k
    if flash > 0.01: img = img + flash * 0.35 * np.array([0.7, 0.75, 1.0])
    if _VIG is None:
        yy, xx = np.ogrid[:H, :W]
        _VIG = 1 - np.clip(((xx - W / 2) ** 2 / (W * 0.75) ** 2 + (yy - H / 2) ** 2 / (H * 0.68) ** 2) - 0.25, 0, 1)
    img = img * (1 - vignette * (1 - _VIG))[..., None]
    np_to_surf((np.clip(img, 0, 1) * 255).astype(np.uint8), surf)
