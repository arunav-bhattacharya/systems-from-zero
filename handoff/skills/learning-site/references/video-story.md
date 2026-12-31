# The older form: the story video

Kept for the sites that already have these videos (JVM Workbench). Each new video is a concept video: see `video.md`.
Where this file says "the only form", read "the only form of that set".

There is one way to make a lesson video: the **story video**. Do not make a video in any other form: no short
claim-per-scene video, no Manim video, no flat explainer. The owner approved this form with the pilot of JVM Workbench
(conc-01, "Threads from zero") and asked that the skill name no other way.

The words of the owner: "The video can be a continuation of the lesson diagram but they can be played independently.
It should wholly explain a concept, and don't limit yourself to 4 minutes. The diagrams should clearly explain the
underlying concept in the entire page with real-life objects and very easy to understand plain English, with
ASD-STE100 for the narration. The stories should be simple, and names common and easy to say."

## What a story video is

- [O] **It continues the lesson diagram.** The same place, the same people and the same objects as the stage of the
  lesson, drawn with the same engine (`site/stage/`, `JWStage.video`). It goes deeper: more steps, more beats.
- [O] **It plays alone.** The opening scene states the problem, who has it and why it hurts, and step 2 sets the place and the person. No "as you saw", no "in the
  diagram above", no lesson number, no week, no "the last lesson".
- [O] **It explains the whole concept of the page.** Each part of the lesson has one step or more, in the order of the
  parts. Test: watch only the video. Can you say what the concept is, why it matters, what goes wrong, what fixes it,
  what it costs, and how it looks in the code?
- [O] **No time cap.** As long as the concept needs; most concept videos need 7 to 10 minutes (about 1,000 to 1,400
  spoken words, 12 to 18 steps). 10 minutes is not a limit: when a concept needs more time to be clear, go a few minutes past it. Do not
  pad, and do not cut an idea to save time.
- [O] **Real-life objects, isometric.** Each technical thing is an object from daily life (a cabinet for the heap, a
  notepad for the stack, an adding machine for a core). Take each object from the shared store `iso-objects` or from the
  object libraries of the engine. The video says the mapping one time: "In the code, a helper is a thread."
- [O] **Plain English in ASD-STE100.** Sentences of 20 words or fewer (25 at most), active voice, simple present or simple
  past, no would, could, might or should, no -ing forms, no idioms, one word for one thing. Each technical word is
  explained one time, in one short sentence, the first time the video says it.
- [O] **The real thing, too.** Along with the story and the concept, the video talks about the actual thing: the real
  API, what the JVM, the compiler or the operating system really does, and the real code and output of the lesson. About
  two thirds of the steps show a code panel (at most 8 lines of 44 characters), and the beat marks the lines that it names.
- [O] **Not all isometric.** "The complete video necessarily doesn't need to have 3d iso diagrams completely." A step
  can use a flat picture (a UML class diagram, a sequence diagram, a large code block, text) when it suits the idea and
  the narration better. `brief/STORY.md`, "Flat steps", has the tool (`brief/gen/flat.py`) and the keys.
- [O] **Design patterns: UML class diagrams.** Each pattern gets a UML class diagram of its roles, along with the story
  and the concept, and the voice marks the role that it names.
- [O] **UML looks appealing and moves with the voice.** Role pastels, no outline (`site/stage/stage.css`, "UML class and
  sequence diagrams"). A beat marks a member `"<class>.<name>"`, a link or a class; the mark animates (bar sweep, running
  dot, pop). The same pictures go on the lesson page (`"uml"` of a part) and in the lesson diagram (`"uml": [ids]` on an
  "In the code" beat). Model: pat-07, `brief/gen/pat07_uml.py`.
- [O] **Reactive streams: sequence diagrams.** The protocol (subscribe, request(n), onNext, onComplete, cancel) and
  backpressure get a sequence diagram where it makes the order of signals clear.
- [O] **Code samples everywhere else.** Each other topic uses small code examples from the lesson along with the
  concept: a code panel or a large code step, with the lines that the voice names marked.
- [O] **A simple story with common names.** At most three named people, with short names that a voice says well: Anna,
  Ben, Sam, Tom, Lily, Max, Nina, Omar, Mia, Leo, Emma, Jack. Keep the names of the lesson diagram when they are easy.

## The story

