/* AeroTherm site behavior: how-it-works videos, the scroll-driven hero and comparison on the home page, mobile menu, header rule, entrances, landing on #links. */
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
      // [end of the stage in seconds of the comparison clips, title (may be empty), what happens,
      //  the same without "left" and "right", for narrow screens that show one clip at a time]
      stages: [
        [2.6, '', 'The battery on the left has no AeroTherm™ between its cells; the one on the right has AeroTherm™ between them.',
          'One battery has no AeroTherm™ between its cells; the other has AeroTherm™ between them.'],
        [3.0, 'Normal operation', 'Under normal conditions both batteries work as they should.'],
        [3.5, 'Fault', 'The middle cell goes into thermal runaway.'],
        [4.7, 'Thermal propagation', 'Heat begins to propagate from the middle cell.'],
        [7.6, 'Spread or hold', 'Without AeroTherm™ the heat passes on to the neighboring cells; with AeroTherm™ it does not.'],
        [8.6, 'Outcome', 'Without AeroTherm™, thermal runaway reaches the whole module and a large fire follows; with AeroTherm™, the fire damage is kept to a minimum.'],
        [99, 'Reset', 'The sequence returns to the start.']
      ],
      stageMark: '.',
      // [end of the stage in seconds of the hero's scroll-driven clip, what the line under it says]
      heroStages: [
        [4.7, 'AeroTherm™ goes in between the cells.'],
        [5.9, 'One cell goes into thermal runaway.'],
        [99, 'The insulation of AeroTherm™ keeps the heat from spreading.']
      ],
      heroScrubLabel: 'Video: five battery cells stand with gaps between them. As the page scrolls, four AeroTherm boards come down one by one into the gaps, and the cells close up around them. Then the middle cell glows orange as it goes into thermal runaway, and the cells on both sides stay blue behind the boards.',
      heroPause: 'Pause video', heroPlay: 'Play video',
      pause: 'Pause', play: 'Play',
      menuOpen: 'Open menu', menuClose: 'Close menu'
    },
    ko: {
      stages: [
        [2.6, '', '왼쪽 배터리 셀 사이에는 AeroTherm™\u2060이 적용되지 않았고, 오른쪽 배터리 셀 사이에는 AeroTherm™\u2060이 적용되었습니다.',
          '한쪽 배터리 셀 사이에는 AeroTherm™\u2060이 적용되지 않았고, 다른 쪽 배터리 셀 사이에는 AeroTherm™\u2060이 적용되었습니다.'],
        [3.0, '정상 작동', '일반적인 상황에서는 두 배터리 모두 정상적으로 작동합니다.'],
        [3.5, '고장 발생', '가운데 셀에서 열폭주가 발생합니다.'],
        [4.7, '열전파', '가운데 셀로부터 열전파(Thermal Propagation)가 발생합니다.'],
        [7.6, '확산 또는 차단', 'AeroTherm™\u2060이 적용되지 않는 배터리는 주위 셀로 열전이가 일어나지만 AeroTherm™\u2060이 적용된 배터리는 주위 셀로 열전이가 일어나지 않습니다.'],
        [8.6, '결과', 'AeroTherm™\u2060이 적용되지 않는 배터리는 모듈 전체에 이른 열폭주로 인해 큰 화재가 발생하지만, AeroTherm™\u2060이 적용된 배터리는 화재 피해를 최소화하게 됩니다.'],
        [99, '처음으로', '처음 장면으로 돌아갑니다.']
      ],
      stageMark: ':',
      heroStages: [
        [4.7, 'AeroTherm™\u2060이 셀 사이에 삽입됩니다.'],
        [5.9, '하나의 셀에서 열폭주 현상이 나타납니다.'],
        [99, 'AeroTherm™\u2060의 단열효과로 인해 열전파가 일어나는 것을 막아줍니다.']
      ],
      heroScrubLabel: '영상: 배터리 셀 다섯 개가 틈을 두고 서 있습니다. 페이지를 내리면 AeroTherm 보드 네 장이 위에서 하나씩 내려와 셀 사이에 끼워지고, 셀이 보드를 사이에 두고 모입니다. 이어서 가운데 셀이 열폭주로 주황색으로 달아오르고, 양옆 셀은 보드 뒤에서 파란색 그대로입니다.',
      heroPause: '영상 일시정지', heroPlay: '영상 재생',
      pause: '일시정지', play: '재생',
      menuOpen: '메뉴 열기', menuClose: '메뉴 닫기'
    }
  }[LANG];

  var motionQuery = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
  var reduced = !!(motionQuery && motionQuery.matches);
  root.classList.toggle('reduced-motion', reduced);

  /* ------------------------------------------------------------------
   * How-it-works videos: the hero loop, the two comparison clips and the two radiation loops (3D renders).
   * Each video starts on its poster, a still of the key moment, and nothing is downloaded until it plays.
   * Near the screen they play by themselves, unless reduced motion or Save-Data is on: then they wait for
   * their play button. If the browser refuses to start them (autoplay blocked, a phone in low-power mode),
   * the button turns to Play, so one tap starts them. Without JavaScript the posters stay.
   * ------------------------------------------------------------------ */
  var saveData = !!(navigator.connection && navigator.connection.saveData);
  var motionListeners = [];

  /* "AeroTherm™" in a line this file writes becomes the word mark image, as in the pages' headings: the supplied
   * image on a light background, its light copy (white where the supplied one is grey) on the navy hero.
   * Whatever follows the name without a space (a Korean particle, a comma) stays on its line. */
  var SCRIPT = doc.currentScript || $('script[src*="assets/js/main.js"]');
  var IMG_DIR = SCRIPT && SCRIPT.src ? SCRIPT.src.replace(/js\/main\.js.*$/, 'img/') : '';
  function withMark(text, onNavy) {
    if (!IMG_DIR) return text;
    var mark = '<img class="wordmark" src="' + IMG_DIR + (onNavy ? 'aerotherm-tm-light.webp' : 'aerotherm-tm.webp') +
      '" width="672" height="104" alt="AeroTherm™">';
    return text.replace(/AeroTherm™\u2060?(\S*)/g, function (m, tail) {
      return tail ? '<span class="nobr">' + mark + tail + '</span>' : mark;
    });
  }

  var STAGES = TEXT.stages;
  function stageAt(t) {
    for (var i = 0; i < STAGES.length; i++) if (t < STAGES[i][0]) return STAGES[i];
    return STAGES[STAGES.length - 1];
  }

  function loadVideo(v) {
    if (v.getAttribute('preload') !== 'auto') { v.setAttribute('preload', 'auto'); v.load(); }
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

  // A player: a group of videos with one play/pause state, played while its element is on screen.
  function makePlayer(opts) {
    var player = { wanted: !reduced && !saveData, visible: false };
    function apply() {
      if (opts.onState) opts.onState(player.wanted);
      if (player.wanted && player.visible) {
        opts.videos.forEach(function (v) {
          loadVideo(v);
          var p = v.play();
          if (p && p.catch) p.catch(function (err) {
            if (err && err.name === 'AbortError') return;      // replaced by a later pause or load
            if (player.wanted) { player.wanted = false; apply(); }   // refused: show Play, one tap starts it
          });
        });
        if (opts.afterPlay) opts.afterPlay();
      } else {
        opts.videos.forEach(function (v) { v.pause(); });
      }
    }
    // A click is a user gesture, so the browser lets the video start even where autoplay is blocked.
    player.toggle = function () { player.wanted = !player.wanted; apply(); };
    player.set = function (on) { player.wanted = on; apply(); };
    watchVisible(opts.el, function (on) { player.visible = on; apply(); });
    motionListeners.push(function () {
      if (reduced) { player.wanted = false; opts.videos.forEach(showPoster); if (opts.onState) opts.onState(false); }
      else { player.wanted = !saveData; apply(); }
    });
    apply();
    return player;
  }

  function bindButton(btn, player, labels) {
    if (!btn) return function () {};
    var label = $('[data-toggle-label]', btn);
    btn.addEventListener('click', player.toggle);
    return function (on) { if (label) label.textContent = on ? labels[0] : labels[1]; };
  }

  // Hero: pinned and driven by scrolling where the script in <head> set .scroll-hero and the pinned layout fits
  // the screen; otherwise one looping video with its own play/pause button.
  function initHeroVideo() {
    var fig = $('[data-hero-video]'), video = fig && $('video', fig);
    if (!video) return;
    if (root.classList.contains('scroll-hero')) {
      var hero = fig.closest ? fig.closest('.hero') : null, pin = hero && $('.hero__pin', hero);
      if (pin && video.getAttribute('data-scrub-src') && heroFits(pin)) { initHeroScroll(hero, pin, fig, video); return; }
      root.classList.remove('scroll-hero');
    }
    initHeroLoop(fig, video);
  }

  // The pinned hero is one screen tall and clips what does not fit, so it is used only where its content fits.
  function heroFits(pin) {
    var inner = $('.hero__inner', pin), cs = window.getComputedStyle(pin);
    return !!inner && inner.offsetHeight <= pin.clientHeight - parseFloat(cs.paddingTop) - parseFloat(cs.paddingBottom) + 1;
  }

  /* Hero on a wide, tall screen with motion allowed: the scroll position is the clock of a clip that shows the
   * boards coming down, the cells closing up, and then the middle cell running away while its neighbours stay
   * cool behind the boards (a keyframe every third frame, so seeking is quick). The clip
   * replaces the loop's sources, and stays hidden until its first frame is ready; the same frame is the still
   * behind it. If the window is resized so the pinned layout no longer fits, or reduced motion is turned on,
   * the hero goes back to the loop. */
  function initHeroScroll(hero, pin, fig, video) {
    var sources = $$('source', video), poster = video.getAttribute('poster'), label = video.getAttribute('aria-label');
    var stageOut = $('[data-hero-stage]', fig), lastStage = null;
    var fitQuery = window.matchMedia('(min-width: 960px) and (min-height: 680px)');
    var live = true, visible = false, raf = 0, cur = 0;
    sources.forEach(function (s) { video.removeChild(s); });
    video.removeAttribute('poster');
    video.setAttribute('aria-label', TEXT.heroScrubLabel);
    video.loop = false;
    video.src = video.getAttribute('data-scrub-src');
    video.setAttribute('preload', 'auto');
    video.load();
    video.pause();

    function end() { return video.duration > 0.2 ? video.duration - 0.05 : 0; }
    function target() {
      var r = hero.getBoundingClientRect(), span = r.height - pin.offsetHeight;
      var p = span > 0 ? (pin.getBoundingClientRect().top - r.top) / span : 0;
      return Math.max(0, Math.min(1, (p - 0.02) / 0.88)) * end();   // a short rest on the bare cells, a hold on the outcome
    }
    function frame() {
      raf = 0;
      if (!live) return;
      var t = target(), total = end(), busy = false;
      cur += (t - cur) * 0.2;
      if (Math.abs(t - cur) < 0.004) cur = t;
      hero.style.setProperty('--p', total ? (cur / total).toFixed(4) : '0');
      if (video.readyState >= 1) {
        if (video.seeking) busy = true;
        else if (Math.abs(video.currentTime - cur) > 0.02) { video.currentTime = cur; busy = true; }
      }
      var stage = TEXT.heroStages[0];
      for (var i = 0; i < TEXT.heroStages.length; i++) { stage = TEXT.heroStages[i]; if (cur < stage[0]) break; }
      if (stageOut && stage !== lastStage) { lastStage = stage; stageOut.innerHTML = withMark(stage[1], true); }
      if (visible && (busy || cur !== t)) kick();
    }
    function kick() { if (live && !raf) raf = window.requestAnimationFrame(frame); }
    function leave() {
      if (!live) return;
      live = false;
      root.classList.remove('scroll-hero');
      fig.classList.remove('is-live');
      hero.style.removeProperty('--p');
      if (stageOut) stageOut.textContent = '';
      video.removeAttribute('src');
      sources.forEach(function (s) { video.appendChild(s); });
      if (poster) video.setAttribute('poster', poster);
      if (label) video.setAttribute('aria-label', label);
      video.loop = true;
      video.setAttribute('preload', 'none');
      video.load();
      initHeroLoop(fig, video);
    }
    video.addEventListener('loadedmetadata', kick);
    video.addEventListener('loadeddata', function () { if (live) fig.classList.add('is-live'); kick(); });
    video.addEventListener('seeked', kick);
    watchVisible(hero, function (on) { visible = on; if (on) kick(); });
    window.addEventListener('scroll', function () { if (visible) kick(); }, { passive: true });
    window.addEventListener('resize', function () {
      if (!live) return;
      if (!fitQuery.matches || !heroFits(pin)) leave(); else kick();
    });
    motionListeners.push(function () { if (reduced) leave(); });
    kick();
  }

  function initHeroLoop(fig, video) {
    // The clip opens on the bare navy and fades the cells in over its first half second, so a fresh start
    // would swap the poster for an empty frame. Each time the clip is loaded it starts at 0.5 s; the loops after
    // that play in full.
    video.addEventListener('loadedmetadata', function () {
      if (video.currentTime < 0.5 && video.duration > 1) video.currentTime = 0.5;
    });
    var setLabel = function () {};
    var player = makePlayer({ videos: [video], el: fig, onState: function (on) {
      fig.classList.toggle('is-paused', !on); setLabel(on);
    } });
    setLabel = bindButton($('[data-toggle]', fig), player, [TEXT.heroPause, TEXT.heroPlay]);
    setLabel(player.wanted);
  }

  // Comparison: two clips on one clock (the "with" clip leads), play/pause, a scrubber and a stage line.
  function initCompareVideos() {
    var cmp = $('[data-compare]');
    var videos = cmp ? $$('video', cmp) : [];
    if (videos.length < 2) return;
    var lead = $('[data-variant="with"] video', cmp) || videos[0];
    var controls = $('.compare__controls', cmp);
    var scrub = $('[data-scrub]', cmp), stageOut = $('[data-stage]', cmp);
    var end = scrub ? parseFloat(scrub.max) : 8.6;   // the scrubber stops on the outcome, before the fade
    var lastStage = null, raf = 0, fitRaf = 0;
    var narrow = window.matchMedia ? window.matchMedia('(max-width: 819.98px)') : null;   // one clip at a time: no left and right

    function each(fn) { videos.forEach(fn); }
    function stageText(stage) { return narrow && narrow.matches && stage[3] ? stage[3] : stage[2]; }
    function stageHtml(stage) { return (stage[1] ? '<b>' + stage[1] + TEXT.stageMark + '</b> ' : '') + withMark(stageText(stage)); }
    function paint() {
      if (!lastStage) return;
      var text = stageText(lastStage).replace(/\u2060/g, '');
      if (scrub) scrub.setAttribute('aria-valuetext', lastStage[1] ? lastStage[1] + ': ' + text : text);
      if (stageOut) stageOut.innerHTML = stageHtml(lastStage);
    }
    // The stage line keeps the height of its longest text, so nothing around it moves as the stages change.
    // The pinned scene reads the same height (--stage-h) to size the clips for the room that is left.
    function reserveStage() {
      if (!stageOut) return;
      var h = 0;
      stageOut.style.minHeight = '0';
      STAGES.forEach(function (s) { stageOut.innerHTML = stageHtml(s); h = Math.max(h, stageOut.offsetHeight); });
      stageOut.innerHTML = '';
      stageOut.style.minHeight = h + 'px';
      cmp.style.setProperty('--stage-h', h + 'px');
      paint();
    }
    function refit() {
      if (!fitRaf) fitRaf = window.requestAnimationFrame(function () { fitRaf = 0; reserveStage(); });
    }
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
      if (stage !== lastStage) { lastStage = stage; paint(); }
    }
    function tick() {
      show(lead.currentTime);
      align();
      raf = lead.paused ? 0 : window.requestAnimationFrame(tick);
    }
    window.addEventListener('resize', refit);
    if (doc.fonts && doc.fonts.ready) doc.fonts.ready.then(refit);
    var scene = cmp.closest ? cmp.closest('[data-scene]') : null;
    if (scene && !reduced && !saveData && window.matchMedia && 'IntersectionObserver' in window &&
        window.matchMedia('(min-width: 900px) and (min-height: 620px)').matches) {
      initScene(scene, videos, show, end);
      reserveStage();
      return;
    }
    var setLabel = function () {};
    var player = makePlayer({ videos: videos, el: cmp, afterPlay: align, onState: function (on) {
      if (controls) controls.classList.toggle('is-paused', !on); setLabel(on);
    } });
    setLabel = bindButton($('[data-toggle]', cmp), player, [TEXT.pause, TEXT.play]);
    setLabel(player.wanted);
    lead.addEventListener('playing', function () { if (!raf) raf = window.requestAnimationFrame(tick); });
    lead.addEventListener('seeked', function () { show(lead.currentTime); });
    if (scrub) {
      // Scrubbing pauses both clips and moves them to the chosen moment.
      scrub.addEventListener('input', function () {
        if (player.wanted) player.set(false);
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
    show(0);
    reserveStage();
  }

  /* Home page, wide screens, motion allowed: the comparison pins to the screen and the scroll position is the
   * clock. Both clips are paused and moved to the same moment, eased toward the scroll target so it reads as
   * film, not as steps. The clips used here have a keyframe every third frame, so seeking is quick. */
  function initScene(scene, videos, show, end) {
    scene.classList.add('is-scroll');
    var visible = false, armed = false, raf = 0, cur = 0;
    videos.forEach(function (v) { v.loop = false; v.pause(); });
    function target() {
      var r = scene.getBoundingClientRect(), span = r.height - window.innerHeight;
      var p = span > 0 ? -r.top / span : 0;
      return Math.max(0, Math.min(1, (p - 0.04) / 0.88)) * end;   // a short rest at the start, a hold on the outcome
    }
    function frame() {
      raf = 0;
      var t = target(), busy = false;
      cur += (t - cur) * 0.2;
      if (Math.abs(t - cur) < 0.004) cur = t;
      scene.style.setProperty('--p', (cur / end).toFixed(4));
      videos.forEach(function (v) {
        if (v.readyState < 1) return;
        if (v.seeking) { busy = true; return; }
        if (Math.abs(v.currentTime - cur) > 0.02) { v.currentTime = cur; busy = true; }
      });
      show(Math.min(cur, end - 0.001));   // the hold at the end is still the outcome, not the reset
      if (visible && (busy || cur !== t)) kick();
    }
    function kick() { if (!raf) raf = window.requestAnimationFrame(frame); }
    watchVisible(scene, function (on) {
      visible = on;
      if (on && !armed) { armed = true; videos.forEach(function (v) { loadVideo(v); v.addEventListener('loadedmetadata', kick); }); }
      if (on) kick();
    });
    window.addEventListener('scroll', function () { if (visible) kick(); }, { passive: true });
    window.addEventListener('resize', function () { if (visible) kick(); });
  }

  // Radiation and Knudsen panels: two short seamless loops each, with no shared clock, one play/pause button per panel.
  function initPanelVideos() {
    $$('.rad-compare').forEach(function (panel) {
      var videos = $$('.rad-video', panel);
      if (!videos.length) return;
      var btn = $('[data-rad-toggle]', panel);
      var setLabel = function () {};
      var player = makePlayer({ videos: videos, el: panel, onState: function (on) {
        if (btn) btn.classList.toggle('is-paused', !on); setLabel(on);
      } });
      setLabel = bindButton(btn, player, [TEXT.heroPause, TEXT.heroPlay]);
      setLabel(player.wanted);
    });
  }

  // Scenario cards on Applications: one loop each, with its own play/pause button.
  function initClipVideos() {
    $$('[data-clip]').forEach(function (fig) {
      var video = $('video', fig);
      if (!video) return;
      var setLabel = function () {};
      var player = makePlayer({ videos: [video], el: fig, onState: function (on) {
        fig.classList.toggle('is-paused', !on); setLabel(on);
      } });
      setLabel = bindButton($('[data-toggle]', fig), player, [TEXT.heroPause, TEXT.heroPlay]);
      setLabel(player.wanted);
    });
  }

  function initVideos() {
    initHeroVideo();
    initCompareVideos();
    initPanelVideos();
    initClipVideos();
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
      var wide = window.matchMedia('(min-width: 1024px)');
      var onWide = function (e) { if (e.matches) setOpen(false); };
      if (wide.addEventListener) wide.addEventListener('change', onWide);
      else if (wide.addListener) wide.addListener(onWide);
    }
  }

  /* The header's bottom rule appears once the page has scrolled. */
  function initHeader() {
    var header = $('.site-header');
    if (!header) return;
    var set = function () { header.classList.toggle('is-scrolled', window.pageYOffset > 8); };
    window.addEventListener('scroll', set, { passive: true });
    set();
  }

  /* ------------------------------------------------------------------
   * Applications, the five positions. From 1024 px the card shows one large still beside the list (styles.css,
   * .scope--stage): the still of the position under the mouse, of the one clicked or tapped, or of the one that
   * holds the keyboard focus. The items take the focus only at that width; below it every position shows its own
   * still and nothing here does anything. Without JavaScript the first position's still stays.
   * ------------------------------------------------------------------ */
  function initScopeStage() {
    var list = $('.scope--stage .scope__steps');
    if (!list || !window.matchMedia) return;
    var items = [].slice.call(list.children);
    var wide = window.matchMedia('(min-width: 1024px)');
    function select(item) {
      if (!wide.matches) return;
      items.forEach(function (li) { li.classList.toggle('is-active', li === item); });
    }
    items.forEach(function (li) {
      li.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') select(li); });
      li.addEventListener('click', function () { select(li); });
      li.addEventListener('focus', function () { select(li); });
    });
    function sync() {
      items.forEach(function (li) {
        if (wide.matches) li.setAttribute('tabindex', '0'); else li.removeAttribute('tabindex');
      });
    }
    sync();
    if (wide.addEventListener) wide.addEventListener('change', sync);
    else if (wide.addListener) wide.addListener(sync);
  }

  /* ------------------------------------------------------------------
   * Home, the strip of five positions. With a mouse, an item's grey line of text shows only while the pointer is on
   * the item (styles.css, .has-mouse .scope--photo). The class comes from here and not from a hover media query
   * alone, because a laptop with a touch screen can report "no hover" while a mouse is in use; there the first
   * movement of a real mouse sets it. A touch screen never gets it and shows every text, like a page without
   * JavaScript.
   * ------------------------------------------------------------------ */
  function initStripHover() {
    if (!$('.scope--photo')) return;
    if (window.matchMedia && window.matchMedia('(hover: hover)').matches) { root.classList.add('has-mouse'); return; }
    if (!window.PointerEvent) return;
    var onMove = function (e) {
      if (e.pointerType !== 'mouse') return;
      root.classList.add('has-mouse');
      window.removeEventListener('pointermove', onMove);
    };
    window.addEventListener('pointermove', onMove, { passive: true });
  }

  /* Blocks that start below the first screen fade up once as they come into view. */
  function initReveal() {
    if (reduced || !('IntersectionObserver' in window)) return;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting && entry.boundingClientRect.top > 0) return;
        entry.target.classList.add('is-in');
        io.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.section-head, .card, .spec, .cmp, .figures__grid > div, .briefs > div, .doclist li, .facts > div, .rd-item, .faq details')
      .forEach(function (el) {
        if (el.closest('.scene') || el.getBoundingClientRect().top < window.innerHeight) return;
        el.classList.add('reveal');
        io.observe(el);
      });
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
    initHeader();
    initVideos();
    initScopeStage();
    initStripHover();
    initReveal();
  }
  if (doc.readyState === 'loading') doc.addEventListener('DOMContentLoaded', init);
  else init();
})();
