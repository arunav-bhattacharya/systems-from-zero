# Redo a lesson in format 2

Each lesson is redone with the `lesson-writer` skill. The skill gives the method and the text rules. This
file says how the method fits this repository. The pilot of this course is `content/lessons/txn-07.json` and
its generator `brief/gen/txn07.py`. Read the two files before you start. The full model of the form (with a
stage) is lesson conc-03 of JVM Workbench (`~/workspace/claude-code/jvm-workbench`: `content/lessons/conc-03.json`,
`brief/gen/conc03.py`, `brief/gen/conc03_stage.py`), where the engine of this site comes from.

This file replaces `brief/REWRITE_PLAN.md` and `brief/VOICE.md` for a redone lesson. `brief/BRIEF.md` still
gives the lesson contract (the quiz "from" rule, the sources, the lab layout).

## Read first

1. The skill: load `lesson-writer` with the Skill tool. Read its `references/text.md`,
   `references/structure.md` and `references/figures.md`.
2. `brief/gen/txn07.py`, `content/lessons/txn-07.json` and `brief/gen/fig2.py` (the figure kit).
3. Your lesson, its lab in `labs/<module>/src/`, and the lessons before and after it in the track.
4. `content/videos.json`: the section index of each video of your lesson. Keep that section at the same index,
   with the same subject. The narrated Manim videos stay as they are (`videos/`): do not edit them.

## The labs of this course

- The labs are **Kotlin only** (and SQL, shell and config files where the subject needs them). There is no Java
  twin: write no `alt`, no Java fence and no `solo` mark. Only a track or a lesson marked `"pairs"` in
  `content/course.json` shows Java and Kotlin side by side, and today none is.
- One Gradle project: `labs/`. Each module is one toolchain: `sim` (plain-Kotlin simulations), `net`, `os`, `sql`,
  `nosql`, `internals`, `redis`, `flow` (encodings, gRPC, Temporal), `kafka`, `bigdata`. A track names its usual
  module (`"lab"` in `content/course.json`), and a lesson uses the module whose tools it needs: the module is the
  second folder of `lab.files` (`labs/<module>/...`).
- The code of lesson `<track>-<NN>` is in package `sfz.<track>.l<NN>` of its module, in each source folder:
  `src/main` (the exercise), `src/test` (the tests), `src/demo` (the Try-it programs), `src/solution` (the answers,
  same names). Kotlin code is under `kotlin/`, SQL and other files under `resources/`.
- The commands (from `labs/`):

      ./gradlew :<module>:test --tests 'sfz.<track>.l<NN>.*'           # the lab, against the learner's code
      ./gradlew :<module>:solutionTest --tests 'sfz.<track>.l<NN>.*'   # the same tests against the answers
      ./gradlew :<module>:demo -Pmain=sfz.<track>.l<NN>.demo.<Main>    # one Try-it program

  `lab.run` is the first line, exactly. `site/validate.py` checks the module, the package folders and `lab.run`.
- A lab that needs a real database or broker starts it with Testcontainers. `lab.needs` lists what the learner must
  have: `Docker`, `the lab box` (`docker compose -f env/labbox.yml run --rm box`, for Linux tools) or `JDK 21`
  (the Spark labs).

## The rules of the owner, in this repository

1. **Measure first.** Run each demo, each lab test and each command of the lesson on this computer.
   Run a demo three times when its result changes between runs. The lesson gives the numbers of your
   runs and names the computer ("on the test Mac"). A number that you did not measure goes out of the
   lesson. A fact from documentation gets a link to its source. A fact that you cannot run stays only with a source
   that you read now: "Not measured. Source: ...".
2. **No key and no cost.** Each lab runs with the JDK, Gradle and Docker only. No lab needs a cloud service, an
   account or a key.
3. **Text rules.** `site/lessoncheck.py` is the check. It runs inside `site/validate.py` for each format 2 lesson.
4. **The right figure for each part, or none.** The text decides the kind: see "Choose the figure". A `sim` or a
   `stepper` counts as the figure of its part.
