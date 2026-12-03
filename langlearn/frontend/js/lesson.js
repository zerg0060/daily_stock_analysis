/* Lesson player: vocabulary, grammar, listening, speaking, finish */

function speak(text, lang, onEnd) {
  const synth = window.speechSynthesis;
  if (!synth) {
    toast("当前浏览器不支持语音播放", "error");
    return;
  }
  synth.cancel();
  const utterance = new SpeechSynthesisUtterance(text);
  utterance.lang = lang || "en-US";
  utterance.rate = 0.9;
  const base = utterance.lang.split("-")[0].toLowerCase();
  const voices = synth.getVoices();
  const match = voices.find((voice) => voice.lang && voice.lang.toLowerCase().startsWith(base));
  if (match) utterance.voice = match;
  if (onEnd) utterance.onend = onEnd;
  synth.speak(utterance);
}

function stopSpeaking() {
  if (window.speechSynthesis) window.speechSynthesis.cancel();
}

function newSession(lesson, step) {
  return {
    step: step || "vocab",
    startedAt: Date.now(),
    vocabIndex: 0,
    vocabKnown: 0,
    vocabTotal: lesson.vocab.length,
    flipped: false,
    grammarIndex: 0,
    grammarCorrect: 0,
    grammarChoice: null,
    listeningIndex: 0,
    listeningCorrect: 0,
    listeningChoice: null,
    speakingScore: null,
    speakingFeedback: "",
    recognized: "",
    done: new Set(),
    completing: false,
    result: null,
  };
}

async function openLesson(lessonId, step) {
  try {
    const lesson = await api(`/lessons/${encodeURIComponent(lessonId)}`);
    state.lesson = lesson;
    state.lang = lesson.language;
    state.session = newSession(lesson, step || "vocab");
    const root = document.getElementById("lesson-root");
    root.classList.add("open");
    document.body.classList.add("lesson-open");
    renderLesson();
  } catch (err) {
    toast(err.message, "error");
  }
}

function closeLesson() {
  stopSpeaking();
  const root = document.getElementById("lesson-root");
  root.classList.remove("open");
  root.innerHTML = "";
  document.body.classList.remove("lesson-open");
  state.lesson = null;
  state.session = null;
}

function renderLesson() {
  const lesson = state.lesson;
  const session = state.session;
  if (!lesson || !session) return;
  const steps = [
    { key: "vocab", label: "单词记忆" },
    { key: "grammar", label: "语法练习" },
    { key: "listening", label: "听力训练" },
    { key: "speaking", label: "口语跟读" },
  ];
  const index = steps.findIndex((item) => item.key === session.step);
  const percent = session.step === "finish" ? 100 : Math.round((Math.max(0, index) / steps.length) * 100);
  const tabs =
    steps
      .map((item, i) => {
        const done = session.done.has(item.key);
        const active = session.step === item.key;
        return `<button class="step-tab ${active ? "active" : ""} ${done ? "done" : ""}" data-step="${item.key}">
          <span class="step-num">${done ? ic("check", "ic-sm") : i + 1}</span>${item.label}
        </button>`;
      })
      .join("") +
    `<button class="step-tab ${session.step === "finish" ? "active" : ""}" data-step="finish">
      <span class="step-num">5</span>完成
    </button>`;

  document.getElementById("lesson-root").innerHTML = `
    <div class="lesson-screen">
      <div class="lesson-head">
        <button class="lesson-close" data-close-lesson>${ic("arrowLeft")} 返回</button>
        <div class="lesson-title">
          <div class="eyebrow">${esc(lesson.language_name)} · ${esc(lesson.level_name)} · ${esc(lesson.title_zh)}</div>
          <h2>${esc(lesson.title)}</h2>
        </div>
        <div class="head-progress">
          <small>学习进度 ${percent}%</small>
          <div class="bar-line"><span style="width:${percent}%"></span></div>
        </div>
        <button class="lesson-close" data-close-lesson>${ic("x")} 退出</button>
      </div>
      <div class="lesson-tabs">${tabs}</div>
      <div class="lesson-body"><div class="lesson-stage" id="stage"></div></div>
    </div>`;
  renderStep();
}

function goStep(step) {
  if (!state.session) return;
  stopSpeaking();
  state.session.step = step;
  renderLesson();
}

function stageHead(kicker, title, desc) {
  return `<div class="stage-head"><div class="stage-kicker">${esc(kicker)}</div><h3>${esc(title)}</h3><p>${esc(desc)}</p></div>`;
}

