"""Polish the job-site photos for the web.

Reads assets/img/original/*.jpg, crops away most of the bare dirt / house-wrap,
lifts contrast and color a touch, sharpens, and writes WebP at two widths.

    python3 tools/polish_photos.py
"""
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "assets/img/original"
OUT = ROOT / "assets/img/photos"

# original file -> (web name, crop box as (top, bottom) in source pixels)
PHOTOS = {
    "8.jpg":  ("wood-look-modern-doors",    (0, 1360)),
    "2.jpg":  ("almond-carriage-gable",     (60, 1180)),
    "5.jpg":  ("walnut-raised-panel-pair",  (300, 1400)),
    "10.jpg": ("black-glass-modern",        (230, 1300)),
    "6.jpg":  ("charcoal-flush-side-lites", (250, 1290)),
    "1.jpg":  ("white-carriage-detached",   (230, 1260)),
    "9.jpg":  ("black-shop-walnut-doors",   (0, 1240)),
    "7.jpg":  ("pole-building-white-door",  (300, 1360)),
    "4.jpg":  ("red-barn-commercial",       (250, 1760)),
    "3.jpg":  ("red-barn-door-and-entry",   (0, 1700)),
    # from the Facebook page (Sept 20 post)
    "fb-wood-triple.jpg": ("wood-look-triple-garage", (190, 1250)),
    # from Taden, Nov 30 2026 email (Drive links)
    "td-3392.jpg": ("white-carriage-strap-hinges", (0, 1360)),
    "td-2588.jpg": ("white-x-brace-carriage", (387, 1667)),
    "td-2950.jpg": ("cedar-flush-triple", (217, 1367)),
    "td-3375.jpg": ("walnut-carriage-blue-siding", (326, 1356)),
    "td-3379.jpg": ("black-flush-side-windows", (163, 1640)),
    "td-2778.jpg": ("walnut-barn-door", (163, 1682)),
    "td-3385.jpg": ("almond-raised-panel-new-build", (358, 1356)),
    "td-3365.jpg": ("black-shop-commercial-triple", (230, 1250)),
    "td-2915.jpg": ("black-pole-building-pair", (0, 239, 1985, 1139)),
}


def crop_box(im, box):
    """(top, bottom) keeps the full width; (left, top, right, bottom) also trims the sides."""
    if len(box) == 2:
        return (0, box[0], im.width, min(box[1], im.height))
    return (box[0], box[1], min(box[2], im.width), min(box[3], im.height))


def polish(im: Image.Image) -> Image.Image:
    im = ImageOps.autocontrast(im, cutoff=0.4, preserve_tone=True)
    im = ImageEnhance.Contrast(im).enhance(1.06)
    im = ImageEnhance.Color(im).enhance(1.08)
    return im.filter(ImageFilter.UnsharpMask(radius=1.6, percent=55, threshold=3))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for src, (name, box) in PHOTOS.items():
        im = ImageOps.exif_transpose(Image.open(SRC / src)).convert("RGB")
        im = polish(im.crop(crop_box(im, box)))
        for w in (1600, 800):
            r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            r.save(OUT / f"{name}-{w}.webp", "WEBP", quality=80, method=6)
        print(f"{src:7} -> {name}  {im.width}x{im.height}")
    before_after()
    # The social share image is made by tools/share_card.py


def before_after():
    """Aug 2 Facebook before/after (phone story frames): crop the photo band below his
    BEFORE/After label boxes. Shown with a Before/After toggle, so no alignment needed."""
    box = (0, 800, 1152, 1290)
    for name, src in (("before-after-before", "fb-ba-b.jpg"), ("before-after-after", "fb-ba-a.jpg")):
        im = polish(Image.open(SRC / src).convert("RGB").crop(box))
        for w in (1152, 700):
            r = im if im.width <= w else im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
            r.save(OUT / f"{name}-{w}.webp", "WEBP", quality=82, method=6)
        print("before/after ->", name, im.size)


if __name__ == "__main__":
    main()
