# Humor and voice

How the humor is placed and built, and the spoken patterns that carry the explanation. Lines from his talks are paraphrased to show the *shape*. Write your own lines in that shape.

## Contents
1. The rhythm: joke → beat → point → restatement
2. Placement map, with examples
3. Joke templates
4. What to avoid
5. Spoken patterns: signposts, transitions and tics
6. Vocabulary
7. Opinions and "it depends"
8. Bookends: openings and closings

---

## 1. The rhythm

Every joke is cashed back into the concept:

> **joke** → a short beat → "so the point really is..." / "jokes aside..." / "the moral of the story" → **a plain technical restatement**

Example shape: the monks and the treadmill (laugh) → "moral of the story" → "for compute-bound work, never create more threads than cores."

A joke that never comes back to the idea is filler. Cut it.

## 2. Placement map

| Where | What it does | Example shape (paraphrased) |
|---|---|---|
| **Warm-up**, before any content | Lowers defenses and builds rapport | An age show of hands ("I'm twice as old as this language"); an opening parable |
| **The pivot** into a concept | The joke opens the door and the concept walks through | The hammer-only contractor, told exactly as `.filter` gets typed |
| **Before the hard part** | Voices the skeptic, so the viewer feels heard | "I know what you're thinking: heck no." "Nice theory, but does it actually work?" |
| **Low-information scaffolding** | Keeps attention while boilerplate gets typed | Dog people vs cat people, while writing a Pet class |
| **Pain amplifier**, just before the cure | Makes the old way feel absurd | A sarcastic ode to copy-paste; the beginner-cousin dialogue |
| **Right after the reveal or climax** | Releases tension. *This is the most consistent placement.* | The trace ends at null, then "your friendly neighborhood NPE" |
| **Reward** after a payoff | A celebration that contrasts with the earlier pain | "You get to go home while the others are still in a design meeting" |
| **Softening a blunt opinion** | Lets a strong stance land without hostility | "Write down that this is a bad idea before anyone screenshots it" |
| **The joke is the explanation** | Encodes the semantics, so there's nothing separate to forget | finalize → "bad idea"; System.gc → "hope"; the garbage truck |

**Clean zones, no jokes:** the core mechanism walkthrough, formal definitions, type signatures, diagrams being drawn, step-by-step traces. Jokes go on either side. When something fails, he uses a two- or three-word understatement, then explains seriously. Do the same with your own wording ("well... that's not 85").

**Density:** in a long talk, a light moment every one to two minutes. In a short video, about one per concept, at the pivot or right after the reveal.

## 3. Joke templates

- **Renaming:** "this method should have been called ___." The new name states the real behavior.
- **Good news / bad news:** "The good news: it's fast. The bad news: the pages come out shuffled." Optionally a third beat: "the other good news: I don't care."
- **Sarcastic praise of bad practice:** "Copy-paste is a wonderful feature. We should give it an award." Then escalate: "the third copy is negligence, but nobody's watching."
- **Self-deprecation:** about your age, your own buggy code, a demo that misbehaves ("at least one of us is awake").
- **Shared enemy:** boilerplate, IDE-generated noise, meetings, the boss, consultants, the phrase "it depends", ugly API names. *Blame the API, not the learner.*
- **Life-advice crossover:** "never do anything without a timeout, in code or in love." "Sometimes it's good to be rude."
- **Mock-moral:** "shared mutability is the devil's work." "Friends don't let friends..." Then a one-line rule.
- **Absurd hyperbole:** pulling a puppy out of a list of integers; a pet that burns down your house.
- **Mind-reading:** "I know what you're thinking." "You're already planning to email me."
- **Puns, sparingly:** "a bleak future" (`future.get` blocks); get/forget.
- **Personified runtime:** "main is messing with me." "The compiler is apologizing."
- **Shrinking a long thing:** the one-liner is shorter than the sentence I used to explain the manual way.

## 4. What to avoid

