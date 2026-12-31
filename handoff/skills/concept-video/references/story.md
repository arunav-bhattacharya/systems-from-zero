# The story

The viewer is a developer who is new to the topic. He knows an editor, a terminal, a database and GitHub. He does not know the words of the topic. The story shows him one normal job, and how the thing of the lesson changes it.

## One direction

The film never goes there and back between the software and the analogy. The blocks come in this order:

| Block | Steps | What it does |
|---|---|---|
| 0. The opening | 1 | A true scene that hooks: the problem happens, then its clear statement, the name of the topic, the promise (`opening.md`) |
| 1. The problem at work | 1 or 2 | One named developer meets this problem in the job of a normal day, with the real tools on the screen. Nothing that the opening said comes again |
| 2. The analogy, one time | 2 to 4, from step 3 to 6 | The same problem in real life and how people solve it. Each real part gets its place. Then it is over. It gives a sense of the topic, no more: 10 to 15% of the words, 20% at most |
| 3. The thing itself | 3 to 5 | Each part in one plain sentence: what it is, where it runs, what its job is. Then one trip from start to end. Say where a developer meets it: the tool, the file, the moment of the day |
| 4. The full job | 2 to 4 | The problem of step 2, solved: the question, who answers it, what comes back, a tick |
| 5. When to use it | 1 | Two or three questions with a clear answer. Say when something simpler is enough |
| 6. Dos and don'ts | 1 | Three or four of each, each with its reason |
| 7. The whole picture, your turn | 1 | The full drawing one time, and one thing that the viewer does today in the own project |

- 12 to 18 steps, 900 to 1,700 words, 5 to 9 minutes. The approved film has 17 steps and 1,800 words, because MCP has many parts.
- **One case in the whole film.** Names, amounts, dates, file names and numbers of issues agree in the opening, in step 2, in the full job and in the last step, in the words and in the pictures.
- **The order of real work:** the pull request is merged, then the issue is closed. The developer or the support person writes on GitHub, not the customer.
- After block 2, one or two sentences may look back ("Think of the clinic: the client is like the nurse"). No 3D scene of the analogy comes back.
- A lesson with no hidden mechanism (a setup, a review, a checklist) needs no analogy.
- A topic that another lesson teaches gets one sentence with the title of that lesson.
- Write the blocks into `story.json`, so that a check can read them: `"view": {"open": [1], "analogy": [3, 3], "back": [5], "job": [8, 12], "where": [2, 14], "when": [15], "dos": [16], "hard": {"local and remote server": [6, 7]}}`, or `"why_no_dos": "the reason"`.

## The daily work of this subject

The openings, the jobs and the screens come from the work of the person who learns this subject. Name it before the first story:

| Subject | The job of a normal day | Its screens |
|---|---|---|
| AI engineering | a bot gives a wrong answer, a prompt changes, an agent runs | the chat of the customer, Claude Code, a trace, an eval run |
| Systems and data | a replica is behind, a queue grows, a payment is there two times, a query is slow | a page of the app, a dashboard, a SQL console, a log, a query plan |
| The JVM | a counter is wrong under load, a thread hangs, the heap grows, a build breaks | an IDE, a test run, a thread dump, a profiler, GitHub |
| DevOps | a deploy fails, a pod starts again and again, a certificate ends, an alarm in the night | a pipeline, a terminal with the cluster, a dashboard, a pager, a pull request |

A colleague or a customer feels the fault first. That is the person of the opening.

## Where, how, when

[Owner, December 2026] Each video answers these questions, where they fit the topic:

- **Where** does a developer meet this? At least two real places: "in the log of your app", "in the settings of your coding assistant", "in the review of a pull request".
- **How** does he use it? The full job, with real commands and real code.
- **When**, and when is something simpler enough?
- **What to do and what not to do**, each with its reason.

## Break a hard idea down

Before you write, list the one to five ideas of the topic that a new developer finds hard. Build each one in this order, with one idea for each step and at most two new words for each step:

1. **The need** in one sentence. What goes wrong without it?
2. **The smallest example** from the work of a developer: one line of code, one row, one log line, one request, with its real input and its real output.
3. **One change** in the example, and what happens then.
4. **The name**, and the rule in one sentence.

A step that needs "and also" is two steps. If the film has no room, take a side topic out, never a rung of this ladder. Example, "a cut has no error": the app answers with a wrong date (need); the log says sent=6080 read=2051 (example); with five notes in place of twelve the two numbers are equal (change); this limit is the context window (name).

