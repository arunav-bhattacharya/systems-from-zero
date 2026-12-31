/* player.js: the video player of a learning site, with controls in the picture, on a Mac and on a phone.
   Taken from the site "AI Engineer from zero" (redo/site/app.js, Skin). Style: player.css beside it.

   Page:   <div class="frame"><video controls preload="metadata" playsinline></video></div>   (the controls stay for a page with no script)
   Script: var pl = VideoPlayer.playlist(frame, items, { site: 'My course', start: 0, onChange: function (i, item) {}, onEnd: function (item) {} });
           items: [{ src, poster, vtt, name }]; pl.open(i, play); one item makes a player with no next and previous buttons.
   One <video> plays every item, so full screen stays when the next video starts. */
(function () {
  var O = { site: document.title }, CK_IC = '<svg viewBox="0 0 10 10" aria-hidden="true"><path d="M2.3 5.3 4.2 7.2 7.8 3.1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var esc = function (t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); };
  var store = { get: function (k, d) { try { var v = JSON.parse(localStorage.getItem(k)); return v == null ? d : v; } catch (e) { return d; } }, set: function (k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch (e) {} } };
  var VRATES = [0.85, 0.9, 1, 1.2], vopt = { caps: store.get('vp-caps', 'on') };
  function setCaps(on) { vopt.caps = on ? 'on' : 'off'; store.set('vp-caps', vopt.caps); SK.forEach(function (K) { K.sync(); }); }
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
     An iPhone gives full screen to a <video> only, with its own controls: natOpen. A site that was opened from the Home Screen (APP)
     has no browser bars, so there the frame grows over the whole window and keeps these controls and the name (.fv-on, fvOpen).
     The same view is the last resort where a browser refuses all full screen. */
  var SK = [], skLast = null, fv = null, IPHONE = /iPhone|iPod/.test(navigator.userAgent), APP = navigator.standalone === true || !!window.matchMedia && matchMedia('(display-mode: standalone)').matches, upright = window.matchMedia ? matchMedia('(orientation: portrait)') : { matches: false };
  var IC = (function () {
    var s = function (d, w) { return '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2) + '" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + d + '</svg>'; };
    var f = function (d) { return '<svg viewBox="0 0 24 24" fill="currentColor" aria-hidden="true">' + d + '</svg>'; };
    var next = '<path d="M5.500 6.100v11.800a.8.8 0 0 0 1.260.650l8.300-5.900a.8.8 0 0 0 0-1.300l-8.300-5.900a.8.8 0 0 0-1.260.650z"/><rect x="16.300" y="5.200" width="2.400" height="13.600" rx="1"/>';
    var horn = '<path d="M3.500 9.700v4.600a.9.9 0 0 0 .9.9h3l4.200 3.500a.7.7 0 0 0 1.150-.540V5.840a.7.7 0 0 0-1.150-.540L7.400 8.800h-3a.9.9 0 0 0-.9.9z" fill="currentColor" stroke="none"/>';
    return { play: f('<path d="M7.500 5.300v13.400a.9.9 0 0 0 1.370.770l10.900-6.700a.9.9 0 0 0 0-1.540L8.870 4.530A.9.9 0 0 0 7.500 5.300z"/>'), pause: f('<rect x="6.200" y="5" width="4.200" height="14" rx="1.300"/><rect x="13.600" y="5" width="4.200" height="14" rx="1.300"/>'),
      again: s('<path d="M5 4.500V9.500h5"/><path d="M5.600 9.500a7.500 7.500 0 1 1-1.100 4"/>', 2.2), next: f(next), prev: f('<g transform="matrix(-1 0 0 1 24 0)">' + next + '</g>'),
      loud: s(horn + '<path d="M15.700 9.300a3.900 3.900 0 0 1 0 5.400M18.200 6.700a7.500 7.500 0 0 1 0 10.600"/>'), low: s(horn + '<path d="M15.700 9.300a3.900 3.900 0 0 1 0 5.400"/>'), mute: s(horn + '<path d="m16 9.700 4.600 4.600m0-4.600L16 14.300"/>'),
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
    L.innerHTML = '<div class="yp__top"><b></b></div><span class="yp__wait" aria-hidden="true"></span><span class="yp__flash" aria-hidden="true"></span>' + btn('play', 'Play', IC.play, 'yp__big') +
      '<div class="yp__mid">' + prev + btn('back', 'Back 10 seconds', IC.back) + btn('play', 'Play', IC.play, 'yp__mplay') + btn('fwd', 'Forward 10 seconds', IC.fwd) + next + '</div>' +
      '<div class="yp__bot"><div class="yp__bar" role="slider" tabindex="0" aria-label="Place in the video" aria-valuemin="0"><span class="yp__line"><i class="yp__buf"></i><i class="yp__hov"></i><i class="yp__cur"></i></span><i class="yp__knob"></i><span class="yp__tip" aria-hidden="true"></span></div>' +
      '<div class="yp__row">' + prev + btn('play', 'Play', IC.play, '', 'K') + next + '<span class="yp__vol">' + btn('mute', 'Mute', IC.loud, '', 'M') + '<input type="range" min="0" max="1" step="0.05" aria-label="Volume"></span><span class="yp__time"></span><span class="yp__gap"></span>' +
      btn('cc', 'Captions', 'CC', 'yp__cc', 'C') + '<span class="yp__sp">' + btn('speed', 'Playback speed', '', 'yp__rate') + '<span class="yp__menu" role="menu" aria-label="Playback speed" hidden>' +
      VRATES.map(function (r) { return '<button type="button" role="menuitemradio" data-r="' + r + '">' + CK_IC + r + '\u00d7</button>'; }).join('') + '</span></span>' + btn('full', 'Full screen', IC.full, '', 'F') + '</div></div>';
    var q = function (c) { return L.querySelector(c); }, each = function (c, fn) { [].forEach.call(L.querySelectorAll(c), fn); };
    var bar = q('.yp__bar'), menu = q('.yp__menu'), vol = q('.yp__vol input'), timeEl = q('.yp__time'), name = function (b, t) { b.setAttribute('aria-label', t); if (b.title) b.title = t + b.title.replace(/^[^(]*/, ' '); };
    if (own) { cap = document.createElement('div'); cap.className = 'vid__cap'; f.appendChild(cap); }
    v.controls = false; f.classList.add('yp', 'is-new'); f.classList.toggle('is-touch', touch); f.appendChild(L);

    // where a pointer is on the picture or on the line, 0 to 1
    var along = function (e, el) { var r = el.getBoundingClientRect(); return Math.max(0, Math.min(1, (e.clientX - r.left) / r.width)); };
    var len = function () { return isFinite(v.duration) && v.duration || 0; };
    K.isFull = function () { var e = fsEl(); return !!(fv && fv.K === K) || !!(e && e.contains(f)); };
    K.time = function () {
      var d = len(), t = drag != null ? drag * d : v.currentTime || 0, b = v.buffered, e = 0, s = clock(t) + ' / ' + clock(d);
      for (var i = 0; i < b.length; i++) if (b.start(i) <= t + 0.5 && b.end(i) > e) e = b.end(i);
      bar.style.setProperty('--at', d ? Math.min(1, t / d) : 0); bar.style.setProperty('--buf', d ? Math.min(1, e / d) : 0);
      if (timeEl.textContent !== s) { timeEl.textContent = s; bar.setAttribute('aria-valuemax', String(Math.floor(d))); bar.setAttribute('aria-valuenow', String(Math.floor(t))); bar.setAttribute('aria-valuetext', clock(t) + ' of ' + clock(d)); }
    };
    var run = function () { raf = 0; K.time(); if (!v.paused && f.classList.contains('is-ui')) raf = requestAnimationFrame(run); };   // the line moves smoothly while it shows
    K.state = function () {
      var w = v.ended ? 'Play again' : v.paused ? 'Play' : 'Pause';
      each('[data-y="play"]', function (b) { if (b.getAttribute('aria-label') !== w) { name(b, w); b.innerHTML = v.ended ? IC.again : v.paused ? IC.play : IC.pause; } });
      f.classList.toggle('is-end', v.ended);
    };
    K.show = function () { clearTimeout(T); f.classList.add('is-ui'); if (o.ui) o.ui(true); if (!raf) run(); T = setTimeout(K.hide, touch ? 3000 : 2500); };
    K.hide = function (now) {
      clearTimeout(T);
      if (now !== true) {
        if (v.paused || drag != null) return;   // it stays; play and the end of the drag start the clock again
        if (!menu.hidden || (o.hold && o.hold()) || q(':focus-visible') || (!touch && q('.yp__row:hover, .yp__bar:hover'))) { T = setTimeout(K.hide, 1000); return; }
      }
      menu.hidden = true; f.classList.remove('is-ui'); if (o.ui) o.ui(false);
    };
    var flash = function (inner, side) { var x = q('.yp__flash'); x.className = 'yp__flash'; void x.offsetWidth; x.innerHTML = inner; x.className = 'yp__flash is-on' + (side < 0 ? ' is-l' : side > 0 ? ' is-r' : ''); };
    K.toggle = function (quiet) {
      skLast = K;
      if (v.paused || v.ended) { if (v.ended) v.currentTime = 0; var p = v.play(); if (p && p.catch) p.catch(function () {}); } else v.pause();
      if (!quiet && !f.classList.contains('is-new')) flash(v.paused ? IC.pause : IC.play);
    };
    K.skip = function (s) { v.currentTime = Math.max(0, Math.min((len() || 1) - 0.25, v.currentTime + s)); flash(s < 0 ? IC.back : IC.fwd, s); K.show(); };
    K.mute = function () { v.muted = !v.muted; if (!v.muted && !v.volume) v.volume = 0.5; K.show(); };
    K.full = function () {
      if (fv && fv.K === K) return fvClose();
      if (K.isFull()) return fsLeave();
      if (v.webkitDisplayingFullscreen) return v.webkitExitFullscreen();
      if (!FS_OK) return fsElse(K);
      if (o.full) o.full(); else fsAsk(f, function () { fsElse(K); });
    };
    K.sync = function () {   // the state that other things change: full screen, the name, the videos beside it, the captions, the speed
      var full = K.isFull(), r = v.defaultPlaybackRate || 1;
      f.classList.toggle('is-full', full); each('[data-y="full"]', function (b) { b.innerHTML = full ? IC.small : IC.full; name(b, full ? 'Leave full screen' : 'Full screen'); });
      q('.yp__top b').textContent = v.afzName || '';
      if (o.go) { each('[data-y="prev"]', function (b) { b.disabled = !o.can(-1); }); each('[data-y="next"]', function (b) { b.disabled = !o.can(1); }); }
      q('.yp__cc').setAttribute('aria-pressed', String(vopt.caps === 'on'));
      q('.yp__rate').textContent = r + '\u00d7'; each('[data-r]', function (b) { b.setAttribute('aria-checked', String(+b.dataset.r === r)); });
      if (own) drawCap();
    };
    // a concept video has its captions in a track: the page draws them, as it does for a lesson video, so they can move up for the controls
    function drawCap() {
      var tr = v.querySelector('track'), t = tr && tr.track, c = vopt.caps === 'on' && t && t.activeCues && t.activeCues[0], s = c ? (c.getCueAsHTML ? c.getCueAsHTML().textContent : c.text) : '';
      if (K.said !== s) { K.said = s; cap.innerHTML = s ? '<span>' + esc(s) + '</span>' : ''; }
    }
    // hidden: the cues load and run, and the page draws them. In the full screen of an iPhone (natOpen) the page can draw nothing, so the phone shows them
    var capMode = function () { var tr = own && v.querySelector('track'); if (tr && tr.track) tr.track.mode = v.webkitDisplayingFullscreen && !fsEl() && vopt.caps === 'on' ? 'showing' : 'hidden'; };
    K.track = function (tr) { capMode(); tr.track.addEventListener('cuechange', drawCap); };
    ['webkitbeginfullscreen', 'webkitendfullscreen'].forEach(function (ev) { v.addEventListener(ev, function () { capMode(); K.sync(); K.show(); }); });

    L.addEventListener('click', function (e) {
      var b = e.target.closest('[data-y]'), r = e.target.closest('[data-r]'), k = b && b.dataset.y; skLast = K;
      if (e.detail && b) b.blur();   // a press with a pointer leaves no focus, so Space plays and pauses again
      if (r) { menu.hidden = true; o.rate.set(+r.dataset.r); return K.show(); }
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
      else if (k === 'speed') menu.hidden = !menu.hidden;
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
    var drop = function (go) { if (drag == null) return; var x = drag; bar.classList.remove('is-drag'); if (go && len()) v.currentTime = Math.min(x * len(), len() - 0.25); drag = null; K.time(); K.show(); };
    bar.addEventListener('pointerup', function (e) { if (drag != null) drag = along(e, bar); drop(true); }); bar.addEventListener('pointercancel', function () { drop(false); });
    vol.oninput = function () { v.muted = false; v.volume = +vol.value; store.set('afz-vol', v.volume); K.show(); };
    vol.addEventListener('pointerup', function () { vol.blur(); });   // Space and the letter keys work again after the mouse
    var volUI = function () { var x = v.muted ? 0 : v.volume, b = q('[data-y="mute"]'); vol.value = x; vol.style.setProperty('--p', x * 100 + '%'); b.innerHTML = !x ? IC.mute : x < 0.5 ? IC.low : IC.loud; name(b, x ? 'Mute' : 'Sound on'); };
    v.volume = Math.max(0, Math.min(1, +store.get('afz-vol', 1))); volUI(); v.addEventListener('volumechange', volUI);
    v.addEventListener('play', function () { skLast = K; f.classList.remove('is-new'); K.state(); K.show(); });
    v.addEventListener('pause', function () { K.state(); if (!v.ended) K.show(); });
    v.addEventListener('ended', function () { setTimeout(function () { if (v.ended) { K.state(); K.show(); } }, 120); });   // not when the next video starts at once
    v.addEventListener('emptied', function () { if (v.paused) f.classList.add('is-new'); if (own) drawCap(); });
    v.addEventListener('waiting', function () { f.classList.add('is-wait'); });
    ['playing', 'canplay', 'pause', 'emptied'].forEach(function (ev) { v.addEventListener(ev, function () { f.classList.remove('is-wait'); }); });
    ['loadedmetadata', 'durationchange', 'timeupdate', 'seeked', 'progress'].forEach(function (ev) { v.addEventListener(ev, function () { if (!raf) K.time(); if (own) drawCap(); }); });
    v.addEventListener('ratechange', K.sync);
    if (window.IntersectionObserver) new IntersectionObserver(function (es) { if (!fv) K.seen = es[es.length - 1].isIntersecting; }, { threshold: 0.4 }).observe(f);
    SK.push(K); K.sync(); K.time(); return K;
  }
  // Full screen where a page box cannot have it. Safari and Chrome on an iPhone give it only to a <video>: no bars, the picture turns with
  // the phone, and the controls are those of the phone. It stays open for the next video, because the <video> stays (WebKit leaves it when
  // the element leaves the page). quiet: only this full screen, or none. The phone also permits it with no touch, after one touch that played the video.
  function natOpen(K, quiet) {
    var v = K.v, on = false, ok = function () { on = true; };
    if (!v.webkitEnterFullscreen) return false;
    v.addEventListener('webkitbeginfullscreen', ok);
    try { v.webkitEnterFullscreen(); } catch (e) { v.removeEventListener('webkitbeginfullscreen', ok); return false; }   // refused, for example before the first data
    setTimeout(function () { v.removeEventListener('webkitbeginfullscreen', ok); if (!on && !v.webkitDisplayingFullscreen && !quiet) fvOpen(K); }, 1000);
    return true;
  }
  function fsElse(K) { if (APP || (FS_OK && !IPHONE) || !natOpen(K)) fvOpen(K); }
  // The frame over the whole window, the way the window is: full screen in the Home Screen app. In a browser its bars stay. An ancestor with a transform
  // or a containment would hold the frame back: they are free of it while the view is open.
  function fvOpen(K, turned) {
    if (fv) return; fv = { K: K, turned: !!turned, y: window.scrollY };
    for (var a = K.f.parentElement; a && a !== document.documentElement; a = a.parentElement) a.classList.add('fv-free');
    K.f.classList.add('fv-on'); document.documentElement.classList.add('fv-lock'); fvEdge(true); K.sync();
    if (turned && !K.v.paused) K.hide(true); else K.show();
  }
  // the picture may use the edges of the screen, also beside the camera; the controls keep clear of them (safe-area in the style)
  function fvEdge(on) { var m = document.querySelector('meta[name="viewport"]'); if (m) m.content = m.content.replace(/, viewport-fit=cover/, '') + (on ? ', viewport-fit=cover' : ''); }
  function fvClose() {
    if (!fv) return; var f = fv.K.f, K = fv.K, y = fv.y; fv = null;
    f.classList.remove('fv-on'); document.documentElement.classList.remove('fv-lock'); fvEdge(false);
    [].forEach.call(document.querySelectorAll('.fv-free'), function (x) { x.classList.remove('fv-free'); });
    K.sync(); K.show(); window.scrollTo(0, y); var r = f.getBoundingClientRect(); if (r.top < 0 || r.bottom > window.innerHeight) f.scrollIntoView({ block: 'center' });
  }
  // A phone that turns to its side while a video plays opens full screen. In a browser on an iPhone it then stays, upright too, until the learner closes it;
  // the view over the window closes when the phone turns back
  var onTurn = function () {
    if (upright.matches) { if (fv && fv.turned) fvClose(); return; }
    if (fv || fsEl() || SK.some(function (K) { return K.v.webkitDisplayingFullscreen; }) || Math.min(screen.width, screen.height) > 500 || !matchMedia('(pointer: coarse)').matches) return;
    SK.some(function (K) { if (!K.v.paused && !K.v.ended && K.seen !== false) { if (IPHONE && !APP) natOpen(K, true); else fvOpen(K, true); return true; } });
  };
  if (upright.addEventListener) upright.addEventListener('change', onTurn); else if (upright.addListener) upright.addListener(onTurn);
  // v.afzName is the name of the video that a player plays now: for the controls, the lock screen and the media controls of the phone
  function nameVideo(v, name) {
    var first = v.afzName === undefined; v.afzName = name; SK.forEach(function (K) { if (K.v === v) K.sync(); });
    if (first) v.addEventListener('play', function () { if (window.MediaMetadata && navigator.mediaSession) navigator.mediaSession.metadata = new MediaMetadata({ title: v.afzName, artist: O.site, artwork: v.poster ? [{ src: v.poster, sizes: '1280x720', type: 'image/jpeg' }] : [] }); });
  }

  // Space and K: play or pause. J, L and the arrows: 10 s. F: full screen. C: captions. M: sound. The player with the focus, else the one that plays, else the last one used.
  document.addEventListener('keydown', function (e) {
    if (e.metaKey || e.ctrlKey || e.altKey || (e.target.closest && e.target.closest('input,textarea,select,[contenteditable]'))) return;
    if (e.key === 'Escape' && fv) { e.preventDefault(); return fvClose(); }
    var f = e.target.closest && e.target.closest('.yp'), K = f ? f._skin : SK.filter(function (x) { return !x.v.paused && !x.v.ended; })[0] || skLast, k = e.key.toLowerCase(); if (!K) return;
    var r = K.f.getBoundingClientRect(); if (!f && K.v.paused && (r.bottom < 60 || r.top > innerHeight - 60)) return;
    if (k === ' ' ? !e.target.closest('button, a, summary') : k === 'k') K.toggle();
    else if (k === 'j' || k === 'arrowleft') K.skip(-10); else if (k === 'l' || k === 'arrowright') K.skip(10);
    else if (k === 'f') K.full(); else if (k === 'c') { setCaps(vopt.caps !== 'on'); K.show(); } else if (k === 'm') K.mute(); else return;
    e.preventDefault(); e.stopImmediatePropagation();
  }, true);

  window.VideoPlayer = { setCaptions: setCaps, playlist: function (frame, items, o) {
    o = o || {}; if (o.site) O.site = o.site;
    var v = frame.querySelector('video'), at = -1, rate = +store.get('vp-rate', 1) || 1, tr = document.createElement('track'), K;
    var setRate = function (r) { v.defaultPlaybackRate = v.playbackRate = r; }; setRate(rate);
    K = Skin(frame, Object.assign({ rate: { set: function (r) { store.set('vp-rate', r); rate = r; setRate(r); K.sync(); } } }, items.length > 1 ? { go: function (d) { open(at + d, true); }, can: function (d) { return !!items[at + d]; } } : {}));
    tr.kind = 'captions'; tr.srclang = o.lang || 'en'; tr.label = 'Captions'; v.appendChild(tr); K.track(tr);
    function open(i, play) {
      var it = items[i]; if (!it) return; at = i;
      if (it.vtt) tr.setAttribute('src', it.vtt); else tr.removeAttribute('src');
      v.setAttribute('poster', it.poster || ''); v.setAttribute('src', it.src); setRate(rate); nameVideo(v, it.name); if (o.onChange) o.onChange(i, it);
      if (play) { var p = v.play(); if (p && p.catch) p.catch(function () {}); }
    }
    v.addEventListener('play', function () { SK.forEach(function (x) { if (x !== K) x.v.pause(); }); });
    v.addEventListener('ended', function () { if (o.onEnd) o.onEnd(items[at]); if (items[at + 1]) open(at + 1, true); });
    open(o.start || 0, false); return { video: v, open: open, at: function () { return at; } };
  } };
})();
