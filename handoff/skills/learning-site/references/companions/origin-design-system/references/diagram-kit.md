# The Origin diagram kit

`origin.js` gives you `window.Origin`. It makes SVG elements. It needs `origin.css` on the page (for the colours) and `characters.js` (for the people). There is no build step.

Load order:

```html
<link rel="stylesheet" href="origin.css">
<script src="origin-style.js"></script>   <!-- optional, in the head -->
...
<script src="characters.js"></script>
<script src="origin.js"></script>
```

## A figure on the page

```html
<figure class="o-fig">
  <span class="o-fig__n">Fig. 1</span>
  <h3 class="o-fig__t">Your app adds the prompt, then calls the model</h3>
  <div class="o-sheet" id="fig-1"></div>
  <figcaption><b>Read it left to right.</b> Only the current step has the accent colour.</figcaption>
</figure>
```

```js
var O = window.Origin;
function fig1(phone) {                       // phone is true when the sheet is under 560 px wide
  var W = phone ? 340 : 700, H = phone ? 176 : 190, y = 84, NOW = 2;   // 700 is the width of the text column
  var xs = phone ? [50, 170, 290] : [100, 350, 600];   // a mirror image about the centre line
  var words = ['ticket', 'prompt + ticket'];
  var kids = [
    O.character(xs[0], y + 38, 'customer', 1.15, { flat: true }),
    O.fBox(xs[1], y, phone ? 70 : 84, phone ? 48 : 56, 'sky', O.glyphs.code),
    O.fChip(xs[2], y),
    O.tag(xs[0], y + 62, 'Customer'), O.tag(xs[1], y + 62, 'Your app'), O.tag(xs[2], y + 62, 'LLM')
  ];
  var links = phone ? [[[78, y], [126, y]], [[214, y], [262, y]]]
                    : [[[140, y], [298, y]], [[402, y], [560, y]]];
  links.forEach(function (seg, i) {
    var n = i + 1, on = n === NOW, m = O.mid(seg, 0.5);
    kids.push(O.link(seg, 'call', !on), O.step(m[0], m[1], n, !on));
    if (!phone) kids.push(O.note(m[0], m[1] - 18, words[i], { anchor: 'middle', strong: on }));
  });
  return {
    svg: O.svg(W, H, 'A customer sends a ticket to your app. Your app adds the prompt and calls the LLM.', kids),
    legend: phone ? words.map(function (t, i) { return { n: i + 1, text: t, on: i + 1 === NOW }; }) : null
  };
}
O.mount(document.getElementById('fig-1'), fig1);
```

`mount` draws the figure, adds the legend under the sheet, and draws again when the sheet crosses 560 px. Call `O.redraw()` after a change of the diagram font, size or weight, because tags are measured in the diagram font. With the page controls: `OriginStyle.init({ button: styleButton, tocButton: tocButton })`, then `OriginStyle.ready.then(...)` before the first `mount`, and `OriginStyle.on(function (what) { if (what === 'font' || what === 'reset') O.redraw(); })`.

Units are SVG user units. The wide drawing is 700 wide: the width of the text column, so one unit is one CSS pixel and the figure ends where the text ends. The phone drawing is 340 to 360 wide.

## Symmetry

Make every drawing a mirror image about its vertical centre line, as far as the idea allows.

1. Name the centre first: `var C = W / 2`. Put the main object on `C`, or put a pair at `C - d` and `C + d`.
2. Write the second half from the first half: `B = W - A`. Do not type two numbers that must agree.
3. Give things with the same role the same size, the same height on the sheet, and the same gap.
4. Put a word that belongs to the whole drawing on `C` with `{ anchor: 'middle' }`.
5. When there is text on one side only, give the other side the same room, or move the text to the centre under the drawing.
6. In an isometric scene, put the centre object on `C` and use arms of the same length (`O.node(ox, oy, n, 0)`, `(-n, 0)`, `(0, n)`, `(0, -n)`).
7. Put step marks at mirror places: the middle of an arm, or one third from each end.

`O.balance(svg)` gives the free space on each side: `{ left, right, top, bottom }`. `O.mount` writes a warning to the browser console when left and right differ by more than 16. Fix every warning.

The accent is not a part of the symmetry. It still marks one thing only.

## Page and helpers

| Function | What it does |
|---|---|
| `mount(host, draw)` | Put a figure in a `.o-sheet`. `draw(phone)` returns `{ svg, legend }` or only an SVG element. |
| `redraw()` | Draw every mounted figure again. Labels read `--font-diagram`, `--dfs` (size, 1 is 100%) and `--dtw` (weight) from the page. |
| `PHONE` | 560. The sheet width under which `phone` is true. |
| `svg(w, h, title, kids)` | The root SVG. `title` becomes the `aria-label`: tell the whole story in words. `kids` is a list; `null` entries are skipped. |
| `el(tag, attrs, kids)`, `g(attrs, kids)` | Make any SVG element or a group. |
| `mat(name, n)` | A material tone as a CSS value. `name`: sky, mint, peach, lilac, butter, stone. `n`: 1 top (also the flat fill), 2 left, 3 right. |
| `cssVar(name, fallback)` | Read a token from the page. |
| `textW(text, font)` | The width of a text in px. |
| `INK`, `SW` | The outline colour and the outline weight (1.5). |