5. **No calendar.** No week, no day, no "the previous lesson". Name a lesson by its title or its
   subject ("the lesson on MVCC"). The page ends with "Facts checked: <Month> <Year>": the builder writes it, so the
   record has no date of its own. A date that is a fact of the subject (a release, a version) stays in the text.
6. **Estimate the minutes:** read time of the parts at 130 words a minute, the minutes of each try
   box, 3 minutes for each lab step, 1 minute for each question, the drill, and each video. Round to 5.
7. **[O] Analogies close to the topic.** Each analogy, stage story and story video uses one of two sources: a picture
   that the reader already knows, or a common scene from daily life. The reader already knows the pictures of earlier
   lessons of this course (the write-ahead log is "the database's notebook on disk", a lock is a hold on one row), the
   pictures of the owner's other courses (JVM Workbench: two cashiers who share one paper tally, one pen as a lock; AI
   Engineer from Zero), and the daily work of a backend engineer (a service that calls a service, a payment, a retry,
   a queue of jobs, a workflow). Daily life: paying for a coffee, a dinner plan by text, a queue at a counter. Choose the picture that is nearest to the topic: the things of the picture must do what the system does.
   A clever picture far from the topic is wrong. Keep the same picture for the same idea in all lessons.

## The record (what changes from format 1)

| Field | Format 2 |
|---|---|
| `format` | `2` |
| `opening`, `closing`, `aside` | Not used. The first part starts with the action or the answer. |
| `before` | New. 1 to 3 items: `{"id": <an earlier lesson>, "idea": <one sentence>}`. Not for the first lesson of the course. |
| `warmup` | The guess: a question about a real, measured result. Four choices. |
| `sections` | 4 to 8 parts, one concept each, 150 to 400 words of prose. Each ends with one `Next action: ...` line. |
| `sections[].figure` | `{title, lead, svg, phone, caption}` from `fig2.figure(...)`. The title is the claim, 48 characters at most [O]; the lead carries the rest. Or `no_figure` with the reason. A `stepper` of format 1 can stay as the figure of its part. |
| `sections[].try` | One box for each part (one part can skip it). 3 or 4 steps. `expect` gives the measured result. |
| `analogy`, `in_your_world`, `mistake` | Required again: one picture and where it breaks; where the learner meets the idea in real work; the usual mistake and its fix. |
| `compare` | Optional: two samples `{title, a: {label, lang, src}, b: {...}, note}`, or a table `{title, head, rows, note}`. |
| `lab` | The task: 5 steps or fewer, up to 3 hints, one `done_when`, and `needs`. |
| `quiz` | 5 questions. Four choices each; the right one is not the longest; one has `from` (an earlier lesson). |
| `flashcards` | Not used. The site has no review cards; the builder ignores the key. |
| `worked`, `drill`, `recap`, `terms`, `explain_back`, `deeper`, `sources` | Same fields as format 1, with the text rules of the skill. The recap has one sentence for each part (4 to 6). |
| `stage` | The lesson diagram: see "The stage". Added after the text is final. |

Keep the lesson id and the title (they are in `content/course.json`).

**Short titles [O].** The owner: "The page titles are too verbose and big. Simplify it and keep it short and simple but relevant to the lesson." A part heading (`sections[].h`), a try title and a stage step title have 40 characters at most, a figure title 48. Keep the key term and the claim; the text under it says the rest. Older lessons get short forms from `content/short-heads/*.json`, which apply only while the long text is unchanged, so a rewritten lesson must meet these limits itself.

## Steps

1. Read and measure. Keep the real output in your scratch folder.
2. Plan the parts: for each part, the question of the learner, the answer, the figure (its claim, its kind and
   the reason, see "Choose the figure"), and the box to do. If an old section has two concepts, make two parts.
3. Write the generator `brief/gen/<id without the dash>.py` (`txn07.py`) in the form of `brief/gen/txn07.py`
   (`ROOT` from `__file__`, code read from the lab files with `kt()` and `sql()`), and run it. It writes
   `content/lessons/<id>.json`.
