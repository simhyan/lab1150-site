// LAB 1150 — 작은 동작만 담당 (외부 요청·추적 없음)
(function () {
  var d = document, root = d.documentElement;
  root.classList.add('js');
  var en = root.lang === 'en';

  // 헤더 경계선
  var hd = d.querySelector('.hd');
  var onScroll = function () { if (hd) hd.classList.toggle('scrolled', window.scrollY > 60); };
  window.addEventListener('scroll', onScroll, { passive: true }); onScroll();

  // 모바일 메뉴
  var btn = d.querySelector('.menu-btn'), nav = d.getElementById('nav');
  if (btn && nav) {
    var setOpen = function (o) {
      nav.classList.toggle('open', o); btn.setAttribute('aria-expanded', o ? 'true' : 'false');
      btn.setAttribute('aria-label', en ? (o ? 'Close menu' : 'Open menu') : (o ? '메뉴 닫기' : '메뉴 열기'));
    };
    btn.addEventListener('click', function () { setOpen(btn.getAttribute('aria-expanded') !== 'true'); });
    nav.addEventListener('click', function (e) { if (e.target.closest('a')) setOpen(false); });
    d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && nav.classList.contains('open')) { setOpen(false); btn.focus(); } });
    window.matchMedia('(min-width:821px)').addEventListener('change', function () { setOpen(false); });
  }

  // 스크롤 등장
  var els = d.querySelectorAll('.rv');
  if ('IntersectionObserver' in window) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('in'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    els.forEach(function (el) { io.observe(el); });
  } else els.forEach(function (el) { el.classList.add('in'); });

  // 홈: 배너 넘기기
  var ban = d.querySelector('.banner'), calm = window.matchMedia('(prefers-reduced-motion:reduce)').matches;
  if (ban) {
    var tr = ban.querySelector('.track'), dots = ban.querySelectorAll('.dots button'), ps = ban.querySelector('.pause');
    var now = function () { return Math.round(tr.scrollLeft / tr.clientWidth); };
    var go = function (i) { tr.scrollTo({ left: i * tr.clientWidth, behavior: calm ? 'auto' : 'smooth' }); };
    var stopped = calm, hold = false, last = Date.now();
    var paint = function () { ps.setAttribute('aria-pressed', stopped ? 'true' : 'false'); ps.setAttribute('aria-label', en ? (stopped ? 'Play banner' : 'Pause banner') : (stopped ? '배너 넘기기' : '배너 멈추기')); };
    tr.addEventListener('scroll', function () { last = Date.now(); var n = now(); dots.forEach(function (b, i) { b.setAttribute('aria-current', i === n ? 'true' : 'false'); }); }, { passive: true });
    dots.forEach(function (b, i) { b.addEventListener('click', function () { go(i); }); });
    ps.addEventListener('click', function () { stopped = !stopped; last = Date.now(); paint(); });
    ban.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse') hold = true; });
    ban.addEventListener('pointerleave', function () { hold = false; last = Date.now(); });
    ban.addEventListener('focusin', function () { hold = true; });
    ban.addEventListener('focusout', function () { hold = false; last = Date.now(); });
    window.addEventListener('resize', function () { tr.scrollTo({ left: now() * tr.clientWidth, behavior: 'auto' }); });
    setInterval(function () { if (!stopped && !hold && !d.hidden && Date.now() - last > 5000) { last = Date.now(); go((now() + 1) % dots.length); } }, 500);
    paint();
  }

  // 홈: 게임 분야 고르기
  var tabBtns = d.querySelectorAll('.tabrow button'), cards = d.querySelectorAll('.card[data-cat]');
  var more = d.querySelector('.more'), less = d.querySelector('.less');
  if (more) more.addEventListener('click', function () { less.classList.remove('less'); less.children[6].querySelector('a').focus(); });
  tabBtns.forEach(function (b) {
    b.addEventListener('click', function () {
      var k = b.getAttribute('data-tab'); less.classList.remove('less');
      tabBtns.forEach(function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
      cards.forEach(function (c) { c.hidden = k !== 'all' && c.getAttribute('data-cat') !== k; });
    });
  });

  // 홈: 업데이트 소식이 옆으로 흐르게 (한 벌 더 이어 붙임)
  var belt = d.querySelector('.belt');
  if (belt && !calm) {
    var ul = belt.querySelector('ul');
    Array.prototype.slice.call(ul.children).forEach(function (li) { var c = li.cloneNode(true); c.setAttribute('aria-hidden', 'true'); ul.appendChild(c); });
    belt.classList.add('run');
  }

  // 홈: 앱·게임 찾기 (화면에 있는 카드에서만 찾음)
  var find = d.querySelector('.find');
  if (find) {
    var inp = find.querySelector('input'), box = find.querySelector('.hits');
    var list = Array.prototype.map.call(d.querySelectorAll('[data-find]'), function (c) {
      var lines = Array.prototype.map.call(c.querySelectorAll('.tt p'), function (p) { return p.textContent; }).join(' ');
      return { t: lines, s: c.querySelector('h3').textContent, u: c.querySelector('.hit').getAttribute('href'), k: c.textContent.toLowerCase().replace(/\s+/g, '') };
    });
    var show = function () {
      var q = inp.value.toLowerCase().replace(/\s+/g, ''); box.textContent = ''; box.hidden = !q; if (!q) return;
      var r = list.filter(function (x) { return x.k.indexOf(q) >= 0; });
      r.forEach(function (x) { var a = d.createElement('a'), m = d.createElement('small'); a.href = x.u; a.textContent = x.t; m.textContent = x.s; a.appendChild(m); box.appendChild(a); });
      if (!r.length) { var p = d.createElement('p'); p.textContent = en ? 'No matching app or game.' : '맞는 앱이나 게임이 없습니다.'; box.appendChild(p); }
    };
    inp.addEventListener('input', show); inp.addEventListener('focus', show);
    find.addEventListener('submit', function (e) { e.preventDefault(); var a = box.querySelector('a'); if (a) location.href = a.href; });
    d.addEventListener('click', function (e) { if (!find.contains(e.target)) box.hidden = true; });
    find.addEventListener('keydown', function (e) { if (e.key === 'Escape') { inp.focus(); box.hidden = true; } });
  }

  // 현재 보고 있는 메뉴 표시 (메인)
  var secs = ['apps', 'games', 'about'].map(function (id) { return d.getElementById(id); }).filter(Boolean);
  if (secs.length && 'IntersectionObserver' in window) {
    var links = d.querySelectorAll('.nav a[data-sec]');
    var so = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        links.forEach(function (a) { if (a.getAttribute('data-sec') === e.target.id) a.classList.toggle('on', e.isIntersecting); });
      });
    }, { rootMargin: '-45% 0px -50% 0px' });
    secs.forEach(function (s) { so.observe(s); });
  }

  // 전후 비교 슬라이더
  d.querySelectorAll('.compare').forEach(function (c) {
    var input = c.querySelector('input'), dragging = false;
    var set = function (v) {
      v = Math.max(0, Math.min(100, v));
      c.style.setProperty('--pos', v + '%'); input.value = Math.round(v);
      input.setAttribute('aria-valuetext', (en ? 'Original ' : '원본 ') + Math.round(v) + (en ? '%, blurred ' : '%, 가림 적용 ') + (100 - Math.round(v)) + '%');
    };
    var fromX = function (x) { var r = c.getBoundingClientRect(); set((x - r.left) / r.width * 100); };
    c.addEventListener('pointerdown', function (e) {
      dragging = true; c.setPointerCapture(e.pointerId); fromX(e.clientX);
    });
    c.addEventListener('pointermove', function (e) { if (dragging) fromX(e.clientX); });
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(function (t) { c.addEventListener(t, function () { dragging = false; }); });
    input.addEventListener('input', function () { set(+input.value); });
    set(+input.value);
  });

  // 개인정보처리방침 언어 탭
  var tabs = d.querySelectorAll('[role="tab"]');
  tabs.forEach(function (t) {
    t.addEventListener('click', function () {
      tabs.forEach(function (o) {
        var on = o === t; o.setAttribute('aria-selected', on ? 'true' : 'false'); o.tabIndex = on ? 0 : -1;
        var p = d.getElementById(o.getAttribute('aria-controls')); if (p) p.hidden = !on;
      });
    });
    t.addEventListener('keydown', function (e) {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      var arr = Array.prototype.slice.call(tabs), i = arr.indexOf(t);
      var n = arr[(i + (e.key === 'ArrowRight' ? 1 : arr.length - 1)) % arr.length]; n.click(); n.focus();
    });
  });
})();
