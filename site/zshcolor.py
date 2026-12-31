"""The colours of a zsh command line, as the plugin zsh-syntax-highlighting gives them (its highlighter "main"). oh-my-zsh colours only the prompt; most people add this plugin to it.

marks(line) gives one style for each letter: arg0 (a command), reserved (while, do), precommand (sudo), separator, option, quoted, dollar ($x in a string), variable ($x in no string), path, redirection,
globbing, substitution (the marks of $( )), assign, comment, or None. Two more styles are only in the plugin fast-syntax-highlighting (read in its source, December 2026): subcommand (the first word after docker,
podman or git, and the second one after "docker image") and dir (a folder). site/code.css (.z-...) has the colours of each theme. It was compared with the real plugin, letter by letter, for each command of this course (zshcheck.py of the plugin learning-site).

Two things are different on purpose. The plugin asks the computer: a command that is not installed is red, and a path is underlined only when it exists. On the page each command is installed, and a path
is a word that looks like a file of the reader: ".", "./x", "~/x", or a name with a known ending. A path in a container (/etc/kubernetes/...) is no path of the reader. The fast plugin also shows an image name after "docker image inspect" in red if
"docker images -q" does not list it; the page does not do this."""
import re

RESERVED = {"while", "until", "for", "do", "done", "if", "then", "elif", "else", "fi", "case", "esac", "in", "{", "}", "!", "[[", "function", "select", "repeat", "time"}
DECLARE = {"export", "local", "readonly", "typeset", "declare", "integer", "float"}      # the plugin gives them the colour of a reserved word
PRE = {"sudo", "doas", "env", "nohup", "nice", "command", "exec", "builtin", "noglob", "nocorrect", "stdbuf", "setsid", "eatmydata", "catchsegv", "chrt", "ionice", "taskset", "unbuffer"}
ENDS = r"ya?ml|json|html?|css|js|ts|tsx|py|sh|txt|md|toml|ini|cfg|conf|env|tf|tfvars|hcl|log|lock|xml|csv|sql|pem|crt|key|pub|tgz|gz|tar|zip|rego|j2|png|svg|jpg|service|patch|diff|kt|kts|java|go|gradle|properties|repo|list"
SUB = {"docker", "podman", "git", "hub"}      # the commands whose next word gets a colour of its own
DIR = re.compile(r"^(\.\.|~|\S*/)$")      # the plugin also underlines a lone "." (docker build .), but then the dot looks like another sign, so it is a normal path here
PATH = re.compile(rf"^(\.{{1,2}}|\.{{1,2}}/\S*|~|~/\S*|/dev/\w+|(?!-)[\w.@-]+(/[\w.@-]+)*\.({ENDS})|(Dockerfile|Makefile|Jenkinsfile|README|LICENSE)(\.\w+)?)$")


