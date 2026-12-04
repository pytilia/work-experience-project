// ============================================================
// checkout.js — the booking form.
//
// 1. Read the showtime id and chosen seats from the URL.
// 2. Fetch the showtime details and ticket prices from the API.
// 3. Keep a running total as the user picks ticket quantities.
// 4. On "Confirm booking", POST everything to /api/bookings and
//    show the confirmation screen (or an error message).
// ============================================================

// Filled in by loadCheckout(), used by submitBooking().
let showtimeId = null;
let chosenSeats = [];   // e.g. ["C5", "C6"]
let ticketTypes = [];   // from the API: [{id, name, price_pence}, ...]

async function loadCheckout() {
  const params = new URLSearchParams(window.location.search);
  showtimeId = params.get("showtime");
  chosenSeats = params.get("seats").split(",");

  const showtime = await API.get(`/api/showtimes/${showtimeId}`);
  ticketTypes = await API.get("/api/ticket-types");

  // ---- summary line -----------------------------------------
  document.getElementById("booking-summary").textContent =
    `${showtime.movie_title} · ${formatDay(showtime.starts_at)} at ` +
    `${formatTime(showtime.starts_at)} · ${showtime.screen_name} · ` +
    `Seats: ${chosenSeats.join(", ")}`;

  // ---- one quantity row per ticket type ---------------------
  const rows = document.getElementById("ticket-rows");
  for (const type of ticketTypes) {
    const row = document.createElement("div");
    row.className = "ticket-row";
    row.innerHTML = `
      <span>${type.name} <span class="muted">${formatPrice(type.price_pence)}</span></span>
      <input type="number" min="0" max="20" value="0"
             data-ticket-type-id="${type.id}"
             data-price-pence="${type.price_pence}">
    `;
    rows.appendChild(row);
  }

  // Recalculate the total whenever any quantity changes.
  rows.addEventListener("input", updateTotal);

  document.getElementById("book-btn").addEventListener("click", submitBooking);
}

// Add up quantity × price across every ticket row.
// This total is just for DISPLAY — the backend recalculates the
// real total itself, because prices from a browser can't be
// trusted (anyone can edit a webpage locally).
function updateTotal() {
  let totalPence = 0;
  for (const input of document.querySelectorAll("#ticket-rows input")) {
    totalPence += Number(input.value) * Number(input.dataset.pricePence);
  }
  document.getElementById("total").textContent = formatPrice(totalPence);
}

async function submitBooking() {
  const errorBox = document.getElementById("error-box");
  errorBox.style.display = "none";

  // ---- gather the form --------------------------------------
  const name = document.getElementById("customer-name").value.trim();
  const email = document.getElementById("customer-email").value.trim();

  const tickets = [];
  for (const input of document.querySelectorAll("#ticket-rows input")) {
    const quantity = Number(input.value);
    if (quantity > 0) {
      tickets.push({
        ticket_type_id: Number(input.dataset.ticketTypeId),
        quantity: quantity,
      });
    }
  }

  // ---- quick checks before bothering the server -------------
  const totalTickets = tickets.reduce((sum, t) => sum + t.quantity, 0);
  if (!name || !email) {
    return showError("Please fill in your name and email.");
  }
  if (totalTickets !== chosenSeats.length) {
    return showError(
      `You have ${chosenSeats.length} seat(s) but ${totalTickets} ` +
      `ticket(s) — they need to match.`
    );
  }

  // ---- send it to the API -----------------------------------
  // Seats go over as {row: "C", number: 5} — split each "C5"
  // string into its letter and number.
  const response = await API.post("/api/bookings", {
    showtime_id: Number(showtimeId),
    customer_name: name,
    customer_email: email,
    seats: chosenSeats.map((seat) => ({
      row: seat[0],
      number: Number(seat.slice(1)),
    })),
    tickets: tickets,
  });

  // 201 Created = success. Anything else: show the API's
  // explanation of what went wrong.
  if (response.status === 201) {
    const booking = await response.json();
    showConfirmation(booking);
  } else {
    const error = await response.json();
    showError(error.detail);
  }
}

function showError(message) {
  const errorBox = document.getElementById("error-box");
  errorBox.textContent = message;
  errorBox.style.display = "block";
}

// Swap the form for the confirmation panel.
function showConfirmation(booking) {
  document.getElementById("checkout-form").style.display = "none";
  document.getElementById("confirmation").style.display = "block";
  document.getElementById("confirmation-ref").textContent = booking.reference;
  document.getElementById("confirmation-details").textContent =
    `Seats ${chosenSeats.join(", ")} · Total paid: ${formatPrice(booking.total_pence)}`;
}

document.addEventListener("DOMContentLoaded", loadCheckout);
