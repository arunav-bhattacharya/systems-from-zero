#!/usr/bin/env python3
"""Run each terminal box of the page of found-05 in one shell, as a reader does. Run: python3 brief/runs/found-05/boxes.py [zsh|bash] [guards]
The boxes write no file of their own (the demo makes one in the folder for temporary files, and deletes it), and they need only the folder labs.
All boxes run, and then all of them a second time: both times must print the same, but for the seconds and percents of the real clock, and the lost additions of `same` (box 4). boxes.log has the first time.
guards   each box alone in a new terminal: in the folder labs it must work, and in another folder it must print STOP and start nothing"""
import json, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; BOX = [s["try"]["code"]["src"] for s in json.loads((R / "content/lessons/found-05.json").read_text())["sections"] if s["try"]["code"]["lang"] == "bash"]; sh = (sys.argv[1:] or ["bash"])[0]
OUT = R / "brief/runs/found-05"
def run(script, where=R / "labs"):
    f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"; f.write_text(script)
    p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(f)], cwd=where, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    return re.sub(r"[ \t]+$", "", re.sub(r"(?m)^Picked up JAVA_TOOL_OPTIONS.*\n", "", p.stdout), flags=re.M).replace(str(f), sh).replace(str(R), "systems-from-zero")
def form(log):      # the same text without the numbers of the real clock: boxes 1, 2, 5 and 8
    b = re.split(r"(== box \d+\n)", log); clock = {1, 2, 5, 8}
    return "".join(re.sub(r" *\d+\.\d+|  *\d+%", " T", x) if i and i % 2 == 0 and i // 2 in clock else re.sub(r"(one sum for both:) +[\d,]+", r"\1 N", x) for i, x in enumerate(b))
if sys.argv[2:] != ["guards"]:
    all_ = "".join(f"echo '== box {i}'\n{b}" for i, b in enumerate(BOX, 1)) + "echo '== end of the boxes'\n"
    one, two, rest = run(all_ + all_).split("== end of the boxes\n")
    assert form(one) == form(two) and not rest and "STOP" not in one, one[-3000:] + two[-3000:]
    (OUT / f"boxes{'' if sh == 'bash' else '-' + sh}.log").write_text(one + "== end of the boxes\n"); print(one, "the second time: the same output, but for the real clock")
else:
    log = ""
    for i, b in enumerate(BOX, 1):
        d = pathlib.Path(tempfile.mkdtemp()); (d / "mine.txt").write_text("mine\n"); o = run(b, d)
        assert o == "STOP: go into the folder labs first\n" and [x.name for x in d.iterdir()] == ["mine.txt"], o
        a = run(b); assert "STOP" not in a and len(a.split("\n")) > 3, a
        log += f"== box {i}, new terminal, another folder\n{o}== box {i} alone, new terminal, in labs: {len(a.splitlines())} lines of output\n"
    (OUT / "guards.log").write_text(log + "== end of the guards\n"); print(log)
