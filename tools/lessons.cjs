// lessons.cjs: the ids of the lessons for the browser tools, from content/course.json (as lessons.py). Not a tool of its own.
const fs = require('fs'), path = require('path'), TOP = path.resolve(__dirname, '..'), B = path.join(TOP, 'build/films');
const C = JSON.parse(fs.readFileSync(path.join(TOP, 'content/course.json'))), IDS = C.tracks.flatMap((t) => t.lessons.map((l) => l.id)), TITLE = Object.fromEntries(C.tracks.flatMap((t) => t.lessons.map((l) => [l.id, l.title || ''])));
const need = (a) => { const w = a.filter((i) => !IDS.includes(i)); if (w.length) { console.log('not in content/course.json: ' + w.join(' ')); process.exit(2); } return a; };
// the films that a tool looks at: the named ones, or all that have a built page (build/films/<id>/deck.html)
const films = (a = process.argv.slice(2)) => { if (a.length) return need(a); return IDS.filter((d) => fs.existsSync(`${B}/${d}/deck.html`)); };
// the clock of a film (W: its work folder): the real times when the voice has the words of story.json, else the estimate of the engine (draft.json). An old draft can stay when the voice was made on the second Mac, so the words decide
const clock = (i, W = `${B}/${i}`) => { const read = (f) => fs.existsSync(f) ? JSON.parse(fs.readFileSync(f)) : null, t = read(`${W}/clip/timeline.json`), d = read(`${W}/draft.json`), s = read(path.join(TOP, 'videos/films', i, 'story.json'));
  const fits = t && (!s || JSON.stringify(t.scenes.map((x) => x.lines.map((l) => l.text))) === JSON.stringify(s.steps.map((x) => x.lines))); if (!t && !d) throw new Error('no times: build the film first (cv.py ... build)'); return (fits || !d ? t : d).scenes; };
module.exports = { TOP, B, IDS, TITLE, need, films, clock };
