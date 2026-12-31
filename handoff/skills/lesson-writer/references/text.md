# The text of a lesson

The reader has little time. The reader can act on a short sentence that names the action. The reader stops at a long sentence that hides it.

The shape rules below come from the (shape skill, not copied) skill (the action first, numbered steps, one next action, times in minutes, lists of five items or fewer, visible progress). The sentence rules come from `asd-ste100`. Where the two skills give different limits, use the shorter one.

## Contents

1. Shape
2. Sentences
3. Words
4. Results and limits
5. Time, dates and other lessons
6. A voice that a person has
7. Before and after
8. Text for a voice

## 1. Shape

- **Action or answer first.** The first sentence of a part is the thing to do or the answer to the question of the part. Background comes after it, if at all.
- **Numbered steps.** More than one action is a numbered list. A step has one action. A second action is correct only when it finishes the first ("Make the file, and run it"). Three actions are two steps.
- **Short lists.** A list has five items or fewer. Six items are two lists, or one item is not necessary.
- **Short paragraphs.** Six sentences or fewer, one topic. Most paragraphs have two to four.
- **The result is on the page.** After a step, show what the learner sees. Then the learner knows that the step worked.
- **One next action.** Each part ends with one line: `Next action: ...`. It names one thing that takes less than two minutes to start. One line, not a list of options.
- **No tangent.** A second idea that is interesting but not necessary goes to "Go deeper", or out.
- **Nothing to hold in memory.** Do not write "remember this for later". Say the fact again at the place where the learner needs it.
- **Bold is rare.** Two bold spans in a lesson at most. If all is bold, nothing is.

## 2. Sentences

| Rule | Limit |
|---|---|
| A sentence that describes | 25 words or fewer |
| A sentence that tells the learner to do something | 20 words or fewer |
| Ideas in a sentence | One |
| Voice | Active. Name the actor: "The server batches your request." |
| Verb forms | Simple present, simple past, imperative, "will" for a later result |
| Not used | "has been", "is running", "would", "could", "might", "should" |
| Condition | Before the action: "If the light is red, stop the pump." |
| Contractions, dashes | None. Use a comma, a colon or a new sentence. |

- Use "can" for what is possible and "must" for what is necessary.
- Keep the articles and the verbs. "Run the file" is correct. "Run file" is not.
- A word that ends in -ing is good as a noun ("sampling", "a warning"). As a verb form, change it: "Before you start", not "Before starting".
- A pronoun points to the nearest noun, or the noun comes again.

## 3. Words

- One name for one thing, all through the lesson. Do not change "token" to "piece" and then to "unit" for variety.
- Explain a new term one time, in one sentence, at the place where it first comes. Put it in Terms too.
- Use the short word.

| Do not write | Write |
|---|---|
| utilize, leverage | use |
| in order to | to |
| prior to | before |
| commence | start |
| additionally, furthermore, moreover | also, or a new sentence |
| ensure | make sure that |
| a few minutes, a while | 3 minutes |
| etc., and so on | the full list |
| delve, robust, seamless, crucial, pivotal | the plain fact |
| basically, really, actually, of course, note that | nothing |
| In this section, we will | the first fact of the section |

- No idiom and no phrase with two meanings. A reader who learned English as a second language reads this text.
- Never name the style of the text. No "in plain words", "simple English", "put simply", in a title, a lead or a footer. Write simply and do not announce it.
- A title is short and simple. A figure title is a claim.

## 4. Results and limits

- Give the measured result, with the number and the unit: "On the test Mac, ` due` came up 739 times of 1,000."
- Say where it comes from: a run on the test computer, or a source with a link.
- Say what can be different: "Your tokens and numbers can be different."
- Say what the result does not prove: "The number is the confidence of the model. It does not measure accuracy."
- If a run did not confirm an old claim, the lesson gives the new result. Do not keep a claim because it sounds right.
- A fact about a paid service that you did not test is written as a fact from its documentation, with the link.

## 5. Time, dates and other lessons

- No calendar date and no weekday of the course. No "next week", "last week", "the previous lesson".
- No "Week 8" and no "Day 5". Name the lesson by its title or by its subject: "the lesson on tokens".
- A date that is a fact of the subject stays: a release date, a version string, "in 2026" for a change in an API.
- A weekday inside a story is good: "The test passes on Friday. The test fails on Monday."
- The goal of a lesson never has a lesson id.
- Give each time as a number of minutes.

## 6. A voice that a person has

The sentence rules do not make the text flat. These things keep a person in it:

- **One example through the lesson.** The lesson on temperature keeps one case: a test that passed on Friday and fails on Monday. Each part comes back to it.
- **The question of the learner.** "Why a log?" "Which method do chat apps use?" Ask it, then answer it in the next sentence.
- **A real number that surprises.** "The model reads about 11 times as fast as it writes."
- **A plain statement of a limit.** "Temperature 0 is no promise."
- **No balance by habit.** Do not close a part with a sentence that weighs two sides and says nothing.
- **No list of three by habit.** Use the number of items that the content has.
- **No "not X, but Y" by habit.** Say Y.
- **An opinion where you have one.** "Build the request for each provider" is better than "there are several approaches".

## 7. Before and after

Before (a part of an old lesson):

> In this section we will look at how tokenization actually works. It's important to note that the tokenizer has been designed to split text into subword units, which might seem strange at first, but in order to understand costs you should really get familiar with it.

After:

> A tokenizer splits text into tokens: small pieces with ID numbers. You pay for each token, so count tokens before you send a long text.
>
> Next action: run the box below, and count the tokens of three sentences.

Before (a step):

> Open the file, set the temperature to 0 and then run it a few times and see what happens.

After:

> 1. Open `w02/repeat_check.py`, and set `RUNS = 10`.
> 2. Run `uv run python w02/repeat_check.py`.
> 3. Write the number of different replies.

## 8. Text for a voice

A tour, a narration or a video script is heard, not read. These rules come on top:

- Write each number in words: "forty-seven percent".
- No symbol, no code, no address.
- Do not start a sentence with "Here is" or "There is". The cloned voice says them badly. Start with the subject.
- Do not say where the video sits in a series. No week, no day, no "the last video".
- One sentence names one object. That object is the one that the picture highlights.

Run the check with `--spoken` on such a file.
