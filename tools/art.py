"""Browse Art builder (R4, D42): turns the photos in assets/images/art/ into data/art.json.

Why this exists: GitHub Pages is a plain file server. A web page can't ask it "which files
are in this folder?", so the list of pieces has to be written down somewhere. This script
writes it for you, so adding art is:

    1. Drop photos into assets/images/art/
       Name them like  journal-3-page-5.jpg  or  harbour-2025.jpg
       (a name starting with "journal" goes on the Art journals wall, anything else on Photography;
        a 4-digit year in the name becomes the label's year)
    2. Run:  python tools/art.py        (needs Pillow once:  pip install Pillow)
    3. Open data/art.json and fix each new piece's title, detail and alt text
    4. Commit the photos and art.json together

What it does to each photo (and why):
  - Strips EXIF metadata: phone photos carry the GPS position where they were taken,
    plus the phone model and time. The repo is public, so that would publish your location.
    The XMP block (editing notes, camera, time) goes too.
  - KEEPS the colour profile (ICC). It isn't personal: it tells the browser which colour space the
    numbers are in. Phones and editors often save Display P3; without the profile a browser reads
    P3 numbers as plain sRGB and the photo looks duller and shifted (found 2026-11-20).
  - Turns the picture upright first (phones often store "rotate me" in EXIF instead).
  - Shrinks anything over MAX_SIDE pixels: a 12-megapixel photo is ~4 MB, far too heavy for a web page.
  - Records its width and height, so the page can reserve the space before it loads (no jumping).
  - Writes smaller copies beside it (name-400.jpg up to name-1600.jpg, only those smaller
    than the photo) and lists their widths in art.json. The pages offer them with srcset, so a phone
    downloads a tile-sized picture instead of the whole photo (see COPY_WIDTHS below). Your photo
    itself is never changed by this step. Commit the copies with the photo.

It never touches a title, detail or alt text you've written. Entries whose file is gone are dropped,
and the placeholders are dropped as soon as one real piece exists.
Run with --dry-run to see what would change without writing anything, and --force to rebuild every
copy (after swapping a photo for one with an older file date: the copies only notice newer ones).

Other photos (About, CAD): `python tools/art.py --clean assets/images/about` strips and shrinks
every photo in that folder the same way, makes the same copies (JPEG photos only: PNG renders have
render.py's -small copy instead), and prints the width/height and srcset to paste into the HTML.
A CAD photo's -400 copy is its "thumb" in projects.json (the gallery's small buttons).
"""

import json
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageOps
except ImportError:
    sys.exit("Pillow is missing. Install it once with:  pip install Pillow")

ROOT = Path(__file__).resolve().parent.parent      # the repo folder (tools/ is one level down)
ART_DIR = ROOT / "assets" / "images" / "art"
DATA = ROOT / "data" / "art.json"
MAX_SIDE = 2000                                    # longest side in pixels after shrinking
JPEG_QUALITY = 85                                  # good quality, much smaller files
IMAGE_TYPES = {".jpg", ".jpeg", ".png", ".webp"}
# Smaller copies for the pages (1.75, 2026-11-30). A grid tile is about 400px wide, so a 2000px photo
# made every visitor download 4 to 9 times the pixels their screen could show. The pages list these
# copies in srcset and the BROWSER picks the smallest one that still covers the tile on that screen
# (a sharp phone takes a bigger one than an old laptop), so a picture is never shown blurrier than
# the screen can draw. The original stays as it is: it's the one the Art lightbox shows.
# Close steps, like brittanybravo.com's host (nine steps, 150 to 2500): the browser takes the first
# one that covers the tile, so the closer the steps, the less it downloads for nothing. A phone tile
# (about 560 device pixels) takes 600 instead of 960, a laptop tile 400 or 800
COPY_WIDTHS = (400, 600, 800, 1200, 1600)
COPY_QUALITY = 90             # higher than the originals' 85: a copy is made from them and shouldn't lose more
# subsampling=0 keeps full colour detail. JPEG normally stores colour at half resolution (4:2:0);
# on fine edges (twigs, feathers, lettering) that can leave a faint colour fringe. 0 = 4:4:4, a bit bigger
COPY_SUBSAMPLING = 0


def copy_path(path, width):
    """harbour-2025.jpg -> harbour-2025-960.jpg. js/datacript.js (copyOf) builds the same name"""
    return path.with_name(f"{path.stem}-{width}{path.suffix}")


def is_copy(path):
    """True for a smaller copy (the name ends in one of COPY_WIDTHS, like -800) or a render's
    -small copy (tools/render.py), so it's never treated as a photo of its own.
    (So don't end a photo's own name in -400, -600, -800, -1200, -1600 or -small)"""
    return path.stem.endswith("-small") or any(path.stem.endswith(f"-{width}") for width in COPY_WIDTHS)