4. Draw each figure with `fig2.py`: `bars(...)` for a chart, `sequence(...)`, `flow(...)` and `compare(...)` for
   these kinds, `Svg` cards and lines for an anatomy or a map, `iso(...)` for a system (`site/isofig.cjs`).
   `brief/gen/flat.py` draws UML class diagrams. Each figure has a wide drawing (700 units) and a
   phone drawing (340 units), with one accent on the thing that the text talks about. The kit stops
   on a text that is out of the frame or on a second text.
5. Check, and fix each line:

       python3 site/validate.py content/lessons/<id>.json
       NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs <id> <scratch folder>

   Then look at the two PNG files (light and dark) with the Read tool.
6. If you changed lab or demo code, run the lab: the solution tests pass, the stubs fail as the lab steps say,
   the demos run.
7. Write `brief/retrofit/<id>.md`: what changed, what you measured, what you did not test. Also list each spoken
   line of the lesson's Manim video (`videos/captions/`, `content/videos.json`) that gives a number or a fact that
   the new lesson no longer gives. The owner decides if the old video stays.

## The look: the Origin design system

The pages and the figures follow the Origin design system (the skill `origin-design-system`). The
stylesheet `site/style.css` holds its tokens. A writer does not change the look, and keeps these rules
in each figure:

- **One hue, one role.** `sky` is your code, `mint` is a worker or the good path, `peach` is input,
  `lilac` is stored data, `butter` is cache and memory, `stone` is ground or a neutral thing.
- **One accent.** `acc` (marigold) is on exactly one thing: the thing that the text talks about.
- **One font.** Each word in a figure is set in Inter, also quoted code. A label is 13.5 units and a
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
The model is conc-03 of JVM Workbench: `brief/gen/conc03_stage.py` there. Copy its form. In this course the pilot is txn-07.

The stage is the optional key `stage` of the record. A lesson with no `stage` has no stage, and nothing else changes.
The engine is in `site/stage/`: `bundle.js` and `library.js` are copies from the course "AI Engineer from Zero",
`things-*.js` have more objects (from JVM Workbench, and the objects of this course when they come), and `player.js` reads the data. Do not change `bundle.js` or `library.js`.
A stage can have a voice: see "The narration of a stage".

### The stage is one story

The owner asked for this form: each lesson diagram tells one story, and the story carries the full idea of the page. A
list of six summaries is not a story. The test: read only the captions, from the first to the last. A person who did not
read the page can say what went wrong, why, what fixed it, and where the fix stops.

Plan the story before you draw. Write these seven lines first, and put them in the docstring of the stage file:

