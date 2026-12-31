---
name: explainer-video
description: Make a narrated explainer video (MP4) in Arunav's house style. The picture form is chosen for each idea (bars, sequence, flow, anatomy, compare, code walk, timeline; isometric 3D only when something in the idea has a place). Frames are symmetric, text is Inter, labels are flat and clean, and one calm highlight marks the object that the voice names. Use this skill whenever he asks to create, redo, plan, script or storyboard a video, a lesson video, an explainer, an animated diagram or a concept animation, also when he names no style and also for one scene. Prefer it to isometric-lesson-diagrams for every video.
---

# Explainer video

A video explains one idea to a person who watches it alone, possibly on a phone. The picture and the voice must agree at each moment: the viewer hears a name and sees that object stand out.

Until now each video was an isometric 3D scene. That form fits an idea with places (a request that moves between machines). It does not fit a number, a comparison or a sequence. So choose the form for each video, and for each scene.

## The five rules of the owner

1. **Form by judgement.** Choose the picture that shows the idea with the fewest objects. Write the form and the reason before you draw.
2. **Symmetric frames.** Each frame is a mirror image about its vertical centre line, at each sentence.
3. **Inter.** Each word in the frame is in Inter. A code block can use a mono font.
4. **Clean, distinct labels.** Flat cards or plain text, short words, clear gaps, no overlap.
5. **One calm highlight.** The object in speech stands out from the rest. The rest stays visible. The highlight is not loud and not faint.

## Companion skills

Load these when the session has them. Each one adds detail; the rules in this skill are enough without them.

| Skill | Use it for |
|---|---|
| `visual-explainer:generate-video` | The deck contract and the renderer that makes the MP4 |
| `origin-design-system` | Colours, hue roles, label cards, the diagram check |
| `asd-ste100` | The words on the screen and in the script |
| `my-clone-voices` | The voice: Algieba (male) only |

## Workflow

1. **Get the facts.** Each number in the script comes from a source that you read. Do not round a measured number in a way that changes the claim.
2. **Write the storyboard** as a table: scene, claim, form, reason for the form, and the object in speech for each sentence. Read `references/forms.md` to choose a form. One claim for each scene. Most videos have 4 to 10 scenes and run 45 to 120 seconds.
3. **Write the script.** Read `references/words.md`. Each sentence names one object, and that object is the highlight.
4. **Build the deck.** Copy `assets/deck-template.html` and replace its scenes. Keep its style block and its script: they hold the highlight states. Read `references/frame.md` for the layout rules and the sizes.
5. **Check.** Run the check (below). Fix each line that it prints. Then look at each still, and at the contact sheet for the highlight.
6. **Voice and render.** Make one voice clip for each line, then render the MP4.
7. **Report** the MP4 path, its length, the voice (or "silent, with captions"), and what you did not check.

Do not stop for approval between the steps unless a fact is missing. Show the storyboard in your report.

## The deck

A deck is one HTML file. Each scene is a `<section data-say="...">` with one SVG, 1280 by 720 units. The renderer starts sentence N and sets beat N on the scene. The template script then gives each part its state:

```html
<g class="part" data-on="1" data-now="2">   <!-- visible from sentence 1, in speech at sentence 2 -->
  <rect class="shape m-mint" .../>
  <text class="name" ...>Model</text>
  <rect class="hl" .../>                    <!-- the accent mark: shown only while this part is in speech -->
</g>
```

- Sentences count from 1. The renderer starts each scene with beat 0, about half a second before the voice; the template then shows the state of sentence 1.
- `data-on`: the first sentence at which the part is visible. Default 1. Prefer 1 for each part: show the full drawing, and move the highlight. Then no frame is heavy on one side.
- `data-now`: the sentences at which the voice names this part.
- A scene with no object (a title, the last line) has `data-nohl` on its section.
- To look at a deck in a browser, open it and press the right arrow key: each press starts the next sentence.

## Check

