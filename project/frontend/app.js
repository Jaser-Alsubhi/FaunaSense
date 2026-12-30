const form = document.getElementById("upload-form");
const fileInput = document.getElementById("file");
const latitudeInput = document.getElementById("latitude");
const longitudeInput = document.getElementById("longitude");

const loadingCard = document.getElementById("loading-card");
const errorCard = document.getElementById("error-card");
const errorMessage = document.getElementById("error-message");
const analysisPage = document.getElementById("analysis-page");

const analysisImage = document.getElementById("analysis-image");
const speciesNameHighlight = document.getElementById("species-name-highlight");
const confidencePill = document.getElementById("confidence-pill");
const confidencePillText = document.getElementById("confidence-pill-text");

const encounterStatus = document.getElementById("encounter-status");
const potentialConcern = document.getElementById("potential-concern");
const analysisDate = document.getElementById("analysis-date");

const confidenceScore = document.getElementById("confidence-score");
const confidenceScoreText = document.getElementById("confidence-score-text");
const anomalyScore = document.getElementById("anomaly-score");
const anomalyScoreText = document.getElementById("anomaly-score-text");
const locationStatusValue = document.getElementById("location-status-value");

const speciesDescription = document.getElementById("species-description");

const rescuesList = document.getElementById("rescues-list");
const rescuePanel = document.getElementById("rescue-panel");
const contactRescuesBtn = document.getElementById("contact-rescues-btn");
const saveEncounterBtn = document.getElementById("save-encounter-btn");

const uploadFileText = document.getElementById("upload-file-text");
const uploadPanel = document.getElementById("upload-panel");

const statusIcon = document.getElementById("status-icon");
const concernIcon = document.getElementById("concern-icon");
const dateIcon = document.getElementById("date-icon");

const confidenceMetricIcon = document.getElementById("confidence-metric-icon");
const anomalyMetricIcon = document.getElementById("anomaly-metric-icon");
const locationMetricIcon = document.getElementById("location-metric-icon");

const API_URL = "http://127.0.0.1:8000/reports/upload";

const DEFAULT_LOCATION = {
  latitude: 54.9783,
  longitude: -1.6178,
};

let currentImageUrl = "";
let currentResponse = null;

