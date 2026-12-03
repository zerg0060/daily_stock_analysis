/* LinguaGo frontend - shared core utilities */

const state = {
  token: localStorage.getItem("lg_token") || null,
  user: null,
  languages: [],
  view: "dashboard",
  lang: "en",
  progress: null,
  authMode: "login",
  authLang: "en",
  communityLang: "all",
  lesson: null,
  session: null,
};

const ICONS = {
  logo: '<path d="M4 5.5A1.5 1.5 0 0 1 5.5 4H11v16H5.5A1.5 1.5 0 0 1 4 18.5v-13Z"/><path d="M13 4h5.5A1.5 1.5 0 0 1 20 5.5v13a1.5 1.5 0 0 1-1.5 1.5H13V4Z"/><path d="M7 8h1M16 12h1"/>',
  grid: '<rect x="3" y="3" width="7" height="7" rx="1.6"/><rect x="14" y="3" width="7" height="7" rx="1.6"/><rect x="3" y="14" width="7" height="7" rx="1.6"/><rect x="14" y="14" width="7" height="7" rx="1.6"/>',
  book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z"/><path d="M4 19a2 2 0 0 1 2-2h13"/><path d="M8 7h7"/>',
  chart: '<path d="M4 20V10M10 20V4M16 20v-6M22 20H2"/>',
  chat: '<path d="M21 11.5a8.4 8.4 0 0 1-9 8.4 9.4 9.4 0 0 1-3.3-.6L3 21l1.7-4.6A8.4 8.4 0 0 1 12 3a8.4 8.4 0 0 1 9 8.5Z"/>',
  trophy: '<path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4Z"/><path d="M7 6H4a2 2 0 0 0 2 2h1M17 6h3a2 2 0 0 1-2 2h-1"/>',
  logout: '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="m16 17 5-5-5-5M21 12H9"/>',
  flame: '<path d="M12 22c4 0 6.5-2.6 6.5-6 0-4.5-4-6-4-10 0 0-2.5 1.5-2.5 4.5 0-1.5-2-2.5-2-2.5-1.5 2-4.5 4-4.5 8 0 3.4 2.5 6 6.5 6Z"/>',
  bolt: '<path d="M13 2 4.5 13.5H11l-1 8.5L19.5 10H13l1-8Z"/>',
  target: '<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="4.5"/><circle cx="12" cy="12" r="1"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  play: '<path d="M8 5.6c0-.9 1-1.4 1.7-.9l8.2 5.4c.7.5.7 1.5 0 2l-8.2 5.4c-.8.5-1.7 0-1.7-.9V5.6Z" fill="currentColor" stroke="none"/>',
  mic: '<rect x="9" y="3" width="6" height="11" rx="3"/><path d="M5 11a7 7 0 0 0 14 0M12 18v3M8 21h8"/>',
  x: '<path d="m6 6 12 12M18 6 6 18"/>',
  check: '<path d="m4.5 12.5 5 5L20 7"/>',
  arrowRight: '<path d="M4 12h16M14 6l6 6-6 6"/>',
  arrowLeft: '<path d="M20 12H4M10 6l-6 6 6 6"/>',
  heart: '<path d="M12 20.5S3.5 15 3.5 9.3A4.8 4.8 0 0 1 12 6a4.8 4.8 0 0 1 8.5 3.3C20.5 15 12 20.5 12 20.5Z"/>',
  send: '<path d="m22 2-7 20-4-9-9-4 20-7Z"/><path d="M22 2 11 13"/>',
  plus: '<path d="M12 5v14M5 12h14"/>',
  user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4 3.6-6.5 8-6.5s8 2.5 8 6.5"/>',
  settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.9l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-2.9 1.2V21a2 2 0 1 1-4 0v-.1A1.7 1.7 0 0 0 7 19.4a1.7 1.7 0 0 0-1.9.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0-1.2-2.9H1a2 2 0 1 1 0-4h.1A1.7 1.7 0 0 0 2.6 7a1.7 1.7 0 0 0-.3-1.9l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.9.3H7a1.7 1.7 0 0 0 1-1.5V1a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 2.9 1.2l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.9V7a1.7 1.7 0 0 0 1.5 1H23a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1Z"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c2.5 2.6 3.8 5.7 3.8 9S14.5 18.4 12 21c-2.5-2.6-3.8-5.7-3.8-9S9.5 5.6 12 3Z"/>',
  sound: '<path d="M11 5 6.5 9H3v6h3.5L11 19V5Z"/><path d="M15.5 8.5a5 5 0 0 1 0 7M18.5 6a8.5 8.5 0 0 1 0 12"/>',
  lock: '<rect x="4" y="10" width="16" height="11" rx="2.5"/><path d="M8 10V7a4 4 0 0 1 8 0v3"/>',
  star: '<path d="m12 3 2.7 5.6 6.1.9-4.4 4.3 1 6.1-5.4-2.9-5.4 2.9 1-6.1L3.2 9.5l6.1-.9L12 3Z"/>',
  spark: '<path d="M12 3v4M12 17v4M3 12h4M17 12h4M5.6 5.6l2.8 2.8M15.6 15.6l2.8 2.8M18.4 5.6l-2.8 2.8M8.4 15.6l-2.8 2.8"/>',
  repeat: '<path d="M17 2.5 21 6.5l-4 4"/><path d="M3 11V9.5A3 3 0 0 1 6 6.5h15M7 21.5l-4-4 4-4"/><path d="M21 13v1.5a3 3 0 0 1-3 3H3"/>',
  award: '<circle cx="12" cy="9" r="6"/><path d="m8.5 14.2-1.2 7 4.7-2.8 4.7 2.8-1.2-7"/>',
  pen: '<path d="M12 20h9"/><path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4L16.5 3.5Z"/>',
  headphones: '<path d="M3 18v-6a9 9 0 0 1 18 0v6"/><path d="M21 19a2 2 0 0 1-2 2h-1a2 2 0 0 1-2-2v-3a2 2 0 0 1 2-2h3v5ZM3 19a2 2 0 0 0 2 2h1a2 2 0 0 0 2-2v-3a2 2 0 0 0-2-2H3v5Z"/>',
};

