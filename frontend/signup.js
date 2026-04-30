const usernameEl = document.getElementById("username");
const passwordEl = document.getElementById("password");
const signupBtn = document.getElementById("signupBtn");
const messageEl = document.getElementById("message");

signupBtn.addEventListener("click", async () => {
  const username = usernameEl.value.trim();
  const password = passwordEl.value;
  if (!username || !password) {
    messageEl.textContent = "Enter username and password.";
    return;
  }

  try {
    const res = await fetch("/api/auth/signup", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    if (!res.ok) {
      messageEl.textContent = data.detail || "Sign up failed.";
      return;
    }
    messageEl.textContent = "Sign up successful. Redirecting to Sign In...";
    setTimeout(() => {
      window.location.href = "/signin";
    }, 900);
  } catch (error) {
    messageEl.textContent = `Request failed: ${error.message}`;
  }
});
