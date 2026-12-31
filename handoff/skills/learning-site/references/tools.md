# Tools

Each file of this table that is in `assets/engine/` has the same path there.

### Tools that you can copy

| File in `jvm-workbench` | What it does |
|---|---|
| `brief/LESSON2.md` | The guide for lesson writers and stage writers |
| `brief/gen/conc03.py`, `brief/gen/conc03_stage.py` | The pilot: a lesson and its stage as data |
| `brief/gen/fig2.py` | Flat figures as SVG, wide and phone: bars, sequence, flow, compare |
| `site/kit/origin.js`, `characters.js`, `things.js` | The isometric kit, the people, 27 real-life objects |
| `brief/gen/iso/pat-05.js`, `io-05.js` | Two scenes with a good layout |
| `site/isofig.cjs`, `site/figshot.cjs` | Draw the scenes; draw and check each figure, light and dark |
| `site/stage/` | The stage: `player.js`, `stage.css`, and from the store `iso-objects`: `bundle.js`, `library.js`, `iso.css`, each `things-*.js` file |
| `site/stageshot.cjs`, `site/stagevoice.py` | Draw and check each step; make and check the audio |
| `site/origin-style.js`, `site/style.css` | The Style menu and the Origin tokens |
| `site/zshcolor.py`, `tools/zshcheck.py` (from DevOps from zero) | The colours of the commands in a terminal; the check against the real zsh plugin |
| `site/fonts/maple-mono-normal-*` (from DevOps from zero) | The default code font, with its licence |
| `site/validate.py`, `site/lessoncheck.py` | Check the record, the text and the stage |
| `site/worker.js`, `wrangler.jsonc`, `web/_headers` | Byte ranges, the Cloudflare set-up, the cache rules |
| `tools/filmcut.py`, `site/filmjoin.js` (from AI Engineer from zero) | A film over 24 MiB: cut it for the upload, join it in the worker (`video.md`, "On the site"). `worker.js` and `ship.sh` use them |
| `brief/STORY.md`, `site/storydeck.py`, `videos/story/render.sh`, `brief/gen/conc01_story.py` | The older story video (`video-story.md`): the guide, the deck maker with its text check, the renderer, an example story |

The browser tools need Google Chrome and `playwright-core`.
