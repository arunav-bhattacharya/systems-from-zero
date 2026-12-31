# Analogy bank

These are Venkat's analogies from five talks, paraphrased, each with its exact mapping. **They're for calibration, not reuse.** Study how each maps, where it gets extended, and where it breaks, then invent your own for your topic. The format for each is:

> **Concept**: the everyday source. *Maps:* the mapping. *Extends/breaks:* how he develops it, if he does. *Works because:* why it works.

## Contents
1. How to invent a sticky analogy
2. Concurrency and parallelism
3. Laziness and streams
4. Functions, lambdas and API design
5. Language evolution and features
6. Patterns, resources and GC
7. Design and teams
8. Personification patterns
9. Analogy families: one metaphor carried through a whole topic

---

## 1. How to invent a sticky analogy

1. Write down the concept's **moving parts** (actors, resources, rules) and the **one property people get wrong**. For parallel vs async it's whether you wait.
2. Brainstorm three everyday situations with the *same structure*. Prefer ones the viewer has **felt**: errands, parties, kids, bosses, deadlines, queues, rental cars, lost phones.
3. Keep the one that:
   - maps every moving part (say each mapping out loud)
   - can be **acted out** by people or little animated figures
   - has a **natural breaking point** you can use, or at least name
4. Tell it as a short second-person scene with a line or two of dialogue.
5. Carry its nouns into the code (`Camera`, `filter`), and patch any word collisions out loud.
6. Escalate it until it breaks, and make the break the lesson (a deadlock) or the hand-off ("the story doesn't cover I/O, so here's the formula").
7. Bring it back later as a callback for a related concept.

Red flags: an analogy from another technical domain; one that maps only half the parts; one that needs cultural knowledge to get; one so cute that it quietly bends the truth.

---

## 2. Concurrency and parallelism

- **Sequential vs parallel vs async**: a party needing pizza and drinks.
  - *Maps:* fetching both yourself is sequential. Two friends fetch one each while you wait for both before starting: that's parallel, fork/join. The party starts right away and each thing gets consumed as it arrives, with no sync point: that's async, a callback.
  - *Extends/breaks:* reused three hours later for "do something when both arrive" (thenCombine).
  - *Works because:* both modes use helpers, so the only difference left is whether you wait, which is exactly the confusion.
- **Shared mutable state**: a happy team that lunches together adds threads and ends up hating each other, working late and job-hunting.
  - *Maps:* locks and shared state as social cost. His label for it: "synchronize and suffer".
  - *Works because:* it's pain before the cure (pure functions).
- **Pool-induced deadlock / work stealing**: two front-row volunteers are the thread pool.
  - *Maps:* the problem size is shown with his hands. Size 1 is handled. At size 2 one thread splits it, hands half to the pool and sits back like a boss. At size 4 both split and wait, nobody is left working, and that's deadlock ("kind of like the corporate world").
  - *Extends/breaks:* the fix is a new social rule. Whoever splits a problem must work on one half.
  - *Works because:* the problem size escalates until the story breaks, and the break *is* the bug.
- **Threads vs cores (compute-bound)**: four polite monks and two treadmills.
  - *Maps:* each pair steps off when it sees others waiting, so nobody exercises. That's context switching and thrashing. Moral: sometimes it's good to be rude; threads ≤ cores.
  - *Extends/breaks:* he explicitly leaves the analogy for I/O-bound work and switches to the blocking-factor formula, checking its boundary values (0, 0.5, 0.9, 1).
- **When parallel pays off**: two kids sent for sugar.
  - *Maps:* the neighbor's house is next door, so the kid who jumps the fence beats the one fetching a bike (thread setup overhead). If the store is 5 km away, the bike wins.
  - *Extends/breaks:* it becomes two questions: how many elements, and how costly is each.
- **Latency vs total work**: looking for a lost phone.
  - *Maps:* asking each person one at a time costs n time and n effort. Shouting to the room costs 1 time but everyone's effort.
  - *Extends/breaks:* good news, bad news, then "I don't care". It explains why a parallel findFirst does extra work, and it became a four-condition checklist for going parallel.
