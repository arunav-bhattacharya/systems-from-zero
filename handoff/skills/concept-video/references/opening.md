# The opening scene

[Owner, December 2026] "The opening problem statement / opening slide was not very clear. ... You should onboard the person onto the topic by clearly stating the issue that you are going to discuss in every video." And: "The person viewing the video should get hooked into it. ... Try to make it interesting and visually attractive as much as possible while still maintaining the overall theme."

So step 1 of each film is a scene and a clear statement. The developer with his tools comes in step 2. The words of a good opening: `example/opening/step1.json`. The pictures: `example/opening-screen/`, first `own-shape.js`. The scenes in `example/opening-drawn/` and `example/opening/` are older forms, only for a film that has them already.

## What the viewer must know after 30 seconds
1. **What goes wrong.** He saw it happen.
2. **Who has the problem, and why it hurts**: a wrong answer, a lost payment, a high bill, a lost day.
3. **The name of the topic**, with its meaning in the same sentence.
4. **What he can do at the end of the video.** Two or three things.

## The story must be true to life

[Owner, 26 December 2026, about a coding agent that wrote a call to a function that does not exist, and the code went live] "The code will not compile if that method doesn't exist. It is a wrong example." A check of all 160 openings then found 77 to change. The story comes before the picture, so test it first:

- **Say each link with "so".** The model guesses 3 days, *so* the code takes a fee on day 5, *so* a customer pays a wrong fee. If one "so" is not true, the viewer stops to believe.
- **Does the thing really move?** The words of a bot do not move money: AutoPay pays by its own rule. Only a tool call, a click, or a person who believes the words does something.
- **Would somebody see it before the customer?** A compiler, a test, the first start or a review stops many faults. A fault that comes in each run never gets to a customer. Good faults are silent: a wrong number, an old rule, a missing case, a second payment.
- **Is the damage real?** Say what it costs this person, and check that it follows: a bot that names a wrong payment day does not move the payment. The customer puts the money there too late, so the payment fails.
- **Do people do this?** Nobody asks a help chat to find a product, and an inbox has no button "Back to version 7". Three customers do not have the same order number.
- **Step 2 tells the same case**, with the same names, amounts and dates.
- Use a real error text and a real command of the lesson. Measure what a model does before you say it.

## One look for each tool

The same thing looks the same in all films, also in the later steps. [Owner] "Check the appropriateness of a chat app vs a coding assistant, and they are rightly shown in the diagrams, in a consistent manner."

| What the person does | Look | Parts in the engine |
|---|---|---|
| Talks to a bot | A chat in the phone. The sender has the name of the app, never "AI model" | `chat` |
| Lets an AI write or change code | Claude Code in the dark terminal. If the measured run used another tool: the same look, title "Coding agent", no brand | `T.cc`, `T.you`, `T.did`, `T.card2`; later steps: `w.claude(..., { plain: 1 })` |
| Starts a script or a test, reads a log | A dark terminal with the real command. With `"terminal": "zsh"` it has the prompt and the colours of oh-my-zsh, and the command stands in `commands.txt` (`build.md`, "Terminals") | `T.cmd` |
| Reads or writes code | A dark editor | `T.ed` |
| Pays, reads a bill, uploads, searches | A page of that app: rows, an amount, a button, a search field. No line "Message" at the bottom | `T.line`, `T.sum`, `T.btn`, `T.note`, `T.input`, `T.load` |
| Writes or gets an email | A mail app: from, subject, text | `T.mail` |
| Speaks on the phone | A call screen with a clock. Spoken words stand in quotes, never in bubbles | `T.call`, `T.wave`, `T.says` |
| Has an interview or shows a demo | A video call: tiles, a clock, the shared board or editor | `T.video`, `T.run`, `T.says` |
| An issue, a pull request, a README | A GitHub page | `T.gh`, `T.pill`, `T.file`, `T.diff`, `T.cmt` |

A customer never sees a test result, a label, or the text that the model writes for the program. A developer never gets code out of a chat with bubbles. The person holds the device whose screen stands beside: a person with a paper letter gets the letter as the screen. The name tag names the person in the picture.

## "Behind the scene" only where something is hidden

[Owner] "Not every opening scene needs to have it. ... Not all will follow the same template." One question decides: **can the person of the scene see this thing?** If not, the panel is right: it shows what the model gets, what the search picks, what the code does. It is weak when it shows the phone one more time, only numbers, or a decoration. The object of the panel is a chapter of its own: `references/panel.md`. If the person can see the thing, take another form (`assets/frames/13-the-forms.jpg`):

| Form | When | Example in `example/opening-screen/` |
|---|---|---|
| Person, screen, panel | A hidden cause in the system | `own-shape.js`, `customer.js`, `app-page.js` (a page and no chat), `developer.js`, `terminal.js`, `video-call.js` |
| The full screen of the person | The person sees all of it | a wide editor, a whiteboard: `free` |
| Screens side by side | Two or three people, or yesterday and today | `side-by-side.js` (`T.phone`) |
| The real thing, large | A license, a letter, a page on GitHub | `real-page.js` |
| A line of time | The time is the story: a night, a day | `line-of-time.js` |

