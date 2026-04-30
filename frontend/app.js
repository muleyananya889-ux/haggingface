const modelKey = document.getElementById("modelKey");
const modelIdOverride = document.getElementById("modelIdOverride");
const promptEl = document.getElementById("prompt");
const generateBtn = document.getElementById("generateBtn");
const resultEl = document.getElementById("result");
const usedModelEl = document.getElementById("usedModel");
const logoutBtn = document.getElementById("logoutBtn");
const userInfo = document.getElementById("userInfo");

const username = localStorage.getItem("username");
if (!username) {
  window.location.href = "/signin";
} else {
  userInfo.textContent = `Signed in as: ${username}`;
}

async function generate() {
  const prompt = promptEl.value.trim();
  if (!prompt) {
    resultEl.textContent = "Please enter a prompt.";
    return;
  }

  generateBtn.disabled = true;
  generateBtn.textContent = "Generating...";
  resultEl.textContent = "Waiting for model response...";

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        prompt,
        model_key: modelKey.value,
        model_id_override: modelIdOverride.value.trim(),
        max_new_tokens: 300,
        temperature: 0.7,
      }),
    });

    const data = await res.json();
    if (!res.ok) {
      resultEl.textContent = `Error: ${data.detail || "Unknown error"}`;
      return;
    }

    usedModelEl.textContent = data.model_id;
    resultEl.textContent = data.response;
  } catch (error) {
    resultEl.textContent = `Request failed: ${error.message}`;
  } finally {
    generateBtn.disabled = false;
    generateBtn.textContent = "Generate response";
  }
}

generateBtn.addEventListener("click", generate);

logoutBtn.addEventListener("click", () => {
  localStorage.removeItem("authToken");
  localStorage.removeItem("username");
  window.location.href = "/signin";
});
