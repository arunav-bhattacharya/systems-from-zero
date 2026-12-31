# Build the pictures

The voice comes first: `python3 $CV DIR voice time`. After that, `words.json` knows when each word is said, and the pictures wait for words, not for seconds. If you change a sentence later, run `voice time` again; only the changed step gets a new take. A step that moved to another place keeps its take, because `takes` finds it by its words.

## A step

`scenes.js` has one function for each step. It returns the drawing for all its sentences; each part says when it is there.

```js
S[3] = function () {
  var s = part(k.dev('chat', 300, 214) + label(0, 214, 'Chat app', null, { left: 366 }), { on: 1, now: [1], wait: '@chat' });
  s += part(arrow('M400,214 H788', [800, 214], NAVY), { on: 2, off: 5, now: ['2@reach'], cls: 'draw', wait: '@reach' });
  return { s: s, dy: 20, go: { 2: function (moving) { k.fly('slip', moving, [[0, [0, 0], 1], [900, [380, 0], 1]]); } } };
};
```

| Option of `part` | Meaning |
|---|---|
| `on`, `off` | The sentence at which it comes in, and the sentence at which it is gone. `off: '3@word'`: it goes in sentence 3, at that word |
| `wait` | When in that sentence: `'@model'` (just before the word), `'@model+300'`, `'@model#2'` (the second one), or ms |
| `now` | The sentences with the highlight: `[1, '3@number']`. In those sentences the other parts rest at 56% of their colour |
| `cls` | `keep`: it does not rest. `draw`: its line draws itself. `plain`: no small move at the start. `code`: for code lines |

- A trigger has only the letters a to z and the digits: for "café" take another word of the sentence.
- A word is written in small letters with no signs: `Nina's` is `@ninas`, `JSON-RPC` is `@json` and `@rpc`. A word that is not in the sentence stops the step with an error, and that is good: `check` shows it.
- `go[n]` runs at sentence n for a walk or a flight: `k.fly(id, moving, keys)`, `k.morph(id, moving, keys)` (with scale), `k.pulse(id, moving, times)` for the model. Always pass `moving` on: at `false` the drawing must stand at its end, or the stills are wrong. `go[0]` sets the start.
- A time from a word for a walk: `k.when(2, '@reach')`. Its third value is a lead: it makes the time **earlier**. To be later, write `k.when(2, '@reach', 0) + 500`. The times in one `k.fly` must not go down; use `Math.max`.
- A person who walks is one part with one id and `cls: 'keep'`. In the next sentences, set it again with one key: `k.fly('p3', false, [[0, end, 1]])`.
- Hand-written times are for a voice of 176 words a minute; the kit makes them shorter for a faster voice.

## The kit (`k = KIT`)

