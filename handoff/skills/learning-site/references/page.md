# The page

The order, the frame, the colours, the phone and the playlist page.

Where a number is missing, measure the model site and use its number.

### Order of a lesson page

| Group | Blocks, in order |
|---|---|
| Head | Breadcrumb, title, the problem and the goal as a summary (smaller than the body text), minutes |
| **Lesson diagram** | The stage. A lesson with no stage does not show this group |
| **Lesson and practice** | The film with its chapters, if the lesson has one; before you start; the guess; the parts (text, figure, code, try box, video, "Next action"); comparison; worked example; lab; from memory; quiz; explain it back |
| **Recap and references** | Remember (the recap); key terms; go deeper and sources; where we go next |
| Foot | Previous and next |

The owner named the groups, and JVM Workbench has them live in this order. The stage shows no heading of its own. The
head of a group is a name in small capitals, with what is in it at the right ("6 parts · 1 video · 1 lab").

### Frame of the page

- Sidebar on the left, content in the middle, TOC on the right. The reader can close the sidebar and the TOC.
- No hamburger. The home page has no sidebar. The sidebar head has the « button ("Hide the course list"); a hidden
  list leaves the vertical "Course" tab at the left edge ("Show the course list"). The choice stays in the browser.
- The TOC shows the groups, and the items of each group below it. The current item is marked on scroll.
- TOC and sidebar text: 12 px, and never smaller. It grows with the text size setting.
- Scroll bars are 5 px with no track. On the sidebar and the TOC they show only on scroll, and they cause no shift of the
  layout. Do not set `scrollbar-width` in Chrome: it switches the thin style off, and the thick bar comes back.
- [O] A terminal on a page has the default theme of oh-my-zsh, robbyrussell (27 December 2026): a green arrow `➜` (red after a command that failed), the folder in cyan, `git:(` and `)` in blue
  with the branch in red, on a dark window with the three round buttons of a Mac and the word `zsh`. No `$`. The colours of the command are in the next point. It is dark on each page and with
  each code theme. On a phone the branch goes away. A long command goes on in the next line, at a space. `build.py` makes a terminal of each `bash` box and of each `text` listing with lines that begin
  with `$ `; the record stays as it is. `"terminal": {"dir": "hello-devops", "branch": "main"}` in `course.json`, in one lesson or in one part (`sections[].terminal`) gives the folder and the branch. The part wins over the lesson, and the lesson wins over the course. Without it the prompt is `➜  ~`.
  The prompt is drawn by the style sheet, so the copy button and a selection give only the commands.
- [O] The words of a command have colours (27 December 2026: "Fast"). oh-my-zsh colours only the prompt; a plugin of zsh colours the command. The Style menu (Fonts, Code, "Commands in a terminal") has four themes:
  - **Fast** is the default. It is the plugin fast-syntax-highlighting: the command is green, the word after `docker`, `podman` or `git` is yellow, an option is cyan, a file or a folder is magenta, a string is yellow.
  - **Standard** is the plugin zsh-syntax-highlighting. **Catppuccin** is the same plugin with the theme Catppuccin Mocha. **Off** gives one plain colour.
  - `site/zshcolor.py` finds the parts of a command, and `style.css` (`.z-...`) has the colours. Two things are different from the plugins on purpose. Each command counts as installed, so no command is red. A path is a word that
    looks like a file of the reader (`.`, `./x`, `~/x`, or a name with a known ending), because the page cannot look at a disk.
  - When a lesson brings new commands, run `python3 tools/zshcheck.py`. It compares the result with the real plugin zsh-syntax-highlighting, letter by letter. This computer must have the plugin. It does not check the words that only Fast colours.
