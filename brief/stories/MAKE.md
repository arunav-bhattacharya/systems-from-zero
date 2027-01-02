# How to make one lesson of "Systems from zero"

The recipe for the writer, the drawer and the checker. It comes from the recipe of the course DevOps from zero and from two lessons of this course: `txn-07` (complete, approved) and `sql-03` (words). When two texts do not agree: the owner, then `handoff/rules/OWNER-PROMPT.md`, then this file, then `brief/FILM.md`.

## The first rule: from first principles

The reader can write a small program. The reader does not know what a lock, a page on a disk, a port or a log is, until this course has built it up. English is a second language.

1. Before the script, write the list of all technical words, signs and tools of the story, also the small ones.
2. `CONCEPTS.md` says which lesson builds up a concept. From an earlier lesson: one sentence of reminder at the first use. New here: a step of its own, before the story uses it.
3. Build it up in this order: the need, the smallest example with real input and output, one change, the name, the rule and its edge.
4. Each "must" and "better" has its "because".
5. One word has one meaning in the film. In sql-03, "guest" was a person at the party and also a payment with no customer. A fresh reader got lost there.

## The writer (cloud)

| No. | Work | File | Check |
|---|---|---|---|
| 1 | Run each command of the film and the page, in the order of the story. Save script and output | `brief/runs/<id>/` | The log has each number of the texts |
| 2 | The script: 16 to 32 steps, 4 to 9 sentences, 1,400 to 3,400 words | `brief/gen/<id without ->_film.py`, `videos/films/<id>/story.json`, `commands.txt` | `cv.py videos/films/<id> text`: 0 to check |
| 3 | The page: 6 to 8 parts, each with its steps of the film, with no gap | `brief/gen/<id without ->.py`, `..._parts.py`, `content/lessons/<id>.json` | `site/validate.py content/lessons/<id>.json` |
| 4 | Run all boxes of the page in one console, as a reader does | `brief/runs/<id>/boxes.py`, `boxes.log` | The log agrees with "You should see" |
| 5 | The words of the lesson diagram: one step for each part, 2 to 5 sentences | `brief/gen/<id without ->_stage.py` | The same validator |
| 6 | The notes | `notes/<id>.md` | At least 8 rows in `## Concepts` |
| 7 | The tests of the lab | `brief/runs/<id>/tests.log` | All pass with the solution |
| 8 | One fresh reader: first as a beginner, then as an engineer with the logs beside the text | - | Each finding `A` is repaired |
| 9 | The gate | - | `tools/ready.py <id> words` (needs Chrome) |

Rules for the texts:
- One sentence of a film: 20 words and 98 characters at most, active, no short forms, no em dash. No week, day or lesson number.
- The page does not tell the story again. It has commands, exact numbers, tables, exceptions and sources. Old labs, quizzes and figures stay if they are right.
- Say the meaning and the real work apart: "first the join, then the filter" is the meaning of SQL. PostgreSQL can work in another order.
- A test with small tables does not prove what happened in the shop. Say what the person looked at.
- A count in a table or a sentence comes from the rows that this lesson shows, and not from an older version of the page.
- A number that is only an example stands in `limits`.

## The voice (Mac)

`handoff/MAC.md`, job 1. Only after "words ready" in `handoff/QUEUE.md`.

## The drawer (a computer with Chrome)

The scenes can come before the voice (the owner, 1 January 2027). The engine then estimates the time of each word. Bind each thing to its word (`@word`), never to a second and never to the length of a sentence, and leave a little room between two things that must not meet. 3D objects: `python3 handoff/scripts/objects.py <words>`.

1. Read `STORYBOARD.md`, `commands.txt`, the notes, and the story in `g*.json` (`picture`, `cure`, `wrong`).
2. Read the model: all files of `videos/films/txn-07/`.
3. Draw step by step, and look at each picture: `cv.py videos/films/<id> look N`. Bind each movement to a word (`'@word'`).
4. The picture shows what the voice says, at its word. Nothing is there before it is told.
5. Red with a cross marks a problem, green with a tick marks a cure, blue marks the explained thing.
6. Terminals show the real output of the log. At most 4 commands are typed letter by letter.
7. `signs`, `slides`, `check`, `empty`, `scan`, then `tools/ready.py <id> scenes`.

Shared files in `videos/films/` that each film loads (`cv.json`): `brands.js`, `known-data.js`, `cast.js`. Their head comments say what is in them. `tools/share.py` moves a file of one film to this place and adds it to this list.

## The checker

A helper who did not make the lesson. Read the script, then look at each slide with its sentence. Two questions: can it happen like this tomorrow, and does a beginner understand each word? Report only faults, with the place and the new text. The render starts after this check, and not before.

## Faults that the readers and checkers found (store-04 and store-07)

For the writer:
- Measure the story first. In two lessons, PostgreSQL 18 did something else than the story said (it uses an index on a small table; with few customers it jumps through an index whose first column is missing). Then the story changes, and not the log.
- Each thing on the screen has a beginning: who made this index, where does this test table come from? A counter in a later step must fit what the person did before.
- Say why before the next number: a choice of the database needs its reason in the voice, not only in the limits.
- A reader copies each command into a live service. Say what it stops there (`CREATE INDEX` and `CONCURRENTLY`).
- Words with two meanings: "statement" (bank or SQL), "the right leaf" (correct or the side), "index entry" and "row".
- Printed plans are copied from the log, line by line. A number with no log gets a log, a source, or goes out.

