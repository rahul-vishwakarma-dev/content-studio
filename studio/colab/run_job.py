"""Run one render job on a Google Colab GPU, from a machine without one (a GitHub runner).

    python studio/colab/run_job.py studio/colab/jobs/benchmark_toon3d.json

Rents a VM with Google's official `colab` CLI, sends the needed repo folders, runs the commands, brings the outputs
back to colab_out/ and always releases the VM (an idle VM burns compute units). See studio/colab/README.md.
Sign-in: GOOGLE_APPLICATION_CREDENTIALS must point at the Google login file (the workflow writes it from a secret).
"""
import json, os, shlex, shutil, subprocess, sys, tarfile, tempfile, time

REPO = os.path.abspath(os.environ.get("COLAB_REPO", os.path.join(os.path.dirname(__file__), "..", "..")))
COLAB = shlex.split(os.environ.get("COLAB_BIN", "colab")) + ["--auth=adc"]
OUT = os.path.join(REPO, "colab_out")
POLL_S = float(os.environ.get("COLAB_POLL_S", 20))
VM = "/content/job"                       # everything lives here on the Colab VM
MAX_POLL_ERRORS = 8                       # a few dropped connections are normal; the job itself runs detached

SETUPS = {
    "none": "true",
    # Blender (bpy) needs Python 3.13, which is not Colab's own version, so it gets its own venv
    "toon3d": """
apt-get update -q >/dev/null
apt-get install -y -q ffmpeg libxi6 libxxf86vm1 libxfixes3 libxrender1 libgl1 libegl1 libsm6 libxkbcommon0 >/dev/null
command -v uv >/dev/null || pip install -q uv
uv venv -q --python 3.13 /content/venv
uv pip install -q --python /content/venv/bin/python -r studio/toon3d/requirements.txt
export PATH=/content/venv/bin:$PATH
""",
}

# Runs in the notebook kernel: reports new log text and, once finished, the exit code
POLL = """
import json, os
rc = open("{vm}/rc").read().strip() if os.path.exists("{vm}/rc") else None   # before the log, so no tail is lost
p = "{vm}/log.txt"; s = b""
if os.path.exists(p):
    with open(p, "rb") as f:
        f.seek({offset}); s = f.read(200000)
print("@@POLL" + json.dumps(dict(n=len(s), log=s.decode("utf-8", "replace"), rc=rc)))
"""

START = """
import os, subprocess, tarfile
os.makedirs("{vm}/repo", exist_ok=True)
tarfile.open("/content/job.tar.gz").extractall("{vm}/repo", filter="data")
subprocess.Popen(["bash", "{vm}/repo/.colab_job.sh"], stdin=subprocess.DEVNULL, stdout=open("{vm}/log.txt", "wb"),
                 stderr=subprocess.STDOUT, start_new_session=True)
print("@@STARTED")
"""


