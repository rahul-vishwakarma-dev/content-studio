"""Hindi letters for the history engine: captions as ready-made pictures (the engine's canvas cannot join Devanagari) and the thumbnail. Needs Pillow with raqm."""
import json, os, re, struct
from PIL import Image, ImageDraw, ImageFont, features
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); FONT = os.path.join(HERE, "../../fonts/NotoSerifDevanagari-Variable.ttf")


def font(size):
    assert features.check("raqm"), "raqm missing: Hindi would be drawn broken"
    f = ImageFont.truetype(FONT, size, layout_engine=ImageFont.Layout.RAQM); axes = f.get_variation_axes(); f.set_variation_by_axes([a["maximum"] if b"eight" in a["name"] else a["default"] for a in axes]); return f


def captions(W, out, room=900):
    """W = the lines with their timed words. Two words at a time (three when they are short). Returns [[from, to, "@c000"]] and writes caps/*.rgba."""
    os.makedirs(f"{out}/caps", exist_ok=True); f = font(84); caps = []
    for ws in W:
        cur = []
        for j, x in enumerate(ws):
            cur.append(x); txt = " ".join(y["t"] for y in cur); nxt = ws[j + 1]["t"] if j + 1 < len(ws) else ""
            if nxt and not re.search(r"[.!?,।]$", x["t"]) and len(cur) < (3 if len(txt + nxt) < 11 else 2) and f.getlength(txt + " " + nxt) < room: continue
            im = Image.new("RGBA", (1080, 240), (0, 0, 0, 0)); d = ImageDraw.Draw(im); g = f if f.getlength(txt) < 1000 else font(66)
            d.text((544, 130), txt, font=g, anchor="mm", fill=(0, 0, 0, 230), stroke_width=9, stroke_fill=(0, 0, 0, 230)); d.text((540, 124), txt, font=g, anchor="mm", fill="#ffffff", stroke_width=9, stroke_fill="#000000")
            a = np.asarray(im).astype(np.uint16); a = np.dstack([a[..., :3] * a[..., 3:] // 255, a[..., 3:]]).astype(np.uint8); name = f"c{len(caps):03d}"
            with open(f"{out}/caps/{name}.rgba", "wb") as h: h.write(struct.pack("<ii", 1080, 240)); h.write(a.tobytes())
            caps.append([cur[0]["f0"] / 30, x["f1"] / 30, "@" + name]); cur = []
    return caps


def thumb(work, still, out):
    im = Image.open(still).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im); words = json.load(open(f"{work}/thumb.json"))["words"].split(); z = int(W * .17); rows, cur = [], ""
    for w in words:
        if cur and font(z).getlength(cur + " " + w) > W * .86: rows.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    rows.append(cur); y = H * .06
    for k, r in enumerate(rows):
        q = z
        while font(q).getlength(r) > W * .88: q -= 4
        d.text((W / 2, y), r, font=font(q), anchor="ma", fill="#FFD93B" if k % 2 == 0 else "#FFFFFF", stroke_width=int(q * .09), stroke_fill="#1d1218"); y += q * 1.32
    part = json.load(open(f"{work}/thumb.json")).get("part")
    if part: f = font(int(W * .062)); t = f"विक्रम-बेताल · भाग {part}"; n = f.getlength(t); d.rounded_rectangle([W / 2 - n / 2 - 34, H * .845, W / 2 + n / 2 + 34, H * .845 + W * .115], 28, fill="#b01e3c", outline="#FFD93B", width=5); d.text((W / 2, H * .845 + W * .057), t, font=f, anchor="mm", fill="#ffffff")
    im.save(out, quality=92)
