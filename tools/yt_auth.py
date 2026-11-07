"""One-time helper: get a YouTube refresh token for the bot.

1. Google Cloud Console -> new project -> enable "YouTube Data API v3".
2. OAuth consent screen: External, add your Google account as a test user,
   then click "Publish app" (In production) so the token doesn't expire after 7 days.
3. Credentials -> Create OAuth client ID -> "Desktop app" -> download JSON as client_secret.json here.
4. pip install google-auth-oauthlib && python tools/yt_auth.py
5. Sign in, choose the *Katha Kosh* channel, and copy the three printed values
   into GitHub repo secrets: YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
"""
import json
from google_auth_oauthlib.flow import InstalledAppFlow

flow = InstalledAppFlow.from_client_secrets_file("client_secret.json", scopes=["https://www.googleapis.com/auth/youtube.upload"])
creds = flow.run_local_server(port=0, prompt="consent", access_type="offline")
cfg = json.load(open("client_secret.json"))
cfg = cfg.get("installed") or cfg.get("web")
print("\nAdd these as GitHub secrets (don't share them):\n")
print("YT_CLIENT_ID     =", cfg["client_id"])
print("YT_CLIENT_SECRET =", cfg["client_secret"])
print("YT_REFRESH_TOKEN =", creds.refresh_token)
