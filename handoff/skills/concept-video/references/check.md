# The check of a film, before it is made

A program finds overlaps and small text. It does not see that a story is false, that a key never moves from hand to hand, or that a problem has no sign. A person or a fresh subagent must look at every slide.

**Why before the render:** on the first site this check came after 160 films were made. Two checks before it had said "good". This one still changed almost every film, and all of them had to be filmed again three times.

## The procedure

1. **The maker looks.** After the drawing: `signs`, `slides`, `check empty scan`. Look at every slide with its sentence, and repair.
2. **A fresh checker** who did not make the film goes through the list below, slide by slide, repairs what is wrong and writes the record. One helper takes 8 to 10 films. The checker believes no earlier report.
3. **`record`** closes the check. It wants the seven lines, and slides that are newer than the last change. It writes the fingerprint of the film. If somebody changes the film later, the record is not valid any more.
4. **The gate.** `"records": "checks"` in `cv.json` (a folder next to it): `render` and `review` stop without a valid record. A pilot film has a record too. For a whole site the queue of films starts only when ALL records are there (`engine/check/site.py` names the missing ones): "When you have verified all of them, you can start doing the video rendering."
5. **After the render:** `frames` and `listen`; the speed is 199 words a minute, plus or minus 2%; `python3 engine/blink.py FILM.mp4` finds things that vanish for some frames (0 to 3 places are normal movements).
6. **Release in groups,** and look at samples of the finished films: the opening with no sound, one step in the middle, the end.

## The seven points of the checker

Run `slides` and read ALL sheets (4 to 5 for a film). Each picture is the END of its sentence. The steps of the everyday story have three: after 1/3, after 2/3, at the end. After a repair look again at the step only: `slides 3,7`.

**1. The stories are true to life.** A film has three: the opening, the everyday story, the work of the developer.
- Would this really happen, to such a person, at such a place, in this order? Would a normal person, a compiler, a test or a review stop it? Does each link cause the next one?
- Are the job, the tools, the prices and the times real? Does a bank, a clinic or a garage work like this?
- Does the everyday story show the same mechanism as the topic, and not only the same word?
- Do names, amounts, dates and file names agree in the opening, in step 2, in the full job and in the last step, also in the pictures?
- Often wrong: an issue is closed before its pull request is merged; a pull request with a number that was merged earlier; a clock of the phone that says 9:41 in the middle of the night; the customer writes on GitHub; a limit that does not fit the bill.
- A false story: first make it true with the picture (a label, a thing, another place). New words only if the words themselves are false or impossible: they cost a new voice.

**2. The analogy: the picture does what the voice says, at that word.** For each sentence: who does what, with which thing, where, how many, in which order?
- "He opens the binder": the binder is closed, then open. "She gives him the key": the key goes from her hand to his.
- A person who writes or takes something stands at that place, with the thing in the hands.
- Nothing is there before it is told, and nothing stays that is told to be gone.
- Each person of the story has a name or a job on a label, with a line to this person: "Clerk", "Guest".
- Said words stand in a bubble ("This door is blocked!").
- A movement that you cannot judge from three pictures: `motion 4,16,22,3`.

**3. A sign on each problem and on each explanation,** in every step from 2 to the end, also in "dos and don'ts" and "your turn". Ask for each sentence: does the voice state a problem (wrong, lost, missing, too slow, too expensive, dangerous, a limit)? Does it explain a thing (what it is, how it works, which part, a comparison, a number)? Then the picture shows it at that word: `references/signs.md`. If there is nothing to mark, draw a small label and mark it. `read open` names the sentences to look at first; the picture decides.

**4. The slides in general.** No text cut off or on another text. No empty picture while the voice explains. Code and terminal text fits its window. A failed line in a terminal is red and not green. The terminals: see "The terminals" below. No thing without a reason. A step does not start with an empty terminal or with three lone numbers: show the command or the pale questions. A developer beside cards is a round portrait, not a very small standing person. One file has one name in the whole film.

**5. The faults of the check before.** Look at each one again in the new sheets. "A helper said so" does not count.

**6. The signs that are there.** Each one on the right thing, at the right word, with the right meaning? Often wrong: a cross on a question, on a name or on good advice; a red mark on the cure ("the model never touches the database" is green); a frame that comes before its label; a sign that stays into the next sentence; a tick beside a word that is still red.

