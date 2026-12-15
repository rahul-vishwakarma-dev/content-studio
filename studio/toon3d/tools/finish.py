# Finish a rendered frame folder into a verified deliverable:
#   grade (bloom + vignette) -> H.264 MP4 -> FFprobe check -> frame QA -> contact sheet [-> side-by-side with a reference]
#   python studio/toon3d/tools/finish.py <frames_dir> <out.mp4> [--cuts 45,90] [--ref ref.mp4 --pairs 2.0:0.5,9.0:1.95]
#                                         [--fps 30] [--size 1080x1920] [--no-grade]
# Exits non-zero if the file is not exactly the required size / fps / frame count (never ship an unverified render).
import argparse, glob, json, os, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from post_grade import grade

ap = argparse.ArgumentParser()
ap.add_argument('frames'); ap.add_argument('out')
ap.add_argument('--fps', type=int, default=30); ap.add_argument('--size', default='1080x1920')
ap.add_argument('--cuts', default=''); ap.add_argument('--ref'); ap.add_argument('--pairs', default='')
ap.add_argument('--no-grade', action='store_true'); ap.add_argument('--crf', default='16')
a = ap.parse_args()
W, H = map(int, a.size.split('x'))
src = sorted(glob.glob(os.path.join(a.frames, '*.png')))
if not src: sys.exit(f'no PNG frames in {a.frames}')
seq = a.frames
if not a.no_grade:
    seq = a.frames.rstrip('/') + '_graded'; os.makedirs(seq, exist_ok=True)
    for f in src: grade(f, os.path.join(seq, os.path.basename(f)))
first = int(os.path.splitext(os.path.basename(src[0]))[0])
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(a.fps), '-start_number', str(first), '-i', os.path.join(seq, '%04d.png'),
                '-c:v', 'libx264', '-profile:v', 'high', '-preset', 'slow', '-crf', a.crf, '-pix_fmt', 'yuv420p', '-movflags', '+faststart', a.out], check=True)
pr = json.loads(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-count_frames', '-show_entries',
                               'stream=codec_name,width,height,r_frame_rate,nb_read_frames:format=duration', '-of', 'json', a.out],
                              capture_output=True, text=True).stdout)
st = pr['streams'][0]; rep = dict(codec=st['codec_name'], width=st['width'], height=st['height'], fps=st['r_frame_rate'],
                                  frames=int(st['nb_read_frames']), duration=float(pr['format']['duration']))
ok = rep['codec'] == 'h264' and (rep['width'], rep['height']) == (W, H) and rep['fps'] == f'{a.fps}/1' and rep['frames'] == len(src)
print('FFPROBE', json.dumps(rep), 'OK' if ok else 'FAILED')
# frame QA on a small grey copy: frozen frames, jumps (expected only at cuts / impacts), luma flicker
w, h = 270, 480
raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', a.out, '-vf', f'scale={w}:{h},format=gray', '-f', 'rawvideo', '-'], capture_output=True).stdout
fr = np.frombuffer(raw, np.uint8).reshape(-1, h, w).astype(np.int16)
lum = fr.mean(axis=(1, 2)); d = np.abs(np.diff(fr, axis=0)).mean(axis=(1, 2)); cuts = {int(c) for c in a.cuts.split(',') if c}
jl = np.abs(np.diff(lum)); steps = [float(j) for i, j in enumerate(jl) if i + 1 not in cuts]
qa = dict(frozen=int((d < 0.2).sum()), biggest_jumps=[(int(i) + 1, round(float(d[i]), 1)) for i in np.argsort(d)[-4:][::-1]],
          luma_range=(round(float(lum.min()), 1), round(float(lum.max()), 1)), max_luma_step_outside_cuts=round(max(steps) if steps else 0, 2))
print('QA', json.dumps(qa))
base = os.path.splitext(a.out)[0]
n = len(fr); idx = [int(i * (n - 1) / 7) for i in range(8)]
sel = '+'.join(f'eq(n\\,{i})' for i in idx)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', a.out, '-vf', f"select='{sel}',scale=270:480,tile=8x1", '-fps_mode', 'vfr', '-frames:v', '1', base + '_contact.jpg'], check=True)
if a.ref and a.pairs:
    def grab(s, t, o): subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-ss', str(t), '-i', s, '-frames:v', '1', o], check=True)
    pairs = [tuple(map(float, p.split(':'))) for p in a.pairs.split(',')]
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 30)
    except OSError: f = ImageFont.load_default()
    PW, PH = 540, 960; c = Image.new('RGB', ((PW * 2 + 30) * len(pairs) - 30, PH + 60), (18, 18, 18)); dr = ImageDraw.Draw(c); x = 0
    for i, (tr, to) in enumerate(pairs):
        grab(a.ref, tr, f'/tmp/_r{i}.png'); grab(a.out, to, f'/tmp/_o{i}.png')
        for p, l in ((f'/tmp/_r{i}.png', 'REFERENCE'), (f'/tmp/_o{i}.png', 'OURS')):
            c.paste(Image.open(p).convert('RGB').resize((PW, PH)), (x, 60)); dr.text((x + 10, 14), l, fill=(255, 225, 120), font=f); x += PW
        x += 30
    c.save(base + '_side_by_side.jpg', quality=90)
json.dump(dict(ffprobe=rep, ok=ok, qa=qa), open(base + '_qa.json', 'w'), indent=1)
sys.exit(0 if ok else 1)
