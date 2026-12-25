"""python channels/katha_kosh/betaal/stash.py <film> <film.mp4> <thumbnail.jpg>   puts a finished film in the bucket as Katha Kosh stock, where run.py finds it. Posts nothing."""
import os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); sys.path[:0] = [ROOT, os.path.join(ROOT, "studio/history")]
os.environ["HK_STORIES"] = os.path.dirname(os.path.abspath(__file__))
from PIL import Image
import compile as story
from studio import stock
i, film, thumb = sys.argv[1:]; s = story.stories()[i]
im = Image.open(thumb).convert("RGB").resize((1280, 2276)); im.crop((0, 60, 1280, 780)).save("/tmp/cover_landscape.jpg", quality=90)
m = stock.put("kk", i, stock.film_key(i), {"video.mp4": film, "cover_vertical.jpg": thumb, "cover_landscape.jpg": "/tmp/cover_landscape.jpg"}, title=s["title"], voice="eleven")
print("in the bucket:", m.get("names"))
