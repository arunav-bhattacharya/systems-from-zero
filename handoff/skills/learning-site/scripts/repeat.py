"""Do the film, the diagram and the page of a lesson repeat each other?
usage: python3 repeat.py film.txt diagram.txt page.txt [-v]      (plain text or Markdown, one file for each)
Counts sentences of 6 words or more that say nearly the same: 70% of the words of the shorter one stand in the other one, in order. Exit 1 over a limit."""
import difflib, pathlib, re, sys
LIMIT = {"page = film": 15, "diagram = page": 25, "diagram = film": 25}      # percent of the sentences of the first one


def sentences(t):
    t = re.sub(r"```.*?```", " ", t, flags=re.S); t = re.sub(r"^#+ .*$", "", t, flags=re.M); t = re.sub(r"\]\([^)]*\)|<[^>]+>|[*`_\[|]", " ", t)
    return [s.strip() for s in re.split(r"(?<=[.!?:])\s+|\n", t) if len(s.split()) >= 6]


def words(s): return re.findall(r"[a-z0-9]+", s.lower())


def same(A, B):
    out, NB = [], [(b, words(b)) for b in B]
    for a in A:
        x = words(a); best = (0, "")
        for b, y in NB:
            short = min(len(x), len(y))
            if not short or len(set(x) & set(y)) < .6 * min(len(set(x)), len(set(y))): continue
            m = sum(k.size for k in difflib.SequenceMatcher(None, x, y, autojunk=False).get_matching_blocks() if k.size > 1) / short
            if m > best[0]: best = (m, b)
        if best[0] >= .7: out.append((a, best[1]))
    return out


if __name__ == "__main__":
    files = [a for a in sys.argv[1:] if a != "-v"]
    if len(files) != 3: sys.exit(__doc__)
    film, diagram, page = (sentences(pathlib.Path(f).read_text()) for f in files); over = False
    for name, A, B in (("page = film", page, film), ("diagram = page", diagram, page), ("diagram = film", diagram, film)):
        P = same(A, B); n = round(100 * len(P) / max(1, len(A))); over |= n > LIMIT[name]
        print(f"{name}: {n}% of {len(A)} sentences, limit {LIMIT[name]}%{'  TOO MUCH' if n > LIMIT[name] else ''}")
        if "-v" in sys.argv:
            for a, b in P: print(f"   {a[:120]}  ||  {b[:120]}")
    sys.exit(1 if over else 0)
