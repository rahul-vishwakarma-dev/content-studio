"""Put a finished film in the R2 stock, where the Kabhi Socha posting workflow finds it.  to_r2.py <film> <folder with film.mp4 and thumbnail.jpg>"""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, ROOT)
from studio import stock  # noqa: E402

film, folder = sys.argv[1:3]
script = json.load(open(os.path.join(ROOT, "productions", film, "script.json"), encoding="utf-8"))
stock.put("ks", film, "film:" + film, {"video.mp4": os.path.join(folder, "film.mp4"), "cover.jpg": os.path.join(folder, "thumbnail.jpg")},
          title=script["title"], voice="eleven")   # the key must match stock_key() in kabhi-socha/ks_run.py
