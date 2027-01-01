#!/usr/bin/env python3
"""Run each terminal box of the page of found-01 in one shell, as a reader does. Run: python3 brief/runs/found-01/boxes.py [zsh|bash] [guards]
Part 7 deletes the folder fernpay, so the home folder of this run is a temporary one. Gradle still uses the normal one.
It runs all boxes, and then all of them a second time: both times must print the same (the times in ms are not compared). boxes.log has the first time.
guards   boxes that do not have what they need: each one must print STOP, and change no file in the folder of the reader"""
import json, os, pathlib, re, subprocess, sys, tempfile
R = pathlib.Path(__file__).resolve().parents[3]; BOX = [s["try"]["code"]["src"] for s in json.loads((R / "content/lessons/found-01.json").read_text())["sections"]]; sh = (sys.argv[1:] or ["zsh"])[0]
OUT = R / "brief/runs/found-01"
def run(script):
    home = tempfile.mkdtemp(); f = pathlib.Path(tempfile.mkdtemp()) / "boxes.sh"
    f.write_text(f"unset LABS\nexport GRADLE_USER_HOME={os.path.expanduser('~/.gradle')}\nexport HOME={home}\ncd {R}/labs\n" + script)
    p = subprocess.run([sh, *(["-f"] if sh == "zsh" else []), str(f)], cwd=R, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    log = re.sub(r"[ \t]+$", "", p.stdout, flags=re.M).replace(str(f), sh).replace(home, "~").replace(str(R), "systems-from-zero"); return log, pathlib.Path(home)
if sys.argv[2:] != ["guards"]:
    all_ = "".join(f"echo '== box {i}'\n{b}" for i, b in enumerate(BOX, 1))
    log, home = run(all_ + "echo '== end of the boxes'\n" + f"cd {R}/labs\n" + all_ + "echo '== end of the boxes'\n")
    one, two, rest = log.split("== end of the boxes\n"); same = lambda t: re.sub(r"[\d.]+ ms", "T ms", t)
    assert same(one) == same(two) and not rest and "STOP" not in log and not (home / "fernpay").exists(), log[-3000:]
    (OUT / f"boxes{'' if sh == 'zsh' else '-' + sh}.log").write_text(one + "== end of the boxes\n"); print(one, "the second time: the same output")
else:
    mine = "mkdir ~/work; cd ~/work; echo mine | tee page.txt payments.txt index.txt new.txt backup.txt > /dev/null\n"; look = "cd ~/work; cat *.txt | sort | uniq -c; ls | wc -l\n"; log = ""
    def case(name, script):
        global log; o, _ = run(script + "echo '== done'\n"); log += f"== {name}\n" + o.replace("== done\n", ""); return o
    for i in (3, 4, 5, 6, 7):
        o = case(f"box {i} in a new terminal, with no folder fernpay and files of the reader", mine + BOX[i - 1] + look); assert "STOP" in o and "5 mine" in o, o
    for i in (5, 7):
        o = case(f"box {i} in a new terminal, the folder fernpay is there", BOX[1] + "echo 520 > page.txt\ncd ~\necho '-- the box'\n" + BOX[i - 1] + "cat ~/fernpay/page.txt; ls ~/fernpay | wc -l\n"); assert "STOP" in o and "520\n" in o.split("-- the box")[1], o
    o = case("box 7 two times", "".join(BOX[:5]) + BOX[6] + mine + "echo '-- box 7 again'\n" + BOX[6] + look); p = o.split("-- box 7 again")[1]; assert "STOP" in p and "5 mine" in p, o
    (OUT / "guards.log").write_text(log + "== end of the guards\n"); print(log)
