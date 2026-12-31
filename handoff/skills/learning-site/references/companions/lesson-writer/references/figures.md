# The figures of a lesson

Each concept in a lesson gets a clear explanation and one figure. The figure must have a reason.

## Contents

1. When a figure has a reason
2. Choose the kind
3. The three texts of a figure
4. Drawing rules
5. Isometric scenes
6. The figure check
7. Without the diagram kit
8. Six real figures

## 1. When a figure has a reason

If the lesson has a film, look at the picture of its chapter first. A figure that shows the same numbers, questions or case has no reason.
A figure has a reason when it answers one question that the text asks, and its caption or its title says the answer.

| The text asks | The figure answers |
|---|---|
| "How much faster does the model read than write?" | Two bars on one scale |
| "Which token does the model pick?" | Five bars with their odds, the top one marked |
| "What goes over the network in one call?" | A sequence with the request and the reply |

A figure has no reason when:

- It only shows the title of the part as boxes.
- It shows a list that the text already gives as a list.
- It is there because each part "needs a picture". Find the question first. If the part has no question that a picture answers, the part possibly has no concept, and belongs to another part.

Write the question down before you draw. If you cannot write it, do not draw.

## 2. Choose the kind

Choose the kind from the text, not from habit. If the Origin skill is available, read its `references/choose-a-figure.md` and follow it. The short form:

1. Write the claim in one sentence. It becomes the title. No claim, no figure.
2. Mark the things, the actions between them, and the numbers.
3. Ask these questions in order. The first yes gives the kind.
   1. Must the reader compare three or more numbers? Chart. Two numbers are a sentence.
   2. Is it one text or piece of data, and its parts? Anatomy.
   3. Is it the same thing in two versions? Comparison.
   4. Do two to four parties talk in turns? Sequence.
   5. Does one thing go through stages? Flow.
   6. Do the things have a place? Isometric scene.
   7. Is it about how terms relate? A table is often better.
4. Write the claim, the kind and the reason in one line above the drawing.

A measured number does not make the idea a chart. If the text explains a mechanism (why a burst fails, why a retry is safe), draw the mechanism, and put the numbers on it. If three figures in one lesson are bars, do step 3 again for each of them.

The kinds, with the form:

| The idea is | Draw |
|---|---|
| Numbers to compare | Bars on one scale |
| A path with steps in order | A flow, left to right (top to bottom on a phone) |
| Messages between two or three parties in time | A sequence |
| One thing with named parts | An anatomy: the thing, with a label for each part |
| Two options | A comparison: two columns with the same rows |
| Things that have a place (machines, stores, a queue between them) | An isometric scene |
| Code that changes | A code walk: the same lines, one change marked |

Flat is the form for numbers, steps in time and code. Isometric is the form for things that have a place.

Do not make each figure flat by habit. For each lesson, ask one question: which concept has things with a place? A queue between workers has a place. So do a pool of threads, the regions of a heap, and a cache next to a store. Draw that concept as an isometric scene. A lesson about a system with no isometric scene gives the reason in the report.

A lesson about one number or one line of code has no such concept. Then all its figures are flat, and that is correct.

## 3. The three texts of a figure

- **Title: the claim.** "The model reads about 11 times as fast as it writes". Not "Read speed and write speed".
- **Lead: what the reader sees**, with the unit. "Tokens in one second, on the test Mac with the local model."
- **Caption: the source of the numbers, or the limit.** "Four prompts of 333 tokens each." "Example numbers from a toy model."

A figure also has a description for a screen reader (`aria-label`) that tells the story in sentences, with the numbers.

## 4. Drawing rules

These are the Origin rules. Load `origin-design-system` for the kit and the tokens.

- **One width.** The wide drawing is 700 units, the same width as the text column. A figure is never wider or narrower than the text.
- **A phone drawing too.** Under 560 px the figure has its own drawing, 340 units wide: the same objects at the same size, shorter labels, a legend with numbers for the link words. A figure never shrinks to fit and never scrolls sideways.
- **Symmetric.** The drawing is a mirror image about its vertical centre line, as far as the idea allows. Equal left and right margins. Pairs at the same distance from the centre.
- **One accent.** The accent colour marks the one thing that the text talks about: the top bar, the changed line, the current step. It appears one time in a figure. It is a fill next to ink, never a text colour.
- **One hue, one role.** Sky is your code. Mint is a worker or the good path. Peach is input. Lilac is stored text and data. Butter is cache and memory. Stone is ground.
- **The diagram font** for each word in a figure: Playpen Sans at weight 350 by default. The mono font is for code blocks only.
- **Labels follow the reader.** The reader can change the font, the size (to 115%) and the weight of the labels in the Style menu. Each label uses `--font-diagram`, `--dfs` and `--dtw`. Leave 15% spare room next to each long label.
- **Text on a tint is dark ink in both themes.** A tint stays pale in the dark theme, so light text on it has no contrast. Draw a card before its text.
- **Labels are flat cards** with a thin ink outline and semi-bold text, compact. A caption on a line is plain text with no card.
- **No text under 12 px** at the size that the reader sees.
- **Lines.** Solid is a call. Dashed is a reply. Dotted is "belongs to". No arrow with two heads.
- **No border, no shadow, no gradient** around a figure. Use tone and space.
- **At most three characters** (people) in a figure.
- **Real numbers.** A bar has the length of its number. If the numbers are an example, the caption says so.

