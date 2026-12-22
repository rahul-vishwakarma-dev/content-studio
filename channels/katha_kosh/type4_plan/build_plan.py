#!/usr/bin/env python3
"""Check plan.json and write README.md and briefs/*.md from it.

Planning only: this folder is not read by run.py, so nothing here can be posted.
Usage: python3 channels/katha_kosh/type4_plan/build_plan.py [--check]
"""
import datetime as dt
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
FORMAT_DOC = "docs/video-types/katha-kosh-illustrated-2d.md"
FORMAT_NOTION = "https://app.notion.com/p/43e75ba8649e8134987bf96ab7a05f6e"
SLOT_TIME = {"am": "09:00", "pm": "19:00"}
SLOT_WHERE = {"am": "Instagram, YouTube, Telegram", "pm": "YouTube, Telegram"}
KIND = {
    "scheduled": "Scheduled, not published (old look). Type 4 remake brief ready",
    "held": "Held, never published: repeats an earlier story. Type 4 brief ready, no date yet",
    "parked": "Draft (parked episode). Brief revised for Type 4",
    "new": "Planned (new story). Brief ready for Type 4",
}
WORDS_PER_SECOND = 2.6  # Brian, measured with the pauses between lines
END_HOLD = 3.0  # the last picture stays, so the ending lands


def words(text):
    return len(text.replace(",", " ").split())


def seconds(film):
    return sum(words(s["line_hi"]) for s in film["shots"]) / WORDS_PER_SECOND + END_HOLD


def day(iso):
    return dt.date.fromisoformat(iso)


def nice(iso):
    return day(iso).strftime("%a %d %b %Y")


def order(film):
    return film["date"], film["slot"]


def status(film):
    return "Film finished. Waits for Rahul's voice choice, then it is queued" if film.get("film") == "finished" else KIND[film["kind"]]


def on_air(plan):
    """Films that take a slot in the new format; a queued old-look episode is only the fallback for its slot."""
    return sorted((f for f in plan["films"] if f["kind"] in ("parked", "new")), key=order)


def new_assets(plan):
    """What each film must add to the engine, given everything earlier films already built."""
    have_p = {k for k, v in plan["puppets"].items() if v["status"] == "ready"}
    have_s = {k for k, v in plan["sets"].items() if v["status"] == "ready"}
    result = {}
    for film in on_air(plan):
        wanted = []
        for c in film["cast"]:
            wanted += [plan["puppets"][c].get("base"), c]
        need_p = [c for c in dict.fromkeys(wanted) if c and c not in have_p]
        need_s = sorted({s["set"] for s in film["shots"]} - have_s)
        result[film["id"]] = (need_p, need_s)
        have_p.update(need_p)
        have_s.update(need_s)
    return result


def check(plan):
    errors = []
    start, end = map(day, plan["window"])
    taken = {"scheduled": set(), "type4": set()}
    for film in plan["films"]:
        name = film["id"]
        if film["kind"] == "held":
            if film["date"]:
                errors.append(f"{name}: held films have no date")
        else:
            if not start <= day(film["date"]) <= end:
                errors.append(f"{name}: outside the window")
            group = taken["scheduled" if film["kind"] == "scheduled" else "type4"]
            if order(film) in group:
                errors.append(f"{name}: slot used twice")
            group.add(order(film))
        count = sum(words(s["line_hi"]) for s in film["shots"])
        if not 45 <= count <= 80:
            errors.append(f"{name}: {count} words, must be 45 to 80")
        if not 20 <= seconds(film) <= 35:
            errors.append(f"{name}: about {seconds(film):.0f} s, must be 20 to 35")
        errors += [f"{name}: unknown puppet {c}" for c in film["cast"] if c not in plan["puppets"]]
        errors += [f"{name}: unknown set {s['set']}" for s in film["shots"] if s["set"] not in plan["sets"]]
        if not film["sources"]:
            errors.append(f"{name}: no source")
        if film["kind"] != "new" and not film["what_changed"]:
            errors.append(f"{name}: revision not explained")
        for folder in ("", "parked"):
            if os.path.exists(os.path.join(ROOT, "episodes", folder, f"{name}.json")):
                errors.append(f"{name}: is in episodes/, it could be posted")
    backed = {(f["date"], f["slot"]) for f in plan["fallbacks"]}
    errors += [f"{key}: a new film and a queued episode, but no fallback entry" for key in taken["scheduled"] & taken["type4"] - backed]
    return errors


