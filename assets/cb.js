(function(){
  'use strict';
  var TOPICS = (window.CB_TOPICS || []);
  var $ = function(id){ return document.getElementById(id); };
  var svg = $('cbSvg'), narr = $('cbNarration'), form = $('cbFormula'), wordsBox = $('cbWords');
  var titleEl = $('cbTitle'), subjEl = $('cbSubject'), countEl = $('cbStepCount');
  var dotsEl = $('cbDots'), prevBtn = $('cbPrev'), nextBtn = $('cbNext'), speakBtn = $('cbSpeak'), resetBtn = $('cbReset');
  var quizBox = $('cbQuiz'), quizQ = $('cbQuizQ'), quizOpts = $('cbQuizOpts'), quizFb = $('cbQuizFb'), quizAgain = $('cbQuizAgain'), quizNext = $('cbQuizNext');
  var chipBox = $('cbChips');
  var state = { topic: 0, step: 0, quizOpen: false, answered: null };

  /* ---------- 🔊 말하기: 한국어 TTS + 영어 단어 MP3 ---------- */
  var synth = window.speechSynthesis || null;
  var voices = [];
  var TTS_DELAY_MS = 60;
  var ttsTimer = null, curAudio = null, speakSeq = 0;
  function loadVoices(){ if (!synth) return; try { voices = synth.getVoices() || []; } catch(e){ voices = []; } }
  if (synth) { loadVoices(); if (typeof synth.onvoiceschanged !== 'undefined') synth.onvoiceschanged = loadVoices; }
  function pickVoice(lang){
    if (!voices.length) loadVoices();
    var want = lang || 'ko-KR', base = want.split('-')[0].toLowerCase(), best = null, bestScore = 0;
    for (var i = 0; i < voices.length; i++) {
      var v = voices[i], vl = (v.lang || '').replace('_','-').toLowerCase();
      if (vl.indexOf(base) !== 0) continue;
      var score = 10;
      if (vl === want.toLowerCase()) score += 30;
      if (/Google/i.test(v.name || '')) score += 25;
      if (/Korean|한국|Yuna|Heami/i.test(v.name || '') && base === 'ko') score += 20;
      if (/Google US English|Samantha|Aria/i.test(v.name || '') && base === 'en') score += 30;
      if (score > bestScore) { bestScore = score; best = v; }
    }
    return best;
  }
  function stopAudio(){ if (curAudio) { try { curAudio.pause(); curAudio.currentTime = 0; } catch(e){} curAudio = null; } }
  function speakTTS(text, lang){
    if (!synth || !text) return;
    if (ttsTimer) { clearTimeout(ttsTimer); ttsTimer = null; }
    try { synth.cancel(); } catch(e){}
    ttsTimer = setTimeout(function(){
      ttsTimer = null;
      try {
        var u = new SpeechSynthesisUtterance(text);
        u.lang = lang || 'ko-KR'; u.rate = lang && lang.indexOf('en') === 0 ? 0.95 : 1; u.pitch = 1;
        var v = pickVoice(u.lang); if (v) u.voice = v;
        synth.speak(u);
      } catch(e){}
    }, TTS_DELAY_MS);
  }
  function playMp3(word){
    return new Promise(function(resolve){
      var a;
      try { a = new Audio('assets/audio/en/' + word + '.mp3'); } catch(e){ resolve(false); return; }
      curAudio = a;
      var done = false;
      function fin(ok){ if (done) return; done = true; if (curAudio === a) curAudio = null; resolve(ok); }
      a.onended = function(){ fin(true); };
      a.onerror = function(){ fin(false); };
      try {
        var p = a.play();
        if (p && typeof p.catch === 'function') p.catch(function(){ fin(false); });
      } catch(e){ fin(false); }
    });
  }
  function playWord(word){
    return playMp3(word).then(function(ok){ if (!ok) speakTTS(word, 'en-US'); });
  }
  function track(name, params){ if (typeof window.gtag === 'function') { try { window.gtag('event', name, params || {}); } catch(e){} } }

  /* ---------- 주제 칩 ---------- */
  function buildChips(){
    var groups = [];
    TOPICS.forEach(function(t, i){
      var g = null;
      for (var k = 0; k < groups.length; k++) if (groups[k].subject === t.subject) g = groups[k];
      if (!g) { g = { subject: t.subject, items: [] }; groups.push(g); }
      g.items.push({ t: t, i: i });
    });
    var html = '';
    groups.forEach(function(g){
      html += '<div class="cb-subj-row"><span class="cb-subj-label">' + g.subject + '</span><div class="cb-chips">';
      g.items.forEach(function(it){
        html += '<button type="button" class="cb-chip" data-topic="' + it.i + '" aria-pressed="false">' + it.t.short + '</button>';
      });
      html += '</div></div>';
    });
    chipBox.innerHTML = html;
    chipBox.querySelectorAll('[data-topic]').forEach(function(b){
      b.addEventListener('click', function(){
        var i = parseInt(b.getAttribute('data-topic'), 10);
        selectTopic(i);
        track('concept_topic', { topic: TOPICS[i].id });
      });
    });
  }
  function syncChips(){
    chipBox.querySelectorAll('[data-topic]').forEach(function(b){
      b.setAttribute('aria-pressed', parseInt(b.getAttribute('data-topic'), 10) === state.topic ? 'true' : 'false');
    });
  }

  /* ---------- 단계 그리기 (현재 단계의 완성 장면 하나를 그림) ---------- */
  function renderTopicSvg(topic, step){
    var sceneSvg = topic.steps[step].svg.replace('class="layer"', 'class="layer show go"');
    svg.innerHTML = sceneSvg;
  }
  function buildDots(topic){
    var h = '';
    topic.steps.forEach(function(_, i){ h += '<button type="button" class="cb-dot" data-dot="' + i + '" aria-label="' + (i + 1) + '단계로"></button>'; });
    dotsEl.innerHTML = h;
    dotsEl.querySelectorAll('[data-dot]').forEach(function(b){
      b.addEventListener('click', function(){ goStep(parseInt(b.getAttribute('data-dot'), 10)); });
    });
  }
  function updateDots(){
    dotsEl.querySelectorAll('[data-dot]').forEach(function(b){
      var i = parseInt(b.getAttribute('data-dot'), 10);
      b.classList.toggle('on', i === state.step);
      b.classList.toggle('done', i < state.step);
    });
  }
  function renderWords(step){
    if (!step.words || !step.words.length) { wordsBox.innerHTML = ''; wordsBox.classList.add('hidden'); return; }
    wordsBox.classList.remove('hidden');
    wordsBox.innerHTML = step.words.map(function(w){
      return '<button type="button" class="cb-word" data-word="' + w + '">🔊 ' + w + '</button>';
    }).join('');
    wordsBox.querySelectorAll('[data-word]').forEach(function(b){
      b.addEventListener('click', function(){ playWord(b.getAttribute('data-word')); });
    });
  }
  function renderStep(){
    var topic = TOPICS[state.topic];
    var step = topic.steps[state.step];
    titleEl.textContent = topic.title;
    subjEl.textContent = topic.subject;
    countEl.textContent = (state.step + 1) + ' / ' + topic.steps.length + ' 단계';
    narr.textContent = step.text;
    form.textContent = step.formula || '';
    renderWords(step);
    renderTopicSvg(topic, state.step);
    var last = state.step === topic.steps.length - 1;
    nextBtn.textContent = last ? '확인 퀴즈 풀기 ✅' : '다음 단계 ▶';
    prevBtn.disabled = state.step === 0;
    dotsEl.classList.remove('hidden');
    updateDots();
    if (!last && state.quizOpen) closeQuiz();
  }
  function goStep(n){
    var topic = TOPICS[state.topic];
    if (n < 0) n = 0;
    if (n > topic.steps.length - 1) n = topic.steps.length - 1;
    state.step = n;
    if (state.quizOpen) closeQuiz();
    renderStep();
    track('concept_step', { topic: topic.id, step: n + 1 });
  }
  function selectTopic(i){
    state.topic = i; state.step = 0; state.quizOpen = false; state.answered = null;
    var topic = TOPICS[i];
    buildDots(topic);
    closeQuiz();
    renderStep();
    syncChips();
    if (!window.CB_NO_HASH) { try { history.replaceState(null, '', '#' + topic.id); } catch(e){} }
  }

  /* ---------- 퀴즈 ---------- */
  function openQuiz(){
    var topic = TOPICS[state.topic];
    state.quizOpen = true; state.answered = null;
    quizBox.classList.remove('hidden');
    quizQ.innerHTML = topic.quiz.q;
    quizOpts.innerHTML = topic.quiz.options.map(function(o, i){
      return '<button type="button" class="cb-opt" data-opt="' + i + '">' + o + '</button>';
    }).join('');
    quizFb.textContent = ''; quizFb.className = 'cb-feedback';
    quizAgain.classList.add('hidden');
    quizNext.classList.add('hidden');
    quizOpts.querySelectorAll('[data-opt]').forEach(function(b){
      b.addEventListener('click', function(){ answerQuiz(parseInt(b.getAttribute('data-opt'), 10)); });
    });
    try { quizBox.scrollIntoView({ behavior: 'smooth', block: 'nearest' }); } catch(e){}
    track('concept_quiz_open', { topic: topic.id });
  }
  function answerQuiz(pick){
    var topic = TOPICS[state.topic];
    if (state.answered !== null) return;
    state.answered = pick;
    var ok = pick === topic.quiz.answer;
    quizOpts.querySelectorAll('[data-opt]').forEach(function(b){
      var i = parseInt(b.getAttribute('data-opt'), 10);
      b.disabled = true;
      if (i === topic.quiz.answer) b.classList.add('correct');
      if (i === pick && !ok) b.classList.add('wrong');
    });
    quizFb.textContent = (ok ? '🎉 정답이에요! ' : '아쉬워요! 정답은 ' + topic.quiz.options[topic.quiz.answer] + '. ') + topic.quiz.why;
    quizFb.className = 'cb-feedback ' + (ok ? 'ok' : 'no');
    quizAgain.classList.remove('hidden');
    quizNext.classList.remove('hidden');
    track('concept_quiz', { topic: topic.id, correct: ok });
  }
  function closeQuiz(){
    state.quizOpen = false; state.answered = null;
    quizBox.classList.add('hidden');
  }

  /* ---------- 이벤트 ---------- */
  prevBtn.addEventListener('click', function(){ goStep(state.step - 1); });
  nextBtn.addEventListener('click', function(){
    var topic = TOPICS[state.topic];
    if (state.step < topic.steps.length - 1) { goStep(state.step + 1); }
    else { openQuiz(); }
  });
  resetBtn.addEventListener('click', function(){ closeQuiz(); state.step = 0; renderStep(); });
  quizAgain.addEventListener('click', function(){ openQuiz(); });
  quizNext.addEventListener('click', function(){
    selectTopic((state.topic + 1) % TOPICS.length);
    try { $('cbBoardTop').scrollIntoView({ behavior: 'smooth', block: 'start' }); } catch(e){}
  });
  speakBtn.addEventListener('click', function(){
    var topic = TOPICS[state.topic];
    var step = topic.steps[state.step];
    var seq = ++speakSeq;
    stopAudio();
    if (ttsTimer) { clearTimeout(ttsTimer); ttsTimer = null; }
    try { if (synth) synth.cancel(); } catch(e){}
    function sayNarration(){
      if (seq !== speakSeq || !synth) return;
      try {
        var u = new SpeechSynthesisUtterance(step.text);
        u.lang = 'ko-KR'; u.rate = 1; u.pitch = 1;
        var v = pickVoice('ko-KR'); if (v) u.voice = v;
        synth.speak(u);
      } catch(e){}
    }
    if (step.words && step.words.length) {
      var chain = Promise.resolve();
      step.words.forEach(function(w){
        chain = chain.then(function(){ if (seq !== speakSeq) return; return playWord(w).then(function(){ return new Promise(function(r){ setTimeout(r, 170); }); }); });
      });
      chain.then(sayNarration);
    } else {
      sayNarration();
    }
    track('concept_speak', { topic: topic.id, step: state.step + 1 });
  });
  document.addEventListener('keydown', function(e){
    if (e.target && /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    if (e.key === 'ArrowRight') { if (!quizBox.classList.contains('hidden')) return; nextBtn.click(); }
    else if (e.key === 'ArrowLeft') { prevBtn.click(); }
  });

  /* ---------- 시작 ---------- */
  buildChips();
  var hash = (location.hash || '').replace('#', '');
  var start = 0;
  for (var i = 0; i < TOPICS.length; i++) if (TOPICS[i].id === hash) start = i;
  selectTopic(start);
})();
