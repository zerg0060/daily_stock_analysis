/* Course center view */

async function renderCourses(container) {
  const curriculum = await api(`/courses?language=${state.lang}`);
  const tabs = state.languages
    .map(
      (lang) => `<button class="lang-tab ${lang.code === state.lang ? "active" : ""}" data-course-lang="${lang.code}">
        <span class="tab-code">${esc(lang.code.toUpperCase())}</span>
        <span>${esc(lang.name)} · ${esc(lang.native_name)}</span>
      </button>`
    )
    .join("");

  let nextLesson = null;
  for (const level of curriculum.levels) {
    for (const unit of level.units) {
      for (const lesson of unit.lessons) {
        if (!nextLesson && !lesson.completed) nextLesson = lesson;
      }
    }
  }
  if (!nextLesson) {
    const lastUnit = curriculum.levels[curriculum.levels.length - 1];
    nextLesson = lastUnit ? lastUnit.units[lastUnit.units.length - 1].lessons.slice(-1)[0] : null;
  }

  const levelHtml = curriculum.levels
    .map(
      (level) => `
      <div class="level-block">
        <div class="level-head">
          <div class="level-badge">${esc(level.code)}</div>
          <div class="level-title">
            <h3>${esc(level.name)}阶段</h3>
            <p>${esc(level.description)}</p>
          </div>
          <div class="level-progress">
            <div class="bar-line"><span style="width:${level.percent}%"></span></div>
            <strong>${level.completed}/${level.total}</strong>
          </div>
        </div>
        ${level.units
          .map(
            (unit) => `
          <div class="unit-card">
            <div class="unit-head"><strong>${esc(unit.title)}</strong><span>${unit.lessons.length} 节课</span></div>
            ${unit.lessons
              .map(
                (lesson, index) => `<div class="lesson-row">
                  <div class="lesson-index ${lesson.completed ? "done" : ""}">
                    ${lesson.completed ? ic("check", "ic-sm") : index + 1}
                  </div>
                  <div class="lesson-main">
                    <div class="lesson-native">${esc(lesson.title)}<span class="zh">${esc(lesson.title_zh)}</span></div>
                    <div class="lesson-meta">${lesson.vocab_count} 个单词 · 4 个互动模块 · ${esc(lesson.level)}</div>
                  </div>
                  <div class="lesson-side">
                    ${lesson.completed ? `<span class="score-pill">${lesson.best_score} 分</span>` : `<span class="pill subtle">未开始</span>`}
                    <button class="btn small ${lesson.completed ? "ghost" : "primary"}" data-lesson="${lesson.id}">
                      ${lesson.completed ? "再练一次" : "开始学习"}
                    </button>
                  </div>
                </div>`
              )
              .join("")}
          </div>`
          )
          .join("")}
      </div>`
    )
    .join("");

  container.innerHTML = `
    <div class="page-head">
      <div>
        <h1>课程中心</h1>
        <div class="sub">分级课程体系 · 覆盖英语、日语、韩语，共 ${curriculum.overall.total} 节课程</div>
      </div>
      <div class="head-actions">
        <button class="btn ghost" data-nav="progress">${ic("chart")} 查看进度</button>
      </div>
    </div>

    <div class="lang-tabs">${tabs}</div>
    <div class="form-hint">当前浏览：${esc(curriculum.native_name)}（${esc(curriculum.language_name)}）。切换语种仅用于浏览课程，学习记录按语种独立统计。</div>

    <div class="overall-banner">
      ${ringHtml(curriculum.overall.percent, 76, "完成", "cyan")}
      <div>
        <h2>${esc(curriculum.native_name)} 学习路径</h2>
        <p>已完成 ${curriculum.overall.completed} / ${curriculum.overall.total} 节课程，保持每日节奏即可稳步进阶。</p>
      </div>
      <div class="spacer"></div>
      ${nextLesson ? `<button class="btn" data-lesson="${nextLesson.id}">${ic("play")} 继续学习</button>` : ""}
    </div>

    ${levelHtml}`;
}
