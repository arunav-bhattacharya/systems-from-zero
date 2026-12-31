# The look

The frames in `assets/frames/` come from approved videos. Compare your stills with them side by side. Frames 1 to 9 show the material and the layout; for people, titles and fonts the others count.

| Frame | What it shows |
|---|---|
| `0-the-opening.jpg` | One opening in four pictures: the question, the cause and the two signs, the damage, then the topic with the cure in green |
| `panels.jpg` | Six openings, each with the shape of its topic |
| `slides.jpg` | Steps 1 to 5 of a good film: each sentence and what the viewer sees at it |
| `12-the-openings.jpg`, `13-the-forms.jpg` | The drawn people in their places; eight openings with other screens and other forms |
| `10-the-people.jpg` | The fixed set of people |
| `11-people-in-slides.jpg` | A round portrait next to code, standing people in an analogy, the titles and the counter of style 2 |
| `1-the-problem.jpg` | The problem at work: an iPhone with the chat, the issue on GitHub, the log, the database |
| `2-the-analogy-one-time.jpg` | The 3D place of the analogy, and the thing that carries the idea large next to it |
| `3-each-part-one-card.jpg` | The thing as a 3D diagram: a box of glass with its parts as solid blocks, and one card for each word of the name |
| `4-when-to-use-it.jpg` | When to use it: a question, yes or no, what to do |
| `5-the-full-job.jpg` | The full job as questions with answers and ticks, and the real screens of this moment |
| `6-numbers-that-must-fit.jpg` | A 3D diagram of a limit: the tray is full after note 7, the rest fell out as clay; the table has the same colours |
| `7-dark-screens.jpg` | Claude Code and a terminal with real text. The terminal has the old look, green on black; new films have oh-my-zsh (see "Values") |
| `known-things.jpg` | The 87 known things as tiles, a container, a server that works and a dead one |
| `known-in-a-film.jpg` | Three slides before and after: one block for all, then each kind with its sign |
| `8-dos-and-donts.jpg` | Two columns, each line with its reason |
| `9-the-whole-picture.jpg` | The end: the same tray of glass between the app and the model, and one thing to do |

## Flat or 3D

| The step shows | Draw it as |
|---|---|
| A chat between a person and an app | An iPhone, full height or the upper half: `k.work.phone` with `.chat`. The same calm blue and white messages as in the opening |
| An issue, a comment, a pull request | The page of GitHub: `k.work.issue`, `.comment`, `.pr`, `.approved` |
| Work with a coding assistant | The screen of Claude Code: `k.work.claude` with `.you`, `.did`, `.out`, `.says`, `.ask`; `.cells` is the picture of `/context` |
| An app, a server, a trace, a database | Flat windows: `k.work.win`, `.card`, `.row`, `.paper` |
| A terminal, one command | The look of oh-my-zsh: `k.work.term` with `.cmd`, or `.chip` for one line on the page |
| Code, a config file | Dark editor: `k.work.ide` with `.src` |
| A thing that the industry knows by its sign (a Pod, a node, etcd, an API server, a container, an image, a database, a queue, an agent) | Its own tile: `k.known('pod', x, y, size)`, or a card, a container or a server with it (see "Known things have their known sign") |
| A real product | Its logo and its name: `k.logo('github', x, y, size)` (`engine/js/logos.js` has 47; the shapes are free, CC0) |
| The developer | `k.work.who('Nina', x, y, scale)`: a round portrait with the name (`references/people.md`) |
| The place of the analogy | 3D from the shared store: `k.draw('Clinic' ...)` |
| Numbers to compare | Flat bars on one scale: `k.bars` |
| The same questions for some things | A flat table that fills with the voice: `k.table` |
| The central thing of the lesson: a window that fills, a stack of layers, a queue, a pipe, a limit | A 3D diagram of glass and solid blocks: `k.studio.glass`, `.solid`, `.drop`, `.slide`, `.fall` (see below) |

Two to four steps show the analogy. All others show software. Step 1, the opening, has a look of its own: a drawn person in a real place (`references/opening.md`).

## 3D diagrams: the central thing of the lesson has a body

[Owner, December 2026] "You can consider using 3D objects diagrams for the Context Window slides ... or wherever you encounter something similar, to give it a more dynamic look, while still maintaining the Apple style and the slightly muted colors." And: "You can follow this 3D diagram strategy for all future videos."

The object of the opening comes back in the steps that explain it. In "Context window" the glass box of the opening is the tray of glass in steps 6, 7, 8, 13 and 17: the parts of a call drop in as solid blocks, what is over its edge turns to clay, tips and falls.