def marks(t):
    m, n = [None] * len(t), len(t); sub = [0]      # sub: how many words after the command are a subcommand

    def put(a, b, s):
        for k in range(a, min(b, n)): m[k] = s

    def dquote(i):      # from the opening " to the closing one
        put(i, i + 1, "quoted"); i += 1
        while i < n and t[i] != '"':
            if t[i] == "\\" and i + 1 < n and t[i + 1] in '\\"$`\n': put(i, i + 2, "dollar"); i += 2
            elif t.startswith("$(", i) and not t.startswith("$((", i): put(i, i + 2, "substitution"); i = line(i + 2, ")"); put(i, i + 1, "substitution"); i += 1
            elif q := re.match(r"\$(\{[^}]*\}|\w+|[?#@*!$-])", t[i:]): put(i, i + q.end(), "dollar"); i += q.end()
            else: put(i, i + 1, "quoted"); i += 1
        put(i, i + 1, "quoted"); return i + 1

    def word(i, base, end):      # one word, to the next space or sign of the shell
        a = i
        while i < n:
            c = t[i]
            if c in " \t\n;|&<>" or c == end or c == ")" and end is None: break
            if c == "\\": put(i, i + 2, base); i += 2
            elif c == "'": j = t.find("'", i + 1); j = n - 1 if j < 0 else j; put(i, j + 1, "quoted"); i = j + 1
            elif c == '"': i = dquote(i)
            elif t.startswith("$((", i) and (j := t.find("))", i)) > 0: put(i, j + 2, base); i = j + 2      # $((n * 2)): a number, and no command
            elif t.startswith("$(", i): put(i, i + 2, "substitution"); i = line(i + 2, ")"); put(i, i + 1, "substitution"); i += 1
            elif q := re.match(r"\$(\{[^}]*\}|\w+|[?#@*!$-])", t[i:]): put(i, i + q.end(), base or "variable"); i += q.end()
            elif c in "*?" and base is None: put(i, i + 1, "globbing"); i += 1
            else: put(i, i + 1, base); i += 1
        return i if i > a else i + 1

    def line(i, end=None):      # commands, to the sign "end" (for $( )) or to the end of the text
        first, loop = True, 0      # first: the next word is a command. loop: the words of "for x in a b c"
        while i < n:
            c = t[i]
            if c == end: return i
            if c in " \t": i += 1
            elif c == "\\" and t[i + 1:i + 2] == "\n": i += 2
            elif c == "\n": first, loop, i = True, 0, i + 1
            elif c == "#" and (i == 0 or t[i - 1] in " \t\n"): j = t.find("\n", i); j = n if j < 0 else j; put(i, j, "comment"); i = j
            elif q := re.match(r"<<-?\s*(['\"]?)(\w+)\1", t[i:]):      # a here-document: its text stays plain
                put(i, i + 2, "redirection"); j = i + q.end(); put(i + q.start(1), j, "quoted" if q.group(1) else None); e = re.search(rf"^\s*{q.group(2)}$", t[j:], re.M); k = t.find("\n", j); k = n if k < 0 else k; line_part(j, k); i = j + e.end() if e else n; first = True
            elif q := re.match(r"&>>?|\d*(<>|>>|>&|<&|<<<|>\||>|<)", t[i:]) if re.match(r"\d*[<>]|&>", t[i:]) else None:
                put(i, i + q.end(), "redirection"); i += q.end()
                if q := re.match(r"\d+|-(?=\s|$)", t[i:]): i += q.end()      # 2>&1
            elif c in ";|&": q = re.match(r";;|\|\||&&|\|&|[;|&]", t[i:]); put(i, i + q.end(), "separator"); i += q.end(); first, loop = True, 0
            elif c in "()": put(i, i + 1, "reserved"); i += 1; first = True
            else: i, first, loop = one(i, first, loop, end)
        return i

    def line_part(a, b):      # the rest of the line after <<EOF, for example "| kubectl apply -f -" or "> file"
        s = marks(t[a:b]) if t[a:b].strip() else []
        for k, x in enumerate(s): m[a + k] = x

    def one(i, first, loop, end):
        w = re.match(r"[^\s;|&<>()'\"]*", t[i:]).group(0)
        if loop == 1: return word(i, None, end), False, 2      # the name after "for"
        if loop == 2 and w == "in": return i + 2, False, 3
        if first or w in ("}", "]]"):
            if w in RESERVED: put(i, i + len(w), "reserved"); return i + len(w), w not in ("for", "case", "in", "done", "fi", "esac", "}", "select"), int(w in ("for", "select"))
            if q := re.match(r"[A-Za-z_]\w*(\[\w+\])?\+?=", t[i:]): put(i, i + q.end(), "assign"); j = i + q.end(); return (word(j, "assign", end) if j < n and t[j] not in " \t\n;|&" else j), True, 0
            if w in DECLARE: put(i, i + len(w), "reserved"); return i + len(w), False, 0
            if w in PRE: put(i, i + len(w), "precommand"); return i + len(w), True, 0
            if w.startswith("-"): return word(i, "option", end), True, 0      # an option of sudo
            if q := re.match(r"\w+(\(\))", t[i:]): put(i, i + q.start(1), "arg0"); put(i + q.start(1), i + q.end(), "reserved"); return i + q.end(), True, 0      # name() { ... }
            sub[0] = int(w in SUB); return word(i, "arg0", end), False, 0
        if w.startswith("-"):
            return word(i, "option", end), False, loop
        if w == "]": put(i, i + 1, "arg0"); return i + 1, False, loop      # the end of [ -f x ]
        j = word(i, None, end)
        if sub[0] and re.fullmatch(r"[a-z][a-z-]*", t[i:j]):
            put(i, j, "subcommand"); sub[0] = int(t[i:j] == "image"); return j, False, loop
        sub[0] = 0
        if PATH.match(t[i:j]):
            for k in range(i, j): m[k] = m[k] or ("dir" if DIR.match(t[i:j]) else "path")
        return j, False, loop

    line(0)
    return m
