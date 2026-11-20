"""Post a rendered Kabhi Socha Short to YouTube via bundle.social. Usage: ks_post.py <id>|--accounts"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from kk import bundle
if sys.argv[1] == "--accounts":
    for a in bundle.accounts(): print("account:", a)
    sys.exit()
p = json.load(open("kabhi-socha/posts.json"))[sys.argv[1]]
print("posted:", bundle.publish_youtube(p["video"], p["title"], p["description"], channel=os.environ.get("KS_CHANNEL", "Kabhi")))
