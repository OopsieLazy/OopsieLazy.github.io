"""Check the site's JSON data before it goes live (L4a).

The pages build most of themselves from data/*.json, so a typo there breaks a page without
any HTML error the validator could catch. This finds four common slips:

  1. A file that isn't valid JSON (a missing comma, a trailing comma, a stray quote).
  2. A picture or PDF path that points at nothing ("assets/images/bridge-guitar-v9.png").
     The check is case-exact: Windows forgives "Bridge.png" for "bridge.png", the web server doesn't.
  3. Two entries with the same "id" (the second one's link would open the first one).
  4. An id in data/home.json's lists that no project or photo has (Home skips it quietly).
  5. A smaller copy listed in a photo's "widths" that isn't there (tools/art.py makes them: run it,
     then commit the copies with the photo). The page would offer the browser a missing file.
  6. sitemap.xml out of step with the pages: a page missing from it (a new page nobody added), or a
     listed page that doesn't exist or is marked noindex. Search engines read sitemap.xml to find the pages.

Run it by hand from the repo root (no installs, plain Python 3):
    python tools/check-data.py
It prints "Data OK" or one line per problem, and exits with 1 on a problem so the GitHub
check (.github/workflows/site-checks.yml) turns red.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
# A string is treated as a local file path when it starts with one of these folders
LOCAL_PREFIXES = ("assets/", "data/")


def strings(value):
    """Every string inside a JSON value, however deeply nested (lists inside objects inside lists)."""
    if isinstance(value, str):
        yield value
    elif isinstance(value, list):
        for item in value:
            yield from strings(item)
    elif isinstance(value, dict):
        for item in value.values():
            yield from strings(item)


def exists_exact(relative):
    """True only if the path exists with exactly this upper/lower case, folder by folder."""
    here = ROOT
    for part in Path(relative).parts:
        if not here.is_dir() or part not in {child.name for child in here.iterdir()}:
            return False
        here = here / part
    return True


def main():
    problems = []
    loaded = {}

    for file in sorted(DATA.glob("*.json")):
        name = file.relative_to(ROOT).as_posix()
        try:
            loaded[file.stem] = data = json.loads(file.read_text(encoding="utf-8"))
        except json.JSONDecodeError as error:
            problems.append(f"{name}: not valid JSON, line {error.lineno}: {error.msg}")
            continue

        # 2. Paths. split("#")[0] drops a "#page=2" ending a PDF link may carry
        for text in strings(data):
            if text.startswith(LOCAL_PREFIXES) and not exists_exact(text.split("#")[0]):
                problems.append(f"{name}: no file at {text}")

        # 5. Copies: "src": "x/harbour.jpg" with "widths": [400, 800] needs harbour-400.jpg and harbour-800.jpg
        #    (the same name rule as tools/art.py copy_path and js/datacript.js copyOf)
        for entry in data if isinstance(data, list) else []:
            if isinstance(entry, dict) and isinstance(entry.get("src"), str) and "widths" in entry:
                if not isinstance(entry["widths"], list):
                    problems.append(f"{name}: \"widths\" of {entry['src']} should be a list like [400, 600] (run python tools/art.py)")
                    continue
                src = Path(entry["src"])
                for width in entry["widths"]:
                    copy = (src.parent / f"{src.stem}-{width}{src.suffix}").as_posix()
                    if not exists_exact(copy):
                        problems.append(f"{name}: no copy at {copy} (run python tools/art.py)")

        # 3. Duplicate ids (projects.json, art.json and code.json are lists of entries)
        if isinstance(data, list):
            seen = set()
            for entry in data:
                entry_id = entry.get("id") if isinstance(entry, dict) else None
                if entry_id is None:
                    continue                 # no id at all: nothing to clash (the pages warn about it)
                if entry_id in seen:
                    problems.append(f"{name}: the id \"{entry_id}\" is used twice")
                seen.add(entry_id)

    # 4. Home's order and big lists name ids from projects.json and art.json
    home = loaded.get("home")
    if isinstance(home, dict):
        known = {entry.get("id") for key in ("projects", "art") for entry in loaded.get(key) or []
                 if isinstance(entry, dict)}
        for key in ("order", "big"):
            for entry_id in home.get(key) or []:
                if entry_id not in known:
                    problems.append(f"data/home.json: \"{entry_id}\" in \"{key}\" isn't a project or photo id")

    # 6. sitemap.xml lists exactly the pages search engines should see (L3): every page at the top
    #    level except those marked noindex (404.html), and nothing that isn't a page
    sitemap = ROOT / "sitemap.xml"
    if sitemap.exists():
        listed = set()
        for loc in re.findall(r"<loc>https://nottco\.ca/([^<]*)</loc>", sitemap.read_text(encoding="utf-8")):
            listed.add(loc or "index.html")                    # the address "/" is index.html
        pages = {p.name for p in ROOT.glob("*.html") if p.stat().st_size
                 and 'name="robots" content="noindex"' not in p.read_text(encoding="utf-8")}
        for name in sorted(pages - listed):
            problems.append(f"sitemap.xml: {name} is missing (add a <url> for it)")
        for name in sorted(listed - pages):
            problems.append(f"sitemap.xml: {name} is listed but isn't a page (or it's marked noindex)")

    for problem in problems:
        print(problem)
    print("Data OK" if not problems else f"{len(problems)} problem(s) in data/")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
