/* ===== 맘폼 체험형 놀이 모듈 — 시계·구구단·숫자·알파벳·영단어 =====
   각 페이지의 .play-module[data-play] 안에서만 동작한다.
   소리: assets/audio 원어민 MP3(있는 것만) → 없으면 Web Speech API(TTS). */
(function () {
  'use strict';

  var HAS_SYNTH = (typeof window !== 'undefined' && 'speechSynthesis' in window);
  var voices = [];
  var ttsTimer = null, curAudio = null, speakSeq = 0;

  function loadVoices() {
    if (!HAS_SYNTH) return;
    try { voices = window.speechSynthesis.getVoices() || []; } catch (e) { voices = []; }
  }
  if (HAS_SYNTH) {
    loadVoices();
    try { window.speechSynthesis.onvoiceschanged = loadVoices; } catch (e) {}
  }

  function pickVoice(lang) {
    if (!voices.length) loadVoices();
    var best = null, bestScore = 0, want = (lang || 'ko-KR').toLowerCase();
    for (var i = 0; i < voices.length; i++) {
      var v = voices[i];
      var vl = (v.lang || '').replace('_', '-').toLowerCase();
      if (vl.indexOf(want.slice(0, 2)) !== 0) continue;
      var score = 10;
      if (vl === want) score += 40;
      var nm = v.name || '';
      if (/Google/i.test(nm)) score += 30;
      if (/Younghee|Yuna|Heami|SunHi/i.test(nm)) score += 20;
      if (/Samantha|Google US English|Aria|Jenny/i.test(nm)) score += 20;
      if (score > bestScore) { bestScore = score; best = v; }
    }
    return best;
  }

  function stopAll() {
    ++speakSeq;
    if (ttsTimer) { clearTimeout(ttsTimer); ttsTimer = null; }
    if (curAudio) { try { curAudio.pause(); curAudio.currentTime = 0; } catch (e) {} curAudio = null; }
    if (HAS_SYNTH) { try { window.speechSynthesis.cancel(); } catch (e) {} }
  }

  function speak(text, lang) {
    if (!text) return;
    stopAll();
    if (!HAS_SYNTH) return;
    var seq = speakSeq;
    ttsTimer = setTimeout(function () {
      ttsTimer = null;
      if (seq !== speakSeq) return;
      try {
        var u = new SpeechSynthesisUtterance(text);
        u.lang = lang || 'ko-KR';
        u.rate = 1;
        u.pitch = 1;
        var v = pickVoice(u.lang);
        if (v) u.voice = v;
        window.speechSynthesis.speak(u);
      } catch (e) {}
    }, 60);
  }

  function playMp3(url, fallback) {
    stopAll();
    if (HAS_SYNTH) { try { window.speechSynthesis.cancel(); } catch (e) {} }
    var seq = speakSeq, a = null;
    try { a = new Audio(url); } catch (e) { if (fallback) fallback(); return; }
    curAudio = a;
    var done = false;
    function failed() {
      if (done) return; done = true;
      if (curAudio === a) curAudio = null;
      if (seq === speakSeq && fallback) fallback();
    }
    a.onerror = failed;
    try {
      var p = a.play();
      if (p && typeof p.catch === 'function') p.catch(failed);
    } catch (e) { failed(); }
  }

  /* 한국어 수 읽기 (0~999) */
  var KO_D = ['영', '일', '이', '삼', '사', '오', '육', '칠', '팔', '구'];
  function koNum(n) {
    n = Number(n) || 0;
    if (n === 0) return '영';
    if (n > 999) return String(n);
    var out = '';
    if (n >= 100) { out += KO_D[Math.floor(n / 100)] + '백'; n %= 100; }
    if (n >= 10) { var t = Math.floor(n / 10); if (t > 1) out += KO_D[t]; out += '십'; n %= 10; }
    if (n > 0) out += KO_D[n];
    return out;
  }

  function $id(id) { return document.getElementById(id); }

  function hasAudio(key) {
    var map = window.PLAY_AUDIO || {};
    return !!map[key];
  }

  function speakWord(word) {
    var k = String(word || '').trim().toLowerCase();
    if (hasAudio(k)) playMp3('assets/audio/en/' + k + '.mp3', function () { speak(word, 'en-US'); });
    else speak(word, 'en-US');
  }

  /* ─────────────────────────── 시계 체험 ─────────────────────────── */
  function initClock(root) {
    var svg = $id('playClockSvg');
    if (!svg) return;
    var hEl = $id('playClockHour'), mEl = $id('playClockMinute');
    var digEl = $id('playClockDigital'), wordsEl = $id('playClockWords');
    var hVal = $id('playHourVal'), mVal = $id('playMinVal');
    var state = { h: 3, m: 0 };

    var face = '<circle cx="120" cy="120" r="104" fill="#fff" stroke="#0A0A0A" stroke-width="3"/>';
    for (var i = 0; i < 60; i++) {
      var ang = i * 6 * Math.PI / 180;
      var major = (i % 5 === 0);
      var r1 = major ? 88 : 94, r2 = 100;
      var x1 = 120 + Math.sin(ang) * r1, y1 = 120 - Math.cos(ang) * r1;
      var x2 = 120 + Math.sin(ang) * r2, y2 = 120 - Math.cos(ang) * r2;
      face += '<line x1="' + x1.toFixed(1) + '" y1="' + y1.toFixed(1) + '" x2="' + x2.toFixed(1) + '" y2="' + y2.toFixed(1) + '" stroke="' + (major ? '#0A0A0A' : '#C9C4B8') + '" stroke-width="' + (major ? 2.4 : 1) + '" stroke-linecap="round"/>';
    }
    for (var n = 1; n <= 12; n++) {
      var a = n * 30 * Math.PI / 180;
      var nx = 120 + Math.sin(a) * 76, ny = 120 - Math.cos(a) * 76;
      face += '<text x="' + nx.toFixed(1) + '" y="' + (ny + 5.6).toFixed(1) + '" text-anchor="middle" font-size="16" font-weight="800" fill="#0A0A0A">' + n + '</text>';
    }
    svg.innerHTML = face +
      '<line id="playClockHour" class="pc-hand" x1="120" y1="120" x2="120" y2="72" stroke="#0A0A0A" stroke-width="7.5" stroke-linecap="round"/>' +
      '<line id="playClockMinute" class="pc-hand" x1="120" y1="120" x2="120" y2="40" stroke="#0A0A0A" stroke-width="4" stroke-linecap="round"/>' +
      '<circle cx="120" cy="120" r="6.5" fill="#0A0A0A"/><circle cx="120" cy="120" r="2.2" fill="#fff"/>';
    hEl = $id('playClockHour'); mEl = $id('playClockMinute');

    function words() {
      var mm = state.m < 10 ? '0' + state.m : '' + state.m;
      return { digital: state.h + ':' + mm, words: state.h + '시 ' + (state.m === 0 ? '정각' : state.m + '분') };
    }
    function say() {
      var t = words();
      speak(state.h + '시 ' + (state.m === 0 ? '정각이에요' : state.m + '분이에요'), 'ko-KR');
      return t;
    }
    function render() {
      var hAng = (state.h % 12) * 30 + state.m * 0.5;
      var mAng = state.m * 6;
      if (hEl) hEl.setAttribute('transform', 'rotate(' + hAng + ' 120 120)');
      if (mEl) mEl.setAttribute('transform', 'rotate(' + mAng + ' 120 120)');
      var t = words();
      if (digEl) digEl.textContent = t.digital;
      if (wordsEl) wordsEl.textContent = t.words;
      if (hVal) hVal.textContent = state.h;
      if (mVal) mVal.textContent = state.m < 10 ? '0' + state.m : '' + state.m;
    }
    function normAngle(deg) { return ((deg % 360) + 360) % 360; }
    function diff(a, b) { var d = Math.abs(a - b) % 360; return d > 180 ? 360 - d : d; }

    var dragging = null;
    function pointAngle(ev) {
      var r = svg.getBoundingClientRect();
      var x = (ev.clientX - r.left) / r.width * 240 - 120;
      var y = (ev.clientY - r.top) / r.height * 240 - 120;
      return normAngle(Math.atan2(x, -y) * 180 / Math.PI);
    }
    svg.addEventListener('pointerdown', function (ev) {
      var ang = pointAngle(ev);
      var hAng = normAngle((state.h % 12) * 30 + state.m * 0.5), mAng = state.m * 6;
      dragging = diff(ang, mAng) <= diff(ang, hAng) ? 'minute' : 'hour';
      try { svg.setPointerCapture(ev.pointerId); } catch (e) {}
      ev.preventDefault();
      applyDrag(ang);
    });
    svg.addEventListener('pointermove', function (ev) {
      if (!dragging) return;
      applyDrag(pointAngle(ev));
    });
    function endDrag() {
      if (!dragging) return;
      dragging = null;
      render();
      say();
    }
    svg.addEventListener('pointerup', endDrag);
    svg.addEventListener('pointercancel', endDrag);
    function applyDrag(ang) {
      if (dragging === 'minute') {
        state.m = (Math.round(ang / 6 / 5) * 5) % 60;
      } else if (dragging === 'hour') {
        var hh = Math.round(ang / 30) % 12;
        state.h = hh === 0 ? 12 : hh;
      }
      render();
    }

    var ctrl = root.querySelectorAll('[data-clk]');
    Array.prototype.forEach.call(ctrl, function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-clk');
        if (k === 'h+') state.h = state.h % 12 + 1;
        else if (k === 'h-') state.h = (state.h + 10) % 12 + 1;
        else if (k === 'm+') state.m = (state.m + 5) % 60;
        else if (k === 'm-') state.m = (state.m + 55) % 60;
        render();
        say();
      });
    });
    var sayBtn = $id('playClockSay');
    if (sayBtn) sayBtn.addEventListener('click', function () { say(); });
    var nowBtn = $id('playClockNow');
    if (nowBtn) nowBtn.addEventListener('click', function () {
      var d = new Date();
      state.h = d.getHours() % 12 || 12;
      state.m = Math.round(d.getMinutes() / 5) * 5;
      if (state.m === 60) { state.m = 0; state.h = state.h % 12 + 1; }
      render(); say();
    });
    render();
  }

  /* ─────────────────────────── 구구단 체험 ─────────────────────────── */
  function initTimes(root) {
    var grid = $id('playTimesGrid');
    if (!grid) return;
    var chips = root.querySelectorAll('[data-play-table]');
    var starsEl = $id('playTimesStars');
    var praiseEl = $id('playTimesPraise');
    var resetBtn = $id('playTimesReset');
    var table = 2;
    var revealed = {};
    var starCount = 0;
    var praised = false;

    function setStars() {
      if (starsEl) starsEl.textContent = '⭐ ' + Math.min(starCount, 10) + ' / 10';
    }
    function renderTable() {
      var html = '';
      for (var k = 1; k <= 9; k++) {
        var key = table + 'x' + k, ans = table * k, on = !!revealed[key];
        html += '<button type="button" class="play-tile' + (on ? ' on' : '') + '" data-tk="' + key + '" data-a="' + table + '" data-b="' + k + '" aria-label="' + table + ' 곱하기 ' + k + ' 답 보기">' +
          '<span class="pt-q">' + table + ' × ' + k + '</span><span class="pt-a">' + (on ? '= ' + ans : '= ?') + '</span></button>';
      }
      grid.innerHTML = html;
      Array.prototype.forEach.call(grid.querySelectorAll('.play-tile'), function (t) {
        t.addEventListener('click', function () {
          var key = t.getAttribute('data-tk'), a = Number(t.getAttribute('data-a')), bb = Number(t.getAttribute('data-b')), ans = a * bb;
          var first = !revealed[key];
          revealed[key] = true;
          t.classList.add('on');
          var aEl = t.querySelector('.pt-a'); if (aEl) aEl.textContent = '= ' + ans;
          speak(a + ' 곱하기 ' + bb + '은 ' + koNum(ans), 'ko-KR');
          if (first && starCount < 10) {
            starCount++;
            setStars();
            if (starCount >= 10 && !praised) {
              praised = true;
              if (praiseEl) { praiseEl.hidden = false; praiseEl.textContent = '⭐ 별 10개를 모았어요! 구구단 박사 🎉'; }
              speak('별 열 개를 모았어요. 구구단 박사야!', 'ko-KR');
            }
          }
        });
      });
    }
    Array.prototype.forEach.call(chips, function (c) {
      c.addEventListener('click', function () {
        table = Number(c.getAttribute('data-play-table'));
        Array.prototype.forEach.call(chips, function (o) { o.setAttribute('aria-pressed', o === c ? 'true' : 'false'); });
        renderTable();
      });
    });
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        revealed = {}; starCount = 0; praised = false;
        if (praiseEl) praiseEl.hidden = true;
        setStars(); renderTable();
      });
    }
    setStars(); renderTable();
  }

  /* ─────────────────────── 숫자·연산 체험 ─────────────────────── */
  function initBasic(root) {
    var range = $id('playNumRange');
    var big = $id('playNumBig'), words = $id('playNumWords'), dots = $id('playNumDots');
    var modeBtns = root.querySelectorAll('[data-num-mode]');
    var sayBtn = $id('playNumSay');
    var numTimer = null;
    if (dots) {
      var dh = '';
      for (var i = 0; i < 20; i++) dh += '<span class="play-dot"></span>';
      dots.innerHTML = dh;
    }
    function sayNum(n) { speak(koNum(n), 'ko-KR'); }
    function renderNum(speakNow) {
      if (!range) return;
      var n = Number(range.value) || 1;
      if (big) big.textContent = n;
      if (words) words.textContent = koNum(n);
      var dEls = dots ? dots.querySelectorAll('.play-dot') : [];
      for (var j = 0; j < dEls.length; j++) dEls[j].classList.toggle('on', j < n);
      if (speakNow) {
        if (numTimer) clearTimeout(numTimer);
        numTimer = setTimeout(function () { numTimer = null; sayNum(n); }, 180);
      }
    }
    if (range) {
      range.addEventListener('input', function () { renderNum(true); });
      if (sayBtn) sayBtn.addEventListener('click', function () { sayNum(Number(range.value) || 1); });
    }
    Array.prototype.forEach.call(modeBtns, function (b) {
      b.addEventListener('click', function () {
        var mode = b.getAttribute('data-num-mode');
        Array.prototype.forEach.call(modeBtns, function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
        if (range) {
          range.max = mode === '100' ? 100 : 20;
          if (Number(range.value) > Number(range.max)) range.value = range.max;
        }
        if (dots) dots.hidden = mode === '100';
        renderNum(false);
      });
    });

    /* 더하기·빼기 */
    var c = { a: 3, b: 2, op: '+' };
    var aEl = $id('playCalcA'), bEl = $id('playCalcB'), opEl = $id('playCalcOp'), ansEl = $id('playCalcAns');
    var calcSay = $id('playCalcSay');
    function calcRender() {
      if (c.op === '-' && c.b > c.a) c.b = c.a;
      var ans = c.op === '+' ? c.a + c.b : c.a - c.b;
      if (aEl) aEl.textContent = c.a;
      if (bEl) bEl.textContent = c.b;
      if (opEl) opEl.textContent = c.op === '+' ? '+' : '−';
      if (ansEl) ansEl.textContent = ans;
      return ans;
    }
    function calcSayNow() {
      var ans = calcRender();
      speak(c.a + ' ' + (c.op === '+' ? '더하기 ' : '빼기 ') + c.b + '는 ' + koNum(ans), 'ko-KR');
    }
    var calcBtns = root.querySelectorAll('[data-calc]');
    Array.prototype.forEach.call(calcBtns, function (b) {
      b.addEventListener('click', function () {
        var k = b.getAttribute('data-calc');
        if (k === 'a+') c.a = Math.min(10, c.a + 1);
        else if (k === 'a-') c.a = Math.max(0, c.a - 1);
        else if (k === 'b+') c.b = Math.min(10, c.b + 1);
        else if (k === 'b-') c.b = Math.max(0, c.b - 1);
        else if (k === 'op') c.op = c.op === '+' ? '-' : '+';
        calcRender();
        if (c.op !== '-' || c.b <= c.a) calcSayNow();
      });
    });
    if (calcSay) calcSay.addEventListener('click', calcSayNow);
    calcRender();
  }

  /* ─────────────────────── 알파벳·파닉스 체험 ─────────────────────── */
  function initAbc(root) {
    var range = $id('playAbcRange');
    var words = window.PLAY_WORDS || [];
    var letters = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'.split('');
    if (!range) return;
    var bigEl = $id('playAbcLetter'), wordEl = $id('playAbcWord'), koEl = $id('playAbcKo'), iconEl = $id('playAbcIcon'), word2El = $id('playAbcWord2');
    var saySnd = $id('playAbcSound'), sayWord = $id('playAbcSay');
    var timer = null;
    function idx() { return Math.max(0, Math.min(25, Number(range.value) || 0)); }
    function playLetterSound() {
      var L = letters[idx()].toLowerCase();
      playMp3('assets/audio/ph/' + L + '.mp3', function () { speak(letters[idx()], 'en-US'); });
    }
    function renderAbc(playSound) {
      var i = idx(), L = letters[i];
      var w1 = words[i * 2] || ['', ''], w2 = words[i * 2 + 1] || ['', ''];
      if (bigEl) bigEl.innerHTML = L + '<small>' + L.toLowerCase() + '</small>';
      if (wordEl) wordEl.textContent = w1[0];
      if (koEl) koEl.textContent = w1[1];
      if (word2El) word2El.textContent = w2[0] ? w2[0] + ' · ' + w2[1] : '';
      if (iconEl) {
        var bank = document.querySelector('#iconBank [data-icon="' + w1[0] + '"]');
        iconEl.innerHTML = bank ? bank.innerHTML : '';
      }
      if (playSound) {
        if (timer) clearTimeout(timer);
        timer = setTimeout(function () { timer = null; playLetterSound(); }, 160);
      }
    }
    range.addEventListener('input', function () { renderAbc(true); });
    if (saySnd) saySnd.addEventListener('click', playLetterSound);
    if (sayWord) sayWord.addEventListener('click', function () {
      var w = (words[idx() * 2] || [''])[0]; if (w) speakWord(w);
    });
    renderAbc(false);

    /* 매직 e */
    var magic = $id('playMagic');
    if (magic) {
      var pairs = window.PLAY_MAGIC || [];
      var pmLine = $id('playMagicLine'), pmE = $id('playMagicE'), pmKo = $id('playMagicKo'), pmChips = $id('playMagicPairs');
      var cur = 0, eOn = false;
      function magicRender(playSound) {
        var p = pairs[cur]; if (!p) return;
        eOn = false;
        if (pmE) pmE.classList.remove('on');
        if (pmE) pmE.setAttribute('aria-pressed', 'false');
        if (pmLine) pmLine.innerHTML = '<span>' + p.a + '</span><button type="button" class="pm-e" id="playMagicE" aria-pressed="false" aria-label="e 붙이기">e</button>';
        pmE = $id('playMagicE');
        bindE();
        if (pmKo) pmKo.textContent = p.koA + ' — e를 눌러 보세요';
        if (playSound) speakWord(p.a);
      }
      function bindE() {
        if (!pmE) return;
        pmE.addEventListener('click', function () {
          var p = pairs[cur]; if (!p) return;
          eOn = !eOn;
          pmE.classList.toggle('on', eOn);
          pmE.setAttribute('aria-pressed', eOn ? 'true' : 'false');
          if (pmLine) pmLine.firstChild.textContent = eOn ? p.b : p.a;
          if (pmKo) pmKo.textContent = eOn ? (p.koB + ' — e가 소리 이름을 바꿨어요!') : (p.koA + ' — e를 눌러 보세요');
          speakWord(eOn ? p.b : p.a);
        });
      }
      if (pmChips) {
        var html = '';
        pairs.forEach(function (p, i) { html += '<button type="button" class="play-chip" data-magic="' + i + '" aria-pressed="' + (i === 0 ? 'true' : 'false') + '">' + p.a + ' → ' + p.b + '</button>'; });
        pmChips.innerHTML = html;
        Array.prototype.forEach.call(pmChips.querySelectorAll('[data-magic]'), function (b) {
          b.addEventListener('click', function () {
            cur = Number(b.getAttribute('data-magic'));
            Array.prototype.forEach.call(pmChips.querySelectorAll('[data-magic]'), function (o) { o.setAttribute('aria-pressed', o === b ? 'true' : 'false'); });
            magicRender(true);
          });
        });
      }
      magicRender(false);
    }
  }

  /* ─────────────────────── 기초 영단어 체험 ─────────────────────── */
  function initWords(root) {
    var range = $id('playWordRange');
    var words = window.PLAY_WORDS || [];
    if (!range || !words.length) return;
    var wordEl = $id('playWordWord'), koEl = $id('playWordKo'), iconEl = $id('playWordIcon'), sayBtn = $id('playWordSay'), cntEl = $id('playWordCnt');
    var timer = null;
    function idx() { return Math.max(0, Math.min(words.length - 1, Number(range.value) || 0)); }
    function renderWords(playSound) {
      var i = idx(), w = words[i];
      if (wordEl) wordEl.textContent = w[0];
      if (koEl) koEl.textContent = w[1];
      if (cntEl) cntEl.textContent = (i + 1) + ' / ' + words.length;
      if (iconEl) {
        var bank = document.querySelector('#iconBank [data-icon="' + w[0] + '"]');
        iconEl.innerHTML = bank ? bank.innerHTML : '';
      }
      if (playSound) {
        if (timer) clearTimeout(timer);
        timer = setTimeout(function () { timer = null; speakWord(w[0]); }, 160);
      }
    }
    range.addEventListener('input', function () { renderWords(true); });
    if (sayBtn) sayBtn.addEventListener('click', function () { speakWord(words[idx()][0]); });
    renderWords(false);
  }

  var inits = { clock: initClock, times: initTimes, basic: initBasic, abc: initAbc, words: initWords };
  var roots = document.querySelectorAll('[data-play]');
  Array.prototype.forEach.call(roots, function (r) {
    var k = r.getAttribute('data-play');
    if (inits[k]) { try { inits[k](r); } catch (e) {} }
  });
})();