Write the plan first, in the `"plan"` key of the story file: the place, the people, the stake, the steps of the idea
(one or more for each part), the first fix that fails, the turn, the cost or the limit, the return ("In your code, look
for ..."). Then:

- Show the problem before its name. Name the concept after the picture made it clear.
- Ask the viewer to guess before a result ("Now make a guess: how long do thirty-two helpers need?"), then show it.
- Each number comes from the lesson text, from a measured run. The story is made up; the facts are not.
- [O] Order of each idea: the story picture first, then the name of the concept, then the real thing ("In the story, the
  desk is full. On your Mac, it looks like this."). The text of a code or output panel is copied from the lesson or from
  the lab output, never typed again.
- After the story beats of a step, one or two beats name the real thing. Code shows in the code panel of the step
  (`"code": {"title", "lines"}`, beats mark lines with `"line": [0]`), never as a long listing.
- Step titles are claims of 9 words or fewer. Notes have 5 words or fewer.

## The voice

- Algieba, and no other voice. One clip for each sentence.
- Numbers in words in the spoken text ("three hundred twenty-four milliseconds"). Digits stay on the notes and chips.
- Spell code for the voice in `voice` when a name reads badly: `count++` is "count plus plus".
- The captions are a WebVTT track (`.vtt`), never drawn in the picture, so the reader can switch them off.

## The files and the steps

The engine has the tools (`assets/engine/`):

| File | Use |
|---|---|
| `brief/STORY.md` | The guide for writers: the rules above, with the shape of the story file |
| `content/story/<id>.json` | The story: the shape of a lesson stage (`stage-format.md`) plus `slug`, `lesson`, `section`, `title`, `chapter`, `plan` |
| `brief/gen/<id>_story.py` | The generator that writes the story file (example: `conc01_story.py`) |
| `site/storydeck.py` | Story file to the video deck `videos/story/<id>.html`. It stops on a digit in the voice, a sentence over 25 words, or a beat of more than two sentences |
| `site/stage/player.js` | `JWStage.video(el, data)` draws one beat in a 1280 × 720 frame |
| `videos/story/render.sh` | Stills, the voice, the MP4 at 1920 × 1080, the `.vtt`, the poster and the `.json` into `web/video/story/`. A concept video is 1440p and has its own renderer |

1. Write the plan and the story file. Start from the stage of the lesson: copy its `things`, `links`, `slots`, `labels`
   and `view`, then add what the deeper steps need.
2. `python3 site/storydeck.py <id>`, then the stills:
   `NODE_PATH=~/.cache/explainer-video/node_modules node ~/.cache/explainer-video/video/render.mjs videos/story/<id>.html --stills`.
   Look at each still: no label cut or covered, the marked thing is the thing the beat names, nothing in the bottom
   118 px (the place of the captions).
3. `videos/story/render.sh <id>` (the coordinator runs it; about 16 minutes for an 8-minute video on the test Mac).
   Look at `videos/story/stills/<id>/frames.png`.
4. The renderer is the one of the explainer-video package in `~/.cache/explainer-video` (needs Node, Google Chrome,
   ffmpeg and the `--vtt` option). Only the renderer comes from there: the form of the video comes from this file.

## The rules of the site

- [O] Make one pilot story video, send it, and make the rest only after the go-ahead.
- [O] Older videos of a site stay as their own version with their own name ("Manim", "Spotlight" on JVM Workbench). The
  story video is the new version, and the reader can choose. Delete an old version only when the owner says so.
- [O] The playlist page plays the videos in order: see `page.md`, "Video playlist page".
- [O] **Audio and video in the Style menu** (owner-decisions.md "Video"). The video style chooses Iso 3D (the story
  video) or Manim (the older videos); the one a lesson does not have falls back to the other. The background score is a
  track of its own, `web/video/story/<id>.score.mp3`, made by `site/storyscore.py` (it runs `site/score.py`, the
  synthesized cinema score of AI Engineer from Zero, so there is no licence to track): one scene for each story step,
  with the times of the caption cues, at 19 dB under the voice (-35 LUFS). The page plays it in step with the video and
  dips it to 0.35 under each sentence; a gap under 1.6 s stays down. Make the score after the render, ship it with the
  four files of the video. The engine has the working code: `site/build.py` (the concept videos,
  `content/concept.json`, the `score` field), `site/app.js` (`versOf`, `verOf`, `playScore`, `avBlock`, `avSet`), the
  `extra` block of `site/origin-style.js`, and the blue font lists in `site/style.css`. JVM Workbench, commit c83a3a86.
- [O] **A site that already has short lesson videos** (claim per scene): compare the two forms for the owner, and change
  no existing video. Story videos go only to the concept lessons, as "concept videos", next to the short videos. A
  concept lesson passes three tests: its main idea is a mechanism; the idea has places or a path (something moves between
  parts); and a story explains it better than code output alone. Builds, labs, reviews, drills, set-up and career lessons
  keep their short videos. Give the owner the list, with the story picture and the real thing for each lesson, and a
  plan file in the repository. Then make one pilot.
- [O] Concept videos show in two places: their own playlist, "Concept videos", next to the playlist "Lesson videos" on
  the video page (one switch; each list has its own order, place, totals, previous and next, and plays on only to its
  own end; `#videos/concept` and `#videos/lessons` open one), and a "Concept video" block on the lesson page after the
  stage and before the first part (poster, play button, length; nothing loads before play).
- [O] **Which lessons get a concept video.** Each core lesson: a lesson that teaches a concept and passes the three
  tests above. Not the builds (capstones, workshops) and not the lessons about the use of a tool (profilers,
  benchmarks, test tools, leak hunting, migration, reading logs, interop). On JVM Workbench that was 123 of 159 lessons:
  15 capstone lessons and 21 tool lessons kept only their short videos. The same rule holds on a site with no videos:
  the core lessons get a story video, the others get none. Write the list (`content/concept.json`: `concept`, and
  `other` with the reason for each lesson) and let the owner approve it before the first render.
- **Rendering many videos.** `tools/renderq.sh` of the engine: `add <ids>`, `start` (two lanes), `status`, `stop`. Ship
  the finished videos in batches, and list what is live and what is pending after each batch. `render.sh` of this set
  encodes again at CRF 30, 33, 36 until the file is under 25 MiB. For sharp text, cut the film in place of that (`video.md`, "Sharp").
- No video loads before the reader plays it. Media answer byte ranges with 206.
- For each lesson that you write again, compare the spoken lines of each old video with the new text. List each line
  that is now wrong: the owner decides if the old version goes.
