#!/usr/bin/env python3
"""runbox.py LESSON FOLDER (--page | FILE.cmds) [--names shop,redis] [--ports 8000,5432]: runs commands one after the other and prints them with their output, as a terminal shows them. It is the proof that a box or a film terminal works.

  python3 tools/runbox.py cache-01 <copy of labs> --page --names shop,redis --images shop --ports 6379     each box (try) of the page, then the commands of the lab
  python3 tools/runbox.py cache-01 <folder> brief/runs/cache-01/film.cmds --names shop,redis --ports 6379   a list of commands; a line with "##" is a heading, "\\" continues a command

The computer is shared. So each container, volume and network of --names and each image of --images (only those that the lesson builds itself) gets "sfz-<lesson>-" in front while a command runs, and the first port of --ports becomes 30000 + 10 x the place of the lesson in the course (tools/lessons.py port ID), the next one 1 more. The print has the names and ports of the lesson again,
and the path of FOLDER becomes <this folder>. Look at the first run with care: a name that is also a normal word can change at a wrong place (then give a different list, or a name that is not a word)."""
import argparse, json, os, pathlib, re, socket, subprocess, sys, tempfile, time
a = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); a.add_argument("lesson"); a.add_argument("folder"); a.add_argument("file", nargs="?"); a.add_argument("--page", action="store_true"); a.add_argument("--names", default=""); a.add_argument("--images", default=""); a.add_argument("--ports", default=""); a.add_argument("--limit", type=int, default=0, help="seconds for each command (0: 15 minutes for a command that waits, 110 seconds for each other one)"); a.add_argument("--shell", default="bash"); A = a.parse_args(); sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT, need, port; need([A.lesson])
P = f"sfz-{A.lesson}-"; N = sorted(filter(None, A.names.split(",")), key=len, reverse=True); PORT = {p: str(port(A.lesson) + i) for i, p in enumerate(filter(None, A.ports.split(",")))}
HOME = tempfile.mkdtemp(prefix="sfz-run-"); pathlib.Path(HOME, ".curlrc").write_text("silent\nshow-error\n")      # curl shows no progress in a terminal, but it does in a file
D = pathlib.Path(A.folder).resolve()


def there(c):
    for n in filter(None, A.images.split(",")): c = re.sub(r"(?<![\w/.-])" + re.escape(n) + r":(?=[\w.]+)(?!/)", P + n + ":", c)
    for n in filter(None, A.images.split(",")): c = re.sub(r"(docker (?:image ls|images|image history|history)(?: -{1,2}[\w-]+(?:=\S+)?)*) " + re.escape(n) + r"(?=\s|$)", lambda m: m[1] + " " + P + n, c)      # an image name with no tag
    for n in N: c = re.sub(r"(?<![\w/.-])(name=)?" + re.escape(n) + r"(?=[\s\"',)]|$|:/|-data\b|-net\b)", lambda m: (m[1] or "") + P + n, c)
    for p, q in PORT.items(): c = re.sub(rf"(?<!\d){p}:(\d+)", rf"{q}:\1", c); c = re.sub(rf"(localhost|127\.0\.0\.1):{p}\b", rf"\1:{q}", c)
    return re.sub(r"docker ps( -a)?(?= |$)(?!.*--filter)", lambda m: m[0] + f" --filter name={P}", c)


# a command whose work is to wait (for an image, a Pod, a cluster) gets 15 minutes, each other one 110 seconds: a box that goes on too early makes all later ones fail
LIMIT = lambda c: A.limit if A.limit else 900 if re.search(r"rollout status|kubectl[^|;]* wait |--wait\b|docker (compose )?(pull|build)|docker compose[^|;]* up|kind create|helm (install|upgrade)", c) else 110


def back(o):
    for f in ("/host_mnt" + str(D), "/private" + str(D), str(D)): o = o.replace(f, "<this folder>")
    for p, q in PORT.items(): o = o.replace(q, p)
    return re.sub(r"/Users/\w+", "~", o.replace(P, ""))


def alive(q):
    try:
        with socket.create_connection(("127.0.0.1", q), 1) as s: s.settimeout(1); s.sendall(b"GET / HTTP/1.0\r\n\r\n"); return s.recv(1) != b""      # Docker opens the port before the app does, so ask for one byte
    except socket.timeout: return True      # open, and not HTTP
    except OSError: return False


def things(): return {k: set(subprocess.run(c, capture_output=True, text=True).stdout.split()) for k, c in {"container": ["docker", "ps", "-a", "--format", "{{.Names}}"], "volume": ["docker", "volume", "ls", "-q"], "network": ["docker", "network", "ls", "--format", "{{.Name}}"]}.items()}


def run(text):
    cmd = ""
    for line in text.splitlines():
        if not cmd and (not line.strip() or line.startswith("#")):
            if line.strip(): print("\n" + line, flush=True)
            continue
        cmd += line + "\n"
        if line.endswith("\\"): continue
        try: r = subprocess.run([A.shell, "-c", there(cmd)], cwd=D, env={**os.environ, "CURL_HOME": HOME}, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, text=True, timeout=LIMIT(cmd)); o, c = r.stdout, r.returncode
        except subprocess.TimeoutExpired as e: o, c = (e.stdout or b"").decode(errors="replace") + f"\n[stopped after {LIMIT(cmd)} s]", 0
        if re.search(r"docker (run -d|start|restart|compose.* (up|start|restart))", cmd):      # as a person, wait until the app answers: the open ports of this lesson, 40 seconds at most
            t0 = time.time(); time.sleep(1)
            while time.time() - t0 < 40:
                up = subprocess.run(["docker", "ps", "--filter", f"name={P}", "--format", "{{.Ports}}"], capture_output=True, text=True).stdout; want = [int(q) for q in PORT.values() if f":{q}->" in up]
                if all(alive(q) for q in want): break
                time.sleep(.5)
        print("$ " + cmd.rstrip("\n") + "\n" + back(o).rstrip("\n") + (f"\n[exit {c}]" if c else ""), flush=True); cmd = ""


BEFORE = things()
if A.page:
    L = json.loads((ROOT / f"content/lessons/{A.lesson}.json").read_text())
    for i, s in enumerate(L["sections"], 1):
        t = s.get("try") or {}
        if (t.get("code") or {}).get("src") and t["code"].get("lang") not in ("bash", "sh", "text"): print(f"\n## box {i}: {t['title']}: not run, it is {t['code'].get('lang')}. Put its commands into a FILE.cmds", flush=True)
        elif (t.get("code") or {}).get("lang") in ("bash", "sh", "text"): print(f"\n## box {i}: {t['title']}", flush=True); run(re.sub(r"^\$ ", "", t["code"]["src"], flags=re.M))
    if (L.get("lab") or {}).get("run"): print("\n## the lab", flush=True); run(L["lab"]["run"])
elif A.file: run(pathlib.Path(A.file).read_text())
else: sys.exit("give --page or a file")
for k, now in things().items():
    left = [x for x in now - BEFORE[k] if x.startswith(P)]; other = [x for x in now - BEFORE[k] if not x.startswith(("sfz-", "dfz-", "afz-")) and len(x) < 60]
    if left: print(f"\n[left behind, remove it: {k} {' '.join(sorted(left))}]", file=sys.stderr)
    if other: print(f"\n[LOOK: a new {k} with no prefix: {' '.join(sorted(other))}. If it is yours, give its full name in --names, and remove it now]", file=sys.stderr)
