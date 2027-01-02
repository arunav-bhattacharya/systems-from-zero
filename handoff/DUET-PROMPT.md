# The prompt for Claude Duet

The owner copies this text into Claude Duet.

```text
Continue my course "Systems from zero". You make the words and all scenes. Claude Code on my Mac makes the voice and the films later, when its weekly limit starts again. Work in the same way and with the same care as Claude Code did.

REPO: https://github.com/arunav-bhattacharya/systems-from-zero (public)
BRANCH: handoff/systems-from-zero. Work only on this branch.

START
1. Get the branch without the old films, and set it up, with the commands in section 8 of handoff/HANDOFF.md ("Get the branch", "Set up"). You need Python, Node and Google Chrome, and Docker and Java for the labs.
2. Read handoff/HANDOFF.md from the top to section 1. It says who does what, the next lessons and the rules. Then read handoff/rules/OWNER-PROMPT.md, handoff/briefs/README.md with the four briefs, brief/stories/MAKE.md, handoff/SKILLS.md and handoff/QUEUE.md.
3. Test your computer with a finished lesson: python3 build/engine/engine/cv.py videos/films/found-03 build slides check empty scan. It must print "no error". With no voice, one late object in step 5 is normal.

YOUR WORK, lesson by lesson, in the order of the course: found-04, found-05, found-06, net-02, net-03, net-04, and so on.
For each lesson:
1. Measure the story, then write the film script, the page, the figures, the diagram and the notes. Model: found-01 and found-03. Brief: handoff/briefs/writer.md.
2. A fresh reader who did not write it. Repair all points that are right. python3 tools/ready.py <id> words must say READY words.
3. Draw all scenes and signs with estimated word times. Bind each thing to its word, never to a second. Brief: handoff/briefs/drawer.md.
4. A fresh checker who did not draw it. Repair. Look at every slide with its sentence yourself. python3 tools/ready.py <id> scenes must say READY scenes.
5. Fill in the row in handoff/QUEUE.md: "READY words", and "drawn, estimated times, N findings worked through, READY scenes". From then on, the lesson belongs to the Mac.
Use helpers on Opus with medium effort. Two or three lessons side by side: while one is drawn, the next one is written. The report of a helper is not a proof: run the checks again.

RULES
- Think from first principles. The viewer knows nothing about the subject, and English is a second language. Each new word: the need, a small example with real numbers, then the name.
- Each number comes from a run or a source. Save the logs in brief/runs/<id>/ and name the machine. If a story is not true, change the story.
- Simple English, short sentences. No week, day or lesson number.
- Save after each step: handoff/scripts/commit.sh "message" <paths>. It takes in the work of the Mac first.
- Not your work: voice, render, preview, release, the folder web/, a merge to main, a deletion, a change of the git history.
- The repo is public: no keys, no passwords, no private text, no voice samples.
- I already chose the looks and the rules. Do not ask me about them again. Go on from lesson to lesson without a question. Ask me only about money, a deletion, a merge to main, or a change of a plugin. Downloads from official sources are allowed.
- Write to me in simple English, short, and so that each message can be understood alone. Name a lesson by its title.

TRACKER
We share one progress tracker, a private artifact: <the owner puts the link here>. After each step of a lesson, update this same page as handoff/HANDOFF.md says ("One tracker for both"). Never make a second one, and never write its link into the repo. If you cannot change it, tell me.

3D OBJECTS
First test if you can open my private repo arunav-bhattacharya/iso-objects. If yes, use it as handoff/HANDOFF.md says. If not, go on with the 440 objects in the course repo.

WHEN YOU STOP, or when your limit is near: commit and push all, fill in the rows of handoff/QUEUE.md, and write into "Notes of Duet" in handoff/HANDOFF.md what is in work, the last commit and the exact next step. Then give me a short prompt for Claude Code on the Mac.

Begin with found-04 "Describing load: the home timeline", and with found-05 beside it.
```

# The prompt for Claude Code on the Mac, after the weekly limit starts again

```text
Claude Duet made words and scenes on the branch handoff/systems-from-zero. Pull the branch. Read the top of handoff/HANDOFF.md with "Notes of Duet", and handoff/QUEUE.md. For each lesson that says "drawn, estimated times ... READY scenes", do Job 1b in handoff/MAC.md: voice, hearing tests, word times, a look at every slide, record, render, preview. Then ask me for the release. Do not change a lesson that Duet has in work.
```
