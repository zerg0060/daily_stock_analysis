/* Progress view with skill radar */

function radarSvg(skills) {
  const cx = 130;
  const cy = 128;
  const radius = 86;
  const angles = [-Math.PI / 2, 0, Math.PI / 2, Math.PI];
  const point = (index, r) => [
    cx + Math.cos(angles[index]) * r,
    cy + Math.sin(angles[index]) * r,
  ];
  const grids = [0.25, 0.5, 0.75, 1]
    .map((scale) => {
      const pts = angles.map((_, index) => point(index, radius * scale).join(",")).join(" ");
      return `<polygon points="${pts}" fill="none" stroke="#e7eaf4" stroke-width="1" />`;
    })
    .join("");
  const axes = angles
    .map((_, index) => {
      const [x, y] = point(index, radius);
      return `<line x1="${cx}" y1="${cy}" x2="${x}" y2="${y}" stroke="#edf0f8" stroke-width="1" />`;
    })
    .join("");
  const values = skills.map((skill) => Math.max(0, Math.min(100, skill.accuracy)));
  const dataPoints = values.map((value, index) => point(index, (radius * value) / 100)).map((p) => p.join(",")).join(" ");
  const dots = values
    .map((value, index) => {
      const [x, y] = point(index, (radius * value) / 100);
      return `<circle cx="${x}" cy="${y}" r="3.4" fill="#6366f1" stroke="#fff" stroke-width="2" />`;
    })
    .join("");
  const labels = ["词汇", "语法", "听力", "口语"]
    .map((label, index) => {
      const [x, y] = point(index, radius + 24);
      const anchor = index === 0 ? "middle" : index === 1 ? "start" : index === 2 ? "middle" : "end";
      return `<text x="${x}" y="${y + 4}" text-anchor="${anchor}" font-size="12" fill="#66708a" font-weight="600">${label}</text>`;
    })
    .join("");
  return `<svg viewBox="0 0 260 260" role="img" aria-label="能力雷达图">
    ${grids}${axes}
    <polygon points="${dataPoints}" fill="rgba(99,102,241,0.18)" stroke="#6366f1" stroke-width="2" stroke-linejoin="round" />
    ${dots}${labels}
  </svg>`;
}

async function renderProgress(container) {
  const progress = await api("/progress");
  state.progress = progress;
  if (progress.user) state.user = progress.user;
  updateChrome();

  const levelRows = progress.levels
    .map(
      (level) => `<div class="level-progress-item">
        <div class="lp-top"><strong>${esc(level.code)} ${esc(level.name)}</strong><span>${level.completed}/${level.total} 节 · ${level.percent}%</span></div>
        <div class="bar-line"><span style="width:${level.percent}%"></span></div>
      </div>`
    )
    .join("");

  const languageCards = progress.languages
    .map(
      (lang) => `<div class="lang-card-block">
        <div class="lc-top"><div><strong>${esc(lang.name)}</strong><div class="native">${esc(lang.native_name)}</div></div><span class="pct">${lang.percent}%</span></div>
        <div class="bar-line"><span style="width:${lang.percent}%"></span></div>
        <div class="lesson-meta" style="margin-top:8px">已完成 ${lang.completed} / ${lang.total} 节</div>
      </div>`
    )
    .join("");

  const practiced = progress.skills.some((skill) => skill.total > 0);
  const goalPercent = Math.min(100, Math.round((progress.today_xp * 100) / Math.max(1, progress.daily_goal)));

  container.innerHTML = `
    <div class="page-head">
      <div>
        <h1>学习进度</h1>
        <div class="sub">追踪 XP、连续天数与四项核心能力，找到下一步提升空间</div>
      </div>
      <div class="head-actions">
        <button class="btn ghost" data-profile>${ic("settings")} 调整学习目标</button>
      </div>
    </div>

    <div class="stat-grid">
      <div class="stat-card"><div class="stat-icon indigo">${ic("bolt")}</div><div><strong>${progress.xp}</strong><span>累计 XP</span></div></div>
      <div class="stat-card"><div class="stat-icon amber">${ic("flame")}</div><div><strong>${progress.streak} 天</strong><span>连续学习</span></div></div>
      <div class="stat-card"><div class="stat-icon green">${ic("book")}</div><div><strong>${progress.lessons_completed}</strong><span>完成课程</span></div></div>
      <div class="stat-card"><div class="stat-icon cyan">${ic("clock")}</div><div><strong>${progress.minutes_total}</strong><span>累计学习分钟</span></div></div>
    </div>

    <div class="progress-grid">
      <div class="card">
        <div class="card-head"><h3>等级掌握度</h3><span class="muted">${esc(getLangMeta(progress.target_language).native_name)}</span></div>
        <div class="level-progress-list">
          ${levelRows}
          <div class="level-progress-item">
            <div class="lp-top"><strong>今日目标</strong><span>${progress.today_xp} / ${progress.daily_goal} XP</span></div>
            <div class="bar-line cyan"><span style="width:${goalPercent}%"></span></div>
          </div>
        </div>
      </div>
      <div class="card">
        <div class="card-head"><h3>能力雷达</h3><span class="muted">正确率</span></div>
        <div class="radar-wrap">${radarSvg(progress.skills)}</div>
        ${practiced ? "" : `<div class="form-hint" style="text-align:center">完成单词、语法、听力或口语练习后，雷达图会自动更新。</div>`}
      </div>
    </div>

    ${sectionTitle("本周学习节奏", "每日 XP 与投入时间")}
    <div class="card">
      ${weeklyChart(progress.weekly)}
      <div style="display:flex;gap:26px;margin-top:16px;flex-wrap:wrap">
        <div><div class="lesson-meta">本周累计 XP</div><strong style="font-size:19px">${progress.weekly.reduce((sum, day) => sum + day.xp, 0)}</strong></div>
        <div><div class="lesson-meta">本周学习时长</div><strong style="font-size:19px">${progress.weekly.reduce((sum, day) => sum + day.minutes, 0)} 分钟</strong></div>
        <div><div class="lesson-meta">掌握词汇</div><strong style="font-size:19px">${progress.words_learned} 个</strong></div>
      </div>
    </div>

    ${sectionTitle("多语种进度", "学习记录按语种独立统计")}
    <div class="lang-cards">${languageCards}</div>`;
}
