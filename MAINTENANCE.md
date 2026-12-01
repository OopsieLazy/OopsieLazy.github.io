# Maintenance and repairs

How to keep nottco.ca running, and how to fix it when something breaks. Everything here works by hand, without AI: a text editor, a browser, Python, Git and the GitHub website.

The README says how to *change* things (add a project, a photo, a page text). This file is for *looking after* the site: routine care, finding what's wrong, and undoing a mistake.

## The site in one minute

```
your computer ──git push──▶ GitHub (OopsieLazy/MyWeb) ──merge to main──▶ GitHub Pages ──▶ nottco.ca
                                                                              ▲
                                               Cloudflare DNS points the name at GitHub's servers
```

- **There is no server and no database.** GitHub Pages hands out the files in the repo exactly as they are. `main` is what's live; a merge goes live a minute or two later.
- **Content lives in four JSON files** in `data/`: CAD projects, art, code projects, Home's order. The pages read them in the visitor's browser.
- **Nothing is built or compiled.** The only programs are the helper tools in `tools/`, which you run yourself when adding pictures.
- **Three outside accounts keep it up:** GitHub (the code and the hosting), Cloudflare (the DNS records for the name), and the shop where the domain was bought (the yearly renewal).

## Fill this in once

Facts only you know. Write them here so you never have to dig for them.

