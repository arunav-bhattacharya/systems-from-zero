# A lesson with a film

The form of "AI Engineer from zero" and "DevOps from zero" for this course: one film with chapters, one diagram as the map, and the page. All three have
the same parts in the same order, the same person, the same job, the same names and amounts. The sentences are not the same. Model: txn-07 "Two-phase commit".

| Thing | Where |
|---|---|
| The film | `videos/films/<id>/`: `story.json` (the script), `commands.txt` (each command of the laptop terminal), `scenes*.js`, `parts.js`, `signs.txt`. The record of its check: `videos/films/checks/<id>.txt` |
| What all films share | `videos/films/cv.json` (settings), `cast.js` (people), `known-data.js` (118 signs of data systems), `brands.js` (logos of products) |
| The engine | `build/engine` (not in git): a fixed copy of the plugin concept-video 3.9.0 with two repairs. `build/engine/COMMIT` says which version. A change of the plugin must not change films in the middle |
| Its files for the site | `web/video/film/<id>.{mp4,jpg,vtt,json,voice.bin,voice.json}` (`cv.py publish`) and `<id>.m4a`, the sound for "Listen to this lesson". The films are not in git: `tools/filmstore.py` keeps a second copy on the second Mac |
| The lesson record | the key `film` (the folder name), `lead`, and in each part `q`, `next`, `steps` [from, to], `still` "9.97", `box` (`analogy`, `world` or `mistake`). A generator writes it: `brief/gen/<id without the dash>*.py` |
| The diagram | `stage`: one step for each part with the same name, 2 to 5 beats, no chips. Objects: `site/film/stage/` (new look of the store iso-objects) |
| The real output | `brief/runs/<id>/`: the scripts that ran each command of the film and of the page, and their logs. A line that nobody saw does not go on a screen |
| The notes | `brief/stories/notes/<id>.md`: measured, from documentation, to run, for the drawer, concepts (known from which lesson, or new and built up at which step), film |
| The code of the page | `site/film/` (player, page, style), `site/codeblock.py` (terminals and editors), `site/zshcolor.py` (colours of a command) |
| The server | `site/filmjoin.js` joins the pieces of `tools/filmcut.py`. No film is on the GitHub release |

## How to teach

The reader can write a small program, and is new to databases, networks, operating systems and distributed systems. English is a second language.

- List each technical word, sign, tool and unit first. Known from an earlier lesson: one sentence of reminder and a link. New: a step of its own, before it is used.
- One concept: the need (something goes wrong), the smallest example with real input and output, one change in it, then the name, then the rule and its edge.
- The question comes before the operation. Numbers for the head, one line at a time. Each "must", "always" and "better" has its "because".
- The length is free. No step repeats another one.

## Gates

`tools/ready.py <id> words` before the voice, `tools/ready.py <id> scenes` before the fresh checker, a record that fits the files before the render.

The older videos of a lesson stay under the chapters, in "Older videos of this lesson", until the owner says delete.
