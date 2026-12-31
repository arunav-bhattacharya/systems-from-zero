#!/usr/bin/env python3
"""stageq.py [lesson ...] [--now] [--status]: the voice of the lesson diagrams, for many lessons in the order of the course. Without a name: each lesson that is open for the film lanes (tools/films.py).
It waits until the voice lane of the films (filmq.py) has no work, because one voice at a time uses the graphics chip (--now does not wait; the lock "machine" of the film engine still counts, on each Mac).
Two processes make the takes, one on each Mac, each with half of the lessons (if the second Mac does not answer, the next round makes them here), and beside them each lesson that has all its takes is heard, cut and written (site/stagevoice.py --build). A bad take is made again, three rounds at most.
A lesson is done when content/stage/<id>/voice.json says the text of its record. So a second start does only what is missing. Log: build/filmq/stage.log."""
import fcntl, json, os, pathlib, re, subprocess, sys, threading, time
HERE = pathlib.Path(__file__).resolve(); sys.path[:0] = [str(HERE.parent), str(HERE.parents[1] / "site")]; import stagevoice as V
H, D = "mac2", "sfz-mirror/systems-from-zero"; SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=6"]


def takes_of(works):
    """The worker with the voice model (V.VOICE_PY, on either Mac): stageq.py --takes FOLDER ... It uses tts() of site/stagevoice.py, one lesson after the other, in the lock of the film engine, so a film and a diagram never speak at the same time."""
    from mlx_audio.tts import utils; load, have = utils.load_model, {}
    class Once:
        """The model loads one time for all lessons. A take ends at the latest after about three times the length that its text needs: without a limit the model can speak on for ten minutes."""
        def __init__(self, name): self.name = name
        def generate(self, text, **k):
            if self.name not in have: have[self.name] = load(self.name)
            return have[self.name].generate(text=text, **{"max_tokens": 150 + 10 * len(text.split()), **k})
    utils.load_model = lambda name, *a, **k: Once(name)
    d = pathlib.Path.home() / ".cache/afz-redo"; d.mkdir(parents=True, exist_ok=True)
    for w in works:
        with open(d / "machine.lock", "a") as f: fcntl.flock(f, fcntl.LOCK_EX); V.tts(w)


def prepare(i):
    """The takes of one lesson: (their folder, the folder of the audio, the steps). The same rules as main() of site/stagevoice.py."""
    from lessons import ROOT as T
    L = json.loads((T / "content/lessons" / f"{i}.json").read_text()); work, out = T / "build/stagevoice" / i, T / "content/stage" / i
    if not L.get("stage"): sys.exit(f"{i} has no stage")
    K = [{"id": f"s{n + 1}", "file": f"{n + 1}.mp3", "beats": beats, "text": " ".join(s for b in beats for s in b)} for n, beats in enumerate(V.script(L["stage"]))]
    for t in K:
        n = len(t["text"].split())
        if re.search(r"\d|[`$%#*]", t["text"]): sys.exit(f"{i} step {t['id'][1:]}: the text for the voice has a digit or a symbol. Write a 'voice' for that beat: {t['text'][:90]}")
        if n > 90: sys.exit(f"{i} step {t['id'][1:]}: {n} words for the voice (90 at most in one take; make the step shorter)")
    return work, out, K


