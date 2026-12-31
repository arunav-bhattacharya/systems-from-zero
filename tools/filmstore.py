#!/usr/bin/env python3
"""filmstore.py add ID ... | list | copy [ID ...] | verify [ID ...] [--near] | restore ID ... | space: the finished films, which are not in git, and their second copy on the second Mac.
  add      takes a published film (web/video/film/<id>.*) into the store build/filmstore/<id>/, with the list of its checksums (SHA256SUMS). On this disk (APFS) the copy needs no new space, and a later render does not change it
  copy     the second copy on the second Mac (~/sfz-mirror/systems-from-zero/build/filmstore), and there the comparison of all checksums. Without a name: each film whose second copy is missing or old
  verify   reads each byte again, here and on the second Mac, and compares it with the checksums (--near: only here). It also names a film of web/ that is not in the store, or that is different
  restore  puts the files of a film back into web/video/film, if they are missing there
  list     the films in the store, with their size and the state of the second copy.   space   only the free disk of both Macs
It warns when a Mac has less than 40 GB free. Code 1: a film is wrong or not complete. Code 255: the second Mac does not answer. Its address stands only in ~/.ssh/config (mac2)."""
import hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT as T, IDS, need
WEB = T / "web/video/film"; ST = T / "build/filmstore"; MUST, MORE = ("mp4", "jpg", "vtt", "json"), ("voice.bin", "voice.json", "m4a"); LOW = 40
H, FAR = "mac2", "sfz-mirror/systems-from-zero/build/filmstore"; SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=8", "-o", "ServerAliveInterval=15", "-o", "ServerAliveCountMax=6"]


def clone(a, b):
    """A copy that shares its blocks with the first file until one of them changes (cp -c, APFS). On another disk: a normal copy."""
    if subprocess.run(["cp", "-c", "-p", str(a), str(b)], capture_output=True).returncode: shutil.copy2(a, b)


def sha(p):
    m = hashlib.sha256()
    with open(p, "rb") as f:
        while d := f.read(1 << 22): m.update(d)
    return m.hexdigest()


def sums(d): return dict(reversed(l.split("  ", 1)) for l in (d / "SHA256SUMS").read_text().splitlines()) if (d / "SHA256SUMS").exists() else {}
def stored(): return [i for i in IDS if (ST / i / "SHA256SUMS").exists()]
def stamp(i): return hashlib.sha256((ST / i / "SHA256SUMS").read_bytes()).hexdigest()
def second(i): p = ST / "second" / i; return p.exists() and p.read_text() == stamp(i)
def far(cmd): return subprocess.run([*SSH, H, cmd], capture_output=True, text=True)
def size(i): return sum(p.stat().st_size for p in (ST / i).iterdir())


def space(away=True):
    f = shutil.disk_usage(T).free // 10 ** 9; print(f"free disk: this Mac {f} GB", end="")
    r = far("df -k ~ | tail -1") if away else None; g = int(r.stdout.split()[3]) * 1024 // 10 ** 9 if r and r.returncode == 0 else None; print(f", second Mac {g} GB" if g is not None else ", the second Mac does not answer" if away else "")
    for n, x in (("this Mac", f), ("the second Mac", g)):
        if x is not None and x < LOW: print(f"WARNING: {n} has only {x} GB free (under {LOW} GB). Make room before the next films")


def add(i):
    miss = [x for x in MUST if not (WEB / f"{i}.{x}").exists()]
    if miss: print(f"{i}: not published, web/video/film/{i}.{{{','.join(miss)}}} is missing"); return 1
    new = pathlib.Path(tempfile.mkdtemp(prefix=f".{i}-", dir=ST)); F = [f"{i}.{x}" for x in (*MUST, *MORE) if (WEB / f"{i}.{x}").exists()]
    for n in F: clone(WEB / n, new / n)
    S = {n: sha(new / n) for n in F}; wrong = [n for n in F if S[n] != sha(WEB / n)]
    if wrong: shutil.rmtree(new); print(f"{i}: {' '.join(wrong)} changed while it was copied, so nothing is stored. Start it again"); return 1
    (new / "SHA256SUMS").write_text("".join(f"{v}  {k}\n" for k, v in S.items())); os.chmod(new, 0o755)
    if S == sums(ST / i): shutil.rmtree(new); print(f"{i}: the store has this film already"); return 0
    old = ST / f".{i}-old"; shutil.rmtree(old, ignore_errors=True)
    if (ST / i).exists(): os.rename(ST / i, old)
    os.rename(new, ST / i); shutil.rmtree(old, ignore_errors=True); print(f"{i}: {size(i) / 2 ** 20:.0f} MiB in {len(F)} files is in the store" + ("" if "voice.bin" in " ".join(F) else " (LOOK: no voice alone, so the player has no note button)")); return 0


