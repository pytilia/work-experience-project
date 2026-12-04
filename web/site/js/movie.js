// ============================================================
// movie.js — fills the movie detail page.
//
// Makes two API calls:
//   GET /api/movies/3            → the film's details
//   GET /api/movies/3/showtimes  → its upcoming showtimes
// ============================================================

async function loadMoviePage() {
  // The film's id comes from the URL: movie.html?id=3
  const params = new URLSearchParams(window.location.search);
  const movieId = params.get("id");

  const movie = await API.get(`/api/movies/${movieId}`);
  const showtimes = await API.get(`/api/movies/${movieId}/showtimes`);

  // ---- the film itself --------------------------------------
  document.title = `${movie.title} — Starlight Cinemas`;
  document.getElementById("poster-slot").appendChild(buildPoster(movie));
  document.getElementById("movie-title").textContent = movie.title;
  document.getElementById("movie-synopsis").textContent = movie.synopsis;
  document.getElementById("movie-meta").innerHTML = `
    <span class="${ratingClass(movie.age_rating)}">${movie.age_rating}</span>
    <span>${formatRuntime(movie.runtime_mins)}</span>
  `;

  // ---- the showtimes, grouped by day ------------------------
  const container = document.getElementById("showtimes");

  if (showtimes.length === 0) {
    // Coming-soon films have no showtimes yet.
    container.innerHTML = `<p class="muted">No showtimes yet —
      this film isn't out until ${formatDay(movie.release_date)}.</p>`;
    return;
  }

  // Group into { "Wed 25 Nov": [showtime, showtime...], ... }
  const byDay = {};
  for (const showtime of showtimes) {
    const day = formatDay(showtime.starts_at);
    if (!byDay[day]) byDay[day] = [];
    byDay[day].push(showtime);
  }

  for (const [day, dayShowtimes] of Object.entries(byDay)) {
    const section = document.createElement("div");
    section.className = "showtime-day";
    section.innerHTML = `<h3>${day}</h3>`;

    const buttons = document.createElement("div");
    buttons.className = "showtime-buttons";
    for (const showtime of dayShowtimes) {
      // Each button sends the user to the seat picker for
      // that specific showing.
      const btn = document.createElement("a");
      btn.className = "showtime-btn";
      btn.href = `seats.html?showtime=${showtime.id}`;
      btn.innerHTML = `${formatTime(showtime.starts_at)}
        <span class="screen">${showtime.screen_name}</span>`;
      buttons.appendChild(btn);
    }
    section.appendChild(buttons);
    container.appendChild(section);
  }
}

document.addEventListener("DOMContentLoaded", loadMoviePage);