function donePanel(title, desc, nextStep, nextLabel) {
  return `<div class="stage-head">
      <div class="stage-kicker">Module Complete</div><h3>${esc(title)}</h3><p>${esc(desc)}</p>
    </div>
    <div style="text-align:center"><button class="btn primary" data-next-step="${nextStep}">${esc(nextLabel)} ${ic("arrowRight", "ic-sm")}</button></div>`;
}

/* ------------------------------- Vocabulary ------------------------------- */

function renderVocab() {
  const lesson = state.lesson;
  const session = state.session;
  const stage = document.getElementById("stage");
  const word = lesson.vocab[session.vocabIndex];
  stage.innerHTML = `
    ${stageHead("Step 1 · Vocabulary", "单词记忆", "点击卡片查看释义，再选择掌握程度")}
    <div class="flash-wrap">
      <div class="flash-card ${session.flipped ? "flipped" : ""}" data-flash>
        <div class="flash-inner">
          <div class="flash-face flash-front">
            <span class="flash-lang">${esc(lesson.native_name)}</span>
            <div class="word-text">${esc(word.text)}</div>
            ${word.reading ? `<div class="word-reading">${esc(word.reading)}</div>` : ""}
            <div class="flip-hint">点击卡片查看释义</div>
          </div>
          <div class="flash-face flash-back">
            <div class="word-meaning">${esc(word.meaning)}</div>
            <button class="btn ghost small" type="button" data-speak-text="${esc(word.text)}">${ic("sound", "ic-sm")} 播放发音</button>
            <div class="flip-hint">点击卡片返回</div>
          </div>
        </div>
      </div>
      <div class="flash-actions">
        <button class="btn ghost" data-vocab="0">还不熟</button>
        <button class="btn primary" data-vocab="1">认识了</button>
      </div>
      <div class="flash-progress">第 <strong>${session.vocabIndex + 1}</strong> / ${session.vocabTotal} 个单词 · 已掌握 ${session.vocabKnown}</div>
    </div>`;

  const card = stage.querySelector("[data-flash]");
  card.addEventListener("click", (event) => {
    if (event.target.closest("[data-speak-text]")) return;
    session.flipped = !session.flipped;
    card.classList.toggle("flipped", session.flipped);
  });
  stage.querySelectorAll("[data-speak-text]").forEach((btn) => {
    btn.addEventListener("click", (event) => {
      event.stopPropagation();
      speak(btn.dataset.speakText, lesson.speech);
    });
  });
}

function answerVocab(correct) {
  const lesson = state.lesson;
  const session = state.session;
  const word = lesson.vocab[session.vocabIndex];
  if (!word) return;
  if (correct) session.vocabKnown += 1;
  api("/learn/event", {
    method: "POST",
    body: JSON.stringify({ lesson_id: lesson.id, skill: "vocab", correct: !!correct, detail: word.text }),
  }).catch(() => {});
  session.vocabIndex += 1;
  session.flipped = false;
  if (session.vocabIndex >= session.vocabTotal) {
    session.done.add("vocab");
    toast("单词模块完成", "success");
    goStep("grammar");
  } else {
    renderVocab();
  }
}

/* -------------------------------- Grammar -------------------------------- */

function grammarReference(lesson) {
  const grammar = lesson.grammar;
  return `<div class="grammar-ref">
    <div class="g-tag">${ic("book", "ic-sm")} 语法精讲</div>
    <h4>${esc(grammar.title)}</h4>
    <div class="g-exp">${esc(grammar.explanation)}</div>
    <div class="g-pattern">${esc(grammar.pattern)}</div>
    <div class="g-examples">
      ${grammar.examples
        .map((example) => `<div class="g-example"><b>${esc(example.text)}</b><span>${esc(example.translation)}</span></div>`)
        .join("")}
    </div>
  </div>`;
}

function optionsHtml(question, kind, chosen) {
  return question.options
    .map((option, index) => {
      let cls = "option";
      if (chosen !== null && chosen !== undefined) {
        if (index === question.answer) cls += " correct";
        else if (index === chosen) cls += " wrong";
      }
      return `<button class="${cls}" data-answer="${index}" data-kind="${kind}" ${chosen !== null && chosen !== undefined ? "disabled" : ""}>
        <span class="opt-key">${String.fromCharCode(65 + index)}</span><span>${esc(option)}</span>
      </button>`;
    })
    .join("");
}