def shot_table(plan, film):
    rows = ["| # | Time | Narration (Hindi) | Picture and action | Set | Camera | Key words on screen |",
            "|---|---|---|---|---|---|---|"]
    clock = 0.0
    for number, shot in enumerate(film["shots"], 1):
        stop = clock + words(shot["line_hi"]) / WORDS_PER_SECOND
        if number == len(film["shots"]):
            stop += END_HOLD
        rows.append(f"| {number} | {clock:.1f} to {stop:.1f} s | {shot['line_hi']} | {shot['picture']} "
                    f"| {shot['set']} | {shot['camera']} | {shot['key_words_hi']} |")
        clock = stop
    return "\n".join(rows)


def brief(plan, film, assets):
    puppets, sets = plan["puppets"], plan["sets"]
    used_sets = list(dict.fromkeys(s["set"] for s in film["shots"]))
    slot = "none yet"
    if film["date"]:
        slot = f"{nice(film['date'])}, {SLOT_TIME[film['slot']]} IST ({SLOT_WHERE[film['slot']]})"
    out = [f"# {film['title']}", ""]
    out += ["| | |", "|---|---|",
            f"| Video ID | `{film['id']}` |",
            f"| Target slot | {slot} |",
            "| Video type | 4, illustrated 2D mythological storybook |",
            f"| Status | {status(film)} |",
            f"| Existing episode | {'`' + film['existing_episode'] + '`' if film['existing_episode'] else 'none, new story'} |",
            f"| Core topic and summary | {film['topic']} |",
            f"| Opening hook | {film['shots'][0]['line_hi']} |",
            f"| Narrative structure | {film['structure']} |",
            "| Main visual moments | Shot 1 (hook image), shots 4 and 5 (the turn), shot 6 (pay-off) |",
            f"| Expected length | about {seconds(film):.0f} s, {sum(words(s['line_hi']) for s in film['shots'])} words, {len(film['shots'])} shots (estimate, voice sets the final timing) |",
            ""]
    if film["kind"] == "scheduled":
        out += ["> The queued old-look episode keeps this slot. Use this brief for a remake, or if Rahul asks to hold the old version. "
                "A remake gets its own new date.", ""]
    if film["what_changed"]:
        out += ["## What changed from the old brief", "", film["what_changed"], ""]
    out += ["## Storyboard and script", "", shot_table(plan, film), "",
            "All joins are clean cuts. Frame 1 already shows the hook subject large and moving, and is also the cover scene. "
            "In the last 1.5 s the picture keeps moving and a small ivory line reads: रोज़ नई कथा के लिए Follow करें।", ""]
    out += ["## Visual direction, colour and light", "",
            "Softly painted layers, ink contour #2a1c13, aged paper, fine grain, soft vignette. No pure white. "
            "One warm source per shot against a cool background, and a soft halo behind the main figure.", "",
            "| Set | Foreground | Middle | Background | Light | Key colours |", "|---|---|---|---|---|---|"]
    out += [f"| {s} | {sets[s]['foreground']} | {sets[s]['middle']} | {sets[s]['background']} | {sets[s]['light']} | {sets[s]['palette']} |"
            for s in used_sets]
    out += ["", "## Characters", ""]
    out += [f"- **{c}** ({'ready' if puppets[c]['status'] == 'ready' else 'to build'}): {puppets[c]['design']}" for c in film["cast"]]
    out += ["", "## Animation", "",
            "- Every actor breathes and blinks, and the parts move slightly out of step. One clear action per shot, as written above.",
            "- Walking feet stay planted. Cloth, flames, leaves, water or motes keep moving when the actor is still.",
            "- Parallax between the layers on every camera move. No shake, whip pan or dissolve.", "",
            "## On-screen text", "",
            "- Full narration as Hindi captions, words brightening in turn. Ivory rgb(250,243,226); the key words in the table in muted turquoise rgb(122,208,197).",
            "- Test font: Noto Serif Devanagari Bold (in the repo). Chosen by Rahul on 22 Dec.",
            "- No box, never on a face, inside the safe area above the app buttons.", "",
            "## Assets", ""]
    if film["id"] in assets:
        need_p, need_s = assets[film["id"]]
        rigs = [p for p in need_p if puppets[p]["status"] == "rig"]
        skins = [p for p in need_p if puppets[p]["status"] == "skin"]
        out += [f"- New rigs to draw for this film: {', '.join(rigs) or 'none'}",
                f"- New costumes or faces on an existing rig: {', '.join(skins) or 'none'}",
                f"- New sets: {', '.join(need_s) or 'none'}"]
    else:
        missing = [c for c in film["cast"] if puppets[c]["status"] != "ready"]
        out += [f"- Not drawn today: {', '.join(missing)}; sets {', '.join(s for s in used_sets if sets[s]['status'] != 'ready') or 'none'}. "
                "Some will exist by the time a remake is made."]
    out += [f"- Props: {', '.join(film['props'])}",
            "- Voice: one natural Hindi take. Music: soft, light, no heavy drone. Both need the untested Type 4 audio route.", "",
            "## Facts and sources", "", film["facts"], ""]
    out += [f"- <{u}>" for u in film["sources"]]
    out += ["", f"**Take care:** {film['care']}", "",
            "## Render", "", "```bash",
            f"# after productions/{film['id']}/ (index.html, film.js) exists",
            f"node studio/storybook2d/render.mjs productions/{film['id']} /tmp/f --only 0,150,300,450,600,750",
            f"bash studio/storybook2d/build.sh productions/{film['id']} out {film['id']} {round(seconds(film) * 30)}",
            "```", "",
            "The build script mixes the sound when the film folder has a `voice/` folder.", "",
            "## Dependencies and approvals", "",
            "- [x] Hindi lettering: Noto Serif Devanagari Bold, chosen by Rahul on 22 Dec",
            "- [ ] Voice source settled (ElevenLabs credits or the stand-in voice)",
            "- [ ] New rigs and sets above drawn and approved as stills",
            "- [ ] `state/posted.json` checked: this story has not gone out in the old look meanwhile",
            "- [ ] Chapter references rechecked at script lock",
            "- [ ] Voice settled by Rahul. Only then is it added to `episodes/`", "",
            "## Quality check", "",
            "- [ ] Reads as an illustrated storybook, not 3D, anime, slides or the old puppet look",
            "- [ ] Hook subject large and clear in the first frame, hook text readable at once",
            "- [ ] Same face, costume and proportions in every shot; weapons and hands correct",
            "- [ ] No sliding feet, frozen actor or repeated leaf pattern; every join is a clean cut",
            "- [ ] Captions correct in Hindi, never on a face, readable on a phone",
            "- [ ] Picture matches the spoken line in every shot; the story is complete in one film",
            "- [ ] Whole MP4 watched with sound, not only stills",
            "- [ ] ffprobe: 1080×1920, 30 fps, h264, yuv420p, expected frame count", ""]
    return "\n".join(out)


