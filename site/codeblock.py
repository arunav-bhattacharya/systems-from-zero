"""The code of a page: terminals, the code editor, and plain listings. site/build.py uses it; site/code.css has the look.

Three kinds of box:

  terminal   The default theme of oh-my-zsh, robbyrussell. A `bash` sample is a terminal in which each line is a command.
             A listing with lines that begin with "$ " is a terminal with commands and answers. A session of psql, jshell,
             redis-cli or cqlsh (lines that begin with the prompt of the tool, for example `wallets=# `) is one too, and it
             keeps that prompt. The prompts are drawn by the style sheet, so no selection and no copy has them.
  editor     Each other language: the editor of IntelliJ IDEA in the theme Islands, with the tab of the file, the numbers of
             the lines, and the line of the caret. A fence names the file and the line: ```sql transfer.sql:3
  listing    `text` with no file name: a frame and the text.

Where the reader stands ("terminal": {"dir", "branch", "shell"}) can be given by course.json, a lesson, a part, and one box.
The nearest one wins. `with prompt(...)` sets it for the code that is made inside the block. Two more keys: "places" in
course.json gives the place from the title of a box (a title "in the lab box" is a bash in /labs), and "prompt" is the prompt
of a tool for a box in which each line is a command of that tool ("127.0.0.1:6379>").
"""
import contextlib
import html
import itertools
import re

from pygments import highlight
from pygments.formatters import HtmlFormatter
from pygments.lexers import get_lexer_by_name

import zshcolor

FMT = HtmlFormatter(nowrap=True)

# ---------------- languages ----------------

# the names that a record may use -> the pygments lexer
ALIAS = {"sh": "bash", "shell": "bash", "console": "bash", "zsh": "bash", "kt": "kotlin", "kts": "kotlin", "txt": "text", "": "text",
         "psql": "postgresql", "pgsql": "postgresql", "cql": "sql", "hql": "sql", "sparksql": "sql", "spark-sql": "sql",
         "mongo": "javascript", "mongosh": "javascript", "js": "javascript", "redis": "text", "redis-cli": "text",
         "py": "python", "yml": "yaml", "docker": "dockerfile", "compose": "yaml", "proto": "protobuf",
         "tcpdump": "text", "out": "text", "output": "text"}
# the lexer -> the language of the look (data-lang in code.css), when they differ
LOOK = {"postgresql": "sql"}
# what the tab says when the sample has no file name. SQL with no file is the console of the IDE
TAB = {"sql": "console", "kotlin": "Kotlin", "java": "Java", "python": "Python", "yaml": "YAML", "json": "JSON", "bash": "Script",
       "protobuf": "Protobuf", "xml": "XML", "html": "HTML", "properties": "Properties", "ini": "INI", "toml": "TOML", "dockerfile": "Dockerfile",
       "javascript": "JavaScript", "cypher": "Cypher", "http": "HTTP", "c": "C", "go": "Go", "css": "CSS", "groovy": "Groovy",
       "graphql": "GraphQL", "lua": "Lua", "text": "Text"}


def lexer_name(lang):
    lang = (lang or "text").lower()
    return ALIAS.get(lang, lang)


def look(lang):
    name = lexer_name(lang)
    return LOOK.get(name, name)


def apart(h):
    """Maple Mono joins some signs that a reader must see as they are typed: [INFO] in a log becomes a black badge, and the minus
    signs of rw------- become one line. These stay apart (code.css, .apart); the other joined signs stay."""
    return re.sub(r"~&gt;|={5,}|(?<![\w-])[dl-]?(?:[r-][w-][xsS-]){2}[r-][w-][xtT-](?![\w-])"
                  r"|\[(?:INFO|ERROR|WARN|WARNING|DEBUG|TRACE|FATAL|TODO|FIXME|NOTE|HACK|MARK|EROR)\]",
                  lambda m: f'<span class="apart">{m[0]}</span>', h)


def highlighted(lang, src):
    try:
        lexer = get_lexer_by_name(lexer_name(lang))
    except Exception:   # a language that pygments does not know is plain text
        lexer = get_lexer_by_name("text")
    out = highlight((src or "").rstrip("\n"), lexer, FMT)
    if look(lang) == "sql":   # pygments takes the names a, c, g, k and m for keywords. In a query, a single letter is a table
        out = re.sub(r'<span class="k">(\w)</span>', r'<span class="n">\1</span>', out)
    return out


# ---------------- where the reader stands ----------------

