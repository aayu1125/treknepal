// Videos for the "Watch Nepal" section. To change a video, change its link here.
const VIDEOS = [
  { url: "https://www.youtube.com/watch?v=8efveLZ3E24", title: "NEPAL - Why Do These Mountains Make Me Feel so Free?", channel: "JustKay" },
  { url: "https://www.youtube.com/watch?v=hjvwsHhFGg0", title: "Nepal 4K - Scenic Views of a Himalayan Paradise", channel: "Explore The World 4K" },
  { url: "https://www.youtube.com/watch?v=7l59ldBJpzY", title: "NEPAL - Trekking to Annapurna Base Camp", channel: "Mark Harrison" },
];

(async function () {
  // Videos
  document.getElementById("videos").innerHTML = VIDEOS.map((v) => `
    <div class="col-12 col-md-4">
      ${videoPlayer(v.url, v.title)}
      <div class="fw-semibold mt-2">${esc(v.title)}</div>
      <div class="meta">By ${esc(v.channel)} on <a href="${youtubeLink(v.url)}" target="_blank" rel="noopener">YouTube</a></div>
    </div>`).join("");

  const topTreks = document.getElementById("top-treks");
  const latestPosts = document.getElementById("latest-posts");
  const regionBox = document.getElementById("regions");
  showLoading(topTreks);
  showLoading(latestPosts);

  // Top-rated treks (best rating first, most reviews breaks a tie)
  try {
    const data = await api("/treks/?ordering=-average_rating,-review_count");
    document.getElementById("stat-treks").textContent = data.count;
    topTreks.innerHTML = data.results.slice(0, 3).map(trekCard).join("");
    if (!data.results.length) showEmpty(topTreks, "No treks yet. Add some in the admin.");
  } catch (e) { showError(topTreks, e.message); }

  // Regions
  try {
    const regions = await api("/treks/regions/");
    document.getElementById("stat-regions").textContent = regions.length;
    regionBox.innerHTML = regions.map((r) => `
      <div class="col-12 col-md-4">
        <a class="region-tile ${regionClass(r)}" href="/treks/?region=${encodeURIComponent(r)}"><span>${esc(r)} treks</span></a>
      </div>`).join("");
  } catch (e) { showError(regionBox, e.message); }

  // Latest blog posts
  try {
    const data = await api("/posts/");
    document.getElementById("stat-posts").textContent = data.count;
    latestPosts.innerHTML = data.results.slice(0, 3).map(postCard).join("");
    if (!data.results.length) showEmpty(latestPosts, "No posts yet. Publish one in the admin.");
  } catch (e) { showError(latestPosts, e.message); }
})();