## From first principles

[Owner, 28 December 2026] A film with a better look and the same words was only "ok ok, not exceptionally good". "Ensure you dive deep into newer concepts and try to explain them from first principles standpoint wherever possible."

A definition tells the viewer what a thing is. He wants to see why it must exist, so that he can build it again alone. For each mechanism of the topic, go up this ladder, one rung in one step or less:

1. **What he knows for sure.** A fact that needs no new word: a program can only calculate with numbers.
2. **The simplest try.** What would a good developer do first? Take the same share of each word.
3. **It fails, with real numbers.** The mix has 0.30 thing and 0.26 action, so the word still means nothing. The number comes from a small program that you ran, and the viewer can run it.
4. **One change**, and only the one that the failure asks for. Then go back to 3: does it work now? Often the second try fails too, and this failure is the reason for the next part.
5. **The name comes last**, for a thing that the viewer already understands: "this list has the name query".
6. **The price and the limit.** What does it cost, and when is it not needed?

Test: take one part out of the explanation. If nothing breaks, the film did not say why the part exists.

**A calculation is an explanation too.** [Owner, 28 December 2026, about a film that had the right numbers] "The number calculation is still a bit rushed and little difficult to follow for some one new." "Why we are multiplying and calculating the score ... it all sounds more superficial, than actually understanding it ground up." "Don't worry about the length of the video ... They should be able to reason about the concept."

- **The question comes before the operation.** The viewer hears why he multiplies, adds, divides or rounds, and then the operation. Each one has its reason:

| Only the operation | With its reason |
|---|---|
| "One thousand divided by twenty-eight is thirty-five point seven." | "How many squares fit into one row? Divide its length by the side of a square: ..." |
| "Multiply the two lists place by place." | "Each weight says how much its number counts. So multiply the two lists place by place." |
| "Then add these four numbers." | "All four numbers together make one output, so add them." |
| "Round it." | "The file keeps only whole numbers, so round it." |
| "The point moves up again." | "They cost twice as much, so you need twice as many messages. The point moves up again." |

- **Numbers for the head:** 1 is yes, 0 is no, one row of four, one hundred messages. The large real number comes after the small one, with the same steps.
- **The result is a "?" first.** The viewer gets a moment to calculate it, then the number comes at its word.
- **A result that surprises gets its cause.** "Does it move twelve now? No. Good luck and bad luck partly cancel, so it moves only about six."
- **Length is free.** A film of 15 minutes that he understands is better than one of 8 that he must believe.

| A definition | From first principles |
|---|---|
| "Each token has a query, a key and a value" | Compare what each word is: "it" finds itself and "was", not "card". What a word is and what it looks for are two facts, so it needs two lists. What it gives is a third one |
| "Softmax changes scores into shares" | Divide by the sum. But a score can be below zero, and a share cannot. So first a function that is always above zero |
| "A model has many heads" | One round answers one question. More for "declined" is less for "card". So a second round, side by side |

- Write the small program before the sentences. Each number of the film is in its output.
- A wrong try is said as a try ("First try: ..."), and its result has the red sign. The viewer must never take it for the real way.
- Two or three tries for one topic. A concept that he knows from daily work (a dictionary, a cache, a queue) needs no ladder: use it as the known fact.
- Old steps that still fit keep their words, so their takes stay.

## Each new word gets its own step

[Owner, 27 December 2026] "You can do better in explaining what is a node, what is a cluster, what is a pod, what is a kubelet." For each word that carries the topic, one step with the word in its title ("What is a Pod?"), always in this order:

1. Why you need it (each server stands alone, so Sam must choose by hand).
2. What it is, in one short sentence (a thin box around your container, with a name and an address).
3. A small example that moves (three Pods, one node dies, new Pods come with new names).
4. What happens without it, or where it stops (without a kubelet, a server is only a server).

Say the everyday words too: server, container, image. After a new word the voice waits: `"more": {"1": 0.8}` adds 0.8 seconds after sentence 1. The speed of the voice stays. The film may get longer for this ("Its ok if the size of the video grows", 27 December 2026): a new word never comes in passing for reasons of length.

The film as a whole may also get longer: the first film with this rule has 22 steps and 13 minutes ("Its ok if the size of the video grows"). The limit of 12 to 18 steps is for a topic with few new words.

## One map of all parts

[Owner, 27 December 2026] "Maps all the components in one picture that can help internalize the concept", in the lesson and in the film.

