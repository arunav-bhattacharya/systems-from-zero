# Handoff: the redo of "Systems from zero"

State of 1 January 2027, evening, for a Claude in the cloud (Claude Duet) that sees only GitHub. Branch: `handoff/systems-from-zero`.
Read in this order: this file up to section 1, `rules/OWNER-PROMPT.md`, `briefs/README.md` and the four briefs, `../brief/stories/MAKE.md`, `SKILLS.md`, `QUEUE.md`. The rest when you need it.

## START HERE: Claude Duet makes the words and the scenes, the Mac makes voice and film

**The owner, 1 January 2027, evening:** "Maybe Claude Duet can create all the scenes and you can pick up the voice narration and video rendering when the usage is reset." So both sides can work at the same time, each at its own steps:

| Who | Steps of a lesson | Column in `QUEUE.md` |
|---|---|---|
| **Duet (cloud)** | 1. Measure the story, write film, page, figures, diagram, notes (`briefs/writer.md`). 2. Fresh reader, repairs, `READY words`. 3. Draw all scenes and signs, with estimated word times (`briefs/drawer.md`). 4. Fresh checker, repairs, `READY scenes` | "words ready" and "drawn" |
| **Mac (Claude Code)** | 5. Voice of film and diagram, hearing tests, word times. 6. Checks with the real times, small repairs, the record. 7. Render, look, second copy, preview. 8. Release, only with a yes of the owner for these films | "voice, times", "rendered", "live" |

**Draw without waiting for the voice.** Tested on 1 January 2027 with the 27 steps of found-03 in a new clone: with estimated times, `slides check empty scan` ran in 50 seconds (on a Mac), and only 1 of 1,149 objects was at a wrong moment. It works because each thing is bound to its word (`@word`) and not to a second. Keep this rule: no fixed seconds, no fixed lengths of sentences in a scene.

**Who may change what.** A lesson belongs to Duet until its row says "drawn, estimated times". Then it belongs to the Mac. Duet does not touch a lesson that the Mac has, and the other way round. If the Mac finds a fault in the words, it repairs it itself. Commit only with `handoff/scripts/commit.sh "message" path ...`: it takes in the work of the other side first, and stops at private text, `web/`, sound and films.

**The next lessons, in the order of the course** (the rule of the owner: "Try doing the chapters in course order going forward"):

| Lesson | Title |
|---|---|
| found-04 | Describing load: the home timeline |
| found-05 | Growing past one machine: shared-nothing, shared-disk and the cloud |
| found-06 | Systems people can live with: operability, simplicity and change |
| net-02 | The link layer: Ethernet, MAC addresses and ARP |
| net-03 | IP addresses, subnets and NAT |
| net-04 | Routing, ICMP and traceroute |
| net-05 | IPv6 for application engineers |
| net-06 | UDP and the sockets API |
| net-07 | TCP connections: handshake, states and TIME_WAIT |
| net-08 | TCP performance: windows, congestion control and Nagle |
| net-09 | DNS: how a name becomes an address |
| net-10 | TLS 1.3, certificates and mTLS |

Then on in the order of `content/course.json`, each one with no new film (136 lessons are left). Two or three neighbours can be in work side by side: while one is drawn, the next one is written. found-06 is one of the eight split films (decision A below). sql-10, shard-07 and derive-06 get a second film: leave the second films for later, the tools know only one film for each lesson.

**The models to copy:** found-01 and found-03, the two newest lessons: `brief/gen/found03*.py`, `brief/runs/found-03/`, `brief/stories/notes/found-03.md`, `videos/films/found-03/`. They show the level of language, the depth, and the form of the files.

**How good is good enough:** the fresh readers found 18 to 31 points in each lesson, the fresh checkers 27 to 41. Both steps are never left out, and the coordinator reads the full script and looks at every slide. Speed comes from work side by side, not from fewer checks.

**What Duet does not do:** voice, render, preview, release, `web/`, merge to `main`, deletion, a change of history. 

**One tracker for both (the owner, 1 January 2027: "can you both share and work on the same artifact tracker for progress ?").** It is a private artifact page; its address comes from the owner and never goes into this public repository. Duet, after each step of a lesson:

```bash
export SFZ_SIDE=duet                                             # Duet writes only brief/stories/status/duet.json
python3 tools/board.py found-04=words                            # what is in work: words, scenes or check; "found-04=" takes the mark away
python3 tools/tracker.py --log "one sentence, with the title of the lesson"
```

Then update the artifact with `brief/stories/status/index.html`: first read its newest version, and give this version as the base. If the server says that the version is old, the Mac was faster: read the newest version and try again. Never make a second tracker. Commit only `duet.json`, and take the other files back with `git restore brief/stories/status/index.html brief/stories/status/BOARD.md`. If Duet has no tool for artifacts, or may not change this one: commit `duet.json` and say so to the owner; the Mac puts the news on the page.

**The store of 3D objects.** `python3 handoff/scripts/objects.py <words>` finds the 440 objects of this repository. Duet can also read the private repository `arunav-bhattacharya/iso-objects` (the owner, 1 January 2027, evening): clone it outside this one and search there too, in its folder: `python3 plugin/iso.py find <words>`. Copy only the single objects that a film needs into its parts file, never the store.

**State at the hand-over:** see "Notes of Duet" below. 22 lessons are live. found-04 and found-05 are the two open lessons, found-06 is the next one.

**When Duet stops:** commit and push all, fill in the rows of `QUEUE.md`, and write into the part "Notes of Duet" below what is in work, the last commit and the exact next step.

