const loginMfaForm = document.getElementById("login-mfa-form");
const loginMfaError = document.getElementById("login-mfa-error");

loginMfaForm.addEventListener("submit", async (event) => {
  event.preventDefault();

  loginMfaError.classList.add("hidden");
  loginMfaError.textContent = "";

  const email = localStorage.getItem("login_mfa_email");
  const code = document.getElementById("code").value.trim();

  if (!email) {
    loginMfaError.textContent = "Login session expired. Please log in again.";
    loginMfaError.classList.remove("hidden");
    return;
  }

  if (code.length !== 6) {
    loginMfaError.textContent = "Enter a valid 6-digit code.";
    loginMfaError.classList.remove("hidden");
    return;
  }

  try {
    const response = await fetch("http://127.0.0.1:8000/auth/verify-mfa-login", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ email, code })
    });

    const contentType = response.headers.get("content-type");
    const result = contentType && contentType.includes("application/json")
      ? await response.json()
      : { detail: await response.text() };

    if (!response.ok) {
      throw new Error(result.detail || "MFA verification failed.");
    }

    localStorage.setItem("current_user_id", result.user_id);
    localStorage.setItem("current_username", result.username);
    localStorage.setItem("current_email", result.email);

    localStorage.removeItem("login_mfa_email");

    window.location.href = "submitencounter.html";

  } catch (error) {
    loginMfaError.textContent = error.message;
    loginMfaError.classList.remove("hidden");
  }
});