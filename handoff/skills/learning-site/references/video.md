# Videos: the concept video

[O] Each new or redone video is a **concept video**, made with the skill **`concept-video`** (3.8 or newer, with `"style": 2` and `"records"` in its `cv.json`). The owner approved the form on AI Engineer
from zero, where all 160 lessons have one. Load that skill first and follow its order of work. It has the style, the rules for the story, the engine, the checks and examples. No skill in this session?
`companions/concept-video/GUIDE.md` has the text without the engine: write the storyboard, and ask the owner to turn on the plugin before the voice and the pictures. A repository can hold an older copy
of the engine or an older pilot film: do not use the copy, and take only the facts from the pilot.

This page only says how such a video fits into a learning site. Where it differs from another file here, this page wins.
How the film, the page and the lesson diagram fit together: `one-lesson.md`.

## The form in short

- [O] **The opening hooks and states the problem:** a drawn person in a real place, the screen of this person, "Expected" in green and "Wrong" in red, then the name of the topic, the promise and the cure in green.
  The person is the one to whom it happens. The story could happen tomorrow: no compiler, test or review stops it.
- [O] **One look for each tool,** in all films: a customer has a phone or a page, a developer with an AI has Claude Code in a dark terminal or an editor, commands and logs stand in a terminal with the oh-my-zsh look, issues look like GitHub.
- [O] **The terminal is the terminal of the page** (27 December 2026: "all later films get this terminal look"): light text on near-black, green arrow, cyan folder, the word "zsh" at the right, the Fast colours for the commands. It replaces green text on black.
- [O] **A few commands are typed** letter by letter, where the voice introduces them ("at some places", "Don't do it everywhere"): about 45 ms for a letter, always while the voice speaks. The film does not get slower.
- [O] **One example goes through the full film.** What one step makes, a later step uses. Each command on the screen has its words in the voice, and no command that the job needs is missing.
- [O] **One map of all parts** near the end of the explanation. The film may get longer when a word needs its own step ("Its ok if the size of the video grows").
- [O] **No template.** "Behind the scene" only where the cause is hidden, and each one is an object of its own topic. The list of shapes for the whole site comes first, so that no shape comes two times.
- [O] **The daily work of a developer of this subject is the story,** from step 2 on, on real screens. The comparison with real life comes one time near the start, with 10 to 15% of the words.
- [O] **The picture shows what the voice says,** at its word. Red on each problem, green on each cure, blue on each explained thing.
- [O] **Hard ideas in small steps:** the need, the smallest example with real input and output, one change, then the name. The end: when to use it, dos and don'ts with reasons, one thing to do today.
- [O] **White page, straight, calm.** Google Sans Flex, Hanken Grotesk in the panel, Maple Mono Normal, signs joined, for code. Yellow only sparingly ("Its ok to have yellow", "as long as it is used sparsely", December 2026), nothing tilted, nothing childish. About 50 drawn people for the whole site.
- [O] **Voice:** Algieba at about 200 words a minute, shown as 1x, simple technical English, no week, day or lesson number, also not in a command on the screen.
- [O] **The score belongs to the viewer.** A note button in the player switches it off, a slider makes it louder or quieter, and a list offers other scores (`scores.json`, one row for each style). The default is "Soft
  marimba AI 2" (`"default": true` in the list). A new score needs no new film. Give each item of the player the film with the voice alone (`voice`) and the id of the score inside the film (`mix`).
- [O] **The default score is inside the film.** A TV (AirPlay, Cast) plays one file only. With the score as a second sound beside the film, his Samsung TV got only the score, or only the voice, or nothing (27 December 2026). The player loads the film with its score before the list of TVs opens, and never changes the film during the connection.

## The check comes before the render

[O] On the first site the close check came after 160 films were made, and all of them were filmed again three times. So each film goes through `companions/concept-video/check.md` before its first render:

1. The maker looks at every slide with its sentence.
2. A fresh checker does the same, repairs, and writes the record of seven lines.
3. The scans find tilted things, large yellow areas, signs on letters, course numbers.
4. When the panels are final, each opening is compared with its own film.
5. The queue of films starts only when all records are there. The engine makes no film without its record.
6. Release in groups, and look at samples of the finished films.

## On the site

- [O] **One video for each lesson, with chapters.** It stands after the lesson diagram and before the first part. Each part of the page shows its own chapter. No
  set of short videos next to it. On AI Engineer from zero each lesson has one, also a build or a review; on another site, ask
  which lessons.
