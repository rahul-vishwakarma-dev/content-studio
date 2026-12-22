"""One Hindi line in every free-plan ElevenLabs voice (eleven_v3), one MP3 per voice, plus one MP3 of all of them in which a
Microsoft voice says each name first. Private test: posts nothing. No key is printed or saved."""
import asyncio, os, subprocess, time
from concurrent.futures import ThreadPoolExecutor
import edge_tts, requests

OUT = "productions/_voice_test/samples"
H = {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}
LINE = "अगस्त्य ने समुद्र को हथेली में भरा, और पी गए।"
NAMES = "George Brian Bill Roger Daniel Eric Chris Adam Will Liam Charlie Callum Harry Sarah Alice Matilda Jessica Bella Laura Lily River".split()
ids = {v["name"].split(" ")[0]: v["voice_id"] for v in requests.get("https://api.elevenlabs.io/v1/voices", headers=H, timeout=30).json()["voices"] if v["category"] == "premade"}


def make(n):
    p = f"{OUT}/{n.lower()}_eleven_v3.mp3"
    if not os.path.exists(p):
        for a in range(4):
            r = requests.post(f"https://api.elevenlabs.io/v1/text-to-speech/{ids[n]}?output_format=mp3_44100_128", headers=H, timeout=90,
                              json={"text": LINE, "model_id": "eleven_v3", "voice_settings": {"stability": 0.5}})
            if r.status_code != 429: break
            time.sleep(4 * (a + 1))
        print(n, r.status_code, "" if r.ok else r.text[:160]); r.raise_for_status(); open(p, "wb").write(r.content)
    asyncio.run(edge_tts.Communicate(n, "en-IN-NeerjaNeural").save(f"/tmp/{n}.mp3"))


with ThreadPoolExecutor(3) as ex: list(ex.map(make, NAMES))
args, f = [], ""
for i, n in enumerate(NAMES):
    args += ["-i", f"/tmp/{n}.mp3", "-i", f"{OUT}/{n.lower()}_eleven_v3.mp3"]
    f += f"[{2*i}:a]aresample=44100,aformat=channel_layouts=mono,loudnorm=I=-20,aresample=44100,apad=pad_dur=0.25[a{i}];[{2*i+1}:a]aresample=44100,aformat=channel_layouts=mono,loudnorm=I=-16,aresample=44100,apad=pad_dur=0.8[b{i}];"
f += "".join(f"[a{i}][b{i}]" for i in range(len(NAMES))) + f"concat=n={2*len(NAMES)}:v=0:a=1[o]"
subprocess.run(["ffmpeg", "-v", "error", "-y", *args, "-filter_complex", f, "-map", "[o]", "-b:a", "128k", "productions/_voice_test/all_voices.mp3"], check=True)
r = requests.get("https://api.elevenlabs.io/v1/user/subscription", headers=H, timeout=30).json(); print("credits left", r["character_limit"] - r["character_count"])
