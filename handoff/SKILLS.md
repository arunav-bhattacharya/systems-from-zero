# Skills of this course

State of 31 December 2026. "Mac" is the computer where the work was done. `RPM` is the plugin folder of the Claude app:
`~/Library/Application Support/Claude/local-agent-mode-sessions/<session>/<org>/rpm`.

How the list was made: the calls of skills in the five sessions of this course, the guides in `brief/`, and the scripts in `tools/`, `site/` and the film engine.
If a skill that you have is different from the copy here (compare the sha256), use the copy here.

## The skills that count now

| Skill | Version, folder in RPM | sha256 of SKILL.md | What this course uses it for | Step | Where |
|---|---|---|---|---|---|
| learning-site | 1.16.0, `plugin_01QkHkUEcUWzFwA2g5MySDni/skills/learning-site` | `5b320fca718d` | It leads: phases, ledger (`scripts/pieces.py`), page builder, player, page checks | All | Cloud |
| concept-video | 3.9.0, `plugin_017CGekahYLrfezRo6NS62jW/skills/concept-video` | `6147e8280048` | Each film: rules, engine, 67 places with people, `check.md` | Story, script, drawing, check, render | Cloud for words and pictures. **Mac** for voice, time, listen |
| lesson-writer | 0.5.0, `plugin_01BGzQBtsMGcvJNvY54yPYak/skills/lesson-writer` | `04a116e88545` | The page: parts, labs, quiz, `lessoncheck.py` | Page text | Cloud |
| origin-design-system | 1.1.0, `plugin_01LCuJGAtkfiEVbK2gP7ZbYg/skills/origin-design-system` | `5824d58eba0a` | The look of the site and each figure on a page | Figures, page look | Cloud |
| iso-objects | plugin of the private store, `plugin_01DnmnD1cPurUG3iQNDmG12D/skills/iso-objects` | `3b175cb6704f` | Each 3D object of a lesson diagram and of the comparison in a film | Drawing | Cloud. **Not copied**, see below |
| asd-ste100 | `plugin_014fx21ujjym9NxsdT51chbP/skills/asd-ste100` | `c375ebecaa1b` | All written and all spoken words | Every text | Cloud |
| venkat-voice | `plugin_01RBJ25sgvudUTwxgSg1gwLb/skills/venkat-voice` | `d9bc17e4dc6f` | The order of the ideas in the voice of the lesson diagram | Words of the diagram | Cloud |
| my-clone-voices | `plugin_01KJ9g4eQSZEx3TmGoHc47oZ/skills/my-clone-voices` | `3fa00c59b7ca` | The voice Algieba. The film engine and `site/stagevoice.py` read its reference clip | Voice of the film, of the diagram, of "Listen to this lesson" | **Mac** |

## The skills that are old or must not be used here

| Skill | sha256 of SKILL.md | Why it is in the folder | Rule |
|---|---|---|---|
| explainer-video | `d05eeb7ec63b` (`plugin_014KV7FrahTVHZiYbhQp3NqJ`, also `~/.claude/skills/explainer-video`) | It made the older "story videos" (`videos/story/`, `site/storydeck.py`). Its cache folder `~/.cache/explainer-video/node_modules` still holds playwright-core for all tools | No new film with it |
| isometric-lesson-diagrams | `7852d37d0ba0` (`plugin_01KkHzpokp7qQ8Gvmgt9hzmQ`). A loose copy in `~/.claude/skills` is older: `0a87b66df718` | The look before iso-objects | Do not use |
| venkat-style-video | `9a0566f47c4b` (`plugin_016d3EqtH26wG3KkkcCwp4FJ`) | Ideas for the older videos | Do not use for a film. concept-video wins |
| lesson-writer, loose copy in `~/.claude/skills` | `a7e165c91e90` | Older than 0.5.0 | Do not use. It is not copied |
| the copy of concept-video inside `learning-site/references/companions/` | – | It is 3.7.0 with notes of 3.8.0 | Read `handoff/skills/concept-video` |
| the engine in `videos/concept/` | – | A first try of 23 December 2026 | Do not use |
| the kit in `videos/` (`sfz.py`, Manim, the voice Kokoro) | – | It made the 140 older lesson videos | No new video with it |

Skills of other people that were loaded one time and are not copied: caveman (a short chat style, asked for one time on 21 December 2026), and a skill for the shape of a text (its rules are in `lesson-writer/references/text.md`).
There is no custom agent: `~/.claude/agents` does not exist. Helpers were "general-purpose" agents on Opus with medium effort, with a brief from `brief/`.

## What is different in the copies

- `learning-site` and `lesson-writer`: 16 lines in 6 files are changed, because they had personal text, and this repository is public. The rules are the same. sha256 of the copied SKILL.md of lesson-writer: see the last line of this file.
- `my-clone-voices`: `refs/algieba.wav` and `refs/despina.wav` are left out. They are only on the Mac.
- `iso-objects`: its own text says "The store is private: do not copy it to a public place". It is on GitHub in the private repository `arunav-bhattacharya/iso-objects` (main, `cc9b20e1d164`), with the same SKILL.md as on the Mac. Without access to it, use the objects that the site has already: `site/stage/` (old look) and `site/film/stage/` (new look, for lessons with a film). Do not draw an object again before you looked there.

