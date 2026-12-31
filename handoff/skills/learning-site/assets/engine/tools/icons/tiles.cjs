// tiles.cjs KNOWN.js name,name:state,... : the tiles as plain SVG for a figure on a page -> JSON {name: {svg, defs}}. The tile has its middle at 0, 0 and is 24 wide.
const fs = require("fs"), vm = require("vm"); let D = {};
const KIT = { SIGN: {}, tile: () => "", studio: {}, work: {}, tw2: (t, f) => t.length * f * .56, text: () => "", part: () => "",
  grad: (q) => { const id = "kn" + q.join("").replace(/#/g, ""); D[id] = q; return `url(#${id})`; } };
vm.runInNewContext(fs.readFileSync(process.argv[2], "utf8"), { KIT, Object, Math, Error, parseInt, isNaN });
const out = {}; for (const n of process.argv[3].split(",")) { const [name, state] = n.split(":"); D = {}; out[n] = { svg: KIT.known(name, 0, 0, 24, { state }), defs: D }; }
console.log(JSON.stringify(out));
