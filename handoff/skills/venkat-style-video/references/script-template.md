# Script template

Write every video script in this format. Beat tags make the arc checkable. Before you finish, scan the tags for each concept and check that:
- it opens with QUESTION or PAIN
- it contains ANALOGY+MAP, PREDICT (with a PAUSE) and at least one BREAK
- NAME comes after the analogy and the first SHOW
- GUARDRAIL and MORAL come last

The order in the middle can flex. For example, the obvious fix and its BREAK can come before the analogy.

End the script with a short **Beat check** (concepts → tags) and **Accuracy notes for the producer** (each simplification and what reality adds, plus anything to re-run before recording).

## Header

```markdown
# <Title: a promise or a question, not a topic label>

- Audience / level: <who, what they already know>
- Length: <target minutes> (~<words> words of narration at 150–170 wpm)
- Format: <screencast | animated explainer | slides + voice-over | talking head + B-roll>
- The learner's real question: <the one they'd be shy to ask>
- Misconception to steelman and break: <the wrong model, and the demo that breaks it>
- Concept chain: <A> → enables <B> → enables <C>   (hardest last)
- Analogy family: <one everyday world carried through the video>
- Open loops: <question> planted in scene N → paid off in scene M
- Snapshots / chapters: <named code states or chapter titles>
- Assumptions: <anything decided without asking: language, scope left out, narrator voice, toy values>
```

## Timing

Scene duration ≈ narration words ÷ 2.7 (about 160 wpm), plus 2–3 seconds for each `PAUSE` and each silent diagram build, plus about 1 second per scene transition. Put start–end times on every scene header. Make sure they add up to the target length, and name one optional cut if the edit may run long.

## Scene block

```markdown
## Scene N · <short name> · <start>–<end> · [TAGS]

VO: <spoken narration, written exactly as it should be said>

SCREEN: <what's visible: code (highlight, delete, insert), terminal output, diagram, animated figures>

NOTE: <timing, pauses, emphasis, animation cues>
```

## Beat tags

`QUESTION` `FAMILIAR` `PAIN` `WISH` `ANALOGY` `MAP` `SHRINK` `PREDICT` `PAUSE` `SHOW` `BREAK` `NAME` `GUARDRAIL` `MORAL` `PRINCIPLE` `RECAP` `LOOP-PLANT` `LOOP-PAYOFF` `JOKE:<warmup|pivot|skeptic|scaffold|amplify|release|reward|soften|is-the-explanation>`

## Writing rules for VO

- Write it to be *said*. Contractions, short clauses, "so", "notice", "right?". Read every line in your head. Rewrite anything you'd stumble over.
- One idea per sentence in the dense parts; looser, run-on rhythm in the stories.
- Put a `PAUSE` after every prediction prompt (2–3 seconds, or an on-screen countdown).
- The joke and its cash-back line belong to the same scene.
- No narration over a complex diagram while it's being drawn. Let the diagram breathe, then explain.

---

## Worked example

A complete, original script showing every beat. It's about six minutes. Use it to calibrate density and rhythm, not as content to reuse.

```markdown
# Did I just pay twice? Idempotency keys, from a café

- Audience / level: backend developers who've built a REST API; no distributed-systems theory needed
- Length: ~6 min (~950 words)
- Format: screencast + simple animated diagrams
- The learner's real question: when a request times out, did it happen or not, and is it safe to retry?
- Misconception to steelman and break: "check if we've seen the key, then charge" is enough
  (broken by two retries arriving at the same moment)
- Concept chain: timeouts mean "maybe" → retries need recognition → recognition needs a key per intent
  → the key must be claimed before the work starts
- Analogy family: a busy café with numbered order slips
- Open loops: "did you pay twice?" planted in scene 1 → paid off in scene 9;
  "why not just match on amount and card?" planted in scene 3 → paid off in scene 7
- Snapshots: naive-retry, slip-spike, claim-first
```

## Scene 1 · Hook · 0:00–0:25 · [QUESTION] [JOKE:pivot] [LOOP-PLANT]

