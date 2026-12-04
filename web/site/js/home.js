// ============================================================
// home.js — fills the home page's two movie strips.
//
// Both strips come from the same API call: GET /api/movies
// returns EVERY film, and we split them here based on whether
// the release date has happened yet.
// ============================================================

async function loadHomePage() {
  const movies = await API.get("/api/movies");
  const today = new Date();

  // A film is "released" if its release date is today or earlier.
  const isReleased = (movie) => new Date(movie.release_date) <= today;

  const nowShowing = movies.filter((movie) => isReleased(movie));
  const comingSoon = movies.filter((movie) => !isReleased(movie));

  const nowStrip = document.getElementById("now-showing-strip");
  for (const movie of nowShowing) {
    nowStrip.appendChild(buildMovieCard(movie));
  }

  const soonStrip = document.getElementById("coming-soon-strip");
  for (const movie of comingSoon) {
    soonStrip.appendChild(buildMovieCard(movie));
  }
}

document.addEventListener("DOMContentLoaded", loadHomePage);
