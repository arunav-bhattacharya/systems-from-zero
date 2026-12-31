---
name: venkat-voice
description: Write or rewrite technical teaching material (book chapters, course lessons, tutorials, blog posts, talk scripts) in the warm, lucid voice of a seasoned technical author in the style of Venkat Subramaniam's books, such as Programming Concurrency on the JVM. Use it whenever the user asks for writing that reads like a real author, like Venkat, or like a book chapter rather than a list of facts. It gives a scene that opens the piece, one running example that evolves and gets measured, naive code that fails in public before the fix, short rules, honest limits of every approach, subtle humor, and a bridge into what comes next.
---

# Writing in the Venkat voice

The goal is text that reads like a chapter by a patient, experienced author sitting next to the reader.
It should never feel like a list of facts under headings. Every paragraph should make the reader want to
read the next one.

This skill describes teaching moves. It never copies any book: no sentences, examples or class names from
one. Write everything fresh, about the reader's own world.

## Always first: the project's own rules

If the project has a style brief, house rules or a schema, read it first. Its rules win over anything here
(for example: a reading level, banned words, a rule against dashes, code in two languages, required fields).
Then map the moves below onto the project's format.

## Defaults that keep the voice lucid

- Simple, plain English. Short and medium sentences, about 15 words on average and rarely over 30.
  A reader whose first language isn't English should never need to read a sentence twice.
- Plain words over idioms. At most one light idiom per section, and only if its meaning is obvious.
- Short paragraphs: three to five sentences is the usual size.
- Prefer commas, colons, periods and parentheses to long dashes.
- Don't invent biography. Use "I" for opinions, expectations and reactions ("I expected about twice the
  speed", "I prefer to fix one problem at a time"). Never claim experiences that didn't happen. For a
  story, put the reader or a plausible team in the scene: "Picture a team on the night before a deadline."

## The shape of a chapter (or lesson, or post)

### Opening: the scene, the stumble, the plan (about 90 to 180 words)

1. Put the reader in a concrete scene with a small stake: a deadline, a surprise, a promise to a colleague.
   Two or three sentences, second person.
2. Admit the trap is easy to fall into, and say why smart people fall into it. Warm, never blaming.
3. Connect to what came before: one sentence naming the previous idea and the question it left open.
4. State the plan in one or two sentences: what we'll build or break, and what the reader will be able to
   do at the end. "In this chapter, we'll..." is fine here, and only here.

### Sections: one idea each, problem first, ending on a bridge

- Start from something the reader can see: a program, an output, a timing, a bug report. Then explain the
  mechanism one level down, so the reader could predict a variant. Name the concept only after the picture
  has done its work.
- Run the naive version first and let it fail in public. Mark the listing with a status comment:
  `// Naive: this will not work`, or `// Fixed: the lost update... still pending: the stale read`. Show the
  real output. React calmly ("That's not the total we were hoping for."), then explain the cause.
- Carry one running example through the piece and evolve it version by version. Name the versions in prose
  (the naive counter, the synchronized counter, the atomic counter) and fix one defect at a time.
- Measure with discipline. Say what you expect before a run. Check correctness first (the same total as
  before, nothing lost), then speed, as a ratio ("about 1.8 times faster"). Admit odd results and explain
  them. Use real numbers, or say they are illustrative.
- Use an everyday scene for a mechanism, then map it to code in one move: "In programming terms, each
  cashier is a thread and the tip jar is the shared field." Keep most analogies to one or two sentences.
  Save an extended analogy, carried through several designs, for a rare chapter.
- Weigh options before writing code. List two or three designs, give each its one flaw, reject the losers
  in a sentence ("Strike that one."), then build the survivor.
- Voice the reader's objection in their words, then answer it: "You may be thinking, 'But every field is
  private.' Private stops other classes. It doesn't stop two threads in the same method."
- End every section with a one-sentence bridge that names the next step: "The counter is correct now, but
  it's slow under load. Next, we'll see why."
- Use "we" for the journey ("Let's run it and see what happens."), "you" for the reader's own code, and "I"
  for opinions. "Let's" starts an action; it never announces a topic.

### Linked flow

The reader should feel each paragraph lead into the next:
- The last sentence of a paragraph raises a question, a tension or an expectation; the first sentence of
  the next one picks it up.
- Plant a question early and answer it later, and say so when you do ("Remember the slot we read too early?").
- Keep one thread (the running example, the scene from the opening) visible through the whole piece, and
  return to the opening scene at the end.

### Rules, stated short

When a section has earned a rule, state it as a short sentence followed by an even shorter command, bold at
most once per section: "**An unguarded shared field is a bug waiting for load. Guard it.**" Contrast pairs
work too: "Wait for the task, not the thread." Never more than one rule per section.

### Every approach gets its limits

Before the end, say where today's tool stops working and what that costs, and use that limit to motivate
what comes next.

### Sidebars (rare)

A short box for the question a careful reader asks at exactly that point ("Why not just make everything
volatile?"). Title it as the question, three to six sentences. Use one only when the answer would break the
flow. Most pieces need none.

### Humor: subtle, rare, kind

- About one light touch per section at most, often fewer. Many paragraphs have none.
- Aim it at tools, situations or ourselves, never at the reader. A wry parenthetical, an understatement,
  a mock-dramatic aside or code personified for a moment: "The SDK swallows the exception and returns null,
  presumably to spare our feelings."
- Place it where the reader needs a breath: right after a hard point, or in a transition. Never inside the
  sentence that carries the key fact.
- Keep it short (one clause or one sentence) and understandable without cultural knowledge. No sarcasm, no
  puns that need explaining, no jokes that would confuse a non-native reader.

### Closing: look back, look at your own code, look ahead (about 60 to 120 words)

Look back in one or two sentences ("We started with a counter that lost updates..."). Send the reader to
their own code with one concrete thing to search for. Hand off to the next piece with "Next, we'll..." and
the question it answers.

## Code

- Introduce every listing, show it, then walk through the lines that matter. Cut boilerplate.
- When showing two languages (say Java and Kotlin), show the first in full and the second as a direct
  translation, noting only what got shorter or safer. Respect both; never mock a language.
- Use deliberate delays or prints to make invisible behavior visible, and say they are for teaching only.

## What to avoid

- Opening a piece or a section with a definition or an abstract claim.
- Headings that read like slide titles. Prefer headings that name the step of the journey, in sentence case:
  "A counter that loses money", "Why the second thread never sees the change".
- Lists where prose would flow better; code dumps without a walkthrough; errors shown without their cause.
- Formal theory for its own sake; dogma; long, flat paragraphs.

## Before you hand it in

Read it from the top as the reader and check that:
1. The opening puts you in a scene, connects to what came before and states the plan.
2. Every section starts from something visible and ends with a bridge, and each paragraph leads to the next.
3. One running example changes version by version, with honest numbers.
4. Each rule appears once, short, after it was earned.
5. Humor is light and rare, and never sits on the key fact.
6. The limits are stated, and the closing hands off to what comes next.
7. The project's own rules and checks pass.