VO: You click Pay. Spinner. Spinner. And then: "request timed out." So, did it go through? You don't know. Nobody knows. So you do what all of us do: you click Pay again. Did you just pay twice? Hold on to that question. A timeout is the most expensive word in payments, because what it really means is... *maybe*.

SCREEN: A checkout button, a spinner, a timeout toast. A second click. A large "?" fades in.

NOTE: Beat of silence before "maybe".

## Scene 2 · The code we all write · 0:25–1:05 · [FAMILIAR]

VO: Let's look at the code we've all written. The client posts a payment. If it times out, we retry, three times, with a little backoff. It feels responsible, right? We even have a library for it. And the server is just as simple: take the request, charge the card, return a receipt.

SCREEN: Client: `retry(3, () -> post("/payments", order))`. Server: `charge(amount)` → `gateway.charge(amount)`.

## Scene 3 · Where it hurts · 1:05–1:50 · [PAIN] [WISH] [LOOP-PLANT]

VO: Now let's slow it down. The request reaches the server. The server charges the card. The receipt starts its journey back, and the network drops it. From the client's side, that's a timeout. So it retries. The server sees a perfectly good payment request... and charges the card again. Two charges. One customer, one coffee, and one very angry email.

And notice the bind we're in. Don't retry, and some customers never pay. Retry, and some pay twice. Pick your poison.

You might be thinking: easy, just check whether we've seen the same amount on the same card recently. Keep that thought, we'll come back to it.

What we really want is for the server to say, "Oh, it's you again, with the same request. Here's your receipt."

SCREEN: Animated sequence diagram: request ✓, charge ✓, response ✗ lost, retry → second charge. Two receipts stack up.

NOTE: Animation pauses on the lost response.

## Scene 4 · The café · 1:50–2:50 · [ANALOGY] [MAP] [JOKE:scaffold]

VO: Let's leave computers for a minute and go to a busy café. On every table there's a pad of order slips, and each slip has a number printed on it. You tear one off, number 47, write "pancakes", and hand it to a runner. The runner vanishes into the crowd. Did the kitchen get it? No idea. The runner might be on a break. The runner might have joined a band.

So you hand a copy of slip 47 to a second runner. The kitchen looks at its spike, the metal spike where they stab every slip they've accepted, and says: "47? Already on it." One stack of pancakes, not two.

Let's map that. The slip number is a key that *you*, the client, create. The runners are the network. The kitchen is the server. And the spike is the server's memory of which slips it has already accepted, and what it handed back for each one.

SCREEN: Illustrated café: slip pad, two runners, kitchen, spike. Labels animate onto each: client-generated key, network, server, idempotency store.

NOTE: Labels appear one at a time, synced with "Let's map that".

## Scene 5 · Build the spike · 2:50–3:40 · [SHRINK] [PREDICT] [PAUSE] [SHOW]

VO: Let's build the smallest kitchen possible. A map from slip number to receipt. If we've seen the slip, we hand back the same receipt. Otherwise we charge, pin the receipt to the slip, and return it. To make the gateway's cost visible, it prints a line and takes a second.

Now we'll call it twice with the same key. How many charges? Pause and make a guess.

...One "charging" line. The second call says "replaying receipt r-1". So far so good.

SCREEN:
    Map<String, Receipt> spike = new ConcurrentHashMap<>();

    Receipt charge(String key, Money amount) {
      Receipt seen = spike.get(key);
      if (seen != null) return seen;          // slip 47? already on it
      Receipt receipt = gateway.charge(amount);
      spike.put(key, receipt);
      return receipt;
    }
Terminal: `charging 4.50 → r-1` then `replaying r-1`.

NOTE: 3-second countdown after "make a guess". Snapshot: slip-spike.

## Scene 6 · Break it · 3:40–4:30 · [BREAK] [JOKE:release]

VO: So, ship it? Let's be fair to this code. It handles a retry that arrives after the first request finishes. But what if the client's timeout is short and the retry arrives while the first request is still at the gateway? Two runners reach the kitchen at the same moment. Both check the spike. Both find nothing. Both start cooking.

Let's run two calls on two threads with the same key...

Two "charging" lines. Well... that's one coffee, paid for twice.

