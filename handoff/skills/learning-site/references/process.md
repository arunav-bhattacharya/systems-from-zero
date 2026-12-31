# The process

Each step ends with its pieces in the ledger: `python3 scripts/pieces.py gate <phase>`.

1. **Look.** Pull the newest code. Read the README, the build, the content format, the checks and the deploy. Open the
   site at 1280 and 390 px. List the pages, the blocks, the fonts, the videos and what is weak.
2. **Plan.** Give the steps, the skill for each step, the order and an estimate. *Owner approves.*
3. **Branch.** Work on one branch, for example `redo/format-2`. Keep changes of the owner that are not committed.
4. **Pilot lesson.** Redo one lesson completely: measure, text, figures, labs, checks. Add Origin and the Style menu.
   Deploy it and send the link. *Owner approves.*
5. **Write the guide for writers.** One file in the repository has the format, the look, the checks and the report
   (model: `brief/LESSON2.md`). Update it each time the owner decides something. Writers read it first.
6. **Writers in parallel.** Three or four lesson writers, three or four lessons each, from one track. One writer owns
   its lessons and its lab folders, and nothing else.
7. **Pilots of the other parts.** Do each in its own subagent: the object library, the stage, the voice, the new video.
   Ship one, and wait. *Owner approves each one, then the roll-out.*
   For the films, the list of all stories and shapes comes before the roll-out (`concept-video`, `setup.md`, "Many films"). *Owner approves the list.*
8. **Check each report** (`briefs.md`, "What the coordinator checks"). Send weak work back to the same writer with the exact defect.
   Audit figures that exist from before in the same way: an agent reads the text, chooses the kind with the method of
   `figures.md`, and only then looks at the drawing. The verdict for each part is keep, redraw or remove.
9. **Commit** only the files of that batch. Then build from the commit, not from the working folder: other writers have
   half-written files there.
10. **Deploy and verify live.** A film has its record before it is made (`video.md`); release the lessons in groups, then look at samples of the finished films. Fetch the changed files from the live address. Open one page in a browser.
11. **Report** in short form: what is live, with links; what you checked; what you did not check; what still runs.
12. **Repeat** 6 to 11. Add the stage to a lesson when its text is final. Merge to `main` when the owner asks.

**First the thinking, then the computer.** For many films the order of the owner is: stories, texts, drawings and checks of ALL lessons first, by helpers in parallel. Then the computer work: voices early, films
in one queue at the end, and only when each film has its record ("When you have verified all of them, you can start doing the video rendering"). A film that is made while helpers still change things is made again.
Heavy programs and 30 helpers at the same time also slow each other down. Update the status page while it runs.

**Branches and history.** Films make the history of a repository grow fast (21 GB on AI Engineer from zero). To make it small: first a full backup on another
disk or computer, then one fresh commit, and only with a clear yes of the owner. Before you delete a branch, give the owner a summary of what is only there.