- The last advice ("do this today") is the cure of this problem, and not of a trap on the way (cache-06: random seconds do not help one busy copy).
- A repair of the program is not the end: who repairs the data that is already lost, and who takes the switch out (enc-03)?
- A new word gets its meaning in the voice at the moment when it comes. "This way is called ..." alone is not enough.
- One word for one thing in the full film: "line" was a queue and an entry of a list; "record", "document" and "row" were one thing.
- Each option of a command in a box has its sentence (`-At`, `\\timing on`).

For the drawer:
- No green tick on a line that is the problem (a plan line "Seq Scan" with the one found row).
- A marked thing stands at the place of its value: 4.2 million of 10 million is at 42% of a sorted row.
- A way goes only to a page that a visible sign names.
- No plate, sign or label over a face. Things that move go around each other in a bow.
- What the voice cuts away gets grey at this word, and not one sentence later.
- Each way goes through the one who does the work: the page goes from the database to the server, and then into the cache (cache-06).
- What ends in the voice goes away in the picture in the same moment: a lock, an entry of a list, a copy, a note.
- A console says what it is: a test on a laptop, a copy of the database, or the real one.
- A block of dots says how many people one dot is.
- The last step shows the screen of the opening again, now with the cure.

For the drawer (found-01): when the voice speaks of another day, no amount of today stays in the picture. A word that a later step explains does not stand in the opening. A console comes with its first line of output and not empty. An arrow to a position ends exactly at this position. "Fifty lines" are fifty lines, or the picture says what one dash is.

For the voice: a sentence that ends with a number, before a sentence that begins with a number, is a trap ("update zero. Four thousand ..."): the voice runs them together. Begin the next sentence with another word.

For a simulation (found-03): write down each rule of the model that the story needs (what does a repeat cost, what happens when the queue is full, what does a refused phone do?), change it once, and look if the story stays true. Say the rule in the film or in its limits.

For the boxes (found-01): play each box a second time, and in a new terminal. A `cd` that fails must stop the rest, or the next lines write and delete in the folder of the reader. In the first lessons, explain the prompt, and how one gets into the folder "labs".

For a number that a store checks (dist-05): the new holder writes its number first, and only then it reads the state. If it reads first, an old holder can still write in between. And a repair must fit its own rule: the cancelled rows stay in the table, so the unique rule must not count them.

For a second try (dist-01): ask at each step what the person does in the meantime. The app said "we do not know it yet", Frank can pay cash, and later the phone sends the old key again. So the app must cancel first.

For the voice: "Serializable" needs the spoken form "serialyzable" (key `say` of the film, key `voice` in the diagram). Try the spellings of a hard word in one short run before the full voice.

For a change in a live service (shard-01): walk through each step and ask what happens to a payment that comes in between this step and the next one. In the first text, new payments went to the new place before anybody looked at the old one, so an invoice could be paid two times. And look at each size over the full film: a disk of 8 TB held 20 TB.

For the pictures (dist-05): in a film with a clock, write a table first: second, lock, its seconds left, each server, the row of the database. Each card takes its state from this table and never from a word alone. In step 11 a server worked on a job that the database called "done". A refusal that is the cure is never red.

For the pictures (txn-02): a wrong number on the main card needs its own red frame, or it looks like a right one. A word is found at its first place in the sentence ("We show it" for "see it"): write `@it#2` or take a clearer word. A label of a fight ("each waits") goes away when the fight ends. Something that is dead does not come back with the same name. Joined signs in code (`>=`, `->`) stay: this is the style of the owner.

For the pictures (dist-01): a typed query must be the query that ran: with one condition left out, it finds other rows than the film shows. A bracket "one transaction" needs BEGIN and COMMIT. A table changes only when the request has arrived, and a phone never shows an answer before it lands. Write the seconds down: sent, arrived, saved, answered.

For the pictures (txn-01): look at the moments inside a sentence, and not only at its end. At the end of each sentence all balances were right, but for one second one account had changed and the other one not, and the film says that nobody ever sees this. Two things that change together in one COMMIT change in one frame. A cell with the word "measured" needs its own run. And a person who counts must come after the change, if the voice says so.

For the pictures (shard-01): an example inside a step must not use a thing that a later step uses in another state (shop 42 moved to server 5 in step 21 and stood on server 1 again in step 22); a choice "of all" must not look like a choice of one (the best twenty stood in the row of server 1); a console that shows less than the log says "shortened" in its title; a clock on the wall must fit the time that the voice says.

For the pictures (repl-04): a tick of a colleague on a code that has the mistake of the film; a proof that stands on the screen before the change that it proves (the count of 40,000 before the DELETE); two logs that must be equal and are not; a red cross on the rule that is the cure; a backup that flies out of a table that is already empty. So ask at each console and each log: what was the state at this moment?

For each log: look at its last line before you use its numbers. In repl-04 the log of the crash test stopped in the middle, and the page had numbers of an earlier run that nobody can check.

For the words and the voice together: a sentence that ends with a single letter ("copy A.") before one that begins with "A" gets its pause at the wrong place. Write one of them in another way (repl-03).
For the opening: look at the picture of the person first. In repl-03 the train already stood there, so "it leaves in two minutes" and not "it comes".

For the numbers (found-04): when two designs are compared, both sides count the same work; what is left out on one side stands in the limits with its size. The reason of a saving is calculated for one single thing (one post: 20,000 lookups against 300 jobs). A cure is checked with the rules of the earlier lessons (found-02: a worker with 96% has no free time). And the end shows what the team sees earlier next time, not only that it works. A word of daily life that sounds like a technical word ("fan" and "fan-out") stays out of the rest of the film.

For the voice: read each line of the hearing test that is a technical word. Spoken forms in the key `say`: `"OFFSET": "offset"`, `"mmap": "M map"`, `"Seq Scan": "seek scan"`, `"ticket-b": "ticket B"`.