- [O] **Complete films, one at a time.** "Film the complete lesson one at a time" (2026-12-25): send one complete film, wait for his word, then make the next one.
- [O] **One model, then all.** The owner approves one film, and he can look at it some times and change one thing each time. Make no other film in the new
  form before his word. Then comes the list of the stories and shapes for all lessons, and his yes to it. After that the others follow without a question for each one: the core lessons first, then the rest in course order.
- [O] **Storyboard first.** For a pilot, send him the storyboard as a PDF with the last picture of each step (`cv.py DIR pdf`).
- [O] **Live in groups.** The films of a group go live when they are finished. Then look at the live pages. Keep a board with the state of each lesson, so that nothing is missed.
- [O] **Two playlist pages:** `/concepts/` (the videos of all lessons in course order) and `/core/` (the core lessons for a person
  with little time). The video button in the top bar opens `/core/`: core is the default, and a tab there leads to all videos
  (his words, 26 December 2026: "make core as default"). Each opens on the player with the playlist beside it, keeps the place, marks a video as watched after 90%,
  plays the next one at the end, and has one address for each video.
- [O] **One player.** Each video of the site has the same player, with controls in the picture, as on YouTube. Copy
  `assets/player/player.js` and `player.css` to the site (the top of `player.js` tells how), and set `--accent`. It has a
  large play button on the poster, a thin line for the place, play, next, sound, time, captions, speed and full screen. No row
  of buttons goes under the video. The controls show at a mouse move or a touch, go away after 2.5 to 3 seconds while the
  video plays, and stay while it is paused.
- [O] **Full screen.** The frame around the `<video>` goes to full screen, and one `<video>` plays the full playlist. Thus
  the full screen, the controls and the name stay when the next video starts. The name shows at the top left with the controls,
  at each touch, and not at the start of a video.
- [O] **Phones.** Full screen follows the way the phone is held. Do not turn the picture and do not lock the screen. On an iPhone
  always keep our own controls and the name: the full screen that Safari and Chrome give there to a `<video>` has the controls of
  Apple. So the frame covers the window (`fvOpen` in `player.js`). In a tab a small bar of the browser stays. Let the invisible
  page behind the video scroll, because a swipe up makes that bar small, and make the page black, because the bar takes its color.
- [O] **No bar at all on an iPhone.** Let the site open from the Home Screen: a `manifest.webmanifest` with `"display": "standalone"`
  and `"scope": "/"`, without `start_url`, an `apple-touch-icon` of 180 px, and both links in the head of each page. The progress
  of the learner is kept apart from the browser: tell the learner to export and import it.
- [O] **Mark as watched.** A button under the player and a tick in the playlist. The site marks a video after 90%. The learner can
  also mark it, or take the mark back, and the count changes at once, also in other tabs. A mark by hand wins over the automatic
  mark. When the learner takes a mark back, also forget the parts that played.
- [O] **On a TV.** A button plays the video on a TV: AirPlay in Safari, Cast in Chrome and Edge. It shows only when the browser can
  find a TV.
- [O] **Existing videos.** The new video of a lesson replaces the older ones of that lesson at the same address. Do not mix two
  forms on one page. Ask the owner which older videos to redo.
- [O] **Sharp.** The film is 1440p, compressed one time and lightly (25 to 45 MiB for 5 to 11 minutes), with the colour label that is right in Chrome and in
  Safari. `concept-video` does it. 1080p, or a second compression, makes the text soft in full screen.
- **A host with a size limit.** Cloudflare takes 25 MiB for one static file. Do not compress more, and do not make one file for each chapter: cut the film into
  pieces of 8 MiB for the upload, and join them in the worker. `assets/engine/tools/filmcut.py` and `site/filmjoin.js` do it, and the top of each file
  tells how. The method is live on AI Engineer from zero, tested over the cuts in Chrome and in the engine of Safari. Keep each film under 50 MiB (GitHub).
- A video is done only when its `.mp4`, `.jpg`, `.vtt` and `.json` all exist. Media answer byte ranges with 206.
- For each lesson that you write again, compare the spoken lines of its video with the new text, and list each line that is
  now wrong.

## The older form: the story video

JVM Workbench has more than a hundred videos in the form before this one: isometric from start to end, drawn with the stage
engine. `video-story.md` keeps its rules and tools. Use that file only to repair or finish a video of that set, or when the
owner asks for that look by name. What it says about facts, code panels, UML diagrams for design patterns and sequence
diagrams for protocols still holds for the flat half of a concept video.
