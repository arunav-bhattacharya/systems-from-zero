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

# The prompt for Claude Code on the Mac, after the weekly limit starts again

```text
Claude Duet made words and scenes on the branch handoff/systems-from-zero. Pull the branch. Read the top of handoff/HANDOFF.md with "Notes of Duet", and handoff/QUEUE.md. For each lesson that says "drawn, estimated times ... READY scenes", do Job 1b in handoff/MAC.md: voice, hearing tests, word times, a look at every slide, record, render, preview. Then ask me for the release. Do not change a lesson that Duet has in work.
```
