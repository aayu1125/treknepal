/* Shared helpers: calling the API, login state and small render functions. */
const API = "/api/v1";
const PAGE_SIZE = 9;

/* ---------- login state (the JWT is kept in localStorage) ---------- */
const session = {
  get access() { return localStorage.getItem("access"); },
  get username() { return localStorage.getItem("username"); },
  get loggedIn() { return Boolean(this.access && this.username); },
  save(tokens, username) {
    localStorage.setItem("access", tokens.access);
    localStorage.setItem("refresh", tokens.refresh);
    localStorage.setItem("username", username);
  },
  clear() {
    ["access", "refresh", "username"].forEach((key) => localStorage.removeItem(key));
  },
};

function loginUrl() {
  return "/login/?next=" + encodeURIComponent(location.pathname + location.search);
}

/* ---------- calling the API ---------- */
function errorMessage(data) {
  if (!data) return "Something went wrong. Please try again.";
  if (data.detail) return data.detail;
  // field errors look like {"rating": ["..."]}
  return Object.entries(data).map(([field, msgs]) => field + ": " + [].concat(msgs).join(" ")).join(" ");
}

async function api(path, { method = "GET", body, auth = true } = {}) {
  const headers = {};
  if (body !== undefined) headers["Content-Type"] = "application/json";
  if (auth && session.access) headers.Authorization = "Bearer " + session.access;

  let res;
  try {
    res = await fetch(API + path, {
      method, headers, body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch (e) {
    throw new Error("Could not reach the server. Check your connection and try again.");
  }

  // The saved login has expired.
  if (res.status === 401 && auth && session.access) {
    session.clear();
    if (method === "GET") return api(path, { auth: false });  // public pages still load
    location.href = loginUrl();
    return new Promise(() => {});
  }

  const data = res.status === 204 ? null : await res.json().catch(() => null);
  if (!res.ok) throw new Error(errorMessage(data));
  return data;
}

/* ---------- small render helpers ---------- */
function esc(value) {  // makes text safe to put inside HTML
  const div = document.createElement("div");
  div.textContent = value == null ? "" : String(value);
  return div.innerHTML;
}

function paragraphs(text) {
  return String(text || "").split(/\n{2,}/).map((p) => "<p>" + esc(p.trim()) + "</p>").join("");
}

function formatDate(iso) {
  return iso ? new Date(iso).toLocaleDateString("en-GB", { day: "numeric", month: "short", year: "numeric" }) : "";
}

function stars(rating) {
  let html = "";
  for (let i = 1; i <= 5; i++) {
    const icon = rating >= i - 0.25 ? "bi-star-fill" : rating >= i - 0.75 ? "bi-star-half" : "bi-star";
    html += `<i class="bi ${icon}" aria-hidden="true"></i>`;
  }
  return `<span class="stars" role="img" aria-label="${rating} out of 5 stars">${html}</span>`;
}

function ratingBlock(trek) {
  if (!trek.review_count) return `<div class="text-muted small">No reviews yet</div>`;
  const word = trek.review_count === 1 ? "review" : "reviews";
  return `<div>${stars(trek.average_rating)} <strong>${trek.average_rating.toFixed(1)}</strong>
    <span class="text-muted small">(${trek.review_count} ${word})</span></div>`;
}

// Bootstrap badge colours: easy = green, moderate = yellow, hard = red
function difficultyBadge(level) {
  const colours = { easy: "success", moderate: "warning", hard: "danger" };
  return `<span class="badge text-bg-${colours[level] || "secondary"}">${esc(level)}</span>`;
}

// A class such as "region-everest" picks the matching illustration in style.css
function regionClass(region) {
  return "region-" + String(region).toLowerCase().replace(/\s+/g, "-");
}

// If staff uploaded a photo, show it. Otherwise the illustration from style.css is used.
function photoStyle(url) {
  return url ? ` style="background-image:url('${encodeURI(url)}')"` : "";
}

function trekCard(t) {
  return `<div class="col-12 col-sm-6 col-lg-4">
    <a class="card trek-card h-100 border-0 shadow-sm text-decoration-none text-reset" href="/treks/${esc(t.slug)}/">
      <div class="card-img-top cover ${regionClass(t.region)}"${photoStyle(t.cover_image)}>
        <span class="badge text-bg-dark region-badge">${esc(t.region)}</span>
      </div>
      <div class="card-body">
        <h3 class="h5">${esc(t.name)}</h3>
        <div class="facts mb-2">
          <span><i class="bi bi-calendar3"></i>${t.duration_days} days</span>
          <span><i class="bi bi-triangle"></i>${t.max_altitude_m.toLocaleString()} m</span>
          ${difficultyBadge(t.difficulty)}
        </div>
        ${ratingBlock(t)}
      </div>
    </a></div>`;
}

function postCard(p) {
  return `<div class="col-12 col-sm-6 col-lg-4">
    <a class="card post-card h-100 border-0 shadow-sm text-decoration-none text-reset" href="/blog/${esc(p.slug)}/">
      <div class="card-img-top cover post-cover"${photoStyle(p.cover_image)}>
        <span class="badge text-bg-dark region-badge">${esc(p.category_name)}</span>
      </div>
      <div class="card-body d-flex flex-column">
        <h3 class="h5">${esc(p.title)}</h3>
        <p class="mb-2">${esc(p.excerpt)}</p>
        <div class="meta mt-auto">By ${esc(p.author)}, ${formatDate(p.published_at)}</div>
      </div>
    </a></div>`;
}

/* ---------- YouTube videos ---------- */
// Finds the 11-character video id in a YouTube link. Returns "" if it is not a YouTube link.
function youtubeId(url) {
  const match = String(url || "").match(/(?:youtu\.be\/|v=|embed\/|shorts\/)([\w-]{11})/);
  return match ? match[1] : "";
}

function youtubeLink(url) {
  return "https://www.youtube.com/watch?v=" + youtubeId(url);
}

// A responsive video player (Bootstrap "ratio" keeps the 16:9 shape)
function videoPlayer(url, title) {
  const id = youtubeId(url);
  if (!id) return "";
  return `<div class="ratio ratio-16x9 video-frame">
    <iframe src="https://www.youtube-nocookie.com/embed/${id}" title="${esc(title)}" loading="lazy"
      referrerpolicy="strict-origin-when-cross-origin" allowfullscreen
      allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"></iframe>
  </div>`;
}

function showLoading(el, text = "Loading...") {
  el.innerHTML = `<div class="d-flex align-items-center gap-2 text-muted py-3" role="status">
    <div class="spinner-border spinner-border-sm" aria-hidden="true"></div><span>${esc(text)}</span></div>`;
}
function showError(el, message) {
  el.innerHTML = `<div class="alert alert-danger" role="alert">${esc(message)}</div>`;
}
function showEmpty(el, message) {
  el.innerHTML = `<p class="text-muted py-3">${esc(message)}</p>`;
}

function renderPager(el, count, page, onPage) {
  const pages = Math.ceil(count / PAGE_SIZE);
  if (pages <= 1) { el.innerHTML = ""; return; }
  let items = "";
  for (let i = 1; i <= pages; i++) {
    items += `<li class="page-item ${i === page ? "active" : ""}"><button class="page-link" data-page="${i}">${i}</button></li>`;
  }
  el.innerHTML = `<ul class="pagination mb-0">${items}</ul>`;
  el.querySelectorAll("[data-page]").forEach((btn) =>
    btn.addEventListener("click", () => onPage(Number(btn.dataset.page))));
}

function debounce(fn, ms = 300) {  // wait until the visitor stops typing
  let timer;
  return (...args) => { clearTimeout(timer); timer = setTimeout(() => fn(...args), ms); };
}

/* ---------- navbar: "Log in", or the username and "Log out" ---------- */
function renderAuthNav() {
  const box = document.getElementById("auth-nav");
  if (!box) return;
  if (session.loggedIn) {
    box.innerHTML = `<span class="nav-user"><i class="bi bi-person-circle me-1"></i>${esc(session.username)}</span>
      <button class="btn btn-sm btn-outline-light" id="logout-btn">Log out</button>`;
    document.getElementById("logout-btn").addEventListener("click", () => {
      session.clear();
      location.reload();
    });
  } else {
    box.innerHTML = `<a class="btn btn-sm btn-outline-light" href="${loginUrl()}">Log in</a>`;
  }
}
document.addEventListener("DOMContentLoaded", renderAuthNav);
