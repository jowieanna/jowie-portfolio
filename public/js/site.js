/* Jowie 2.0 · Approved Design Baseline v1.2 · site behaviour (no dependencies) */
(function () {
  'use strict';
  var d = document, root = d.documentElement, body = d.body;
  var EMAIL = 'joannaosigbeme@gmail.com';
  var mqReduce = matchMedia('(prefers-reduced-motion: reduce)');
  var mqFine = matchMedia('(hover: hover) and (pointer: fine)');
  var mqDark = matchMedia('(prefers-color-scheme: dark)');
  var reduce = function () { return mqReduce.matches; };
  var $ = function (s, c) { return (c || d).querySelector(s); };
  var $$ = function (s, c) { return Array.prototype.slice.call((c || d).querySelectorAll(s)); };
  var on = function (el, ev, fn, o) { if (el) el.addEventListener(ev, fn, o || false); };
  var raf = window.requestAnimationFrame.bind(window);
  var navBar = $('[data-nav-bar]');
  var navH = function () { return navBar ? navBar.getBoundingClientRect().height : 0; };
  var isHome = body.classList.contains('home');

  /* External GitHub links open separately across every screen. */
  function setGitHubLinks(scope) {
    var links = scope.querySelectorAll ? scope.querySelectorAll('a[href]') : [];
    Array.prototype.forEach.call(links, function (a) {
      try {
        var u = new URL(a.href, window.location.href);
        if (u.hostname === 'github.com' || u.hostname === 'www.github.com') {
          a.target = '_blank';
          a.rel = 'noopener noreferrer';
        }
      } catch (e) {}
    });
  }
  setGitHubLinks(d);
  if ('MutationObserver' in window) {
    new MutationObserver(function (records) {
      records.forEach(function (record) {
        Array.prototype.forEach.call(record.addedNodes, function (node) {
          if (node.nodeType === 1) {
            if (node.matches && node.matches('a[href]')) setGitHubLinks(node.parentNode || d);
            else setGitHubLinks(node);
          }
        });
      });
    }).observe(body, { childList: true, subtree: true });
  }

  function announce(id, text) {
    var el = d.getElementById(id); if (!el) return;
    el.textContent = ''; setTimeout(function () { el.textContent = text; }, 30);
  }
  function scrollToEl(el, focus) {
    if (!el) return;
    var sticky = el.closest('.about'), prev;
    if (sticky) { prev = sticky.style.position; sticky.style.position = 'static'; } // measure the natural (unstuck) position
    var y = el.getBoundingClientRect().top + window.scrollY - navH() - 24;
    if (sticky) sticky.style.position = prev;
    window.scrollTo({ top: Math.max(0, y), behavior: reduce() ? 'auto' : 'smooth' });
    if (focus) { if (!el.hasAttribute('tabindex')) el.setAttribute('tabindex', '-1'); el.focus({ preventScroll: true }); }
  }

  /* ------------------------------------------------ theme */
  function saved() { try { return localStorage.getItem('jowie-theme'); } catch (e) { return null; } }
  function isDark() { return root.classList.contains('t-dark'); }
  function paintTheme() {
    var dark = isDark();
    $$('[data-theme-toggle]').forEach(function (b) {
      b.setAttribute('aria-pressed', dark ? 'true' : 'false');
      b.setAttribute('aria-label', dark ? 'Switch to light mode' : 'Switch to dark mode');
    });
    $$('[data-set-theme]').forEach(function (b) { b.setAttribute('aria-pressed', (b.getAttribute('data-set-theme') === 'dark') === dark ? 'true' : 'false'); });
    d.dispatchEvent(new CustomEvent('jowie:theme'));
  }
  var themeTimer;
  function setTheme(dark, persist) {
    if (dark === isDark()) { if (persist) store(dark); return; }
    if (!reduce()) { root.classList.add('t-anim'); clearTimeout(themeTimer); themeTimer = setTimeout(function () { root.classList.remove('t-anim'); }, 450); }
    root.classList.toggle('t-dark', dark);
    if (persist) { store(dark); announce('theme-status', dark ? 'Dark mode on' : 'Light mode on'); }
    paintTheme();
  }
  function store(dark) { try { localStorage.setItem('jowie-theme', dark ? 'dark' : 'light'); } catch (e) {} }
  paintTheme();
  $$('[data-theme-toggle]').forEach(function (b) { on(b, 'click', function () { setTheme(!isDark(), true); cursorRefresh(); }); });
  $$('[data-set-theme]').forEach(function (b) { on(b, 'click', function () { setTheme(b.getAttribute('data-set-theme') === 'dark', true); }); });
  on(window, 'storage', function (e) { if (e.key === 'jowie-theme' && e.newValue) setTheme(e.newValue === 'dark', false); });
  var sysChange = function () { var s = saved(); if (s !== 'dark' && s !== 'light') setTheme(mqDark.matches, false); };
  if (mqDark.addEventListener) mqDark.addEventListener('change', sysChange); else if (mqDark.addListener) mqDark.addListener(sysChange);

  /* ------------------------------------------------ internal navigation hand-off (keeps the splash for fresh arrivals only) */
  function noteInternal() {
    var t = String(Date.now());
    try { sessionStorage.setItem('jowie-nav', t); } catch (e) {}
    try { window.name = (window.name || '').replace(/\s*jowie-nav:\d+/g, '') + ' jowie-nav:' + t; } catch (e) {}
  }
  // Leaving any page except the home page leaves the note, whatever the way out (link, Back, Forward, menu, map).
  // The home page itself never leaves one, so reloading it or opening it again always plays the splash.
  if (!isHome) on(window, 'pagehide', noteInternal);
  // Links from the home page to another of our pages: no splash plays there anyway, nothing to note.
  window.jowieGo = function (href) { noteInternal(); window.location.href = href; };
  // A plain click on a link to the home page from the home page itself (the wordmark) is internal navigation as well.
  if (isHome) $$('a[href="/"]').forEach(function (a) {
    on(a, 'click', function (e) { if (e.button === 0 && !e.metaKey && !e.ctrlKey && !e.shiftKey && !e.altKey) noteInternal(); });
  });

  /* ------------------------------------------------ copy email (D1) */
  function hopJ() {
    $$('.nav .wm, .menu .wm').forEach(function (w) { w.classList.remove('hop'); void w.getBoundingClientRect(); if (!reduce()) w.classList.add('hop'); });
    var h = $('.foot-wm .hopper');
    if (h && !reduce()) { h.classList.remove('hop'); void h.offsetWidth; h.classList.add('hop'); }
  }
  function copied(btn) {
    hopJ();
    announce('copy-status', 'Email address copied');
    $$('[data-copy]').forEach(function (b) {
      clearTimeout(b._ct);
      if (b.classList.contains('nav-copy')) { b.textContent = 'Email copied'; b.classList.add('copied'); }
      var lab = $('[data-copy-label]', b); if (lab) lab.textContent = 'Email copied';
      b._ct = setTimeout(function () {
        if (b.classList.contains('nav-copy')) { b.textContent = 'Get in touch'; b.classList.remove('copied'); }
        if (lab) lab.textContent = 'Copy';
      }, 1600);
    });
    var toast = $('[data-foot-toast]');
    if (toast && btn && btn.closest('.foot')) { toast.classList.add('on'); clearTimeout(toast._t); toast._t = setTimeout(function () { toast.classList.remove('on'); }, 1600); }
    if (btn && btn.hasAttribute('data-cursor-done')) cursorLabel(btn.getAttribute('data-cursor-done'));
    if (btn) { clearTimeout(btn._cc); btn._cc = setTimeout(function () { if (cur.target === btn) cursorRefresh(); }, 1600); }
  }
  function copyEmail(btn) {
    var fallback = function () { window.location.href = 'mailto:' + EMAIL; };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(EMAIL).then(function () { copied(btn); }, fallback);
    } else {
      try {
        var ta = d.createElement('textarea'); ta.value = EMAIL; ta.setAttribute('readonly', ''); ta.style.cssText = 'position:fixed;opacity:0;top:0';
        body.appendChild(ta); ta.select(); var ok = d.execCommand('copy'); body.removeChild(ta);
        if (ok) copied(btn); else fallback();
      } catch (e) { fallback(); }
    }
  }
  $$('[data-copy]').forEach(function (b) { on(b, 'click', function () { copyEmail(b); }); });

  /* ------------------------------------------------ nav hairline (N1) */
  function navScrolled() { if (navBar) navBar.classList.toggle('scrolled', window.scrollY >= 8); }
  on(window, 'scroll', navScrolled, { passive: true }); navScrolled();
  function syncNavH() { root.style.setProperty('--navh', navH() + 'px'); }
  on(window, 'resize', syncNavH); syncNavH();

  /* ------------------------------------------------ overlays: inert page + focus trap */
  var pageParts = function () { return [navBar, $('main'), $('footer.foot'), $('.skip')].filter(Boolean); };
  function setInert(v) { pageParts().forEach(function (el) { if (v) el.setAttribute('inert', ''); else el.removeAttribute('inert'); }); }
  function trap(container, e) {
    if (e.key !== 'Tab') return;
    var f = $$('a[href],button:not([disabled]),[tabindex]:not([tabindex="-1"])', container).filter(function (x) { return x.offsetParent !== null || x === d.activeElement; });
    if (!f.length) return;
    var first = f[0], last = f[f.length - 1];
    if (e.shiftKey && d.activeElement === first) { e.preventDefault(); last.focus(); }
    else if (!e.shiftKey && d.activeElement === last) { e.preventDefault(); first.focus(); }
  }

  /* ------------------------------------------------ mobile menu sheet */
  var menu = $('#menu'), menuBtn = $('[data-menu-open]');
  function openMenu() {
    if (!menu) return;
    menu.hidden = false; root.classList.add('menu-open'); setInert(true);
    menuBtn.setAttribute('aria-expanded', 'true');
    var cl = $('[data-menu-close]', menu); if (cl) cl.focus();
  }
  function closeMenu(noFocus) {
    if (!menu || menu.hidden) return;
    menu.hidden = true; root.classList.remove('menu-open'); setInert(false);
    menuBtn.setAttribute('aria-expanded', 'false');
    if (!noFocus) menuBtn.focus();
  }
  on(menuBtn, 'click', openMenu);
  on($('[data-menu-close]'), 'click', function () { closeMenu(); });
  on(menu, 'keydown', function (e) { if (e.key === 'Escape') { e.preventDefault(); closeMenu(); } else trap(menu, e); });
  $$('[data-menu-link]', menu || d).forEach(function (a) {
    on(a, 'click', function (e) {
      var hash = a.getAttribute('href').split('#')[1];
      if (isHome && hash) { e.preventDefault(); closeMenu(true); var t = d.getElementById(hash); lockNav(a.getAttribute('data-menu-link')); scrollToEl(t, true); history.replaceState(null, '', '#' + hash); }
      else closeMenu(true);
    });
  });
  on(window, 'resize', function () { if (window.innerWidth >= 768) closeMenu(true); });

  /* ------------------------------------------------ N3 fade-in */
  (function () {
    var els = $$('.fx');
    if (!('IntersectionObserver' in window) || reduce()) return;
    var vh = window.innerHeight;
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) { if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); } });
    }, { rootMargin: '0px 0px -12% 0px' });
    els.forEach(function (el) {
      if (el.getBoundingClientRect().top < vh * 0.88) return; // above the fold: never hidden
      el.classList.add('fx-arm'); io.observe(el);
    });
  }());

  /* ------------------------------------------------ custom cursor (fine pointer only) */
  var cur = { el: $('.cursor'), x: -100, y: -100, tx: -100, ty: -100, target: null, active: false };
  function cursorEnabled() { return mqFine.matches && cur.el; }
  function cursorLabel(text) { if (cur.el) cur.el.firstChild.textContent = text; }
  function cursorMode(target) {
    var c = cur.el; if (!c) return;
    c.className = 'cursor';
    var label = '';
    if (target) {
      if (target.closest('.t-night')) c.classList.add('night');
      if (target.hasAttribute('data-cursor-hide')) c.classList.add('hide');
      else if (target.matches('.zi')) c.classList.add('ring');
      else if (target.hasAttribute('data-cursor-theme')) { label = isDark() ? 'Light mode' : 'Dark mode'; }
      else if (target.hasAttribute('data-cursor')) {
        label = target.getAttribute('data-cursor');
        if (label === '+') { c.classList.add('plus'); }
        else if (label === '→' || label === '←' || label === '↗') c.classList.add('arrow');
      }
    }
    if (label && label !== '+' && !c.classList.contains('arrow')) c.classList.add('label');
    cursorLabel(label);
  }
  function cursorRefresh() { cursorMode(cur.target); }
  if (cur.el) {
    var tick = function () {
      cur.x += (cur.tx - cur.x) * 0.55; cur.y += (cur.ty - cur.y) * 0.55; // lags about a frame
      cur.el.style.transform = 'translate(' + cur.x + 'px,' + cur.y + 'px)';
      if (Math.abs(cur.tx - cur.x) > 0.1 || Math.abs(cur.ty - cur.y) > 0.1) raf(tick); else cur.ticking = false;
    };
    on(d, 'pointermove', function (e) {
      if (e.pointerType !== 'mouse' || !cursorEnabled()) { root.classList.remove('cur'); return; }
      root.classList.add('cur'); cur.el.classList.remove('off');
      cur.tx = e.clientX; cur.ty = e.clientY;
      if (!cur.active) { cur.x = cur.tx; cur.y = cur.ty; cur.active = true; }
      var t = e.target.closest && e.target.closest('[data-cursor],[data-cursor-hide],[data-cursor-theme],.zi');
      if (e.target.closest && e.target.closest('.txt p, .cs-lede') && !t) t = null;
      if (t !== cur.target) { cur.target = t; cursorMode(t); }
      if (!cur.ticking) { cur.ticking = true; raf(tick); }
    }, { passive: true });
    on(d, 'keydown', function () { if (cur.el) cur.el.classList.add('off'); });
    on(d, 'mouseleave', function () { cur.el.classList.add('off'); });
    on(window, 'blur', function () { cur.el.classList.add('off'); });
  }

  /* ------------------------------------------------ HOME */
  var lockNav = function () {};
  if (isHome) {
    var desk = $('[data-desk]'), spread = $('[data-spread]');

    // Once the cards have dealt, they stay put: crossing the 768 px desk breakpoint (a phone turned to landscape,
    // a window resized) must not replay the deal, which waited out the splash delay with the cards hidden.
    var settleDeal = function () {
      if (!desk) return;
      var done = false, last = $('.d-wf', desk);
      var f = function () { if (done) return; done = true; desk.style.setProperty('--deal', '0s'); desk.classList.add('no-deal'); };
      if (!last || getComputedStyle(last).animationName === 'none') { f(); return; }   // no deal running (phones, Reduce Motion)
      on(last, 'animationend', f);
      setTimeout(f, 3500);
    };
    // After the splash: a link to a homepage section (/#posa) lands on that section; the splash had held the page at the top.
    var afterSplash = function () {
      settleDeal();
      var id = location.hash.length > 1 ? decodeURIComponent(location.hash.slice(1)) : '', t = id && d.getElementById(id);
      if (t) scrollToEl(t, false);
    };

    /* splash: first visit per session, ≤ 2.5s, any input ends it (D5) */
    (function splash() {
      if (!root.classList.contains('sp')) { settleDeal(); return; }
      // Start only when the page can actually be seen: everything loaded (fonts and images) and painted.
      // The splash used to start as soon as this script ran. On a slow connection the Claude viewer (and, for the
      // fonts, the browser) only shows the page once loading has finished, so the whole splash played unseen and the
      // visitor landed on the homepage. Until it starts, the night cover from site.css hides the page.
      var started = false;
      var start = function () {
        if (started) return; started = true;
        var s = d.createElement('div');
        s.className = 'splash'; s.setAttribute('aria-hidden', 'true');
        s.appendChild(d.getElementById('sp-tpl').content.cloneNode(true));
        body.appendChild(s); root.classList.add('sp-live');
        if (desk) desk.style.setProperty('--deal', '2.05s');
        var place = function () {
          var target = $('.nav .nav-wm .wm'), wm = $('.sp-wm', s), mover = $('.sp-mover', s);
          var jl = $('.lj', s), il = $('.li', s);
          if (!target || !wm) return;
          var tr = target.getBoundingClientRect(), wr = wm.getBoundingClientRect();
          // Centre of the splash's own box, not the window: window.innerWidth includes a classic (Windows) scrollbar,
          // which the fixed splash does not cover, so the wordmark used to land half a scrollbar (~8px) left of the nav one.
          var sr = s.getBoundingClientRect(), cx = sr.left + sr.width / 2, cy = sr.top + sr.height / 2;
          var sc = tr.height / wr.height;
          mover.style.setProperty('--tx', (tr.left + tr.width / 2 - cx) + 'px');
          mover.style.setProperty('--ty', (tr.top + tr.height / 2 - cy) + 'px');
          mover.style.setProperty('--ts', sc.toFixed(4));
          // j-dot starts above the i (it drops onto the i-dot, then hops back)
          var jd = jl.querySelector('.dt'), id = il.querySelector('.dt');
          var dx = id.getBoundingClientRect().left - jd.getBoundingClientRect().left;
          wm.style.setProperty('--dx', dx + 'px');
          $('.dt', jl).style.left = '58%'; $('.dt', il).style.left = '50%';
        };
        $('.lj .dt', s).style.left = '58%'; $('.li .dt', s).style.left = '50%';
        place();
          var finished = false, t0 = performance.now();
        var end = function () {
          if (finished) return; finished = true;
          s.classList.add('done');
          if (desk && performance.now() - t0 < 2050) {           // deal now instead of waiting for the full splash
            desk.style.setProperty('--deal', '0s'); desk.classList.add('no-deal'); void desk.offsetWidth; desk.classList.remove('no-deal');
          }
          setTimeout(function () { s.remove(); root.classList.remove('sp', 'sp-live'); afterSplash(); }, 220);
          ['pointerdown', 'wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.removeEventListener(ev, skip, true); });
        };
        // Only a person ends it early: a click/tap, wheel or key that is trusted input. A 'scroll' event is NOT a skip —
        // browsers and preview frames fire it by themselves (scroll restoration on reload, frame resizes), which used to
        // end the splash before anyone saw it.
        var skip = function (e) { if (e && e.isTrusted === false) return; end(); };
        if ('scrollRestoration' in history) history.scrollRestoration = 'manual';
        window.scrollTo(0, 0);
        ['pointerdown', 'wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.addEventListener(ev, skip, { capture: true, passive: true }); });
        setTimeout(function () { if (finished) return; finished = true; s.remove(); root.classList.remove('sp', 'sp-live'); afterSplash();
          ['pointerdown', 'wheel', 'touchstart', 'keydown'].forEach(function (ev) { window.removeEventListener(ev, skip, true); }); }, 2500);
      };
      var whenShown = function () { raf(function () { raf(start); }); };
      var framed = false; try { framed = window.top !== window; } catch (e) { framed = true; }
      var tabShown = new Promise(function (res) {
        if (d.visibilityState === 'visible') res();
        else on(d, 'visibilitychange', function () { if (d.visibilityState === 'visible') res(); });
      });
      if (!framed) {
        // The real site: start on first paint. The splash needs no font or image, so there is nothing to wait for
        // except the tab being in front (a tab opened in the background starts when it is brought forward).
        tabShown.then(whenShown);
      } else {
        // Inside a host frame (the Claude preview): the host keeps the page hidden until its own loading is done
        // and sends no signal when it shows it. Start when the browser reports the frame is really on screen
        // (Intersection Observer v2). That signal is reliable, so the safety cap is long (8 s after load): a short cap
        // let the splash play unseen whenever the host took longer than that to show the page (a cold or slow open).
        var loaded = new Promise(function (res) { if (d.readyState === 'complete') res(); else on(window, 'load', res); });
        var onScreen = new Promise(function (res) {
          // Without Intersection Observer v2 (iPhone/iPad Safari and the iOS app) there is no visibility signal:
          // wait for the page to load, then 1.5 s for the host to show it — never start straight away.
          if (!('IntersectionObserver' in window) || !('isVisible' in IntersectionObserverEntry.prototype)) { loaded.then(function () { setTimeout(res, 1500); }); return; }
          var probe = d.createElement('i');
          probe.setAttribute('aria-hidden', 'true');
          probe.style.cssText = 'position:fixed;left:50%;top:50%;width:2px;height:2px;z-index:2147483646;pointer-events:none';
          body.appendChild(probe);
          var io = new IntersectionObserver(function (en) {
            if (en[en.length - 1].isVisible) { io.disconnect(); probe.remove(); res(); }
          }, { trackVisibility: true, delay: 100 });
          io.observe(probe);
          loaded.then(function () { setTimeout(function () { io.disconnect(); probe.remove(); res(); }, 8000); });
        });
        Promise.all([tabShown, onScreen]).then(whenShown);
      }
    }());

    /* teasers: hover dims the others; click scrolls to the project and highlights it */
    $$('[data-teaser]').forEach(function (a) {
      on(a, 'mouseenter', function () { if (mqFine.matches) desk.classList.add('hov'); });
      on(a, 'mouseleave', function () { desk.classList.remove('hov'); });
      on(a, 'focus', function () { desk.classList.add('hov'); });
      on(a, 'blur', function () { desk.classList.remove('hov'); });
      on(a, 'click', function (e) {
        e.preventDefault();
        var pj = d.getElementById(a.getAttribute('data-teaser'));
        lockNav('work'); scrollToEl(pj, false);
        history.replaceState(null, '', '#' + pj.id);
        setTimeout(function () { pj.classList.add('flash'); setTimeout(function () { pj.classList.remove('flash'); }, 700); }, reduce() ? 0 : 450);
        var link = $('.plate', pj); if (link) link.focus({ preventScroll: true });
      });
    });

    /* plates: pan distance to the bottom of the screenshot */
    var setPan = function () {
      $$('.win img.pan').forEach(function (img) {
        var win = img.closest('.win');
        img.style.setProperty('--pan', Math.min(0, win.clientHeight - img.naturalHeight * (win.clientWidth / img.naturalWidth)) + 'px');
        img.style.height = 'auto';
      });
    };
    $$('.win img.pan').forEach(function (img) { if (img.complete) setPan(); else on(img, 'load', setPan); });
    on(window, 'resize', setPan);

    /* linked About sentences: light, dim the rest, move the gutter dot (desktop); tap-to-light pill (touch) */
    var projects = { posa: d.getElementById('posa'), aah: d.getElementById('aah'), wf: d.getElementById('wf') };
    var names = { posa: 'POSA', aah: 'Anime After Hours', wf: 'Work Force' };
    var gutter = $('.gutter', spread), dots = gutter ? $$('.gd', gutter) : [], chip = gutter ? $('.gd-chip', gutter) : null;
    var lit = null;
    var hoverMode = function () { return mqFine.matches; };
    function placeDots() {
      if (!gutter || window.innerWidth < 900) return;
      var keys = lit === 'all' ? ['posa', 'aah', 'wf'] : (lit ? [lit] : []);
      var gr = gutter.getBoundingClientRect();
      dots.forEach(function (dot, i) {
        var k = keys[i];
        if (!k) { dot.style.opacity = (i === 0 && !keys.length) ? '.35' : '0'; dot.style.transform = 'translateY(8px)'; return; }
        var plate = $('.plate', projects[k]).getBoundingClientRect();
        dot.style.opacity = '1';
        dot.style.transform = 'translateY(' + (plate.top + plate.height / 2 - gr.top) + 'px)';
      });
      if (chip) {
        var off = keys.filter(function (k) { var r = $('.plate', projects[k]).getBoundingClientRect(); return r.top > window.innerHeight || r.bottom < navH(); });
        if (lit && lit !== 'all' && off.length) {
          var r0 = $('.plate', projects[lit]).getBoundingClientRect();
          chip.textContent = (r0.top > window.innerHeight ? '↓ ' : '↑ ') + names[lit];
          chip.style.left = (gr.left + gr.width / 2) + 'px';
          chip.hidden = false;
        } else chip.hidden = true;
      }
    }
    function light(k) {
      lit = k;
      spread.classList.toggle('lit', !!k);
      $$('.about-body .s', spread).forEach(function (s) { s.classList.toggle('on', !!k && s.getAttribute('data-lit') === k); });
      Object.keys(projects).forEach(function (p) { projects[p].classList.toggle('dim', !!k && k !== 'all' && k !== p); });
      placeDots();
    }
    $$('a.lk', spread).forEach(function (a) {
      on(a, 'click', function (e) {
        e.preventDefault();
        var k = a.getAttribute('data-lit'), t = k === 'all' ? $('#work-list') : projects[k];
        lockNav('work'); scrollToEl(t, false); history.replaceState(null, '', '#' + t.id);
      });
    });
    on(window, 'scroll', function () { if (lit) placeDots(); }, { passive: true });
    on(window, 'resize', placeDots);

    /* N2 active section: reading line 30% down the space below the nav */
    (function activeSection() {
      var links = $$('.nav-links a[data-nav]'), mlinks = $$('[data-menu-link]');
      var lab = $('#lab'), foot = $('footer.foot'), about = $('#about-col'), aboutH = $('#about'), firstTitle = $('.pj .pj-row');
      var current = 'work', locked = false, lockT, lastY = window.scrollY;
      function set(k) {
        if (k === current) return; current = k;
        links.forEach(function (a) { if (a.getAttribute('data-nav') === k) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current'); });
        mlinks.forEach(function (a) { if (a.getAttribute('data-menu-link') === k) a.setAttribute('aria-current', 'page'); else a.removeAttribute('aria-current'); });
      }
      function zone(line) {
        var y = function (el) { return el.getBoundingClientRect().top; };
        if (y(foot) <= line) return null;
        if (y(lab) <= line) return 'lab';
        var stacked = window.innerWidth < 900;
        var workStart = stacked ? y($('#work-list')) : y(firstTitle);
        if (workStart <= line) return 'work';
        var aboutStart = stacked ? y(about) : y($('[data-spread]'));
        if (aboutStart <= line) return 'about';
        return 'work';
      }
      function check() {
        if (locked) return;
        var nh = navH(), line = nh + 0.3 * (window.innerHeight - nh);
        var dir = window.scrollY >= lastY ? 1 : -1; lastY = window.scrollY;
        var a = zone(line), b = zone(line - 24 * dir);   // 24px hysteresis against the scroll direction
        if (a === b) set(a);
      }
      var pending = false;
      on(window, 'scroll', function () {
        if (locked) { clearTimeout(lockT); lockT = setTimeout(function () { locked = false; check(); }, 160); }
        if (!pending) { pending = true; raf(function () { pending = false; check(); }); }
      }, { passive: true });
      on(window, 'resize', check);
      if (d.fonts && d.fonts.ready) d.fonts.ready.then(check);
      lockNav = function (k) { set(k); locked = true; clearTimeout(lockT); lockT = setTimeout(function () { locked = false; check(); }, 900); };
      links.forEach(function (a) {
        on(a, 'click', function (e) {
          if ((a.getAttribute('href') || '').indexOf('/#') !== 0) return;   // /lab is its own page
          var k = a.getAttribute('data-nav');
          var t = k === 'about' ? aboutH : d.getElementById(k);
          if (!t) return;
          e.preventDefault(); lockNav(k); scrollToEl(t, true); history.replaceState(null, '', '#' + k);
        });
      });
      check();
    }());

  }

  /* ------------------------------------------------ Lab experiment map (home preview and /lab)
     Every dot is the Lab's grid. Each published experiment owns one active dot: hover (mouse) or tap (touch)
     shows its title and category, selecting it opens it. Pointer swell, touch-drag glow and ripples as before. */
  $$('[data-lab-map]').forEach(function (field) {
    var cv = $('canvas', field), ctx = cv.getContext && cv.getContext('2d'); if (!ctx) return;
    var tip = $('.lab-tip', field), data = [];
    try { data = JSON.parse(($('.lab-data', field) || {}).textContent || '[]'); } catch (e) { data = []; }
    var warm = field.classList.contains('lp-warm');
    field.classList.add('live');
    var W, H, dpr, pts = [], px = -9999, py = -9999, inside = false, touching = false, ripples = [], running = false, colText, colAccent;
    var GAP = 32, R = 150, active = [], hot = null, shown = null, t0 = performance.now();
    function colours() { var cs = getComputedStyle(field); colText = cs.getPropertyValue('--text').trim() || '#1E1A1F'; colAccent = cs.getPropertyValue('--accent').trim() || '#A3436B'; }
    function hexA(hex, a) {
      var m = /^#?([0-9a-f]{6})$/i.exec(hex); if (!m) return hex; var n = parseInt(m[1], 16);
      return 'rgba(' + (n >> 16) + ',' + ((n >> 8) & 255) + ',' + (n & 255) + ',' + a.toFixed(3) + ')';
    }
    function hash(s) { var h = 2166136261; for (var i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
    function layout() {
      var r = field.getBoundingClientRect(); dpr = Math.min(2, window.devicePixelRatio || 1);
      W = r.width; H = r.height; cv.width = Math.round(W * dpr); cv.height = Math.round(H * dpr);
      pts = [];
      var cols = Math.floor((W - 20) / GAP) + 1, rows = Math.floor((H - 26) / GAP) + 1;
      var ox = (W - (cols - 1) * GAP) / 2, oy = (H - (rows - 1) * GAP) / 2;
      for (var y = 0; y < rows; y++) for (var x = 0; x < cols; x++) pts.push({ x: ox + x * GAP, y: oy + y * GAP, dx: 0, dy: 0, s: 1, k: 0, c: x, r: y, exp: null });
      // place each experiment on its own dot: stable per slug, away from the edges, never two on one dot
      active = [];
      var inner = pts.filter(function (p) { return p.c > 0 && p.r > 0 && p.c < cols - 1 && p.r < rows - 1; });
      if (!inner.length) inner = pts;
      data.forEach(function (x) {
        if (active.length >= inner.length) return;
        var i = hash(x.slug) % inner.length;
        while (inner[i].exp) i = (i + 7) % inner.length;
        inner[i].exp = x; active.push(inner[i]);
      });
      draw();
    }
    function draw() {
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, W, H);
      var moving = false, now = performance.now(), calm = reduce();
      ripples = ripples.filter(function (rp) { return now - rp.t < 900; });
      for (var i = 0; i < pts.length; i++) {
        var p = pts[i], tx = 0, ty = 0, ts = 1, tk = 0;
        if (inside && !calm) {
          var dx = px - p.x, dy = py - p.y, dist = Math.sqrt(dx * dx + dy * dy), RR = touching ? 190 : R;
          if (dist < RR) { var k = 1 - dist / RR, m = k * 10 / (dist || 1); tx = dx * m; ty = dy * m; ts = 1 + k * 1.6; tk = touching ? Math.min(1, k * 1.5) : k; }
        }
        for (var j = 0; j < ripples.length; j++) {
          var rp = ripples[j], age = (now - rp.t) / 900, rad = age * 260, ddx = p.x - rp.x, ddy = p.y - rp.y, dd = Math.sqrt(ddx * ddx + ddy * ddy);
          var band = 1 - Math.min(1, Math.abs(dd - rad) / 28);
          if (band > 0) { var f = band * (1 - age); tx += ddx / (dd || 1) * 6 * f; ty += ddy / (dd || 1) * 6 * f; ts += f * 0.9; tk = Math.max(tk, f * 0.8); }
        }
        if (warm && !calm) {                        // empty Lab: a slow wave keeps the grid quietly alive
          var w = Math.sin((p.x + p.y) / 90 - (now - t0) / 900);
          ts += Math.max(0, w) * 0.35; tk = Math.max(tk, Math.max(0, w - 0.55) * 0.9);
          moving = true;
        }
        var ease = 1 - Math.pow(0.0001, 1 / 26);
        p.dx += (tx - p.dx) * ease; p.dy += (ty - p.dy) * ease; p.s += (ts - p.s) * ease; p.k += (tk - p.k) * ease;
        if (Math.abs(tx - p.dx) > .05 || Math.abs(ts - p.s) > .005) moving = true;
        if (p.exp) continue;
        ctx.fillStyle = p.k > .55 ? colAccent : hexA(colText, .16 + p.k * .5);
        ctx.beginPath(); ctx.arc(p.x + p.dx, p.y + p.dy, 3 * p.s, 0, 6.2832); ctx.fill();
      }
      // active dots: accent, a touch larger, with a slow breathing ring (still under reduced motion)
      for (var a = 0; a < active.length; a++) {
        var q = active[a], on = q === hot || q === shown, br = calm ? 0.5 : (Math.sin((now - t0) / 700 + a) + 1) / 2;
        ctx.fillStyle = colAccent;
        ctx.beginPath(); ctx.arc(q.x + q.dx, q.y + q.dy, (on ? 6 : 4.5) * Math.max(1, q.s * .8), 0, 6.2832); ctx.fill();
        ctx.strokeStyle = hexA(colAccent.length === 7 ? colAccent : '#A3436B', on ? .6 : .18 + br * .22);
        ctx.lineWidth = 1.5;
        ctx.beginPath(); ctx.arc(q.x + q.dx, q.y + q.dy, on ? 13 : 9 + br * 3, 0, 6.2832); ctx.stroke();
      }
      if (active.length && !calm) moving = true;
      if (moving || ripples.length) raf(draw); else running = false;
    }
    function kick() { if (!running) { running = true; raf(draw); } }
    function nearest(x, y, within) {
      var best = null, bd = within;
      active.forEach(function (q) { var d2 = Math.hypot(q.x - x, q.y - y); if (d2 < bd) { bd = d2; best = q; } });
      return best;
    }
    function showTip(q) {
      shown = q;
      if (!q) { tip.hidden = true; field.classList.remove('has-tip'); return; }
      tip.innerHTML = '';
      var a = d.createElement('a'); a.href = q.exp.href; a.className = 'lab-tip-in';
      var c = d.createElement('span'); c.className = 'mono'; c.textContent = q.exp.category;
      var t = d.createElement('span'); t.className = 'lab-tip-t'; t.textContent = q.exp.title;
      var g = d.createElement('span'); g.className = 'lab-tip-go'; g.setAttribute('aria-hidden', 'true'); g.textContent = '→';
      a.appendChild(c); a.appendChild(t); a.appendChild(g); tip.appendChild(a);
      tip.hidden = false; field.classList.add('has-tip');
      var tw = tip.offsetWidth, th = tip.offsetHeight;
      var left = Math.max(8, Math.min(W - tw - 8, q.x - tw / 2)), top = q.y - th - 18;
      if (top < 8) top = q.y + 18;
      tip.style.left = left + 'px'; tip.style.top = top + 'px';
      kick();
    }
    colours(); layout();
    on(window, 'resize', function () { layout(); showTip(null); });
    on(d, 'jowie:theme', function () { setTimeout(function () { colours(); kick(); draw(); }, 20); });
    // mouse: swell toward the pointer; an active dot under it shows its label, click opens it
    on(field, 'pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var r = field.getBoundingClientRect(); px = e.clientX - r.left; py = e.clientY - r.top; inside = true;
      if (e.target.closest && e.target.closest('.lab-tip')) { kick(); return; }
      var q = nearest(px, py, 16);
      if (q !== hot) { hot = q; showTip(q); field.style.cursor = q ? 'pointer' : ''; field.classList.toggle('on-exp', !!q); }
      kick();
    });
    on(field, 'pointerleave', function (e) { if (e.pointerType === 'mouse') { inside = false; hot = null; showTip(null); field.classList.remove('on-exp'); kick(); } });
    on(field, 'click', function (e) {
      if (e.target.closest && e.target.closest('.lab-tip')) return;      // the label's own link handles it
      if (hot && hot.exp) window.jowieGo(hot.exp.href);
    });
    // touch: glow follows a dragging finger; a tap on an active dot shows its label (tap the label to open)
    var start = null;
    function touchAt(t) { var r = field.getBoundingClientRect(); px = t.clientX - r.left; py = t.clientY - r.top; }
    on(field, 'touchstart', function (e) {
      if (e.target.closest && e.target.closest('.lab-tip')) return;      // let the label be tapped normally
      e.preventDefault();
      touching = true; touchAt(e.touches[0]); inside = !reduce(); start = { x: px, y: py, t: Date.now() };
      if (!reduce()) ripples.push({ x: px, y: py, t: performance.now() });
      kick();
    }, { passive: false });
    on(field, 'touchmove', function (e) { if (!touching) return; e.preventDefault(); touchAt(e.touches[0]); inside = !reduce(); kick(); }, { passive: false });
    var lift = function () {
      if (touching && start && Math.hypot(px - start.x, py - start.y) < 12 && Date.now() - start.t < 500) {
        showTip(nearest(px, py, 28));                 // a tap: show (or clear) the nearest experiment
      }
      touching = false; inside = false; start = null; kick();
    };
    on(field, 'touchend', lift); on(field, 'touchcancel', lift);
    on(d, 'touchstart', function (e) { if (shown && !field.contains(e.target)) showTip(null); }, { passive: true });
    on(field, 'keydown', function (e) { if (e.key === 'Escape') showTip(null); });
    // first time the grid comes into view on a touch screen: one slow sweep shows it reacts
    if (matchMedia('(hover: none), (pointer: coarse)').matches && 'IntersectionObserver' in window) {
      var seen = new IntersectionObserver(function (en) {
        if (!en[0].isIntersecting) return; seen.disconnect();
        if (reduce()) return;
        var s0 = performance.now();
        (function sweep() {
          if (touching) return;
          var t = (performance.now() - s0) / 1800; if (t > 1) { inside = false; kick(); return; }
          px = W * (0.15 + 0.7 * t); py = H * (0.5 + 0.22 * Math.sin(t * Math.PI * 2)); inside = true; kick(); raf(sweep);
        }());
      }, { threshold: 0.6 });
      seen.observe(field);
    }
    if (warm || active.length) kick();
  });

  /* ------------------------------------------------ /lab: land on a linked experiment once fonts and layout settle */
  if (body.classList.contains('labpage') && location.hash.length > 1) {
    var landOn = function () { var t = d.getElementById(decodeURIComponent(location.hash.slice(1))); if (t) { var y = t.getBoundingClientRect().top + window.scrollY - navH() - 24; window.scrollTo(0, Math.max(0, y)); } };
    if (d.fonts && d.fonts.ready) d.fonts.ready.then(function () { raf(landOn); }); else on(window, 'load', landOn);
  }

  /* ------------------------------------------------ /lab: category filter (appears once there are 2+ categories) */
  $$('[data-filter]').forEach(function (b) {
    on(b, 'click', function () {
      var f = b.getAttribute('data-filter');
      $$('[data-filter]').forEach(function (x) { x.setAttribute('aria-pressed', x === b ? 'true' : 'false'); });
      $$('.lx').forEach(function (x) { x.hidden = !!f && x.getAttribute('data-cat') !== f; });
    });
  });

  /* ------------------------------------------------ footer eyes */
  (function eyes() {
    var foot = $('[data-footer]'); if (!foot) return;
    var ej = $('[data-eye="j"]', foot), ei = $('[data-eye="i"]', foot);
    if (!ej || !ei) return;
    var pj = $('.pu', ej), pi = $('.pu', ei);
    function look(x, y) {
      if (reduce()) return;
      var max = window.innerWidth < 600 ? 5 : 14;
      [[ej, pj], [ei, pi]].forEach(function (pair) {
        var r = pair[0].getBoundingClientRect(), cx = r.left + r.width / 2, cy = r.top + r.height / 2;
        var dx = x - cx, dy = y - cy, dist = Math.sqrt(dx * dx + dy * dy) || 1, m = Math.min(max, dist / 12);
        pair[1].style.transform = 'translate(' + (dx / dist * m).toFixed(1) + 'px,' + (dy / dist * m).toFixed(1) + 'px)';
      });
    }
    on(d, 'pointermove', function (e) {
      if (e.pointerType !== 'mouse') return;
      var r = foot.getBoundingClientRect(); if (r.bottom < 0 || r.top > window.innerHeight) return;
      look(e.clientX, e.clientY);
    }, { passive: true });
    on(foot, 'pointerdown', function (e) { if (e.pointerType !== 'mouse') look(e.clientX, e.clientY); });
    on(foot, 'mouseleave', function () { [pj, pi].forEach(function (p) { p.style.transform = ''; }); });
  }());

  /* ------------------------------------------------ CASE STUDIES */
  if (body.classList.contains('case')) {
    var secs = $$('.cs-text .sec[id]');
    var railLinks = $$('.rail [data-rail]'), barLinks = $$('.secbar [data-rail]');
    var bar = $('[data-secbar]'), barN = bar && $('.secbar-n', bar), barT = bar && $('.secbar-t', bar), prog = bar && $('.secbar-prog', bar);
    var barBtn = bar && $('.secbar-btn', bar), barList = bar && $('#secbar-list');
    var main = $('main'), ending = $('[data-ending]');
    var curSec = null;
    function trackSections() {
      var nh = navH() + (bar && bar.offsetParent ? bar.offsetHeight : 0), line = nh + 0.3 * (window.innerHeight - nh), idx = 0;
      secs.forEach(function (s, i) { if (s.getBoundingClientRect().top <= line) idx = i; });
      var id = secs[idx] && secs[idx].id;
      if (id !== curSec) {
        curSec = id;
        railLinks.concat(barLinks).forEach(function (a) {
          var is = a.getAttribute('data-rail') === id; a.classList.toggle('on', is);
          if (is) a.setAttribute('aria-current', 'location'); else a.removeAttribute('aria-current');
        });
        if (barN) { barN.textContent = String(idx + 1).padStart(2, '0'); var src = barLinks[idx]; barT.textContent = src ? src.lastChild.textContent : ''; }
      }
      if (prog && main) {
        var top = $('.cs-cols').getBoundingClientRect().top, end = ending.getBoundingClientRect().top;
        var p = Math.max(0, Math.min(1, (line - top) / Math.max(1, end - top)));
        prog.style.setProperty('--p', p.toFixed(4));
      }
    }
    var tp = false;
    on(window, 'scroll', function () { if (!tp) { tp = true; raf(function () { tp = false; trackSections(); }); } }, { passive: true });
    on(window, 'resize', trackSections); trackSections();
    function goSec(a, e) {
      var t = d.getElementById(a.getAttribute('data-rail')); if (!t) return;
      e.preventDefault();
      var extra = bar && bar.offsetParent ? bar.offsetHeight : 0;
      var y = t.getBoundingClientRect().top + window.scrollY - navH() - extra - 24;
      window.scrollTo({ top: y, behavior: reduce() ? 'auto' : 'smooth' });
      if (!t.hasAttribute('tabindex')) t.setAttribute('tabindex', '-1'); t.focus({ preventScroll: true });
      history.replaceState(null, '', '#' + t.id);
    }
    railLinks.forEach(function (a) { on(a, 'click', function (e) { goSec(a, e); }); });
    function closeList(focusBtn) { if (!barList || barList.hidden) return; barList.hidden = true; barBtn.setAttribute('aria-expanded', 'false'); if (focusBtn) barBtn.focus(); }
    barLinks.forEach(function (a) { on(a, 'click', function (e) { closeList(false); goSec(a, e); }); });
    on(barBtn, 'click', function () { var open = barList.hidden; barList.hidden = !open; barBtn.setAttribute('aria-expanded', open ? 'true' : 'false'); if (open) { var f = $('a.on', barList) || $('a', barList); if (f) f.focus(); } });
    on(bar, 'keydown', function (e) { if (e.key === 'Escape') closeList(true); });
    on(d, 'click', function (e) { if (bar && !bar.contains(e.target)) closeList(false); });
    on($('[data-top]'), 'click', function (e) { e.preventDefault(); window.scrollTo({ top: 0, behavior: reduce() ? 'auto' : 'smooth' }); main.focus({ preventScroll: true }); });

    /* ending: rising images and the glancing dot */
    if (ending) {
      $$('[data-edge]', ending).forEach(function (a) {
        var side = a.getAttribute('data-edge');
        var enter = function () { ending.classList.remove('look-prev', 'look-next'); ending.classList.add('look-' + side); };
        var leave = function () { ending.classList.remove('look-' + side); };
        on(a, 'mouseenter', enter); on(a, 'mouseleave', leave); on(a, 'focus', enter); on(a, 'blur', leave);
      });
    }

    /* gallery (D3): snap, drag, arrows disabled at the ends, counter, ← → when focused */
    (function galleryInit() {
      var wrap = $('[data-gallery]'); if (!wrap) return;
      var gal = $('.gal', wrap), slides = $$('.sl', gal), prev = $('[data-gal-prev]', wrap), next = $('[data-gal-next]', wrap), cnt = $('[data-gal-i]', wrap);
      function step() { var s = slides[0]; return s.getBoundingClientRect().width + parseFloat(getComputedStyle(gal).columnGap || 24); }
      function index() { var st = step(); return Math.max(0, Math.min(slides.length - 1, Math.round(gal.scrollLeft / st))); }
      function state() {
        var max = gal.scrollWidth - gal.clientWidth - 8;
        prev.setAttribute('aria-disabled', gal.scrollLeft <= 8 ? 'true' : 'false');
        next.setAttribute('aria-disabled', gal.scrollLeft >= max ? 'true' : 'false');
        var i = gal.scrollLeft >= max ? slides.length - 1 : index();
        cnt.textContent = i + 1;
      }
      function go(dir) { gal.scrollBy({ left: dir * step(), behavior: reduce() ? 'auto' : 'smooth' }); }
      on(prev, 'click', function () { if (prev.getAttribute('aria-disabled') !== 'true') go(-1); });
      on(next, 'click', function () { if (next.getAttribute('aria-disabled') !== 'true') go(1); });
      on(gal, 'scroll', function () { raf(state); }, { passive: true });
      // Keep the gallery keyboard-operable after its previous/next controls receive focus.
      on(wrap, 'keydown', function (e) {
        if (!e.target.matches('.gal, .zi, [data-gal-prev], [data-gal-next]')) return;
        if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
        if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
      });
      // drag to scroll with a mouse; movement over 6px is a drag, never an open
      var down = null;
      on(gal, 'pointerdown', function (e) { if (e.pointerType !== 'mouse' || e.button !== 0) return; down = { x: e.clientX, s: gal.scrollLeft, moved: false }; });
      on(window, 'pointermove', function (e) {
        if (!down) return;
        var dx = e.clientX - down.x;
        if (!down.moved && Math.abs(dx) > 6) { down.moved = true; gal.classList.add('dragging'); }
        if (down.moved) gal.scrollLeft = down.s - dx;
      });
      on(window, 'pointerup', function () {
        if (!down) return;
        var was = down.moved; down = null;
        if (was) {
          gal.classList.remove('dragging');
          gal._suppress = true; setTimeout(function () { gal._suppress = false; }, 50);
          var i = index(); gal.scrollTo({ left: i * step(), behavior: reduce() ? 'auto' : 'smooth' });
        }
      });
      gal._goTo = function (i) { gal.scrollTo({ left: i * step(), behavior: 'auto' }); };
      on(window, 'resize', state); state();
    }());

    /* lightbox (D6) */
    (function lightbox() {
      var triggers = $$('[data-lb]'); if (!triggers.length) return;
      var lb = d.createElement('div');
      lb.className = 'lb'; lb.hidden = true;
      lb.setAttribute('role', 'dialog'); lb.setAttribute('aria-modal', 'true');
      lb.innerHTML =
        '<div class="lb-top"><p class="mono lb-set"><span class="lb-setname"></span><span class="lb-count"></span></p>' +
        '<div style="display:flex;align-items:center;gap:14px"><span class="mono lb-hint">Click image to zoom</span>' +
        '<button type="button" class="lbb lb-close" aria-label="Close image viewer"><span class="mono">Close</span><span aria-hidden="true">✕</span></button></div></div>' +
        '<div class="lb-stage"><img class="lb-img" alt=""></div>' +
        '<button type="button" class="lbb lb-prev" aria-label="Previous screen">←</button>' +
        '<button type="button" class="lbb lb-next" aria-label="Next screen">→</button>' +
        '<div class="lb-band"><div class="lb-txt" aria-live="polite"><p class="mono lb-name"></p><p class="lb-cap"></p></div>' +
        '<div class="lb-side"><div class="lb-dots" aria-hidden="true"></div>' +
        '<p class="lb-keys"><span class="kbd lb-mv">←</span><span class="kbd lb-mv">→</span><span class="lb-mv">move</span> <span class="kbd" style="margin-left:8px">Esc</span> close</p>' +
        '<p class="lb-swipe"><span class="lb-mv">Swipe to move · </span>Pinch or double-tap to zoom · Swipe down to close</p>' +
        '<div class="lb-mnav"><button type="button" class="lbb lb-mprev" aria-label="Previous screen">←</button><button type="button" class="lbb lb-mnext" aria-label="Next screen">→</button></div></div></div>';
      body.appendChild(lb);
      var img = $('.lb-img', lb), stage = $('.lb-stage', lb);
      var setName = $('.lb-setname', lb), count = $('.lb-count', lb), nameEl = $('.lb-name', lb), capEl = $('.lb-cap', lb), dotsEl = $('.lb-dots', lb), hint = $('.lb-hint', lb);
      var btnPrev = [$('.lb-prev', lb), $('.lb-mprev', lb)], btnNext = [$('.lb-next', lb), $('.lb-mnext', lb)];
      var set = [], i = 0, opener = null, zoom = 1;
      function items(id) { return triggers.filter(function (t) { return t.getAttribute('data-lb') === id; }).sort(function (a, b) { return a.getAttribute('data-lb-i') - b.getAttribute('data-lb-i'); }); }
      function esc(s) { var x = d.createElement('span'); x.textContent = s; return x.innerHTML; }
      function setZoom(z, cx, cy) {
        zoom = z; stage.classList.toggle('zoomed', z > 1);
        hint.textContent = z > 1 ? 'Click to fit' : 'Click image to zoom';
        if (z > 1) {
          var fitW = img._fitW, fitH = img._fitH;
          img.style.width = (fitW * z) + 'px'; img.style.height = (fitH * z) + 'px';
          var w = fitW * z, h = fitH * z, sw = stage.clientWidth, sh = stage.clientHeight;
          img.style.margin = (h < sh ? (sh - h) / 2 : 0) + 'px ' + (w < sw ? (sw - w) / 2 : 0) + 'px';
          stage.scrollLeft = Math.max(0, (cx != null ? cx : .5) * w - sw / 2);
          stage.scrollTop = Math.max(0, (cy != null ? cy : 0) * h - sh / 2);
        } else { img.style.width = img.style.height = img.style.margin = ''; }
      }
      function show() {
        var t = set[i], n = set.length;
        setZoom(1);
        img.style.animation = 'none'; void img.offsetWidth; img.style.animation = '';
        img.src = '/images/' + t.getAttribute('data-lb-img') + '.webp';
        var alt = $('img', t).getAttribute('alt'); img.alt = alt;
        var name = t.getAttribute('data-lb-name'), sub = t.getAttribute('data-lb-sub'), cap = t.getAttribute('data-lb-cap');
        var gallery = t.getAttribute('data-lb').indexOf('gallery') > -1;
        nameEl.innerHTML = (gallery ? '<span class="acc">' + String(i + 1).padStart(2, '0') + '</span> — ' : '') + esc(name) + (sub ? '<span class="mu">' + esc(sub) + '</span>' : '');
        capEl.textContent = cap; capEl.hidden = !cap;
        count.textContent = String(i + 1).padStart(2, '0') + ' / ' + String(n).padStart(2, '0');
        lb.classList.toggle('single', n < 2);
        dotsEl.innerHTML = set.map(function (_, k) { return '<i' + (k === i ? ' class="on"' : '') + '></i>'; }).join('');
        btnPrev.forEach(function (b) { b.setAttribute('aria-disabled', i === 0 ? 'true' : 'false'); });
        btnNext.forEach(function (b) { b.setAttribute('aria-disabled', i === n - 1 ? 'true' : 'false'); });
        var label = gallery ? 'POSA screens, image ' + (i + 1) + ' of ' + n + ': ' + name : (n > 1 ? setName.textContent + ', image ' + (i + 1) + ' of ' + n + ': ' + name : 'Image: ' + alt);
        lb.setAttribute('aria-label', label);
        var fit = function () {
          var sw = stage.clientWidth, sh = stage.clientHeight, r = Math.min(sw / img.naturalWidth, sh / img.naturalHeight, 1);
          img._fitW = img.naturalWidth * r; img._fitH = img.naturalHeight * r;
        };
        if (img.complete && img.naturalWidth) fit(); else img.onload = fit;
      }
      function open(t) {
        opener = t; set = items(t.getAttribute('data-lb')); i = set.indexOf(t);
        var gallery = t.getAttribute('data-lb').indexOf('gallery') > -1;
        setName.textContent = gallery ? 'POSA · Screens' : (body.getAttribute('data-project') || '');
        lb.hidden = false; root.classList.add('lb-open'); setInert(true);
        show(); $('.lb-close', lb).focus();
      }
      function close() {
        lb.hidden = true; root.classList.remove('lb-open'); setInert(false);
        var last = set[i] || opener;
        var gal = last && last.closest('.gal');
        if (gal && gal._goTo) gal._goTo(set.indexOf(last));
        (last || opener).focus({ preventScroll: !!gal });
      }
      function go(dir) { var n = i + dir; if (n < 0 || n >= set.length) return; i = n; show(); }
      triggers.forEach(function (t) {
        on(t, 'click', function (e) { var g = t.closest('.gal'); if (g && g._suppress) { e.preventDefault(); return; } open(t); });
      });
      on($('.lb-close', lb), 'click', close);
      btnPrev.forEach(function (b) { on(b, 'click', function () { go(-1); }); });
      btnNext.forEach(function (b) { on(b, 'click', function () { go(1); }); });
      on(lb, 'keydown', function (e) { if (e.key === 'Tab') trap(lb, e); });
      // Keep navigation active even if the browser moves focus away from the dialog controls.
      on(d, 'keydown', function (e) {
        if (lb.hidden || e.altKey || e.ctrlKey || e.metaKey) return;
        if (e.key === 'Escape') { e.preventDefault(); close(); }
        else if (e.key === 'ArrowRight') { e.preventDefault(); go(1); }
        else if (e.key === 'ArrowLeft') { e.preventDefault(); go(-1); }
        else if (e.key === 'Home') { e.preventDefault(); i = 0; show(); }
        else if (e.key === 'End') { e.preventDefault(); i = set.length - 1; show(); }
      });
      // desktop: click toggles fit and 1.7×
      on(img, 'click', function (e) {
        if (img._touch) return;
        var r = img.getBoundingClientRect();
        if (zoom > 1) setZoom(1); else setZoom(1.7, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
      });
      // touch: swipe to move, swipe down to close, double-tap and pinch to zoom
      var pts = {}, start = null, pinch = null, lastTap = 0;
      on(stage, 'pointerdown', function (e) {
        if (e.pointerType === 'mouse') return;
        img._touch = true; pts[e.pointerId] = { x: e.clientX, y: e.clientY };
        var ids = Object.keys(pts);
        if (ids.length === 1) start = { x: e.clientX, y: e.clientY, t: Date.now() };
        if (ids.length === 2) { var a = pts[ids[0]], b = pts[ids[1]]; pinch = { d: Math.hypot(a.x - b.x, a.y - b.y), z: zoom }; start = null; }
      });
      on(stage, 'pointermove', function (e) {
        if (!pts[e.pointerId]) return; pts[e.pointerId] = { x: e.clientX, y: e.clientY };
        var ids = Object.keys(pts);
        if (pinch && ids.length === 2) {
          var a = pts[ids[0]], b = pts[ids[1]], z = Math.max(1, Math.min(4, pinch.z * Math.hypot(a.x - b.x, a.y - b.y) / pinch.d));
          if (Math.abs(z - zoom) > .02) setZoom(z);
        } else if (start && zoom === 1) {
          var dy = e.clientY - start.y; if (dy > 0) img.style.transform = 'translateY(' + dy + 'px)';
        }
      });
      var up = function (e) {
        if (!pts[e.pointerId]) return; delete pts[e.pointerId];
        if (Object.keys(pts).length < 2) pinch = null;
        if (!start) return;
        var dx = e.clientX - start.x, dy = e.clientY - start.y, dt = Date.now() - start.t; start = null;
        img.style.transform = '';
        if (zoom > 1) { if (Math.abs(dx) < 10 && Math.abs(dy) < 10 && Date.now() - lastTap < 300) setZoom(1); lastTap = Date.now(); return; }
        if (dy > 80 && Math.abs(dy) > Math.abs(dx)) { close(); return; }
        if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy)) { go(dx < 0 ? 1 : -1); return; }
        if (Math.abs(dx) < 10 && Math.abs(dy) < 10 && dt < 300) {
          if (Date.now() - lastTap < 300) { var r = img.getBoundingClientRect(); setZoom(2, (e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height); lastTap = 0; }
          else lastTap = Date.now();
        }
      };
      on(stage, 'pointerup', up); on(stage, 'pointercancel', up);
      on(window, 'resize', function () { if (!lb.hidden) show(); });
    }());
  }

  /* ------------------------------------------------ page transition: the clicked plate becomes the case-study hero */
  if ('startViewTransition' in d || CSS.supports('view-transition-name: none')) {
    $$('a[data-vt]').forEach(function (a) {
      on(a, 'click', function () { if (reduce()) return; var im = $('img', a); if (im) im.style.viewTransitionName = 'lead'; });
    });
    var lead = $('.lead .lead-img'); if (lead && !reduce()) lead.style.viewTransitionName = 'lead';
    on(window, 'pageshow', function () { $$('a[data-vt] img').forEach(function (im) { im.style.viewTransitionName = ''; }); });
  }
}());
