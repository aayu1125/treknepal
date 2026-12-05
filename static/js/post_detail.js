(function () {
  const slug = document.getElementById("post-page").dataset.slug;
  const banner = document.getElementById("post-banner");
  const postBox = document.getElementById("post");
  const commentsBox = document.getElementById("comments");
  const pager = document.getElementById("comments-pager");
  const formBox = document.getElementById("comment-form-box");
  let page = 1;

  /* ---------- the post ---------- */
  async function loadPost() {
    showLoading(postBox, "Loading post...");
    try {
      const p = await api("/posts/" + slug + "/");
      banner.innerHTML = `
        <div class="banner post-cover"${photoStyle(p.cover_image)}>
          <div class="banner-text">
            <span class="badge text-bg-light mb-2">${esc(p.category_name)}</span>
            <h1>${esc(p.title)}</h1>
          </div>
        </div>`;
      const tags = p.tags ? p.tags.split(",").map((t) => `<span class="tag">${esc(t.trim())}</span>`).join("") : "";
      // p.body is HTML written by staff in the editor, so it is shown as HTML.
      // Everything visitors type (comments) is escaped with esc().
      postBox.innerHTML = `
        <div class="meta mb-3">By ${esc(p.author)}, ${formatDate(p.published_at)}</div>
        ${p.related_trek ? `<p class="mb-3">About the trek: <a href="/treks/${esc(p.related_trek)}/">${esc(p.related_trek_name)}</a></p>` : ""}
        <div class="prose">${p.body}</div>
        ${p.video_url ? `<div class="my-4">${videoPlayer(p.video_url, p.title + " video")}
          <p class="small mt-2"><a href="${youtubeLink(p.video_url)}" target="_blank" rel="noopener">Watch on YouTube</a></p></div>` : ""}
        <div class="mt-3">${tags}</div>`;
    } catch (e) { showError(postBox, e.message); }
  }

  /* ---------- comment form ---------- */
  function showForm() {
    if (!session.loggedIn) {
      formBox.innerHTML = `<p class="m-0"><a href="${loginUrl()}">Log in</a> to leave a comment.</p>`;
      return;
    }
    formBox.innerHTML = `
      <form id="comment-form">
        <label class="form-label" for="comment-body">Add a comment</label>
        <textarea id="comment-body" class="form-control mb-2" rows="3" maxlength="1000" required></textarea>
        <div id="comment-msg" role="alert"></div>
        <button class="btn btn-flag" type="submit">Post comment</button>
      </form>`;
    document.getElementById("comment-form").addEventListener("submit", submitComment);
  }

  async function submitComment(e) {
    e.preventDefault();
    const msg = document.getElementById("comment-msg");
    const input = document.getElementById("comment-body");
    try {
      const res = await api("/posts/" + slug + "/comments/", { method: "POST", body: { body: input.value.trim() } });
      input.value = "";
      msg.innerHTML = `<div class="alert alert-success py-2">${esc(res.detail)}</div>`;
    } catch (err) {
      msg.innerHTML = `<div class="alert alert-danger py-2">${esc(err.message)}</div>`;
    }
  }

  /* ---------- comment list (only approved comments) ---------- */
  async function loadComments() {
    showLoading(commentsBox, "Loading comments...");
    try {
      const data = await api("/posts/" + slug + "/comments/?page=" + page);
      if (!data.results.length) {
        pager.innerHTML = "";
        showEmpty(commentsBox, "No comments yet. Start the conversation.");
        return;
      }
      commentsBox.innerHTML = data.results.map((c) => `
        <div class="comment">
          <div><strong>${esc(c.user)}</strong> <span class="meta ms-2">${formatDate(c.created_at)}</span></div>
          <p class="mt-1 mb-1">${esc(c.body)}</p>
          ${c.user === session.username ? `<button class="btn btn-link btn-sm p-0 text-danger" data-delete="${c.id}">Delete my comment</button>` : ""}
        </div>`).join("");
      commentsBox.querySelectorAll("[data-delete]").forEach((btn) =>
        btn.addEventListener("click", () => deleteComment(btn.dataset.delete)));
      renderPager(pager, data.count, page, (p) => { page = p; loadComments(); });
    } catch (e) { showError(commentsBox, e.message); }
  }

  async function deleteComment(id) {
    if (!confirm("Delete your comment?")) return;
    try {
      await api("/comments/" + id + "/", { method: "DELETE" });
      page = 1;
      loadComments();
    } catch (e) { showError(commentsBox, e.message); }
  }

  loadPost();
  showForm();
  loadComments();
})();