- **When:** the idea is about space, order, size, a flow, a limit, layers, or parts that make a whole: a window that fills, a stack of layers, a queue, a pipe with a filter, a pile of tokens, a scale, a track, shelves of a store, a gate. Three to six steps of a film, each with a motion that explains the sentence.
- **When not:** real screens (phone, GitHub, terminal, editor), tables, lists of questions, dos and don'ts, words. A flat thing does not get a thickness only to look nice.
- **One object, one look, in the whole film.** The same material, the same colours for the same parts, the same place. **A thing stands straight** in each step that explains: `rx -13` to `-16`, `ry 0`, so its edges are level and its top shows the depth (owner, December 2026: "I don't like the glass to be tilted"). The engine sets a small `ry` to 0 there; `"straight": false` in `story.json` gives it back. A legend or a table next to it has the same colours.
- **Colours** (`st.BLOCK`): violet instructions, teal documents and notes (`sand`), blue the person's text, mint the answer or a good result, white neutral, slate gone and not important, clay lost or wrong. Muted, never grey. The block colour `sand` is drawn in teal now, because sand looked yellow.
- **Motion:** a part comes in at its word: from above (`st.drop`), from the side (`st.slide`), and leaves over an edge (`st.fall`, with `st.tint` to clay). It lands with a small settle. After it, the picture rests.
- **The last picture tells the whole step:** what fell lies there, it does not vanish.
- **Each edge stands clear of the white page.** Glass has a line all around, also at the top ("The borders around the top of the glass seem to fade and merge with the background").
- A name fits on its block, or the block has a small sign (`st.icon`) and the legend has the name. No text under 20, also after a scale.

## Known things have their known sign

[Owner, 27 December 2026] "Some of the diagrams like the containers in which the shop pods are there are very generic, and doesn't show the type of object that they are. Can you update them to show appropriate images like pods, containers, API server, etcd, kubelet, etc. which is generally identified and referenced across industry ... Use appropriate images and not one size fits all ... You can consider using a consistent style, but not the same image again and again. Only use it if they are appropriate." And: the icons fit the Apple style of things.

See `assets/frames/known-things.jpg` (the set) and `assets/frames/known-in-a-film.jpg` (before and after).

- **Each kind of thing has its own picture.** A viewer who knows the field names it with no label. Never the same coloured block with another word on it.
- **Where to look, in this order:** 1. the logo of the product (`k.logo`); 2. this set (`k.known.names`, 87 kinds: Kubernetes, containers, network, data, AI, Git, watching); 3. the official icon set of the field (Kubernetes, CNCF, the cloud): read its licence, clean it with `engine/icons/iconpack.py`, and add it; 4. the sign that most tools of the field use for it; 5. a new sign in the same style with `k.known.add`. A plain block stays only for a thing that has no known form, such as a token or a slice of a budget.
- **One style:** a round square as an icon of Apple, a soft gradient from light to dark, a fine light edge, one white sign. The colour and the sign belong to the kind and stay the same in all films. No heptagon in one film and a tile in the next.
- **When the official set repeats itself, do not.** Kubernetes has the same gears for the API server, the controller manager and the scheduler, and only a small word tells them apart. In this set the gears are the control plane, and each program has a sign of its job.
- **The thing that holds has a body too.** A server is a metal front with drive bays and a light (`k.rack`), and the programs stand in its open bay. A container is the side of a shipping container with ribs and a name plate (`k.crate`); Docker's has the whale. A Pod is a frame with the Pod tile, and its container is in it.
- **The state shows on the thing:** the light of a dead server goes off and its front turns to clay; a dead Pod is clay, a new one green. The sign stays.
- **Only where it helps:** on the card of the thing, in its place in the diagram, at the head of its column. Not on each line of a list, not two times beside the same word, not as decoration on a card about an idea ("The facts", "Created").
- **It must stay true.** The kubelet starts a new container in the SAME Pod: the Pod stays, the container changes. A controller makes a NEW Pod.
- **The app has a name and a sign.** "Bookshop" with an open book is better than "web shop" or "App 1". The commands keep the names of the real run.

## One big picture, and a camera

[Owner, 27 December 2026] About a film for beginners: "I think it is a bit rushed and it can be paced better for someone who is new to these concepts and terminology." "You can add an animation to show when the servers grow, and explain that part clearly, which is the server, where is the pod, what is kubelet." "You can zoom in and zoom out from the big picture while explaining these concepts." "More such animations can be introduced wherever you find it fit." He asked for the same in the lesson page.