function ic(name, cls = "") {
  return `<svg class="ic ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICONS[name] || ""}</svg>`;
}

function esc(value) {
  return String(value == null ? "" : value).replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[ch]));
}

function initials(name) {
  const text = String(name || "?").trim();
  return text ? text[0].toUpperCase() : "?";
}

function getLangMeta(code) {
  return state.languages.find((item) => item.code === code) || { code, name: code, native_name: code, levels: [] };
}

function levelsFor(code) {
  return getLangMeta(code).levels || [];
}

async function api(path, options = {}) {
  const headers = Object.assign({ "Content-Type": "application/json" }, options.headers || {});
  if (state.token) headers.Authorization = `Bearer ${state.token}`;
  const response = await fetch(`/api${path}`, Object.assign({}, options, { headers }));
  let data = {};
  try {
    data = await response.json();
  } catch (err) {
    data = {};
  }
  if (!response.ok) {
    throw new Error(data.detail || `请求失败（${response.status}）`);
  }
  return data;
}

function toast(message, type = "info") {
  const root = document.getElementById("toast-root");
  if (!root) return;
  const el = document.createElement("div");
  el.className = `toast ${type}`;
  const mark = type === "success" ? ic("check", "ic-sm") : type === "error" ? ic("x", "ic-sm") : "";
  el.innerHTML = `${mark}<span>${esc(message)}</span>`;
  el.style.transition = "opacity .25s ease, transform .25s ease";
  root.appendChild(el);
  setTimeout(() => {
    el.style.opacity = "0";
    el.style.transform = "translateY(-6px)";
    setTimeout(() => el.remove(), 260);
  }, 2600);
}

function openModal(html) {
  const root = document.getElementById("modal-root");
  root.innerHTML = `<div class="modal-mask" data-modal-mask>${html}</div>`;
  document.body.style.overflow = "hidden";
  root.querySelector("[data-modal-mask]").addEventListener("click", (event) => {
    if (event.target.hasAttribute("data-modal-mask")) closeModal();
  });
}

function closeModal() {
  const root = document.getElementById("modal-root");
  root.innerHTML = "";
  if (!document.getElementById("lesson-root").classList.contains("open")) {
    document.body.style.overflow = "";
  }
}

function timeAgo(iso) {
  if (!iso) return "";
  const time = new Date(iso).getTime();
  if (Number.isNaN(time)) return "";
  const minutes = Math.round((Date.now() - time) / 60000);
  if (minutes < 1) return "刚刚";
  if (minutes < 60) return `${minutes} 分钟前`;
  const hours = Math.round(minutes / 60);
  if (hours < 24) return `${hours} 小时前`;
  const days = Math.round(hours / 24);
  if (days < 7) return `${days} 天前`;
  return new Date(iso).toLocaleDateString("zh-CN");
}

function ringHtml(percent, size, label, tone = "brand") {
  const colors = {
    brand: ["#6366f1", "#8b5cf6"],
    green: ["#10b981", "#14b8a6"],
    cyan: ["#06b6d4", "#0891b2"],
    amber: ["#f59e0b", "#f97316"],
  };
  const pair = colors[tone] || colors.brand;
  const inner = size - 14;
  return `<div class="ring" style="width:${size}px;height:${size}px;border-radius:50%;display:grid;place-items:center;
      background:conic-gradient(${pair[0]} ${percent * 3.6}deg,#e8ebf6 0deg);box-shadow:0 10px 24px rgba(23,31,63,.12)">
      <div style="width:${inner}px;height:${inner}px;border-radius:50%;background:#fff;display:flex;flex-direction:column;
        align-items:center;justify-content:center;color:var(--ink)">
        <strong style="font-size:${Math.round(size / 4.6)}px;letter-spacing:-.5px">${percent}%</strong>
        <small style="font-size:10px;color:var(--muted-2)">${label}</small>
      </div>
    </div>`;
}

function skillColor(index) {
  return ["", "cyan", "green", "amber"][index] || "";
}

function sectionTitle(title, extra = "") {
  return `<div class="section-title"><h2>${esc(title)}</h2><span>${extra}</span></div>`;
}

function skeletonView() {
  return `<div style="display:flex;flex-direction:column;gap:16px">
    <div class="skeleton" style="height:32px;width:240px"></div>
    <div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px">
      ${Array(4).fill('<div class="skeleton" style="height:86px"></div>').join("")}
    </div>
    <div class="skeleton" style="height:240px"></div>
    <div class="skeleton" style="height:180px"></div>
  </div>`;
}
