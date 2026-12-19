"""Flat pictures for a story video (brief/STORY.md, "Flat steps"): a UML class diagram and a sequence diagram, drawn in
the look of the site (Origin: ink on paper, one 1.5 px line, Inter, the accent only on what the voice names).

A step uses one in place of its isometric scene:  step["flat"] = {"svg": uml(...)}  or  {"svg": seq(...)}  or
{"code": {"title": ..., "lines": [...]}} for a large code block. A beat marks parts with "hi": [ids], and shows parts
step by step with "n": k (a part with n greater than k waits). The ids are the class ids, the link ids, "m0", "m1", ...
for messages and "p:<name>" for the parties of a sequence.

The picture is 800 x 470 units, the free space left of the chips. Keep at most 6 classes or 4 parties and 8 messages.
"""
from html import escape

W, H = 800, 470
CH = 8.4          # the mean width of a character of Inter at 15 px, a little wide, so that no text runs out
LINE = 22


def _w(texts, size=15, pad=28, least=120):
    return max([least] + [len(t) * CH * size / 15 + pad for t in texts])


DEFS = """<defs>
<marker id="tri" viewBox="0 0 14 14" refX="13" refY="7" markerWidth="14" markerHeight="14" markerUnits="userSpaceOnUse" orient="auto"><path class="mk-open" d="M1,1 L13,7 L1,13 z"/></marker>
<marker id="open" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path class="ln" d="M1,1 L11,6 L1,11"/></marker>
<marker id="fill" viewBox="0 0 12 12" refX="11" refY="6" markerWidth="12" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path class="mk-fill" d="M1,1 L11,6 L1,11 z"/></marker>
<marker id="dia" viewBox="0 0 20 12" refX="1" refY="6" markerWidth="20" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path class="mk-fill" d="M1,6 L10,1 L19,6 L10,11 z"/></marker>
<marker id="odia" viewBox="0 0 20 12" refX="1" refY="6" markerWidth="20" markerHeight="12" markerUnits="userSpaceOnUse" orient="auto"><path class="mk-open" d="M1,6 L10,1 L19,6 L10,11 z"/></marker>
</defs>"""


def _svg(body, label, w=W, h=H):
    # the markers get ids of their own picture: a page has more than one picture, and a hidden one (the wide drawing on a
    # phone) cannot lend its markers to the next
    import hashlib, re
    p = "u" + hashlib.md5(f"{label}{w}{h}{body}".encode()).hexdigest()[:6] + "-"
    defs = re.sub(r'id="(\w+)"', lambda m: f'id="{p}{m.group(1)}"', DEFS)
    body = re.sub(r'url\(#(\w+)\)', lambda m: f'url(#{p}{m.group(1)})', body)
    return (f'<svg class="jwf" viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}" '
            f'xmlns="http://www.w3.org/2000/svg">{defs}{body}</svg>')


def _clip(cx, cy, w, h, tx, ty):
    """The point where the line from the centre (cx, cy) to (tx, ty) leaves a box of w x h."""
    dx, dy = tx - cx, ty - cy
    if dx == 0 and dy == 0:
        return cx, cy
    sx = (w / 2) / abs(dx) if dx else float("inf")
    sy = (h / 2) / abs(dy) if dy else float("inf")
    s = min(sx, sy)
    return cx + dx * s, cy + dy * s


def _label(x, y, text, size=14):
    w = len(text) * CH * size / 15 + 12
    return (f'<rect class="bg lblbg" x="{x - w / 2:.1f}" y="{y - 12:.1f}" width="{w:.1f}" height="22" rx="4"/>'
            f'<text class="t-lbl" x="{x:.1f}" y="{y + 4:.1f}" text-anchor="middle">{escape(text)}</text>')


def _key(r):
    """The member id of a row: the name before "(" or ":", with no sign of visibility. "+ execute(): T" -> "execute"."""
    t = r.strip().lstrip("+#-~ ").strip()
    for ch in "(: =":
        t = t.split(ch)[0]
    return t.strip() or r


def _role(c):
    st = (c.get("role") or c.get("st") or "").lower()
    if any(w in st for w in ("interface", "abstract")):
        return "abs"
    if any(w in st for w in ("context", "client", "caller", "invoker")):
        return "ctx"
    return "cls"