| Line | The question | conc-03 (JVM Workbench) |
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
| `Server`, `Device` | a machine or a server process, a client |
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
| `Car`, `Bridge` | a thread that wants two locks (`load`: `bread` or `fish`; `dir`: 1 or -1), and the two locks: a bridge with one lane in two halves (`north`, `south`: who is on it; `numbers`: the order of the locks) |
| `KeyRack` | the locks that a thread takes before it starts (`keys`: 1 or 2 of a number, `*` for a key with no number, or empty) |
| `ReadingRoom` | data behind a read-write lock (`readers`: 0 to 8, `keeper`: one writer, `sign`: the stamp, 3 characters at most, `closed`) |
| `BookCart` | a bounded buffer with two reasons to wait (`books`: 0 to 3, `slots`: 1 to 3) |
| `BidBoard`, `Bidder` | an atomic variable or a result on a board (`value`: 6 characters at most, `stamp`: 3, `bad`), and a thread that wants to write its value (`bid`: 4 characters at most) |
| `PictureStack` | a stack of nodes behind one reference to its top, for ABA (`list`: 3 letters at most, the top first) |
| `CardCabinet` | a hash map with its bins (`open`: a list of a drawer, 0 to 5, and a text of 4 characters at most) |
| `WallBoard` | data that many threads read and few write: prices, listeners, a plan (`rows`: 3 texts of 7 characters at most, `!` before a new one; `torn`: half of a change) |
| `CountGate` | a `CountDownLatch`, a `CyclicBarrier` or a `Phaser` (`count`: 3 characters at most, `open`) |
| `Balcony`, `TokenRack` | a service with a limit (`people`: 0 to 8, `limit`, `crack`), and the `Semaphore` in front of it (`tokens`: 0 to 8) |
| `RoundTable` | the dining philosophers (`hold`: who has each of the 5 chopsticks, `eat`, `seats`, `numbers`) |
| `Crowd` | many threads that come together (`people`: 1 to 8, `from`: the first figure) |
| `ServiceDesk` | a thread with its own work, or the code under test (`sign`: 8 characters at most, `bad`, `clerk`, `sleep`) |
| `Lighthouse` | a repeating task of a scheduler: one signal of the horn is one run (`horn`: `quiet`, `sound`, `stuck`; `lamp`: false is off) |
| `Ship` | the code that depends on a signal, or a thing that arrives one time (`load`: boxes on the deck) |
| `Piano` | a `CompletableFuture`: the label is its value (`label`: 6 characters at most; `tone`: `wait`, `ok`, `bad`) |
| `CampFire` | the first step of a pipeline, which can throw (`meat`: `ok`, `burnt`, `none`) |
| `CountTable` | a worker of a `ForkJoinPool` and its deque (`stack`: the heights of the bundles, the bottom one first; `work`: a leaf that it computes) |
| `BallotBox` | the data that a job splits (`big`: much data) |
| `Washer` | the work of a pool (`state`: `off`, `run`, `bad`: a task that failed) |
| `Basket` | one task with its request id (`tag`: 6 characters at most; `bad`: a wrong id; `n`: 0 to 2 more baskets; `empty`) |
| `Typist` | the collector of a flow, one value at a time (`lines`: 0 to 4 typed lines; `torn`; `person: False`: nobody) |
| `FloorLamp` | the code that runs at each end, such as `onCompletion` (`on`) |
| `BeachFlag` | a `StateFlow` (`color`: `yellow`, `green`, `red`, `blue`; `box`: the rope is in a locked box, a read-only type for callers) |
| `Horn` | a `SharedFlow`: an event for the listeners of that time (`on`: sound comes out) |
| `Visitor` | a person at the back of the drawing: use it with the tag `over`, which cuts the head of `Person` (`cap`: a colour) |
| `FlowerShelf` | a `Channel` with its capacity (`places`: 1 to 4; `full`: the places with flowers; `closed`) |
| `Van` | the caller that waits for the end of a loop or for a full result (`load`) |
| `TheatreStage` | a test that runs in the test scope (`open`; `crown`: the result is there) |
| `FogMachine` | a coroutine that never ends, such as a poll loop (`on`) |
| `Bicycle` | the job that the code must end, such as one request (`wheel: False`: the front wheel is missing; `flag`: ready) |
| `PackDesk` | a thread with its own copy of a value (`pad`: a note, 5 characters at most; `boxes`: 0 to 9; `tray`, `water`, `person`) |
| `Nurse` | a thread that reads or writes shared data (`note`: 4 characters at most; `sleep`) |
| `DrugCabinet` | shared data behind one lock (`open`; `sheets`: 0 to 3; `lamp`: a volatile flag on its top) |
| `SickBed` | the user who needs the correct value (`bad`: with fever; `empty`) |
| `SignalLamp` | a volatile flag that one thread writes (`on`, `fresh`) |
| `Tiger` | work that must not run together with other work (`keeper`) |
| `ZooTrain` | a counter with a last place (`people`: 0 to 5) |
| `Plane` | the code that uses a shared object (`fly`) |
| `PassBox` | the reference through which an object goes to a different thread (`folder`: `none` or `in`; `seal`: the reference is volatile) |
| `FlightFolder` | an object with its fields (`pages`: 0 to 4; `none`; `glue`: the fields are final) |
| `CaveDoor` | a lazy value (`open`, `light`, `sign`: the volatile field, `stone`: the holder class, `blocked`: the first load failed) |
| `Parcel` | data behind a flag (`label`: 5 characters at most; `tone`: `plain`, `mint`, `sand`, `violet`; `empty`) |
| `Taxi`, `TaxiRow` | platform threads (`n`: 1 to 3, `rider`, `wait`) |
| `RideCard` | a virtual thread that keeps its place in the code, or a scoped value (`name`: 6 characters at most; `done`: 0 to 3; `n`: 1 to 3) |
| `DoctorHouse` | a slow service, or a pool of platform threads for long work |
| `SalonChair` | a task that stops to wait (`state`: `plain`, `soak`, `braid`, `done`; `empty`, `cape`) |
| `Lake` | a database with a limit (`boats`: 0 to 8; `crash`) |
| `VestRack` | a `Semaphore` with its permits (`vests`: 0 to 8; `extra`: 0 to 3 permits that no thread took before) |
| `Pet` | a virtual thread that needs its carrier (`pet`: `dog` or `cat`; `hurt`; `tag`: it holds the monitor) |
| `VetTable` | the code inside a lock (`pet`: `cat`, `dog` or `none`; `hurt`, `tag`) |
| `Vet` | the one carrier of all virtual threads (the options of `Person`; `tag`: the monitor holds the carrier) |
| `Mountain` | a long subtask on its way (`climber`: `top` or `low`; `storm`, `flag`) |
| `Helicopter` | the job that starts only when each check is good (`fly`) |
| `SnowSeat` | the request that waits for its answer (`warm`: the answer is there) |
| `Kiln` | a resource with ten places, such as a connection pool (`cups`: 0 to 10; `count`: 3 characters at most; `hot`) |
| `TokenBoard` | a `Semaphore` with ten permits (`tokens`: 0 to 10) |
| `CupTable` | one request, from its start to its result (`cup`: `clay`, `paint`, `broken`, `done`, `none`) |
| `CupShelf` | the line in front of a semaphore (`cups`: 0 to 12) |
| `ShoeStore` | the shelf of a shoe shop: the values that a producer can still give (`boxes`: 0 to 9, `dark`) |
| `ShoeSeat` | a customer on a stool: the collector of a flow (`shoes`: a colour, `box`, the options of a person with raw colours) |
| `DressRack` | a rack with dresses: the values that a producer can still give (`dresses`: 0 to 4) |
| `CurtainDoor` | a door with a red curtain and a guard: the checker before the collector (`guard`, `open`) |
| `ShowSeat` | a guest on a golden chair: a collector that likes or refuses a value (`card`: `yes`, `no`, `end`; `gone`) |
| `WallHatch` | a hatch with a shelf in a wall: the channel between two coroutines (`items`: 0 to 6, `sign`, `shut`, `paper`) |
| `NoteReader` | a person at a high desk with a paper: a slow producer, or a slow reader (`papers`: 0 to 4) |
| `SushiBelt` | a belt with plates: the channel of a buffer with its places (`plates`: 0 to 10, `places`: 10 or 1, `sign`) |
| `BarGuest` | a guest on a stool with a small table: the collector behind a buffer (`phone`, `plate`, `half`, `wipe`) |
| `LiftRow` | four car lifts: the lanes of `flatMapMerge` (`cars`: 0 to 4, `bad`: the car that fails) |
| `CarQueue` | cars in a line: the values of an outer flow, or tasks that come in (`cars`: 0 to 3) |
| `CallDesk` | a desk with a telephone and a person: the operators between the upstream and the collector (`talk`, `ring`, `person: false`) |
| `TowTruck` | a tow truck: the remote service that the code calls (`load`: 0 to 5 boxes, `crane: false`, `mat`) |
| `FuelPump` | two petrol pumps: the place of a story |
| `Train` | an engine and one coach: the place of a story |
| `Volcano` | a volcano with a sensor on its side: the library that calls a listener (`smoke`: 0 to 3, `signal`, `toy`: a model for a test) |
| `Village` | three small houses and a church: the user of the result (`lit`) |
| `AppleMachine` | a machine that picks apples, with its driver: a fast producer, the publisher (`apples`: 0 to 3 that are ready) |
| `AppleHeap` | apples in a heap or in a crate: the queue between producer and consumer (`size`: 0 to 4; or `crate`, `apples`, `lost`, `sign`) |
| `AppleTree` | an apple tree: the place of a story |
| `ApplePacker` | a person who packs apples: a slow consumer, the subscriber (`apples`: 0 to 6, `card`: the number that it requests) |
| `TailorTable` | a person with a sewing machine: the source of a Reactor chain, which does the work (`work`) |
| `SuitStand` | a suit on a stand: the value that a chain gives (`suits`: 0 to 2, `gold`) |
| `ClothShelf` | rolls of cloth: the data that the source needs (`rolls`: 0 to 5) |
| `OrderPaper` | an order form on a stand: a `Mono` or a `Flux` before somebody subscribes (`lines`: 0 to 4, `signed`, `gold`, `copy`) |
| `PhotoPile` | photographs on a table: the items of a stream before the work (`photos`: 0 to 5) |
| `PrintRow` | four print machines: the inner publishers of `flatMap` (`busy`: 0 to 4, `dark`) |
| `PhotoAlbum` | an album with three places: an output where the order counts (`pages`, `tickets`, `cover`) |
| `GoodsShelf` | a stand with one kind of goods: one source of a combined stream (`goods`: `honey`, `tea` or `card`; `items`: 0 to 4, `sign`, `broken`) |
| `GiftTable` | a person with a gift basket: the operator that combines the sources (`honey`, `tea`, `card`, `ribbon`, `empty`) |
| `PrintPress` | a newspaper press: the work of a stream that can stop with an error (`roll`, `run`, `stop`) |
| `PaperStore` | the store of a paper mill: a service on a different computer that can fail or stay silent (`rolls`: 0 to 3, `shut`, `sign`) |
| `DeskRow` | three front desks with a person each: the threads of the `parallel` scheduler (`phone`: they all wait at a telephone) |
| `PhoneRoom` | a back room with four telephones: the `boundedElastic` scheduler, for calls that block (`calls`: 0 to 4, `light`: virtual threads) |
| `FishTable` | a person with a table of ice and fish: a subscriber with room for some items only (`fish`: 0 to 4, `over`, `sad`) |
| `FishBoxes` | boxes of fish: a source that waits for requests (`cold`), or a buffer in memory (`boxes`: 0 to 12, `smell`) |
| `StudioDesk` | a radio host at a desk with a microphone: a hot publisher or a sink (`air`, `noise`, `record`, `sad`) |
| `RadioSet` | a radio on a small table: a subscriber of a hot publisher (`on`, `noise`, `mat`) |
| `CableBoard` | a board with four cables: the operators of a chain, and the `checkpoint` that names one (`tags`, `bad`) |
| `BoxHall` | the floor of a warehouse with boxes: the heap with its objects (`boxes`: 0 to 16, `gaps`, `small`, `full`) |
| `BigBox` | one open box with a label: one object with its header, its fields and its gap (`label`, `goods`, `gap`, `tag`) |
| `PlanRoom` | a cabinet with paper plans: metaspace, with the description of each class (`plans`: 0 to 8) |
| `VineRow` | a row of vines: the code that makes new objects (`grapes`: 0 to 6) |
| `PickerTeam` | three people who pick grapes: threads that allocate, each with its own buffer (`baskets`, `fill`: 0 to 3) |
| `GrapeTub` | a large tub for all the grapes: eden, which all threads share (`level`: 0 to 4) |
| `GrapeScale` | a person with a scale: the counter of allocated bytes of one thread (`value`, `grapes`) |
| `GrapeCrate` | a crate of grapes, loose or each in a gift box: primitive values, or boxed objects (`wrapped`, `full`) |
| `Pier` | a pier with a harbour master: a GC root, where all the paths start (`person`) |
| `SailBoat` | a small boat at its place: one object that a reference holds, and the native memory that it owns (`gone`, `lamp`, `card`, `mat`) |
| `BoatRing` | three boats that are tied to each other in a ring: objects that no root can reach (`gone`) |
| `SeedTray` | a tray with young plants: eden or a survivor space, with live and dead objects (`live`, `dead`: 0 to 12) |
| `GreenHouse` | a glass house with large plants: the old generation (`plants`: 0 to 6, `flags`: the marked cards, 0 to 3) |
| `FloorPlots` | a floor of squares: the regions of G1 (`list`: `y`, `o`, `t` or `.` for each square, `rows`: 3 or 4) |
| `Shopper` | a person with a cart and a note: a thread with a reference to an object (`sticker`: `good` or `old`, `milk`, `sad`) |
| `ShopDoor` | the door of a shop: the pause of a collection, when all threads wait (`closed`) |
| `ShopShelf` | a supermarket shelf: an object, and the address where it is now (`goods`, `sign`) |
| `ShelfCrew` | two people who move a shelf: a collector that moves objects (`load`, `shirt`) |
| `CircusTent` | a circus tent: the heap, and the program that works in it (`dark`: the show stops, `boxes`, `size`) |
| `LogStand` | a large open book on a stand: the log of the garbage collector (`lines`, `red`, `books`: old log files) |
| `TentField` | a rented field with a fence: the memory limit of a container (`tent`: 1 to 4 quarters, `wagons`, `over`, `guard`, `closed`) |
| `LostShelf` | a shelf with lost things: the heap with its objects (`fill`: 0 to 12, `bear`) |
| `NameList` | a long paper list on a board: a static map, the root that holds the objects (`lines`, `limit`, `hot`) |
| `LockerWall` | six lockers: memory outside the heap (`used`: 0 to 6, `one`: one card for all of them, an arena) |
| `BearChild` | a child with or without her toy bear: a request that needs one object (`bear`, `sad`) |
| `Block` | a plain block: the last choice |

