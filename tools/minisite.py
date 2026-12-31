#!/usr/bin/env python3
"""minisite.py OUT [LESSON ...]: builds the site into the folder OUT/web, with only these lessons (none: all). web/ of the repository stays as it is. It takes about 6 seconds for one lesson and 1 minute for all.
It gives site/build.py a small copy of the repository (OUT/src): the scripts of the site, the named lessons, and links to the films, so no change in build.py is needed. onepage.cjs, phonecut.cjs and pagecheck.cjs use it.
Code 1 and the lines of site/validate.py: a named lesson has a fault and gets no page."""
import json, os, pathlib, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT, IDS, need, diagram_voice


def python():
    """A Python with markdown and pygments: this one, SITE_PY, or one that uv makes."""
    for p in (sys.executable, os.environ.get("SITE_PY"), "/Library/Frameworks/Python.framework/Versions/3.14/bin/python3"):
        if p and os.path.exists(p) and subprocess.run([p, "-c", "import markdown, pygments"], capture_output=True).returncode == 0: return [p]
    return ["uv", "run", "-q", "--with", "markdown", "--with", "pygments", "python"]


def build(out, ids):
    S = out / "src"; shutil.rmtree(S, ignore_errors=True); shutil.rmtree(out / "web", ignore_errors=True); (S / "content/lessons").mkdir(parents=True); (S / "web/video/film").mkdir(parents=True); (S / "content/stage").mkdir()
    shutil.copytree(ROOT / "site", S / "site", ignore=shutil.ignore_patterns("__pycache__", ".DS_Store"))
    for p in (ROOT / "content").iterdir():
        if p.is_file(): shutil.copy2(p, S / "content" / p.name)
        elif p.name not in ("lessons", "stage"): (S / "content" / p.name).symlink_to(p)
    for n in ("labs", "videos", "env", "brief"):
        if (ROOT / n).exists(): (S / n).symlink_to(ROOT / n)
    for i in ids or IDS:
        p = ROOT / f"content/lessons/{i}.json"
        if not p.exists(): continue
        shutil.copy2(p, S / "content/lessons" / p.name)
        try: old = diagram_voice(i) == "old"
        except (ValueError, KeyError, TypeError): old = False      # the lesson itself has a fault: site/validate.py names it
        if old: print(f"LOOK {i}: the voice of the diagram has other words than the lesson now, so this page has no voice there (tools/stageq.py {i} makes it again)")
        elif (ROOT / "content/stage" / i).is_dir(): (S / "content/stage" / i).symlink_to(ROOT / "content/stage" / i)
        for f in (ROOT / "web/video/film").glob(f"{i}.*"): (S / "web/video/film" / f.name).symlink_to(f)
        if (ROOT / "web/video/film" / i).is_dir(): shutil.copytree(ROOT / "web/video/film" / i, S / "web/video/film" / i)      # copies: build.py makes a picture of a chapter again when it is old
    if (ROOT / "web/scores").exists(): (S / "web/scores").symlink_to(ROOT / "web/scores")
    env = {**os.environ, "SFZ_VIDEO": str(ROOT / "web/video"), "SFZ_STORY_MEDIA": str(ROOT / "web/video/story")}; [env.pop(k, None) for k in ("SFZ_WEB", "SFZ_CONTENT", "SFZ_FILMS", "SFZ_STORY")]
    r = subprocess.run([*python(), str(S / "site/build.py")], capture_output=True, text=True, env=env, cwd=S); (S / "web").rename(out / "web")
    gone = [i for i in ids or IDS if not (out / "web/lessons" / f"{i}.json").exists()]; print("\n".join(l for l in (r.stdout + r.stderr).strip().split("\n")[-40:] if "is written but not rendered yet" not in l and "no poster or captions" not in l))
    for i in gone[:20]:
        v = subprocess.run([sys.executable, str(ROOT / "site/validate.py"), str(ROOT / f"content/lessons/{i}.json")], capture_output=True, text=True).stdout.split("\n"); print(f"NO PAGE for {i}: " + " | ".join(l.strip() for l in v if "error:" in l)[:900])
    shutil.rmtree(S, ignore_errors=True); return r.returncode or int(bool(gone))


if __name__ == "__main__":
    if len(sys.argv) < 2: sys.exit(__doc__)
    o = pathlib.Path(sys.argv[1]).resolve(); o.mkdir(parents=True, exist_ok=True); sys.exit(build(o, need(sys.argv[2:])))
