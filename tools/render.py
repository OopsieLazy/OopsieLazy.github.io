"""Centre CAD renders on a square, all at the same size (owner, 2026-11-27: "object should be
centered, goes for all images"). Runs on your computer, never on the site. Needs Pillow
(pip install Pillow), like tools/art.py.

    python tools/render.py assets/images/parametric-funnel/funnel-render.png
    python tools/render.py assets/images/*.png          (several at once)

For each render it:
  1. finds the part: every pixel lighter than the background colour (read from the four corners),
     much darker, or coloured. A ground shadow is only a little darker and plain grey, so it
     doesn't pull the centre off (part_box below)
  2. puts the part in the middle of a square, its longer side 80% of the square, so every project
     looks the same size (70% until 2026-11-29, when nothing on the site cropped renders to 4:3 any more)
  3. fills the rest with the same background colour, so white renders stay white, grey stay grey
  4. never enlarges: a small render gets a smaller square instead of a blurry big one, and never
     reaches past an edge of the render where a shadow runs off it (the shadow would end in a hard
     line there): the part fills a little more than 80% instead
  5. writes a 512 px copy next to it (<name>-small.png) for the carousel, the project list, Home's tiles and the gallery buttons.
     A 1600 px picture shrunk to a 200 px sheet while it spins looks jagged ("pixelly") on thin
     parts like the funnel's spout; a copy already near the size it's shown at stays smooth

The render is overwritten (git keeps the old one). It prints the lines for data/projects.json (the cover, and a gallery picture),
and a WARNING when the render needs redoing in Fusion: the part runs off the picture's edge, or it's
so small in the frame that the square comes out under 1600 px (zoom in before capturing).
Running it again on a render it already centred is safe: it just re-centres at the current FILL.
"""
import sys
from pathlib import Path

try:
    from PIL import Image, ImageChops
except ImportError:
    sys.exit("Pillow is missing: pip install Pillow")

FILL = 0.80        # the part's longer side, as a share of the square
MAX_SIDE = 1600    # the square never gets bigger than this (README: renders are 1600 x 1600)
SMALL_SIDE = 512   # the carousel copy: about twice the biggest sheet, so it's sharp on phones too
THRESHOLD = 60     # how much DARKER than the background a pixel must be to count as the part (0-255)
LIGHTER = 4        # how much LIGHTER: any amount, since a shadow is never lighter (4 skips rounding noise)
COLOUR = 24        # how far apart R, G and B must be: a shadow is plain grey, a blue or red part isn't


def background(image):
    """The median of the four corner pixels: the backdrop colour."""
    w, h = image.size
    corners = [image.getpixel(p) for p in ((2, 2), (w - 3, 2), (2, h - 3), (w - 3, h - 3))]
    return tuple(sorted(c[i] for c in corners)[1] for i in range(3))  # middle-ish value per channel


def edge_is_clean(image, bg, side):
    """True when the render's outermost line of pixels on that side is all backdrop colour (no
    shadow or part touching it). ImageChops.difference is 0 where two pictures match, so the
    largest difference along the line tells whether anything differs"""
    w, h = image.size
    line = {"left": (0, 0, 1, h), "right": (w - 1, 0, w, h), "top": (0, 0, w, 1), "bottom": (0, h - 1, w, h)}[side]
    strip = image.crop(line)
    diff = ImageChops.difference(strip, Image.new("RGB", strip.size, bg))
    return max(high for _, high in diff.getextrema()) <= LIGHTER


def part_box(image, bg):
    """The smallest box around the part, leaving out its ground shadow.
    A pixel is part of the part when ANY of these is true:
      - it's lighter than the background (a white part on grey 178 is only 5 to 50 lighter, so the old
        single "differs by 60" rule missed it and cut off the parallettes' white bar, owner 2026-11-29)
      - it's much darker than the background (black parts; a soft shadow is only 15 to 45 darker)
      - it's coloured (a shadow is plain grey; a blue or bronze part isn't)
    Each test makes a black-and-white mask with point(); lighter() keeps white wherever any mask is
    white; getbbox() finds the box around the white. No numpy needed"""
    r, g, b = image.split()
    lighter = [band.point(lambda v, c=c: 255 if v > c + LIGHTER else 0) for band, c in zip((r, g, b), bg)]
    grey_bg = round(sum(bg) / 3)
    darker = image.convert("L").point(lambda v: 255 if grey_bg - v > THRESHOLD else 0)
    # How colourful: the gap between the strongest and weakest of R, G, B (0 for any grey)
    spread = ImageChops.subtract(ImageChops.lighter(ImageChops.lighter(r, g), b),
                                 ImageChops.darker(ImageChops.darker(r, g), b))
    coloured = spread.point(lambda v: 255 if v > COLOUR else 0)
    mask = darker
    for other in (*lighter, coloured):
        mask = ImageChops.lighter(mask, other)
    return mask.getbbox()


