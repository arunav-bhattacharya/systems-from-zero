# Teaching arcs, beat by beat

These are paraphrased reconstructions of how Venkat taught specific concepts in five talks. Timestamps are in the source transcripts (see `source-videos.md`). Use them to calibrate rhythm and ordering: how long he stays in the pain, when the analogy arrives, when the name finally lands. Don't reuse the content itself.

## Contents
1. Arc skeletons by topic type
2. Lambdas: from ceremony to essence (language feature)
3. External iteration to method reference (escalating refactor)
4. Laziness: steelman the naive cost, then prove the real one (invisible behavior)
5. Parallel reduce and the identity value (break it on purpose)
6. CompletableFuture: two tracks for data and errors (mental model before API)
7. thenCompose by proportion (derive the new API from a known one)
8. Strategy pattern from a nagging colleague (name it after it's built)
9. Flexible constructor bodies (steelman the old rule, coach a prediction)
10. What is good design? (a principle with no code)

---

## 1. Arc skeletons by topic type

**New language feature or API**
Origin story or wish → trivial runnable program → extend toward the limitation and hit the error → show the old workaround and how it feels → flip to the new version, same code, now it works → name what was removed → probe the edges of what's still forbidden → usage advice and guardrail.

**Design pattern**
Describe the classic (heavyweight) version in words without coding it → diagnose the root cause ("it's really about functions") → a story drives a requirement → build from zero in baby steps → reveal "that's the X pattern" → generalize to real application concerns.

**Principle (no code)**
Pose the question → offer a silly anecdotal definition → offer your own candidate → find its flaw yourself → refine → state the maxim → historical or everyday analogy → nuance it so it isn't absolute ("good ego vs bad ego") → act out mini dialogues.

**Invisible runtime behavior (concurrency, laziness, GC, ordering)**
Human analogy with the audience as props → tiny program with labeled prints → predict out loud → run → flip one thing → it breaks or surprises you → formal name → rule of thumb → callback to the analogy.

---

## 2. Lambdas: from ceremony to essence

1. He asks what a lambda is and answers in one line: a cute little anonymous function.
2. He writes the familiar code: a Thread with an anonymous Runnable. "We've all written this a million times."
3. He names the pain. The intent is "run this one line", and look at all the wrapping.
4. Analogy: a kindergartner who can't go to the park without an adult. The one line of code is the child, and the anonymous class is the chaperone.
5. He saves the file as *ceremony*.
6. He breaks a function into four parts (name, parameters, body, return type), ranks them, and drops the two that don't matter. A lambda is what's left: parameters → body. The syntax is *derived*, not memorized.
7. He transforms the code mechanically to match: highlight the noise, delete it, add the arrow.
8. He saves the file as *essence*.
9. A joke: the code is on a weight-loss program. Then he punctures it himself: "this might make you think it's just syntax sugar."
10. A why-and-history detour. Backward compatibility is told as a paradox (you're doomed either way, so you choose how), and invokedynamic is told as a kindness to dynamic languages that came back as good karma.
11. Proof on screen: the `.class` files on disk for the anonymous-class version, then quiet for the lambda; `javap` shows invokedynamic.
12. A mini-recap.

**Takeaway:** derive the syntax from parts the viewer already knows. Name the snapshots. Puncture your own oversimplification.

---

## 3. External iteration to method reference

1. He shrinks the problem: just print 1 to 10.
2. He names "external iterator" (you control everything) and challenges the idea that control is good.
3. He writes the indexed loop and narrates every micro-doubt: length/size/count, `<` or `<=`, `get` or `[]`.
4. Reframe: we call it simple, but it's only *familiar*. He counts the moving parts.
5. for-each is better, but still external.
6. He types `numbers.forEach` and says "stop right there": the call is now on the collection. A Socratic question leads to the answer, polymorphism, so iteration could be sequential, parallel or lazy. *(An open loop planted here, paid off an hour later.)*
7. He writes it with an ugly anonymous Consumer, voices the room's "heck no", and applies the same delete-the-noise gesture to get one line.
8. One more small thing: the type. Can you get a puppy out of a list of integers? No, so writing the type says the obvious. Life rule: never say the obvious (with one sweet exception). Delete the type.
9. Parentheses are optional for a single parameter only.
10. Pass-through: like signing for a package and handing it on unopened. That's a method reference. He explains why it's `::` and not a bare name (you pass the function, you don't call it).
11. Admits it looks strange at first, then reads it aloud as "for each, print".
12. Immediate guardrail: lambdas should be glue code, one line. Four reasons. A story about a follower who refactored and could finally read their own code.
13. Escalating variants of method references, one case at a time.

**Takeaway:** one gesture repeated until it's a reflex, then the guardrail right after the power.

---

## 4. Laziness: steelman the naive cost, then prove the real one

1. He reopens a question deferred an hour earlier: "what about performance?"
2. New problem: double the first even number greater than 3, on an unordered list.
3. Imperative version. Initializing `result = 0` is "called hope".
4. He asks "is this correct?" One person says no and the rest stay silent. He reads the silence as the point: imperative code makes you doubt yourself.
5. Runs it: 8. Looks right. A joke about the tester who finds a new way your code sucks every day.
6. Stream version: filter, filter, map, findFirst. Reads both versions aloud; spaghetti vs single pass.
7. He voices the skeptic with a joke: readable code that's slow is a cute pet that burns your house down.
8. He hand-counts the imperative cost (8 units of work). Then he steelmans the naive reading of the stream: 20 + 17 + 9 = 46 units. "Dead on arrival."
9. "Thankfully, that's not the case." Before answering, he extracts named helpers so he can instrument them.
10. Analogy: a teenager ignores every request (TV off, clean your room, trash) until "I'm calling Dad". Intermediate operations are the requests; the terminal operation is the call. Only *now* come the formal terms intermediate and terminal.
11. A human demo, wrong way first. Call everyone in a black t-shirt to the front, then the ones in white shoes, then the ones in hats, and pick the first. A room full of annoyed people. Then the right way: person by person, all tests on one person, stop at the first match, and nobody else is disturbed. Rule: slice vertically, not horizontally.
12. He voices the numbers as people: "hey four, are you even?"
13. Predict, then prove. He instruments the code, runs it, and counts the 8 printed lines out loud.
14. Punchline: lazy, pronounced efficient.
15. Second experiment: remove the terminal operation and nothing prints.
16. A run of humor (the boss is out sick, deadline procrastination), then a serious caveat: laziness needs no side effects. He admits his own prints break that.
17. Later extension: a test you can apply. If it returns a Stream, it's lazy; anything else is eager.

**Takeaway:** compute the wrong model's consequence in public, then reveal the truth and verify it by counting.

---

## 5. Parallel reduce and the identity value

1. He traces `add(a, b)` for a sequential reduce.
2. Human analogy: adding up the room's ages. The first person starts from 0, adds their age, and passes a post-it along. Feedback loop diagram. Fold-left is like folding a mat in one direction.
3. He deliberately calls the seed the "initial value" and warns that it's the wrong word. *(A planted loop.)*
4. Parallel: every row starts from 0 at the same time, and partial sums combine along the edge.
5. A self-skeptic line: nice theory, but is it true? He runs it and the threads start from 0, which matches the rows.
6. "Should we just be happy?" He seeds it with his own age, 30. Sequential gives 85, parallel gives 355. "This is called trouble."
7. Only now the formal name: identity (x + 0, x × 1), then monoid, with a disclaimer that he isn't throwing terms around for fun.
8. Rule: always ask what the identity is. A story: the code works for four months, then someone flips on parallel and becomes the victim.
9. Good news / bad news summary.

**Takeaway:** the failure comes before the formalism. The planted wrong word makes the correction memorable.

---

## 6. CompletableFuture: two tracks for data and errors

1. Contrast with streams: if a stream blows up, the exception story is "good luck". Opinion: exceptions should have been called "normal".
2. Draw two train tracks. Success stays on the data track, failure drops to the error track, and recovery lifts you back. Errors become data.
3. Reveal: CF is Java's promise (renamed so you wouldn't recognize it).
4. Foundations first. Error handling is deferred while he builds the pipeline basics.
5. Personality mnemonics for the functional interfaces: Supplier gives and never takes, Consumer takes and gives nothing back, Runnable takes nothing and tells you nothing. He uses them right away to *derive* supplyAsync, thenAccept and thenRun. "Now you know why it's called that."
6. Later he brings back the error question. A simpler example: compute returns 2, ×2 gives 4.
7. The javadoc shows the then-methods are the success path. Rule: on success go to the nearest `then`; on failure go to the nearest `exceptionally`.
8. A handler that rethrows stays on the error track; one that returns a value recovers. He predicts the output before each run (−1, 5, 1).
9. He redraws the track diagram with return/blow-up marks per function. "So far so good."
10. New pain: a future nobody completes stays pending forever. Life rule: never do anything without a timeout. Then the Java 9 methods, with plain renames: succeed on timeout vs fail on timeout.

**Takeaway:** one picture (two tracks) carries an hour of API. Drawn, used, then redrawn.

---

## 7. thenCompose by proportion

1. He admits that combine/compose confused him for a long time.
2. Explains why. In JS, `then` can return data or a promise; static typing can't do that, so Java needs two methods.
3. He does `thenCombine` first with a callback to the party analogy from three hours earlier (pizza and drinks: do something when both arrive).
4. A "slight detour": first name (one-to-one) vs your email addresses (one-to-many, plus a spam joke).
5. Shows the nasty nested output when you use the wrong one.
6. Rule: one-to-one → map, one-to-many → flatMap.
7. The proportion: map is to flatMap as thenApply is to thenCompose. "Now you know the rest of the story."
8. He does it the wrong way on purpose, sees a future printed inside a future, and fixes it.

**Takeaway:** derive a new API as an analogy to one they already know, and show the wrong one's output.

---

## 8. Strategy pattern from a nagging colleague

1. A refresher on the classic GoF version, described in words only: interface, classes, references, and you forget why you started.
2. Diagnosis: strategy is really about functions that OOP habit wrapped in objects.
3. Scenario: it's Friday and you want to get to a reunion; a colleague asks for a total.
4. Simplest loop. He promises to refactor later. Runs it.
5. The colleague is back: even values only. Your mind is on the party. Sarcastic ode to copy-paste. Copies it, adds `% 2`, runs.
6. Odd values requested. A third copy is criminal negligence, but no one is watching.
7. "Let's pretend this never happened." He rolls it back and refactors first.
8. Adds a Predicate selector. The existing caller passes always-true, then even as a lambda, then odd as a method reference.
9. Reveal: that was the strategy pattern. Strategies are functions; lambdas are anonymous functions.
10. Payoff joke: you go home while colleagues are still in a design meeting about class hierarchies. One-line recap.

**Takeaway:** the story creates the requirement changes, and the pattern is named last.

---

## 9. Flexible constructor bodies

1. Calls it a long-standing problem, two separate problems in fact, to take one at a time.
2. Base class with a value; Derived passes `value * 10` to super. Runs fine.
3. "Imagine the arithmetic were complex; wouldn't a local variable first be nice?"
4. Runs it and reads the "super must be first" error aloud.
5. Vents that the rule seems pointless, then steelmans it: it stops calls on half-built objects. Verdict: the enforcement overreached, banning everything to prevent one thing.
6. Typical workaround: a static helper. It works, and it feels dirty.
7. Switches to the new Java version. The original code runs.
8. Probes the limits with four variants and states the rule in one sentence.
9. Builds a twist in baby steps: the base constructor calls an overridden method.
10. Narrates the whole program top to bottom, then asks the room to predict. He coaches a wrong guess ("worse than that"), helps a near-miss, credits the right answer, and the crowd answers the last sub-question in chorus: null.
11. Moves the assignment above super. The old version errors and the new one runs: "that's how it *was*, not how it *is*."
12. Lands it: the remaining restriction is now principled, not arbitrary.

**Takeaway:** fairness to the old rule, edge-probing, and a coached prediction as the climax.

---

## 10. What is good design?

1. Asks the room.
2. Anecdote: a colleague said a design was good because he made it. Dismissed with humor.
3. How can we be objective? His candidate: the cost of change is minimal.
4. Critiques his own definition: you find out too late.
5. Refines it: easy to change, and keep testing the design by changing it.
6. Says twice: you almost never get it right the first time.
7. Programmers' one-pass mindset vs artists' prototypes before the masterpiece.
8. Maxim: software is rewritten, not written once. Joke: software that never changed belongs to a canceled project.
9. Step one, flagged as the hardest: let go of ego. Then a nuance (ego is like cholesterol, with a good kind and a bad kind).
10. Be unemotional. He pre-empts "this is soft stuff". Attach yourself to the problem, not your solution.
11. Two dangerous colleagues, acted out: one can't follow instructions, one can *only* follow instructions.
12. Empower people: "I know the answer, but find it yourself", plus a hint.

**Takeaway:** for a principle, the Socratic refinement *is* the demo. He critiques his own first answer.
