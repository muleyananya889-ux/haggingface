const usernameEl = document.getElementById("username");
const passwordEl = document.getElementById("password");
const signinBtn = document.getElementById("signinBtn");
const messageEl = document.getElementById("message");

signinBtn.addEventListener("click", async () => {
  const username = usernameEl.value.trim();
  const password = passwordEl.value;
  if (!username || !password) {
    messageEl.textContent = "Enter username and password.";
    return;
  }

  try {
    const res = await fetch("/api/auth/signin", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    if (!res.ok) {
      messageEl.textContent = data.detail || "Sign in failed.";
      return;
    }
    localStorage.setItem("authToken", data.token);
    localStorage.setItem("username", data.username);
    window.location.href = "/";
  } catch (error) {
    messageEl.textContent = `Request failed: ${error.message}`;
  }
});
