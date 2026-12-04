// ============================================================
// coming-soon.js — fills the Coming Soon page.
//
// The opposite filter to now-showing.js: we keep only films
// whose release date is still in the FUTURE.
// ============================================================

async function loadComingSoon() {
  const movies = await API.get("/api/movies");
  const today = new Date();

  const comingSoon = movies.filter(
    (movie) => new Date(movie.release_date) > today
  );

  // Soonest release first — the next film out leads the page.
  comingSoon.sort(
    (a, b) => new Date(a.release_date) - new Date(b.release_date)
  );

  const grid = document.getElementById("movie-grid");
  for (const movie of comingSoon) {
    grid.appendChild(buildMovieCard(movie));
  }
}

document.addEventListener("DOMContentLoaded", loadComingSoon);
