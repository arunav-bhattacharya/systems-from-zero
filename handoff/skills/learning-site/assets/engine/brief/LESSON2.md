# Redo a lesson in format 2

Each lesson is redone with the `lesson-writer` skill. The skill gives the method and the text rules. This
file says how the method fits this repository. The model is `content/lessons/conc-03.json` and its
generator `brief/gen/conc03.py`. Read the two files before you start.

This file replaces `brief/REWRITE.md` and `brief/VOICE.md` for a redone lesson. `brief/BRIEF.md` still
gives the lesson contract (the quiz "from" rule, the sources, the lab layout).

## Read first

1. The skill: load `lesson-writer` with the Skill tool. Read its `references/text.md`,
   `references/structure.md` and `references/figures.md`.
2. `brief/gen/conc03.py`, `content/lessons/conc-03.json` and `brief/gen/fig2.py` (the figure kit).
3. Your lesson, its generator in `brief/gen/`, its lab in `labs/<lab>/src/`, and the lessons before and
   after it in the track.
4. `content/videos/part*.json`: the section index of each video of your lesson. Keep that section at
   the same index, with the same subject.

## The rules of the owner, in this repository

1. **Measure first.** Run each demo, each lab test and each command of the lesson on this computer.
   Run a demo three times when its result changes between runs. The lesson gives the numbers of your
   runs and names the computer ("on the test Mac"). A number that you did not measure goes out of the
   lesson. A fact from documentation gets a link to its source.
2. **No key and no cost.** Each lab runs with the JDK and Gradle only. This course has no model call,
   so the "local model" rule of the skill means: no lab needs a network service or a key.
3. **Text rules.** `site/lessoncheck.py` is the check. It runs inside `site/validate.py`.
4. **The right figure for each part, or none.** The text decides the kind: see "Choose the figure". A `sim` counts as the
   figure of its part.
5. **No calendar.** No week, no day, no "the previous lesson". Name a lesson by its title or its
   subject ("the lesson on `synchronized`").
6. **Estimate the minutes:** read time of the parts at 130 words a minute, the minutes of each try
   box, 3 minutes for each lab step, 1 minute for each question, the drill, and each video. Round to 5.

## The record (what changes from format 1)

| Field | Format 2 |
|---|---|
| `format` | `2` |
| `opening`, `closing`, `aside` | Not used. The first part starts with the action or the answer. |
| `before` | New. 1 to 3 items: `{"id": <an earlier lesson>, "idea": <one sentence>}`. Not for the first lesson of the course. |
| `warmup` | The guess: a question about a real, measured result. Four choices. |
| `sections` | 4 to 8 parts, one concept each, 150 to 400 words of prose. Each ends with one `Next action: ...` line. |
| `sections[].figure` | `{title, lead, svg, phone, caption}` from `fig2.figure(...)`. The title is the claim. |
| `sections[].try` | One box for each part (one part can skip it). 3 or 4 steps. `expect` gives the measured result. |
| `analogy`, `in_your_world`, `mistake` | Required again: one picture and where it breaks; where the learner meets the idea in real work; the usual mistake and its fix. |
| `lab` | The task: 5 steps or fewer, up to 3 hints, one `done_when`. |
| `quiz` | 5 questions (the review deck and mixed practice use them). Four choices each; the right one is not the longest; one has `from`. |
| `compare`, `worked`, `drill`, `recap`, `terms`, `explain_back`, `deeper`, `sources` | Same fields as format 1, with the text rules of the skill. The recap has one sentence for each part (4 to 6). |

