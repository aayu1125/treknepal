(function () {
  const grid = document.getElementById("post-grid");
  const pager = document.getElementById("pager");
  const count = document.getElementById("result-count");
  const chips = document.getElementById("categories");
  const search = document.getElementById("search");
  let category = "";
  let page = 1;

  // Category buttons: "All posts" plus one per category
  function showCategories(categories) {
    const all = [{ slug: "", name: "All posts" }, ...categories];
    chips.innerHTML = all.map((c) =>
      `<button type="button" class="chip ${c.slug === category ? "active" : ""}" data-slug="${esc(c.slug)}">${esc(c.name)}</button>`
    ).join("");
    chips.querySelectorAll(".chip").forEach((btn) => btn.addEventListener("click", () => {
      category = btn.dataset.slug;
      page = 1;
      showCategories(categories);
      loadPosts();
    }));
  }

  async function loadPosts() {
    const params = new URLSearchParams();
    if (search.value.trim()) params.set("search", search.value.trim());
    if (category) params.set("category", category);
    params.set("page", page);

    showLoading(grid, "Loading posts...");
    try {
      const data = await api("/posts/?" + params);
      if (!data.results.length) {
        count.textContent = "";
        pager.innerHTML = "";
        showEmpty(grid, "No posts match your search. Try a different word or category.");
        return;
      }
      count.textContent = data.count + (data.count === 1 ? " post" : " posts");
      grid.innerHTML = data.results.map(postCard).join("");
      renderPager(pager, data.count, page, (p) => { page = p; loadPosts(); window.scrollTo({ top: 0 }); });
    } catch (e) {
      pager.innerHTML = "";
      showError(grid, e.message);
    }
  }

  async function start() {
    try { showCategories(await api("/categories/")); } catch (e) { showCategories([]); }
    loadPosts();
  }

  search.addEventListener("input", debounce(() => { page = 1; loadPosts(); }));
  document.getElementById("filters").addEventListener("submit", (e) => e.preventDefault());
  start();
})();