const speciesInfoMap = {
  pigeon: `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Urban areas, city centres, parks, rooftops, transport hubs, and public squares. Pigeons adapt well to human environments and often nest on buildings or sheltered ledges.</p>

      <p><strong>Behaviour</strong></p>
      <p>Healthy pigeons are alert, social, and usually seen walking, feeding, or flying in groups. They commonly feed on seeds, grains, and food waste.</p>

      <p><strong>When to worry</strong></p>
      <p>A pigeon that is fluffed up, isolated, unable to fly, dragging a wing, not reacting to people, or staying still for long periods may be ill or injured.</p>
    </div>
  `,

  "red squirrel": `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Woodland habitats, especially coniferous or mixed woodland. Red squirrels depend on trees for food, shelter, and protection from predators.</p>

      <p><strong>Behaviour</strong></p>
      <p>They are shy, fast-moving, and usually avoid people. Normal behaviour includes climbing, jumping between branches, and foraging for seeds, nuts, and cones.</p>

      <p><strong>When to worry</strong></p>
      <p>A red squirrel found on the ground for a long time, moving slowly, appearing weak, or allowing close approach may be displaced, injured, or unwell.</p>
    </div>
  `,

  "grey squirrel": `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Parks, gardens, woodland edges, cemeteries, and urban green spaces. Grey squirrels are highly adaptable and commonly live close to people.</p>

      <p><strong>Behaviour</strong></p>
      <p>Usually active during the day. Healthy grey squirrels move quickly, climb well, forage on the ground, and retreat rapidly when disturbed.</p>

      <p><strong>When to worry</strong></p>
      <p>Concern is raised if the squirrel appears injured, lethargic, unable to climb, trapped, or does not try to escape when approached.</p>
    </div>
  `,

  "red fox": `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Urban gardens, streets, parks, woodland edges, farmland, and railway corridors. Foxes are highly adaptable and can live successfully in cities.</p>

      <p><strong>Behaviour</strong></p>
      <p>Most active at dusk, night, and early morning. Healthy foxes usually move confidently, avoid close contact, and may pass through gardens or roadsides.</p>

      <p><strong>When to worry</strong></p>
      <p>Limping, visible wounds, mange, disorientation, collapse, or unusual daytime inactivity may indicate injury, illness, or distress.</p>
    </div>
  `,

  rabbit: `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Grasslands, parks, open fields, woodland edges, roadside verges, and farmland. Rabbits usually stay close to cover or burrows.</p>

      <p><strong>Behaviour</strong></p>
      <p>Healthy rabbits are alert, cautious, and quick to flee. They often graze in groups and react rapidly to movement or noise.</p>

      <p><strong>When to worry</strong></p>
      <p>A rabbit that remains still when approached, appears disoriented, has visible wounds, is dragging limbs, or cannot flee may require help.</p>
    </div>
  `,

  "canada goose": `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Lakes, rivers, reservoirs, ponds, parks, golf courses, and open grassland near water. Canada geese are common around urban water bodies.</p>

      <p><strong>Behaviour</strong></p>
      <p>Often seen in groups, grazing, swimming, or walking near water. They can be territorial, especially during breeding season or when goslings are present.</p>

      <p><strong>When to worry</strong></p>
      <p>Concern is raised if the bird is visibly injured, unable to stand, unable to move with the group, tangled in litter or fishing line, or separated from vulnerable young.</p>
    </div>
  `,

  "mute swan": `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Lakes, ponds, canals, wetlands, and slow-moving rivers. Mute swans are strongly associated with water and usually remain close to it.</p>

      <p><strong>Behaviour</strong></p>
      <p>Often seen alone, in pairs, or with cygnets. Healthy swans are alert, territorial, and capable of strong swimming and steady movement on land.</p>

      <p><strong>When to worry</strong></p>
      <p>A swan that cannot stand, cannot swim properly, is grounded away from water, has visible injuries, or appears tangled should be treated as a concern.</p>
    </div>
  `,

  badger: `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Woodland edges, farmland, hedgerows, grassland, and areas with soft soil suitable for setts. Badgers often forage in nearby fields and gardens.</p>

      <p><strong>Behaviour</strong></p>
      <p>Nocturnal and rarely seen during daylight. Healthy badgers are cautious, strong-moving, and usually avoid people.</p>

      <p><strong>When to worry</strong></p>
      <p>Daytime activity, slow movement, disorientation, visible wounds, road collision signs, or lack of fear around people may indicate illness, injury, or displacement.</p>
    </div>
  `,

  hedgehog: `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Gardens, hedgerows, parks, allotments, and suburban green spaces. Hedgehogs rely on connected habitats for shelter and night-time foraging.</p>

      <p><strong>Behaviour</strong></p>
      <p>Normally active at night. Healthy hedgehogs move steadily, forage for insects and invertebrates, and curl into a ball when threatened.</p>

      <p><strong>When to worry</strong></p>
      <p>A hedgehog seen in daylight, lying still, surrounded by flies, not curling up, visibly injured, or very small in cold weather may need urgent help.</p>
    </div>
  `,

  dog: `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Domestic and public environments, including homes, streets, parks, and rural paths. Dogs are not wildlife, but they may appear in encounter submissions.</p>

      <p><strong>Behaviour</strong></p>
      <p>Behaviour varies heavily by breed, training, ownership, and context. Healthy dogs are usually responsive, mobile, and socially aware.</p>

      <p><strong>When to worry</strong></p>
      <p>Concern is raised if the dog appears stray, injured, aggressive, distressed, trapped, overheated, or abandoned. In those cases, local animal services may be more appropriate than wildlife rescue.</p>
    </div>
  `,

  cat: `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Urban and suburban areas, gardens, streets, alleys, and rural settlements. Cats may be owned, stray, or semi-feral.</p>

      <p><strong>Behaviour</strong></p>
      <p>Many cats roam freely and may not need intervention. Healthy cats are alert, mobile, and usually avoid unwanted contact.</p>

      <p><strong>When to worry</strong></p>
      <p>A cat that appears injured, malnourished, limping, distressed, trapped, unusually weak, or unable to move normally may need assistance.</p>
    </div>
  `,

  "roe deer": `
    <div class="species-block">
      <p><strong>Habitat</strong></p>
      <p>Woodland, farmland, field edges, scrubland, and semi-rural areas. Roe deer may occasionally enter roadsides or urban edges when displaced.</p>

      <p><strong>Behaviour</strong></p>
      <p>Shy and sensitive to disturbance. Healthy deer are alert, fast-moving, and usually flee when approached.</p>

      <p><strong>When to worry</strong></p>
      <p>A deer that is stationary, injured, trapped, disoriented, lying near roads, or present in dense urban areas may be stressed, displaced, or at risk.</p>
    </div>
  `,
};