- **One picture of the full system stays the same** in all steps that explain its parts. Things that have no name yet are pale outlines. They get their sign when their word comes.
- **For each word the camera goes in, explains the thing near, and comes back out:** cluster, node, Pod, container, app, and all the way back. `k.cam` (`references/build.md`). The way in takes 1.2 to 1.5 seconds, the long way out 2 seconds. While the camera moves, the voice says "go near", "go in", "back out".
- **A number that is large grows in front of the viewer:** one server with one container, then three copies, then a second app, then the picture gets smaller and twenty servers fill the page while the counters count. Never jump from one to 120 in one sentence.
- **What travels, moves:** a request, a plan, an image goes along its arrow (`k.dot`, `k.along`). Red goes to a dead copy, green to one that answers.
- After each movement the picture rests.

## The material of flat things

[Owner, December 2026] "All the dialog boxes ... can look a little better. Consider Apple style there as well. Everything can have a richer look while still having a slightly muted color."

`engine/js/skin.js` gives this material to each flat drawing, also to boxes that a scene draws by hand with flat colours. So draw plain: a `rect` with a flat colour from the palette, `class="sheet"` for a card, `class="card"` for a label. Do not write gradients, shadows or corners in a scene.

| Thing | How it looks |
|---|---|
| Page | White, with a breath of blue at the lower edge, as in the opening |
| Card, window, table | White, corner 14 to 20, hairline `#DCE5F2` in place of a grey outline, one very soft lift |
| Head of a window | A tint that goes from light to a little darker, no line around it |
| Colour mark of a card | A short round bar inside the card, not a stripe on its edge |
| Icon | A small coloured tile with a white sign, as in the settings of an iPhone. A product keeps its own logo on a white tile |
| Tick, cross | White in a filled circle, green or clay |
| Number of a step or a question | Blue on a pale disc; white on blue when the voice is there |
| Label | A pill. The one that the voice names has the blue of the chat: `#76A7F0` to `#4680DB` |
| Selected row, card in focus | Pale blue `#DCE8FC` behind it |
| Block, bar | A soft gradient of its own colour, corner 10 to 12, no dark outline |
| Colours | Muted, but not grey: lavender, sky, mint, slate, clay. Yellow is fine for a small thing (a logo, a coin, one mark), never for large blocks or many things. No lime, no bright red |

Real screens (iPhone, GitHub, Claude Code, terminal, editor) and 3D objects keep their own look: `.own` and `.obj` are left alone.

## Values