| What | Where / when |
|---|---|
| Domain bought at (the registrar) | ______________________ |
| Domain renews on | ______________________ (set a calendar reminder a month before) |
| Auto-renew on? | yes / no |
| Cloudflare account email | (don't write passwords here: the repo is public) |
| Where the résumé master lives | ______________________ |
| Where the Fusion 360 files live | ______________________ |

## Routine care

**Every change** (README, "Check before you push"):
1. Look at the pages you changed: Day and Night, wide and narrow.
2. `python tools/check-data.py` prints `Data OK`.
3. Open a PR; wait for both checks ("Validate HTML", "Site checks") to go green before merging.

**Monthly** (10 minutes):
- Update the MakerWorld numbers (README, "Update MakerWorld numbers").
- Click the outside links by hand: Contact's GitHub and MakerWorld, each project's MakerWorld button. The automatic check only covers links inside the site.
- Open nottco.ca on your phone. Anything odd? See "Repairs" below.

**Every few months:**
- Résumé changed? README, "Replace the résumé", then rebuild the contact sheet files.
- About still true? The years count themselves (`data-since`), but the words don't.

**Yearly:**
- **Renew the domain** (or check auto-renew worked). If it lapses, the site goes dark and someone else can buy the name.
- **Update the pinned check tools** (below, "Updating the check tools").
- Look at GitHub, Settings, Pages: the custom domain still says `nottco.ca` and "Enforce HTTPS" is ticked.
- Search `site:nottco.ca` on Google: every page should be listed (not `404.html` or `tools/`).

## Repairs: symptom, cause, fix

Start with the browser's console: press **F12**, then the **Console** tab, and reload. A red line usually names the file and the problem.

| What you see | Likely cause | Fix |
|---|---|---|
| The whole site is gone (GitHub's own 404, or "site not found") | The `CNAME` file was deleted or changed, or Pages was switched off | The repo root must have a file `CNAME` containing only `nottco.ca`. GitHub, Settings, Pages: source is `main`, custom domain `nottco.ca` |
| "Your connection is not private" | The certificate is renewing, or the DNS changed | Wait an hour (GitHub renews it by itself). Still broken: Cloudflare DNS must be **DNS only** (grey cloud, not orange) and point at GitHub's four addresses, `185.199.108.153` to `185.199.111.153` |
| nottco.ca shows something old after a merge | The browser kept the old CSS or JS | Press **Ctrl + F5**. If it's old for everyone: the file's `?v=` date wasn't changed on every page (README, "After changing a CSS or JS file") |
| The merge isn't live after 10 minutes | The Pages deploy failed or is queued | GitHub, the **Actions** tab, "pages build and deployment": open the red run. Re-run it from there |
| Home, the CAD page or Art shows no pictures, or an empty grid | A mistake in a JSON file (a missing or extra comma is the usual one) | `python tools/check-data.py` names the file and the line. The Console says it too |
| One picture is missing (an empty box) | Its path in the JSON is wrong, or its case differs (`Bridge.png` vs `bridge.png`) | `python tools/check-data.py` lists it. Windows doesn't care about case; the web server does |
| Console: "Refused to load … because it violates the Content Security Policy" | Something tried to load from another site, or code was written inline (`<script>…</script>`, `style="…"`, `onclick=`) | Put the code in the page's own `.js` / `.css` file, and the picture or font in `assets/`. The CSP (first line of each page's `<head>`) only allows files from this site, on purpose: it blocks injected code |
| The CAD carousel doesn't turn | "Spin" is set to Off, or the visitor's system asks for less motion, or the mouse is resting on a picture | Click "On" under the ring. Less motion: it starts paused on purpose (accessibility) |
| The Code page room is blank, the table shows instead | The workshop pictures didn't load | Check `assets/images/workshop/` is complete. After running `tools/workshop.py`, `ART_VERSION` in `js/workcript.js` and the four preload links in `code.html` need the new date |
| Theme stuck on Day or Night | The visitor picked it; the site remembers per browser | Click "Auto". (Art's photo order and the Code page's motion are remembered the same way; "Reset" on Art clears its order) |
| A render looks off-centre, cut off or blurry | It wasn't run through `tools/render.py`, or it was captured too small | Re-export at 1600 x 1600, run `python tools/render.py <file>`. A `WARNING` line says what to redo in Fusion |
| A page doesn't show up in Google | It's new (search engines take days to weeks), it's missing from `sitemap.xml`, or it still has `noindex` in its `<head>` | `python tools/check-data.py` checks the sitemap. Search the page's `<head>` for `noindex`. Optional: Google Search Console (free) shows what Google has found and lets you ask it to look again |
| A photo shows where it was taken (GPS) | It skipped the metadata strip | `python tools/art.py --clean <folder>`, commit the cleaned file. The old version stays in git history: for a home address, ask GitHub support to purge it |

## When a check on a PR turns red

Click **Details** beside the red ✗, open the red step and read its last lines.

| Check | What it means | What to do |
|---|---|---|
| Validate HTML | An HTML mistake: an unclosed tag, a wrong attribute | The line says the file and line number. Or paste the page into https://validator.w3.org/#validate_by_input |
| Site checks, `links` | A link or picture inside the site points at nothing, or `check-data.py` found a problem | Fix the path it names; run `python tools/check-data.py` locally |
| Site checks, `pages`, Accessibility | pa11y-ci found a barrier: missing alt text, too little contrast, a button without a name | It names the page and the element. Alt text: describe the picture. Contrast: use a role colour from `styles.css`, not a lighter one |
| Site checks, `pages`, Lighthouse | A score fell under its minimum (accessibility 95, best practices 90) | Download "lighthouse-reports" from the run's Summary page, open the HTML report: it lists each failed item and how to fix it |

A red check never takes the site down: `main` only changes when you merge. Don't merge until it's green.

## Undoing a mistake

**A merged PR broke the live site.** On GitHub, open the PR and press **Revert**. That makes a new PR that undoes it; merge it, and the site is back a minute or two later. Then fix the problem calmly on a new branch.

**One file is wrong and you want yesterday's version:**
```
git log --oneline -- path/to/file          # find the commit from before the mistake
git restore --source <commit> path/to/file
```
Then commit it like any change.

**Uncommitted edits you want to throw away** (careful: they're gone for good):
```
git restore path/to/file
```

**You committed a password or key by accident.** Change the password or key first (it's public the moment it's pushed), then remove it from the file. Push protection (GitHub, Settings, Code security) stops most of these before they leave your computer: keep it on.

**You're on `main` with changes you meant for a branch:**
```
git switch -c fix/short-name               # the uncommitted changes come along
```

## Updating the check tools

The checks use fixed versions so their results don't change by surprise. Once a year, update them one at a time, each in its own small PR, so a new failure points at the tool that changed:

| Tool | Where its version is | Find the latest |
|---|---|---|
| W3C validator | `vnu-jar@…` in `.github/workflows/validate-html.yml` | https://www.npmjs.com/package/vnu-jar |
| lychee | `lycheeverse/lychee-action@…` in `.github/workflows/site-checks.yml` | https://github.com/lycheeverse/lychee-action/releases |
| pa11y-ci | `pa11y-ci@…` in `site-checks.yml` | https://www.npmjs.com/package/pa11y-ci |
| Lighthouse CI | `@lhci/cli@…` in `site-checks.yml` | https://www.npmjs.com/package/@lhci/cli |

Pick a version that's at least two weeks old (fresh releases sometimes get pulled). If the new version turns a check red on a PR that changed nothing else, read what it found: it's usually a real issue the old version missed. If it's noise, go back to the old version.

## Your computer's tools

| Tool | Needed for | Install once |
|---|---|---|
| Git | everything | https://git-scm.com |
| Python 3 | the local server, `tools/*.py` | https://www.python.org |
| Pillow | `art.py`, `render.py` | `pip install Pillow` |
| Playwright | `makerworld.py` (after launch, P6) | `pip install playwright`, then `playwright install chromium` |

Run the site locally with `python -m http.server 8000` and open http://localhost:8000.

## Where to look next

- `README.md`: how to change things, step by step.
- `PLAN.md`: why the site is built the way it is (the decision log, D1 to D65).
- `TODO.md`: what's next.
