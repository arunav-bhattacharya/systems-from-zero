# The page of a lesson

A lesson page uses the Origin design system, and the reader can change its style. This file gives the rules for the page, the Style menu, and the traps that a real site showed.

## Contents

1. One style: Origin
2. The Style menu
3. Rules that keep the menu working
4. Fonts
5. Traps on a site that exists
6. The page check

## 1. One style: Origin

Load `origin-design-system` and read its `references/DESIGN.md`. Do not wait for the owner to name it.

- Ink on pure white paper, one accent (marigold), six pale tints with one role each.
- One column of 700 px for text, code and figures. One right edge. When the reader hides the course list or the page list, the lesson takes its place, also when only one of them is hidden. The diagram stands in the middle of the content.
- 18 px text, line height 1.62. No text under 12 px.
- No border, no rule and no shadow around a block, a code block or a figure. Use tone and space.
- A code block looks like the editor of IntelliJ IDEA in the theme Islands: a frame, an island, the tab of the file, line numbers, a copy icon. Give the name of the file, and the line that the text speaks about.
- A terminal has the default theme of oh-my-zsh: a green arrow, the folder in cyan, light text on near-black, and the words of a command in the colours of the plugin fast-syntax-highlighting. Write no `$` into a text that the reader copies.
- An answer in words is normal text. Do not put it into a code block.

A course has one style. Do not keep an old style behind a switch. The reader gets the old font as a choice in the Style menu (see part 4).

## 2. The Style menu

Each course site has the Style menu of Origin (`assets/origin-style.js`). One icon button in the top bar opens it.

| Group | The reader can set |
|---|---|
| Theme | Light or dark |
| Accent | Nine colours |
| Paper | Pure white or warm white, and five textures |
| Text | Font, size (85% to 130%), weight |
| Diagrams | Font, size (85% to 115%), weight of each label in a figure |
| Code | Font, and the theme of code blocks |

The choices stay on the device. One link sets all of them back.

To add the menu:

1. Copy `origin-style.js` into the site. Do not change it, or mark each change with a comment.
2. Copy four parts of `origin.css`: "tokens", "option: accent", "option: paper texture" and "the Style menu".
3. Set the defaults of the course before the script: `window.OriginDefaults = { text: 'Playpen Sans', title: 'Playpen Sans', diagram: 'Playpen Sans', weight: 350, dweight: 350 }`. For the theme, give the theme of the system until the reader picks one.
4. Put the script before the page content. Then the saved choices are on `<html>` before the first paint.
5. Call `OriginStyle.init({ button: styleButton, bar: false })`. Use `bar: false` when the site has its own top bar.

## 3. Rules that keep the menu working

The menu changes tokens on `<html>`. A rule with a fixed value does not follow the reader.

- **Use the token names of Origin** in the stylesheet: `--ink`, `--paper`, `--sheet`, `--raised`, `--muted`, `--hair`, `--accent`. A site with its own names gets the Origin names; do not map the old names in a second layer.
- **Write each colour, font and radius as a token.** A hex value in a rule is a defect, except in the token blocks.
- **Text size is `--fs`.** The column keeps its width when the text grows, so a figure keeps its size. One way: `zoom: var(--fs)` on the column with `max-width: calc(var(--measure) / var(--fs))`.
- **Text weight is `--tw`.** Bold text is `calc(var(--tw) + 300)`.
- **Titles use `--font-display`, `--dwt`, `--dt`, `--dlh` and `--ds`.** Then a title follows the text font and its weight.
- **Each label in a figure uses `--font-diagram`, `calc(<size> * var(--dfs))` and `--dtw`.** Text on an accent fill is `var(--on-accent)`. Text on a tint is `var(--on-tint)`.
- **Dark theme is `[data-theme="dark"]` only.** The menu owns the theme. Do not keep a second theme button, and do not keep a media query that sets dark tokens.

## 4. Fonts

- The default is Playpen Sans at weight 350 for text, titles and figure labels (choice of the owner), and Maple Mono Normal with joined signs for code and terminals (choice of the owner, 27 December 2026; before that JetBrains Mono).
- The site serves its default faces itself. A plain page load makes no request to a font host. Measure this: count the requests.
- Each other face of the menu comes from Google Fonts only when the reader picks it.
- A course that had another font before (for example Literata) keeps that face as a choice in the font list. The site serves it. Do not keep its whole style.
- Tell the script which faces the site serves, so it does not load them again.

## 5. Traps on a site that exists

Each of these broke a real page.

- **An attribute with two meanings.** Origin uses `data-code` on `<html>` for the code theme. A site that used `data-code` for another choice (Java or Kotlin) must rename its own attribute.
- **A token name with two meanings.** A site where `--accent` meant "the colour of buttons" must rename that use first. Rename in one pass with a marker, so that "accent to ink" and "highlight to accent" do not chain.
- **A top bar that the script draws again.** A menu that hangs from a button in that bar is destroyed on each draw. Put a hidden host button outside the part that is drawn again. The visible button clicks the host button and stops the click, so the menu does not see a click outside it.
- **Rule order.** The phone form of the menu (a sheet from the bottom, under 560 px) must come after the menu rules that you copied. If it comes before, the menu opens off the screen.
- **One more button in the top bar** can push the name of the site over the search icon at 390 px. Look at the top bar on a phone.
- **A check script with its own page.** A figure check that builds its own page must set the same font tokens as the real page.

## 6. The page check

Look at one lesson page at 1280 px and at 390 px, in light and in dark. Then use the menu:

1. Dark theme and another accent.
2. Text size 120%. The column keeps its width, and no page scrolls sideways.
3. Another text font. The title changes too.
4. Another diagram font at 115%. No label is cut.
5. Reload. The choices stay.
6. Reset. The page is the default again.

Also measure:

- The right edge of a paragraph, a code block and a figure is one line.
- No text is under 12 px.
- The browser console has no error.
- The same layout in the engine of Safari, not only in Chrome. A box with `aspect-ratio` and `max-height` needs a written width, or it gets narrower in Safari.
- A plain load makes no request to a font host.

Say in the report what you did not test.
