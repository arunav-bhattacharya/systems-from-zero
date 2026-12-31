# Put Origin on a website that exists

The goal is the Origin look with the smallest safe change. Do it in layers. Each layer works without the next one, so you can stop after any step.

## 0. Look first

- Open three typical pages at 1280 px and 390 px. Take screenshots. These are the "before".
- Write down: fonts, text size, line length in characters, the colours and what each one means, the kinds of block (notes, tips, code), the diagrams and how they are made.
- Find where styles live: one global stylesheet, CSS variables, a theme file, a utility framework, or styles inside components.
- Ask the user one thing if it is not clear: change every page now, or one pilot page first. The safe default is one pilot page.

## 1. Tokens

Add `origin.css` to the site, or copy only its token blocks (`:root`, `html[data-theme="dark"]`, the `data-accent` rules and the texture block) into the site's own stylesheet.

Then point the site's variables at Origin, so old components pick up the new look without edits:

```css
:root {
  --site-bg: var(--paper);
  --site-text: var(--ink-2);
  --site-heading: var(--ink);
  --site-muted: var(--muted);
  --site-brand: var(--ink);        /* buttons and links are ink, not the accent */
  --site-highlight: var(--accent-wash);
}
```

With a utility framework, put the Origin tokens into its theme file under the names the site already uses.

Keep the site's own class names. Origin classes all start with `o-`, so the two do not clash.

## 2. Reading

This step helps every page at once. It is CSS only.

- One column: `max-width: 700px` for text, code and figures, so they share one right edge. In the Origin text font at 18 px this is about 86 characters in a line. With another font, count the characters of a real line and stay under 90. Do not make figures or code wider than the text.
- Body text 18 px, line height 1.62. On a phone 17 px.
- Headings in `--font-display`, text and small labels in `--font-text`, code in `--font-mono`.
- `text-wrap: balance` on headings, `text-wrap: pretty` on paragraphs.
- Links: ink text, a 1.5 px underline in `--accent-ink`.
- Remove borders, rules and shadows around content areas. Use the sheet tint (`--sheet`) and space.

## 3. Blocks and code

Map each block of the site to an Origin block. Do not add new kinds.

| The site has | Use |
|---|---|
| the main takeaway | `o-block o-block--key`, one per section |
| an exercise | `o-block o-block--try` with an `o-see` inset |
| a warning, a pitfall | `o-block o-block--bad` |
| a note, a tip, an aside | `o-block`, or plain prose when the reader needs it |
| a terminal | `o-code o-term` (the look of oh-my-zsh, see DESIGN.md) |
| a code block | `o-code` with `o-code__bar` (the editor of IntelliJ IDEA, theme Islands; if the site has its own highlighter, map its token colours to `--c-kw`, `--c-str`, `--c-num`, `--c-com`, `--c-fn`) |

Either change the markup to the Origin classes, or style the site's own classes with the same rules. Copy the rules from `origin.css`; do not write new ones.

## 4. Diagrams

- Do not restyle a picture file. Draw the figure again with `origin.js`.
- Start with the diagram that the most readers see.
- Choose the kind again. Many old isometric or boxed diagrams are better as a flat sequence or an anatomy.
- Every new figure gets a wide and a phone drawing (`references/diagram-kit.md`).
- If the site draws diagrams with another library (Mermaid, D2), you can keep the library and set its theme to the Origin tokens: ink lines 1.5 px, `--m-sky-1` fills, the diagram font, no shadows. Say to the user that this gives the colours and not the full style.

## 5. Options

Add the Style menu only if the user wants readers to choose. Without it, set `data-theme`, `data-accent` and `data-paper` on `<html>` and keep them fixed.

If the site already has a theme switch, keep that switch and make it set `data-theme` on `<html>`.

## 6. Check and show

- The same three pages at 1280 px and 390 px, light and dark. Put before and after side by side.
- No page scrolls sideways. No text is under 12 px. Contrast of body text is at least 7:1 (the Origin tokens already are).
- Tell the user what changed, what did not change yet, and what comes next.

## What not to do

- Do not change the words of a lesson unless the user asks.
- Do not mix two accent colours.
- Do not keep an old brand colour as a second accent. Ask the user which one stays.
- Do not delete the old stylesheet in the first step. Load Origin after it, move page by page, and remove old rules when nothing uses them.