## 5. Isometric scenes

Draw an isometric scene with the diagram kit of Origin (`assets/origin.js`, read `references/diagram-kit.md` of that skill). Do not draw the blocks by hand.

- **Objects from real life.** A scene shows the real-life picture of the lesson (its analogy): a cook at a stove is a worker, a rail of order tickets is a queue, a closed door is a rejection. A plain block with a glyph says nothing; it is the last choice. Use the people of the kit for workers and callers, and a library of real-life objects when the course has one.
- **A tag names the thing and its meaning**: "2 cooks: core threads". The reader then connects the picture with the term.

- **The floor first.** `floor`, then the links, then the objects from back to front, then the step marks, then the tags.
- **Each object is on a floor node.** `node(ox, oy, u, v)` gives the point. A link runs along `u` or along `v` only.
- **A mirror image.** The main object is on the centre line. The arms have the same length. The mirror of node `(u, v)` is node `(-v, -u)`.
- **An arrow stops before a block.** Trim each link by half the size of the block plus 8 px. For a block of half-size `a`, that is `a / 2 * 15.65 + 8`.
- **A tag is not on a link and not on a face.** An upper object has its tag above it. A lower object has its tag below it.
- **One step has the accent.** The other step marks are quiet. In the wide drawing each mark has its word. In the phone drawing the words go to a legend with numbers.
- **The phone drawing has a smaller grid**: about 8 to 10 nodes between linked objects, and smaller blocks. Tags at the edges use `anchor: 'start'` at x = 8 and `anchor: 'end'` at x = W - 8.

The kit needs a browser, because it measures each tag in the diagram font. There are two ways to use it.

| The page | Do this |
|---|---|
| Loads the kit (`origin.js`, `characters.js`) | Write one function for each figure and give it to `Origin.mount`. Call `Origin.redraw()` when the reader changes the diagram font. |
| Holds each figure as an SVG text (a static site, a record in JSON) | Run the function in a headless browser at build time, with the styles and the fonts of the site. Keep the wide SVG and the phone SVG. The page also needs the rules for `.o-tag`, `.o-note`, `.o-step` and `.o-obj` from `origin.css`. |

A figure that is kept as text is not drawn again when the reader changes the font. So the 15% spare room is not optional.

## 6. The figure check

Each created or changed figure passes this check, in four drawings: wide and phone, light and dark.

- No label is cut at an edge.
- No two labels are closer than 3 px.
- No line runs over a label or under an object. No arrowhead touches an object.
- The drawing is on the centre line.
- The accent appears one time.
- The right edge of the figure is the right edge of the text.

Then make the labels larger and bolder (115% size, weight 600) and look again. A label must have about 15% spare room.

Fix the layout or the drawing code. Do not skip the check for one figure.

## 7. Without the diagram kit

In a session with no kit and no browser, give each figure as a specification that another session can draw:

```text
Figure (bars): The model reads about 11 times as fast as it writes
Question: How fast does the model read, and how fast does it write?
Lead:     Tokens in one second, on the test Mac with the local model.
Data:     Read the prompt 830 tokens · Write the reply 75 tokens
Accent:   the bar "Write the reply" (the slow one, which the text talks about)
Caption:  Four prompts of 333 tokens each. The prompt goes in one pass, and the reply grows one token at a time.
```

Say in the report that the figures are not drawn and not checked.

## 8. Six real figures

The lesson "Next-token prediction and temperature" has six parts and six figures. Each title is a claim, and five of the six show a number that a run on the test Mac gave.

| Part | Figure title | Kind |
|---|---|---|
| One job, in a loop | The model reads about 11 times as fast as it writes | Bars |
| From scores to a pick | Greedy decoding takes the top token, and sampling rolls a weighted die | Bars |
| Logprobs: how sure was the model? | The model wrote the wrong city, and its first token had only 47% | Bars |
| Four dials that reshape the odds | A low temperature gives almost all the odds to the top token | Bars |
| Temperature 0 is no promise | At temperature 0, one run of five gave two different replies | Bars |
| Where temperature went in 2026 | The Claude SDK accepts no sampling dial, and the OpenAI SDK accepts two | Table grid |

This lesson is about odds, so most of its figures are bars. A lesson about a request path has flows and sequences. A lesson about a thread pool has an isometric scene with the request threads, the queue and the workers. The kind follows the idea.
