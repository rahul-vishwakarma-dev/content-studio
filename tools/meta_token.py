"""One-time helper: turn a short-lived Meta user token into the bot's permanent Page token.

Before running:
1. Facebook Page "Katha Kosh" linked to Instagram @kathakosh_official.
2. developers.facebook.com -> Create app (type: Business) -> add "Instagram" (Facebook Login for Business).
3. Graph API Explorer: pick your app, add permissions
   instagram_basic, instagram_content_publish, pages_show_list, pages_read_engagement, business_management
   -> Generate Access Token (log in, allow the Katha Kosh Page) -> copy the token.

Run on your laptop (never paste these in chat):
  APP_ID=... APP_SECRET=... USER_TOKEN=... python tools/meta_token.py
Then add the printed values as GitHub secrets META_ACCESS_TOKEN and META_IG_USER_ID.
"""
import json, os, urllib.parse, urllib.request

VER = "v24.0"
G = f"https://graph.facebook.com/{VER}"


def get(path, **p):
    with urllib.request.urlopen(f"{G}/{path}?{urllib.parse.urlencode(p)}") as r:
        return json.loads(r.read())


ll = get("oauth/access_token", grant_type="fb_exchange_token", client_id=os.environ["APP_ID"],
         client_secret=os.environ["APP_SECRET"], fb_exchange_token=os.environ["USER_TOKEN"])["access_token"]
pages = get("me/accounts", access_token=ll, fields="name,access_token,instagram_business_account")["data"]
for p in pages:
    ig = (p.get("instagram_business_account") or {}).get("id")
    print(f"\nPage: {p['name']}")
    if ig:
        print("META_IG_USER_ID   =", ig)
        print("META_ACCESS_TOKEN =", p["access_token"], "  (Page token from a long-lived user token: does not expire)")
    else:
        print("  (no Instagram account linked to this Page)")
