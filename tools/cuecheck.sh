#!/bin/bash
# cuecheck.sh [lesson ...]: builds each film in a folder of its own and opens it one time: does each cue (@word, signs.txt) find its word, and does the film start with no error? About one second for a film.
# The last look before the voice, and after a change of the engine or of a shared file. The last line is "0 faults" when all is good.
cd "$(dirname "$0")/.." || exit 2; T=$(mktemp -d "${TMPDIR:-/tmp}/sfz-cue-XXXX"); [ -d "$T" ] || exit 2; trap 'rm -rf "$T"' EXIT; n=0
if [ $# -gt 0 ]; then python3 tools/lessons.py check "$@" || exit 2; L=("$@"); else L=(); for i in $(python3 tools/lessons.py list); do [ -f "videos/films/$i/story.json" ] && L+=("$i"); done; fi; [ ${#L[@]} -gt 0 ] || { echo "no films in videos/films"; exit 0; }
for i in "${L[@]}"; do
  CV_WORK=$T/$i python3 build/engine/engine/cv.py videos/films/$i build >/dev/null 2>"$T/$i.err" || { echo "$i build: $(tail -1 "$T/$i.err" | cut -c1-200)"; n=$((n+1)); }; done
NODE_PATH=~/.cache/explainer-video/node_modules node - "$T" "$n" <<'J'
const { chromium } = require('playwright-core'), fs = require('fs'); (async () => {
  const R = process.argv[2], ids = fs.readdirSync(R).filter((d) => fs.existsSync(`${R}/${d}/deck.html`)).sort(), all = ids.length, b = await chromium.launch({ channel: 'chrome' }); let bad = +process.argv[3];
  await Promise.all([0, 1, 2].map(async () => { for (let i; (i = ids.shift());) { const p = await b.newPage({ viewport: { width: 1280, height: 720 } }), E = []; p.on('pageerror', (e) => E.push(e.message)); p.on('console', (m) => { if (m.type() === 'error' && !/negative value is not valid/.test(m.text())) E.push(m.text()); });      // a part with a negative height is not drawn: invisible
   
    try { await p.goto(`file://${R}/${i}/deck.html`); await p.waitForFunction(() => window.READY, { timeout: 60000 }).catch(() => E.push('the film does not start')); } catch (e) { E.push(String(e).slice(0, 200)); }
    for (const x of new Set(E)) { bad++; console.log(i, x.slice(0, 260)); } await p.close(); } })); await b.close(); console.log(`${all} films, ${bad} faults`); process.exit(bad ? 1 : 0); })();
J