Give a code fence its file and its important line: ```` ```yaml web.yaml:6 ```` (`references/record.md` of the skill, "Code in the text").
Keep the lesson id and the title (they are in `content/course.json`). Keep each Java fence next to its
Kotlin twin, as the validator asks.

## Steps

1. Read and measure. Keep the real output in your scratch folder.
2. Plan the parts: for each part, the question of the learner, the answer, the figure (its claim, its kind and
   the reason, see "Choose the figure"), and the box to do. If an old section has two concepts, make two parts.
3. Write the generator again, over the old file and with its old name (`conc04.py` in some tracks,
   `exec-04.py` in others; one generator for each lesson), in the form of `brief/gen/conc03.py` (`ROOT` from
   `__file__`, code from the lab files with `jv()` and `kt()`), and run it.
4. Draw each figure with `fig2.py`: `bars(...)` for a chart, `sequence(...)`, `flow(...)` and `compare(...)` for
   these kinds, `Svg` cards and lines for an anatomy or a map, `iso(...)` for a system. Each figure has a wide drawing (700 units) and a
   phone drawing (340 units), with one accent on the thing that the text talks about. The kit stops
   on a text that is out of the frame or on a second text.
5. Check, and fix each line:

       python3 site/validate.py content/lessons/<id>.json
       NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs <id> <scratch folder>

   Then look at the two PNG files (light and dark) with the Read tool.
6. If you changed lab or demo code, run the Gradle checks of `brief/outlines/_common.md` for the
   lesson: the solution tests pass, the stubs fail as the lab steps say, the demos run.
7. Write `brief/retrofit/<id>.md` in the form of the conc-03 entry of `brief/RETROFIT.md`: what
   changed, what you measured, what you did not test. Also list each spoken line of the lesson's
   Manim video (`videos/captions/`, `content/videos/part*.json`) that gives a number or a fact that
   the new lesson no longer gives. Do not edit `brief/RETROFIT.md`; the coordinator joins the files.

## The look: the Origin design system

The pages and the figures follow the Origin design system (the skill `origin-design-system`). The
stylesheet `site/style.css` holds its tokens. A writer does not change the look, and keeps these rules
in each figure:

- **One hue, one role.** `sky` is your code, `mint` is a worker or the good path, `peach` is input,
  `lilac` is stored data, `butter` is cache and memory, `stone` is ground or a neutral thing.
- **One accent.** `acc` (marigold) is on exactly one thing: the thing that the text talks about.
- **One font.** Each word in a figure is set in the diagram font (Playpen Sans at 350 by default), also quoted code. A label is 13.5 units and a
  small text is 12.6 units, and the wide drawing is shown at 95% of its size, so make no text smaller.
- **Lines.** `ln` (solid) is a call, `ln-r` (dashed) is a reply, `ln-b` (dotted) is "belongs to".
  No line has two heads. No line runs under or over a card, and no arrowhead touches a card.
- **Symmetry.** Put the main object on the centre line, and give pairs the same distance from it.
- **Dark theme.** An object keeps its light tint, so a text on a tint stays dark and a text on the
  sheet turns light. `site/figtint.js` marks the texts on a tint for you. It reads the rects before a
  text in drawing order, so draw a card before the text that sits on it (`Svg.card` does this).
- **The title is a claim**, and the page shows it above the sheet with the number of the figure.
- **Labels can grow.** The reader can set the labels to 115% and pick another font in the Style menu.
  The page does not draw a figure again, so leave 15% spare room next to each long label.

`node site/figshot.cjs <id>` draws each figure with these styles, light and dark. Look at both pictures.

## Choose the figure

Do this before you draw. Do not start with a kind of drawing in mind: start with the text of the part. The full method,
with signal words, tie rules and examples, is `references/choose-a-figure.md` of the skill `origin-design-system`. Read it.

1. **Does the text need a figure?** It does when it has relations: things that talk, parts of a whole, an order, a
   difference, numbers to compare. One fact is a sentence. Four or more items with the same properties are a table. Code
   is a code block. A part with no relations has no figure: write the reason in the key `no_figure` of the part.
2. **Write the claim** in one sentence. It is the title of the figure. No claim, no figure.
3. **Mark the text:** the things, the actions between them, the numbers.
4. **Ask these questions in this order. The first "yes" gives the kind.**

| # | Question | Kind | View |
|---|---|---|---|
| 1 | Must the reader compare numbers (three or more)? | Chart: sorted bars, a line for a change over time | flat |
| 2 | Is it one piece of text or data and its parts? | Anatomy | flat |
| 3 | Is it the same thing in two versions (before and after, wrong and right)? | Compare: two equal panels | flat |
| 4 | Do two to four parties talk in turns, and does the order matter? | Sequence | flat |
| 5 | Does one thing go through stages, or change state? | Flow | flat |
| 6 | Do the things have a place (inside, between, a layer, a trip through a system)? | System | isometric |
| 7 | Is it about how terms relate? | Map; a table is often better | flat |

5. **Check the limits:** 7 objects, 3 people, 5 steps, 4 parties, 4 words in a label, 1 accent. Over a limit, split it.
6. **Write the choice down** in `brief/retrofit/<id>.md`, in a table "Figures" with one line for each part: the claim, the
   kind, and the reason with the number of the question. A part with no figure has a line too, with the reason.

**A grid of words is not a figure.** Cards in rows and columns with a header are a table: write a Markdown table, and
`no_figure`. A compare draws the same object two times, and the drawing shows what is different: a path that stops at
another place, a layer that is inside or outside, an arrow that goes to one object or to two. The compares of
`brief/gen/pat05.py` and `brief/gen/pat06.py` are models. Test: take the words away. If nothing is left to see, it is a
table.

Two threads that take turns on one value are a sequence, also when they are two clerks in the analogy. An analogy is not
a reason for an isometric scene. A lesson has an isometric scene in its parts only when question 6 is the first "yes" for
that part, so a lesson can have none. The stage at the top of the page is always isometric: the owner asked for it, and
it gives the full lesson in steps with the picture of the analogy.

## Isometric scenes

A concept with things that have a place is an isometric scene: a queue between threads, a pool, the regions of
a heap, a cache next to a store. Numbers, steps in time and code stay flat. The pilot is part 1 of exec-02.
Draw one only when "Choose the figure" gives the kind "System".

1. Write the scene in `brief/gen/iso/<id>.js`: one function for each scene, `figures.<name> = function (phone) {...}`.
   `O` is the diagram kit of Origin (`site/kit/origin.js`), with the objects of `site/kit/things.js`. Its guide is
   `references/diagram-kit.md` of the skill `origin-design-system`. Copy the form of `brief/gen/iso/pat-05.js`.
2. Draw it: `NODE_PATH=~/.cache/explainer-video/node_modules node site/isofig.cjs <id> <scratch folder>`. It writes
   `brief/gen/iso/<id>.json` and two pictures, light and dark. Look at both.
3. In the generator: `s = iso("<id>", "<name>")`, then `figure(title, lead, s["svg"], s["phone"], caption, legend=s["legend"])`.

Rules of a scene:

- The wide drawing is 700 units and the phone drawing is 340 units. The scene fills its sheet.
- The main object is on the centre line. The arms have one length. Node `(u, v)` mirrors node `(-v, -u)`.
- An arrow stops 8 px before a block: trim `a / 2 * 15.65 + 8`. A tall block hides the floor behind it, so on that
  side the trim is `a * 15.65 + 8`.
- An upper object has its tag above it, and a lower object has its tag below it. No tag is on a link.
- One step mark has the accent. In the wide drawing each mark has its words. In the phone drawing the words are
  the `legend`.
- The page does not draw a scene again, so leave 15% spare room next to each long label.

### Objects from real life

A scene shows the picture of the `analogy` of the lesson ("Picture it"). A cook at a stove is a worker thread. A rail
of order tickets is the queue. A closed door with a red sign is the rejection. A plain block (`O.box`) is the last choice.

- The objects are in `site/kit/things.js`: `O.things.<name>(cx, cy, opts)`. The table at the top of that file gives
  each size and each option. `build/origin/things-light.png` shows each object.
- `opts.s` is the size. Use 1 in the wide drawing and 0.75 to 0.85 in the phone drawing.
- `opts.flip` gives the mirror image. A mirror pair of a scene is one object and its flip.
- `opts.m` is the material. Keep one hue for one role in all figures of the lesson.
- `O.things.trim(name, side, opts)` gives the px to cut from an arrow. The side is `'+u'`, `'-u'`, `'+v'` or `'-v'`.
  A back side (`'-u'`, `'+v'`) cuts more, because the object hides the floor behind it.
- A person is `O.things.person(cx, cy, role, k, opts)`, not `O.character`: its colours pass `site/validate.py`.
  Put the person one step behind an object: a person behind a stove is a cook, behind a counter a clerk.
  `hat: 'cook'` adds the hat, and `m: 'mint'` makes the clothes mint. Use three people at most.
- A tag names the thing and its meaning: "Rail for 2 orders: work queue". On a phone it is shorter: "Rail of 2: queue".
- Give the two tags of a mirror pair almost the same length. If not, `figshot.cjs` reports `OFFCENTRE`.

The layout decides if the links read well. `figshot.cjs` does not see a link that ends on empty floor, so look.

- Put a tall object (`door`, `board`, `rail`, `cabinet`, `lockers`) at the back, on the centre line. Put the people
  and the low objects in front of it, as a mirror pair. Then each link reaches the tall object from the front.
- Each link ends 8 to 14 px from the outline of its object, at both ends, in the wide and in the phone drawing.
- In the phone drawing each link shows 36 units of line or more outside its step mark. No arrowhead touches a mark.
  If there is no room, move the objects, make them smaller, or leave the link out and let the legend say it.
- The accent is on a thing of the scene: the tag of an object, or one step mark. No tag is without an object.
- Each word in a note names a thing that the scene shows.
- `brief/gen/iso/pat-05.js` and `io-05.js` are models of this layout.

| Object | It stands for | Material |
|---|---|---|
| `person` with `hat: 'cook'`, `stove`, `oven` | a worker thread at its work | mint |
| `person`, `counter`, `register`, `phone` | your code, a caller, a blocking call | sky, stone |
| `rail`, `ticket`, `board` with `kind: 'slips'` | a queue, one task, the tasks that wait | lilac, peach |
| `door`, `sign`, `gate` | a rejection, a limit, a `volatile` flag, permits | stone, red or green sign |
| `padlock`, `hook` | a lock, the key of a monitor, the tokens of a semaphore | butter |
| `book`, `board`, `cabinet`, `lockers`, `tray` | shared data, the heap, a map with bins, a buffer | lilac, butter, stone |
| `bench`, `table` | the wait set, a place where work waits | stone |
| `bell`, `clock` | `notify`, a timer, a schedule | butter, stone |
| `belt`, `loaf`, `parcel`, `dish`, `bin`, `car` | a stream, an item, a message, a result, a dropped item, a carrier | stone, peach, sky |

## The stage: the lesson in steps, at the top of the page

The stage is one isometric scene with controls, and it tells one story. It is the first thing under the head of the lesson, before
"Before you start". It gives the full lesson in steps: one step for each part. The learner goes through the steps
with previous, next, replay and play, or with the keys left, right and space. Each step has a link to its part.
The pilot is conc-03: `brief/gen/conc03_stage.py`. Copy its form.

The stage is the optional key `stage` of the record. A lesson with no `stage` has no stage, and nothing else changes.
The engine is in `site/stage/`: `bundle.js`, `library.js`, `iso.css` and `things-jvm*.js` are copies from the shared store `iso-objects`,
and `player.js` reads the data. Do not change the copies: get the newest ones with `iso.py pull site/stage`.
A stage can have a voice: see "The narration of a stage".

### The stage is one story

The owner asked for this form: each lesson diagram tells one story, and the story carries the full idea of the page. A
list of six summaries is not a story. The test: read only the captions, from the first to the last. A person who did not
read the page can say what went wrong, why, what fixed it, and where the fix stops.

Plan the story before you draw. Write these seven lines first, and put them in the docstring of the stage file:

| Line | The question | conc-03 |
|---|---|---|
| The place | Where are you, and what do you want? One place from real life, and the learner is in it ("your shop") | Your shop, on its busiest day |
| The people | Who acts? One or two people with short names, the same from the start to the end | Anna and Ben, two cashiers |
| The stake | What goes wrong that a person cares about? | The total of the evening is too low, and nobody tells you |
| The search | What do you watch to find the cause? | One sale, from near |
| The first fix | Which fix looks correct and fails? | One pen, for one visit |
| The turn | What do you change, and why does it work? | The pen stays for the full sale |
| The return | The first scene again: what is different now, and what does the learner look for in their own code? | The next evening, the total is correct. Who holds the pen in your code? |

- One chapter for each part, in the order of the parts. The story bends to the parts, not the parts to the story. If a
  part has no place in the story, look for a better story. Do not drop the part.
- Each chapter starts from the place where the chapter before it ended, and it changes one thing in the scene.
- The last sentence of a chapter opens the next one: a question, a decision, a new problem. Not "Next, we look at".
- Each chapter connects the picture to the code one time: "In the code, the pen is a lock."
- The first chapter has the stake. The last chapter goes back to the first scene, and then to the code of the learner.
- A lesson about a tool or a syntax also has a story: a person wants something, the plain way fails, the tool helps.
- The story is made up, and the facts are not. Each number and each result is in the lesson text. Do not give a person
  a result that no run gave.

### The shape of `stage`

Write the data in a file next to the generator (`brief/gen/<id>_stage.py`, with `STAGE = {...}`) and add
`L["stage"] = STAGE` in the generator before it writes the record.

```python
STAGE = {
    "labels": ["Which code?", "What occurs?", "What can go wrong?"],   # the 3 questions of the fact chips
    "alt": "An isometric floor with two cashiers and one paper tally.",  # for a screen reader
    "legend": [["a write", "req"], ["a read", "back"]],                # the dots that move: [words, packet kind]
    "view": {"wide": [-350, -176, 700, 354], "phone": [-170, -218, 340, 368]},   # [x, y, width, height]
    "slots": {"top": {"wide": [0, -154], "phone": [0, -196]}},         # the places of the notes
    "things": {
        "tally": {"kind": "Tally", "at": [-4, 4], "phone": [-7, 7], "name": "Paper tally", "tag": "over"},
        "a": {"kind": "Person", "at": [-4, -7], "phone": [-7, -1], "name": "Cashier A", "opts": {"face": "right"}},
    },
    "links": {"at": ["a", "tally", {"heads": "both"}]},                # [from, to, options]
    "steps": [
        {"part": 0,                                                    # the index of the part in `sections`
         "title": "Two cashiers add to one tally, and the total is too low",
         "chips": ["`count++` on two threads", "Each thread adds 1,000,000", "395,729 lost, with no error"],
         "callout": ["next", "Rule", "Make the code correct first."],   # optional, on one or two steps
         "show": ["tally", "a"],                                       # the things of this step
         "set": {"tally": {"total": "41"}},                            # options of a thing for this step
         "beats": [
             {"say": "Each cashier adds 1,000,000 sales, so the tally must show 2,000,000.",   # the caption
              "voice": "Each cashier adds one million sales, so the tally must show two million.",   # for the voice
              "mark": ["tally"],                                       # the thing that the sentence is about
              "move": [["at", "req", 0], ["at", "back", 900, "back"]], # [link, packet kind, delay in ms, "back"]
              "notes": [["top", "the tally is the shared counter", "sand"]]},   # [slot, words, tone]
         ]},
    ],
}
```

- A place is `[u, v]`: cells along the two axes from the middle of the floor. One cell is 14 units to the side.
  Node `(u, v)` mirrors node `(-v, -u)`. Two things with a link have the same `u` or the same `v`.
- `phone` is the place in the phone drawing. `None` leaves the thing out of the phone drawing.
- `"tag": "over"` puts the name above the thing. Use it for the upper object.
- A beat is one or two sentences of the step. A step has 1 to 5 beats. `say` is the caption. `voice` is the same
  text as the voice says it, and only when that is different. A beat can also have `add` and `remove`
  (things), `set`, `links` (`{"id": "off"}`, or `solid`, `dashed`, `hide`) and `dim`.
- With audio, a packet starts `delay` ms after the start of its beat. Read the length of each beat in
  `content/stage/<id>/voice.json` (`d`, in seconds) and keep each move inside its beat.
- A slot shows the notes of the last beat that wrote to it. Put two notes at most in one slot. A note has 44
  characters at most.
- The tones of a note are `plain`, `sand` (a name from the analogy), `mint` (correct) and `danger` (wrong).
- The packet kinds are in `STAGE_PACKETS` of `site/validate.py`. Give one kind one meaning in the full stage.

### The objects

Use an object from real life, from the `analogy` of the lesson. `site/stage/library.js` has the catalog at its end
(`D.library`): each name, its options and its meaning in the first course. In this course the objects stand for these:

| Object | In this course |
|---|---|
| `Person` | a thread, or a person who uses the program (a cashier, a cook, a clerk) |
| `Tally` | one shared variable: a counter, a balance, a list of records (`total` shows its value, 5 characters at most) |
| `Pen` | a lock: one pen in a holder (`state`: `in` or `out`) |
| `Till` | the own work of one thread, next to its person |
| `Conveyor` | a queue between threads, a pipeline |
| `Ledger` | a log, a journal, a file that only grows |
| `Gate` | a check before an action, a barrier (`state`: `closed` or `open`) |
| `Bucket` | a number of permits: a semaphore, a rate limit |
| `Trays` | the buckets of a hash table, partitions |
| `Shelf` | stored objects: the heap, a cache |
| `Stack` | layers, where each layer uses the layer below |
| `Table`, `Cylinder` | a table of a database, a database |
| `Server`, `Device` | a machine or a JVM process, a client |
| `Container` | a jar, an image, a package |
| `Form`, `Receipt` | a class file or a schema, a result with its parts |
| `Stopwatch`, `Hourglass` | a measured time, a wait |
| `Gauge`, `Scales`, `Coins` | a value against a limit, a comparison, a cost |
| `Dice` | a result that changes from run to run |
| `Signpost`, `Funnel` | a dispatcher, many in and few out |
| `Vault`, `Key` | secrets, a permit or a token |
| `Lens` | a close look: a profiler, a debugger |
| `Cabinet` | the heap, or data that all threads share (`open`: the drawer, 1 to 3) |
| `Adder` | a core: an adding machine that a thread needs to do work |
| `MailDesk` | a thread at its work; `note` is the interrupt flag (a short word) |
| `LetterTray`, `PostBox` | tasks that come in (`letters`: 0 to 3), a result that goes out |
| `AlarmClock` | `sleep` and a timer (`ringing`: true) |
| `GlassVault` | shared data with a monitor; a thread with no key can still read it (`key`: `in` or `out`) |
| `Bell` | `notify` and `notifyAll` (`ringing`: true) |
| `Bench` | the wait set (`sit`: a list of `cook` and `waiter`, 4 at most) |
| `Chef` | a consumer thread with no station, next to a `Waiter` |
| `Cook` | a worker thread at its station (`station`: `stove`, `board`, `none`; `state`: `idle`, `work`; `order`: 2 characters at most; `note`: an interrupt; `scarf`: a temporary thread) |
| `Rail` | the work queue of a pool (`orders`, `slots`: 0 to 6, `closed`: no new task) |
| `Waiter` | the code that sends tasks; `manager`: the code that opens and closes the pool; `customer`: the code that waits for a result |
| `Bin` | work or a message that a program drops (`ticket`: 2 characters at most) |
| `Oven` | a slow service or a connection pool (`dishes`: 0 to 10, `count`: a number on the display, `limit`: a bulkhead) |
| `OrderScreen` | a `Future` and its state (`ticket`, `word`: 9 characters at most, `tone`) |
| `Hob` | the coroutines of one thread: a hob with 6 places (`pots`: a list of `boil`, `still`, `burnt`), with the timer that resumes them (`timer`: `set` or `ring`) |
| `RecipeBook` | a suspend function and its continuation: the bookmark (`mark`: the number of the next step) |
| `Telephone` | a call to a library or a slow service, and its callback (`state`: `down`, `ring`, `up`) |
| `Stall` | a slow service that does its own work during the wait (`answer`, `closed`: the call fails) |
| `DinnerTable` | a scope that ends when each child is done (`plates`: 4 at most, `empty`, `full`, `cover`), or the mark of a cancel (`note`: 5 characters at most; then put the name below the table) |
| `Trolley` | a node of the job tree that waits for its children (`dishes`: 3 at most, `off`: cancelled) |
| `Burner` | one coroutine, a child in the job tree (`state`: `on`, `off`, `burnt`, `done`) |
| `BakeTray` | one child of a scope with a result of its own (`what`: `cookies`, `scones`, `muffins`, `cake`; `state`: `baking`, `baked`, `burnt`, `stopped`) |
| `House` | work outside the job tree: `GlobalScope` (`smoke`: it still works) |
| `HelperRow` | the threads of a dispatcher (`place`: `boards` is Default, `bench` is IO; `people`: 3 of `chop`, `wait`, `idle`; `limit`: 3 characters at most) |
| `FrontDoor` | the place where a slow answer comes in (`open`, `parcel`) |
| `NotedDish` | a coroutine and its context (`note`: 5 characters at most) |
| `LentilTable` | a loop with no pause, which hears a cancel only at a check (`sack`: `full`, `half`, `empty`; `stones`: 0 to 5) |
| `Block` | a plain block: the last choice |

If the analogy needs an object that is not there, look in the store first (`iso.py find`). If none fits, add it to `site/stage/things-a.js`:
a function that draws it, an outline in `G`, and an entry in the catalog. Then add a row to this table.

### Rules of a stage

- One step for each part, in the order of the parts. `part` is the index of the part.
- The title of a step is a claim, not a topic: "Each cashier reads 41 and writes 42, so one sale is gone".
  It is not the title of the part. It has 64 characters at most.
- One scene for the full stage. The things stay in their places. A step shows, marks and moves them.
- That which moves is that which the part teaches. A read moves from the store to the thread. A write moves back.
- Each number in the stage is a number of the lesson text. The stage adds no new fact.
- Each step has the same three questions (`labels`) and three short answers (`chips`). The third answer is the risk.
- One or two steps have a callout with the rule. Not each step.
- Mark one thing in a beat, or the two things of a mirror pair.
- The main object is on the centre line. The wide drawing is 700 units and the phone drawing is 340 units.
- The words follow the text rules of the lesson. `site/validate.py` reads them.

### The narration of a stage

A stage can have a voice. The voice says the text of each step, and the caption marks the sentence that the voice
says now with the accent colour as its fill (`--accent`, and `--on-accent` for the text). The thing that the sentence
is about has the same accent in the drawing. The reader sets the voice on with the voice button (or the key V). The voice is off until the reader
sets it on, and a stage with no audio has no voice button. The pilot is conc-03.

**Write the text for the ear.** The order of the ideas comes from the book voice (`brief/VOICE.md`, the skill
`venkat-voice`). Each sentence obeys ASD-STE100 (the skill `asd-ste100`). If the two do not agree on a sentence,
STE100 gives the words, and the book voice gives the order and the choice of the ideas.

The order of the ideas:

1. Start from the scene, with the stake: "It is the busiest day of your shop. Anna and Ben sell, and they share one paper
   tally."
2. Show the plain way fail before the fix. Say the result that we expect, then the result that we get.
3. Give the picture first and the name after it. "That is a lost update" comes after the two cashiers wrote 42.
4. Keep one story for the full stage. The same people, the same tally, the same pen.
5. Give a short rule one time, after the step earned it.
6. Say the limit of the fix: "A transfer changes two accounts, so it needs a lock."
7. End a step with a bridge that the story gives: "So the next morning, you buy one pen." End the last step in the first
   scene, and then in the code of the learner.
8. One dry line in a stage is sufficient, and not in the sentence with the key fact.

The sentences:

- 20 words or fewer, the active voice, one idea. No contraction, no "should", no dash. Do not name the style.
- A beat is one or two sentences, and a step has 1 to 5 beats. The picture of a beat shows that which its sentences say.
- A step is 65 to 90 words for the voice. That is 28 to 40 seconds with the pauses. `stagevoice.py` takes 90 words at
  most in one step.
- `say` is the caption: numbers as digits, code in backticks. `voice` is the same text as the voice says it. Write
  `voice` only when it is different from `say`. It has the same number of sentences, no digit and no code.
- A number: in words ("forty-one"). The voice says a long number as a round number with "about" or "almost"
  ("about one point six million"), and the caption keeps the exact number (1,604,271).
- Code: say it as a person says it, and keep one form in the full course. `count++` is "count plus plus",
  `putIfAbsent` is "put if absent", `AtomicInteger` is "atomic integer", `p7` is "P seven", ms is "milliseconds".
- Each fact and each number is in the lesson text.

Three examples from conc-03, a weak line and the better line:

| Weak | Better | Why |
|---|---|---|
| "A lost update occurs when two threads read one value and each thread writes a new value." | "Anna reads 41. Before Anna writes, Ben also reads 41." Two beats later: "That is a lost update." | The weak line starts with the name. The better line shows the thing, and gives the name after it. |
| "The three steps are now one atomic step. Next, we measure the time." | "The evening comes again, and the tally shows 2,000,000 in each run." | The weak line announces a topic. The better line continues the story, and the result answers the first scene. |
| "Each thread adds 1 to the counter 1,000,000 times, and one run got 1,604,271, not 2,000,000." | "Each cashier adds 1,000,000 sales, so the tally must show 2,000,000." Then: "You look at the tally, and it shows 1,604,271." | The weak line gives the result in one move. The better line says that which we expect, and then the program fails. |

**Make the audio.** `python3 site/stagevoice.py <id>` makes one MP3 for each step in `content/stage/<id>/`, and
`voice.json` with the time of each sentence. The voice is the clone Algieba of the skill `my-clone-voices` (Qwen3-TTS
on MLX, on the Mac of the owner; no service, no key). The tool voices one full step in one take, hears the take
with a speech-to-text model, cuts it into its sentences, puts the pauses of a lecture between them, and sets the
loudness to -16 LUFS. A second run voices only the steps with new text. `site/build.py` copies the MP3 files to
`web/stage/<id>/` and gives the times to the page. Commit the MP3 files and `voice.json`. Use no other voice.

**Check the narration.**

1. `python3 site/validate.py content/lessons/<id>.json`: the rules of text for a voice (no digit, no code, 20 words),
   the audio says the script of the record, and each step is 12 to 42 seconds.
2. `python3 site/stagevoice.py <id> --check` hears each MP3 with two speech-to-text models and lists each word that
   is different from the script. A listener makes errors of its own ("lock" as "lot"). So a difference counts when
   the two listeners agree on it. It must print `0 differences`. If the two agree on a word, change the sentence
   so that the word is at the end of the sentence or has a different word after it, and make the audio again.
3. Listen to each file one time. A tool does not hear a wrong tone or a cut word end.
4. On the page: set the voice on, press play, and make sure that the mark in the caption moves with the voice.

### Checks of a stage

1. `python3 site/validate.py content/lessons/<id>.json` checks the shape, the objects, the numbers and the words.
2. `NODE_PATH=~/.cache/explainer-video/node_modules node site/stageshot.cjs <id> <scratch folder>` draws each step and
   each beat, wide and phone, light and dark. It must print `0 problems`. It does not build the site.
3. Read only the captions, from the first to the last, as one text. It is one story: the seven lines are there, no
   chapter starts again from zero, and the last one goes back to the first scene.
4. Look at the two sheets. No label is cut. No label is on a link or on a label. The scene is balanced about its
   centre line. The marked thing is clear in each beat. Each object and each label is clear in the dark sheet.

## Other writers work at the same time

Up to five writers use this checkout and this computer together.

- Touch only the files of your lessons: `brief/gen/<id>.py`, `content/lessons/<id>.json`,
  `brief/retrofit/<id>.md`, and the lab folders of your lessons (`labs/<lab>/src/*/.../lNN/`).
- A Gradle run can wait for a lock of another writer. Wait, or run it again. Do not stop a Gradle
  daemon, and do not delete a `build` or `.gradle` folder.
- A time that you measure includes the load of the other writers. Run a timed demo three times, give
  the range, and say in the lesson that the times change with the load of the computer. Do not
  build a claim on a small difference between two times.
- Keep scratch files in your own folder under the scratchpad that your task names.

## Do not

- Do not run `site/build.py`, and do not run a git command. The coordinator builds, commits and deploys.
- Do not edit `site/`, `brief/gen/fig2.py`, a lesson of another writer, or a file in `web/` or `videos/`.
  If the kit lacks something, put a helper in your generator and say so in your report.
- Do not copy a number from the old lesson. Measure it again or remove it.

## Report (under 250 words)

For each lesson: the parts and their figure titles, the measured facts that changed from the old
lesson, the minutes estimate, the validator result, lab code changes with test results, and what you
did not test.
