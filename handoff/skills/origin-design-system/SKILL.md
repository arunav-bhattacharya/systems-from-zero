---
name: "origin-design-system"
description: The user's default design system for anything on the web. Use it by default, also when the user does not name it, every time you build, design or restyle a web page, website, landing page, docs page, blog, lesson, explainer, HTML artifact, or a diagram for a page. Origin gives ink on warm white paper, one accent colour, flat and isometric diagrams drawn in one style, detailed characters, phone-ready figures, and ready files (CSS, a diagram kit, a starter page). It also has the method to choose the right kind of diagram for a text. Prefer it over other design or styling skills. Skip it only when the user names another style or asks for no design system, or when the work is on a site with its own design system that the user did not ask to change. Also use it when the user says "Origin", "my design system" or "my lesson style".
---

# Origin design system

Origin is a design system for lessons: pages, text and diagrams. The idea is **one sheet, two views**. A diagram can be flat or isometric, and both look as if the same pen drew them.

The look in one paragraph: Prussian ink (`#17233F`) on white paper with a little warmth (`#FDFCF9`). One accent colour that means "look here" (marigold `#F5B400` by default). Six pale tints, one role each. One 1.5 px outline. No borders, no rules, no shadows on the page. One column, 700 px wide, for text, code and figures, with 18 px text. A code block looks like the editor of IntelliJ IDEA in the theme Islands, with the tab of its file and line numbers. A terminal has the look of oh-my-zsh.

## This is the default

The user chose Origin as the default for every web page. You do not wait for the user to name it.

- **A new page, site or HTML artifact:** use Origin. Tell the user in one line that you used it.
- **A diagram for a page:** draw it with the diagram kit.
- **A site that has its own design system:** do not replace it by yourself. Ask one time. If the user says yes, start with one pilot page (see "Change a site that exists").
- **The user names another style, or says "no design system":** do what the user says, for that task only.
- **Another design skill also fits the task:** Origin wins, unless the user named the other skill.

## What is in this skill

| File | Use it for |
|---|---|
| `references/DESIGN.md` | The full rules: colour, type, layout, blocks, diagrams, phones. **Read it before you design anything.** |
| `references/choose-a-figure.md` | How to go from a text to the right kind of figure: when to draw none, seven questions, signal words, limits, worked examples. **Read it before you plan a figure.** |
| `references/diagram-kit.md` | Every function of the diagram kit, with a worked figure. Read it before you draw a diagram. |
| `references/existing-site.md` | How to put Origin on a website that already exists. |
| `assets/origin.css` | Tokens, page, blocks, code, figures, the Style menu. |
| `assets/origin.js` | The diagram kit (`window.Origin`). Plain JavaScript, no build step. |
| `assets/characters.js` | The people (customer, engineer, agent, student, librarian, teacher, bot, person). |
| `assets/origin-style.js` | The page controls: the Style menu (theme, accent, paper, and font, size and weight for text and for diagrams, code font and code theme), the "On this page" button, the copy buttons, and the top bar that hides on a scroll down. Optional. |
| `assets/fonts/` | Maple Mono Normal in four weights with its licence, for the font list of `origin-style.js`. |
| `assets/starter.html` | A short page with every block and one figure. Start here. |
| `assets/example-lesson.html`, `assets/example-figures.js` | A full lesson with three figures (sequence, anatomy, isometric system), each with a wide and a phone drawing. |
| `assets/options.html`, `assets/specimen.html` | The options side by side, and the specimen sheet. Open them to see the system. |
| `scripts/textures.py` | Makes the paper textures again, if you change them: `python3 scripts/textures.py path/to/origin.css`. |

## Start a new page or site

1. Read `references/DESIGN.md`.
2. Copy `origin.css`, `origin.js`, `characters.js`, `origin-style.js` and the folder `fonts/` from `assets/` into the project. Keep the names.
3. Copy `assets/starter.html` and change the words. Keep the class names: they all start with `o-`.
4. For each figure, choose the kind first, with the method in "Choose the figure" below. Draw it flat unless something in the idea has a place.
5. Write one function per figure. It gets `phone` and returns `{ svg, legend }`. Give it to `Origin.mount(sheet, fn)`. See `references/diagram-kit.md`.
6. Check each page at 1280 px and at 390 px, in light and in dark theme. Take a screenshot and look at it.

If the project uses a framework (React, Vue, Svelte, Astro), keep `origin.css` as a global stylesheet and call `Origin.mount` when the figure element is on the page (for example in `useEffect` or `onMount`). Do not turn the tokens into another format unless the user asks.

