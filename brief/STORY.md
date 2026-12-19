# Story videos

The owner asked for this form of video: "The video can be a continuation of the lesson diagram but they can be played
independently. It should wholly explain a concept, and don't limit yourself to 4 minutes. The diagrams should clearly
explain the underlying concept in the entire page with real-life objects and very easy to understand plain English,
with ASD-STE100 for the narration. The stories should be simple, and names common and easy to say."

In Systems from Zero a story video is a **concept video**: one for each lesson in `content/concept.json` (`"concept"`,
148 lessons; the 10 lessons in `"other"` get none, with the reason next to each). The narrated Manim videos of
`content/videos.json` stay as they are: they are the **lesson videos**, at the top of their section. A concept video does
not replace them. The pilot is txn-07. Make one pilot, send it, and make the rest only after the owner's go-ahead.

Where a concept video shows: a "Concept video" block on its lesson page, after the lesson diagram and before the first
part (poster, play button, length; nothing loads before play), and the playlist "Concept videos" of the page `#videos`
(`#videos/concept`), next to the playlist "Lesson videos" (`#videos/lessons`). Each video has its own address
(`#videos/concept-<id>`). The site counts a concept video only when its four files exist:
`web/video/story/<id>.mp4`, `.jpg`, `.vtt` and `.json`.

Where its MP4 lives: on the GitHub release "videos", as `story-<id>.mp4`, like the MP4s of the lesson videos
(`DEPLOY.md`). The poster, the captions and the `.json` stay in `web/video/story/`. `tools/ship.sh` uploads each finished
story MP4 that the release does not have yet.

## What a story video is

- **It continues the lesson diagram.** Same place, same people, same objects as the stage of the lesson
  (`content/lessons/<id>.json`, key `stage`). It goes deeper: more steps, more beats, each idea shown and explained.
- **It plays alone.** A person who never saw the page understands it. The first step sets the place, the people and the
  stake again. No "as you saw", no "in the diagram above", no lesson numbers, no weeks.
- **It explains the whole concept of the page.** Every part of the lesson has at least one step. The test: watch only
  the video. Can you say what the concept is, why it matters, what goes wrong, what fixes it, what it costs, and how it
  looks in the code?
- **Length:** as long as the concept needs. Most lessons: 4 to 8 minutes (about 600 to 1,200 spoken words, 10 to 18
  steps). Do not pad. Do not cut an idea to save time.

## The story

Write these lines first, in the `"plan"` key of the story file (a list of strings; the deck does not show it):

1. **The place:** one place from daily life, and the viewer is in it ("your cinema", "your bakery"). [O] Take a
   picture that an earlier lesson already gave, or a common daily scene, and choose the one nearest to the topic
   (brief/LESSON2.md, rule 7).
2. **The people:** at most three named people. Use short, common names that a voice says well: Anna, Ben, Sam, Tom,
   Lily, Max, Nina, Omar, Mia, Leo, Emma, Jack. Keep the names of the lesson diagram when they are easy. One name for one
   person, from the start to the end.
3. **The stake:** what goes wrong that a person cares about.
4. **The steps of the idea:** one or more steps for each part of the lesson, in the order of the parts.
5. **The first fix that fails**, and why.
6. **The turn:** the fix that works, and why it works.
7. **The real thing:** the code, the output and the mechanism, in a code panel.
8. **The cost or the limit** of the fix.
9. **The return:** the first scene again, then "In your code, look for ...".

Rules of the story:

- Every technical thing is a real object, and the video says the mapping one time, in one sentence: "In the code, the
  cashier is the coordinator, and the notebook is its log." Then use the technical word and the object together.
- Show the problem before its name. Name the concept after the picture made it clear.
- Ask the viewer to guess before a result: "What total do you expect?" Then show the result.
- Every number comes from the lesson text (a measured run). Say a range when the lesson gives a range. Do not invent a
  result. Round only where the lesson rounds.
- Code: a short code panel on about half of the steps (see "The real thing"), never a long listing.

## The real thing

The owner asked: "Along with the story line and the concept, talk about the actual thing as well." The story makes the
idea clear; then the video shows and names the real thing:

- For each part, one or more beats name the real API, the real mechanism (what the database, the broker, the kernel or the network
  does) and the real output or number of the lesson. Example: "`PREPARE TRANSACTION` writes the work to disk, and the
  database promises to commit it later."
- About half of the steps have a code panel: `"code": {"title": "TwoPhaseCommit.kt", "lines": [...]}` on the step, at most
  8 lines of 44 characters or fewer, copied or cut down from the code or the output of the lesson. Use a title such as
  "Output of XaDemo" for real output. A beat marks the lines that it talks about with `"line": [0, 1]` (0-based).
- The story beats come first in a step, and the real-thing beats follow. The spoken text says code in words.

## Flat steps: UML, sequence diagrams and code

The owner asked: "The complete video necessarily doesn't need to have 3d iso diagrams completely." A step can show a
flat picture in place of the isometric scene when it explains the idea better. The story, the people and the voice go on;
only the picture of that step changes. Make them with `brief/gen/flat.py`:

- `step["flat"] = {"svg": uml(classes, links)}`: a UML class diagram. Classes with a stereotype (`interface`,
  `abstract`), fields and methods; links `extends`, `implements`, `uses`, `depends`, `has`, `holds`.
