/* AeroTherm homepage behavior: how-it-works videos, mobile menu, section highlight, landing on #links. */
(function () {
  'use strict';

  var doc = document;
  var root = doc.documentElement;
  var $ = function (sel, ctx) { return (ctx || doc).querySelector(sel); };
  var $$ = function (sel, ctx) { return Array.prototype.slice.call((ctx || doc).querySelectorAll(sel)); };

  /* Interface text set from this file, in the page's language (<html lang>). */
  var LANG = /^ko\b/i.test(root.lang || '') ? 'ko' : 'en';
  var TEXT = {
    en: {
      // [end of the stage in seconds of the comparison clips, title, what happens]
      stages: [
        [0.8, 'Normal operation', 'All five cells are cool.'],
        [1.3, 'Fault', 'The middle cell heats up.'],
        [2.1, 'Venting', 'Heat and infrared rays leave the failing cell.'],
        [2.5, 'Impact', 'Heat reaches the gaps on both sides.'],
        [5.4, 'Spread or hold', 'Neighbors heat up, or stay cool behind the boards.'],
        [6.3, 'Outcome', 'Full-module runaway, or the heat stays in one cell.'],
        [99, 'Reset', 'The sequence returns to the start.']
      ],
      stageMark: '.',
      heroPause: 'Pause video', heroPlay: 'Play video',
      pause: 'Pause', play: 'Play',
      menuOpen: 'Open menu', menuClose: 'Close menu'
    },
    ko: {
      stages: [
        [0.8, '정상 작동', '다섯 개 셀이 모두 정상 온도입니다.'],
        [1.3, '고장 발생', '가운데 셀이 가열됩니다.'],
        [2.1, '벤팅', '고장 난 셀에서 열과 적외선이 방출됩니다.'],
        [2.5, '도달', '열이 양쪽 셀 사이 틈에 도달합니다.'],
        [5.4, '확산 또는 차단', '이웃 셀이 가열되거나, 보드 뒤에서 온도를 유지합니다.'],
        [6.3, '결과', '모듈 전체가 열폭주에 이르거나, 열이 셀 하나에 머뭅니다.'],
        [99, '처음으로', '처음 장면으로 돌아갑니다.']
      ],
      stageMark: ':',
      heroPause: '영상 일시정지', heroPlay: '영상 재생',
      pause: '일시정지', play: '재생',
      menuOpen: '메뉴 열기', menuClose: '메뉴 닫기'
    }
  }[LANG];

  var motionQuery = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var reduced = !!(motionQuery && motionQuery.matches);
  root.classList.toggle('reduced-motion', reduced);

  /* ------------------------------------------------------------------
   * How-it-works videos: the hero loop and the two comparison clips (3D renders).
   * Without JavaScript, or with reduced motion, each video shows its poster, a still of the
   * key moment, and nothing is downloaded. Otherwise a video loads as it nears the screen and
   * plays only while visible. With Save-Data on, videos start paused behind their play button.
   * ------------------------------------------------------------------ */
  var saveData = !!(navigator.connection && navigator.connection.saveData);
  var motionListeners = [];

  var STAGES = TEXT.stages;
  function stageAt(t) {
    for (var i = 0; i < STAGES.length; i++) if (t < STAGES[i][0]) return STAGES[i];
    return STAGES[STAGES.length - 1];
  }

  function loadVideo(v) {
    if (v.getAttribute('preload') !== 'auto') { v.setAttribute('preload', 'auto'); v.load(); }
  }
  function playVideo(v) {
    var p = v.play();
    if (p && p.catch) p.catch(function () {});   // playback refused: the poster stays and the button still works
  }
  function showPoster(v) {
    // Reduced motion turned on after a video started: reloading without preload puts the poster back.
    if (v.getAttribute('preload') === 'auto') { v.pause(); v.setAttribute('preload', 'none'); v.load(); }
  }
  function watchVisible(el, cb) {
    if (!('IntersectionObserver' in window)) { cb(true); return; }
    new IntersectionObserver(function (entries) {
      cb(entries[entries.length - 1].isIntersecting);
    }, { rootMargin: '120px 0px' }).observe(el);
  }

  // Hero: one looping video with its own pause button.
  function initHeroVideo() {
    var fig = $('[data-hero-video]'), video = fig && $('video', fig);
    if (!video) return;
    var btn = $('[data-toggle]', fig), label = btn && $('[data-toggle-label]', btn);
    var wanted = !saveData, visible = false;
    function update() {
      fig.classList.toggle('is-paused', !wanted);
      if (label) label.textContent = wanted ? TEXT.heroPause : TEXT.heroPlay;
      if (reduced) { showPoster(video); return; }
      if (wanted && visible) { loadVideo(video); playVideo(video); } else video.pause();
    }
    if (btn) btn.addEventListener('click', function () { wanted = !wanted; update(); });
    watchVisible(fig, function (on) { visible = on; update(); });
    motionListeners.push(update);
    update();
  }

  // Comparison: two clips on one clock (the "with" clip leads), play/pause, a scrubber and a stage line.
  function initCompareVideos() {
    var cmp = $('[data-compare]');
    var videos = cmp ? $$('video', cmp) : [];
    if (videos.length < 2) return;
    var lead = $('[data-variant="with"] video', cmp) || videos[0];
    var controls = $('.compare__controls', cmp);
    var btn = $('[data-toggle]', cmp), label = btn && $('[data-toggle-label]', btn);
    var scrub = $('[data-scrub]', cmp), stageOut = $('[data-stage]', cmp);
    var end = scrub ? parseFloat(scrub.max) : 6.3;   // the scrubber stops on the outcome, before the fade
    var wanted = !saveData, visible = false, lastStage = null, raf = 0;

    function each(fn) { videos.forEach(fn); }
    function align() {
      var t = lead.currentTime;
      each(function (v) { if (v !== lead && Math.abs(v.currentTime - t) > 0.08) v.currentTime = t; });
    }
    function show(t) {
      if (scrub) {
        var shown = Math.min(t, end);
        if (doc.activeElement !== scrub || !lead.paused) scrub.value = shown;
        scrub.style.setProperty('--fill', (shown / end * 100).toFixed(2) + '%');
      }
      var stage = stageAt(t);
      if (stage !== lastStage) {
        lastStage = stage;
        if (scrub) scrub.setAttribute('aria-valuetext', stage[1] + ': ' + stage[2]);
        if (stageOut) stageOut.innerHTML = '<b>' + stage[1] + TEXT.stageMark + '</b> ' + stage[2];
      }
    }
    function tick() {
      show(lead.currentTime);
      align();
      raf = lead.paused ? 0 : window.requestAnimationFrame(tick);
    }
    function update() {
      if (controls) controls.classList.toggle('is-paused', !wanted);
      if (label) label.textContent = wanted ? TEXT.pause : TEXT.play;
      if (reduced) { each(showPoster); return; }
      if (wanted && visible) { each(loadVideo); align(); each(playVideo); }
      else each(function (v) { v.pause(); });
    }
    lead.addEventListener('playing', function () { if (!raf) raf = window.requestAnimationFrame(tick); });
    lead.addEventListener('seeked', function () { show(lead.currentTime); });
    if (btn) btn.addEventListener('click', function () { wanted = !wanted; update(); });
    if (scrub) {
      // Scrubbing pauses both clips and moves them to the chosen moment.
      scrub.addEventListener('input', function () {
        if (wanted) { wanted = false; update(); }
        var t = parseFloat(scrub.value);
        each(function (v) { loadVideo(v); v.currentTime = t; });
        show(t);
      });
    }
    // Small screens show one clip at a time; the switch flips between them at the same moment.
    var views = $$('.compare__switch [data-show]', cmp);
    if (views.length) {
      cmp.setAttribute('data-view', 'with');
      views.forEach(function (b) {
        b.addEventListener('click', function () {
          cmp.setAttribute('data-view', b.getAttribute('data-show'));
          views.forEach(function (o) { o.setAttribute('aria-pressed', String(o === b)); });
        });
      });
    }
    watchVisible(cmp, function (on) { visible = on; update(); });
    motionListeners.push(update);
    show(0);
    update();
  }

  // Radiation panel: two short seamless loops with no shared clock; each plays while it is on screen.
  // With reduced motion or Save-Data, the poster (every path drawn at once) is the still.
  function initPanelVideos() {
    $$('.rad-video').forEach(function (video) {
      var visible = false;
      function update() {
        if (reduced || saveData) { showPoster(video); return; }
        if (visible) { loadVideo(video); playVideo(video); } else video.pause();
      }
      watchVisible(video, function (on) { visible = on; update(); });
      motionListeners.push(update);
      update();
    });
  }

  function initVideos() {
    initHeroVideo();
    initCompareVideos();
    initPanelVideos();
    if (motionQuery) {
      var onMotionChange = function (e) {
        reduced = e.matches;
        root.classList.toggle('reduced-motion', reduced);
        motionListeners.forEach(function (fn) { fn(); });
      };
      if (motionQuery.addEventListener) motionQuery.addEventListener('change', onMotionChange);
      else if (motionQuery.addListener) motionQuery.addListener(onMotionChange);
    }
  }

  /* ------------------------------------------------------------------
   * Mobile menu
   * ------------------------------------------------------------------ */
  function initNav() {
    var toggle = $('.nav-toggle'), nav = $('#site-nav');
    if (!toggle || !nav) return;
    var label = $('.visually-hidden', toggle);
    function setOpen(open) {
      nav.classList.toggle('is-open', open);
      toggle.setAttribute('aria-expanded', open ? 'true' : 'false');
      if (label) label.textContent = open ? TEXT.menuClose : TEXT.menuOpen;
    }
    toggle.addEventListener('click', function () { setOpen(toggle.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest && e.target.closest('a')) setOpen(false); });
    doc.addEventListener('keydown', function (e) {
      if (e.key === 'Escape' && toggle.getAttribute('aria-expanded') === 'true') { setOpen(false); toggle.focus(); }
    });
    doc.addEventListener('click', function (e) {
      if (toggle.getAttribute('aria-expanded') === 'true' && !e.target.closest('.site-header')) setOpen(false);
    });
    if (window.matchMedia) {
      var wide = window.matchMedia('(min-width: 1200px)');
      var onWide = function (e) { if (e.matches) setOpen(false); };
      if (wide.addEventListener) wide.addEventListener('change', onWide);
      else if (wide.addListener) wide.addListener(onWide);
    }
  }

  /* Marks the nav link of the section currently in view. */
  function initSectionHighlight() {
    if (!('IntersectionObserver' in window)) return;
    var links = {};
    $$('#site-nav a[href^="#"]').forEach(function (a) { links[a.getAttribute('href').slice(1)] = a; });
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        Object.keys(links).forEach(function (id) {
          if (id === entry.target.id) links[id].setAttribute('aria-current', 'true');
          else links[id].removeAttribute('aria-current');
        });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    Object.keys(links).forEach(function (id) { var s = doc.getElementById(id); if (s) io.observe(s); });
  }


  /* ------------------------------------------------------------------
   * Opening a link such as #technology: the browser scrolls before the web fonts
   * arrive, and the reflow can leave the heading under the sticky header.
   * Once fonts and the page have loaded, settle on the target again (instantly),
   * unless the visitor has already scrolled.
   * ------------------------------------------------------------------ */
  function settleHashTarget() {
    var id = decodeURIComponent(location.hash.slice(1));
    var target = id && doc.getElementById(id);
    if (!target) return;
    var moved = false;
    ['wheel', 'touchstart', 'keydown'].forEach(function (type) {
      window.addEventListener(type, function () { moved = true; }, { once: true, passive: true });
    });
    var go = function () {
      if (moved) return;
      var prev = root.style.scrollBehavior;
      root.style.scrollBehavior = 'auto';
      target.scrollIntoView({ block: 'start' });
      root.style.scrollBehavior = prev;
    };
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(function () { window.requestAnimationFrame(go); });
    window.addEventListener('load', function () { window.requestAnimationFrame(go); }, { once: true });
  }

  function init() {
    settleHashTarget();
    initNav();
    initSectionHighlight();
    initVideos();
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
  else init();
})();