PROMPT = {"dir": "~", "branch": "", "shell": "zsh", "prompt": "", "places": []}


@contextlib.contextmanager
def prompt(*places):
    """The folder, the branch and the shell for the terminals made in this block. A later place wins over an earlier one."""
    before = dict(PROMPT)
    for p in places:
        PROMPT.update(p or {})
    try:
        yield
    finally:
        PROMPT.clear()
        PROMPT.update(before)


def place_of(title):
    """The first place of course.json (terminal.places) whose pattern is in the title of a box."""
    return next(({k: v for k, v in p.items() if k != "title"} for p in PROMPT["places"] if re.search(p["title"], title or "", re.I)), {})


def folder_after(cmd, way):
    """The folders after a command, from the folder of the box: ["systems-labs", "env"]. A real prompt shows the last one."""
    if "(" not in cmd and len(cmds := re.split(r"\s*(?:&&|;|\n)\s*", cmd.strip())) > 1:   # mkdir shop && cd shop
        for c in cmds:
            way = folder_after(c, way)
        return way
    m = re.match(r"cd(?:\s+(\"[^\"]+\"|'[^']+'|[^\s;&|]+))?\s*$", cmd.strip())
    if not m:
        return way
    if not m[1]:
        return ["~"]
    for step in m[1].strip("\"'").rstrip("/").split("/") or ["/"]:
        if step in ("", "~"):
            way = [step or "/"]
        elif step == "..":
            way = way[:-1] if len(way) > 1 else [""]   # over the folder of the box: its name is not known
        elif step not in (".", "-") and not step.startswith("$"):
            way = [x for x in way if x not in ("", "/")] + [step]
    return way


# ---------------- terminals ----------------

# the tools with a prompt of their own: the word at the right of the bar, the prompt, and the language of the commands.
# psql: wallets=#  wallets=*# (in a transaction)  wallets=!# (after an error)  wallets-# (the statement goes on)
TOOLS = [("psql", re.compile(r"[A-Za-z_]\w*(?:=|[-'\"($])[*!?]?[#>](?= |$)"), "postgresql"),
         ("jshell", re.compile(r"jshell>(?= |$)"), "text"),
         ("redis-cli", re.compile(r"\d+\.\d+\.\d+\.\d+:\d+(?:\[\d+\])?>(?= |$)"), "text"),
         ("cqlsh", re.compile(r"cqlsh(?::\w+)?>(?= |$)"), "text")]
FIRST = {"psql": re.compile(r"[A-Za-z_]\w*=[*!?]?[#>] ", re.M)}   # a psql session needs one line with "=": "client-> " is an arrow
SHELL_LINE = re.compile(r"^\$ ", re.M)

# the class of each part of a command (site/zshcolor.py finds the parts)
ZCLASS = {"arg0": "z-cmd", "reserved": "z-res", "precommand": "z-pre", "separator": "z-sep", "option": "z-opt", "subcommand": "z-sc",
          "dir": "z-path z-dir", "path": "z-path", "quoted": "z-str", "dollar": "z-dol", "variable": "z-var",
          "redirection": "z-red", "globbing": "z-glob", "substitution": "z-sub", "comment": "z-com"}


def tool_of(src):
    """The tool whose prompt the lines of a session begin with, or None."""
    for tool in TOOLS:
        name, sign, _ = tool
        first = FIRST.get(name, sign)
        if any(first.match(line) for line in (src or "").split("\n")):
            return tool
    return None


def is_terminal(lang, src):
    lang, src = lexer_name(lang), src or ""
    if lang == "bash":
        return not src.startswith("#!")   # a script is a file, so it stands in the editor
    return lang in ("text", "sql", "postgresql") and (SHELL_LINE.search(src) is not None or tool_of(src) is not None)


def shell_of(lang, src):
    """The word at the right of the bar: zsh, bash (a container or a server), or the tool of the session."""
    tool = tool_of(PROMPT["prompt"] + " " if lexer_name(lang) == "bash" else src)
    return tool[0] if tool and not SHELL_LINE.search(src) else PROMPT["shell"]