For a system with five parts or more, one step shows all parts in one picture. It comes after each part has its own step and its name, near the end of the explanation and before the full job. It brings no new part.

- Three fields, and one word for each field that says what its parts do. For Kubernetes: ask (your command, the API server), decide (controller, scheduler), work (nodes, kubelets, containers).
- Each part has its known sign and the name from its step.
- The voice goes through the fields in the order of the work, one sentence for each field, and the field lights up.
- The map of the lesson page has the same three fields and the same words.

## One example goes through the full film

[Owner, 27 December 2026] "Explain further how an image is created with an example as well, how Docker fits in here."

What one step makes, a later step uses. Sam makes the image `bookshop:1.1` and stores it in step 8, and the same image runs in the cluster in step 17. Write the chain before the sentences: thing, step that makes it, steps that use it. A thing that comes from nowhere needs a step that makes it. A thing that nobody uses later goes out.

## The commands

- Each command on the screen has its words in the voice, in the same sentence: what it does, and why Sam needs it now.
- No command that the job needs is missing. Do the job one time from an empty folder and compare. On 27 December 2026 `docker tag` was missing, and `kind load` had no words. He asked to "close the small gaps".
- In the storyboard, mark the few commands that are typed letter by letter (`build.md`, "Terminals"). The voice introduces each of them, and it has enough words for one to two seconds of typing.

## Film, page and diagram do not repeat each other

If the video belongs to a lesson, the learner sees the film, then the diagram, then the text: the same person, the same job, the same names, but not the same sentences. The film tells the story: the problem, how it works, the solved job, the choice. Long lists, all options, prices and exceptions stay on the page. (`one-lesson.md` of the skill learning-site has the full table.)

## Clear and not clear

**So that anyone understands it.** Each of these rules comes from a place in the film that he did not understand:

| Not clear | Clear |
|---|---|
| "One server is near, one is far" | "A server on your own computer is called a local server" |
| Three new words in one sentence | One card for each word: name, what it is, its job |
| Two designs described one after the other | A table: one question for each row, then its two answers |
| "Tool, resource, prompt: ask who decides" | First what is needed (the payment, the rule, the same request again), then the thing that gives it, then its name |
| "The full job, step by step" as a chain of arrows | Five questions; for each one who answers, what comes back, a tick |

## Find the analogy

The analogy lends the viewer a place that he already understands, one time, before the parts of the real thing come. It works only when it is true.

First write the mechanism of the real thing in one sentence: not its topic, but what makes it work ("the tag travels with the package, so the reader can check who sent it"). The same sentence must be true in the analogy. This test removes more weak analogies than all the others.

Write each real part in a list. Next to it, write the person or the object that does the same job in real life. Then ask these questions about each step of the story:

1. **Can each action be drawn?** The film must show what the voice tells: who takes what, from where to where. If you cannot draw it with one person, one thing and one movement, tell it in a simpler way.
2. **Does this happen?** Not "can you imagine it", but "did you see it, or did it happen to you". A doctor sends blood to a lab with an order form: yes. An office worker crosses the street with a slip to three counters: nobody does that.
3. **Why does this person do it?** If the only reason is "because the software does it", the step is invented.
4. **Is each part there once?** One object for one real part. If two real parts need the same object, or one part has no object, look for another analogy.
5. **What is wrong with it?** Each analogy stops somewhere. Write down where, and let the video say it or stay away from it. A difference can be useful: a doctor refuses a strange line in a test list, and a model can obey it. That explained the risk better than any warning.
6. **Is it dull?** Good. A clinic, a kitchen, a library desk, a parcel, a building permit. An analogy that needs its own explanation is a second thing to learn.

### When it does not fit at first

| Case | What to do |
|---|---|
| The lesson has two or three mechanisms | Give the analogy to the one that the claim is about. Show the others flat, in steps of their own. If the claim needs two, tell him that it is two videos |
| A real part has no partner in real life | Leave it flat and say so in one sentence. Do not add an object for it. If more than a third of the parts have no partner, look for another analogy |
| The lesson compares two designs | The same part can stand in both, one time in each design. Draw the two in the same places of the frame, one after the other |
| The app does answer, but wrongly or in a different way each time | Then the opening is that wrong answer, on the screen, next to the true one |
| The site has more videos | Make one list of all the analogies first. Two videos of one family can share a place and a person (the same hotel reception). Two videos that are not of one family must not look alike |
| No recorded run of the lesson shows the effect | Run it and record it, or take the example that the lesson shows. Never type an output that nobody saw |

