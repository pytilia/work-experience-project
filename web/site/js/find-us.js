// ============================================================
// find-us.js — fills the Find Us page.
//
// GET /api/cinema-info returns the address, contact details and
// the full week of opening hours in one response.
// ============================================================

async function loadFindUs() {
  const info = await API.get("/api/cinema-info");

  document.getElementById("address").innerHTML =
    `${info.name}<br>${info.address_line1}<br>${info.city}<br>${info.postcode}`;

  document.getElementById("contact").innerHTML =
    `${info.phone}<br><a href="mailto:${info.email}">${info.email}</a>`;

  // One table row per day of the week.
  const table = document.getElementById("hours-table");
  for (const day of info.opening_hours) {
    const row = document.createElement("tr");
    row.innerHTML = `<td>${day.day_name}</td><td>${day.opens} – ${day.closes}</td>`;
    table.appendChild(row);
  }
}

document.addEventListener("DOMContentLoaded", loadFindUs);
