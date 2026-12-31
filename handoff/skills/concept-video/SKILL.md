---
name: concept-video
description: Make, redo or check a concept video (a narrated MP4 of 5 to 15 minutes that explains one idea to a developer who is new to it) in Arunav's approved style. The story is a developer's daily work with real tools (terminal, editor, GitHub, logs), a real-life analogy comes one time near the start in soft 3D, and the film ends with when to use the thing, dos and don'ts. White page, Google Sans Flex, soft cards in a calm Apple look, terminals as in oh-my-zsh, each object appears at its word, and red and green signs show what is wrong and right. Use this skill whenever he asks for a concept video, a lesson video, an explainer, a story video, an analogy, an opening scene, a thumbnail, a storyboard or a check of slides, or says that a video is too vague, too long, childish or hard to follow, or that the picture does not show what the voice says, also when he names no style. For a video it wins over explainer-video, isometric-lesson-diagrams, venkat-style-video and the video chapter of learning-site.
---

# Concept video

A concept video explains one idea so well that a developer who never read the lesson can say it back and use it at work the same day. The rules here are the corrections that Arunav made on more than 160 films. Follow them before your own taste.

## The one lesson of 160 films

All 160 films of the first site were made, and then somebody looked at every slide. The faults were on almost every film: a sentence told a problem and nothing was red, a person "gives the key" and no key moved, a block stood tilted. All films had to be made again three times. So:

**The check comes before the first render.** Look at every slide with its sentence (`slides`), let a fresh checker do the same, write the record, and only then make the film. With `"records"` in `cv.json` the engine refuses to render a film without its record. The procedure: `references/check.md`.

## The style, so that you do not guess

Look at the pictures in `assets/frames/` first: `0-the-opening.jpg`, `panels.jpg`, `slides.jpg` (steps 1 to 5 of a good film, each sentence with its picture), then the numbered ones. They are the style; the words only describe it.

- **The opening hooks and states the problem.** A drawn person in a real place, the screen of this person, large, and, only where the cause is hidden, "Behind the scene": a drawing of what really happened. Two signs say "Expected" in green and "Wrong" in red. Then come the name of the topic and the promise, and the drawing shows the cure in green (`references/opening.md`).
- **Each opening has the shape of its own topic.** No common card. "I don't like to have the same template for all of the opening scene to look the same." A chip, a conveyor belt, a chart of the sky, a contract. No shape comes two times on a site (`references/panel.md`).
- **The work of a developer is the story.** From step 2 on: one developer, one concrete job, the tools of a normal day: an issue, a terminal, an editor, a database, a pull request, a trace. Real products have their name and their logo.
- **The analogy comes one time,** in 2 to 4 steps near the start. Then the film stays with the software: "it can just go in one direction, not back and forth".
- **Two worlds, two looks.** The real software is flat: windows, cards, code, tables. The analogy is soft 3D: a room, people, round corners, a thick base, a soft shadow (`assets/objects.jpg`).
- **The picture shows what the voice says,** at that word: who, what, where, how many.
- **Signs say what is wrong and what is right:** red with a cross, green with a tick, blue for the thing that is explained (`references/signs.md`).
- **Known things have their known sign.** A Pod, a node, etcd, a container, a database or an agent looks as the industry knows it, each kind with its own Apple-style tile (`assets/frames/known-things.jpg`). "Use appropriate images and not one size fits all" (`references/style.md`).
- **Professional and calm.** White page with a breath of blue, wide margins, near-black text, muted deep colours, a soft shadow for each card, straight lines. A terminal looks like oh-my-zsh: near-black, light text, a green arrow, the folder in cyan, and commands in the colours of fast-syntax-highlighting. Code stands in a dark editor. An arrow that turns is one smooth curve. Yellow only sparingly.
- **Three fonts:** Google Sans Flex for all text, Hanken Grotesk only in the panel of the opening, Maple Mono Normal with joined signs (`->` and `!=` are one sign) for code and terminals. The font file is in the engine.
- **People are drawings from a fixed set** of about 50: large in the opening, a round portrait next to cards and code, standing in the analogy (`references/people.md`).
- **Titles** have the colour of the hero title, 36 units. The corner says "4 of 16", without the word Step.
- **One big picture, with a camera.** The picture of the full system stays the same; for each new word the camera goes in, explains, and comes back out. Each new word has its own step (`references/style.md`, `references/story.md`).
- **It grows.** The first sentence shows one or two objects, each new one comes at its word, and the last picture of a step tells the whole step without the voice.