def make_copies(path, dry_run, force=False):
    """Writes the smaller copies of one photo and returns their widths, e.g. [400, 600, 800].
    Only widths SMALLER than the photo: a copy is never enlarged. The shape is kept exactly
    (the height comes from the width), nothing is cropped or sharpened, and the colour profile
    is copied over, so the colours match the original.
    A copy is rebuilt when it's missing, older than its photo, or the wrong shape (the photo was
    re-cropped). --force rebuilds them all: for a photo swapped for a file with an OLDER date
    (copied in, not exported), which the date check can't notice.
    Only JPEG photos get copies: CAD renders are PNG and have their own -small copy (render.py)"""
    if path.suffix != ".jpg":
        return []
    with Image.open(path) as image:
        width, height = image.size
        widths = [w for w in COPY_WIDTHS if w < width]

        def stale(w):
            copy = copy_path(path, w)
            if force or not copy.exists() or copy.stat().st_mtime < path.stat().st_mtime:
                return True
            with Image.open(copy) as old:
                return old.size != (w, round(height * w / width))

        todo = [w for w in widths if stale(w)]
        # Copies too big for the photo now (it was cropped smaller): their photo exists and the name
        # is exactly photo-name + width, so these are certainly this script's copies
        too_big = [copy_path(path, w) for w in COPY_WIDTHS if w >= width and copy_path(path, w).exists()]
        for extra in too_big:
            print(f"  {'would remove' if dry_run else 'removed '} {extra.name}  (the photo is only {width} px wide now)")
            if not dry_run:
                extra.unlink()
        if not todo:
            return widths
        if dry_run:
            print(f"  would copy {path.name}  ->  {', '.join(str(w) for w in todo)} px wide")
            return widths
        colour_profile = image.info.get("icc_profile")
        image.load()
        for w in todo:
            copy = image.resize((w, round(height * w / width)), Image.LANCZOS)  # LANCZOS: the sharpest way to shrink
            copy.convert("RGB").save(copy_path(path, w), quality=COPY_QUALITY, subsampling=COPY_SUBSAMPLING,
                                     optimize=True, progressive=True, icc_profile=colour_profile)
    print(f"  copies   {path.name}  ->  {', '.join(str(w) for w in todo)} px wide")
    return widths


def report_orphan_copies(folder):
    """A copy whose photo was deleted or renamed. Only REPORTED, never deleted: the name alone can't
    prove this script made it (a photo of your own could be called bike-1600.jpg), and a tool should
    never delete a file it isn't sure it made. Delete it by hand if it's a leftover copy"""
    for path in sorted(folder.iterdir()):
        if is_copy(path) and not path.stem.endswith("-small"):
            photo = path.with_name(path.stem.rsplit("-", 1)[0] + path.suffix)
            if not photo.exists():
                print(f"  CHECK    {path.name}: no {photo.name} beside it. A leftover copy? Delete it by hand."
                      f" Your own photo? Rename it (a name ending in -{path.stem.rsplit('-', 1)[1]} is skipped as a copy)")


def kebab(name):
    """'Harbour 2025 (1).JPG' -> 'harbour-2025-1': the repo's lowercase-kebab-case file rule."""
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


def guess_label(stem):
    """'journal-3-page-5' -> ('Journal 3 page 5', None); 'harbour-2025' -> ('Harbour', 2025)."""
    year_match = re.search(r"(?:^|-)((?:19|20)\d\d)(?:-|$)", stem)
    year = int(year_match.group(1)) if year_match else None
    words = re.sub(r"(?:^|-)(?:19|20)\d\d(?=-|$)", "", stem).replace("-", " ").strip()
    return (words[:1].upper() + words[1:]) or stem, year


def clean_photo(path, dry_run):
    """Strip metadata, turn upright, shrink. Returns (final path, width, height)."""
    target = path.with_name(kebab(path.stem) + path.suffix.lower().replace(".jpeg", ".jpg"))
    with Image.open(path) as image:
        had_metadata = bool(image.info.get("exif")) or bool(image.getexif())
        colour_profile = image.info.get("icc_profile")  # read it now, from the original file
        upright = ImageOps.exif_transpose(image)       # apply the EXIF rotation to the pixels
        too_big = max(upright.size) > MAX_SIDE
        if too_big:
            upright.thumbnail((MAX_SIDE, MAX_SIDE))    # keeps the shape, only ever shrinks
        width, height = upright.size
    # Saved AFTER the `with` closes the original file: Windows won't overwrite a file that's still open.
    # (exif_transpose returned a separate, fully loaded copy, so the pixels are still here)
    if dry_run or not (had_metadata or too_big or target != path):
        return target, width, height
    # Saving a NEW image writes only what we pass: no exif= means no EXIF, no xmp= means no XMP.
    # icc_profile= puts back the one thing we want kept (None for photos that had none)
    if target.suffix == ".jpg":
        # A profile only fits the pixels it describes. convert("RGB") changes CMYK (some scanners)
        # or greyscale pixels into RGB, and their old profile would then be wrong: drop it for those
        rgb_profile = colour_profile if upright.mode in ("RGB", "RGBA") else None
        upright.convert("RGB").save(target, quality=JPEG_QUALITY, optimize=True, progressive=True,
                                    icc_profile=rgb_profile)
    else:
        upright.save(target, optimize=True, icc_profile=colour_profile)
    if target != path:
        path.unlink()                                  # the renamed copy replaces the original
    print(f"  cleaned  {target.name}  ({width} x {height}"
          f"{', metadata stripped' if had_metadata else ''}{', shrunk' if too_big else ''})")
    return target, width, height


