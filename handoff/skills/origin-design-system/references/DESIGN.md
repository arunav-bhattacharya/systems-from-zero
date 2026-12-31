---
version: alpha
name: Origin
description: >
  The design system for "AI Engineer, from zero": lesson pages, diagrams, video frames and text.
  One sheet, two views. Prussian ink on white paper with a little warmth, one accent (marigold),
  and a diagram language in which every object has a flat drawing and an isometric drawing that
  look like the same thing. Draft 0.7, December 2026. Not yet applied to the live site.
colors:
  primary: "#17233F"          # Prussian ink: text, outlines, primary buttons
  accent: "#F5B400"           # marigold: the one place to look. A fill only. Always touches ink.
  accent-ink: "#7A5400"       # marigold as text or underline on paper (6.4:1)
  accent-wash: "#FFF0BF"      # highlighter, key idea block
  accent-options:             # the reader or the author may pick one: <html data-accent="teal">
    marigold: "#F5B400"       # default
    coral: "#FF7A59"
    mint: "#2CC5A0"
    cobalt: "#5B95FF"
    violet: "#9C82F5"
    pink: "#FF7FB0"
    teal: "#0F766E"           # deep: the text on it is white
    navy: "#27458F"           # deep
    graphite: "#4A5160"       # deep, no colour
  good: "#187045"
  good-wash: "#E0F1E3"
  warn: "#8F5600"
  warn-wash: "#FBEBCB"
  error: "#B3362B"
  error-wash: "#FAE3DE"
  on-tint: "#17233F"          # text on a material tint, the same in both themes
  light:
    surface: "#FDFCF9"        # paper: white with a little warmth
    surface-sheet: "#7866420F" # a drawing sheet: figures, code blocks. See-through, so a paper texture shows (about #F5F3EE on plain paper)
    surface-raised: "#FFFFFF" # a card on the page
    on-surface: "#17233F"     # headings (14.8:1)
    on-surface-body: "#2B3654"  # body text (11.4:1)
    on-surface-muted: "#5B6478" # meta text (5.6:1)
    hairline: "#17233F1F"
    hairline-strong: "#17233F40"
    diagram-ink: "#17233F"
    diagram-quiet: "#7E8598"  # links and marks outside the current step (3.2:1 on sheet)
  dark:
    surface: "#0F1420"
    surface-sheet: "#84AAE80F" # about #161D2C on plain paper
    surface-raised: "#1B2335"
    on-surface: "#EFEBE2"
    on-surface-body: "#D5D3CE"
    on-surface-muted: "#9AA3B6"
    hairline: "#EFEBE224"
    hairline-strong: "#EFEBE247"
    accent: "#FFC533"
    diagram-ink: "#0B1020"    # object outlines stay dark; links and labels turn light
    diagram-quiet: "#6E7689"
  material:                   # top face, left face, right face. One hue = one role.
    sky: ["#DDEAFB", "#BDD4F3", "#9FBDE8"]     # service, your code
    mint: ["#DDF1D8", "#BFE2B6", "#A2D197"]    # worker, healthy path
    peach: ["#FFE4CF", "#FACBA8", "#EFB086"]   # input, request, queue
    lilac: ["#EBE4FA", "#D5C8F1", "#BEADE5"]   # stored text, data
    butter: ["#FCF2CF", "#F3E0A1", "#E6CC7B"]  # cache, memory
    stone: ["#F1EDE3", "#DDD7C9", "#C9C2B1"]   # ground, neutral
paper:                        # <html data-paper="grain">. A texture is a small tile on the page background.
  plain: "no texture (default)"
  grain: "fine specks, like uncoated paper"
  fibre: "specks and a few short hairs, like recycled paper"
  speckle: "a few darker flecks, like egg-shell paper"
  grid: "a faint 24 px grid, like drafting paper"
paper-color:                  # <html data-tone="white">
  warm: "#FDFCF9"             # default: white with a little warmth
  white: "#FFFFFF"            # pure white
text-size:                    # <html style="--fs: 1.1">. A factor: 1 is 18 px (17 px on a small screen).
  least: 0.85
  normal: 1                   # default
  most: 1.3
text-weight:                  # <html style="--tw: 450">. Bold text is 300 more. Titles move with it.
  least: 200
  normal: 400                 # default
  most: 600
diagram-text-size:            # <html style="--dfs: 1.1">. A factor for every label in a figure.
  least: 0.85
  normal: 1                   # default
  most: 1.15
diagram-text-weight:          # <html style="--dtw: 450">. The weight of a note. A name tag is 200 more, a strong note 300 more.
  least: 200
  normal: 400                 # default
  most: 600
code-theme:                   # <html data-code="dark">, or on one .o-code block
  page: "the theme of the page (default)"
  light: "Islands Light on any page"
  dark: "Islands Dark on any page"