def uml(classes, links=(), label="A UML class diagram", w=W, h=H, mark=()):
    """classes: [{"id", "name", "x", "y", "st": "interface" | "abstract" | ..., "fields": [...], "methods": [...]}]
    x, y: the centre of the box in the w x h picture (800 x 470 in a video). Keep 20 units between boxes.
    The header band of a class has the colour of its role: lilac for an interface or an abstract class, sky for a
    class, mint for a context or a client ("role" can say it when "st" does not).
    links: [{"id", "from", "to", "kind", "label"}]. kind: "extends" (hollow triangle), "implements" (dashed, hollow
    triangle), "uses" (open arrow), "depends" (dashed, open arrow), "has" (a filled diamond at "from"), "holds" (a hollow
    diamond at "from"). The arrow points at "to".
    Ids that a beat can mark with "hi": a class id, a link id, and a member "<class id>.<name>", for example
    "cmp.compare" for the row "compare(a, b): int" of the class "cmp". A marked member gets an accent bar that sweeps in;
    a marked link draws in again, and an accent dot runs along it from "from" to "to".
    w, h: the size of the picture (a lesson page: 700 wide, its phone drawing: 340 wide). mark: ids that a still picture
    marks with the accent, for a page (one thing)."""
    mark = set(mark)
    hi = lambda k: " is-hi" if k in mark else ""
    box = {}
    out = []
    for ci, c in enumerate(classes):
        rows = c.get("fields", []), c.get("methods", [])
        bw = _w([c["name"]] + [r for part in rows for r in part], least=130)
        head = 34 + (18 if c.get("st") else 0)
        bh = head + sum(len(p) * LINE + (10 if p else 0) for p in rows) + (4 if any(rows) else 0)
        x0, y0 = c["x"] - bw / 2, c["y"] - bh / 2
        box[c["id"]] = (c["x"], c["y"], bw, bh)
        r = 8
        g = [f'<rect class="u-box" x="{x0:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{r}"/>',
             f'<path class="u-hdr" d="M{x0:.1f},{y0 + head:.1f} V{y0 + r:.1f} Q{x0:.1f},{y0:.1f} {x0 + r:.1f},{y0:.1f} '
             f'H{x0 + bw - r:.1f} Q{x0 + bw:.1f},{y0:.1f} {x0 + bw:.1f},{y0 + r:.1f} V{y0 + head:.1f} Z"/>',
             f'<rect class="u-edge" x="{x0:.1f}" y="{y0:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="{r}"/>']
        y = y0 + 24
        if c.get("st"):
            g.append(f'<text class="u-st" x="{c["x"]}" y="{y - 3:.1f}" text-anchor="middle">«{escape(c["st"])}»</text>')
            y += 18
        style = ' font-style="italic"' if c.get("st") in ("abstract", "interface") else ""
        g.append(f'<text class="u-name" x="{c["x"]}" y="{y:.1f}" text-anchor="middle"{style}>{escape(c["name"])}</text>')
        y = y0 + head
        seen = {}
        for part in rows:
            if not part:
                continue
            if y > y0 + head:
                g.append(f'<line class="u-sep" x1="{x0:.1f}" y1="{y:.1f}" x2="{x0 + bw:.1f}" y2="{y:.1f}"/>')
            y += 6
            for row in part:
                k = _key(row); seen[k] = seen.get(k, 0) + 1
                if seen[k] > 1:
                    k = f"{k}{seen[k]}"
                g.append(f'<g class="u-mem{hi(c["id"] + "." + k)}" data-hi="{escape(c["id"])}.{escape(k)}">'
                         f'<rect class="u-bar" x="{x0 + 4:.1f}" y="{y + 1:.1f}" width="{bw - 8:.1f}" height="{LINE - 2}" rx="4"/>'
                         f'<text class="u-m" x="{x0 + 14:.1f}" y="{y + LINE - 6:.1f}">{escape(row)}</text></g>')
                y += LINE
            y += 4
        out.append(f'<g class="u-cls u-{_role(c)}{hi(c["id"])}" style="--i:{ci}" data-hi="{escape(c["id"])}"{_n(c)}>{"".join(g)}</g>')
    lines = []
    for i, l in enumerate(links):
        a, b = box[l["from"]], box[l["to"]]
        x1, y1 = _clip(a[0], a[1], a[2] + 4, a[3] + 4, b[0], b[1])
        x2, y2 = _clip(b[0], b[1], b[2] + 4, b[3] + 4, a[0], a[1])
        k = l.get("kind", "uses")
        dash = " dash" if k in ("implements", "depends") else ""
        end = {"extends": "tri", "implements": "tri", "uses": "open", "depends": "open"}.get(k)
        start = {"has": "dia", "holds": "odia"}.get(k)
        mk = (f' marker-end="url(#{end})"' if end else "") + (f' marker-start="url(#{start})"' if start else "")
        d = f"M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}"
        g = (f'<path class="ln u-ln{dash}" d="{d}"{mk}/>'
             f'<path class="u-flow" d="{d}" pathLength="1"/>')
        if l.get("label"):
            g += _label((x1 + x2) / 2, (y1 + y2) / 2, l["label"])
        lines.append(f'<g class="u-lk{hi(l.get("id", f"l{i}"))}" style="--i:{i}" data-hi="{escape(l.get("id", f"l{i}"))}"{_n(l)}>{g}</g>')
    return _svg("".join(lines) + "".join(out), label, w, h)


