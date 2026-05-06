const recentContainer = document.getElementById("recent-encounters");
const tipText = document.getElementById("dashboard-tip-text");

const tips = [
  "Keep a safe distance from wildlife.",
  "Do not approach injured or distressed animals.",
  "Contact rescue support when welfare concerns are visible.",
  "Record the location accurately before submitting an encounter.",
  "Avoid feeding wild animals.",
  "Keep pets away from wildlife encounters.",

  "Do not move an animal unless advised by a rescue organisation.",
  "Use a clear photo where the animal is visible.",
  "Stay quiet and avoid stressing the animal.",
  "If the animal is in immediate danger, contact a rescue centre quickly.",
  "Observe from a distance before taking any action.",
  "Avoid using flash when photographing animals at night.",

  "Do not handle wildlife unless trained to do so.",
  "Check surroundings before approaching any animal.",
  "Young animals are often not abandoned, avoid interfering.",
  "Limit noise and sudden movement near wildlife.",
  "Respect natural habitats and avoid disruption.",
  "Report unusual behaviour through the platform."
];

let tipStartIndex = 0;

async function loadRecentEncounters() {
  const userId = localStorage.getItem("current_user_id");

  if (!userId) {
    window.location.href = "login.html";
    return;
  }

  try {
    const response = await fetch(`http://127.0.0.1:8000/reports/users/${userId}/encounters`);

    if (!response.ok) {
      throw new Error("Failed to fetch encounters");
    }

    const encounters = await response.json();

    if (!encounters || encounters.length === 0) {
      recentContainer.innerHTML = `
        <div class="empty-dashboard-box">
          <h3>No encounters yet</h3>
          <p>Your submitted encounters will appear here.</p>
        </div>
      `;
      return;
    }

    recentContainer.innerHTML = encounters.slice(0, 4).map(encounter => `
      <article class="recent-encounter-card">
        <h3>${encounter.species_name || "Wildlife encounter"}</h3>
        <p>${formatLabel(encounter.decision_label)}</p>
        <span>${formatDate(encounter.created_at)}</span>
      </article>
    `).join("");

  } catch (error) {
    recentContainer.innerHTML = `
      <div class="empty-dashboard-box">
        <h3>Error loading encounters</h3>
        <p>${error.message}</p>
      </div>
    `;
  }
}

function renderTips() {
  if (!tipText) return;

  const visibleTips = [];

  for (let i = 0; i < 6; i++) {
    const index = (tipStartIndex + i) % tips.length;
    visibleTips.push(tips[index]);
  }

  tipText.classList.add("tip-fade");

  setTimeout(() => {
    tipText.innerHTML = visibleTips.map(tip => `
      <div class="rotating-tip-item">
        <p>${tip}</p>
      </div>
    `).join("");

    tipText.classList.remove("tip-fade");
  }, 220);
}

function rotateTips() {
  renderTips();

  setInterval(() => {
    tipStartIndex = (tipStartIndex + 6) % tips.length;
    renderTips();
  }, 10000);
}

function formatLabel(label) {
  if (!label) return "Observation recorded";

  return label
    .replaceAll("_", " ")
    .replace(/\b\w/g, letter => letter.toUpperCase());
}

function formatDate(dateString) {
  if (!dateString) return "Recent";

  const date = new Date(dateString);
  if (isNaN(date)) return "Recent";

  return date.toLocaleDateString("en-GB", {
    day: "numeric",
    month: "short",
    year: "numeric"
  });
}

document.addEventListener("DOMContentLoaded", () => {
  loadRecentEncounters();
  rotateTips();
});