### Notes of Duet

**State of 2 January 2027, 02:00 (Phoenix). Duet has stopped. The Mac has all lessons and all steps, until the owner says something else.** The last commit of Duet begins with "Handover of Duet, final".

| Lesson | Ready | Left |
|---|---|---|
| found-04, "Describing load: the home timeline" | READY words, READY scenes: 25 steps, 152 sentences, 2,284 words, 43 signs; 9 of 9 lab tests pass | Voice, real times, record, render, look, preview (Job 1b in `MAC.md`) |
| found-05, "Growing past one machine: shared-nothing, shared-disk and the cloud" | READY words: 27 steps, 2,450 words (exactly the limit); 7 of 7 lab tests pass | Scenes: steps 1 to 9 are drawn and the coordinator looked at them, but no fresh checker did; steps 10 to 27 are empty (`scenes9.js`). Then a fresh checker for the full film, then as above |
| found-06, "Systems people can live with: operability, simplicity and change" | Nothing | All. "Expand and contract" and "feature flag" do not belong here: they are in enc-03 |

**Exact next step:** (1) found-04: Job 1b in `MAC.md`, from its step 1; the extra fresh look of its step 0 is done (two readers, two checkers). (2) found-05: read `videos/films/found-05/STATE.md` first. It has the helper functions, the places of the stage and the time bar, and five small faults that are still open. Then draw steps 10 to 27 with `briefs/drawer.md` and the Picture lines of STORYBOARD.md; take the number of each step out of the list in `scenes9.js` when it is drawn. The sentences 16.6, 18.2, 22.6 and 23.6 changed late: draw from the newest STORYBOARD.md.

**The tracker:** Duet's mark "found-05 is in work: scenes" stands in `brief/stories/status/duet.json`. When its scenes are ready, take it away one time with `SFZ_SIDE=duet python3 tools/board.py found-05=`. Run `tools/board.py` before `tools/tracker.py`, or the numbers on the page are old.

**For found-05 on the Mac, before its voice:** run `mac.sh` (the part "For the Mac" in its notes says which sentences use the numbers), and the boxes in zsh. For found-04 only the boxes in zsh: `python3 brief/runs/found-04/boxes.py zsh`.

**Not tested:** both films have no voice, so all word times are estimates. The 8 and 16 workers of found-05 are only calculated and simulated. The page of found-05 was looked at on the phone, not in the wide dark form.

**Open small point:** each page ends with "Facts checked: December 2026" (`CHECKED` in `site/build.py`), and the facts of the lessons since found-01 are from January 2027. The line is for the full site, so Duet left it.

**Changed in the tools:** `tools/board.py` does not count a lesson as ready while it is marked as in work.

## Decisions and releases since 31 December 2026 (the Mac worked alone until 1 January 2027, evening)

**Decided by the owner on 31 December 2026 (evening), for the Mac.** Two points that were open:

A. Split the eight long films like this:

| Lesson | Keep | Move |
|---|---|---|
| found-01 | The rest | "Operational and analytical work" and "data warehouse" go to store-11 |
| found-03 | The rest | "Annualized failure rate" goes to a box on the page |
| found-06 | The rest | "Expand and contract" and "feature flag" go to enc-03 |
| sql-10 | The rest | "SQL injection", "transaction" and "migration" get a film of their own |
| store-08 | The word search and the search by meaning | Time goes to batch-04, places to cache-04 (the owner, 1 January 2027) |
| shard-07 | The vote and the repeat | The key and the balancer get their own film |
| batch-09 | The bad rows | "VARIANT" goes to a box on the page of batch-05, "Spark Connect" to batch-06, the own function to batch-08 (the owner, 1 January 2027) |
| derive-06 | The delete | The fair model gets its own film |

B. The seven gaps (field `missing` in `brief/stories/g*.json`) become short boxes on a page, not new lessons.

In the stories since 31 December 2026: the second films of sql-10, shard-07 and derive-06 are in the field `second_film` (slugs sql-10b, shard-07b, derive-06b), the boxes in `boxes`. The tools know only one film for each lesson: a second film needs a small change in `tools/` and `site/film/` first.

Each release needs a yes of the owner for its films. No commit of `web/`.

| Lesson | Words | Pictures | Voice, times, record | Render | Release |
|---|---|---|---|---|---|
| txn-07 | ready | ready | ready | ready | **live since 31 December 2026** |
| sql-03, found-02, net-01, net-12, os-02, os-07, sql-08, sql-09, store-04 | ready | ready | ready | ready, looked at | **live since 1 January 2027** |
| store-07, cache-06, enc-03, repl-03, repl-04, shard-01 | ready | ready | ready | ready, looked at | **live since 1 January 2027** |
| txn-01, dist-01, txn-02, dist-05 | ready | ready | ready | ready, looked at | **live since 1 January 2027** |

