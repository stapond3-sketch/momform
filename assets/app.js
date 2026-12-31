/* 맘폼 — 공통 스크립트
   · 모바일 메뉴
   · 인쇄 버튼
   · localStorage 안전 저장/불러오기 (서버 전송 없음)
   ※ 2026-12-19: 야간모드(🌙) 토글 삭제 — 웜 아이보리 라이트 한 가지 모드로 고정 */
(function () {
  'use strict';
  var KEY = 'hj.';

  document.addEventListener('DOMContentLoaded', function () {
    var menuBtn = document.getElementById('menuBtn');
    var nav = document.getElementById('nav');
    var navDim = document.getElementById('navDim');
    var setNavOpen = function (open) {
      if (!nav) return;
      nav.classList.toggle('open', open);
      document.body.classList.toggle('nav-open', open);
      if (menuBtn) menuBtn.setAttribute('aria-expanded', open ? 'true' : 'false');
    };
    if (menuBtn && nav) {
      /* 2026-12-22: 드로어 뒤 어두운 반투명 딤 — 탭하면 닫힘 */
      if (!navDim) {
        navDim = document.createElement('div');
        navDim.id = 'navDim';
        navDim.className = 'nav-dim';
        navDim.setAttribute('aria-hidden', 'true');
        document.body.appendChild(navDim);
      }
      menuBtn.addEventListener('click', function () {
        setNavOpen(!nav.classList.contains('open'));
      });
      navDim.addEventListener('click', function () { setNavOpen(false); });
      nav.addEventListener('click', function (e) {
        if (e.target.tagName === 'A') setNavOpen(false);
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
        setNavOpen(false);
      }
    });

    document.querySelectorAll('[data-print]').forEach(function (b) {
      b.addEventListener('click', function () {
        if (window.HJ && window.HJ.openPrint) window.HJ.openPrint(); else window.print();
      });
      if (b.hasAttribute('data-no-png')) return;
      var row = b.parentNode;
      if (!row || row.querySelector('.btn-png')) return;
      var pb = document.createElement('button');
      pb.type = 'button';
      pb.className = 'btn btn-sm btn-png';
      pb.setAttribute('data-save-png', '');
      pb.setAttribute('title', 'A4 종이를 고해상도 PNG 이미지로 저장');
      pb.innerHTML = '<span aria-hidden="true">🖼</span> PNG 저장';
      pb.addEventListener('click', function () {
        if (window.HJ && window.HJ.savePng) window.HJ.savePng();
      });
      row.insertBefore(pb, b.nextSibling);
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
  /* 2027-01-01: v1.js 자동 트래킹(filter_chip_click·print_pdf_click·png_save_click·outbound_click)이
     같은 클릭을 맡으므로, 옛 이벤트를 함께 보내 1클릭 2이벤트가 되지 않게 막는다. */
  var V1_OWNED_EVENTS = /^(filter_click|print_form|save_png|event_outbound_click)$/;
  function track(name, params) {
    if (typeof window.gtag !== 'function') return;
    if (window.__mfV1Track && V1_OWNED_EVENTS.test(name)) return;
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
    var evLink = t.closest('.ef-go, .ev-link, .ev-link-out');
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
    var filterEl = t.closest('[data-cat-filter],[data-filter],[data-view],[data-age-filter],[data-level-filter],[data-course-tab],[data-book-filter],[data-cont-filter],[data-region-filter],[data-type-filter],[data-hg-kind],[data-ab-kind],[data-ab-range]');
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

  /* =========================================================
     인쇄 · PDF · 이미지 저장 (2026-12-20)
     · 카카오톡·네이버·인스타그램 등 인앱 브라우저: 시스템 인쇄가 막혀 있어
       안내 모달 + 크롬/외부 브라우저로 바로 열기(intent / kakaotalk 스킴)
     · 일반 브라우저: 시스템 인쇄(window.print) 또는 현재 A4 시트를
       고해상도 PNG로 저장(외부 라이브러리·CDN 없음)
     ========================================================= */
  var IN_APP_RE = /KAKAOTALK|NAVER|Instagram|FBAN|FBAV|Line\/|LinkedInApp|DaumApps|Snapchat|Threads|Twitter|KAKAOSTORY/i;

  function isInApp() { return IN_APP_RE.test(navigator.userAgent || ''); }
  function isAndroid() { return /Android/i.test(navigator.userAgent || ''); }
  function isIOS() {
    return /iPhone|iPad|iPod/i.test(navigator.userAgent || '') ||
      (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
  }
  function pageUrlWithPrint() {
    try {
      var u = new URL(location.href);
      u.searchParams.set('print', '1');
      return u.href;
    } catch (e) { return location.href; }
  }
  function intentUrl(target) {
    var noScheme = target.replace(/^https?:\/\//i, '');
    return 'intent://' + noScheme + '#Intent;scheme=https;package=com.android.chrome;S.browser_fallback_url=' +
      encodeURIComponent(target) + ';end';
  }

  function modalHtml() {
    var inKakao = /KAKAOTALK/i.test(navigator.userAgent || '');
    var ext = pageUrlWithPrint();
    var h = '';
    h += '<div class="hj-modal-backdrop" data-hj-close></div>';
    h += '<div class="hj-modal-card" role="document">';
    h += '<button type="button" class="hj-modal-x" aria-label="닫기" data-hj-close>✕</button>';
    h += '<div class="hj-modal-badge">인앱 브라우저 안내</div>';
    h += '<h2 id="hjModalTitle">앱 안 브라우저에서는 인쇄 · PDF 저장이 막혀 있어요</h2>';
    h += '<p>카카오톡·네이버·인스타그램 같은 <b>앱 안의 브라우저</b>에서는 휴대폰의 인쇄·PDF 저장 창이 열리지 않아요. 아래 버튼으로 <b>크롬(외부 브라우저)에서 한 번에</b> 열면 인쇄 창이 바로 떠요.</p>';
    if (isAndroid()) {
      h += '<div class="hj-modal-btns">';
      h += '<a class="btn btn-primary hj-modal-open" href="' + intentUrl(ext) + '" data-hj-open>🚀 크롬으로 바로 열기</a>';
      h += '<a class="btn hj-modal-open" href="kakaotalk://web/openExternal?url=' + encodeURIComponent(ext) + '" data-hj-open>🌐 카카오톡 밖(외부 브라우저)으로 열기</a>';
      h += '</div>';
      h += '<p class="hj-modal-tip">버튼이 안 되면 오른쪽 위 <b>⋯</b> → <b>‘다른 브라우저로 열기’</b>를 눌러 주세요.' +
        (inKakao ? ' 카카오톡에서는 두 번째 버튼도 바로 외부 브라우저로 넘어가요.' : '') + '</p>';
    } else if (isIOS()) {
      h += '<div class="hj-modal-btns">';
      h += '<a class="btn btn-primary hj-modal-open" href="' + ext + '" data-hj-open>🌐 새 창으로 주소 열기</a>';
      h += '</div>';
      h += '<p class="hj-modal-tip">아이폰은 오른쪽 위 <b>⋯</b>(또는 공유) → <b>‘Safari로 열기’</b>를 누른 뒤, 사파리에서 <b>공유 → 인쇄</b> 또는 <b>이미지 저장</b>을 눌러 주세요.</p>';
    } else {
      h += '<div class="hj-modal-btns">';
      h += '<a class="btn btn-primary hj-modal-open" href="' + ext + '" data-hj-open>🌐 외부 브라우저로 열기</a>';
      h += '</div>';
      h += '<p class="hj-modal-tip">앱 오른쪽 위 <b>⋯</b> → <b>‘다른 브라우저로 열기’</b>를 눌러도 돼요.</p>';
    }
    h += '<button type="button" class="btn btn-sm hj-modal-close" data-hj-close>그냥 닫기</button>';
    h += '</div>';
    return h;
  }

  var hjLastFocus = null;
  function ensureModal() {
    var m = document.getElementById('hjInAppModal');
    if (!m) {
      m = document.createElement('div');
      m.id = 'hjInAppModal';
      m.className = 'hj-modal';
      m.setAttribute('aria-hidden', 'true');
      m.hidden = true;
      document.body.appendChild(m);
    }
    return m;
  }
  function closeModal(fromPop) {
    var m = document.getElementById('hjInAppModal');
    if (!m || m.hidden) return;
    m.hidden = true;
    m.setAttribute('aria-hidden', 'true');
    m.innerHTML = '';
    document.body.classList.remove('hj-modal-open');
    if (hjLastFocus && hjLastFocus.focus) { try { hjLastFocus.focus(); } catch (e) {} }
    if (fromPop !== true && history.state && history.state.momformModal) {
      try { history.back(); } catch (e) {}
    }
  }
  window.addEventListener('popstate', function () {
    var m = document.getElementById('hjInAppModal');
    if (m && !m.hidden) closeModal(true);
  });
  function showInAppModal() {
    var m = ensureModal();
    var wasHidden = m.hidden;
    m.innerHTML = modalHtml();
    m.hidden = false;
    if (wasHidden) { try { history.pushState({ momformModal: true }, '', location.href); } catch (e) {} }
    m.setAttribute('aria-hidden', 'false');
    document.body.classList.add('hj-modal-open');
    hjLastFocus = document.activeElement;
    m.querySelectorAll('[data-hj-close]').forEach(function (el) {
      el.addEventListener('click', function () { closeModal(); });
    });
    m.querySelectorAll('[data-hj-open]').forEach(function (el) {
      el.addEventListener('click', function () {
        track('inapp_open_external', { page_path: pagePath(), link: el.getAttribute('href') || '' });
      });
    });
    var cb = m.querySelector('.hj-modal-close');
    if (cb) { try { cb.focus(); } catch (e) {} }
  }
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape') {
      var m = document.getElementById('hjInAppModal');
      if (m && !m.hidden) closeModal();
    }
  });

  var hjToastTimer = null;
  function toast(msg, ms) {
    var t = document.getElementById('hjToast');
    if (!t) {
      t = document.createElement('div');
      t.id = 'hjToast';
      t.className = 'hj-toast';
      t.setAttribute('role', 'status');
      document.body.appendChild(t);
    }
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(hjToastTimer);
    hjToastTimer = setTimeout(function () { t.classList.remove('show'); }, ms || 3000);
  }

  /* ---------- A4 시트 → 고해상도 PNG ---------- */
  function blobToDataUrl(blob) {
    return new Promise(function (resolve, reject) {
      var fr = new FileReader();
      fr.onload = function () { resolve(fr.result); };
      fr.onerror = function () { reject(fr.error); };
      fr.readAsDataURL(blob);
    });
  }
  function cssTextAll() {
    var parts = [], i, j;
    var nodes = document.querySelectorAll('style');
    for (i = 0; i < nodes.length; i++) {
      var n = nodes[i];
      if (n.closest && n.closest('#printArea')) continue;
      if (n.textContent) parts.push(n.textContent);
    }
    for (i = 0; i < document.styleSheets.length; i++) {
      var sh = document.styleSheets[i];
      if (sh.ownerNode && sh.ownerNode.tagName === 'STYLE') continue;
      try {
        var rules = sh.cssRules;
        if (!rules) continue;
        var buf = '';
        for (j = 0; j < rules.length; j++) buf += rules[j].cssText + '\n';
        parts.push(buf);
      } catch (e) { /* cross-origin stylesheet: skip */ }
    }
    return parts.join('\n');
  }
  function inlineImages(root) {
    var imgs = Array.prototype.slice.call(root.querySelectorAll('img'));
    var jobs = imgs.map(function (im) {
      var src = im.getAttribute('src');
      if (!src || /^data:/i.test(src)) return Promise.resolve();
      try {
        var abs = new URL(src, location.href).href;
        return fetch(abs, { credentials: 'same-origin' }).then(function (res) {
          if (!res.ok) return null;
          return res.blob();
        }).then(function (blob) {
          if (!blob) return null;
          return blobToDataUrl(blob);
        }).then(function (dataUrl) {
          if (dataUrl) im.setAttribute('src', dataUrl);
          im.removeAttribute('loading');
          im.removeAttribute('srcset');
        }).catch(function () {});
      } catch (e) { return Promise.resolve(); }
    });
    return Promise.all(jobs);
  }
  function visibleSheet() {
    var area = document.getElementById('printArea');
    if (!area) return null;
    var papers = Array.prototype.slice.call(area.querySelectorAll('.paper')).filter(function (p) {
      return !p.classList.contains('hidden');
    });
    if (papers.length === 1) return papers[0];
    if (papers.length > 1) return area;
    if (area.children.length) return area;
    return null;
  }
  function copyFormState(orig, clone) {
    try {
      var a = orig.querySelectorAll('input, textarea, select');
      var b = clone.querySelectorAll('input, textarea, select');
      for (var i = 0; i < a.length && i < b.length; i++) {
        var s = a[i], d = b[i];
        if (s.tagName === 'INPUT') {
          var t = (s.type || '').toLowerCase();
          if (t === 'checkbox' || t === 'radio') {
            if (s.checked) d.setAttribute('checked', 'checked'); else d.removeAttribute('checked');
          } else {
            d.setAttribute('value', s.value);
          }
        } else if (s.tagName === 'TEXTAREA') {
          d.textContent = s.value;
        } else if (s.tagName === 'SELECT') {
          var os = s.options, od = d.options;
          for (var j = 0; j < os.length && j < od.length; j++) {
            if (os[j].selected) od[j].setAttribute('selected', 'selected'); else od[j].removeAttribute('selected');
          }
        }
      }
    } catch (e) {}
  }
  function pngFileName(sheet) {
    var base = '맘폼';
    try {
      var t = document.title.split('|')[0].replace(/[\\/:*?"<>|]/g, '').replace(/\s+/g, ' ').trim();
      if (t) base = t.slice(0, 40);
      var lab = sheet.getAttribute && sheet.getAttribute('data-label');
      if (lab) base += '-' + lab.replace(/[\\/:*?"<>|]/g, '').replace(/\s+/g, '');
      else if (sheet.id === 'printArea' || !lab) {
        var first = sheet.querySelector ? Array.prototype.slice.call(sheet.querySelectorAll('[data-label]')).filter(function (el) { return !el.classList.contains('hidden'); })[0] : null;
        if (first) base += '-' + first.getAttribute('data-label').replace(/[\\/:*?"<>|]/g, '').replace(/\s+/g, '');
      }
    } catch (e) {}
    return base + '.png';
  }
  var PNG_OVERRIDE_CSS = '\nhtml,body{margin:0 !important;padding:0 !important;background:#fff !important;}' +
    '\n#printArea{margin:0 !important;padding:0 !important;background:#fff !important;}' +
    '\n#printArea .paper{border:0 !important;border-radius:0 !important;box-shadow:none !important;margin:0 !important;}' +
    '\n#printArea .paper:only-child{width:100% !important;max-width:none !important;}' +
    '\n#printArea .paper:not(.a5){min-height:297mm !important;}' +
    '\n#printArea .paper.a5{width:148mm !important;min-height:196mm !important;}' +
    '\n.hidden{display:none !important;}\n';
  var PNG_A4_WIDTH = 794; /* CSS px — A4 210mm 기준 데스크톱 레이아웃 폭 */
  var PNG_OUT_WIDTH = 1654; /* 약 200dpi */

  /* 화면 폭(모바일)과 상관없이 A4(794px) 폭에서 레이아웃을 계산한 뒤,
     그 결과를 고해상도 PNG로 굽는다. (모바일 폭으로 캡처해 잘리던 문제 수정 2026-12-22) */
  function renderSheetAtA4(clone, css) {
    return new Promise(function (resolve, reject) {
      var frame = document.createElement('iframe');
      frame.setAttribute('aria-hidden', 'true');
      frame.setAttribute('tabindex', '-1');
      frame.style.cssText = 'position:fixed;left:-10000px;top:0;width:' + PNG_A4_WIDTH + 'px;height:1200px;border:0;visibility:hidden;pointer-events:none;';
      document.body.appendChild(frame);
      var cleanup = function () { try { if (frame.parentNode) frame.parentNode.removeChild(frame); } catch (e) {} };
      try {
        var doc = frame.contentDocument || frame.contentWindow.document;
        var bodyCls = (document.body.className || '').replace(/\b(hj-png-busy|hj-modal-open)\b/g, '').trim();
        doc.open();
        doc.write('<!DOCTYPE html><html><head><meta charset="utf-8"><style>' +
          css.replace(/<\/style/gi, '<\\/style') +
          '</style></head><body' + (bodyCls ? ' class="' + bodyCls.replace(/"/g, '&quot;') + '"' : '') + '>' +
          '<div id="printArea" style="width:' + PNG_A4_WIDTH + 'px;margin:0;padding:0;background:#fff;">' +
          clone.outerHTML + '</div></body></html>');
        doc.close();
        requestAnimationFrame(function () {
          requestAnimationFrame(function () {
            try {
              var pa = doc.getElementById('printArea');
              pa.setAttribute('xmlns', 'http://www.w3.org/1999/xhtml');
              var h = Math.ceil(pa.getBoundingClientRect().height || 0);
              if (!h || h < 200) h = 1123; /* A4 최소 높이 */
              var xml = new frame.contentWindow.XMLSerializer().serializeToString(pa);
              cleanup();
              resolve({ xml: xml, cssW: PNG_A4_WIDTH, cssH: h });
            } catch (e) { cleanup(); reject(e); }
          });
        });
      } catch (e) { cleanup(); reject(e); }
    });
  }

  function savePng() {
    if (isInApp()) { showInAppModal(); return; }
    if (window.__hjSavingPng) return;
    var sheet = visibleSheet();
    if (!sheet) {
      toast('먼저 학습지를 고르거나 계산 결과를 만든 뒤 저장해 주세요.');
      return;
    }
    window.__hjSavingPng = true;
    document.body.classList.add('hj-png-busy');
    toast('🖼 이미지(PNG)로 만드는 중…', 4000);
    var cloneForImages = sheet.cloneNode(true);
    copyFormState(sheet, cloneForImages);
    var baseCss = cssTextAll();
    inlineImages(cloneForImages).then(function () {
      var holderForRender = cloneForImages;
      return renderSheetAtA4(holderForRender, baseCss + PNG_OVERRIDE_CSS);
    }).then(function (res) {
      var cssW = res.cssW, cssH = res.cssH;
      var OUT_W = PNG_OUT_WIDTH;
      var OUT_H = Math.round(OUT_W * cssH / cssW);
      if (OUT_H > 16000) { /* 매우 긴 내용은 비율을 유지한 채 줄여 캔버스 한도를 지킨다 */
        OUT_W = Math.round(OUT_W * 16000 / OUT_H); OUT_H = 16000;
      }
      var css = baseCss + PNG_OVERRIDE_CSS;
      var html = '<div xmlns="http://www.w3.org/1999/xhtml" style="width:' + cssW + 'px;background:#fff;">' +
        '<style type="text/css"><![CDATA[' + css.replace(/\]\]>/g, ']]]]><![CDATA[>') + ']]></style>' + res.xml + '</div>';
      var svg = '<svg xmlns="http://www.w3.org/2000/svg" width="' + OUT_W + '" height="' + OUT_H +
        '" viewBox="0 0 ' + cssW + ' ' + cssH + '"><foreignObject x="0" y="0" width="' + cssW + '" height="' + cssH + '">' +
        html + '</foreignObject></svg>';
      /* blob URL은 Chromium에서 foreignObject 캔버스가 오염(tainted)되어 PNG 저장이 막히므로 data URL 사용 */
      var url = 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(svg);
      var img = new Image();
      var loaded = new Promise(function (resolve, reject) {
        img.onload = function () { resolve(); };
        img.onerror = function () { reject(new Error('svg render failed')); };
      });
      img.src = url;
      return loaded.then(function () {
        var canvas = document.createElement('canvas');
        canvas.width = OUT_W; canvas.height = OUT_H;
        var ctx = canvas.getContext('2d');
        ctx.fillStyle = '#fff';
        ctx.fillRect(0, 0, OUT_W, OUT_H);
        ctx.drawImage(img, 0, 0, OUT_W, OUT_H);
        return new Promise(function (resolve) { canvas.toBlob(resolve, 'image/png'); });
      }).then(function (pngBlob) {
        if (!pngBlob) throw new Error('toBlob failed');
        var fname = pngFileName(sheet);
        var file = null;
        try { file = new File([pngBlob], fname, { type: 'image/png' }); } catch (e) {}
        if (isIOS() && file && navigator.canShare && navigator.canShare({ files: [file] })) {
          return navigator.share({ files: [file], title: fname }).then(function () {
            toast('🖼 이미지를 저장·공유할 수 있어요.');
          });
        }
        var dl = URL.createObjectURL(pngBlob);
        var a = document.createElement('a');
        a.href = dl;
        a.download = fname;
        a.rel = 'noopener';
        document.body.appendChild(a);
        a.click();
        a.remove();
        setTimeout(function () { URL.revokeObjectURL(dl); }, 5000);
        toast('🖼 PNG 이미지로 저장했어요. 사진 앱 · 다운로드 폴더를 확인해 주세요.');
        track('save_png', { page_path: pagePath(), form_title: formTitle() });
      });
    }).catch(function () {
      toast('이미지 저장이 어려워요. 인쇄 / PDF를 눌러 저장해 주세요.');
    }).then(function () {
      window.__hjSavingPng = false;
      document.body.classList.remove('hj-png-busy');
    });
  }

  window.HJ.openPrint = function () {
    if (isInApp()) {
      showInAppModal();
      track('print_blocked_inapp', { page_path: pagePath(), form_title: formTitle() });
      return false;
    }
    window.print();
    return true;
  };
  window.HJ.isInApp = isInApp;
  window.HJ.showInAppModal = showInAppModal;
  window.HJ.savePng = savePng;

  /* 외부 브라우저로 넘어온 경우(?print=1) 인쇄 창을 바로 띄운다 */
  (function maybeAutoPrint() {
    try {
      var u = new URL(location.href);
      if (u.searchParams.get('print') !== '1') return;
      if (isInApp()) return;
      u.searchParams.delete('print');
      try { history.replaceState(null, '', u.pathname + (u.search || '') + u.hash); } catch (e) {}
      var fire = function () { setTimeout(function () { window.print(); }, 700); };
      if (document.readyState === 'complete') fire();
      else window.addEventListener('load', fire);
    } catch (e) {}
  })();

  /* =========================================================
     계산기 결과 복사 · 공유 링크 (2026-12-21)
     ========================================================= */
  function copyText(text) {
    return new Promise(function (resolve, reject) {
      var fallback = function () {
        try {
          var ta = document.createElement('textarea');
          ta.value = text; ta.setAttribute('readonly', ''); ta.style.position = 'fixed'; ta.style.left = '-9999px'; ta.style.top = '0';
          document.body.appendChild(ta); ta.select(); ta.setSelectionRange(0, text.length);
          var ok = document.execCommand('copy'); ta.remove();
          if (ok) resolve(); else reject(new Error('copy failed'));
        } catch (e2) { reject(e2); }
      };
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          navigator.clipboard.writeText(text).then(function () { resolve(); }).catch(fallback);
          return;
        }
      } catch (e) {}
      fallback();
    });
  }
  window.HJ.resultText = function () {
    var area = document.getElementById('printArea');
    if (!area) return '';
    var h1 = document.querySelector('h1');
    var lines = [];
    if (h1 && h1.textContent.trim()) lines.push(h1.textContent.trim());
    var note = area.querySelector('.sheet-note');
    if (note) { var nt = note.textContent.replace(/\s+/g, ' ').trim(); if (nt) lines.push(nt); }
    area.querySelectorAll('.res-stat').forEach(function (el) {
      var labelEl = el.querySelector('span:not(.sub)');
      var valEl = el.querySelector('b');
      var subEl = el.querySelector('.sub');
      if (!valEl) return;
      var line = (labelEl ? labelEl.textContent.trim() + ': ' : '') + valEl.textContent.trim();
      if (subEl) line += ' (' + subEl.textContent.trim() + ')';
      lines.push(line);
    });
    lines.push('— 맘폼 계산기 · 공유 링크: ' + location.href);
    return lines.join('\n');
  };
  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var copyBtn = t.closest('[data-copy-result]');
    if (copyBtn) {
      var area = document.getElementById('printArea');
      var hasEmpty = area && area.querySelector('.res-empty');
      var txt = hasEmpty ? '' : window.HJ.resultText();
      if (!txt || txt.indexOf(':') < 0) { toast('먼저 금액을 입력해 계산해 주세요.'); return; }
      copyText(txt).then(function () {
        toast('📋 계산 결과를 복사했어요.');
        track('copy_result', { page_path: pagePath() });
        if (!copyBtn.hasAttribute('data-copy-busy')) {
          copyBtn.setAttribute('data-copy-busy', '1');
          var orig = copyBtn.innerHTML;
          copyBtn.textContent = '복사됨 ✓';
          copyBtn.classList.add('is-copied');
          setTimeout(function () {
            copyBtn.innerHTML = orig;
            copyBtn.classList.remove('is-copied');
            copyBtn.removeAttribute('data-copy-busy');
          }, 1600);
        }
      })
        .catch(function () { toast('복사가 막혔어요. 결과 영역을 길게 눌러 복사해 주세요.'); });
      return;
    }
    var shareBtn = t.closest('[data-share-link]');
    if (shareBtn) {
      copyText(location.href).then(function () { toast('🔗 공유 링크를 복사했어요. 붙여넣으면 같은 계산이 열려요.'); track('copy_share_link', { page_path: pagePath() }); })
        .catch(function () { toast('링크 복사가 막혔어요. 주소창의 주소를 복사해 주세요.'); });
      return;
    }
  });
})();

/* ===== 상세 모달 가독성 — 문장 끝 마침표(. )마다 줄바꿈 (2026-12-21) =====
   · 소수(8.5형·1.5), 날짜(2026.12.21), 도메인(noradsanta.org), 말줄임(...)은 건드리지 않음
   · brText(str)  : 텍스트 → HTML 문자열(<br> 삽입, 특수문자 이스케이프)
   · brNodes(root): DOM 안 텍스트 노드에만 <br> 삽입(링크·속성 안전) */
(function () {
  'use strict';
  var RE = /([^.])\.(?!\.)(?!\d)([”’"')」\]]?)\s+/g;
  function esc(s) {
    return String(s == null ? '' : s).replace(/[&<>"]/g, function (c) {
      return c === '&' ? '&amp;' : c === '<' ? '&lt;' : c === '>' ? '&gt;' : '&quot;';
    });
  }
  function brText(text) {
    return esc(text).replace(RE, '$1.$2<br>');
  }
  function brNodes(root) {
    if (!root) return root;
    var walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, null);
    var nodes = [];
    while (walker.nextNode()) nodes.push(walker.currentNode);
    nodes.forEach(function (node) {
      var v = node.nodeValue;
      if (!v || v.indexOf('.') === -1) return;
      var out = v.replace(RE, '$1.$2\u0001');
      if (out === v) return;
      var parts = out.split('\u0001');
      var frag = document.createDocumentFragment();
      parts.forEach(function (p, i) {
        if (i > 0) frag.appendChild(document.createElement('br'));
        if (p) frag.appendChild(document.createTextNode(p));
      });
      if (node.parentNode) node.parentNode.replaceChild(frag, node);
    });
    return root;
  }
  window.MF = { brText: brText, brNodes: brNodes };
})();
