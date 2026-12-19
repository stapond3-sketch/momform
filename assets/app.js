/* 한장서식 — 공통 스크립트
   · 다크 모드 전환(브라우저 저장)
   · 모바일 메뉴
   · 인쇄 버튼
   · localStorage 안전 저장/불러오기 (서버 전송 없음) */
(function () {
  'use strict';
  var KEY = 'hj.';
  var root = document.documentElement;

  /* 저장된 테마가 있으면 적용 */
  try {
    var t = localStorage.getItem(KEY + 'theme');
    if (t === 'dark' || t === 'light') root.setAttribute('data-theme', t);
  } catch (e) {}

  function currentTheme() {
    var attr = root.getAttribute('data-theme');
    if (attr) return attr;
    return window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
  }

  function paintThemeBtn() {
    var btn = document.getElementById('themeBtn');
    if (!btn) return;
    var dark = currentTheme() === 'dark';
    btn.textContent = dark ? '☀️' : '🌙';
    btn.setAttribute('aria-label', dark ? '라이트 모드로 보기' : '다크 모드로 보기');
    btn.title = dark ? '라이트 모드' : '다크 모드';
  }

  document.addEventListener('DOMContentLoaded', function () {
    paintThemeBtn();

    var themeBtn = document.getElementById('themeBtn');
    if (themeBtn) {
      themeBtn.addEventListener('click', function () {
        var next = currentTheme() === 'dark' ? 'light' : 'dark';
        root.setAttribute('data-theme', next);
        try { localStorage.setItem(KEY + 'theme', next); } catch (e) {}
        paintThemeBtn();
      });
    }

    var menuBtn = document.getElementById('menuBtn');
    var nav = document.getElementById('nav');
    if (menuBtn && nav) {
      menuBtn.addEventListener('click', function () {
        var open = nav.classList.toggle('open');
        menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      nav.addEventListener('click', function (e) {
        if (e.target.tagName === 'A') nav.classList.remove('open');
      });
    }

    /* 상단 메뉴 그룹(학습지) 드롭다운 */
    var navGroups = document.querySelectorAll('.nav-group');
    navGroups.forEach(function (g) {
      var t = g.querySelector('.nav-toggle');
      if (!t) return;
      t.addEventListener('click', function (e) {
        e.preventDefault();
        var open = !g.classList.contains('open');
        navGroups.forEach(function (o) {
          if (o !== g) {
            o.classList.remove('open');
            var ot = o.querySelector('.nav-toggle');
            if (ot) ot.setAttribute('aria-expanded', 'false');
          }
        });
        g.classList.toggle('open', open);
        t.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
    });
    document.addEventListener('click', function (e) {
      if (!e.target.closest || !e.target.closest('.nav-group')) {
        navGroups.forEach(function (g) {
          g.classList.remove('open');
          var t = g.querySelector('.nav-toggle');
          if (t) t.setAttribute('aria-expanded', 'false');
        });
      }
    });
    document.addEventListener('keydown', function (e) {
      if (e.key === 'Escape') {
        navGroups.forEach(function (g) {
          g.classList.remove('open');
          var t = g.querySelector('.nav-toggle');
          if (t) t.setAttribute('aria-expanded', 'false');
        });
      }
    });

    document.querySelectorAll('[data-print]').forEach(function (b) {
      b.addEventListener('click', function () { window.print(); });
    });

    document.querySelectorAll('[data-year]').forEach(function (el) {
      el.textContent = String(new Date().getFullYear());
    });

    /* 홈 카테고리 필터 탭 */
    var catTabs = document.querySelectorAll('[data-cat-filter]');
    var catCards = document.querySelectorAll('#toolGrid [data-cat]');
    if (catTabs.length && catCards.length) {
      var filterCats = function (cat) {
        for (var i = 0; i < catCards.length; i++) {
          var on = cat === 'all' || catCards[i].getAttribute('data-cat') === cat;
          catCards[i].classList.toggle('hidden', !on);
        }
        for (var j = 0; j < catTabs.length; j++) {
          catTabs[j].setAttribute('aria-selected', catTabs[j].getAttribute('data-cat-filter') === cat ? 'true' : 'false');
        }
      };
      for (var k = 0; k < catTabs.length; k++) {
        catTabs[k].addEventListener('click', function () {
          filterCats(this.getAttribute('data-cat-filter'));
        });
      }
    }
  });

  /* =========================================================
     GA4 클릭·인쇄 추적 (gtag가 있을 때만 전송)
     · tool_card_click / nav_click / filter_click / print_form
     · fill_example / event_outbound_click / guide_toggle
     ========================================================= */
  function track(name, params) {
    if (typeof window.gtag !== 'function') return;
    try { window.gtag('event', name, params || {}); } catch (e) {}
  }
  function absUrl(a) {
    try { return a && a.href ? a.href : ''; } catch (e) { return ''; }
  }
  function pagePath() {
    return (window.location && window.location.pathname) ? window.location.pathname : '';
  }
  function cleanLabel(el) {
    if (!el) return '';
    if (el.getAttribute && el.getAttribute('data-track-label')) return el.getAttribute('data-track-label');
    var clone = el.cloneNode(true);
    if (clone.querySelectorAll) {
      var counts = clone.querySelectorAll('.tab-n');
      for (var i = 0; i < counts.length; i++) counts[i].parentNode.removeChild(counts[i]);
    }
    return (clone.textContent || '').replace(/\s+/g, ' ').trim();
  }
  function formTitle() {
    var h1 = document.querySelector('main h1, h1');
    return h1 ? (h1.textContent || '').replace(/\s+/g, ' ').trim() : (document.title || '').split('|')[0].trim();
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;

    /* 홈 도구 카드 */
    var toolCard = t.closest('#toolGrid .card');
    if (toolCard) {
      var h3 = toolCard.querySelector('h3');
      track('tool_card_click', {
        tool_name: h3 ? h3.textContent.trim() : '',
        target_url: absUrl(toolCard),
        category: toolCard.getAttribute('data-cat') || ''
      });
      return;
    }

    /* 상단·푸터 내비게이션 */
    var navLink = t.closest('.site-header .nav a, .site-footer .footer-links a');
    if (navLink) {
      track('nav_click', { link_text: cleanLabel(navLink), target_url: absUrl(navLink) });
      return;
    }

    /* 이벤트 외부 링크 */
    var evLink = t.closest('.ev-link, .ev-link-out');
    if (evLink) {
      var src = evLink.hasAttribute('data-ev-title') ? evLink : (evLink.closest('[data-ev-title]') || evLink);
      track('event_outbound_click', {
        event_title: src.getAttribute('data-ev-title') || cleanLabel(evLink),
        org: src.getAttribute('data-ev-org') || '',
        category: src.getAttribute('data-ev-cat') || ''
      });
      return;
    }

    /* 필터·탭 */
    var filterEl = t.closest('[data-cat-filter],[data-filter],[data-view],[data-age-filter],[data-book-filter],[data-cont-filter],[data-hg-kind],[data-ab-kind],[data-ab-range]');
    if (filterEl) {
      track('filter_click', { page_path: pagePath(), filter_label: cleanLabel(filterEl) });
      return;
    }

    /* 인쇄 / PDF 저장 */
    var printBtn = t.closest('[data-print]');
    if (printBtn) {
      track('print_form', { page_path: pagePath(), form_title: formTitle() });
      return;
    }

    /* 예시 채우기 / 초기화 */
    var exFill = t.closest('[data-example-fill]');
    if (exFill) {
      track('fill_example', { page_path: pagePath(), action: exFill.getAttribute('data-example-fill') || 'fill' });
      return;
    }
    var exReset = t.closest('[data-example-reset]');
    if (exReset) {
      track('fill_example', { page_path: pagePath(), action: 'reset' });
      return;
    }
  });

  /* 안내 아코디언 열기 */
  document.querySelectorAll('details.guide-accordion').forEach(function (d) {
    d.addEventListener('toggle', function () {
      if (d.open) track('guide_toggle', { page_path: pagePath() });
    });
  });

  /* 공용 저장소 — 이 브라우저에만 저장되고 어디로도 전송되지 않습니다. */
  window.HJ = {
    get: function (k, fallback) {
      try {
        var v = localStorage.getItem(KEY + k);
        return v === null ? fallback : JSON.parse(v);
      } catch (e) { return fallback; }
    },
    set: function (k, v) {
      try { localStorage.setItem(KEY + k, JSON.stringify(v)); return true; } catch (e) { return false; }
    },
    del: function (k) {
      try { localStorage.removeItem(KEY + k); } catch (e) {}
    },
    /* 날짜 도우미 */
    parseDate: function (str) {
      if (!str) return null;
      var p = str.split('-');
      if (p.length !== 3) return null;
      var d = new Date(Number(p[0]), Number(p[1]) - 1, Number(p[2]));
      return isNaN(d.getTime()) ? null : d;
    },
    addDays: function (d, n) {
      var c = new Date(d.getTime());
      c.setDate(c.getDate() + n);
      return c;
    },
    fmt: function (d) {
      if (!d) return '';
      return d.getFullYear() + '. ' + (d.getMonth() + 1) + '. ' + d.getDate() + '.';
    },
    fmtShort: function (d) {
      if (!d) return '';
      return (d.getMonth() + 1) + '/' + d.getDate();
    },
    weekday: function (d) {
      return ['일', '월', '화', '수', '목', '금', '토'][d.getDay()] + '요일';
    },
    todayISO: function () {
      var d = new Date();
      var m = String(d.getMonth() + 1).padStart(2, '0');
      var day = String(d.getDate()).padStart(2, '0');
      return d.getFullYear() + '-' + m + '-' + day;
    }
  };
})();