| Function | Draws |
|---|---|
| `label(cx, cy, text, to, o)` | A name card, with a thin line to the point `to`. `o.left`, `o.right`: fix that edge. `o.icon`: chat, model, data, code, serve |
| `bubble(cx, y, text, tailX)` | Words that a person says |
| `arrow(path, tip, colour, {a, dash, w, k})` | A line and its head. The path ends 12 before the tip. `a`: angle of the head (90 is down, 180 is left, -90 is up), `dash`: a dashed line, `w`: width, `k`: size of the head. No line goes through a label: end it before the label, or put a box in the paper colour behind a pale label |
| `halo(x, y, rx, ry)` | The soft light under a 3D object. It shows only with the highlight, so give one to each object that the voice names |
| `paper(x, y, w, h, title, colour)`, `row(x, y, w, name, value, o)`, `hi(x, y, w)` | A sheet with a coloured top edge, one row, and the highlight bar of a row |
| `REAL.win() .asked(t) .reply(t) .panel() .bill(name, fact)`, `net(id)` | The chat app, the model behind it, a system with one fact |
| `head(x, y, w, icon, title, fill)`, `bub(x, y, w, text, fill)` | The top of a window, a chat message |
| `dev(kind, x, y, scale)` | A small app or system: chat, mail, bill, bank, cal, serve, phone |
| `code(x, y, w, title, lines, o)` | A code or output panel. A line is `[html, now-list]`; colours `k.tok.s .k .d .n`; one character is 13.8 units wide |
| `table(x, y, w, xs, heads, rows, o)`, `bars(x, y, w, rows, max)` | A table that fills with the voice, and bars on one scale |
| `win(x, y, w, h, title, icon, fill)`, `input(x, y, w, text)` | An empty window of an app, and its field for a message |
| `msg(x, y, lines, {right, fill})` | A chat message with some lines. It gives `{s, x, w, h}`; `right` is the right edge for a question of the user |
| `words(x, y, list, {gap, pad})` | Word or token cards in one row: a list of `{s, x, w, cx}`, one `part` for each |
| `slot(x, y, w, text)` | The dashed place where the next card comes |
| `share(x, y, w, h, [[name, share, colour]])` | One bar that is divided, for chances that add up to 1 |
| `cloud(cx, cy, w, h, hx, hy)` | A cloud of thought with two small bubbles to the head at (hx, hy) |
| `page(x, y, scale, colour)`, `note(x, y, text, anchor)` | A small page of text, and a small grey note ("Example chances") |
| `solid(drawing, options, halo)` | A 3D object that stands in front of another one. Use it in place of `part`, or the object behind shines through while this one fades in |
| `tw(text)` | The width of a text. Size each box from it, never from a guess |
| `slip`, `ticket`, `tick`, `cross`, `xmark`, `ask`, `yes` | Small signs, and a question with two buttons |
| `draw(name, x, y, scale, o)` | A 3D object; (x, y) is the middle of its floor |

**The helpers for the opening scene: `k.studio`** (`engine/js/studio.js`): the light, a person near the viewer, a glass object, solid cards, speech, a stamp, the name of the topic, the promise, and `move`, which moves, turns and fades a thing in depth. `references/opening.md` explains them. (`k.hook` in `hook.js` is the flat version before it; it stays only for the films that still use it.) A step that returns `bare: 1` has no title and no step counter.

**A 3D diagram in a step with other things** (example: `S[6]` to `S[8]` of `example/opening/diagrams.js`). `v = k.studio`: a scene `v.scene(html, {on, wait}, id, [2600, '40% 30%'])` (a flat camera, its middle over the object), in it `v.glass(id, w, h, '', {d: 74, r: 22, e: 7})` (d depth, e thickness of the edge; its pose is straight, `{x, y, rx: -14, ry: 0}`, and the scene has the camera over its middle: `[2600, P.x + 'px 30%']`) and `v.solid(id, name or v.icon('doc', 30, '#4B3A78'), w, h, 'sky', {d: 46, fs: 24})`. The place of a block in the tray: `v.on(P, {x, y, z})`, P = the pose of the tray. Then `v.move(id, moving, v.drop(pose, ms))`, `v.slide(pose, ms)`, `v.fall(from, to, ms)`; for blue to clay two blocks and `v.tint`. `rest(n)` sets every block for the end of sentence n, and each entry of `go` calls it first, also the ones without a motion. Keep it light: 20 to 40 layers for the glass, a layer each 4 units for a solid block, no thing larger than it shows.

Traps of these diagrams, each one seen in a film:
- A thing in the same plane as the front of a block flickers in single frames. Put it 1.5 units in front, all of it as one plane.
- Glass that fades hides the blocks in it. Let it come and go by its size (`s: .001`), not by its opacity. The browser draws a 3D thing flat while its opacity is under 1. So `move`, `drop` and `slide` keep the fade of a solid block to 120 ms (in at the start of its way, out at the end). With your own `animate` on a block, do the same or use the size.
- When a block moves forward, everything that lies on it moves with it.
- `t.sway` works only in step 1. A camera that moves all the time makes a film three times slower and tells nothing.

