---
name: "isometric-lesson-diagrams"
description: "Build step-through lesson pages, diagrams and explainer videos in the Isometric Lesson Diagrams design system (designed-to-scale look). Use when asked for isometric explainer diagrams, lesson sites, lesson videos or this design system."
---

# Isometric Lesson Diagrams

The source of truth is the design system artifact: https://claude.ai/artifact/MwCZAG4BXsGejFvufoevhB
A finished example is "How Computer Networking Works": https://claude.ai/artifact/DC839JSKKnP3ndMmGKsdXz

## Before building
1. Read the system's `project/README.md`, `project/tokens.json` and `project/palettes.md`.
2. Copy `project/components/bundle.js` and `project/components/bundle.css` into the page, inline. Build the CSS variables from tokens.json (light block, `[data-theme="dark"]` block, then spacing, radius, stroke and `--font-mono`).
3. Load fonts from Google Fonts. Defaults: Comfortaa for both diagram and text, with Google Sans Code for code and kbd.

## Page layout (always)
- Header: brand on the left; at the top right, a palette icon button that opens the style menu, then the light/dark switch (switch only, no text labels).
- Left: a list of lessons or styles. Centre: lesson head (crumb, title, three tags: time, level, step count), the `.ido-stage` with HUD chips, canvas, legend and replay/pause tools, then the stepper with an auto-play progress bar.
- Right: the step card (STEP n / N, badge, title, 2–4 sentence body, at most one callout, Back and "Next: <name>"), then the "You'll learn" checklist with SVG ticks.

## Geometry rules (always: site diagrams and video frames)
A diagram only looks isometric when everything follows the floor grid. The design system's README has the full rules; these are not optional.
- **Grid.** Every object's top-face centre sits on a grid node: x = 14i, y = 7j with i + j even (the 28 × 14 floor pattern). Use `IsoDiagram.geo.snap`, check with `geo.onGrid`, and lay out with `geo.move(x, y, 'U'|'V'|'-U'|'-V', cells)`.
- **Axes only.** Links run only along the two axes: U (down-right, slope +0.5) and V (up-right, slope −0.5). No free-angle or horizontal links between objects. Lay linked objects on shared axis lines: zigzag chains (U, V, U…) or diamonds. If two objects can't share a line, allow one bend along the axes.
- **Always `IsoDiagram.Connect(from, to, opts)`**, never hand-placed `Link` points between objects. It aims at each object's centre on one plane and stops where the line first touches the drawn outline (4 px start gap, 9 px end gap), so arrowheads stay visible and never hide behind a box. Outlines: `geo.box(x, y, a, t)` for Block, `geo.device(x, y)` for Device, `geo.server(x, y, a)` for Server's bottom unit, `geo.dot(x, y, r)` for a round node.
- **Direction.** Arrows point from sender to receiver (`heads: 'end'`). Use `'both'` only for a real two-way exchange and `'none'` for a road or a wire.
- **Height.** A straight vertical link is the third isometric axis. Use it only between objects stacked directly above each other, such as a layer stack. A link between two stacks still runs along the floor axes.
- **Step animation.** Give `Connect` an `id` (for example `{ id: 'l1' }`) and run `IsoDiagram.animate(root, 'l1', packetId)`; the packet then follows the whole route, bend included.
- **Motion and labels.** Move packets with `geo.pathAt(pts, f)` on the `pts` that Connect returned. Name pills go at `geo.under(object)`, and link labels 30 px above or below `geo.pathMid(pts)`. Show traffic with `busy: true` (the arrow stays). Keep every object, pill and packet inside the viewBox.
- **Check.** Before showing or rendering, screenshot the busiest moment of every step or scene and look: every link is on an axis, every arrowhead is visible and touches the right object, and nothing is clipped or overlapping.

## Drawing a step
Each step is a scene function returning `{links, ents, packets, over, anims, label}`, drawn with `IsoDiagram.Stage(el, scene)`:
- `Device` (person on a platform), `Block` (service), `Cylinder` (database or cache), `Server` (rack), `Slab` (platform or layer), `Link` (variants solid, dashed, off, beat, cut; give it an `id` to animate along it), `Packet` (req, back, mine, msg, poison…), `Pill` (labels, tones plain, violet, danger, sand, mint).
- Materials carry meaning: blue = service, green = worker or healthy, orange = queue, yellow = cache, purple = data, slab = where people stand.
- Animate with `IsoDiagram.animate(root, linkId, packetId, {duration, back})`. Highlight at most two active objects (`highlight: true`). Labels go in `over`.
- Set `IsoDiagram.measure` from a canvas `measureText` so pills fit the chosen font.