Older videos on his sites are isometric from the first frame to the last, or off-white with light code panels. Do not copy them. A site can also hold an old copy of this engine: use the engine of this skill. `references/style.md` has the exact values.

## The order of the work

A wrong story costs a full film, a wrong sentence costs a minute.

1. **Read the lesson.** List the claim, the parts of the real thing, each number with its source, and where a developer of this subject meets it on a normal day.
2. **Write the storyboard** (`references/story.md`). Test the opening against real life first (`references/opening.md`).
3. **Give it to a fresh reader** (a subagent that knows nothing about it), and repair what the reader did not understand.
4. **Show it to him and wait for his OK.** `pdf` makes a PDF with the last picture of each step. For many films: one pilot film, his yes, then the list of all stories and shapes (`references/setup.md`, "Many films"). After his yes for a site, go on without asking for each film.
5. **Voice, then pictures** (`references/build.md`). The pictures are timed to the spoken words.
6. **Signs** (`references/signs.md`), then **look at every slide yourself**: `slides`, `check`, `empty`, `scan`.
7. **A fresh checker** goes through the film with `references/check.md`, repairs it and writes the record.
8. **Render, measure, publish.** Look at the frames, `listen`, and `blink.py`.
9. **Give back.** New objects go into the shared store. The page of the lesson follows the film: same parts, same order, same example (skill learning-site).

## Commands

`CV` is `engine/cv.py` in this skill; `DIR` is the folder of the film (`story.json`, `scenes*.js`, `signs.txt`, `commands.txt`).

```bash
python3 $CV DIR doctor          # what this computer has and what is missing (references/setup.md)
python3 $CV DIR new             # a folder with a story.json and a scenes.js to fill in
python3 $CV DIR text            # check the words, write STORYBOARD.md for the reader and for him
python3 $CV DIR pdf             # the storyboard as a PDF with pictures, before any voice
python3 $CV DIR voice time      # record the voice, set the pace, find the time of each word
python3 $CV DIR build           # the page again; it stops when a command of the scenes is not in commands.txt
python3 $CV DIR people          # who of the fixed set plays each person without a name
python3 $CV DIR look 3          # stills of step 3 -> look.png; after each step that you draw
python3 $CV DIR motion 1,12,15  # frames of a movement in step 1, second 12 to 15
python3 $CV DIR panel           # the opening from its panel to its end, 16 pictures
python3 $CV DIR signs           # signs.txt -> the red, green and blue signs, one picture for each
python3 $CV DIR slides          # every slide with its sentence, on the clock of the film
python3 $CV DIR read open       # sentences with nothing to see, or a problem with nothing red
python3 $CV DIR check empty scan   # late objects, overlaps, small text, empty cards, tilted things, large yellow areas
python3 $CV DIR record          # closes the check: the seven lines of the checker and the fingerprint of the film
python3 $CV DIR keep 3,4 render 2,8      # a change of the look: steps 3 and 4 come out of the finished film, steps 2 and 8 are filmed again
python3 $CV DIR render frames listen   # the film, frames of it, and the sound against the words
python3 $CV DIR publish         # the film for the site, with .vtt, poster and .json
```

`example/` is the full source of an approved video, from the time before the openings of today: read its `story.json` before you write a storyboard, and its `scenes*.js` before you draw. Openings: `example/opening-screen/`, first `own-shape.js`.

## What he asked for, and what he refused