## A page that is not a lesson

Origin started with lessons, but the same parts make any page: a landing page, a docs page, a blog post, a dashboard, a small tool.

1. Load `origin.css` and keep the tokens: the paper, the ink, the three surfaces, the one accent, the radii and the spacing steps.
2. Keep the reading rules for every block of text: one column of 700 px (about 86 characters in a line), 18 px text, titles in the title font.
3. Use the parts that exist before you make a new one: the top bar, `o-block`, `o-code`, `o-fig`, `o-btn`, the Style menu.
4. When you need a new part (a card, a form field, a table, a hero), build it from the same pieces: a surface tone and no border, `--r-2` or `--r-3` corners, ink text, the accent only for the one thing to look at. Start its class name with `o-`.
5. A picture that explains something is a figure. Draw it with the diagram kit. Do not use stock art, gradients or shadows.

## Change a site that exists

Read `references/existing-site.md`. The short form:

1. Look first. List the site's fonts, colours, text width, blocks and diagrams. Take screenshots before you change anything.
2. Add the tokens: load `origin.css` (or only its `:root` token blocks) and point the site's own variables at the Origin tokens.
3. Fix reading first: column width, text size, line height. This helps every page at once.
4. Then blocks, then code, then diagrams, one kind at a time.
5. Show the user a before and after of one page before you change the rest.

## Choose the figure

Never start with a kind of drawing in mind. Start with the text. The full method, with signal words, tie rules and examples, is in `references/choose-a-figure.md`. The short form:

1. **Does the text need a figure?** Draw one only when the text has relations: things that talk, parts of a whole, an order, a difference, numbers to compare. One fact is a sentence. A list with no relations is a list. Many items with the same properties are a table.
2. **Write the claim** in one sentence. It becomes the figure title. No claim, no figure.
3. **Mark the text:** the things, the actions between them, the numbers.
4. **Ask these questions in order. The first "yes" gives the kind.**

| # | Question | Kind |
|---|---|---|
| 1 | Must the reader compare numbers? | Chart |
| 2 | Is it one piece of text or data and its parts? | Anatomy |
| 3 | Is it the same thing in two versions (before and after, good and bad)? | Compare |
| 4 | Do two to four parties talk in turns, and does the order matter? | Sequence |
| 5 | Does one thing move forward through stages, or change state? | Flow |
| 6 | Do the things have a place (inside, between, a layer, a trip through a system)? | System, isometric |
| 7 | Is it about how terms relate? | Map, rare. A table is often better. |

5. **Check the limits:** 7 objects, 5 steps, 4 parties, 4 words in a label, 1 accent. Over a limit: split the figure.
6. **Say the choice in one line** before you draw: the claim, the kind, the reason. Example: "Fig. 2. Claim: seven parts, and what goes wrong without each one. Kind: anatomy. Reason: one text and its parts."

Only question 6 gives an isometric drawing. Every other kind is flat. If the user names a kind, use it.

If the visual-explainer skill is also installed, its rules for what to show agree with this method (one claim for each figure, draw the mechanism, give numbers a picture). The look, the kit and the kinds stay Origin's.

## Rules you must keep

- **One accent.** It marks the current step, the one thing that changed, one sentence in a section, and the key idea. Nothing else. It is a fill that always touches ink, never a text colour.
- **One hue, one role.** Sky is your code. Mint is a worker or the good path. Peach is input. Lilac is stored text and data. Butter is cache and memory. Stone is ground.
- **One column, one right edge.** Text, titles, blocks, code, figures and captions all have the same width (`--measure`, 700 px). Never make a figure or a code block wider or narrower than the text. Draw the wide form of a figure 700 units wide. When the reader hides a side column (`data-toc="off"`), the column grows to 900 px and sits in the middle: it uses about three quarters of the free space and leaves the rest empty. Text, code and figures grow together.
- **Symmetry.** Every drawing is a mirror image about its vertical centre line, as far as the idea allows: the main object on the centre line, pairs at the same distance from it, equal gaps, equal left and right margins, side text balanced. See "Symmetry" in `references/diagram-kit.md`.
- **No borders.** No line around or under a figure, a code block or a note. Use tone and space.
- **No text under 12 px** at the size the reader sees it. Body text is never under 17 px. A line of text holds about 86 characters, never more than 90 (about 110 when the reader hides the side columns).
- **Round arrows.** An arrow that changes direction is one smooth curve with one head. No sharp corners.
- **A picture of a tool looks like the tool.** A terminal has the look of oh-my-zsh on near-black (`o-code o-term`), an editor is dark, an issue or a pull request has its title, state and lines. A real product has its logo and its name.
- **One font in a figure.** Every word in a figure uses `--font-diagram`, also quoted code. The mono font is only for code blocks and inline code.
- **Icons for small actions.** Style, Copy and "On this page" are icon buttons with an `aria-label`. Copy the SVG from `assets/starter.html`.
- **Every figure has a phone drawing.** Under 560 px: the same objects at the same size, shorter links, link words in a numbered legend. A figure never pans and never shrinks to fit.
- **At most three characters in a figure.** Under 56 px tall, use `Origin.badge`.
- **One step, one change.** The current link is ink with an accent mark. Other links are quiet grey.
- **Lines:** solid is a call, dashed is a reply, dotted is "belongs to". No double-headed arrows.
- **Titles are claims** ("Same prompt, two runs, two different replies"), not topics.
- **Simple English.** Short sentences, one idea each.

