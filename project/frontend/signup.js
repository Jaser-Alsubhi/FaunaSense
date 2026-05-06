const form = document.getElementById("signup-form");
const password = document.getElementById("password");
const confirmPassword = document.getElementById("confirm-password");
const errorBox = document.getElementById("signup-error");

function validatePassword(value) {
  return (
    value.length >= 10 &&
    /[A-Z]/.test(value) &&
    /[a-z]/.test(value) &&
    /\d/.test(value) &&
    /[^A-Za-z0-9]/.test(value)
  );
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  errorBox.classList.add("hidden");
  errorBox.textContent = "";

  const isStrongPassword = validatePassword(password.value);

  if (!isStrongPassword) {
    errorBox.textContent = "Password must be at least 10 characters and include uppercase, lowercase, number, and symbol.";
    errorBox.classList.remove("hidden");
    return;
  }

  if (password.value !== confirmPassword.value) {
    errorBox.textContent = "Passwords do not match.";
    errorBox.classList.remove("hidden");
    return;
  }

  const data = {
    username: document.getElementById("username").value.trim(),
    email: document.getElementById("email").value.trim(),
    password: password.value
  };

  try {
    const res = await fetch("http://127.0.0.1:8000/auth/signup", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify(data)
    });

    const contentType = res.headers.get("content-type");
    const result = contentType && contentType.includes("application/json")
  ? await res.json()
  : { detail: await res.text() };

    if (!res.ok) {
      throw new Error(result.detail || "Sign up failed.");
    }

    localStorage.setItem("mfa_email", result.email);
    localStorage.setItem("mfa_uri", result.mfa_uri);

    window.location.href = "mfa-setup.html";

  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.classList.remove("hidden");
  }
});