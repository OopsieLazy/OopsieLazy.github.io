# MyWeb: Personal Portfolio

A portfolio for CAD, code, art, and film work. It is planned around a pixel-art Renaissance museum you can walk through.
Plain HTML, CSS, and JavaScript, with no framework and no build step.

## Run it locally

From the project folder:

```
python -m http.server 8000
```

Then open http://localhost:8000/.
Use a local server rather than double-clicking the file: the pages load their projects and photos from `data/*.json`, and browsers only allow that over `http://`.

## How to change things

Everything below works by hand: a text editor, Python, Git and a browser. No AI needed.

Looking after the site (routine care, fixing something that broke, undoing a mistake) is in [MAINTENANCE.md](MAINTENANCE.md).

| I want to… | Section |
|---|---|
| Add or change a CAD project, its numbers or pictures | [Add a project](#add-a-project) |
| Add a code project | [Add a code project](#add-a-code-project) |
| Add photos or sketchbook pages | [Add art](#add-art) |
| Change any words on a page, a menu link or a page's description | [Change page text](#change-page-text) |
| Add a whole new page | [Change page text](#change-page-text), last point |
| Swap the About photos | [Add About photos](#add-about-photos) |
| Reorder Home | [Home order](#home-order) |
| Replace the résumé | [Replace the résumé](#replace-the-résumé) |
| Change a colour, font or spacing | [Change colours, fonts and spacing](#change-colours-fonts-and-spacing) |
| Make sure a CSS or JS change reaches visitors | [After changing a CSS or JS file](#after-changing-a-css-or-js-file) |
| Update MakerWorld numbers | [Update MakerWorld numbers](#update-makerworld-numbers) |
| Check everything before a PR | [Check before you push](#check-before-you-push) |
| Branch, commit, PR, merge | [The git routine](#the-git-routine) |

## Project layout

| File | Purpose |
|---|---|
| `css/styles.css` | Shared header, footer, design tokens and base styles |
| `css/cardyles.css` | The Blueprint trading card (About's profile card, Home's featured cards drawer). Wrap each card in a `.card-holder` or another container |
| `art.html` + `css/artyles.css` + `js/artcript.js` | Browse Art as a masonry grid (D49): bare, uncropped photos in three packed columns with a caption under each (R4e), photography split into areas (`"area"` in the JSON), built from `data/art.json`; visitors drag photos (or Alt + arrow keys) to reorder, Shuffle and Reset |
| `tools/art.py` | Run on your computer, not the site: lists the photos in `assets/images/art/` in `data/art.json` and strips their location data (see Add art) |
| `code.html` + `css/codyles.css` + `js/workcript.js` + `js/codcript.js` | Code Portfolio: a full-screen pixel-art workshop where every object holds a shelf of projects (click one and a parchment scroll unrolls with them), and a sortable table of every project below, all built from `data/code.json` (add one entry to add a project; its `"shelf"` picks the object, `"featured": true` with `"status": "live"` makes it the opening project, `"handWritten": true` stamps it, `"source": null` marks a private repo). `code.html?sky=dawn` / `day` / `dusk` / `night` previews the window at any hour; The room waits for its art and fades in once; if the art fails to load, the page shows the project table instead. Pack sprites: download the packs listed in `assets-src/workshop/README.md`, then `python tools/workshop.py` |
| `contact.html` + `css/contyles.css` + `js/contcript.js` | Contact & Résumé as a drawing title block: email with a Copy button, résumé PDF download |
| `aboutme.html` + `css/aboutyles.css` | About page: title, hero photo, short headed sections, a row of photos, a quote and At a glance (the `<!-- CONTENT -->` slots) |
| `index.html` + `css/homyles.css` + `js/homcript.js` | Home page: a masonry mosaic of CAD projects and photos, mixed; titles fade in on hover or focus. "Featured cards" slides the Blueprint card stack open above the mosaic (Home's `<main>` is wider: 80rem) |
| `data/projects.json` | Every project, written once. The home catalog and the CAD page entries are built from it |
| `js/datacript.js` | Shared helpers that load the JSON and build elements safely (home and CAD page) |
| `projects.html` + `css/projyles.css` + `js/projcript.js` + `js/sectcript.js` | CAD portfolio: the 3D carousel and side popup, then one entry per project (`projects.html#<id>`) |
| `assets/images/` | All images |
| `tools/render.py` | Centres a CAD render on its square and writes the `-small` copy (see Add a project) |
| `tools/check-data.py` | Checks `data/*.json`: valid JSON, every picture path exists, no repeated ids (see Check before you push) |
| `.github/workflows/` | The checks GitHub runs on every PR: the HTML validator and the site checks (links, accessibility, Lighthouse) |
| `PLAN.md` | Roadmap, task breakdown, architecture decisions |
| `TODO.md` | One-screen action list, rebuilt from PLAN.md by the `todo-list` skill (`.claude/skills/`) |
| `REFERENCES.md` | Design reference notes (dazprojects, SPELUNKR): what we take and what we don't |
| `CLAUDE.md` | Instructions for the AI assistant |

## Add a project

**What to gather first**, one folder per project (`assets/images/<id>/`):

- 1 to 4 renders, square, 1600 x 1600 PNG (Fusion: File, Capture Image), the first one is the cover
- 1 or 2 photos of the printed part in use, square JPEG (run `python tools/art.py --clean assets/images/<id>` to strip location data)
- the facts, true ones only: how many versions, how many parts, print time in hours
- the MakerWorld address, if it's published there
- optional: two or three short paragraphs on what it does and what went wrong on the way (the write-up)

There's no database to set up: `data/projects.json` is the database, a plain text file the pages read. GitHub Pages only serves files, so a real database would need a server somewhere else; one JSON file is enough for dozens of projects.

Add one object to `data/projects.json`: Home builds its tile, and the CAD page builds its row in the list, its sheet in the carousel and its project block:

- `id`: lowercase-kebab-case, unique. It's the link anchor, `projects.html#bridge-guitar`; a bad or clashing id still shows the entry but gets no link (the console says why)
- `name`, `image` (path in `assets/images/`), `alt`, `type` (e.g. `"Part, 3D print"`), `year`
- `featured`: `true` puts it in Home's "Featured cards" drawer (up to 3)
- Optional: `tool` (`F360`, `SW`, `OS`; the names are in `TOOL_NAMES` in `js/sectcript.js`), `description` (the one line under the name), `flavor`, `stats` (`iterations` shown as Versions, `parts`, `printHours`, `filament` like `"PETG, 85 g"`, `difficulty` 1 to 5). Leave out anything that isn't true: a missing value is simply not shown, on the CAD page and on the Home cards alike, and it appears by itself once you add it.
- Optional: `makerworld`, the model's page, e.g. `"https://makerworld.com/en/models/123456"`. It becomes the MakerWorld button; anything not starting with `https://makerworld.com/` is ignored on purpose.
- Optional: `makerworldStats`, its numbers from that page: `{ "downloads": 61, "prints": 31, "checked": "2026-11" }`. They show in the facts as "MakerWorld 61 downloads, 31 prints (Nov 2026)". MakerWorld has no public API, so the site can't fetch them itself: see "Update MakerWorld numbers" below.
- Optional: `result`, one line of proof: `"First place, school design fair"`.
- Optional: `writeup`, the longer story on the CAD page, as a list of paragraphs: `"writeup": ["First paragraph.", "Second paragraph."]`
- Optional: `images`, the pictures in the CAD page's gallery (D33). Each one is `{ "src", "alt", "kind", "caption" }`, where `kind` is `"cad"`, `"photo"` or `"drawing"` (it sets the tag in the corner). A drawing can add `"pdf": "assets/docs/<file>.pdf"` for an "Open the drawing (PDF)" link under it (only PDFs in `assets/docs/` become links). Export each drawing sheet twice from Fusion: the PDF, and a PNG for the page at the sheet's own shape (ANSI B landscape: 2550 x 1650 px). Drawings are shown whole, never cropped to the square.
  **Every drawing uses one standard** (D61): in Fusion's new-drawing dialog, Standard **ASME**, Units **mm**, Sheet Size **B (17 in x 11 in)**, landscape. The CAD page says so once, above the first project (the `drawing-note` line in `projects.html`); it appears by itself once any project has a drawing. The first one shows first; thumbnails appear once there are two or more. `image` stays the single cover used on Home and the cards. New photos go in a folder per project: `assets/images/<id>/`.
- **Renders: run `python tools/render.py assets/images/<id>/<render>.png` after every export.** It centres the part on a square at the same size as every other project (its longer side 80% of the square), keeps the background colour, never enlarges, and writes `<render>-small.png` (512 px). Put both in the project: `"image"` the render, `"thumb"` the small copy (the carousel, the list and Home's tiles use it: a big picture shrunk while it spins looks jagged). Each picture in `"images"` names its small copy too (`"thumb"`, for the gallery's little buttons); render.py prints both lines. Background: one grey for every render, **RGB 178, 178, 178** (Fusion: Render, Scene Settings, Background, Solid color), so black, white and coloured parts all show in Day and Night alike; white is for drawings.
- **Framing it in Fusion** (the script centres it, but it can't add detail or bring back a cut-off edge):
  1. Render workspace, Scene Settings: background Solid color RGB 178; pick the light that gives the part its best shadow (it can differ per part).
  2. Orbit to the angle you want, press **F6** (Fit: the whole part, centred), then scroll in until the part fills most of the window's **height**. The picture is square and the window is wide, so the sides are what get trimmed: keep the part in the middle of the window.
  3. To reuse an angle later: Browser, Named Views, right-click, New Named View.
  4. Render at **1600 x 1600**, then run `tools/render.py`. A `WARNING` line means redo it: "runs off the edge" (part of it was outside the frame) or "only N px across" (zoom in more next time).
- **Photos of the printed part:** the render stays the cover (`image`), so Home, the carousel and the list keep one look. Put the photo **first in `images`**, so the project's own block opens on the real thing, with the render as the second picture. Square JPEG, `"kind": "photo"`, cleaned with `python tools/art.py --clean assets/images/<id>`, and its `"thumb"` the `-400.jpg` copy that makes.
- Picture sizes: the frames are 4:3 (Home rows) and square (Home grid, CAD page, thumbnails), and pictures fill them with `object-fit: cover`, which crops evenly and never stretches. So export every render and photo **square, 1600 × 1600 px**, with the part centred inside the middle 75% (a 4:3 crop trims 12.5% off the top and bottom). Renders as PNG, ideally with a transparent background; photos as JPEG at about 80% quality, with location data stripped.

JSON is strict: double quotes only, a comma between items but **not after the last one**, and no comments. If the catalog goes blank, the browser console (F12) says why.

## Update MakerWorld numbers

About once a month: open each model's MakerWorld page, copy its downloads and prints into that project's `makerworldStats` in `data/projects.json`, and set `"checked"` to the year and month (`"2026-12"`). Commit with `chore: MakerWorld numbers, Dec 2026`. The month shows beside the numbers, so an old count is never passed off as today's.

## Add art

1. Put the photos in `assets/images/art/` straight from the phone: `tools/art.py` reads nothing personal into the site and strips it all. Before it does, note the photo information you want to show (date, camera, f-stop, shutter, ISO: on Windows, right-click the file, Properties, Details) for the `detail` line, e.g. `"iPhone 15 Pro, f/2.2, 1/99 s, ISO 160"`.
   Name them like `journal-3-page-5.jpg` or `harbour-2025.jpg`: a name starting with `journal` goes on the Art journals wall, anything else on Photography (or change `"kind"` to `"journal"` in `art.json` afterwards, as the paintings have), and a 4-digit year becomes the label's year.
2. Run `python tools/art.py` (once before: `pip install Pillow`). It strips EXIF/GPS (phone photos carry the place they were taken), turns photos upright, shrinks anything over 2000 px, renames files to lowercase-kebab-case and adds each new photo to `data/art.json`. It also writes smaller copies beside each photo (`harbour-2025-400.jpg` up to `-1600.jpg`) and lists them as `"widths"`: the pages let each screen download the size it needs, never one smaller than it can show, and the lightbox still opens your full photo. Your photo itself isn't changed by that step. `--dry-run` shows what it would do.
3. In `data/art.json`, fix each new piece's `title`, `detail` (e.g. `"page 5"`) and `alt` (search for `TODO`: alt text describes what's in the picture). Each photo shows whole, in its own shape: nothing is cropped.
   Optional `"area": "Nature"` (or Architecture, Portraits, any name) puts a photo under that area's heading on the Photography wall. Areas appear in the order they first occur in the file, each with its own grid; from two areas up, a jump list links to each. Photos without an area share one grid with no heading.
4. Commit the photos, their copies and `art.json` together (`git add assets/images/art data/art.json`). `python tools/check-data.py` says if a copy is missing. The placeholders disappear as soon as one real piece exists.

The order in `art.json` is the order on the page, until a visitor drags photos around (remembered on their device only; Reset brings yours back).

## Home order

`data/home.json` sets the order of the Home mosaic. It's in the repo, so only you can change it.

- `"mode": "mixed"`: project, photo, project, photo… (the default; `order` is ignored)
- `"mode": "listed"`: the ids in `"order"` first, exactly as written. Anything you haven't listed (a new project or photo) follows at the end, so nothing goes missing
- `"mode": "random"`: a new shuffle on every visit

Ids are the `"id"` values in `data/projects.json` and `data/art.json`. A typo is skipped with a warning in the browser console (F12).

**Trying layouts:** open `index.html?shuffle` and reload until you like one. The console prints that order as ready-to-paste JSON with `"mode": "listed"`; copy it into `home.json`. Visitors who find `?shuffle` only reshuffle their own screen.

## Years that count themselves

Anything that grows with time stores the year it **started**, and the page works out the rest (`js/script.js`):

- `<span data-since="2019">7</span>` shows the years since 2019: 7 in 2026, 8 in 2027 (a start this year shows "<1").
- `<dd data-since="2026" data-unit="year">` writes the words: "Under a year", "1 year", "7 years".
- `<span data-year>2026</span>` shows the current year (the footer's ©).

The number inside is only what shows with JavaScript off. To change a count, change the `data-since` year (About's tool years), never the number.

## Big tiles on Home

`"big": ["bridge-guitar"]` in `data/home.json` shows those tiles two columns wide (from tablet width up). Use any id from `data/projects.json` or `data/art.json`. It's empty since 2026-11-27: the even three columns, like brittanybravo.com, looked cleaner.

## Add About photos

1. Put the photos in `assets/images/about/` (the hero is shown wide, about 21:9; the row photos square, and the tall one on the right keeps its full height).
2. Run `python tools/art.py --clean assets/images/about`. It strips EXIF/GPS, turns them upright, shrinks and renames them like the art photos, makes the same smaller copies, and prints each file's `width="…" height="…"` and a `srcset="…"` line.
3. In `aboutme.html`, replace each `assets/images/placeholder.svg` with your file, paste its width, height and `srcset` (keep the `sizes` already on that `<img>`: it says how wide the photo is shown; a photo cropped to fill its frame is drawn wider than its box, so the runners and the tall toboggan photo have bigger ones), and write the `alt` text (the `CONTENT` comments say which photo goes where).

## Share picture

When a link to the site is pasted into a chat or a post, it shows `assets/images/share-card.png` (1200 x 630) with the page's title and description. To change the picture:

1. Edit `tools/share-card.html` (swap the three `<img>` for newer renders or photos), serve the site and open `http://localhost:8000/tools/share-card.html` in Edge.
2. Press F12, then Ctrl+Shift+M. Set the size to **1200 x 630**, then in the toolbar's ⋮ menu choose **Capture screenshot**.
3. Save it over `assets/images/share-card.png`. Chat apps cache previews for days, so an old one can linger.

## Contact sheet files

The contact page's title block exists twice as a file in `assets/docs/`, and **both must be made again after changing any text on `contact.html`**:

- `contact-sheet.png`: a picture of the card exactly as it looks on screen (Day theme, 2× sharp). Dragging the card onto the desktop (Chrome and Edge) saves this one, because a picture shows a thumbnail there (D30).
- `contact-sheet.pdf`: the card printed, with clickable links. The keyboard "Save" link gives this one.

**The PNG**, with DevTools:
1. Serve the site (`python -m http.server 8000`), open `contact.html` and set the lantern to **Day**.
2. Press F12, then Ctrl+Shift+M (device toolbar). Choose *Responsive*, width **1280**, and set **DPR** to **2** (in the toolbar's ⋮ menu, "Add device pixel ratio" if it's hidden).
3. In the Elements panel, right-click `<article … id="contact-sheet">` → **Capture node screenshot**.
4. Save it over `assets/docs/contact-sheet.png`.

**The PDF**, in Git Bash from the repo root (`pwd -W` gives Edge a full Windows path; a relative one can fail):

```
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --no-pdf-header-footer --print-to-pdf="$(pwd -W)/assets/docs/contact-sheet.pdf" http://localhost:8000/contact.html
```

Or open the page, press Ctrl+P and choose "Save as PDF": the print stylesheet gives the same single sheet. Both files show your email as plain text: bots that read files can pick it up from the PDF more easily than from the page.

## Change page text

- **Words on a page:** open the `.html` file and search for `CONTENT`: each comment marks text that's yours to change. Keep straight quotes, no em dashes, no middle dots between words.
- **Projects, photos and code projects** are not in the HTML: change them in `data/*.json` (sections above and below).
- **The header and menu are copied into every page** (no includes on a plain site): a menu change is made in all six pages and in `404.html`. Search for `site-nav` to find it.
- **A page's title or description:** change the `<title>` and `<meta name="description">` in its `<head>`, and the `og:title` / `og:description` lines just below to match (link previews read those). Keep descriptions near 150 characters.
- **Contact page:** any change means rebuilding the two contact sheet files (see Contact sheet files).
- **A whole new page:** copy an existing page (it brings the CSP, header, footer and link-preview tags), change its `<title>`, description, canonical and `og:` addresses, add it to the menu in every page, and add a `<url>` line for it to `sitemap.xml` so search engines find it. `python tools/check-data.py` says if the sitemap and the pages disagree. A page that shouldn't be in search results gets `<meta name="robots" content="noindex">` and stays out of the sitemap.

## Add a code project

Add one object to `data/code.json`; the room, its scroll and the table below build themselves:

- `id` (lowercase-kebab-case, unique), `title`, `blurb` (a few words, shown in the scroll), `description` (a sentence or two), `tools` (a list: `["Python", "SQLite"]`), `year` (`"2026"`)
- `status`: `"live"`, `"wip"` or `"archived"`
- `shelf`: which object in the room holds it: `desk` (desk apps), `market` (trading tools), `terminal` (command-line tools), `books`, `games`, `radio` (audio and video), `voice` (voice control), `toolbox` (small utilities), `web` (this website), `box` (early projects). A misspelt shelf still shows in the table, but no object holds it.
- `source`: the GitHub address, or `null` for a private repo
- `featured`: `true` with `"status": "live"` makes it the project the page opens on; `handWritten`: `true` stamps it as written by hand

## Replace the résumé

1. Export the public copy from your master: **no phone number, no street address, no health details**.
2. Clear the hidden metadata: open it in a PDF reader, File, Properties, and make sure no author name or folder path is listed (if one is, print the PDF to "Save as PDF" in Edge, which writes a fresh copy).
3. Save it over `assets/docs/zachery-nott-resume.pdf` (same name, so every link keeps working).
4. In `contact.html`, update `Updated November 2026  2 pages` (the `CONTENT` comment above it), then rebuild the contact sheet files.

## Change colours, fonts and spacing

All of them are design tokens at the top of `css/styles.css`: `--color-*`, `--font-*`, the `--step-*` type sizes and `--space-*` gaps. Change a token there and every page follows; never type a colour or size straight into a page's CSS.

- Colours come in two groups. The **palette** (`--color-pine`, `--color-gunjo`…) is fixed; the **roles** (`--color-bg`, `--color-ink`, `--color-accent`…) pick a palette colour for Day and one for Night with `light-dark(Day, Night)`. Pages use roles.
- After a colour change, check text contrast in both themes (https://webaim.org/resources/contrastchecker/: 4.5 to 1 for body text). The accessibility check on your PR also catches it.

## After changing a CSS or JS file

Browsers keep a copy of CSS and JS files to load faster, so a visitor could get your old file with the new page. Every link carries the date the file last changed, `css/contyles.css?v=20261129`; a new date makes it a new address, so the browser fetches it again.

- Changed a CSS or JS file? Set its `?v=` to today's date (`YYYYMMDD`) on **every page that links it** (search the `.html` files for the file name). Two changes in one day: `20261129-2`.
- `404.html` uses `/css/...` (with a leading slash) on purpose: it's shown at any address, even a deep one.
- The JSON data needs nothing: the pages always ask for its newest copy.
- After `tools/workshop.py` rebuilds the workshop art: bump `ART_VERSION` in `js/workcript.js` and the four preload links in `code.html`.

## Check before you push

1. **Look at it:** serve the site and open each page you changed, in Day and Night, wide and narrow (F12, Ctrl+Shift+M, width 390).
2. **The data:** `python tools/check-data.py` prints `Data OK`, or one line per broken path, repeated id or JSON typo.
3. **On GitHub,** every PR runs two checks (`.github/workflows/`). A red ✗: click "Details" beside it, open the red step and read its last lines.
   - *Validate HTML*: an HTML error, with the file and line.
   - *Site checks*: `links` (a local link or picture that points at nothing, and the data check above) and `pages` (pa11y-ci accessibility errors, with the page and the element; Lighthouse scores below the minimum, full reports under the run's Summary, "Artifacts").
4. **Outside links** (GitHub, MakerWorld) aren't checked automatically, because MakerWorld turns robots away. Click them by hand now and then: the Contact page and each project's MakerWorld button.

## The git routine

The same steps every time ("GitHub flow"); `main` is what's live.

```
git switch main
git pull
git switch -c feat/short-name          # or fix/…, docs/…, chore/…
# … make the change, check it …
git add <the files you changed>        # name them; avoid "git add ." (it can sweep in private folders)
git commit -m "feat: what changed"
git push -u origin feat/short-name
```

Then on GitHub: open the pull request into `main` (what changed, why, how you tested it), wait for the green checks, merge, and delete the branch. Back home:

```
git switch main
git pull
git branch -d feat/short-name
git fetch --prune
```

The site updates by itself a minute or two after the merge.

## How this project is built

I'm learning web development by building this site, working with Claude Code as both instructor and pair programmer.

Each task follows the same cycle:
plan → build (by Claude or by me) → review → commit.
As on a professional team, work happens on feature branches and reaches `main` only through a reviewed pull request.

- `MAINTENANCE.md`: routine care, repairs (symptom, cause, fix) and how to undo a mistake.
- `PLAN.md`: the roadmap, task breakdown, and why each architecture decision was made.
- `TODO.md`: what to do next and who does it. Don't edit it by hand: change PLAN.md, then ask Claude to "rebuild the to-do list".
- `CLAUDE.md`: the rules the AI follows in this project (teach as it goes, small tasks, I make all commits).

## License

- **Code** (HTML, CSS, JavaScript, config): [MIT](LICENSE). Feel free to learn from it and reuse it.
- **Content**: everything in `assets/` (CAD renders, artwork, photography, video) and the site's written text (bio, project descriptions) is © 2026 OopsieLazy, **all rights reserved**. Please don't reuse it without permission.
- **Fonts** in `assets/fonts/` (Instrument Sans, JetBrains Mono, Silkscreen) belong to their authors and are used under the [SIL Open Font License 1.1](https://openfontlicense.org). Each font's license is next to it.
