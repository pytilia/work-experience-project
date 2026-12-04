# ★ Starlight Cinemas — Website (frontend)

This folder is the **website** for Starlight Cinemas: the HTML, CSS
and JavaScript that runs in the browser. It gets all of its data by
calling the API next door in [`api/`](../api/README.md) — nothing is
hard-coded here except the page layouts themselves.

**To run the site**, follow the setup guide in the
[main README](../README.md) — one `docker compose up` from the
repo's top folder starts the website, the API and the
database together. The site appears at http://localhost:8080, and
any file you edit here shows up with a simple browser refresh.

## Where things live

| Path | What it is |
|---|---|
| `site/*.html` | One file per page (home, seat picker, checkout...) |
| `site/css/styles.css` | The one stylesheet for the whole site |
| `site/js/shared.js` | Helpers every page uses: API calls, price/time formatting, the movie card |
| `site/js/<page>.js` | Each page's own logic, named after its page |
| `nginx.conf` | Serves the site and forwards `/api/...` to the backend |

## How a page works here

Every page follows the same pattern:

1. The `.html` file is the skeleton — headings, empty containers.
2. Its `.js` file runs when the page loads, calls the API with
   `fetch()`, and fills the containers in.
3. `styles.css` makes it look like a cinema, not a spreadsheet.

So if a page is showing the wrong *data*, the answer is usually in
its `.js` file (or further down the stack); if it *looks* wrong,
start in `styles.css`.
