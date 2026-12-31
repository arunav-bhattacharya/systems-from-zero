# The frame

The renderer draws each frame at 1280 by 720 units and records it at 1920 by 1080. Draw each scene as one SVG with `viewBox="0 0 1280 720"`. One set of coordinates makes the symmetry easy to measure.

## Safe area

- Text stays 64 units from the left and right edges, and 48 units from the top.
- The bottom 112 units stay empty. The captions go there.
- So text lives in x 64 to 1216 and y 48 to 608.

## Symmetry

The centre line is x = 640. Each frame is a mirror image about that line, at each sentence.

- Put the main object on the centre line.
- Put pairs at the same distance from the line, at the same height, with the same size. Give two boxes of a pair the same width, also when their names have different lengths.
- Keep the left margin and the right margin equal.
- An odd number of objects puts the middle object on the line. An even number puts the gap on the line.
- Draw each link of a sequence with the same length and the same centre, x = 640.
- Show the full drawing from the first sentence of the scene, then move the highlight. If parts appear one at a time on one side, the frame is heavy on that side until its partner appears.
- A part that must appear later appears with its mirror partner, or on the centre line.
- If the true content cannot be symmetric, split the scene. Do not add a false object to fill a side.
- Top to bottom, put the middle of the drawing near y = 380: half way between the title and the caption area. A drawing that sits directly under the title leaves the lower half of the frame empty.

## Text

- Each word is in Inter. A code block can use a mono font; a code name in a label is in Inter.
- Load Inter in the `<head>`. The template does this. A deck that falls back to a system font fails the check.

| Text | Size | Weight |
|---|---|---|
| Scene title (a claim) | 44 to 48 | 600 |
| The one line of a title scene or a closing scene | 56 to 72 | 600 |
| Name of an object | 22 to 24 | 600 |
| Value, caption on a link, note | 17 to 20 | 500 |
| Smallest text allowed | 15 | |

## Labels

- A name inside its object needs no card.
- A name outside its object sits on a flat card: white fill, 2 unit ink outline, corners of 8 units, no shadow, no offset edge. The card height is about 1.85 times the text size. The side padding is about 0.7 times the text size.
- A caption on a link is plain text with no card.
- Keep 6 units or more between two cards, and between a card and an object that is not its own.
- No text sits on a line. No line goes under or over an object.
- An arrowhead stops 10 units or more before the object that it points at.
- A solid line is a call. A dashed line is a reply. Do not use an arrow with two heads.

## Colours

| Token | Value | Role |
|---|---|---|
| paper | `#FAF5EA` | The background of each frame |
| ink | `#17233F` | Text and each outline |
| quiet | `#7E8598` | Text of small notes only |
| accent | `#F5B400` | The highlight mark, and nothing else. Text on the accent is ink. |
| sky | `#DDEAFB` | Your code, a service |
| mint | `#DDF1D8` | A worker, the good path |
| peach | `#FFE4CF` | Input, a request, a queue |
| lilac | `#EBE4FA` | Stored text and data |
| butter | `#FCF2CF` | Cache and memory |
| stone | `#F1EDE3` | Ground, a track, a neutral thing |

One hue has one role in the full video. No gradient, no shadow, no glow.

## The highlight

The viewer hears a name and must find that object in less than one second. The other objects stay on the screen, because the viewer needs them to see where the object sits.

| | The part in speech (`.now`) | The other parts (`.rest`) |
|---|---|---|
| Opacity | 1 | 0.45 |
| Outline | 3.5 units | 2 units |
| Accent | One mark: a short bar under the name (56 by 6 units). In a chart, the value bar takes the accent fill. | None |

- The change takes 0.5 seconds, with an ease curve.
- One part is in speech for each sentence. Two parts are in speech only when the sentence compares them; give the two `data-pair`.
- The accent colour is nowhere else in the video. If the accent is also a decoration, it stops being a signal.

Too loud: the part blinks, pulses, glows, grows, or the rest is almost gone (opacity under 0.3). The viewer then loses the rest of the drawing.

Too faint: only the colour of a thin line changes, or the rest stays near full strength (opacity over 0.6). The viewer then cannot find the part on a phone.

The test: look at `sheet.png`, where each still is 320 units wide. You must see the current object at once, and you must also see what the other objects are.

## Motion

- A scene changes with a fade of 0.5 seconds.
- Each sentence changes one thing. The change ends in 1.5 seconds or less.
- No part moves without a reason. A token that travels along a link is a reason. A box that floats is not.
