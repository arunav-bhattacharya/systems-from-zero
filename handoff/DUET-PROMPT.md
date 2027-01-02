# The prompt for Claude Duet

The owner copies this text into Claude Duet.

```text
Continue my course "Systems from zero". You make the words and all scenes. Claude Code on my two Macs makes the voices and the films later, when its weekly limit starts again (Saturday 2 January 2027, 14:00). Keep as many lessons as possible ready for the Macs, but never at the cost of quality. One excellent lesson is better than three good ones.

REPO: https://github.com/arunav-bhattacharya/systems-from-zero (public)
BRANCH: handoff/systems-from-zero. Work only on this branch.
3D OBJECTS: https://github.com/arunav-bhattacharya/iso-objects (private, you have access). Only read it.
TRACKER: <the owner puts the link here> (private)

START
1. Get the branch without the old films, and set it up, with the commands in section 8 of handoff/HANDOFF.md ("Get the branch", "Set up"). You need Python, Node and Google Chrome, and Docker and Java for the labs.
2. Clone iso-objects outside the course repo.
3. Read handoff/HANDOFF.md from the top to section 1. Then read handoff/rules/OWNER-PROMPT.md, handoff/briefs/README.md with the four briefs, brief/stories/MAKE.md, handoff/SKILLS.md and handoff/QUEUE.md. Read them fully.
4. Study the two model lessons, found-01 and found-03: the storyboard, the notes, the logs, the page and the scenes. This is the level that I want.
5. Test your computer: python3 build/engine/engine/cv.py videos/films/found-03 build slides check empty scan. It must print "no error". With no voice, one late object in step 5 is normal.
If a tool is missing and you cannot install it, tell me. Do not leave out a check.

YOUR WORK, in the order of the course: found-04, found-05, found-06, net-02, net-03, net-04, and so on.
For each lesson:
1. Write the hard questions for this lesson first (handoff/briefs/README.md shows how). Measure the story. If it is not true, change it.
2. Write the film script, the page, the figures, the diagram and the notes. Brief: handoff/briefs/writer.md.
3. A fresh reader who did not write it. Repair all points that are right. Then read the full script yourself. python3 tools/ready.py <id> words must say READY words.
4. Draw all scenes and signs with estimated word times. Bind each thing to its word, never to a second. Brief: handoff/briefs/drawer.md.
5. A fresh checker who did not draw it. Repair. Then look at every slide with its sentence yourself. python3 tools/ready.py <id> scenes must say READY scenes.
6. Fill in the row in handoff/QUEUE.md: "READY words", and "drawn, estimated times, N findings worked through, READY scenes". From then on, the lesson belongs to the Macs.
Use helpers on Opus with medium effort. At most two or three lessons side by side: while one is drawn, the next one is written. The report of a helper is not a proof: run the checks again.

QUALITY GATE
- Our fresh readers found 18 to 31 points in each lesson, and our fresh checkers 27 to 41. If yours find fewer than 10, the check was probably not careful enough: do it again with a new helper.
- After the repairs of found-04, let one more fresh reader and one more fresh checker look at it, beside found-03. If they find a serious fault, repair it, and write the rule into brief/stories/MAKE.md before you go on.
- Never say "ready" for something that you did not run or did not look at. Write into the notes what is not tested.

HEAVY WORK FOR THE MACS
- Leave the voices, the word times, the films, the preview and the release to the Macs.
- The slide checks and the tests of the labs are your work, because they protect the quality.
- If a measurement needs a fast or a quiet computer, save its script as brief/runs/<id>/mac.sh, and write into the notes, under "## For the Mac", what to run and which sentences and pictures use the number. Build the story so that it stays true if this number changes a little.

RULES
- Think from first principles. The viewer knows nothing about the subject, and English is a second language. Each new word: the need, a small example with real numbers, then the name.
- Each number comes from a run, a calculation or a source. Save the logs in brief/runs/<id>/ and name the machine.
- Simple English, short sentences. No week, day or lesson number.
- For 3D objects, search first: python3 handoff/scripts/objects.py <words> in the course repo, then python3 plugin/iso.py find <words> in iso-objects. Copy only the single objects that a film needs. Never copy the store into the public repo.
- Save after each step: handoff/scripts/commit.sh "message" <paths>. It takes in the work of the Mac first.
- Not your work: the folder web/, a merge to main, a deletion, a change of the git history.
- The course repo is public: no keys, no passwords, no private text, no voice samples, no link to the tracker.
- I already chose the looks and the rules. Do not ask me about them again. Go on from lesson to lesson without a question. Ask me only about money, a deletion, a merge to main, or a change of a plugin. Downloads from official sources are allowed.
- Write to me in simple English, short, and so that each message can be understood alone. Name a lesson by its title.

TRACKER
After each step of a lesson, update the same tracker page as handoff/HANDOFF.md says ("One tracker for both"). Never make a second one. If you cannot change it, tell me one time, save your news in the repo, and go on.

WHEN YOU STOP, or when your limit is near: commit and push all, fill in the rows of handoff/QUEUE.md, and write into "Notes of Duet" in handoff/HANDOFF.md what is in work, the last commit and the exact next step. Then give me a short prompt for Claude Code on the Mac.

Begin with found-04 "Describing load: the home timeline". When its words are ready, begin found-05 beside it.
```

