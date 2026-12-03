/* Community view */

function langLabel(code) {
  if (code === "all") return "综合";
  const meta = getLangMeta(code);
  return meta.native_name || meta.name;
}

function commentItem(comment) {
  return `<div class="comment">
    <div class="avatar">${initials(comment.author_name)}</div>
    <div class="c-body"><b>${esc(comment.author_name)}</b><span>${esc(comment.content)}</span>
      <div class="lesson-meta" style="margin-top:2px">${timeAgo(comment.created_at)}</div>
    </div>
  </div>`;
}

function commentsHtml(comments, postId) {
  return `
    ${comments.length ? comments.map(commentItem).join("") : `<div class="lesson-meta">还没有评论，来留下第一条鼓励吧。</div>`}
    <form class="comment-form" id="comment-form-${postId}">
      <input class="input" name="content" placeholder="写下你的评论…" maxlength="300" />
      <button class="btn small primary" type="submit">${ic("send", "ic-sm")}</button>
    </form>`;
}

async function toggleComments(postId) {
  const box = document.getElementById(`comments-${postId}`);
  if (!box) return;
  if (box.dataset.open === "1") {
    box.dataset.open = "0";
    box.innerHTML = "";
    box.style.display = "none";
    return;
  }
  const data = await api(`/community/posts/${postId}/comments`);
  box.dataset.open = "1";
  box.style.display = "flex";
  box.innerHTML = commentsHtml(data.comments, postId);
}

async function refreshComments(postId) {
  const box = document.getElementById(`comments-${postId}`);
  if (!box || box.dataset.open !== "1") return;
  const data = await api(`/community/posts/${postId}/comments`);
  box.innerHTML = commentsHtml(data.comments, postId);
}

function postCard(post) {
  return `<article class="post-card">
    <div class="post-head">
      <div class="avatar">${initials(post.author_name)}</div>
      <div class="who">
        <strong>${esc(post.author_name)}</strong>
        <small>${timeAgo(post.created_at)} · ${esc(langLabel(post.language))}</small>
      </div>
      <span class="topic-pill">${esc(post.topic)}</span>
    </div>
    <div class="post-content">${esc(post.content)}</div>
    <div class="post-actions">
      <button class="action-btn ${post.liked ? "liked" : ""}" data-like="${post.id}">
        ${ic("heart", "ic-sm")}<span class="like-count">${post.likes}</span>
      </button>
      <button class="action-btn" data-comments="${post.id}">
        ${ic("chat", "ic-sm")}<span>${post.comments} 条评论</span>
      </button>
    </div>
    <div class="comments-box" id="comments-${post.id}" style="display:none"></div>
  </article>`;
}

async function renderCommunity(container) {
  const [feed, leaders] = await Promise.all([
    api(`/community/posts?language=${state.communityLang}`),
    api("/community/leaderboard"),
  ]);
  const filters = [
    { code: "all", label: "全部" },
    ...state.languages.map((lang) => ({ code: lang.code, label: lang.native_name })),
  ];
  const filterHtml = filters
    .map(
      (item) => `<button class="lang-tab ${state.communityLang === item.code ? "active" : ""}" data-community-lang="${item.code}">
        <span>${esc(item.label)}</span>
      </button>`
    )
    .join("");
  const languageOptions = [{ code: "all", label: "综合交流" }]
    .concat(state.languages.map((lang) => ({ code: lang.code, label: lang.native_name })))
    .map((item) => `<option value="${item.code}">${esc(item.label)}</option>`)
    .join("");
  const topicOptions = ["经验分享", "学习打卡", "提问求助", "资源推荐"]
    .map((topic) => `<option value="${topic}">${esc(topic)}</option>`)
    .join("");

  const leaderHtml = leaders.leaders
    .map((leader) => {
      const rankClass = leader.rank === 1 ? "gold" : leader.rank === 2 ? "silver" : leader.rank === 3 ? "bronze" : "";
      return `<div class="leader-row ${leader.is_me ? "me" : ""}">
        <div class="rank ${rankClass}">${leader.rank}</div>
        <div class="avatar" style="width:32px;height:32px;border-radius:9px;font-size:12px">${initials(leader.username)}</div>
        <div class="who"><strong>${esc(leader.username)}${leader.is_me ? "（我）" : ""}</strong><small>${esc(leader.language_name)} · ${esc(leader.level)} · ${leader.streak} 天</small></div>
        <div class="xp">${leader.xp}</div>
      </div>`;
    })
    .join("");

  container.innerHTML = `
    <div class="page-head">
      <div>
        <h1>学习社区</h1>
        <div class="sub">分享学习心得、寻找语伴、见证彼此的坚持</div>
      </div>
      <div class="head-actions">${filterHtml}</div>
    </div>

    <div class="community-grid">
      <div>
        <div class="card composer">
          <form id="composer-form">
            <textarea class="textarea" id="composer-text" maxlength="500" placeholder="分享今天的学习心得，或提出一个语言问题…"></textarea>
            <div class="composer-row">
              <select class="select" id="composer-lang">${languageOptions}</select>
              <select class="select" id="composer-topic">${topicOptions}</select>
              <div class="spacer"></div>
              <button class="btn primary" type="submit">${ic("send")} 发布</button>
            </div>
          </form>
        </div>
        <div class="feed">
          ${feed.posts.length ? feed.posts.map(postCard).join("") : `<div class="empty-state">${ic("chat")}<p>这个语种还没有内容，来发布第一条吧。</p></div>`}
        </div>
      </div>
      <aside class="card leader-card">
        <div class="card-head"><h3>学习排行榜</h3><span class="muted">按 XP</span></div>
        ${leaderHtml || `<div class="lesson-meta">暂无排行数据</div>`}
      </aside>
    </div>`;
}
