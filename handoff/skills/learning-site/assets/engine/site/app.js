/* JVM Workbench: a single-page course reader. No framework, no build step for the script.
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
  const trackTag = (t) => (partOf[t.id] ? `Part ${partOf[t.id].idx} · ` : "") + `Track ${pad(t.idx)}`;
  const ORDER = C.order;
  const PL = [...(C.concepts || []), ...(C.videos || [])];   // the concept videos, then every short video, each in course order, for the Video playlist page
  const $ = (s, r = document) => r.querySelector(s);
  const $$ = (s, r = document) => Array.from(r.querySelectorAll(s));
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const pad = (n) => String(n).padStart(2, "0");

  /* ---------------- storage ---------------- */
  const KEY = JSON.parse(document.getElementById("course").textContent).key;
  const blank = () => ({ v: 1, theme: null, code: "both", done: {}, undone: {}, paceAt: "", quiz: {}, tquiz: {}, explain: {}, days: {}, pace: 5, open: {}, timer: null, seenSetup: false, vseen: {}, vlast: null, vstyle: "iso", score: "on", sdb: 0 });
  let S = blank();
  try { S = Object.assign(blank(), JSON.parse(localStorage.getItem(KEY) || "{}")); } catch (e) { /* private window or blocked storage */ }
  const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { /* storage unavailable */ } };

  /* ---------------- moving progress between devices ----------------
     Progress lives in this browser. The Plan page copies it out as text and imports it on another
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
  function logDay(kind, k = 1) {
    const d = ymdOf(today());
    const e = S.days[d] || { l: 0, r: 0 };
    e[kind] = (e[kind] || 0) + k;
    S.days[d] = e;
  }

  const clamp = (x, a, b) => Math.min(b, Math.max(a, x));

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
  // the plan is counted in course weeks and days, never calendar dates: lesson k sits at
  // week floor(k / pace) + 1, day k % pace + 1, where pace is the study days per week
  const pace = () => S.pace || 5;
  const wd = (id) => { const k = ORDER.indexOf(id); return { w: Math.floor(k / pace()) + 1, d: (k % pace()) + 1 }; };
  const wdLabel = (id) => { const x = wd(id); if (!C.weeks) return `Lesson ${ORDER.indexOf(id) + 1} of ${ORDER.length}`; return `Week ${x.w} · Day ${x.d}`; };
  const wdShort = (id) => { const x = wd(id); return `W${x.w} · D${x.d}`; };
  const totalWeeks = () => Math.ceil(ORDER.length / pace());
  function studiedLast7() {
    let n = 0; for (let d = today() - 6; d <= today(); d++) { const e = S.days[ymdOf(d)]; if (e && (e.l || e.r)) n++; }
    return n;
  }
  const cellState = (id) => (S.done[id] ? "done" : id === nextUp() ? "here" : "");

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
  // the copy button is an icon: two sheets, and a check mark for a moment after a click
  const copyIcon = '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><g class="a"><rect x="5.5" y="5.5" width="8" height="8" rx="1.8"/><path d="M3.5 10.5 H3.3 A0.8 0.8 0 0 1 2.5 9.7 V3.3 A0.8 0.8 0 0 1 3.3 2.5 H9.7 A0.8 0.8 0 0 1 10.5 3.3 V3.5"/></g><path class="b" d="M3.5 8.5 L6.5 11.5 L12.5 4.5"/></svg>';
  const icon = {
    lplay: '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l10.5-6.5z" fill="currentColor"/></svg>',
    lpause: '<svg width="18" height="18" viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5.5v13M15 5.5v13" fill="none" stroke="currentColor" stroke-width="2.8" stroke-linecap="round"/></svg>',
    road: '<svg width="16" height="16" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" aria-hidden="true"><path d="M8 1.5v13"/><rect x="5.6" y="3" width="4.8" height="3" rx="1" fill="currentColor" stroke="none"/><rect x="5.6" y="10" width="4.8" height="3" rx="1" fill="currentColor" stroke="none"/><path d="M1.5 4.5h2.6M11.9 4.5h2.6M1.5 11.5h2.6M11.9 11.5h2.6"/></svg>',
    map: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M7 3.5 2.5 5.3v11.2L7 14.7l6 1.8 4.5-1.8V3.5L13 5.3z"/><path d="M7 3.5v11.2M13 5.3v11.2"/></svg>',
    films: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="4" width="15" height="12" rx="2.5"/><path d="M8.6 7.4v5.2l4.2-2.6z" fill="currentColor" stroke="none"/></svg>',
    cube: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 2.6 16.8 6.4v7.2L10 17.4 3.2 13.6V6.4z"/><path d="M3.2 6.4 10 10.2l6.8-3.8M10 10.2v7.2"/></svg>',
    sheet: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="3.5" width="14" height="13" rx="2"/><path d="M3 8h14M9 8v8.5"/></svg>',
    book: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 4.2c0-.9.7-1.7 1.7-1.7H16v12H5.7c-.9 0-1.7.8-1.7 1.7z"/><path d="M4 16.2c0 .9.7 1.3 1.7 1.3H16"/><path d="M8 6.5h4.5"/></svg>',
    term: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="2.5" y="3.5" width="15" height="13" rx="2.2"/><path d="m6 8 2.6 2.2L6 12.4M10.6 12.6H14"/></svg>',
    info: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="10" cy="10" r="7.5"/><path d="M10 9v4.8"/><circle cx="10" cy="6.4" r=".6" fill="currentColor"/></svg>',
    chart: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3.5 16.5h13"/><path d="M6 13.5V9.5M10 13.5V5.5M14 13.5v-6"/></svg>',
    look: '<svg width="17" height="17" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" aria-hidden="true"><path d="M3 6h7M14.5 6H17M3 14h2.5M10 14h7"/><circle cx="12.3" cy="6" r="2.2"/><circle cx="7.7" cy="14" r="2.2"/></svg>',
    close: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5l10 10M15 5L5 15" stroke="currentColor" stroke-width="1.7" stroke-linecap="round"/></svg>',
    pause: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4.5v11M13 4.5v11" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    play: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M6.5 4.2v11.6L16 10z" fill="currentColor"/></svg>',
    toc: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M3.5 5h13M3.5 10h13M3.5 15h8" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    collapse: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M8 5l5 5-5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    search: '<svg width="17" height="17" viewBox="0 0 20 20" aria-hidden="true"><circle cx="8.5" cy="8.5" r="5.5" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M12.6 12.6 17 17" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    video: '<svg width="14" height="14" viewBox="0 0 20 20" aria-hidden="true"><rect x="1.5" y="4.5" width="12" height="11" rx="2.2" fill="none" stroke="currentColor" stroke-width="1.6"/><path d="M13.5 8.6 18.5 6v8l-5-2.6z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round"/></svg>',
    prev: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 4.5v11M15 5l-6.5 5 6.5 5" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    next: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M15 4.5v11M5 5l6.5 5L5 15" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    lesson: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M5 2.8h7l3.5 3.5v11H5zM8 9.5h4.5M8 12.8h4.5" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    check: '<svg width="15" height="15" viewBox="0 0 20 20" aria-hidden="true"><path d="M4.8 10.6 8.4 14.2 15.2 6.4" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    unfold: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 12.5l4 4 4-4M6 7.5l4-4 4 4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    fold: '<svg width="16" height="16" viewBox="0 0 20 20" aria-hidden="true"><path d="M6 16.5l4-4 4 4M6 3.5l4 4 4-4" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    lessons: '<svg width="18" height="18" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M10 5.6C8.4 4.4 5.9 3.9 2.8 4.1v11.2c3.1-.2 5.6.3 7.2 1.5 1.6-1.2 4.1-1.7 7.2-1.5V4.1c-3.1-.2-5.6.3-7.2 1.5z"/><path d="M10 5.6v11.2"/></svg>',
    sfold: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M11 6l-6 6 6 6M19 6l-6 6 6 6"/></svg>',
    sunfold: '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>',
    menu: '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true"><path d="M3 5h14M3 10h14M3 15h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>',
    sun: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="3.6" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 1.8v2.2M10 16v2.2M1.8 10H4M16 10h2.2M4.2 4.2l1.6 1.6M14.2 14.2l1.6 1.6M4.2 15.8l1.6-1.6M14.2 5.8l1.6-1.6" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
    moon: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><path d="M16.5 12.4A7 7 0 0 1 7.6 3.5a7 7 0 1 0 8.9 8.9z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round"/></svg>',
    timer: '<svg width="18" height="18" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M10 7.5V11l2.4 1.6M8 2.2h4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/></svg>',
  };
  // the mark is the plan in miniature: a week done, one lesson more, and the saffron dot that is next
  const brandMark = '<svg width="20" height="20" viewBox="0 0 20 20" aria-hidden="true">' + [0, 1, 2].map((c) => [0, 1, 2].map((r) => `<circle cx="${4 + c * 6}" cy="${4 + r * 6}" r="${c === 1 && r === 1 ? 2.3 : 1.9}" fill="${c === 0 || (c === 1 && r === 0) ? "var(--ink)" : c === 1 && r === 1 ? "var(--accent)" : "var(--mark-off)"}"/>`).join("")).join("") + "</svg>";
  const vbadge = (id) => (L[id] && L[id].vid ? `<span class="vbadge" title="${L[id].vid === 1 ? "Has a video" : `Has ${L[id].vid} videos`}" aria-label="has a video">${icon.video}</span>` : "");
  const cells = (ids, big) => `<span class="draft" aria-hidden="true">${ids.map((id) => `<i class="cell${big ? " lg" : ""} ${cellState(id)}"></i>`).join("")}</span>`;
  // the editor of IntelliJ IDEA in the theme Islands: build.py (isle) makes the same markup for the code in the text
  const TABS = { yaml: "YAML", html: "HTML", dockerfile: "Dockerfile", docker: "Dockerfile", json: "JSON", hcl: "Terraform", terraform: "Terraform", python: "Python", ini: "INI", toml: "TOML", bash: "Script", go: "Go", groovy: "Groovy", sql: "SQL", xml: "XML", css: "CSS", javascript: "JavaScript", promql: "PromQL", java: "Java", kotlin: "Kotlin", text: "Text" };
  const copyBtn = `<button class="copy" data-act="copy-code" aria-label="Copy code" title="Copy">${copyIcon}</button>`;
  const isle = (lang, code, name, below) => `<div class="codebox isle" data-lang="${esc(lang || "text")}"><div class="bar"><span class="nm">${esc(name || TABS[lang] || lang || "Text")}</span>${copyBtn}</div><pre><span class="ln" aria-hidden="true">${code.replace(/\n$/, "").split("\n").map((x, i) => i + 1).join("\n")}</span><code>${code}</code></pre>${below || ""}</div>`;
  const runBar = (c) => (c.run ? `<div class="run"><span class="ps1"></span><code>${esc(c.run)}</code><button class="copy" data-act="copy" data-text="${esc(c.run)}" aria-label="Copy command" title="Copy">${copyIcon}</button></div>` : "");
  function codeBox(c, title) {
    if (!c) return "";
    if (c.lang === "md") return `<div class="prose">${c.html}</div>`;
    if (!/class="tl/.test(c.html)) return isle(c.lang, c.html, (c.file || "").split("/").pop() || title || c.title, runBar(c));
    return `<div class="codebox"><div class="bar"><span class="nm">${esc(title || c.title || c.lang)}</span><span class="label">zsh</span>${copyBtn}</div>
      <pre><code>${c.html}</code></pre>${runBar(c)}</div>`;
  }

  // Java and Kotlin versions of one sample; html[data-pair] decides which shows
  const LANGS = { java: "Java", kotlin: "Kotlin" };
  const pairBar = () => `<div class="pairbar" role="group" aria-label="Code language">${[["java", "Java"], ["kotlin", "Kotlin"], ["both", "Both"]].map(([k, v]) => `<button data-act="lang" data-lang="${k}">${v}</button>`).join("")}</div>`;
  function codePair(c, title, side) {
    if (!c) return "";
    if (!c.alt || !LANGS[c.lang] || !LANGS[c.alt.lang]) return codeBox(c, title);
    const items = [c, c.alt].sort((a) => (a.lang === "java" ? -1 : 1));
    return `<div class="pair${side ? " cols2" : ""}">${pairBar()}${items.map((x) => `<div class="pi" data-lang="${x.lang}">${codeBox(x, x === c ? title || x.title : x.title || LANGS[x.lang])}</div>`).join("")}</div>`;
  }
  function prePair(a, b) {
    if (!b || !b.html || !LANGS[a.lang] || !LANGS[b.lang]) return !a.html ? "" : /class="tl/.test(a.html) || !a.lang || a.lang === "text" ? `<pre class="code"><code>${a.html}</code></pre>` : isle(a.lang, a.html);
    const items = [a, b].sort((x) => (x.lang === "java" ? -1 : 1));
    return `<div class="pair">${pairBar()}${items.map((x) => `<div class="pi" data-lang="${x.lang}">${isle(x.lang, x.html)}</div>`).join("")}</div>`;
  }
  const setCodePref = (v) => { S.code = v; document.documentElement.setAttribute("data-pair", v); save(); };

  /* ---------------- frame ---------------- */
  const app = $("#app");
  let mobileOpen = false, deskOpen = !S.navOff;
  // the Style menu (site/origin-style.js) owns the theme, the accent, the paper and the fonts
  // The pages of the top bar, as icons: [route, label (the hover text), icon, the short word on a phone, the place on the page]
  const PAGES = () => [[ORDER[0], "Lessons: start with lesson 1", "lessons", "Lessons"], ["home", "Course map", "map", "Map", "map"], ["plan", "Plan and progress", "chart", "Plan"],
    ...(PL.length ? [["videos", "Video playlist", "films", "Videos"]] : []), ["sheets", "Cheat sheets", "sheet", "Sheets"],
    ["glossary", "Glossary", "book", "Glossary"], ...(C.setup ? [["setup", "Set up the labs", "term", "Set up"]] : []),
    ...((C.about || []).length ? [["home", "About this course", "info", "About", "about"]] : [])];
  // the brand: its last word (or course.json "brandMark") on a highlighter swipe of the accent, as on the hero title
  const brandHtml = () => { const b = C.brand || "", k = C.brandMark && b.endsWith(C.brandMark) ? C.brandMark : (b.match(/\S+$/) || [""])[0];
    const head = b.slice(0, b.length - k.length); return k && head.trim() ? `${esc(head)}<i>${esc(k)}</i>` : esc(b); };
  function frame() {
    const here = route().split("/")[0];
    // the landing page has no course list; on the other pages the list hides with the button in its head and comes back
    // with the "Course" tab at the left edge (wide) or the "Course contents" row over the page (phone)
    const noSide = here === "home", shut = isDesk() ? !deskOpen : !mobileOpen;
    app.innerHTML = `
    <header class="top">
      <button class="brand" data-go="home" aria-label="${esc(C.brand)} home">${brandMark}<b>${brandHtml()}</b></button>
      <span class="spacer"></span>
      ${L[route()] ? `<span class="lesson-at tnum" aria-label="Lesson ${ORDER.indexOf(route()) + 1} of ${ORDER.length}">Lesson ${ORDER.indexOf(route()) + 1} of ${ORDER.length}</span>` : ""}
      <nav class="topnav" aria-label="Pages">${PAGES().map(([go, label, ic, short, sub]) => `<button data-go="${go}"${sub ? ` data-sub="${sub}"` : ""} class="tip${(go === ORDER[0] ? !!L[here] : here === go && !(sub && go === "home")) ? " on" : ""}" aria-label="${label}" data-tip="${label}">${icon[ic]}<span class="tn-l">${short}</span></button>`).join("")}</nav>
      <button class="iconbtn tip" data-act="search" aria-label="Search" data-tip="Search (/)" aria-controls="gsearch-box" aria-expanded="false">${icon.search}</button>
      <div class="gsearch" id="gsearch-box"><span class="gs-ic">${icon.search}</span>
        <input id="gsearch" type="search" autocomplete="off" spellcheck="false" placeholder="Search everything" aria-label="Search lessons, labs, quizzes, cheat sheets and terms" aria-controls="gres" aria-expanded="false">
        <kbd class="gs-k hide-sm">/</kbd><div class="gres" id="gres" role="listbox" hidden></div></div>
      <button class="iconbtn tip" data-act="timer" aria-label="Focus timer" data-tip="Focus timer">${icon.timer}</button>
      <button class="iconbtn tip tip-end" data-act="style" aria-label="Style" data-tip="Style" aria-haspopup="dialog">${icon.look}</button>
    </header>
    ${noSide ? "" : `<div class="scrim ${mobileOpen ? "on" : ""}" data-act="close-menu"></div>
    <nav class="side ${shut ? "closed" : ""}" aria-label="Course contents" id="side"></nav>
    ${isDesk() && !deskOpen ? `<button class="side-rail" data-act="menu" aria-label="Show the course list" aria-expanded="false" aria-controls="side"><span>Course</span></button>` : ""}`}
    <main class="main${noSide ? " no-side" : isDesk() && !deskOpen ? " wide" : ""}" id="main">${noSide ? "" : `<button class="side-row" data-act="menu" aria-expanded="${mobileOpen}" aria-controls="side"><span>Course contents</span>${icon.sunfold}</button>`}<div class="wrap" id="page"></div></main>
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
  /* A video can have three versions: the story video (a concept video), Spotlight (flat frames, one calm highlight on the
     object the voice names) and the earlier Manim one. The Style menu (Audio and video) chooses Iso 3D or Manim for every
     video. Iso 3D plays the story or the Spotlight version; Manim plays the Manim version, the backup that each short video
     keeps. A video with one version plays it. */
  const versOf = (v) => ["story", "spot", "manim"].filter((k) => (k === "manim" ? !v.only : v.only === k || v[k]));
  const verOf = (v) => { const vs = versOf(v); return S.vstyle === "manim" && vs.includes("manim") ? "manim" : vs.find((k) => k !== "manim") || vs[0]; };
  const hasManim = (l) => (l.sections || []).some((x) => x.video && versOf(x.video).includes("manim"));
  const verData = (v0, ver) => (ver === "manim" || ver === v0.only ? v0 : Object.assign({ voices: {} }, v0[ver]));
  const videoFig = (v0) => {
    const v = verData(v0, verOf(v0));
    const vs = vidVoices(v.voices), cur = pickVoice(v.voices), rate = S.vrate || "1";
    const sel = (key, label, opts) => `<label class="vpick"><span>${label}</span><select class="field" data-vset="${key}" aria-label="${label} for all videos">${opts}</select></label>`;
    return `<figure class="vid" data-slug="${esc(v0.slug)}" data-voices="${esc(JSON.stringify(v.voices || {}))}" data-score="${esc(v.score || "")}">
      <video controls preload="none" playsinline poster="${v.poster}">
      <source src="${v.src}" type="video/mp4">${v.vtt ? `<track kind="captions" srclang="en" label="English" src="${v.vtt}">` : ""}</video>
      <figcaption><b>WATCH · ${mmss(v.secs)}</b><span class="vt">${v.title}</span><span class="vpicks">
        ${vs.length > 1 ? sel("narrator", "Voice", vs.map((k) => `<option value="${k}"${k === cur ? " selected" : ""}>${VOICE_LABEL[k]}</option>`).join("")) : ""}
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
  /* The background score of a story video: a track of its own (site/storyscore.py), played in step with the video.
     It dips about 9 dB under each spoken line (the caption cues give the times; lines less than 1.6 s apart share one
     dip, so the score does not pump), and the reader sets its level from 12 dB softer to 12 dB louder (S.sdb). */
  const SDUCK = 0.35, SBRIDGE = 1.6, SDB = [-12, 12];
  function playScore(video, src) {
    const a = new Audio(); a.preload = "auto"; a.crossOrigin = "anonymous"; a.src = src;
    let g = null, lv = null;
    try {
      AC = AC || new (window.AudioContext || window.webkitAudioContext)();
      const n = AC.createMediaElementSource(a); lv = AC.createGain(); g = AC.createGain();
      n.connect(g); g.connect(lv); lv.connect(AC.destination);
    } catch (e) { g = null; }
    const level = () => { const k = Math.pow(10, (+S.sdb || 0) / 20); if (lv) lv.gain.value = k; else a.volume = Math.min(1, k); };
    const dips = () => {   // the spoken spans, joined across short gaps
      const tr = [...video.textTracks].find((x) => x.cues && x.cues.length); if (!tr) return [];
      const out = [];
      [...tr.cues].forEach((c) => { const l = out[out.length - 1]; if (l && c.startTime - l[1] < SBRIDGE) l[1] = Math.max(l[1], c.endTime); else out.push([c.startTime, c.endTime]); });
      return out;
    };
    let D = null;
    const duck = () => {
      if (!D || !D.length) D = dips();
      const t = video.currentTime, on = D.some(([s, e]) => t >= s - 0.25 && t <= e + 0.2), k = on ? SDUCK : 1;
      if (g) g.gain.setTargetAtTime(k, AC.currentTime, on ? 0.08 : 0.35); else a.volume = Math.min(1, Math.pow(10, (+S.sdb || 0) / 20)) * k;
    };
    const sync = (force) => { if (force || Math.abs(a.currentTime - video.currentTime) > 0.3) { try { a.currentTime = video.currentTime; } catch (e) { /* not ready */ } } };
    const vol = () => { a.muted = video.muted; if (lv) lv.gain.value = video.muted ? 0 : Math.pow(10, (+S.sdb || 0) / 20) * video.volume; };
    const play = () => { if (AC && AC.resume) AC.resume().catch(() => {}); level(); vol(); a.playbackRate = video.playbackRate; sync(true); duck(); a.play().catch(() => {}); };
    const pause = () => a.pause();
    const ev = [["play", play], ["pause", pause], ["ended", pause], ["waiting", pause], ["seeked", () => { sync(true); duck(); }],
      ["timeupdate", () => { if (!video.paused) { sync(); duck(); } }], ["ratechange", () => { a.playbackRate = video.playbackRate; }],
      ["volumechange", vol], ["playing", () => { sync(true); a.play().catch(() => {}); }]];
    ev.forEach(([k, f]) => video.addEventListener(k, f));
    if (!video.paused) play();
    const stop = () => { ev.forEach(([k, f]) => video.removeEventListener(k, f)); a.pause(); a.removeAttribute("src"); a.load(); };
    stop.level = () => { level(); vol(); };
    return stop;
  }
  let liveVids = [];
  function wireVideo(fig) {
    const video = fig.querySelector("video");
    const setRate = () => { const r = parseFloat(S.vrate) || 1; video.defaultPlaybackRate = r; video.playbackRate = r; video.preservesPitch = true; };
    video.addEventListener("loadedmetadata", setRate);
    ["timeupdate", "pause", "ended"].forEach((k) => video.addEventListener(k, () => seenVideo(fig)));
    let stop = null, scoreStop = null;
    const apply = () => {
      if (stop) stop(); stop = null;
      if (scoreStop) scoreStop(); scoreStop = fig.dataset.score && S.score !== "off" ? playScore(video, fig.dataset.score) : null;
      setRate();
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
      stop = () => { ev.forEach(([k, f]) => video.removeEventListener(k, f)); a.pause(); a.src = ""; };
    };
    apply();
    return { apply, stop: () => { if (stop) stop(); if (scoreStop) scoreStop(); scoreStop = null; video.pause(); }, level: () => scoreStop && scoreStop.level() };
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
    if (!$("#side")) return;
    let h = `<div class="navsec"><div class="side-head"><span class="label">Tracks · ${doneCount()} of ${ORDER.length} lessons done</span><button class="iconbtn side-fold" data-act="menu" aria-label="Hide the course list" aria-expanded="true" aria-controls="side" title="Hide">${icon.sfold}</button></div>
    <input class="field filter" id="lesson-filter" type="search" placeholder="Find a lesson" aria-label="Find a lesson" value="${esc(filterText)}"></div>`;
    const hereTrack = curTrack || nxTrack;
    const partOpen = (p) => filterText ? true : S.open["part-" + p.id] ?? p.tracks.includes(hereTrack);
    for (const t of C.tracks) {
      const part = partOf[t.id];
      const hits = (tid) => T[tid].lessons.some((id) => L[id].title.toLowerCase().includes(filterText.toLowerCase()));
      if (part && part.tracks[0] === t.id && (!filterText || part.tracks.some(hits))) {
        const ids = part.tracks.flatMap((tid) => T[tid].lessons);
        const pOpen = partOpen(part);
        h += `<button class="partsec" data-act="toggle-part" data-id="${part.id}" aria-expanded="${pOpen}">
          <span class="label">Part ${part.idx} · ${ids.filter(isDone).length} of ${ids.length}</span><i class="chev" aria-hidden="true"></i><b>${esc(part.title)}</b></button>`;
      }
      if (part && !partOpen(part)) continue;
      const open = filterText ? true : S.open[t.id] ?? (t.id === curTrack || (!curTrack && t.id === nxTrack));
      const shown = t.lessons.filter((id) => !filterText || L[id].title.toLowerCase().includes(filterText.toLowerCase()));
      if (filterText && !shown.length) continue;
      h += `<div class="trk"><button data-act="toggle-track" data-id="${t.id}" aria-expanded="${open}">
          <span class="tn">${pad(t.idx)}</span><span class="tt">${esc(t.title)}</span><span></span>${cells(t.lessons)}</button>
        ${open ? `<ul><li><button data-go="track-${t.id}" class="${cur === "track-" + t.id ? "on" : ""}"><span class="cell ghost"></span>Track overview</button></li>
          ${shown.map((id) => `<li><button data-go="${id}" class="${cur === id ? "on" : ""}"><i class="cell ${cellState(id)}"></i><span>${esc(L[id].title)}${vbadge(id)}</span></button></li>`).join("")}</ul>` : ""}
      </div>`;
    }
    h += `<p class="label sidenote">Progress is saved in this browser. Move it between devices from Plan and progress.</p>`;
    $("#side").innerHTML = h;
  }
  let filterText = "";

  /* ---------------- search across everything ---------------- */
  let IDX = null, idxLoading = null, gsel = 0, gres = [];
  const loadIndex = () => idxLoading || (idxLoading = fetch("search.json").then((r) => r.json()).then((d) => { IDX = d; d.forEach((e) => { e.lh = e.h.toLowerCase(); e.lx = e.x.toLowerCase(); }); return d; }).catch(() => { IDX = []; }));
  const KIND_W = { Lesson: 6, Track: 5, "Cheat sheet": 4, Lab: 3, "Worked example": 3, "Comparison": 3, "Key terms": 4, Quiz: 1, "Track quiz": 1, Drill: 2, "Go deeper": 2, "Explain it back": 1 };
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
      const tr = L[e.r] ? T[L[e.r].track] : T[e.r.replace(/^(track-|sheets\/)/, "").split("/")[0]];
      const where = L[e.r] ? `${wdShort(e.r)} · ${tr ? esc(tr.title) : ""}` : (tr ? trackTag(tr) : "");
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
      else if (ev.key === "Escape") { inp.value = ""; gsRender(); inp.blur(); gsShow(false); }
      return;
    }
    if (ev.target.closest && ev.target.closest("input,textarea,select,[contenteditable]")) return;
    if ((ev.key === "/" && !ev.metaKey && !ev.ctrlKey) || (ev.key.toLowerCase() === "k" && (ev.metaKey || ev.ctrlKey))) { ev.preventDefault(); gsShow(true); }
  });
  function gsShow(on) {
    const top = $(".top"), inp = $("#gsearch"), b = $('[data-act="search"]'); if (!top || !inp) return;
    top.classList.toggle("gs-open", on); if (b) b.setAttribute("aria-expanded", String(on));
    if (on) inp.focus(); else { const box = $("#gres"); if (box) box.hidden = true; }
  }
  document.addEventListener("mousedown", (ev) => {
    const it = ev.target.closest && ev.target.closest("[data-gs]");
    if (it) { ev.preventDefault(); gsOpen(+it.dataset.gs); return; }
    if (!ev.target.closest || !ev.target.closest("#gsearch-box, [data-act=search]")) { const box = $("#gres"); if (box) box.hidden = true; gsShow(false); }
  });

  /* ---------------- router ---------------- */
  const route = () => (location.hash.slice(1) || "home");
  // ---------------- Listen to this lesson (as on AI Engineer from Zero) ----------------
  // One <audio> for the site, outside #app, so a new drawing of the page does not stop it. It stops when the reader opens
  // another page. Speed, place and "listened" stay in this browser (S.lrate, S.lpos, S.lheard).
  const LRATES = [[0.9, "Slow"], [1, "Medium"], [1.15, "Fast"]];
  let lsA = null, lsId = null;
  const clock = (t) => `${Math.floor(t / 60)}:${String(Math.floor(t % 60)).padStart(2, "0")}`;
  function listenBlock(l) {
    const r = +S.lrate || 1;
    return `<div class="listen" id="listen"><button class="listen-play" id="lsPlay" aria-label="Play the lesson audio">${icon.lplay}</button>
      <div class="listen-what"><b>Listen to this lesson</b><small id="lsSub">Male voice · ${clock(l.listen.dur)}</small></div>
      <span class="listen-done" id="lsDone"${S.lheard && S.lheard[l.id] ? "" : " hidden"}>Listened</span>
      <input class="listen-bar" id="lsBar" type="range" min="0" max="1000" value="0" aria-label="Position in the lesson audio">
      <span class="listen-time tnum" id="lsTime">0:00 / ${clock(l.listen.dur)}</span>
      <div class="listen-rate" role="group" aria-label="Speed">${LRATES.map(([v, n]) => `<button data-rate="${v}" aria-pressed="${v === r}">${n}</button>`).join("")}</div></div>`;
  }
  function lsMount(l) {
    if (!l) { if (lsA && !lsA.paused) lsA.pause(); lsId = null; return; }
    if (!lsA) { lsA = document.createElement("audio"); lsA.preload = "none"; document.body.appendChild(lsA); }
    S.lpos = S.lpos || {};
    if (lsId !== l.id) {
      lsA.pause(); lsA.src = l.listen.src; lsId = l.id;
      const at = +S.lpos[l.id] || 0; if (at) lsA.addEventListener("loadedmetadata", () => { lsA.currentTime = at; }, { once: true });
    }
    const L0 = l.listen, play = $("#lsPlay"), bar = $("#lsBar"), time = $("#lsTime"), sub = $("#lsSub"), done = $("#lsDone");
    const rate = () => { lsA.defaultPlaybackRate = lsA.playbackRate = +S.lrate || 1; };
    const show = () => {
      if (!play.isConnected) return;
      const t = lsA.currentTime || +S.lpos[l.id] || 0, on = !lsA.paused;
      play.innerHTML = on ? icon.lpause : icon.lplay; play.setAttribute("aria-label", on ? "Pause the lesson audio" : "Play the lesson audio");
      bar.value = Math.round((t / L0.dur) * 1000); bar.style.setProperty("--p", `${(t / L0.dur) * 100}%`);
      time.textContent = `${clock(t)} / ${clock(L0.dur)}`;
      const ci = L0.chapters.reduce((k, c, i) => (t + 0.05 >= c.t ? i : k), 0);
      sub.textContent = on || t > 1 ? `Part ${ci + 1} of ${L0.chapters.length} · ${L0.chapters[ci].h}` : `Male voice · ${clock(L0.dur)}`;
    };
    rate(); show();
    lsA.ontimeupdate = () => {
      S.lpos[l.id] = Math.floor(lsA.currentTime);
      if (lsA.currentTime > 0.9 * L0.dur && !(S.lheard && S.lheard[l.id])) { S.lheard = S.lheard || {}; S.lheard[l.id] = 1; if (done.isConnected) done.hidden = false; }
      save(); show();
    };
    lsA.onplay = lsA.onpause = show;
    lsA.onended = () => { S.lpos[l.id] = 0; save(); show(); };
    play.onclick = () => {
      if (lsA.paused) {
        document.querySelectorAll("video, audio").forEach((m) => { if (m !== lsA && !m.paused) m.pause(); });   // one sound at a time
        const sp = $('.jw-stage [data-k="play"][aria-label="Pause"]'); if (sp) sp.click();
        rate(); lsA.play().catch(() => {});
      } else lsA.pause();
    };
    bar.oninput = () => {
      const t = (bar.value / 1000) * L0.dur;
      if (lsA.readyState) lsA.currentTime = t;
      else { S.lpos[l.id] = Math.floor(t); lsA.addEventListener("loadedmetadata", () => { lsA.currentTime = t; }, { once: true }); }
      save(); show();
    };
    $$("#listen [data-rate]").forEach((b) => { b.onclick = () => { S.lrate = +b.dataset.rate; save(); rate(); $$("#listen [data-rate]").forEach((x) => x.setAttribute("aria-pressed", String(x === b))); }; });
  }
  function keyMount(run) {
    const el = $("#keyfig");
    JWStage.mount(el, C.keyfig, { id: "key:" + run, parts: [], autoplay: run > 0, onEnd: () => setTimeout(() => { if ($("#keyfig") === el && el.isConnected) keyMount(run + 1); }, 2600) });
  }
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
    else if (cur === "plan") html = planPage();
    else if (cur.split("/")[0] === "sheets") html = sheetsPage(cur);
    else if (cur === "glossary") html = glossaryPage();
    else if (cur === "setup" && C.setup) html = setupPage();
    else if (onPl) html = "";
    else html = homePage();
    if (!(onPl && plEl)) liveVids.forEach((w) => w.stop());   // the playlist plays on while its page is drawn again
    page.innerHTML = html;
    page.classList.toggle("is-lesson", !!L[cur]);
    page.classList.toggle("is-playlist", onPl);
    // the stage of a lesson keeps its step and its play state while the page is drawn again; each other page stops it
    if (window.JWStage) {
      const sg = $("#stage[data-stage]");
      if (sg && L[cur] && L[cur].stage) JWStage.mount(sg, L[cur].stage, { id: cur, parts: L[cur].sections.map((x) => x.h) });
      else if (C.keyfig && $("#keyfig")) keyMount(0);
      else JWStage.drop();
    }
    lsMount(L[cur] && L[cur].listen && $("#listen") ? L[cur] : null);
    $$(".sim[data-sim]").forEach((el) => simRender(el));
    if (onPl) plMount(page, cur.split("/")[1]);
    else { plEl = null; liveVids = $$("figure.vid").map(wireVideo); }
    jumpPending();
    timerRender();
    if (L[cur] || cur.startsWith("sheets/")) watchToc();
    if (keepScroll) scrollTo(0, y);
    document.title = L[cur] ? `${L[cur].title} · ${C.brand}` : cur.startsWith("track-") && T[cur.slice(6)] ? `${T[cur.slice(6)].title} · ${C.brand}` : cur.split("/")[0] === "sheets" ? (T[cur.split("/")[1]] && T[cur.split("/")[1]].cheatsheet ? `${T[cur.split("/")[1]].title}: cheat sheet · ${C.brand}` : `Cheat sheets · ${C.brand}`) : onPl ? `Video playlists · ${C.brand}` : C.brand;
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
  // parts). Each one plays on to its own end, and each one keeps its own last video (S.vk). With one kind, there is no switch
  const KINDS = [["concept", "Concept videos"], ["lesson", "Lesson videos"]];
  const kindOf = (v) => (v.concept ? "concept" : "lesson");
  const plOf = (k) => PL.filter((v) => kindOf(v) === k);
  function playlistPage() {
    const row = (v) => {
      const i = PL.indexOf(v), same = PL.filter((x) => x.lid === v.lid && !x.concept), title = L[v.lid].title + (!v.concept && same.length > 1 ? ` (${same.indexOf(v) + 1} of ${same.length})` : "");
      return `<li><button data-act="pl-play" data-i="${i}"><span class="pl-ic"></span><span class="pl-t">${esc(title)}${v.concept && v.title ? `<small class="pl-claim">${v.title}</small>` : ""}</span><span class="pl-len tnum"></span></button>
        <a href="#${v.lid}" aria-label="Open the lesson: ${esc(L[v.lid].title)}" title="Open the lesson">${icon.lesson}</a></li>`;
    };
    const list = (k) => C.tracks.map((t) => {
      const vs = PL.filter((v) => kindOf(v) === k && L[v.lid].track === t.id), part = partOf[t.id];
      const head = part && part.tracks.find((id) => PL.some((v) => kindOf(v) === k && L[v.lid].track === id)) === t.id ? `<h2 class="label">Part ${part.idx} · ${esc(part.title)}</h2>` : "";
      return vs.length ? head + `<details><summary><b><span class="tn">${pad(t.idx)}</span> ${esc(t.title)}</b><span class="pl-sum" data-kind="${k}" data-track="${t.id}"></span></summary><ul>${vs.map(row).join("")}</ul></details>` : "";
    }).join("");
    const kinds = KINDS.filter(([k]) => plOf(k).length);
    return `<header class="lhead"><h1>${kinds.length > 1 ? "Video playlists" : "Video playlist"}</h1><p class="goal">${kinds.length > 1 ? "Two playlists. Concept videos: one story that explains the whole idea of a lesson. Lesson videos: the short videos of the parts of each lesson. Each playlist keeps your place." : "Every lesson video, in course order. The page keeps your place."}</p></header>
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
    const caps = [...video.textTracks].some((x) => x.mode === "showing");
    seenVideo(fig); video.pause();
    plI = i;
    const box = document.createElement("template"); box.innerHTML = videoFig(v);
    const nf = $("figure", box.content), nv = $("video", nf);
    Object.assign(fig.dataset, { slug: v.slug, voices: nf.dataset.voices, score: nf.dataset.score });
    $("figcaption", fig).replaceWith($("figcaption", nf));
    video.poster = nv.getAttribute("poster"); video.src = $("source", nv).getAttribute("src"); video.replaceChildren(...$$("track", nv));
    if (caps && video.textTracks[0]) video.textTracks[0].mode = "showing";
    liveVids[0].apply(); video.muted = muted;
    video.currentTime = t < plSecs(v) - 1 ? t : 0;   // before the file is there, this is the place where it starts. The other version can be shorter
    S.vk = Object.assign(S.vk || {}, { [kindOf(v)]: v.slug });
    if (play) { S.vlast = { slug: v.slug, t }; save(); video.play().catch(() => { /* blocked, or the next choice came first */ }); }
    const l = L[v.lid];
    const k = kindOf(v), vs = plOf(k), name = KINDS.find((x) => x[0] === k)[1];
    $(".pl-now", plEl).innerHTML = `<span class="label">${name.replace(/s$/, "")} ${vs.indexOf(v) + 1} of ${vs.length} · ${trackTag(T[l.track])}</span><a href="#${l.id}" title="Open the lesson">${esc(l.title)}</a>`;
    $('[data-step="-1"]', plEl).disabled = plNext(-1) < 0; $('[data-step="1"]', plEl).disabled = plNext(1) < 0;
    plKind(k);
    plMark(); plScroll(); plAddress();
  }
  // show one playlist in the side panel (the one of the video that plays, or the tab the reader pressed)
  let plShown = "lesson";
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
        ${C.eyebrow ? `<span class="eyebrow">${esc(C.eyebrow)}</span>` : ""}
        <h1>${esc(C.brand).replace(/(\S+)$/, "<mark>$1</mark>")}</h1>
        <p class="hero2-lede">${esc(C.lede || C.tagline)}</p>
        <div class="hero2-cta">
          ${l ? `<button class="btn" data-go="${l.id}">${done ? "Continue" : "Start"}: ${esc(l.title)}</button>` : `<button class="btn" data-go="plan">Every lesson is done: see your progress</button>`}
          <button class="btn ghost" data-go="home" data-sub="map">See the course map</button>
          ${C.setup && !S.seenSetup ? `<button class="btn ghost" data-go="setup">Set up the labs</button>` : ""}
        </div>
        <p class="hero2-note">${ORDER.length} lessons in ${C.tracks.length} tracks.${C.note ? " " + esc(C.note) : ""} Progress stays in this browser.</p>
      </div>
      ${C.keyfig ? `<figure class="keyfig"><div id="keyfig" role="img" aria-label="${esc(C.keyfig.alt)}"></div>${C.keyCaption ? `<figcaption>${esc(C.keyCaption)}</figcaption>` : ""}</figure>`
        : ""}
    </section>

    <section class="prog">
      <div class="prog-main"><h2>Your progress</h2>
        <div class="prog-big"><b class="tnum">${pct}%</b><span>${done} of ${ORDER.length} lessons done</span></div>${bar(done, ORDER.length)}</div>
      <div class="prog-side">
        ${PL.length ? `<button class="prog-row" data-go="videos"><span>Videos watched</span><b class="tnum">${seen} of ${PL.length}</b></button>${bar(seen, PL.length)}` : ""}
        <button class="prog-row" data-go="plan"><span>Move progress to another device</span><b>›</b></button>
      </div>
    </section>

    <section class="how2"><h2>How a lesson works</h2>
      <p class="sub">Every lesson has the same parts, so you always know where you are.</p>
      <ol class="how2-cards">
        <li><span class="n">1</span><b>Diagram</b><span>One picture of the whole lesson, step by step, with a voice</span></li>
        <li><span class="n">2</span><b>Read</b><span>Short parts, each with real output from a real run</span></li>
        <li><span class="n">3</span><b>Watch</b><span>A short video for the hardest idea</span></li>
        <li><span class="n">4</span><b>Practice</b><span>Try-it boxes, then a lab with tests</span></li>
        <li><span class="n">5</span><b>Check</b><span>A short quiz at the end of each lesson and each track</span></li>
      </ol>
    </section>

    <section class="cmap" id="map"><h2>The course map</h2>
      <p class="sub">The roadmap shows the tracks in course order. The lessons of a track are on its two sides. Select a lesson to open it, or a track to see its overview.</p>
      <div class="mv" data-view="${S.mapview === "list" ? "list" : "road"}">
      <div class="mv-bar"><div class="mv-seg" role="group" aria-label="View of the map">
        <button type="button" class="tip" data-act="mapview" data-v="road" aria-pressed="${S.mapview !== "list"}" aria-label="Roadmap" data-tip="Roadmap">${icon.road}</button>
        <button type="button" class="tip" data-act="mapview" data-v="list" aria-pressed="${S.mapview === "list"}" aria-label="List" data-tip="List">${icon.toc}</button></div>
        <span class="rm-parts">${(PARTS.length ? PARTS : []).map((p, i) => `<span class="rm-chip" style="--stg:${PART_TINT[i % PART_TINT.length]}">${esc(p.title)}</span>`).join("")}</span></div>
      <div class="mv-road">${roadmap()}</div>
      <div class="mv-list">
      ${(PARTS.length ? PARTS : [{ idx: 0, title: "All tracks", short: "", tracks: C.tracks.map((t) => t.id) }]).map((p) => `
      <div class="cmap-part">
        <div class="cmap-head"><h3>${esc(p.title)}</h3><span class="lmeta">${lessonsIn(p)} lessons</span>${p.short ? `<p>${esc(p.short)}</p>` : ""}</div>
        <div class="cmap-rows">${p.tracks.map((id) => T[id]).map((t) => `<button class="cmap-row" data-go="track-${t.id}">
          <span class="tn">${pad(t.idx)}</span><span class="tt"><b>${esc(t.title)}</b><span>${esc(t.short)}</span></span>
          <span class="tc">${trackDone(t) ? `${trackDone(t)} of ${t.lessons.length}` : `${t.lessons.length} lessons`}</span></button>`).join("")}</div>
      </div>`).join("")}
      </div></div>
    </section>
    ${aboutBlock()}`;
  }

  /* The roadmap, as on AI Engineer from Zero: one line from Start to the end, a node for each track in course order, and
     the lessons of a track on its two sides (the first half on the left). The colour of a node is the tint of its part.
     Marks: done, and the next lesson (the one accent of the drawing). */
  const PART_TINT = ["#d6ecd2", "#d5e4f5", "#e6ddf4", "#f7ddcc", "#f5eab9", "#dbe9e6", "#efdbe6"];
  function roadmap() {
    const nx = nextUp(), parts = PARTS.length ? PARTS : [{ title: "", tracks: C.tracks.map((t) => t.id) }];
    const hours = (lids) => { const m = lids.reduce((n, id) => n + (L[id].minutes || 0), 0); return m ? ` · about ${m < 90 ? `${m} min` : `${Math.round(m / 60)} h`}` : ""; };
    const les = (id) => `<li><button class="rm-les${S.done[id] ? " is-done" : ""}${id === nx ? " is-next" : ""}" data-go="${id}"><span class="rm-no">${ORDER.indexOf(id) + 1}</span><span class="rm-t">${esc(L[id].title)}${S.done[id] ? '<span class="vh"> (done)</span>' : id === nx ? '<span class="vh"> (next lesson)</span>' : ""}</span></button></li>`;
    let h = `<span class="rm-pill">Start</span>`;
    parts.forEach((p, pi) => {
      if (p.title && parts.length > 1) h += `<span class="rm-pill rm-pill--part">${esc(p.title)}</span>`;
      p.tracks.map((id) => T[id]).forEach((t) => {
        const ls = t.lessons, half = Math.ceil(ls.length / 2), d = ls.filter((id) => S.done[id]).length;
        h += `<section class="rm-row${d && d === ls.length ? " is-done" : ""}" style="--stg:${PART_TINT[pi % PART_TINT.length]}">
          <ol class="rm-side rm-l">${ls.slice(0, half).map(les).join("")}</ol>
          <button class="rm-node" data-go="track-${t.id}"><span class="rm-k">Track ${pad(t.idx)}</span><b>${esc(t.title)}</b><small>${ls.length} lessons${hours(ls)}</small>${d ? `<span class="rm-prog">${d} of ${ls.length} done</span>` : ""}</button>
          <ol class="rm-side rm-r">${ls.slice(half).map(les).join("")}</ol></section>`;
      });
    });
    return `<p class="rm-legend" aria-label="Marks of the roadmap"><span class="rm-key rm-key--done">Done</span><span class="rm-key rm-key--next">Next lesson</span></p>
      <div class="rm" role="group" aria-label="Roadmap of the course">${h}<span class="rm-pill">Done</span></div>`;
  }

  /* About this course, as on AI Engineer from Zero: a list of short entries, each a term and its text (course.json "about") */
  function aboutBlock() {
    const A = C.about || [];
    if (!A.length) return "";
    return `<section class="about2" id="about" aria-labelledby="about-h"><h2 id="about-h">About this course</h2>
      <dl class="about">${A.map(([t, d]) => `<dt>${esc(t)}</dt><dd>${d}</dd>`).join("")}</dl></section>`;
  }


  // one column per course week, one row per study day; each dot is a lesson
  function weekPlate() {
    const weeks = totalWeeks(), days = pace(), sx = 36, sy = 24, x0 = 46, y0 = 30;
    const W = x0 + (weeks - 1) * sx + 20, H = y0 + (days - 1) * sy + 14;
    const nx = nextUp();
    let g = "";
    for (let w = 0; w < weeks; w++) g += `<text class="wk" x="${x0 + w * sx}" y="12" text-anchor="middle">${w + 1}</text>`;
    for (let d = 0; d < days; d++) g += `<text class="wk" x="0" y="${y0 + d * sy + 4}">D${d + 1}</text>`;
    ORDER.forEach((id, k) => {
      const x = x0 + Math.floor(k / days) * sx, y = y0 + (k % days) * sy;
      const st = S.done[id] ? "done" : id === nx ? "next" : "later";
      const mark = st === "done" ? `<circle r="3.6" fill="var(--ink)"/>` : st === "next" ? `<circle r="7.4" fill="none" stroke="var(--accent)" stroke-width="1.3" class="pulse"/><circle r="3.2" fill="var(--accent)"/>` : `<circle r="2.8" fill="var(--mark-off)"/>`;
      g += `<g transform="translate(${x} ${y})" data-go="${id}" role="link" aria-label="${wdLabel(id)}: ${esc(L[id].title)}"><title>${wdLabel(id)}: ${esc(L[id].title)}</title><circle r="11" fill="transparent"/>${mark}</g>`;
    });
    return `<svg class="plate-svg" viewBox="0 0 ${W} ${H}" width="${W}" height="${H}" role="img" aria-label="Course plan: ${doneCount()} of ${ORDER.length} lessons done">${g}</svg>`;
  }

  /* ---------------- lesson ---------------- */
  let pageState = {};
  const resetPageState = () => { pageState = { quiz: {}, hints: {}, tab: {}, retry: {} }; };
  resetPageState();

  function lessonPage(l) {
    const t = T[l.track];
    const i = ORDER.indexOf(l.id);
    const prev = i > 0 ? L[ORDER[i - 1]] : null, next = i < ORDER.length - 1 ? L[ORDER[i + 1]] : null;
    const crumb = `<div class="crumb">${C.weeks ? `<span class="label when">${wdLabel(l.id)}</span>` : ""}<button data-go="track-${t.id}">${trackTag(t)} · ${esc(t.title)}</button><span class="label">Lesson ${l.n} of ${t.lessons.length}${l.minutes ? ` · about ${l.minutes} min` : ""}</span></div>`;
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
    let h = `<div class="lgrid ${S.tocHide ? "toc-off" : ""}"><article>
      <header class="lhead">${crumb}<h1>${esc(l.title)}</h1>${l.lead ? `<p class="goal">${l.lead}</p>` : ""}<p class="goal">${l.goal}</p>${l.listen ? listenBlock(l) : ""}
        <div class="donebar">${done ? `<span class="done-pill">■ Done</span><button class="btn ghost sm" data-act="undone" data-id="${l.id}">Mark not done</button>` : `<button class="btn ghost sm" data-act="done" data-id="${l.id}">Mark lesson done</button>`}
        <button class="btn ghost sm" data-act="timer">Start a 35-minute session</button></div>
      </header>`;
    // the stage: the lesson in steps, as the first thing under the head (site/stage/player.js fills it after the page is drawn)
    if (l.stage && window.JWStage) { contents.push(["stage", "Lesson diagram"]); h += `<div id="stage" data-stage="${l.id}"></div>`; }
    // the concept video: a story video that explains the whole page, after the stage and before the first part. Nothing
    // loads before play. In the Manim style it steps aside on a lesson that has a Manim video
    if (l.concept && !(S.vstyle === "manim" && hasManim(l))) { contents.push(["concept", "Concept video"]); h += `<section class="block concept" id="concept"><span class="label">Concept video</span>${videoFig(l.concept)}</section>`; }
    const top = h;
    h = "";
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
      toc.push([`s${si}`, s.h + (s.video ? `<span class="vbadge" title="Has a video">${icon.video}</span>` : ""), pad(si + 1)]);
      h += `<section class="lsec" id="s${si}"><div class="shead"><span class="sn">${pad(si + 1)}</span><h2>${s.h}</h2></div>
        ${s.video ? videoFig(s.video) : ""}
        <div class="prose">${splitNext(s.html)[0]}</div>
        ${s.aside ? callout("aside", s.aside.title || "You might be wondering", s.aside.html) : ""}
        ${s.uml ? figBlock(s.uml, si, "UML") : ""}
        ${s.zoom ? zoomBox(s.zoom) : ""}
        ${s.figure ? figBlock(s.figure, si) : ""}
        ${s.sim ? `<div class="sim" data-sim="${l.id}-${si}"></div>` : ""}
        ${splitNext(s.html)[1] ? `<div class="prose">${splitNext(s.html)[1]}</div>` : ""}
        ${si === 0 && l.analogy ? callout("analogy", "Picture it", l.analogy) : ""}
        ${si === Math.min(1, l.sections.length - 1) && l.world ? callout("world", l.format === 2 ? "In real work" : "In your services", l.world) : ""}
        ${si === l.sections.length - 1 && l.mistake ? callout("mistake", "Common mistake", l.mistake) : ""}
        ${s.try ? tryIt(s.try) : ""}
        ${s.refs && s.refs.length ? `<div class="refs">${s.refs.map((r) => `<div><span class="kind">${esc(r.kind)}</span><a href="${esc(r.url)}" target="_blank" rel="noopener">${r.title}</a></div>`).join("")}</div>` : ""}
      </section>`;
    });
    if (l.compare) {
      toc.push(["compare", "Comparison"]);
      if (l.compare.rows) h += `<section class="block" id="compare"><span class="label">Comparison</span><h2>${l.compare.title}</h2><div class="prose"><div class="tablewrap"><table><thead><tr>${l.compare.head.map((x) => `<th>${x}</th>`).join("")}</tr></thead><tbody>${l.compare.rows.map((r) => `<tr>${r.map((x) => `<td>${x}</td>`).join("")}</tr>`).join("")}</tbody></table></div>${l.compare.note}</div></section>`;
      else h += `<section class="block" id="compare"><span class="label">Java and Kotlin, side by side</span><h2>${l.compare.title}</h2>
        <div class="cmp">${codePair({ lang: "java", html: l.compare.java.html, title: l.compare.java.title, alt: { lang: "kotlin", html: l.compare.kotlin.html, title: l.compare.kotlin.title } }, l.compare.java.title, true)}
        <div class="prose">${l.compare.note}</div></div></section>`;
    }
    if (l.worked) {
      toc.push(["worked", "Worked example"]);
      h += `<section class="block" id="worked"><span class="label">Worked example</span><h2>${l.worked.title}</h2><ol class="worked">
        ${l.worked.steps.map((s, k) => `<li><div class="wn"><span>${k + 1}</span>${k < l.worked.steps.length - 1 ? "<i></i>" : ""}</div><div class="wb"><div class="prose">${s.say}</div>${s.code ? prePair({ lang: s.lang, html: s.code }, s.alt) : ""}</div></li>`).join("")}</ol></section>`;
    }
    if (l.lab) {
      toc.push(["lab", "Lab"]);
      const shown = pageState.hints[l.id] || 0;
      const lb = l.lab;
      h += `<section class="block" id="lab"><div class="lab"><span class="label">Hands-on lab · about ${lb.minutes} min${t.lab ? " · labs/" + esc(t.lab) : ""}</span><h3>${lb.title}</h3>
        <div class="files">${lb.files.map((f) => `<span>${esc(f)}</span>`).join("")}</div>
        ${codeBox({ html: lb.runHtml || esc(lb.run), lang: "bash", run: "" }, "Run it")}
        <ol>${lb.steps.map((s) => `<li>${s}</li>`).join("")}</ol>
        ${lb.hints.slice(0, shown).map((x, k) => `<div class="hint"><span class="label">Hint ${k + 1}</span>${x}</div>`).join("")}
        <div class="row">${shown < lb.hints.length ? `<button class="btn ghost sm" data-act="hint" data-id="${l.id}">${shown ? "Another hint" : "Stuck? Show a hint"}</button>` : ""}
        <span class="note"><b>Done when:</b> ${lb.done}</span></div>
      </div></section>`;
    }
    if (l.drill) {
      toc.push(["drill", "From memory"]);
      h += `<section class="block" id="drill"><span class="label">Drill · from memory · ${l.drill.minutes} min</span><h2>${l.drill.title}</h2><div class="prose">${l.drill.prompt}</div>
        <details class="reveal"><summary>Show the answer</summary><div class="reveal-body">${codePair(l.drill.answer, "Answer")}</div></details></section>`;
    }
    toc.push(["quiz", "Quiz"]);
    h += `<section class="block" id="quiz"><span class="label">Exit quiz · ${l.quiz.length} questions · ${Math.ceil(l.quiz.length * 0.8)} right marks the lesson done</span><h2>Check what stuck</h2>${quizBlock(l.quiz, l.id, "lesson")}</section>`;
    if (l.explain) {
      toc.push(["explain", "Explain it back"]);
      h += `<section class="block" id="explain"><span class="label">Explain it back</span><div class="prose"><p>${l.explain.prompt}</p></div>
        <textarea class="field" id="explain-${l.id}" rows="5" data-explain="${l.id}" placeholder="Write it in your own words. Rough is fine. It stays in this browser.">${esc(S.explain[l.id] || "")}</textarea>
        <details class="reveal"><summary>Compare with a model answer</summary><div class="call analogy reveal-body"><div class="prose">${l.explain.answer}</div></div></details></section>`;
    }
    const lesson = group("g-lesson", "Lesson and practice", [[l.sections.length, "part"], [l.sections.filter((s) => s.video).length, "video"], [l.lab ? 1 : 0, "lab"], [l.quiz.length, "question"]], h);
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
    h += `<section class="block"><div class="score"><div><span class="label">Finished?</span><div class="say">${done ? "This lesson is done." : "Tick it off. The plan moves with you."}</div></div>
      ${done ? `<button class="btn ghost" data-act="undone" data-id="${l.id}">Mark not done</button>` : `<button class="btn" data-act="done" data-id="${l.id}">Mark lesson done</button>`}</div></section>`;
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
  // A picture that the reader goes into. Each stop has a view: the picture moves there, the names stay about the same size, and the text under it says what the thing is.
  // A press on a name or on a thing in the picture goes there. With "less motion" it changes at once.
  const zoomBox = (z) => `<figure class="fig2 zoom" data-at="0"><div class="ft"><span>${z.title}</span></div><p class="fl">${z.lead}</p>
        ${["wide", "phone"].map((k) => `<div class="svg ${k}" data-views='${esc(JSON.stringify(z[k].views))}'>${z[k].svg}</div>`).join("")}
        <div class="zstops" role="group" aria-label="Go to">${z.stops.map((q, i) => `<button data-act="zoom" data-k="${i}" data-z="${q.id}" aria-pressed="${!i}">${q.sign}<span>${q.name}</span></button>`).join("")}</div>
        <div class="zsay" aria-live="polite">${z.stops.map((q, i) => `<div${i ? " hidden" : ""}><p>${q.text}</p>${q.cmd ? `<div class="codebox"><pre><code>${q.cmd}</code></pre></div>` : ""}</div>`).join("")}</div>
        <figcaption>${z.caption}</figcaption></figure>`;
  function zoomTo(fig, k) {
    const all = [...fig.querySelectorAll(".zstops button")], id = all[k].dataset.z; fig.dataset.at = k;
    all.forEach((b, i) => b.setAttribute("aria-pressed", i === k)); fig.querySelectorAll(".zsay > div").forEach((d, i) => { d.hidden = i !== k; });
    fig.querySelectorAll(".svg").forEach((box) => {
      const svg = box.querySelector("svg"), views = JSON.parse(box.dataset.views), F = views.cluster, asp = F[2] / F[3];
      // the view with some space around it, in the shape of the frame
      let [x, y, w, h] = views[id]; const pad = id === "cluster" ? 0 : Math.max(w, h) * .07; x -= pad; y -= pad; w += 2 * pad; h += 2 * pad;
      const W = Math.min(F[2], Math.max(w, h * asp)), H = W / asp, inside = (q, a, b, len) => Math.min(Math.max(q, a), a + b - len), to = [inside(x + w / 2 - W / 2, F[0], F[2], W), inside(y + h / 2 - H / 2, F[1], F[3], H), W], from = svg.zv || [F[0], F[1], F[2]];
      const set = (v) => { svg.zv = v; svg.setAttribute("viewBox", [v[0], v[1], v[2], v[2] / asp].map((q) => q.toFixed(2)).join(" ")); svg.style.setProperty("--zs", Math.pow(v[2] / F[2], .62).toFixed(3)); };
      // the thing and what is in it stay strong, the rest gets paler
      const near = { cluster: "g", node: '[data-in~="n0"]', kubelet: '[data-z="kubelet"][data-in~="n0"], [data-z="node"][data-in~="n0"]', pod: '[data-in~="p0"]', container: '[data-in~="p0"]', plane: '[data-z="plane"]' }[id];
      svg.querySelectorAll("[data-z]").forEach((g) => { g.classList.toggle("is-off", !g.matches(near)); g.classList.toggle("is-at", id !== "cluster" && g.dataset.z === id && g.matches(near)); });
      cancelAnimationFrame(svg.zf);
      if (matchMedia("(prefers-reduced-motion: reduce)").matches || !box.offsetWidth) { set(to); return; }
      const t0 = performance.now(), ms = 1000, r = to[2] / from[2], fx = Math.abs(r - 1) < .001 ? null : [(to[0] - from[0] * r) / (1 - r), (to[1] - from[1] * r) / (1 - r)];
      const step = (t) => { const f = Math.min(1, (t - t0) / ms), e = f * f * f * (f * (6 * f - 15) + 10), w1 = from[2] * Math.pow(r, e), g = fx ? (w1 - from[2]) / (to[2] - from[2]) : e; set([from[0] + (to[0] - from[0]) * g, from[1] + (to[1] - from[1]) * g, w1]); if (f < 1) svg.zf = requestAnimationFrame(step); };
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
      ${next ? `<button class="nx" data-go="${next.id}"><span class="label">Next · ${wdLabel(next.id)} →</span><b>${esc(next.title)}</b><span class="label">${esc(T[next.track].title)}</span></button>` : "<span></span>"}</nav>`;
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

  /* ---------------- track ---------------- */
  function trackPage(t) {
    const best = S.tquiz[t.id];
    return `<header class="lhead"><div class="crumb"><span class="label">${trackTag(t)} · ${t.lessons.length} lessons${t.lab ? " · labs/" + esc(t.lab) : ""}</span></div>
      <h1>${esc(t.title)}</h1><p class="goal">${esc(t.short)}</p>${cells(t.lessons, true)}</header>
      ${t.intro ? `<div class="prose intro">${t.intro}</div>` : ""}
      <section class="block flush"><span class="label">Lessons</span><div class="plan-list">
        ${t.lessons.map((id) => { const l = L[id]; return `<div class="pr"><span class="d">${wdShort(id)}</span><i class="cell ${cellState(id)}"></i><button data-go="${id}">${esc(l.title)}${vbadge(id)}${l.ready ? "" : ' <span class="label">being written</span>'}</button><span class="label">${S.quiz[id] != null ? `quiz ${S.quiz[id]}/5` : ""}</span></div>`; }).join("")}
      </div></section>
      ${t.cheatsheet ? `<section class="block"><span class="label">Cheat sheet</span><h2>The track on one page</h2><div class="prose full">${t.cheatsheet}</div></section>` : ""}
      ${t.recap.length ? `<section class="block"><div class="recap"><span class="label">Remember from this track</span><ul class="prose">${t.recap.map((r) => `<li>${r}</li>`).join("")}</ul></div></section>` : ""}
      ${t.quiz.length ? `<section class="block"><span class="label">Track quiz · ${t.quiz.length} questions${best != null ? ` · best ${best}/${t.quiz.length}` : ""}</span><h2>Mix it all together</h2><p class="note">Take it when you finish the track, and again a week later.</p>${quizBlock(t.quiz, "t:" + t.id, "track")}</section>` : ""}`;
  }

  /* ---------------- plan ---------------- */
  function planPage() {
    const nx = nextUp();
    const weeks = totalWeeks();
    let grid = "";
    for (let w = 1; w <= weeks; w++) {
      const ids = ORDER.slice((w - 1) * pace(), w * pace());
      const cur = ids.includes(nx);
      grid += `<div class="wk ${cur ? "cur" : ""}"><span class="label">Week ${w}</span><span class="wkcells">${ids.map((id) => `<button class="cell lg ${cellState(id)}" data-go="${id}" title="${wdLabel(id)}: ${esc(L[id].title)}" aria-label="${wdLabel(id)}: ${esc(L[id].title)}"></button>`).join("")}</span></div>`;
    }
    const left = ORDER.length - doneCount();
    return `<header class="lhead"><span class="label">Plan and progress</span><h1>Your plan</h1>
      <p class="goal">The plan counts course weeks and days, not dates. Skip a day and nothing is "late": you pick up at the next lesson. Change how many days a week you study and the weeks rearrange around it.</p></header>
      <section class="kv">
        <div class="panel"><span class="label">Lessons done</span><div class="stat tnum">${doneCount()}<small>of ${ORDER.length}</small></div></div>
        <div class="panel"><span class="label">Current week</span><div class="stat tnum">${nx ? wd(nx).w : "Done"}<small>${nx ? `of ${weeks} · day ${wd(nx).d}` : ""}</small></div></div>
        <div class="panel"><span class="label">Still to go</span><div class="stat tnum">${Math.ceil(left / pace())}<small>weeks · ${left} lessons</small></div></div>
        <div class="panel"><span class="label">Studied</span><div class="stat tnum">${studiedLast7()}<small>of the last 7 days</small></div></div>
      </section>
      <section class="block flush"><div class="row between"><span class="label">${weeks} weeks · one row per week · one cell per study day</span>
        <label class="row" for="pace">Days a week <select class="field" id="pace" data-act="pace">${[3, 4, 5, 6, 7].map((n) => `<option value="${n}" ${pace() === n ? "selected" : ""}>${n}</option>`).join("")}</select></label></div>
        <div class="weeks">${grid}</div>
        <span class="note">Filled cells are done, the saffron cell is your next lesson. Studied ${studiedLast7()} of the last 7 days. Aim for most days, not every day: one missed day costs almost nothing.</span></section>
      <section class="block"><span class="label">Schedule</span><div class="plan-list">
        ${Array.from({ length: weeks }, (_, k) => k + 1).map((w) => `<div class="ptrack">Week ${w}</div>` + ORDER.slice((w - 1) * pace(), w * pace()).map((id) => `<div class="pr"><span class="d">Day ${wd(id).d}</span><i class="cell ${cellState(id)}"></i><button data-go="${id}">${esc(L[id].title)} <span class="label gap">${esc(T[L[id].track].title)}</span></button><span class="label">${S.quiz[id] != null ? `quiz ${S.quiz[id]}/5` : ""}</span></div>`).join("")).join("")}
      </div></section>
      <section class="block"><span class="label">Move your progress</span><h2>Phone and laptop</h2>
        <p class="note">Progress lives in this browser. To move it, copy it here, then paste it on the other device and import. Importing merges: nothing you've done on either device is lost.</p>
        <textarea class="field" id="sync-box" rows="4" placeholder="Paste progress from another device here"></textarea>
        <div class="row"><button class="btn ghost sm" data-act="export">Copy my progress</button><button class="btn sm" data-act="import">Import pasted progress</button></div></section>`;
  }
  function importProgress(text) {
    let x; try { x = JSON.parse(text); } catch (e) { return toast("That isn't progress data. Copy it again from the other device."); }
    if (!x || typeof x !== "object" || !x.done) return toast("That isn't progress data. Copy it again from the other device.");
    mergeInto(x); save(); toast("Imported and merged."); render();
  }

  /* ---------------- reference pages ---------------- */
  // cheat sheets: a home with each sheet and its topics (#sheets), and one page for each track (#sheets/<track>, and
  // #sheets/<track>/<topic> to open it at a topic), with its contents on the right as on a lesson page
  const SHEETS = C.tracks.filter((t) => t.cheatsheet);
  const sheetTopics = (t) => [...t.cheatsheet.matchAll(/<h2 id="([^"]+)">(.*?)<\/h2>/g)].map((m) => [m[1], m[2]]);
  function sheetsPage(cur) {
    const [, tid, at] = cur.split("/");
    if (tid && T[tid] && T[tid].cheatsheet) { if (at) pendingAnchor = at; return sheetPage(T[tid]); }
    const groups = (PARTS.length ? PARTS : [{ title: "", tracks: C.tracks.map((t) => t.id) }]).map((p) => ({ p, ts: p.tracks.map((id) => T[id]).filter((t) => t.cheatsheet) })).filter((x) => x.ts.length);
    const card = (t) => `<div class="cs-card"><button class="cs-title" data-go="sheets/${t.id}"><span class="tn">${pad(t.idx)}</span><b>${esc(t.title)}</b></button>
      <ul>${sheetTopics(t).map(([id, h]) => `<li><button data-go="sheets/${t.id}/${id}">${h}</button></li>`).join("")}</ul></div>`;
    return `<header class="lhead"><span class="label">Reference</span><h1>Cheat sheets</h1><p class="goal">One sheet for each track. Open a sheet, or go straight to one topic. Come back to these when you need the answer, not the lesson.</p></header>
      ${SHEETS.length ? groups.map(({ p, ts }) => `<section class="cs-part">${p.title ? `<h2 class="label">${p.idx ? `Part ${p.idx} · ` : ""}${esc(p.title)}</h2>` : ""}<div class="cs-grid">${ts.map(card).join("")}</div></section>`).join("") : `<div class="empty">Cheat sheets appear here as tracks are written.</div>`}`;
  }
  function sheetPage(t) {
    const i = SHEETS.indexOf(t), prev = SHEETS[i - 1], next = SHEETS[i + 1], tops = sheetTopics(t);
    const pg = (x, cls, lab) => x ? `<button class="${cls}" data-go="sheets/${x.id}"><span class="label">${lab}</span><b>${esc(x.title)}</b></button>` : "<span></span>";
    return `<div class="lgrid ${S.tocHide ? "toc-off" : ""}"><article>
      <header class="lhead"><div class="crumb"><button data-go="sheets">Cheat sheets</button><button data-go="track-${t.id}">${trackTag(t)} · ${esc(t.title)}</button><span class="label">${tops.length} topic${tops.length === 1 ? "" : "s"}</span></div><h1>${esc(t.title)}</h1></header>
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
  function setupPage() {   // the text is content/setup.md of the course
    if (!S.seenSetup) { S.seenSetup = true; save(); }
    return `<header class="lhead"><span class="label">Before lesson one, one time</span><h1>Set up the labs</h1></header><div class="prose setup">${C.setup}
      <div class="row"><button class="btn" data-go="${ORDER[0]}">Start lesson one</button></div></div>`;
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
      // a link to a place on a page (the course map or About on the home page) scrolls to it after the page is drawn
      if (g.dataset.sub) requestAnimationFrame(() => { const el = document.getElementById(g.dataset.sub); if (el) el.scrollIntoView({ block: "start" }); });
      return;
    }
    const a = ev.target.closest("[data-act]");
    if (!a) return;
    const act = a.dataset.act, id = a.dataset.id;
    switch (act) {
      case "menu": if (isDesk()) { deskOpen = !deskOpen; S.navOff = !deskOpen; save(); } else mobileOpen = !mobileOpen; render(true); break;
      case "close-menu": mobileOpen = false; render(true); break;
      case "mapview": S.mapview = a.dataset.v; save(); { const mv = $(".mv"); if (mv) mv.dataset.view = S.mapview; } $$('[data-act="mapview"]').forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.v === S.mapview))); break;
      case "search": ev.stopImmediatePropagation(); gsShow(!$(".top").classList.contains("gs-open")); break;
      case "style": ev.stopImmediatePropagation(); styleBtn.click(); break;   // the menu must not see this click as a click outside it
      case "toc-toggle": {
        S.tocHide = !S.tocHide; save();
        const g = $(".lgrid"); if (g) g.classList.toggle("toc-off", !!S.tocHide);
        const f = $(S.tocHide ? ".toc-open" : ".toc-x"); if (f) f.focus({ preventScroll: true });
        break;
      }
      case "toggle-part": { const open = a.getAttribute("aria-expanded") === "true"; S.open["part-" + id] = !open; save(); sidebar(route()); break; }
      case "toggle-track": { const el = a.closest(".trk"); const open = a.getAttribute("aria-expanded") === "true"; S.open[id] = !open; save(); sidebar(route()); void el; break; }
      case "done": setDone(id, true); break;
      case "undone": setDone(id, false); break;
      case "hint": pageState.hints[id] = (pageState.hints[id] || 0) + 1; render(true); break;
      case "lang": { const top = a.getBoundingClientRect().top; setCodePref(a.dataset.lang); scrollBy(0, a.getBoundingClientRect().top - top); break; }
      case "answer": onAnswer(a.dataset.key, +a.dataset.qi, +a.dataset.k); break;
      case "retake": delete pageState.quiz[a.dataset.key]; delete pageState.quiz[a.dataset.key + ":retry"]; render(true); break;
      case "scroll": { const el = document.getElementById(id); if (el) el.scrollIntoView({ behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth", block: "start" }); break; }
      case "zoom": { const fig = a.closest(".zoom"); zoomTo(fig, [...fig.querySelectorAll(".zstops button")].findIndex((b) => b.dataset.z === a.dataset.z)); break; }
      case "copy": copyText(a.dataset.text, a); break;
      case "copy-code": { const pre = a.closest(".codebox").querySelector("pre"), cmds = [...pre.querySelectorAll(".tl.cmd")]; copyText(cmds.length ? cmds.map((c) => c.textContent).join("\n") : pre.querySelector("code").textContent.replace(/\n$/, ""), a); break; }
      case "sim-step": simStep(id, +a.dataset.ti); simRender(a.closest(".sim")); break;
      case "sim-reset": simReset(id); simRender(a.closest(".sim")); break;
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
      $$(`select[data-vset="${vset}"]`).forEach((el) => { if ([...el.options].some((o) => o.value === S[vset])) el.value = S[vset]; });
      liveVids.forEach((w) => w.apply());
      return;
    }
    if (ev.target.id === "pace") { S.pace = +ev.target.value; S.paceAt = new Date().toISOString(); save(); render(true); }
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
  });
  let wasDesk = isDesk();
  addEventListener("resize", () => { if (isDesk() !== wasDesk) { wasDesk = isDesk(); render(true); } });
  // The Style menu hangs from a button that the page does not draw again; the button in the top bar clicks it.
  const styleHost = document.createElement("div"), styleBtn = document.createElement("button");
  styleHost.id = "style-host"; styleBtn.type = "button"; styleBtn.setAttribute("aria-label", "Style"); styleBtn.tabIndex = -1;
  styleHost.appendChild(styleBtn); document.body.appendChild(styleHost);
  // The Audio and video block of the Style menu, as on AI Engineer, from zero: the video style, the background score and
  // its level. These choices are the course's own, so they live in its store (S), not in the Origin store.
  const avBlock = (h) => {
    const row = (key, label, opts) => {
      const btns = opts.map(([k, w]) => { const b = h("button", { type: "button", text: w, "aria-pressed": String(S[key] === k) });
        b.addEventListener("click", () => avSet(key, k)); return b; });
      return h("div", { class: "o-style__line av-row", "data-av": key }, [h("span", { class: "o-style__lbl", text: label }), h("div", { class: "o-style__seg", role: "group", "aria-label": label }, btns)]);
    };
    const out = h("output", { text: sdbName(+S.sdb || 0) });
    const inp = h("input", { type: "range", min: SDB[0], max: SDB[1], step: 1, "aria-label": "Background score level" }); inp.value = +S.sdb || 0;
    const fill = () => inp.style.setProperty("--p", `calc(9px + (100% - 18px) * ${((inp.value - SDB[0]) / (SDB[1] - SDB[0])).toFixed(4)})`);
    fill();
    inp.addEventListener("input", () => { S.sdb = +inp.value; save(); out.textContent = sdbName(S.sdb); fill(); liveVids.forEach((w) => w.level && w.level()); });
    return [h("h3", { text: "Audio and video" }), row("vstyle", "Video style", [["iso", "Iso 3D"], ["manim", "Manim"]]),
      row("score", "Score", [["on", "On"], ["off", "Off"]]),
      h("label", { class: "o-style__row av-level" }, [h("span", { class: "o-style__lbl", text: "Score level" }), out, inp]),
      h("p", { class: "o-style__note", text: "The score plays under the concept videos. Manim keeps the first version of each short video." })];
  };
  const sdbName = (d) => (d === 0 ? "As mixed" : `${Math.abs(d)} dB ${d < 0 ? "softer" : "louder"}`);
  function avSet(key, v) {
    if (S[key] === v) return;
    S[key] = v; save();
    $$(`[data-av="${key}"] button`).forEach((b, i) => b.setAttribute("aria-pressed", String((key === "vstyle" ? ["iso", "manim"] : ["on", "off"])[i] === v)));
    if (key === "vstyle") { if (!plEl) render(true); else plShow(plI, 0, !$("video", plEl).paused); return; }
    liveVids.forEach((w) => w.apply());
  }
  if (window.OriginStyle) OriginStyle.init({ button: styleBtn, bar: false, extra: avBlock });
  document.documentElement.setAttribute("data-pair", S.code || "both");
  render();
  setTimeout(() => { const nx = nextUp(); if (nx && L[nx].remote && !L[nx].sections) loadLesson(L[nx]); }, 1200);
})();
