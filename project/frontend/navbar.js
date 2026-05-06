function getCurrentPage() {
  return window.location.pathname.split("/").pop().toLowerCase();
}

function isActive(pageName, currentPage) {
  return pageName === currentPage ? " active" : "";
}

document.addEventListener("DOMContentLoaded", () => {
  const siteHeader = document.getElementById("site-header");

  if (!siteHeader) {
    return;
  }

  const currentPage = getCurrentPage();

  siteHeader.innerHTML = `
    <header class="top-header">
      <div class="brand-wrap">
        <a href="submitencounter.html" class="brand-link" aria-label="FaunaSense home">
          <img src="FaunaSense1.png" alt="FaunaSense logo" class="brand-logo-img" />
        </a>
      </div>

      <nav class="main-nav">
        <a href="dashboard.html" class="nav-item${isActive("dashboard.html", currentPage)}">Dashboard</a>
        <a href="map.html" class="nav-item${isActive("map.html", currentPage)}">Map</a>
        <a href="rescue.html" class="nav-item${isActive("rescue.html", currentPage)}">Rescue</a>
        <a href="profile.html" class="nav-item${isActive("profile.html", currentPage)}">Profile</a>
      </nav>
    </header>
  `;
});