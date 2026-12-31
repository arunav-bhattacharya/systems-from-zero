# The lesson record and the builder

`assets/engine/` holds the complete site builder. Copy the folder into the repository, change `content/course.json`, put one
record for each lesson in `content/lessons/`, and run:

```bash
python3 site/validate.py content/lessons/<id>.json     # 0 errors, or the builder leaves the lesson out
python3 site/build.py                                  # makes web/: index.html, lessons/, search.json, fonts/, stage/
python3 -m http.server 8765 --directory web            # look at it
```

It needs `pip install markdown pygments`. The result has each piece of `page.md`: the groups, the TOC, the sidebar, the
search, the Style menu, the stage with its voice, the quiz, the progress and the playlist page. `web/` is
static: each host can serve it. For Cloudflare, use `wrangler.jsonc` (change the name) with `site/worker.js` and `web/_headers`.

Keep a site that has its own builder when the owner wants that. Then take the parts: `style.css`, `origin-style.js`, the
stage. The list of pieces stays the same.

## content/course.json

| Key | Meaning |
|---|---|
| `title`, `brand`, `tagline` | The name of the course, the name on the page, one sentence |
| `brandMark` | Optional: the words at the end of `brand` that sit on the highlighter in the top bar. The default is the last word |
| `eyebrow`, `lede`, `note`, `keyCaption` | The home page: the small line over the title, the paragraph under it, one line of facts after the buttons, the line under the key diagram (`page.md`, "Top bar and home page") |
| `about` | About this course: a list of [term, HTML], only facts that you checked |
| `key` | The name of the saved progress in the browser. Give each course its own. Never change it later: readers lose their progress |
| `repo` | The address of the repository, or empty |
| `languages` | `["java", "kotlin"]` shows each sample in two languages, and the check asks for the twin. `[]` for each other course |
| `check_files` | `true`: each lab file that a lesson names must be in the repository |
| `labs` | `"gradle"`: the folders and the tasks of JVM Workbench. Leave it out for each other course |
| `weeks` | `true` writes "Week 1 · Day 1" above a title. Leave it out: the owner wants no calendar words in a lesson |
| `terminal` | `{"dir": "bookshop", "branch": "main"}`: the folder and the branch in the prompt of each terminal. A lesson, or one part of it, can give its own |
| `tracks`, `sections` | The order of the lessons. Each track is in one section |

A page "Set up the labs" comes from `content/setup.md`, when the file is there.

## The record

This is the record that the engine reads. `companions/lesson-writer/assets/lesson-record.json` is the record of another site
(AI Engineer from Zero), with other names: use it only there. The full example is
`assets/engine/content/lessons/conc-03.json`, and its generator is `assets/engine/brief/gen/conc03.py`.

| Key | Content |
|---|---|
| `id`, `format` (2), `title`, `minutes`, `goal` | The title is the title in `course.json` |
| `lead` | The problem, in 40 words or fewer. It stands under the title, before the goal (`one-lesson.md`, "The page") |
| `before` | `[{id, idea}]`: earlier lessons and the idea that the learner needs |
| `warmup` | The guess before the text: `{q, options, answer, why}` |
| `sections` | The parts: `{h, body, figure or no_figure, try, refs}`, and `terminal` when the part works in its own folder |
| `terminal` | `{dir, branch}` for the full lesson. A part wins over the lesson, and the lesson wins over `course.json` |
| `figure` | `{title, lead, svg, phone, caption, legend}` |
| `try` | `{title, minutes, steps, code: {lang, src, run, file}, expect}` |
| `analogy`, `in_your_world`, `mistake` | Short texts in the parts |
| `compare` | `{title, head, rows, note}` (a table), or `{title, java, kotlin, note}` |
| `worked` | `{title, steps: [{say, code, lang}]}` |
| `lab` | `{title, minutes, files, run, steps, hints, done_when}` |
| `drill`, `quiz` (5 questions), `explain_back` | From memory, the quiz, explain it back |
| `recap`, `terms`, `deeper`, `sources` | The last group of the page |
| `stage` | The lesson diagram: `stage-format.md` |

### Code in the text

| In the text or in a box | On the page |
|---|---|
| ```` ```yaml web.yaml:6 ```` | The editor: `web.yaml` in the tab, line 6 is the line of the caret. The number is optional. The file name has no spaces |
| ```` ```json ```` | The editor, with "JSON" in the tab |
| ```` ```bash ```` | A terminal. Each line is a command, without `$` |
| ```` ```text ```` with lines that begin with `$ ` | A terminal with commands and their output |
| ```` ```text ```` | A plain listing |
| ```` ```kotlin solo ```` | Java or Kotlin with no twin, when `languages` has both |
| `"lang": "md"` in `try.code` or `drill.answer` | An answer in words: normal text |

In a box, `file` gives the name in the tab, and `run` gives the command under the code. A Java or Kotlin pair can have file names too: ```` ```java Counter.java:2 ````.

The builder shows a concept video when two things are there: its `story.json` as `content/story/<slug>.json` (it reads `slug`, `lesson` and `title`), and the
four files of `cv.py publish` in `web/video/story/` (set `"publish"` in `cv.json` to that folder). An older story video has the same places. Older videos of a site stay as their own version:
on JVM Workbench, `content/videos/<name>.json` with `web/video/<slug>.*` (Manim), and `content/videos/_spotlight.json`
with `web/video/spot/` (Spotlight).
