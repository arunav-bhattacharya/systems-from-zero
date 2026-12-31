#!/usr/bin/env python3
"""The ledger of a learning site: it keeps each piece of the skill open until there is a proof for it.

  pieces.py init --mode site|lesson [--lessons a,b]    start the ledger (learning-site-ledger.json in this folder)
  pieces.py add-lesson ID [ID ...]                     each lesson gets its own copy of the lesson pieces
  pieces.py next [PHASE]                               the open pieces of the first phase that is not complete
  pieces.py done  PIECE "proof"                        S4 is a site piece, conc-03:D2 is a piece of a lesson
  pieces.py na    PIECE "reason"                       only for a piece with a "does not apply when"
  pieces.py waive PIECE "words of the owner"           only the owner can drop a piece
  pieces.py block PIECE "what it needs"                it stays open, and the report names it
  pieces.py gate  PHASE|all [--lesson ID]              exit code 1 and a list when a piece is open
  pieces.py report                                     the state of each piece, for the last message

--file PATH uses another ledger. Phases: plan, site, text, figures, stage, video, ship. One proof for one piece: there is no
command that closes many pieces at once, because that is how a piece gets lost."""
import argparse, json, pathlib, sys
DATA = json.loads((pathlib.Path(__file__).resolve().parent.parent / "assets/pieces.json").read_text())
PIECES, PHASES = {p["id"]: p for p in DATA["pieces"]}, [k for k, _ in DATA["phases"]]
WEAK = {"done", "ok", "yes", "checked", "complete", "completed", "good", "fine", "works", "n/a", "na", "none needed", "looks good", "all good"}
# a redesign of the full site has each piece; one lesson has the lesson pieces and the plan
MODES = {"site": lambda p: True, "lesson": lambda p: p["scope"] == "lesson" or p["id"] in ("P3", "P4", "P5", "P8", "S16", "R1")}


def main():
    a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument("cmd", choices="init add-lesson next done na waive block gate report".split())
    a.add_argument("args", nargs="*")
    a.add_argument("--mode", choices=list(MODES), default="site"); a.add_argument("--lessons", default=""); a.add_argument("--lesson")
    a.add_argument("--file", default="learning-site-ledger.json")
    o = a.parse_args(); f = pathlib.Path(o.file)
    if o.cmd == "init":
        if f.exists():
            sys.exit(f"{f} is there already: go on with it (pieces.py next), or name another file with --file")
        led = {"mode": o.mode, "lessons": [], "state": {p["id"]: {"s": "open"} for p in PIECES.values() if p["scope"] == "site" and MODES[o.mode](p)}}
        add(led, [x for x in o.lessons.split(",") if x])
    else:
        if not f.exists():
            sys.exit(f"no ledger at {f}: run pieces.py init first")
        led = json.loads(f.read_text())
    st = led["state"]
    if o.cmd == "add-lesson":
        add(led, o.args)
    if o.cmd in ("done", "na", "waive", "block"):
        if len(o.args) != 2:
            sys.exit(f'usage: pieces.py {o.cmd} PIECE "text"')
        k, text = o.args[0], o.args[1].strip()
        if k not in st:
            sys.exit(f"{k} is not in the ledger. A lesson piece has the form <lesson>:<piece>, and the lesson must be added first")
        p = PIECES[k.split(":")[-1]]
        if len(text) < 8 or text.lower().strip(" .!") in WEAK:
            sys.exit(f"{k} stays open: {text!r} is not a proof. It needs: {p['proof']}")
        if o.cmd == "na" and not p["na"]:
            sys.exit(f"{k} always applies: do it, or ask the owner and use: waive {k} \"<words of the owner>\"")
        st[k] = {"s": {"done": "done", "na": "na", "waive": "waived", "block": "blocked"}[o.cmd], "t": text}
    if o.cmd in ("init", "add-lesson", "done", "na", "waive", "block"):
        f.write_text(json.dumps(led, indent=1, ensure_ascii=False) + "\n")
        print(f"{len(st)} pieces, {len(opened(led))} open")
    if o.cmd == "next":
        for ph in o.args or PHASES:
            left = opened(led, ph)
            if left:
                print(f"{ph}: {len(left)} open"); show(led, left); return
        print("no open piece")
    if o.cmd == "gate":
        ph = (o.args or ["all"])[0]
        if ph != "all" and ph not in PHASES:
            sys.exit(f"phases: {', '.join(PHASES)}, all")
        if o.lesson and o.lesson not in led["lessons"]:
            sys.exit(f"{o.lesson} is not in the ledger: pieces.py add-lesson {o.lesson}")
        if ph != "plan" and not led["lessons"]:
            sys.exit("no lesson in the ledger: pieces.py add-lesson ID (without one, no lesson piece is checked)")
        left = opened(led, None if ph == "all" else ph, o.lesson)
        if left:
            print(f"NOT COMPLETE: {len(left)} pieces are open in {ph}"); show(led, left); sys.exit(1)
        print(f"complete: {ph}")
    if o.cmd == "report":
        for s in ("done", "na", "waived", "blocked", "open"):
            ks = [k for k in st if st[k]["s"] == s]
            print(f"\n{s}: {len(ks)}")
            for k in ks:
                print(f"  {k}: {PIECES[k.split(':')[-1]]['what']}" + (f"\n      {st[k]['t']}" if "t" in st[k] else ""))


def add(led, ids):
    for x in ids:
        if ":" in x:
            sys.exit(f"a lesson id has no colon: {x}")
        if x not in led["lessons"]:
            led["lessons"].append(x)
            led["state"].update({f"{x}:{p['id']}": {"s": "open"} for p in PIECES.values() if p["scope"] == "lesson"})


def opened(led, phase=None, lesson=None):
    return [k for k, v in led["state"].items() if v["s"] in ("open", "blocked") and phase in (None, PIECES[k.split(":")[-1]]["phase"])
            and (not lesson or k.startswith(lesson + ":"))]


def show(led, ks):
    for k in ks:
        p = PIECES[k.split(":")[-1]]; b = led["state"][k]
        print(f"  {k} [{p['who']}] {p['what']}\n      proof: {p['proof']} | read: {p['see']}" + (f" | does not apply when: {p['na']}" if p["na"] else "")
              + (f"\n      BLOCKED: {b['t']}" if b["s"] == "blocked" else ""))


if __name__ == "__main__":
    main()
