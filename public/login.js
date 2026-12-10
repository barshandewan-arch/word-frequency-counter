const tabLogin = document.getElementById("tab-login");
const tabSignup = document.getElementById("tab-signup");
const nameField = document.getElementById("name-field");
const submitBtn = document.getElementById("submit-btn");
const authForm = document.getElementById("auth-form");
const authAlert = document.getElementById("auth-alert");
const guestBtn = document.getElementById("guest-btn");

let mode = "login";

function showAlert(message, type = "error") {
  authAlert.textContent = message;
  authAlert.className = `alert alert-${type}`;
  authAlert.classList.remove("hidden");
}

function clearAlert() {
  authAlert.classList.add("hidden");
}

function setMode(nextMode) {
  mode = nextMode;
  clearAlert();
  if (mode === "signup") {
    tabSignup.classList.add("active");
    tabLogin.classList.remove("active");
    nameField.classList.remove("hidden");
    submitBtn.textContent = "Create Account";
  } else {
    tabLogin.classList.add("active");
    tabSignup.classList.remove("active");
    nameField.classList.add("hidden");
    submitBtn.textContent = "Sign In";
  }
}

tabLogin.addEventListener("click", () => setMode("login"));
tabSignup.addEventListener("click", () => setMode("signup"));

guestBtn.addEventListener("click", () => {
  localStorage.removeItem("wfc_token");
  localStorage.removeItem("wfc_user");
  localStorage.setItem("wfc_guest", "true");
  window.location.href = "/";
});

authForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearAlert();

  const email = document.getElementById("email").value.trim();
  const password = document.getElementById("password").value;
  const fullName = document.getElementById("full-name").value.trim();

  submitBtn.disabled = true;
  submitBtn.textContent = mode === "login" ? "Signing in..." : "Creating account...";

  try {
    const endpoint = mode === "login" ? "/api/auth/login" : "/api/auth/signup";
    const resp = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ email, password, full_name: fullName }),
    });
    const data = await resp.json();

    if (!resp.ok) {
      throw new Error(data.detail || "Authentication failed.");
    }

    if (data.requires_email_confirmation) {
      showAlert(
        "Account created! Please check your email to confirm your address before signing in.",
        "success"
      );
      setMode("login");
      return;
    }

    if (data.access_token) {
      localStorage.setItem("wfc_token", data.access_token);
      localStorage.setItem("wfc_user", JSON.stringify(data.user || { email }));
      localStorage.removeItem("wfc_guest");
      window.location.href = "/";
    }
  } catch (err) {
    showAlert(err.message || "Something went wrong.", "error");
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = mode === "login" ? "Sign In" : "Create Account";
  }
});