## Flat objects (plan view)

`(cx, cy)` is the centre.

| Function | Object |
|---|---|
| `fBox(cx, cy, w, h, material, glyph)` | A service or a worker. `glyph` is optional: `glyphs.code`, `glyphs.gear`, `glyphs.queue`. |
| `fCyl(cx, cy, w, h, material)` | A store. |
| `fDoc(cx, cy, material)` | Text: a prompt, a file. 30 × 38. |
| `fChip(cx, cy)` | The model. 40 × 40 plus pins. |
| `character(cx, cy, role, k, { flat: true })` | A person. Here `(cx, cy)` is the point under the feet. |

## Isometric objects (axon view)

The floor is a diamond grid. `node(ox, oy, u, v)` gives the pixel point of a grid node: `ox, oy` is the origin, `u` goes down-right, `v` goes up-right, each step is 14 px across and 7 px up or down. Put every object on a node. Links run along `u` or `v` only.

| Function | Object |
|---|---|
| `floor(w, h, ox, oy)` | The floor grid. Draw it first. |
| `box(cx, cy, a, h, material, glyph)` | A block. `a` is the half-size in grid steps (3 to 5), `h` is the height in px. `(cx, cy)` is the centre of the bottom face. |
| `cyl(cx, cy, r, h, material)` | A store. `r` and `h` in px. |
| `doc(cx, cy, material, sheets, a)` | A low stack of sheets. |
| `chip(cx, cy, a)` | The model as a dark tile. |
| `character(cx, cy, role, k, opts)` | A person on a small floor disc. `opts.face: 'left'` turns the person. |

## People

- Roles: `customer`, `engineer`, `agent`, `student`, `librarian`, `teacher`, `bot`, `person`.
- `k` is the size. `k = 1` is 64 px tall. Use 1.15 to 1.3 in a figure. The line weight does not grow with `k`.
- `badge(cx, cy, role, r)` is the head and shoulders in a circle of radius `r` (default 18). Use it where a full person would be under 56 px tall.
- At most three people in a figure.

## Links

| Function | What it does |
|---|---|
| `link(points, kind, quiet)` | `points` is a list of `[x, y]`. With 3 or more points the line is one smooth curve; the inner points pull it. `kind`: `'call'` solid, `'reply'` dashed, `'ref'` dotted with no arrowhead. `quiet` = not the current step. |
| `trim(p, q, a, b)` | The segment from `p` to `q`, shortened by `a` px at the start and `b` px at the end. Use it so that an arrow stops 7 to 8 px before the outline of an object. |
| `shift(segment, d)` | Move a segment sideways by `d` px. Use ±7 for an out-and-back pair. |
| `mid(segment, f)` | A point on a segment. `f` goes from 0 to 1, default 0.5. |

## Marks and labels

| Function | What it does |
|---|---|
| `tag(x, y, text, opts)` | A name tag. `opts.anchor`: `'middle'` (default), `'start'`, `'end'`. `opts.tone`: `'plain'`, `'accent'` (the one thing that changed), `'quiet'`, `'good'`, `'bad'`. Height 22. |
| `note(x, y, text, opts)` | Plain text on the sheet. `opts.anchor`, `opts.strong` (the current step), `opts.code` (a quoted line of code or of a prompt), `opts.caps` (a small heading). |

Every word in a figure uses one font, `--font-diagram`. There is no mono text in a figure.
| `step(x, y, n, quiet)` | A step mark, radius 10. Without `quiet` it has the accent colour: use that once per figure. |

## The order of work for one figure

1. Write the claim (the figure title) and the story (the `aria-label`).
2. Choose the kind with `references/choose-a-figure.md`: seven questions, the first "yes" decides. Flat unless something has a place.
3. Draw the wide form. Objects first, then links with `trim`, then step marks, then tags and notes.
4. Draw the phone form in the same function: same objects, same sizes, less space between them, no link words. Return the link words as `legend`.
5. Screenshot both in light and dark. Fix anything that touches or is cut.

Rules for the phone form: tags stay inside the drawing (anchor them `'start'` at x = 8 or `'end'` at x = W − 8 when they are near an edge). Flat figures can stack top to bottom. An isometric scene uses a smaller grid distance (about 10 nodes between linked objects instead of 16) and smaller blocks, and keeps the people at full size.

`assets/example-figures.js` has three full figures to copy from: a sequence, an anatomy and an isometric system.
