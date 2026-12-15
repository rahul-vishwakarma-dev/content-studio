# Render a frame range of any toon3d scene with N Blender processes side by side.
#   python studio/toon3d/tools/render_parallel.py <scene.py> <f0> <f1> [workers]
# The scene must accept "frames f0 f1" and write numbered PNGs (env OUTDIR). Each worker gets an interleaved
# chunk and THREADS = cpu/workers. On CPU, 2 workers measured ~6% faster with identical pixels (SSIM 1.0);
# on a GPU (look.use_gpu auto-detects) use 1 worker. Logs: /tmp/toon3d_render_<f0>_<f1>.log
import os, sys, subprocess
PY = os.environ.get('BPY', sys.executable)
scene, f0, f1 = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
W = int(sys.argv[4]) if len(sys.argv) > 4 else int(os.environ.get('WORKERS', '2'))
threads = max(1, (os.cpu_count() or 2) // W)
chunks = [(f0 + i * (f1 - f0) // W, f0 + (i + 1) * (f1 - f0) // W) for i in range(W)]
procs = []
for a, b in chunks:
    env = dict(os.environ, THREADS=os.environ.get('THREADS', str(threads)))
    procs.append(subprocess.Popen([PY, scene, 'frames', str(a), str(b)], env=env,
                                  stdout=open(f'/tmp/toon3d_render_{a}_{b}.log', 'w'), stderr=subprocess.STDOUT))
codes = [p.wait() for p in procs]
print('exit codes', codes); sys.exit(max(codes))
