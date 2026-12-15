# Compare a benchmark frame with the reference frame: SSIM (luma, 8x8 windows) and mean absolute difference.
import sys, numpy as np
from PIL import Image
def load(p): return np.asarray(Image.open(p).convert('L'), dtype=np.float64)
def ssim(a, b, k=8):
    h, w = (a.shape[0] // k) * k, (a.shape[1] // k) * k; a, b = a[:h, :w], b[:h, :w]
    A = a.reshape(h // k, k, w // k, k).swapaxes(1, 2).reshape(-1, k * k); B = b.reshape(h // k, k, w // k, k).swapaxes(1, 2).reshape(-1, k * k)
    ma, mb = A.mean(1), B.mean(1); va, vb = A.var(1), B.var(1); cov = ((A - ma[:, None]) * (B - mb[:, None])).mean(1)
    c1, c2 = (0.01 * 255) ** 2, (0.03 * 255) ** 2
    return float((((2 * ma * mb + c1) * (2 * cov + c2)) / ((ma ** 2 + mb ** 2 + c1) * (va + vb + c2))).mean())
ref = load(sys.argv[1])
for p in sys.argv[2:]:
    x = load(p); print(p, 'SSIM', round(ssim(ref, x), 4), 'meanAbsDiff', round(float(np.abs(ref - x).mean()), 2))
