# Choose the figure

Use this file every time a text needs a picture. It takes you from the text to one kind of figure, with a reason. Do it before you draw anything.

The method has five steps. Do them in order.

1. Decide if the text needs a figure at all.
2. Write the claim.
3. Mark the text: things, actions, numbers.
4. Ask the seven questions. The first "yes" gives the kind.
5. Check the size, then write the choice down.

## Step 1. Does this text need a figure?

A figure must show something that the words cannot show quickly. Draw one when the text has **relations**: things that talk to each other, parts of a whole, an order, a difference, or numbers to compare.

Do not draw a figure for:

| The text is… | Use this, not a figure |
|---|---|
| One fact, a definition, a warning, an opinion | a sentence, or a key idea block |
| A list of things with no relation between them | a list |
| Many items with the same few properties (4 rows or more) | a table |
| Code, a command, a file | a code block |
| One number | the number, in the sentence |
| Something that the last figure already showed | a reference to that figure |

A lesson part of about 300 words has one figure, or none. Two figures for one idea is one too many: choose the better one.

## Step 2. Write the claim

Write one sentence that says what the reader must see. It becomes the title of the figure.

- Good: "Same prompt, two runs, two different replies."
- Bad: "Prompt runs." (a topic, not a claim)

If you cannot write the claim in one sentence, the idea is not ready. Split it into two ideas, or read the text again.

## Step 3. Mark the text

Read the text and make three short lists.

- **Things:** the nouns that act or that are acted on (your app, the model, the prompt, the customer, a cache).
- **Actions:** the verbs between the things (sends, returns, stores, joins, checks).
- **Numbers:** every quantity (60 words, 3 retries, 40% cheaper, 200 ms).

Then count: how many things, how many actions, how many numbers. The counts help in step 4.

## Step 4. Ask the seven questions

Ask them in this order. Stop at the first "yes".

| # | Question | Kind | View |
|---|---|---|---|
| 1 | Must the reader **compare three or more numbers**? (sizes, costs, times, shares, a trend) | **Chart** | flat |
| 2 | Is the idea **one piece of text or data and its parts**? (a prompt, a request, a payload, a file, a config) | **Anatomy** | flat |
| 3 | Is it the **same thing in two versions**? (before and after, good and bad, with and without, option A and option B) | **Compare** | flat, two panels |
| 4 | Do two to four parties **talk in turns**, and does the order of the messages matter? (request and reply, a retry, a tool call) | **Sequence** | flat |
| 5 | Does **one thing move forward through stages**, or change state? (a pipeline, a build, steps of a process, a decision) | **Flow** | flat, left to right |
| 6 | Do the things **have a place**? (in front of, behind, inside, between, a layer, a trip through a system with four or more parts) | **System** | isometric |
| 7 | Is it about **how terms relate**? (a kind of, a part of, a family of ideas) | **Map** | flat, rare |

If every answer is "no", go back to step 1. The text most likely needs a table, a list or no figure.

The order is on purpose. Numbers come first because a number in a drawing is hard to compare. Place comes late because most ideas have no place, and an isometric scene costs the reader more effort. **Draw flat unless question 6 is the first "yes".**

### Words in the text that point to a kind

These words are signals, not proof. Use them to find the kind faster.

| Words in the text | Kind |
|---|---|
| percent, times, cost, tokens, ms, faster, slower, grows, drops, most, least | Chart |
| consists of, has parts, fields, sections, the format, a template, "the first line is…" | Anatomy |
| before, after, instead of, versus, without, with, better, worse, the fix | Compare |
| sends, asks, replies, returns, waits, retries, calls back, "then the model…" | Sequence |
| first, then, next, finally, step, stage, pipeline, becomes, turns into, if… then | Flow |
| sits between, in front of, behind, inside, layer, service, database, queue, "lives in" | System |
| is a kind of, type of, belongs to, category, family | Map |

### When two kinds fit

| The two kinds | How to decide |
|---|---|
| Sequence or flow | Count the parties. Two or more parties that answer each other: sequence. One thing that moves forward and nobody answers: flow. |
| Sequence or system | Does the reader need to know *what* is said, in order? Sequence. Does the reader need to know *where* things are and what they are? System, with numbered steps on the links. |
| Flow or system | A flow has no place: every stage is a box of the same kind. A system has different kinds of things (a person, a service, a store, a model). |
| Anatomy or compare | One text and its parts: anatomy. The same text twice with one part changed: compare. Anatomy can have a side column that says what goes wrong without each part. |
| Compare or chart | The difference is a number: chart. The difference is a shape, a word or a path: compare. |
| Map or table | Almost always a table. Draw a map only when the links between the terms are the point. |
| Chart or sentence | Fewer than three numbers: write them in the sentence. |