```bash
node scripts/framecheck.cjs deck.html --stills out/
```

The check plays each sentence of each scene and measures the frame. It needs Google Chrome and `puppeteer-core` or `playwright-core` (set `NODE_PATH` to a `node_modules` folder that has one). It prints one line for each problem, for example `s3 b1 MIRROR ...`: scene 3, sentence 1, both counted from 1 as in `data-now`; `b0` is the start of the scene. A line that starts with `deck` is about the full deck. The last line is `0 problems` when the deck is clean:

| Code | Meaning |
|---|---|
| `FONT` | Inter did not load, or a text uses another font |
| `OFFCENTRE`, `MIRROR` | The frame is not balanced, or a part has no mirror partner |
| `NOW` | A sentence has no highlighted part, or more than two |
| `ACCENT` | The accent colour is on something that is not in speech |
| `LOUD`, `FAINT` | The highlight blinks, glows or grows; or the rest is too near or too far from it |
| `OVERLAP`, `CARDS`, `SAFE`, `CUT` | Text on text, cards too close, text out of the safe area, a part out of the frame |
| `SMALL`, `LONG` | A text under 15 px, or a text in the frame with more than 8 words |
| `SAY` | A spoken sentence is too long, has digits, or has a phrase that the voice says badly |

The check cannot see everything. Look at each still for a line that crosses a label, an arrowhead that touches an object, and a scene that is crowded. Then open `out/sheet.png`, which shows all stills small: you must see at once which object is current in each one. If you cannot, the highlight is too faint. If the current object is all that you see, it is too loud.

Without Chrome (a chat session), you cannot run the check. Apply `references/frame.md` by hand, give the deck to the owner, and say that the check did not run.

## Voice and render

The renderer is `video/render.mjs` of the visual-explainer plugin. It needs `ffmpeg`, Google Chrome and the package `playwright-core`.

```bash
R=~/.cache/explainer-video            # one time: a copy of the plugin's video folder, with playwright-core next to it
mkdir -p $R && cp -R <visual-explainer plugin>/video $R/ && (cd $R && npm init -y && npm install playwright-core)

node $R/video/render.mjs deck.html --lines | python scripts/voice_lines.py clips/     # one clip for each sentence
node $R/video/render.mjs deck.html out.mp4 --voice clips/
```

- The `npm install` downloads a package. Ask the owner before the first one on a computer. If `$R/node_modules/playwright-core` is there, it is done.
- `scripts/voice_lines.py` loads the voice model one time and makes `clips/<id>.wav` for each line, in the Algieba voice. It skips a clip that exists, so a changed sentence costs one clip. It needs a Mac with MLX and the `my-clone-voices` skill; run it with a Python that has `mlx_audio` (on the owner's Mac: `~/voice-samples/.venv/bin/python`).
- With no voice tool, render with `--captions` and no `--voice`, and say so.
- Do not use the female voice. Do not add music unless the owner asks, or the project has a score step of its own.
- A project with its own video pipeline (file names, timeline, captions, score) keeps it. This skill decides the form, the frame, the words and the highlight.

## Check the MP4

The frame check reads the deck, not the video. A render can still be wrong, so look at the video too:

```bash
ffmpeg -y -loglevel error -i out.mp4 -vf "fps=1/4,scale=640:-1,tile=4x4" -frames:v 1 frames.png
```

- Read `frames.png`: each frame of a scene with objects has one highlighted part, and it is the part that the voice names at that time.
- Check the length against the script: about 3 seconds for each sentence.
- If a speech recognizer is on the computer, transcribe the audio and compare it with the script. The voice can drop or change a word.

## Before you say that it is done

- The check prints `0 problems`, or you list what is open and why.
- You looked at each still and at the contact sheet.
- You looked at frames of the MP4, not only at the stills of the deck.
- Each number on the screen and in the voice agrees with its source.
- No scene says where the video sits in a series (week, day, lesson number, "the last lesson"). Name another lesson by its title.