function setLocation(lat, lon) {
  latitudeInput.value = Number(lat).toFixed(6);
  longitudeInput.value = Number(lon).toFixed(6);
}

function requestLocationSilently() {
  if (!navigator.geolocation) {
    setLocation(DEFAULT_LOCATION.latitude, DEFAULT_LOCATION.longitude);
    return;
  }

  navigator.geolocation.getCurrentPosition(
    (position) => setLocation(position.coords.latitude, position.coords.longitude),
    () => setLocation(DEFAULT_LOCATION.latitude, DEFAULT_LOCATION.longitude),
    { enableHighAccuracy: true, timeout: 10000, maximumAge: 0 }
  );
}

function titleCase(text) {
  if (!text) return "-";
  return text
    .replace(/_/g, " ")
    .split(" ")
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function formatDate() {
  return new Date().toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

function getTopPrediction(data) {
  return data?.predictions?.[0] || null;
}

function deriveConfidenceLabel(value) {
  if (value >= 0.75) return "High confidence";
  if (value >= 0.55) return "Moderate confidence";
  return "Low confidence";
}

function deriveConfidenceClass(value) {
  if (value >= 0.75) return "high";
  if (value >= 0.55) return "medium";
  return "low";
}

function deriveConcernLabel(data) {
  const anomaly = Number(data.visual_anomaly_score ?? data.anomaly_score ?? 0);
  if (anomaly >= 0.75) return "High";
  if (anomaly >= 0.55) return "Moderate";
  return "Low";
}

function deriveAnomalyText(value) {
  if (value >= 0.75) return "High";
  if (value >= 0.55) return "Moderate";
  return "Low";
}

function deriveEncounterStatus(data) {
  const anomaly = Number(data.visual_anomaly_score ?? data.anomaly_score ?? 0);
  const spatial = (data.spatial_status || "").toLowerCase();
  const decision = (data.decision_label || "").toLowerCase();

  if (decision === "high_risk" || anomaly >= 0.75) return "Potential welfare concern";

  if (decision === "potential_displacement" || spatial === "out_of_range" || spatial === "unusual") {
    return "Potential displacement";
  }

  if (anomaly >= 0.55 || spatial === "uncertain") return "Needs caution";

  return "No clear concern detected";
}

function formatSpatialStatus(status) {
  switch ((status || "").toLowerCase()) {
    case "typical":
    case "in_range":
      return "Within expected range";
    case "unusual":
    case "out_of_range":
      return "Outside expected range";
    case "uncertain":
      return "Location uncertain";
    case "not_applicable":
      return "Not applicable";
    default:
      return titleCase(status);
  }
}

function getSpeciesDescription(speciesName) {
  if (!speciesName) {
    return "Species-specific habitat and behaviour information is not yet available.";
  }

  const key = speciesName
    .toLowerCase()
    .replace(/_/g, " ")
    .replace(/\s+/g, " ")
    .trim();

  return speciesInfoMap[key] || "Species-specific habitat and behaviour information is not yet available for this prediction.";
}

function getIconSvg(kind) {
  const icons = {
    status: `<svg viewBox="0 0 24 24"><path d="M3 12h4l2-6 4 12 2-6h6"></path></svg>`,
    concern: `<svg viewBox="0 0 24 24"><path d="M12 3l7 3v6c0 4.6-3 7.8-7 9-4-1.2-7-4.4-7-9V6l7-3z"></path></svg>`,
    date: `<svg viewBox="0 0 24 24"><rect x="4" y="5" width="16" height="15" rx="2"></rect><path d="M8 3v4M16 3v4M4 10h16"></path></svg>`,
    target: `<svg viewBox="0 0 24 24"><circle cx="12" cy="12" r="8"></circle><circle cx="12" cy="12" r="3"></circle><path d="M12 2v3M12 19v3M2 12h3M19 12h3"></path></svg>`,
    alert: `<svg viewBox="0 0 24 24"><path d="M12 3L2.8 20.5h18.4L12 3z"></path><path d="M12 9v5"></path><circle cx="12" cy="17" r="1"></circle></svg>`,
    location: `<svg viewBox="0 0 24 24"><path d="M12 21s6-5.4 6-11a6 6 0 1 0-12 0c0 5.6 6 11 6 11z"></path><circle cx="12" cy="10" r="2.5"></circle></svg>`,
  };

  return icons[kind] || "";
}

function setStaticIcons() {
  if (statusIcon) statusIcon.innerHTML = getIconSvg("status");
  if (concernIcon) concernIcon.innerHTML = getIconSvg("concern");
  if (dateIcon) dateIcon.innerHTML = getIconSvg("date");
  if (confidenceMetricIcon) confidenceMetricIcon.innerHTML = getIconSvg("target");
  if (anomalyMetricIcon) anomalyMetricIcon.innerHTML = getIconSvg("alert");
  if (locationMetricIcon) locationMetricIcon.innerHTML = getIconSvg("location");
}

function setConfidencePill(value) {
  confidencePill.classList.remove("high", "medium", "low");
  confidencePill.classList.add(deriveConfidenceClass(value));
  confidencePillText.textContent = deriveConfidenceLabel(value);
}

function createSafeLink(url) {
  return url && typeof url === "string" ? url : "#";
}

function renderRescues(rescues) {
  rescuesList.innerHTML = "";

  if (!rescues || rescues.length === 0) {
    rescuesList.innerHTML = `
      <article class="rescue-empty-card">
        <h3>No nearby rescue organisations returned</h3>
        <p>The system did not return rescue organisations for this encounter.</p>
      </article>
    `;
    return;
  }

  rescues.forEach((rescue, index) => {
    const card = document.createElement("article");
    card.className = "rescue-result-card";

    const phoneClean = rescue.phone ? rescue.phone.replace(/\s+/g, "") : "";
    const email = rescue.email || "";

    card.innerHTML = `
      <div class="rescue-rank">${index + 1}</div>

      <div class="rescue-card-main">
        <h3>${rescue.name || "Unnamed rescue organisation"}</h3>

        <div class="rescue-meta">
          <span>📍 ${rescue.location || "Location unavailable"}</span>
          <span>⌁ ${rescue.distance_km ?? "-"} km away</span>
        </div>

        <div class="rescue-contact-chips">
  ${
    rescue.phone
      ? `<span class="contact-chip">
           <span class="icon">📞</span> ${rescue.phone}
         </span>`
      : ""
  }

  ${
    email
      ? `<span class="contact-chip">
           <span class="icon">✉</span> ${email}
         </span>`
      : ""
  }
</div>
      </div>

      <div class="rescue-actions">
        ${
          rescue.phone
            ? `<a class="rescue-action secondary" href="tel:${phoneClean}">☎ Contact</a>`
            : email
              ? `<a class="rescue-action secondary" href="mailto:${email}">✉ Contact</a>`
              : `<button class="rescue-action secondary" disabled>Contact</button>`
        }

        ${
          rescue.website
            ? `<a class="rescue-action ghost" href="${createSafeLink(rescue.website)}" target="_blank" rel="noopener">🌐 Website</a>`
            : `<button class="rescue-action ghost" disabled>🌐 No website</button>`
        }

        <a class="rescue-action primary" href="${createSafeLink(rescue.directions_url)}" target="_blank" rel="noopener">➤ Directions</a>
      </div>
    `;

    rescuesList.appendChild(card);
  });
}

function renderAnalysis(data) {
  const topPrediction = getTopPrediction(data);

  if (!topPrediction) {
    throw new Error("No predictions were returned by the backend.");
  }

  const speciesName = topPrediction.species_name;
  const confidenceValue = Number(topPrediction.confidence || 0);
  const anomalyScoreValue = Number(data.visual_anomaly_score ?? data.anomaly_score ?? 0);

  speciesNameHighlight.textContent = speciesName;
  analysisImage.src = currentImageUrl || "";
  analysisImage.alt = speciesName;

  setConfidencePill(confidenceValue);

  encounterStatus.textContent = deriveEncounterStatus(data);
  potentialConcern.textContent = deriveConcernLabel(data);
  analysisDate.textContent = formatDate();

  confidenceScore.textContent = `${Math.round(confidenceValue * 100)}%`;
  confidenceScoreText.textContent = deriveConfidenceLabel(confidenceValue).replace(" confidence", "");

  anomalyScore.textContent = `${Math.round(anomalyScoreValue * 100)}%`;
  anomalyScoreText.textContent = deriveAnomalyText(anomalyScoreValue);

  locationStatusValue.textContent = formatSpatialStatus(data.spatial_status);
  speciesDescription.innerHTML = getSpeciesDescription(speciesName);
  renderRescues(data.rescues || []);

  sessionStorage.setItem(
    "faunasense_rescues",
    JSON.stringify({
      rescues: data.rescues || [],
      encounter_id: data.encounter_id,
      decision_label: data.decision_label,
      decision_reason: data.decision_reason,
    })
  );

  sessionStorage.setItem(
    "faunasense_last_location",
    JSON.stringify({
      lat: Number(latitudeInput.value),
      lon: Number(longitudeInput.value),
    })
  );

  if (data.show_rescues && data.rescues && data.rescues.length > 0) {
    contactRescuesBtn.disabled = false;
    contactRescuesBtn.classList.remove("hidden");
    contactRescuesBtn.textContent = "Contact Rescues";
  } else {
    contactRescuesBtn.disabled = true;
    contactRescuesBtn.classList.remove("hidden");
    contactRescuesBtn.textContent = "No Rescue Needed";
  }

  if (uploadPanel) uploadPanel.classList.add("hidden");

  errorCard.classList.add("hidden");
  loadingCard.classList.add("hidden");
  rescuePanel.classList.add("hidden");
  analysisPage.classList.remove("hidden");

  analysisPage.scrollIntoView({ behavior: "smooth", block: "start" });
}

fileInput.addEventListener("change", () => {
  const file = fileInput.files[0];

  if (!file) {
    currentImageUrl = "";
    uploadFileText.textContent = "Choose image";
    return;
  }

  if (currentImageUrl) URL.revokeObjectURL(currentImageUrl);

  currentImageUrl = URL.createObjectURL(file);
  uploadFileText.textContent = file.name;
});

form.addEventListener("submit", async (event) => {
  event.preventDefault();

  const selectedFile = fileInput.files[0];
  const submitBtn = form.querySelector(".submit-lowfi-btn");
  const userId = localStorage.getItem("current_user_id");

  if (!userId) {
    window.location.href = "login.html";
    return;
  }

  if (!selectedFile) {
    errorMessage.textContent = "Please choose an image first.";
    errorCard.classList.remove("hidden");
    return;
  }

  if (!latitudeInput.value || !longitudeInput.value) requestLocationSilently();

  errorCard.classList.add("hidden");
  analysisPage.classList.add("hidden");
  rescuePanel.classList.add("hidden");
  loadingCard.classList.remove("hidden");

  submitBtn.disabled = true;
  submitBtn.textContent = "Analysing...";

  try {
    const formData = new FormData(form);
    formData.append("user_id", localStorage.getItem("current_user_id"));

    const response = await fetch(API_URL, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      console.error("Backend error:", await response.text());
      throw new Error("The analysis could not be completed. Please try again.");
    }

    const data = await response.json();
    currentResponse = data;
    renderAnalysis(data);
  } catch (error) {
    console.error("Upload error:", error);
    errorMessage.textContent = error.message || "An unexpected error occurred while processing the image.";
    errorCard.classList.remove("hidden");
  } finally {
    loadingCard.classList.add("hidden");
    submitBtn.disabled = false;
    submitBtn.textContent = "Submit Encounter";
  }
});

contactRescuesBtn.addEventListener("click", () => {
  if (!currentResponse || !currentResponse.rescues || currentResponse.rescues.length === 0) {
    alert("No rescue organisations were returned for this encounter.");
    return;
  }

  sessionStorage.setItem(
    "faunasense_rescues",
    JSON.stringify({
      rescues: currentResponse.rescues,
      encounter_id: currentResponse.encounter_id,
      decision_label: currentResponse.decision_label,
      decision_reason: currentResponse.decision_reason,
    })
  );

  window.location.href = "rescue.html";
});

saveEncounterBtn.addEventListener("click", () => {
  window.location.href = "submitencounter.html";
});

document.addEventListener("DOMContentLoaded", () => {
  setStaticIcons();
  requestLocationSilently();
});