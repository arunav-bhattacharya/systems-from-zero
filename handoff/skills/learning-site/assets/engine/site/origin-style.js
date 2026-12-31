/* The Origin page controls: the Style menu, the "On this page" button, the copy buttons and the top bar.
   The Style menu sets attributes on <html>: data-theme, data-accent, data-tone (paper colour), data-paper (texture),
   data-code, data-toc. It sets four numbers as variables: --fs and --tw (text size and weight), --dfs and --dtw (the same for the labels
   in figures). A size of 1 is 100%. It sets the font
   variables: --font-text with --font-display (one choice for titles and text), --font-diagram and --font-mono.
   The choices are kept in this browser.
   The top bar moves away when the reader scrolls down. It comes back on a scroll up, or when the pointer touches the top edge.
   Use:  OriginStyle.init({ button: element, tocButton: element })  then  OriginStyle.ready.then(draw)  and  OriginStyle.on(draw).
   A page can also set a choice in its address, for example ?theme=dark&paper=grain&accent=teal&size=110&weight=450&dsize=110&dweight=450&codetheme=dark. */
(function (root) {
  'use strict';
  var html = document.documentElement;

  /* ---------- fonts: the list of the Style menu of the main site (redo/site/style.js), less the faces the user took out, plus two title faces ---------- */
  // [name, group, Google axis, local stack]. A face with a local stack is never downloaded: it shows only where it is installed.
  var SF_MONO = '"SF Mono", ui-monospace, SFMono-Regular, Menlo, Consolas, monospace',
    SF_PRO_V = '"SF Pro", "SF Pro Text", -apple-system, BlinkMacSystemFont, system-ui, "Segoe UI", Roboto, sans-serif',
    SF_PRO = '"SF Pro Display", -apple-system, BlinkMacSystemFont, system-ui, "Segoe UI", Roboto, sans-serif',
    SF_ROUND = '"SF Pro Rounded", ui-rounded, -apple-system, BlinkMacSystemFont, system-ui, sans-serif',
    A_SANS = '"Anthropic Sans", anthropicSans, -apple-system, BlinkMacSystemFont, system-ui, "Segoe UI", Roboto, sans-serif',
    A_SERIF = '"Anthropic Serif", anthropicSerif, Georgia, "Times New Roman", serif',
    SYS_SANS = 'system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif',
    PROXIMA = '"Proxima Nova", proxima-nova, "Helvetica Neue", Arial, system-ui, sans-serif',
    BENTON = '"Benton Sans", BentonSans, benton-sans, "Helvetica Neue", Arial, system-ui, sans-serif',
    PALATINO = 'Palatino, "Palatino Linotype", "Book Antiqua", "URW Palladio L", P052, Georgia, serif',
    NEW_YORK = '"New York", ui-serif, Georgia, serif',
    IOWAN = '"Iowan Old Style", "Iowan", Palatino, "Palatino Linotype", Georgia, serif';
  var FONTS = [
    ['JetBrains Mono', 'Mono', 'wght@400..800'], ['SF Mono', 'Mono', '', SF_MONO], ['Google Sans Code', 'Mono', 'wght@300..800'], ['IBM Plex Mono', 'Mono', 'wght@400;500;600;700'], ['Space Mono', 'Mono', 'wght@400;700'],
    ['DM Mono', 'Mono', 'wght@400;500'], ['Geist Mono', 'Mono', 'wght@400..800'], ['Fira Code', 'Mono', 'wght@400..700'],
    ['Source Code Pro', 'Mono', 'wght@400..800'], ['Martian Mono', 'Mono', 'wght@400..800'], ['Azeret Mono', 'Mono', 'wght@400..800'],
    ['Sans-serif', 'Sans', '', SYS_SANS], ['SF Pro', 'Sans', '', SF_PRO_V], ['SF Pro Display', 'Sans', '', SF_PRO], ['Proxima Nova', 'Sans', '', PROXIMA], ['Benton Sans', 'Sans', '', BENTON], ['Inter', 'Sans', 'wght@400..800'], ['Space Grotesk', 'Sans', 'wght@400..700'], ['Outfit', 'Sans', 'wght@400..800'], ['Manrope', 'Sans', 'wght@400..800'],
    ['Plus Jakarta Sans', 'Sans', 'wght@400..800'], ['Instrument Sans', 'Sans', 'wght@400..700'], ['Archivo', 'Sans', 'wght@400..800'],
    ['Atkinson Hyperlegible Next', 'Sans', 'wght@400..800'], ['IBM Plex Sans', 'Sans', 'wght@400..700'], ['Public Sans', 'Sans', 'wght@400..800'], ['Nunito Sans', 'Sans', 'wght@400..800'],
    ['Open Sans', 'Sans', 'wght@400..800'], ['Readex Pro', 'Sans', 'wght@400..700'], ['Hanken Grotesk', 'Sans', 'wght@400..800'],
    ['DM Sans', 'Sans', 'wght@400..800'], ['Sora', 'Sans', 'wght@400..800'], ['Figtree', 'Sans', 'wght@400..800'], ['Work Sans', 'Sans', 'wght@400..800'], ['Rubik', 'Sans', 'wght@400..800'],
    ['Google Sans Flex', 'Sans', 'wght@400..800'], ['Roboto', 'Sans', 'wght@400..800'], ['Fira Sans', 'Sans', 'wght@400;500;600;700;800'],
    ['Commissioner', 'Sans', 'wght@400..800'], ['Andika', 'Sans', 'wght@400;700'], ['Kanchenjunga', 'Sans', 'wght@400;500;600;700'], ['Livvic', 'Sans', 'wght@400;500;600;700'],
    ['Imprima', 'Sans', ''],
    ['Comfortaa', 'Rounded', 'wght@400..700'], ['SF Pro Rounded', 'Rounded', '', SF_ROUND], ['Nunito', 'Rounded', 'wght@400..800'], ['Quicksand', 'Rounded', 'wght@400..700'], ['Fredoka', 'Rounded', 'wght@400..700'], ['Varela Round', 'Rounded', ''],
    ['Gowun Dodum', 'Rounded', ''], ['Manjari', 'Rounded', 'wght@400;700'], ['Zen Maru Gothic', 'Rounded', 'wght@400;500;700;900'],
    ['New York', 'Serif', '', NEW_YORK], ['Iowan Old Style', 'Serif', '', IOWAN], ['Palatino', 'Serif', '', PALATINO], ['Newsreader', 'Serif', 'opsz,wght@6..72,400..800'], ['Source Serif 4', 'Serif', 'wght@400..800'], ['IBM Plex Serif', 'Serif', 'wght@400;700'],
    ['Lora', 'Serif', 'wght@400..700'], ['Roboto Slab', 'Serif', 'wght@400..800'], ['Zilla Slab', 'Serif', 'wght@400;500;600;700'],
    ['Literata', 'Serif', 'opsz,wght@7..72,400..800'], ['Charis SIL', 'Serif', 'wght@400;700'], ['Crimson Pro', 'Serif', 'wght@400..800'], ['EB Garamond', 'Serif', 'wght@400..800'], ['Spectral', 'Serif', 'wght@400;500;600;700'],
    ['PT Serif', 'Serif', 'wght@400;700'], ['Vollkorn', 'Serif', 'wght@400..800'], ['Gelasio', 'Serif', 'wght@400..700'], ['Noto Serif', 'Serif', 'wght@400..800'],
    
    
    ['Playpen Sans', 'Hand', 'wght@100..800'], ['Mali', 'Hand', 'wght@400;500;600;700'], ['Klee One', 'Hand', 'wght@400;600'],
    ['Cause', 'Hand', 'wght@400..800'], ['Delius', 'Hand', ''], ['Iansui', 'Hand', '']
  ];
  FONTS.push(['Grandstander', 'Rounded', 'wght@400..800'], ['Bricolage Grotesque', 'Sans', 'opsz,wght@12..96,400..800']);
  // Added on the owner's request. A fifth field x describes a face that is not a plain Google Fonts family:
  // x.family is the family to load and name (Recursive for "Recursive Mono Casual"), x.fvs the variation axes to set,
  // x.faces the @font-face files of a face from another open host ([weight, style, url, format]).
  FONTS.push(
    ['Mandali', 'Sans', ''], ['Huninn', 'Rounded', ''], ['Sono', 'Mono', 'wght@200..800'],
    ['Comic Mono', 'Mono', '', null, { faces: [[400, 'normal', 'https://cdn.jsdelivr.net/fontsource/fonts/comic-mono@latest/latin-400-normal.woff2', 'woff2'], [700, 'normal', 'https://cdn.jsdelivr.net/fontsource/fonts/comic-mono@latest/latin-700-normal.woff2', 'woff2']] }],
    ['Serious Shanns', 'Mono', '', null, { faces: [[400, 'normal', 'https://cdn.jsdelivr.net/gh/kaBeech/serious-shanns@main/SeriousShanns/otf/SeriousShanns-Regular.otf', 'opentype'], [700, 'normal', 'https://cdn.jsdelivr.net/gh/kaBeech/serious-shanns@main/SeriousShanns/otf/SeriousShanns-Bold.otf', 'opentype']] }],
    ['Fantasque Sans Mono', 'Mono', '', null, { faces: [[400, 'normal', 'https://cdn.jsdelivr.net/fontsource/fonts/fantasque-sans-mono@latest/latin-400-normal.woff2', 'woff2'], [400, 'italic', 'https://cdn.jsdelivr.net/fontsource/fonts/fantasque-sans-mono@latest/latin-400-italic.woff2', 'woff2'], [700, 'normal', 'https://cdn.jsdelivr.net/fontsource/fonts/fantasque-sans-mono@latest/latin-700-normal.woff2', 'woff2']] }],
    // Maple Mono in its two forms, as on the site "AI Engineer from zero": the playful one from jsDelivr, and the Normal one (plain a, i, l) from our own files (build.py, FONTS)
    ['Maple Mono', 'Mono', '', null, { faces: [400, 500, 600, 700].map(function (w) { return [w, 'normal', 'https://cdn.jsdelivr.net/npm/@fontsource/maple-mono@6.0.0/files/maple-mono-latin-' + w + '-normal.woff2', 'woff2']; }) }],
    ['Maple Mono Normal', 'Mono', ''],
    ['Recursive Mono Casual', 'Mono', 'wght,CASL,MONO@300..1000,0..1,0..1', null, { family: 'Recursive', fvs: '"MONO" 1, "CASL" 1' }]
  );
  var FALLBACK = { Mono: 'ui-monospace, monospace', Sans: 'system-ui, sans-serif', Rounded: 'system-ui, sans-serif', Serif: 'Georgia, serif', Hand: '"Atkinson Hyperlegible Next", system-ui, sans-serif' };
  var info = function (name) { for (var i = 0; i < FONTS.length; i++) if (FONTS[i][0] === name) return FONTS[i]; return null; };
  var fam = function (name) { var f = info(name); return (f && f[4] && f[4].family) || name; };   // the family to load and to name
  var stack = function (name) { var f = info(name); return f[3] || '"' + fam(name) + '", ' + FALLBACK[f[1]]; };

  // How a title face fits: weight, tracking factor, extra line height, size factor. By group, then by face.
  var FIT_GROUP = { Hand: [700, 0, 0.16, 0.94], Rounded: [700, 0.3, 0.08, 1], Sans: [700, 1, 0, 1], Serif: [600, 0.6, 0.04, 1], Mono: [700, 0, 0.1, 0.84] };
  var FIT = { 'Mali': [700, 0, 0.16, 0.94], 'Playpen Sans': [700, 0, 0.14, 0.9], 'Fredoka': [600, 0.3, 0.08, 1], 'Nunito': [800, 0.6, 0.06, 1], 'Comfortaa': [700, 0.3, 0.1, 0.92],
    'Bricolage Grotesque': [700, 1, 0, 1] };
  var fit = function (name) { return FIT[name] || FIT_GROUP[info(name)[1]]; };

  // six bright accents, then three deep ones. Draft 0.6 named the mint colour "teal"; teal is now the deep teal.
  var ACCENTS = [['marigold', 'Marigold', '#F5B400'], ['coral', 'Coral', '#FF7A59'], ['mint', 'Mint', '#2CC5A0'], ['cobalt', 'Cobalt', '#5B95FF'], ['violet', 'Violet', '#9C82F5'], ['pink', 'Pink', '#FF7FB0'],
    ['teal', 'Teal', '#0F766E'], ['navy', 'Navy', '#27458F'], ['graphite', 'Graphite', '#4A5160']];
  var PAPERS = [['plain', 'Plain'], ['grain', 'Grain'], ['fibre', 'Fibre'], ['speckle', 'Speckle'], ['grid', 'Grid']];
  var TONES = [['white', 'Pure white'], ['warm', 'Warm white']];
  // Code blocks follow the theme of the page, or stay light or dark.
  var CODE_THEMES = [['page', 'As the page'], ['light', 'Light'], ['dark', 'Dark']];
  // The colours of a command in a terminal (site/zshcolor.py, style.css). oh-my-zsh has none of its own. default: the plugin zsh-syntax-highlighting; fast: the plugin fast-syntax-highlighting; catppuccin: the first plugin with the theme Catppuccin Mocha
  var CMD_THEMES = [['fast', 'Fast'], ['default', 'Standard'], ['catppuccin', 'Catppuccin'], ['off', 'Off']];
  // sliders: [least, most, step]. Size is a percent of the normal size. Weight is a font weight.
  // Text and diagrams have their own size and weight. A drawing has less spare room than a page, so its size stops at 115%.
  var SIZE = [85, 130, 5], WEIGHT = [200, 600, 10], DSIZE = [85, 115, 5];
  var LIMITS = { size: SIZE, weight: WEIGHT, dsize: DSIZE, dweight: WEIGHT };
  var WEIGHT_NAMES = { light: 300, regular: 400, medium: 500, bold: 600 };   // the names of draft 0.4 still work
  // which font groups each job offers, best first
  // "Text" is one choice for titles and running text. The default is a pair: Mali titles with Atkinson text.
  var ALL = ['Sans', 'Serif', 'Rounded', 'Hand', 'Mono'];
  var JOBS = [
    ['text', 'Text', ALL, 'size', 'weight'],
    ['diagram', 'Diagrams', ALL, 'dsize', 'dweight'],
    ['code', 'Code', ['Mono']]
  ];
  var VARS = { title: '--font-display', text: '--font-text', diagram: '--font-diagram', code: '--font-mono' };
  // Maple Mono Normal shows its joined signs (-> and != are one sign; owner, 2026-12-27). Its plain letters come from the same feature. Each other code font shows the signs as they are typed
  var JOINED = { 'Maple Mono Normal': 1 };
  // BASE is what origin.css gives with no attribute. DEF is the default of this course:
  // BASE, or what the page sets in window.OriginDefaults before this script loads.
  var BASE = { theme: 'light', accent: 'marigold', tone: 'white', paper: 'plain', size: 100, weight: 400, dsize: 100, dweight: 400, codetheme: 'page', cmdtheme: 'default', toc: 'on', title: 'Mali', text: 'Atkinson Hyperlegible Next', diagram: 'Atkinson Hyperlegible Next', code: 'JetBrains Mono' };
  var DEF = {};

  /* ---------- state ---------- */
  var KEY = 'origin-style-2', st = {}, fns = [], k;
  for (k in BASE) DEF[k] = BASE[k];
  var own = root.OriginDefaults || {};
  for (k in BASE) if (valid(k, own[k])) DEF[k] = clean(k, own[k]);
  for (k in DEF) st[k] = DEF[k];
  try { var saved = JSON.parse(localStorage.getItem(KEY)) || {};
    // Pure white became the default paper (owner): a saved warm white from before was the old default, not a choice, so drop it once
    if (!localStorage.getItem('origin-tone-2')) { if (saved.tone === 'warm') delete saved.tone; localStorage.setItem('origin-tone-2', '1'); }
    // Playpen Sans at 350 became the default (owner): a saved Inter or a saved 400 was the old default, not a choice, so drop it once
    if (!localStorage.getItem('origin-font-4')) { ['text', 'title', 'diagram'].forEach(function (j) { if (saved[j] === 'Inter') delete saved[j]; });
      ['weight', 'dweight'].forEach(function (j) { if (Number(saved[j]) === 400) delete saved[j]; });
      localStorage.setItem(KEY, JSON.stringify(saved)); localStorage.setItem('origin-font-4', '1'); }   // written back, so the next visit does not bring them back
    // Maple Mono Normal became the default code font, and Fast the default for the colours of a command (owner, 2026-12-27): a saved JetBrains Mono or Standard from before was the old default, so drop it once
    [['origin-code-2', 'code', 'JetBrains Mono'], ['origin-cmd-2', 'cmdtheme', 'default']].forEach(function (d) { if (localStorage.getItem(d[0])) return;
      if (saved[d[1]] === d[2]) { delete saved[d[1]]; localStorage.setItem(KEY, JSON.stringify(saved)); } localStorage.setItem(d[0], '1'); });   // written back, so the next visit does not bring it back
    for (k in DEF) if (valid(k, saved[k])) st[k] = clean(k, saved[k]); } catch (e) { /* storage is optional */ }
  location.search.replace(/[?&]([a-z]+)=([^&]+)/g, function (_, key, v) { v = decodeURIComponent(v.replace(/\+/g, ' ')); if (valid(key, v)) st[key] = clean(key, v); });
  function valid(key, v) {
    if (v == null || !(key in BASE)) return false;
    if (key === 'theme') return v === 'light' || v === 'dark';
    if (key === 'accent') return ACCENTS.some(function (a) { return a[0] === v; });
    if (key === 'paper') return PAPERS.some(function (p) { return p[0] === v; });
    if (key === 'tone') return v === 'warm' || v === 'white';
    if (key === 'codetheme') return v === 'page' || v === 'light' || v === 'dark';
    if (key === 'cmdtheme') return CMD_THEMES.some(function (c) { return c[0] === v; });
    if (key in LIMITS) { var lim = LIMITS[key], n = clean(key, v); return n === n && n >= lim[0] && n <= lim[1]; }
    if (key === 'toc') return v === 'on' || v === 'off';
    var f = info(v); return !!f && (key !== 'code' || f[1] === 'Mono');
  }
  // a slider value is a number: it can come as text from the address or from a slider
  function clean(key, v) { return key === 'weight' || key === 'dweight' ? (v in WEIGHT_NAMES ? WEIGHT_NAMES[v] : Number(v)) : key in LIMITS ? Number(v) : v; }
  function save() { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) { /* storage is optional */ } }
  function emit(what) { fns.forEach(function (f) { try { f(what); } catch (e) { if (root.console) console.error(e); } }); }

  /* ---------- font loading ---------- */
  // Changed for JVM Workbench: the page names the faces that it serves itself (window.OriginLocalFonts).
  // Every other face comes from Google Fonts when the reader picks it. The rest of this file is the file of the Origin skill.
  var loaded = {}; (root.OriginLocalFonts || ['Mali', 'Atkinson Hyperlegible Next', 'JetBrains Mono']).forEach(function (n) { loaded[n] = 1; });
  function loadFont(name) {
    var f = info(name);
    if (!f || f[3] || !document.fonts) return Promise.resolve();
    if (!loaded[name]) {
      loaded[name] = 1;
      if (f[4] && f[4].faces) {   // a face from another open host: write its @font-face rules
        var css = f[4].faces.map(function (x) { return "@font-face{font-family:'" + name + "';font-weight:" + x[0] + ';font-style:' + x[1] + ";font-display:swap;src:url('" + x[2] + "') format('" + x[3] + "')}"; }).join('');
        var sEl = document.createElement('style'); sEl.textContent = css; document.head.appendChild(sEl);
      } else {
        var l = document.createElement('link'); l.rel = 'stylesheet';
        l.href = 'https://fonts.googleapis.com/css2?family=' + fam(name).replace(/ /g, '+') + (f[2] ? ':' + f[2] : '') + '&display=swap';
        document.head.appendChild(l);
        loaded[name] = new Promise(function (res) { l.onload = res; l.onerror = res; });
      }
    }
    return Promise.resolve(loaded[name]).then(function () {
      return Promise.all([400, 500, 600, 700].map(function (w) { return document.fonts.load(w + ' 16px "' + fam(name) + '"'); }));
    }).catch(function () { /* the fallback in the stack shows */ });
  }

  /* ---------- put the choices on the page ---------- */
  function apply() {
    html.setAttribute('data-theme', st.theme);
    if (st.accent === BASE.accent) html.removeAttribute('data-accent'); else html.setAttribute('data-accent', st.accent);
    if (st.paper === BASE.paper) html.removeAttribute('data-paper'); else html.setAttribute('data-paper', st.paper);
    if (st.tone === BASE.tone) html.removeAttribute('data-tone'); else html.setAttribute('data-tone', st.tone);
    if (st.size === BASE.size) html.style.removeProperty('--fs'); else html.style.setProperty('--fs', st.size / 100);
    if (st.weight === BASE.weight) html.style.removeProperty('--tw'); else html.style.setProperty('--tw', st.weight);
    if (st.dsize === BASE.dsize) html.style.removeProperty('--dfs'); else html.style.setProperty('--dfs', st.dsize / 100);
    if (st.dweight === BASE.dweight) html.style.removeProperty('--dtw'); else html.style.setProperty('--dtw', st.dweight);
    if (st.codetheme === BASE.codetheme) html.removeAttribute('data-code'); else html.setAttribute('data-code', st.codetheme);
    if (st.cmdtheme === BASE.cmdtheme) html.removeAttribute('data-cmd'); else html.setAttribute('data-cmd', st.cmdtheme);
    html.toggleAttribute('data-joined', !!JOINED[st.code]);
    if (st.toc === BASE.toc) html.removeAttribute('data-toc'); else html.setAttribute('data-toc', st.toc);
    for (var job in VARS) {
      if (st[job] === BASE[job]) html.style.removeProperty(VARS[job]);
      else html.style.setProperty(VARS[job], stack(st[job]) + (job === 'title' ? ', "Atkinson Hyperlegible Next", system-ui, sans-serif' : ''));
      var fx = (info(st[job]) || [])[4];   // variation axes of the face, for example Recursive with Mono and Casual on
      if (fx && fx.fvs) html.style.setProperty('--fvs-' + job, fx.fvs); else html.style.removeProperty('--fvs-' + job);
    }
    var ft = fit(st.title);
    ['--dw', '--dt', '--dlh', '--ds'].forEach(function (v, i) { if (st.title === BASE.title) html.style.removeProperty(v); else html.style.setProperty(v, ft[i]); });
    sync();
  }
  function set(key, v) {
    if (!valid(key, v)) return Promise.resolve();
    st[key] = clean(key, v);
    if (key === 'text') st.title = v === DEF.text ? DEF.title : v;   // titles follow the text font; the default text font brings the default title font back
    save();
    var isFont = key in VARS, redraw = isFont || key === 'dsize' || key === 'dweight';   // labels are measured, so a figure needs a new drawing
    return (isFont ? Promise.all([loadFont(v), loadFont(st.title)]) : Promise.resolve()).then(function () { apply(); emit(redraw ? 'font' : key); });
  }
  function reset() { for (var key in DEF) st[key] = DEF[key]; save(); apply(); emit('reset'); }

  /* ---------- the menu ---------- */
  var panel = null, parts = {}, tab = 'text';
  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    for (var a in (attrs || {})) { if (a === 'text') e.textContent = attrs[a]; else e.setAttribute(a, attrs[a]); }
    (kids || []).forEach(function (c) { e.appendChild(c); });
    return e;
  }
  // Is a font of the device there? A font with a local stack is never downloaded, so the list shows it only where it is installed.
  var probe = null;
  function installed(name) {
    if (!(info(name) || [])[3]) return true;   // a web font
    // the names in the stack that are this font, not the last resorts that every device has
    var names = info(name)[3].split(/,\s*/).filter(function (n) { return !/^(-apple-system|BlinkMacSystemFont|system-ui|ui-[a-z]+|sans-serif|serif|monospace|Roboto|Arial|Georgia|Menlo|Consolas|SFMono-Regular|"Segoe UI"|"Helvetica Neue"|"Times New Roman")$/.test(n); });
    if (!names.length || !/^"/.test(info(name)[3]) && names.length < 2) return true;   // a stack of system keywords only
    if (!probe) probe = document.createElement('canvas').getContext('2d');
    var w = function (font) { probe.font = '72px ' + font; return probe.measureText('mmmmmmmmmmlliWW@1').width; };
    var m = w('monospace'), sf = w('serif');
    return names.some(function (n) { return w(n + ', monospace') !== m || w(n + ', serif') !== sf; });
  }
  // The font lists show each name in its own font. One small request brings only the letters of the names.
  // It is sent when a list opens for the first time. A font that is on the page already is not asked for again.
  var previewOn = false;
  function previews() {
    if (previewOn) return;
    previewOn = true;
    FONTS.forEach(function (f) { if (f[4] && f[4].faces) loadFont(f[0]); });
    var names = FONTS.filter(function (f) { return !f[3] && !loaded[f[0]] && !(f[4] && f[4].faces); }).map(function (f) { return fam(f[0]); }).filter(function (n, i, a) { return a.indexOf(n) === i; }), chars = {};
    if (!names.length) return;
    FONTS.forEach(function (f) { f[0].split('').forEach(function (c) { chars[c] = 1; }); });
    var l = document.createElement('link'); l.rel = 'stylesheet';
    l.href = 'https://fonts.googleapis.com/css2?' + names.map(function (n) { return 'family=' + n.replace(/ /g, '+'); }).join('&') +
      '&text=' + encodeURIComponent(Object.keys(chars).sort().join('')) + '&display=swap';
    document.head.appendChild(l);
  }
  var CHEVRON = '<svg width="14" height="14" viewBox="0 0 14 14" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 5.5 L7 9.5 L11 5.5"/></svg>';
  var pickers = [];
  // A font list: a button with the name of the font in that font. It opens a list in place, with a search box.
  // Every row shows its name in its own font. A click sets the font and the list stays open, so the reader can try several.
  function picker(job, label, groups) {
    var names = FONTS.filter(function (f) { return groups.indexOf(f[1]) >= 0 && (installed(f[0]) || f[0] === st[job]); }).map(function (f) { return f[0]; })
      .sort(function (a, b) { return a.toLowerCase() < b.toLowerCase() ? -1 : 1; });
    var name = h('span'), icon = h('i'), id = 'o-pick-' + job, active = -1;
    icon.innerHTML = CHEVRON;
    var btn = h('button', { type: 'button', class: 'o-pick__btn', 'aria-haspopup': 'listbox', 'aria-expanded': 'false', 'aria-controls': id, 'aria-label': label + ' font' }, [name, icon]);
    var input = h('input', { type: 'search', placeholder: 'Search ' + names.length + ' fonts', 'aria-label': 'Search ' + label.toLowerCase() + ' fonts', autocomplete: 'off', spellcheck: 'false' });
    var none = h('li', { class: 'o-pick__none', text: 'No font has this name.', hidden: '' });
    var rows = names.map(function (n) {
      var li = h('li', { role: 'option', 'data-font': n, 'aria-selected': 'false' }, [h('span', { text: n })].concat(n === DEF[job] ? [h('em', { text: 'default' })] : []));
      li.addEventListener('click', function () { set(job, n); });
      return li;
    });
    var list = h('ul', { role: 'listbox', 'aria-label': label + ' font' }, rows.concat([none]));
    var box = h('div', { class: 'o-pick__box', id: id, hidden: '' }, [input, list]);
    var wrap = h('div', { class: 'o-pick' }, [btn, box]);
    var shown = function () { return rows.filter(function (r) { return !r.hidden; }); };
    var mark = function (k) {
      var v = shown();
      rows.forEach(function (r) { r.classList.remove('is-active'); });
      active = v.length ? (k + v.length) % v.length : -1;
      if (active >= 0) { v[active].classList.add('is-active'); v[active].scrollIntoView({ block: 'nearest' }); }
    };
    // A row gets its own font when it comes into view, so only the fonts that the reader sees are loaded.
    var seen = root.IntersectionObserver ? new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { face(e.target); seen.unobserve(e.target); } });
    }, { root: list, rootMargin: '80px' }) : null;
    function face(li) { li.firstChild.style.fontFamily = stack(li.getAttribute('data-font')); }
    var open = function (on) {
      if (on === !box.hidden) return;
      if (on) pickers.forEach(function (pk) { if (pk.open !== open) pk.open(false); });
      box.hidden = !on; btn.setAttribute('aria-expanded', String(on));
      if (!on) return;
      previews();
      rows.forEach(function (r) { if (seen) seen.observe(r); else face(r); });
      input.value = ''; rows.forEach(function (r) { r.hidden = false; }); none.hidden = true; active = -1;
      var cur = rows.filter(function (r) { return r.getAttribute('aria-selected') === 'true'; })[0];
      if (cur) list.scrollTop = Math.max(0, cur.offsetTop - list.offsetTop - 76);
      if (wrap.scrollIntoView) wrap.scrollIntoView({ block: 'nearest' });
      if (root.matchMedia && root.matchMedia('(hover: hover)').matches) input.focus();   // on a touch screen the keyboard would cover the list
    };
    btn.addEventListener('click', function () { open(box.hidden); });
    input.addEventListener('input', function () {
      var q = input.value.trim().toLowerCase(), n = 0;
      rows.forEach(function (r) { r.hidden = r.getAttribute('data-font').toLowerCase().indexOf(q) < 0; if (!r.hidden) n++; });
      none.hidden = n > 0; list.scrollTop = 0; mark(0);
    });
    wrap.addEventListener('keydown', function (e) {
      if (box.hidden) { if (e.key === 'ArrowDown') { e.preventDefault(); open(true); } return; }
      if (e.key === 'Escape') { e.stopPropagation(); open(false); btn.focus(); }
      else if (e.key === 'ArrowDown') { e.preventDefault(); mark(active + 1); }
      else if (e.key === 'ArrowUp') { e.preventDefault(); mark(active - 1); }
      else if (e.key === 'Enter' && active >= 0) { e.preventDefault(); set(job, shown()[active].getAttribute('data-font')); }
    });
    var pk = { job: job, wrap: wrap, open: open, show: function () {
      name.textContent = st[job]; name.style.fontFamily = stack(st[job]);
      rows.forEach(function (r) { r.setAttribute('aria-selected', String(r.getAttribute('data-font') === st[job])); });
    } };
    pickers.push(pk);
    return pk;
  }
  function build() {
    var kids = [];
    // Changed for JVM Workbench (owner: a clean card, every feature kept): a head with Reset, then three sections
    // (Page, Fonts, Audio and video). A short control sits right of its label; a wide one goes under its label.
    var line = function (label, ctrl) { return h('div', { class: 'o-style__line' }, [h('span', { class: 'o-style__lbl', text: label }), ctrl]); };
    var under = function (label, ctrl) { return h('div', { class: 'o-style__stack' }, [h('span', { class: 'o-style__lbl', text: label }), ctrl]); };
    var sec = function (title, nodes) { return h('section', { class: 'o-style__sec' }, [h('h3', { text: title })].concat(nodes)); };
    var r = h('button', { type: 'button', class: 'o-style__reset', text: 'Reset', title: 'Reset to the Origin defaults', 'aria-label': 'Reset to the Origin defaults' });
    r.addEventListener('click', reset);
    kids.push(h('div', { class: 'o-style__head' }, [h('h2', { text: 'Style' }), r]));
    parts.theme = ['light', 'dark'].map(function (t) { var b = h('button', { type: 'button', text: t === 'light' ? 'Light' : 'Dark' }); b.addEventListener('click', function () { set('theme', t); }); return [t, b]; });
    parts.accent = ACCENTS.map(function (a) { var b = h('button', { type: 'button', title: a[1], 'aria-label': 'Accent: ' + a[1], style: 'background:' + a[2] }); b.addEventListener('click', function () { set('accent', a[0]); }); return [a[0], b]; });
    var seg = function (key, list) {
      parts[key] = list.map(function (t) { var b = h('button', { type: 'button', text: t[1] }); b.addEventListener('click', function () { set(key, t[0]); }); return [t[0], b]; });
      return h('div', { class: 'o-style__seg' }, parts[key].map(function (p) { return p[1]; }));
    };
    parts.paper = PAPERS.map(function (p) { var b = h('button', { type: 'button' }, [h('b', { class: 'o-paper--' + p[0] }), document.createTextNode(p[1])]); b.addEventListener('click', function () { set('paper', p[0]); }); return [p[0], b]; });
    kids.push(sec('Page', [
      line('Theme', h('div', { class: 'o-style__seg' }, parts.theme.map(function (p) { return p[1]; }))),
      line('Paper', seg('tone', TONES)),
      under('Accent', h('div', { class: 'o-style__sw' }, parts.accent.map(function (p) { return p[1]; }))),
      under('Texture', h('div', { class: 'o-style__paper' }, parts.paper.map(function (p) { return p[1]; })))
    ]));
    var fonts = [];
    // Font, size and weight. One switch chooses what they change: the text, the diagrams or the code.
    // So the menu has one font list and two sliders in view, not three lists and four sliders.
    parts.sliders = {}; parts.groups = {};
    var range = function (key, label, what) {
      var lim = LIMITS[key], out = h('output');
      var inp = h('input', { type: 'range', min: lim[0], max: lim[1], step: lim[2], 'aria-label': what + ' ' + label.toLowerCase() });
      inp.addEventListener('input', function () { set(key, inp.value); });
      parts.sliders[key] = { input: inp, out: out, lim: lim };
      return h('label', { class: 'o-style__row' }, [h('span', { class: 'o-style__lbl', text: label }), out, inp]);
    };
    parts.tab = JOBS.map(function (j) {
      var b = h('button', { type: 'button', text: j[1] });
      b.addEventListener('click', function () { tab = j[0]; pickers.forEach(function (pk) { pk.open(false); }); sync(); });
      return [j[0], b];
    });
    fonts.push(h('div', { class: 'o-style__seg o-style__tabs' }, parts.tab.map(function (p) { return p[1]; })));
    JOBS.forEach(function (j) {
      var g = [picker(j[0], j[1], j[2]).wrap];
      if (j[3]) g.push(range(j[3], 'Size', j[1]), range(j[4], 'Weight', j[1]));
      if (j[0] === 'text') g.push(h('p', { class: 'o-style__note', text: 'Titles follow the text: the same font and the same change of weight.' }));
      if (j[0] === 'diagram') g.push(h('p', { class: 'o-style__note', text: 'For every label inside a figure.' }));
      if (j[0] === 'code') g.push(line('Theme', seg('codetheme', CODE_THEMES)),
        h('span', { class: 'o-style__lbl', text: 'Commands in a terminal' }), seg('cmdtheme', CMD_THEMES),
        h('p', { class: 'o-style__note', text: 'Code is as large as the text.' }));
      parts.groups[j[0]] = h('div', { class: 'o-style__group' }, g);
      fonts.push(parts.groups[j[0]]);
    });
    kids.push(sec('Fonts', fonts));
    // A site can add its own block before the reset button: init({ extra: function (h) { return [nodes]; } })
    // its first node, an h3, is the title of its section
    if (extraBlock) { var ex = extraBlock(h); kids.push(h('section', { class: 'o-style__sec' }, ex)); }
    panel = h('div', { class: 'o-style', id: 'o-style', role: 'dialog', 'aria-label': 'Style', hidden: '' }, kids);
    panel.addEventListener('click', function (e) { pickers.forEach(function (pk) { if (!pk.wrap.contains(e.target)) pk.open(false); }); });
    return panel;
  }
  function sync() {
    if (!panel) return;
    ['theme', 'accent', 'tone', 'paper', 'codetheme', 'cmdtheme'].forEach(function (key) { parts[key].forEach(function (p) { p[1].setAttribute('aria-pressed', String(p[0] === st[key])); }); });
    parts.tab.forEach(function (p) { p[1].setAttribute('aria-pressed', String(p[0] === tab)); parts.groups[p[0]].hidden = p[0] !== tab; });
    for (var key in parts.sliders) {
      var p = parts.sliders[key], f = (st[key] - p.lim[0]) / (p.lim[1] - p.lim[0]);
      p.input.value = st[key]; p.out.textContent = p.lim === WEIGHT ? String(st[key]) : st[key] + '%';
      p.input.style.setProperty('--p', 'calc(9px + (100% - 18px) * ' + f.toFixed(4) + ')');   // the track is filled up to the middle of the knob
    }
    pickers.forEach(function (pk) { pk.show(); });
  }
  var extraBlock = null;
  function init(o) {
    extraBlock = (o && o.extra) || null;
    var btn = o && o.button;
    if (btn) {
      (btn.parentNode || document.body).appendChild(build());
      btn.setAttribute('aria-haspopup', 'dialog'); btn.setAttribute('aria-controls', 'o-style'); btn.setAttribute('aria-expanded', 'false');
      var open = function (on) { panel.hidden = !on; btn.setAttribute('aria-expanded', String(on)); if (!on) pickers.forEach(function (pk) { pk.open(false); }); };
      btn.addEventListener('click', function (e) { e.stopPropagation(); open(panel.hidden); });
      document.addEventListener('click', function (e) { if (!panel.hidden && !panel.contains(e.target)) open(false); });
      document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) { open(false); btn.focus(); } });
    }
    // The "On this page" button. On a wide screen it shows or hides the column. On a small screen it opens the list as a panel.
    var tb = o && o.tocButton;
    if (tb) {
      var small = function () { return !!root.matchMedia && root.matchMedia('(max-width: 900px)').matches; };
      var show = function () { tb.setAttribute('aria-pressed', String(small() ? html.hasAttribute('data-toc-open') : st.toc === 'on')); };
      tb.addEventListener('click', function (e) {
        e.stopPropagation();
        if (small()) { html.toggleAttribute('data-toc-open'); show(); } else set('toc', st.toc === 'on' ? 'off' : 'on');
      });
      document.addEventListener('click', function () { if (html.hasAttribute('data-toc-open')) { html.removeAttribute('data-toc-open'); show(); } });
      fns.push(show); root.addEventListener('resize', show); show();
    }
    // The top bar. It moves away on a scroll down. It comes back on a scroll up, when the pointer touches the top edge,
    // or when a key press puts the focus in it. It stays while a menu is open. Pass bar: false to keep it in place.
    var bar = o && 'bar' in o ? o.bar : document.querySelector('.o-top');
    if (bar) {
      var nav = '', lastY = root.pageYOffset, waiting = false;
      var navSet = function (v) { if (v === nav) return; nav = v; if (v) html.setAttribute('data-nav', v); else html.removeAttribute('data-nav'); };
      var keys = false;   // true while the reader uses the keyboard: then a focused button in the bar keeps the bar in view
      document.addEventListener('keydown', function () { keys = true; });
      ['wheel', 'touchstart', 'mousedown'].forEach(function (ev) { root.addEventListener(ev, function () { keys = false; }, { passive: true }); });
      var held = function () { return (panel && !panel.hidden) || html.hasAttribute('data-toc-open') || (keys && bar.contains(document.activeElement)); };
      var onScroll = function () {
        waiting = false;
        var y = Math.max(0, root.pageYOffset), d = y - lastY;
        if (y < 72) { navSet(''); lastY = y; return; }   // near the top of the page the bar is in its own place
        if (Math.abs(d) < 6) return;
        if (d < 0) navSet('float'); else if (!held()) navSet('hide');
        lastY = y;
      };
      root.addEventListener('scroll', function () { if (!waiting) { waiting = true; root.requestAnimationFrame(onScroll); } }, { passive: true });
      document.addEventListener('mousemove', function (e) { if (nav === 'hide' && e.clientY <= 10) navSet('float'); });
      html.addEventListener('mouseleave', function (e) { if (nav === 'hide' && e.clientY <= 0) navSet('float'); });
      bar.addEventListener('focusin', function () { if (nav === 'hide') navSet('float'); });
    }
    // Copy buttons: every button in the bar of a code block copies the code under it.
    Array.prototype.forEach.call(document.querySelectorAll('.o-code__bar button'), function (btn) {
      btn.addEventListener('click', function () {
        var pre = btn.closest('.o-code').querySelector('pre'), lines = pre.querySelectorAll('span.l');
        var text = lines.length ? Array.prototype.map.call(lines, function (l) { return l.textContent.replace(/^ $/, ''); }).join('\n') : pre.textContent;
        var done = function () {
          btn.classList.add('is-done'); btn.setAttribute('aria-label', 'Copied');
          setTimeout(function () { btn.classList.remove('is-done'); btn.setAttribute('aria-label', 'Copy code'); }, 1600);
        };
        if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(text).then(done, function () { /* no clipboard here */ });
      });
    });
    apply();
  }

  apply();   // before the first paint, so the page does not flash the defaults
  var ready = Promise.all([st.title, st.text, st.diagram, st.code].map(loadFont)).then(function () { return document.fonts ? document.fonts.ready : null; });
  root.OriginStyle = { init: init, on: function (f) { fns.push(f); }, set: set, reset: reset, get: function () { var c = {}; for (var key in st) c[key] = st[key]; return c; },
    ready: ready, load: loadFont, stack: stack, fit: fit, FONTS: FONTS, ACCENTS: ACCENTS, PAPERS: PAPERS, TONES: TONES, SIZE: SIZE, WEIGHT: WEIGHT, DSIZE: DSIZE, CODE_THEMES: CODE_THEMES, DEFAULTS: DEF };
})(window);