# The prompt for Claude Code on the Mac (2 January 2027: it takes over all steps)

```text
Continue my course "Systems from zero" from the point where Claude Duet stopped. From now on you do all steps of a lesson: words, scenes, voice, film. Claude Duet does not work on this branch until I say so.

FOLDER: ~/workspace/claude-code/systems-from-zero
BRANCH: handoff/systems-from-zero. Work only on this branch.

START
1. Run git status. If something is not committed, keep it and tell me. Then pull the branch.
2. Check with git log that you have the last commit of Duet: its message begins with "Handover of Duet, final".
3. Read in this order: handoff/HANDOFF.md from the top to section 1, above all "Notes of Duet"; handoff/QUEUE.md; handoff/MAC.md; handoff/rules/OWNER-PROMPT.md; handoff/briefs/README.md with the four briefs; brief/stories/MAKE.md.

STATE
- "Describing load: the home timeline" (found-04): words and all 25 scenes are ready and checked, with estimated word times. It has no voice and no film.
- "Growing past one machine" (found-05): words are ready and checked. Scenes: steps 1 to 9 of 27 are drawn, but no fresh checker looked at them. Steps 10 to 27 are empty. Read videos/films/found-05/STATE.md before you draw.
- "Systems people can live with" (found-06) and all lessons after it: not begun.

WORK, in this order
1. found-04: do Job 1b in handoff/MAC.md: voice, hearing tests, real word times, all film checks again, a look at every slide, record, render, a look at the film, preview. Run its boxes one time in zsh: python3 brief/runs/found-04/boxes.py zsh
2. found-05, at the same time on the other Mac if possible: first do "For the Mac" in brief/stories/notes/found-05.md (mac.sh and the boxes in zsh). Repair the five points at the end of STATE.md, draw steps 10 to 27 (handoff/briefs/drawer.md), then a fresh checker for the full film, repairs, READY scenes. Then do Job 1b for it too.
3. Then the next lessons in the order of the course, from found-06: story measured, words, fresh reader, scenes, fresh checker, voice, film. The list is in handoff/HANDOFF.md.

RULES
- Quality before speed. A fresh reader and a fresh checker for each lesson. The report of a helper is not a proof: run the checks again, read the full script and look at every slide yourself.
- The gates: python3 tools/ready.py <id> words and python3 tools/ready.py <id> scenes.
- Save after each step with handoff/scripts/commit.sh "message" <paths>, and fill in the row in handoff/QUEUE.md. Keep the same tracker page up to date, as the handoff says.
- No push to main, no merge, no commit of web/, no deletion. No release without my yes for these films: show me the preview and ask.
- The repo is public: no keys, no passwords, no voice samples, no private text, no link to the tracker.
- I already chose the looks and the rules. Go on from lesson to lesson without a question. Ask me only about money, a deletion, a release, a merge to main, or a change of a plugin.
- Write to me in simple English, short, and name a lesson by its title.
```
