# Prompt for the project Systems from zero

Paste the text of the box into a new Claude Code session in `~/workspace/claude-code/systems-from-zero`. It replaces the prompt of 26 December 2026 (plugin learning-site, `start-prompt.md`).

```text
Redo this course in the quality of my courses "AI Engineer from zero" and "DevOps from zero": all 158 lessons, each with its page, its lesson diagram and one film with chapters. I already chose the looks and the rules. Do not ask me about them again. Do the sample first.
This prompt wins over the plugins and over the guides in the repositories. The only planned stops are STOP 1 and STOP 2 in section 6: do not wait after the plan, a storyboard or a first voice.

1. WHAT IS HERE
- Live site: https://systems-from-zero.ai-arunav.workers.dev (158 lessons, 17 tracks, 4 parts).
- Work on the branch redo/film-sample (not pushed yet). It holds a first sample, txn-07 "Two-phase commit": https://sample-systems-from-zero.ai-arunav.workers.dev/#txn-07. An older session asked me if this sample is a yes. The answer: the form is right, but it is from before my newest rules. Bring it to them (section 5).
- Guides here: brief/FILM.md (the form with a film), brief/LESSON2.md (the lesson record), DEPLOY.md. Correct them where this prompt says something else. The branch main holds the old site: never deploy from it.
- Reader: can write a small program, and is new to databases, networks, operating systems and distributed systems. English is a second language.
- Daily work, for the openings and the screens: a slow query, a late replica, a growing queue, a double payment, a full disk. Screens: SQL console, terminal, log, dashboard, editor, pull request.
- Stays: lesson ids, links, labs, quizzes, progress of the reader. Their content can get better. The older videos and their page stay until I say delete.
- Gone since the redo of 21 December: the interactive diagrams of the first version (169 step diagrams, 8 simulations; main still has them, and README.md says by mistake that they stay). Put into the story list which lessons gain by one.
- Not committed, leave as it is: videos/concept/ and labs/sim/.jqwik-database.

2. LOAD THESE PLUGINS, IN THIS ORDER
- learning-site (1.16.0 or newer): it leads. Use its page builder (assets/engine), its checks and its ledger. Start a new ledger (pieces.py --file): the old one here has the proofs of the old form.
- concept-video (3.9.0 or newer): each film. Read SKILL.md and all files in references/ before the first story.
- lesson-writer (0.5.0 or newer): the page. origin-design-system (1.1.0 or newer): the look and the figures.
- iso-objects: each 3D object. Search it first, draw only what is missing, and give new objects back.
- asd-ste100: all text and all spoken words. my-clone-voices: my Algieba voice.
Check the versions first. If one is older, tell me. Do not use the old engine copy in videos/concept.

3. LOOK AT THESE FIRST (only for reading: change nothing in the two other repositories)
- Live pages with their films: https://ai-engineer-from-zero.ai-arunav.workers.dev/lessons/w02d5/ (Attention, built from first principles), /lessons/w11d4/ (LoRA), /core/ (the playlist), and https://devops-from-zero-sample.ai-arunav.workers.dev/#d38 (Why Kubernetes, the look of terminals, code and known signs).
- ~/workspace/claude-code/devops-from-zero has the best working method. Read docs/session-changes.md (my words about the look), docs/stories/MAKE.md (writer, drawer, checker, and teaching from the ground; its "Not now" lines do not count here), BRIEF.md (the brief for a writer), g1.json to g8.json (the story list) and CLOSE.md (faults that others already found). Its model for teaching from the ground is videos/story/d69.
- Its tools are in redo/tools/. Copy the ones that you need into tools/ here. They are made for the ids d01 to d84: change the lesson ids, folders (videos/films here), ports, names of containers and the special cases for d38. Test each one on txn-07. Never run filmstore.py deploy or engine.sh as they are. The important ones: ready.py (gate before the voice and the film), concepts.py (who knows what), runbox.py (runs the commands of a page and keeps the output), cuecheck.sh, termcut.cjs, zshcheck.py, filmq.py and filmwatch.py (the lanes voice, time, render), m2.sh and far.sh (work on Mac 2), turn.py (places for heavy jobs), filmstore.py (films outside git), filmdiff.py, pagecheck.cjs, sitecheck.py, board.py and tracker.py.
- Fix one version of the film engine for the full round: copy the skill folder of the installed plugin concept-video into build/engine (not in git). Then run engine-words.py and engine-signs.py of DevOps on this copy: these repairs are not in 3.9.0, and they fit on it. A change of the plugin must not change films in the middle.

4. HOW TO TEACH (my most important rule, for film, page and diagram)
My words: "Think from a first principles standpoint and don't assume the reader knows things. Explain every new concept that you introduce from ground up." And: "Don't worry about the length of the video. The important thing is the concept should be crisp and clean to any novice who is learning the concept for the first time. They should be able to reason about the concept."
- Before a script, list each technical word, sign, tool and unit that it needs. A concept from an earlier lesson gets one sentence of reminder and a link. A new concept gets a step of its own, before it is used.
- The order for one concept: the need (something goes wrong), the smallest example with real input and output, one change in it, then the name, then the rule and its edge (when it breaks, what it costs).
- Before each operation, say why this one. The question comes first, and the viewer asks it too.
- Calculate slowly, with numbers for the head, one line at a time. Never only name a formula, a tree or a protocol. Examples of the level:
  - Majority: 5 machines, 3 must say yes. Two groups of 3 need 6 places, but there are only 5 machines. So one machine is in both groups, and it knows the first decision.
  - Partitions: the keys 0 to 19 on 4 machines (key divided by 4, take the rest). Add a fifth machine: 16 of the 20 keys must move. Now the viewer wants a better way.
  - Index: one page holds 100 keys, so three levels reach 100 x 100 x 100 = 1,000,000 rows.
  - Queue: 10 messages come in each second, 8 go out. After one minute, 120 wait.
- Each "must", "always" and "better" has its "because", back to a fact about disks, memory, networks, clocks or people.
- The length is free. No step repeats another one.

5. THE SAMPLE: txn-07 AGAIN, COMPLETE
- Film: keep the story of the café payment. Build up from the ground what it only names now: transaction, commit, log, crash, lock, prepared change, coordinator. Add the newest look: "terminal": "zsh" with the Fast colours, some typed commands, known signs for database, log and lock, the camera into one big picture.
- Page and diagram follow the new film: same parts, same order, same person, same names and amounts.
- The pages get the look of the two other courses, first only on the preview:
  - terminals as in oh-my-zsh (robbyrussell) with the colours of fast-syntax-highlighting, and the menu line "Commands in a terminal";
  - code and SQL in the editor of IntelliJ IDEA, theme Islands, with file tab and line numbers;
  - Maple Mono Normal with joined signs for code and terminals. A saved old default of a reader is dropped one time, each other choice stays;
  - the copy button gives only the commands or only the code.
- Draw one sheet with the known signs of this field, each kind its own, in one Apple style. The plugin has database, cache, queue, log, disk, memory, cpu, network, load balancer and more. Look what is missing, for example: table, row, page, index, B-tree, write-ahead log, transaction, lock, leader, follower, partition, broker, topic, consumer group, offset, snapshot, clock, stream, batch job. Real products (PostgreSQL, Kafka, Redis, MongoDB, Cassandra, Spark, Flink) get their logo.
- Preview: build, tools/filmcut.py, then `npx wrangler versions upload --preview-alias sample`. This does not touch the live site. Before my yes, never run tools/ship.sh or `wrangler deploy`.
- Test the preview at phone width, send me the link and the sheet, and stop.

6. THE ORDER, WITH TWO STOPS
1. A short plan, then the sample. STOP 1: wait for my yes.
2. The list of all stories, and no film yet. For each lesson: the problem from real life, who has it, the finished picture, the shape of its own drawing, the one comparison, the example that goes through the full lesson, its new concepts, and the numbers for the head. Test each story: can it happen tomorrow? Also: the concept list of the course (which lesson builds up what), a proposal for the 20 to 25 core lessons with their own playlist page, and what is missing or two times in the 158 lessons. STOP 2: wait for my yes.
3. Then all lessons, the core lessons first, then the order of the course. Do not ask between lessons. A lesson goes live as soon as it is ready and checked: page, diagram and film together.

7. ONE LESSON, FROM START TO END
1. Run the lab and each command of the page. Save the real output in git (brief/runs/<id>/), with the versions. A line that nobody saw does not go on a screen.
2. Write the script, the page and the words of the diagram. A fresh reader, who knows only the earlier lessons, reads them. Repair.
3. Gate: ready.py words. Then the voice of the film, about 200 words a minute, and the time of each word. Then the voice of the diagram and the sound for "Listen to this lesson".
4. Draw. Each object comes at its word. Then slides, check, empty, scan, signs.
5. A fresh checker looks at every slide with its sentence (references/check.md, also its four questions for a beginner), repairs, and closes the record. No render without a record that fits the files.
6. Render, listen, look at the finished film, publish, release, and compare the live files with the files here.
- After a small repair, render only the steps that changed.

8. FILM STYLE, IN SHORT (the plugin has the details, and it wins over older films)
- Opening: a drawn person with a true problem, the screen of this person, "Behind the scene" only where the cause is hidden, each with its own shape. Then the topic, the promise, the cure in green.
- One comparison with real life near the start, then real work on real screens. One example goes through film, page and diagram.
- The picture shows what the voice says, at that word. Red cross for wrong, green tick for right, blue for the thing that is explained.
- A value, a word or a sentence stays a plain block. No generic block for a known thing, and not the same picture again and again.
- A system with five parts or more gets one map of all parts, in the film and on the page.
- No week, day or lesson number. End: when to use it, when something simpler is enough, dos and don'ts, one thing to do today.
- Pictures of people: take a finished one of the plugin (67 places, about 50 people). Only if none fits, a new one with Higgsfield, after my yes to the number of pictures and credits. Never buy credits.

9. SPEED
- Use parallel helpers on Opus with medium effort: writers, drawers, checkers. Each one gets 4 to 8 lessons, its own folders, and the guides. Helpers do not use git, do not release, and their report is not a proof: run the check again.
- Use Mac 2 ("ssh mac2", 18 cores) for pictures, voice, renders and labs. It has Docker (Colima), but no JDK for the Gradle labs. My other courses also work on both Macs: use the same locks (~/.cache/afz-redo), look what runs before a heavy job, stop only programs that you started, and make no large copy while a voice records.
- If Mac 2 does not answer, go on here with fewer jobs.

10. RELEASE AND STORAGE
- A push to main does not deploy: there is no Cloudflare key on GitHub. The site goes live from this Mac with tools/ship.sh (wrangler). Repair these scripts before the first release, and test them:
  - cleanbuild.sh leaves web/video out, so a page is built without its film. It must see web/video/film.
  - ship.sh must run tools/filmcut.py (pieces of 8 MiB, site/filmjoin.js joins them) and commit web/film and web/scores.
  - Each deploy replaces all files of the site. So stop the release if a film that is live is missing on this Mac.
- The films stay out of git: in the AI course they made .git 75 GB large. So keep a second copy of each finished film on Mac 2, and compare the two. Watch the free disk space before each group.
- Release one lesson or a small group at a time, and one kind of change at a time. Do not change site files while a release runs. After each group, ask the live site for all 158 lessons: page, film, captions, voice of the diagram, search.
- The repository is public: no key, no password, no private address, no private text.

11. DECIDE ALONE, AND ASK ME
- Alone: stories after my yes to the list, words, drawings, order, repairs, commits, a push of the working branch, and each release after my yes to the sample and the list.
- Ask me, with all questions in one message: money, Higgsfield credits, a new host or Worker, downloads and installs, deletion, a merge to main, a rewrite of the git history, a change of a plugin.
- If I refuse something in the sample, repair it and show it again. A correction from me counts for all lessons, also for the finished ones.

12. REPORT
- One private tracker page with the state of all lessons (words, voice, drawn, checked, film, live). Update it after each group and send me the link.
- In the chat: a few short lines after each group. Say what is live, what is open, and what you did not test. Name a lesson by the title of its page.

Start now: check the plugins, read section 3, give me the short plan, and then make the sample.
```