## The order for one lesson

1. learning-site: the phases and the ledger.
2. concept-video: the story and the script (`references/opening.md`, `story.md`, `panel.md`). asd-ste100 for each sentence.
3. lesson-writer: labs measured again, the page, the quiz. The page follows the film.
4. venkat-voice and asd-ste100: the words of the lesson diagram.
5. origin-design-system: the kind of each figure, then the figure.
6. iso-objects: the objects of the lesson diagram.
7. my-clone-voices: voice of the diagram and of the page. **Mac**
8. learning-site: the page checks and the release. **Mac**

## The order for one film

1. concept-video, words: `story.json`, then `cv.py DIR text`. A fresh reader. `tools/ready.py <id> words`.
2. my-clone-voices through the engine: `cv.py DIR voice time`. **Mac**
3. concept-video, pictures: `references/style.md`, `signs.md`, `people.md`; iso-objects for the comparison; then `look`, `slides`, `check`, `empty`, `scan`, `signs`.
4. A fresh checker with `references/check.md`. The record: `cv.py DIR record`.
5. `cv.py DIR render listen publish`. **Mac**

## Which one wins

1. The newest word of the owner.
2. `handoff/rules/OWNER-PROMPT.md`. It says: "This prompt wins over the plugins and over the guides in the repositories."
3. A measured fact wins over each text rule.
4. For a film: concept-video, over explainer-video, isometric-lesson-diagrams, venkat-style-video and the video chapter of learning-site.
5. For the look of the site: origin-design-system. For the parts of a page: lesson-writer. For a sentence: asd-ste100. For the order of a spoken diagram: venkat-voice. For a 3D object: iso-objects.
6. learning-site leads when none of these says something.

## Where this course goes against a skill, because the owner asked for it

| The skill says | Here | Since |
|---|---|---|
| origin-design-system: text in Atkinson Hyperlegible Next, titles in Mali, weight 400 | Playpen Sans for text, titles and diagrams, weight 350 | 20 December 2026 |
| origin-design-system: code in JetBrains Mono | Maple Mono Normal with joined signs, terminals as oh-my-zsh, code in the editor of IntelliJ IDEA (Islands) | 29 December 2026 |
| origin-design-system: a title is a claim | Page titles are short and simple. Figures keep their claim | 20 December 2026 |
| concept-video: a film of 5 to 15 minutes, a comparison of 10 to 15 percent of the words | The length is free. In the sample, the comparison is 5 percent | 29 December 2026 |
| concept-video: show the storyboard and wait for a yes. learning-site: wait at the plan, the pilot, the first stage, the first film, the roll-out | Only two stops: STOP 1 (the sample, done) and STOP 2 (the list of stories) | 29 December 2026 |
| concept-video: use the engine of the installed plugin | One fixed engine for the full round: `build/engine`, with two repairs (`handoff/engine/course.patch`) | 29 December 2026 |
| lesson-writer: labs with a local AI model | Labs in Kotlin and SQL, with Docker | From the start |
| learning-site: a page for review and one for practice in older versions | No review cards, no practice page | 18 December 2026 |
| concept-video: one film for each lesson | The film is the main one. The older videos stay on the page and in their playlist until the owner says delete | 19 and 29 December 2026 |
| iso-objects: a new object goes back to the store with `iso.py sync` | The same, but only from the Mac | – |

## What needs the Mac, and what replaces it on Linux

| Part | Why the Mac | On Linux |
|---|---|---|
| Voice of film, diagram and page | MLX (Apple Silicon), the model Qwen3-TTS 1.7B, the reference clip that is only there | `qwen-tts` with the 0.6B model on the processor is slow and sounds different. So do not mix: leave each voice for the Mac |
| Time of each word, `listen` | It needs the sound files | The Mac commits the times in `handoff/times/<id>/`. Before they are there, the engine estimates them, and `cv.py DIR build` says so |
| Pictures and checks (`look`, `slides`, `check`, `empty`, `scan`, `signs`) | Nothing. They need Node, playwright-core and Google Chrome | They must run on Linux x86 with Chrome in `/opt/google/chrome`. Not tested |
| Colours of a command (`tools/zshcheck.py`) | It reads the zsh plugin of the Mac | Install zsh-syntax-highlighting in `~/.oh-my-zsh/custom/plugins/` |
| Render and publish | The voice files, the disk, the second copy | Leave it for the Mac: `handoff/MAC.md` |
| `iso.py` | Nothing. A scene needs Chrome, one object needs Node | The same |

lesson-writer, copied SKILL.md: `f55fa8c5f165`. learning-site, copied SKILL.md: `5b320fca718d` (not changed).
