# Where the engine lives and where renders go. Nothing here is machine-specific.
#   TOON3D_OUT   : output root (default <repo>/out/toon3d, git-ignored)
#   TOON3D_CACHE : cache for generated face images (default /tmp/toon3d_cache)
import os
ENGINE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(ENGINE, '..', '..'))
CACHE = os.environ.get('TOON3D_CACHE', '/tmp/toon3d_cache')

def out_dir(*parts):
    d = os.path.join(os.environ.get('TOON3D_OUT', os.path.join(REPO, 'out', 'toon3d')), *parts)
    os.makedirs(d, exist_ok=True)
    return d
