// ============================================================
// shared.js — helpers used by EVERY page.
//
// Loaded before each page's own script, so anything defined
// here (API, formatPrice, buildMovieCard...) can be used
// anywhere on the site.
// ============================================================

// ------------------------------------------------------------
// Talking to the backend.
//
// fetch() is how JavaScript makes an HTTP request. Our nginx
// server forwards anything starting with /api/ to the backend,
// so these paths work without knowing where the backend lives.
// ------------------------------------------------------------
const API = {
  // GET = "please fetch me some data"
  async get(path) {
    const response = await fetch(path);
    if (!response.ok) {
      // response.ok is true for status codes 200–299.
      throw new Error(`GET ${path} failed with status ${response.status}`);
    }
    return response.json();
  },

  // POST = "please create something" (we send data in the body).
  // Returns the raw response so callers can check the status
  // code themselves — a booking cares about 201 vs 409.
  async post(path, body) {
    return fetch(path, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
  },
};

// ------------------------------------------------------------
// Formatters — tiny functions that turn raw data into
// human-friendly text. Raw data in, nice string out.
// ------------------------------------------------------------

// 1150 (pence) → "£11.50". We store money in whole pence and
// only convert to pounds right here, at display time.
function formatPrice(pence) {
  return "£" + (pence / 100).toFixed(2);
}

// 142 (minutes) → "2h 22m"
function formatRuntime(mins) {
  const hours = Math.floor(mins / 60);
  const minutes = mins % 60;
  return `${hours}h ${minutes}m`;
}

// "2026-11-25T20:45:00" → "20:45"
// padStart keeps two digits, so 8:05pm is "20:05", not "20:5".
function formatTime(isoString) {
  const d = new Date(isoString);
  const hours = String(d.getHours()).padStart(2, "0");
  const minutes = String(d.getMinutes()).padStart(2, "0");
  return `${hours}:${minutes}`;
}

// "2026-11-25T20:45:00" → "Wed 25 Nov"
function formatDay(isoString) {
  return new Date(isoString).toLocaleDateString("en-GB", {
    weekday: "short",
    day: "numeric",
    month: "short",
  });
}

// Age rating → the CSS class that colours its badge.
function ratingClass(rating) {
  return "rating rating-" + rating.toLowerCase();
}

// ------------------------------------------------------------
// The movie card component.
//
// One function builds the card used EVERYWHERE a film appears
// (home page strips, Now Showing, Coming Soon). Build it once,
// reuse it everywhere — if the design changes, change it here.
// ------------------------------------------------------------
function buildMovieCard(movie) {
  const card = document.createElement("a");
  card.className = "movie-card";
  card.href = `movie.html?id=${movie.id}`;

  card.appendChild(buildPoster(movie));

  const title = document.createElement("div");
  title.className = "card-title";
  title.textContent = movie.title;
  card.appendChild(title);

  const meta = document.createElement("div");
  meta.className = "card-meta";
  meta.innerHTML = `
    <span class="${ratingClass(movie.age_rating)}">${movie.age_rating}</span>
    <span>${formatRuntime(movie.runtime_mins)}</span>
  `;
  card.appendChild(meta);

  return card;
}

// The poster itself. If the movie has a real poster image we
// show that; until then we render a styled placeholder card
// using the film's brand colour. (This is the "template" to
// replace when real artwork arrives — only this function needs
// to change.)
function buildPoster(movie) {
  const poster = document.createElement("div");
  poster.className = "poster";

  if (movie.poster_url) {
    const img = document.createElement("img");
    img.src = movie.poster_url;
    img.alt = `${movie.title} poster`;
    poster.appendChild(img);
    return poster;
  }

  // Placeholder: a dark-to-colour gradient with the title set
  // large, like a minimalist poster.
  poster.style.background =
    `linear-gradient(160deg, #15171f 0%, ${movie.poster_colour} 130%)`;

  const studio = document.createElement("span");
  studio.className = "poster-studio";
  studio.textContent = "Starlight Pictures";
  poster.appendChild(studio);

  const title = document.createElement("span");
  title.className = "poster-title";
  title.textContent = movie.title;
  poster.appendChild(title);

  return poster;
}

// ------------------------------------------------------------
// The footer, shown on every page.
//
// The address and phone number are NOT written in the HTML —
// they live in the database, and this fetches them via the API.
// One source of truth: update the database row, and every page
// updates.
// ------------------------------------------------------------
async function loadFooter() {
  const footer = document.getElementById("site-footer");
  if (!footer) return; // page without a footer — nothing to do

  const info = await API.get("/api/cinema-info");
  footer.innerHTML = `
    <div class="inner">
      <div>
        <strong>${info.name}</strong><br>
        ${info.address_line1}, ${info.city}, ${info.postcode}
      </div>
      <div>
        ${info.phone}<br>
        <a href="mailto:${info.email}">${info.email}</a>
      </div>
      <div>
        <a href="find-us.html">Find us &amp; opening hours →</a>
      </div>
    </div>
  `;
}

// Run on every page once the HTML has finished loading.
document.addEventListener("DOMContentLoaded", loadFooter);
