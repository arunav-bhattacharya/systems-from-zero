"""Figure kit for format 2 lessons (see brief/LESSON2.md).

A figure answers one question that its part asks. Its title is the claim. It has two drawings:
wide (700 units, the width of the text column) and phone (340 units). Both show the same objects.

Rules that this kit keeps for you:
- one accent: the kit refuses a drawing where the accent is on more or fewer than one thing;
- no text out of the frame and no two texts on top of each other (the kit estimates each text box
  and raises an error, so fix the layout, then run `node site/figshot.cjs <lesson id>` and look);
- no inline colour: only classes (site/style.css, ".fig2 svg ...").

Hue roles: sky = your code, mint = a worker or the good path, peach = input, lilac = stored data,
butter = cache and memory, stone = ground or a neutral thing. "acc" marks the one thing in speech.

The look is the Origin design system (brief/LESSON2.md, "The look"): each text is set in Inter, an
object has a tint and a 1.5 px ink outline, and a plain card is a flat name label. In the dark theme
an object keeps its light tint; site/figtint.js marks each text that sits on a tint, from the order
of the rects and the texts, so draw a card before its text.

The kind of a figure comes from its text: see "Choose the figure" in brief/LESSON2.md. The kit has bars (chart),
sequence, flow and compare. Draw an anatomy or a map with Svg, and a system with iso().

    from fig2 import Svg, bars, sequence, flow, compare, figure
    f = figure("The claim", "What the reader sees, with the unit.", wide_svg, phone_svg, "Where the numbers come from.")
"""
import html

CHAR = {"lbl": 7.5, "cap": 6.9, "code": 7.6, "sm": 6.6}   # estimated width of one character, in units


def tw(s, cls="lbl"):
    """Estimated width of a text, with 15% spare room."""
    k = CHAR["code"] if "code" in cls else CHAR["sm"] if "sm" in cls else CHAR["cap"] if "cap" in cls else CHAR["lbl"]
    return len(s) * k * 1.15


class Svg:
    def __init__(self, w, h, label):
        assert w in (700, 340), "a wide drawing is 700 units and a phone drawing is 340 units"
        self.w, self.h, self.label, self.out, self.texts, self.acc = w, h, label, [], [], 0

    # ---- shapes
    def rect(self, x, y, w, h, cls="card", rx=6):
        assert 0 <= x and x + w <= self.w and 0 <= y and y + h <= self.h, f"rect out of the frame: {x},{y},{w},{h}"
        self.acc += "acc" in cls.split()
        self.out.append(f'<rect class="{cls}" x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="{rx:g}"/>')
        return self

    def text(self, x, y, s, cls="lbl", anchor="middle"):
        """y is the baseline. anchor: start, middle or end."""
        w = tw(s, cls)
        x0 = x - w / 2 if anchor == "middle" else x - w if anchor == "end" else x
        box = (x0, y - 11, x0 + w, y + 4, s)
        assert x0 >= 2 and x0 + w <= self.w - 2, f"text out of the frame ({x0:.0f}..{x0 + w:.0f} of {self.w}): {s!r}"
        assert 12 <= y <= self.h - 4, f"text too near the top or the bottom: {s!r}"
        for b in self.texts:
            if box[0] < b[2] + 3 and b[0] < box[2] + 3 and box[1] < b[3] and b[1] < box[3]:
                raise AssertionError(f"two texts overlap: {s!r} and {b[4]!r}")
        self.texts.append(box)
        a = "" if anchor == "start" else f' text-anchor="{anchor}"'
        self.out.append(f'<text class="{cls}" x="{x:g}" y="{y:g}"{a}>{html.escape(s)}</text>')
        return self

    def card(self, x, y, w, h, s, hue="", cls="lbl", sub=None):
        """A flat label card with its text in the centre. hue: sky, mint, ..., or acc."""
        need = max(tw(s, cls), tw(sub, "cap sm") if sub else 0) + 14
        assert w >= need, f"card too narrow for {s!r}: {w} < {need:.0f}"
        self.rect(x, y, w, h, ("card " + hue).strip())
        on = " on-acc" if hue == "acc" else ""
        if sub:
            self.text(x + w / 2, y + h / 2 - 2, s, cls + on)
            self.text(x + w / 2, y + h / 2 + 14, sub, "cap sm" + on)
        else:
            self.text(x + w / 2, y + h / 2 + 4.5, s, cls + on)
        return self

    def line(self, x1, y1, x2, y2, cls="ln", head=False):
        """ln = a call (solid), ln-r = a reply (dashed), ln-b = belongs to (dotted), axis = a thin rule."""
        self.out.append(f'<line class="{cls}" x1="{x1:g}" y1="{y1:g}" x2="{x2:g}" y2="{y2:g}"/>')
        if head:
            import math
            a = math.atan2(y2 - y1, x2 - x1)
            p = lambda d, t: (x2 - d * math.cos(a) + t * math.sin(a), y2 - d * math.sin(a) - t * math.cos(a))
            (ax, ay), (bx, by) = p(8, 3.6), p(8, -3.6)
            self.out.append(f'<path class="ah" d="M{x2:g} {y2:g}L{ax:.1f} {ay:.1f}L{bx:.1f} {by:.1f}Z"/>')
        return self

    def svg(self):
        assert self.acc == 1, f"the accent is on {self.acc} things; it marks exactly one"
        return (f'<svg viewBox="0 0 {self.w} {self.h}" role="img" aria-label="{html.escape(self.label, quote=True)}">'
                + "".join(self.out) + "</svg>")