**The material: `skin.js`.** It runs one time over the finished drawing and changes only colours, corners and shadows, never a place or a size. A new helper that draws a real product or an icon of its own puts it in `<g class="own">`, so that the skin leaves it alone. `k.grad(hex)` gives the soft gradient of a colour, `k.tile(name, x, y)` an icon, `k.disc(x, y, colour, path)` a sign in a filled circle.

**The helpers for developer scenes: `k.work`** (`engine/js/work.js`). Each one is a finished part with its own highlight: `var W = k.work; s += W.card(x, y, w, ['line'], { on: 1, wait: '@word', now: [1] })`.

| Function | Draws |
|---|---|
| `win(x, y, w, h, title, icon, o)`, `paper(...)`, `row(x, y, w, a, b, o)` | A window with a sign or a logo, a sheet, a row in it |
| `term(x, y, w, h, title, o)`, `cmd(x, y, w, html, o, bad)` | The terminal and one line in it (see "Terminals") |
| `typ(id, x, y, w, html, o, at, ms)` | A command that is typed, only with `"terminal": "zsh"` (see "Terminals") |
| `ide(x, y, w, h, title, o, note)`, `src(x, y, w, n, html, o, kind)` | The dark editor and one line with its number; kind marks a new or a removed line |
| `chip(x, y, w, html, o)` | One command on the page, as a dark strip |
| `phone(x, y, w, o, {h, name, input})`, `chat(x, y, w, [{me: 1, t: 'words', o}, ...], {at, gap})` | An iPhone and the messages in it. A small `h` shows only the upper part, open at the bottom. `name` is the app, `input` the line at the bottom |
| `issue(x, y, w, h, title, number, o, {repo, state, by})`, `comment(x, y, w, who, rows, o)`, `pr(x, y, w, h, title, number, o)`, `approved(x, y, text, o)` | The issue page of GitHub, one comment in it, a pull request, its green line |
| `claude(x, y, w, h, o, {cwd})`, then `you`, `did`, `out`, `says`, `ask` for the lines | The screen of Claude Code: what the person asks, what it did, the output, its answer, its question |
| `cells(x, y, [[name, cells, colour, '4k', o], ...], o)` | The picture of `/context`: small squares with a legend |
| `card(x, y, w, rows, o, colour)`, `block(...)` | A card with some lines, a coloured block with a name |
| `who(name, x, y, z, o, f, tag)`, `laptop(x, y, w, o, inner)`, `tool(kind, x, y, s)` | A person of the cast, a laptop, a small picture of a tool |
| `ar(path, tip, o, colour, f)`, `ok`, `no`, `tag`, `txt`, `note` | An arrow, a tick, a cross, a label, plain text, a small note |

**Known things: `engine/js/known.js`.** One tile for each kind of thing. `k.known.names` lists them; the rules are in `references/style.md`.

| Function | Draws |
|---|---|
| `k.known(name, x, y, size, {state, c})` | The tile alone, (x, y) is its middle. `state`: `'dead'` clay, `'new'` green |
| `win(..., 'api')`, `block(..., 'restart')`, `k.label(..., { icon: 'cluster' })` | The same names work as the sign of a window, a block, a label |
| `k.duoI(name, x, y, w, head, line, o, f, o2)` | The card with two lines and its tile at the left. It stops with the width that it needs when `w` is too small. `name` can be `'whale'` |
| `k.crate(x, y, w, h, text, {sign, sub, state, fs})` | A container: ribs, corner blocks, a name plate. `sign`: `'whale'` or a name of the set |
| `k.rack(w, h, state, name)` | The front of a server with an open bay, its corner at 0, 0 |
| `st.tile3(id, name, size, {d, text, state})`, `st.crate3(id, text, w, h, {d, state, fs})`, `st.rack3(id, w, h, {d, name, state})` | The same three with a body, for a scene with depth. `st.move`, `st.drop` move them; `id + 'r'` of a server is its blue rim for `st.glow` |
| `k.known.sign(name, x, y, size, colour)` | The sign alone, for the panel of the opening, which is drawn in ink |
| `k.known.add(name, label, colour, svg)` | One more kind, from `parts.js` or a shared file. `svg`: white lines or shapes on a grid of 24 with the middle at 0, 0, for example a sign of Lucide |