def readme(plan, assets):
    films = {order(f): f for f in plan["films"] if f["date"]}
    films.update({order(f): f for f in on_air(plan)})
    fallback = {(f["date"], f["slot"]): f for f in plan["fallbacks"]}
    swaps = {(s["date"], s["slot"]): s for s in plan["swaps"]}
    posted = {(p["date"], p["slot"]): p["episode"] for p in plan["already_posted"]}
    start, end = map(day, plan["window"])
    count = {k: sum(f["kind"] == k for f in plan["films"]) for k in KIND}
    rows, old_look = [], 0
    for offset in range((end - start).days + 1):
        date = (start + dt.timedelta(offset)).isoformat()
        for slot in ("am", "pm"):
            key = (date, slot)
            when = f"{nice(date)} | {SLOT_TIME[slot]}"
            if key in posted:
                rows.append(f"| {when} | `{posted[key]}` | old look | Already published, untouched |")
            elif key in films and films[key]["kind"] in ("new", "parked"):
                f = films[key]
                note = "**Film finished**, waits for the Viraj voice" if f.get("film") == "finished" else "To make" if f["kind"] == "new" else "To make, brief revised"
                if key in fallback:
                    note += f". Without a yes by {fallback[key]['decide_by']} the queued `{fallback[key]['episode']}` goes out"
                rows.append(f"| {when} | [{f['title']}](briefs/{f['id']}.md) | **Type 4** | {note} |")
            elif key in swaps:
                s = swaps[key]
                rows.append(f"| {when} | `{s['episode']}` | old look (exception) | Scheduled, replaces `{s['replaces']}` |")
            elif key in films and films[key]["kind"] == "scheduled":
                f = films[key]
                rows.append(f"| {when} | `{f['existing_episode']}` ([remake brief](briefs/{f['id']}.md)) | old look (exception) | Scheduled, not published |")
            else:
                old_look += 1
                rows.append(f"| {when} | Automatic pick by the pipeline | old look (exception) | Not chosen yet |")
    air = on_air(plan)
    total_p = [p for a in assets.values() for p in a[0]]
    rigs = [p for p in total_p if plan["puppets"][p]["status"] == "rig"]
    detail = ["| Film | New rigs | New costumes | New sets |", "|---|---|---|---|"]
    for f in air:
        need_p, need_s = assets[f["id"]]
        r = [p for p in need_p if plan["puppets"][p]["status"] == "rig"]
        s = [p for p in need_p if plan["puppets"][p]["status"] == "skin"]
        detail.append(f"| {nice(f['date'])[:10]} {f['slot'].upper()} · {f['title']} | {', '.join(r) or '-'} | {', '.join(s) or '-'} | {', '.join(need_s) or '-'} |")
    lines = [
        "# Katha Kosh: 30-day plan in Video Type 4", "",
        f"{nice(plan['window'][0])} to {nice(plan['window'][1])}, all times Asia/Kolkata (IST). Status as of {nice(plan['as_of'])}.", "",
        "**This folder is planning only.** `run.py` reads `episodes/`, not this folder, so nothing here can be posted. "
        "A finished film moves to `episodes/` only after Rahul has settled the voice.", "",
        f"Format rules: `{FORMAT_DOC}` and [Notion]({FORMAT_NOTION}). "
        "Edit `plan.json`, then run `python3 channels/katha_kosh/type4_plan/build_plan.py`; the README and briefs are generated.", "",
        "## In short", "",
        f"- {len(plan['films'])} full briefs: {count['scheduled']} scheduled episodes, {count['held']} held episode, {count['parked']} parked drafts, {count['new']} new stories.",
        "- **Changed on 22 Dec:** Rahul asked for the new look from now on, not from 28 Dec. Every slot from 23 Dec, 7 PM is planned in Type 4.",
        f"- {len(air)} films are planned; {sum(f.get('film') == 'finished' for f in air)} are finished: {', '.join(f['title'] for f in air if f.get('film') == 'finished')}.",
        "- **Voice rule (Rahul, 22 Dec):** every post has the Viraj voice. A reel without it is not posted, so a slot stays empty until the ElevenLabs plan is paid. Dates of films still to make are targets, not promises.",
        "- **Nothing in the new look is posted yet.** The finished films wait for Viraj: Rahul chose the paid ElevenLabs Starter plan, and all keys were still on the free plan on 22 Dec, 08:11 UTC.",
        f"- {old_look} later slots have no film yet and stay with the pipeline until new stories are written.", "",
        "## Calendar", "", "| Date | IST | Working title | Look | Status |", "|---|---|---|---|---|", *rows, "",
        "## Open points", "",
        "| Point | Who | State |", "|---|---|---|",
        "| Base look, iteration 04 | Taken as accepted from Rahul's message of 22 Dec, open to correction | Done |",
        "| Hindi lettering: Noto Serif Devanagari Bold | Rahul chose it on 22 Dec | Done |",
        "| Voice, music and captions in a full film | Claude | Done in three films |",
        "| Voice for posting: Viraj on the paid Starter plan | Rahul | Chosen, payment open. All five saved ElevenLabs keys are on the free plan, which refuses Viraj (checked 22 Dec) |", "",
        "## How a finished film is queued", "",
        "1. The film is in `productions/<id>/` with its voice. Its episode file waits in `episodes/held/`, which nothing reads.",
        "2. After the yes: move that file to `episodes/` and move the old-look episode of the same slot to a later free date. "
        "The `storybook` key makes `run.py` render the film on the runner, ahead of time, and post it like any other reel.",
        "3. The posting run takes an episode 20 hours before its slot, so the move must be merged before that.", "",
        "## Work on each film", "",
        "| When | Step |", "|---|---|",
        "| Step 1 | Script and facts locked, posted list checked for a repeat, voice made on the runner |",
        "| Step 2 | New characters and sets drawn in `studio/storybook2d/`, stills reviewed |",
        "| Step 3 | Full render, every shot reviewed, sound measured |",
        "| At least 21 hours before the slot | Episode file merged. Otherwise the slot stays empty |", "",
        "## Audit of upcoming content (22 Dec)", "",
        "| Class | Items | Action |", "|---|---|---|",
        "| Already published | 01 to 47 and 63 to 104 | Untouched |",
        "| Scheduled, not published | 105, 106, 107 | 105 went to the scheduler before the voice rule; 107 and 106 moved to 7 and 8 Jan because they have no Viraj voice |",
        "| Held | 108 | Repeats 93; replaced by 50 (now on 9 Jan, 09:00), file kept in `episodes/held/` |",
        "| Draft (parked) | 48 to 62 | Briefs revised, new dates proposed |",
        "| In production | The 10 s storybook sample | Separate thread, silent, never for publishing |",
        "| Awaiting approval | Payment of the ElevenLabs plan, for Viraj in the finished films | Rahul |", "",
        "## Changes to the queue", "", "| Slot | Now | Was | Reason |", "|---|---|---|---|",
        *[f"| {nice(s['date'])}, {SLOT_TIME[s['slot']]} | `{s['episode']}` | `{s['replaces']}` | {s['reason']} (decided {nice(s['decided'])}) |" for s in plan["swaps"]], "",
        "## Known risks", "",
        "- `tools/kk_topics.py` no longer brings parked episodes back into empty slots (22 Dec). Check `state/posted.json` before making any film from 48 to 62.",
        "- Films 48 to 62 use a new angle, so a remake is still a new video if the old one was posted.",
        f"- {len(rigs)} new rigs, {len(total_p) - len(rigs)} costume variants and {len({s for a in assets.values() for s in a[1]})} new sets are needed over the month.",
        "- The Sahasrakavacha film rests on folk tradition and has the weakest source.",
        "- Sources were checked on 22 Dec, mostly as translations or encyclopedia pages. Some chapter numbers come from general reference and are rechecked at script lock.", "",
        "## What has to be drawn, in order", "", *detail, ""]
    return "\n".join(lines)


def main():
    with open(os.path.join(HERE, "plan.json"), encoding="utf-8") as handle:
        plan = json.load(handle)
    errors = check(plan)
    if errors:
        sys.exit("\n".join(errors))
    assets = new_assets(plan)
    pages = {"README.md": readme(plan, assets)}
    pages.update({f"briefs/{f['id']}.md": brief(plan, f, assets) for f in plan["films"]})
    os.makedirs(os.path.join(HERE, "briefs"), exist_ok=True)
    for name, text in pages.items():
        path = os.path.join(HERE, name)
        if "--check" in sys.argv:
            with open(path, encoding="utf-8") as handle:
                if handle.read() != text:
                    sys.exit(f"{name} is out of date, run build_plan.py")
        else:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
    print(f"OK: {len(plan['films'])} briefs, {len(on_air(plan))} Type 4 slots")


if __name__ == "__main__":
    main()
