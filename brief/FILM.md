# A lesson with a film

The form of "AI Engineer from zero" for this course: one film with chapters, one diagram as the map, and the page. All three have the same parts,
the same person, the same job and the same names. Sample: txn-07 (waits for the yes of the owner).

| Thing | Where |
|---|---|
| The film | `videos/films/<id>/` (`story.json`, `scenes0.js` to `scenes2.js`, `parts.js`, `signs.txt`), its record `videos/films/checks/<id>.txt`. Engine: the plugin concept-video, never a copy in this repository |
| Its files for the site | `web/video/film/<id>.{mp4,jpg,vtt,json,voice.bin,voice.json}` (`cv.py publish`) and `<id>.m4a`, the sound for "Listen to this lesson" |
| The lesson record | the key `film` (the folder name), `lead`, and in each part `q`, `next`, `steps` [from, to], `still` "9.97", `box` (`analogy`, `world` or `mistake`) |
| The diagram | `stage`: one step for each part with the same name, 2 to 4 beats, no chips. Objects: `site/film/stage/` (new look of the store iso-objects) |
| The code of the page | `site/film/` (player, page, style). The page loads it only for a lesson with a film |
| The server | `site/filmjoin.js` joins the pieces of `tools/filmcut.py`. No film is on the GitHub release |

The older videos of a lesson stay under the chapters, in "Older videos of this lesson".