function renderGrammar() {
  const lesson = state.lesson;
  const session = state.session;
  const stage = document.getElementById("stage");
  const questions = lesson.exercises.grammar;
  if (session.grammarIndex >= questions.length) {
    stage.innerHTML = donePanel("语法练习完成", `答对 ${session.grammarCorrect} / ${questions.length} 题`, "listening", "进入听力训练");
    return;
  }
  const question = questions[session.grammarIndex];
  const chosen = session.grammarChoice;
  const answered = chosen !== null && chosen !== undefined;
  const correct = answered && chosen === question.answer;
  stage.innerHTML = `
    ${stageHead("Step 2 · Grammar", "语法练习", "结合左侧规则，选出最准确的表达")}
    ${grammarReference(lesson)}
    <div class="quiz-card">
      <div class="quiz-top"><span class="q-index">第 ${session.grammarIndex + 1} / ${questions.length} 题</span><span class="q-audio">${ic("target", "ic-sm")} 语法应用</span></div>
      <div class="quiz-prompt">${esc(question.prompt)}</div>
      <div class="options">${optionsHtml(question, "grammar", chosen)}</div>
      ${answered
        ? `<div class="quiz-feedback ${correct ? "ok" : "no"}">${correct ? "回答正确！" : `正确答案：${esc(question.options[question.answer])}`}</div>
           <div class="quiz-foot"><button class="btn primary" data-next="grammar">${session.grammarIndex + 1 >= questions.length ? "进入听力训练" : "下一题"} ${ic("arrowRight", "ic-sm")}</button></div>`
        : ""}
    </div>`;
}

function answerGrammar(choice) {
  const session = state.session;
  const question = state.lesson.exercises.grammar[session.grammarIndex];
  if (session.grammarChoice !== null || !question) return;
  session.grammarChoice = choice;
  const correct = choice === question.answer;
  if (correct) session.grammarCorrect += 1;
  api("/learn/event", {
    method: "POST",
    body: JSON.stringify({ lesson_id: state.lesson.id, skill: "grammar", correct }),
  }).catch(() => {});
  renderGrammar();
}

function nextGrammar() {
  const session = state.session;
  const questions = state.lesson.exercises.grammar;
  session.grammarIndex += 1;
  session.grammarChoice = null;
  if (session.grammarIndex >= questions.length) {
    session.done.add("grammar");
    goStep("listening");
  } else {
    renderGrammar();
  }
}

/* ------------------------------- Listening ------------------------------- */

function renderListening() {
  const lesson = state.lesson;
  const session = state.session;
  const stage = document.getElementById("stage");
  const questions = lesson.exercises.listening;
  if (session.listeningIndex >= questions.length) {
    stage.innerHTML = donePanel("听力训练完成", `答对 ${session.listeningCorrect} / ${questions.length} 题`, "speaking", "进入口语跟读");
    return;
  }
  const question = questions[session.listeningIndex];
  const chosen = session.listeningChoice;
  const answered = chosen !== null && chosen !== undefined;
  const correct = answered && chosen === question.answer;
  stage.innerHTML = `
    ${stageHead("Step 3 · Listening", "听力训练", "点击播放，听清句子后选出正确的中文意思")}
    <div class="quiz-card">
      <div class="quiz-top"><span class="q-index">第 ${session.listeningIndex + 1} / ${questions.length} 题</span><span class="q-audio">${ic("headphones", "ic-sm")} 点击喇叭播放</span></div>
      <button class="quiz-audio-btn" data-play-audio="${esc(question.audio)}" title="播放音频">${ic("sound")}</button>
      <div class="quiz-prompt" style="text-align:center">${esc(question.prompt)}</div>
      <div class="options">${optionsHtml(question, "listening", chosen)}</div>
      ${answered
        ? `<div class="quiz-feedback ${correct ? "ok" : "no"}">${correct ? "听对了！" : `正确答案：${esc(question.options[question.answer])}`}</div>
           <div class="quiz-foot"><button class="btn primary" data-next="listening">${session.listeningIndex + 1 >= questions.length ? "进入口语跟读" : "下一题"} ${ic("arrowRight", "ic-sm")}</button></div>`
        : ""}
    </div>`;
}

function answerListening(choice) {
  const session = state.session;
  const question = state.lesson.exercises.listening[session.listeningIndex];
  if (session.listeningChoice !== null || !question) return;
  session.listeningChoice = choice;
  const correct = choice === question.answer;
  if (correct) session.listeningCorrect += 1;
  api("/learn/event", {
    method: "POST",
    body: JSON.stringify({ lesson_id: state.lesson.id, skill: "listening", correct }),
  }).catch(() => {});
  renderListening();
}

