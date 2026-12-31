# The stage: the lesson diagram that tells the story of the page

Contents: the stage, the narration, the audio. The data format, the objects and the checks are in `stage-format.md`.

### First: does the lesson have a concept video?

[O] If it has one, the film tells the story, and the stage is **the map of the page**: one step for each part with the same name, 2 to 4 beats for each
step, one beat for each move, the software and the people of the same job. No story of its own, no comparison with real life, no definition that the
page gives. `one-lesson.md` has the rules, and they win over the seven lines, the word counts and the order of the narration below. What follows about
places, controls, numbers, captions, objects and audio holds for both.

### The stage of a lesson with no video

- It is the first thing under the head. One scene for the full lesson, one step for each part.
- **It is one story, not a list of summaries.** Test: read only the captions, from the first to the last. A person who did
  not read the page can say what went wrong, why, what fixed it, and where the fix stops.
- Write these seven lines before you draw:
  1. The place: where is the learner, and what does the learner want? ("Your shop, on its busiest day.")
  2. The people: one or two people with short names, the same to the end. ("Anna and Ben.")
  3. The stake: what goes wrong that a person cares about? ("The total of the evening is too low.")
  4. The search: what do you watch to find the cause? ("One sale, from near.")
  5. The first fix: it looks correct, and it fails. ("One pen, for one visit.")
  6. The turn: what do you change, and why does it work? ("The pen stays for the full sale.")
  7. The return: the first scene again, then the code of the learner. ("Who holds the pen in your code?")
- One chapter for each part, in the order of the parts. A chapter starts where the one before it ended, changes one thing
  in the scene, connects the picture to the code one time, and ends with a sentence that opens the next chapter.
- The story is made up, and the facts are not. Each result is in the lesson text.
- Each step has a title that is a claim, three short answers to three fixed questions (the third one is the risk), and a
  link to its part.
- Things stay in their places. A step shows, marks and moves them. That which moves is that which the part teaches.
- Controls: previous, play or pause, next, replay, slower, faster, voice, step dots, and the keys.
- Each number of the stage is in the text of the lesson. The stage adds no new fact.
- The scene is data in the lesson record. The player is one file for the full site.

### The narration

Order of the ideas, from the book voice:

1. Start from the scene that the learner sees, with the stake.
2. Let the plain way fail: the result that we expect, then the result that we get.
3. Give the picture first and the technical name after it.
4. Keep one story for the full stage: the same place, people and things.
5. Say the rule one time, after the step earned it. Say the limit of the fix.
6. End a step with a bridge that the story gives: "So the next morning, you buy one pen." Not "Next, we look at".
7. End the last step in the first scene, and then in the code of the learner.

Sentences: 20 words or fewer, active, one idea, no contraction. A step has 65 to 90 words, 28 to 40 seconds.

Write two texts. The caption has digits and code (`count++`, 1,604,271). The voice text has words ("count plus plus",
"about one point six million"). Vary the openers and the bridges between lessons.
Say each number in full, so that a listener cannot hear another number: money as "twelve point five zero", never
"twelve fifty"; an id digit by digit ("one one eight"); a clock time as people say it ("ten twenty"). A spelled acronym
("E T C D") needs a word in front of it at the start of a sentence, or the speech model can drop it. Use no accented
words such as "café" in the voice text: the checker flags them, so write "coffee shop".

### The audio

- A separate job, after all the stages are live. Until then each stage is silent, with no voice button.
- Algieba, made on the Mac of the owner with Qwen3-TTS on MLX. No service, no key. Another computer needs a set-up first.
- One MP3 for each step, made in one take. One channel, 24 kHz, 48 kbit/s, -16 LUFS. About 1 MB for a lesson.
- A file with the time of each sentence. The sentence that the voice says now has the full accent as its fill (`--accent`,
  with `--on-accent` for the text). The thing that it names has the same accent in the drawing. Test each accent.
- Check each file with two speech-to-text models. A difference counts when the two agree. Then a person listens.
- One voice run at a time. `site/stagevoice.py` has a lock for this.
- The server must answer a byte-range request with `206`. Safari usually does not play audio without it. Cloudflare
  static assets send the full file, so a small Worker runs first for the media folders.
- The address of the audio has a hash of the content, so the browser can keep the file for a year (`immutable`).