def main():
    from films import T, Q, IDS, need, opened, ok, failed
    from lessons import diagram_voice
    def log(*a): print(time.strftime("%d %H:%M"), *a, flush=True)
    def done(i):
        return diagram_voice(i) == "fits"
    def full(work, takes): return all((work / "takes" / f"{t['id']}.wav").exists() and (p := work / "takes" / f"{t['id']}.txt").exists() and p.read_text() == t["text"] for t in takes)
    def films(): return any(opened(i) and not ok(i, "voice") and not failed(i, "voice") for i in IDS)      # the voice lane of the films still has work
    def far(todo, f):
        """The takes of these lessons on the second Mac. They come back every 20 seconds."""
        sync = lambda *a: subprocess.run(["rsync", "-az", "-e", " ".join(SSH), *a], stdout=f, stderr=f, cwd=T).returncode; R = "build/stagevoice"; I = ["--include=" + x for i in todo for x in (f"/{i}", f"/{i}/**")] + ["--exclude=*"]
        if subprocess.run([*SSH, H, f"mkdir -p {D}/{R} {D}/site {D}/tools {D}/content"], stderr=f).returncode or sync("site/stagevoice.py", f"{H}:{D}/site/") or sync("tools/stageq.py", f"{H}:{D}/tools/") or sync(*I, R + "/", f"{H}:{D}/{R}/"): log("the second Mac does not answer"); return
        p = subprocess.Popen([*SSH, H, f"cd {D} && caffeinate -is ~/voice-samples/.venv/bin/python tools/stageq.py --takes " + " ".join(f"{R}/{i}" for i in todo)], stdout=f, stderr=subprocess.STDOUT); end = None
        while end is None: time.sleep(20); end = p.poll(); sync("--exclude=*.part.wav", "--exclude=takes.json", *I, f"{H}:{D}/{R}/", R + "/")
        log(f"second Mac: the takes ended with code {end}")
    named = need([a for a in sys.argv[1:] if not a.startswith("--")]); ids = named or [i for i in IDS if opened(i)]
    if "--status" in sys.argv:
        ids = named or [i for i in IDS if json.loads((T / f"content/lessons/{i}.json").read_text()).get("film")]; d = [i for i in ids if done(i)]; return print(f"voice of the diagrams: {len(d)} of {len(ids)} lessons {'' if named else 'in the film form '}; not yet: {' '.join(i for i in ids if i not in d) or '-'}")
    W = {i: prepare(i) for i in ids}      # stops here if a text has a digit or a symbol
    for w, o, k in W.values(): w.mkdir(parents=True, exist_ok=True); o.mkdir(parents=True, exist_ok=True); (w / "takes.json").write_text(json.dumps(k, indent=1, ensure_ascii=False))
    log(f"{len(ids)} diagrams, {sum(len(t['text'].split()) for w in W.values() for t in w[2])} words")
    if all(done(i) for i in ids): return log("all done")
    while "--now" not in sys.argv and films(): time.sleep(30)
    for n in range(4):
        todo = [i for i in ids if not done(i)]
        if not todo: break
        log(f"round {n + 1}: {len(todo)} diagrams"); f = open(Q / "stage.log", "a"); away = todo[1::2] if n < 2 else []; near = [i for i in todo if i not in away]
        p = subprocess.Popen([V.VOICE_PY, str(HERE), "--takes", *[str(W[i][0]) for i in near]], stdout=f, stderr=subprocess.STDOUT); q = threading.Thread(target=far, args=(away, f)); away and q.start(); wait = list(todo)
        while wait:
            i = next((i for i in wait if full(W[i][0], W[i][2])), None)
            if not i:
                if p.poll() is not None and not q.is_alive() and not any(full(W[i][0], W[i][2]) for i in wait): log(f"the voice ended with code {p.returncode}, no takes for {' '.join(wait)}"); break
                time.sleep(4); continue
            wait.remove(i); c = subprocess.run(["nice", "-n", "8", V.ASR_PY, str(T / "site/stagevoice.py"), "--build", str(W[i][0]), str(W[i][1])], stdout=f, stderr=subprocess.STDOUT).returncode
            log(i, "OK" if c == 0 else "a take was bad, it comes again" if c == 3 else f"FAIL {c}")
        p.wait(); away and q.join()
    bad = [i for i in ids if not done(i)]; log("all done" if not bad else f"NOT DONE: {' '.join(bad)}"); sys.exit(bool(bad))


if __name__ == "__main__": takes_of(sys.argv[2:]) if sys.argv[1:2] == ["--takes"] else main()
