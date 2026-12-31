---
name: learning-site
description: "Build or redesign a complete learning site, course or lesson page in Arunav's house method, with nothing left out: the lesson text, the Origin look, the page groups, the Style menu, the right figure for each part, an isometric lesson diagram that tells the story of the page with a voice, the concept videos (made with the skill concept-video) and their playlist pages, parallel subagents, checks and the deploy. Use it whenever he asks to create, redo, redesign or extend a course, a learning site, a study companion, a tutorial site or lesson pages, to add a lesson diagram, a stage, a narration, a lesson video or a video playlist to lessons, or to \"use my playbook\" or \"make it like AI Engineer from zero\" or \"like JVM Workbench\". Use it also for one lesson and in a chat with no tools. It leads the other skills (lesson-writer, origin-design-system, venkat-voice, asd-ste100, concept-video), so load it first. For one video alone, without a site or a lesson page, use concept-video."
---

# Learning site

This skill makes a learning site that has each piece the owner asked for. It comes from one real project, the redo of JVM Workbench (159 lessons). In that project the owner had to ask again for pieces that nobody did: the look, the isometric scenes, the story. So this skill keeps a ledger: a piece is open until there is a proof, and "done" is not possible while a piece is open.

Two sites show the target. Open them before you plan, if you can:

- The model of the page: https://ai-engineer-from-zero.ai-arunav.workers.dev/lessons/w00/
- The stage that tells a story: https://jvm-workbench.ai-arunav.workers.dev/#conc-03

## Start here, each time

1. **Find out which job it is.** Use the table "Which job". If the site, the repository, the subject or the deploy is not clear, look for it first, and then ask one question with all that is missing (`start-prompt.md` has the lines).
2. **Start the ledger.** It is a file in the project, so it also works after a restart or for a second agent.

   ```bash
   python3 <this skill>/scripts/pieces.py init --mode site --lessons conc-03     # --mode lesson for one lesson
   python3 <this skill>/scripts/pieces.py next                                   # what is open now
   ```

3. **Read `references/owner-decisions.md` and `references/mistakes.md` in full.** They are short, and each line cost a round of rework.
4. **Load the companion skills** of `references/skills.md`. If one is not in the session, read its copy in `references/companions/<name>/GUIDE.md` (`concept-video` 3.7.0 with the new rules of 3.8.0 at the top: 2026-12-27, `lesson-writer` 0.5.0 and `origin-design-system` 1.1.0: 2026-12-27, the others: 2026-12-15). If the two are different, use the newer one: an installed plugin can be older than the copy.
5. **Go phase by phase.** Before a phase, read the files in its row below. After it, run the gate.

## Which job

| The owner asks for | Mode | Work |
|---|---|---|
| A new course, or a redesign of a site | `site` | All phases. Pilot lesson first. `start-prompt.md` has the prompts for the owner's other sites |
| One lesson, or some lessons, on a site that has the form | `lesson` | Plan (short), text, figures, stage, video, ship |
| One piece on lessons that exist (a stage, a voice, figures, a playlist page) | `lesson` or `site` | Only that phase and ship. Use `gate <phase>` and `gate ship`, and tell the owner which other phases you did not look at |
| A plan, a review or a question | none | Use `references/pieces.md` as the list. Name each piece that is missing |
| A book, a PDF or a course as the source | `site` | Also read `~/.claude/playbooks/book-companion-recipe.md`, if it is there, for the source work. This skill wins when they do not agree |

## The phases

| Phase | Do | Read before it | Gate |
|---|---|---|---|
| `plan` | Look at the site, give the plan, wait for the go-ahead | `process.md`, `skills.md`, `mistakes.md` | `pieces.py gate plan` |
| `site` | Origin, page groups, TOC, sidebar, Style menu, playlist page, guide for writers. The builder in `assets/engine/` has them | `record.md`, `page.md`, `companions/origin-design-system/references/DESIGN.md`, and `existing-site.md` there for an old site | `gate site` |
| `text` | Measure, then write the lesson again | `companions/lesson-writer/GUIDE.md` and its references | `gate text --lesson ID` |
| `figures` | Choose the kind of each figure from the text, then draw | `figures.md`, `companions/origin-design-system/references/choose-a-figure.md`, `diagram-kit.md` there | `gate figures --lesson ID` |
| `stage` | One story for the full page, isometric, with a voice and the accent highlight | `stage.md`, `stage-format.md`, `companions/venkat-voice/GUIDE.md`, `companions/asd-ste100/GUIDE.md` | `gate stage --lesson ID` |
| `video` | The concept video, with the skill `concept-video`: a pilot, then all. Film, page and diagram have the same parts | `one-lesson.md`, `video.md`, then the skill `concept-video` (or `companions/concept-video/GUIDE.md`) | `gate video --lesson ID` |
| `ship` | Check, build from the commit, deploy, open the live page, report | `acceptance.md`, `briefs.md` | `gate ship` and then `gate all` |

