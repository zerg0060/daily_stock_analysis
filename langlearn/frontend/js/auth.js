/* Authentication screen and placement test */

function renderAuth(mode) {
  if (mode) state.authMode = mode;
  const isRegister = state.authMode === "register";
  const app = document.getElementById("app");
  app.innerHTML = `
    <div class="auth-page">
      <section class="auth-hero">
        <div class="hero-top">
          <div class="hero-brand">
            <span class="brand-mark">${ic("logo")}</span>
            <span>LinguaGo</span>
          </div>
        </div>
        <div class="word-chip chip-a"><span class="code">EN</span><strong>Hello</strong><small>你好</small></div>
        <div class="word-chip chip-b"><span class="code">JA</span><strong>こんにちは</strong><small>你好</small></div>
        <div class="word-chip chip-c"><span class="code">KO</span><strong>안녕하세요</strong><small>你好</small></div>
        <div class="hero-copy">
          <span class="hero-kicker">${ic("spark", "ic-sm")} 沉浸式多语种学习平台</span>
          <h1>让每一门语言，<br />成为你的<em>第二母语</em></h1>
          <p>分级课程、单词闪卡、语法精讲、听力训练与口语跟读，配合智能学习路径和成就激励，把每天的碎片时间变成真正的语言能力。</p>
          <div class="hero-stats">
            <div><strong>3</strong><span>门主流语言</span></div>
            <div><strong>36</strong><span>节分级课程</span></div>
            <div><strong>4</strong><span>大互动模块</span></div>
          </div>
        </div>
        <div class="hero-foot">Learn · Practice · Speak</div>
      </section>
      <section class="auth-panel">
        <div class="auth-card">
          <div class="auth-card-head">
            <div class="mini-brand"><span class="brand-mark">${ic("logo")}</span><strong>LinguaGo</strong></div>
            <h2>${isRegister ? "创建你的学习档案" : "欢迎回来"}</h2>
            <p class="sub">${isRegister ? "三步开启属于你的多语种学习之旅" : "继续今天的学习，让坚持带来改变"}</p>
          </div>
          <div class="auth-tabs">
            <button type="button" class="${isRegister ? "" : "active"}" data-auth-tab="login">登录</button>
            <button type="button" class="${isRegister ? "active" : ""}" data-auth-tab="register">注册</button>
          </div>
          ${isRegister ? registerForm() : loginForm()}
        </div>
      </section>
    </div>`;
}

function loginForm() {
  return `
    <form id="login-form" autocomplete="on">
      <div class="field">
        <label>用户名或邮箱</label>
        <input class="input" id="login-account" placeholder="请输入用户名或邮箱" autocomplete="username" />
      </div>
      <div class="field">
        <label>密码</label>
        <input class="input" id="login-password" type="password" placeholder="请输入密码" autocomplete="current-password" />
      </div>
      <div class="form-error" id="auth-error"></div>
      <button class="btn primary block" type="submit">登录</button>
      <div class="auth-divider">或</div>
      <div class="demo-line">想先体验一下？<button type="button" data-demo>使用演示账号</button> · demo / demo1234</div>
    </form>`;
}

function registerForm() {
  const langCards = state.languages
    .map(
      (lang) => `<button type="button" class="lang-card ${lang.code === state.authLang ? "active" : ""}" data-auth-lang="${lang.code}">
        <span class="lang-code">${esc(lang.code.toUpperCase())}</span>
        <strong>${esc(lang.name)}</strong>
        <small>${lang.lesson_count} 节课程</small>
      </button>`
    )
    .join("");
  const levels = levelsFor(state.authLang)
    .map((level) => `<option value="${esc(level.code)}">${esc(level.code)} · ${esc(level.name)}</option>`)
    .join("");
  return `
    <form id="register-form">
      <div class="field">
        <label>用户名</label>
        <input class="input" id="reg-username" placeholder="3-20 位字母、数字或中文" autocomplete="username" />
      </div>
      <div class="field-row">
        <div class="field" style="margin-bottom:0">
          <label>邮箱</label>
          <input class="input" id="reg-email" placeholder="you@example.com" autocomplete="email" />
        </div>
        <div class="field" style="margin-bottom:0">
          <label>密码</label>
          <input class="input" id="reg-password" type="password" placeholder="至少 6 位" autocomplete="new-password" />
        </div>
      </div>
      <div class="field" style="margin-top:16px">
        <label>我想学习</label>
        <div class="lang-picker">${langCards}</div>
      </div>
      <div class="field">
        <label>起始等级</label>
        <select class="select" id="reg-level">${levels}</select>
        <button type="button" class="placement-link" data-placement="${state.authLang}">${ic("target", "ic-sm")} 不确定？做一次水平测试</button>
      </div>
      <div class="form-error" id="auth-error"></div>
      <button class="btn primary block" type="submit">创建账号并开始学习</button>
      <div class="form-hint">注册即表示同意我们仅将信息用于学习记录与个性化推荐。</div>
    </form>`;
}