Compare two or three analogies and keep the reasons. When he does not like one, the reasons help to find the next one.

## The person

One person with a name (Nina). A second name only when the story breaks without it, and then the voice says who it is. Roles need no name: the doctor, the nurse. Each new app, place or person comes in alone and because the main person needs it. The person is a developer, also when an older film made the person a customer: Rosa does not sell hats, she writes the bot of the hat shop.

**A site with many videos has a small cast.** The owner's rule: a few people with common names that are easy to remember, and each one in two to four videos, never more. So make the cast before the stories:

- Count the videos and divide by four: 36 videos need nine people.
- Give each person one small world, and take the jobs of that person from it: Nina works on an app that pays bills, Emma on the booking app of a café. Then the viewer knows the person when the name comes back.
- The names are short and common, and each one starts with another letter: Nina, Tom, Alice, Emma, Grace, Max, Kate, Leo, Sam.
- Each person has the same hair, clothes and age in each video. Write the options of `Figure` one time and copy them.
- The person has the job at the start, and can be the patient or the guest in the analogy. The people who work there (the clerk, the nurse) stay without a name.
- Try to give one kind of worker the same job in all the videos. If the doctor is the model in one video, the doctor is not the code in the next one.

## The sentences

Use ASD-STE100 (the skill asd-ste100). The voice reads each sentence one time, so the viewer cannot go back.

- 20 words or fewer and 98 characters or fewer, active voice, simple present or simple past. No would, could, might or should. No -ing verbs, except in the name of a thing (embedding, fine-tuning).
- One word for one thing in the whole video. If it is a "tool", it is never a "function".
- Explain a technical word in the sentence that brings it in: "the client: a small piece of code that sends the messages".
- Write numbers in words. The picture can show the digits.
- Do not open a sentence with "Here is" or "There is": the cloned voice makes "here's" of it. Do not end a sentence on spelled letters (A P I): the voice swallows them.
- No week, day or lesson number, also not in a file name on the screen: show `harness.py`, not `w08/harness.py`.
- Do not talk about the video (only the promise says "In this video, you see ..."; no "as you saw") and do not praise the analogy.
- Do not name a brand to praise it. A product name says only which tool it is.
- A number, an output, a command or a menu comes from the lesson, a real run or the official documentation. Invented values get the small note "Example numbers".
- No contractions: "is not", "do not".
- Each sentence must have something to show. If you cannot say what moves or lights up at that sentence, take the sentence out.

## story.json

| Key | Meaning |
|---|---|
| `slug`, `lesson`, `title` | The file name, the lesson, the name of the video |
| `claim` | One sentence that the viewer can repeat. It stands under the video on the site |
| `idea`, `map`, `limits` | The comparison in three sentences, the pairs, and where it stops |
| `view` | The steps of each block (see "One direction"), the steps that say where a developer meets the topic, and the hard ideas with the steps that build them. `text` measures the share of the analogy from it. The step that puts the real parts on the screen does not count as analogy |
| `pace` | Only for one film that must have another speed than the site |
| `font`, `page` | Only for one film that must differ from the site: a font and a page colour |
| `steps[].title` | At most seven words, a claim or the topic of the step |
| `steps[].beat` | The mood of the score: QUESTION, PAIN, MAP, NAME, SHOW, BREAK, MORAL, RECAP. You can leave it out: then the first step asks, the last one comes home, and the steps between take turns |
| `steps[].shows`, `picture` | Flat, 3D or both, and what comes in at which word. He reads this, so write what he will see |
| `steps[].lines` | The sentences, in the form of the caption |
| `say`, `fine` | How the voice reads a word (`{"SQL": "sequel"}`), and words that the text check must accept |
| `open` in step 1 | `{"problem": "...", "topic": "...", "promise": "..."}` |
| `steps[].more` | An extra pause in seconds after a sentence: `{"4": 0.4}` |

Run `text`. It writes `STORYBOARD.md`, the file that he reads.

## Test it before he does

Give `STORYBOARD.md` to a fresh reader: a subagent that knows nothing about this work. Ask it: "You are a developer who is new to this. For each step, say in one sentence what you learned. Name each sentence that you had to read two times, each word that nobody explained, each place where the story jumps, each step of the analogy that nobody does in real life, each idea that needs a smaller example, and say where in your work, how and when you use this." Fix what the reader found, then show it to him.
