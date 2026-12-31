#!/usr/bin/env python3
"""boxtrap.py [LESSON ...]: boxes of the pages in which a command waits for the reader or never ends, with more lines after it. A reader who pastes such a box gets stuck. It only reads the text: look at each find."""
import json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); from lessons import ROOT, IDS, need
T = ROOT / "content/lessons"
TRAP = [("never ends", r"(?:\s(-w|--watch|-f|--follow)\b.*$)", r"^(kubectl get|kubectl logs|docker (compose )?logs|tail|docker compose logs|journalctl|argocd app|gh run watch|istioctl)"),
        ("never ends", r"port-forward", r"^kubectl"), ("never ends", r"^(watch |top\b|htop|python3? -m http\.server|docker compose up(?!.*(-d|--wait|--exit|--abort))|npm run dev|uv run .*(uvicorn|flask run))", r""),
        ("opens a shell", r"\bexec (-it|-i -t|-ti)\b.*\b(bash|sh|zsh)$", r"^(docker|kubectl)"), ("opens a shell", r"^(psql|python3?|ssh [^\s]+|sqlite3 \S+|redis-cli|bash|sudo -i|su -.*)$", r""), ("opens a shell", r"\bexec (-it|-i -t|-ti)?.*\b(psql|redis-cli)( -[UhpdW] ?\S+)*$", r"^(docker|kubectl)"),
        ("Git opens its reader (oh-my-zsh sets LESS=-R): the repository needs core.pager cat, or --no-pager", r"^git (?!--no-pager)(-C \S+ )?(log|diff|show|blame|reflog|stash (list|show)|grep)\b(?!.*(\||>))", r""), ("asks the reader", r"^(nano|vim?|less|more|code -w|crontab -e|visudo|git commit$|git rebase -i|git add -p)", r""), ("asks the reader", r"^(ssh-keygen(?!.*-N)(?=.*-t)|passwd|gh auth login|aws configure$|terraform (apply|destroy)(?!.*(-auto-approve|\S*plan\S*))|ssh-copy-id|sudo )", r"")]
ids = need(sys.argv[1:]) or [i for i in IDS if (T / f"{i}.json").exists()]; n = 0
for i in ids:
    L = json.loads((T / f"{i}.json").read_text()); boxes = [(f"box {k}", s["try"]) for k, s in enumerate(L.get("sections", []), 1) if s.get("try")]
    for name, b in boxes:
        lang = (b.get("code") or {}).get("lang")
        if lang not in ("bash", "sh", "zsh", "console", "text"): continue      # a box with SQL or Kotlin is no shell
        lines = (b.get("code") or {}).get("src", "").replace("\\\n", " ").split("\n"); lines = [re.sub(r"^\$ ", "", l) for l in lines]; steps = " ".join(b.get("steps", []))
        for k, l in enumerate(lines):      # zsh, the terminal of macOS, takes a # as a word and not as the beginning of a comment
            if (b.get("code") or {}).get("lang") in ("bash", "sh", "zsh", "console") and not re.search(r"<<", "\n".join(lines[:k + 1])) and re.search(r"^\s*#|\s#\s", re.sub(r"'[^']*'|\"[^\"]*\"", "", l)): n += 1; print(f"{i} {name}, line {k + 1}: a comment in a box: {l.strip()[:110]}")
            if re.match(r"\s*(until|while) ", l) and not re.search(r"seq|\bread\b|\[ *\$", l): n += 1; print(f"{i} {name}, line {k + 1}: a loop with no end: {l.strip()[:110]}")
        for k, l in enumerate(lines[:-1]):
            c = l.strip(); c = re.sub(r"^(\w+=\S+ )+", "", c)
            if c.endswith("&") or c.startswith("#") or "--request-timeout" in c or re.search(r"\|\s*jq\b.* -f ", c) or re.search(r"timeout \d|< /dev/null|<<|\| head|\|\s*grep -m", c): continue
            for why, what, start in TRAP:
                if re.search(what, c) and re.search(start or "", c): n += 1; print(f"{i} {name}, line {k + 1} of {len(lines)}: {why}: {c[:110]}"); break
print(f"{len(ids)} lessons, {n} places to look at")