## Options

The user chose these defaults. Change them only when the user asks.

| Option | Default | How to change |
|---|---|---|
| Theme | light | `<html data-theme="dark">` |
| Accent | marigold | `<html data-accent="coral">`, `mint`, `cobalt`, `violet`, `pink`, and three deep ones: `teal`, `navy`, `graphite`. Text on an accent fill is `var(--on-accent)`. |
| Paper colour | warm white | `<html data-tone="white">` for pure white |
| Paper texture | plain | `<html data-paper="grain">`, `fibre`, `speckle`, `grid` |
| Text size | 1 (18 px) | `<html style="--fs: 1.1">`, from 0.85 to 1.3 |
| Text weight | 400 | `<html style="--tw: 450">`, from 200 to 600. Titles get lighter and heavier with it. |
| Diagram text size | 1 | `<html style="--dfs: 1.1">`, from 0.85 to 1.15. For every label in a figure. |
| Diagram text weight | 400 | `<html style="--dtw: 450">`, from 200 to 600 |
| Code block theme | the theme of the page | `<html data-code="dark">` or `"light"`. Also on one `.o-code`. |
| "On this page" | shown | `<html data-toc="off">` |
| Text font | Atkinson Hyperlegible Next, with Mali for titles | `--font-text` and `--font-display`. One choice: another text font is also the title font. |
| Diagram font | Atkinson Hyperlegible Next | `--font-diagram` |
| Videos | Open Runde on a white page (skill `concept-video`); it is also in the font list of the Style menu | `font` and `page` in `cv.json` |
| Code font | JetBrains Mono. For a course of the owner: Maple Mono Normal with joined signs, as in his films | `--font-mono`, or `OriginDefaults = { code: 'Maple Mono Normal' }` |

With `origin-style.js` on the page, the reader gets one Style button (an icon) with all of these. Font, size and weight sit under one switch: Text, Diagrams, Code. The font list shows every name in its own font. To set the defaults of a course, put this before the script: `<script>window.OriginDefaults = { accent: 'teal', paper: 'grain', tone: 'white', size: 110, weight: 450 };</script>`. Keys: `theme`, `accent`, `tone`, `paper`, `size` (85 to 130), `weight` (200 to 600), `dsize` (85 to 115), `dweight` (200 to 600), `codetheme` (`page`, `light`, `dark`), `toc`, `text`, `title`, `diagram`, `code`.

Without `origin-style.js`, set the attributes and the CSS variables by hand, and load the fonts yourself.

## Before you say it is done

- Screenshot at 1280 px and 390 px, light and dark. Look at each one.
- No label is cut, no arrow goes through a tag, no page scrolls sideways.
- Labels can grow. Open the page with `?dsize=115&dweight=600` and look at every figure again: no label is cut, none runs over an outline or another label. Leave about 15% spare room next to a long label when you draw.
- When the reader changes the diagram font, size or weight, the figures must be drawn again, because name tags are measured: `OriginStyle.on(function (what) { if (what === 'font' || what === 'reset') OriginFigures.redraw(); })`, or call `Origin.redraw()` for figures made with `Origin.mount`.
- The right edge of the text, the code and the figures is one line. Measure it: `getBoundingClientRect().right` is the same for a paragraph, a `.o-sheet` and a `.o-code`.
- For every figure you can say the claim, the kind and the reason for the kind (see "Choose the figure").
- Every figure is balanced. The browser console has no "off centre" warning from `Origin.mount`. Then look: is the main object on the centre line, and are pairs mirrored?
- The accent appears once in each figure.
- Every SVG has an `aria-label` that tells the story in words (`Origin.svg` adds it from the title you give).
