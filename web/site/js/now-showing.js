// ============================================================
// now-showing.js — fills the Now Showing page.
//
// GET /api/movies returns the ENTIRE catalogue, including films
// that haven't come out yet — so we keep only the ones whose
// release date has already passed.
// ============================================================

async function loadNowShowing() {
  const movies = await API.get("/api/movies");
  const today = new Date();

  const nowShowing = movies.filter(
    (movie) => new Date(movie.release_date) <= today
  );

  const grid = document.getElementById("movie-grid");
  for (const movie of nowShowing) {
    grid.appendChild(buildMovieCard(movie));
  }
}

document.addEventListener("DOMContentLoaded", loadNowShowing);