### Which chart

| The numbers show… | Draw |
|---|---|
| Sizes or a rank (cost per model, time per step) | horizontal bars, sorted, the value at the end of each bar |
| A change over time | a line |
| A share of a whole | one stacked bar, or a grid of 100 squares |
| Two numbers per item (cost and quality) | a scatter, with a name on each dot |

One bar or one point has the accent: the one that the claim is about.

## Step 5. Check the size, then write it down

A figure that is too full does not teach. Check these limits before you draw.

| Limit | If it is over |
|---|---|
| 7 objects at most (3 characters at most) | split into two figures, or group some objects into one |
| 5 steps at most in one view | make a step-through, or split |
| 4 parties at most in a sequence | join two parties, or draw a system |
| 4 words at most in a label | shorten the label; the detail goes to the caption |
| 1 accent | the one thing that the claim is about |
| 6 panels at most in a compare with many cases | choose the cases that differ most |

Then write the choice in one line, in your plan or in your answer to the user:

> **Fig. 2.** Claim: "Seven parts, and what goes wrong without each one." Kind: anatomy, flat. Reason: one text and its parts (question 2).

The user wants to see this line. It shows that the kind was chosen, not guessed. If the user names a kind, use that kind and skip the questions.

## Worked examples

| Text (short) | Marks | First "yes" | Kind |
|---|---|---|---|
| "You send the same one-line prompt two times. The first reply is three bullets. The second is a friendly paragraph." | 2 things, sends and replies, order matters | 4 | Sequence |
| "A good prompt has seven parts: role, task, rules, format, examples, context, input." | 1 text, 7 parts | 2 | Anatomy |
| "The customer writes a ticket. Your app joins it with the system prompt and calls the model. The engineer gets the summary." | 5 things of different kinds, a trip | 6 | System, isometric |
| "With a vague prompt the reply is long. With a format rule it is four labeled lines." | the same thing, two versions | 3 | Compare |
| "The text is split into chunks, each chunk becomes a vector, the vectors go into an index." | 1 thing moves through 3 stages | 5 | Flow |
| "The small model costs $0.25, the middle one $3, the large one $15 for a million tokens." | 3 numbers to compare | 1 | Chart, bars |
| "Memory can be short-term or long-term. Long-term can be facts or past events." | terms, "a kind of" | 7 | Map (or a table) |
| "Temperature sets how random the reply is." | 1 fact | none | No figure. A sentence, or a compare if the lesson shows two replies. |

## How to lay out each kind

All kinds use the same parts of the diagram kit (`references/diagram-kit.md`) and the same rules: 700 units wide, a mirror image about the centre line, a phone drawing, one accent.

| Kind | Wide drawing | Phone drawing | Example to copy |
|---|---|---|---|
| Sequence | Parties on top at the same distance from the centre. Lifelines down. Messages as tags on arrows, top to bottom. | The same, narrower. | `assets/example-figures.js`, figure 1 |
| Anatomy | One card on the centre line, one row for each part. Group labels on the left, notes on the right, the same room on both sides. | The card as wide as the sheet. Notes move to a legend. | figure 2 |
| System | Isometric floor. The main object on the centre line, pairs mirrored. Numbered steps on the links. | A smaller grid, link words in a legend. | figure 3 |
| Compare | Two panels of the same size, mirrored about the centre line. A small caps note above each ("Before", "After"). The same drawing in both; only the part that differs has the accent. | The panels one above the other. | no example yet: build it from `fBox`, `tag`, `note`, `link` |
| Flow | Three to five boxes of the same size on one line, the same gap, an arrow between each pair. The middle box (or the middle gap) on the centre line. | The boxes top to bottom. | no example yet: build it from `fBox`, `link`, `tag`, `step` |
| Chart | Horizontal bars from one base line, sorted. The name on the left of the bar, the value at its end. No grid lines, no box. | The same, narrower; a name can sit above its bar. | no example yet: build it from `el('rect')`, `note` |
| Map | The main term on the centre line, the others around it at the same distance. Dotted links ("belongs to"). | Top to bottom. | no example yet |

## If the visual-explainer skill is also installed

Its rules for *what to show* agree with this file: one claim for each figure, draw the mechanism and not only its name, give every number a picture, draw cases as small copies of the same drawing. Use those rules freely.

For *how it looks*, Origin wins on an Origin page: the Origin tokens, the Origin diagram kit, the seven kinds of this file. Do not mix in the other skill's kit, tags or themes. Use the visual-explainer page format only when the user asks for it by name.
