const qrImg = document.getElementById("qr-code");
const verifyBtn = document.getElementById("verify-btn");
const codeInput = document.getElementById("mfa-code");
const errorBox = document.getElementById("mfa-error");

const uri = localStorage.getItem("mfa_uri");
const email = localStorage.getItem("mfa_email");

if (uri && qrImg) {
  qrImg.src = `https://api.qrserver.com/v1/create-qr-code/?size=200x200&data=${encodeURIComponent(uri)}`;
} else {
  errorBox.textContent = "QR setup failed. Please sign up again.";
  errorBox.classList.remove("hidden");
}

verifyBtn.addEventListener("click", async () => {
  errorBox.classList.add("hidden");
  errorBox.textContent = "";

  const code = codeInput.value.trim();

  if (code.length !== 6) {
    errorBox.textContent = "Enter a valid 6-digit code.";
    errorBox.classList.remove("hidden");
    return;
  }

  try {
    const res = await fetch("http://127.0.0.1:8000/auth/verify-mfa-setup", {
      method: "POST",
      headers: {
        "Content-Type": "application/json"
      },
      body: JSON.stringify({ email, code })
    });

    const contentType = res.headers.get("content-type");
    const result = contentType && contentType.includes("application/json")
      ? await res.json()
      : { detail: await res.text() };

    if (!res.ok) {
      throw new Error(result.detail || "Verification failed.");
    }

    localStorage.removeItem("mfa_uri");
    localStorage.removeItem("mfa_email");

    window.location.href = "login.html";

  } catch (err) {
    errorBox.textContent = err.message;
    errorBox.classList.remove("hidden");
  }
});