A thing that changes its state (blue Pod to clay, to green): `st.swap(id, id2, moving, pose, at)`. The new one comes over the old one, and only then the old one goes. Two fades at the same moment make the thing pale for two frames.

A server that dies: lay `st.rack3(id + 'x', w, h, { state: 'dead' })` two units in front of the good one and let only this front come in. A Pod in a server: `st.on(pose of the server, { x, y, z: 28 })`.

**The camera and moving things: `engine/js/camera.js`.** `k.cam`, `k.pose`, `k.ring`, `k.see`, `k.fade`, `k.dot`, `k.along`; the top of the file explains each one, and `example/big-picture.js` is a full picture with its views. The `check` stage says "outside the frame" for a picture that is larger than the screen while the camera is near: that is right when it is clipped.

`k.logo(name, x, y, size)` draws a product logo, and a window takes the same name as its sign.

The last four rows are in `engine/js/real.js`. Use a real screen when the viewer knows it from his work: he said that chats "would look good on an iphone half or full", an issue "can look like Github style" and the terminal "can look like Claude code style". In one step use one or two of them, not all.

`python3 $CV DIR objects` makes a sheet of all 3D objects with their names. Look at it before you draw something new.

## Terminals

With `"terminal": "zsh"` in `cv.json` or `story.json`, each terminal of the film looks like oh-my-zsh (`references/style.md`, "Values"). `cv.py DIR new` sets the key. Without it the film keeps the old green text. `CV_TERMINAL=zsh` or `homebrew` changes it for one try. The code is in `engine/js/term.js`; `engine/zshcolor.py` finds the parts of a command.

1. **Write `commands.txt`** in the folder of the film: each command, with an empty line between two commands, without `$ `. A long command has a `\` at the end of a line, and the same line breaks as in the scene:

```text
docker ps

docker tag bookshop:1.1 \
    localhost:5001/bookshop:1.1
