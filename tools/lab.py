"""Quick lab: try edge-tts Hindi voices and Pollinations scene images. Outputs to lab_out/."""
import asyncio, json, os, sys, time, urllib.parse, urllib.request
OUT = "lab_out"; os.makedirs(OUT, exist_ok=True)
TEXT = "कहते हैं, लक्ष्मण जी ने कुटिया के चारों ओर एक रेखा खींची, और कहा, माता, इसे पार मत करना।"


async def voices():
    import edge_tts
    for v in ["hi-IN-MadhurNeural", "hi-IN-SwaraNeural"]:
        for rate in ["-8%"]:
            c = edge_tts.Communicate(TEXT, v, rate=rate, boundary="WordBoundary")
            w = []
            with open(f"{OUT}/{v}{rate}.mp3", "wb") as f:
                async for ch in c.stream():
                    if ch["type"] == "audio": f.write(ch["data"])
                    elif ch["type"] == "WordBoundary": w.append([ch["text"], ch["offset"] / 1e7, ch["duration"] / 1e7])
            json.dump(w, open(f"{OUT}/{v}{rate}.json", "w"), ensure_ascii=False)
            print(v, rate, len(w), "words", w[:3])


STYLE = ("flat vector illustration, modern Indian mythology animation style, clean bold shapes, soft gradients, "
         "warm cinematic lighting, rich saffron maroon and deep indigo palette, detailed, high quality, vertical composition, no text, no watermark")
PROMPTS = [
    "Lakshman drawing a glowing protective golden line on the ground around a small forest hut at dusk, Sita standing at the hut door",
    "ten-headed demon king Ravana with golden crowns standing in a grand red palace hall lit by fire lamps",
    "a young boy Dhruva meditating alone in a dark forest at night, a bright star shining above him",
]


def images():
    tok = os.environ.get("POLLINATIONS_TOKEN", "")
    for i, p in enumerate(PROMPTS):
        q = urllib.parse.quote(p + ", " + STYLE)
        url = f"https://image.pollinations.ai/prompt/{q}?width=1080&height=1920&model=flux&nologo=true&seed=42"
        req = urllib.request.Request(url, headers={"User-Agent": "kathakosh-bot"} | ({"Authorization": f"Bearer {tok}"} if tok else {}))
        for attempt in range(4):
            try:
                data = urllib.request.urlopen(req, timeout=180).read()
                open(f"{OUT}/img{i}.jpg", "wb").write(data); print("img", i, len(data)); break
            except Exception as e:
                print("img", i, "attempt", attempt, e); time.sleep(20)
        time.sleep(16)


def llm():
    sys_p = ("You turn one line of a Hindi mythology narration into a short English image prompt for a flat vector illustration. "
             "Describe characters, setting, action, lighting. Gods are shown respectfully and serenely. No text in image. Max 45 words. Output only the prompt.")
    body = json.dumps({"model": "openai", "messages": [{"role": "system", "content": sys_p},
                       {"role": "user", "content": "Episode: लक्ष्मण रेखा. Line: " + TEXT}]}).encode()
    try:
        r = urllib.request.urlopen(urllib.request.Request("https://text.pollinations.ai/openai", body, {"Content-Type": "application/json", "User-Agent": "kathakosh-bot"}), timeout=90)
        print("LLM:", json.load(r)["choices"][0]["message"]["content"])
    except Exception as e:
        print("LLM failed", e)


asyncio.run(voices()); llm(); images()
