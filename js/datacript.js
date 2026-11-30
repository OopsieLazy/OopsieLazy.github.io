// Shared data helpers (D26), used by the home page (homcript.js), the
// CAD page (projcript.js, sectcript.js), the Code page (codcript.js) and Art (artcript.js). Load this FIRST, before the page script:
// scripts with `defer` run in the order they appear in the HTML.
//
// Plain (non-module) scripts on one page share one global scope, so the page
// scripts can call these functions directly. (ES modules with import/export are
// the modern alternative; we stay with plain scripts, like the rest of the site.)

const PROJECTS_URL = "data/projects.json";

// Fetch a JSON file and turn it into JavaScript (an array, for our data files).
// `async` lets us write `await` instead of chaining .then() calls.
// Takes the URL so every data file shares it: projects.json (CAD) and code.json (Code page, D40)
async function fetchJson(url) {
    // cache: "no-cache" doesn't mean "never save": the browser keeps its copy but asks the server
    // each time whether it changed (a tiny "304 Not Modified" when it hasn't), so the projects
    // and photos are never out of date after a deploy
    const response = await fetch(url, { cache: "no-cache" });
    // fetch() only fails on network errors; a missing file (404) still "succeeds", so check it
    if (!response.ok) {
        throw new Error(`${url} answered ${response.status}`);
    }
    // .json() throws a SyntaxError if the file has a typo (missing comma, trailing comma, comment)
    return response.json();
}

// The CAD page asks twice (the carousel and the entries). Keeping the first PROMISE means
// both get the same answer from one download. This is called memoizing: remember a result
// instead of working it out again. ??= only assigns when the left side is still empty
let projectsPromise = null;
function loadProjects() {
    projectsPromise ??= fetchJson(PROJECTS_URL);
    return projectsPromise;
}

// Small helper: make an element with a class and children.
// append() turns plain strings into TEXT nodes, so it's as safe as textContent (D7):
// a "<" in a project name shows as text and can never run as code. Never innerHTML
function make(tag, className, ...children) {
    const element = document.createElement(tag);
    if (className) element.className = className;
    element.append(...children);
    return element;
}

// Where a project's write-up lives: its entry on the CAD page (task 2.5).
// encodeURIComponent turns anything odd in an id (spaces, "#", "?") into safe URL text
function projectHref(project) {
    return project.id ? `projects.html#${encodeURIComponent(project.id)}` : "projects.html";
}

// Joins short facts with an EN SPACE (U+2002, a space about twice as wide as a normal one), never a
// bullet: owner, 2026-11-26, "just simple spaces". The wider gap still shows where one fact ends
// ("CAD  2025"). Anything still written with a middle dot is split there first, so no dot reaches the page
const GAP = "\u2002";
function joinMeta(parts) {
    return parts.filter(Boolean).flatMap((part) => String(part).split(/\s*\u00B7\s*/)).join(GAP);
}

/* ---------- Drag a project out (R2, D32) ----------
   The whole box drags as one piece and drops a real file on the desktop (Chrome and Edge),
   the same "DownloadURL" trick as the contact card (contcript.js, PLAN "Drag it out").
   Until a project has a kit (R2c), it drops its cover image */

// The file's type, from its extension. The drop needs it to name the file correctly
const DRAG_TYPES = {
    png: "image/png", jpg: "image/jpeg", jpeg: "image/jpeg", webp: "image/webp",
    svg: "image/svg+xml", pdf: "application/pdf", zip: "application/zip"
};

function dragOutProject(element, project) {
    const file = project.kit || project.image;
    if (!file) return;
    const url = new URL(file, location.href);   // DownloadURL needs a full address, not a relative path
    const fileName = url.pathname.split("/").pop();
    const type = DRAG_TYPES[fileName.split(".").pop().toLowerCase()] || "application/octet-stream";

    element.draggable = true;
    // Images and links drag THEMSELVES by default (the picture alone, or a shortcut to the page).
    // Switched off, a drag that starts on them goes to the nearest draggable ancestor: the whole box.
    // A click on the link still works; only dragging changes
    element.querySelectorAll("img, a").forEach((child) => {
        if (child !== element) child.draggable = false;
    });
    element.title = `Drag to your desktop to save ${fileName}`;

    element.addEventListener("dragstart", (event) => {
        event.dataTransfer.setData("DownloadURL", `${type}:${fileName}:${url.href}`);
        event.dataTransfer.setData("text/uri-list", url.href);  // other browsers: dropping on a tab opens the file
        event.dataTransfer.setData("text/plain", url.href);
    });
}

