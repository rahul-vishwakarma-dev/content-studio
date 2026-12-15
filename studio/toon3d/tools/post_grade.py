# Post grade for the cartoon look: soft bloom on highlights + gentle vignette (deterministic, PIL/numpy).
import sys, numpy as np
from PIL import Image, ImageFilter
def grade(src, dst):
    im = Image.open(src).convert('RGB'); w, h = im.size
    small = im.resize((w // 4, h // 4), Image.BILINEAR)
    a = np.asarray(small).astype(np.int16); lum = a.mean(axis=2, keepdims=True)
    hi = np.clip((a - 175) * 2.0, 0, 255) * (lum > 175)
    glow = Image.fromarray(hi.astype(np.uint8)).filter(ImageFilter.GaussianBlur(14)).resize((w, h), Image.BILINEAR)
    out = np.asarray(im).astype(np.uint16) + (np.asarray(glow).astype(np.uint16) * 3) // 10
    yy, xx = np.mgrid[0:h, 0:w]; d = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2
    vig = (1.0 - 0.18 * np.clip(d - 0.35, 0, 1)).astype(np.float32)[..., None]
    out = np.clip(out * vig, 0, 255) / 255.0
    out = np.clip(255 * (out ** 0.9) * 1.04, 0, 255).astype(np.uint8)  # gentle lift of mids
    Image.fromarray(out).save(dst)
if __name__ == '__main__':
    for s in sys.argv[1:]:
        a, b = s.split(':'); grade(a, b)
