// The signs of the films as SVG files for the figures of a page: one file for each tile, 24 x 24 units, the ground is clear.
//   node videos/films/signs/tiles.cjs OUT_FOLDER                         all signs: engine, known-data.js, brands.js
//   node videos/films/signs/tiles.cjs OUT_FOLDER table,b-tree,kafka      only these
//   node videos/films/signs/tiles.cjs OUT_FOLDER leader:dead,row:new     a state: dead (clay), new (green), off (grey) -> leader-dead.svg
//   node videos/films/signs/tiles.cjs - table,kafka                      writes no file, prints JSON {name: svg}
// To put more than one tile in one page as inline SVG is safe: the id of each gradient comes from its colours.
const fs = require('fs'), path = require('path'), vm = require('vm');
const ROOT = path.join(__dirname, '..', '..', '..');
const FILES = ['build/engine/engine/js/known.js', 'videos/films/known-data.js', 'videos/films/brands.js'];
function load() {
  let D = {};
  const KIT = { SIGN: {}, tile: () => '', studio: {}, work: {}, tw2: (t, f) => t.length * f * .56, text: () => '', part: () => '',
    grad: (q) => { const id = 'kn' + q.join('').replace(/#/g, ''); D[id] = q; return `url(#${id})`; } };
  const box = vm.createContext({ KIT });
  for (const f of FILES) vm.runInContext(fs.readFileSync(path.join(ROOT, f), 'utf8'), box, { filename: f });
  // the tile as an inner drawing with its middle at 0, 0, and the gradients that it needs
  const part = (name, state) => { D = {}; const svg = KIT.known(name, 0, 0, 24, { state }); return { svg, defs: Object.entries(D).map(([id, q]) => `<linearGradient id="${id}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="${q[0]}"/><stop offset="1" stop-color="${q[1]}"/></linearGradient>`).join('') }; };
  const tile = (name, state) => { const p = part(name, state), t = KIT.known.say(name); return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="-12 -12 24 24" width="96" height="96" role="img" aria-label="${t}"><title>${t}</title><defs>${p.defs}</defs>${p.svg.replace(' class="own"', '')}</svg>\n`; };
  return { known: KIT.known, part, tile };
}
module.exports = { load };
if (require.main === module) {
  const { known, tile } = load(), [out, list] = process.argv.slice(2);
  if (!out) { console.error('usage: node tiles.cjs OUT_FOLDER|- [name,name:state,...]'); process.exit(2); }
  const want = list ? list.split(',') : known.names, res = {};
  for (const w of want) { const [n, state] = w.split(':'); if (!known.names.includes(n)) { console.error('no sign with the name ' + n); process.exit(1); } res[state ? n + '-' + state : n] = tile(n, state); }
  if (out === '-') console.log(JSON.stringify(res));
  else { fs.mkdirSync(out, { recursive: true }); for (const n in res) fs.writeFileSync(path.join(out, n + '.svg'), res[n]); console.log(Object.keys(res).length + ' tiles in ' + out); }
}