fonts:                        # three jobs. One choice sets titles and text together.
  text: { variable: "--font-text", default: "Atkinson Hyperlegible Next" }
  title: { variable: "--font-display", default: "Mali", note: "follows the text font when the text font is not the default" }
  diagram: { variable: "--font-diagram", default: "Atkinson Hyperlegible Next" }
  code: { variable: "--font-mono", default: "JetBrains Mono" }
typography:
  headline-display: { fontFamily: "Mali", fontSize: 43px, fontWeight: 700, lineHeight: 1.2, letterSpacing: 0 }
  headline-lg: { fontFamily: "Mali", fontSize: 28px, fontWeight: 700, lineHeight: 1.3, letterSpacing: 0 }
  headline-md: { fontFamily: "Mali", fontSize: 19px, fontWeight: 700, lineHeight: 1.4, letterSpacing: 0 }
  headline-key: { fontFamily: "Mali", fontSize: 21px, fontWeight: 600, lineHeight: 1.5, letterSpacing: 0 }
  body-lead: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 21px, fontWeight: 400, lineHeight: 1.5 }
  body-lg: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 18px, fontWeight: 400, lineHeight: 1.62 }
  body-md: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 17px, fontWeight: 400, lineHeight: 1.55 }
  body-sm: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 15px, fontWeight: 400, lineHeight: 1.5 }
  label-eyebrow: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 12px, fontWeight: 600, lineHeight: 1.3, letterSpacing: 0.08em }
  label-diagram: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 12.5px, fontWeight: 600, lineHeight: 1 }
  label-diagram-note: { fontFamily: "Atkinson Hyperlegible Next", fontSize: 13px, fontWeight: 400, lineHeight: 1 }
  code-block: { fontFamily: "JetBrains Mono", fontSize: 14px, fontWeight: 400, lineHeight: 1.65 }
  code-inline: { fontFamily: "JetBrains Mono", fontSize: 0.84em, fontWeight: 500, lineHeight: 1 }
rounded:
  sm: 5px     # tags, inline code, small buttons
  md: 8px     # blocks, code, cards, flat objects (7px inside diagrams)
  lg: 14px    # a figure sheet
  full: 9999px
spacing:
  xs: 4px
  sm: 8px
  md: 12px
  base: 16px
  lg: 24px
  xl: 32px
  xxl: 48px
  section: 72px
  measure: 700px      # the one column: text, blocks, code, figures and captions. About 86 characters in a line (900px, about 110, when "On this page" is hidden)
motion:
  state-change: { duration: 200ms, timingFunction: ease-out }
  step-change: { duration: 320ms, timingFunction: "cubic-bezier(.2,.7,.2,1)" }
  packet-travel: { duration: 900ms, timingFunction: ease-in-out }
components:
  block-key: { backgroundColor: "{colors.accent-wash}", textColor: "{colors.light.on-surface}", typography: "{typography.headline-key}", rounded: "{rounded.md}", padding: 24px }
  block-try: { backgroundColor: "{colors.light.surface-raised}", textColor: "{colors.light.on-surface-body}", typography: "{typography.body-md}", rounded: "{rounded.md}", padding: 16px 24px }
  block-mistake: { backgroundColor: "{colors.error-wash}", textColor: "{colors.light.on-surface-body}", typography: "{typography.body-md}", rounded: "{rounded.md}", padding: 16px 24px }
  block-see: { backgroundColor: "{colors.good-wash}", textColor: "{colors.light.on-surface-body}", typography: "{typography.body-md}", rounded: "{rounded.sm}", padding: 12px 16px }
  code-block: { frameColor: "#E9EAEE", backgroundColor: "#FFFFFF", textColor: "#080808", typography: "{typography.code-block}", rounded: 10px, frameRounded: "{rounded.lg}", frameGap: 6px }
  code-block-dark: { frameColor: "#26282C", backgroundColor: "#191A1C", textColor: "#BCBEC4" }
  figure-sheet: { backgroundColor: "{colors.light.surface-sheet}", rounded: "{rounded.lg}", border: none }
  figure-legend: { textColor: "{colors.light.on-surface-muted}", typography: "{typography.body-sm}" }
  diagram-tag: { backgroundColor: "{colors.light.surface-raised}", textColor: "{colors.light.on-surface}", typography: "{typography.label-diagram}", rounded: "{rounded.sm}", height: 22px, padding: 0 8px }
  diagram-step: { backgroundColor: "{colors.accent}", textColor: "{colors.on-tint}", typography: "{typography.label-diagram}", rounded: "{rounded.full}", size: 20px }
  button: { backgroundColor: "{colors.light.surface-raised}", textColor: "{colors.light.on-surface}", rounded: "{rounded.md}", height: 32px, padding: 0 12px }
