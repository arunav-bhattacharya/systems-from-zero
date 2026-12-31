#!/usr/bin/env python3
"""gencheck.py [LESSON ...]: does each generator (brief/gen/<id without the dash>*.py) still make exactly the files that are in the last commit? It works in a copy of that commit in a temporary folder, so it changes nothing here, and it only reads from git.
A generator that makes something else is a trap: the next helper runs it, and the repairs that were made directly in the files are gone. --here: compares the files of the working folder, also what is not committed."""
import json, pathlib, re, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, IDS, key, need
PART = re.compile(r"_(fig|values|common|lib|parts|stage|map)\.py$")      # parts that another generator loads
PATHS = [p for p in ("brief", "content", "labs", "videos/films", "site") if (T / p).exists()]
def files(d): return {p.relative_to(d): p for x in PATHS for p in (d / x).rglob("*") if p.is_file() and "__pycache__" not in p.parts}
def same(a, b):
    if a.read_bytes() == b.read_bytes(): return True
    try: return a.suffix == ".json" and json.loads(a.read_text()) == json.loads(b.read_text())      # only the order inside is different
    except ValueError: return False


def main():
    here = "--here" in sys.argv; ids = need([a for a in sys.argv[1:] if a != "--here"]) or [i for i in IDS if (T / f"brief/gen/{key(i)}.py").exists()]; bad = 0
    with tempfile.TemporaryDirectory(prefix="sfz-gen-") as t:
        A, W = pathlib.Path(t) / "as-committed", pathlib.Path(t) / "work"; A.mkdir()
        if here: subprocess.run(["rsync", "-aR", "--exclude", "build", "--exclude", ".gradle", "--exclude", "__pycache__", *PATHS, f"{A}/"], cwd=T, check=True)
        else:
            c = subprocess.run(f"git archive HEAD {' '.join(PATHS)} | tar -x -C '{A}'", shell=True, cwd=T, capture_output=True, text=True)
            if not any(A.iterdir()): sys.exit("git archive gave nothing: " + c.stderr[-200:])
        shutil.copytree(A, W); was = files(A); state = lambda: {k: (p.stat().st_mtime_ns, p.stat().st_size) for k, p in files(W).items()}; before = state()
        for i in ids:      # one after the other: each lesson has its own files, but they share the folder
            for g in sorted((W / "brief/gen").glob(f"{key(i)}*.py")):
                if PART.search(g.name): continue
                r = subprocess.run([sys.executable, "-B", str(g)], cwd=W, capture_output=True, text=True, timeout=300); now = state(); diff = []
                for k in sorted(set(now) | set(before)):
                    if now.get(k) == before.get(k): continue
                    if k not in now: diff.append(f"{k} is gone")
                    elif k not in was: diff.append(f"{k} is new"); (W / k).unlink()
                    elif not same(W / k, was[k]): diff.append(f"{k} is different")
                    if k in was: shutil.copy2(was[k], W / k)
                before = state()
                if r.returncode or diff: bad += 1; print(f"{i} {g.name}: " + (f"stops: {(r.stderr.strip().splitlines() or ['no words'])[-1][:160]}" if r.returncode else "; ".join(diff)[:300]))
    print(f"{len(ids)} lessons, {bad} generators do not fit their files" if bad else f"{len(ids)} lessons: all generators fit their files"); sys.exit(bool(bad))


if __name__ == "__main__": main()