// "1" -> "01", so numbers line up like a printed set (card 01/03, section 01)
const twoDigits = (n) => String(n).padStart(2, "0");

// alt defaults to "" (decorative): use that when a link or heading next to the image
// already names the project, so a screen reader doesn't read the name twice
function makeImage(src, alt = "") {
    const image = document.createElement("img");
    image.src = src;
    image.alt = alt;
    return image;
}

/* ---------- Smaller copies (1.75): srcset ----------
   tools/art.py writes copies of each photo (harbour-2025-400.jpg, -600, -800…) and lists their widths in
   art.json as "widths". srcset hands the browser the whole list, "file width-in-pixels" each, and `sizes`
   says how wide the picture will be on the page. The browser multiplies that by the screen's sharpness
   (2 on most phones and laptops, 3 on some phones) and downloads the FIRST copy wide enough. So it never
   picks one smaller than the screen can show: no blur, just no wasted download. `src` stays the full
   photo, for the rare browser without srcset */
const copyOf = (src, width) => src.replace(/(\.\w+)$/, `-${width}$1`);   // same name rule as art.py copy_path

function setSrcset(image, piece, sizes) {
    const widths = Array.isArray(piece.widths) ? piece.widths.filter(Number.isInteger) : [];
    if (!widths.length || !piece.w) return;                               // no copies yet: the full photo it is
    image.srcset = [...widths.map((width) => `${copyOf(piece.src, width)} ${width}w`), `${piece.src} ${piece.w}w`].join(", ");
    image.sizes = sizes;
}

/* ---------- Masonry (owner, 2026-11-22: "cleanly laid out chaotically", like brittanybravo.com; D49) ----------
   Shared by the Art walls (artcript.js) and Home's mosaic (homcript.js) since O4.
   Each tile spans as many tiny grid rows (--masonry-row in the page's CSS) as it is tall, so the grid
   packs it into its column's first free spot. A ResizeObserver re-measures whenever a photo's box
   changes size (window resized, 3 columns became 2, a caption wrapped), and its callback runs before
   the browser paints, so the layout never shows unpacked. A span doesn't depend on WHERE a photo is,
   so Art's dragging and Shuffle need nothing extra. grid-row-end is set through the CSSOM (element.style),
   which a strict CSP allows, unlike a style="" attribute written into the HTML */
const masonry = new ResizeObserver((entries) => {
    for (const { target: li, borderBoxSize } of entries) {
        const row = parseFloat(getComputedStyle(li.parentElement).getPropertyValue("--masonry-row")) || 4;
        const height = borderBoxSize?.[0]?.blockSize ?? li.getBoundingClientRect().height;
        li.style.gridRowEnd = `span ${Math.ceil(height / row)}`;
    }
});

function enableMasonry(wall) {
    wall.classList.add("is-masonry");      // CSS switches to the tiny rows (and each tile's gap below it)
    // The first spans are set HERE, not left to the observer (1.75, 2026-11-30): its first report came one
    // frame late, so the browser drew every tile stacked at the top, then jumped them into place. Lighthouse
    // counted that jump as a 0.77 layout shift on Home (anything over 0.25 is "poor").
    // All the reads first, then all the writes: reading a height after a write forces the browser to
    // lay the page out again, once per tile; this way it lays it out once
    const row = parseFloat(getComputedStyle(wall).getPropertyValue("--masonry-row")) || 4;
    const tiles = [...wall.children];
    const heights = tiles.map((li) => li.getBoundingClientRect().height);
    tiles.forEach((li, i) => {
        li.style.gridRowEnd = `span ${Math.ceil(heights[i] / row)}`;
        masonry.observe(li);               // and from now on, re-measured whenever its size changes
    });
}
