(function () {
  const slug = document.getElementById("trek-page").dataset.slug;
  const banner = document.getElementById("trek-banner");
  const detail = document.getElementById("trek-detail");
  const reviewsBox = document.getElementById("reviews");
  const pager = document.getElementById("reviews-pager");
  const formBox = document.getElementById("review-form-box");
  const related = document.getElementById("related-posts");
  let page = 1;
  let map = null;  // the map is created only once

  /* ---------- the trek itself ---------- */
  async function loadTrek() {
    showLoading(detail, "Loading trek...");
    try {
      const t = await api("/treks/" + slug + "/");
      banner.innerHTML = `
        <div class="banner ${regionClass(t.region)}"${photoStyle(t.cover_image)}>
          <div class="banner-text">
            <span class="badge text-bg-light mb-2">${esc(t.region)} region</span>
            <h1>${esc(t.name)}</h1>
          </div>
        </div>`;
      detail.innerHTML = `
        <div class="mb-3">${ratingBlock(t)}</div>
        <div class="row row-cols-2 row-cols-md-4 g-3 mb-4">
          <div class="col"><div class="fact-box"><div class="label">Duration</div><div class="value">${t.duration_days} days</div></div></div>
          <div class="col"><div class="fact-box"><div class="label">Max altitude</div><div class="value">${t.max_altitude_m.toLocaleString()} m</div></div></div>
          <div class="col"><div class="fact-box"><div class="label">Best season</div><div class="value">${esc(t.best_season)}</div></div></div>
          <div class="col"><div class="fact-box"><div class="label">Difficulty</div><div class="value">${difficultyBadge(t.difficulty)}</div></div></div>
        </div>
        <div class="prose">${paragraphs(t.description)}</div>
        ${t.video_url ? `
          <h2 class="h4 mt-4">Watch this trek</h2>
          ${videoPlayer(t.video_url, t.name + " video")}
          <p class="small mt-2"><a href="${youtubeLink(t.video_url)}" target="_blank" rel="noopener">Watch on YouTube</a></p>` : ""}`;
      showMap(t);
    } catch (e) { showError(detail, e.message); }
  }

  // Leaflet map with one marker (only if the trek has a latitude and longitude)
  function showMap(t) {
    if (map || t.latitude == null || t.longitude == null || typeof L === "undefined") return;
    document.getElementById("map-box").classList.remove("d-none");
    map = L.map("map").setView([t.latitude, t.longitude], 9);
    L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 18, attribution: "&copy; OpenStreetMap contributors",
    }).addTo(map);
    L.marker([t.latitude, t.longitude]).addTo(map).bindPopup(esc(t.name));
  }

  /* ---------- review form ---------- */
  function showForm() {
    if (!session.loggedIn) {
      formBox.innerHTML = `<p class="m-0"><a href="${loginUrl()}">Log in</a> to review this trek.</p>`;
      return;
    }
    let radios = "";
    for (let i = 5; i >= 1; i--) {
      radios += `<input type="radio" name="rating" id="star${i}" value="${i}">
        <label for="star${i}" title="${i} stars"><i class="bi bi-star-fill"></i><span class="visually-hidden">${i} stars</span></label>`;
    }
    formBox.innerHTML = `
      <form id="review-form" class="card card-body border-0 shadow-sm">
        <div class="fw-semibold mb-1">Your rating</div>
        <div class="star-picker mb-3">${radios}</div>
        <label class="form-label" for="review-comment">Your review (optional)</label>
        <textarea id="review-comment" class="form-control mb-3" rows="3" maxlength="1000"></textarea>
        <div id="review-msg" role="alert"></div>
        <div><button class="btn btn-flag" type="submit">Post review</button></div>
      </form>`;
    document.getElementById("review-form").addEventListener("submit", submitReview);
  }

  async function submitReview(e) {
    e.preventDefault();
    const msg = document.getElementById("review-msg");
    const chosen = e.target.querySelector("input[name=rating]:checked");
    if (!chosen) {
      msg.innerHTML = `<div class="alert alert-warning py-2">Choose a star rating first.</div>`;
      return;
    }
    try {
      await api("/treks/" + slug + "/reviews/", {
        method: "POST",
        body: { rating: Number(chosen.value), comment: document.getElementById("review-comment").value.trim() },
      });
      formBox.innerHTML = `<div class="alert alert-success mb-0">Thanks! Your review has been posted.</div>`;
      page = 1;
      loadTrek();
      loadReviews();
    } catch (err) {
      msg.innerHTML = `<div class="alert alert-danger py-2">${esc(err.message)}</div>`;
    }
  }

  /* ---------- review list ---------- */
  async function loadReviews() {
    showLoading(reviewsBox, "Loading reviews...");
    try {
      const data = await api("/treks/" + slug + "/reviews/?page=" + page);
      if (!data.results.length) {
        pager.innerHTML = "";
        showEmpty(reviewsBox, "No reviews yet. Be the first to share how this trek went.");
        return;
      }
      reviewsBox.innerHTML = data.results.map((r) => `
        <div class="review">
          <div class="d-flex justify-content-between align-items-center">
            <div><strong>${esc(r.user)}</strong> <span class="meta ms-2">${formatDate(r.created_at)}</span></div>
            ${stars(r.rating)}
          </div>
          ${r.comment ? `<p class="mt-2 mb-1">${esc(r.comment)}</p>` : ""}
          ${r.user === session.username ? `<button class="btn btn-link btn-sm p-0 text-danger" data-delete="${r.id}">Delete my review</button>` : ""}
        </div>`).join("");
      reviewsBox.querySelectorAll("[data-delete]").forEach((btn) =>
        btn.addEventListener("click", () => deleteReview(btn.dataset.delete)));
      renderPager(pager, data.count, page, (p) => { page = p; loadReviews(); });
    } catch (e) { showError(reviewsBox, e.message); }
  }

  async function deleteReview(id) {
    if (!confirm("Delete your review?")) return;
    try {
      await api("/reviews/" + id + "/", { method: "DELETE" });
      page = 1;
      showForm();
      loadTrek();
      loadReviews();
    } catch (e) { showError(reviewsBox, e.message); }
  }

  /* ---------- blog posts about this trek ---------- */
  async function loadRelated() {
    showLoading(related);
    try {
      const data = await api("/posts/?trek=" + encodeURIComponent(slug));
      if (!data.results.length) { showEmpty(related, "No blog posts about this trek yet."); return; }
      related.innerHTML = data.results.map((p) => `
        <a class="d-block text-decoration-none mb-3" href="/blog/${esc(p.slug)}/">
          <div class="fw-semibold">${esc(p.title)}</div>
          <div class="meta">${esc(p.category_name)}, ${formatDate(p.published_at)}</div>
        </a>`).join("");
    } catch (e) { showError(related, e.message); }
  }

  loadTrek();
  showForm();
  loadReviews();
  loadRelated();
})();