## Style menu (include it)
- Font for Diagram | Text (separate choices, about 60 Google Fonts in Mono, Sans, Rounded, Serif, Hand and Tech groups; load a full font only when it is picked).
- Colours: 12 palettes from palettes.md, chosen separately for light and dark; also swap `IsoDiagram.materialStops.slab`.
- Diagram: auto-play, floor grid, labels, soft shadows, arrow weight, packet speed, diagram size. Reset button. Remember everything in localStorage, wrapped in try/catch.

## Behaviour
- Auto-play advances steps after about 5.6s × the speed factor and stops on the last step; Pause and Space stop it; it is off under reduced motion.
- Keyboard: left/right arrows to step, R to replay, Space to pause.
- Use plain `#name` hash links only (for example `#trip-2`).

## Writing
Intuition first, one everyday analogy per concept, step titles that are claims, body text of 2–4 short sentences, `code` for anything typed, and illustrative numbers labelled as examples.

## Videos
Each lesson video comes in two styles that the page can switch between: **House 3D** (this design system) and **3Blue1Brown** (Manim). Both styles use the same narration timeline.
- **Resolution: 1440p (2560 × 1440), 30 fps**, for every video. House 3D: render the frame page in headless Chrome at a 1280 × 720 viewport with `deviceScaleFactor: 2`, take JPEG screenshots (quality 92) and pipe them into ffmpeg. Manim: `manim -r 2560,1440 --frame_rate 30`. Encode H.264, yuv420p, CRF 20, `-preset veryfast`, `-movflags +faststart`; one file per scene, then join with the concat demuxer and `-c copy`.
- **House 3D frames.** A `draw(scene, t, lineStarts)` function renders each frame from time alone. Follow the geometry rules above. Comfortaa for all text inside the video; set `IsoDiagram.measure` to Comfortaa 700 10.5px and wait for `document.fonts.load` on every weight before the first frame. No captions burned in.
- **Manim.** Manim CE with LaTeX, dark background, each scene waits for its narration lines by their start times and is padded to its exact length.
- **Script.** Use the venkat-style-video arc (question, familiar, pain, analogy mapped part by part, predict and pause, break the wrong model, name it, guardrail, moral) and write the words in ASD-STE100 style.
- **Voices.** Default to Despina (female) and Algieba (male) from the my-clone-voices skill. On the Mac with MLX (`~/voice-samples/.venv`, 1.7B model) all the sentences for two 4-minute videos take a few minutes; the cloud CPU and the Mac's Linux VM are far too slow (hours). So: ask for access to `~/voice-samples`, write a script there that loads the model once and writes one WAV per sentence to `narration/<voice>/<id>.wav` (skipping files that exist), give him the one command to run, then tar the folder on the device and stage that one file. Make one clip per sentence, at natural speed.
- **Check every clip by its words, not its length.** Transcribe each clip with a small speech-to-text model (faster-whisper `base.en`, audio decoded with ffmpeg to 16 kHz) and compare it with the script. A clip can be short just because it is spoken fast.
- **Never time-stretch narration.** No `atempo`, no tempo option, no browser `playbackRate` on the voice: stretching makes cloned voices warble and crack, and the browser's stretch on top makes it worse. Make speech slower only with longer pauses.
- **Lecture pacing.** Join sentences with set pauses: 0.55 s after a sentence, 0.75 s after a short one (4 words or fewer), 0.95 s after a question, plus 0.2 s before "So", "Now", "But", "Then" or "Notice". Between lines: 0.95 s, 1.4 s after a question line, 3.2 s after "make a guess"; 0.8 s at the start of a scene and 1.2 s at the end. Each line's slot is the longer of the voices, so every voice fits one timeline. Loudness-normalise to −16 LUFS. Save a sentence map for each voice (start and length of every sentence on the timeline).
- **On the page.** Videos are silent; each voice is one MP3 (the host does not serve .m4a) plus its sentence map. Play the narration sentence by sentence through Web Audio (`AudioBufferSourceNode.start(when, offset, duration)` from one decoded buffer), always at natural speed: each sentence starts when the video reaches its start time, or 0.18 s after the previous one ends if that is later. Slow, Medium and Fast change only the video's `playbackRate`, so speed changes the pauses, never the voice. Plan again on play, seek, rate change and voice change, stop on pause, waiting and end, and plan again if the video and audio clocks part by more than 0.35 s; use a token so overlapping plans never double the audio. Fall back to a plain audio element only if Web Audio fails. One file per voice, never one per speed. Captions are drawn on the page from a cue list, above the video controls. The style menu's **Videos** section has Video style, Voice and Captions.
- **Check before the full render.** Render stills of the busiest moment of each scene at full size and look at them; then render, join and check the durations against the audio.