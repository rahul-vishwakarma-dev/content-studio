"""Shared render settings for 2.5D scenes."""
import os
W, H, FPS = 1080, 1920, 30
SW, SH = 540, 960            # per-pixel shader resolution (upscaled to W x H)
INK = (0.09, 0.06, 0.13)     # outline colour
REPO = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FONT_CAPTION = os.path.join(REPO, "fonts", "Montserrat-Variable.ttf")
