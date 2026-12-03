/* Achievements view */

async function renderAchievements(container) {
  const data = await api("/achievements");
  const percent = Math.round((data.unlocked_count * 100) / Math.max(1, data.total));
  const next = data.items.find((item) => !item.unlocked);

  const tiles = data.items
    .map(
      (item) => `<div class="badge-tile ${item.unlocked ? "" : "locked"}">
        <div class="badge-top">
          <div class="badge-icon tone-${item.tone}">${ic(item.unlocked ? "award" : "lock")}</div>
          <div>
            <div class="badge-name">${esc(item.name)}</div>
            <div class="badge-desc">${esc(item.description)}</div>
          </div>
        </div>
        <div class="badge-progress">
          <div class="bp-top"><span>${item.unlocked ? "已达成" : "当前进度"}</span><span>${item.current} / ${item.target}</span></div>
          <div class="bar-line"><span style="width:${item.percent}%"></span></div>
        </div>
        ${item.unlocked ? `<div class="badge-unlocked">${ic("check", "ic-sm")} 已解锁</div>` : ""}
      </div>`
    )
    .join("");

  container.innerHTML = `
    <div class="page-head">
      <div>
        <h1>成就徽章</h1>
        <div class="sub">用持续学习解锁专属徽章，记录每一个里程碑</div>
      </div>
      <div class="head-actions">
        <span class="chip lang">${data.unlocked_count} / ${data.total} 已解锁</span>
      </div>
    </div>

    <div class="overall-banner">
      ${ringHtml(percent, 76, "解锁", "amber")}
      <div>
        <h2>成就进度 ${percent}%</h2>
        <p>${next ? `下一个目标：${esc(next.name)} · ${esc(next.description)}（${next.current}/${next.target}）` : "太厉害了，你已经解锁全部成就！"}</p>
      </div>
      <div class="spacer"></div>
      <button class="btn" data-nav="dashboard">${ic("grid")} 返回总览</button>
    </div>

    <div class="badge-grid">${tiles}</div>`;
}