**7. The wishes of the owner.** Tick each one:
- a customer has a phone or a page; a developer with an AI has Claude Code in a dark terminal, or an editor; commands and logs stand in a terminal with the look of oh-my-zsh (an old film: black with green text); issues and pull requests look like GitHub;
- the person in the picture is the one to whom it happens, with the same face and the same name in every step;
- each told action is seen; a problem is red, the cure is green, the explained thing is marked;
- no week, no course day, no lesson number, no course folder in a command. A day in a story is right;
- each new word of the topic has its own step, and no word is used before it is explained; the camera stands still until its word, and nothing jumps when it comes back;
- each known thing has its known sign (Pod, node, etcd, container, database, queue ...): no two kinds share a picture, no plain block stands for a thing that has a sign, and no icon is there without a reason;
- nothing stands tilted, also not a rejected block or a page that fell; no crooked line, yellow only sparingly, nothing childish, no tiny text, no number with two meanings;
- the film goes from the problem to the topic; the everyday story comes one time; it ends with when to use it, dos and don'ts, and one thing to do today;
- the last picture of the opening shows the cure in green, and its large line is not red any more.

- a system with five parts or more has one map of all parts, after each part has its name; the example that starts the work goes through to the end.

## The terminals

Look at ALL terminals of the film, also the small strips (`chip`) and the terminal in the opening. Search the scenes for `term(`, `cmd(`, `typ(`, `chip(` and `T.cmd(`.

- **The old green.** In a film with `"terminal": "zsh"` no line and no strip is green on black. A `$` in a terminal means that a line was drawn by hand.
- **A command without its words.** The voice says what each command does, in the sentence in which it comes. No command that the job needs is missing.
- **A typed line that ends too late.** It is complete before the voice speaks about its result, and before the output comes. Look with `motion`.
- **Two cursors.** Only one line is typed at a time, and the cursor goes away after it.
- **Too much typing.** About four typed commands in a film of 13 minutes, 42 to 48 ms for a letter. No sentence got a pause because of one.
- **A line that is too long.** The prompt makes each command longer. The line ends inside the window, also in the opening.
- **A line without colours.** The second line of a command must be the same as in `commands.txt`.

## The faults that makers make most

From the records of 160 films that two checks had passed before. Read it as a maker, before you say "ready".

| Films of 160 | Fault |
|---|---|
| 160 | A sentence tells a problem or explains a thing, and no sign shows it: 5 in a film |
| 93 | The everyday story tells an action, and nothing moves or the thing is missing |
| 56 | A sign that was there had a fault: the wrong thing, the wrong word, too long, outside the edge |
| about 40 | A rejected, lost or fallen block stands tilted |
| about 25 | Many yellow blocks (one small yellow thing is fine) |
| 21 | A story with a small hole: an amount, a clock, a name or a number that another place in the film contradicts |
| about 20 | Red on something right or on something that is no problem: a cross at "No account number", a red "The app pays", the words of the cure in a red frame |
| about 15 | Two labels touch, or a sign lies over the edge |
| 13 | A person of the story with no name or job on a label |
| 12 | A course folder or lesson number in a command (`w08/run.py`) |
| 11 | A frame that comes before the words that it frames |
| 11 | An empty terminal, glass box or page for the first seconds of a step |
| 7 | A failed line in a terminal is written or lit in green |
| 6 | The pull request is still open when the issue is closed, or it has the number of an older one |
| 5 | Tiny text, or a very small standing person beside cards in place of a portrait |

## The second round: the opening against its own film

The opening is often drawn at another time or by another helper than the steps. Each of the two was right alone, and still 5 of 6 openings needed a repair. So when the panel is final, one more look at step 1 and step 2 together (`slides 1,2`, `read`, `panel`), against the full film:

1. **Facts.** Each word, number, name, date, amount and file name in the panel and on the screen agrees with the voice, with step 2, with the everyday story and with the last steps. A panel says "12 wrong answers" and the film counts 13 faults; "about 10 lines" and the film says 70; a file has another name.
2. **The cure is the one that this film teaches,** and it promises no more. A panel showed a "normal cleanup", and the film moves the texts to another store.
3. **At its word.** Often the answer stands on the phone one or two sentences before the voice says it, or the panel comes three sentences after the words that it explains. If the voice explains the cause in sentence 1, the panel comes in sentence 1.
4. **The signs tell the end of the story,** not a middle step: "An answer / No answer", and not "95% / 80%". Four words at most. "Expected" comes when the voice says what is right, "Wrong" when it goes wrong.
5. **Beside the title nothing says "wrong" any more.** In about 55 of 160 openings a red line or a red number still stood there. It gets neutral before the title comes, and green when the voice tells the cure.
6. **The title does not lie on the moving panel.** `scan` (`cross`) finds this and the red line.
7. **The object is right for the topic:** a developer understands at once why it is this one.

