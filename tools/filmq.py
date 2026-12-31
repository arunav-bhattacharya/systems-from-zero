#!/usr/bin/env python3
"""filmq.py voice|time|render|status|stop [--far] [lesson ...]: makes the films of the course in lanes that run side by side, in the order of the course.
  voice    the voice of each film, one at a time (graphics chip)
  time     the time of each word, the pauses, the check of the pictures with the real times (processor)
  render   each film with a closed check (videos/films/checks/<id>.txt fits its files): render, listen, publish, then the large work files go
  --far    this lane works on the second Mac (tools/far.sh). Lanes of both Macs share the films: each lane reserves its film (q/<step>.claim). No answer from there: voice and time wait, render works here
  Which films: the named ones, or without a name each film that is open for the lanes: its notes have the part "## Check" (tools/films.py). Such a lane waits for new films until all lessons are done
  --more   a second lane of this kind on the same Mac. For the voice: while one film is aligned (processor), the next one gets its takes (graphics chip); the engine has a lock, so one voice speaks at a time
  status   one line for each state;   stop   each lane ends after its film
A step is done when build/films/<id>/q/<step> has the fingerprint of the words (voice, time) or of the film (render). So a change of a sentence starts it again, and old takes with the same words are used again. Logs: build/filmq/."""
import json, os, pathlib, re, shutil, subprocess, sys, threading, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from films import *; from films import IDS as ALL; from filmstore import clone
def far(i, k, *a):
    with open(Q / f"{i}.{k}.log", "a") as f: f.write(f"\n==== {time.strftime('%d %H:%M:%S')} {' '.join(a)} (second Mac)\n"); f.flush(); return subprocess.run([str(T / "tools/far.sh"), i, *a], stdout=f, stderr=subprocess.STDOUT, env=ENV, cwd=T).returncode