- [O] A code block is the editor of IntelliJ IDEA in the theme Islands (27 December 2026: "The code block in the lesson should use Intellij Islands theme"): a frame, one island, the tab of the file with a small sign for the
  kind of file, the numbers of the lines, and the line of the caret. All values come from the theme files of IntelliJ IDEA 2026.1: Islands Light on a light page, Islands Dark on a dark page. The Style menu can keep code light or dark.
  - The fence gives the file and the important line: ```` ```yaml web.yaml:6 ````. The file goes into the tab, and line 6 is the line of the caret. Without a file, the tab shows the name of the language.
  - YAML, HTML and XML, Dockerfile, JSON, Terraform (HCL), INI and TOML have their own colours, as in the IDE. Each other language has the general colours of the theme: keyword, string, number, function, remark.
  - The numbers are not in a selection and not in the copied text. A long line scrolls inside its box. A listing in `text` with no file has only the frame.
  - Java and Kotlin pairs have the same look, and the switch works as before.
- [O] The default font for code and terminals is Maple Mono Normal with joined signs: `->` and `!=` are one sign (27 December 2026: "Maple Mono Normal"). The font files and their licence are in `site/fonts/`, because no font
  service has this form. Maple Mono is in the Style menu too. Each other code font keeps the signs apart. A browser that saved the old default gets the new one, one time; each other choice stays (`origin-code-2` and `origin-cmd-2` in `site/origin-style.js`).
- [W] An answer in words is normal text, not a code box: `"lang": "md"` in the record.
- [O] A lesson about a system has one picture that the reader goes into (27 December 2026: "zoom in and zoom out from the big picture", "You can do the same in the lessons as well"). A press on a name or on a
  thing goes there; the rest gets paler; under it stand two or three plain sentences and one command that shows the same thing in the reader's own system, from a real run. Field `zoom` of a section; the drawing
  and the texts come from a generator (`brief/gen/d38_zoom.py` is a full example, `d38_map.py` a map of all parts). `tools/icons/tiles.cjs` gives the known signs as plain drawings; `known.js` is in `concept-video`.
- One text column of 700 px, also for code, figures and captions: one right edge. A hidden sidebar or TOC gives its place to the lesson, also when only one of them is hidden,
  and the diagram stands in the middle of the content. Measure it in the engine of Safari too.
- Body text 18 px, never under 17 px. The summary under the title 16 px (15 px on a phone). No text under 12 px.
- No borders and no shadows around figures, code and notes. Use tone and space.

### Top bar and home page

As on AI Engineer from Zero. JVM Workbench has them live (commits d46435c1, e5d0ba00, 5aee746e); the engine has the same code.

- **Top bar**: one row with no line under it. Brand on the left, its last word on the accent highlighter (`brandMark`
  in `course.json` names other words); on a lesson "Lesson N of M"; on the right the pages as icons (Lessons, which
  opens lesson 1, course map, plan, videos, diagrams, cheat
  sheets, glossary, set up, about), then search, timer and Style. Each icon has `aria-label` and `data-tip`: the name
  shows under it on hover and on keyboard focus, with no `title` (no double tooltip). The current page has the accent
  as a thin line under its icon. Search opens under the bar from its icon, from `/` or from Cmd K, and closes with Esc
  or a click outside. Under 600 px the page icons are a second row; test that nothing scrolls sideways.
- **Hero**: two columns, the text on the left and the key diagram on the right (one column under 900 px). Eyebrow,
  title (the last word on the accent highlighter), lede, the Start or Continue button (accent fill, ink ring), the
  course map as an underlined link, one line of facts. The text is in `course.json` (`eyebrow`, `lede`, `note`).
- **Key diagram**: one stage record in `content/key.json` (the form of `stage-format.md`), one step with one beat for
  each part of the course, drawn with objects of the library. It sits beside the hero text, with no
  controls and no fact chips; the caption shows only the sentence of now; it plays when it comes into view and starts
  again after a pause of 2.6 s. Give it a phone drawing of its own. `keyCaption` in `course.json` goes under it.
- **Course map**: the roadmap. A pill for Start, one for each part, and Done; a node for each track (its number, title,
  lessons and time), the first half of its lessons on the left and the rest on the right, the tint of its part, done
  and next marks. A switch shows the list of tracks instead; the choice stays in the browser.
- **About this course**: `course.json` `about`, a list of [term, HTML]. Write only what you checked: what the labs need
  (with measured numbers), your data, the voice and the code, where to report a problem, where the facts come from,
  the licence. With no licence file, say that all rights are reserved, and ask the owner which licence to use.

### Colour, font, theme

- One accent. It marks the one thing to look at. Each control follows the accent that the reader chose: next, previous,
  play, progress, links of the TOC. Next has the accent as its fill, and previous has its pale wash. Use the token, never a fixed colour. Test each accent, light and dark.
- One hue has one role: sky is your code, mint is a worker or the good path, peach is input, lilac is stored data,
  butter is cache and memory, stone is ground.
- Text and diagram text are Playpen Sans at weight 350 by default (`window.OriginDefaults` in `site/build.py`). Code is Maple
  Mono Normal. The other fonts are choices in the Style menu.
- A font with no web licence (SF Pro, Anthropic Sans) is only a local choice. Do not host its files.
- Light is the default. Each page and each figure works in dark.

### Phone

- Test at 390 px. Nothing scrolls sideways. The sidebar is a drawer that the "Course contents" row over the page opens.
- Each figure has its own phone drawing (340 units). Do not shrink the wide drawing. Link words go into a legend.

### Video playlist page

- One page lists each lesson video in course order, in its tracks. One player plays them one after the other.
- It shows the current video, the lesson of each video with a link, the durations, and which videos are done.
- The next video starts when one ends. The place is remembered.
- A link to the page is in the header, and each video has its own address (`#videos/<video>`).
- No video loads before the reader plays. A video counts as watched when 90% of it played; a jump does not count.
- The concept videos have a page of their own with the same behaviour: `video.md`, "On the site".
- JVM Workbench has this page live: https://jvm-workbench.ai-arunav.workers.dev/#videos

### Listen to this lesson

The whole lesson as one audio track, under the goal: play, a position bar, the time, Slow (0.9), Medium, Fast (1.15).
The place stays in the browser; "Listened" shows at 90 %. While it plays, the stage and the videos stop.

1. Write `content/listen/<id>.json`: one chapter for each part, each a list of paragraphs (one take each, 90 words at
   most, no digit and no code symbol; say "four hundred thousand", not "395,729"). `content/listen/conc-03.json` is the example.
2. `VOICE_PY=... ASR_PY=... python3 site/listenvoice.py <id>`: Algieba, two listeners per take, 0.6 s between
   paragraphs and 1.4 s between chapters. It writes `<id>.mp3` and `<id>.audio.json`.
3. `site/build.py` copies the MP3 to `web/audio/` and adds `listen` to the lesson; a track from an older script is left out.
4. Seeking needs byte ranges: `/audio/*` is in `run_worker_first` of `wrangler.jsonc`. Check `curl -r 0-1` gives 206.

Pilot one lesson first; voice the rest only after the owner says yes.
