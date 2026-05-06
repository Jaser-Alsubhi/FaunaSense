const MAP_API_BASE_URL = "http://127.0.0.1:8000/map/encounters";

const DEFAULT_MAP_CENTER = [54.9783, -1.6178];
const DEFAULT_MAP_ZOOM = 11;
const DEFAULT_RADIUS_KM = 25;

const mapEmptyState = document.getElementById("map-empty-state");

const totalEncounters = document.getElementById("total-encounters");
const normalEncounters = document.getElementById("normal-encounters");
const displacementEncounters = document.getElementById("displacement-encounters");
const concernEncounters = document.getElementById("concern-encounters");
const radiusLabel = document.getElementById("radius-label");

let currentMarkers = [];

function getSavedEncounterLocation() {
  const savedLocation = sessionStorage.getItem("faunasense_last_location");

  if (!savedLocation) {
    return DEFAULT_MAP_CENTER;
  }

  try {
    const parsedLocation = JSON.parse(savedLocation);
    const lat = Number(parsedLocation.lat);
    const lon = Number(parsedLocation.lon);

    if (Number.isFinite(lat) && Number.isFinite(lon)) {
      return [lat, lon];
    }

    return DEFAULT_MAP_CENTER;
  } catch {
    return DEFAULT_MAP_CENTER;
  }
}

const initialMapCenter = getSavedEncounterLocation();

const encounterMap = L.map("encounter-map", {
  zoomControl: true,
  scrollWheelZoom: true,
}).setView(initialMapCenter, DEFAULT_MAP_ZOOM);

L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(encounterMap);

function buildMapApiUrl() {
  return `${MAP_API_BASE_URL}?lat=${initialMapCenter[0]}&lon=${initialMapCenter[1]}&radius_km=${DEFAULT_RADIUS_KM}`;
}

function normaliseStatus(status) {
  return (status || "unknown").toLowerCase().trim();
}

function getStatusGroup(status) {
  const statusText = normaliseStatus(status);

  if (
    statusText === "high_risk" ||
    statusText === "potential concern" ||
    statusText === "potential_welfare_concern"
  ) {
    return "concern";
  }

  if (
    statusText === "potential_displacement" ||
    statusText === "possible displacement" ||
    statusText === "uncertain"
  ) {
    return "displacement";
  }

  if (
    statusText === "low_risk" ||
    statusText === "normal" ||
    statusText === "typical" ||
    statusText === "no clear concern detected"
  ) {
    return "normal";
  }

  return "unknown";
}

function shouldShowRescue(status) {
  const group = getStatusGroup(status);
  return group === "displacement" || group === "concern";
}

function getMarkerColour(status) {
  const group = getStatusGroup(status);

  if (group === "concern") return "#c9473a";
  if (group === "displacement") return "#d89b00";
  if (group === "normal") return "#2f6a36";

  return "#7a7f78";
}

function formatStatus(status) {
  if (!status) return "Unknown";

  return status
    .replace(/_/g, " ")
    .split(" ")
    .filter(Boolean)
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(" ");
}

function formatConfidence(confidence) {
  if (confidence === null || confidence === undefined) return "Unavailable";
  return `${Math.round(Number(confidence) * 100)}%`;
}

function formatDate(value) {
  if (!value) return "Unavailable";

  return new Date(value).toLocaleDateString("en-GB", {
    day: "numeric",
    month: "long",
    year: "numeric",
  });
}

function updateStats(encounters) {
  const stats = {
    total: encounters.length,
    normal: 0,
    displacement: 0,
    concern: 0,
  };

  encounters.forEach((encounter) => {
    const group = getStatusGroup(encounter.status);

    if (group === "normal") stats.normal += 1;
    if (group === "displacement") stats.displacement += 1;
    if (group === "concern") stats.concern += 1;
  });

  totalEncounters.textContent = stats.total;
  normalEncounters.textContent = stats.normal;
  displacementEncounters.textContent = stats.displacement;
  concernEncounters.textContent = stats.concern;

  if (radiusLabel) {
    radiusLabel.textContent = `Showing encounters within ${DEFAULT_RADIUS_KM} km of the submitted encounter location.`;
  }
}

function clearMarkers() {
  currentMarkers.forEach((marker) => encounterMap.removeLayer(marker));
  currentMarkers = [];
}

function createEncounterMarker(encounter) {
  const latitude = Number(encounter.latitude ?? encounter.lat);
  const longitude = Number(encounter.longitude ?? encounter.lon);

  if (!Number.isFinite(latitude) || !Number.isFinite(longitude)) {
    return null;
  }

  const markerColour = getMarkerColour(encounter.status);
  const showRescueButton = shouldShowRescue(encounter.status);

  const marker = L.circleMarker([latitude, longitude], {
    radius: 10,
    color: "#ffffff",
    fillColor: markerColour,
    fillOpacity: 0.95,
    weight: 3,
  });

  marker.bindPopup(`
    <div class="map-popup">
      <div class="map-popup-badge" style="background:${markerColour};"></div>

      <h3>Encounter Details</h3>
      <p><strong>Species:</strong> ${encounter.species || "Unknown species"}</p>
      <p><strong>Confidence:</strong> ${formatConfidence(encounter.confidence)}</p>
      <p><strong>Status:</strong> ${formatStatus(encounter.status)}</p>
      <p><strong>Distance:</strong> ${encounter.distance_km ?? "-"} km</p>
      <p><strong>Observation:</strong> ${formatDate(encounter.created_at)}</p>

      ${
        showRescueButton
          ? `<button class="map-rescue-btn" onclick="goToRescue(${latitude}, ${longitude}, ${encounter.id})">
               Contact Rescues
             </button>`
          : ""
      }
    </div>
  `);

  return marker;
}

async function loadEncounters() {
  try {
    const response = await fetch(buildMapApiUrl());

    if (!response.ok) {
      throw new Error("Could not load map encounters.");
    }

    const encounters = await response.json();

    clearMarkers();

    if (!Array.isArray(encounters) || encounters.length === 0) {
      mapEmptyState.classList.remove("hidden");
      updateStats([]);
      return;
    }

    mapEmptyState.classList.add("hidden");
    updateStats(encounters);

    encounters.forEach((encounter) => {
      const marker = createEncounterMarker(encounter);

      if (marker) {
        marker.addTo(encounterMap);
        currentMarkers.push(marker);
      }
    });

    if (currentMarkers.length > 0) {
      const markerGroup = L.featureGroup(currentMarkers);
      encounterMap.fitBounds(markerGroup.getBounds(), {
        padding: [50, 50],
        maxZoom: 13,
      });
    }
  } catch (error) {
    console.error("Map loading error:", error);
    mapEmptyState.classList.remove("hidden");
    updateStats([]);
  }
}

window.goToRescue = function (lat, lon, encounterId) {
  sessionStorage.setItem(
    "faunasense_rescue_context",
    JSON.stringify({
      latitude: lat,
      longitude: lon,
      encounter_id: encounterId,
    })
  );

  window.location.href = "rescue.html";
};

document.addEventListener("DOMContentLoaded", loadEncounters);