def bars(rows, top, label, accent, wide=True, ref=None):
    """Horizontal bars on one scale. rows: (name, value, value as text, hue). top: the value of a full bar.
    accent: the index of the row that the text talks about. ref: (value, text) draws a dashed mark, for
    example the expected total. Each bar has the length of its number. The values are in a column at the
    right edge, so a mark never crosses a number."""
    n = len(rows)
    assert n <= 6, "six bars at most"
    valw = max(tw(r[2], "lbl num") for r in rows)
    if wide:
        left = 10 + max(tw(r[0]) for r in rows) + 6
        span = 700 - left - valw - 22
        row, top_y = 34, (30 if ref else 12)
        s = Svg(700, top_y + n * row + 8, label)
        if ref:
            xr = left + span * ref[0] / top
            s.line(xr, 22, xr, top_y + n * row, "ln-r")
            s.text(min(xr, 700 - tw(ref[1], "cap") / 2 - 4), 14, ref[1], "cap mute")
        s.line(left, top_y, left, top_y + n * row, "axis")
        for i, (name, val, txt, hue) in enumerate(rows):
            y = top_y + i * row + 5
            s.text(10, y + 16, name, "lbl", "start")
            s.rect(left, y, max(2, span * val / top), 24, "bar " + ("acc" if i == accent else hue), rx=3)
            s.text(690, y + 16, txt, "lbl num", "end")
        return s.svg()
    span = 340 - 20 - valw - 12
    row, top_y = 46, (26 if ref else 6)
    s = Svg(340, top_y + n * row + 4, label)
    if ref:
        xr = 10 + span * ref[0] / top
        s.line(xr, 20, xr, top_y + n * row - 6, "ln-r")
        s.text(max(tw(ref[1], "cap sm") / 2 + 4, min(xr, 340 - tw(ref[1], "cap sm") / 2 - 4)), 13, ref[1], "cap sm mute")
    for i, (name, val, txt, hue) in enumerate(rows):
        y = top_y + i * row
        s.text(10, y + 15, name, "lbl", "start")
        s.rect(10, y + 20, max(2, span * val / top), 18, "bar " + ("acc" if i == accent else hue), rx=3)
        s.text(330, y + 34, txt, "lbl num", "end")
    return s.svg()


def _pick(t, wide):
    """A text of the kit is one string, or a pair: the wide text and the phone text."""
    return t if isinstance(t, str) else t[0 if wide else 1]


