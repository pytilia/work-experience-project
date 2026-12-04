// ============================================================
// snacks.js — fills the kiosk menu page.
//
// One API call gets the whole menu; we group the items by their
// category so each gets its own heading.
// ============================================================

async function loadSnacks() {
  const snacks = await API.get("/api/snacks");

  // Group into { "Popcorn": [...], "Drinks": [...], ... }
  const byCategory = {};
  for (const snack of snacks) {
    if (!byCategory[snack.category]) byCategory[snack.category] = [];
    byCategory[snack.category].push(snack);
  }

  const menu = document.getElementById("menu");
  for (const [category, items] of Object.entries(byCategory)) {
    const section = document.createElement("section");
    section.className = "snack-category";
    section.innerHTML = `<h2>${category}</h2>`;

    for (const item of items) {
      const row = document.createElement("div");
      row.className = "snack-item";
      row.innerHTML = `
        <span><strong>${item.name}</strong>
          <span class="muted"> — ${item.description}</span></span>
        <span class="price">${formatPrice(item.price_pence)}</span>
      `;
      section.appendChild(row);
    }
    menu.appendChild(section);
  }
}

document.addEventListener("DOMContentLoaded", loadSnacks);