`free` draws one wide place beside the person, and `fin` draws the board beside the title (`js/screen.js`, the comment at the top). These forms have the normal font.

## The words: 5 to 8 sentences, 65 to 120 words
- **The hook, 3 to 5 sentences.** The first sentence is already the situation: "A customer writes to your support app: an agent promised my refund by June twelfth." Speak to the viewer: *your* app, *your* bot. No list of tools, no issue, no database, no log file as a start: that is step 2. The viewer must feel: this can happen in my app.
- **Say who writes the answers and which thing gets lost.** A fresh reader stopped at "the model" (which model?) and at "the oldest message falls out" (which one?). So: "An AI model writes the answers ..." and "... the oldest message falls out: the one with the promised date."
- **It gets worse, then the shock.** One wrong result, said flat: "The app says seven to ten business days. It sounds sure, it is wrong, and no error comes."
- **The problem and the name, 1 or 2 sentences.** "This space is the context window: all the text that a model can read for one answer." State the problem. Never make a riddle of it, never "so what happened here?" as the end of step 1.
- **The promise, the last sentence.** "In this video, you see what fills it, what falls out, and how to keep the important facts in."
- Only words that a person knows who uses apps and wrote a little code. The first technical word is the name of the topic. The rules of the voice stay: 20 words, 98 characters, no digits, no contraction, no -ing word for an action.

## The panel comes last

Write and draw steps 2 to the end first. Then take each word, number, name and file name of the opening from them, and the cure too. An opening that is drawn first shows numbers that the film contradicts later: in the check of 160 films this was one of the most frequent faults.

- The answer, the damage and each number come at the word that tells them, not one sentence before.
- The panel comes in the sentence that begins to explain the cause, also when this is sentence 1.
- "Expected" and "Wrong" tell the end of the story, in at most four words.
- The large line is not red any more when the title comes: "The payment fails" gets "The payment day".
- **The title waits 700 to 800 ms after its word when the panel stands at the left** (`wait: '@word+800'`), because the panel crosses the page to its place at the right. `scan` measures it.

## The picture

This is the form for a hidden cause, and most openings have it. Look at `assets/frames/0-the-opening.jpg` first. It needs `"style": 2`. "Keep everything aligned and straight. Try making best use of the screen real-estate."

1. **The person and the screen, both large.** A drawn person in a real place (`references/people.md`). A light goes from the phone in the hand to a large phone. The person writes at the first words of the voice. A developer has the window of the laptop: a terminal, an editor, an inbox.
2. **Expected, then wrong.** Two signs at the foot of the person, each at its word: green with a tick "Expected", red with a cross "Wrong" (`cue`). The thing itself, at most 22 characters: an amount, a day, "One payment". The face of the person gets worried at the word that tells the fault.
3. **"Behind the scene" comes in.** Person and screen move aside, and the drawing shows what really happened.
4. **The screen gets small** after its last new line, not before: "Do this judiciously based on whether still things are being typed in the terminal or phone screen". `KIT.scr` finds the moment itself; `shrink: [sentence, '@word']` sets it by hand, `keep: 1` = never.
5. **The hero title.** Person and screen go, the drawing stands beside the name of the topic, its meaning and the promises. **Now it shows the cure:** the wrong part is green, the large line is not red any more. This last picture is the thumbnail.

- **Who has which screen.** The person is the one to whom it happens. A customer has a phone or a page. The developer stands there only when the problem is the developer's own, and then all three parts can stand there from the first word, with the drawing calm until the story starts it.
- **Each message comes while the screen is large.** Nobody can read a new text in the small phone.
- **Straight.** Exact lines, upright edges, one left edge in a group, equal widths and gaps. A thing may turn only while it falls, and it comes to rest straight.
- **The reply is never larger than the question.**
- **Colours:** white and pale blue = a part or not decided, one strong blue for what leads, green = right, clay = wrong or lost. The important thing is blue until it is lost.
- **Fonts:** Hanken Grotesk only in the panel. Everything else is Google Sans Flex, code and commands Maple Mono Normal, also in a panel. "Don't change the font from the Hero Title onwards."
- **Each opening has another person, another place and another object** than the one before and after it.
- **At once:** person and screen stand there from the first word, and something new comes at least each four seconds, at its word.
- **A panel in the first sentence** needs a word that comes at least 1.2 seconds after the voice begins (`three: [1, '@model']`, not the second word). With an earlier word the light from the phone
  shows for three frames and goes out again: a flash (found on 26 December 2026; the check for single wrong frames stops such a film).
- No text on its head, no number with two meanings (`$700.000`). Texts stay between x 80 and 1206 and over y 650.

