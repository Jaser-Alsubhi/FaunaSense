const loginForm = document.getElementById("login-form");
const loginError = document.getElementById("login-error");

loginForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  loginError.classList.add("hidden");
  loginError.textContent = "";

  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const mfaCode = document.getElementById("mfa_code").value.trim();

  const data = {
    email: email,
    password: password,
    mfa_code: mfaCode || null
  };

  try {
    const response = await fetch("http://127.0.0.1:8000/auth/login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(data)
    });

    const result = await response.json();

    if (!response.ok) {
      throw new Error(result.detail || "Login failed.");
    }

    // Save user info
    localStorage.setItem("current_user_id", result.user_id);
    localStorage.setItem("current_username", result.username);
    localStorage.setItem("current_email", result.email);

    // ✅ FINAL REDIRECT → DASHBOARD
    window.location.href = "dashboard.html";

  } catch (error) {
    loginError.textContent = error.message;
    loginError.classList.remove("hidden");
  }
});