---

# Origin

Working code for everything below:

| File | What it is |
|---|---|
| `@origin.css` | tokens, page, blocks, figures, the Style menu |
| `@origin.js` | the diagram kit (`window.Origin`) |
| `@characters.js` | the people, drawn once and stored as ready SVG |
| `@origin-style.js` | the page controls: the Style menu, the "On this page" button, the copy buttons |
| `@example-figures.js`, `@example-lesson.html` | three figures in a lesson, each with a wide and a phone drawing |
| `@options.html` | the options side by side |
| `@specimen.html` | the specimen sheet |

In the skill, these files are in `assets/`.

## Overview

Origin looks like a careful engineer's drawing set. A drafting office draws one building as a flat plan and as an angled axonometric, and the two belong together because the same pen made them. Origin does the same for lessons: **one sheet, two views**. A diagram may be flat or isometric. The outline, the tint, the label and the arrow never change.

The page is white paper with a little warmth, and Prussian ink. It is calm, because a lesson is long and the reader is new. One accent marks the single place to look. Everything else stays quiet. There are no frames and no rules: space and tone separate things.

Key characteristics:

- **Reading first.** About 86 characters in a line, 18 px text, generous line height. Figures sit next to the words that explain them.
- **One pen.** One ink colour and one 1.5 px outline for every object, in every kind of diagram.
- **One accent.** It means "look here now" and appears once per view. Marigold is the default.
- **No frames.** A figure, a code block and a note are areas of tone, not boxes with borders.
- **One hue, one role.** Six pale material tints. Sky is always your code. Lilac is always stored text.
- **Depth is earned.** Isometric only when place matters. Flat for sequence, structure, comparison and numbers.
- **The origin mark.** Three isometric axes that meet in a marigold dot. Every drawing starts at zero.

## Colors