def there(ids):
    """The checksums on the second Mac: {id: ''} when a film is complete, else what is wrong."""
    r = far(f"cd {FAR} 2>/dev/null || {{ echo NONE; exit 0; }}; for i in {' '.join(ids)}; do if [ -f $i/SHA256SUMS ]; then echo \"$i $(shasum -a 256 $i/SHA256SUMS | cut -c1-64) $(cd $i && nice -n 10 shasum -a 256 -c SHA256SUMS 2>/dev/null | grep -vc ': OK$')\"; fi; done")
    if r.returncode: return None
    got = {l.split()[0]: l.split()[1:] for l in r.stdout.splitlines() if len(l.split()) == 3}; return {i: "is not on the second Mac" if i not in got else "is an older film on the second Mac" if got[i][0] != stamp(i) else f"has {got[i][1]} wrong files on the second Mac" if got[i][1] != "0" else "" for i in ids}


def copy(ids):
    if gone := [i for i in ids if i not in stored()]: print(f"not in the store: {' '.join(gone)}"); return 1
    ids = ids or [i for i in stored() if not second(i)]
    if not ids: print("each film of the store has its second copy"); return 0
    if far(f"mkdir -p {FAR}").returncode: print("the second Mac does not answer, so there is no second copy now"); return 255
    bad = 0; (ST / "second").mkdir(exist_ok=True)
    for i in ids:
        (ST / "second" / i).unlink(missing_ok=True); r = subprocess.run(["rsync", "-ac", "--delete", "-e", " ".join(SSH), f"{ST / i}/", f"{H}:{FAR}/{i}/"], capture_output=True, text=True)
        if r.returncode: print(f"{i}: the copy stopped: {r.stderr.strip()[-200:]}"); bad += 1; continue
        w = (there([i]) or {i: "could not be read on the second Mac"})[i]
        if w: print(f"{i}: {w}"); bad += 1
        else: (ST / "second" / i).write_text(stamp(i)); print(f"{i}: {size(i) / 2 ** 20:.0f} MiB on the second Mac, all checksums are equal")
    return int(bad > 0)


def verify(ids, away=True):
    all_ = not ids; ids = ids or stored(); bad = 0
    for i in ids:
        if i not in stored(): print(f"{i}: not in the store"); bad += 1; continue
        S = sums(ST / i); w = [n for n, v in S.items() if not (ST / i / n).exists() or sha(ST / i / n) != v]
        if w: print(f"{i}: WRONG in the store: {' '.join(w)}"); bad += 1
        d = [n for n, v in S.items() if (WEB / n).exists() and ((WEB / n).stat().st_size != (ST / i / n).stat().st_size or sha(WEB / n) != v)]
        if d: print(f"{i}: web/ has another film than the store ({' '.join(d)}). A new render: filmstore.py add {i}. If not: remove these files in web/video/film, then filmstore.py restore {i}"); bad += 1
    if all_:
        for p in sorted(WEB.glob("*.mp4")):
            if p.stem in IDS and p.stem not in ids: print(f"{p.stem}: published, but not in the store"); bad += 1
    if away and ids:
        F = there([i for i in ids if i in stored()])
        if F is None: print("the second Mac does not answer: the second copies were not read"); return 255
        for i, w in F.items():
            if w: print(f"{i}: {w}"); bad += 1
    print(f"{len(ids)} films read{' on both Macs' if away else ' on this Mac'}, {bad} wrong"); return int(bad > 0)


def restore(ids):
    bad = 0; WEB.mkdir(parents=True, exist_ok=True)
    for i in ids:
        if i not in stored(): print(f"{i}: not in the store. The second Mac may have it: ~/{FAR}/{i}"); bad += 1; continue
        n = [x for x in sums(ST / i) if not (WEB / x).exists()]
        for x in n: clone(ST / i / x, WEB / x)
        print(f"{i}: {len(n)} files are back in web/video/film" if n else f"{i}: nothing is missing in web/video/film")
    return int(bad > 0)


def listing():
    L = stored(); n = sum(size(i) for i in L)
    for i in L: print(f"  {i:10} {size(i) / 2 ** 20:6.0f} MiB  {'two copies' if second(i) else 'ONLY HERE: filmstore.py copy ' + i}")
    w = [p.stem for p in sorted(WEB.glob("*.mp4")) if p.stem in IDS and p.stem not in L]; print(f"{len(L)} films, {n / 2 ** 20:.0f} MiB, {sum(second(i) for i in L)} with a second copy" + (f"; published, but not in the store: {' '.join(w)}" if w else "")); return 0


if __name__ == "__main__":
    k, a = (sys.argv[1:] or ["list"])[0], sys.argv[2:]; ids = need([x for x in a if x[:2] != "--"]); near = "--near" in a; ST.mkdir(parents=True, exist_ok=True)
    if k in ("add", "restore") and not ids: sys.exit("name the lessons")
    if k == "add": c = max(add(i) for i in ids)
    elif k == "copy": c = copy(ids)
    elif k == "verify": c = verify(ids, not near)
    elif k == "restore": c = restore(ids)
    elif k == "list": c = listing()
    elif k == "space": c = 0
    else: sys.exit(__doc__)
    space(away=k in ("copy", "list", "space") or k == "verify" and not near); sys.exit(c)