function setAuthLanguage(code) {
  state.authLang = code;
  document.querySelectorAll("[data-auth-lang]").forEach((btn) => {
    btn.classList.toggle("active", btn.dataset.authLang === code);
  });
  const levelSelect = document.getElementById("reg-level");
  if (levelSelect) {
    levelSelect.innerHTML = levelsFor(code)
      .map((level) => `<option value="${esc(level.code)}">${esc(level.code)} · ${esc(level.name)}</option>`)
      .join("");
  }
  const placement = document.querySelector("[data-placement]");
  if (placement) placement.dataset.placement = code;
}

async function handleLogin(account, password) {
  const errorEl = document.getElementById("auth-error");
  if (errorEl) errorEl.textContent = "";
  if (!account || !password) {
    if (errorEl) errorEl.textContent = "请输入账号和密码";
    return;
  }
  try {
    const data = await api("/auth/login", {
      method: "POST",
      body: JSON.stringify({ account, password }),
    });
    await enterApp(data.token, data.user);
  } catch (err) {
    if (errorEl) errorEl.textContent = err.message;
  }
}

async function handleRegister() {
  const errorEl = document.getElementById("auth-error");
  if (errorEl) errorEl.textContent = "";
  const username = document.getElementById("reg-username").value.trim();
  const email = document.getElementById("reg-email").value.trim();
  const password = document.getElementById("reg-password").value;
  const level = document.getElementById("reg-level").value;
  if (!username || !email || !password) {
    if (errorEl) errorEl.textContent = "请完整填写用户名、邮箱与密码";
    return;
  }
  try {
    const data = await api("/auth/register", {
      method: "POST",
      body: JSON.stringify({
        username,
        email,
        password,
        target_language: state.authLang,
        level,
      }),
    });
    await enterApp(data.token, data.user);
    toast(`欢迎加入 LinguaGo，${data.user.username}`, "success");
  } catch (err) {
    if (errorEl) errorEl.textContent = err.message;
  }
}

async function enterApp(token, user) {
  state.token = token;
  state.user = user;
  state.lang = user.target_language;
  localStorage.setItem("lg_token", token);
  renderShell();
  await loadProgress();
  navigate("dashboard");
}

async function openPlacement(language) {
  let questions = [];
  try {
    const data = await api(`/placement/${language}`);
    questions = data.questions || [];
  } catch (err) {
    toast(err.message, "error");
    return;
  }
  if (!questions.length) {
    toast("暂时无法加载测试题", "error");
    return;
  }
  const answers = {};
  const body = questions
    .map(
      (question, index) => `
      <div class="placement-q">
        <div class="q-title">${index + 1}. ${esc(question.prompt)}</div>
        <div class="options">
          ${question.options
            .map(
              (option, optionIndex) =>
                `<button type="button" class="option" data-pq="${index}" data-pa="${optionIndex}">
                  <span class="opt-key">${String.fromCharCode(65 + optionIndex)}</span><span>${esc(option)}</span>
                </button>`
            )
            .join("")}
        </div>
      </div>`
    )
    .join("");

  openModal(`
    <div class="modal">
      <div class="modal-head">
        <div><h3>水平测试</h3><div class="sub">共 ${questions.length} 题，用于推荐合适的起始等级</div></div>
        <button class="modal-close" data-modal-close>${ic("x")}</button>
      </div>
      <div class="modal-body" id="placement-body">${body}</div>
      <div class="modal-foot">
        <button class="btn ghost" data-modal-close>取消</button>
        <button class="btn primary" id="placement-submit">查看推荐等级</button>
      </div>
    </div>`);

  document.querySelectorAll("[data-pq]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const q = Number(btn.dataset.pq);
      answers[q] = Number(btn.dataset.pa);
      document
        .querySelectorAll(`[data-pq="${q}"]`)
        .forEach((item) => item.classList.toggle("selected", item === btn));
    });
  });

  document.getElementById("placement-submit").addEventListener("click", async () => {
    if (Object.keys(answers).length < questions.length) {
      toast("请完成全部题目后再提交", "error");
      return;
    }
    try {
      const result = await api("/placement/submit", {
        method: "POST",
        body: JSON.stringify({
          language,
          answers: questions.map((_, index) => (answers[index] === undefined ? -1 : answers[index])),
        }),
      });
      const levelSelect = document.getElementById("reg-level");
      if (levelSelect) levelSelect.value = result.level;
      state.authLevel = result.level;
      document.getElementById("placement-body").innerHTML = `
        <div class="placement-result">
          <div class="big">${esc(result.level_name)}</div>
          <p>答对 ${result.correct} / ${result.total} 题，推荐从 ${esc(result.level_name)} 开始。<br />注册后可以在个人设置中随时调整。</p>
        </div>`;
      const foot = document.querySelector(".modal-foot");
      if (foot) foot.innerHTML = `<button class="btn primary" data-modal-close>使用该等级</button>`;
      toast(`推荐起始等级：${result.level_name}`, "success");
    } catch (err) {
      toast(err.message, "error");
    }
  });
}
