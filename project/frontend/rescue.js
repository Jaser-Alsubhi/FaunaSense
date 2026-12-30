const rescuePageList = document.getElementById("rescue-page-list");
const rescueEmptyState = document.getElementById("rescue-empty-state");

function createSafeLink(url) {
  return url && typeof url === "string" ? url : "#";
}

function loadRescueData() {
  const rawData = sessionStorage.getItem("faunasense_rescues");
  if (!rawData) return null;

  try {
    return JSON.parse(rawData);
  } catch (error) {
    console.error("Could not parse rescue data:", error);
    return null;
  }
}

function iconSvg(type) {
  const icons = {
    pin: `<svg viewBox="0 0 24 24"><path d="M12 21s6-5.4 6-11a6 6 0 1 0-12 0c0 5.6 6 11 6 11z"></path><circle cx="12" cy="10" r="2.4"></circle></svg>`,
    distance: `<svg viewBox="0 0 24 24"><path d="M6 20V10"></path><path d="M12 20V4"></path><path d="M18 20v-7"></path><path d="M4 20h16"></path></svg>`,
    phone: `<svg viewBox="0 0 24 24"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1A19.5 19.5 0 0 1 5.2 12 19.8 19.8 0 0 1 2.1 3.4 2 2 0 0 1 4.1 1.2h3a2 2 0 0 1 2 1.7l.5 3a2 2 0 0 1-.6 1.8L7.7 9a16 16 0 0 0 7.3 7.3l1.3-1.3a2 2 0 0 1 1.8-.6l3 .5a2 2 0 0 1 1.7 2z"></path></svg>`,
    email: `<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"></rect><path d="M3 7l9 6 9-6"></path></svg>`,
    globe: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="9"></circle><path d="M3 12h18"></path><path d="M12 3a14 14 0 0 1 0 18"></path><path d="M12 3a14 14 0 0 0 0 18"></path></svg>`,
    arrow: `<svg viewBox="0 0 24 24"><path d="M22 2L11 13"></path><path d="M22 2l-7 20-4-9-9-4 20-7z"></path></svg>`,
  };

  return icons[type] || "";
}

function renderEmptyState() {
  rescuePageList.innerHTML = "";
  rescueEmptyState.classList.remove("hidden");
}

function renderRescueCards(rescues) {
  rescuePageList.innerHTML = "";
  rescueEmptyState.classList.add("hidden");

  rescues.forEach((rescue, index) => {
    const card = document.createElement("article");
    card.className = "rescue-result-card";

    const phone = rescue.phone || "";
    const email = rescue.email || "";
    const phoneClean = phone.replace(/\s+/g, "");

    card.innerHTML = `
      <div class="rescue-rank">${index + 1}</div>

      <div class="rescue-card-main">
        <h3>${rescue.name || "Unnamed rescue organisation"}</h3>

        <div class="rescue-meta">
          <span class="rescue-meta-item">
            ${iconSvg("pin")}
            ${rescue.location || "Location unavailable"}
          </span>

          <span class="meta-divider"></span>

          <span class="rescue-meta-item">
            ${iconSvg("distance")}
            ${rescue.distance_km ?? "-"} km away
          </span>
        </div>

        <div class="rescue-contact-row">
          ${
            phone
              ? `<a class="rescue-chip" href="tel:${phoneClean}">
                  ${iconSvg("phone")}
                  ${phone}
                </a>`
              : ""
          }

          ${
            email
              ? `<a class="rescue-chip" href="mailto:${email}">
                  ${iconSvg("email")}
                  ${email}
                </a>`
              : ""
          }
        </div>
      </div>

      <div class="rescue-actions">
        ${
          rescue.website
            ? `<a class="rescue-action ghost" href="${createSafeLink(rescue.website)}" target="_blank" rel="noopener">
                 ${iconSvg("globe")}
                 Website
               </a>`
            : `<button class="rescue-action ghost" disabled>
                 ${iconSvg("globe")}
                 No website
               </button>`
        }

        <a class="rescue-action primary" href="${createSafeLink(rescue.directions_url)}" target="_blank" rel="noopener">
          ${iconSvg("arrow")}
          Directions
        </a>
      </div>
    `;

    rescuePageList.appendChild(card);
  });
}

document.addEventListener("DOMContentLoaded", () => {
  const data = loadRescueData();

  if (!data || !Array.isArray(data.rescues) || data.rescues.length === 0) {
    renderEmptyState();
    return;
  }

  renderRescueCards(data.rescues);
});