| Thing | Value |
|---|---|
| Frame | 1280 by 720 units, made as 2560 by 1440, 30 frames a second |
| Room for the drawing | x from 80 to 1200, y down to 646. The strip below stays free for the captions of the player |
| Background | White, `#FFFFFF` (`page` in `cv.json`). He asked for white: "It looks more professional that way" |
| Text | Google Sans Flex 24 (`font` in `cv.json`; free, OFL 1.1; the panel of the opening: `hand`, Hanken Grotesk), ink `#1F2A44`. Titles 36. Nothing under 20. The setting `weight` in `cv.json` says how heavy the letters are; the owner chose `mix` (December 2026): titles semibold, labels and text medium, all drawn finer |
| Code and terminal | Maple Mono Normal 20, in medium weight, signs joined ("Use Maple Mono Normal, signs joined", 27 December 2026; before that DM Mono). Its plain letters (a, @, $, &) come from the feature `calt`: `ligatures: none` or a letter spacing brings the playful ones back, so the engine forces `calt` on each code text. Code: IntelliJ Islands Dark. Terminal: the next row |
| Terminal | The default theme of oh-my-zsh, robbyrussell, with the colours of the plugin fast-syntax-highlighting (`"terminal": "zsh"`). [Owner, 27 December 2026] "Use oh-my-zsh", "all later films get this terminal look", "Can you update the video also to use fast". Field `#15171A`, text and output `#E9EBEE`, "zsh" small at the right of the head. Prompt: arrow `#3FD36B`, folder `#3CCFE0`. Command `#3FD36B`; the word after docker, podman or git, and a string `#E9CF5E`; option `#3CCFE0`; file or folder `#D392F0`, a folder with a line under it; variable `#87D75F`; `*` `#5C9DFF`; comment `#808792`. The line that the voice names: field `#2D3744`, bar `#3CCFE0`. A failed line stays red |
| Terminal of an old film | Without the key: black, green text, the Homebrew profile. Never the two looks in one film |
| Highlight | Blue `#76A7F0` to `#4680DB` with white text on the label, a soft blue halo under the object |
| Reply, yes | Green `#5C8A67` |
| Danger, missing | Brick `#A06353`, text `#8E4636` on `#F4E2DD` |
| Lost or wrong in the opening | Clay `#DB836D` to `#C15E4A`, side `#A14B3A`, white text. One in the scene, and only from the moment when it is lost; before that it is blue like the others. Bright red is refused |
| Tone of all colours | **Deep** (owner, December 2026). He first asked for less muted colours, saw a bright set, and then said: "Instead of making it brighter can you make them a little darker from the previous muted setting", for the green and orange of Do and Do not and for the blue. So: the calm tones, about 8 points darker; texts near black ("most of the other text in black" can be darker), a second line one step lighter; a stronger shadow under each box. Scenes are written with the calm tones of this page; the table `DEEP` in `cv.py` changes them when the page is built, so no scene file changes. `"tone"` in `cv.json`: `deep`, `bright` or `calm`. A resting part gets only a little paler |
| Tone of all glass | **Graphite**, not blue (owner, December 2026): grey with a breath of blue, edges dark enough to see on a white page. Blue is for the cards and for the rim that lights up when the voice names the glass. White cards have a graphite side and line |
| Name of the topic in the opening | Black that ends in navy ("a little more black and add more blue", then "The blue can also be darker in the hero title, more like a navy"): `#000000`, `#03060E`, `#0F2A60`, `#1D4594` |
| Shadow in the opening | One faint shade on the floor, 15 to 20%. The solid side of a thing shows its depth. "Too much drop shadow" ended the first version |
| Other things | Muted teal, olive, plum and brick, always the three tones of `PRO.T` |
| Lines | Cards a hairline, arrows 2.4. A 3D object has a thin line in a darker tone of its own colour, never black |
| Arrows | An arrow that changes direction is one smooth curve (`M x,y C ...`), with no corner. A reply has its own arrow. No arrow crosses a text or a card |
| 3D objects | Round corners with one measure, a soft light edge on top, walls and bases with a real thickness, one soft shadow below |
| Against the background | Each object is clear on white. A white thing has a cool grey-blue side and line |
| Things that rest | 56% of their colour, so the eye goes to the one thing that is named. They stay solid |
| Title of a step | The colour of the hero title: black, navy, blue, as wide as the title. 36 units, weight 530; the hero title 545. "The title of each slide can have a font color style similar to how the hero title is done" (owner, December 2026) |
| Corner, top right | "4 of 16" and one thin blue line that grows. No word "Step" (owner, December 2026) |

## Rules for each frame

- One idea in one step. Two highlights at the same time only when the voice names two things.
- A label has at most four words. A sheet has at most five rows. A code panel has at most eight lines.
- An object keeps its place from step to step, as long as the story uses it.
- One object stands for one thing only, and one kind of thing has one picture ("Known things have their known sign").
- A step opens with something on the screen, and at its end both halves are used. No pale empty boxes: a card gets its first content within 6 seconds (`empty` measures it).
- The last picture of a step tells the whole step to a person who has no sound.
- The kind of picture changes from step to step: window, terminal, table, map, time line, two columns, 3D place.
- People are calm and polite: a gentle face, a natural stance, everyday clothes. Give each one an own hair, skin and clothes (`references/build.md`). No wide smiles, no emoji.
- Do not draw an arm, a hand, a hat or a logo by hand. Take a pose or a logo from the kit.

## Found by the close looks
These faults pass the automatic checks, so look for them in the slides and in `motion`:
- The first sentence of a step has no picture. Something must stand there from its first words.
- A window, a tray, a table or a card stands empty for more than 5 seconds. It comes together with its first content.
- The card "Do not" comes with its first sentence, not at the start of the "Do" list.
- Nothing new comes for 7 seconds or more.
- In the step "When to use it", the three questions come together with their numbers, in the first sentence. The answers come later, one at a time. Numbers alone are an empty picture.
- A block that falls or moves goes over no text and no label, also not for a moment. If the way is not free, it comes from the side.
- An arrow is still being drawn when the voice ends, or it points at nothing.
- Terminal text needs its dark field, also a small strip (`chip`). On the white page nobody can read it.
- Nothing moves over the title or over the step counter. The engine does this by itself: a fall that would start there starts just below (`studio.clear`).
- A movement ends when its thing has arrived. A rest at the end makes the voice wait; the engine cuts it, and a sentence that needs more than 2 extra seconds stops the film.