def colab(*args, code=None, check=True, timeout=1200):
    try:
        r = subprocess.run(COLAB + list(args), input=code, text=True, capture_output=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        r = subprocess.CompletedProcess(args, 124, "", f"no answer in {timeout} s")
    if check and r.returncode:
        raise RuntimeError(f"colab {args[0]} failed ({r.returncode}): {(r.stdout + r.stderr)[-1500:]}")
    return r


def job_script(job):
    """The bash script that runs on the VM. It always leaves an exit code in rc, also after a failed command."""
    outs = " ".join(shlex.quote(o) for o in job["outputs"])
    env = "\n".join(f"export {k}={shlex.quote(str(v))}" for k, v in job.get("env", {}).items())
    body = "\n".join(job["commands"])
    return f"""#!/bin/bash
cd {VM}/repo
(
set -eo pipefail
nvidia-smi --query-gpu=name,memory.total,driver_version --format=csv,noheader
echo "[setup] {job.get('setup', 'none')}"; T0=$SECONDS
{SETUPS[job.get('setup', 'none')]}
echo "[setup] took $((SECONDS - T0)) s"
{env}
{body}
tar czf {VM}/out.tar.gz -- {outs}
)
echo $? > {VM}/rc.tmp && mv {VM}/rc.tmp {VM}/rc
"""


def pack(job, path):
    with tarfile.open(path, "w:gz") as t:
        for inc in job["include"]:
            t.add(os.path.join(REPO, inc), arcname=inc,
                  filter=lambda i: None if "__pycache__" in i.name or "/.git" in i.name else i)
        with tempfile.NamedTemporaryFile("w", suffix=".sh") as f:
            f.write(job_script(job)); f.flush()
            t.add(f.name, arcname=".colab_job.sh")
    print(f"[colab] sending {os.path.getsize(path) / 1e6:.1f} MB", flush=True)


def rent(name, gpus):
    for g in gpus:
        r = colab("new", "-s", name, "--gpu", g, check=False)
        if r.returncode == 0:
            return g
        print(f"[colab] no {g}: {(r.stdout + r.stderr).strip()[-600:]}", flush=True)
    raise SystemExit("Colab gave none of the requested GPUs: " + ", ".join(gpus))


def wait(name, minutes):
    """Follow the detached job. Returns its exit code, or raises when the time budget is used up."""
    offset = errors = 0; end = time.time() + minutes * 60
    while time.time() < end:
        r = colab("exec", "-s", name, code=POLL.format(vm=VM, offset=offset), check=False, timeout=90)   # a poll can hang
        line = next((x for x in r.stdout.splitlines() if x.startswith("@@POLL")), None)
        if line is None:
            errors += 1
            print(f"[colab] no answer ({errors}/{MAX_POLL_ERRORS}): {(r.stdout + r.stderr).strip()[-300:]}", flush=True)
            if errors >= MAX_POLL_ERRORS: raise SystemExit("lost the Colab VM")
        else:
            errors = 0; d = json.loads(line[len("@@POLL"):]); offset += d["n"]
            if d["log"]: print(d["log"], end="", flush=True)
            if d["rc"] is not None and not d["n"]: return int(d["rc"])   # finished, and the whole log was read
            if d["n"]: continue
        time.sleep(POLL_S)
    raise SystemExit(f"stopped: over the job's {minutes} min limit")


def main():
    job = json.load(open(sys.argv[1]))
    gpus = job["gpu"] if isinstance(job["gpu"], list) else [job["gpu"]]
    name = os.environ.get("COLAB_SESSION", "render")
    shutil.rmtree(OUT, ignore_errors=True); os.makedirs(OUT)
    tmp = tempfile.mkdtemp(); pack(job, f"{tmp}/job.tar.gz")
    print(colab("usage").stdout.strip(), flush=True)       # also proves that the sign-in works, before renting
    gpu = rent(name, gpus); t0 = time.time()
    try:
        print(f"[colab] rented {gpu}", flush=True)
        colab("upload", "-s", name, f"{tmp}/job.tar.gz", "/content/job.tar.gz")
        if "@@STARTED" not in colab("exec", "-s", name, code=START.format(vm=VM)).stdout:
            raise SystemExit("the job did not start")
        rc = wait(name, job.get("max_minutes", 30))
        if rc: raise SystemExit(f"the job failed on Colab (exit {rc}), see the log above")
        colab("download", "-s", name, f"{VM}/out.tar.gz", f"{tmp}/out.tar.gz")
        with tarfile.open(f"{tmp}/out.tar.gz") as t: t.extractall(OUT, filter="data")
    finally:
        r = colab("stop", "-s", name, check=False)
        mins = (time.time() - t0) / 60
        print(f"[colab] VM released after {mins:.1f} min" if r.returncode == 0 else
              f"[colab] WARNING: stop failed, check colab.research.google.com > Manage sessions: {r.stdout}{r.stderr}")
        print(colab("sessions", check=False).stdout.strip())   # what Google still counts as rented
        print(colab("usage", check=False).stdout.strip())
    json.dump(dict(gpu=gpu, minutes=round(mins, 1)), open(f"{OUT}/colab_result.json", "w"))


if __name__ == "__main__":
    main()