```

`build` finds the colours. No second tool is necessary. It stops and names each command that a scene draws and the file does not have. A line after a `\` that you draw with `cmd` and that is different from the file stops nothing: it stays without colours, so look at it. The file is part of the fingerprint of `record`.

2. **Draw it** in the scene:

```js
S[8] = function () {
  k.dir = 'bookshop';      // the folder in the prompt. Set it at the start of each step with a terminal
  var s = t.term(96, 262, 600, 374, 'Terminal', { on: 5 });
  s += t.typ('tyb', 108, 328, 576, '$ docker build -t bookshop:1.0 .', { on: 5, now: ['5@build'], wait: 0 }, k.when(5, '@command', 0) + 60, 48);
  s += t.cmd(108, 362, 576, 'naming to docker.io/library/bookshop:1.0', { on: 5, wait: '@image' });
  return k.typed({ s: s, dy: 0, go: go }, 10);      // 10 = the number of sentences of this step
};
```

- A command begins with `$ `, and the engine draws the prompt in its place. Output has no `$ `. A second line of a command has its spaces and no `$ `.
- The prompt is longer than `$ `: 4 letters and the name of the folder, 12 units each. If the line does not fit, break it with a `\`, in the scene and in `commands.txt`. Do not make the letters smaller.
- Write `&`, `<` and `>` as `&amp;`, `&lt;` and `&gt;` in the scene, and as plain signs in `commands.txt`. Give a command no colours of its own.
- `chip` shows the arrow alone, because the strip has no room for a folder. Make it one letter wider than before.
- **The opening:** `T.cmd` and the dark window with the title "Terminal" or "Log" get the same prompt, colours and field; Claude Code (`T.cc`, `T.you`, `T.did`) keeps its lines. This window is narrow (about 23 letters): set `k.dir` to a short name, or to `''` for the arrow alone, before the call of `k.scr`.
- A command on a white label or in the bar of a window keeps its text, also its `$ `. The engine does not change it, because `$ ` can also be a price and `signs.txt` finds a label by its words. Write a new label without `$ `.

**A typed command.** `t.typ(id, x, y, w, html, o, at, ms)`: `id` is a name that no other line has, `at` is the start in ms in its sentence (`o.on`), `ms` is the time for one letter. The step gives its drawing through `k.typed(drawing, number of its sentences)`, or nothing is typed. A command with two lines is two calls; the second one starts when the first one is ready.

- Only at a few good places, where the voice introduces an important command: about four in a film of 13 minutes. "Don't do it everywhere" (27 December 2026).
- 42 to 48 ms for a letter, one to two seconds for a line. "Not too fast, do it in a way so that it is easy on human eyes to follow it."
- The typing goes on while the voice speaks, and it ends before the voice speaks about the result. The film does not get longer or slower for it: "Don't make the animation slow because of this." If `time` asks for a pause because of a typed line, start it earlier or type another line.
- One cursor at a time.
- `motion 8,20,24,4` shows the typing without a render.

## Signs

After the pictures are drawn, write `signs.txt` in the folder of the film: red on each problem, green on each cure, blue on each thing that is explained, each at its word. The list and its rules: `references/signs.md`.

## A new object

The drawings here are a copy of the shared store (plugin iso-objects). First look at the sheet of objects (`assets/objects.jpg`), then search the store: `iso.py find <words>`. Get the newest drawings with `iso.py pull --video <engine/js>`. In the store a drawing has another name when its name was taken (`Trolley` is `LuggageTrolley` there); `iso.py show` says where it is drawn. All objects have one look, so each one fits. If none fits, the skill iso-objects tells how to draw a new one that does: its `references/look.md`, `drawing.md` and `people.md` have the rules, the ready shapes and an example.

- Put it into `engine/js/objects-<place>.js` as `PRO.K.Name = function (x, y, o) {...}` if another video can use it, or into `parts.js` of the video if not.
- Build it from the ready shapes in `PRO` and never from loose polygons: `box(x, y, u0, u1, v0, v1, z0, z1, colours)`, `cyl`, `roof`, `hip`, `awning`, `wheel`, `well` (an open inside), `run` (a profile that is pulled along: a van, a sofa), `shell` (a room), `onU`, `onV` (a flat drawing on a wall), `shadow`, `T` (the colours, three tones each), `W` (white), `OAK`. u goes right and down, v goes right and up, z goes up. `PRO.room(x, y, U, V, H, tone, backWall, leftWall, rug)` makes a floor with two walls (the clinic, the lab), and `PRO.plant` a plant.
- Draw from the back to the front. A person is 78 units high, a desk 30.
- See one object alone and large: load it in a small page, or put it into step 1 for one `look`.
- `draw('Figure', x, y, s, o)`: `pose` stand, carry, phone, walk, type, hold (a ball near the head), raise (one hand up) or throw; `shorts` gives sports clothes; `flip` looks left; `sit`; `coat`, `steth`, `badge`, `long` (hair); `top`, `topD`, `pants`, `skin`, `hair`; `slip: 1` puts a paper in the hand.
- `Figure` has more for a cast: `cut` (short, crop, curly, afro, bob, long, pony, bun, bald), `wears` (jumper, shirt, hoodie, blazer, cardigan, tee, dress), `tie`, `shoes`, `beard`, `glasses` (1 or 'sun'), `mood` (gentle, happy, sad, wow), `child: 1`, `hat` with `hatC`.
- A lit room gets `k.under(x, y, U, V, scale)` as its halo, a person or a small thing `k.halo(x, y, rx, ry)`.
- The places that exist, one file for each (the comment at the top of the file has the names and options): `clinic` (also lab, van, houses), `home`, `kitchen`, `hardware` (a tap, a store), `market` (supermarket), `shop` (party shop, warehouse, parcel), `shoes` (shoe shop, stockroom, shoe box), `party` (living room, washing machine), `cafe`, `tea` (tea shop, cash book), `hotel` (lobby, counter, binder), `school`, `sport` (gym), `club` (pool, member book), `town` (city tour, museum), `garage` (workshop, car, service desk), `law` (office of a lawyer, phone desk, bank letter, horse with cart), `build` (an empty new flat, an inspector, a wall), `plans` (office of an architect, house plans, city office), `trip` (school yard, bus, a child with a backpack), `post` (hall of a block of flats, sorting belt, van, courier, house), `print` (home printer, copy shop), `archive` (racks, boxes, hotel office), `notes` (a box of notes), `cook` (a cook at a counter, cold store, cream, soup), `cake` (cake shop, oven, cakes, timer), `wash` (car wash), `salon` (hair salon), `bath` (a renovation: painters, bathroom wall, pipe, tiles), `bank` (in-tray, payment form, bank), `ward` (hospital room, room of the ward doctor, crutches, stairs), `eye` (optician, bus stop), `van` (shuttle van with eight seats), `casefile` (law office, a folder with tabs), `living` (living room by day).
- A worker in a story (a nurse, a mechanic) has no name, and does not look like a person of the cast.
- A place that many videos show (for example the chat window with the person at the left and the model behind it) goes into a shared file too, `places.js`, with the key `shared`. Then each video gives only the words.
- A site with a cast keeps the looks of its people in one file, `cast.js` (`KIT.CAST.Tom`), with the key `shared` in `cv.json` (`references/setup.md`). Draw a person of the cast only with `Object.assign({ pose: 'phone' }, k.CAST.Tom)`, so that each person looks the same in each video.
- After the video, give new objects back: put the file `objects-<place>.js` into `plugin/objects/video/` of the store, add its line in `plugin/objects/things-video.js`, run `iso.py check <Name>`, look at the picture, then `iso.py sync`. The comment line above a function says what it is, so write it as "a cold store with shelves of food". To get the newest drawings here: `iso.py pull --video engine/js`.

## Look, then check

1. `look 3` after each step that you draw. It also works before the voice is there: the word times are then an estimate, so draw while the voice records. Do the last `look all` with the real times.
   Open the result each time. Open `look.png` and ask: is the thing that the voice names the navy one? Is a label on top of something? Does the step open empty? Would he call it childish or crowded?
2. `signs`, then `slides`: every slide with its sentence. Ask for each one: does the picture show what this sentence says, at this word? `references/check.md` has the seven points.
3. `check empty scan`. `empty` must name no card, or one card under 8 seconds. `check` must say `no error`, `0 too late` and `no overlap, nothing small, nothing at the edge`. If it says `look at …`, a label lies half on the thick base of a room and half on the page, which looks like a mistake: move it below the base, or fully onto the floor. It may stay only with a pointer line and when no other place is free. `scan` must say `nothing found` in each line.
4. The fresh checker, then `record`. No render before it.
5. `render`, then `frames`: look at the frames of the real video, because stills do not show a wrong moment.
6. `listen`: no missing sentence, pauses of 0.7 seconds or more. It lists each word that it hears in another way. A number or a name that is only written in another way is fine; a real other word means a cut in the wrong place.

### The tools of the check (`engine/check/`)

| Stage | What it does |
|---|---|
| `slides [N,N]` | Every slide with its sentence, on the clock of the film, five in a row; three pictures for each sentence of the everyday story |
| `signs` | Checks `signs.txt`, writes `parts-cues.js`, one picture for each sign |
| `read [open]` | The film as text: what comes, lights up and moves in each sentence; `open` = sentences with nothing to see, a long still time, or a problem with nothing red |
| `panel` | The opening from its panel to its end in 16 pictures, and texts of the panel that lie on each other |
| `scan` | `tilt` (things that lean, large yellow areas), `clash` (signs on letters, frames around nothing), `stray` (signs at a wrong place), `letters` (dark words on red and green labels), `panel`, `cross` (the title on the moving panel, a red line beside the title), `fonts` (words in another font, commands that are not in the code font), `tight` (texts at a line or an edge), `fall` (blocks over a title), `words` (course numbers, numbers with two meanings) |
| `record` | Closes the check. With `records` in `cv.json` there is no render without it |
| `python3 engine/check/site.py STORIES` | What a program can measure of the owner's wishes in all films of a site, one line for each point |
| `python3 engine/blink.py FILM.mp4` | Things that vanish for some frames in the finished film |

One film uses some browsers. Two films at a time, and start what takes longer than two minutes in the background.

**A change of some steps only.** `render 2,8` films these steps again and takes the other parts from the folder `part/`. If this folder is gone (another computer made the film, or it was tidied up), `keep 3,4,15` takes the steps that did NOT change out of the finished film first, with nothing compressed again: each step begins with its own key frame. `keep` stops when the film was not made from this timeline. Then compare some frames of the steps that did not change with the old film: they must be the same.

## Traps

- **A red block on the cure.** What is taken out on purpose is green or grey, not red.
- **A rejected or fallen block that leans.** It comes to rest straight. This fault stood in every fourth film.
- **A frame that comes before its label.** The sign waits for a word at which the label is already there.
- **Bars without a scale.** A bar of 55% must fill 55% of its track, not all of it. Give `bars` the full scale as `max`. If one bar is too long for the frame, cut it: draw a break in the bar and write "This bar is cut" on it.
- **A label that goes away while its object stays.** Use two parts, one with `off`, one with `on` at the same sentence and word.
- **The right half stays empty.** If a step has a place at the left only, put what the person thinks, compares or gets at the right.
- **Late objects.** If a highlight comes while an object fades in, the browser starts the fade again with its full delay. The kit handles this, and `fade` in `check` measures it. Do not write your own `transition-delay`.
- **A walk that is longer than its sentence.** `time` measures each one and adds a pause. If it asks for more than 0.8 seconds, make the walk shorter.
- **One id in two steps.** All steps are in one page, so an id must be there only once.
- **The highlight rests all other parts.** A window that must stay clear needs `cls: 'keep'`.
- **The words changed, the pictures not.** After `voice time` run `check`: each `@word` that is gone shows as an error.
- **Work folder.** The takes, the clips and the parts are in the work folder of `cv.json`. Keep `voice/`; you can build everything else again.
- **A changed value.** It is two parts: the old text with `off`, the new text with `on` at the same word. Never draw text over text, also not with a box between. The kit lets the new text wait until the old text is gone; `check` looks at the still moments only, so look at the frames of a change yourself.
- **Cards that touch.** `check` reports them. A pile on purpose is fine: give each card the class `sheet pile`.
- **A sentence that runs into the next one.** A short last word ("... is a point too.") sticks to the next sentence, and the cut splits a word. End a sentence with a clear noun or verb. The engine counts an unclear cut as a bad take: change the words, then run `voice` again.
- **Captions.** They use curly quotes and the words of the story, not the spoken form of a number.
- **An old picture.** More than 12 stills go into `look-1.png`, `look-2.png` and so on, and the old `look.png` stays there. Open the files that the command names.
- **Plain text turns white.** Text after a `.card` in a part that is `now` gets the white of the highlight. Put it into a part of its own with `cls: 'keep'`.
- **One frame is missing in `look.png`.** The scene of that step has an error. Run `look` for this step alone and read the message.
- **An object blinks in the film.** It is missing for 1 to 18 frames, on some computers only, and no still shows it. The cause: Chrome gives the picture before it painted a new layer. `render.mjs` has three cures (it waits for the layers, each object keeps its layer, it takes each moving frame two times), so do not make them shorter to save time. After a render run `blink.py`.
- **The film is larger than the host allows.** Cut it into pieces for the upload, do not compress it more (`limit_mb` in `references/setup.md`). He asked for text and diagrams that are "clear and crisp in the final render": 1080p gets soft in full screen on a Retina display, so the film is made in 1440p (`VE_SCALE`, 2) and compressed one time, lightly (crf 19). The colour label of the file is part of the quality: the matrix of HD video with the label sRGB gives the colours of the page in Chrome and in Safari; each other label shifts them in one of the two.