## Tools: `KIT.scr` (engine, js/screen.js)
It draws the whole form, and it knows from `assets/people/places.json` on which side the person is and where the phone or the laptop is. A complete opening has 30 to 60 lines: copy `example/opening-screen/own-shape.js` (a chip with a phone) or `developer.js` (with the window of a laptop).

```js
sc = KIT.scr({ id: 'd1', open: 1, pair: 'cu1-sofa', clean: 1, tag: 'Customer', app: 'Support bot', sad: [3, '@wrong'], three: [4, '@page'], off: [6, '@reranking'], panel: panel,
  cue: { want: ['$40.00', [1, '@agreed']], got: ['$60.00', [2, '@sixty']] },
  chat: [{ me: ['I agreed to $40.', 'Why did you', 'take $60?'], on: [1, '@agreed'] }, { from: 'Support bot', it: ['You took back', 'your permission.'], think: [2, '@bot'], on: [3, '@you'] }, { bad: 'Wrong', on: [3, '@wrong'] }] });
```
- `[3, '@wrong']` = in sentence 3, at the word "wrong".
- `panel(B, T)` draws the object (`references/panel.md`). The parts: `T.top(id, number, text)` the large line, `T.bar(id, x, y, w, h, text, {fill, right})` a row, `T.g(id, parts)` a group that moves as one, `T.t` and `T.row` texts, `T.box` a box with exact lines. B is the box of the panel.
- `sc.play(id, start, [[sentence, '@word', state, ms, lead], ...])` is the whole life of a part: where it starts, and at which word it goes where. It remembers its last place, so a still of any sentence is right. `sc.fade(id, 0, [[3, '@wrong', 1]])` for a colour that comes.
- `go: sc.all(7)` for a step with 7 sentences. `sc.html` is the picture.
- For a developer: `body` in place of `chat`, `three: [0]`. Places for a laptop that reaches far into the page: the head of screen.js.

Look before you film: `panel` gives 16 pictures from the panel to the end, `motion 1,12,14.6` the frames of these seconds. Look at the motion, not only at the stills.

The parts of the older openings are still in the engine for films that have them: `KIT.ink` (box, word, room, piece) and `KIT.studio` (bubbles, glass). `KIT.studio` also draws the title and the promises (`t.name`, `t.promise`) and the diagrams of the later steps. A small turn of a block is drawn straight by itself.

### What 160 openings taught

**The story**
- One simple thing goes wrong with the sound off, and gets right beside the title. If you need two things, the opening is not ready.
- The reply of the app sometimes comes after the panel, because the words need the cause first. Then it comes in the small phone, and the panel says the same thing large.
- Take names, amounts and file names from the later steps. A number that you make up gets the word "example".
- A phone or a window that is empty for more than 4 seconds looks broken: begin with a greeting (`on: [0]`), three dots (`think`), a file list or a log. An app that is no chat has `field: false`.
- Keep empty places (`T.dash`) in the panel from the start, so that it is never half empty.

**The places**
- A centred text counts with its whole box. Over the full width of a bar use `T.row(x + 14, y, h, text, size, { w: w - 28, al: 'center' })` and not `mid`.
- The large line has room for about 20 letters beside a window, 24 beside a phone.
- Laptop at the right: `x: 420, wide: 330, panelWidth: 345, shift: { x: 96 }, fade: 540 to 600`. At the left: `x: 506, wide: 332, panelWidth: 350, shift: { x: -96 }, fade: 580`.

**The moves**
- `sc.fade` takes one change in each sentence. For two changes in one sentence use `sc.play` with `o`.
- `rz` turns a part (`r` does nothing). Only a thing that falls turns.
- `T.g` needs its middle point when the part grows or shrinks.
- A block that changes its colour: fade the boxes, and write the word one time above them. A text that changes: the old one out, the new one 160 ms later.
- The panel needs 1.1 s to come in; its first change comes after that. The first promise comes after `off`.
- A part that comes out of a box or a drawer: draw the box after it, and `o: 0` until it is seen.

**The checks**
- After a change of the font or the speed, look at the last sentence of each later step too. `engine/narrow.cjs` lists all texts that are too wide for their card at one time.
- New word times are cheap: the engine calculates them when only the speed changed, and it hears only new takes.

## Before the voice

Give only the lines of step 1 to a fresh reader (a subagent) and ask: What goes wrong? For whom? Why does it matter? What is the topic? What will I learn? Would I go on? If one answer is wrong or "not clear", write the opening again.

In `story.json`, step 1 has `"open": {"problem": "...", "topic": "...", "promise": "..."}`, and `view` has `"open": [1]`, so that a check can read them.

## To add an opening to a film that exists

Put the new step in front, and move the numbers of all others (scenes `S[n]`, `view`, the chapters of the page). The voice stage finds the old takes by their words, so only the new sentences are recorded. Then make the old first step shorter where it says the same.
