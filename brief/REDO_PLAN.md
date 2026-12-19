# Redo plan: format 2, stages, story videos

Branch: `redo/format-2`. Merge to `main` only when the owner says so. Deploy: `npx wrangler deploy` to
https://systems-from-zero.ai-arunav.workers.dev. The skill `learning-site` leads; the ledger is `learning-site-ledger.json`.

## Steps

| # | Step | Skill | When | Estimate |
|---|---|---|---|---|
| 1 | Look at the site and the two model sites | learning-site | done | 0.5 h |
| 2 | Site form: Origin look, Style menu, page groups, TOC, sidebar, two video playlists (Concept, Lesson), cheat-sheet home with one page per track, no Review, no flashcards, no Practice. Every lesson id, old redirect and lab stays | learning-site (engine of JVM Workbench), origin-design-system | pilot | 3 to 4 h (one subagent) |
| 3 | Pilot text: txn-07 redone in format 2, each number from a run | lesson-writer, asd-ste100, i-have-adhd rules | pilot | 2 to 3 h |
| 4 | Pilot figures: the kind of each part from the text; sequence diagrams for 2PC | origin-design-system (choose-a-figure, diagram kit) | pilot | 1 h |
| 5 | Pilot stage: one isometric story for the page, silent first | learning-site stage, venkat-voice, asd-ste100, iso-objects | pilot | 1 h |
| 6 | Pilot voice (Algieba) and accent highlight | my-clone-voices, on the second Mac | pilot | 0.5 h |
| 7 | Pilot story video: analogy, then the mechanism, then real code and output | learning-site video.md, renderer of explainer-video, on the second Mac | pilot | 2 h write, 0.5 h render |
| 8 | Deploy, check live, report. Wait for the go-ahead | wrangler, learning-site ship | pilot | 0.5 h |
| 9 | Text of the other 157 lessons, 4 writers in parallel, one track at a time | lesson-writer (Opus 5.5, medium) | after go-ahead | about 30 to 40 h of running time |
| 10 | Figures audit and redraw, with the text | origin-design-system | with step 9 | inside step 9 |
| 11 | Stages, silent, then the voice queue on the second Mac | learning-site stage, my-clone-voices | after each track's text | about 13 h, voice about 10 h |
| 12 | Story videos for the 148 concept lessons: writers in parallel, renders in the background, 2 lanes | learning-site video.md, tools/renderq.sh | after the video pilot is approved | about 18 h writing, about 25 h render |
| 13 | Releases by track; after each, a list of what is done and what is pending | learning-site ship | throughout | |

## When each piece comes

- Text, Origin look, Style menu, figures, isometric scenes, stage, voice, story video, playlist page: all in the pilot (txn-07).
- Sequence diagrams: pilot (2PC), then TCP handshake (net-07), replication (repl-01, repl-04), Raft (cons-04),
  consumer groups (msg-08) and each other part where order matters, during step 9.

## Pilot: txn-07, and why

- It is a mechanism with places: a coordinator, two databases and a decision log. That gives a true isometric stage.
- Order matters (prepare, vote, decide, commit), so it proves the sequence-diagram kind, which the owner named.
- The stake is concrete: 30.00 leaves a wallet and never reaches the shop.
- It has an old narrated video (`two-phase-commit`), so it proves that old videos stay as the Lesson videos version.
- The real thing is easy to show: `PREPARE TRANSACTION`, `COMMIT PREPARED` and `pg_prepared_xacts` in PostgreSQL, and
  the Kotlin coordinator of the lab.

## Concept videos

`content/concept.json`: 148 concept lessons, 10 others with the reason for each. The owner approves the list before
any render beyond the pilot.

## Owner choices (defaults until the owner answers)

1. Deploy order: check, then deploy (default).
2. Go-ahead: a question between batches (default).
3. Cleanup: a question before each deletion (default).

## Owner answers

- Pilot: "Looks good, go".
- Concept list (content/concept.json, 148 concept lessons and 10 others): "Approve the concept list and start the next batch".
- Batches go in course order from Foundations; the Transactions track (batch 1) came first because of the pilot.
