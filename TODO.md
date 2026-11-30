# TODO

*Rebuilt from PLAN.md on 2026-11-30. Edit PLAN.md, then ask Claude to rebuild this.*

**Live as staging:** https://nottco.ca (`noindex` until the launch bar below is met).

## Now (branch `perf/image-sizes`, roadmap 1.75, D66)
- [ ] Look at the comparison sheet (original, copy, standard copy of 3 photos); keep quality 90 or say "85".
- [ ] Look it over at http://localhost:8000: Home, Art and About on a phone and a laptop; the pictures should look the same as before, and the page shouldn't jump while it loads.
- [ ] Read the 54 journal pieces' titles and alt text in `data/art.json` (search `journal-`): fix any title that isn't yours, add the years left blank (dates I couldn't read).
- [ ] Commit (4 commits), push, open the PR (commands in Claude's hand-off); merge when both checks are green.

## Owner: ingredients (✱ blocks launch: send these and Claude fits them in)
- [ ] ✱ CAD: the true parts, print hours and difficulty per project, only the ones you know. Claude recommends launching without: each appears by itself once it's in `projects.json`.
- [ ] ✱ CAD: renders for Magnetic Backgammon v2, Camera "Tripod" and UV Curing Station (2020 or 2021?). Same recommendation: launch with 11, add these after.
- [ ] CAD: read the problem sentences and the new projects' text in `data/projects.json`; change anything that isn't how it happened.
- [ ] Fill in the table at the top of `MAINTENANCE.md` (where the domain was bought, when it renews).
- [ ] CAD: photos of the printed parts (first in each project's gallery; README "Photos of the printed part").
- [ ] CAD: the MakerWorld address of each published project (the button only shows with one; P6 needs them too).
- [ ] About: pick lead A, B or C; confirm the tool years in At a glance; check the row's captions and alt text.
- [ ] Art: the years of the three sketchbook pages, where Green Flames was shot, whether the Iron Giant fan drawing stays, the draft titles of the 10 new photos.

## Owner: decisions and checks
- [ ] Launch without the ✱ stats and three renders? Yes or no.
- [ ] D65: a page per CAD project after launch? Yes or no.
- [ ] Optional: the Day Night Auto words get a 24px touch area (Lighthouse's last accessibility point). Yes or no.
- [ ] "All the Boxes" carries its line "couldn't amount to you": fine to publish?
- [ ] Home cards: keep difficulty (stars) once you have the numbers, or leave it off?
- [ ] Résumé: add GitHub to the PDF (README "Replace the résumé").
- [ ] Delete the old branch on GitHub: `git push origin --delete feat/launch-prep`, then `git fetch --prune`.

## Next for Claude (in PLAN order)
- [ ] 1.8 L3 prep on `chore/launch`: `robots.txt`, `sitemap.xml`, remove `noindex`, SEO assertion to error.
- [ ] Fit in the owner's CAD facts, renders, photos and MakerWorld addresses as they arrive.
- [ ] After L3: hero previews (six 16:9 crops waiting in `assets-src/heroes/`), lettered options per page before any layout change.
- [ ] Later (performance only warns): Home's first picture waits for three JSON files; the CAD hero grows when the ring is built (CLS 0.14); Art's jump list shift.
- [ ] 1.9 (after launch) P6 `tools/makerworld.py`; 1.10 D65 if accepted; then the workshop and Phase P.

## Launch bar (all true before the link goes out)
- [x] Every nav link leads to a finished page; no placeholder pictures left.
- [x] No made-up project facts (placeholders removed in #53).
- [x] L1b and L2 built; validator 0 errors.
- [x] Lighthouse accessibility passes: 96 to 100 on every page (CI since #53, rechecked 2026-11-30). Real-phone test passed 2026-11-29.
- [ ] Image sizes (1.75): this branch.
- [ ] L3: remove `noindex` (its own PR), then secret scanning, push protection, wiki off, auto-delete head branches.

## Git
- On `perf/image-sizes`, cut from `main` after #53; `main` matches `origin/main` (0 ahead, 0 behind).
- Uncommitted: 18 changed files, 206 new (photo copies, 7 gallery `-small` copies, 54 journal pieces with their copies, 72 MB). Next: the commands in Claude's hand-off.