All files are in `references/`. The pilot lesson goes through each phase before the second lesson starts. For the pilot, the order of `site` and `text` is free: the page with its look and the first lesson go live together. The stage comes after the text is final, because a change of the text makes finished audio wrong.

## The ledger

- **Close a piece with a proof**, one at a time: `pieces.py done conc-03:D2 "place: your shop ...; return: the next evening"`. A proof is something that a second person can check: a number that you measured, a path, a command with its result, the words of the owner. The script refuses "ok" and "done".
- **`na`** is only for a piece with a "does not apply when" that is true here. Give the reason.
- **A piece with [O] is a request of the owner.** Only the owner can drop it: `pieces.py waive S11 "owner: no playlist for this site"`.
- **`block`** a piece that needs something you do not have. It stays open, and you say it in the report.
- **Before the last message**, run `pieces.py gate all`. If it lists a piece, do it or name it. Then use `pieces.py report` for the report. Never say that the work is complete when the gate fails.
- **The report of a subagent is not a proof.** Run the check again, and then close the piece.

The list for a person, with the proof of each piece, is `references/pieces.md`.

## The lesson diagram in short

This is the piece that the owner looks at first. `stage.md` and `stage-format.md` have the detail.

- It is the first thing on the page: one isometric scene in Origin style, with one step for each part.
- **It tells one story that carries the full idea of the page.** Write seven lines first: the place, the people, the stake, the search, the first fix that fails, the turn, the return to the first scene. `venkat-voice` gives the order of the ideas, and `asd-ste100` gives the sentences.
- Test: read only the captions, from the first to the last. A person who did not read the page can say what went wrong, why, what fixed it and where the fix stops.
- **While the voice speaks, the sentence that it says is filled with the accent colour.** The thing that it names has the same accent in the drawing.
- Draw and publish each stage silent first. The voice is a separate job after all the drawings. Take each object from the shared store `iso-objects` when it has one (`iso.py find`, `iso.py show`); `stage/` has the part of the store that a course needs most, in the new soft 3D look.
- The voice is Algieba. No sound starts before a click.

## The video in short

Each new video is a concept video, made with the skill `concept-video` (3.8 or newer). `video.md` says how it fits into a site, and `one-lesson.md` how film, page and diagram belong together.

- The opening shows a true problem: a drawn person, the screen of this person, "Expected" and "Wrong", and, only where the cause is hidden, a drawing with the shape of its own topic. Then the name of the topic, the promise and the cure in green.
- Then one job from the daily work of a developer of this subject, on real screens. It goes in one direction. The comparison with real life comes one time near the start, in soft 3D.
- The picture shows what the voice says, at its word. Red on each problem, green on each cure, blue on each explained thing.
- One example goes through film, page and diagram. The terminal has the oh-my-zsh look with the Fast colours, as on the page. A few commands are typed.
- The end: when to use it, dos and don'ts, one thing to do today.
- White page, Google Sans Flex, Maple Mono Normal, signs joined, for code, about 50 drawn people for the whole site, nothing tilted, yellow only sparingly. Voice Algieba at about 200 words a minute, shown as 1x. The default score is "Soft marimba AI 2".
- **Before the render** the maker and a fresh checker look at every slide, and the film gets its record. On the first site this came after 160 films, and all of them had to be made again three times.
- One video with chapters for each lesson, in 1440p. Its thumbnail is the end of its opening. A large film goes up in pieces, and the worker joins them.
- The order for many: a pilot, the yes of the owner, the list of stories and shapes for all lessons, his yes, storyboards, voice, drawings, check, render, release in groups. Helpers draw and check in parallel, 8 to 10 films each.
- Two playlist pages: all lessons, and the core lessons.
- The older story video of JVM Workbench stays only for that set: `video-story.md`.

