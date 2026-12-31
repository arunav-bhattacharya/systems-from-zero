---
name: lesson-writer
description: Write a new lesson or redo a lesson in Arunav's house method, for a course, a tutorial, a lab guide or one concept page. Each fact is measured first, each lab runs on a local model with no key, the text is simple technical English shaped for a reader with little time (action first, numbered steps, one next action), and each concept has an explanation and a figure with a reason. Use this skill whenever he asks to write, redo, shorten, review or check a lesson, a course page, a tutorial, a lab, a quiz or a "try it" box, also when he names no style, for one section, or in a chat with no tools. Prefer it to generic writing skills for any teaching text.
---

# Lesson writer

A lesson is for one learner who reads alone and wants to do something in the next minute. This learner loses the thread when the action is buried. So each part starts with the action or the answer, shows a real result, and ends with one next action.

The owner is the first learner. He is an experienced backend engineer. Write for him.

## The rules of the owner

1. **Measure first.** Each number, each output and each "it fails with" comes from a run that you made or a source that you read. Say where it comes from ("on the test Mac"). Say what can be different for the learner. Do not copy a claim from an old lesson without a new run.
2. **Local first.** Each lab runs on the computer of the learner with no key and no cost: a local model (Ollama), a local database, a local cluster. A paid API is a choice of the learner, with the learner's own key. No file contains a key. No lab stores a key, logs it or prints it. You make no paid call.
3. **Text for a reader with little time, in simple technical English.** Action or answer first. Numbered steps. Lists of five items or fewer. Times in minutes. The result of each step is on the page. One "Next action:" line ends each part. No filler.
4. **Text that a person wrote.** No worn words, no three-part lists by habit, no summary that says nothing. Never name the style in the text: no "in plain words", no "simple English".
5. **One figure with a reason for each concept.** A figure answers one question that the text asks. Its title is the claim. A figure that only repeats a title has no reason; do not draw it. A figure that shows the same numbers, questions or case as the picture of the video next to it has no reason too: take it out, and keep its one new fact in the text.
6. **No calendar and no schedule.** No dates, no "next week", no "Week 8" or "Day 5". Name another lesson by its title. A date that is a fact of the subject stays (a release date, an API version). "Facts checked: Month Year" stands only at the end of the page.
7. **Estimate, do not wait.** Do not stop for the owner to time a lesson. Estimate the minutes, and say that the number is an estimate.

8. **Where, how, when.** Say where a developer meets the topic (at least two real places: a tool, a file, a moment of the day), how he uses it (one full job with real commands and code), and when, with a simpler choice for the other cases. Add dos and don'ts, each with its reason, where they fit.
9. **Break a hard idea down.** List the one to five ideas that a new developer finds hard. Build each one in small steps: the need in one sentence, the smallest example with real input and output, one change in it, then the name and the rule. `references/structure.md`, part 8. A thing that the lesson uses and that the reader cannot know (an image, a certificate, a token) gets a part of its own: what it is, a full example that the reader can make, and a table that says who does which job.
10. **The page follows the film.** Film, diagram and text have the same parts in the same order, the same person, the same job and the same example, with the same names, amounts and file names. They do not have the same sentences. The lead of the page says the problem of the opening scene in clear words: 40 words at most, no riddle. The film has the story, the diagram has the map, and the page has the work: commands, code, numbers, exceptions, sources. A comparison with real life stands one time, in its box.
11. **One example goes through the full lesson.** What one part makes, a later part uses: the reader makes an image in part 3, and the cluster runs this image in part 5. Each command on the page has a sentence that says what it does, and no command that the job needs is missing. A gap that the author knows is a gap that the learner falls into.

## Companion skills

Load these when the session has them. Each one adds detail. The rules in this skill are enough without them.

| Skill | Use it for |
|---|---|
| (shape skill, not copied) | The shape of each text: the action first, numbered steps, one next action, times in minutes, lists of five items or fewer, progress on the page |
| `asd-ste100` | Sentence rules for each text (lesson, page, record) |
| `human-voice-writing` | A last read for text that sounds machine-made |
| `origin-design-system` | The page, the Style menu and each figure: tokens, diagram kit, hue roles |
| `visual-explainer` | Figure forms: bars, flows, sequences, tables |
| `concept-video` | The one video of the lesson: a true opening scene that shows the problem, a job of a developer with real screens, one short comparison, when to use it, dos and don'ts, and a check of every slide before the film is made |
| `learning-site` | A lesson that has a film, a page and a diagram (`one-lesson.md`), or a full course |
| `my-clone-voices` | The voice: Algieba (male) only |

