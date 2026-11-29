"""Parallel frame rendering piped into ffmpeg (H.264 + AAC), thumbnail = first frame."""
import os, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image
from .config import W, H, FPS


def load_audio(path, sr=44100):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-f", "f32le", "-ac", "1", "-ar", str(sr), "-"], capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)


def write_wav(path, mono, sr=44100):
    import wave
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    pcm = (np.repeat(np.clip(mono, -1, 1)[:, None], 2, 1) * 32767).astype(np.int16)
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes(pcm.tobytes())


def render_video(out, frame_fn, jobs, wav, workers=None):
    """frame_fn(job) -> BGRA bytes. jobs: picklable list, one per frame."""
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "bgra", "-s", f"{W}x{H}", "-r", str(FPS),
                           "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
                           "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    with Pool(workers or int(os.environ.get("WORKERS", os.cpu_count() or 2))) as pool:
        for k, buf in enumerate(pool.imap(frame_fn, jobs, chunksize=2)):
            ff.stdin.write(buf)
            if k == 0:
                Image.fromarray(np.frombuffer(buf, np.uint8).reshape(H, W, 4)[..., [2, 1, 0]]).save(os.path.splitext(out)[0] + "_thumb.png")
    ff.stdin.close()
    if ff.wait() != 0: raise RuntimeError("ffmpeg failed")
