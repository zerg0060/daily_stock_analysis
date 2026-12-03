/* Dashboard view */

function greetingText() {
  const hour = new Date().getHours();
  if (hour < 6) return "夜深了";
  if (hour < 12) return "早上好";
  if (hour < 18) return "下午好";
  return "晚上好";
}

function weeklyChart(weekly) {
  const max = Math.max(10, ...weekly.map((day) => day.xp));
  return `<div class="bar-chart">
    ${weekly
      .map(
        (day) => `<div class="bar-col ${day.is_today ? "today" : ""}">
          <div class="bar-value">${day.xp || ""}</div>
          <div class="bar-track"><div class="bar" style="height:${Math.max(4, Math.round((day.xp / max) * 100))}%"></div></div>
          <div class="bar-label">${esc(day.weekday.replace("周", ""))}</div>
        </div>`
      )
      .join("")}
  </div>`;
}

function skillRows(skills) {
  return skills
    .map(
      (skill, index) => `<div class="skill-row ${skill.total ? "" : "idle"}">
        <div class="skill-top"><span>${esc(skill.label)}</span><strong>${skill.total ? `${skill.accuracy}%` : "尚未练习"}</strong></div>
        <div class="bar-line ${skillColor(index)}"><span style="width:${skill.total ? skill.accuracy : 0}%"></span></div>
      </div>`
    )
    .join("");
}

function achievementMini(items, limit) {
  const ordered = items.filter((item) => item.unlocked).concat(items.filter((item) => !item.unlocked));
  return ordered
    .slice(0, limit)
    .map(
      (item) => `<div class="badge-tile ${item.unlocked ? "" : "locked"}">
        <div class="badge-top">
          <div class="badge-icon tone-${item.tone}">${ic(item.unlocked ? "award" : "lock")}</div>
          <div><div class="badge-name">${esc(item.name)}</div><div class="badge-desc">${esc(item.description)}</div></div>
        </div>
        <div class="badge-progress">
          <div class="bp-top"><span>${item.unlocked ? "已解锁" : "进度"}</span><span>${item.current} / ${item.target}</span></div>
          <div class="bar-line"><span style="width:${item.percent}%"></span></div>
        </div>
      </div>`
    )
    .join("");
}

async function renderDashboard(container) {
  const [progress, recommendations, achievements] = await Promise.all([
    api("/progress"),
    api("/recommendations"),
    api("/achievements"),
  ]);
  state.progress = progress;
  if (progress.user) state.user = progress.user;
  updateChrome();

  const user = state.user;
  const meta = getLangMeta(user.target_language);
  const nextItem = recommendations.items.find((item) => item.kind === "next") || recommendations.items[0] || null;
  const nextId = nextItem ? nextItem.lesson_id : "";
  const today = new Date().toLocaleDateString("zh-CN", { month: "long", day: "numeric", weekday: "long" });
  const goalPercent = Math.min(100, Math.round((progress.today_xp * 100) / Math.max(1, progress.daily_goal)));

  const modules = [
    { step: "vocab", icon: "pen", tone: "indigo", title: "单词记忆", desc: "闪卡翻转，记录掌握度" },
    { step: "grammar", icon: "book", tone: "cyan", title: "语法练习", desc: "规则精讲搭配选择练习" },
    { step: "listening", icon: "headphones", tone: "green", title: "听力训练", desc: "语音朗读，听懂真实表达" },
    { step: "speaking", icon: "mic", tone: "amber", title: "口语跟读", desc: "实时识别评分与建议" },
  ];

  container.innerHTML = `
    <div class="page-head">
      <div>
        <h1>${greetingText()}，${esc(user.username)}</h1>
        <div class="sub">${esc(today)} · 正在学习 ${esc(meta.native_name)}（${esc(user.level)}）</div>
      </div>
      <div class="head-actions">
        ${nextId ? `<button class="btn primary" data-lesson="${nextId}">${ic("play")} 开始今日学习</button>` : ""}
      </div>
    </div>

    <div class="stat-grid">
      <div class="stat-card"><div class="stat-icon indigo">${ic("bolt")}</div><div><strong>${progress.xp}</strong><span>累计 XP</span></div></div>
      <div class="stat-card"><div class="stat-icon amber">${ic("flame")}</div><div><strong>${progress.streak} 天</strong><span>连续学习</span></div></div>
      <div class="stat-card"><div class="stat-icon green">${ic("book")}</div><div><strong>${progress.lessons_completed}</strong><span>完成课程</span></div></div>
      <div class="stat-card"><div class="stat-icon cyan">${ic("target")}</div><div><strong>${progress.words_learned}</strong><span>掌握词汇</span></div></div>
    </div>

    <div class="dash-grid">
      <div>
        <div class="reco-card">
          <div>
            <div class="kicker">${ic("spark", "ic-sm")} 今日推荐 · 个性化路径</div>
            <h2>${nextItem ? esc(nextItem.title) : "继续你的学习之旅"}</h2>
            <div class="reco-cn">${nextItem ? esc(nextItem.title_zh) : ""}</div>
            <div class="reco-reason">${nextItem ? esc(nextItem.reason) : "每天完成一节课，稳步提升语言能力。"}</div>
          </div>
          <div class="reco-foot">
            ${nextItem ? `<span class="reco-tag">${esc(nextItem.level)}</span><span class="reco-tag">重点：${esc(nextItem.focus)}</span>` : ""}
            <span class="reco-tag">今日 ${progress.today_xp} / ${progress.daily_goal} XP</span>
            ${nextId ? `<button class="btn small" data-lesson="${nextId}">继续学习 ${ic("arrowRight", "ic-sm")}</button>` : ""}
          </div>
        </div>
        <div class="module-grid">
          ${modules
            .map(
              (mod) => `<button class="module-card" data-lesson="${nextId}" data-step="${mod.step}">
                <div class="module-icon ${mod.tone}">${ic(mod.icon)}</div>
                <strong>${mod.title}</strong>
                <small>${mod.desc}</small>
              </button>`
            )
            .join("")}
        </div>
      </div>
      <div class="dash-side">
        <div class="card">
          <div class="card-head"><h3>本周学习</h3><span class="muted">每日 XP</span></div>
          ${weeklyChart(progress.weekly)}
          <div style="display:flex;align-items:center;justify-content:space-between;margin-top:12px;font-size:12px;color:var(--muted)">
            <span>今日目标完成度</span><strong style="color:var(--ink)">${goalPercent}%</strong>
          </div>
          <div class="bar-line" style="margin-top:7px"><span style="width:${goalPercent}%"></span></div>
        </div>
        <div class="card">
          <div class="card-head"><h3>能力掌握</h3><span class="muted">基于练习正确率</span></div>
          <div class="skill-list">${skillRows(progress.skills)}</div>
        </div>
      </div>
    </div>

    ${sectionTitle("成就进展", `<button class="action-btn" data-nav="achievements">查看全部 ${ic("arrowRight", "ic-sm")}</button>`)}
    <div class="badge-grid">${achievementMini(achievements.items, 4)}</div>`;
}
