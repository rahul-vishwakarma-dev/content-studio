"""Big Head Tales: make the voice for VOICE-PENDING films on GitHub, then mark them READY (no Claude session needed).

A prep run that finished everything except the voice leaves film/<id> with a last commit
"VOICE-PENDING: ...". Its film.py / assemble.py time the edit from voice/words.json (studio/toon3d/bht.py), so once the
voice exists nothing else has to change. Run daily by .github/workflows/big_head_tales_voice.yml:

    python channels/big_head_tales/voice_pending.py        # oldest first

The voice is the free English one (studio/voice/kokoro_en.py, no credits), also for films whose episode.json still names Adam.
For each film: make_voice.py -> check the voice has every script word -> commit the voice +
"READY: <id> (voice made on GitHub)" to film/<id>. The render workflow picks READY films up.
A voice whose word count does not match the script is not used: the film gets "HOLD: voice words != script".
"""
import json, os, subprocess, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_next as rn  # noqa: E402

REPO = rn.REPO
MAX_FILMS = int(os.environ.get("MAX_FILMS", 40))


def main():
    rn.fetch("film/")
    pending = []
    for f in rn.branches("film/"):
        t, subj = rn.commit_info(f"origin/film/{f}")
        if subj.startswith("VOICE-PENDING"): pending.append((t, f))
    pending.sort()
    print(f"{len(pending)} VOICE-PENDING film(s): {', '.join(f for _, f in pending) or '-'}")
    if not pending: return
    made, failed = 0, []
    for _, f in pending[:MAX_FILMS]:
        rn.sh(f"git checkout -q -B film/{f} origin/film/{f}")
        d = f"productions/{f}"
        ep = json.load(open(os.path.join(REPO, d, "episode.json")))
        # BHT_VOICE_TOOLS: a copy of main's voice code (film branches can be older)
        mv = os.path.join(os.environ.get("BHT_VOICE_TOOLS") or REPO, "studio/toon3d/tools/make_voice.py")
        r = subprocess.run([sys.executable, mv, d], cwd=REPO, text=True, capture_output=True)
        log = (r.stdout + r.stderr).strip(); print(log[-600:])
        os.makedirs(os.path.join(REPO, d, "voice"), exist_ok=True)
        open(os.path.join(REPO, d, "voice", "last_run_log.txt"), "w").write(log + "\n")
        wp = os.path.join(REPO, d, "voice", "words.json")
        if r.returncode or not os.path.exists(wp):
            print(f"::warning::{f}: voice failed, the film stays VOICE-PENDING"); failed.append(f)
            rn.sh(f"git checkout -q -- . && git clean -fdq {d}/voice"); continue
        n_words, n_script = len(json.load(open(wp))), len(" ".join(ep["script"]).split())
        rn.sh(f"git add {d}/voice")
        if n_words != n_script:
            rn.sh(f"git commit -qm 'HOLD: {f} voice has {n_words} words, script {n_script}'")
        else:
            rn.sh(f"git commit -qm 'Animation: voice for {f}'")
            rn.sh(f"git commit -q --allow-empty -m 'READY: {f} (voice made on GitHub)'")
            made += 1
        rn.sh(f"git push -q origin film/{f}")
        print(f"{f}: done")
    print(f"voices made: {made}")
    if failed: sys.exit("voice failed: " + ", ".join(failed))


if __name__ == "__main__":
    main()