def sequence(label, parties, rows, wide=True):
    """Two to four parties that talk in turns, from the top to the bottom.
    parties: (name, hue). rows, with the index of each party:
      ("call", i, j, text)    a solid arrow from party i to party j, with its words above it
      ("reply", i, j, text)   a dashed arrow: an answer, or a value that comes back
      ("note", i, text, hue)  a card on the line of party i: what it does or has. A fifth item is a second line of text.
    Put "*" after the kind ("call*", "reply*") or give the hue "acc" to a note for the one accent. Each text can be a
    pair (wide, phone). The line of a party stops at each text, so no line goes through a word."""
    n, W = len(parties), 700 if wide else 340
    assert 2 <= n <= 4, "two to four parties; for more, join two or draw a system"
    cw = W / n - (24 if wide else 7)
    X = [W * (i + 0.5) / n for i in range(n)]
    mid = lambda x, w: max(w / 2 + 4, min(x, W - w / 2 - 4))
    y, items, gaps = 52.0, [], []                         # gaps: the boxes that a line of a party goes around
    for kind, *r in rows:
        if kind == "note":
            i, t, hue, sub = r[0], _pick(r[1], wide), r[2], _pick(r[3], wide) if len(r) > 3 else None
            w, h = max(tw(t), tw(sub, "cap sm") if sub else 0) + 18, 46 if sub else 30
            x = mid(X[i], w)
            items.append(lambda s, a=(x - w / 2, y + 8, w, h, t, hue), sub=sub: s.card(*a, sub=sub))
            gaps.append((x - w / 2, y + 8, x + w / 2, y + 8 + h))
            y += h + 14
            continue
        acc, (i, j, t) = kind.endswith("*"), r
        t, way = _pick(t, wide), 1 if X[j] > X[i] else -1
        w = tw(t, "lbl" if acc else "cap") + (18 if acc else 0)
        x = mid((X[i] + X[j]) / 2, w)
        if acc:
            items.append(lambda s, a=(x - w / 2, y + 6, w, 28, t, "acc"): s.card(*a))
        else:
            items.append(lambda s, a=(x, y + 19, t, "cap"): s.text(*a))
        ly = y + (42 if acc else 27)
        gaps.append((x - w / 2 - 2, y + 5, x + w / 2 + 2, ly - 2))
        items.append(lambda s, a=(X[i] + 3 * way, ly, X[j] - 4 * way, ly, "ln-r" if kind.startswith("reply") else "ln", True): s.line(*a))
        y = ly + 5
    s = Svg(W, round(y + 12), label)
    for x in X:
        top = 46
        for a, b in sorted((g[1], g[3]) for g in gaps if g[0] < x < g[2]):
            if a > top:
                s.line(x, top, x, a, "axis")
            top = max(top, b)
        s.line(x, top, x, y + 8, "axis")
    for (name, hue), x in zip(parties, X):
        s.card(x - cw / 2, 8, cw, 38, _pick(name, wide), hue, "lbl" if wide or n < 3 else "lbl sm")
    for draw in items:
        draw(s)
    return s.svg()


def flow(label, steps, wide=True):
    """One thing that goes through three to five stages. steps: (text, second line or None, hue). Each text can be a pair
    (wide, phone). Left to right in the wide drawing, top to bottom on the phone."""
    n = len(steps)
    assert 2 <= n <= 5, "five stages at most"
    if wide:
        s, w = Svg(700, 72, label), (680 - 34 * (n - 1)) / n
        for i, (t, sub, hue) in enumerate(steps):
            x = 10 + i * (w + 34)
            s.card(x, 8, w, 56, _pick(t, True), hue, sub=sub and _pick(sub, True))
            if i:
                s.line(x - 30, 36, x - 6, 36, "ln", True)
        return s.svg()
    s = Svg(340, n * 78 - 14, label)
    for i, (t, sub, hue) in enumerate(steps):
        y = 4 + i * 78
        s.card(10, y, 320, 52, _pick(t, False), hue, sub=sub and _pick(sub, False))
        if i:
            s.line(170, y - 22, 170, y - 5, "ln", True)
    return s.svg()


def compare(label, h, a, b, wide=True):
    """The same thing in two versions: two panels of one size, side by side (wide) or one above the other (phone).
    a, b: (name of the version, draw). draw(s, x, y) draws the version in a box of 320 by h units with its top left
    corner at (x, y). Draw the same objects at the same places in the two panels. The accent is in one panel only: on the
    part that is different."""
    s = Svg(700, h + 40, label) if wide else Svg(340, 2 * h + 84, label)
    for k, (name, draw) in enumerate((a, b)):
        x, y = (10 + 360 * k, 0) if wide else (10, (h + 44) * k)
        s.text(x + 160, y + 18, name, "lbl")
        draw(s, x, y + 32)
    if wide:
        s.line(350, 8, 350, h + 32, "axis")
    else:
        s.line(10, h + 38, 330, h + 38, "axis")
    return s.svg()


def figure(title, lead, wide, phone, caption, legend=None):
    """title = the claim. lead = what the reader sees, with the unit. caption = the source of the numbers, or the limit.
    legend = for an isometric scene: the words of the numbered links, shown under the phone drawing."""
    assert title and lead and caption
    f = {"title": title, "lead": lead, "svg": wide, "phone": phone, "caption": caption}
    if legend:
        f["legend"] = legend
    return f


def iso(lesson, name):
    """An isometric scene of a lesson. Write it in brief/gen/iso/<lesson>.js with the diagram kit of Origin, then run
    `node site/isofig.cjs <lesson>`: it draws the scene in a browser and writes brief/gen/iso/<lesson>.json.
    Use: s = iso("exec-02", "rules"); figure(title, lead, s["svg"], s["phone"], caption, legend=s["legend"])"""
    import json, pathlib
    return json.loads((pathlib.Path(__file__).parent / "iso" / f"{lesson}.json").read_text())[name]