`references/text.md` repeats its rules for lesson text, so apply them always. In chat with the owner, a short direct voice is good. Lesson text keeps its articles and its verbs.

## Workflow

Keep a task list on the screen and go step by step. Do not stop for approval between the steps unless a fact is missing.

1. **Scope.** New lesson or redo? Read the old lesson, the lessons before it, and each place that names it (links, titles, spoken lines). Write the problem (what goes wrong, who has it, why it hurts) and the goal (what the learner can do at the end).
2. **Measure.** Run each lab and each command on the local model. Keep the real output, the versions, the model name and the times. Write down what was different between two runs. A claim that the run does not confirm goes out of the lesson, or the lesson gives the measured result. Read `references/labs.md`.
3. **Plan the parts.** Four to eight parts, one concept each, 250 to 400 words each. For each part write: the question of the learner, the answer, the figure and the question that it answers, and the box to do. Read `references/structure.md`.
4. **Make the labs local first.** One provider module holds the switch. The paid path stays as an optional step. Run the tests with no key set.
5. **Write the text.** Read `references/text.md`. Copy `assets/lesson-template.md` (or `assets/lesson-record.json` for a course that keeps records). Code in the lesson comes from the lab file; do not type it again.
6. **Draw the figures.** Read `references/figures.md`. One for each concept, wide and phone. A concept with things that have a place (a queue, a pool, a heap, machines) is an isometric scene, not a flat one. The scene shows objects from real life (the analogy of the lesson), not plain blocks.
7. **Write the questions.** One guess before the text, three check questions after it. Each one has four choices, and the right one is not the longest.
8. **Plan the video.** One video for each lesson, with one chapter for each part, in the same order. Make it with the `concept-video` skill. Its first step is a scene that shows the problem, says the name of the topic and gives a promise. Test its story: could it happen tomorrow, or would a compiler, a test or a review stop it? The film shows no week, day, lesson number or course folder, also not in a command. A redo keeps a video when no spoken line and no picture is wrong.
9. **Check.** Run the check below. Fix each line. Then look at the page. Read `references/page.md` when you build or change the page, its style or its Style menu.
10. **Report.** Say what changed, the measured facts, the time estimate, and what you did not test.

## New lesson or redo

| | New lesson | Redo |
|---|---|---|
| Lesson id, links | New | Keep the id, so links stay good |
| Parts | Plan them | Keep the titles and the order when videos or audio follow them |
| Text, try boxes, task, figures | New | New, from new measures |
| Facts | Measure each one | Measure each one again; an old claim is not a source |
| Audio and video | Make them | Keep them when no spoken line names a key, a date or a wrong fact; if one does, voice that line again |
| Old files | None | The new lesson replaces the old one; delete what nothing uses |

A lesson is weak, and needs this work, when a part gives a new concept with no figure, no example and no analogy, or when its figure does not answer a question of the text. Read the lesson to decide this; a word count is not enough.

## The page

Each lesson page uses the Origin design system and has its Style menu. The reader sets the theme, the accent, the paper, and the font, size and weight of text, of figure labels and of code. `references/page.md` has the rules.

- One style for a course. No switch to an old style; the old font is a choice in the menu.
- Write each colour, font and size as an Origin token, so the page follows the reader.
- A figure label can grow to 115% and can get another font. Leave 15% spare room.

## Check

```bash
python3 scripts/lessoncheck.py lesson.md          # or lesson.json
python3 scripts/lessoncheck.py lesson.md --notes  # also the notes for a person to read
python3 scripts/lessoncheck.py script.md --spoken # text for a voice: digits, symbols, "Here is"
```

The check needs only Python. It prints one line for each problem, for example `line 41 LONG 31 words: ...`, then one `info` line with the words and the read time. The last line is `0 problems` when the lesson is clean.

