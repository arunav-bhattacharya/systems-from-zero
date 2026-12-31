/* Systems from Zero: a single-page course reader (the engine of JVM Workbench, adapted). No framework, no build step for the script.
   State lives in localStorage under one key; every read and write is guarded. */
(function () {
  "use strict";
  const C = JSON.parse(document.getElementById("course").textContent);
  const L = C.lessons;
  const T = Object.fromEntries(C.tracks.map((t, i) => [t.id, Object.assign(t, { idx: i + 1 })]));
  // parts group related tracks (course.json "sections"); without them the tracks are one flat list
  const PARTS = (C.sections || []).map((p, i) => Object.assign(p, { idx: i + 1 }));
  const partOf = {};
  PARTS.forEach((p) => p.tracks.forEach((id) => { partOf[id] = p; }));
  const ORDER = C.order;
  // redirects map old lesson and track ids to new ones (course.json "redirects")
  const REDIR = C.redirects || {};
  const PL = [...(C.concepts || []), ...(C.videos || [])];   // the concept videos, then every short video, each in course order, for the Video playlist page
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pad = (n) => String(n).padStart(2, "0");

  /* ---------------- storage ---------------- */
  // the key of the first site: a reader keeps each lesson done, each quiz score and each note
  const KEY = "sfz-v1";
  const blank = () => ({ v: 1, theme: null, code: "both", done: {}, undone: {}, paceAt: "", quiz: {}, tquiz: {}, explain: {}, days: {}, pace: 5, open: {}, timer: null, seenSetup: false, vseen: {}, vlast: null });
  let S = blank();
  try { S = Object.assign(blank(), JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { /* private window or blocked storage */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* storage unavailable */ } };
  /* Audio and video (Style menu, as on AI Engineer from Zero). The video style: "iso" shows the House 3D story video of a
     lesson, "manim" the Manim videos of its parts. A lesson that has only one of them shows that one, so the Manim videos
     stay as the backup. The background score of a story video plays beside it, at a level from 12 dB softer to 12 dB
     louder than the file as made ("As mixed"), and dips under each sentence. */
  const vstyle = () => (S.vstyle === "manim" ? "manim" : "iso");
  const scoreOn = () => S.vscore !== "off";
  const SDB = { min: -12, max: 12 }, SDUCK = 0.35, SBRIDGE = 1.6;   // 0.35: about 9 dB down under speech; gaps under 1.6 s stay down
  const sdb = () => { const d = Number(S.vsdb); return Number.isInteger(d) && d >= SDB.min && d <= SDB.max ? d : 0; };
  const sdbName = (d) => (d === 0 ? "As mixed" : `${Math.abs(d)} dB ${d < 0 ? "softer" : "louder"}`);
  const showVids = (l) => {
    const manim = (l.videos || []).length + (l.sections || []).filter((s) => s.video).length, iso = vstyle() === "iso";
    const story = !!l.concept && (iso || !manim), man = manim > 0 && (!iso || !l.concept);
    return { story, manim: man, n: (story ? 1 : 0) + (man ? manim : 0) };
  };

  /* When lessons move to new ids, carry progress, quiz scores and notes across once. */
  function migrateIds() {
    const sig = Object.keys(REDIR).length;
    if (!sig || S.migrated === sig) return;
    const lid = (id) => (L[id] ? id : REDIR[id] || id);
    for (const k of ["done", "undone", "quiz", "explain"]) {
      const out = {};
      for (const [id, v] of Object.entries(S[k] || {})) { const n = lid(id); if (out[n] == null || (k !== "explain" && v > out[n])) out[n] = v; }
      S[k] = out;
    }
    const tq = {};
    for (const [tid, v] of Object.entries(S.tquiz || {})) { const n = T[tid] ? tid : (REDIR["track-" + tid] || "track-" + tid).slice(6); tq[n] = Math.max(tq[n] || 0, v); }
    S.tquiz = tq;
    S.migrated = sig;
    save();
  }
  migrateIds();

  /* ---------------- moving progress between devices ----------------
     Progress lives in this browser. The progress page (#progress, linked from the course map) copies it out as text and imports it on another
     device; importing merges, so nothing done on either device is lost. */
  const SYNC = ["done", "undone", "quiz", "tquiz", "days", "explain", "pace", "paceAt"];
  const syncDoc = () => Object.fromEntries(SYNC.map((k) => [k, S[k]]));
  const later = (a, b) => (!a ? b : !b ? a : a > b ? a : b);
  function mergeInto(x) {
    if (!x || typeof x !== "object") return;
    const done = {}, undone = {};
    const ids = new Set([...Object.keys(S.done), ...Object.keys(S.undone || {}), ...Object.keys(x.done || {}), ...Object.keys(x.undone || {})]);
    for (const id of ids) {
      const d = later(S.done[id], (x.done || {})[id]), u = later((S.undone || {})[id], (x.undone || {})[id]);
      if (d && (!u || d > u)) done[id] = d;
      if (u) undone[id] = u;
    }
    S.done = done; S.undone = undone;
    for (const k of ["quiz", "tquiz"]) for (const [id, v] of Object.entries(x[k] || {})) S[k][id] = Math.max(S[k][id] || 0, +v || 0);
    for (const [d, e] of Object.entries(x.days || {})) { const cur = S.days[d] || { l: 0, r: 0 }; S.days[d] = { l: Math.max(cur.l || 0, e.l || 0), r: Math.max(cur.r || 0, e.r || 0) }; }
    for (const [id, t] of Object.entries(x.explain || {})) if (t && !S.explain[id]) S.explain[id] = t;
    if (x.pace && (x.paceAt || "") > (S.paceAt || "")) { S.pace = x.pace; S.paceAt = x.paceAt; }
  }

  /* ---------------- dates ---------------- */
  const DAY = 864e5;
  const dayNum = (d = new Date()) => Math.floor((d.getTime() - d.getTimezoneOffset() * 60000) / DAY);
  const today = () => dayNum();
  const ymdOf = (n) => new Date(n * DAY).toISOString().slice(0, 10);
  const inDays = (n) => (n <= 0 ? "today" : n === 1 ? "tomorrow" : `in ${n} days`);
  function logDay(kind, k = 1) {
    const d = ymdOf(today());
    const e = S.days[d] || { l: 0, r: 0 };
    e[kind] = (e[kind] || 0) + k;
    S.days[d] = e;
  }

  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));
  function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return (h >>> 0) / 4294967296; }
  /* ---------------- progress helpers ---------------- */
  const isDone = (id) => !!S.done[id];
  const nextUp = () => ORDER.find((id) => !S.done[id]) || null;
  const doneCount = () => ORDER.filter((id) => S.done[id]).length;
  const trackDone = (t) => t.lessons.filter((id) => S.done[id]).length;
  function setDone(id, on) {
    if (on && !S.done[id]) { S.done[id] = new Date().toISOString(); logDay("l"); save(); toast("Marked done."); }
    else if (!on && S.done[id]) { delete S.done[id]; S.undone[id] = new Date().toISOString(); save(); toast("Marked not done."); }
    render();
  }
  function studiedLast7() {
    let n = 0; for (let d = today() - 6; d <= today(); d++) { const e = S.days[ymdOf(d)]; if (e && (e.l || e.r)) n++; }
    return n;
  }

  /* ---------------- tiny UI helpers ---------------- */
  let toastTimer;
  function toast(msg) {
    let el = $(".toast"); if (!el) { el = document.createElement("div"); el.className = "toast"; el.setAttribute("role", "status"); document.body.appendChild(el); }
    el.textContent = msg; el.hidden = false; clearTimeout(toastTimer); toastTimer = setTimeout(() => (el.hidden = true), 3200);
  }
  async function copyText(text, btn) {
    try { await navigator.clipboard.writeText(text); if (btn) { btn.classList.add("is-done"); setTimeout(() => btn.classList.remove("is-done"), 1400); } }
    catch (e) { toast("Copy is blocked here. Select the text and copy it by hand."); }
  }
  /* What a copy gives: the commands of a terminal (no prompt, no answer), or the code (no line numbers).
     A box for one server (data-on: its host name) or for one folder (data-in: its name) gives a form that runs only there,
     because a pasted box runs all its lines, also in the wrong place. */
  const commandsOf = (el) => [...el.querySelectorAll(".tl.cmd")].map((c) => c.textContent);
  function codeText(box) {
    const cmds = commandsOf(box);
    if (!cmds.length) return box.querySelector("pre code").textContent.replace(/\n$/, "");
    const { on, in: folder } = box.dataset, body = cmds.join("\n");
    const test = [on && `[ "$(hostname)" = ${on} ]`, folder && `[ "\${PWD##*/}" = ${folder} ]`].filter(Boolean).join(" && ");
    if (!test) return body;
    const why = [on && `This is not the server ${on}`, folder && `Open the folder ${folder} first`].filter(Boolean).join(". ");
    return `if ${test}; then\n${body}\nelse echo "${why}. Nothing ran."; fi`;
  }
  // a selection inside a terminal: with a command in it, only the commands are copied. A selection in one answer or in one command stays as it is
  document.addEventListener("copy", (ev) => {
    const sel = getSelection(); if (!sel.rangeCount || !ev.clipboardData) return;
    const range = sel.getRangeAt(0), at = range.commonAncestorContainer, el = at.nodeType === 1 ? at : at.parentElement;
    if (!el.closest(".codebox pre") && !el.matches(".codebox")) return;
    const cmds = commandsOf(range.cloneContents()).filter(Boolean); if (!cmds.length) return;
    ev.clipboardData.setData("text/plain", cmds.join("\n")); ev.preventDefault();
  });
  const icon = {
    map: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2.8 5.2 7.4 3.4l5.2 1.9 4.6-1.8v11.3l-4.6 1.8-5.2-1.9-4.6 1.8z"/><path d="M7.4 3.4v11.3M12.6 5.3v11.3"/></svg>',
    films: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="4" width="15" height="12" rx="2.2"/><path d="M8.4 7.4v5.2l4.4-2.6z" fill="currentColor"/></svg>',
    sheet: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 2.8h10v14.4H5z"/><path d="M7.8 6.4h4.4M7.8 9.6h4.4M7.8 12.8h2.6"/></svg>',
    glossary: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 4.2c2.4-.9 4.6-.6 6.5.8v11.5c-1.9-1.4-4.1-1.7-6.5-.8zM16.5 4.2c-2.4-.9-4.6-.6-6.5.8v11.5c1.9-1.4 4.1-1.7 6.5-.8z"/></svg>',
    setup: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="3.5" width="15" height="13" rx="2.2"/><path d="M6 8.2l2.4 2.1L6 12.4M10.4 12.4h3.6"/></svg>',
    info: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="7.3"/><path d="M10 9.2v4.6"/><circle cx="10" cy="6.4" r=".5" fill="currentColor"/></svg>',
    road: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2.5v15"/><rect x="7" y="4.4" width="6" height="3.4" rx="1" fill="currentColor" stroke="none"/><rect x="7" y="12.2" width="6" height="3.4" rx="1" fill="currentColor" stroke="none"/><path d="M2.5 6.1h3M14.5 6.1h3M2.5 13.9h3M14.5 13.9h3"/></svg>',
    list: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 5h13M3.5 10h13M3.5 15h13"/></svg>',
    look: '<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M3 6h7M14.5 6H17M3 14h2.5M10 14h7"/><circle cx="12.3" cy="6" r="2.2"/><circle cx="7.7" cy="14" r="2.2"/></svg>',
    close: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>',
    pause: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4.5v11M13 4.5v11" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    play: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M6.5 4.2v11.6L16 10z" fill="currentColor"/></svg>',
    toc: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 5h13M3.5 10h13M3.5 15h8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    collapse: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M8 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    search: '<svg width="17" height="17" viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12.6 12.6 17 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    video: '<svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><rect x="1.5" y="4.5" width="12" height="11" rx="2.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13.5 8.6 18.5 6v8l-5-2.6z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
    left: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M12.5 4.5 7 10l5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    right: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M7.5 4.5 13 10l-5.5 5.5" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    prev: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 4.5v11M15 5l-6.5 5 6.5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    next: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M15 4.5v11M5 5l6.5 5L5 15" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    lesson: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 2.8h7l3.5 3.5v11H5zM8 9.5h4.5M8 12.8h4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    check: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M4.8 10.6 8.4 14.2 15.2 6.4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    unfold: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 12.5l4 4 4-4M6 7.5l4-4 4 4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    fold: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 16.5l4-4 4 4M6 3.5l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    lessons: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 3.2 1.8 7.4 10 11.6l8.2-4.2z"/><path d="M5.2 9.2v4.1c1.3 1.4 3 2.1 4.8 2.1s3.5-.7 4.8-2.1V9.2"/><path d="M18.2 7.4v4.4"/></svg>',
    railfold: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 6l-6 6 6 6M19 6l-6 6 6 6"/></svg>',
    chev: '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m5 7.5 5 5 5-5"/></svg>',
    menu: '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    sun: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="3.6" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 1.8v2.2M10 16v2.2M1.8 10H4M16 10h2.2M4.2 4.2l1.6 1.6M14.2 14.2l1.6 1.6M4.2 15.8l1.6-1.6M14.2 5.8l1.6-1.6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    moon: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M16.5 12.4A7 7 0 0 1 7.6 3.5a7 7 0 1 0 8.9 8.9z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    timer: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 7.5V11l2.4 1.6M8 2.2h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
  };
  // the mark is the stack under a service: four layers, the top one in the accent
  const brandMark = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">' + [[7.5, 3, 5, "var(--accent)"], [5.5, 7.3, 9, "var(--ink)"], [3.5, 11.6, 13, "var(--ink)"], [1.5, 15.9, 17, "var(--mark-off)"]].map(([x, y, w, f]) => `<rect x="${x}" y="${y}" width="${w}" height="2.4" rx="1.2" fill="${f}"/>`).join("") + "</svg>";
  const vbadge = (id) => (L[id] && L[id].vid ? `<span class="vbadge" title="${L[id].vid === 1 ? "Has a video" : `Has ${L[id].vid} videos`}" aria-label="has a video">${icon.video}</span>` : "");
  // One sample: a terminal, the code editor or a listing. site/codeblock.py makes the HTML of each one
  const codeBox = (c) => (c && c.box) || "";
  // Java and Kotlin versions of one sample; html[data-pair] decides which shows
  const LANGS = { java: "Java", kotlin: "Kotlin" };
  const pairBar = () => `<div class="pairbar" role="group" aria-label="Code language">${[["java", "Java"], ["kotlin", "Kotlin"], ["both", "Both"]].map(([k, v]) => `<button data-act="lang" data-lang="${k}">${v}</button>`).join("")}</div>`;
  function codePair(c, side) {
    if (!c || !c.alt || !LANGS[c.lang] || !LANGS[c.alt.lang]) return codeBox(c);
    const items = [c, c.alt].sort((x) => (x.lang === "java" ? -1 : 1));
    return `<div class="pair${side ? " cols2" : ""}">${pairBar()}${items.map((x) => `<div class="pi" data-lang="${x.lang}">${codeBox(x)}</div>`).join("")}</div>`;
  }
  const setCodePref = (v) => { S.code = v; document.documentElement.setAttribute("data-pair", v); save(); };

  /* ---------------- frame ---------------- */
  const app = $("#app");
  let mobileOpen = false;
  const deskOpen = () => !S.navFold;   // the sidebar on a wide screen: open, or folded to a rail (kept in this browser)
  const onHome = () => !L[route()] && !route().startsWith("track-") && !["progress", "glossary", "setup", "videos", "cheatsheets"].includes(route().split("/")[0]);
  const sideOpen = () => !onHome() && deskOpen();   // the course map has no sidebar
  // the Style menu (site/origin-style.js) owns the theme, the accent, the paper and the fonts
  function frame() {
    const here = route().split("/")[0];
    app.innerHTML = `
    <header class="top">
      <button class="brand" data-go="home" aria-label="Systems from Zero home">${brandMark}<b>Systems <i>from Zero</i></b></button>
      <span class="spacer"></span>
      <nav class="topnav" aria-label="Pages">${[...(onHome() && ORDER.length ? [[ORDER[0], "Lessons: start at lesson 1", "lessons"]] : []), ["home", "Course map", "map", "map"], ...(PL.length ? [["videos", "Videos", "films"]] : []), ["cheatsheets", "Cheat sheets", "sheet"], ["glossary", "Glossary", "glossary"], ["setup", "Set up the labs", "setup"], ["home", "About this course", "info", "about"]].map(([go, label, ic, sub]) => `<button class="tip${here === go && !sub ? " on" : ""}${ic === "lessons" ? " acc" : ""}" data-go="${go}"${sub ? ` data-sub="${sub}"` : ""} aria-label="${label}" data-tip="${label}">${icon[ic]}</button>`).join("")}</nav>
      <div class="gsearch tip" id="gsearch-box" data-tip="Search (/)"><span class="gs-ic">${icon.search}</span>
        <input id="gsearch" type="search" autocomplete="off" spellcheck="false" placeholder="Search everything" aria-label="Search lessons, labs, quizzes, cheat sheets and terms" aria-controls="gres" aria-expanded="false">
        <kbd class="gs-k hide-sm">/</kbd><div class="gres" id="gres" role="listbox" hidden></div></div>
      <button class="iconbtn tip hide-xs" data-act="timer" aria-label="Focus timer" data-tip="Focus timer: learn 20, practice 15">${icon.timer}</button>
      <button class="iconbtn tip" data-act="style" aria-label="Style" data-tip="Style: theme, accent, fonts, video" aria-haspopup="dialog">${icon.look}</button>
    </header>
    <div class="scrim ${mobileOpen ? "on" : ""}" data-act="close-menu"></div>
    <nav class="side ${onHome() ? "gone" : (isDesk() ? !sideOpen() : !mobileOpen) ? "closed" : ""}" aria-label="Contents" id="side"></nav>
    ${onHome() ? "" : `<button class="railtab${isDesk() && !sideOpen() ? " on" : ""}" data-act="unfold-side" aria-label="Show the course list"><span>Course</span></button>`}
    <main class="main ${onHome() ? "wide" : isDesk() && !sideOpen() ? "railed" : ""}" id="main">
      ${onHome() ? "" : `<button class="coursebar" data-act="menu" aria-expanded="${mobileOpen}" aria-controls="side"><span>Course contents</span>${icon.chev}</button>`}
      <div class="wrap" id="page"></div></main>
    <div id="timer-slot"></div>`;
  }
  const isDesk = () => matchMedia("(min-width: 1024px)").matches;

  const mmss = (t) => `${Math.floor(t / 60)}:${String(Math.round(t % 60)).padStart(2, "0")}`;
  /* concept videos: the Kokoro track is in the file; other narrators are separate tracks played in sync */
  const VOICE_LABEL = { "us-f": "American · female", orig: "American · female (original)", "in-m": "Indian · male" };
  const VOICE_ORDER = ["us-f", "orig", "in-m"];
  const RATES = ["0.75", "0.9", "1", "1.1", "1.25", "1.5", "2"];
  const vidVoices = (voices) => VOICE_ORDER.filter((k) => k === "orig" || (voices && voices[k]));
  const pickVoice = (voices) => { const vs = vidVoices(voices); return vs.includes(S.narrator) ? S.narrator : vs.includes("us-f") ? "us-f" : "orig"; };
  /* a video can have up to three versions: Story (it continues the lesson diagram and explains the whole page, the
     version that plays first), Spotlight (flat frames, one calm highlight) and the earlier Manim one. The base record is
     Manim, or the one version named by "only"; the other versions are its keys "story" and "spot". */
  const VER_LABEL = { story: "Story", spot: "Spotlight", manim: "Manim" };
  const capsOn = () => S.vcap !== "off";   // captions are a track that the reader can switch off; on by default
  const versOf = (v) => ["story", "spot", "manim"].filter((k) => (k === "manim" ? !v.only : v.only === k || v[k]));
  const verOf = (v) => { const vs = versOf(v); return vs.includes(S.vver) ? S.vver : vs[0]; };
  const verData = (v0, ver) => (ver === "manim" || ver === v0.only ? v0 : Object.assign({ voices: {} }, v0[ver]));
  const videoFig = (v0) => {
    const ver = verOf(v0), vers = versOf(v0);
    const v = verData(v0, ver);
    const vs = vidVoices(v.voices), cur = pickVoice(v.voices), rate = S.vrate || "1";
    const sel = (key, label, opts) => `<label class="vpick"><span>${label}</span><select class="field" data-vset="${key}" aria-label="${label} for all videos">${opts}</select></label>`;
    return `<figure class="vid" data-slug="${esc(v0.slug)}" data-voices="${esc(JSON.stringify(v.voices || {}))}" data-score="${v0.score ? esc(v0.score) : ""}">
      <video controls preload="none" playsinline poster="${v.poster}">
      <source src="${v.src}" type="video/mp4">${v.vtt ? `<track kind="captions" srclang="en" label="English" src="${v.vtt}"${capsOn() ? " default" : ""}>` : ""}</video>
      <figcaption><b>WATCH · ${mmss(v.secs)}</b><span class="vt">${v.title}</span><span class="vpicks">
        ${vers.length > 1 ? sel("vver", "Version", vers.map((k) => `<option value="${k}"${k === ver ? " selected" : ""}>${VER_LABEL[k]}</option>`).join("")) : ""}
        ${vs.length > 1 ? sel("narrator", "Voice", vs.map((k) => `<option value="${k}"${k === cur ? " selected" : ""}>${VOICE_LABEL[k]}</option>`).join("")) : ""}
        ${v.vtt ? sel("vcap", "Captions", [["on", "On"], ["off", "Off"]].map(([k, w]) => `<option value="${k}"${(capsOn() ? "on" : "off") === k ? " selected" : ""}>${w}</option>`).join("")) : ""}
        ${sel("vrate", "Speed", RATES.map((r) => `<option value="${r}"${r === rate ? " selected" : ""}>${r}×</option>`).join(""))}</span></figcaption></figure>`;
  };
  let AC = null;
  const SRCS = new WeakMap();
  // own=true plays the video's own (Kokoro) audio; own=false silences it without touching its mute button
  function ownAudio(video, own) {
    try {
      let n = SRCS.get(video);
      if (!n) {
        if (own) { video.muted = false; return true; }
        AC = AC || new (window.AudioContext || window.webkitAudioContext)();
        n = AC.createMediaElementSource(video); SRCS.set(video, n);
      }
      n.disconnect(); if (own) n.connect(AC.destination);
      if (AC && AC.resume) AC.resume().catch(() => {});
      return true;
    } catch (e) { if (!own) video.muted = true; return false; }
  }
  // The background score of a story video (site/storyscore.py): a track of its own, played in step with the video at the
  // level of the Style menu, and dipped under each sentence. The caption cues give the times (they load also when the
  // captions are hidden); a gap under SBRIDGE s between two sentences stays down, so the score does not pump.
  function scoreTrack(video, src) {
    const a = new Audio(); a.preload = "auto"; a.src = src; a.preservesPitch = true;
    let g = null;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      const n = AC.createMediaElementSource(a); g = AC.createGain(); g.gain.value = 0; n.connect(g); g.connect(AC.destination);
    } catch (e) { g = null; }
    const speaking = (t) => {
      const tr = [...video.textTracks].find((x) => x.cues && x.cues.length); if (!tr) return false;
      let prev = null;
      for (const c of tr.cues) {
        if (t < c.startTime - 0.15) return !!prev && c.startTime - prev.endTime < SBRIDGE;
        if (t <= c.endTime + 0.25) return true;
        prev = c;
      }
      return false;
    };
    const level = () => (video.muted ? 0 : video.volume * Math.pow(10, sdb() / 20) * (speaking(video.currentTime) ? SDUCK : 1));
    let last = -1, raf = 0;
    const tick = () => {
      const v = level();
      if (Math.abs(v - last) > 0.001) { last = v; if (g) g.gain.setTargetAtTime(v, AC.currentTime, 0.2); else a.volume = Math.min(1, v); }
      if (!video.paused) raf = requestAnimationFrame(tick);
    };
    const sync = (force) => { if (force || Math.abs(a.currentTime - video.currentTime) > 0.3) { try { a.currentTime = video.currentTime; } catch (e) { /* not ready */ } } };
    const play = () => { if (AC && AC.resume) AC.resume().catch(() => {}); a.playbackRate = video.playbackRate; sync(true); a.play().catch(() => {}); cancelAnimationFrame(raf); tick(); };
    const pause = () => { a.pause(); cancelAnimationFrame(raf); };
    const ev = [["play", play], ["playing", play], ["pause", pause], ["ended", pause], ["waiting", pause], ["seeked", () => sync(true)],
      ["timeupdate", () => { if (!video.paused) sync(); }], ["ratechange", () => { a.playbackRate = video.playbackRate; }], ["volumechange", tick]];
    ev.forEach(([k, f]) => video.addEventListener(k, f));
    if (!video.paused) play();
    return () => { ev.forEach(([k, f]) => video.removeEventListener(k, f)); pause(); a.src = ""; };
  }
  let liveVids = [];
  function wireVideo(fig) {
    const video = fig.querySelector("video");
    const setRate = () => { const r = parseFloat(S.vrate) || 1; video.defaultPlaybackRate = r; video.playbackRate = r; video.preservesPitch = true; };
    video.addEventListener("loadedmetadata", setRate);
    ["timeupdate", "pause", "ended"].forEach((k) => video.addEventListener(k, () => seenVideo(fig)));
    let stop = null;
    const apply = () => {
      if (stop) stop(); stop = null;
      setRate();
      [...video.textTracks].forEach((x) => { x.mode = capsOn() ? "showing" : "hidden"; });
      stop = fig.dataset.score && scoreOn() ? scoreTrack(video, fig.dataset.score) : null;
      const voices = JSON.parse(fig.dataset.voices || "{}");   // read here: the playlist puts the next video in the same figure
      const voice = pickVoice(voices);
      if (voice === "orig") { if (SRCS.has(video) || video.muted) ownAudio(video, true); return; }
      const a = new Audio(); a.preload = "auto"; a.src = voices[voice];
      const sync = (force) => { if (force || Math.abs(a.currentTime - video.currentTime) > 0.25) { try { a.currentTime = video.currentTime; } catch (e) { /* not ready */ } } };
      const vol = () => { a.volume = video.volume; a.muted = video.muted && SRCS.has(video); };
      const play = () => { ownAudio(video, false); vol(); a.preservesPitch = true; a.playbackRate = video.playbackRate; sync(true); a.play().catch(() => {}); };
      const pause = () => a.pause();
      a.addEventListener("loadedmetadata", () => { if (!video.paused) sync(true); });
      const ev = [["play", play], ["pause", pause], ["ended", pause], ["seeked", () => sync(true)], ["timeupdate", () => { if (!video.paused) sync(); }],
        ["ratechange", () => { a.playbackRate = video.playbackRate; }], ["volumechange", vol], ["waiting", pause],
        ["playing", () => { if (!video.paused) { sync(true); a.play().catch(() => {}); } }]];
      ev.forEach(([k, f]) => video.addEventListener(k, f));
      if (!video.paused) play();
      const s0 = stop;
      stop = () => { ev.forEach(([k, f]) => video.removeEventListener(k, f)); a.pause(); a.src = ""; if (s0) s0(); };
    };
    apply();
    return { apply, stop: () => { if (stop) stop(); video.pause(); } };
  }
  // A video is watched when 90% of it has played. A jump does not count. The video is cut in 50 parts, and the parts that
  // played stay in this browser (S.vseen), so two visits add up. A watched video keeps only a 1.
  const SEEN = 50;
  function seenVideo(fig) {
    const video = fig.querySelector("video"), slug = fig.dataset.slug, d = video.duration, p = video.played, was = S.vseen[slug];
    if (!slug || was === 1 || !(d > 0)) return;
    const played = (t) => { for (let i = 0; i < p.length; i++) if (p.start(i) <= t && t <= p.end(i)) return true; return false; };
    const parts = Array.from({ length: SEEN }, (_, k) => (was && was[k] === "1") || played((k + 0.5) / SEEN * d) ? "1" : "0").join("");
    if (parts === was || !parts.includes("1")) return;
    S.vseen[slug] = parts.split("1").length - 1 >= SEEN * 0.9 ? 1 : parts; save();
    if (S.vseen[slug] === 1 && plEl) plMark();
  }
  // ← and → jump 10 s back or forward in the video that is playing (or the one that has focus).
  // Runs in the capture phase so the browser's own 5 s step on a focused video doesn't add to it.
  const SKIP = 10;
  addEventListener("keydown", (ev) => {
    if ((ev.key !== "ArrowLeft" && ev.key !== "ArrowRight") || ev.altKey || ev.ctrlKey || ev.metaKey || ev.shiftKey) return;
    const t = ev.target;
    if (t.closest && t.closest("input,textarea,select,[contenteditable],.timer")) return;
    const video = $$("figure.vid video").find((v) => !v.paused && !v.ended) || (t.tagName === "VIDEO" ? t : null);
    if (!video) return;
    ev.preventDefault(); ev.stopPropagation();
    const back = ev.key === "ArrowLeft", end = isFinite(video.duration) ? video.duration : Infinity;
    video.currentTime = Math.min(Math.max(0, video.currentTime + (back ? -SKIP : SKIP)), end);
    const fig = video.closest("figure.vid");
    let badge = fig && fig.querySelector(".vskip");
    if (fig && !badge) { badge = document.createElement("span"); badge.className = "vskip"; badge.setAttribute("aria-hidden", "true"); fig.appendChild(badge); }
    if (badge) {
      badge.textContent = back ? `« ${SKIP} s` : `${SKIP} s »`;
      badge.classList.remove("on"); void badge.offsetWidth; badge.classList.add("on");
    }
  }, true);

  function sidebar(cur) {
    const curTrack = L[cur] ? L[cur].track : cur.startsWith("track-") ? cur.slice(6) : null;
    const nx = nextUp();
    const nxTrack = nx ? L[nx].track : null;
    let h = `<div class="navsec"><div class="navrow"><span class="label">Contents<small>${doneCount()} of ${ORDER.length} done</small></span>
      <span class="xall"><button class="iconbtn" data-act="expand-all" aria-label="Expand all" title="Expand all">${icon.unfold}</button><button class="iconbtn" data-act="collapse-all" aria-label="Collapse all" title="Collapse all">${icon.fold}</button><button class="iconbtn railfold" data-act="fold-side" aria-label="Hide the course list" title="Hide">${icon.railfold}</button></span></div>
    <input class="field filter" id="lesson-filter" type="search" placeholder="Find a lesson" aria-label="Find a lesson" value="${esc(filterText)}"></div>`;
    const hereTrack = curTrack || nxTrack;
    const partOpen = (p) => filterText ? true : S.open["part-" + p.id] ?? p.tracks.includes(hereTrack);
    for (const t of C.tracks) {
      const part = partOf[t.id];
      const hits = (tid) => T[tid].lessons.some((id) => L[id].title.toLowerCase().includes(filterText.toLowerCase()));
      if (part && part.tracks[0] === t.id && (!filterText || part.tracks.some(hits))) {
        const pOpen = partOpen(part);
        h += `<button class="partsec" data-act="toggle-part" data-id="${part.id}" aria-expanded="${pOpen}">
          <i class="chev" aria-hidden="true"></i><b>${esc(part.title)}</b></button>`;
      }
      if (part && !partOpen(part)) continue;
      const open = filterText ? true : S.open[t.id] ?? (t.id === curTrack || (!curTrack && t.id === nxTrack));
      const shown = t.lessons.filter((id) => !filterText || L[id].title.toLowerCase().includes(filterText.toLowerCase()));
      if (filterText && !shown.length) continue;
      h += `<div class="trk"><button data-act="toggle-track" data-id="${t.id}" aria-expanded="${open}">
          <span class="tn">${pad(t.idx)}</span><span class="tt">${esc(t.title)}</span><span class="tc">${t.lessons.length}</span></button>
        ${open ? `<ul><li><button data-go="track-${t.id}" class="${cur === "track-" + t.id ? "on" : ""}"><span class="ln"></span>Track overview</button></li>
          ${shown.map((id) => `<li><button data-go="${id}" class="${cur === id ? "on" : ""}${isDone(id) ? " done" : ""}"><span class="ln">${isDone(id) ? "✓" : L[id].n}</span><span>${esc(L[id].title)}${vbadge(id)}</span></button></li>`).join("")}</ul>` : ""}
      </div>`;
    }
    h += `<p class="label sidenote">Progress is saved in this browser. <button class="linkish" data-go="progress">Move it to another device</button>.</p>`;
    $("#side").innerHTML = h;
  }
  let filterText = "";

  /* ---------------- search across everything ---------------- */
  let IDX = null, idxLoading = null, gsel = 0, gres = [];
  const loadIndex = () => idxLoading || (idxLoading = fetch("search.json").then((r) => r.json()).then((d) => { IDX = d; d.forEach((e) => { e.lh = e.h.toLowerCase(); e.lx = e.x.toLowerCase(); }); return d; }).catch(() => { IDX = []; }));
  const KIND_W = { Lesson: 6, Track: 5, "Cheat sheet": 4, Lab: 3, "Worked example": 3, "Java and Kotlin": 3, "Side by side": 3, "Key terms": 4, Quiz: 1, "Track quiz": 1, Drill: 2, "Go deeper": 2, "Explain it back": 1 };
  const reEsc = (w) => w.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  function mark(text, words) {
    let h = esc(text);
    words.slice().sort((x, y) => y.length - x.length).forEach((w) => { h = h.replace(new RegExp(`(${reEsc(esc(w))})`, "gi"), "\u0001$1\u0002"); });
    return h.replace(/\u0001/g, "<mark>").replace(/\u0002/g, "</mark>");
  }
  function searchAll(q) {
    const ql = q.toLowerCase().trim(), words = ql.split(/\s+/).filter(Boolean);
    if (!words.length || !IDX) return [];
    const out = [];
    for (const e of IDX) {
      if (!words.every((w) => e.lh.includes(w) || e.lx.includes(w))) continue;
      let sc = KIND_W[e.k] || 1;
      words.forEach((w) => { if (e.lh.includes(w)) sc += 12; sc += Math.min(6, e.lx.split(w).length - 1); });
      if (words.length > 1 && (e.lh.includes(ql) || e.lx.includes(ql))) sc += 20;
      if (e.lh.includes(ql)) sc += 15;
      out.push([sc, e]);
    }
    return out.sort((x, y) => y[0] - x[0]).slice(0, 40).map((x) => x[1]);
  }
  function snippet(e, words) {
    const ql = words.join(" ");
    let at = e.lx.indexOf(ql); if (at < 0) at = Math.min(...words.map((w) => e.lx.indexOf(w)).filter((i) => i >= 0).concat([0]));
    const from = Math.max(0, at - 60), text = e.x.slice(from, from + 190);
    return (from > 0 ? "… " : "") + mark(text, words) + (from + 190 < e.x.length ? " …" : "");
  }
  function gsRender() {
    const box = $("#gres"), inp = $("#gsearch"); if (!box || !inp) return;
    const q = inp.value.trim();
    if (!q) { box.hidden = true; inp.setAttribute("aria-expanded", "false"); return; }
    box.hidden = false; inp.setAttribute("aria-expanded", "true");
    if (!IDX) { box.innerHTML = `<div class="gs-empty">Loading the search index…</div>`; return; }
    const words = q.toLowerCase().split(/\s+/).filter(Boolean);
    gres = searchAll(q); gsel = Math.min(gsel, Math.max(0, gres.length - 1));
    box.innerHTML = gres.length ? `<div class="gs-count">${gres.length === 40 ? "Top 40" : gres.length} result${gres.length === 1 ? "" : "s"} · ↑↓ to move, Enter to open</div>` + gres.map((e, i) => {
      const tr = L[e.r] ? T[L[e.r].track] : T[e.r.replace(/^track-/, "").replace(/^cheatsheets\//, "")];
      const where = tr ? esc(tr.title) : "";
      return `<button class="gs-item ${i === gsel ? "on" : ""}" role="option" aria-selected="${i === gsel}" data-gs="${i}">
        <span class="gs-meta"><span class="gs-kind">${esc(e.k)}</span>${e.v ? `<span class="vbadge">${icon.video}</span>` : ""}<span class="gs-where">${where}</span></span>
        <span class="gs-h">${mark(e.h, words)}</span>${e.x ? `<span class="gs-x">${snippet(e, words)}</span>` : ""}</button>`;
    }).join("") : `<div class="gs-empty">Nothing matches “${esc(q)}”. Try fewer or shorter words.</div>`;
    const on = box.querySelector(".gs-item.on"); if (on) on.scrollIntoView({ block: "nearest" });
  }
  let pendingAnchor = null;
  function gsOpen(i) {
    const e = gres[i]; if (!e) return;
    pendingAnchor = e.a || null;
    const inp = $("#gsearch"); if (inp) { inp.value = ""; inp.blur(); }
    mobileOpen = false;
    go(e.r);
  }
  function jumpPending() {
    if (!pendingAnchor) return;
    const el = document.getElementById(pendingAnchor);
    if (!el) return;  // the lesson body is still loading; the next render tries again
    pendingAnchor = null;
    requestAnimationFrame(() => { el.scrollIntoView({ block: "start" }); el.classList.add("gs-flash"); setTimeout(() => el.classList.remove("gs-flash"), 1600); });
  }
  document.addEventListener("input", (ev) => { if (ev.target.id === "gsearch") { gsel = 0; if (!IDX) loadIndex().then(gsRender); gsRender(); } });
  document.addEventListener("focusin", (ev) => { if (ev.target.id === "gsearch") { loadIndex(); if (ev.target.value) gsRender(); } });
  document.addEventListener("keydown", (ev) => {
    const inp = $("#gsearch");
    if (ev.target === inp) {
      if (ev.key === "ArrowDown") { ev.preventDefault(); gsel = Math.min(gsel + 1, gres.length - 1); gsRender(); }
      else if (ev.key === "ArrowUp") { ev.preventDefault(); gsel = Math.max(gsel - 1, 0); gsRender(); }
      else if (ev.key === "Enter") { ev.preventDefault(); gsOpen(gsel); }
      else if (ev.key === "Escape") { inp.value = ""; gsRender(); inp.blur(); }
      return;
    }
    if (ev.target.closest && ev.target.closest("input,textarea,select,[contenteditable]")) return;
    if ((ev.key === "/" && !ev.metaKey && !ev.ctrlKey) || (ev.key.toLowerCase() === "k" && (ev.metaKey || ev.ctrlKey))) { ev.preventDefault(); if (inp) inp.focus(); }
  });
  document.addEventListener("mousedown", (ev) => {
    const it = ev.target.closest && ev.target.closest("[data-gs]");
    if (it) { ev.preventDefault(); gsOpen(+it.dataset.gs); return; }
    if (!ev.target.closest || !ev.target.closest("#gsearch-box")) { const box = $("#gres"); if (box) box.hidden = true; }
  });

  /* ---------------- router ---------------- */
  /* Old addresses keep working: an old lesson or track id goes to its new id (only ids that no longer exist are
     redirected: some old ids are the ids of other lessons now), #sheets goes to #cheatsheets, #plan to #progress, and
     the pages that the site no longer has (#review, #practice) go to the home page. */
  const GONE = { review: "home", practice: "home", today: "home", plan: "progress", sheets: "cheatsheets" };
  const route = () => {
    let h = decodeURIComponent(location.hash.slice(1)) || "home";
    const live = L[h] || (h.startsWith("track-") && T[h.slice(6)]);
    let to = !live && (REDIR[h] || GONE[h] || (h.startsWith("sheets/") ? "cheatsheets/" + h.slice(7) : null));
    if (to) { history.replaceState(null, "", "#" + to); h = to; }
    return h;
  };
  function render(keepScroll) {
    const cur = route();
    const onPl = PL.length > 0 && cur.split("/")[0] === "videos";
    const y = scrollY;
    frame();
    sidebar(cur);
    const page = $("#page");
    let html;
    if (L[cur]) html = lessonPage(L[cur]);
    else if (cur.startsWith("track-") && T[cur.slice(6)]) html = trackPage(T[cur.slice(6)]);
    else if (cur === "progress") html = progressPage();
    else if (cur.split("/")[0] === "cheatsheets") html = sheetsPage(cur);
    else if (cur === "glossary") html = glossaryPage();
    else if (cur === "setup") html = setupPage();
    else if (onPl) html = "";
    else html = homePage();
    if (!(onPl && plEl)) liveVids.forEach((w) => w.stop());   // the playlist plays on while its page is drawn again
    page.innerHTML = html;
    page.classList.toggle("is-lesson", !!L[cur]);
    page.classList.toggle("is-playlist", onPl);
    // the stage of a lesson keeps its step and its play state while the page is drawn again; each other page stops it
    if (window.JWStage) {
      const sg = $("#stage[data-stage]");
      if (L[cur] && L[cur].film) JWStage.drop();   // a lesson with a film has the diagram of film.js
      else if (sg && L[cur] && L[cur].stage) JWStage.mount(sg, L[cur].stage, { id: cur, parts: L[cur].sections.map((x) => x.h) });
      else JWStage.drop();
    }
    fitTables(page);
    filmPage(L[cur]);
    if ($("#hero-fig")) heroMount(); else clearInterval(heroTimer);
    $$(".sim[data-sim]").forEach((el) => simRender(el));
    $$(".stepper[data-stepper]").forEach((el) => stepRender(el));
    if (onPl) plMount(page, cur.split("/")[1]);
    else { plEl = null; liveVids = $$("figure.vid").map(wireVideo); }
    jumpPending();
    timerRender();
    if (L[cur] || cur.startsWith("cheatsheets/")) watchToc();
    if (keepScroll) scrollTo(0, y);
    const NAME = C.title;
    document.title = L[cur] ? `${L[cur].title} · ${NAME}` : cur.startsWith("track-") && T[cur.slice(6)] ? `${T[cur.slice(6)].title} · ${NAME}` : cur.split("/")[0] === "cheatsheets" ? (T[cur.split("/")[1]] && T[cur.split("/")[1]].cheatsheet ? `${T[cur.split("/")[1]].title}: cheat sheet · ${NAME}` : `Cheat sheets · ${NAME}`) : onPl ? `Video playlists · ${NAME}` : cur === "glossary" ? `Glossary · ${NAME}` : cur === "setup" ? `Set up the labs · ${NAME}` : cur === "progress" ? `Your progress · ${NAME}` : NAME;
  }
  addEventListener("hashchange", () => {
    mobileOpen = false; resetPageState();
    const r = route(), tid = L[r] ? L[r].track : r.startsWith("track-") ? r.slice(6) : null;
    if (tid && partOf[tid] && S.open["part-" + partOf[tid].id] === false) { delete S.open["part-" + partOf[tid].id]; save(); }
    render(); scrollTo(0, 0);
  });
  const go = (id) => { if (route() === id) { render(); scrollTo(0, 0); } else location.hash = id; };

  /* ---------------- video playlist ----------------
     Every video in course order, one after the other: #videos, or #videos/<slug> for one video. The page is one element
     (plEl) that stays while the frame is drawn again, so the video plays on. One figure shows every video: the browser
     lets a video that the reader started go on to the next one, also in full screen. The last place is S.vlast. */
  let plEl = null, plI = -1, plSaved = 0;
  const span = (t) => { const m = Math.round(t / 60); return m < 60 ? `${m} min` : `${Math.floor(m / 60)} h ${m % 60} min`; };
  const plSecs = (v) => verData(v, verOf(v)).secs;
  const plTime = (vs) => span(vs.reduce((n, v) => n + plSecs(v), 0));
  const plWatched = (vs) => vs.filter((v) => S.vseen[v.slug] === 1).length;
  const plCount = (vs) => `${vs.length} video${vs.length === 1 ? "" : "s"}`;
  // two playlists: the concept videos (one story for each concept lesson) and the lesson videos (the short videos of the
  // parts). Each one plays on to its own end, and each one keeps its own last video (S.vk)
  const KINDS = [["concept", "Concept videos"], ["lesson", "Lesson videos"]];
  const kindOf = (v) => (v.concept ? "concept" : "lesson");
  const plOf = (k) => PL.filter((v) => kindOf(v) === k);
  function playlistPage() {
    const row = (v) => {
      const i = PL.indexOf(v), same = PL.filter((x) => x.lid === v.lid && !x.concept), title = L[v.lid].title + (!v.concept && same.length > 1 ? ` (${same.indexOf(v) + 1} of ${same.length})` : "");
      return `<li><button data-act="pl-play" data-i="${i}"><span class="pl-ic"></span><span class="pl-t">${esc(title)}${v.concept ? `<small class="pl-claim">${v.title}</small>` : ""}</span><span class="pl-len tnum"></span></button>
        <a href="#${v.lid}" aria-label="Open the lesson: ${esc(L[v.lid].title)}" title="Open the lesson">${icon.lesson}</a></li>`;
    };
    const list = (k) => C.tracks.map((t) => {
      const vs = PL.filter((v) => kindOf(v) === k && L[v.lid].track === t.id), part = partOf[t.id];
      const head = part && part.tracks.find((id) => PL.some((v) => kindOf(v) === k && L[v.lid].track === id)) === t.id ? `<h2 class="label">${esc(part.title)}</h2>` : "";
      return vs.length ? head + `<details><summary><b><span class="tn">${pad(t.idx)}</span> ${esc(t.title)}</b><span class="pl-sum" data-kind="${k}" data-track="${t.id}"></span></summary><ul>${vs.map(row).join("")}</ul></details>` : "";
    }).join("");
    const kinds = KINDS.filter(([k]) => plOf(k).length);
    return `<header class="lhead"><h1>Video playlists</h1><p class="goal">${kinds.length > 1 ? "Two playlists. Concept videos: one story that explains the whole idea of a lesson. Lesson videos: the short videos of the parts of each lesson. Each playlist keeps your place." : "The short videos of the parts of each lesson, in course order. The playlist keeps your place. Concept videos, one story for the whole idea of a lesson, join here as they are made."}</p></header>
      <div class="pl"><section class="pl-main" aria-label="Player"><div class="pl-head"><div class="pl-now"></div>
        <button class="iconbtn" data-act="pl-step" data-step="-1" aria-label="Previous video" title="Previous video">${icon.prev}</button>
        <button class="iconbtn" data-act="pl-step" data-step="1" aria-label="Next video" title="Next video">${icon.next}</button></div>${videoFig(PL[plI])}</section>
      <aside class="pl-side" aria-label="Playlists">${kinds.length > 1 ? `<div class="pl-tabs" role="tablist">${kinds.map(([k, n]) => `<button role="tab" data-act="pl-kind" data-kind="${k}">${n}<small class="tnum">${plOf(k).length}</small></button>`).join("")}</div>` : ""}
        <div class="pl-bar"><b class="pl-name"></b>
        <button class="iconbtn" data-act="pl-folds" data-open="1" aria-label="Expand all" title="Expand all">${icon.unfold}</button>
        <button class="iconbtn" data-act="pl-folds" data-open="0" aria-label="Collapse all" title="Collapse all">${icon.fold}</button></div>
        ${kinds.map(([k]) => `<div class="pl-list" data-kind="${k}">${list(k)}</div>`).join("")}<div class="pl-total"></div></aside></div>`;
  }
  // slug: the video that the address names. The address follows the video, so a copied link opens the same one.
  function plMount(page, slug) {
    let i = PL.findIndex((v) => v.slug === slug);
    const last = S.vlast, li = last ? PL.findIndex((v) => v.slug === last.slug) : -1;
    if (i < 0 && (slug === "concept" || slug === "lessons")) i = plStart(slug === "concept" ? "concept" : "lesson");
    if (i < 0) i = plEl ? plI : Math.max(li, 0);
    const first = !plEl;
    if (first) {
      plI = i; plEl = document.createElement("div"); plEl.innerHTML = playlistPage();
      const video = $("video", plEl), fig = $("figure.vid", plEl);
      const keep = () => { if (video.readyState) { S.vlast = { slug: fig.dataset.slug, t: video.ended ? 0 : video.currentTime }; plSaved = Date.now(); save(); } };
      video.addEventListener("timeupdate", () => { if (Date.now() - plSaved > 3000) keep(); });
      video.addEventListener("pause", keep);
      video.addEventListener("ended", () => { const n = plNext(1); if (n >= 0) plShow(n, 0, true); });   // a playlist plays on to its own end
      video.addEventListener("error", () => toast("This video did not load. Press it in the list to try again, or go to the next one."));
      liveVids = [wireVideo(fig)];
    }
    page.appendChild(plEl);
    if (first || i !== plI) plShow(i, i === li ? last.t : 0, false);
    else { plScroll(); plAddress(); }
  }
  // the video where a playlist starts: its last video, else its first
  const plStart = (k) => { const s = (S.vk || {})[k], i = s ? PL.findIndex((v) => v.slug === s) : -1; return i >= 0 ? i : PL.indexOf(plOf(k)[0]); };
  // the video before or after the current one, in the same playlist (-1 at its end)
  const plNext = (d) => { const vs = plOf(kindOf(PL[plI])), k = vs.indexOf(PL[plI]) + d; return k >= 0 && k < vs.length ? PL.indexOf(vs[k]) : -1; };
  const plAddress = () => history.replaceState(history.state, "", "#videos/" + PL[plI].slug);
  // put video i in the figure at time t. The new src does not load before the reader plays (preload is "none"). load() would start it at once.
  function plShow(i, t, play) {
    const v = PL[i], fig = $("figure.vid", plEl), video = $("video", fig), muted = video.muted;
    if (!v) return;
    seenVideo(fig); video.pause();
    plI = i;
    const box = document.createElement("template"); box.innerHTML = videoFig(v);
    const nf = $("figure", box.content), nv = $("video", nf);
    Object.assign(fig.dataset, { slug: v.slug, voices: nf.dataset.voices, score: nf.dataset.score });
    $("figcaption", fig).replaceWith($("figcaption", nf));
    video.poster = nv.getAttribute("poster"); video.src = $("source", nv).getAttribute("src"); video.replaceChildren(...$$("track", nv));
    liveVids[0].apply(); video.muted = muted;
    video.currentTime = t < plSecs(v) - 1 ? t : 0;   // before the file is there, this is the place where it starts. The other version can be shorter
    S.vk = Object.assign(S.vk || {}, { [kindOf(v)]: v.slug });
    if (play) { S.vlast = { slug: v.slug, t }; save(); video.play().catch(() => { /* blocked, or the next choice came first */ }); }
    const l = L[v.lid];
    const k = kindOf(v), vs = plOf(k), name = KINDS.find((x) => x[0] === k)[1];
    $(".pl-now", plEl).innerHTML = `<span class="label">${name.replace(/s$/, "")} ${vs.indexOf(v) + 1} of ${vs.length} · ${esc(T[l.track].title)}</span><a href="#${l.id}" title="Open the lesson">${esc(l.title)}</a>`;
    $('[data-step="-1"]', plEl).disabled = plNext(-1) < 0; $('[data-step="1"]', plEl).disabled = plNext(1) < 0;
    plKind(k);
    plMark(); plScroll(); plAddress();
  }
  // show one playlist in the side panel (the one of the video that plays, or the tab the reader pressed)
  let plShown = vstyle() === "manim" ? "lesson" : "concept";
  function plKind(k) {
    plShown = k;
    $$(".pl-list", plEl).forEach((el) => { el.hidden = el.dataset.kind !== k; });
    $$(".pl-tabs [data-kind]", plEl).forEach((b) => { const on = b.dataset.kind === k; b.classList.toggle("on", on); b.setAttribute("aria-selected", String(on)); });
    $(".pl-name", plEl).textContent = KINDS.find((x) => x[0] === k)[1];
    if ($(".pl-total", plEl).innerHTML) plMark();
  }
  // the marks of the list: the current video, the watched ones, the lengths of the version that plays, and the sums
  function plMark() {
    $$(".pl-list [data-i]", plEl).forEach((b) => {
      const i = +b.dataset.i, now = i === plI, seen = S.vseen[PL[i].slug] === 1;
      b.parentNode.classList.toggle("on", now); b.parentNode.classList.toggle("seen", seen);
      if (now) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current");
      $(".pl-len", b).textContent = mmss(plSecs(PL[i]));
      $(".pl-ic", b).innerHTML = seen && !now ? icon.check + '<span class="sr">Watched: </span>' : icon.play;
    });
    $$(".pl-sum", plEl).forEach((el) => { const vs = PL.filter((v) => kindOf(v) === el.dataset.kind && L[v.lid].track === el.dataset.track); el.textContent = `${plCount(vs)} · ${plTime(vs)} · ${plWatched(vs)} watched`; });
    const all = plOf(plShown);
    $(".pl-total", plEl).innerHTML = `<span>${plCount(all)} · ${plWatched(all)} watched</span><b>${plTime(all)}</b>`;
  }
  // the list scrolls to the current video, the page does not
  function plScroll() {
    const list = $(`.pl-list[data-kind="${plShown}"]`, plEl), on = $("li.on", list); if (!on) return; on.closest("details").open = true;
    const r = on.getBoundingClientRect(), box = list.getBoundingClientRect();
    list.scrollTop += r.top - box.top - (box.height - r.height) / 2;
  }
  // F: full screen, C: captions. Only on this page.
  addEventListener("keydown", (ev) => {
    if (!plEl || ev.altKey || ev.ctrlKey || ev.metaKey || ev.target.closest("input,textarea,select,[contenteditable],.o-style")) return;
    const video = $("video", plEl), k = ev.key.toLowerCase();
    if (k === "f" && video.requestFullscreen) { ev.preventDefault(); if (document.fullscreenElement) document.exitFullscreen(); else video.requestFullscreen().catch(() => {}); }
    else if (k === "c" && video.textTracks[0]) { ev.preventDefault(); const x = video.textTracks[0]; x.mode = x.mode === "showing" ? "hidden" : "showing"; }
  });

  /* ---------------- home ---------------- */
  function homePage() {
    const nx = nextUp(), l = nx ? L[nx] : null, done = doneCount();
    const pct = Math.round((done / ORDER.length) * 100);
    const seen = PL.filter((v) => S.vseen[v.slug] === 1).length;
    const bar = (n, of) => `<span class="pbar"><i style="width:${of ? (n / of) * 100 : 0}%"></i></span>`;
    const lessonsIn = (p) => p.tracks.reduce((n, id) => n + T[id].lessons.length, 0);
    return `
    <section class="hero2">
      <div class="hero2-text">
        <span class="eyebrow">For backend engineers</span>
        <h1>Systems <mark>from Zero</mark></h1>
        <p class="hero2-lede">How data systems work, from first principles: one machine, many machines, and data in motion. PostgreSQL, Cassandra, Kafka, Redis and Spark are the worked examples. Each lesson ends with a lab you run on your laptop and tests that tell you when it works.</p>
        <div class="hero2-cta">
          ${l ? `<button class="btn acc" data-go="${l.id}">${done ? "Continue" : "Start"}: ${esc(l.title)}</button>` : `<button class="btn" data-go="progress">Every lesson is done: see your progress</button>`}
          <button class="btn ghost" data-go="home" data-sub="map">See the course map</button>
          ${!S.seenSetup ? `<button class="btn ghost" data-go="setup">Set up the labs</button>` : ""}
        </div>
        <p class="hero2-note">${ORDER.length} lessons in ${C.tracks.length} tracks. Every lab runs on your own machine with JDK 25, Gradle and Docker. Progress stays in this browser.</p>
      </div>
      <figure class="hero2-fig fig2"><div class="o-sheet" id="hero-fig" role="img" aria-label="${esc(HERO_TELL)}"></div><figcaption>Your service sits between the users, a cache, a database and an event log. Most tracks open one part of this picture.</figcaption></figure>
    </section>

    <section class="prog">
      <div class="prog-main"><h2>Your progress</h2>
        <div class="prog-big"><b class="tnum">${pct}%</b><span>${done} of ${ORDER.length} lessons done</span></div>${bar(done, ORDER.length)}</div>
      <div class="prog-side">
        ${PL.length ? `<button class="prog-row" data-go="videos"><span>Videos watched</span><b class="tnum">${seen} of ${PL.length}</b></button>${bar(seen, PL.length)}` : ""}
        <button class="prog-row" data-go="progress"><span>Move progress to another device</span><b>›</b></button>
      </div>
    </section>

    <section class="how2"><h2>How a lesson works</h2>
      <p class="sub">Every lesson has the same parts, so you always know where you are.</p>
      <ol class="how2-cards">
        <li><span class="n">1</span><b>Diagram</b><span>The lesson as one story, step by step, with a voice</span></li>
        <li><span class="n">2</span><b>Read</b><span>Short parts, each with the figure that fits it</span></li>
        <li><span class="n">3</span><b>Watch</b><span>A concept video, in Iso-3D or Manim style</span></li>
        <li><span class="n">4</span><b>Try</b><span>Commands to run, then a Kotlin lab with tests</span></li>
        <li><span class="n">5</span><b>Check</b><span>A short quiz at the end of the lesson</span></li>
      </ol>
    </section>

    <section class="cmap" id="map"><h2>The course map</h2>
      <p class="sub">The roadmap shows the tracks in course order. The lessons of a track are on its two sides. Select a lesson to open it.</p>
      <p class="rm-parts">${(PARTS.length ? PARTS : []).map((p) => `<span style="--stg:${partCol(p.idx)}">${esc(p.title)}</span>`).join("")}</p>
      <div class="mv" data-view="${S.mapView === "list" ? "list" : "road"}">
        <div class="mv-bar"><div class="mv-seg" role="group" aria-label="View of the map">
          <button class="tip" data-act="mapview" data-id="road" aria-pressed="${S.mapView !== "list"}" aria-label="Roadmap" data-tip="Roadmap">${icon.road}</button><button class="tip" data-act="mapview" data-id="list" aria-pressed="${S.mapView === "list"}" aria-label="List" data-tip="List">${icon.list}</button></div>
          <p class="rm-legend"><span class="rm-key rm-key--done">Done</span><span class="rm-key rm-key--next">Next lesson</span></p></div>
        <div class="mv-road">${roadmap()}</div>
        <div class="mv-list">
      ${(PARTS.length ? PARTS : [{ idx: 0, title: "All tracks", short: "", tracks: C.tracks.map((t) => t.id) }]).map((p) => `
      <div class="cmap-part">
        <div class="cmap-head"><h3>${p.idx ? `<span class="tn">Part ${["", "I", "II", "III", "IV", "V", "VI", "VII", "VIII"][p.idx] || p.idx}</span> ` : ""}${esc(p.title)}</h3><span class="lmeta">${lessonsIn(p)} lessons</span>${p.short ? `<p>${p.short}</p>` : ""}</div>
        <div class="cmap-rows">${p.tracks.map((id) => T[id]).map((t) => `<button class="cmap-row" data-go="track-${t.id}">
          <span class="tn">${pad(t.idx)}</span><span class="tt"><b>${esc(t.title)}</b><span>${esc(t.short)}</span></span>
          <span class="tc">${trackDone(t) ? `${trackDone(t)} of ${t.lessons.length}` : `${t.lessons.length} lessons`}</span></button>`).join("")}</div>
      </div>`).join("")}
        </div>
      </div>
    </section>

    ${aboutSection()}`;
  }

  // The colour of a part: the same light material in the two themes, with dark ink on it
  const partCol = (i) => ["", "var(--m-butter-2)", "var(--m-lilac-2)", "var(--m-sky-2)", "var(--m-peach-2)", "var(--m-mint-2)"][i] || "var(--m-stone-2)";

  // The roadmap: one centre line from start to finish, a node for each track in course order, and the lessons of the
  // track on its two sides (the first half on the left). Done lessons get a check, the next lesson the accent.
  function roadmap() {
    const nx = nextUp();
    const les = (lid, k) => `<li><button class="rm-les${isDone(lid) ? " is-done" : ""}${lid === nx ? " is-next" : ""}" data-go="${lid}"><span class="rm-no">${k + 1}</span><span class="rm-t">${esc(L[lid].title)}</span></button></li>`;
    const rows = C.tracks.map((t) => {
      const ls = t.lessons, half = Math.ceil(ls.length / 2), d = trackDone(t);
      const mins = ls.reduce((n, id) => n + (L[id].minutes || 0), 0);
      const side = (part, off, c) => `<ol class="rm-side rm-${c}">${part.map((lid, k) => les(lid, k + off)).join("")}</ol>`;
      return `<section class="rm-row${d === ls.length ? " is-done" : ""}" style="--stg:${partCol(partOf[t.id] ? partOf[t.id].idx : 0)}">${side(ls.slice(0, half), 0, "l")}
        <button class="rm-node" data-go="track-${t.id}"><span class="rm-k">Track ${t.idx}</span><b>${esc(t.title)}</b><small>${ls.length} lessons${mins ? ` · about ${Math.round(mins / 60)} hours` : ""}</small>${d ? `<span class="rm-prog">${d} of ${ls.length} done</span>` : ""}</button>${side(ls.slice(half), half, "r")}</section>`;
    }).join("");
    return `<div class="rm" role="group" aria-label="Roadmap of the course"><span class="rm-pill">From zero</span>${rows}<span class="rm-pill">Finish</span></div>`;
  }

  // About: the facts a learner asks for before they start, each one a fold
  function aboutSection() {
    const fold = (id, h, body) => `<details class="ab-fold" id="${id}"><summary>${h}${icon.collapse}</summary><div class="prose">${body}</div></details>`;
    return `<section class="about" id="about"><h2>About this course</h2>
      ${fold("ab-labs", "What the labs need", `<p>JDK 25 (the labs compile for Java 21), Docker, and a clone of the repository. Give the Docker VM at least 6 GB of memory: the Cassandra and Kafka cluster labs run three nodes at once. Labs that need Postgres, Kafka, Redis or MongoDB start it for you with Testcontainers.</p><p>The networking and operating systems lessons run their steps in a small Linux container, because macOS has no <code>strace</code>, <code>ss</code> or <code>/proc</code>. <button class="linkbtn" data-go="setup">Set up the labs</button> has the steps, about 30 minutes, once.</p>`)}
      ${fold("ab-data", "Your data", `<p>The site keeps no data about you. This browser keeps your progress, your done marks and your style in its local storage, so another browser or device starts from zero. To move your progress, <button class="linkbtn" data-go="progress">export it to a file</button> and import the file in the other browser.</p><p>The default face, Playpen Sans, loads from Google Fonts. Other fonts of the Style menu load from Google Fonts or jsDelivr when you choose them, and a few the site serves itself.</p>`)}
      ${fold("ab-voice", "The voice and the videos", `<p>A synthetic voice reads the lesson diagrams and the concept videos. The lesson videos made before them use other synthetic voices. No sound starts before you press play.</p><p>The Style menu chooses the video style (Iso-3D or Manim) and turns the background score on or off.</p>`)}
      ${fold("ab-facts", "Facts and numbers", `<p>Each number in a lesson comes from a run on a named machine, or from a source that the lesson names. Versions change, so check the project's own documentation before you depend on a number.</p>`)}
      ${fold("ab-code", "The code, questions and problems", `<p>The labs and the site are in a public repository: <a href="${C.repo}" target="_blank" rel="noopener">${esc(C.repo.replace(/^https?:\/\//, ""))}</a>. Report a problem as an issue there when a step does not work, a fact is wrong or a link is broken.</p><p>Do not paste API keys, passwords or personal data in an issue.</p>`)}
    </section>`;
  }

  // The key diagram of the home page: one request through a backend, in isometric (each part has a place). Your
  // service is on the centre line, and the four arms have one length, so the scene is a mirror image. It steps through
  // the request; only the current step has the accent.
  const HERO_STEPS = ["request", "look up", "query", "rows", "store", "event", "response"];
  const HERO_TELL = "One request through a backend. 1: a user sends a request to your service. 2: your service looks in the cache and misses. 3: it queries the database. 4: the database returns the rows. 5: your service stores them in the cache. 6: it appends an event to the log. 7: it sends the response to the user.";
  let heroNow = 1, heroTimer = 0;
  function heroDraw() {
    const O = window.Origin, kids = [], phone = true;
    let W, H, ox, oy, n;
    if (phone) { W = 360; H = 330; ox = 180; oy = 190; n = 10; } else { W = 700; H = 410; ox = 350; oy = 226; n = 14; }
    const app = O.node(ox, oy, 0, 0), user = O.node(ox, oy, -n, 0), db = O.node(ox, oy, 0, n), cache = O.node(ox, oy, 0, -n), log = O.node(ox, oy, n, 0);
    const tr = phone ? { u: 28, a: 52, c: 30, d: 34, g: 32 } : { u: 30, a: 66, c: 36, d: 42, g: 38 };
    const seg = {
      1: O.shift(O.trim(user, app, tr.u, tr.a), 7), 7: O.shift(O.trim(app, user, tr.a, tr.u), 7),
      2: O.shift(O.trim(app, cache, tr.a, tr.c), 7), 5: O.shift(O.trim(app, cache, tr.a, tr.c), -7),
      3: O.shift(O.trim(app, db, tr.a, tr.d), -7), 4: O.shift(O.trim(db, app, tr.d, tr.a), -7),
      6: O.trim(app, log, tr.a, tr.g)
    };
    const REPLY = { 4: 1, 7: 1 };
    kids.push(O.floor(W, H, ox, oy));
    for (let i = 1; i <= 7; i++) if (i !== heroNow) kids.push(O.link(seg[i], REPLY[i] ? "reply" : "call", true));
    kids.push(O.link(seg[heroNow], REPLY[heroNow] ? "reply" : "call"));
    const k = phone ? 1.3 : 1.25;
    kids.push(O.character(user[0], user[1], "customer", k));
    if (phone) kids.push(O.box(cache[0], cache[1], 2.2, 18, "butter", O.glyphs.gear), O.cyl(db[0], db[1], 20, 26, "lilac"), O.box(app[0], app[1], 3, 32, "sky", O.glyphs.code), O.box(log[0], log[1], 2.4, 16, "peach", O.glyphs.queue));
    else kids.push(O.box(cache[0], cache[1], 2.8, 22, "butter", O.glyphs.gear), O.cyl(db[0], db[1], 26, 34, "lilac"), O.box(app[0], app[1], 4, 42, "sky", O.glyphs.code), O.box(log[0], log[1], 3, 20, "peach", O.glyphs.queue));
    if (phone) {
      kids.push(O.tag(8, 22, "Users", { anchor: "start" }), O.tag(W - 8, 22, "Database", { anchor: "end" }));
      kids.push(O.tag(app[0], app[1] + 38, "Your service"), O.tag(8, cache[1] + 34, "Cache", { anchor: "start" }), O.tag(W - 8, log[1] + 34, "Event log", { anchor: "end" }));
    } else {
      kids.push(O.tag(user[0], user[1] - 100, "Users"), O.tag(db[0], db[1] - 100, "Database"));
      kids.push(O.tag(app[0], app[1] + 50, "Your service"), O.tag(cache[0], cache[1] + 40, "Cache"), O.tag(log[0], log[1] + 40, "Event log"));
    }
    const mark = (i, f, dx, dy, anchor) => {
      const q = O.mid(seg[i], f), on = i === heroNow;
      kids.push(O.step(q[0], q[1], i, !on));
      if (!phone && on) kids.push(O.note(q[0] + dx, q[1] + dy, HERO_STEPS[i - 1], { anchor, strong: true }));
    };
    mark(1, 0.32, -15, -8, "end"); mark(7, 0.32, 15, 18, "start"); mark(2, 0.42, -15, -8, "end"); mark(5, 0.42, 15, 18, "start");
    mark(3, 0.32, 15, -8, "start"); mark(4, 0.32, 15, 18, "start"); mark(6, 0.5, 15, 18, "start");
    return { svg: O.svg(W, H, HERO_TELL, kids), legend: phone ? [{ n: heroNow, text: HERO_STEPS[heroNow - 1], on: true }] : null };
  }
  function heroMount() {
    clearInterval(heroTimer);
    const host = $("#hero-fig"); if (!host || !window.Origin) return;
    window.Origin.mount(host, heroDraw);
    if (matchMedia("(prefers-reduced-motion: reduce)").matches) return;
    heroTimer = setInterval(() => { if (!document.body.contains(host)) return clearInterval(heroTimer); heroNow = heroNow % HERO_STEPS.length + 1; window.Origin.redraw(); }, 2200);
  }

  /* ---------------- lesson ---------------- */
  let pageState = {};
  const resetPageState = () => { pageState = { quiz: {}, hints: {}, tab: {}, retry: {} }; };
  resetPageState();

  /* A table that is too wide takes the steps fit1 to fit4 of site/code.css, one after the other, until it fits: a cut table on a phone
     hides a column. The page is looked at again when its size changes, for example when a closed part opens. */
  let fitSeen = null, fitFrame = 0;
  function fitTables(page) {
    const steps = ["fit1", "fit2", "fit3", "fit4"];
    let wide = [...page.querySelectorAll(".tablewrap")];
    wide.forEach((t) => t.classList.remove(...steps));
    for (const c of steps) {
      wide = wide.filter((t) => t.scrollWidth > t.clientWidth + 1);
      wide.forEach((t) => t.classList.add(c));
    }
    if (fitSeen === page || !window.ResizeObserver) return;
    fitSeen = page;
    new ResizeObserver(() => { cancelAnimationFrame(fitFrame); fitFrame = requestAnimationFrame(() => fitTables(page)); }).observe(page);
  }

  /* A lesson with a film (the key "film"): web/film/film.js has the player with chapters and the diagram with the new objects.
     It loads only for such a lesson. */
  let filmLoad = null;
  function filmPage(l) {
    if (!l || !l.film) { if (window.FilmPage) FilmPage.drop(); if (window.JWStageFilm) JWStageFilm.drop(); return; }
    const go = () => {
      if (route() !== l.id) return;
      const sg = $("#stage[data-stage]");
      if (sg && l.stage) JWStageFilm.mount(sg, l.stage, { id: l.id, parts: l.sections.map((x) => x.h) });
      FilmPage.mount(l.id, l.film, l.title, C.title);
    };
    if (window.FilmPage) return go();
    filmLoad = filmLoad || new Promise((ok, no) => {
      const c = document.createElement("link"), s = document.createElement("script");
      c.rel = "stylesheet"; c.href = "film/film.css?v=" + C.filmv; s.src = "film/film.js?v=" + C.filmv; s.onload = ok; s.onerror = no;
      document.head.append(c, s);
    });
    filmLoad.then(go).catch(() => { filmLoad = null; });
  }
  const PLAYIC = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M4 2.6v10.8L13 8z" fill="currentColor"/></svg>';
  const DOWNIC = '<svg viewBox="0 0 18 18" aria-hidden="true"><path d="M9 3v11M4.500 9.800 9 14.200l4.500-4.400" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  const filmCard = (l) => {
    const F = l.film, old = [l.concept, ...(l.videos || []), ...l.sections.map((s) => s.video)].filter(Boolean);
    if (!F.chapters.length) return "";
    return `<section class="block cvid" id="concept"><div class="cvid__head"><span class="label">Lesson video</span><span class="group__meta">${F.chapters.length} chapters · ${mmss(F.secs)}</span></div>
      <p class="cvid__claim">${F.claim}</p><div id="park"></div>
      <ol class="chaps" aria-label="Chapters of the lesson video">${F.chapters.map((c, i) => `<li><button class="chap" type="button" data-film="top" data-i="${i}"><span class="no" aria-hidden="true">${c.part + 1}</span><span>${c.title}</span><time>${mmss(c.from)}</time></button></li>`).join("")}</ol>
      <p class="cvid__note">Each chapter is also in its part below.</p>
      ${old.length ? `<details class="reveal oldvids"><summary>Older videos of this lesson</summary><div class="reveal-body stack">${old.map(videoFig).join("")}</div></details>` : ""}</section>`;
  };
  const filmSlot = (l, si) => {
    const C2 = l.film.chapters, i = C2.findIndex((c) => c.part === si); if (i < 0) return "";
    const c = C2[i], n = C2[i + 1], d = mmss(c.to - c.from);
    return `<div class="slot" data-ch="${i}"><button class="still" type="button" data-film="part" data-i="${i}" aria-label="Watch part ${si + 1}, ${d} minutes"><span class="still__pic"><img src="${c.still}" width="1280" height="720" alt="" loading="lazy"></span><span class="still__go">${PLAYIC}Watch this part, ${d}</span></button>
      <div class="slot__foot"><button class="pbtn" type="button" data-film="part" data-i="${i}">Play part ${si + 1} again</button>${n ? `<button class="pbtn" type="button" data-film="next" data-i="${i + 1}">${PLAYIC}Watch part ${n.part + 1}</button>` : ""}</div></div>`;
  };
  const listenRow = (l) => (l.film.audio ? `<div class="listen" id="listen"><button class="listen__play" type="button" aria-label="Listen to this lesson"><svg class="p1" viewBox="0 0 16 16"><path d="M4 2.6v10.8L13 8z" fill="currentColor"/></svg><svg class="p2" viewBox="0 0 16 16"><path d="M4 3h3v10H4zM9 3h3v10H9z" fill="currentColor"/></svg></button>
    <span><b>Listen to this lesson</b><small>The voice of the video</small></span><span class="listen__bar"><input type="range" min="0" max="1000" value="0" aria-label="Position"></span><span class="listen__time"></span>
    <span class="listen__rates" role="group" aria-label="Speed"><button type="button" data-rate="0.9" aria-pressed="false">Slow</button><button type="button" data-rate="1" aria-pressed="true">Medium</button><button type="button" data-rate="1.15" aria-pressed="false">Fast</button></span><audio preload="none"></audio></div>` : "");

  function lessonPage(l) {
    const t = T[l.track];
    const i = ORDER.indexOf(l.id);
    const prev = i > 0 ? L[ORDER[i - 1]] : null, next = i < ORDER.length - 1 ? L[ORDER[i + 1]] : null;
    const crumb = `<div class="lnav"><button class="lnav-t" data-go="track-${t.id}">${esc(t.title)}</button>
      <span class="lnav-r"><button class="arrow" ${prev ? `data-go="${prev.id}" title="Previous: ${esc(prev.title)}"` : "disabled"} aria-label="Previous lesson">${icon.left}</button><button class="arrow" ${next ? `data-go="${next.id}" title="Next: ${esc(next.title)}"` : "disabled"} aria-label="Next lesson">${icon.right}</button>
      ${l.ready ? `<label class="markdone"><input type="checkbox" data-act="markdone" data-id="${l.id}"${isDone(l.id) ? " checked" : ""}><span>Mark as done</span></label>` : ""}</span></div>`;
    const sv = showVids(l);
    const meta = `<p class="lmeta">${[l.minutes ? `About ${l.minutes} min` : "", l.sections ? `${l.sections.length} parts` : "", sv.n ? (sv.n === 1 ? "1 video" : `${sv.n} videos`) : ""].filter(Boolean).join(" · ")}</p>`;
    if (!l.ready) return `<article class="pending lhead">${crumb}<h1>${esc(l.title)}</h1><p class="goal">This lesson is still being written. It will appear here, at the same link, when it is ready.</p></article>${pager(prev, next)}`;
    if (l.remote && !l.sections) {
      loadLesson(l);
      return `<article class="lhead">${crumb}<h1>${esc(l.title)}</h1><p class="goal">${l.goal}</p><p class="label">${l.failed ? "Couldn't load this lesson. Check your connection, then reload the page." : "Loading the lesson…"}</p></article>`;
    }
    const done = isDone(l.id);
    // the page in groups: the lesson diagram (the stage), the lesson and its practice, then the recap and the references.
    // A block puts [id, label, number] in toc; group() closes a group and moves its blocks to contents.
    let toc = [];
    const contents = [];
    const group = (id, title, counts, body) => {
      if (!body) return "";
      contents.push({ id, title, items: toc }); toc = [];
      const meta = counts.filter(([n]) => n).map(([n, w]) => `${n} ${w}${n === 1 ? "" : "s"}`).join(" · ");
      return `<section class="group" id="${id}" aria-labelledby="${id}-h"><div class="group__head"><h2 class="group__title" id="${id}-h">${title}</h2><span class="group__meta">${meta}</span></div>${body}</section>`;
    };
    const film = l.film;
    let h = `<div class="lgrid ${S.tocHide ? "toc-off" : ""}"><article${film ? ' class="is-film"' : ""}>
      <header class="lhead">${crumb}<h1>${esc(l.title)}</h1>${meta}${film ? `<p class="lead">${l.lead}</p>` : ""}<p class="goal">${l.goal}</p>${film ? listenRow(l) : ""}</header>`;
    // the stage: the lesson in steps, as the first thing under the head (site/stage/player.js fills it after the page is drawn)
    if (l.stage && window.JWStage) { contents.push(["stage", "Lesson diagram"]); h += `<div id="stage" data-stage="${l.id}"></div>`; }
    // the concept video: a story video that explains the whole page, after the stage and before the first part. Nothing loads before play
    if (film) { const fc = filmCard(l); if (fc) { contents.push(["concept", "Lesson video"]); h += fc; } }
    else if (l.concept && sv.story) { contents.push(["concept", "Concept video"]); h += `<section class="block concept" id="concept"><span class="label">Concept video</span>${videoFig(l.concept)}</section>`; }
    const top = h;
    h = sv.manim && !film ? (l.videos || []).map(videoFig).join("") : "";
    if (l.opening) {
      toc.push(["opening", "Introduction"]);
      h += `<section class="block opening flush" id="opening"><div class="prose lede">${l.opening}</div></section>`;
    }
    if (l.before && l.before.length) {
      toc.push(["before", "Before you start"]);
      h += `<section class="block" id="before"><span class="label">Before you start</span><ul class="before">${l.before.map((b) => `<li><button class="linkish" data-go="${b.id}">${esc(b.title)}</button><span>${b.idea}</span></li>`).join("")}</ul></section>`;
    }
    if (l.warmup) {
      toc.push(["warmup", "Before you read"]);
      h += `<section class="block" id="warmup"><span class="label">Before you read · guess, no score</span>${mcqCard(l.warmup, "w:" + l.id, 0, { warm: true })}</section>`;
    }
    l.sections.forEach((s, si) => {
      toc.push([`s${si}`, s.h + (s.video && sv.manim && !film ? `<span class="vbadge" title="Has a video">${icon.video}</span>` : ""), pad(si + 1)]);
      h += `<section class="lsec" id="s${si}"><div class="shead">${film ? `<span class="no" aria-hidden="true">${si + 1}</span>` : `<span class="sn">${pad(si + 1)}</span>`}<h2>${s.h}</h2></div>
        ${film && !si && s.q ? `<p class="part__q">${s.q}</p>` : ""}${film ? filmSlot(l, si) : ""}
        ${s.video && sv.manim && !film ? videoFig(s.video) : ""}
        <div class="prose">${splitNext(s.html)[0]}</div>
        ${s.aside ? callout("aside", s.aside.title || "You might be wondering", s.aside.html) : ""}
        ${s.uml ? figBlock(s.uml, si, "UML") : ""}
        ${s.figure ? figBlock(s.figure, si) : ""}
        ${s.zoom ? zoomBox(s.zoom) : ""}
        ${s.sim ? `<div class="sim" data-sim="${l.id}-${si}"></div>` : ""}
        ${s.stepper ? `<div class="stepper" data-stepper="${l.id}-${si}" tabindex="-1"></div>` : ""}
        ${splitNext(s.html)[1] ? `<div class="prose">${splitNext(s.html)[1]}</div>` : ""}
        ${(film ? s.box === "analogy" : si === 0) && l.analogy ? callout("analogy", "Picture it", l.analogy) : ""}
        ${(film ? s.box === "world" : si === Math.min(1, l.sections.length - 1)) && l.world ? callout("world", l.format === 2 ? "In real work" : "In your services", l.world) : ""}
        ${si === l.sections.length - 1 && l.mistake ? callout("mistake", "Common mistake", l.mistake) : ""}
        ${s.try ? tryIt(s.try) : ""}
        ${s.refs && s.refs.length ? `<div class="refs">${s.refs.map((r) => `<div><span class="kind">${esc(r.kind)}</span><a href="${esc(r.url)}" target="_blank" rel="noopener">${r.title}</a></div>`).join("")}</div>` : ""}
        ${film && s.next ? `<button class="nextq" type="button" data-act="scroll" data-id="${si + 1 < l.sections.length ? "s" + (si + 1) : "lab"}"><small>${si + 1 < l.sections.length ? "Next question" : "Now do it yourself"}</small><b>${s.next}</b><i>${DOWNIC}</i></button>` : ""}
      </section>`;
    });
    if (l.compare) {
      // three shapes: Java and Kotlin, two samples (a and b), or a table (format 2)
      const cm = l.compare, jk = !!(cm.java && cm.kotlin);
      toc.push(["compare", jk ? "Java and Kotlin" : "Side by side"]);
      const body = jk ? codePair({ ...cm.java, alt: cm.kotlin }, true)
        : cm.rows ? `<div class="tablewrap"><table><thead><tr>${cm.head.map((x) => `<th>${x}</th>`).join("")}</tr></thead><tbody>${cm.rows.map((r) => `<tr>${r.map((x) => `<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div>`
        : `<div class="duo">${[cm.a, cm.b].map((x) => `<div class="duo-i"><span class="lg">${esc(x.label)}</span>${codeBox(x)}</div>`).join("")}</div>`;
      h += `<section class="block" id="compare"><span class="label">${jk ? "Java and Kotlin, side by side" : cm.a ? `Side by side · ${esc(cm.a.label)} and ${esc(cm.b.label)}` : "Side by side"}</span><h2>${cm.title}</h2>
        <div class="cmp">${body}<div class="prose${cm.rows ? "" : ""}">${cm.note}</div></div></section>`;
    }
    if (l.worked) {
      toc.push(["worked", "Worked example"]);
      h += `<section class="block" id="worked"><span class="label">Worked example</span><h2>${l.worked.title}</h2><ol class="worked">
        ${l.worked.steps.map((s, k) => `<li><div class="wn"><span>${k + 1}</span>${k < l.worked.steps.length - 1 ? "<i></i>" : ""}</div><div class="wb"><div class="prose">${s.say}</div>${codePair(s.code)}</div></li>`).join("")}</ol></section>`;
    }
    if (l.lab) {
      toc.push(["lab", "Lab"]);
      const shown = pageState.hints[l.id] || 0;
      const lb = l.lab;
      h += `<section class="block" id="lab"><div class="lab"><span class="label">Hands-on lab · about ${lb.minutes} min · labs/${esc(lb.module || t.lab)}</span><h3>${lb.title}</h3>
        ${lb.needs && lb.needs.length ? `<div class="needs"><span class="label">Needs</span>${lb.needs.map((x) => `<span class="tag">${esc(x)}</span>`).join("")}</div>` : ""}
        <div class="files">${lb.files.map((f) => `<span>${esc(f)}</span>`).join("")}</div>
        ${lb.run}
        <ol>${lb.steps.map((s) => `<li>${s}</li>`).join("")}</ol>
        ${lb.hints.slice(0, shown).map((x, k) => `<div class="hint"><span class="label">Hint ${k + 1}</span>${x}</div>`).join("")}
        <div class="row">${shown < lb.hints.length ? `<button class="btn ghost sm" data-act="hint" data-id="${l.id}">${shown ? "Another hint" : "Stuck? Show a hint"}</button>` : ""}
        <span class="note"><b>Done when:</b> ${lb.done}</span></div>
        <p class="note">The reference answer is in <code>src/solution</code> of the same package. Look only after the tests pass, or after 20 honest minutes.</p>
      </div></section>`;
    }
    if (l.drill) {
      toc.push(["drill", "From memory"]);
      h += `<section class="block" id="drill"><span class="label">Drill · from memory · ${l.drill.minutes} min</span><h2>${l.drill.title}</h2><div class="prose">${l.drill.prompt}</div>
        <details class="reveal"><summary>Show the answer</summary><div class="reveal-body">${codePair(l.drill.answer)}</div></details></section>`;
    }
    toc.push(["quiz", "Quiz"]);
    h += `<section class="block" id="quiz"><span class="label">Exit quiz · ${l.quiz.length} questions · ${Math.ceil(l.quiz.length * 0.8)} right marks the lesson done</span><h2>Check what stuck</h2>${quizBlock(l.quiz, l.id, "lesson")}</section>`;
    if (l.explain) {
      toc.push(["explain", "Explain it back"]);
      h += `<section class="block" id="explain"><span class="label">Explain it back</span><div class="prose"><p>${l.explain.prompt}</p></div>
        <textarea class="field" id="explain-${l.id}" rows="5" data-explain="${l.id}" placeholder="Write it in your own words. Rough is fine. It stays in this browser.">${esc(S.explain[l.id] || "")}</textarea>
        <details class="reveal"><summary>Compare with a model answer</summary><div class="call analogy reveal-body"><div class="prose">${l.explain.answer}</div></div></details></section>`;
    }
    const lesson = group("g-lesson", "Lesson and practice", [[l.sections.length, "part"], [film ? 0 : l.sections.filter((s) => s.video).length, "video"], [l.lab ? 1 : 0, "lab"], [l.quiz.length, "question"]], h);
    h = "";
    if (l.recap.length) {
      toc.push(["recap", "Remember"]);
      h += `<section class="block" id="recap"><div class="recap"><span class="label">Remember</span><ul class="prose">${l.recap.map((r) => `<li>${r}</li>`).join("")}</ul></div></section>`;
    }
    if (l.terms.length) {
      toc.push(["terms", "Key terms"]);
      h += `<section class="block" id="terms"><span class="label">Key terms</span><dl class="terms">${l.terms.map((x) => `<div><dt>${x.term}</dt><dd>${x.plain}</dd></div>`).join("")}</dl></section>`;
    }
    if (l.deeper || l.sources.length) {
      const name = !l.deeper ? "Sources" : l.sources.length ? "Go deeper and sources" : "Go deeper";
      toc.push(["deeper", name]);
      h += `<section class="block" id="deeper"><details class="reveal"><summary>${name}${l.deeper ? ` · optional · about ${l.deeper.minutes} min` : ""}</summary><div class="reveal-body stack">
        ${l.deeper ? `<div class="prose">${l.deeper.html}</div>` : ""}
        ${l.sources.length ? `<div class="refs"><span class="label">Sources</span>${l.sources.map((s) => `<a href="${esc(s.url)}" target="_blank" rel="noopener">${s.title}</a>`).join("")}</div>` : ""}</div></details></section>`;
    }
    if (l.closing) {
      toc.push(["closing", "Where we go next"]);
      h += `<section class="block" id="closing"><aside class="call next"><span class="label">Where we go next</span><div class="prose">${l.closing}</div></aside></section>`;
    }
    h = top + lesson + group("g-recap", "Recap and references", [[l.recap.length, "point"], [l.terms.length, "term"], [l.sources.length, "source"]], h);
    h += `<section class="block"><div class="score"><div><span class="label">Finished?</span><div class="say">${done ? "This lesson is done." : "Tick it off. The course map moves with you."}</div></div>
      ${done ? `<button class="btn ghost" data-act="undone" data-id="${l.id}">Mark not done</button>` : `<button class="btn" data-act="done" data-id="${l.id}">Mark lesson done</button>`}</div></section>`;
    h += `<p class="checked">Facts checked: ${esc(C.checked || "")}</p>`;
    const tocItem = ([id, label, n]) => `<li data-toc="${id}"><button data-act="scroll" data-id="${id}"><span class="label">${n || "•"}</span><span>${label}</span></button></li>`;
    h += pager(prev, next) + `</article>
      <button class="toc-open" data-act="toc-toggle" aria-label="Show the contents of this page" title="Show contents">${icon.toc}<span>Contents</span></button>
      <aside class="toc" aria-label="On this page"><div class="toc-h"><span class="label">On this page</span><button class="toc-x" data-act="toc-toggle" aria-label="Hide the contents and widen the lesson" title="Hide contents">${icon.collapse}</button></div><ul>${contents.map((c) => (c.items ? `<li class="toc-g"><button data-act="scroll" data-id="${c.id}">${c.title}</button><ul>${c.items.map(tocItem).join("")}</ul></li>` : tocItem(c))).join("")}</ul></aside></div>`;
    return h;
  }
  // the web build ships lesson bodies as separate files (lessons/<id>.json); the preview inlines them
  const loading = {};
  function loadLesson(l) {
    if (loading[l.id]) return;
    loading[l.id] = fetch(`lessons/${l.id}.json`).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
      .then((b) => { Object.assign(l, b); if (route() === l.id) render(true); })
      .catch(() => { l.failed = true; delete loading[l.id]; if (route() === l.id) render(true); });
  }
  const figBlock = (f, si, tag) => (f.title
    ? `<figure class="fig2${tag ? " uml" : ""}"><div class="ft"><b>${tag || "FIG " + pad(si + 1)}</b><span>${f.title}</span></div>${f.lead ? `<p class="fl">${f.lead}</p>` : ""}
        <div class="svg wide">${figTint(f.svg)}</div><div class="svg phone">${figTint(f.phone || f.svg)}</div>${f.legend ? `<ol class="o-legend">${f.legend.map((x) => `<li${x.on ? ' class="is-on"' : ""}><i>${x.n}</i>${x.text}</li>`).join("")}</ol>` : ""}<figcaption>${f.caption}</figcaption></figure>`
    : `<figure class="fig"><div class="svg">${f.svg}</div><figcaption><b>FIG ${pad(si + 1)}</b>${f.caption}</figcaption></figure>`);
  /* A picture that the reader goes into (site/build.py, zoom, has the record). Each stop has a view: the picture moves there, the
     names stay about the same size, and the text under it says what the thing is. A press on a name or on a thing goes there. */
  const zoomBox = (z) => `<figure class="fig2 zoom"><div class="ft"><span>${z.title}</span></div><p class="fl">${z.lead}</p>
        ${["wide", "phone"].map((k) => `<div class="svg ${k}" data-views="${esc(JSON.stringify(z[k].views))}">${z[k].svg}</div>`).join("")}
        <div class="zstops" role="group" aria-label="Go to">${z.stops.map((q, i) => `<button data-act="zoom" data-z="${q.id}" data-near="${esc(q.near || "")}" aria-pressed="${!i}">${q.sign}<span>${q.name}</span></button>`).join("")}</div>
        <div class="zsay" aria-live="polite">${z.stops.map((q, i) => `<div${i ? " hidden" : ""}><p>${q.text}</p>${q.cmd}</div>`).join("")}</div>
        <figcaption>${z.caption}</figcaption></figure>`;
  function zoomTo(fig, k) {
    const stops = [...fig.querySelectorAll(".zstops button")]; if (!stops[k]) return;
    const id = stops[k].dataset.z, whole = k === 0, near = stops[k].dataset.near || `[data-z="${id}"]`;
    stops.forEach((b, i) => b.setAttribute("aria-pressed", i === k)); fig.querySelectorAll(".zsay > div").forEach((d, i) => { d.hidden = i !== k; });
    fig.querySelectorAll(".svg").forEach((box) => {
      const svg = box.querySelector("svg"), views = JSON.parse(box.dataset.views), F = views[stops[0].dataset.z], asp = F[2] / F[3];
      // the view with some space around it, in the shape of the frame and inside the picture
      const [vx, vy, vw, vh] = views[id], pad = whole ? 0 : Math.max(vw, vh) * 0.07;
      const W = Math.min(F[2], Math.max(vw + 2 * pad, (vh + 2 * pad) * asp)), H = W / asp;
      const inside = (q, from, size, len) => Math.min(Math.max(q, from), from + size - len);
      const to = [inside(vx + vw / 2 - W / 2, F[0], F[2], W), inside(vy + vh / 2 - H / 2, F[1], F[3], H), W], from = svg.zv || [F[0], F[1], F[2]];
      const set = (v) => { svg.zv = v; svg.setAttribute("viewBox", [v[0], v[1], v[2], v[2] / asp].map((q) => q.toFixed(2)).join(" ")); svg.style.setProperty("--zs", Math.pow(v[2] / F[2], 0.62).toFixed(3)); };
      // the thing and what is in it stay strong, the rest gets paler
      svg.querySelectorAll("[data-z]").forEach((g) => { const on = whole || g.matches(near); g.classList.toggle("is-off", !on); g.classList.toggle("is-at", !whole && on && g.dataset.z === id); });
      cancelAnimationFrame(svg.zf);
      if (matchMedia("(prefers-reduced-motion: reduce)").matches || !box.offsetWidth) { set(to); return; }
      // the picture grows around one fixed point, so the way looks straight
      const t0 = performance.now(), ms = 1000, r = to[2] / from[2], turn = Math.abs(r - 1) > 0.001;
      const step = (t) => {
        const f = Math.min(1, Math.max(0, (t - t0) / ms)), ease = f * f * f * (f * (6 * f - 15) + 10), w = from[2] * Math.pow(r, ease), g = turn ? (w - from[2]) / (to[2] - from[2]) : ease;
        set([from[0] + (to[0] - from[0]) * g, from[1] + (to[1] - from[1]) * g, w]);
        if (f < 1) svg.zf = requestAnimationFrame(step);
      };
      svg.zf = requestAnimationFrame(step);
    });
  }
  // a format 2 part ends with one "Next action" line; it goes after the figure and before the box to do
  const splitNext = (html) => { const k = html.lastIndexOf('<p class="nextact">'); return k < 0 ? [html, ""] : [html.slice(0, k), html.slice(k)]; };
  const callout = (kind, title, html) => `<aside class="call ${kind}"><span class="label">${title}</span><div class="prose">${html}</div></aside>`;
  function tryIt(t) {
    return `<aside class="tryit"><div class="th"><span class="label">Try it</span><b>${t.title}</b><span class="mins">${t.minutes} min</span></div>
      <ol class="prose">${t.steps.map((s) => `<li>${s}</li>`).join("")}</ol>
      ${t.code ? codePair(t.code) : ""}
      ${t.code && t.code.file ? `<span class="label">In the repo: ${esc(t.code.file)}${t.code.alt && t.code.alt.file ? ` and ${esc(t.code.alt.file)}` : ""}</span>` : ""}
      ${t.expect ? `<details class="reveal"><summary>What you should see</summary><div class="expect"><div class="prose">${t.expect}</div></div></details>` : ""}</aside>`;
  }
  function pager(prev, next) {
    return `<nav class="pager">${prev ? `<button data-go="${prev.id}"><span class="label">← Previous</span><b>${esc(prev.title)}</b></button>` : "<span></span>"}
      ${next ? `<button class="nx" data-go="${next.id}"><span class="label">Next →</span><b>${esc(next.title)}</b><span class="label">${esc(T[next.track].title)}</span></button>` : "<span></span>"}</nav>`;
  }
  // the contents of the page mark the last block that starts above the reading line, under the top bar. The first block of
  // a group starts at the name of the group. At the end of the page the last block is marked, also when it is short.
  let tocMarks = [], tocFrame = 0;
  function watchToc() {
    tocMarks = $$(".toc [data-toc]").map((li) => ({ li, el: document.getElementById(li.dataset.toc) }));
    $$(".toc .toc-g").forEach((g) => { tocMarks.find((m) => m.li === $("li", g)).el = document.getElementById($("button", g).dataset.id); });
    tocSpy();
  }
  function tocSpy() {
    if (!tocFrame) tocFrame = requestAnimationFrame(() => {
      tocFrame = 0;
      const toc = $(".toc");
      if (!toc || !tocMarks.length) return;
      const line = $(".top").getBoundingClientRect().bottom + 64, end = scrollY > 0 && innerHeight + scrollY >= document.documentElement.scrollHeight - 4;
      const above = tocMarks.filter((m) => m.el.getBoundingClientRect().top <= line);
      const now = end ? tocMarks[tocMarks.length - 1] : above.pop() || tocMarks[0];
      if (now.li.classList.contains("on")) return;
      tocMarks.forEach((m) => { m.li.classList.toggle("on", m === now); $("button", m.li).setAttribute("aria-current", String(m === now)); });
      // when the contents are higher than the window, they follow the mark
      const box = toc.getBoundingClientRect(), r = now.li.getBoundingClientRect();
      if (r.top < box.top || r.bottom > box.bottom) toc.scrollTop += r.top - box.top - box.height / 2;
    });
  }
  // a side column shows its scroll bar only while it scrolls
  const barTimers = new WeakMap();
  document.addEventListener("scroll", (ev) => {
    const el = ev.target;
    if (el === document) return tocSpy();
    if (!el.matches(".side, .toc")) return;
    el.classList.add("is-scrolling"); clearTimeout(barTimers.get(el));
    barTimers.set(el, setTimeout(() => el.classList.remove("is-scrolling"), 900));
  }, { capture: true, passive: true });

  /* ---------------- quiz ---------------- */
  // key: lesson id, or "t:<track>" for a track quiz
  function mcqCard(q, key, qi, opt = {}) {
    const st = pageState.quiz[key] || (pageState.quiz[key] = {});
    const pick = st[qi];
    const answered = pick !== undefined;
    const src = q.from && L[q.from] ? `<span class="tag from">From: ${esc(L[q.from].title)}</span>` : "";
    const tags = src + (opt.lessonTag || "");
    return `<div class="qcard ${opt.num ? "numbered" : ""}" id="q-${esc(key)}-${qi}">
      <div class="qhead">${opt.num ? `<span class="qno" aria-label="Question ${qi + 1}">${qi + 1}</span>` : ""}<div class="q prose full">${q.q}${tags ? `<span class="qtags">${tags}</span>` : ""}</div></div>
      <div class="opts" role="radiogroup" aria-label="Answers">${q.options.map((o, k) => {
        const cls = answered ? (k === q.answer ? "right" : k === pick ? "wrong" : "fade") : "";
        const state = answered ? (k === q.answer ? (k === pick ? ", your answer, right" : ", the right answer") : k === pick ? ", your answer, wrong" : "") : "";
        return `<button class="opt ${cls}" role="radio" aria-checked="${k === pick}" data-act="answer" data-key="${esc(key)}" data-qi="${qi}" data-k="${k}" ${answered ? "disabled" : ""}><span class="ring" aria-hidden="true"></span><span class="ot">${o}<span class="sr">${state}</span></span></button>`;
      }).join("")}</div>
      ${answered ? `<div class="why"><b>${pick === q.answer ? (opt.warm ? "Good guess." : "Right.") : opt.warm ? "Not quite. The right answer is marked." : "Not this one. The right answer is marked."}</b> ${q.why}${opt.warm ? " Keep it in mind as you read." : ""}</div>` : ""}
    </div>`;
  }
  function quizBlock(qs, key, kind) {
    const st = pageState.quiz[key] || (pageState.quiz[key] = {});
    const retryKey = key + ":retry";
    const n = qs.length;
    const answered = qs.filter((_, i) => st[i] !== undefined).length;
    const right = qs.filter((q, i) => st[i] === q.answer).length;
    let h = `<div class="quiz">${qs.map((q, i) => mcqCard(q, key, i, { num: true })).join("")}`;
    if (answered === n) {
      const missed = qs.map((q, i) => (st[i] !== q.answer ? i : -1)).filter((i) => i >= 0);
      const need = Math.ceil(n * 0.8);
      h += `<div class="score"><div><span class="label">Score</span><div><b class="tnum">${right} / ${n}</b></div></div>
        <div class="note">${missed.length ? `Missed ${missed.length}. Try them once more below while the explanation is fresh.` : "All right. Clean."}${kind === "lesson" ? (right >= need ? " The lesson is marked done." : ` You need ${need} to mark the lesson done. Reread the sections behind the ones you missed, then retake it.`) : ""}</div>
        <button class="btn ghost sm" data-act="retake" data-key="${esc(key)}">Retake</button></div>`;
      if (missed.length) {
        const rs = pageState.quiz[retryKey] || (pageState.quiz[retryKey] = {});
        h += `<span class="label">Once more, the ones you missed</span>` + missed.map((i) => mcqCard(qs[i], retryKey, i, { num: true })).join("");
        void rs;
      }
    }
    return h + "</div>";
  }
  function onAnswer(key, qi, k) {
    const base = key.replace(/:retry$/, "");
    const st = pageState.quiz[key] || (pageState.quiz[key] = {});
    if (st[qi] !== undefined) return;
    st[qi] = k;
    if (key.startsWith("w:")) return render(true);
    if (key.endsWith(":retry")) return render(true);
    let qs, cardKey;
    if (key.startsWith("t:")) { qs = T[key.slice(2)].quiz; cardKey = key.slice(2); }
    else { qs = L[key].quiz; cardKey = key; }
    if (qs && qs.every((_, i) => st[i] !== undefined)) {
      const right = qs.filter((q, i) => st[i] === q.answer).length;
      if (key.startsWith("t:")) { S.tquiz[cardKey] = Math.max(S.tquiz[cardKey] || 0, right); }
      else {
        S.quiz[key] = Math.max(S.quiz[key] || 0, right);
        if (right >= Math.ceil(qs.length * 0.8) && !S.done[key]) { S.done[key] = new Date().toISOString(); logDay("l"); toast("Lesson done."); }
      }
    }
    save();
    void base;
    render(true);
  }

  /* ---------------- interleaving simulator ---------------- */
  const sims = {};
  function simFind(id) { const [lid, si] = [id.slice(0, id.lastIndexOf("-")), +id.slice(id.lastIndexOf("-") + 1)]; return L[lid] && L[lid].sections[si] && L[lid].sections[si].sim; }
  function simReset(id) {
    const def = simFind(id);
    sims[id] = { vars: Object.assign({}, def.vars), locks: Object.fromEntries((def.locks || []).map((k) => [k, null])), th: def.threads.map(() => ({ pc: 0, regs: {}, done: false })), log: [] };
    return sims[id];
  }
  function simBlocked(def, st, ti) {
    const t = st.th[ti]; if (t.done) return null;
    const s = def.threads[ti].steps[t.pc];
    return s.op === "lock" && st.locks[s.lock] !== null && st.locks[s.lock] !== ti ? s.lock : null;
  }
  function simStep(id, ti) {
    const def = simFind(id); const st = sims[id] || simReset(id); const t = st.th[ti];
    if (t.done || simBlocked(def, st, ti)) return;
    const s = def.threads[ti].steps[t.pc];
    let note = "";
    switch (s.op) {
      case "read": t.regs[s.reg] = st.vars[s.var]; note = `${s.reg} = ${t.regs[s.reg]}`; break;
      case "add": t.regs[s.reg] = (t.regs[s.reg] || 0) + s.n; note = `${s.reg} = ${t.regs[s.reg]}`; break;
      case "write": st.vars[s.var] = t.regs[s.reg]; note = `${s.var} = ${st.vars[s.var]}`; break;
      case "set": st.vars[s.var] = s.n; note = `${s.var} = ${s.n}`; break;
      case "lock": st.locks[s.lock] = ti; note = `holds ${s.lock}`; break;
      case "unlock": if (st.locks[s.lock] === ti) st.locks[s.lock] = null; note = `released ${s.lock}`; break;
      case "check": if (st.vars[s.var] !== s.eq) { note = `${s.var} is ${st.vars[s.var]}, skip`; t.pc = def.threads[ti].steps.length - 1; } else note = "true"; break;
      default: break;
    }
    st.log.push(`${def.threads[ti].name}: ${s.code}${note ? `  → ${note}` : ""}`);
    t.pc++; if (t.pc >= def.threads[ti].steps.length) t.done = true;
  }
  function simRender(el) {
    const id = el.dataset.sim; const def = simFind(id); if (!def) return;
    const st = sims[id] || simReset(id);
    const all = st.th.every((t) => t.done);
    const dead = !all && st.th.every((t, i) => t.done || simBlocked(def, st, i));
    const goalHit = def.goal && all && st.vars[def.goal.var] === def.goal.eq;
    let msg = "", cls = "";
    if (dead) { msg = "Deadlock. Every thread that is still running waits for a lock another thread holds. Nothing can move."; cls = "dead"; }
    else if (goalHit) { msg = def.goal.say; cls = "win"; }
    else if (all) { msg = `Finished with ${Object.entries(st.vars).map(([k, v]) => `${k} = ${v}`).join(", ")}.${def.goal ? " Reset and try another order." : ""}`; }
    else msg = def.intro;
    el.innerHTML = `<div class="simh"><span class="label">Interactive · you are the scheduler</span><b>${esc(def.title)}</b></div>
      <div class="state"><span>shared:</span>${Object.entries(st.vars).map(([k, v]) => `<span>${esc(k)} = <b>${esc(v)}</b></span>`).join("")}
        ${Object.entries(st.locks).map(([k, v]) => `<span>${esc(k)}: <b>${v === null ? "free" : esc(def.threads[v].name)}</b></span>`).join("")}</div>
      <div class="threads">${def.threads.map((t, ti) => {
        const ts = st.th[ti]; const blk = simBlocked(def, st, ti);
        return `<div class="th"><div class="tname"><span>${esc(t.name)}</span>
          <button class="btn sm ${ts.done ? "ghost" : ""}" data-act="sim-step" data-id="${id}" data-ti="${ti}" ${ts.done || blk ? "disabled" : ""}>${ts.done ? "done" : blk ? `waits for ${esc(blk)}` : "Run next line"}</button></div>
          <ol>${t.steps.map((s, k) => `<li class="${k < ts.pc ? "ran" : k === ts.pc && !ts.done ? "next" : ""}">${esc(s.code)}</li>`).join("")}</ol>
          <div class="regs">${Object.keys(ts.regs).length ? "local: " + Object.entries(ts.regs).map(([k, v]) => `${esc(k)} = ${esc(v)}`).join(", ") : ""}</div></div>`;
      }).join("")}</div>
      <div class="msg ${cls}"><span>${esc(msg)}</span><button class="btn ghost sm" data-act="sim-reset" data-id="${id}">Reset</button></div>
      ${st.log.length ? `<div class="log">${st.log.map(esc).join("<br>")}</div>` : ""}`;
  }

  /* ---------------- stepper: a mechanism, one frame at a time (format 1 lessons) ---------------- */
  const steps = {};
  function stepFind(id) { const k = id.lastIndexOf("-"); const lid = id.slice(0, k), si = +id.slice(k + 1); return L[lid] && L[lid].sections && L[lid].sections[si] && L[lid].sections[si].stepper; }
  function stepRender(el, focus) {
    const id = el.dataset.stepper; const def = stepFind(id); if (!def) return;
    const n = def.frames.length; const i = clamp(steps[id] || 0, 0, n - 1); const f = def.frames[i];
    el.innerHTML = `<div class="simh"><span class="label">Interactive · step through it</span><b>${esc(def.title)}</b></div>
      ${def.intro ? `<p class="stepintro">${def.intro}</p>` : ""}
      <div class="fig stepfig"><div class="svg">${f.svg}</div></div>
      <div class="stepsay" aria-live="polite"><span class="label">Step ${i + 1} of ${n}</span><div class="prose">${f.say}</div></div>
      <div class="stepnav"><button class="btn ghost sm" data-act="step" data-id="${id}" data-d="-1" ${i === 0 ? "disabled" : ""}>← Back</button>
        <span class="dots">${def.frames.map((_, k) => `<button class="${k === i ? "on" : k < i ? "seen" : ""}" data-act="step-to" data-id="${id}" data-k="${k}" aria-label="Go to step ${k + 1}"></button>`).join("")}</span>
        <button class="btn sm" data-act="step" data-id="${id}" data-d="1" ${i === n - 1 ? "disabled" : ""}>Next →</button></div>`;
    if (focus) { const b = el.querySelector(`[data-act="step"][data-d="${focus}"]:not([disabled])`) || el; b.focus({ preventScroll: true }); }
  }
  function stepMove(id, to, focus) {
    const el = $(`.stepper[data-stepper="${id}"]`); const def = stepFind(id); if (!el || !def) return;
    steps[id] = clamp(to, 0, def.frames.length - 1); stepRender(el, focus);
  }

  /* ---------------- track ---------------- */
  function trackPage(t) {
    const best = S.tquiz[t.id];
    return `<header class="lhead"><div class="lnav"><span class="lnav-t">${partOf[t.id] ? esc(partOf[t.id].title) : "Track"}</span></div>
      <h1>${esc(t.title)}</h1><p class="lmeta">${t.lessons.length} lessons · ${(t.labs || [t.lab]).map((m) => "labs/" + esc(m)).join(", ")}</p><p class="goal">${esc(t.short)}</p></header>
      ${t.intro ? `<div class="prose intro">${t.intro}</div>` : ""}
      <section class="block flush"><span class="label">Lessons</span><div class="plan-list">
        ${t.lessons.map((id) => { const l = L[id]; return `<div class="pr"><span class="d">${isDone(id) ? "✓" : l.n}</span><button data-go="${id}">${esc(l.title)}${vbadge(id)}${l.ready ? "" : ' <span class="label">being written</span>'}</button><span class="label">${S.quiz[id] != null ? `quiz ${S.quiz[id]}/5` : ""}</span></div>`; }).join("")}
      </div></section>
      ${t.cheatsheet ? `<section class="block"><span class="label">Cheat sheet</span><h2>The track on one page</h2><p class="note">${sheetTopics(t).length} topics. <button class="linkish" data-go="cheatsheets/${t.id}">Open the cheat sheet</button></p></section>` : ""}
      ${t.recap.length ? `<section class="block"><div class="recap"><span class="label">Remember from this track</span><ul class="prose">${t.recap.map((r) => `<li>${r}</li>`).join("")}</ul></div></section>` : ""}
      ${t.quiz.length ? `<section class="block"><span class="label">Track quiz · ${t.quiz.length} questions${best != null ? ` · best ${best}/${t.quiz.length}` : ""}</span><h2>Mix it all together</h2><p class="note">Take it when you finish the track, and again some days later.</p>${quizBlock(t.quiz, "t:" + t.id, "track")}</section>` : ""}`;
  }

  /* ---------------- plan ---------------- */
  function progressPage() {
    return `<header class="lhead"><div class="lnav"><span class="lnav-t">Progress</span></div><h1>Your progress</h1>
      <p class="goal">Your progress is saved in this browser. Nothing is late: you pick up at the next lesson.</p></header>
      <section class="kv">
        <div class="panel"><span class="label">Lessons done</span><div class="stat tnum">${doneCount()}<small>of ${ORDER.length}</small></div></div>
        <div class="panel"><span class="label">Studied</span><div class="stat tnum">${studiedLast7()}<small>of the last 7 days</small></div></div>
      </section>
      <section class="block"><span class="label">Move your progress</span><h2>Phone and laptop</h2>
        <p class="note">To move your progress, copy it here, then paste it on the other device and import. Importing merges: nothing you've done on either device is lost.</p>
        <textarea class="field" id="sync-box" rows="4" placeholder="Paste progress from another device here"></textarea>
        <div class="row"><button class="btn ghost sm" data-act="export">Copy my progress</button><button class="btn sm" data-act="import">Import pasted progress</button></div></section>`;
  }
  function importProgress(text) {
    let x; try { x = JSON.parse(text); } catch (e) { return toast("That isn't progress data. Copy it again from the other device."); }
    if (!x || typeof x !== "object" || !x.done) return toast("That isn't progress data. Copy it again from the other device.");
    mergeInto(x); save(); toast("Imported and merged."); render();
  }

  /* ---------------- reference pages ---------------- */
  // cheat sheets: a home with each sheet and its topics (#cheatsheets), and one page for each track (#cheatsheets/<track>,
  // and #cheatsheets/<track>/<topic> to open it at a topic), with its contents on the right as on a lesson page
  const SHEETS = C.tracks.filter((t) => t.cheatsheet);
  const sheetTopics = (t) => [...t.cheatsheet.matchAll(/<h2 id="([^"]+)">(.*?)<\/h2>/g)].map((m) => [m[1], m[2]]);
  function sheetsPage(cur) {
    const [, tid, at] = cur.split("/");
    if (tid && T[tid] && T[tid].cheatsheet) { if (at) pendingAnchor = at; return sheetPage(T[tid]); }
    const groups = (PARTS.length ? PARTS : [{ title: "", tracks: C.tracks.map((t) => t.id) }]).map((p) => ({ p, ts: p.tracks.map((id) => T[id]).filter((t) => t.cheatsheet) })).filter((x) => x.ts.length);
    const card = (t) => `<div class="cs-card"><button class="cs-title" data-go="cheatsheets/${t.id}"><span class="tn">${pad(t.idx)}</span><b>${esc(t.title)}</b></button>
      <ul>${sheetTopics(t).map(([id, h]) => `<li><button data-go="cheatsheets/${t.id}/${id}">${h}</button></li>`).join("")}</ul></div>`;
    return `<header class="lhead"><div class="lnav"><span class="lnav-t">Reference</span></div><h1>Cheat sheets</h1><p class="goal">One sheet for each track. Open a sheet, or go straight to one topic. Come back to these when you need the answer, not the lesson.</p></header>
      ${SHEETS.length ? groups.map(({ p, ts }) => `<section class="cs-part">${p.title ? `<h2 class="label">${esc(p.title)}</h2>` : ""}<div class="cs-grid">${ts.map(card).join("")}</div></section>`).join("") : `<div class="empty">Cheat sheets appear here as tracks are written.</div>`}`;
  }
  function sheetPage(t) {
    const i = SHEETS.indexOf(t), prev = SHEETS[i - 1], next = SHEETS[i + 1], tops = sheetTopics(t);
    const pg = (x, cls, lab) => x ? `<button class="${cls}" data-go="cheatsheets/${x.id}"><span class="label">${lab}</span><b>${esc(x.title)}</b></button>` : "<span></span>";
    return `<div class="lgrid ${S.tocHide ? "toc-off" : ""}"><article>
      <header class="lhead"><div class="lnav"><button class="lnav-t" data-go="cheatsheets">Cheat sheets</button></div><h1>${esc(t.title)}</h1>
        <p class="lmeta">${partOf[t.id] ? esc(partOf[t.id].title) + " · " : ""}${tops.length} topics · <button class="linkish" data-go="track-${t.id}">Open the track</button></p></header>
      <div class="prose full cs-body">${t.cheatsheet}</div>
      <nav class="pager">${pg(prev, "", "← Previous sheet")}${pg(next, "nx", "Next sheet →")}</nav></article>
      <button class="toc-open" data-act="toc-toggle" aria-label="Show the contents of this page" title="Show contents">${icon.toc}<span>Contents</span></button>
      <aside class="toc" aria-label="On this page"><div class="toc-h"><span class="label">On this page</span><button class="toc-x" data-act="toc-toggle" aria-label="Hide the contents and widen the page" title="Hide contents">${icon.collapse}</button></div>
        <ul>${tops.map(([id, h], k) => `<li data-toc="${id}"><button data-act="scroll" data-id="${id}"><span class="label">${pad(k + 1)}</span><span>${h}</span></button></li>`).join("")}</ul></aside></div>`;
  }
  function glossaryPage() {
    const all = [];
    for (const id of ORDER) if (L[id].ready) for (const t of L[id].terms) all.push({ t, id });
    all.sort((a, b) => a.t.term.replace(/<[^>]+>/g, "").localeCompare(b.t.term.replace(/<[^>]+>/g, ""), "en", { sensitivity: "base" }));
    const q = (pageState.gq || "").toLowerCase();
    const shown = all.filter((x) => !q || (x.t.term + " " + x.t.plain).replace(/<[^>]+>/g, "").toLowerCase().includes(q));
    return `<header class="lhead"><span class="label">Reference · ${all.length} terms</span><h1>Glossary</h1>
      <input class="field" id="gloss-filter" type="search" placeholder="Filter terms" aria-label="Filter terms" value="${esc(pageState.gq || "")}" style="max-width:420px"></header>
      <dl class="terms">${shown.map((x) => `<div><dt>${x.t.term}</dt><dd>${x.t.plain} <button class="tag go" data-go="${x.id}">${esc(L[x.id].title)}</button></dd></div>`).join("") || `<div class="mute">No term matches.</div>`}</dl>`;
  }
  function setupPage() {
    if (!S.seenSetup) { S.seenSetup = true; save(); }
    const repo = C.repo;
    const envs = C.envs || [], box = C.setup;   // the terminals: site/build.py, setup_boxes
    return `<header class="lhead"><span class="label">Before lesson one · about 30 minutes, once</span><h1>Set up the labs</h1>
      <p class="goal">Every lesson has steps you run and a lab you finish. You need three things on your laptop: JDK 25, Docker, and this repo. Everything is free and runs offline once the images are pulled.</p></header>
      <div class="prose setup">
        <section class="block flush"><h2>1. Install JDK 25</h2><p>JDK 25 is the current long-term-support release. The labs compile for Java 21, so any JDK from 21 up builds them. SDKMAN makes switching versions painless:</p>
          ${box.jdk}
          <p>On a Mac, <code>brew install openjdk@25 openjdk@21</code> works too. Gradle finds both through its toolchain support.</p></section>
        <section class="block"><h2>2. Install Docker</h2><p>Docker Desktop, OrbStack or Colima all work. Give the Docker VM at least 6 GB of memory: the Cassandra and Kafka cluster labs run three nodes at once. Check that it works:</p>
          ${box.docker}
          <p>Labs that talk to a real Postgres, Kafka, Redis or MongoDB start it for you with Testcontainers, so <code>./gradlew test</code> is all you run. The Try it steps use the Compose files below, which you start by hand.</p></section>
        <section class="block"><h2>3. Get the repo and prove it works</h2>
          ${box.repo}
          <p>The first run downloads Gradle, Kotlin and the libraries (a few minutes). <code>solutionTest</code> runs the tests against the reference answers, so everything should pass. That proves your setup works.</p></section>
        <section class="block"><h2>4. The lab box: a Linux shell on your Mac</h2><p>macOS is not Linux. <code>strace</code>, <code>ss</code>, <code>tc</code>, cgroups and <code>/proc</code> only exist on Linux, so the networking and operating systems lessons run their Try it steps inside a small Ubuntu container with the tools already installed:</p>
          ${box.labbox}
          <p>The repo's <code>labs</code> folder is mounted at <code>/labs</code> inside the box, so files you edit on the Mac show up there. Type <code>exit</code> to leave. The container is deleted, your files are not.</p></section>
        ${envs.length ? `<section class="block"><h2>5. Services for the Try it steps</h2><p>Start one when a lesson asks for it, and stop it when you are done. Each file lives in <code>labs/env</code>.</p>
          <div class="tablewrap"><table><thead><tr><th>Start it with</th><th>What you get</th><th>Used in</th></tr></thead><tbody>
          ${envs.map((e) => `<tr><td><code>${esc(e.start)}</code></td><td>${e.what}</td><td>${esc(e.tracks)}</td></tr>`).join("")}
          </tbody></table></div>
          ${box.down}</section>` : ""}
        <section class="block"><h2>${envs.length ? 6 : 5}. Open it in IntelliJ IDEA</h2><p>Open the <code>labs</code> folder (not the repo root) as a Gradle project. Each module is one toolchain, with the libraries and containers its labs need: ${[...new Set(C.tracks.flatMap((t) => t.labs || [t.lab]))].map((m) => `<code>${esc(m)}</code>`).join(", ")}. A lesson's lab lives in the module whose tools it uses, and each lesson page names it. Each module has four source folders:</p>
          <div class="tablewrap"><table><thead><tr><th>Folder</th><th>What it holds</th></tr></thead><tbody>
            <tr><td><code>src/main</code></td><td>The exercises. This is where you write code (or SQL).</td></tr>
            <tr><td><code>src/test</code></td><td>The tests that tell you when an exercise is done.</td></tr>
            <tr><td><code>src/demo</code></td><td>Small programs the Try it steps run. Edit them freely.</td></tr>
            <tr><td><code>src/solution</code></td><td>Reference answers. Same names, same packages. Peek last.</td></tr></tbody></table></div>
          <p>Lesson <code>${esc(ORDER[0])}</code> lives in package <code>sfz.${esc(C.tracks[0].id)}.l01</code> in every folder: the track id, then the lesson number. The same pattern holds for every lesson.</p></section>
        <section class="block"><h2>${envs.length ? 7 : 6}. The three commands you'll use</h2>
          ${box.test}
          ${box.demo}
          ${box.solution}
          <p>In IntelliJ you can also click the green arrow next to any test or <code>main</code>. For a Kotlin file <code>Foo.kt</code> with a top-level <code>main</code>, the class name is <code>FooKt</code>.</p></section>
        <section class="block"><h2>${envs.length ? 8 : 7}. How to use the labs</h2><p>Read the failing test first. It is the spec. Then write the code, run the tests, and repeat. A stuck test fails after 60 seconds instead of hanging. The first test that starts a container pulls its image, which can take a minute; after that it starts in seconds.</p></section>
        <div class="row"><button class="btn" data-go="${ORDER[0]}">Start lesson one</button></div>
      </div>`;
  }

  /* ---------------- focus timer: learn 20, practice 15 ---------------- */
  const PHASES = [["Learn", 20], ["Practice", 15]];
  const TOTAL = PHASES.reduce((a, b) => a + b[1], 0) * 60000;
  let tick;
  function elapsed() { const tm = S.timer; if (!tm) return 0; return Math.min(TOTAL, tm.acc + (tm.run ? Date.now() - tm.run : 0)); }
  /* a small floating pill you can drag anywhere; its place is remembered */
  function placeTimer(el, x, y) {
    const r = el.getBoundingClientRect(), m = 8;
    const nx = clamp(x, m, Math.max(m, innerWidth - r.width - m)), ny = clamp(y, m, Math.max(m, innerHeight - r.height - m));
    Object.assign(el.style, { left: nx + "px", top: ny + "px", right: "auto", bottom: "auto" });
    return [nx, ny];
  }
  function timerRender() {
    const slot = $("#timer-slot"); if (!slot) return;
    clearInterval(tick);
    if (!S.timer) { slot.innerHTML = ""; return; }
    if (!slot.querySelector(".timer")) {
      slot.innerHTML = `<div class="timer" role="timer" tabindex="0" aria-label="Focus timer. Drag, or use the arrow keys, to move it." title="Drag to move">
        <span class="grip" aria-hidden="true"></span>
        <span class="tph"><i class="dot"></i><span class="lbl"></span></span>
        <span class="big tnum"></span>
        <button class="ibtn tp" data-act="timer-pause"></button>
        <button class="ibtn" data-act="timer-stop" aria-label="Close the timer" title="Close">${icon.close}</button>
        <span class="tbar" style="grid-template-columns:${PHASES.map((p) => p[1] + "fr").join(" ")}">${PHASES.map(([n, m]) => `<i title="${n}, ${m} min"><b></b></i>`).join("")}</span></div>`;
    }
    const el = slot.querySelector(".timer");
    const draw = () => {
      const e = elapsed(); const left = Math.max(0, TOTAL - e);
      let acc = 0, cur = PHASES.length - 1;
      const fills = PHASES.map(([, m], i) => { const a0 = acc; acc += m * 60000; if (e >= a0 && e < acc) cur = i; return clamp((e - a0) / (m * 60000), 0, 1); });
      el.querySelector(".lbl").textContent = left ? PHASES[cur][0] : "Done";
      el.querySelector(".big").textContent = `${Math.floor(left / 60000)}:${pad(Math.floor((left % 60000) / 1000))}`;
      el.classList.toggle("paused", !!left && !S.timer.run);
      const pb = el.querySelector(".tp");
      pb.hidden = !left;
      pb.innerHTML = S.timer.run ? icon.pause : icon.play;
      pb.setAttribute("aria-label", S.timer.run ? "Pause the timer" : "Resume the timer"); pb.title = S.timer.run ? "Pause" : "Resume";
      el.querySelectorAll(".tbar b").forEach((b, i) => { b.style.width = Math.round(fills[i] * 100) + "%"; b.classList.toggle("cur", i === cur && !!left); });
      if (!left && S.timer.run) { S.timer.acc = TOTAL; S.timer.run = null; save(); }
    };
    draw();
    if (S.timerPos) placeTimer(el, S.timerPos.x, S.timerPos.y);
    if (S.timer.run) tick = setInterval(draw, 1000);
  }
  let tdrag = null;
  document.addEventListener("pointerdown", (ev) => {
    const t = ev.target.closest && ev.target.closest(".timer");
    if (!t || ev.target.closest("button") || ev.button > 0) return;
    const r = t.getBoundingClientRect();
    tdrag = { el: t, dx: ev.clientX - r.left, dy: ev.clientY - r.top, id: ev.pointerId };
    try { t.setPointerCapture(ev.pointerId); } catch (e) { /* not capturable */ }
    t.classList.add("dragging"); ev.preventDefault();
  });
  document.addEventListener("pointermove", (ev) => { if (tdrag && ev.pointerId === tdrag.id) placeTimer(tdrag.el, ev.clientX - tdrag.dx, ev.clientY - tdrag.dy); });
  const endTimerDrag = () => {
    if (!tdrag) return;
    tdrag.el.classList.remove("dragging");
    const r = tdrag.el.getBoundingClientRect(); S.timerPos = { x: Math.round(r.left), y: Math.round(r.top) }; save(); tdrag = null;
  };
  document.addEventListener("pointerup", endTimerDrag);
  document.addEventListener("pointercancel", endTimerDrag);
  document.addEventListener("keydown", (ev) => {
    const t = ev.target.classList && ev.target.classList.contains("timer") ? ev.target : null;
    if (!t || !["ArrowLeft", "ArrowRight", "ArrowUp", "ArrowDown", "Home"].includes(ev.key)) return;
    ev.preventDefault();
    if (ev.key === "Home") { S.timerPos = null; save(); Object.assign(t.style, { left: "", top: "", right: "", bottom: "" }); return; }
    const r = t.getBoundingClientRect(), step = ev.shiftKey ? 80 : 20;
    const [x, y] = placeTimer(t, r.left + (ev.key === "ArrowLeft" ? -step : ev.key === "ArrowRight" ? step : 0), r.top + (ev.key === "ArrowUp" ? -step : ev.key === "ArrowDown" ? step : 0));
    S.timerPos = { x, y }; save();
  });
  addEventListener("resize", () => { const t = $(".timer"); if (t && S.timerPos) placeTimer(t, S.timerPos.x, S.timerPos.y); });

  /* ---------------- events ---------------- */
  document.addEventListener("click", (ev) => {
    const g = ev.target.closest("[data-go]");
    if (g) {
      ev.preventDefault(); mobileOpen = false; go(g.dataset.go);
      // a link to a place on a page (the course map on the home page) scrolls to it after the page is drawn
      if (g.dataset.sub) requestAnimationFrame(() => { const el = document.getElementById(g.dataset.sub); if (el) el.scrollIntoView({ block: "start" }); });
      return;
    }
    const a = ev.target.closest("[data-act]");
    if (!a) return;
    const act = a.dataset.act, id = a.dataset.id;
    switch (act) {
      case "menu": mobileOpen = !mobileOpen; render(true); break;
      case "fold-side": S.navFold = true; save(); render(true); break;
      case "unfold-side": S.navFold = false; save(); render(true); break;
      case "close-menu": mobileOpen = false; render(true); break;
      case "style": ev.stopImmediatePropagation(); styleBtn.click(); break;   // the menu must not see this click as a click outside it
      case "toc-toggle": {
        S.tocHide = !S.tocHide; save();
        const g = $(".lgrid"); if (g) g.classList.toggle("toc-off", !!S.tocHide);
        const f = $(S.tocHide ? ".toc-open" : ".toc-x"); if (f) f.focus({ preventScroll: true });
        break;
      }
      case "expand-all": case "collapse-all": {
        const on = act === "expand-all";
        for (const t of C.tracks) S.open[t.id] = on;
        for (const p of PARTS) S.open["part-" + p.id] = on;
        save(); sidebar(route()); break;
      }
      case "mapview": { S.mapView = id; save(); const mv = a.closest(".mv"); mv.dataset.view = id; mv.querySelectorAll("[data-act=mapview]").forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.id === id))); break; }
      case "toggle-part": { const open = a.getAttribute("aria-expanded") === "true"; S.open["part-" + id] = !open; save(); sidebar(route()); break; }
      case "toggle-track": { const el = a.closest(".trk"); const open = a.getAttribute("aria-expanded") === "true"; S.open[id] = !open; save(); sidebar(route()); void el; break; }
      case "done": setDone(id, true); break;
      case "markdone": setDone(id, a.checked); break;
      case "undone": setDone(id, false); break;
      case "hint": pageState.hints[id] = (pageState.hints[id] || 0) + 1; render(true); break;
      case "lang": { const top = a.getBoundingClientRect().top; setCodePref(a.dataset.lang); scrollBy(0, a.getBoundingClientRect().top - top); break; }
      case "answer": onAnswer(a.dataset.key, +a.dataset.qi, +a.dataset.k); break;
      case "retake": delete pageState.quiz[a.dataset.key]; delete pageState.quiz[a.dataset.key + ":retry"]; render(true); break;
      case "scroll": { const el = document.getElementById(id); if (el) el.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }); break; }
      case "copy": copyText(a.dataset.text, a); break;
      case "copy-code": copyText(codeText(a.closest(".codebox")), a); break;
      case "zoom": { const fig = a.closest(".zoom"); zoomTo(fig, [...fig.querySelectorAll(".zstops button")].findIndex((b) => b.dataset.z === a.dataset.z)); break; }
      case "sim-step": simStep(id, +a.dataset.ti); simRender(a.closest(".sim")); break;
      case "sim-reset": simReset(id); simRender(a.closest(".sim")); break;
      case "step": stepMove(id, (steps[id] || 0) + +a.dataset.d, a.dataset.d); break;
      case "step-to": stepMove(id, +a.dataset.k); break;
      case "export": copyText(JSON.stringify(syncDoc()), null).then(() => toast("Progress copied. Paste it on the other device.")); break;
      case "import": importProgress($("#sync-box").value); break;
      case "pl-play": plShow(+a.dataset.i, 0, true); break;
      case "pl-step": { const n = plNext(+a.dataset.step); if (n >= 0) plShow(n, 0, true); break; }
      case "pl-kind": if (kindOf(PL[plI]) === a.dataset.kind) plKind(a.dataset.kind); else plShow(plStart(a.dataset.kind), 0, false); break;
      case "pl-folds": $$(`.pl-list[data-kind="${plShown}"] details`, plEl).forEach((d) => { d.open = a.dataset.open === "1"; }); break;
      case "timer": if (!S.timer) S.timer = { acc: 0, run: Date.now() }; save(); timerRender(); break;
      case "timer-pause": if (S.timer.run) { S.timer.acc += Date.now() - S.timer.run; S.timer.run = null; } else S.timer.run = Date.now(); save(); timerRender(); break;
      case "timer-stop": S.timer = null; save(); timerRender(); break;
      default: break;
    }
  });
  document.addEventListener("change", (ev) => {
    const vset = ev.target.dataset && ev.target.dataset.vset;
    if (vset) {
      S[vset] = ev.target.value; save();
      if (vset === "vver") {
        if (!plEl) { render(true); return; }
        plShow(plI, 0, !$("video", plEl).paused); $('[data-vset="vver"]', plEl).focus(); return;
      }
      $$(`select[data-vset="${vset}"]`).forEach((el) => { if ([...el.options].some((o) => o.value === S[vset])) el.value = S[vset]; });
      liveVids.forEach((w) => w.apply());
      return;
    }
  });
  let explainTimer;
  document.addEventListener("input", (ev) => {
    const t = ev.target;
    if (t.dataset && t.dataset.explain) { S.explain[t.dataset.explain] = t.value; clearTimeout(explainTimer); explainTimer = setTimeout(save, 400); }
    if (t.id === "lesson-filter") { filterText = t.value; sidebar(route()); const f = $("#lesson-filter"); f.focus(); f.setSelectionRange(f.value.length, f.value.length); }
    if (t.id === "gloss-filter") { pageState.gq = t.value; $("#page").innerHTML = glossaryPage(); const f = $("#gloss-filter"); f.focus(); f.setSelectionRange(f.value.length, f.value.length); }
  });
  addEventListener("keydown", (ev) => {
    if (ev.key === "Escape" && mobileOpen) { mobileOpen = false; render(true); }
    // ← and → move a stepper that has the focus
    const stp = ev.target.closest && ev.target.closest(".stepper[data-stepper]");
    if (stp && (ev.key === "ArrowRight" || ev.key === "ArrowLeft")) { ev.preventDefault(); const d = ev.key === "ArrowRight" ? 1 : -1; stepMove(stp.dataset.stepper, (steps[stp.dataset.stepper] || 0) + d, String(d)); }
  });
  let wasDesk = isDesk();
  addEventListener("resize", () => { if (isDesk() !== wasDesk) { wasDesk = isDesk(); render(true); } });
  // The Style menu hangs from a button that the page does not draw again; the button in the top bar clicks it.
  const styleHost = document.createElement("div"), styleBtn = document.createElement("button");
  styleHost.id = "style-host"; styleBtn.type = "button"; styleBtn.setAttribute("aria-label", "Style"); styleBtn.tabIndex = -1;
  styleHost.appendChild(styleBtn); document.body.appendChild(styleHost);
  if (window.OriginStyle) OriginStyle.init({ button: styleBtn, bar: false });
  // The Audio and video block of the Style card, above its Reset button: the video style, the score and the score level.
  function avGroup() {
    const card = document.getElementById("o-style"); if (!card) return;
    let box = document.getElementById("o-av");
    if (!box) { box = document.createElement("section"); box.id = "o-av"; box.className = "o-style__sec"; card.appendChild(box); }
    const seg = (key, label, opts, cur) => `<div class="o-style__row o-style__row--seg"><span>${label}</span><div class="o-style__seg" role="group" aria-label="Video ${label.toLowerCase()}">${opts.map(([k, w]) => `<button type="button" data-av="${key}" data-v="${k}" aria-pressed="${cur === k}">${w}</button>`).join("")}</div></div>`;
    const off = !scoreOn(), d = sdb();
    box.innerHTML = `<h3>Video</h3>${seg("vstyle", "Style", [["iso", "House 3D"], ["manim", "Manim"]], vstyle())}${seg("vscore", "Score", [["on", "On"], ["off", "Off"]], off ? "off" : "on")}
      <label class="o-style__row${off ? " is-off" : ""}"><span>Level</span><input type="range" data-avlvl min="${SDB.min}" max="${SDB.max}" step="1" value="${d}" aria-label="Background score level" aria-valuetext="${sdbName(d)}"${off ? " disabled" : ""}><output>${sdbName(d)}</output></label>
      <p class="o-style__note">House 3D is the story video of a lesson; Manim, the short videos of its parts. The background score plays with House 3D.</p>`;
  }
  avGroup();
  document.addEventListener("click", (ev) => {
    const b = ev.target.closest && ev.target.closest("[data-av]"); if (!b) return;
    const k = b.dataset.av; S[k] = b.dataset.v; save(); avGroup();
    if (k === "vstyle") { plShown = vstyle() === "manim" ? "lesson" : "concept"; render(true); } else liveVids.forEach((w) => w.apply());
  });
  document.addEventListener("input", (ev) => {
    const r = ev.target; if (!r.matches || !r.matches("[data-avlvl]")) return;
    S.vsdb = Number(r.value); const n = sdbName(sdb()); r.nextElementSibling.textContent = n; r.setAttribute("aria-valuetext", n); save();
  });
  document.documentElement.setAttribute("data-pair", S.code || "both");
  render();
  setTimeout(() => { const nx = nextUp(); if (nx && L[nx].remote && !L[nx].sections) loadLesson(L[nx]); }, 1200);
})();