If the analogy needs an object that is not there, add it to `site/stage/things-jvm.js` in the same way as `Tally`:
a function that draws it, an outline in `G`, and an entry in the catalog. Then add a row to this table.

### Rules of a stage

- One step for each part, in the order of the parts. `part` is the index of the part.
- The title of a step is a claim, not a topic: "Each cashier reads 41 and writes 42, so one sale is gone".
  It is not the title of the part. It has 40 characters at most [O]: "One cashier's sale is gone".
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
sets it on, and a stage with no audio has no voice button. The model is conc-03 of JVM Workbench.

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

Three examples from conc-03 of JVM Workbench, a weak line and the better line:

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

Several writers can use this checkout and this computer together.

- Touch only the files of your lessons: `brief/gen/<id>*.py`, `content/lessons/<id>.json`,
  `brief/retrofit/<id>.md`, `content/stage/<id>/`, `content/story/<id>.json`, and the lab folders of your lessons
  (`labs/<module>/src/*/.../sfz/<track>/l<NN>/`).
- A Gradle run can wait for a lock of another writer. Wait, or run it again. Do not stop a Gradle
  daemon, and do not delete a `build` or `.gradle` folder. A Testcontainers lab can wait for Docker: run it again.
- A time that you measure includes the load of the other writers. Run a timed demo three times, give
  the range, and say in the lesson that the times change with the load of the computer. Do not
  build a claim on a small difference between two times.
- Keep scratch files in your own folder under the scratchpad that your task names.

## Do not

- Do not run `site/build.py`, and do not run a git command. The coordinator builds, commits and deploys.
- Do not edit `site/`, `brief/gen/fig2.py`, `brief/gen/flat.py`, a lesson of another writer, or a file in `web/` or
  `videos/`. If the kit lacks something, put a helper in your generator and say so in your report.
- Do not copy a number from the old lesson. Measure it again or remove it.
- Do not write a Java version of a sample, flashcards, a week or a day.

## Report (under 250 words)

For each lesson: the parts and their figure titles, the measured facts that changed from the old
lesson, the minutes estimate, the validator result, lab code changes with test results, and what you
did not test.
