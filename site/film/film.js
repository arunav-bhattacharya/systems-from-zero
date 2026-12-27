/* The page of a lesson with a film: one film with chapters, one chapter for each part of the page. The page loads this file only for such a lesson
   (site/build.py, film_assets). One player for the page: it moves into the part whose chapter plays. The app draws a page again after some clicks,
   so the frame of the player is kept here and goes back to its place. The form comes from AI Engineer from zero (redo/site/parts.js). */
(function () {
  'use strict';
  var SP = null, calm = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (s, r) { return (r || document).querySelector(s); }, $$ = function (s, r) { return [].slice.call((r || document).querySelectorAll(s)); };
  var mss = function (t) { t = Math.round(t); return Math.floor(t / 60) + ':' + ('0' + t % 60).slice(-2); };
  function view(e) { e.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' }); }

  function make(id, F, name, site) {
    var fr = document.createElement('div'); fr.className = 'cvid__frame'; fr.innerHTML = '<video controls preload="metadata" playsinline></video>';
    var P = { id: id, F: F, fr: fr, place: 'top' };
    P.pl = window.VideoPlayer.playlist(fr, [{ src: F.src, poster: F.poster, vtt: F.vtt, name: name, voice: F.voice, mix: F.mix }], { site: site, scores: F.scores });
    P.v = P.pl.video;
    P.v.addEventListener('timeupdate', function () { mark(P); }); P.v.addEventListener('play', function () { mark(P); var a = $('#listen audio'); if (a) a.pause(); });
    P.v.addEventListener('loadedmetadata', function () {      // the borders of the chapters on the line of the player
      var l = $('.yp__line', fr); if (!l || $('.yp__tick', l)) return;
      F.chapters.slice(1).forEach(function (c) { var t = document.createElement('i'); t.className = 'yp__tick'; t.style.left = 100 * c.from / P.v.duration + '%'; l.appendChild(t); });
    });
    return P;
  }
  function mark(P) {
    var t = P.v.currentTime, C = P.F.chapters, now = 0; C.forEach(function (c, i) { if (t >= c.from - .3) now = i; });
    var top = P.place === 'top' && !P.fr.classList.contains('is-new');
    $$('.chap').forEach(function (b, i) { if (top && i === now) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current'); });
  }
  // the frame goes to the place that it has now: under the list, or into a part
  function put(P) {
    var box = P.place === 'top' ? $('#park') : $('.slot[data-ch="' + P.place + '"]'); if (!box) return;
    $$('.slot.is-on').forEach(function (x) { if (x !== box) x.classList.remove('is-on'); });
    if (P.fr.parentNode !== box) { var on = !P.v.paused && !P.v.ended; box.insertBefore(P.fr, box.firstChild); if (on) { var p = P.v.play(); if (p && p.catch) p.catch(function () {}); } }
    if (P.place !== 'top') box.classList.add('is-on');
    var c = P.place === 'top' ? null : P.F.chapters[P.place]; P.pl.skin.part = c; P.fr.classList.toggle('is-part', !!c); P.pl.skin.time(); mark(P);
  }
  function start(P, i) {
    var go = function () { P.v.currentTime = P.F.chapters[i].from; mark(P); };
    if (P.v.readyState) go(); else P.v.addEventListener('loadedmetadata', go, { once: true });
    var p = P.v.play(); if (p && p.catch) p.catch(function () {});
    var r = P.fr.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight) view(P.fr);
  }
  document.addEventListener('click', function (e) {
    var b = SP && e.target.closest && e.target.closest('[data-film]'); if (!b) return; var i = +b.dataset.i;
    if (b.dataset.film === 'top') { SP.v.pause(); SP.place = 'top'; put(SP); start(SP, i); return; }
    SP.v.pause(); SP.place = i; put(SP); start(SP, i); if (b.dataset.film === 'next') view($('#s' + SP.F.chapters[i].part));
  });

  // Listen to this lesson: the voice of the film as one sound
  function listen(F) {
    var box = $('#listen'); if (!box || !F.audio) return; var a = $('audio', box), b = $('.listen__play', box), r = $('input', box), t = $('.listen__time', box), drag = false;
    var K = 'film-listen-' + F.slug, get = function () { try { return +localStorage.getItem(K) || 0; } catch (x) { return 0; } }, set = function (v) { try { localStorage.setItem(K, v); } catch (x) {} };
    var show = function () { var d = F.secs, c = drag ? r.value / 1000 * d : a.currentTime || get(); if (!drag) r.value = Math.round(1000 * c / d); r.style.setProperty('--p', r.value / 10 + '%'); t.textContent = mss(c) + ' / ' + mss(d); };
    var ready = function () { if (!a.getAttribute('src')) { var at = get(); a.src = F.audio; if (at && at < F.secs - 5) a.addEventListener('loadedmetadata', function () { a.currentTime = at; }, { once: true }); } };
    b.onclick = function () { ready(); if (a.paused) { if (SP) SP.v.pause(); a.play(); } else a.pause(); };
    r.oninput = function () { drag = true; show(); }; r.onchange = function () { drag = false; ready(); var go = function () { a.currentTime = r.value / 1000 * F.secs; }; if (a.readyState) go(); else a.addEventListener('loadedmetadata', go, { once: true }); };
    ['timeupdate', 'play', 'pause', 'ended'].forEach(function (n) { a.addEventListener(n, function () { if (n === 'timeupdate') set(a.ended ? 0 : a.currentTime); box.classList.toggle('is-playing', !a.paused); b.setAttribute('aria-label', a.paused ? 'Listen to this lesson' : 'Pause'); show(); }); });
    $$('[data-rate]', box).forEach(function (q) { q.onclick = function () { a.defaultPlaybackRate = a.playbackRate = +q.dataset.rate; $$('[data-rate]', box).forEach(function (x) { x.setAttribute('aria-pressed', x === q); }); }; }); show();
  }

  window.FilmPage = {
    mount: function (id, F, name, site) {
      if (F.src && (!SP || SP.id !== id)) { if (SP) SP.v.pause(); SP = make(id, F, name, site); }
      if (F.src) put(SP); listen(F);
    },
    drop: function () { if (SP) SP.v.pause(); }
  };
})();