**Do**
- Open with the problem itself, in a scene that a viewer wants to go on watching, and say it in one clear sentence. "The person viewing the video should get hooked into it."
- Tell only what can happen. "It is a wrong example": code that calls a function that does not exist never goes live.
- Show each told action. "It says Grandfather takes a book in the lap and reads, but nothing like that happens."
- "Ensure you give visual cues whenever you are explaining something or explaining a problem."
- Show the screens that the viewer knows: a customer has a phone or a page, a developer with an AI has Claude Code in a dark terminal or an editor, an issue looks like GitHub.
- Give each card and label the calm Apple material (`skin.js` does it): round corners, a hairline, a soft lift.
- Give the central thing of the lesson a body: a 3D diagram of glass and solid blocks in the steps that explain it, straight, each part moves at its word.
- Say where a developer meets the topic, how he uses it, when, and when something simpler is enough.
- Build a hard idea in small steps: the need, the smallest example with real input and output, one change, then the name.
- Explain each newer concept from first principles: a known fact, the simplest try, its failure in real numbers, one change, and the name last. "Dive deep into newer concepts" (`references/story.md`, "From first principles").
- Say why, before each operation: the question first ("How many squares fit into one row?"), then the division. Numbers for the head, a "?" before each result, and as much time as it needs. "They should be able to reason about the concept."
- Say each part in one plain sentence first: what it is, where it runs, what it does.
- Show the full job as questions: the question, who answers it, what comes back, a tick. Compare two things one question at a time.
- For a system with five parts or more, show one map of all parts after each part has its name: three fields, three words. "Maps all the components in one picture" (`references/story.md`).
- Let one example go through the full film. What one step makes, a later step uses.
- Give each command on the screen its words in the voice, and show each command that the job needs.
- Type a command letter by letter at a few good places, about four in a film of 13 minutes. "Don't do it everywhere." "Don't make the animation slow because of this." "Not too fast, do it in a way so that it is easy on human eyes to follow it" (`references/build.md`, "Terminals").
- End with when to use it, dos and don'ts with a reason, and one thing to do today.
- If another lesson has a topic, name that lesson and leave the topic out.
- Speak at about 200 words a minute ("~200 (+/- 2%) words per min is good. Keep it that way"), with pauses of 0.7 seconds and short sentences. The player shows this speed as 1x.
- Put the quiet score under the voice. The viewer can switch it off, change its loudness and choose another one; the default is "Soft marimba AI 2". This one is mixed into the film itself, because a TV plays only the film.
- Make one film for each lesson, with chapters, sharp in 1440p. Its thumbnail is the end of its opening, with the name of the topic.

**Do not**
- Open with "Nina is a developer", a list of tools or a riddle.
- Let a developer get code out of a chat with bubbles, or show the developer with the phone of the customer.
- Go back and forth between the analogy and the software, or give the analogy more than 20% of the words.
- Say the same sentences as the page or the lesson diagram.
- Use vague pairs. "Far and near" was not clear; "on your laptop" and "on a computer of GitHub" is.
- Invent a step that nobody does, an output that nobody saw, or a person without a reason.
- Put a cross on a question, a name, a title or a right thing. A wrong sign is worse than none.
- Show a thing before the voice tells it, or leave it there after the voice says that it is gone.
- Let a card stand empty for more than 6 seconds, or show the finished drawing at the first sentence.
- Use one generic block for different things, or the same picture again and again.
- Tilt a thing, draw a crooked line, use much yellow, heavy fonts, thick outlines or very large objects: he called that childish. No tiny text, no strong shadow, no bright red.
- Say or show a week, a day of the course or a lesson number, also not as a folder in a command (`w08/run.py`).
- Write a number that can be read in two ways (`$700.000`).
- Use an Apple system font in a public film. The license does not allow it.

## When something is different

- **An old film** without `"style": 2` stays as it was. Each new film has `"style": 2` in `cv.json` or `story.json`.
- **An old film** without `"terminal": "zsh"` keeps its black terminal with green text. Each new film has the key: "It replaces the film in the lesson, and all later films get this terminal look" (27 December 2026).
- **No voice on this computer** (no Apple Silicon): do all steps except `voice`, and say so. The takes can come from another Mac: copy the folder `voice/`.
- **The words changed:** `takes` finds each old take whose words are the same, also when the step moved. Only the others are recorded.
- **The story is false and the voice exists:** first try to make it true with the picture. New words only if the words themselves are false.
- **A chat without tools:** do steps 1 to 4. The storyboard is the most valuable part, and it needs no computer.
- **The viewer is not an AI engineer:** keep the shape, and take the daily work of that viewer: servers, queues and dashboards; an IDE, a build and a profiler; pipelines, clusters and alarms; a nurse or a shop owner.
- **He asks for one picture or a page:** use origin-design-system.
- **He changes a rule:** his newest word wins. Write the change into this skill, so that the next site knows it.