The state of each step is in `QUEUE.md`. The eight finished films are on the preview address (https://sample-systems-from-zero.ai-arunav.workers.dev, made with `tools/preview.sh`; then `git restore web`), and the owner looks at them there. Three scripts for the Mac: `handoff/scripts/hearstage.py` hears the diagram voices, `handoff/scripts/closecheck.sh` closes the record of a film after the real word times, and `handoff/scripts/filmlook.sh` makes two pictures of a finished film (each place with a quick change, and 12 frames).

**Release of 1 January 2027, 00:42:** the nine films above, from a temporary commit (the newest state, with store-07 as it was live): `SFZ_REF=<commit> SFZ_NOCOMMIT=yes SFZ_RELEASE=yes tools/ship.sh "..." <ids>`. `SFZ_NOCOMMIT=yes` deploys with no commit of `web/`, as the owner wants it. Live check: 158 lessons, 10 with a film, 0 wrong. The version before it in Cloudflare: `e1f8d8b8-5760-4b71-86bb-400aac13bbec`. The owner said yes to these eight films "and any new lessons which are ready". Ask again for the next ones.

**Second release of 1 January 2027, 09:20:** the six films above, built from the commit `3b28c73` (`SFZ_REF`, `SFZ_NOCOMMIT=yes`). Live check: 158 lessons, 16 with a film, 0 wrong; all six play, wide and phone. The version before it in Cloudflare: `873ebda2-7825-4604-adee-b9c8cb1cbb01` (way back: `npx wrangler rollback <version>`). The owner: "Whichever are ready can go live and you can leverage Mac 2 to get things done faster". So two lessons are in work side by side (`handoff/MAC.md`).

**Third release of 1 January 2027, 14:00:** the four films above and the new test of PostgreSQL 19 on the page of repl-03. Built from the state of `4627c0f`: this was the live commit before the fourth release. Live check: 158 lessons, 20 with a film, 0 wrong; the four play, wide and phone. The version before it in Cloudflare: `52f28535-2768-4b84-b23d-3e2f2ca4565d`.

**The order of the work (the owner, 1 January 2027: "Try doing the chapters in course order going forward"):** from now on, the lessons in the order of `content/course.json`, each one that has no new film yet. So: found-01, found-03, found-04, found-05, found-06, net-02, net-03 and so on. Two or three are in work side by side, as neighbours in this order. The list of core films below is no longer the order; msg-01, stream-02 and derive-03 come at their place in the course.

**Fourth release of 1 January 2027, 17:16 (yes of the owner):** found-01, and one reminder sentence on the page of found-02. Built from the state of `d8bacec`: this was the live commit before the fifth release. Live check: 158 lessons, 21 with a film, 0 wrong; both pages play, wide and phone. The version before it in Cloudflare: `4bed7f98-f77a-4c34-b27e-d06324a27e51`.

**Fifth release of 1 January 2027, evening (yes of the owner):** found-03, and the repaired voice of os-07 (step 17) and dist-05 (step 28). Built from the state of `c63cf45`: this is now the **live commit** for `tools/relref.sh`. Live check: 158 lessons, 22 with a film, 0 wrong; the three play, wide and phone. The version before it in Cloudflare: `783cfe20-f411-42e7-b92a-631d942273bc`. For the next release, give `relref.sh` the id of each lesson that Duet has changed and that has no film yet.

**New title of found-01 (1 January 2027, live):** "What a data system is: the record and its copies", because decision A moved "two kinds of work" to store-11.

**The tracker of the owner:** a private page, made by `tools/board.py` and `tools/tracker.py` from git, the lanes and the live site; tasks, order, open questions and diary stand in `brief/stories/status/now.json` (the Mac) and `duet.json` (Duet, see the top). On the Mac: `git pull --rebase` first. Update and publish it each time that a film is ready or released.

What we learned with eight films:
- Show a card only when its text comes: `ready.py <id> scenes` stops when a card is empty for about 8 seconds.
- After a change of the script or of a trigger word: write `(function(){})();` into `parts-cues.js`, then `cv.py videos/films/<id> build signs build`.
- The diagram of the page knows only the objects of `site/film/stage/`. Another name is not drawn, and no error comes.
- `site/validate.py` reports "stage voice" or "stage: audio" until the Mac has made the new voice. This is the only error that may stay.
- Numbers on the screen must agree with `brief/runs/<id>/`. Bars that are compared have one true scale. Red and green come only when the voice says it.
- A fresh reader for the words and a fresh checker for the slides found 12 to 18 points in each lesson. Do not leave them out.

## Progress in the cloud, with details for each lesson

- Set up on 31 December 2026 in a Linux container (x86_64, Ubuntu 24.04, Python 3.13): the clone, `make-engine.sh`, `times.sh`, `plancheck.py` ("0 hints") and `storycheck.py` run.
- Google Chrome 159 runs in the cloud since 31 December 2026: the owner allowed `dl.google.com`. The film check of `txn-07` prints "0 too late" there.
- The private repository `iso-objects` cannot be opened from there.
- Stories written, checked and pushed: 157 of 157 (g01 to g26).
- **STOP 2 is over.** The owner, 31 December 2026, to "Do you say yes to the 157 stories and the 25 core lessons?": "Yes to both".
- Next: the words of the core lessons, in the order of `CONCEPTS.md`, one lesson at a time. `sql-03` was the first, because it needs only PostgreSQL. Then found-02, net-01, net-12, os-02, os-07 sql-08 and sql-09 (words only).
- `net-12` "Load balancers and time limits": script (23 steps), page with 7 parts, diagram words, notes and logs are ready. All page commands run (`labs/env/net/morning.sh`). Lab tests: 17 of 17. Fresh reader: 11 findings, all repaired. All 23 scenes are drawn, with 50 signs. A fresh helper looked at each slide: 12 points, all repaired. `ready.py net-12 scenes` says READY.
- `os-02` "Processes and signals": script (24 steps), page with 7 parts, diagram words, notes and logs are ready. New lab files: `Snapbook.java`, `labs/env/os/start.sh` and `start-exec.sh`. Lab tests: 10 of 10. Fresh reader: 14 findings, all repaired. All 24 scenes are drawn, with 52 signs. A fresh helper looked at each slide: 14 points, all repaired. `ready.py os-02 scenes` says READY. Left: the voice and the times.
- `os-07` "Promises of memory": script (23 steps), page with 7 parts, diagram words, notes and logs are ready. New lab file: `Poster.java`; `promise.c` has a third argument. Lab tests: 9 of 9. Fresh reader: 12 findings, all repaired. All 23 scenes are drawn, with 57 signs. A fresh helper looked at each slide: 14 points, 13 repaired. `ready.py os-07 scenes` says READY. Left: the voice and the times.
- `sql-08` "Pages of a long list": script (22 steps), page with 7 parts, diagram words, notes and logs are ready. New data file: `labs/env/postgres/lists.sql`. Lab tests: 6 of 6. Fresh reader: 12 findings, all repaired. All 22 scenes are drawn, with 49 signs. A fresh helper looked at each slide: 12 points, 11 repaired. `ready.py sql-08 scenes` says READY. Left: the voice and the times.
- `sql-09` "One safe step in the database": script (21 steps), page with 6 parts, diagram words, notes and logs are ready. New data file: `labs/env/postgres/messages.sql`. Lab tests: 8 of 8. Fresh reader: 12 findings, all repaired. No scene is drawn yet.
- `net-01` "The network": script (22 steps), page with 7 parts, diagram words, notes and logs are ready. All page commands run (`labs/env/net/cityline.sh`, a small network in Docker). Lab tests: 12 of 12. Fresh reader: 16 findings, all repaired. All 22 scenes are drawn, with 52 signs. A fresh helper looked at each slide: 15 points, all repaired. `ready.py net-01 scenes` says READY. Next: the voice on the Mac.
- `found-02` "Latency": script (23 steps), page with 7 parts, diagram words, notes and logs are ready. Lab tests: 19 of 19. Fresh reader: 18 findings, all repaired. All 23 scenes are drawn, with 47 signs. A fresh helper looked at each slide: 14 points, all repaired. `ready.py found-02 scenes` says READY. Next: the voice on the Mac.
- `sql-03` "Joins": script, page, diagram words, notes and logs are ready. Lab tests: 6 of 6 pass. A fresh reader checked it, 20 findings repaired. `ready.py sql-03 words` says READY. All 25 scenes are drawn, with 49 signs. A second fresh helper looked at each slide: 14 points, 13 repaired, and one left as it is (step 20 shows the 400 of NOT EXISTS on a card and not in the console). `ready.py sql-03 scenes` says READY. Next: the voice on the Mac (`MAC.md`, job 1). Then the cloud checks the pictures with the real times and writes the record.
- Maven Central often answers 429 (too many requests) in the cloud. Run Gradle with `--max-workers=1`, and try again after a minute.
- `brief/stories/MAKE.md` is written (item 7).
- `txn-07` is live since 31 December 2026 (`sitecheck.py`: 158 lessons, 0 wrong). Released with `SFZ_REF=a4156de SFZ_RELEASE=yes tools/ship.sh "..." txn-07`: `SFZ_REF` builds from an older commit, so that new pages with no yes stay out. The version before it in Cloudflare: `79389f2a` (way back: `npx wrangler rollback 79389f2a-4134-45eb-9845-330e406ef0b5`).
- Tested: four fresh helpers read all stories (two for cause and numbers, two as beginners), about 150 repairs. Each concept is new in one lesson only. `brief/stories/CONCEPTS.md` has the concept list, the 25 core lessons (approved) and the lessons for an interactive diagram (proposal).
- Not done: no command of a story was run, no number was measured.
- The split of eight films and the seven gaps are decided: see the top of this file. These eight come after the core films.

## 0. Who does what

The owner, 31 December 2026: "The voice and video rendering can happen on the 2 Macs, but the rest can happen on Duet".

| Cloud (Duet) | The two Macs (`MAC.md`) |
|---|---|
| Stories, scripts, pages, words of the diagrams, labs, figures, drawings, signs, all checks of the pictures, the fresh reader and the fresh checker, the record | Voice of film, diagram and page, time of each word, render, listen, second copy of each film, preview and release |

They meet in git, on this branch, in the order of the table at the top of this file: words, scenes with estimated times, then the voice, the real times, the record and the render on the Mac. (Before 1 January 2027 the voice came before the scenes. If the Mac has already committed `handoff/times/<id>/`, run `bash handoff/scripts/times.sh in <id>` and draw with the real times.)

Tested on 31 December 2026 with `txn-07`: with only these two files, the engine makes a `deck.html` that is byte for byte the same as with the full voice. So a check that the cloud closes is good for the render on the Mac.
Do not wait for the Mac: while it makes the voice of some lessons, write the words of the next ones.

**This repository is public.** No key, no password, no private address, no private text in a file or in a commit message.

## 1. Goal

A course of 158 lessons in 17 tracks: https://systems-from-zero.ai-arunav.workers.dev. Each lesson gets three things that belong together:

- **One film with chapters.** It opens with a person who has a true problem. It builds each concept from the ground. It ends with one thing to do today.
- **The page.** The same parts, order, person, example, names and amounts as the film, with commands that ran and a lab with tests.
- **The lesson diagram.** One 3D story with a voice, one step for each part.

The reader can write a small program, and is new to databases, networks, operating systems and distributed systems. English is a second language.
The course is finished when all 158 lessons have this form live, the core lessons have a playlist page of their own, and a check of the live site is good for all 158.

## 2. Done

| What | State |
|---|---|
| Lessons in the new form (film, page, diagram) | 22 of 158 live on 1 January 2027: see `QUEUE.md` |
| Lessons in the form before it (page, diagram with voice, older videos) | 158 of 158, live since 21 December 2026 |
| Older videos | 140 lesson videos and 144 story videos, live. They stay |
| Plan of all stories | 158 of 158 lines: `brief/stories/plan.tsv`. `plancheck.py` prints 0 hints |
| Full stories | 157 of 157, approved |
| Tools | `tools/` (checks, lanes, release), `handoff/scripts/` (hearing tests, commit, search for objects), `handoff/briefs/` (the four briefs for helpers) |

Preview of the sample: https://sample-systems-from-zero.ai-arunav.workers.dev/#txn-07

## 3. Left, in order

Group A: the cloud does it. Group B: a Mac does it. Group C: the owner must decide.

### 3a. The list of all stories (now)

| No. | Item | Group |
|---|---|---|
| 1 | The stories of the 157 lessons, one file for each group: `brief/stories/g01.json` to `g26.json` | A |
| 2 | Check all files with `storycheck.py`. Two fresh readers: is it true, and is it clear for a beginner? Repair | A |
| 3 | Each concept is new in one lesson only. Repair the doubles | A |
| 4 | `brief/stories/CONCEPTS.md`: which lesson builds up what. A proposal of 20 to 25 core lessons. What is missing or two times. Which lessons gain by an interactive diagram | A |
| 5 | One private page for the owner with all of this and the pictures of the people. Send the link, and **stop: STOP 2** | A |
| 6 | The yes of the owner to the list | C |

The groups:

| Group | Lessons |
|---|---|
| g01 | found-01 found-02 found-03 found-04 found-05 found-06 |
| g02 | net-01 net-02 net-03 net-04 net-05 net-06 |
| g03 | net-07 net-08 net-09 net-10 net-11 net-12 |
| g04 | os-01 os-02 os-03 os-04 os-05 os-06 |
| g05 | os-07 os-08 os-09 os-10 os-11 os-12 |
| g06 | sql-01 sql-02 sql-03 sql-04 sql-05 |
| g07 | sql-06 sql-07 sql-08 sql-09 sql-10 |
| g08 | model-01 model-02 model-03 model-04 |
| g09 | model-05 model-06 model-07 model-08 model-09 |
| g10 | store-01 store-02 store-03 store-04 store-05 store-06 store-07 |
| g11 | store-08 store-09 store-10 store-11 store-12 store-13 store-14 |
| g12 | cache-01 cache-02 cache-03 cache-04 cache-05 |
| g13 | cache-06 cache-07 cache-08 cache-09 cache-10 |
| g14 | enc-01 enc-02 enc-03 enc-04 enc-05 |
| g15 | repl-01 repl-02 repl-03 repl-04 repl-05 repl-06 repl-07 repl-08 |
| g16 | shard-01 shard-02 shard-03 shard-04 |
| g17 | shard-05 shard-06 shard-07 shard-08 shard-09 |
| g18 | txn-01 txn-02 txn-03 txn-04 txn-05 txn-06 txn-08 |
| g19 | dist-01 dist-02 dist-03 dist-04 dist-05 dist-06 dist-07 dist-08 |
| g20 | cons-01 cons-02 cons-03 cons-04 cons-05 cons-06 |
| g21 | msg-01 msg-02 msg-03 msg-04 msg-05 msg-06 |
| g22 | msg-07 msg-08 msg-09 msg-10 msg-11 msg-12 |
| g23 | stream-01 stream-02 stream-03 stream-04 stream-05 stream-06 stream-07 stream-08 |
| g24 | batch-01 batch-02 batch-03 batch-04 batch-05 batch-06 batch-07 batch-08 |
| g25 | batch-09 batch-10 batch-11 batch-12 batch-13 batch-14 batch-15 |
| g26 | derive-01 derive-02 derive-03 derive-04 derive-05 derive-06 |

### 3b. After the yes: before the first lesson

| No. | Item | Group |
|---|---|---|
| 7 | Write `brief/stories/MAKE.md`, the recipe for writers, drawers and checkers. `tools/ready.py` and `tools/share.py` name it. Model: `docs/stories/MAKE.md` in the public repository `arunav-bhattacharya/devops-from-zero` | A |
| 8 | The tracker page for the owner: `tools/board.py`, then `tools/tracker.py`. Private, one link, updated after each group | A |

### 3c. The 157 lessons

All ids of the table in 3a, in the order of `content/course.json` (since 1 January 2027). For each lesson:

| Step | What | Group |
|---|---|---|
| a | Run the lab and each command of the page. Save the output in `brief/runs/<id>/`, with the versions and the machine | A |
| b | Script (`videos/films/<id>/story.json`), page (`content/lessons/<id>.json` from `brief/gen/`), words of the diagram, notes (`brief/stories/notes/<id>.md` with the table `## Concepts`) | A |
| c | A fresh reader who knows only the earlier lessons. Repair. `tools/ready.py <id> words` | A |
| d | Voice of the film and the time of each word | B: voice model, graphics chip, reference clip |
| e | Voice of the diagram, sound for "Listen to this lesson" | B: the same |
| f | Draw: `scenes*.js`, `parts.js`, `signs.txt`. Since 1 January 2027 before the voice, with estimated times | A |
| g | `slides check empty scan signs`, then the fresh checker. The record comes after the voice | A, the record B |
| h | Render, listen, look at the finished film, publish | B: voice files, large files |
| i | Second copy of the film on the second Mac, release, compare with the live site | B: sign-in at Cloudflare, films that are not in git |

### 3d. At the end

| No. | Item | Group |
|---|---|---|
| 9 | The first release of `txn-07`. Rule of the owner: a release only after the yes to the sample **and** to the list | B, after item 6 |
| 10 | The playlist page of the core lessons (`tools/chapters.py` and `site/film/` have parts of it) | A, release B |
| 11 | The interactive diagrams for the lessons that the owner chose. The old ones are on `main` in the key `stepper` and `sim` of `content/lessons/*.json` | A |
| 12 | Before a merge to `main`: `.github/workflows/ci.yml` compares `web/` with a build and has a deploy step. Both do not fit films that are not in git | A, the merge C |
| 13 | Delete the older videos and their page | C |

## 4. Decisions of the owner, in the owner's words

Approved:
- 31 December 2026, to the question about the sample "Two-phase commit" and about a rewrite of five commits: "Yes to both".
- 20 December 2026: "Yes - go ahead with all pending work, don't ask me everytime".
- 19 December 2026: "Keep the Manim videos as a backup video for the lessons".
- "Use parallel helpers on Opus with medium effort: writers, drawers, checkers."

Changed or refused:
- About the first form of the sample: "the form is right, but it is from before my newest rules. Bring it to them".
- "The page titles are too verbose and big. Simplify it and keep it short and simple but relevant to the lesson."
- "Make playpen Sans as the default font for Text and Diagram, with weight as 350".
- "Instead of text links you can use meaningful icons, and on mouse hover you can show the appropriate text for it."
- "The AI engineer created a better version of these apple style objects, use them".
- About openings: "I don't like to have the same template for all of the opening scene to look the same."

The most important rules:
- "Think from a first principles standpoint and don't assume the reader knows things. Explain every new concept that you introduce from ground up."
- "Don't worry about the length of the video. The important thing is the concept should be crisp and clean to any novice who is learning the concept for the first time. They should be able to reason about the concept."
- "I already chose the looks and the rules. Do not ask me about them again."
- "A correction from me counts for all lessons, also for the finished ones."

The full text: `rules/OWNER-PROMPT.md`.

Ask the owner about: money, Higgsfield credits, a new host or Worker, deletion, a merge to `main`, a rewrite of the git history, a change of a plugin. Downloads that the course needs are allowed since 1 January 2027 ("whatever you want to download go ahead and do it"): official sources only, and name them in the report. Put all questions in one message. All else: decide alone.

## 5. Open questions

| Question | State | Suggested answer |
|---|---|---|
| The sample "Two-phase commit" | Answered: yes on 31 December 2026. Live | – |
| The list of all stories (STOP 2) | Answered: yes on 31 December 2026 | – |
| Split eight long films? Seven gaps: short boxes or new lessons? | Answered on 31 December 2026: split, and boxes. The details are at the top of this file | – |
| Where do the moved parts of store-08 and batch-09 go? | Answered on 1 January 2027: "Go with your suggestion" | In the stories: time in batch-04, places in cache-04, own function in batch-08, Spark Connect in batch-06, VARIANT as a box of batch-05 |
| 67 finished pictures for 158 lessons, so each one comes two or three times, at least 20 lessons apart | Not asked yet. Ask at STOP 2 | Yes, with no new pictures and no credits |
| Which lessons are the 20 to 25 core lessons? | Comes out of the stories (key `core`). Ask at STOP 2 | The proposal of item 4 |
| May the copies of the skills stay in this public repository? | Asked on 31 December 2026 | Yes while the move runs, then take `handoff/skills/` out. Do not make the repository private: the live site gets the older videos from its public release `videos` |
| Merge to `main`, deletion of the older videos | Later | Not before all lessons are live |

## 6. Rules

**Text.** ASD-STE100: 20 words or fewer in a sentence, 25 in a description. Active voice, simple words, no idioms, no contractions, no dashes as a pause. Each "must", "always" and "better" has its "because". No week, day or lesson number. Name a lesson by its title.

**Teaching.** List each technical word, sign, tool and unit first. Known from an earlier lesson: one sentence and a link. New: a step of its own before it is used. Order: need, smallest example with real input and output, one change, name, rule and its edge. The question comes before the operation. Calculate slowly, with numbers for the head.

**Facts.** Run each command. Save the output. A line that nobody saw does not go on a screen. On Linux, name the machine: the numbers of the sample are from an Apple computer.

**Figures.** Origin. One claim for each figure, the kind chosen from the text, a wide and a phone drawing, one accent, no text under 12 px.

**Film.** Opening: a drawn person with a true problem, the screen of this person, "Behind the scene" only where the cause is hidden, each with its own shape. Then topic, promise, cure in green. One comparison with real life near the start. Then real work on real screens. One example goes through film, page and diagram. The picture shows what the voice says, at that word. Red cross wrong, green tick right, blue for the thing that is explained. A system with five parts or more gets one map. End: when to use it, when something simpler is enough, dos and don'ts, one thing to do today. No shape and no comparison comes two times in the course.

**Fonts.** Site: Playpen Sans 350, code in Maple Mono Normal. Film: Google Sans Flex, code in Maple Mono Normal, the panel of the opening in Hanken Grotesk. No Apple system font.

**Voice.** Algieba, about 200 words a minute (the engine: 199.2). PostgreSQL is spoken "post gress", SQL is "sequel" (`videos/films/cv.json`). Score: "Soft marimba AI 2".

**Length.** Free. The sample has 16 minutes.

**Order.** The check comes before the render. No render without a record that fits the files.

**Helpers.** 4 to 8 lessons each, own files, no git, no release. Their report is not a proof: run the check again.

**Commits.** `handoff/scripts/commit.sh "message" path ...`. It uses the public address; without it GitHub refuses the push.

## 7. Folder map

| Folder | What |
|---|---|
| `content/course.json` | Parts, tracks, order of the lessons |
| `content/lessons/<id>.json` | The lesson: text, figures, diagram, quiz. A generator in `brief/gen/` writes it: change the generator |
| `content/stage/<id>/` | The voice of the lesson diagram (mp3) and its times |
| `videos/films/<id>/` | The source of a film. Shared: `cv.json`, `cast.js`, `known-data.js` (118 signs), `brands.js` (36 logos), `signs/` |
| `videos/films/checks/<id>.txt` | The record of the check of a film |
| `brief/` | Guides. New: `FILM.md`, `stories/`. Older, still right for the lesson record: `LESSON2.md` |
| `brief/stories/` | Plan, brief, checks, notes, tracker |
| `brief/runs/<id>/` | Scripts and real output |
| `labs/` | Gradle project in Kotlin, `labs/env/` has the Docker files |
| `site/` | The builder of the site. `site/film/` is the page of a lesson with a film |
| `web/` | The built site. Do not edit it by hand |
| `tools/` | Checks, queues, release |
| `videos/scenes`, `videos/scripts`, `videos/story`, `videos/concept` | Older videos and a first try. Do not use them for new films |
| `build/` | Not in git: the engine, the work folders of the films, logs |
| `handoff/` | This handoff: `rules/`, `skills/`, `engine/`, `scripts/` (quick helpers), `times/` (the word times of each film), `QUEUE.md`, `MAC.md` |

Not in git, only on the Mac: see section 13.

## 8. Commands

**Get the branch without the old films** (the full history has 6 GB):

```bash
git clone --depth 1 --filter=blob:none --no-checkout --branch handoff/systems-from-zero https://github.com/arunav-bhattacharya/systems-from-zero
cd systems-from-zero
git sparse-checkout set --no-cone '/*' '!/web/video/' '!/web/stage/'
git checkout
```

**Set up:**

```bash
pip install markdown pygments
bash handoff/engine/make-engine.sh          # makes build/engine. Needs the program patch
bash handoff/scripts/times.sh in txn-07       # the real word times of the sample
mkdir -p ~/.cache/explainer-video && (cd ~/.cache/explainer-video && npm install playwright-core@1.66.0)   # and Google Chrome
```

**Stories:**

```bash
python3 brief/stories/plancheck.py          # must print 0 hints
python3 brief/stories/read.py found-01      # the words of one lesson
python3 brief/stories/storycheck.py g01     # one group. With no name: all, and what is missing
```

**Lesson and site:**

```bash
python3 site/validate.py content/lessons/txn-07.json
python3 site/validate.py --all              # warnings about missing videos are normal here
python3 tools/ready.py txn-07 words         # the gate before the voice
NODE_PATH=~/.cache/explainer-video/node_modules node site/figshot.cjs txn-07 /tmp/figs
NODE_PATH=~/.cache/explainer-video/node_modules node tools/onepage.cjs txn-07 /tmp/page
```

**Film:**

```bash
CV="python3 build/engine/engine/cv.py videos/films/txn-07"
$CV text                                    # words, length, storyboard
$CV build                                   # the page of the film. Needs Node
$CV look 3                                  # pictures of step 3
$CV slides 1,2 && $CV check empty scan signs
$CV record                                  # closes the check
$CV voice time                              # Mac
$CV render frames listen publish            # Mac
```

**Labs:**

```bash
cd labs
./gradlew :sql:solutionTest --tests 'sfz.txn.l07.*'
docker compose -f env/postgres.yml up -d
```

**Release, only from the Mac, only after STOP 2:**

```bash
tools/preview.sh "message"                               # the preview address
tools/ship.sh --dry "message" txn-07                     # all checks, no commit, no deploy
SFZ_RELEASE=yes tools/ship.sh "message" txn-07           # live
```

What was tested in a plain Linux container (python:3.14-slim, arm64) on 31 December 2026: `validate.py --all`, `site/build.py` (158 of 158), `make-engine.sh`, `cv.py text`. `cv.py build` stopped there only because Node was not installed.
Tested with a new clone from GitHub and the commands of this section: the clone needs 15 seconds and 470 MB, and on the Mac `cv.py ... build check` of `txn-07` gives the same film page as in the folder of the work.
Not tested on Linux: each step with Chrome (`look slides check empty scan signs`), the labs, `ready.py`. Test them first with `txn-07`: `cv.py ... check` must print "0 too late". On the Mac it needs 18 seconds.

## 9. Tools and versions

| Tool | On the Mac | For |
|---|---|---|
| Python | 3.15.3, and 3.14 with markdown and pygments | Site, tools |
| Node | 24.18.0, playwright-core 1.66.0, Google Chrome 159 | All pictures and page checks |
| JDK | 25, and 21 for Spark. Gradle 9.8.2 (wrapper), Kotlin 2.4.21 | Labs |
| Docker | 29.5.3 | Labs: postgres:18, redis:8.10.3, apache/kafka:4.4.0, mongo:9.0, cassandra:5.0.9, neo4j:2026.10.1, opensearch:3.9.0, dynamodb-local:3.3.2, rabbitmq:4.4.0 and others in `labs/env/` |
| ffmpeg | 9.1 | Films |
| mlx 0.32.5, mlx-audio 0.6.9, Qwen3-TTS 1.7B | In `~/voice-samples/.venv` | Voice, Mac only |
| faster-whisper 1.2.1 | In `~/.cache/afz-redo/asr-venv` | Time of each word |
| wrangler | Through npx | Preview and release, needs a sign-in |

## 10. The model to copy: txn-07

| Part | Files |
|---|---|
| Film | `videos/films/txn-07/` (`STORYBOARD.md` is the text to read), the record `videos/films/checks/txn-07.txt` |
| Page and diagram | `content/lessons/txn-07.json`, made by `brief/gen/txn07.py`, `txn07_parts.py`, `txn07_stage.py`, `txn07_map.py`, `txn07_zoom.py` |
| Real output | `brief/runs/txn-07/` |
| Notes with the concept table | `brief/stories/notes/txn-07.md` |
| What it shows | How each concept is built from the ground: transaction, commit, crash, log, lock, prepared change, coordinator, recovery |

Other models, only for reading: the lesson "Attention" of AI Engineer from zero (https://ai-engineer-from-zero.ai-arunav.workers.dev/lessons/w02d5/), and `docs/stories/` in the public repository devops-from-zero (`MAKE.md`, `CLOSE.md`, `g1.json` to `g8.json`, `make.py` and `page.html` for the page of item 5).

## 11. Known bugs, and what failed before

- **A build without the video files takes the videos out of about 145 pages.** So never commit `web/` from the cloud, and never deploy from there. Commit only `content/`, `brief/`, `videos/films/`, `tools/` and `site/`.
- Each deploy replaces all files of the site. A film that is not on the deploying computer is gone from the live site. `ship.sh` stops when one is missing.
- `cv.py build` and `signs` wait about 100 seconds when the page of the film has a script error. Look for the error first: `handoff/scripts/q.sh <id>` (some seconds).
- After a run of `tools/far.sh`, `deck.html` has paths of the second Mac, and local checks hang. Run `cv.py build` first.
- faster-whisper stops with "IndexError: boolean index" when the last window of a step over 30 seconds has no word (os-07). `build/engine/engine/audio/hear.py` now hears each sentence alone in this case. The repair is in `handoff/engine/course.patch`: make `build/engine` again on another computer.
- The voice reads `ticket-b` sometimes as "ticket dash B". Names with a dash need a line in the key `say` of `story.json`. The hearing test shows it as an extra word (`-> bash`). The same with `OFFSET` ("off-fest") and `mmap` ("mappy"): `"OFFSET": "offset"`, `"mmap": "M map"`. So read each line of the hearing test that is a technical word, and hear its clip alone, before the film is called finished.
- `cv.py keep` takes an old finished film in the work folder and breaks. Move it away first.
- A psql that is stopped only on the client keeps its lock in the container. Stop the process inside the container.
- Faults that only a look at the slides found: a prepared database that says no later, and a refused change shown in the log of the database. Both are impossible in PostgreSQL.
- On the first site, 160 films were made before the check of the slides, and all had to be made again three times. So the check comes before the render.
- Helpers in parallel cannot see each other: they repeat shapes and comparisons. So one person plans them for the full course (`plan.tsv`), and a script checks them.
- Lessons that explain the same thing: `terms.tsv` shows 126 terms in more than one lesson, for example "Idempotency key" in 8 lessons.
- Safari and a real iPhone were never tested with the sample.

## 12. Files that other sessions or courses also change

| File | Who |
|---|---|
| `content/course.json`, `site/`, `web/`, `videos/films/cv.json`, `cast.js`, `known-data.js`, `brands.js` | Each session of this course. One session in the cloud and one on the Mac, each with its own files (section 0) |
| The store iso-objects (private repository) | All courses |
| The skills concept-video, learning-site, lesson-writer, origin-design-system | All courses. This course has fixed copies |
| The GitHub release `videos` of this repository | `ship.sh` puts older videos there |
| The Cloudflare Worker `systems-from-zero` and its alias `sample` | Preview and release |
| On the Mac: `~/.cache/afz-redo` and `~/.cache/dfz-turn` (locks), `~/voice-samples/.venv`, `~/.cache/explainer-video` | All courses |
| On the second Mac: `~/sfz-mirror` (this course), `~/dfz-mirror/bin` (DevOps, only read) | This course and DevOps |

The branches `main` and `redo/format-2` are complete on GitHub. `claude/kind-edison-s63h5t` and `concepts-rewrite` are old branches on GitHub. There is no other worktree and no stash.

## 13. Not on GitHub

| What | Where on the Mac | Why |
|---|---|---|
| The film of txn-07 (`.mp4`, 75 MB, with its pieces) | `web/video/film/`, `build/filmstore/`, and a copy on the second Mac | Large. You can see it on the preview |
| Voice takes and work files of txn-07 | `build/films/txn-07/` (834 MB). An older try: `build/films/old/` (379 MB) | Large, and made voice. The word times are in `handoff/times/txn-07/` |
| Background scores | `web/scores/*.mp3` | Large. The site serves them |
| Reference clips of the voice | `algieba.wav`, `despina.wav` in the skill my-clone-voices, and `~/voice-samples/` | Voice samples |
| The skill iso-objects | In its own private repository | It must not be in a public place |
| Sign-in data | `~/Library/Preferences/.wrangler`, `~/.config/gh`, `~/.ssh/config` | Secret |
| The book playbooks `book-companion-recipe.md` and `web-design-system.md` | `~/.claude/playbooks/` | This course does not use them |
| `labs/sim/.jqwik-database` (changed) | In the working folder | A cache of a test run |
| Two lines of the memory notes, about the second Mac and about the work of the owner | `~/.claude/projects/.../memory/` | Private |
