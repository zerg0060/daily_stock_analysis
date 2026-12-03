/* Application shell, navigation and profile settings */

const VIEW_LABELS = {
  dashboard: "学习总览",
  courses: "课程中心",
  progress: "学习进度",
  community: "学习社区",
  achievements: "成就徽章",
};

function navItem(view, icon, label) {
  const active = state.view === view ? "active" : "";
  return `<button class="nav-item ${active}" data-nav="${view}">${ic(icon)}<span>${label}</span></button>`;
}

function renderShell() {
  const user = state.user || { username: "学习者", target_language: "en", level: "A1" };
  const meta = getLangMeta(user.target_language);
  document.getElementById("app").innerHTML = `
    <div class="shell">
      <aside class="sidebar">
        <div class="brand">
          <span class="brand-mark">${ic("logo")}</span>
          <div><strong>LinguaGo</strong><small>多语种沉浸学习</small></div>
        </div>
        <div class="nav">
          <div class="nav-label">学习空间</div>
          ${navItem("dashboard", "grid", "学习总览")}
          ${navItem("courses", "book", "课程中心")}
          ${navItem("progress", "chart", "学习进度")}
          <div class="nav-label">成长与交流</div>
          ${navItem("community", "chat", "学习社区")}
          ${navItem("achievements", "trophy", "成就徽章")}
        </div>
        <div class="side-goal">
          <div class="goal-head"><span>今日目标</span><strong id="side-goal-text">0 / 20 XP</strong></div>
          <div class="goal-track"><span id="side-goal-fill" style="width:0%"></span></div>
          <small>保持节奏，完成每日学习</small>
        </div>
        <div class="side-user">
          <div class="avatar" data-profile>${initials(user.username)}</div>
          <div class="who" data-profile>
            <strong>${esc(user.username)}</strong>
            <small>${esc(meta.native_name)} · ${esc(user.level)}</small>
          </div>
          <button class="icon-btn" data-logout title="退出登录">${ic("logout", "ic-sm")}</button>
        </div>
      </aside>
      <main class="main">
        <header class="topbar">
          <div class="crumb"><span>学习空间</span><span>/</span><strong id="crumb-current">学习总览</strong></div>
          <div class="topbar-right">
            <span class="chip lang" id="chip-lang">${esc(meta.native_name)} · ${esc(user.level)}</span>
            <span class="chip flame" id="chip-streak">${ic("flame")}<span>0 天</span></span>
            <span class="chip xp" id="chip-xp">${ic("bolt")}<span>0 XP</span></span>
            <div class="avatar" data-profile title="个人设置">${initials(user.username)}</div>
          </div>
        </header>
        <div id="view" class="view"></div>
      </main>
    </div>`;
  updateChrome();
}

function updateChrome() {
  const user = state.user;
  if (!user || !document.getElementById("chip-lang")) return;
  const meta = getLangMeta(user.target_language);
  const progress = state.progress;
  const streak = progress ? progress.streak : user.streak;
  const xp = progress ? progress.xp : user.xp;
  const todayXp = progress ? progress.today_xp : 0;
  const goal = progress ? progress.daily_goal : user.daily_goal || 20;

  document.getElementById("chip-lang").innerHTML = `${esc(meta.native_name)} · ${esc(user.level)}`;
  document.getElementById("chip-streak").innerHTML = `${ic("flame")}<span>${streak} 天</span>`;
  document.getElementById("chip-xp").innerHTML = `${ic("bolt")}<span>${xp} XP</span>`;
  const fill = document.getElementById("side-goal-fill");
  if (fill) fill.style.width = `${Math.min(100, Math.round((todayXp * 100) / Math.max(1, goal)))}%`;
  const goalText = document.getElementById("side-goal-text");
  if (goalText) goalText.textContent = `${todayXp} / ${goal} XP`;
}

async function loadProgress() {
  try {
    const data = await api("/progress");
    state.progress = data;
    if (data.user) state.user = data.user;
    updateChrome();
    return data;
  } catch (err) {
    return null;
  }
}

function updateNav() {
  document.querySelectorAll(".nav-item").forEach((item) => {
    item.classList.toggle("active", item.dataset.nav === state.view);
  });
  const crumb = document.getElementById("crumb-current");
  if (crumb) crumb.textContent = VIEW_LABELS[state.view] || "";
}

async function navigate(view) {
  state.view = view;
  updateNav();
  const container = document.getElementById("view");
  if (!container) return;
  container.innerHTML = skeletonView();
  try {
    if (view === "dashboard") await renderDashboard(container);
    else if (view === "courses") await renderCourses(container);
    else if (view === "progress") await renderProgress(container);
    else if (view === "community") await renderCommunity(container);
    else if (view === "achievements") await renderAchievements(container);
  } catch (err) {
    container.innerHTML = `<div class="error-box">${esc(err.message || "加载失败")}</div>`;
  }
  window.scrollTo({ top: 0 });
}

function openProfile() {
  const user = state.user;
  if (!user) return;
  const languageOptions = state.languages
    .map((lang) => `<option value="${lang.code}" ${lang.code === user.target_language ? "selected" : ""}>${esc(lang.native_name)} · ${esc(lang.name)}</option>`)
    .join("");
  const buildLevels = (code, selected) =>
    levelsFor(code)
      .map((level) => `<option value="${esc(level.code)}" ${level.code === selected ? "selected" : ""}>${esc(level.code)} · ${esc(level.name)}</option>`)
      .join("");

  openModal(`
    <div class="modal">
      <div class="modal-head">
        <div><h3>个人设置</h3><div class="sub">调整学习语种、当前等级与每日目标</div></div>
        <button class="modal-close" data-modal-close>${ic("x")}</button>
      </div>
      <div class="modal-body">
        <div class="field">
          <label>学习语种</label>
          <select class="select" id="profile-lang">${languageOptions}</select>
        </div>
        <div class="field">
          <label>当前等级</label>
          <select class="select" id="profile-level">${buildLevels(user.target_language, user.level)}</select>
          <div class="form-hint">切换等级会同步调整个性化学习路径</div>
        </div>
        <div class="field">
          <label>每日 XP 目标</label>
          <input class="input" id="profile-goal" type="number" min="5" max="120" value="${user.daily_goal || 20}" />
        </div>
        <div class="form-error" id="profile-error"></div>
      </div>
      <div class="modal-foot">
        <button class="btn ghost" data-modal-close>取消</button>
        <button class="btn primary" type="submit" form="profile-form">保存设置</button>
      </div>
      <form id="profile-form" style="display:none"></form>
    </div>`);

  const langSelect = document.getElementById("profile-lang");
  const levelSelect = document.getElementById("profile-level");
  langSelect.addEventListener("change", () => {
    levelSelect.innerHTML = buildLevels(langSelect.value, null);
  });
}

function logout() {
  localStorage.removeItem("lg_token");
  state.token = null;
  state.user = null;
  state.progress = null;
  window.location.reload();
}
