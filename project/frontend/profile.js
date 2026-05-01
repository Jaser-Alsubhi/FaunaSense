const profileInitial = document.getElementById("profile-initial");
const profilePhoto = document.getElementById("profile-photo");
const profilePhotoInput = document.getElementById("profile-photo-input");

const profileName = document.getElementById("profile-name");
const profileUsername = document.getElementById("profile-username");
const profileBio = document.getElementById("profile-bio");

const totalEncounters = document.getElementById("total-encounters");
const profileXpLabel = document.getElementById("profile-xp-label");
const profileXpFill = document.getElementById("profile-xp-fill");

const profileEncounters = document.getElementById("profile-encounters");
const logoutBtn = document.getElementById("logout-btn");
const editProfileBtn = document.getElementById("edit-profile-btn");

const editModal = document.getElementById("profile-edit-modal");
const editName = document.getElementById("edit-name");
const editUsername = document.getElementById("edit-username");
const editBio = document.getElementById("edit-bio");
const cancelEditProfile = document.getElementById("cancel-edit-profile");
const saveEditProfile = document.getElementById("save-edit-profile");

async function loadProfile() {
  const userId = localStorage.getItem("current_user_id");

  if (!userId) {
    window.location.href = "login.html";
    return;
  }

  loadProfileDetails();

  try {
    const response = await fetch(`http://127.0.0.1:8000/reports/users/${userId}/encounters`);

    if (!response.ok) {
      throw new Error("Failed to load encounters.");
    }

    const encounters = await response.json();

    const xp = encounters.length * 25;
    const level = Math.floor(xp / 100) + 1;
    const nextLevelXp = level * 100;
    const currentLevelStart = (level - 1) * 100;
    const progress = ((xp - currentLevelStart) / 100) * 100;

    totalEncounters.textContent = encounters.length;
    profileXpLabel.textContent = `Level ${level} · ${xp} / ${nextLevelXp} XP`;
    profileXpFill.style.width = `${progress}%`;

    renderEncounters(encounters.slice(0, 6));
  } catch (error) {
    profileEncounters.innerHTML = `
      <article class="profile-empty-card">
        <h3>Could not load encounters</h3>
        <p>${error.message}</p>
      </article>
    `;
  }
}

function loadProfileDetails() {
  const storedName = localStorage.getItem("profile_name");
  const storedUsername =
    localStorage.getItem("profile_username") ||
    localStorage.getItem("current_username") ||
    "User";

  const storedBio = localStorage.getItem("profile_bio") || "No bio added yet.";
  const storedPhoto = localStorage.getItem("profile_photo");

  const displayName = storedName || storedUsername;

  profileName.textContent = displayName;
  profileUsername.textContent = `@${storedUsername}`;
  profileBio.textContent = storedBio;
  profileInitial.textContent = displayName.charAt(0).toUpperCase();

  if (storedPhoto) {
    profilePhoto.src = storedPhoto;
    profilePhoto.classList.remove("hidden");
    profileInitial.classList.add("hidden");
  } else {
    profilePhoto.classList.add("hidden");
    profileInitial.classList.remove("hidden");
  }
}

function renderEncounters(encounters) {
  if (!encounters || encounters.length === 0) {
    profileEncounters.innerHTML = `
      <article class="profile-empty-card">
        <h3>No encounters yet</h3>
        <p>Your submitted wildlife encounters will appear here.</p>
      </article>
    `;
    return;
  }

  profileEncounters.innerHTML = encounters
    .map((encounter) => {
      const imageUrl = encounter.image_path
        ? `http://127.0.0.1:8000/${encounter.image_path.replace("\\", "/")}`
        : null;

      const displayStatus = getDisplayStatus(encounter);

      return `
        <article class="profile-encounter-card">

          <div class="profile-encounter-thumb">
            ${
              imageUrl
                ? `<img src="${imageUrl}" alt="${encounter.species_name}" />`
                : `<span>${getInitial(encounter.species_name)}</span>`
            }
          </div>

          <div class="profile-encounter-content">
            <h3>${formatText(encounter.species_name)}</h3>

            <p class="${getStatusClass(displayStatus.key)}">
              ${displayStatus.label}
            </p>

            <span>${formatDate(encounter.created_at)}</span>
          </div>

        </article>
      `;
    })
    .join("");
}

function getDisplayStatus(encounter) {
  const decision = (encounter.decision_label || "").toLowerCase();
  const spatial = (encounter.spatial_status || "").toLowerCase();
  const anomalyScore = Number(encounter.anomaly_score || 0);
  const anomalyFlag = Boolean(encounter.anomaly_flag);

  if (decision === "high_risk" || anomalyScore >= 0.75) {
    return {
      key: "high_risk",
      label: "High Risk",
    };
  }

  if (decision === "potential_displacement" || spatial === "unusual" || spatial === "out_of_range") {
    return {
      key: "potential_displacement",
      label: "Potential Displacement",
    };
  }

  if (anomalyFlag || anomalyScore >= 0.55 || decision === "uncertain") {
    return {
      key: "needs_caution",
      label: "Needs Caution",
    };
  }

  if (decision === "normal") {
    return {
      key: "normal",
      label: "Typical",
    };
  }

  return {
    key: "pending",
    label: "Pending",
  };
}

function getInitial(text) {
  if (!text) return "?";
  return text.charAt(0).toUpperCase();
}

function formatText(text) {
  if (!text) return "Unknown";

  return text
    .replaceAll("_", " ")
    .replace(/\b\w/g, (letter) => letter.toUpperCase());
}

function getStatusClass(label) {
  if (label === "high_risk") return "status-high";
  if (label === "normal") return "status-normal";
  if (label === "potential_displacement") return "status-warning";
  if (label === "needs_caution") return "status-warning";
  return "status-pending";
}

function formatDate(dateString) {
  if (!dateString) return "Recent";

  const date = new Date(dateString);
  if (isNaN(date)) return "Recent";

  return date.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
}

profilePhotoInput.addEventListener("change", () => {
  const file = profilePhotoInput.files[0];

  if (!file) return;

  const reader = new FileReader();

  reader.onload = () => {
    localStorage.setItem("profile_photo", reader.result);
    profilePhoto.src = reader.result;
    profilePhoto.classList.remove("hidden");
    profileInitial.classList.add("hidden");
  };

  reader.readAsDataURL(file);
});

editProfileBtn.addEventListener("click", () => {
  editName.value = localStorage.getItem("profile_name") || profileName.textContent;
  editUsername.value =
    localStorage.getItem("profile_username") ||
    localStorage.getItem("current_username") ||
    "";
  editBio.value = localStorage.getItem("profile_bio") || "";
  editModal.classList.remove("hidden");
});

cancelEditProfile.addEventListener("click", () => {
  editModal.classList.add("hidden");
});

saveEditProfile.addEventListener("click", () => {
  const name = editName.value.trim();
  const username = editUsername.value.trim();
  const bio = editBio.value.trim();

  if (name) localStorage.setItem("profile_name", name);

  if (username) {
    localStorage.setItem("profile_username", username);
    localStorage.setItem("current_username", username);
  }

  localStorage.setItem("profile_bio", bio || "No bio added yet.");

  editModal.classList.add("hidden");
  loadProfileDetails();
});

logoutBtn.addEventListener("click", () => {
  localStorage.removeItem("current_user_id");
  localStorage.removeItem("current_username");
  localStorage.removeItem("current_email");
  window.location.href = "login.html";
});

document.addEventListener("DOMContentLoaded", loadProfile);