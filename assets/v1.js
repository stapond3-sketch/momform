/* =========================================================
   맘폼 — 시안 1안 「컴팩트 앱형」 공통 스크립트 (2026-12-22)
   · 상단 컨트롤 바: 필터 칩(흑백 라운드·가로 스크롤) + 인쇄·저장 버튼
   · 목록 12개 단위 페이지네이션 (‹ 1 2 3 ›)
   · 가이드 페이지 아코디언 (첫 줄 펼침)
   ※ 기존 페이지 스크립트·기능은 그대로 두고, 화면 부품만 v1 규격으로 바꿉니다.
   ========================================================= */
(function () {
  'use strict';

  var PER = 12;

  var IC_PRINT = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 9V3h12v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M6 14h12v7H6z"/></svg>';
  var IC_IMG = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="8.5" cy="9.5" r="1.5"/><path d="M21 16l-5-5-9 9"/></svg>';
  var IC_COPY = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 0 1 2-2h10"/></svg>';
  var IC_RESET = '<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 12a8 8 0 1 0 8-8"/><path d="M4 4v5h5"/></svg>';

  function $(s, r) { return (r || document).querySelector(s); }
  function $$(s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); }

  /* 오늘 날짜 YYYY-MM-DD (방문자 기기 로컬 기준) */
  function todayISO() {
    var d = new Date();
    return d.getFullYear() + '-' + ('0' + (d.getMonth() + 1)).slice(-2) + '-' + ('0' + d.getDate()).slice(-2);
  }
  function isExpired(el) {
    var u = el.getAttribute && el.getAttribute('data-until');
    return !!u && u < todayISO();
  }
  /* data-until="YYYY-MM-DD" 속성이 달린 한시 행사·팝업 카드: 종료일이 지나면 숨김 */
  function expireOld() {
    $$('[data-until]').forEach(function (el) {
      if (isExpired(el)) {
        el.classList.add('v1-expired', 'hidden');
        el.setAttribute('aria-hidden', 'true');
      }
    });
  }
  /* data-from="YYYY-MM-DD" 속성이 달린 시즌 메뉴·카드: 지정일 전에는 숨김, 지정일이 되면 표시(방문자 기기 로컬 기준) */
  function seasonFrom() {
    $$('[data-from]').forEach(function (el) {
      var f = el.getAttribute('data-from');
      if (!f) return;
      if (todayISO() >= f) el.classList.remove('hidden');
      else el.classList.add('hidden');
      el.removeAttribute('aria-hidden');
    });
  }
  window.MFv1 = { todayISO: todayISO, isExpired: isExpired, seasonFrom: seasonFrom };
  function norm(s) { return String(s == null ? '' : s).replace(/\s+/g, ' ').trim(); }
  function clean(s) {
    return norm(s)
      .replace(/[\u{1F000}-\u{1FAFF}\u2600-\u27BF\uFE0F\u200D\u2B00-\u2BFF]/gu, '')
      .replace(/\s+/g, ' ').trim();
  }
  /* 현재 선택 상태 읽기 (aria-selected / aria-pressed / .on) */
  function isOn(btn) {
    return btn.getAttribute('aria-selected') === 'true' || btn.getAttribute('aria-pressed') === 'true' || btn.classList.contains('on') || btn.classList.contains('active');
  }
  function visible(el) {
    return !el.hidden && !el.classList.contains('hidden') && !el.classList.contains('v1-off');
  }

  /* ---------------------------------------------------------
     페이지별 설정 — 필터 그룹 · 목록 컨테이너 · 아코디언
     --------------------------------------------------------- */
  var CFG = {
    'coloring.html': {
      filters: [{ sel: 'button[data-book-filter]', label: '테마', hideSel: ['.book-tabs'] }],
      page: { sel: '#designGrid' }
    },
    'jobs.html': { page: { sel: '#jobGrid' } },
    'heritage.html': { page: { sel: '#heroGrid' } },
    'heroes.html': {
      filters: [{ sel: 'button[data-verse-tab]', label: '절', hideSel: ['#verseTabs'] }, { sel: 'button[data-sort-mode]', label: '정렬', hideSel: ['.sort-tabs'] }],
      page: { sel: '#heroGrid' }
    },
    'countries.html': {
      filters: [{ sel: 'button[data-cont-filter]', label: '대륙', hideSel: ['.ctry-tabs'] }],
      page: { sel: '#ctryGrid', hideEls: ['#ctryMore'] }
    },
    'kids-places.html': {
      filters: [{ sel: 'button[data-region-filter]', label: '권역', hideUp: '.place-filter-row' }, { sel: 'button[data-type-filter]', label: '유형', hideUp: '.place-filter-row' }],
      page: { sel: '#placeGrid', item: '.place-card' }
    },
    'gifts.html': {
      filters: [
        { sel: 'button[data-gf-age]', label: '연령', hideSel: ['#gfAgeRow'] },
        { sel: 'button[data-gf-area]', label: '분야', hideSel: ['#gfAreaSeg'] },
        { sel: 'button[data-gf-price]', label: '가격', hideSel: ['#gfPriceChips'] }
      ],
      page: { sel: '#gfGrid', item: '.gf-card' }
    },
    'christmas.html': {
      filters: [{ sel: 'button[data-cf-group]', label: '구분', hideSel: ['#cfGroupSeg'] }, { sel: 'button[data-cf-for]', label: '종류', hideSel: ['#cfChips'] }],
      page: { sel: '#cfGrid', item: '.cf-card' }
    },
    'books.html': {
      filters: [
        { sel: 'button[data-bk-age]', label: '연령', hideSel: ['#bkAgeRow'] },
        { sel: 'button[data-bk-lang]', label: '언어', hideSel: ['#bkLangSeg'] },
        { sel: 'button[data-bk-type]', label: '유형', hideSel: ['#bkTypeChips'] }
      ],
      page: { sel: '#bkGrid', item: '.gf-card' }
    },
    'origami.html': {
      filters: [{ sel: 'button[data-og-level]', label: '난이도', hideSel: ['.og-filters'] }],
      page: { sel: '#ogGrid' }
    },
    'discipline.html': {
      filters: [{ sel: 'button[data-dc-filter]', label: '연령', hideSel: ['.dc-tabs'] }],
      accordion: { items: '.dc-card', title: '.dc-head h2' },
      page: { sel: '#dcGrid', item: '.v1-acc-item' }
    },
    'school-safety.html': {
      accordion: { items: '.safety-scene', title: '.scene-head h2', hideHead: '.scene-head', wrapper: true, className: 'safety-acc' },
      page: { sel: '.v1-acc.safety-acc', item: '.v1-acc-item' }
    },
    'media-safety.html': {
      accordion: { items: '.ms-scene', title: 'h2', hideHead: 'h2', wrapper: true, firstOpen: 0 }
    },
    'cert-roadmap.html': {
      accordion: { items: '.rd-fold', title: '.rd-fold-h', hideHead: '.rd-fold-h', wrapper: true, firstOpen: -1 }
    },
    'english-videos.html': {
      filters: [{ sel: 'button[data-level-filter]', label: '연령', hideSel: ['.level-tabs'] }],
      page: { sel: '#vidGrid', item: '.vid-card' }
    },
    'korean-videos.html': {
      filters: [
        { sel: 'button[data-kv-age]', label: '연령', hideSel: ['.kv-age-tabs'] },
        { sel: 'button[data-kv-topic]', label: '주제', hideSel: ['.kv-topic-tabs'] }
      ],
      page: { sel: '#kvGrid', item: '.kv-card' }
    },
    'science-qa.html': {
      filters: [{ sel: 'button[data-sq-cat]', label: '영역', hideSel: ['.sq-cat-tabs'] }],
      page: { sel: '#qaGrid', item: '.qa-card' }
    },
    'english-words-800.html': {
      filters: [
        { sel: 'button[data-ew-topic]', label: '주제', hideSel: ['#ewTopicBtns'] },
        { sel: 'button[data-ew-set]', label: '세트', hideSel: ['#ewSetBtns'] }
      ]
    },
    'korean-words.html': {},
    /* 학년 직행 칩 — 고1·고2·고3·수능 (2027-01-01): 버튼 줄 #gradeChips 를 흑백 라운드 칩으로 */
    'math-high.html': { filters: [{ sel: 'button[data-grade-chip]', label: '학년', hideSel: ['#gradeChips'] }] },
    'english-high-exam.html': { filters: [{ sel: 'button[data-grade-chip]', label: '학년', hideSel: ['#gradeChips'] }] },
    'korean-sentences.html': {},
    'alphablocks.html': {
      page: { sel: '#epGrid' }
    }
  };

  /* 계산기 페이지 — 결과 복사 · 초기화 */
  var CALC = ['salary-calc.html', 'unemployment-calc.html', 'severance-calc.html', 'savings-calc.html', 'tax-calc.html', 'loan-calc.html'];

  function currentPage() {
    var p = (location.pathname || '').split('/').pop() || '';
    if (!p || p === '/') return 'index.html';
    /* Cloudflare Pages 클린 URL(/kids-places)과 .html 주소를 같은 키로 */
    if (!/\.html?$/i.test(p)) p += '.html';
    return p;
  }

  /* ---------------------------------------------------------
     1) 컨트롤 바
     --------------------------------------------------------- */
  /* 헤더 실제 높이를 재어 sticky 필터 바가 붙을 y값(--v1-bar-top)을 맞춘다 */
  function syncBarTop() {
    var header = $('.site-header');
    if (!header) return;
    var hh = Math.round(header.getBoundingClientRect().height);
    if (hh > 0) document.documentElement.style.setProperty('--v1-bar-top', hh + 'px');
  }

  function buildBar(cfg) {
    var header = $('.site-header');
    if (!header) return null;
    var bar = document.createElement('div');
    bar.className = 'v1bar no-print';
    bar.id = 'v1bar';
    bar.innerHTML = '<div class="v1bar-inner"><div class="v1bar-row v1bar-sel" hidden></div><div class="v1bar-row v1bar-act" hidden></div></div>';
    /* 페이지 제목(.tool-head) 아래에 둔다 — 페이지 최상단에서 필터 바가 제목을 가리지 않고,
       스크롤하면 헤더 바로 아래에 sticky로 붙는다. 제목이 없는 페이지는 헤더 뒤에 둔다. */
    var head = $('.tool-head');
    if (head && head.parentNode && !head.closest('.v1bar')) head.insertAdjacentElement('afterend', bar);
    else header.insertAdjacentElement('afterend', bar);
    document.body.classList.add('v1-on');
    syncBarTop();
    return bar;
  }

  /* 필터 버튼 그룹을 맘폼 흑백 라운드 칩(가로 스크롤 1줄)으로 바꾼다 (원래 버튼 줄은 숨기고, 칩을 누르면 원래 버튼을 클릭) */
  function makeChips(group, row, allSels) {
    var btns = $$(group.sel).filter(function (b) { return !b.closest('.v1bar'); });
    if (!btns.length) return;
    /* 같은 data 속성을 가진 버튼 중복이면 첫 번째 세트만 쓴다 */
    if (group.dedupe) {
      var seen = {};
      btns = btns.filter(function (b) {
        var k = (b.getAttribute('data-cf-group') || '') + '|' + norm(b.textContent) + '|' + b.getAttribute('data-cf-plat');
        if (seen[k]) return false;
        seen[k] = 1;
        return true;
      });
    }
    /* 원래 필터 칩 줄은 숨긴다 (설정: hideSel=요소, hideUp=버튼에서 가장 가까운 조상) */
    if (group.hideSel) $$(group.hideSel.join(',')).forEach(function (e) { e.classList.add('v1bar-hide-src'); });
    if (group.hideUp) {
      var up = btns[0].closest(group.hideUp);
      if (up) up.classList.add('v1bar-hide-src');
    }
    if (!group.hideSel && !group.hideUp) {
      var wrap = btns[0].parentNode;
      if (wrap && wrap !== row) wrap.classList.add('v1bar-hide-src');
    }

    var g = document.createElement('div');
    g.className = 'v1-chiprow';
    var k = document.createElement('span');
    k.className = 'k';
    k.textContent = group.label || '분류';
    var list = document.createElement('div');
    list.className = 'v1-chiplist';
    list.setAttribute('role', 'group');
    list.setAttribute('aria-label', (group.label || '분류') + ' 선택');
    var chips = [];
    var lastActive = -2;
    function reveal(chip) {
      if (!list.clientWidth || list.scrollWidth <= list.clientWidth) return;
      var cr = chip.getBoundingClientRect(), lr = list.getBoundingClientRect();
      if (cr.left < lr.left + 6) list.scrollLeft -= (lr.left + 6 - cr.left);
      else if (cr.right > lr.right - 6) list.scrollLeft += (cr.right - lr.right + 6);
    }
    function sync() {
      var active = -1;
      for (var j = 0; j < btns.length; j++) {
        var on = isOn(btns[j]);
        var hid = btns[j].classList.contains('hidden') || btns[j].hidden;
        chips[j].setAttribute('aria-pressed', on ? 'true' : 'false');
        if (hid) chips[j].setAttribute('hidden', ''); else chips[j].removeAttribute('hidden');
        if (on && !hid) active = j;
      }
      if (active >= 0 && active !== lastActive) reveal(chips[active]);
      if (active >= 0) lastActive = active;
    }
    btns.forEach(function (b, idx) {
      var c = document.createElement('button');
      c.type = 'button';
      c.className = 'v1-chip';
      c.setAttribute('aria-pressed', 'false');
      var raw = clean(b.textContent) || norm(b.textContent);
      /* 건수 숫자가 라벨에 붙지 않게 분리한다 (예: 전체346 → 전체 346) */
      var lastEl = b.lastElementChild;
      var num = lastEl ? clean(lastEl.textContent) : '';
      if (num && /^\d[\d,]*$/.test(num) && b.childNodes.length > 1 && raw.slice(-num.length) === num) {
        c.appendChild(document.createTextNode(raw.slice(0, -num.length)));
        var ns = document.createElement('span');
        ns.className = 'v1-chip-n';
        ns.textContent = num;
        c.appendChild(ns);
      } else {
        c.textContent = raw;
      }
      c.addEventListener('click', function () { b.click(); setTimeout(sync, 0); });
      list.appendChild(c);
      chips.push(c);
      var mo = new MutationObserver(function () { sync(); });
      mo.observe(b, { attributes: true, attributeFilter: ['aria-selected', 'aria-pressed', 'class', 'hidden'] });
    });
    g.appendChild(k);
    g.appendChild(list);
    row.appendChild(g);
    row.classList.add('v1bar-sel-chips');
    row.hidden = false;
    sync();
    /* 글꼴·레이아웃 적용 뒤 활성 칩이 보이게 한 번 더 */
    setTimeout(sync, 60);
  }

  function makeActions(row, page) {
    var area = $('#printArea');
    /* 모달 안 'A4 도안 인쇄' 전용 숨김 시트(#printArea.tip-print-area)만 있는 페이지에는 인쇄 바를 만들지 않는다 */
    var hasPrint = !!(area && !area.classList.contains('tip-print-area')) || !!$('[data-print]');
    var isCalc = CALC.indexOf(page) >= 0;
    if (isCalc) {
      var copyBtn = $('[data-copy-result]');
      if (copyBtn) {
        var b1 = document.createElement('button');
        b1.type = 'button'; b1.className = 'v1b'; b1.innerHTML = IC_COPY + ' 결과 복사';
        b1.addEventListener('click', function () { copyBtn.click(); });
        row.appendChild(b1);
        row.hidden = false;
      }
      var r2 = document.createElement('button');
      r2.type = 'button'; r2.className = 'v1b gh'; r2.innerHTML = IC_RESET + ' 초기화';
      r2.addEventListener('click', function () {
        try { history.replaceState(null, '', location.pathname); } catch (e) {}
        location.href = location.pathname;
      });
      row.appendChild(r2);
      row.hidden = false;
    } else if (hasPrint) {
      var pr = document.createElement('button');
      pr.type = 'button'; pr.className = 'v1b'; pr.innerHTML = IC_PRINT + ' 인쇄·PDF';
      pr.addEventListener('click', function () {
        var src = $('[data-print]');
        if (src) { src.click(); return; }
        if (window.HJ && window.HJ.openPrint) window.HJ.openPrint(); else window.print();
      });
      row.appendChild(pr);
      var png = document.createElement('button');
      png.type = 'button'; png.className = 'v1b gh'; png.innerHTML = IC_IMG + ' PNG';
      png.addEventListener('click', function () {
        if (window.HJ && window.HJ.savePng) window.HJ.savePng();
      });
      row.appendChild(png);
      row.hidden = false;
    }
  }

  /* ---------------------------------------------------------
     2) 12개 단위 페이지네이션
     --------------------------------------------------------- */
  function makePager(cfg) {
    var box = $(cfg.sel);
    if (!box) return;
    if (cfg.hideEls) cfg.hideEls.forEach(function (s) { $$(s).forEach(function (e) { e.style.display = 'none'; }); });
    var per = cfg.per || PER;
    var page = 1;
    var busy = false;
    var timer = null;
    /* 페이지 번호 기억 — 뒤로가기(신문지 등에서 돌아왔을 때)에도 보던 쪽 유지 */
    var PKEY = 'v1_page:' + location.pathname + location.search;
    function savePage() {
      try { sessionStorage.setItem(PKEY, String(page)); } catch (e) {}
      try { var st = history.state || {}; st.v1page = page; history.replaceState(st, '', location.href); } catch (e) {}
    }
    function loadPage() {
      try { if (history.state && history.state.v1page >= 1) return +history.state.v1page; } catch (e) {}
      try { var sv = parseInt(sessionStorage.getItem(PKEY), 10); if (sv >= 1) return sv; } catch (e) {}
      return 0;
    }
    var initPage = loadPage();
    if (initPage >= 1) page = initPage;
    var nav = document.createElement('nav');
    nav.className = 'v1-pg no-print';
    nav.setAttribute('aria-label', '페이지');
    nav.hidden = true;

    function kids() {
      return Array.prototype.slice.call(box.children).filter(function (el) {
        if (el.nodeType !== 1) return false;
        if (el.id === 'v1count') return false;
        if (cfg.item && !el.matches(cfg.item)) return false;
        if (cfg.labels && el.matches(cfg.labels)) return false;
        return true;
      });
    }
    function realVisible(el) {
      return !el.hidden && !el.classList.contains('hidden') && !el.classList.contains('v1-off');
    }
    var mo = null;
    function render() {
      busy = true;
      var all = kids();
      /* 페이지 필터로 숨겨진 항목을 뺀 목록 */
      var list = all.filter(function (el) { return !el.hidden && !el.classList.contains('hidden'); });
      var pages = Math.max(1, Math.ceil(list.length / per));
      if (page > pages) page = pages;
      if (page < 1) page = 1;
      savePage();
      var start = (page - 1) * per;
      var onSlice = {};
      list.forEach(function (el, i) { onSlice[all.indexOf(el)] = (i >= start && i < start + per); });
      all.forEach(function (el, i) { el.classList.toggle('v1-off', !onSlice[i]); });
      /* 하위 그룹 라벨(.sub-head)은 그 그룹 카드가 '현재 페이지'에 하나라도 보일 때만 보인다.
         all에는 라벨이 빠져 있으므로 박스의 자식 전체(라벨 포함)를 순서대로 훑어 판단한다. */
      if (cfg.labels) {
        var seq = Array.prototype.slice.call(box.children).filter(function (el) { return el.nodeType === 1 && el.id !== 'v1count'; });
        var lab = null, labHas = false;
        var flush = function () { if (lab) lab.classList.toggle('v1-off', !labHas); };
        seq.forEach(function (el) {
          if (el.matches(cfg.labels)) { flush(); lab = el; labHas = false; }
          else if (lab && (!cfg.item || el.matches(cfg.item)) && !el.hidden && !el.classList.contains('hidden') && !el.classList.contains('v1-off')) {
            labHas = true;
          }
        });
        flush();
      }
      /* 페이지 버튼 */
      if (pages <= 1) {
        nav.hidden = true; nav.innerHTML = '';
      } else {
        nav.hidden = false;
        var nums = [];
        if (pages <= 7) { for (var p = 1; p <= pages; p++) nums.push(p); }
        else if (page <= 4) { nums = [1, 2, 3, 4, 5, '…', pages]; }
        else if (page >= pages - 3) { nums = [1, '…', pages - 4, pages - 3, pages - 2, pages - 1, pages]; }
        else { nums = [1, '…', page - 1, page, page + 1, '…', pages]; }
        var h = '';
        h += '<button type="button" class="ar" data-p="' + (page - 1) + '" aria-label="이전 페이지"' + (page <= 1 ? ' disabled' : '') + '>‹</button>';
        nums.forEach(function (n) {
          if (n === '…') h += '<span class="dots">…</span>';
          else h += '<button type="button" data-p="' + n + '"' + (n === page ? ' class="on" aria-current="page"' : '') + '>' + n + '</button>';
        });
        h += '<button type="button" class="ar" data-p="' + (page + 1) + '" aria-label="다음 페이지"' + (page >= pages ? ' disabled' : '') + '>›</button>';
        nav.innerHTML = h;
        $$('button[data-p]', nav).forEach(function (b) {
          b.addEventListener('click', function () {
            var np = +b.getAttribute('data-p');
            if (!np || np < 1 || np > pages || np === page) return;
            page = np;
            busy = false;
            savePage();
            render();
            var hdr = $('.site-header'), barEl = $('#v1bar');
            var off = (hdr ? hdr.getBoundingClientRect().height : 0) + (barEl ? barEl.getBoundingClientRect().height : 0) + 8;
            var top = box.getBoundingClientRect().top + window.pageYOffset - off;
            if (window.pageYOffset > top) window.scrollTo({ top: Math.max(0, top), behavior: 'smooth' });
          });
        });
      }
      if (mo) mo.takeRecords(); /* 우리가 바꾼 class 변경은 무시 */
      /* 아코디언 열기 등 목록 구성이 그대로인 변경으로 1쪽으로 되돌아가지 않게 현재 상태를 기억 */
      lastSig = kids().map(function (el) { return (el.hidden || el.classList.contains('hidden')) ? '0' : '1'; }).join('');
      busy = false;
    }
    function schedule() {
      if (timer) clearTimeout(timer);
      timer = setTimeout(function () {
        timer = null;
        /* 필터 등으로 목록이 바뀌면 1쪽으로 */
        var sig = kids().map(function (el) { return (el.hidden || el.classList.contains('hidden')) ? '0' : '1'; }).join('');
        if (sig !== lastSig) { lastSig = sig; page = 1; savePage(); }
        render();
      }, 40);
    }
    var lastSig = null;
    box.parentNode.insertBefore(nav, box.nextSibling);
    render();
    /* bfcache 복원·재진입(pageshow) 때도 보던 쪽으로 */
    window.addEventListener('pageshow', function () {
      if (!document.body.contains(box)) return;
      var p2 = loadPage();
      busy = false;
      if (p2 >= 1 && p2 !== page) { page = p2; render(); }
    });
    mo = new MutationObserver(function (muts) {
      if (busy) return;
      for (var i = 0; i < muts.length; i++) {
        var m = muts[i];
        var a = m.target;
        if (!a || a.nodeType !== 1) continue;
        /* 아코디언 내부 변경은 페이지 계산과 무관 */
        if (a.classList && (a.classList.contains('v1-acc-h') || a.classList.contains('v1-acc-b'))) continue;
        schedule();
        break;
      }
    });
    mo.observe(box, { childList: true, subtree: true, attributes: true, attributeFilter: ['class', 'hidden', 'style'] });
  }

  /* ---------------------------------------------------------
     3) 가이드 아코디언
     --------------------------------------------------------- */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function makeAccordion(acc) {
    var items = $$(acc.items);
    if (!items.length) return;
    var wrap;
    if (acc.wrapper) {
      wrap = document.createElement('div');
      wrap.className = 'v1-acc' + (acc.items.indexOf('safety') >= 0 ? ' safety-acc' : '');
      items[0].parentNode.insertBefore(wrap, items[0]);
    } else {
      wrap = items[0].parentNode;
      wrap.classList.add('v1-acc');
      wrap.classList.remove('dc-grid', 'v1-grid');
    }
    if (acc.className) wrap.classList.add(acc.className);
    var firstOpen = acc.firstOpen == null ? 0 : acc.firstOpen;
    items.forEach(function (it, i) {
      var titleEl = acc.title ? $(acc.title, it) : null;
      var title = titleEl ? norm(titleEl.textContent) : ('항목 ' + (i + 1));
      if (acc.hideHead) $$(acc.hideHead, it).forEach(function (e) { e.style.display = 'none'; });
      var body = document.createElement('div');
      body.className = 'v1-acc-b';
      while (it.firstChild) body.appendChild(it.firstChild);
      var h = document.createElement('button');
      h.type = 'button';
      h.className = 'v1-acc-h';
      h.innerHTML = '<span class="no">' + pad2(i + 1) + '</span><span class="ti"></span><i class="cv" aria-hidden="true"></i>';
      $('.ti', h).textContent = title;
      h.title = title;
      it.appendChild(h);
      it.appendChild(body);
      it.classList.add('v1-acc-item');
      if (i === firstOpen) { it.classList.add('open'); h.setAttribute('aria-expanded', 'true'); }
      else h.setAttribute('aria-expanded', 'false');
      h.addEventListener('click', function () {
        var open = it.classList.toggle('open');
        h.setAttribute('aria-expanded', open ? 'true' : 'false');
      });
      if (acc.wrapper) wrap.appendChild(it);
    });
    if (acc.wrapper && acc.wrapClass) wrap.classList.add(acc.wrapClass);
  }

  /* ---------------------------------------------------------
     헤더 로고: 선 아이콘(.logo-sym) → 3D 파란 책갈피(icon-192.png)
     v1.js 위치 기준 경로라 루트·서브폴더(/c/) 페이지 모두 동일하게 동작
     --------------------------------------------------------- */
  function swapLogo() {
    var sym = $('.logo .logo-sym');
    if (!sym) return;
    var sc = document.currentScript || $('script[src$="v1.js"]');
    var base = sc ? sc.getAttribute('src').replace(/[^\/]*$/, '') : 'assets/';
    var img = document.createElement('img');
    img.className = 'logo-3d';
    img.src = base + 'icon-192.png';
    img.width = 24;
    img.height = 24;
    img.alt = '';
    img.setAttribute('aria-hidden', 'true');
    img.decoding = 'async';
    sym.parentNode.replaceChild(img, sym);
  }
  swapLogo();

  /* ---------------------------------------------------------
     4) GA4 자동 이벤트 트래킹 (2027-01-01) — 전 페이지 공통 1곳 위임
        · gtag가 없으면 조용히 넘어간다(콘솔 오류 0)
        · 1클릭 1이벤트: 한 번의 클릭에서 가장 먼저 맞는 분류 하나만 전송
        · 입력칸 값(이름·전화·주소 등 개인정보)은 절대 파라미터로 보내지 않는다
     --------------------------------------------------------- */
  function gaSend(name, params) {
    if (typeof window.gtag !== 'function') return;
    try { window.gtag('event', name, params || {}); } catch (e) {}
  }
  function gaPath() { return (location.pathname || '') + (location.search || ''); }
  function gaTitle() { return norm(document.title || ''); }
  function gaLabel(el, max) {
    if (!el) return '';
    var aria = el.getAttribute ? norm(el.getAttribute('aria-label') || '') : '';
    var s = (el.getAttribute && el.getAttribute('data-track-label')) || '';
    if (!s) s = norm(el.textContent || '');
    /* 글자 없이 기호(×, ‹, ☰ 등)만 있는 버튼이나 카드형 role=button은 aria-label을 라벨로 */
    if ((!s || /^[\s·‹›«»<>×✕✖←→▲▼▽△☰]+$/.test(s) || (el.tagName !== 'BUTTON' && el.getAttribute('role') === 'button')) && aria) s = aria;
    if (max && s.length > max) s = s.slice(0, max);
    return s;
  }
  function gaSelectedCount() {
    try {
      var chips = $$('#itemGrid .pick-chip[aria-pressed="true"]');
      if (chips.length) return chips.length;
      var sheets = $$('#printArea .paper.sheet').filter(function (s) { return !s.classList.contains('hidden'); });
      if (sheets.length) return sheets.length;
    } catch (e) {}
    return 0;
  }
  function gaIsExternal(a) {
    try {
      var href = a.getAttribute('href') || '';
      if (!/^(https?:)?\/\//i.test(href)) return false;
      var host = new URL(a.href, location.href).hostname.replace(/^www\./i, '');
      var here = (location.hostname || '').replace(/^www\./i, '');
      return host !== here;
    } catch (e) { return false; }
  }
  var GA_FILTER_ATTRS = ['data-filter', 'data-cat-filter', 'data-view', 'data-age-filter', 'data-level-filter', 'data-course-tab', 'data-book-filter', 'data-cont-filter', 'data-region-filter', 'data-type-filter', 'data-hg-kind', 'data-hg-name-tab', 'data-ab-kind', 'data-ab-range', 'data-wfilter', 'data-gf-age', 'data-gf-area', 'data-gf-price', 'data-bk-age', 'data-bk-lang', 'data-bk-type', 'data-og-level', 'data-dc-filter', 'data-sq-cat', 'data-kv-age', 'data-kv-topic', 'data-cf-group', 'data-cf-for', 'data-verse-tab', 'data-sort-mode', 'data-ew-topic', 'data-ew-set', 'data-ss-filter'];
  function gaIsFilter(btn) {
    if (btn.matches('.v1-chip, .chip, .pick-chip, .tab')) return true;
    for (var i = 0; i < GA_FILTER_ATTRS.length; i++) if (btn.hasAttribute(GA_FILTER_ATTRS[i])) return true;
    if (btn.attributes) {
      for (var j = 0; j < btn.attributes.length; j++) {
        var n = btn.attributes[j].name;
        if (/^data-./.test(n) && /(filter|chip|kind|tab)$/i.test(n) && n !== 'data-tab' && n !== 'data-tabs') return true;
      }
    }
    return false;
  }
  function gaGroup(btn) {
    var row = btn.closest('.v1-chiprow');
    if (row) { var k = $('.k', row); if (k && norm(k.textContent)) return norm(k.textContent); }
    var sib = btn.previousElementSibling;
    while (sib) {
      if (sib.classList && sib.classList.contains('wg-label')) return norm(sib.textContent).replace(/\s*\(.*$/, '');
      sib = sib.previousElementSibling;
    }
    var g = btn.parentNode;
    for (var i = 0; g && i < 3; i++, g = g.parentNode) {
      var al = g.getAttribute && g.getAttribute('aria-label');
      if (al) return norm(al);
    }
    var panel = btn.closest('.panel, section');
    if (panel) { var h = $('h2', panel); if (h && norm(h.textContent)) return norm(h.textContent); }
    return '';
  }
  function gaIsSearchInput(el) {
    if (!el || el.tagName !== 'INPUT') return false;
    /* 이름·전화·주소 등 개인정보 입력칸은 검색으로 절대 보지 않는다 */
    var meta = (el.id || '') + ' ' + (el.name || '') + ' ' + (el.getAttribute('autocomplete') || '');
    if (/(name|phone|tel|birth|addr|email|rrn|resident|trace)/i.test(meta)) return false;
    var type = (el.getAttribute('type') || '').toLowerCase();
    if (type === 'search') return true;
    var ph = el.getAttribute('placeholder') || '';
    return /검색/.test(ph) && (type === '' || type === 'text');
  }
  function setupGaSearch() {
    if (window.__mfGaSearchBound) return;
    window.__mfGaSearchBound = true;
    var timers = typeof WeakMap === 'function' ? new WeakMap() : null;
    var last = typeof WeakMap === 'function' ? new WeakMap() : null;
    function fire(el, evName) {
      var val = (el.value || '').trim();
      if (!val) return; /* 빈 문자열 제외 */
      var prev = last ? last.get(el) : null;
      if (evName === 'search_used' && prev === val) return;
      if (last) last.set(el, val);
      gaSend(evName, { page_path: gaPath(), page_title: gaTitle(), query_length: val.length });
    }
    document.addEventListener('input', function (e) {
      var el = e.target;
      if (!gaIsSearchInput(el) || !timers) return;
      var t = timers.get(el);
      if (t) clearTimeout(t);
      timers.set(el, setTimeout(function () { timers.delete(el); fire(el, 'search_used'); }, 1200));
    }, true);
    document.addEventListener('keydown', function (e) {
      var el = e.target;
      if (!gaIsSearchInput(el)) return;
      if (e.key === 'Enter' || e.keyCode === 13) {
        if (timers) { var t = timers.get(el); if (t) { clearTimeout(t); timers.delete(el); } }
        fire(el, 'search_submit');
      }
    }, true);
  }
  function setupGaClicks() {
    if (window.__mfGaClicksBound) return;
    window.__mfGaClicksBound = true;
    window.__mfV1Track = true; /* app.js의 옛 중복 이벤트(filter_click·print_form·save_png 등)를 끈다 */
    document.addEventListener('click', function (e) {
      /* 칩 → 원본 버튼.click() 같은 스크립트 클릭은 세지 않는다 (1클릭 1이벤트) */
      if (!e || e.isTrusted === false) return;
      var t = e.target;
      if (!t) return;
      if (t.nodeType === 3) t = t.parentNode;
      if (!t || !t.closest) return;
      var path = gaPath(), title = gaTitle();

      /* (3) 외부 도메인 링크 */
      var a = t.closest('a[href]');
      if (a && gaIsExternal(a)) {
        var u = null;
        try { u = new URL(a.href, location.href); } catch (err) {}
        gaSend('outbound_click', {
          page_path: path,
          page_title: title,
          link_url: a.href,
          link_domain: u ? u.hostname.replace(/^www\./i, '') : '',
          link_text: gaLabel(a, 60)
        });
        return;
      }

      var btn = t.closest('button, [role="button"], .btn, [data-print], [data-save-png]');
      if (!btn) return;
      if (btn.disabled || btn.getAttribute('aria-disabled') === 'true') return;
      var label = gaLabel(btn, 60);
      var aria = norm(btn.getAttribute('aria-label') || '');
      var cls = (typeof btn.className === 'string' ? btn.className : '') + ' ' + (btn.id || '');
      var textAll = label + ' ' + aria;

      /* (1) 인쇄·PDF */
      if (btn.hasAttribute('data-print') || /print/i.test(cls) || /(인쇄|PDF)/i.test(textAll)) {
        var pp = { page_path: path, page_title: title, label: label || '인쇄·PDF' };
        var sc = gaSelectedCount();
        if (sc > 0) pp.selected_count = sc;
        gaSend('print_pdf_click', pp);
        return;
      }
      /* (2) PNG·이미지 저장 */
      if (btn.hasAttribute('data-save-png') || /png/i.test(cls) || /PNG|이미지\s*저장/i.test(textAll)) {
        gaSend('png_save_click', { page_path: path, page_title: title, label: label || 'PNG' });
        return;
      }
      /* (5) 탭 버튼 — role="tab" · .tab-btn · [data-tab] */
      if (btn.matches('[role="tab"], .tab-btn, [data-tab]')) {
        gaSend('tab_click', { page_path: path, page_title: title, label: label });
        return;
      }
      /* (4) 필터 칩·선택 칩 */
      if (gaIsFilter(btn)) {
        gaSend('filter_chip_click', { page_path: path, page_title: title, group: gaGroup(btn), label: label });
        return;
      }
      /* (7) 일반 버튼 폴백 — 닫기(×) 버튼 등 노이즈는 뺀다 */
      if (!label) return;
      if (/^[×✕✖xX]$/.test(label) || /(닫기|close)/i.test(label + ' ' + aria) || /(^|\s)(close|btn-close|modal-close|pop-close)(\s|$)/i.test(cls)) return;
      gaSend('button_click', { page_path: path, page_title: title, label: label });
    }, true);
  }

  /* ---------------------------------------------------------
     초기화
     --------------------------------------------------------- */
  function init() {
    swapLogo();
    expireOld();
    seasonFrom();
    syncBarTop();
    setupGaClicks();
    setupGaSearch();
    window.addEventListener('resize', syncBarTop);
    var page = currentPage();
    var cfg = CFG[page] || {};
    var bar = buildBar(cfg);
    if (bar) {
      var selRow = $('.v1bar-sel', bar);
      var actRow = $('.v1bar-act', bar);
      if (cfg.filters && cfg.filters.length) {
        var sels = cfg.filters.map(function (f) { return f.sel; });
        cfg.filters.forEach(function (f) { makeChips(f, selRow, sels); });
      }
      makeActions(actRow, page);
      /* 보여 줄 컨트롤이 없으면 바 자체를 뺀다 (빈 줄 방지) */
      if (selRow.hidden && actRow.hidden) bar.remove();
    }
    if (cfg.accordion) makeAccordion(cfg.accordion);
    if (cfg.page) makePager(cfg.page);
    syncBarTop();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