- **Parallel isn't the default**: a master switch with fine print next to it that says "think".
- **Concurrent imperative code**: innocent code that a tornado ripped through. *Maps:* the structure changes, so all your earlier testing no longer counts; "your clock resets". *Works because:* it sets up the contrast that stream code keeps the same shape.
- **Can vs should create threads**: how much you *can* eat vs how much you *should*.
- **Unordered parallel output**: the good-news/bad-news print job. Fast, but the pages come out jumbled.
- **Timeouts**: searching for love without a time limit ends with you old and alone. Never do anything without a timeout.

## 3. Laziness and streams

- **Intermediate vs terminal operations**: a teenager ignoring requests until "I'm calling Dad".
  - *Maps:* turn off the TV, clean your room and take out the trash are intermediate operations, and nothing happens. The threat is the terminal operation, and everything happens.
  - *Extends/breaks:* "you could rename findFirst to callDad". Then the formal terms.
- **Eager (horizontal) vs lazy (vertical) evaluation**: searching a room for someone in a black t-shirt, white shoes and a hat.
  - *Maps:* the eager way calls everyone with a black t-shirt to the front, then filters again and again. The lazy way checks one person against all tests and stops at the first match.
  - *Extends/breaks:* the person who matched says "you could have just called me". Then the rule: slice vertically.
- **Lazy = efficient**: the boss is out sick, so no work gets done; work due April 1 gets started March 31; quit before the deadline and the work is never needed.
  - *Extends/breaks:* the boss who wants interim reports every Friday bridges to the caveat that laziness requires no side effects.
- **Infinite stream**: a deli take-a-number machine. The next number comes out on demand, and a kid grabbing tickets shows it never runs out.
- **The `limit` operation**: a bouncer sipping a drink and counting who passes, while poor `sum` does the real work.
- **What filter can return**: "stand up if you're older than 200 / 6 months / 30". *Maps:* the output can be none, all or anything in between. *Works because:* it rescued an inequality that wasn't landing.
- **What map does**: "say your name". *Maps:* one output per input, and the output type can differ (person → name).
- **Element independence**: swim lanes. filter and map stay in their own lane; reduce swims across lanes. "Don't look at your neighbor before saying your name" shows why per-element operations parallelize.
- **The reduce accumulator**: a post-it passed along a row, each person adding their age. Parallel: each row sums separately, then the partial sums combine.
- **First model, later corrected**: a stream as a fancy iterator. Later: a stream holds no data, it's a pipeline of functions.

## 4. Functions, lambdas and API design

- **Ceremony around a single line**: a kindergartner who can't go to the park without an adult; the lambda finally lets it walk alone.
- **Type inference**: can you get a puppy out of a list of integers? Then the type is obvious, and you don't say the obvious.
- **Method reference = pass-through**: signing for a package and handing it on unopened.
- **The for-loop vs specific stream operations**: a contractor who brings only a hammer, vs one with a bag of small tools.
  - *Extends/breaks:* do you use *all* the tools? No, the person who uses every tool is a consultant. Use only the operations that fit.
- **Spaghetti and cognitive load**: a fragile mental house of cards that a colleague's "had lunch yet?" knocks down.
- **Reading imperative code**: eyeballs bouncing up and down until they hit the point of confusion.
- **Parallel streams as heavy equipment**: you own a bulldozer; that doesn't mean you move a chair with it.
- **Functional interfaces as personalities**: the giver that never takes (Supplier), the taker that gives nothing back (Consumer), the rude one who takes nothing and tells you nothing (Runnable). He uses them immediately to *derive* method names.
- **map vs flatMap**: your first name (one) vs your email addresses (many).
- **Composition**: a pen. You trust "pen" without thinking about its atoms; the composed function is a box whose insides you can ignore.
- **Decorator**: a camera with swappable lenses and filters.
  - *Extends/breaks:* the nouns go into the code. The collision "a camera filter, not the stream filter" gets patched out loud.
  - *Works because:* "next time you see a hiker with a fancy camera, you'll think decorator".
