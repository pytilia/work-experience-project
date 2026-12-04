// ============================================================
// seats.js — the seat picker.
//
// Two API calls:
//   GET /api/showtimes/42        → film, time, screen layout
//   GET /api/showtimes/42/seats  → which seats are taken
//
// Then we draw a grid of buttons (one per seat), let the user
// toggle seats on and off, and send them to checkout with their
// chosen seats in the URL.
// ============================================================

// The seats the user has picked so far, as strings like "C7".
// A Set is like a list that can't contain duplicates.
const selectedSeats = new Set();

const ROW_LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ";

async function loadSeatPicker() {
  const params = new URLSearchParams(window.location.search);
  const showtimeId = params.get("showtime");

  const showtime = await API.get(`/api/showtimes/${showtimeId}`);
  const seatData = await API.get(`/api/showtimes/${showtimeId}/seats`);

  // ---- page heading -----------------------------------------
  document.getElementById("showing-title").textContent = showtime.movie_title;
  document.getElementById("showing-details").textContent =
    `${formatDay(showtime.starts_at)} · ${formatTime(showtime.starts_at)}` +
    ` · ${showtime.screen_name}`;

  // Taken seats as a Set of "C7"-style strings, for fast lookup.
  const taken = new Set(
    seatData.taken.map((seat) => seat.seat_row + seat.seat_number)
  );

  // ---- draw the seat map ------------------------------------
  const seatMap = document.getElementById("seat-map");
  for (let rowIndex = 0; rowIndex < showtime.seat_rows; rowIndex++) {
    const rowLetter = ROW_LETTERS[rowIndex];

    const row = document.createElement("div");
    row.className = "seat-row";
    row.innerHTML = `<span class="row-label">${rowLetter}</span>`;

    for (let number = 1; number <= showtime.seats_per_row; number++) {
      const seatName = rowLetter + number; // e.g. "C7"
      const seat = document.createElement("button");
      seat.className = "seat";
      seat.textContent = number;

      if (taken.has(seatName)) {
        seat.classList.add("taken"); // booked by someone else
      } else {
        seat.addEventListener("click", () => toggleSeat(seat, seatName));
      }
      row.appendChild(seat);
    }
    seatMap.appendChild(row);
  }

  // ---- the continue button ----------------------------------
  document.getElementById("continue-btn").addEventListener("click", () => {
    // Pass the chosen seats to the checkout page through the
    // URL, e.g. checkout.html?showtime=42&seats=C5,C6,C7
    const seatList = [...selectedSeats].sort().join(",");
    window.location.href =
      `checkout.html?showtime=${showtimeId}&seats=${seatList}`;
  });
}

// Select or unselect one seat, then refresh the summary text.
function toggleSeat(seatButton, seatName) {
  if (selectedSeats.has(seatName)) {
    selectedSeats.delete(seatName);
    seatButton.classList.remove("selected");
  } else {
    selectedSeats.add(seatName);
    seatButton.classList.add("selected");
  }

  const summary = document.getElementById("selection-text");
  const continueBtn = document.getElementById("continue-btn");

  if (selectedSeats.size === 0) {
    summary.textContent = "No seats selected yet.";
    continueBtn.disabled = true;
  } else {
    summary.textContent = `Selected: ${[...selectedSeats].sort().join(", ")}`;
    continueBtn.disabled = false;
  }
}

document.addEventListener("DOMContentLoaded", loadSeatPicker);