| Code | Meaning |
|---|---|
| `LONG`, `PARA`, `LIST` | A sentence over 25 words (20 in a step), a paragraph over 6 sentences, a list over 5 items |
| `STEP`, `TASK` | A step with three or more actions; a task with more than 5 steps |
| `NEXT`, `OPENER` | A part with no "Next action:" line; a part that starts with talk about the lesson |
| `DASH`, `CONTRACTION`, `MODAL`, `PERFECT`, `CONTINUOUS` | A dash, "don't", "should", "has been", "is running" |
| `WORD`, `FILLER`, `STYLE` | A worn or long word, a phrase that says nothing, a text that names its own style |
| `WHEN`, `WEEKDAY`, `VAGUE` | "next week", "Week 8", "a few minutes" |
| `LEAD`, `GOAL`, `QUIZ`, `FIG`, `BOLD` | A problem over 40 words or with a question at its end; no goal or an id in it; a bad question; a figure with no caption or no claim; more than 2 bold spans |
| `KEY` | Text that looks like a secret key. Stop and remove it. |

The check cannot see everything. Read each part: is the first sentence the action or the answer, is each result real, does each figure answer a question of the text? Then look at the page at 1280 px and at 390 px, in light and in dark.

## In the course repo

In the repository of the course "AI Engineer, from zero", the pipeline of the repo is the authority. This skill gives the method.

- Build and check: `redo/pipeline/lesson.py LID check build`, `lint.py LID`, `quizcheck.py LID`, `figcheck.js LID`, and the lab tests (`cd labs && uv run --locked pytest tests -q`).
- A lesson is the record `redo/content/LID.json`. Its figures are in `redo/site/figs/LID.js`. `assets/lesson-record.json` has the same fields.
- The page builder turns a lesson id in page text into a link with the title. The goal and the tour text show as written, so name lessons in words there.
- Go live with the go-live scripts of the repo, from the main checkout, one kind of change in one go-live. Do not edit site files while a go-live runs.
- Write each redo in `redo/RETROFIT.md`: what changed, what was measured, what was not tested.

## In the JVM Workbench repo

In the repository `jvm-workbench`, `brief/LESSON2.md` is the authority for the record and the steps. Read it first.

- A lesson is the record `content/lessons/<id>.json`. A generator `brief/gen/<id>.py` writes it; change the generator, not the record. `brief/gen/fig2.py` has the helpers for flat figures.
- Rule 2 changes: the labs are JVM demos (Java and Kotlin, Gradle), not model calls. Each number in the text comes from a demo that the learner can run, with the machine and the JDK named.
- Check: `python3 site/validate.py content/lessons/<id>.json`, then `NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs <id> <folder>` and look at each picture, light and dark.
- Page pictures: `node site/pageshot.cjs <id> <folder>` gives wide and phone, light and dark.
- Build: `uv run -q --with markdown --with pygments python site/build.py` (`--look` builds only the style, the script and the fonts). Go live: `npx wrangler deploy`.
- Write each redo in `brief/retrofit/<id>.md`: what changed, what was measured, what the new lesson no longer gives.

In any other project, follow the conventions of that project for file names and builds, and keep the rules of this skill for the content.

## Without tools (a chat session)

You cannot run a lab or the check. Write the lesson from the template. Mark each number that you did not measure as "not measured". Apply `references/text.md` by hand. Give each figure as a specification (kind, question, title, data, accent, caption). Say in the report that no run and no check were done.

## Before you say that it is done

- The check prints `0 problems`, or you list what is open and why.
- Each number and each output in the text agrees with a run or a source, and the report names them.
- Each lab and each test passes with no key set.
- Each part starts with the action or the answer, has one figure with a reason, and ends with one next action.
- A lesson about a system has an isometric scene, or the report says why it has none.
- The lead, the parts, the names, the amounts and the file names are those of the film, in its order.
- The lesson answers where, how and when. Each hard idea has its small example.
- A fresh reader read the whole lesson (film, diagram, page) and found nothing two times.
- The task has five steps or fewer, and the learner can see when it is done.
- You looked at the page, wide and phone, light and dark. After a change of the page or its style, you also did the Style menu test of `references/page.md`.
- The report says what you did not test.