def claim(i, k):
    """One lane reserves one film. A reservation of a dead lane counts for nothing."""
    p = B / i / "q" / f"{k}.claim"; p.parent.mkdir(parents=True, exist_ok=True)
    if p.exists() and not alive(p): p.unlink(missing_ok=True)
    try: n = os.open(p, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(n, str(os.getpid()).encode()); os.close(n); return True
    except FileExistsError: return False
def cv(i, k, *a, low=False):
    with open(Q / f"{i}.{k}.log", "a") as f: f.write(f"\n==== {time.strftime('%d %H:%M:%S')} {' '.join(a)}\n"); f.flush(); return subprocess.run([*(["nice", "-n", "15"] if low else []), sys.executable, str(CV), str(S / i), *a], stdout=f, stderr=subprocess.STDOUT, env=ENV, cwd=T).returncode
def tidy(i):
    """After the publish: the sound for "Listen to this lesson", the film into the store (build/filmstore) with a second copy on the second Mac, and the large work files go. The takes of the voice and the clips stay: a repair needs only its own step again."""
    W = B / i
    with open(Q / f"{i}.render.log", "a") as f:
        for a in (["tools/chapters.py", i], ["tools/filmstore.py", "add", i], ["tools/filmstore.py", "copy", i]):
            c = subprocess.run([sys.executable, *a], stdout=f, stderr=subprocess.STDOUT, env=ENV, cwd=T).returncode
            if c and a[1] != "copy": return c      # the second Mac can be away: filmstore.py list names the films with no second copy
    if (WEB / f"{i}.mp4").exists(): clone(WEB / f"{i}.mp4", W / f"{i}.mp4")      # the same film two times on the disk needs the space of one
    [shutil.rmtree(W / d, ignore_errors=True) for d in ("part", "stills", "voice/segs", "voice/pool")]; [p.unlink() for p in [*W.glob("motion*.png"), *W.glob("frames*.png")]]; return 0
def after(now, f, t0, name):
    """A film that the second Mac made: the last check of its sound and the store, on this Mac with low priority, while the lane goes on with the next film."""
    W = B / now; m = W / f"{now}.mp4"; clone(WEB / f"{now}.mp4", m); c = cv(now, "render", "listen", low=True) or tidy(now); done(now, "render", c, f, words(now), t0, name)
def done(now, k, c, f, w, t0, name):
    if c == 0: (B / now / "q" / k).write_text(f if k == "render" else w); r = "OK"
    else: (B / now / "q" / f"{k}.bad").write_text(f + w); r = "FAIL"
    with open(Q / "done.log", "a") as g: g.write(f"{time.strftime('%d %H:%M')} {name:7} {now} {r} {time.time() - t0:.0f} s\n")
    (B / now / "q" / f"{k}.claim").unlink(missing_ok=True)
def lane(k, named, away=False, more=False):
    name = k + "2" * away + "b" * more; (Q / f"{name}.pid").write_text(str(os.getpid()))
    while not (Q / "stop").exists():
        ids = named or [i for i in ALL if opened(i)]; todo = [i for i in ids if not ok(i, k) and not failed(i, k)]; ready = [i for i in todo if k == "voice" or k == "time" and ok(i, "voice") or k == "render" and ok(i, "time") and closed(i)]
        if not todo and (named or len(ids) == len(ALL)): print(name, "all done"); return
        now = next((i for i in ready if claim(i, k)), None) if shutil.disk_usage(T).free > 6 * 2 ** 30 else None
        if not now: time.sleep(10); continue
        if ok(now, k): (B / now / "q" / f"{k}.claim").unlink(missing_ok=True); continue      # the other lane was faster
        t0 = time.time(); w, f = words(now), film(now); (Q / f"{name}.now").write_text(now); (B / now / "q").mkdir(parents=True, exist_ok=True)
        A = {"voice": ["voice"], "time": ["time", "check"], "render": ["render", "listen", "publish"]}[k]; c = far(now, k, *[a for a in A if a != "listen"]) if away else cv(now, k, *A)
        if away and k == "render" and c == 0: threading.Thread(target=after, args=(now, f, t0, name)).start(); continue
        if c == 255 and away:
            if k == "render": c = cv(now, k, *A)
            else: (B / now / "q" / f"{k}.claim").unlink(missing_ok=True); (Q / f"{name}.now").unlink(missing_ok=True); time.sleep(60); continue
        last = (Q / f"{now}.{k}.log").read_text().split("\n==== ")[-1]
        if k == "time": c = int("FAULT" in last or "Traceback" in last or "[err] no error" not in last or ", 0 too late" not in last)      # small hints of check are for the person who closes the film
        if k == "render" and not c: c = tidy(now)
        done(now, k, c, f, w, t0, name); (Q / f"{name}.now").unlink(missing_ok=True)
def status():
    o = [i for i in ALL if opened(i)]; print(f"open for the lanes: {len(o)} of {len(ALL)} lessons (the part ## Check is in the notes)")
    for k in STEPS:
        d = [i for i in ALL if ok(i, k)]; b = [i for i in ALL if not ok(i, k) and failed(i, k)]; n = " ".join(at(k)); print(f"{k:7} done {len(d)} of {len(ALL)}  now {n or '-'}  failed {' '.join(b) or '-'}")
    print("checks closed:", sum(closed(i) for i in ALL), "| free disk", shutil.disk_usage(T).free // 2 ** 30, "GB"); print("".join((Q / "done.log").read_text().splitlines(True)[-6:]) if (Q / "done.log").exists() else "")
def main():
    k, named = (sys.argv[1:] or ["status"])[0], need([a for a in sys.argv[2:] if a[:2] != "--"])
    if gone := [i for i in named if not there(i)]: sys.exit(f"no videos/films/<id>/story.json: {' '.join(gone)}")
    if k == "stop": (Q / "stop").touch()
    elif k == "status": status()
    elif k in STEPS: (Q / "stop").unlink(missing_ok=True); lane(k, named, "--far" in sys.argv, "--more" in sys.argv)
    else: sys.exit(__doc__)


if __name__ == "__main__": main()
