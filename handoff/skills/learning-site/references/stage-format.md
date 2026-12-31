# The stage in detail: data, objects, narration, checks

This is the stage section of the guide for writers of JVM Workbench. The paths `site/`, `brief/` and `content/` are in
`assets/engine/`. Copy that folder into your repository to use them, or use `scripts/stage_page.py` for one page.

## The stage: the lesson in steps, at the top of the page

The stage is one isometric scene with controls, and it tells one story. It is the first thing under the head of the lesson, before
"Before you start". It gives the full lesson in steps: one step for each part. The learner goes through the steps
with previous, next, replay and play, or with the keys left, right and space. Each step has a link to its part.
The pilot is conc-03: `brief/gen/conc03_stage.py`. Copy its form.

The stage is the optional key `stage` of the record. A lesson with no `stage` has no stage, and nothing else changes.
The engine is in `site/stage/`. `bundle.js`, `library.js`, `iso.css` and the `things-jvm*.js` files are copies from the
shared store `iso-objects` (soft 3D: round corners, a line in the tone of the thing, a soft drop shadow). Do not change
them here: get the newest ones with `iso.py pull site/stage --only Name,Name` (the names that you need) or
`iso.py pull site/stage` (all). The build, `validate.py` and `stageshot.cjs` load each `things-*.js` file, sorted by
name. `player.js` reads the data. `highlight` draws a bright ring with a glow on the floor, in the accent of the site.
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
| `Block` | a plain block: the last choice |

If the analogy needs an object that is not there, look in the shared store first: `iso.py find <words>`, skill
`iso-objects`. If the store has one, bring it in with `iso.py pull site/stage --only Name`. If none fits, draw it in a
`site/stage/things-*.js` file with the rules and the ready shapes of that skill (`references/look.md`, `drawing.md`,
`people.md`), so that it has the same round corners, lines and shadow: a function that draws it, an outline, and an
entry in the catalog. Then add a row to this table, and give the object back to
the store (`iso.py push`). Parallel writers each get their own file (`things-a.js`, `things-b.js`). A story can use
the objects of each file, so commit all the files together.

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
- No word of four or more capitals: say a short name letter by letter ("J D K", "K S P").
- Each note on the drawing gives a result of the lesson text, and it agrees with the story of its step.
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

**Make the audio** only after all the stages are drawn and live: the owner wants the drawings first. A stage with
no audio has no voice button, and it plays with beats of reading time. `python3 site/stagevoice.py <id>` makes one MP3 for each step in `content/stage/<id>/`, and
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

**The check does not see each defect.** `stageshot.cjs` printed `0 problems` for a name tag over the head of a person, and
for a fact chip that was cut on the phone. Look at each step, wide and phone. If it prints `OFFCENTRE`, look for a long name
on one side: make the two names of a mirror pair almost equal in length.

To run the checks in another repository, keep the paths of `assets/engine/`: `site/stage`, `site/fonts`, `site/style.css` and
`content/lessons/<id>.json`. Set `NODE_PATH` to a folder with `playwright-core`.