- **Ink (`{colors.primary}`, #17233F)** draws every outline and sets every heading. Body text is one step softer (`on-surface-body`).
- **Paper, sheet, raised.** The page is paper. A figure or a code block is a sheet, one tone deeper, so it reads as a drawing placed on the page. The sheet is a see-through tint, so a paper texture runs under it. A menu is raised to white. There are only these three surfaces.
- **Marigold (`{colors.accent}`)** is a fill, never a text colour. On paper it has only 1.8:1 contrast, so it must always touch ink: an ink outline, ink text on top, or an ink line through it. Use `accent-ink` when the accent must be text or an underline.
- **Scope of the accent:** the current step mark, the one thing that changed in a figure, the highlighted code line, a `<mark>` in prose, the key idea block. Nothing else.
- **Accent options.** Marigold is the default. Coral, mint, cobalt, violet and pink are the other bright options. Teal, navy and graphite are deep options: `<html data-accent="teal">`. Each has its own `accent-ink` and `accent-wash`, in both themes. Text on a bright accent is ink. Text on a deep accent is white: use `var(--on-accent)`, never a fixed colour. On dark paper a deep accent gets lighter, so it still shows. Navy and graphite are close to the ink of the outlines, so "look here" is quieter with them. Pick one accent for a whole course, not one per lesson. Coral is close to the error red and mint is close to the "correct" green, so take extra care with those two.
- **Paper options.** `<html data-paper="grain">` adds a texture to the page: `plain` (default), `grain`, `fibre`, `speckle`, `grid`. The paper colour is a second choice: white with a little warmth (default) or pure white, `<html data-tone="white">`. A texture is very faint. Text must stay as easy to read as on plain paper. The tiles are made by `scripts/textures.py`.
- **Status colours** (good, warn, error) always come with a word or an icon. Colour is never the only signal.
- **Materials** are for diagrams only. Each has three flat tones (top, left, right). Flat drawings use the first tone. Never use a material as a text colour or a page background.
- **Dark theme** is a second mapping of the same roles, not an inversion. Objects keep their light tints and dark outlines. Links, labels and the floor grid turn light. Text that sits on a tint uses `on-tint` in both themes.
- Light is the default theme. Dark is the reader's choice.

## Typography

Three jobs, three choices.

| Job | Variable | Default | Where |
|---|---|---|---|
| Text | `--font-text` | Atkinson Hyperlegible Next 400, 600, 700 | body, lists, captions, small labels ("Part 1 of 6", "On this page", "Fig. 2"), UI |
| Titles (part of Text) | `--font-display` | Mali 600–700 | lesson title, section heads, figure titles, the key idea |
| Diagrams | `--font-diagram` | Atkinson Hyperlegible Next 600 | every word inside a figure, also quoted code |
| Code | `--font-mono` | JetBrains Mono 400–600, no ligatures | code blocks, inline code, file names, commands |

**Titles and text are one choice.** The default is a pair: Mali titles with Atkinson text. When a reader picks another text font, the titles use that font too. So the Style menu has three font lists, not four. An author can still set the two apart with `window.OriginDefaults = { text: 'Inter', title: 'Fraunces' }`.

The Style menu offers 78 faces for text and diagrams, and the 11 mono faces for code. It is the font list of the main site, less the 28 faces that the user took out. The list is in alphabetical order, with no groups, and it shows every name in its own face (see "Style menu"). `@options.html` shows six good picks for each job. When the title face changes, four small numbers change with it (`--dw` weight, `--dt` tracking, `--dlh` line height, `--ds` size), so every face sits well. `OriginStyle.fit` holds them.

**Text size** is a slider from 85% to 130%, in steps of 5%. It sets `--fs` on `<html>` (1 is 18 px). Everything in the reading column follows: titles, text, labels, captions and code. Drawings have their own size. The top bar and the Style menu do not change. The column stays 700 px wide, so a larger size gives fewer characters in a line. With a size under 100% the column gets narrower with the text, and the figures get smaller with it.

**Text weight** is a slider from 200 to 600, in steps of 10. It sets `--tw` on `<html>` (400 is the default). Bold words are 300 heavier than the text. Titles move with it: a title has the weight `--dw + (--tw - 400) × 1.5`, so text at 200 gives a title that is 300 lighter. A title can only get as heavy as its font allows: Mali stops at 700, so with Mali the titles get lighter but not heavier. A font with a weight axis shows every step. A font with fixed weights shows its nearest one, and many fonts have nothing under 400.

**Diagram text** has its own two sliders, because a reader who wants larger text in a paragraph does not always want larger labels. Size is from 85% to 115% in steps of 5% (`--dfs`). Weight is from 200 to 600 (`--dtw`): a note has this weight, a name tag 200 more, a strong note and a step number 300 more. Name tags, step marks and the legend under a phone drawing grow with the size. A drawing has less spare room than a page, so the size stops at 115%, and a figure must still be clear there.

Rules:

- Mali is a hand-written face. Use it only at 19 px and up, and never for body text, labels or code. It has no tight tracking, and it needs more line height than a normal title face.
- Body is 18 px with 1.62 line height. Never go under 17 px for running text, or under 12 px for anything.
- **One column, one right edge.** Text, titles, blocks, code, figures and captions all have the same width (`--measure`, 700 px). So they start at one left edge and end at one right edge. Nothing in the lesson is wider or narrower than the column. This is true on a phone too.
- A line holds about 86 characters at the normal text size. Never more than 90 while the side columns show. With a smaller text size the column gets narrower, so the line does not get longer. Headings use `text-wrap: balance`, paragraphs use `text-wrap: pretty`.
- The lead under the lesson title ("By the end, you can …") is muted grey, so the title stays the darkest thing in the head.
- **One font in a figure.** Every word in a figure uses the diagram font: names, link words, notes, and also quoted prompts and code. Never mix in the mono font. Regular and semibold only. Sentence case. Tabular figures. A reader may pick another diagram face in the Style menu; an author should not set a display face as the default.
- Titles state a claim ("Same prompt, two runs, two different replies"), not a topic ("Prompt runs").
- Small labels (SECTION 5, PART 1 OF 6, FIG. 2, TRY IT, ON THIS PAGE) use the text font: capitals, 12 px, semibold, tracked 0.08em, muted. The mono font is only for code.
- Bold means "a term you must know". Italic is for stress. A `<mark>` is for the one sentence a section turns on. One mark per section at most.

## Layout

- **Three columns on wide screens:** course list (248 px, can fold), lesson, "on this page" (216 px). The lesson column is 700 px for everything. "On this page" can be hidden with a button.
- **When a side column is hidden, the lesson uses a part of the free space, not all of it.** The column grows from 700 px to 900 px (about three quarters of the freed width) and sits in the middle of the page, with empty space on both sides. Text, code and figures grow together, so the right edge stays one line. A figure is drawn larger; it is not drawn again. A line then holds about 110 characters: the reader asked for the room. Never let the lesson run from one edge of the window to the other.
- **Spacing scale:** 4, 8, 12, 16, 24, 32, 48, 72. Sections are 72 px apart. A figure has 32 px above and below.
- **A figure sits inside the section that explains it,** directly after the paragraph that introduces it. No figure is more than one screen away from its words.
- **Section rhythm:** a question or a small story, the figure, the explanation, one key idea, then a "try it". Not every section needs every part, and the order does not change.
- **Blocks are rationed.** At most one key idea per section. Never two blocks in a row without prose between them. Never a block inside a block (the "you should see" inset in a try-it is the one exception).

## Elevation & Depth

There are no shadows and no borders on the page. Depth comes from the three surfaces. The Style menu is the only thing that floats, and it has one soft shadow.

Inside an isometric diagram, depth comes from three flat tones and one soft contact ellipse under each object. The light is always upper left. No gradients, no gloss, no blur.

## Shapes

- Radius: 5 px (tags, inline code), 8 px (blocks, code, cards), 14 px (figure sheet). Flat diagram objects use 7 px.
- Outlines: 1.5 px ink on every object. 1.2 px on tags and brackets. 1 px hairlines.
- Joins and caps are round.
- The origin mark: three 120° axes from a marigold dot with an ink ring. Use it as the logo and as the icon of the key idea block. Do not decorate with it.

## Motion & Micro-interaction

- A step-through diagram is **learner-paced**. It does not auto-play on load. Play is a button, and a pause control is always visible.
- Each step changes one thing. Animate only that thing: a packet that travels one link, or a part that appears.
- Step change: 320 ms. Packet travel: 900 ms. Hover and focus: 200 ms.
- Under `prefers-reduced-motion`, packets do not travel. The step changes with a cross-fade.
- Narration never plays over text that says the same words. Captions are the reader's choice.

## Voice & Content Strategy

- Simple English. Short sentences. One idea per sentence.
- Intuition first, then the name. One everyday analogy per concept.
- A caption tells the reader how to read the figure or what to remember from it. It does not repeat the title.
- Numbers that are only examples say so.
- "You should see" always follows an exercise, so the reader can check the result alone.

## Components

**Lesson head.** Eyebrow crumb, display title, a one-sentence lead ("By the end, you can …"), then a meta row (time, level, parts).

**Key idea** (`block-key`). Marigold wash, origin dot, one sentence in the title face at the size of the text. Its weight is the text weight plus 100, so it follows the weight slider. One per section at most.

**Try it** (`block-try`). Sheet tint, no border, play icon, time on the right, a title in the title face, numbered steps, then a mint "You should see" inset.

**Common mistake** (`block-mistake`). Error wash, warning triangle, plain text. Use for the trap a beginner really falls into, not for general notes.

**Note.** Sheet tint, no border. Use rarely. If the text is needed to follow the lesson, it is prose, not a note.

**Code block** (`code-block`). The editor of IntelliJ IDEA in the theme Islands, light and dark. A frame (`#E9EAEE`, dark `#26282C`) holds one island (`#FFFFFF`, dark `#191A1C`, radius 10 px, 6 px from the frame). In the island stand the tab of the file with a small sign for its kind (`data-lang` on `.o-code`), the run command, and a copy button: an icon, which turns into a check mark for a moment after a click. Under a thin line comes the code: 14 px mono, 1.65 line height, line numbers (`data-lines="off"` takes them away). The style sheet draws the numbers, so a copied text does not have them. The line to look at (`hl`) takes the accent wash and a 3 px accent left edge. The line of the caret (`at`) has the quiet tone of the IDE. A block follows the theme of the page. `<html data-code="dark">` or `data-code="light"` keeps all blocks in one theme on any page, and the same attribute on one `.o-code` does it for that block. Long lines scroll sideways inside the block, and the numbers stay; the page never scrolls sideways. Keep a block to about 25 lines. An answer in words is normal text, never a code block.

**Terminal** (`o-code o-term`). The default theme of oh-my-zsh, robbyrussell: a green arrow (red after a command that failed), the folder in cyan, the git branch, light text on near-black, dark on each page. The words of a command have the colours of the plugin fast-syntax-highlighting: `z-cmd` green, `z-sub` yellow (the word after `docker` or `git`), `z-opt` cyan, `z-path` magenta, `z-str` yellow. The style sheet draws the prompt, so a selection and the copy button give only the commands. No `$` in the text. On a phone the branch goes away.

**Figure.** `FIG. n` on its own line, a claim title, a sheet with no border, a legend on phones, a caption. See Diagrams.

**Links.** Ink text with a 1.5 px `accent-ink` underline. Hover adds the marigold wash.

**Top bar.** The mark, the course name, and two icon buttons: "On this page" and "Style". No border under it. The bar stays at the top of the window. It moves away when the reader scrolls down. It comes back when the reader scrolls up, when the pointer touches the top edge of the window, or when a key press puts the focus in it. It stays while a menu is open. While it lies over the text it has one hairline under it, and this is the only rule on the page. `origin-style.js` does this with `data-nav` on `<html>` (`hide`, `float`). `OriginStyle.init({ bar: false })` keeps the bar in place.

**Progress.** A 2 px ink bar under the top bar with an accent tip.

**On this page.** Numbers and muted text in the text font, no rules. The current part is ink, semibold, and its number becomes an accent dot. An icon button in the top bar hides and shows it (`<html data-toc="off">`), and the text column takes a part of the free space. On a screen under 900 px the same button opens the list as a panel under the top bar.

**Icon buttons.** Copy, "On this page" and Style are icons, 16–18 px, 1.5 px line, with an `aria-label` and a `title`. The Style icon is two sliders.

**Sliders.** A 4 px track, ink up to the knob. The knob is the Origin dot: an 18 px accent circle with a 1.5 px ink outline. The value is on the right of the heading.

**Style menu.** One button opens it. Theme (light, dark), accent (nine dots: six bright, three deep), paper colour (warm white, pure white), paper texture (five tiles), then one part named "Font, size and weight", and "Reset to the Origin defaults". That part has one switch: Text, Diagrams, Code. Under it are the controls of the chosen one only: a font list, a size slider and a weight slider for text and for diagrams; a font list and a theme switch (as the page, light, dark) for code. So the menu shows one list and two sliders at a time, not three lists and four sliders. The font list is a button that shows the current font in its own face. It opens in place. Every row shows its name in its own face, in alphabetical order, with a check mark on the current one. A search box is on top. A click sets the font and the list stays open, so the reader can try several and watch the page. Arrow keys, Enter and Esc work. The previews cost one small request, sent when a list opens for the first time: it brings only the letters of the names. A whole font loads only when the reader picks it. A font of the device (SF Pro, Palatino) shows only where it is installed. On a phone it opens from the bottom of the screen. The choice is saved on the reader's device. An author sets the course default with `window.OriginDefaults = { accent: 'teal', paper: 'grain', size: 110, weight: 450, dsize: 105, codetheme: 'dark' }` before `origin-style.js` loads.

## Do's and Don'ts

Do:

- Put each figure next to the words that explain it.
- Use marigold once per view, and always against ink.
- Use the same tint for the same role in every lesson.
- Label objects directly. Use a legend only for link words on a phone.
- Keep every label parallel to the page, also in isometric scenes.
- Write titles and figure titles as claims.

Don't:

- Don't set running text wider than 90 characters (about 110 when the reader hides the side columns) or smaller than 17 px.
- Don't make a figure or a code block wider or narrower than the text column.
- Don't draw a figure that leans to one side. Centre it, and mirror the pairs.
- Don't use a rounded display face (for example Comfortaa) for labels or body text.
- Don't draw an isometric scene when nothing in the idea has a place.
- Don't use colour alone to carry a meaning.
- Don't use gradients, drop shadows, glows or glass.
- Don't draw a border or a rule around or under a figure, a code block or a note.
- Don't use double-headed arrows. Draw two arrows.
- Don't draw an arrow with a sharp corner. Use one smooth curve.
- Don't draw a code block or a terminal of a figure or a video as a pale card. A terminal has the look of oh-my-zsh: light text on near-black, a green arrow, the folder in cyan (owner, 27 December 2026; before that black with green text, Homebrew). Code uses IntelliJ Islands Dark (on a light page, code blocks follow the code theme of the Style menu).
- Don't draw a product logo by hand. Use its real shape (Simple Icons, CC0) with its name as text, and only to name the product.
- Don't put a tag on top of a link.
- Don't stack two blocks without prose between them.

## Diagrams

### Choose the kind

Start with the text, not with a kind of drawing. First decide if the text needs a figure at all: one fact is a sentence, a list with no relations is a list, many items with the same properties are a table. Then write the claim in one sentence, and ask these questions in order. The first "yes" gives the kind.

| # | Question | Kind | View |
|---|---|---|---|
| 1 | Must the reader compare numbers? | **Chart** | Plan (flat) |
| 2 | Is it one piece of text or data and its parts (a prompt, a payload, a file)? | **Anatomy** | Plan |
| 3 | Is it the same thing in two versions (before and after, good and bad)? | **Compare** | Plan, two panels |
| 4 | Do two to four parties talk in turns, and does the order matter? | **Sequence** | Plan |
| 5 | Does one thing move forward through stages, or change state? | **Flow** | Plan, left to right |
| 6 | Do the things have a place (inside, between, a layer, a trip through a system)? | **System** | Axon (isometric) |
| 7 | Is it about how terms relate? | **Map** | Plan, rare |

Numbers come first, because a number inside a drawing is hard to compare. Place comes late, because most ideas have no place and an isometric scene costs the reader more effort. So only question 6 gives an isometric drawing.

Limits for one figure: 7 objects, 5 steps, 4 parties, 4 words in a label, 1 accent. Over a limit, split the figure. Before drawing, say the choice in one line: the claim, the kind, the reason.

The full method is in `choose-a-figure.md` (next to this file): signal words in the text, what to do when two kinds fit, which chart to draw, worked examples, and a layout for each kind.

### One object, two drawings

Every object has a plan drawing and an axon drawing with the same outline weight, the same tint, the same glyph and the same tag.

| Object | Plan | Axon | Material |
|---|---|---|---|
| Person | the detailed character, standing | the same character on a small floor disc | role tint on the body |
| Service | rounded box with a glyph | block with the glyph on the left face | sky |
| Worker | rounded box with a gear | block | mint |
| Store | flat cylinder | cylinder | lilac |
| Text (prompt, file) | two sheets with ruled lines | a low stack of sheets | lilac |
| Queue | box with three bars | long low block | peach |
| Cache | box | low block | butter |
| Model | dark chip with pins | dark low tile with contacts | ink |
| Ground, layer | line | slab | stone |

People are the detailed characters from the lesson library (customer, engineer, agent, student, librarian, teacher, bot). They follow four rules:

- **Re-ink.** The outline is `diagram-ink`. Gradients become the flat tones of the role tint. Skin has three flat tones. No blurred shadow.
- **At most three per figure.** A character pulls the eye. More than three, and the idea loses.
- **Never smaller than 56 px tall on the screen.** Below that the face and the prop blur. On a phone the drawing changes, not the character: see Responsive Behavior.
- **Small places use the badge.** A badge is the head and shoulders of the same character in a circle (`Origin.badge`). Use it in a legend, a table, a chat bubble, or any place under 56 px.
- **Drawn once.** `@characters.js` holds every character as ready SVG, facing right and left. `tools/bake-characters.js` makes that file from the lesson library.
- **A new role needs a drawing.** If a lesson needs a role that does not exist, use the nearest one and name it with the tag. Add a new character only when the role comes back in many lessons.

The simple figure (a body and a head, one tint) stays in the kit as a fallback for crowds and very small sizes.

### Grid and geometry (axon)

- Floor nodes are at x = 14i, y = 7j with i + j even (a 28 × 14 diamond). Every object centre sits on a node.
- Links run only along the two floor axes: U (down-right) and V (up-right). One bend along the axes is allowed.
- A link aims at the object's centre and stops where it meets the drawn outline, with a 7–8 px gap.
- A vertical link is only for objects stacked directly above each other.
- Objects are large enough to read: a service block is about 110 px wide in a 700-unit view. Leave about 14 nodes between linked objects.

### Symmetry

A drawing is a mirror image about its vertical centre line, as far as the idea allows. A reader sees balance before any word.

- **One centre line.** The main object sits on it. If there is no main object, the middle of the group sits on it.
- **Mirror pairs.** Two things with the same role sit at the same distance from the centre line, at the same height, with the same size.
- **Equal gaps.** Things in a row or a column have the same space between them. Use steps of 8.
- **Equal margins.** The free space on the left and on the right is the same. Top and bottom are close to equal.
- **Balanced side text.** When notes sit on one side, the other side gets the same room. If nothing belongs there, put the note on the centre line under the drawing.
- **Words on the centre line are centred.** A label for the whole drawing, or for a pair, sits on the centre line.
- **Isometric scenes:** the centre object on the centre line, arms of the same length, every object on a node, tags in mirror pairs.
- **Marks in mirror places:** the middle of a link, or one third from each end.
- **The accent is the exception.** It marks one thing only, so it is not mirrored.
- **The wide drawing is 700 wide**, the width of the column. So the figure ends where the text ends, and one unit is one pixel.

`Origin.mount` checks the left and right margins and writes a warning to the console when they differ by more than 16. `Origin.balance(svg)` gives the numbers.

### Lines

| Line | Meaning |
|---|---|
| Solid, arrowhead | a call: something goes out |
| Dashed 5 4.5, arrowhead | a reply: something comes back, or happens later |
| Dotted 1 4.5, no head | belongs to, refers to |
| Quiet colour | not part of the current step |

All lines are 1.5 px. One filled triangular arrowhead. **A line that turns is one smooth curve, never a line with a corner** (owner, 2026-12-24); `link` in `origin.js` does it. A straight line stays straight when both ends are on one line. An out-and-back pair is two parallel lines 14 px apart, never one line with two heads. Every link has a short text label next to its step mark.

### Marks and labels

- **Name tag:** raised fill, 1.2 px ink outline, 5 px radius, 12.5 px semibold. It sits under the object. If a link runs there, it moves to the free side.
- **Step mark:** a 20 px circle with a number. The current step is marigold. All other steps are quiet (raised fill).
- **Note:** plain 13 px text on the sheet, muted. Semibold ink for the current step.
- **Accent tag:** marigold fill. Only for the one thing that changed.
- No legends when direct labels fit. No text under 12 px at the size the reader sees it.
- **Legend (phones).** Link words move out of the drawing into a numbered list under it. The numbers are the step marks. The current step is bold with an accent mark.

### Focus

One step shows one change. The current link is ink and its mark is marigold. Other links take the quiet colour. Objects never fade below full colour unless they are truly absent in this step; then draw them as a dashed outline.

### Figure frame

Above: `FIG. n`, then a claim title. Below: a caption that starts with a bold instruction ("Read it top to bottom."). The sheet has no border and never shows a scroll bar. Every SVG has `role="img"` and an `aria-label` that tells the whole story in words.

## Code & Media

- **Syntax colours** are those of IntelliJ Islands. Light: text #080808, comment #8C8C8C italic, keyword #0033B3, string #067D17, number #1750EB, function name #00627A, constant #871094, annotation #9E880D. Dark: text #BCBEC4, comment #7A7E85, keyword #CF8E6D, string #6AAB73, number #2AACB8, function name #56A8F5, constant #C77DBB, annotation #B3AE60. Classes: `t-com`, `t-kw`, `t-str`, `t-num`, `t-fn`, `t-const`, `t-ann`.
- More classes: `t-key` (a key of YAML, the colour of a keyword), `t-tag` (an HTML tag: light #0033B3, dark #D5B778), `t-field` (a key of JSON or an attribute of Terraform: the colour of a constant). A comment is italic only in the light theme.
- All values were read from the theme files of IntelliJ IDEA 2026.1 (Islands Light, Islands Dark, and the editor schemes Light and Islands Dark). For a new language, read the file again; do not guess a colour.
- **Maple Mono** and **Maple Mono Normal** are in the font list for code. The Normal form has plain letters and joined signs (`->` is one sign). Copy the folder `assets/fonts/` with its licence next to `origin-style.js`. For a course of the owner it is the default: `OriginDefaults = { code: 'Maple Mono Normal' }`. After a change of a default, drop the old saved value one time, or a reader who opened the page before does not see the new one.
- **Video frames** use this system unchanged: sheet background, the same objects, the text face for every label. A video frame and a page figure of the same scene must look the same.
- **Video poster:** the first frame with the figure title. No autoplay.
- **Narration** is one sentence per clip at natural speed. Speed controls change the pauses, never the voice.

## Responsive Behavior

- Under 900 px the side columns fold away. Body text is 17 px. The lesson comes first; the course list is behind a button.
- **Every figure has two drawings: wide and phone.** The page shows the phone drawing when the sheet is narrower than 560 px (`OriginFigures.PHONE`). A figure never pans sideways and never shrinks to fit.
- **In the phone drawing, objects keep their size and the space between them shrinks.** Characters stay about 70 px tall. Links are shorter. Flat figures stack top to bottom.
- **Words leave the drawing.** Name tags stay. Link words move to the legend under the drawing. No label is under 12 px.
- **Figures and code blocks keep the side margin of the text on a phone**, so the right edge is the same for everything.
- A phone drawing shows the same step, the same objects and the same accent as the wide drawing. Only the layout differs.
- Tap targets are at least 44 px.
- Code scrolls inside its block. On a phone the run command sits under the file name.

## Iteration Guide

1. Change tokens in the front matter first, then in `@origin.css`. Keep both in step.
2. To add a diagram object, draw the plan and the axon form together, and add a row to "One object, two drawings".
3. To add a colour, name its one role. If it has no single role, do not add it.
4. Draw every new figure twice: wide and phone. Check both in dark theme and in greyscale.
5. To change a default (accent, paper, a font), change it for one course with `window.OriginDefaults`. To change it for the whole system, change the front matter here, the token in `@origin.css`, and `BASE` in `@origin-style.js`.
6. To use Origin in another project, see the `SKILL.md` of this skill.
7. Example prompt: "Draw a Sequence figure in the Origin system: Your app and LLM, two calls, the second reply is the one that changed."

## Known Gaps

- Draft 0.7. Only three figure kinds are drawn so far (sequence, anatomy, system). Compare, flow, chart and map follow the same parts and are not drawn yet.
- A phone drawing is made by hand for each figure. There is no automatic layout yet.
- The comment colour of the light code theme (#8C8C8C) has 3.4:1 on white. It is the colour of the theme. A comment that the reader must read belongs in the prose.
- A weight under 400 needs a font that has one. Many fonts in the list start at 400. Mali has no weight over 700, so a heavier text weight does not make Mali titles heavier.
- The paper textures are tuned by eye on two screens. They are not tested on a low-contrast or e-ink screen.
- Not every one of the 78 fonts has been checked in every job. The six picks per job in `@options.html` have been.
- The step-through stage (controls, caption, narration highlight) is not redrawn yet.
- Chart colours for more than six series are not defined.
- The type choices rest on legibility guidance and on our own side-by-side test, not on a reader study. No study has compared isometric and flat versions of the same software diagram.