The fix is in the café, too. A good kitchen stabs the slip on the spike *before* it starts cooking. The second runner sees the slip already there, marked "in progress", and gets told: come back in a minute. In code, we claim the key first, with `putIfAbsent` here, or a unique constraint in a real database, and only then do we charge.

Run it again. One charge. Even our runners can't argue with that.

SCREEN: Two-thread run shows two charges. Then the diff: `putIfAbsent(key, Slip.inProgress(amount))` before `gateway.charge`. Rerun shows one charge, and the other call gets "in progress, retry later".

NOTE: The joke goes only *after* the clean rerun. Snapshot: claim-first. On-screen caption: "in-memory map for teaching; use your database in production."

## Scene 7 · Name it, and the guardrails · 4:30–5:30 · [NAME] [GUARDRAIL] [LOOP-PAYOFF]

VO: What we just built has a name: idempotency. *Idem*, the same; *potent*, power. An operation is idempotent if doing it twice has the same effect as doing it once. And the slip number has a name too: an idempotency key. Now you know why the header is called that.

A few rules, because this is easy to get almost right.

One: create the key once per *intent*, not once per attempt. If your retry loop generates a fresh key every time, you're tearing off a new slip for every runner, and the kitchen will happily cook them all.

Two: remember "just match on amount and card"? Here's why not. Someone buys a coffee, then their friend's coffee, same card, same amount, a minute apart. That's two intents, so that's two slips.

Three: same slip number, different order? Pancakes on the spike, waffles on the new slip? Don't replay; reject it. That's a client bug, and you want to hear about it loudly.

Four: the café clears the spike at closing time. Keys expire too. Pick a window longer than your clients will keep retrying.

SCREEN: The word splits into *idem* + *potent*. Four rule cards, each with a café icon: slip pad, two coffees, pancakes vs waffles, a clock.

## Scene 8 · Moral · 5:30–5:50 · [MORAL] [PRINCIPLE]

VO: Read the code out loud: if this slip is already on the spike, hand back what we handed back before; otherwise claim the slip, charge once, and pin the receipt to it. That's it. The server remembers, so the client is free to retry without fear.

SCREEN: Final code with each line highlighted as it's read.

## Scene 9 · Close · 5:50–6:10 · [RECAP] [LOOP-PAYOFF] [JOKE:reward]

VO: So, did you pay twice? Not anymore. Second click, same slip, same receipt. A timeout means maybe; a key per intent turns maybe into "already on it"; and the kitchen claims the slip before it cooks. Now your retry loop can be as anxious as it likes. Next time: what the kitchen does when the pancakes burn. Thanks for watching.

SCREEN: The three images in sequence: "maybe" toast → slip 47 → slip on the spike. End card.

---

### Why the example is built this way

- **Scene 1** opens on the viewer's own anxiety (did I pay twice?), not a definition. That plants the loop that scene 9 closes.
- **Scenes 2–3** start from code they've written, then slow it down until the pain is visible. The skeptic's shortcut is voiced and deliberately deferred.
- **Scene 4**: the analogy is chosen because the *client* creates the slip number (it matches who creates the key), it can be acted out, and it extends naturally to expiry, conflicts and in-progress. Every part is mapped out loud.
- **Scene 5** shrinks the example to an in-memory map and makes the viewer predict before the run.
- **Scene 6** steelmans the naive version, breaks it with concurrency, and fixes it *inside the analogy* before showing the code. The joke comes only after the clean rerun.
- **Scene 7** names the concept only after it's built. Every guardrail is tied to a café image, including the deferred objection.
- **Scenes 8–9**: the code read as English, a one-line principle, a recap that reuses the images, and a bridge to the next video.

### Accuracy notes for the producer (example)

- The in-memory map stands in for a durable store. In production, claim the key with a unique-constraint insert and keep the stored response next to it.
- The in-progress reply corresponds to HTTP 409 and the payload mismatch to 422 in the IETF Idempotency-Key header draft. Payment providers document their own codes and expiry windows (24 hours is common).
- Failed charges, which the next video covers, need a rule for whether the stored result is replayed or the key is released.
