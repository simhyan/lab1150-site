// LAB 1150 — 작은 동작만 담당 (외부 요청·추적 없음)
(function () {
  var d = document, root = d.documentElement;
  root.classList.add('js');
  var en = root.lang === 'en';

  // 헤더 경계선
  var hd = d.querySelector('.hd');
  var onScroll = function () { if (hd) hd.classList.toggle('scrolled', window.scrollY > 8); };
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

  // 현재 보고 있는 메뉴 표시 (메인)
  var secs = ['apps', 'philosophy', 'about'].map(function (id) { return d.getElementById(id); }).filter(Boolean);
  if (secs.length && 'IntersectionObserver' in window) {
    var links = d.querySelectorAll('.nav a[data-sec]');
    var so = new IntersectionObserver(function (es) {
      es.forEach(function (e) {
        if (!e.isIntersecting) return;
        links.forEach(function (a) { a.classList.toggle('on', a.getAttribute('data-sec') === e.target.id); });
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
