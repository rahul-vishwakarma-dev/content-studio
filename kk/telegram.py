"""Post each katha to a Telegram channel (free, no limits). Secrets: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (@channel or -100…)."""
import os, requests


def publish(ep, video_path, caption, cover=None):
    tok = os.environ["TELEGRAM_BOT_TOKEN"]; chat = os.environ["TELEGRAM_CHAT_ID"]
    data = {"chat_id": chat, "caption": caption[:1024], "supports_streaming": "true", "width": "1080", "height": "1920"}
    files = {"video": open(video_path, "rb")}
    if cover and os.path.exists(cover):
        files["thumbnail"] = open(cover, "rb")
    r = requests.post(f"https://api.telegram.org/bot{tok}/sendVideo", data=data, files=files, timeout=600)
    j = r.json()
    if not j.get("ok"):
        raise RuntimeError(f"Telegram: {j.get('description', r.text[:300])}")
    msg = j["result"]; ch = msg["chat"].get("username")
    url = f"https://t.me/{ch}/{msg['message_id']}" if ch else None
    print("Telegram:", url or msg["message_id"])
    return {"id": msg["message_id"], "url": url}