def _n(o):
    return f' data-n="{o["n"]}"' if o.get("n") is not None else ""


def seq(parties, msgs, label="A sequence diagram", reveal=True):
    """parties: names, left to right (at most 4). msgs: [{"from", "to", "label", "kind": "call" | "reply" | "async"}]
    in time order (at most 8). A message to its own party is a loop. With reveal, message i has n = i + 1: a beat with
    "n": 3 shows the first three messages. Ids: "p:<name>" for a party, "m0", "m1", ... for the messages."""
    n = len(parties)
    gap = W / n
    xs = {p: gap * (i + 0.5) for i, p in enumerate(parties)}
    top, bottom = 18, H - 10
    step = (bottom - top - 70) / max(len(msgs), 1)
    step = min(step, 52)
    out = []
    for p in parties:
        w = _w([p], size=16, least=110)
        x = xs[p]
        out.append(f'<g class="u-cls u-party" data-hi="p:{escape(p)}"><line class="life" x1="{x:.1f}" y1="{top + 40}" x2="{x:.1f}" y2="{bottom}"/>'
                   f'<rect class="u-box u-hdr2" x="{x - w / 2:.1f}" y="{top}" width="{w:.1f}" height="40" rx="8"/><rect class="u-edge" x="{x - w / 2:.1f}" y="{top}" width="{w:.1f}" height="40" rx="8"/>'
                   f'<text class="u-name" x="{x:.1f}" y="{top + 26}" text-anchor="middle">{escape(p)}</text></g>')
    for i, m in enumerate(msgs):
        y = top + 78 + i * step
        x1, x2 = xs[m["from"]], xs[m["to"]]
        k = m.get("kind", "call")
        dash = " dash" if k == "reply" else ""
        end = "fill" if k == "call" else "open"
        nn = f' data-n="{i + 1}"' if reveal else ""
        if x1 == x2:
            g = (f'<path class="ln u-ln{dash}" d="M{x1:.1f},{y - 8:.1f} h46 v22 h-44" marker-end="url(#{end})"/>'
                 + _label(x1 + 46 + len(m["label"]) * CH / 2 + 14, y + 3, m["label"]))
        else:
            d = 1 if x2 > x1 else -1
            g = (f'<path class="ln u-ln{dash}" d="M{x1 + d * 4:.1f},{y:.1f} L{x2 - d * 4:.1f},{y:.1f}" marker-end="url(#{end})"/>'
                 f'<path class="u-flow" pathLength="1" d="M{x1 + d * 4:.1f},{y:.1f} L{x2 - d * 4:.1f},{y:.1f}"/>'
                 + _label((x1 + x2) / 2, y - 14, m["label"]))
        out.append(f'<g class="u-msg" style="--i:{i}" data-hi="m{i}"{nn}>{g}</g>')
    return _svg("".join(out), label)


if __name__ == "__main__":
    # a look at both, in the frame: python3 brief/gen/flat.py > /tmp/flat.html
    print(uml([{"id": "s", "name": "PriceRule", "st": "interface", "x": 400, "y": 90, "methods": ["price(order): Money"]},
               {"id": "a", "name": "Cheapest", "x": 230, "y": 300, "methods": ["price(order): Money"]},
               {"id": "b", "name": "Fastest", "x": 570, "y": 300, "methods": ["price(order): Money"]}],
              [{"id": "ia", "from": "a", "to": "s", "kind": "implements"},
               {"id": "ib", "from": "b", "to": "s", "kind": "implements"}]))
    print(seq(["Subscriber", "Publisher"], [{"from": "Subscriber", "to": "Publisher", "label": "subscribe(s)"},
                                           {"from": "Publisher", "to": "Subscriber", "label": "onSubscribe(sub)", "kind": "reply"},
                                           {"from": "Subscriber", "to": "Publisher", "label": "request(2)"},
                                           {"from": "Publisher", "to": "Subscriber", "label": "onNext(a)", "kind": "async"}]))