def centre(path):
    image = Image.open(path).convert("RGB")
    bg = background(image)
    box = part_box(image, bg)
    if not box:
        print(f"  skipped  {path}: no part found (is the background one plain colour?)")
        return
    left, top, right, bottom = box
    part_w, part_h = right - left, bottom - top
    # A part that touches the picture's edge was cut off in Fusion: centring can't bring it back
    if left <= 1 or top <= 1 or right >= image.width - 1 or bottom >= image.height - 1:
        print(f"  WARNING  {path}: the part runs off the edge of the picture. Re-render it with all of it in view.")
    longest = max(part_w, part_h)
    cx, cy = left + part_w / 2, top + part_h / 2           # the part's middle, in the render's pixels
    # The square, measured in the render's own pixels: big enough that the part is FILL of it...
    crop = longest / FILL
    # ...but never past an edge of the render where a shadow (or the part) runs off it. Beyond the
    # render there's only backdrop colour, so that shadow would end in a hard straight line (owner,
    # 2026-11-29: the parallettes' shadow "cut off"). An edge that's pure backdrop is fine to go past:
    # the added grey matches it exactly. room = the biggest square around the part's middle that
    # stays inside every "dirty" edge; when it's smaller, the part simply fills a bit more than FILL
    distances = {"left": cx, "right": image.width - cx, "top": cy, "bottom": image.height - cy}
    dirty = [distances[side] for side in distances if not edge_is_clean(image, bg, side)]
    if dirty:
        crop = max(longest, min(crop, 2 * min(dirty)))
    # Cut that square out (the bits outside the render get the backdrop colour), then shrink it to
    # MAX_SIDE if it's bigger. Never enlarged
    half = crop / 2
    square = Image.new("RGB", (round(crop), round(crop)), bg)
    square.paste(image, (round(half - cx), round(half - cy)))
    side = min(MAX_SIDE, square.width)
    if side < square.width:
        square = square.resize((side, side), Image.LANCZOS)
    square.save(path, optimize=True)
    # Only when the PART is small (under 90% of the size it should be). A big part near the render's
    # edge also gives a smaller square, but zooming in wouldn't help that one
    if side < MAX_SIDE and longest < 0.9 * MAX_SIDE * FILL:
        print(f"  WARNING  {path}: the part is only {longest} px across, so the square is {side} px, not {MAX_SIDE}."
              f" Zoom in in Fusion until it is about {round(MAX_SIDE * FILL)} px (it fills most of the window).")

    small = square.resize((SMALL_SIDE, SMALL_SIDE), Image.LANCZOS) if side > SMALL_SIDE else square
    small_path = path.with_name(path.stem + "-small" + path.suffix)
    small.save(small_path, optimize=True)
    print(f"  centred  {path.as_posix()}  ({side} x {side}, background {bg})")
    print(f'    cover:   "image": "{path.as_posix()}",  "thumb": "{small_path.as_posix()}",')
    # Every picture in "images" names its small copy too: the gallery's 64px buttons show it (1.75)
    print(f'    gallery: {{"src": "{path.as_posix()}", "thumb": "{small_path.as_posix()}", "alt": "...", "kind": "cad", "caption": "..."}}')


def main():
    files = [Path(arg) for arg in sys.argv[1:] if not arg.startswith("-")]
    if not files:
        sys.exit("Usage: python tools/render.py assets/images/<id>/<render>.png")
    for path in files:
        if path.stem.endswith("-small"):
            continue                                # never re-process a carousel copy
        centre(path)


if __name__ == "__main__":
    main()
