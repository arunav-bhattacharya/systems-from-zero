# One lesson: film, page and diagram belong together

[O] The owner approved this form with "Reranking" and then with "What MCP is" (AI Engineer from zero, December 2026), and asked for it on
all lessons. A reader who sees one of the three knows where he is in the other two.

| Thing | What it is |
|---|---|
| The page | 4 to 8 parts. Each part answers one question, and its answer raises the next question |
| The film | One film with chapters. One chapter for each part, in the same order (`video.md`) |
| The diagram | The map of the page: one step for each part, with the same name (`stage.md`) |

All three tell the same job of the same developer, with the same names for the person and the parts. The opening of the film can show a customer:
that person has no name, and the developer comes in step 2.

## Each one has its own work

[O] "The whole video, lesson, stage should feel like one cohesive learning experience without repeating stuff" (December 2026). The learner has
all three on one page. The names, the person and the example are the same; the sentences are not.

| | Its work | Not its work |
|---|---|---|
| Film | The opening scene that hooks and states the problem, then the story: the problem at work, one short comparison, how the thing works, the solved job, the choice | Long lists, all options, prices, exceptions |
| Diagram | The map: where each part runs and what moves between them, one move for each beat | Definitions, rules and numbers that the page explains |
| Page | The work at the desk: commands, code to run, exact numbers, exceptions, sources, "Try it" | The story told again |

- A part of the page opens with the result of its chapter in one or two sentences, for a reader who does not watch. Then it goes on with new things.
- A fact has one place on the page. Later parts use it and do not explain it again. A topic of another lesson gets one sentence and a link.
- **A drawn figure next to a picture of the film needs a reason.** Each part has a picture of its chapter. If a figure shows the same questions, bars,
  numbers or case, take the figure out, and write the one fact that only the figure had into the text. It stays only if it shows something new: the
  order of the messages, both cases side by side, one more measure. Write the reason next to the figure (`"why"`), so that a check can ask for it.
  On the first 7 lessons, 13 of 22 old figures went out this way.
- `python3 scripts/repeat.py film.txt diagram.txt page.txt` counts the sentences that say nearly the same. Limits: page and film 15%, diagram and page
  25%, diagram and film 25%. Do not dodge it with other words for the same thing: take the sentence out, or put something new in its place.

## One example goes through film, page and diagram

[O] 27 December 2026: "explain further how an image is created with an example as well, how Docker fits in here".

- What one step makes, a later step uses. Sam makes the image `bookshop`; the same image runs in the cluster some steps later. Film, page and diagram use the same names for it.
- A thing that the lesson uses gets its own explanation: what it is, how it is made, who does which job (a small table), a figure, and a box in which the reader makes one.
- Each command on the screen has its words in the voice. No command that the job needs is missing.
- The terminal has the same look in the film and on the page: oh-my-zsh with the Fast colours. The folder in the prompt is the folder of the example (`terminal` of the part, `record.md`).
- A lesson about a system with five parts or more has one map of all parts, in the film and on the page, after each part has its name.

## Where, how, when, and hard ideas in small steps

- [O] Each lesson says **where** a developer meets the topic (at least two real places: a tool, a file, a moment of the day), **how** he uses it (the
  full job with real commands and code), **when**, and when not, with dos and don'ts where they fit.
- [O] The comparison with real life only gives a sense of the topic: 10 to 15% of the words of the film, 20% at most, one time.
- [O] List the one to five ideas that a new developer finds hard. Build each one in small steps: the need, the smallest example with real input and
  output, one change in it, then the name and the rule. The film shows the idea, and the page has a second example that the reader runs.

## The order of the work

1. **An audit of the lesson**, five lines: what is there now, what is missing for a developer, the job that the story shows, the steps to keep
   and to change, the number of sentences.
2. **The story of the film** (`concept-video`, `references/story.md`). It decides the parts.
3. **A fresh reader** who does not know the topic reads the storyboard. Repair what the reader did not understand.
4. **The page.** Same parts, same names, same example. Add what the story needs and the text does not have: where a developer meets this, when to use
   it, dos and don'ts, each new fact with its source.
5. **The diagram.** If the parts keep their names and the words stay right, leave its words as they are, because their voice exists already.
6. **A fresh reader of the whole lesson**: film text, diagram text and page text in one file, part by part. Ask: "What did you read two times? Which idea
   is not clear, and which small example do you miss? Where in your work do you use this, how, and when not? Where does it jump?" Repair it.
7. **The check that they belong together**, by a script: the parts use all steps of the film in order, the picture of a part comes from its own
   steps, the diagram has the same names, the blocks of the story are in the right order, no more than two sentences look back.

## The page

- `lead`: the problem in clear words, who has it, why it hurts, in at most 40 words, no riddle. It is the same problem as in the opening scene of the film, in other sentences. `goal`: "By the end, you can ..." in at most 25 words.
- The names of the parts have 2 to 5 words and say the subject.
- The film shows the main path. Details, exceptions, labs, code files, prices and the quiz stay on the page. The course does not lose content because
  the film is compact.
- The comparison with real life stands in one box, not in each part.
- A table has at most three columns: a phone shows no more.
- "When to use it" is a short list of questions with a clear answer. "Dos and don'ts" gives a reason for each line.
- If another lesson has the topic, link to it and leave the topic out.

## In numbers (AI Engineer from zero)

A film has 12 to 18 steps and 5 to 9 minutes. A writer (one subagent) does film, page and diagram of
one lesson, and takes the next lesson while others check. Films run in a queue behind the gate of the record.