- `step["flat"] = {"svg": seq(parties, msgs)}`: a sequence diagram. Calls, replies (dashed), async signals, loops to self.
  Message `i` shows from the beat with `"n": i + 1`, so the picture grows sentence by sentence.
- `step["flat"] = {"code": {"title": ..., "lines": [...]}}`: a large code block (at most 14 lines of 60 characters), for
  an example that the side panel cannot hold. The beats mark lines with `"line"`. No side code panel on that step.
- A beat marks parts with `"hi": [ids]`: class ids, link ids, members `"<class id>.<name>"` (the row `+ execute(): T`
  of the class `base` is `"base.execute"`), `"m0"`, `"m1"` ... for messages, `"p:<name>"` for a party. The other parts
  fade, so the eye goes where the voice is.
- The owner asked for "animations to highlight specific areas in the diagram that syncs with narration". So mark the
  smallest part that the sentence names: the member when the voice names a method, the link when it says "implements",
  "extends" or "calls", the class when it names the role. A marked class pops and its header band turns accent; a marked
  member gets an accent bar that sweeps in; a marked link turns heavy and an accent dot runs along it from "from" to "to";
  a new message of a sequence grows from its sender. The classes of a new UML step come in one by one.
- The look (UML v2): a class has a header band in the tint of its role (lilac: interface or abstract, sky: a class, mint:
  a context or a client) and a white body. The same pictures go on the lesson page (`"uml"` of a part, 700 wide, with a
  phone drawing 340 wide, one `mark`) and in the lesson diagram (`"uml"` of a step, and `"uml": [ids]` on its "In the
  code" beat, which then shows the UML picture in place of the scene). pat-07 of JVM Workbench is the model (`brief/gen/pat07_uml.py` there).

Which picture, by topic (the owner's words):
- **A protocol between machines** (replication, two-phase commit, consensus, a consumer group): a sequence diagram of
  the messages, after the story picture has shown the idea. Mark the message that the voice names.
- **A data structure on disk or in memory** (a B-tree, an LSM tree, a log, a hash ring): the isometric scene or an
  anatomy, then the real output (`EXPLAIN`, `pageinspect`, `kafka-dump-log`) in a code step.
- **Each other topic:** "try using code samples/examples along with concepts." Each part has a code panel or a large
  code step with a small example from the lesson, and the beats walk through its lines.
- A step uses the picture that suits its idea: the isometric scene for places and movement, UML for structure, a
  sequence diagram for an order of calls, code for the real thing. Most videos mix them; none needs to be all isometric.

## The narration (ASD-STE100)

- One idea in one sentence. A sentence has 20 words or fewer (25 is the hard limit; `storydeck.py` stops on more).
- Simple present for what a thing does. Simple past for what a run gave. Active voice.
- No "would", "could", "might", "should". Use "can" for a possibility and "must" for a requirement.
- No -ing forms, except technical nouns. "Before the helper starts", not "before starting".
- No perfect or continuous tenses ("has been", "is running"). No idioms, slang, contractions or "etc.".
- One word for one thing. If the object is a "notepad", it is never a "pad", a "notebook" or a "sheet".
- Explain each technical word one time, in one short sentence, the first time the video says it.
- Numbers in words in the spoken text ("three hundred twenty-four milliseconds"); `storydeck.py` stops on a digit in the
  voice. The caption (`say`) can keep digits only if a `voice` gives the words; else write words in `say` too.
- Spell code for the voice in `voice`: `fsync` is "F sync", `p99` is "P ninety-nine", `main` stays "main".
- No humor that hides a fact. Plain and warm.

## The file

`content/story/<id>.json` has the shape of a lesson stage (`brief/LESSON2.md`, "The shape of `stage`": labels, alt,
legend, view, slots, things, links, steps with title, chips, show, set, add and beats with say, voice, mark, move,
notes), plus:

```json
{"slug": "txn-07", "lesson": "txn-07", "section": 0, "title": "<the claim of the video, one sentence>",
 "chapter": "Step", "plan": ["The place: ...", "The people: ...", "..."], ...}
```

- Start from the stage of the lesson: copy its `things`, `links`, `slots`, `labels`, `view` and `legend`, then add what
  the deeper steps need. Use only kinds that exist in `site/stage/library.js` and `site/stage/things-*.js` (the tables
  in `brief/LESSON2.md` list them).
- A beat is one or two sentences. Mark (`mark`) only the thing that the sentence names. Move packets (`move`) when the
  sentence says that something goes from one thing to another.
- Step titles are claims, 9 words or fewer. Notes are 5 words or fewer.
- The frame is 1280 × 720. The scene uses the `wide` view. The bottom 118 px stay free for the caption track.

## Make and check

1. `python3 site/storydeck.py <id>` writes `videos/story/<id>.html` and checks the text rules.
2. `NODE_PATH=~/.cache/explainer-video/node_modules node ~/.cache/explainer-video/video/render.mjs videos/story/<id>.html --stills`
   writes one picture for each step to `videos/story/<id>.stills/`. Look at each one: no label is cut or covers another,
   the marked thing is the thing the step is about, the people and the objects are easy to see.
3. `videos/story/render.sh <id>` makes the voice (Algieba), the MP4, the caption track (`.vtt`), the poster and
   `frames.png` in `videos/story/stills/<id>/`. The coordinator runs this step.