def coloured(cmd):
    """One command of the shell. A long one goes on in the next line at a space, never inside --name (.w)."""
    style, esc = [ZCLASS.get(s, "") for s in zshcolor.marks(cmd)], lambda x: html.escape(x, quote=False)

    def word(m):
        runs = [(k, "".join(c for _, c in g)) for k, g in itertools.groupby(zip(style[m.start():m.end()], m[0]), key=lambda q: q[0])]
        if len(runs) == 1:
            k, x = runs[0]
            return f'<span class="w{" " + k if k else ""}">{esc(x)}</span>'
        return '<span class="w">' + "".join(f'<span class="{k}">{esc(x)}</span>' if k else esc(x) for k, x in runs) + "</span>"

    out, last = [], 0
    for m in re.finditer(r"\S+", cmd):
        gap = cmd[last:m.start()]
        indent = gap[gap.rfind("\n") + 1:] if "\n" in gap else ""
        # the indent before a long word goes away on a phone (.ind), or the word jumps to the next line and leaves an empty one
        out.append(gap[:len(gap) - len(indent)] + (f'<span class="ind">{indent}</span>' if indent and len(m[0]) > 32 else indent) + word(m))
        last = m.end()
    return "".join(out) + cmd[last:]


def breaks(line):
    """Does a long line of an answer break on a phone? Yes, but a row with three or more columns (two spaces between them, or the
    line of a table of psql) keeps its form."""
    return len(re.findall(r"\S {2,}(?=\S)", re.sub(r"^[\w.-]+ +\| *", "", line))) < 2 and not re.search(r"-\+-| \| ", line)


FAILED = re.compile(r"(error|Error|fatal)\b|.*: (command not found|No such file)")


def tool_command(sign, cmd, lexer):
    return f'<span class="tl cmd repl"><i class="tool" data-t="{html.escape(sign)}"></i>{highlighted(lexer, cmd).rstrip()}</span>'


def answer(line, breaking):
    return f'<span class="tl{" txt" if breaking and breaks(line) else ""}">{html.escape(line, quote=False) or " "}</span>'


def quote_open(cmd):
    """Does a command end inside a quote? A remark can have an apostrophe, and a quote can have the other quote in it."""
    inside, i = "", 0
    while i < len(cmd):
        c = cmd[i]
        if c == "\\" and inside != "'":
            i += 1
        elif inside:
            inside = "" if c == inside else inside
        elif c in "'\"":
            inside = c
        elif c == "#" and (i == 0 or cmd[i - 1].isspace()):
            i = (cmd + "\n").index("\n", i)
        i += 1
    return bool(inside)


OPENS, CLOSES = {"for", "while", "until", "if", "case", "{"}, {"done", "fi", "esac", "}"}


def block_open(cmd):
    """Does a command end inside a loop, an if, or a function?"""
    marks = zshcolor.marks(cmd)
    words = [m[0] for m in re.finditer(r"[a-z]+|[{}()]", cmd) if marks[m.start()] == "reserved"]
    parens = 0
    for w in words:   # the ")" of a pattern in "case" has no "("
        parens = parens + 1 if w == "(" else max(0, parens - 1) if w == ")" else parens
    return parens > 0 or sum((w in OPENS) - (w in CLOSES) for w in words) > 0


def goes_on(cmd, last_line):
    """Has the command one more line? A backslash at the end, a here-document whose last word did not come, an open quote or an open block."""
    stop = re.search(r"<<-?\s*['\"]?(\w+)", cmd)
    if stop:
        return last_line.strip() != stop[1]
    return cmd.rstrip().endswith("\\") or quote_open(cmd) or block_open(cmd)


def terminal(src, lang="bash"):
    """The lines of a terminal: a command (.tl.cmd) has its prompt in empty elements that code.css fills, an answer is plain."""
    lines = (src or "").rstrip("\n").split("\n")
    tool = tool_of(src) if lexer_name(lang) != "bash" else None
    session = lexer_name(lang) != "bash" or SHELL_LINE.search(src or "") is not None   # commands and answers. If not: each line is a command
    table = any(re.search(r"-\+-", x) for x in lines)   # a table of psql: its lines keep their form together
    way, failed, out, i = [PROMPT["dir"]], False, [], 0
    while i < len(lines):
        t = lines[i]
        i += 1
        sign = tool and tool[1].match(t)
        if sign:   # a command of psql or of another tool
            out.append(tool_command(sign[0], t[sign.end():].lstrip(" "), tool[2]))
            continue
        if session and not t.startswith("$ "):
            failed = failed or FAILED.match(t) is not None
            out.append(answer(t, not table))
            continue
        if not session and (not t.strip() or t.startswith("#")):   # an empty line or a remark between the commands
            out.append(f'<span class="tl{" rem" if t.strip() else ""}">{html.escape(t, quote=False) or " "}</span>')
            continue
        if PROMPT["prompt"] and not session:
            out.append(tool_command(PROMPT["prompt"], t, "text"))
            continue
        cmd = t[2:] if session else t
        first, start = cmd, i
        while i < len(lines) and goes_on(cmd, lines[i - 1]):
            cmd += "\n" + lines[i]
            i += 1
        if goes_on(cmd, lines[i - 1]):   # it never ends (a shortened sample), so its first line stands alone
            cmd, i = first, start
        git = f'<i class="git"><i data-t="{html.escape(PROMPT["branch"])}"></i></i>' if PROMPT["branch"] else ""
        out.append(f'<span class="tl cmd{" bad" if failed else ""}"><i class="ps1"><i class="dir" data-t="{html.escape(way[-1] or "~")}"></i>{git}</i>{coloured(cmd)}</span>')
        failed = False
        cd_failed = session and i < len(lines) and re.match(r"(bash: |zsh: |-bash: )?(line \d+: )?cd: ", lines[i])
        way = way if cd_failed else folder_after(cmd, way)
    return "".join(out)


