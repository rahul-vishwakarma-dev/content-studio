"""Post each katha to a Telegram channel (free). Secrets: TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID (@channel or -100…)."""
import os, subprocess, requests

LIMIT = 48_000_000   # a bot may upload 50 MB at most; storybook films are often 45-70 MB


def small_copy(path, limit=LIMIT):
    """The film itself if Telegram takes it, else a smaller copy beside it (same picture size, lower bitrate)."""
    if os.path.getsize(path) <= limit:
        return path
    secs = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path],
                                check=True, capture_output=True, text=True).stdout)
    rate = int(limit * 0.85 * 8 / secs) - 192_000   # 15% spare: the encoder can overshoot
    out = os.path.splitext(path)[0] + "_telegram.mp4"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path, "-c:v", "libx264", "-preset", "medium", "-profile:v", "high", "-pix_fmt", "yuv420p",
                    "-b:v", str(rate), "-maxrate", str(rate), "-bufsize", str(rate * 2), "-c:a", "copy", "-movflags", "+faststart", out], check=True)
    print(f"  Telegram copy: {os.path.getsize(path) / 1e6:.1f} MB -> {os.path.getsize(out) / 1e6:.1f} MB")
    return out


def publish(ep, video_path, caption, cover=None):
    tok = os.environ["TELEGRAM_BOT_TOKEN"]; chat = os.environ["TELEGRAM_CHAT_ID"]
    data = {"chat_id": chat, "caption": caption[:1024], "supports_streaming": "true", "width": "1080", "height": "1920"}
    files = {"video": open(small_copy(video_path), "rb")}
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