Add one line to the record after it, in the line `list:`: `opening against the film: fine | <what you repaired>`. Then `record` again.

## How to repair

- Smallest change first, and in the picture, because the voice exists. What does the film have already? Then the store (`iso.py find`), then a small new thing in the same look.
- The moment of a word: `on: 5, wait: '@opens'`; `off: '5@opens'`; `now: ['5@book']`. A thing on its way: `k.fly(id, moving, [...])` with `t = k.when(5, '@book', 0)`.
- One movement for one told action, 0.6 to 1 second. Do not make the picture fuller. If a scene is small and half of the page is empty, make it larger: a viewer on a phone must see the book.
- Text and cards stay inside x 80 to 1200 and y 90 to 646.
- Then `signs`, `check empty scan` and `slides` of the changed steps again.

## The record

A file `<records>/<lesson>.txt` with exactly seven lines, written as soon as the film is ready:

```text
story: true | true after: <what you changed> | NEW WORDS NEEDED: <old sentence, new sentence, why>
analogy: right | repaired: <sentence and what>
cues: <number of sentences that needed a sign and had none> added, <number> moved or taken away
faults: <n> of <n> gone | <which one stays, and why>
signs: <n> looked at, <n> changed
list: all ticked | <what was wrong, and what you did>
open: nothing | <what>
```

A record that says "right, 0, 0, all ticked" for every film is a sign that nobody looked: a usual film needed 3 to 9 new signs and one repair of its everyday story.

## The brief for a checker

> You are the last person who looks at these films before they are made: LIST. Read `references/check.md` and `references/signs.md` of the skill concept-video first. For each film: `slides`, read every sheet, the seven points, repair, the record. Be strict, look at every picture, believe no earlier report. Change only `signs.txt`, `scenes*.js` and `parts*.js` of your films, never the words of `story.json`, the engine or the shared files. No render, no voice, no git. Two films at a time at most; what takes longer than two minutes goes into the background. Report one line for each film, then the sentences that need new words, in full, then faults of the tools.

## Ask the checker for more than faults

Four questions gave the best sentences of the round of 28 December 2026 (91 films with new words). Put them into the brief:

1. **Calculate each number by hand**, also the ones that look simple. Would a viewer who counts the tiles, the columns or the tokens find another number?
2. **Does the film say why each operation is done, before it is done?** If not: the old and the new sentence.
3. **Where has a beginner the most trouble?** Name three places. For each one, the drawing shows the reason, or the voice gets a better sentence.
4. **Which neighbour films use the same thing?** The same thing has the same name and the same number there (one film said 125 tokens for the rules, the next one 110; both were wrong).

A count needs a saved output. If there is none, make the run again and save it, or the sentence goes out. Small models give other counts from run to run, so say "about", or name the range.

## Traps of the last rounds

- **A changed sentence can empty a full step.** A thing that waits for a word that is not in the sentence any more never comes (`2, '@token'`, and the sentence has "tokens"). After each changed sentence, read the line `[err]` of `check`, and look at the slides of the step.
- **A glass or a large plate that comes when other things already stand there comes from behind** (z minus). From the front (z plus 420), its back wall hid its own content for 0.4 seconds. When it goes, it goes back and fades; it does not fly up over a label and the title. A still picture never shows this: look with `motion`, and look at the finished film.
- **Terminal lines "as the tool writes them" were wrong again and again.** Each command runs for real, or it stands without its output and says "shortened" or "output not shown".
- **After the render, look at the finished film one more time:** short rows of pictures at each fast change, and the picture at the end of each new sentence. This found four faults that all checks before had passed. `render N` films only the repaired step.
- **A font change is a change of all films.** Look at each code text, not at some slides: on 27 December 2026 the plain "a" of Maple Mono Normal was missing only in lines whose letters stand nearer, and he saw it on the first page.
- **The frame check can take a movement for a flash** (a list that moves up by one line). Look at the frames one by one. When nothing is wrong, write the place into the list of known places. Do not film it again: it fails each time.
- **A check that waits for the network has no end of its own.** Give each check a time limit and one more try, or one page holds all the others.
- **Films go live in the order of the course.** Many are made at the same time, so the release takes a film only when all films before it are ready.