# ---------------- boxes ----------------

def inner(lang, src):
    """The inside of <code>: the lines of a terminal, or the highlighted code."""
    return apart(terminal(src, lang) if is_terminal(lang, src) else highlighted(lang, src))


def caret_lines(at):
    """"6" -> {6}; "5,9-11" -> {5, 9, 10, 11}. The first one is the line of the caret, and each one has a stronger number."""
    out = set()
    for x in at.split(","):
        m = re.fullmatch(r"(\d+)(?:-(\d+))?", x.strip())
        if m:
            out.update(range(int(m[1]), int(m[2] or m[1]) + 1))
    return out


COPY = ('<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'
        '<g class="a"><rect x="5.5" y="5.5" width="8" height="8" rx="1.8"/><path d="M3.5 10.5 H3.3 A0.8 0.8 0 0 1 2.5 9.7 V3.3 A0.8 0.8 0 0 1 3.3 2.5 H9.7 A0.8 0.8 0 0 1 10.5 3.3 V3.5"/></g>'
        '<path class="b" d="M3.5 8.5 L6.5 11.5 L12.5 4.5"/></svg>')


def run_bar(cmd):
    """The command under a program: how to run it."""
    text = html.escape(cmd)
    return (f'<div class="run"><i class="ps1"></i><code>{text}</code>'
            f'<button class="copy" data-act="copy" data-text="{text}" aria-label="Copy command" title="Copy">{COPY}</button></div>')


def box(lang, src, title="", info="", run="", on="", folder=""):
    """The HTML of one sample. It is made here only: the page (app.js) puts it in as it is.

    info    what stands after the language of a fence: "transfer.sql:3" is the file and the line of the caret
    run     a command under the code
    on      a terminal for one server: the copy button gives a form that runs only there (its host name)
    folder  a terminal for one folder: the copied form runs only in a folder with this name"""
    name, _, at = info.partition(":")
    name = name.split("/")[-1]   # the tab shows the name, not the folder
    esc, code = html.escape, inner(lang, src)
    label = pre = nums = guard = ""
    if is_terminal(lang, src):
        kind, title, label = "is-term", f"On the server {on}" if on else title or "Terminal", f'<span class="label">{esc(shell_of(lang, src))}</span>'
        guard = "".join(f' data-{k}="{esc(v)}"' for k, v in (("on", on), ("in", folder)) if v)
    elif lexer_name(lang) == "text" and not name:
        if not title and not run:
            return f'<pre class="code" data-lang="text"><code>{code}</code></pre>'
        kind, title = "is-text", title or "Text"
    else:
        kind, title = "isle", name or title or TAB.get(look(lang), lang)
        marked = caret_lines(at)
        count = len((src or "").rstrip("\n").split("\n"))
        nums = '<span class="ln" aria-hidden="true">' + "\n".join(f"<b>{n}</b>" if n in marked else str(n) for n in range(1, count + 1)) + "</span>"
        pre = f' style="--at:{min(marked) - 1}"' if marked else ""
    return (f'<div class="codebox {kind}" data-lang="{esc(look(lang))}"{guard}><div class="bar"><span class="nm">{esc(title)}</span>{label}'
            f'<button class="copy" data-act="copy-code" aria-label="Copy code" title="Copy">{COPY}</button></div>'
            f'<pre{pre}>{nums}<code>{code}</code></pre>{run_bar(run) if run else ""}</div>')
