#!/usr/bin/env python3
"""zshcheck.py [FILE.json ...]: compares zshcolor.py (site/, or the one of the film engine) with the real plugin zsh-syntax-highlighting of this computer, letter by letter, for each command in the lessons (or in the files, each one a list of commands).
A red word (the command is not installed here) counts as a command, and paths are not compared: the plugin looks at the disk of this computer."""
import json, pathlib, re, subprocess, sys
R = pathlib.Path(__file__).resolve().parent.parent; sys.path[:0] = [str(R / "site"), str(R / "build/engine/engine")]
import zshcolor      # site/zshcolor.py colours the page; without it, the one of the film engine is compared
PLUGIN = next((p for p in (pathlib.Path.home() / ".oh-my-zsh/custom/plugins/zsh-syntax-highlighting", pathlib.Path("/opt/homebrew/share/zsh-syntax-highlighting")) if p.exists()), None) or sys.exit("no plugin zsh-syntax-highlighting on this computer")
ZSH = r'''
setopt interactive_comments; source $1/zsh-syntax-highlighting.zsh; ZSH_HIGHLIGHT_HIGHLIGHTERS=(main)
for s in ${(k)ZSH_HIGHLIGHT_STYLES}; do ZSH_HIGHLIGHT_STYLES[$s]=$s; done; for s in unknown-token arg0 command builtin function alias hashed-command single-quoted-argument-unclosed double-quoted-argument-unclosed; do ZSH_HIGHLIGHT_STYLES[$s]=$s; done
while IFS= read -r -d $'\0' BUFFER; do PREBUFFER=''; CURSOR=0; WIDGET=x; region_highlight=(); _ZSH_HIGHLIGHT_PRIOR_BUFFER=''; _zsh_highlight; print -rN -- "${(F)region_highlight}"; done
'''
SAME = {"arg0": "arg0", "command": "arg0", "builtin": "arg0", "function": "arg0", "alias": "arg0", "hashed-command": "arg0", "suffix-alias": "arg0", "reserved-word": "reserved", "precommand": "precommand", "commandseparator": "separator",
        "single-hyphen-option": "option", "double-hyphen-option": "option", "single-quoted-argument": "quoted", "double-quoted-argument": "quoted", "dollar-quoted-argument": "quoted", "dollar-double-quoted-argument": "dollar", "back-double-quoted-argument": "dollar",
        "redirection": "redirection", "globbing": "globbing", "command-substitution-delimiter": "substitution", "command-substitution-delimiter-quoted": "substitution", "command-substitution-delimiter-unquoted": "substitution", "assign": None, "comment": "comment"}


def commands():
    out = []
    def lines(lang, src):
        if lang in ("bash", "sh") and not src.startswith("#!"): src = "\n".join("$ " + l for l in src.split("\n"))
        for l in src.split("\n"):
            if l.startswith("$ "): out.append(l[2:])
    def walk(o):
        if isinstance(o, dict):
            for k in ("src", "code"):
                if isinstance(o.get(k), str): lines(o.get("lang"), o[k])
            out.extend(o[k] for k in ("cmd", "run") if isinstance(o.get(k), str))
            for v in o.values(): walk(v)
        elif isinstance(o, list):
            for v in o: walk(v)
        elif isinstance(o, str):
            for q in re.finditer(r"```(\w*)[^\n]*\n(.*?)```", o, re.S): lines(q[1], q[2])
    for f in (R / "content/lessons").glob("*.json"): walk(json.loads(f.read_text()))
    return out


L = [c for c in dict.fromkeys(sum((json.loads(open(f).read()) for f in sys.argv[1:]), []) or commands()) if c.strip() and "\\" not in c[-1:]]
r = subprocess.run(["zsh", "-f", "-c", ZSH, "x", str(PLUGIN)], input="\0".join(L) + "\0", capture_output=True, text=True, cwd="/")
res = r.stdout.split("\0")[:len(L)]; bad = 0
if len(res) != len(L): sys.exit(f"the plugin gave {len(res)} answers for {len(L)} commands: {r.stderr[:400]}")
for c, a in zip(L, res):
    real, red = [None] * len(c), [0] * len(c)
    for h in a.split("\n"):
        q = re.match(r"P?(\d+) (\d+) ([\w-]+)", h)
        if not q or q[3] in ("default", "path", "path_prefix", "path_pathseparator", "path_prefix_pathseparator", "back-quoted-argument", "command-substitution", "command-substitution-quoted", "command-substitution-unquoted", "numeric-fd", "named-fd"): continue
        for k in range(int(q[1]), min(int(q[2]), len(c))): real[k] = SAME.get(q[3], q[3]); red[k] = q[3] == "unknown-token"
    mine = [None if s in ("path", "dir", "variable", "assign", "subcommand") else s for s in zshcolor.marks(c)]      # an assignment has no colour of its own
    diff = [k for k in range(len(c)) if not c[k].isspace() and mine[k] != ("arg0" if red[k] else real[k])]
    if diff:
        bad += 1; k = diff[0]
        if bad <= 25: print(f"{c[:110]!r}\n    at {k} {c[k:k + 14]!r}: page {mine[k]}, plugin {real[k]}")
print(f"{pathlib.Path(zshcolor.__file__).relative_to(R)}: {len(L)} commands, {len(L) - bad} the same as the plugin, {bad} different")
