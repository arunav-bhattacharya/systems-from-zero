# The panel "Behind the scene": the shape of its topic

[Owner, 26 December 2026] "I don't like to have the same template for all of the opening scene to look the same." He saw the six drawings of `assets/frames/panels.jpg` and said: "I like the way you were structuring the behind the scenes panel. Continue doing this."

No card, no head, no rows of round boxes. The drawing itself is an object of the topic: a chip for the capacity of a server, a conveyor belt for two uploads, a plug and a socket for two parts that nobody connected. The outline of the drawing is the outline of the object, so two openings look different from across the room.

## First the list, for the whole site

Before the first drawing, write one line for each film: `lesson | the object, in one sentence`. No object comes two times. Two neighbours do not have the same outline. It is only the form: the labels stay the words of the software (message, page, log), and the object never tells a second story beside the film.

| Idea | Objects that worked |
|---|---|
| A limit, a place that is full | a window whose oldest note falls out, a measuring jug, a garage with a height limit, an egg carton |
| A step is lost, a reply does not come | pipes with one broken pipe, a bridge with one plank missing, a relay desk with an empty tray |
| Something runs two times | a conveyor belt that brings the pieces again, a cash register with two slips |
| Which one is found | a chart of the sky with one short way, a rail with six pages, a sieve, a sorting machine |
| Who may do it | a locked cabinet, a gate with a list, a vault door with four bolts |
| State, history, versions | a log book, a mountain path with flags, a railway switch, a tree with one branch that grows again |
| A measure | a gauge, a beam balance, a ruler beside a pile, a stopwatch on a test bench |

Search in the objects of the subject first: a queue is a turnstile, a heap is a shelf of crates, a pipeline is a canal with lock gates. The model is `example/opening-screen/own-shape.js`: read it completely.

## First the film, then the panel

Draw the panel only when steps 2 to the end are fixed. Take every word, number, name and date from them. Compare at the end: does step 2 say the same, does the cure of the last picture exist in this film, and does it promise no more than the film shows?

## Draw it

- `open: 1` in `KIT.scr({...})` and a function `panel(B, T)`. B is the free field: 452 wide beside a phone, 380 beside a window, 632 high. The drawing starts at `B.y + 90` or lower, uses the full width and height (about 400 by 520), and ends at `B.y + 632`.
- `T.top(id, number, text, colour)` is the large line above it. The words "Behind the scene" come by themselves: small, a little grey, at the right.
- Texts only with `T.t`, `T.row`, `T.bar`: they have the panel font, Hanken Grotesk. A `<text>` in svg has not. 20.5 is the smallest size, 22 to 24 is normal, a main number 34 to 46.
- Drawing tools: `T.svg(...)` with `T.d.line, shape, disc, box, many, arrow, steps, pins, pipe, belt, drawers, slip, sheet, text, code, ruler, dial, wedge, field, screen, clock, lock, key`, the colours `T.d.c`, `T.tick`, `T.cross`. A part that comes, goes or moves is a group `T.g(id, svg + text, centreX, centreY)`. The comments in `engine/js/screen.js` describe each one.

## How it looks

- **A viewer knows the object within one second,** without its label. Give it the two or three details that make it real (pins, rollers, handles, marks of a scale, screws, a fold), exact and in rows, not more.
- Straight from the front. Nothing leans, no perspective, no text on its head. Exact thin dark lines, 1.2 to 2. Round corners only where the real thing has them.
- White and pale blue for what is only there, deep blue for what moves, green for right, clay only for what goes wrong. No gradient, no shadow. Yellow only for a small thing.
- **One thing is the point of the picture.** It has the clay or the deep blue, and the rest is calm.
- 16 units or more between two things that do not belong together, 12 or more from a text to its box. No text on a line or over an edge.
- Few words: what the drawing shows needs no label.
- Things come at their word, one movement for one event, 200 to 700 ms. Nothing appears before the voice tells it.
- **Beside the title the same object shows the cure:** the wrong part is green now. The large line is neutral before the title comes, and green or dark with the cure. Never red there.

Look at it with `panel` (16 pictures from the panel to the end) until it is right.
