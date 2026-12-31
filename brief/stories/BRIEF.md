# Brief for the writer of the stories

You write the story plans of some lessons of the course "Systems from zero". Each lesson gets one film with chapters, and the page and the lesson diagram follow the film. The owner reads these plans and says yes or no. Nothing is drawn, recorded or released now.

The reader can write a small program, and is new to databases, networks, operating systems and distributed systems. English is a second language.

## Read first

1. `brief/stories/plan.tsv`: one line for each lesson: picture, app, trouble, panel, comparison, job. It is made for the full course: no shape and no comparison comes two times.
2. Your lessons: `python3 brief/stories/read.py <id>` (one lesson for each call, 30 to 45 KB). A number in the old text is not a proof: it must be measured again before it goes into a film.
3. The rules, in `build/engine/references/`: `opening.md`, `story.md`, and the first half of `panel.md`. The form of a film here: `brief/FILM.md`.
4. The approved model: `videos/films/txn-07/STORYBOARD.md`, and its concept table at the end of `brief/stories/notes/txn-07.md`.
5. `brief/stories/terms.tsv` (which lessons explain a term now) and `brief/stories/old-interactive.tsv` (the interactive diagrams of the first version).

## How to teach: the most important rule

The owner: "Think from a first principles standpoint and don't assume the reader knows things. Explain every new concept that you introduce from ground up." And: "They should be able to reason about the concept."

- List each technical word, sign, tool and unit that the lesson needs. A concept of an earlier lesson gets one sentence of reminder and a link. A new concept gets a step of its own, before it is used.
- The order for one concept: the need (something goes wrong), the smallest example with real input and output, one change in it, then the name, then the rule and its edge.
- The question comes before the operation, and the viewer asks it too.
- Calculate slowly, with numbers for the head. The level: 5 machines, 3 must say yes. Two groups of 3 need 6 places, but there are only 5 machines, so one machine is in both groups.
- Each "must", "always" and "better" has its "because".
- The length is free. No step repeats another one.

## Test each story

- Can it happen tomorrow? Say each link with "so". If a compiler, a test, the first start or a review stops the fault before it hurts, the story is false. Good faults are silent.
- Is the technical cause exact for the version in the lesson? Check it in the sources of the lesson. Do not start a lab, and do not touch a running container.
- Does the picture fit? The person holds what the picture has (phone, laptop, letter), at the time of day in the picture. Look at `build/engine/assets/people/places.json`.
- If the trouble, the shape or the comparison of the plan is not true or not clear, change it, and say it in `changed`. The new one must not be in the plan already.

## Write one JSON file

`brief/stories/<group>.json`: a list with one object for each lesson, in the order of the course. All texts in ASD-STE100: 20 words or fewer in a sentence, active voice, simple words, no idioms, no contractions. No week, day or lesson number in a text that the film says.

| Key | Content |
|---|---|
| `id`, `title` | The id, and the title of the film: short, the subject |
| `claim` | One sentence that the viewer can say back at the end |
| `picture`, `person`, `picture_note` | The key of the picture. Name, role, place. "Fits as it is", or what the story says because of the picture |
| `app` | The app of the plan. The data of the labs stays (payments, shops, customers), with the names of the lab |
| `problem` | The opening as the voice says it, 3 to 5 sentences: what happens, what it costs, the shock |
| `why_silent` | Why nobody saw it before, 1 or 2 sentences |
| `tomorrow` | The test: the chain with "so", and why no test or review stops it |
| `panel`, `cure` | The object, what it shows of the software, what is red. Then the same object in green. If the cause is not hidden: "none: full screen", with the reason |
| `expected`, `wrong` | The two signs, four words each or fewer |
| `promise` | Two or three things that the viewer can do at the end |
| `comparison` | `{"picture": "...", "pairs": [["real part", "part of the picture"]], "breaks": "where the picture is not right"}`, 3 to 5 pairs |
| `developer` | Who does the job in the film |
| `concepts` | `[{"name": "...", "kind": "new" or "known", "from": "<id of the earlier lesson, if known>", "need": "what goes wrong without it", "example": "the smallest example, with input and output"}]`, in the order of the film. `need` and `example` only for new ones |
| `numbers` | 2 to 5 calculations for the head, each one line by line with its result. Do the sums again before you write them |
| `map` | For a system with five parts or more: the fields and their parts. Otherwise null |
| `steps` | The film as 14 to 30 short lines, one for each step. One example goes through all. Each command that the job needs is there |
| `thread` | One sentence: the example that goes through film, page and diagram |
| `typed` | Two to four commands that are typed letter by letter. `[]` if there is no terminal |
| `chapters` | 5 to 8 names of the chapters, which are the parts of the page |
| `measure` | What must run again for real numbers, and where (lab folder, command). Say if a tool is missing |
| `simpler`, `today` | When a simpler thing is enough. One thing that the viewer does today |
| `interactive` | null, or `{"what": "what the reader changes and sees", "why": "why a film cannot show it", "old": "title in old-interactive.tsv or empty"}`. Only where the reader learns by trying other values or another order. About one lesson in five |
| `double` | `[{"topic": "...", "other": "<id>", "owner": "<id that must explain it>"}]`: what another lesson explains too |
| `missing` | What a beginner needs here and no lesson gives, or "" |
| `core` | 0 to 3: how much a new backend developer needs this lesson in the first year, with one reason: `[2, "..."]` |
| `changed`, `risk` | What you changed against the plan and why. The weak point of this story, honest |

At the end run `python3 brief/stories/storycheck.py <group>`, and read all your openings one after the other: two must not begin in the same way.

Work only in your own file. No git, no other file, no network account, no lab. Save the file after each two lessons, so that a stop loses nothing. Your final answer has 10 lines or fewer: the ids, what you changed and why, the facts that you could not confirm.

## The groups

| Group | Lessons | Group | Lessons |
|---|---|---|---|
| g01 | found-01 to 06 | g14 | enc-01 to 05 |
| g02 | net-01 to 06 | g15 | repl-01 to 08 |
| g03 | net-07 to 12 | g16 | shard-01 to 04 |
| g04 | os-01 to 06 | g17 | shard-05 to 09 |
| g05 | os-07 to 12 | g18 | txn-01 to 06, txn-08 |
| g06 | sql-01 to 05 | g19 | dist-01 to 08 |
| g07 | sql-06 to 10 | g20 | cons-01 to 06 |
| g08 | model-01 to 04 | g21 | msg-01 to 06 |
| g09 | model-05 to 09 | g22 | msg-07 to 12 |
| g10 | store-01 to 07 | g23 | stream-01 to 08 |
| g11 | store-08 to 14 | g24 | batch-01 to 08 |
| g12 | cache-01 to 05 | g25 | batch-09 to 15 |
| g13 | cache-06 to 10 | g26 | derive-01 to 06 |