def clean_folder(folder, dry_run, force=False):
    """--clean <folder>: the same strip/upright/shrink for photos that aren't art (About, CAD...).
    Writes no JSON; prints each size, because the HTML's width/height attributes need it."""
    folder = (ROOT / folder).resolve()
    if not folder.is_dir():
        sys.exit(f"No such folder: {folder}")
    for path in sorted(folder.iterdir()):
        if path.suffix.lower() in IMAGE_TYPES and not is_copy(path):
            final, width, height = clean_photo(path, dry_run)
            src = final.relative_to(ROOT).as_posix()
            widths = make_copies(final, dry_run, force) if final.exists() else []
            # The lines to paste into the <img> tag: the size, and the copies for srcset (README, About)
            srcset = ", ".join([f"{copy_path(Path(src), w).as_posix()} {w}w" for w in widths] + [f"{src} {width}w"])
            print(f"  {src}   width=\"{width}\" height=\"{height}\"\n      srcset=\"{srcset}\"")
    report_orphan_copies(folder)


def main():
    dry_run = "--dry-run" in sys.argv
    force = "--force" in sys.argv            # rebuild every copy (see make_copies)
    if "--clean" in sys.argv:
        args = sys.argv[sys.argv.index("--clean") + 1:]
        if not args or args[0].startswith("--"):
            sys.exit("Usage: python tools/art.py --clean assets/images/about")
        clean_folder(args[0], dry_run, force)
        return
    ART_DIR.mkdir(parents=True, exist_ok=True)
    pieces = json.loads(DATA.read_text(encoding="utf-8")) if DATA.exists() else []
    by_src = {piece["src"]: piece for piece in pieces}
    found = []

    for path in sorted(ART_DIR.iterdir()):
        if path.suffix.lower() not in IMAGE_TYPES or is_copy(path):
            continue
        final, width, height = clean_photo(path, dry_run)
        widths = make_copies(final, dry_run, force) if final.exists() else []
        src = final.relative_to(ROOT).as_posix()       # relative path with "/" (CLAUDE.md: relative links)
        found.append(src)
        if src in by_src:
            # keep the owner's words, refresh only the size and the copies' widths
            by_src[src].update(w=width, h=height, widths=widths)
            continue
        title, year = guess_label(final.stem)
        by_src[src] = {
            "id": final.stem, "kind": "journal" if final.stem.startswith("journal") else "photo",
            "src": src, "w": width, "h": height, "widths": widths,
            "title": title, "detail": "", "year": year,
            "alt": f"TODO: describe {title}",          # alt text needs a human: what's IN the picture
        }
        print(f"  added    {src}  ->  \"{title}\"" + (f" ({year})" if year else ""))

    real_found = bool(found)
    kept = []
    for piece in by_src.values():
        if piece.get("placeholder"):
            if not real_found:
                kept.append(piece)                     # placeholders stay until real art exists
        elif piece["src"] in found or not piece["src"].startswith("assets/images/art/"):
            kept.append(piece)
        else:
            print(f"  dropped  {piece['src']}  (file is gone)")

    report_orphan_copies(ART_DIR)
    if dry_run:
        print(f"Dry run: {len(kept)} pieces would be listed. Nothing was written.")
        return
    # newline="\n": on Windows, Python would otherwise turn every \n into \r\n (CRLF), but the repo
    # stores LF (.gitattributes), so the file would look changed on every run
    text = json.dumps(kept, indent=2, ensure_ascii=False)
    # indent=2 puts every number of a list on its own line; "widths": [400, 600, 800] reads better on one
    text = re.sub(r"\[\s+([\d,\s]+?)\s+\]", lambda m: "[" + ", ".join(m.group(1).split()).replace(",,", ",") + "]", text)
    DATA.write_text(text + "\n", encoding="utf-8", newline="\n")
    todo = sum(1 for piece in kept if str(piece.get("alt", "")).startswith("TODO"))
    print(f"Wrote {DATA.relative_to(ROOT).as_posix()}: {len(kept)} pieces."
          + (f" {todo} still need a title check and alt text (search for TODO)." if todo else ""))


if __name__ == "__main__":
    main()
