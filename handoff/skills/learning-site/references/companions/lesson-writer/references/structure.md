# The structure of a lesson

A lesson has a fixed set of pieces. The learner always finds the same thing in the same place, so the learner uses no attention on the layout.

## Contents

1. The pieces, in page order
2. Sizes
3. A part, with a real example
4. The box to do ("try")
5. The task
6. The questions
7. The time estimate
8. A hard idea in small steps

## 1. The pieces, in page order

| Piece | What it is | Limit |
|---|---|---|
| Title | The subject, in a few short words: "Tokens", "Next-token prediction and temperature" | No clever title, no colon chain |
| Problem | What goes wrong, who has it and why it hurts, before any detail. Clear words, no riddle | 1 to 3 sentences, 40 words or fewer. If the lesson has a film: the problem of its opening scene, in other sentences |
| Goal | "By the end, you can ..." | 1 or 2 sentences; each names something the learner can do; no lesson id |
| Before you start | The ideas from earlier lessons that this lesson needs | 1 to 3 ideas, one sentence each |
| Guess | One question before the text, about a real result that surprises | 4 choices, a reason with its source |
| Terms | Each new term with one sentence | 4 to 8 terms |
| Parts | The lesson itself: one concept in each part | 4 to 8 parts |
| Analogy | One picture from daily life, and where the picture breaks | 6 sentences or fewer |
| Worked example | The idea done by hand with small numbers | 3 to 6 steps |
| Code | Each lab file in full, with its path and its run command | From the lab file, not typed again |
| Common mistake | The usual mistake, where it shows, the fix | 3 to 5 sentences |
| When to use it | Two or three questions with a clear answer, and the case where something simpler is enough | 1 short table or list |
| Dos and don'ts | What to do and what not to do, each with its reason | 3 to 5 of each |
| Tie to real work | Where the learner meets this idea in the job: the tool, the file, the moment of the day | 3 to 5 sentences, two real places |
| Task | The work that proves the goal | 5 steps or fewer, up to 3 hints, one "done when" |
| Explain it back | A prompt and a model answer | 3 or 4 sentences |
| Recap | One sentence for each part | As many lines as parts |
| Check | Questions after the text | 3 questions, 4 choices each |
| Go deeper | Optional extras, with minutes | 1 to 3 extras |
| Sources | Each source that a fact comes from | Title and address |

A course can add a piece for its learner, such as a bridge to the stack that the learner already knows. Keep such a piece short and put it after the code.

**A lesson with a film.** Its chapters are the parts: the same names, the same order, the same person and case. Each part opens with the result of its chapter for a reader who does not watch, and then goes on with what the film does not have: commands, code, exact numbers, exceptions, sources. A picture of the chapter stands in the part, so a drawn figure beside it needs a new fact. A table has at most three columns: a phone shows no more.

## 2. Sizes

- A lesson of 40 to 45 minutes has about 1,800 to 2,200 words in its parts. Six parts is usual.
- A part has 250 to 400 words. If a part needs more, it has two concepts: split it.
- A redo is frequently half as long as the old lesson. Cut the sentences that do not help the learner act.

## 3. A part, with a real example

A part has this order:

1. The action or the answer, in one or two sentences. If the lesson has a film, this is the result of its chapter, for a reader who does not watch.
2. The explanation, in short paragraphs and short lists. A question that the learner has ("Why a log?") makes a good start for a paragraph.
3. The measured result, with its source.
4. The limit of the idea, stated plainly.
5. The figure.
6. One line: "Next action: ...".
7. The box to do.

The part below is from the lesson "Next-token prediction and temperature". It is shortened.

```text
Logprobs: how sure was the model?

Read the probability of each token, and you see how sure the model was. Some APIs give this
number as a logprob: the natural log of the probability.

Why a log? A very small probability, such as 0.00002, is hard to read and to store. A log
changes it into a simple negative number. Three values help you read logprobs:

- A logprob of 0 is 100%.
- A logprob of -0.1 is about 90%.
- A logprob of -2.3 is about 10%.

The figure shows a real case from the test Mac. The prompt was "Complete in five words: The
capital of Australia is". The local model wrote "Sydney, not Canberra." That is wrong: the
capital is Canberra. The first token, `Sy`, had only 47%, and `Can` was second with 25%. The
low number marks the guess.

The number is the confidence of the model. It does not measure accuracy. Before you trust a
threshold, compare it with labeled examples.

Next action: run the box below, and find the token with the lowest number.
```

What this part does:

- The first sentence is the answer. It does not say "In this part".
- The list has three items.
- The result is real, and the text says where it comes from.
- The text says what the number does not prove.
- The last line is one action that takes less than two minutes to start.

Its figure:

```text
Title:   The model wrote the wrong city, and its first token had only 47%
Lead:    The probability of each token of the answer "Sydney, not Canberra."
Caption: Measured on the test Mac at temperature 0. The second choice for the first token was "Can", with 25%.
```

## 4. The box to do ("try")

Each part has one box. The learner does it in 3 to 5 minutes, directly after the text.

```text
Title:   Read how sure the model was          Minutes: 4
Steps:   1. Open the Ollama app. Make the file `w02/first_logprobs.py` with the code of the box, and run it.
         2. Change the prompt to `Complete in five words: The capital of Australia is`. Run the file again.
         3. In each run, find the token with the lowest percentage.
Expect:  One line for each token, with its probability and the three most likely tokens. On the test Mac,
         the second run gave `Sydney, not Canberra.`, with `'Sy'` at 47% and `'Can'` at 25%. Your tokens
         and numbers can be different.
```

- Three or four steps. A step is one goal and has three sentences or fewer.
- "Expect" shows the real output, so the learner knows that the step worked. It also says what can be different.
- The minutes are a number.

## 5. The task

The task proves the goal. It uses the files of the try boxes, so the learner does not start from zero.

- Five steps or fewer. Each step ends with something to write or to see.
- The last step can include the commit.
- Hints: up to three. One hint can give the paid path as a choice, with its cost.
- "Done when": one sentence that the learner can test alone.

```text
4. Run `uv run python w02/repeat_check.py` with `RUNS = 10`. Write the number of different replies at temperature 0.
Done when: You can say what low and high temperature do to the odds, and why temperature 0 is still no
promise on a hosted model.
```

## 6. The questions

The guess comes before the text. It asks for a prediction about a real, measured result. The reason gives the result and its source.

A check question gives a case from real work that needs the idea. It does not ask for a definition.

```text
Your local ticket classifier returns the label token `fraud` with a logprob of -0.69. Auto-routing
needs at least 80% confidence. What must the code do?
- Route it automatically, because -0.69 is close to 0
- Send it to a person, because e to the -0.69 is about 50%      (right)
- Route it automatically, because it means 69% and rounds up
- Ignore the number, because logprobs work only on hosted models
Why: A logprob turns back into a probability with e to its power. e to the -0.69 is about 0.5.
```

Rules for each question:

- Four different choices of about the same length. The right one is not the longest.
- Each wrong choice is a mistake that a real person makes, with a reason that sounds right.
- Put the right choice in different positions across the questions.
- Do not write "option B" or "the last choice". The choices can move.
- The reason says why the right choice is right. It adds the rule, not only "B is correct".

## 7. The time estimate

Do not wait for a person to time the lesson. Add these numbers:

- Read time: the words of the parts at 130 words a minute (a study speed, not a skim).
- The minutes of each try box.
- 3 to 5 minutes for each task step.
- 1 minute for each question.
- The length of each video.

Round to 5 minutes. Say that it is an estimate.

## 8. A hard idea in small steps

A new developer stops at an idea when it comes with its name first, or when two new things come together. Build it in this order, with one idea in each step and at most two new words:

| Step | Question of the reader | Example: "a cut has no error" |
|---|---|---|
| 1. The need | What goes wrong without it? | The app answers with a wrong date, and the log shows no error |
| 2. The smallest example | What does it look like? | One log line: `sent=6080 read=2051` |
| 3. One change | What happens when I change one thing? | With five notes in place of twelve, the two numbers are equal |
| 4. The name and the rule | What is it called, and what do I remember? | The context window: text that does not fit is cut |

- The example is from the work of a developer: one line of code, one row, one log line, one request. Its input and its output are real.
- If a step needs "and also", make two steps of it.
- If the lesson has a film, the film shows this order one time. The page does not tell it again: it has a second example that the reader runs.
- No room? Take a side topic out, not a step of this order.

**Many new words at the same time.** A lesson about a system brings its words in a row (cluster, node, Pod, control plane). The owner, 27 December 2026: "it can be paced better for someone who is new to these concepts and terminology". Give each word its own step in the order above. After the words, show one map of all parts: three fields with one word each (for a cluster: ask, decide, work), and each part in its field. A system with five parts or more needs this map, and also a picture that the reader goes into: a press on a part shows two or three sentences and one real command.

**A thing that the lesson uses.** Do not send the reader to another lesson for a thing that this lesson needs to be clear. The owner, 27 December 2026: "can you explain further how an image is created with an example as well, how Docker fits in here". The part has four pieces: the files in full, the one command with its real output, a table with the job, who does it and where, and a box in which the reader makes the thing.

**One example, from the start to the end.** Write down what each part makes and which later part uses it. If a part starts a new example, ask why.
