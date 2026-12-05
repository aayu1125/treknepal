(function () {
  const form = document.getElementById("login-form");
  const errorBox = document.getElementById("login-error");
  const button = document.getElementById("login-btn");

  // Only allow same-site return paths such as /treks/poon-hill-trek/
  function nextPath() {
    const next = new URLSearchParams(location.search).get("next") || "/";
    const url = new URL(next, location.origin);
    return url.origin === location.origin ? url.href : "/";
  }

  if (session.loggedIn) location.replace(nextPath());

  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    errorBox.classList.add("d-none");
    button.disabled = true;
    button.textContent = "Logging in...";
    const username = document.getElementById("username").value.trim();
    try {
      const tokens = await api("/auth/token/", {
        method: "POST", auth: false,
        body: { username, password: document.getElementById("password").value },
      });
      session.save(tokens, username);
      location.href = nextPath();
    } catch (err) {
      errorBox.textContent = /no active account/i.test(err.message)
        ? "Wrong username or password. Check both and try again."
        : err.message;
      errorBox.classList.remove("d-none");
      button.disabled = false;
      button.textContent = "Log in";
    }
  });
})();
