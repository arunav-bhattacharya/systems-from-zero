# Go on with the redo in a new session

For a session that knows nothing about the work before it. State of 31 December 2026.

## State

- Branch `redo/film-sample`, pushed. Never deploy from `main`, and never merge to it without a yes of the owner.
- STOP 1 is done: on 31 December 2026 the owner said yes to the sample "Two-phase commit" (`txn-07`). It is the model for all lessons.
- Now: the list of all stories (step 2 of the order in the prompt of the owner). No new film, no voice, no release before the yes of the owner to this list (STOP 2).
- Ready: `plan.tsv` (one line for each lesson, `plancheck.py` prints 0 hints), `BRIEF.md` (the guide for a writer, with 26 groups), `read.py`, `storycheck.py`, `terms.tsv`, `old-interactive.tsv`.
- `python3 brief/stories/storycheck.py` with no name prints which lessons have no story yet.

## Next steps

1. For each group with no file `gNN.json`: one helper on Opus with medium effort. Its task: "Read `brief/stories/BRIEF.md` and write group gNN." Start 4 at a time, and commit after each 4, so that a usage limit loses little.
2. Check each file again with `storycheck.py`: the report of a helper is not a proof. Then two fresh readers: one tests "can it happen tomorrow?" and the technical cause, the other one reads as a beginner.
3. Repair the doubles: each concept is new in one lesson only. An earlier lesson that needs it gets it first, and the later lessons remind.
4. Make from the files: `CONCEPTS.md` (which lesson builds up what), a proposal of 20 to 25 core lessons (from `core`), what is missing or two times (from `missing` and `double`), and which lessons gain by an interactive diagram.
5. One private page for the owner with all stories, the pictures of the people, the core list, the gaps and the doubles. The model: `docs/stories/make.py` and `page.html` in the repository devops-from-zero (only read it).
6. Send the link, and stop: STOP 2.

## Rules that are easy to miss

- Commit with the GitHub address: `git -c user.email=arunav-bhattacharya@users.noreply.github.com commit`. Without it, GitHub refuses the push.
- Leave `videos/concept/` and `labs/sim/.jqwik-database` as they are: not committed.
- `build/engine` is the fixed film engine for the full round. It is not in git.
- Change nothing in the repositories ai-engineer-from-zero and devops-from-zero.
- Only one session works in this folder at a time.
- The repository is public: no key, no password, no private address, no private text.

If you work in the cloud and see only GitHub: read `handoff/HANDOFF.md` first. It is newer than this file.
