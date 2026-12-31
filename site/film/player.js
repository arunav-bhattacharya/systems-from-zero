/* player.js: the video player of a learning site, with controls in the picture, on a Mac and on a phone.
   Taken from the site "AI Engineer from zero" (redo/site/app.js, Skin). Style: player.css beside it.

   Page:   <div class="frame"><video controls preload="metadata" playsinline></video></div>   (the controls stay for a page with no script)
   Script: var pl = VideoPlayer.playlist(frame, items, { site: 'My course', start: 0, onChange: function (i, item) {}, onEnd: function (item) {} });
           items: [{ src, poster, vtt, name }]; pl.open(i, play); one item makes a player with no next and previous buttons.
   The background score (owner, 2026-12-25): give an item the address of the film with the voice alone, { voice: 'x.voice.mp4' } (audio/quiet.py makes
   it), and give the option scores: a list [{ id: 'film', name: 'Cinematic', src: '/scores/cinematic.mp3' }, ...] or the address of a .json with it.
   { group: 'Warm piano', label: 'Composed' } puts a score into the row of its group, so a list of 20 scores stays short.
   Give each item mix: the id of the score that is mixed into the film ("score" in SLUG.json, for example 'marimba-ai2'; without it 'film'). A TV plays only the film, so mix the default score into it.
   Then a note button switches the score off, makes it louder or quieter, and plays another one beside the film. Give one item default: true, and it plays until the viewer chooses another
   one (the choice of the owner: Soft marimba, AI 2). The first of the list is the score that
   is mixed into the film: with it, at the middle of the slider, the film itself plays, so a TV and each phone get it with no extra work.
   One <video> plays every item, so full screen stays when the next video starts.
   A button plays the video on a TV: AirPlay in Safari, Cast (Remote Playback) in Chrome and Edge. It shows only when the browser finds a TV
   or cannot look for one by itself, and the controls of the page then steer the TV.

   This is the player 3.5.0 of the plugin concept-video. Each change for this site has the mark "This site:"
   - pl.part(c): c = { from, to } in seconds. The player then shows and plays only this chapter, as if it were the full video, and stops at its
     end; null gives the full video back. The site "AI Engineer from zero" has the same (K.part in its app.js).
   - pl.skin is the set of controls (K). VideoPlayer.score reads and sets the background score for the Style menu.
   - The page is one document that changes, so the controls of a page that is gone are forgotten (SK), and its sound stops (pl.stop). */