## Who decides

1. The last message of the owner wins over this skill and over each companion.
2. Facts: a run or a source wins over each text rule.
3. Look: Origin. Lesson structure: `lesson-writer`. Sentences: `asd-ste100`. Order of the narration: `venkat-voice`.

After each release, list what is completed and what is pending. Wait for the owner at these points: the plan, the pilot lesson, the first stage with a voice, the first new video, a roll-out to all lessons, a merge to `main`, a deletion, a new host or cost, public or private. `references/owner-decisions.md` has the full table. A go-ahead for one point is not a go-ahead for the next one.

## What the skill carries

| Folder | Use |
|---|---|
| `assets/player/` | The video player of the site: controls in the picture on a Mac and on a phone, full screen, captions, speed, playlist |
| `assets/engine/` | A complete site builder that works for each course, with one example lesson: the page, the Style menu, the playlist page, the stage player, the object libraries, the isometric kit, the checks, the voice tool and the media Worker. Copy the folder into the repository. `references/record.md` tells how to use it |
| `assets/engine/brief/STORY.md`, `assets/engine/site/storydeck.py` | The older story video (JVM Workbench), see `references/video-story.md`: the guide, the deck maker, the renderer script and an example story (`brief/gen/conc01_story.py`) |
| `assets/engine/tools/filmcut.py`, `assets/engine/site/filmjoin.js` | A film over 24 MiB on Cloudflare: cut it for the upload, join it in the worker. The viewer sees one film |
| `assets/engine/tools/` | `ship.sh` (build from the commit, check one page, cut large films, deploy, read the lessons back live), `cleanbuild.sh`, `pagefig.cjs` (the page check), `renderq.sh` (render many story videos in the background, two at a time: add, start, status, stop) |
| `scripts/stage_page.py` | One lesson record with a `stage` becomes one HTML file that works alone. Use it for a first look, for a chat session, or for a site with another build |
| `scripts/pieces.py` | The ledger |
| `scripts/selftest.py` | Checks this skill after you change it |
| `references/companions/` | Copies of the companion skills, for a session that does not have them |

Try the stage first, before you build anything: `python3 scripts/stage_page.py assets/engine/content/lessons/conc-03.json /tmp/stage.html`.

The isometric stage works with each site that can show HTML: load `iso.css`, `stage.css` and the scripts of `assets/engine/site/stage/` in the order `bundle.js`, `library.js`, each `things-*.js` file (sorted by name), `player.js`, and call `JWStage.mount(element, stage, { id, parts })`. It reads the Origin tokens, so load `style.css` or `origin.css` also.

## Subagents

Use them when the session has them and the owner agreed to parallel work. Start each one on Opus 5.5 at medium effort (the choice of the owner). `references/briefs.md` has the two briefs: fill each `<place>`, and give the path of this skill. Writers do not use git, do not build and do not deploy. Give each writer its own lessons and folders. A writer fills no ledger: the coordinator checks and closes the pieces.

## A chat with no shell

The method is the same, and the pieces are the same.

1. Copy the rows of the phase from `references/pieces.md` into your reply as a table with the column "State". Show it again at the end of each phase, with a proof or "open" in each row.
2. Write the lesson from `companions/lesson-writer/assets/lesson-template.md`. Mark each number that you did not measure as "not measured".
3. Give each figure as its choice (claim, kind, reason) and, if the session can show HTML, as an SVG in Origin style.
4. Write the stage as data in the form of `stage-format.md`, with the seven lines first. Count the words of each step: 65 to 90. If the session can run Python, make the page with `stage_page.py`.
5. Give the voice text. The audio needs the Mac of the owner: say that it is open, and give the command.
6. End with the list of the open pieces. A chat session cannot close a piece that needs a run or a look at the page.

## When the owner changes a rule

Put the new rule in the reference file that owns it, and mark it [O]. If it is a new piece, add a row in `scripts/make_pieces.py` and run it. Then run `scripts/selftest.py`: it fails when an [O] line has no piece. Tell the owner in one line what changed.
