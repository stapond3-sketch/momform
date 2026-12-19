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