- **Execute-around / loan pattern**: a rental car. It's cleaned before you get it and checked for damage when you return it, and nobody cares where you drove.
- **Sealed types**: traffic lights. Everyone knows there are exactly three; `BrokenLight` gets rejected.

## 5. Language evolution and features

- **Six-month release cadence**: a train that leaves on time. A feature boards when it's ready, or catches the next one.
  - *Works because:* it resolves a contradiction he had set up: six-month releases, yet features that took 5–12 years.
- **Announcing features up front**: "almost done" turning into seven years. Every viewer has said it to a boss.
- **Staged features**: a promise of "three installments" that took nine years, with this release as the latest one.
- **Backward compatibility**: doomed either way. Drop it and die, keep it and suffer, so choose your doom.
- **Verbosity perception**: hikers. Veterans coming downhill from C++ find Java easy; newcomers climbing up are out of breath. Same hill, two directions.
- **Ceremony vs task size**: a 90-minute drive to the airport for a 20-minute flight. For a 38-hour trip the drive is negligible; for a small script, just drive.
- **Beginner pain**: teaching your cousin Java, where every keyword is "you don't need to know that right now".
  - *Extends/breaks:* **the story sets the demo order.** The keywords are deleted in the same order the story raised them.
- **Minimalism**: perfection is when there's nothing left to remove, placed right after the deletions.

## 6. Patterns, resources and GC

- **Patterns are communication, not recipes**: Grandma doesn't follow her own written recipe; experts adapt.
  - *Extends/breaks:* the worst thing the authors did was write the book, because now everyone thinks they can cook.
- **Nothing is foolproof**: a bigger fool always turns up. A real story (null returned from an Optional method) comes first, then the maxim.
- **Duplication**: sarcastic praise of copy-paste. The third copy is criminal negligence.
- **Non-deterministic GC**: the neighborhood garbage truck that comes when it feels like it.
- **No guarantee**: renaming jokes. finalize → "bad idea"; System.gc → "hope". The joke *is* the semantics.
- **"Automatic" resource management that isn't enforced**: never trust anything with "Management" in its name.

## 7. Design and teams

- **Iteration**: artists make prototypes before the masterpiece; programmers expect one pass.
- **Relevant software changes**: software that never changed belongs to a canceled project.
- **Ego**: like cholesterol, with a good kind and a bad kind. It qualifies his own absolute advice.
- **Two dangerous colleagues**: one can't follow instructions; the other can *only* follow instructions. Acted out as dialogue.
- **Empowering people**: "I know the answer, but find it yourself", plus a hint.

---

## 8. Personification patterns

- **The runtime has motives.** main "likes" task seven and is messing with me. A completed future says it's done and won't wait for you. The stream says "I've got it, I'll wait".
- **The compiler is a character.** It apologizes, asks "which Date do you mean?", and refuses politely.
- **Data elements speak.** "Hey four, are you even?" "Sorry, I'm not greater than three."
- **Operations have personalities.** reduce is "wicked" because it swims across lanes; poor sum does all the work; limit sips a drink.
- **Signatures become people.** Input/output shape becomes a character trait: a giver, a taker, a rude one.

The effect is that behavior turns into motive, and motive is easy to remember and to predict.

## 9. Analogy families

Keep one metaphor family per topic and extend it, instead of piling up unrelated images:
- **Trains and tracks** for async pipelines. Data track and error track; a long-running train you get off at your station; tracks laid but funding lost, so no train ever ran (a pipeline that's never completed).
- **Office life** for waiting and failure. The boss in the thread pool; "completed exceptionally" being what you tell the boss; procrastinating coworkers for laziness.
- **The room as a dataset** for stream operations. Stand up, say your name, pass the post-it, search for the hat.