function nextListening() {
  const session = state.session;
  const questions = state.lesson.exercises.listening;
  session.listeningIndex += 1;
  session.listeningChoice = null;
  if (session.listeningIndex >= questions.length) {
    session.done.add("listening");
    goStep("speaking");
  } else {
    renderListening();
  }
}

/* -------------------------------- Speaking -------------------------------- */

function renderSpeaking() {
  const lesson = state.lesson;
  const session = state.session;
  const stage = document.getElementById("stage");
  const speaking = lesson.exercises.speaking;
  const hasResult = session.speakingScore !== null;
  stage.innerHTML = `
    ${stageHead("Step 4 · Speaking", "口语跟读", "先听示范，再点击麦克风朗读，系统会给出评分与建议")}
    <div class="speak-card">
      <div class="speak-sentence">${esc(speaking.sentence)}</div>
      <div class="speak-translation">${esc(speaking.translation)}</div>
      <div class="speak-controls">
        <button class="speak-play" data-play-audio="${esc(speaking.sentence)}" title="播放示范">${ic("sound")}</button>
        <button class="mic-btn ${hasResult ? "" : ""}" data-mic title="开始跟读">${ic("mic")}</button>
      </div>
      <div class="speak-status" id="speak-status">${hasResult ? "已完成本次跟读，可重新录制或进入下一步" : "点击麦克风开始朗读"}</div>
      ${
        hasResult
          ? `<div class="speak-result">
              ${scoreRing(session.speakingScore)}
              <div class="speak-feedback">${esc(session.speakingFeedback)}</div>
              ${session.recognized ? `<div class="form-hint">识别结果：${esc(session.recognized)}</div>` : ""}
            </div>
            <div class="skip-row"><button class="btn primary" data-next-step="finish">进入课程总结 ${ic("arrowRight", "ic-sm")}</button></div>`
          : `<div class="speak-manual">
              <input class="input" id="speak-manual" placeholder="麦克风不可用？输入你朗读的内容" />
              <button class="btn soft" data-speaking-manual>提交评分</button>
            </div>
            <div class="skip-row"><button class="action-btn" data-skip-speaking>暂时跳过口语练习</button></div>`
      }
    </div>`;
}

function scoreRing(score, label = "发音得分") {
  const color = score >= 80 ? "#10b981" : score >= 60 ? "#f59e0b" : "#f43f5e";
  return `<div class="score-ring" style="background:conic-gradient(${color} ${score * 3.6}deg,#eef0f7 0deg)">
    <div class="inner"><strong>${score}</strong><small>${label}</small></div>
  </div>`;
}

function startRecording() {
  const lesson = state.lesson;
  const Recognition = window.SpeechRecognition || window.webkitSpeechRecognition;
  if (!Recognition) {
    toast("当前浏览器不支持语音识别，请使用输入框提交", "error");
    return;
  }
  const micBtn = document.querySelector("[data-mic]");
  const status = document.getElementById("speak-status");
  const recognition = new Recognition();
  recognition.lang = lesson.speech;
  recognition.interimResults = false;
  recognition.maxAlternatives = 1;
  if (micBtn) micBtn.classList.add("recording");
  if (status) status.textContent = "正在聆听，请朗读上面的句子…";
  recognition.onresult = (event) => {
    const text = event.results[0][0].transcript;
    if (status) status.textContent = `识别到：${text}`;
    submitSpeaking(text);
  };
  recognition.onerror = (event) => {
    if (status) {
      status.textContent =
        event.error === "not-allowed" ? "未获得麦克风权限，请使用下方输入框" : "识别失败，请重试或手动输入";
    }
    if (micBtn) micBtn.classList.remove("recording");
  };
  recognition.onend = () => {
    if (micBtn) micBtn.classList.remove("recording");
  };
  try {
    recognition.start();
  } catch (err) {
    toast("无法启动语音识别", "error");
  }
}

async function submitSpeaking(text) {
  const lesson = state.lesson;
  const session = state.session;
  if (!text || !text.trim()) {
    toast("没有识别到内容，请重试", "error");
    return;
  }
  try {
    const result = await api("/learn/speaking-check", {
      method: "POST",
      body: JSON.stringify({
        expected: lesson.exercises.speaking.sentence,
        recognized: text.trim(),
        lesson_id: lesson.id,
      }),
    });
    session.speakingScore = result.score;
    session.speakingFeedback = result.feedback;
    session.recognized = text.trim();
    session.done.add("speaking");
    renderSpeaking();
  } catch (err) {
    toast(err.message, "error");
  }
}