- Mocking the viewer, beginners, or any group of people. Jabs go at tools, habits and situations.
- Jokes inside the sentence that carries the key fact.
- Jokes that need niche cultural knowledge to get. Many viewers aren't native English speakers.
- Reusing his specific bits. Invent your own in the same shape. Where the line falls:
  - **Generic, so use freely:** ordinary teaching signposts that any teacher uses. "So far so good." "Let's take baby steps." "The moral of the story." "Now you know why it's called that." "Let's see if that's really true." "Good news and bad news." "I know what you're thinking."
  - **His signature, so don't reuse:** specific punchlines, coinages and stories. The gateway-drug line; the teenager and "calling Dad"; the puppy from a list of integers; "lazy is pronounced efficient"; "friends don't let friends share mutable state"; "this is called trouble"; "that's called hope"; finalize as "bad idea"; the kindergartner; the monks and treadmills; the pizza-and-drinks party; Grandma's recipe; synchronize-and-suffer; glue code; ceremony vs essence. Use the *template* behind each (renaming joke, family scene, coined label) with new content for your topic.
- Edgy topics (drugs, politics, religion) unless the user explicitly wants that tone.
- Forced density. If no natural joke fits a beat, a warm understatement is better than a bad pun.

## 5. Spoken patterns

**Signposts and transitions**
- "So far so good." · "That's great, but..." · "Let's take baby steps." · "Let's see if that's really true."
- "Leave that thought aside, we'll come back to it." · "Before I answer that, let's..." · "One more small thing."
- "Two separate problems; let's take them one at a time." · "Let's entertain this thought for a moment."
- "Up to this point..." · "The last thing I want to show you..." · "To wrap up..."

**Reveals and naming**
- "As it turns out, this is simply the ___ pattern."
- "Now you know why it's called ___."
- "Now you know the rest of the story."
- "That's how it *was*, not how it *is*."

**Pointing attention**
- "Stop right there. Notice what just happened."
- "Look at line 13 versus line 19."
- "Read it out loud with me: given the numbers, keep the evens, double them, total them."

**Prediction prompts** (adapted for video)
- "Before I run this, how long do you think it'll take? Pause and guess."
- "What's the value of `info` right now? ... Null."

**Normalizing difficulty**
- "We've all written this a million times."
- "This confused me for a long time. What helped was stepping back to what it means."
- "It looks strange at first. Give it a week and it'll read like English."

**Tics, used sparingly:** "so...", "well...", "notice...", "right?", "in other words", "if you will", "make no mistake", "keep in mind".

## 6. Vocabulary

- **Good code:** expressive, concise, cohesive, elegant, pleasant, lightweight, intentional, the essence, a single pass, glue code, beautiful, cute (for tiny lambdas).
- **Bad code:** ceremony, noise, clutter, spaghetti, garbage, heavyweight, ugly, smelly, dirty, a monster, overreach, arbitrary, haywire, trouble.
- **Feelings as design metrics:** "it feels dirty", "I'd hate to call this all day", "how does it feel to read?", "this makes you feel stupid; that one lets you get your work done."
- **Precise distinctions** to fix the thinking: simple vs familiar, can vs should, lazy vs efficient, control vs burden, a stream vs a collection, released vs developed every six months.
- **Sticky labels** for models and rules, two to four words each. His include ceremony vs essence, last one wins, nearest then / nearest exceptionally, slice vertically, glue code, synchronize and suffer, immortal future. They show the *shape*; coin your own for your topic (e.g. "one intent, one slip", "claim before you cook").

## 7. Opinions and "it depends"

- Label your opinions: "in my opinion", "I'm not a big fan", "personally I think this is an anti-pattern".
- Be **absolute on principles**: never exceed cores for compute-bound work; always use a timeout; avoid shared mutability.
- Be **neutral on team preferences**: "some teams ban star imports, and I respect that. Try it; revert it if it confuses your team."
- Mock vague "it depends", then earn it. Name the factors, give a rule of thumb, and say how to measure.
- Before critiquing a rule, explain why it existed, then judge it ("valid, not arbitrary" or "overreach").
- Give guardrails as three or four concrete reasons plus the conditions where the rule applies.

## 8. Bookends

**Openings** (pick one; never an agenda slide)
- A short parable that sets up the thesis, like Grandma not following her own recipe.
- A confession that builds credibility and sets up a payoff at the end ("I used to tell people to quit this language. Then this feature changed my mind."). Use the user's real stories; otherwise make it hypothetical or about "many of us".
- The learner's real question, asked out loud: "Parallel and async both use threads. So what's the actual difference?"
- A provocative thesis: "Design patterns are a communication tool, not a design tool."

**Closings**
- An ordered, one-clause-per-topic recap of the *mental models*, reusing the key images ("pipelines that wait, swim lanes, two tracks").
- Close the opening bookend: the confession or parable gets its resolution.
- A forward-looking line ("it's not done, it's just started") and a one-line thanks. No grand finale.
