"""studio.scene25d — reusable 2.5D scene engine.

A real 3D pinhole camera (core.Cam) drives everything:
  * per-pixel shaded layers rendered at SW x SH with depth: ocean/sky (ocean.py), hull & deck planes (sets.py)
  * flat cartoon billboards placed at 3D positions via Cam.project (draw.py)
  * post stack (frame.post), word-pop captions (captions.py), parallel ffmpeg encode (encode.py)
Episodes only describe shots (camera keys, who stands where, timing); they never re-implement drawing.
"""
