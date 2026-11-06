"""Hindi narration for one episode with Kokoro (offline)."""
import json, os
import numpy as np, soundfile as sf

SR = 24000


def synth(ep, workdir, models_dir, voice="hm_omega", speed=1.0):
    from kokoro_onnx import Kokoro
    k = Kokoro(os.path.join(models_dir, "kokoro-v1.0.onnx"), os.path.join(models_dir, "voices-v1.0.bin"))
    segs = [dict(s) for s in ep["segments"]]
    out, t = [np.zeros(int(0.6 * SR), dtype=np.float32)], 0.6
    for s in segs:
        a, sr = k.create(s["text"], voice=ep.get("voice", voice), speed=ep.get("speed", speed), lang="hi")
        nz = np.where(np.abs(a) > 0.01)[0]
        a = a[max(nz[0] - 600, 0): nz[-1] + 1500].astype(np.float32)
        s["start"], s["end"] = t, t + len(a) / SR
        gap = 0.45
        out += [a, np.zeros(int(gap * SR), dtype=np.float32)]
        t += len(a) / SR + gap
    sf.write(os.path.join(workdir, "voice.wav"), np.concatenate(out), SR)
    timing = {"segments": segs, "duration": t}
    json.dump(timing, open(os.path.join(workdir, "timing.json"), "w"), ensure_ascii=False, indent=1)
    return timing