(function () {
  var O = { site: document.title }, CK_IC = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.3 5.3 4.2 7.2 7.8 3.1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var store = { get: function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  var VRATES = [0.85, 0.9, 1, 1.1, 1.2, 1.5], vopt = { caps: store.get('vp-caps', 'on'), score: store.get('vp-score', ''), level: +store.get('vp-level', 0.5) };
  function setCaps(on) { vopt.caps = on ? 'on' : 'off'; store.set('vp-caps', vopt.caps); SK.forEach(function (K) { K.sync(); }); }
  // The background score: which sound a video needs now, and the track beside it. An iPhone does not let a page set the volume of a sound, so there the level goes through Web Audio.
  var SC = { list: [], a: null, gain: null, v: null, asked: false };
  SC.load = function () {
    if (SC.asked) return; SC.asked = true;
    (typeof O.scores === 'string' ? fetch(O.scores, { cache: 'no-cache' }) : Promise.resolve({ ok: true, json: function () { return O.scores; } })).then(function (r) { return r.ok ? r.json() : null; }).then(function (l) {
      if (!l || !l.length) return; SC.list = l; if (vopt.score !== 'off' && !l.some(function (x) { return x.id === vopt.score; })) vopt.score = (l.filter(function (x) { return x['default']; })[0] || { id: 'film' }).id;   // no choice yet, or a track that is gone: the default of the list
      SK.forEach(function (K) { SC.apply(K); K.scoreUI(); });      // now a kept choice counts
    }).catch(function () { SC.asked = false; });
  };
  SC.track = function () { return SC.list.filter(function (x) { return x.id === vopt.score; })[0] || SC.list[0]; };
  // the score that is in the sound of the film itself, and its entry in the list
  SC.mix = function (it) { var id = it && it.mix || 'film'; return SC.list.filter(function (x) { return x.id === id; })[0] || SC.list[0]; };
  // which sound a video needs now: the film as it is, or the voice alone with a track (or with none). K.cast: it plays on a TV; K.soon: the viewer chooses a TV now
  SC.quiet = function (K, it) { return !!SC.list.length && !!(it && it.voice) && (vopt.score === 'off' || !(K && (K.cast || K.soon)) && (vopt.score !== SC.mix(it).id || Math.abs(vopt.level - 0.5) > 0.02)); };
  SC.make = function () {
    if (SC.a) return SC.a; var a = SC.a = new Audio(); a.setAttribute('x-webkit-airplay', 'deny'); try { a.disableRemotePlayback = true; } catch (e) {} a.loop = true; a.preload = 'auto'; a.volume = 0.3;
    var AC = window.AudioContext || window.webkitAudioContext;
    if (Math.abs(a.volume - 0.3) > 0.05 && AC) { try { SC.ctx = new AC(); SC.gain = SC.ctx.createGain(); SC.ctx.createMediaElementSource(a).connect(SC.gain); SC.gain.connect(SC.ctx.destination); if (navigator.audioSession) navigator.audioSession.type = 'playback'; } catch (e) { SC.ctx = SC.gain = null; } }
    a.addEventListener('loadedmetadata', function () { SC.place(); });
    // a track with a loop: it jumps back by exactly its length, and has some more music at both ends, so nobody hears the join. Another track starts again at its end
    a.addEventListener('timeupdate', function () { var x = SC.item(); if (x.loop && a.currentTime >= (x.from || 0) + x.loop) a.currentTime -= x.loop; }); return a;
  };
  SC.item = function () { var s = SC.a && SC.a.getAttribute('src'); return SC.list.filter(function (x) { return x.src === s; })[0] || {}; };
  SC.place = function () { var a = SC.a, v = SC.v, x = SC.item(); if (a && v && a.duration > 1) { var t = x.loop ? (x.from || 0) + v.currentTime % x.loop : v.currentTime % a.duration; if (Math.abs(a.currentTime - t) > 1) a.currentTime = t; } };
  SC.vol = function () {
    var v = SC.v, d = v && v.duration || 0, t = v ? v.currentTime : 0, f = Math.max(0, Math.min(1, t / 1.2 + 0.1, d ? (d - t) / 2.5 : 1));   // it comes in and goes out with the film
    var g = v && !v.muted ? Math.pow(vopt.level, 1.66) * f * (SC.gain ? 1 : v.volume) : 0; if (SC.gain) SC.gain.gain.value = g; else SC.a.volume = Math.max(0, Math.min(1, g));
  };
  SC.stop = function (v) { if (SC.a && (!v || SC.v === v)) SC.a.pause(); };
  // after each change of a video (play, pause, a jump, the end, the loudness): the track does the same
  SC.sync = function (v, jump) {
    var on = v._sc && !v.paused && !v.ended && !v.seeking && (v.readyState > 2 || jump === 'press'); if (!on) return SC.stop(v);
    var a = SC.make(); SC.v = v; if (a.getAttribute('src') !== v._sc) { a.setAttribute('src', v._sc); a.load(); }
    if (jump) SC.place(); SC.vol(); if (SC.ctx && SC.ctx.state !== 'running') SC.ctx.resume();
    if (a.paused) { var p = a.play(); if (p && p.catch) p.catch(function () {}); }
  };
  SC.pick = function (K) { var v = K.v, x = SC.quiet(K, v._cv) && vopt.score !== 'off' ? SC.track() : null; v._sc = x ? x.src : ''; SC.sync(v, true); };
  // the reader changed the score: the same film goes on at the same place with its other sound. keep: do not go back to the mixed film for a small step of the slider
  SC.apply = function (K, keep) {
    var v = K.v, it = v._cv; if (!it) return; var q = SC.quiet(K, it), src = q || keep && v._quiet ? it.voice : it.src;
    if (q || !(keep && v._quiet)) SC.pick(K); else { v._sc = SC.track().src; SC.sync(v, true); }
    if (v.getAttribute('src') === src) return;
    var t = v.currentTime, on = !v.paused && !v.ended, c;
    if (!v.readyState && !t) { v._quiet = q; v.setAttribute('src', src); return; }
    try { c = document.createElement('canvas'); c.width = 1280; c.height = 720; c.getContext('2d').drawImage(v, 0, 0, 1280, 720); if (t > 0.1) v.setAttribute('poster', c.toDataURL('image/jpeg', 0.85)); } catch (e) {}   // the picture stays while the sound changes
    v._quiet = q; v._swap = true; v.setAttribute('src', src);
    v.addEventListener('loadedmetadata', function f() { v.removeEventListener('loadedmetadata', f); v._swap = false; if (t) v.currentTime = t; v.playbackRate = v.defaultPlaybackRate; });
    if (on) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
  };
  function setScore(id, level, keep) {
    if (id === 'off' && vopt.score !== 'off') vopt.last = vopt.score;   // on a TV, "on" brings this choice back for the time after the TV
    if (id) vopt.score = id; if (level != null) vopt.level = Math.abs(level - 0.5) < 0.03 ? 0.5 : level;
    store.set('vp-score', vopt.score); store.set('vp-level', vopt.level); SK.forEach(function (K) { SC.apply(K, keep); K.scoreUI(); }); tellScore();
  }
  var FS_OK = !!(document.fullscreenEnabled || document.webkitFullscreenEnabled) && !!(document.body.requestFullscreen || document.body.webkitRequestFullscreen), fsFail = null;
  function fsEl() { return document.fullscreenElement || document.webkitFullscreenElement || null; }
  function fsErr() { var f = fsFail; fsFail = null; if (f) f(); }
  function fsAsk(el, onFail) {
    fsFail = onFail; setTimeout(function () { if (fsFail === onFail && !fsEl()) fsErr(); }, 900);   // a browser that says nothing has refused too
    try { var p = (el.requestFullscreen || el.webkitRequestFullscreen).call(el, { navigationUI: 'hide' }); if (p && p.catch) p.catch(fsErr); } catch (e) { fsErr(); }
  }
  function fsLeave() { var f = document.exitFullscreen || document.webkitExitFullscreen; if (f && fsEl()) { var p = f.call(document); if (p && p.catch) p.catch(function () {}); } }
  ['fullscreenchange', 'webkitfullscreenchange'].forEach(function (ev) { document.addEventListener(ev, function () {
    if (fsEl()) fsFail = null;
    SK.forEach(function (K) { K.sync(); if (K.isFull()) K.show(); });
  }); });
  ['fullscreenerror', 'webkitfullscreenerror'].forEach(function (ev) { document.addEventListener(ev, fsErr); });

  /* ---------------- The controls of every video, on a Mac and on a phone ----------------
     One set of controls for a lesson card, the playlist player and a concept video (owner, 2026-12-23: "as elegant as a youtube
     video including the controls"). They lie in the frame around the <video>, not in the browser's own player. So they look the
     same in every browser, and the frame takes them with it to full screen, also when the next video starts.
     - Mouse: a move shows them, a click on the picture plays or pauses, a double click is full screen.
     - Touch: a tap shows or hides them, a double tap on a side goes 10 s back or forward.
     - They hide 2.5 s (mouse) or 3 s (touch) after the last move while the video plays, and stay while it is paused.
     - In full screen the name of the video shows with them, at the top left.
     Skin(frame, o): o.go(-1|1) and o.can(-1|1) play the video before or after it; o.rate {now(), set(r)}; o.full() asks for full
     screen in another way than on the frame; o.ui(on) follows the controls; o.hold() keeps them.
     - Full screen follows the way the phone is held, and only the video shows.
     - A button plays the video on a TV (owner, 2026-12-24): AirPlay in Safari, Cast in Chrome and Edge (Remote Playback, no script
       from Google). It shows only when the browser finds a TV. The page looks for one from the first use of the player until the
       video leaves the screen, because the search needs battery. On the TV the video goes on, and these controls steer it.
     An iPhone gives full screen to a <video> only, with the controls of Apple. So there the frame grows over the whole window and
     keeps these controls and the name (.fv-on, fvOpen), also where a browser refuses full screen. */
  var SK = [], skLast = null, fv = null, IPHONE = /iPhone|iPod/.test(navigator.userAgent), APP = navigator.standalone === true || !!window.matchMedia && matchMedia('(display-mode: standalone)').matches, upright = window.matchMedia ? matchMedia('(orientation: portrait)') : { matches: false };
  var IC = (function () {
    var s = function (d, w) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; };
    var f = function (d) { return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">' + d + '</svg>'; };
    var next = '<path d="M5.500 6.100v11.800a.8.8 0 0 0 1.260.650l8.300-5.900a.8.8 0 0 0 0-1.300l-8.300-5.900a.8.8 0 0 0-1.260.650z"/><rect x="16.300" y="5.200" width="2.400" height="13.600" rx="1"/>';
    var horn = '<path d="M3.500 9.700v4.600a.9.9 0 0 0 .9.9h3l4.200 3.500a.7.7 0 0 0 1.150-.540V5.840a.7.7 0 0 0-1.150-.540L7.400 8.800h-3a.9.9 0 0 0-.9.9z" fill="currentColor" stroke="none"/>';
    return { note: s('<path d="M9 17.700V6.300l10-2v11.200"/><circle cx="6.500" cy="17.700" r="2.500"/><circle cx="16.500" cy="15.500" r="2.500"/>'), noteoff: s('<path d="M9 17.700V9.500M9 6.300l10-2v11.200M4 4l16 16"/><circle cx="6.500" cy="17.700" r="2.500"/>'),
      play: f('<path d="M7.500 5.300v13.400a.9.9 0 0 0 1.370.770l10.900-6.700a.9.9 0 0 0 0-1.540L8.870 4.530A.9.9 0 0 0 7.500 5.300z"/>'), pause: f('<rect x="6.200" y="5" width="4.200" height="14" rx="1.300"/><rect x="13.600" y="5" width="4.200" height="14" rx="1.300"/>'),
      again: s('<path d="M5 4.500V9.500h5"/><path d="M5.600 9.500a7.500 7.500 0 1 1-1.100 4"/>', 2.2), next: f(next), prev: f('<g transform="matrix(-1 0 0 1 24 0)">' + next + '</g>'),
      loud: s(horn + '<path d="M15.700 9.300a3.900 3.900 0 0 1 0 5.400M18.200 6.700a7.500 7.500 0 0 1 0 10.600"/>'), low: s(horn + '<path d="M15.700 9.300a3.900 3.900 0 0 1 0 5.400"/>'), mute: s(horn + '<path d="m16 9.700 4.600 4.600m0-4.600L16 14.300"/>'),
      airplay: s('<path d="M7.200 16.500H5.500A1.500 1.500 0 0 1 4 15V6.500A1.500 1.500 0 0 1 5.500 5h13A1.500 1.500 0 0 1 20 6.500V15a1.500 1.500 0 0 1-1.500 1.500h-1.700"/><path d="m12 14.300 4.200 5.200H7.800z" fill="currentColor"/>'),
      cast: s('<path d="M4 8.700V7a1.500 1.500 0 0 1 1.500-1.500h13A1.500 1.500 0 0 1 20 7v10a1.500 1.500 0 0 1-1.500 1.500H14"/><path d="M4 12a6.500 6.500 0 0 1 6.500 6.500M4 15.300a3.200 3.200 0 0 1 3.200 3.200"/>'),
      full: s('<path d="M4.500 9V4.500H9M15 4.500h4.500V9M19.500 15v4.500H15M9 19.500H4.500V15"/>', 2.2), small: s('<path d="M9 4.500V9H4.500M19.500 9H15V4.500M15 19.500V15h4.500M4.500 15H9v4.500"/>', 2.2),
      back: s('<path d="M4 5v5h5"/><path d="M4.600 10a8 8 0 1 1-.6 4"/>') + '<i>10</i>', fwd: s('<path d="M20 5v5h-5"/><path d="M19.400 10a8 8 0 1 0 .6 4"/>') + '<i>10</i>' };
  })();
  var clock = function (t) { t = Math.floor(t + 0.05); return Math.floor(t / 60) + ':' + ('0' + t % 60).slice(-2); };
  function Skin(f, o) {
    var v = f.querySelector('video'), K = f._skin = { f: f, v: v }, L = document.createElement('div'), T = 0, drag = null, raf = 0, tapAt = 0, tapSide = 0;
    var touch = !!window.matchMedia && matchMedia('(hover: none)').matches, cap = f.querySelector('.vid__cap'), own = !cap;
    var btn = function (k, name, inner, cls, key) { return '<button type="button" class="yp__b' + (cls ? ' ' + cls : '') + '" data-y="' + k + '" aria-label="' + name + '"' + (key ? ' title="' + name + ' (' + key + ')"' : '') + '>' + inner + '</button>'; };
    var prev = o.go ? btn('prev', 'Previous video', IC.prev) : '', next = o.go ? btn('next', 'Next video', IC.next) : '';
    L.className = 'yp__ui';
    var air = !!v.webkitShowPlaybackTargetPicker, castN = air ? 'AirPlay' : 'Cast';
    L.innerHTML = '<div class="yp__top"><b></b><i></i></div><span class="yp__tv" role="status"></span><span class="yp__wait" aria-hidden="true"></span><span class="yp__flash" aria-hidden="true"></span>' + btn('play', 'Play', IC.play, 'yp__big') +
      '<div class="yp__mid">' + prev + btn('back', 'Back 10 seconds', IC.back) + btn('play', 'Play', IC.play, 'yp__mplay') + btn('fwd', 'Forward 10 seconds', IC.fwd) + next + '</div>' +
      '<div class="yp__bot"><div class="yp__bar" role="slider" tabindex="0" aria-label="Place in the video" aria-valuemin="0"><span class="yp__line"><i class="yp__buf"></i><i class="yp__hov"></i><i class="yp__cur"></i></span><i class="yp__knob"></i><span class="yp__tip" aria-hidden="true"></span></div>' +
      '<div class="yp__row">' + prev + btn('play', 'Play', IC.play, '', 'K') + next + '<span class="yp__vol">' + btn('mute', 'Mute', IC.loud, '', 'M') + '<input type="range" min="0" max="1" step="0.05" aria-label="Volume"></span><span class="yp__time"></span><span class="yp__gap"></span>' +
      '<span class="yp__sp yp__score" hidden>' + btn('score', 'Background score', IC.note, 'yp__note') + '<span class="yp__menu yp__menu--score" role="group" aria-label="Background score" hidden><span class="yp__sct">Background score</span><label class="yp__lev">' + IC.low + '<input type="range" min="0.05" max="1" step="0.05" aria-label="Loudness of the score">' + IC.loud + '</label><span class="yp__scl" role="radiogroup"></span></span></span>' +
      btn('cc', 'Captions', 'CC', 'yp__cc', 'C') + '<span class="yp__sp">' + btn('speed', 'Playback speed', '', 'yp__rate') + '<span class="yp__menu" role="menu" aria-label="Playback speed" hidden>' +
      VRATES.map(function (r) { return '<button type="button" role="menuitemradio" data-r="' + r + '">' + CK_IC + r + '\u00d7</button>'; }).join('') + '</span></span>' + btn('cast', castN + ': play on a TV', air ? IC.airplay : IC.cast, 'yp__cast') + btn('full', 'Full screen', IC.full, '', 'F') + '</div></div>';
    var q = function (c) { return L.querySelector(c); }, each = function (c, fn) { [].forEach.call(L.querySelectorAll(c), fn); };
    var bar = q('.yp__bar'), menu = q('.yp__menu:not(.yp__menu--score)'), smenu = q('.yp__menu--score'), lev = q('.yp__lev input'), vol = q('.yp__vol input'), timeEl = q('.yp__time'), name = function (b, t) { b.setAttribute('aria-label', t); if (b.title) b.title = t + b.title.replace(/^[^(]*/, ' '); };
    if (own) { cap = document.createElement('div'); cap.className = 'vid__cap'; f.appendChild(cap); }
    v.controls = false; f.classList.add('yp', 'is-new'); f.classList.toggle('is-touch', touch); f.appendChild(L);

    // AirPlay or Cast: the button, the search for a TV (K.look) and the state (K.cast)
    var castB = q('.yp__cast'), tv = q('.yp__tv'), looks = false, watchId = null, tvT = 0; castB.hidden = true; castB.title = castN + ': play on a TV';
    var found = function (on) { castB.hidden = !(on || K.cast); }, onAir = function (e) { found(e.availability === 'available'); };
    var say = function (t, ms) { clearTimeout(tvT); tv.innerHTML = t ? (air ? IC.airplay : IC.cast) + esc(t) : ''; if (ms) tvT = setTimeout(function () { say(K.cast ? 'Plays on your TV' : ''); }, ms); };
    // the menu of the score: on or off, which one, how loud
    K.scoreUI = function () {
      if (!SC.list.length) { q('.yp__score').hidden = true; return; }      // the site gave no scores, or the list is on its way
      var it = v._cv, off = vopt.score === 'off', now = off ? 'off' : SC.track().id, b = q('.yp__note'); q('.yp__score').hidden = !(it && it.voice && SC.list.length);
      b.innerHTML = off ? IC.noteoff : IC.note; b.setAttribute('aria-pressed', String(!off)); name(b, off ? 'Background score: off' : 'Background score');
      // a track with a group (Warm piano) and a label (Composed, AI 1) stands in the row of its group; the others stand alone
      var l = [{ id: 'off', name: 'Off' }].concat(K.cast ? [{ id: SC.mix(it).id, name: SC.mix(it).name }] : SC.list), seenG = {}, one = function (x) { return '<button type="button" role="radio" data-sc="' + esc(x.id) + '" aria-checked="' + (x.id === now || K.cast && !off && x.id !== 'off') + '"' + (x.group ? ' aria-label="' + esc(x.group + ', ' + x.label) + '"' : '') + '>' + CK_IC + esc(x.group ? x.label : x.name) + '</button>'; };
      var h = l.map(function (x) {
        if (!x.group) return one(x); if (seenG[x.group]) return ''; seenG[x.group] = 1;
        return '<span class="yp__scg"><b>' + esc(x.group) + '</b><span>' + l.filter(function (y) { return y.group === x.group; }).map(one).join('') + '</span></span>';
      }).join('');
      if (K.cast) h += '<span class="yp__sctv">A TV plays the film with this score. The other scores play on this device.</span>';
      if (K._sch !== h) { K._sch = h; q('.yp__scl').innerHTML = h; }   // not drawn again without a change: the list keeps its place and the focus
      q('.yp__lev').hidden = off || K.cast; lev.value = vopt.level; lev.style.setProperty('--p', vopt.level * 100 + '%'); lev.setAttribute('aria-valuetext', Math.round(vopt.level * 100) + ' percent' + (vopt.level === 0.5 ? ', as in the film' : ''));
    };
    lev.oninput = function () { vopt.level = +lev.value; lev.style.setProperty('--p', vopt.level * 100 + '%'); if (v._sc && SC.v === v) SC.vol(); K.show(); };   // the new loudness is heard at once
    lev.onchange = function () { setScore(null, +lev.value, true); };
    K.cast = false;
    K.look = function (on) {
      if (on === looks || !on && K.cast) return; looks = on;
      if (air) return v[on ? 'addEventListener' : 'removeEventListener']('webkitplaybacktargetavailabilitychanged', onAir);
      var R = v.remote; if (!R || !R.watchAvailability) return;
      if (!on) { if (watchId != null) R.cancelWatchAvailability(watchId).catch(function () {}); watchId = null; return; }
      // a browser that cannot look all the time says NotSupportedError: then the button stays, and a press looks for a TV
      R.watchAvailability(found).then(function (id) { watchId = id; if (!looks) { watchId = null; R.cancelWatchAvailability(id).catch(function () {}); } }, function (e) { found(e.name === 'NotSupportedError'); });
    };
    var casts = function (on) {
      K.soon = false; if (on === K.cast) return; K.cast = on; f.classList.toggle('is-cast', on); castB.setAttribute('aria-pressed', String(on)); if (on) castB.hidden = false;
      var t = castN + (on ? ': change the TV or stop' : ': play on a TV'); castB.setAttribute('aria-label', t); castB.title = t;
      say(on ? 'Plays on your TV' : ''); capMode(); if (own) drawCap(); SC.apply(K); K.scoreUI(); K.show();
    };
    K.toTV = function () {
      // first the film with its score inside, then the TV: a change of the film during the connection can stop it (owner, 27 December 2026)
      if (!K.cast) { K.soon = true; SC.apply(K); setTimeout(function () { if (!K.cast && K.soon) { K.soon = false; SC.apply(K); } }, 30000); }
      if (air) return v.webkitShowPlaybackTargetPicker();
      v.remote.prompt().catch(function (e) { if (e.name !== 'NotAllowedError' && e.name !== 'OperationError') say(e.name === 'NotFoundError' ? 'No TV found in your network' : 'This browser cannot play it on a TV', 4000); });   // NotAllowed: the reader closed the list
    };
    if (air) { v.setAttribute('x-webkit-airplay', 'allow'); v.addEventListener('webkitcurrentplaybacktargetiswirelesschanged', function () { casts(!!v.webkitCurrentPlaybackTargetIsWireless); }); }
    else if (v.remote && v.remote.addEventListener) {
      v.remote.addEventListener('connecting', function () { say('Looks for your TV'); });
      v.remote.addEventListener('connect', function () { casts(true); });
      v.remote.addEventListener('disconnect', function () { casts(false); say(''); });
    }

    // where a pointer is on the picture or on the line, 0 to 1
    var along = function (e, el) { var r = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); };
    // This site: K.part = { from, to } (seconds): the player shows and plays only this chapter
    var len = function () { return K.part ? K.part.to - K.part.from : isFinite(v.duration) && v.duration || 0; }, lo = function () { return K.part ? K.part.from : 0; };
    K.isFull = function () { var e = fsEl(); return !!(fv && fv.K === K) || !!(e && e.contains(f)); };
    K.time = function () {
      var d = len(), t = drag != null ? drag * d : Math.max(0, Math.min(d || 1e9, (v.currentTime || 0) - lo())), b = v.buffered, e = 0, s = clock(t) + ' / ' + clock(d);
      for (var i = 0; i < b.length; i++) if (b.start(i) <= t + lo() + 0.5 && b.end(i) - lo() > e) e = b.end(i) - lo();
      bar.style.setProperty('--at', d ? Math.min(1, t / d) : 0); bar.style.setProperty('--buf', d ? Math.min(1, e / d) : 0);
      if (timeEl.textContent !== s) { timeEl.textContent = s; bar.setAttribute('aria-valuemax', String(Math.floor(d))); bar.setAttribute('aria-valuenow', String(Math.floor(t))); bar.setAttribute('aria-valuetext', clock(t) + ' of ' + clock(d)); }
    };
    var run = function () { raf = 0; K.time(); if (!v.paused && f.classList.contains('is-ui')) raf = requestAnimationFrame(run); };   // the line moves smoothly while it shows
    K.state = function () {
      var w = v.ended ? 'Play again' : v.paused ? 'Play' : 'Pause';
      each('[data-y="play"]', function (b) { if (b.getAttribute('aria-label') !== w) { name(b, w); b.innerHTML = v.ended ? IC.again : v.paused ? IC.play : IC.pause; } });
      f.classList.toggle('is-end', v.ended);
    };
    K.show = function () { clearTimeout(T); K.look(true); f.classList.add('is-ui'); if (o.ui) o.ui(true); if (!raf) run(); T = setTimeout(K.hide, touch ? 3000 : 2500); };
    K.hide = function (now) {
      clearTimeout(T);
      if (now !== true) {
        if (v.paused || K.cast || drag != null) return;   // it stays; play and the end of the drag start the clock again
        if (!menu.hidden || !smenu.hidden || (o.hold && o.hold()) || q(':focus-visible') || (!touch && q('.yp__row:hover, .yp__bar:hover'))) { T = setTimeout(K.hide, 1000); return; }
      }
      menu.hidden = smenu.hidden = true; f.classList.remove('is-ui'); if (o.ui) o.ui(false);
    };
    var flash = function (inner, side) { var x = q('.yp__flash'); x.className = 'yp__flash'; void x.offsetWidth; x.innerHTML = inner; x.className = 'yp__flash is-on' + (side < 0 ? ' is-l' : side > 0 ? ' is-r' : ''); };
    K.toggle = function (quiet) {
      skLast = K;
      if (v.paused || v.ended) { if (v.ended || K.part && v.currentTime >= K.part.to - 0.2) v.currentTime = lo(); var p = v.play(); if (p && p.catch) p.catch(function () {}); SC.sync(v, 'press'); } else v.pause();
      if (!quiet && !f.classList.contains('is-new')) flash(v.paused ? IC.pause : IC.play);
    };
    K.skip = function (s) { v.currentTime = Math.max(lo(), Math.min(lo() + (len() || 1) - 0.25, v.currentTime + s)); flash(s < 0 ? IC.back : IC.fwd, s); K.show(); };
    K.mute = function () { v.muted = !v.muted; if (!v.muted && !v.volume) v.volume = 0.5; K.show(); };
    K.full = function () {
      if (fv && fv.K === K) return fvClose();
      if (K.isFull()) return fsLeave();
      if (v.webkitDisplayingFullscreen) return v.webkitExitFullscreen();
      if (!FS_OK) return fvOpen(K);
      if (o.full) o.full(); else fsAsk(f, function () { fvOpen(K); });
    };
    K.sync = function () {   // the state that other things change: full screen, the name, the videos beside it, the captions, the speed
      var full = K.isFull(), r = v.defaultPlaybackRate || 1;
      f.classList.toggle('is-full', full); each('[data-y="full"]', function (b) { b.innerHTML = full ? IC.small : IC.full; name(b, full ? 'Leave full screen' : 'Full screen'); });
      q('.yp__top b').textContent = v.afzName || '';
      if (o.go) { each('[data-y="prev"]', function (b) { b.disabled = !o.can(-1); }); each('[data-y="next"]', function (b) { b.disabled = !o.can(1); }); }
      q('.yp__cc').setAttribute('aria-pressed', String(vopt.caps === 'on'));
      q('.yp__rate').textContent = r + '\u00d7'; each('[data-r]', function (b) { b.setAttribute('aria-checked', String(+b.dataset.r === r)); });
      capMode(); if (own) drawCap(); K.scoreUI();
    };
    // a concept video has its captions in a track: the page draws them, as it does for a lesson video, so they can move up for the controls
    function drawCap() {
      var tr = v.querySelector('track'), t = tr && tr.track, c = vopt.caps === 'on' && t && t.activeCues && t.activeCues[0], s = c ? (c.getCueAsHTML ? c.getCueAsHTML().textContent : c.text) : '';
      if (K.said !== s) { K.said = s; cap.innerHTML = s ? '<span>' + esc(s) + '</span>' : ''; }
    }
    // hidden: the cues load and run, and the page draws them. In Apple's own full screen of a video (two fingers can open it) the page can draw nothing, so the phone shows them. With AirPlay the track shows too, for the TV; the page hides that copy (player.css) and keeps its own
    var capMode = function () { var tr = own && v.querySelector('track'); if (tr && tr.track) tr.track.mode = (v.webkitDisplayingFullscreen && !fsEl() || air && K.cast) && vopt.caps === 'on' ? 'showing' : 'hidden'; };
    K.track = function (tr) { capMode(); tr.track.addEventListener('cuechange', drawCap); };
    ['webkitbeginfullscreen', 'webkitendfullscreen'].forEach(function (ev) { v.addEventListener(ev, function () { capMode(); K.sync(); K.show(); }); });

    L.addEventListener('click', function (e) {
      var b = e.target.closest('[data-y]'), r = e.target.closest('[data-r]'), k = b && b.dataset.y; skLast = K;
      var sc = e.target.closest('[data-sc]'); if (e.target.closest('.yp__menu--score') && !sc) return K.show();
      if (sc) { setScore(K.cast && sc.dataset.sc !== 'off' ? vopt.last || sc.dataset.sc : sc.dataset.sc); return K.show(); }
      if (e.detail && b) b.blur();   // a press with a pointer leaves no focus, so Space plays and pauses again
      if (r) { menu.hidden = true; o.rate.set(+r.dataset.r); return K.show(); }
      if (k !== 'score' && !smenu.hidden) { smenu.hidden = true; if (!b) return K.show(); }
      if (k !== 'speed' && !menu.hidden) { menu.hidden = true; if (!b) return K.show(); }
      if (!b) {
        if (e.target.closest('.yp__bot')) return;
        if (!touch || f.classList.contains('is-new')) return K.toggle();
        var x = along(e, f), side = x < 0.36 ? -1 : x > 0.64 ? 1 : 0, now = Date.now(), twice = side && side === tapSide && now - tapAt < 350;
        tapAt = now; tapSide = side;
        if (twice) return K.skip(side * 10);
        return f.classList.contains('is-ui') ? K.hide(true) : K.show();
      }
      if (k === 'play') K.toggle(true);
      else if (k === 'back' || k === 'fwd') return K.skip(k === 'back' ? -10 : 10);
      else if (k === 'prev' || k === 'next') o.go(k === 'next' ? 1 : -1);
      else if (k === 'mute') K.mute();
      else if (k === 'cc') setCaps(vopt.caps !== 'on');
      else if (k === 'speed') { f.classList.toggle('is-low', f.clientHeight < 290); menu.hidden = !menu.hidden; }
      else if (k === 'score') { f.classList.toggle('is-low', f.clientHeight < 290); smenu.style.maxHeight = Math.max(100, f.clientHeight - 66) + 'px'; smenu.hidden = !smenu.hidden; }
      else if (k === 'cast') K.toTV();
      else return K.full();
      K.show();
    });
    L.addEventListener('dblclick', function (e) { if (!touch && !e.target.closest('.yp__row, .yp__bar, button')) { e.preventDefault(); K.full(); } });
    f.addEventListener('pointerdown', function (e) { touch = e.pointerType !== 'mouse'; f.classList.toggle('is-touch', touch); }, true);
    f.addEventListener('pointermove', function (e) { if (e.pointerType === 'mouse') K.show(); });
    f.addEventListener('pointerleave', function (e) { if (e.pointerType === 'mouse' && !v.paused) { clearTimeout(T); T = setTimeout(K.hide, 350); } });
    f.addEventListener('focusin', function () { if (q(':focus-visible')) K.show(); });
    // the line: a tip with the time follows the pointer; the video goes there when the pointer lets go
    var tip = function (x) { bar.style.setProperty('--tip', x); q('.yp__tip').textContent = clock(x * len()); };
    bar.addEventListener('pointerdown', function (e) { if (e.button) return; e.preventDefault(); drag = along(e, bar); bar.classList.add('is-drag'); try { bar.setPointerCapture(e.pointerId); } catch (x) {} tip(drag); K.time(); K.show(); });
    bar.addEventListener('pointerenter', function (e) { tip(along(e, bar)); });
    bar.addEventListener('pointermove', function (e) { var x = along(e, bar); tip(x); if (drag != null) { drag = x; K.time(); } });
    var drop = function (go) { if (drag == null) return; var x = drag; bar.classList.remove('is-drag'); if (go && len()) v.currentTime = lo() + Math.min(x * len(), len() - 0.25); drag = null; K.time(); K.show(); };
    bar.addEventListener('pointerup', function (e) { if (drag != null) drag = along(e, bar); drop(true); }); bar.addEventListener('pointercancel', function () { drop(false); });
    vol.oninput = function () { v.muted = false; v.volume = +vol.value; store.set('afz-vol', v.volume); K.show(); };
    vol.addEventListener('pointerup', function () { vol.blur(); });   // Space and the letter keys work again after the mouse
    var volUI = function () { var x = v.muted ? 0 : v.volume, b = q('[data-y="mute"]'); vol.value = x; vol.style.setProperty('--p', x * 100 + '%'); b.innerHTML = !x ? IC.mute : x < 0.5 ? IC.low : IC.loud; name(b, x ? 'Mute' : 'Sound on'); };
    v.volume = Math.max(0, Math.min(1, +store.get('afz-vol', 1))); volUI(); v.addEventListener('volumechange', volUI);
    v.addEventListener('play', function () { skLast = K; f.classList.remove('is-new'); K.state(); K.show(); });
    v.addEventListener('pause', function () { K.state(); if (!v.ended) K.show(); });
    v.addEventListener('ended', function () { setTimeout(function () { if (v.ended) { K.state(); K.show(); } }, 120); });   // not when the next video starts at once
    v.addEventListener('emptied', function () { if (v.paused && !v._swap) f.classList.add('is-new'); if (own) drawCap(); });
    ['playing', 'seeked'].forEach(function (ev) { v.addEventListener(ev, function () { SC.sync(v, true); }); });
    ['pause', 'waiting', 'seeking', 'ended', 'emptied'].forEach(function (ev) { v.addEventListener(ev, function () { if (v._sc) SC.sync(v); }); });
    ['timeupdate', 'volumechange'].forEach(function (ev) { v.addEventListener(ev, function () { if (v._sc && SC.v === v) SC.vol(); }); });
    v.addEventListener('waiting', function () { f.classList.add('is-wait'); });
    ['playing', 'canplay', 'pause', 'emptied'].forEach(function (ev) { v.addEventListener(ev, function () { f.classList.remove('is-wait'); }); });
    ['loadedmetadata', 'durationchange', 'timeupdate', 'seeked', 'progress'].forEach(function (ev) { v.addEventListener(ev, function () { if (!raf) K.time(); if (own) drawCap(); }); });
    v.addEventListener('timeupdate', function () { if (K.part && !v.paused && v.currentTime >= K.part.to) { v.pause(); v.currentTime = K.part.to; } });   // This site: the end of the chapter
    v.addEventListener('ratechange', K.sync);
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { if (!fv) K.seen = es[es.length - 1].isIntersecting; if (!fv && !K.seen) K.look(false); }, { threshold: 0.4 }).observe(f);
    SK.push(K); K.sync(); K.time(); return K;
  }
  // Full screen where a page box cannot have it: the frame over the whole window, the way the phone is held, with our controls and the name.
  // An iPhone always gets this one (owner, 2026-12-23): the full screen that Safari and Chrome give there to a <video> has the controls of Apple.
  // From the Home Screen (APP) there are no browser bars. In a tab they stay, so the page behind may scroll: a swipe makes the bar of the
  // browser small, and a black page makes it black. An ancestor with a transform or a containment would hold the frame back: they are free of it.
  function fvOpen(K, turned) {
    if (fv) return; fv = { K: K, turned: !!turned, y: window.scrollY, h: window.innerHeight, w: window.innerWidth };
    var bars = !APP && matchMedia('(pointer: coarse)').matches, n = +store.get('vp-swipe', 0) || 0, hint = bars && IPHONE && n < 3;
    for (var a = K.f.parentElement; a && a !== document.documentElement; a = a.parentElement) a.classList.add('fv-free');
    K.f.classList.add('fv-on'); document.documentElement.classList.add('fv-lock'); document.documentElement.classList.toggle('fv-bars', bars); fvEdge(true); K.sync();
    K.f.querySelector('.yp__top i').textContent = hint ? 'Swipe up for a smaller browser bar' : ''; if (hint) store.set('vp-swipe', n + 1);
    if (turned && !K.v.paused) K.hide(true); else K.show();
  }
  // the picture may use the edges of the screen, also beside the camera; the controls keep clear of them (safe-area in the style)
  function fvEdge(on) {
    var m = document.querySelector('meta[name="viewport"]'), t = document.getElementById('fvDark'); if (m) m.content = m.content.replace(/, viewport-fit=cover/, '') + (on ? ', viewport-fit=cover' : '');
    if (on && !t) { t = document.createElement('meta'); t.id = 'fvDark'; t.name = 'theme-color'; t.content = '#000000'; document.head.appendChild(t); } else if (!on && t) t.remove();
  }
  // the bar got smaller: the hint did its work
  window.addEventListener('resize', function () {
    if (!fv) return; var h = window.innerHeight, w = window.innerWidth;
    if (w === fv.w && h > fv.h + 20) { fv.K.f.querySelector('.yp__top i').textContent = ''; store.set('vp-swipe', 3); }
    if (w !== fv.w || h < fv.h) { fv.w = w; fv.h = h; }
  });
  function fvClose() {
    if (!fv) return; var f = fv.K.f, K = fv.K, y = fv.y; fv = null;
    f.classList.remove('fv-on'); document.documentElement.classList.remove('fv-lock', 'fv-bars'); fvEdge(false);
    [].forEach.call(document.querySelectorAll('.fv-free'), function (x) { x.classList.remove('fv-free'); });
    K.sync(); K.show(); window.scrollTo(0, y); var r = f.getBoundingClientRect(); if (r.top < 0 || r.bottom > window.innerHeight) f.scrollIntoView({ block: 'center' });
  }
  // A phone that turns to its side while a video plays opens the view over the window, and turning back closes it
  var onTurn = function () {
    if (upright.matches) { if (fv && fv.turned) fvClose(); return; }
    if (fv || fsEl() || SK.some(function (K) { return K.v.webkitDisplayingFullscreen; }) || Math.min(screen.width, screen.height) > 500 || !matchMedia('(pointer: coarse)').matches) return;
    SK.some(function (K) { if (!K.v.paused && !K.v.ended && K.seen !== false) { fvOpen(K, true); return true; } });
  };
  if (upright.addEventListener) upright.addEventListener('change', onTurn); else if (upright.addListener) upright.addListener(onTurn);
  // v.afzName is the name of the video that a player plays now: for the controls, the lock screen and the media controls of the phone
  function nameVideo(v, name) {
    var first = v.afzName === undefined; v.afzName = name; SK.forEach(function (K) { if (K.v === v) K.sync(); });
    if (first) v.addEventListener('play', function () { if (window.MediaMetadata && navigator.mediaSession) navigator.mediaSession.metadata = new MediaMetadata({ title: v.afzName, artist: O.site, artwork: v.poster ? [{ src: v.poster, sizes: '1280x720', type: 'image/jpeg' }] : [] }); });
  }

  // Space and K: play or pause. J, L and the arrows: 10 s. F: full screen. C: captions. M: sound. The player with the focus, else the one that plays, else the last one used.
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && fv) { e.preventDefault(); return fvClose(); }   // also with the focus on the sound slider
    if (e.metaKey || e.ctrlKey || e.altKey || (e.target.closest && e.target.closest('input,textarea,select,[contenteditable]'))) return;
    var f = e.target.closest && e.target.closest('.yp'), K = f ? f._skin : SK.filter(function (x) { return !x.v.paused && !x.v.ended; })[0] || skLast, k = e.key.toLowerCase(); if (!K) return;
    var r = K.f.getBoundingClientRect(); if (!f && K.v.paused && (r.bottom < 60 || r.top > innerHeight - 60)) return;
    if (k === ' ' ? !e.target.closest('button, a, summary') : k === 'k') K.toggle();
    else if (k === 'j' || k === 'arrowleft') K.skip(-10); else if (k === 'l' || k === 'arrowright') K.skip(10);
    else if (k === 'f') K.full(); else if (k === 'c') { setCaps(vopt.caps !== 'on'); K.show(); } else if (k === 'm') K.mute(); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);

  // This site: the Style menu shows and changes the same score as the note button. onScore: the page follows a change in the player
  var onScore = null, tellScore = function () { if (onScore) onScore(); };
  window.VideoPlayer = { setCaptions: setCaps, score: { on: function () { return vopt.score !== 'off'; }, level: function () { return vopt.level; }, follow: function (f) { onScore = f; },
    set: function (on, level) { if (level != null) setScore(null, level, true); else if (on !== (vopt.score !== 'off')) setScore(on ? vopt.last || (SC.list.filter(function (x) { return x['default']; })[0] || { id: 'default' }).id : 'off'); } },
  playlist: function (frame, items, o) {
    o = o || {}; SK = SK.filter(function (x) { return x.f.isConnected; }); if (skLast && !skLast.f.isConnected) skLast = null; if (o.site) O.site = o.site; if (o.scores) O.scores = o.scores; if (Array.isArray(O.scores)) SC.list = O.scores; else if (O.scores) SC.load();
    var v = frame.querySelector('video'), at = -1, rate = +store.get('vp-rate', 1) || 1, tr = document.createElement('track'), K;
    var setRate = function (r) { v.defaultPlaybackRate = v.playbackRate = r; }; setRate(rate);
    K = Skin(frame, Object.assign({ rate: { set: function (r) { store.set('vp-rate', r); rate = r; setRate(r); K.sync(); } } }, items.length > 1 ? { go: function (d) { open(at + d, true); }, can: function (d) { return !!items[at + d]; } } : {}));
    tr.kind = 'captions'; tr.srclang = o.lang || 'en'; tr.label = 'Captions'; v.appendChild(tr); K.track(tr);
    function open(i, play) {
      var it = items[i]; if (!it) return; at = i;
      if (it.vtt) tr.setAttribute('src', it.vtt); else tr.removeAttribute('src');
      v.setAttribute('poster', it.poster || ''); v._cv = it; v._quiet = SC.quiet(K, it); SC.pick(K); v.setAttribute('src', v._quiet ? it.voice : it.src); setRate(rate); nameVideo(v, it.name); K.scoreUI(); if (o.onChange) o.onChange(i, it);
      if (play) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    }
    v.addEventListener('play', function () { SK.forEach(function (x) { if (x !== K) x.v.pause(); }); });
    v.addEventListener('ended', function () { if (o.onEnd) o.onEnd(items[at]); if (items[at + 1]) open(at + 1, true); });
    open(o.start || 0, false); return { video: v, open: open, at: function () { return at; }, skin: K, stop: function () { v.pause(); SC.stop(v); },
      part: function (c) { K.part = c || null; frame.classList.toggle('is-part', !!c); K.time(); } };
  } };
})();