/* --------------------------------- Finish --------------------------------- */

function computeScore() {
  const lesson = state.lesson;
  const session = state.session;
  const vocab = session.vocabTotal ? session.vocabKnown / session.vocabTotal : 0;
  const grammarTotal = lesson.exercises.grammar.length || 1;
  const listeningTotal = lesson.exercises.listening.length || 1;
  const grammar = session.grammarCorrect / grammarTotal;
  const listening = session.listeningCorrect / listeningTotal;
  if (session.speakingScore !== null) {
    return Math.round((vocab * 0.25 + grammar * 0.25 + listening * 0.25 + (session.speakingScore / 100) * 0.25) * 100);
  }
  return Math.round(((vocab + grammar + listening) / 3) * 100);
}

function renderFinish() {
  const lesson = state.lesson;
  const session = state.session;
  const stage = document.getElementById("stage");
  if (!session.result) {
    if (session.failed) {
      stage.innerHTML = `${stageHead("Summary", "成绩提交失败", "网络异常导致本次成绩未能保存，请重试")}
        <div style="text-align:center">
          <div class="error-box" style="margin-bottom:16px">无法连接服务器，请检查网络后重试。</div>
          <button class="btn primary" data-finish-retry>重新提交</button>
        </div>`;
      const retry = stage.querySelector("[data-finish-retry]");
      if (retry) {
        retry.addEventListener("click", () => {
          session.failed = false;
          renderFinish();
        });
      }
      return;
    }
    stage.innerHTML = `${stageHead("Summary", "正在生成学习报告", "正在结算本次课程的经验值与成就")}<div class="spinner"></div>`;
    ensureCompletion();
    return;
  }
  const result = session.result;
  const achievements = (result.new_achievements || [])
    .map((item) => `<span class="finish-ach">${ic("award", "ic-sm")} ${esc(item.name)}</span>`)
    .join("");
  stage.innerHTML = `
    <div class="finish-wrap">
      <div class="finish-card">
        ${scoreRing(result.score, "课程得分")}
        <h3>${result.first_completion ? "首次完成课程" : "练习完成"}</h3>
        <div class="f-sub">${esc(lesson.title)} · ${esc(lesson.level_name)} · 最佳成绩 ${result.best_score} 分</div>
        <div class="finish-stats">
          <div class="finish-stat"><strong>+${result.xp_earned}</strong><span>本次 XP</span></div>
          <div class="finish-stat"><strong>${result.total_xp}</strong><span>累计 XP</span></div>
          <div class="finish-stat"><strong>${result.streak}</strong><span>连续天数</span></div>
        </div>
        ${achievements ? `<div class="form-hint">解锁新成就</div><div class="finish-achievements">${achievements}</div>` : ""}
        <div class="finish-actions">
          <button class="btn ghost" data-finish-action="courses">返回课程</button>
          <button class="btn ghost" data-finish-action="again">再练一次</button>
          <button class="btn primary" data-finish-action="next">继续下一课 ${ic("arrowRight", "ic-sm")}</button>
        </div>
      </div>
    </div>`;
}

async function ensureCompletion() {
  const lesson = state.lesson;
  const session = state.session;
  if (!lesson || !session || session.result || session.completing) return;
  session.completing = true;
  session.failed = false;
  const score = computeScore();
  const minutes = Math.max(1, Math.round((Date.now() - session.startedAt) / 60000));
  try {
    const result = await api(`/lessons/${lesson.id}/complete`, {
      method: "POST",
      body: JSON.stringify({ score, minutes }),
    });
    session.result = result;
    await loadProgress();
  } catch (err) {
    session.completing = false;
    session.failed = true;
    toast(err.message, "error");
  }
  if (state.session === session) renderFinish();
}

function renderStep() {
  const session = state.session;
  if (!session) return;
  if (session.step === "vocab") renderVocab();
  else if (session.step === "grammar") renderGrammar();
  else if (session.step === "listening") renderListening();
  else if (session.step === "speaking") renderSpeaking();
  else if (session.step === "finish") renderFinish();
}

async function nextLessonAfterFinish() {
  const currentId = state.lesson ? state.lesson.id : "";
  try {
    const data = await api("/recommendations");
    const next = data.items.find((item) => item.kind === "next" && item.lesson_id !== currentId) || data.items[0];
    if (next && next.lesson_id && next.lesson_id !== currentId) {
      closeLesson();
      openLesson(next.lesson_id);
      return;
    }
  } catch (err) {
    // ignore and fall back to course list
  }
  closeLesson();
  navigate("courses");
}
