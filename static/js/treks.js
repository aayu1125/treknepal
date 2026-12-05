(function () {
  const grid = document.getElementById("trek-grid");
  const pager = document.getElementById("pager");
  const count = document.getElementById("result-count");
  const search = document.getElementById("search");
  const region = document.getElementById("region");
  const difficulty = document.getElementById("difficulty");
  const ordering = document.getElementById("ordering");
  let page = 1;

  // Ask the API for the treks that match the current filters
  async function loadTreks() {
    const params = new URLSearchParams();
    if (search.value.trim()) params.set("search", search.value.trim());
    if (region.value) params.set("region", region.value);
    if (difficulty.value) params.set("difficulty", difficulty.value);
    params.set("ordering", ordering.value);
    params.set("page", page);

    showLoading(grid, "Loading treks...");
    try {
      const data = await api("/treks/?" + params);
      if (!data.results.length) {
        count.textContent = "";
        pager.innerHTML = "";
        showEmpty(grid, "No treks match these filters. Try clearing a filter or search term.");
        return;
      }
      count.textContent = data.count + (data.count === 1 ? " trek found" : " treks found");
      grid.innerHTML = data.results.map(trekCard).join("");
      renderPager(pager, data.count, page, (p) => { page = p; loadTreks(); window.scrollTo({ top: 0 }); });
    } catch (e) {
      pager.innerHTML = "";
      showError(grid, e.message);
    }
  }

  function filtersChanged() { page = 1; loadTreks(); }

  async function start() {
    // Fill the region dropdown from the API
    try {
      const regions = await api("/treks/regions/");
      regions.forEach((r) => region.insertAdjacentHTML("beforeend", `<option>${esc(r)}</option>`));
    } catch (e) { /* the page still works without it */ }

    // Links such as /treks/?region=Everest or /treks/?search=poon set the starting filters
    const url = new URLSearchParams(location.search);
    search.value = url.get("search") || "";
    region.value = url.get("region") || "";
    difficulty.value = url.get("difficulty") || "";
    ordering.value = url.get("ordering") || "name";
    if (!ordering.value) ordering.value = "name";
    loadTreks();
  }

  search.addEventListener("input", debounce(filtersChanged));
  [region, difficulty, ordering].forEach((el) => el.addEventListener("change", filtersChanged));
  document.getElementById("filters").addEventListener("submit", (e) => e.preventDefault());
  document.getElementById("reset").addEventListener("click", () => {
    search.value = ""; region.value = ""; difficulty.value = ""; ordering.value = "name";
    filtersChanged();
  });
  start();
})();
