"""Shrink photos uploaded through the CMS so the website stays fast.

Run by .github/workflows/optimize-images.yml with the photos that a push ADDED
under images/ (existing photos are never touched). Arguments may be files or
folders. Photos wider or taller than MAX_SIDE are resized and JPEGs are re-saved
at good quality. EXIF data (including GPS location) is removed.
Files that are already small are left untouched.
"""
import sys
from pathlib import Path

from PIL import Image, ImageOps

MAX_SIDE = 1600
MAX_BYTES = 450_000
targets = []
for arg in sys.argv[1:] or ["images/uploads"]:
    p = Path(arg)
    targets += sorted(p.rglob("*")) if p.is_dir() else ([p] if p.is_file() else [])

changed = 0
for path in targets:
    if path.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
        continue
    size = path.stat().st_size
    with Image.open(path) as im:
        has_exif = bool(im.getexif())
        if max(im.size) <= MAX_SIDE and size <= MAX_BYTES and not has_exif:
            continue
        im = ImageOps.exif_transpose(im)  # keep the photo the right way up
        im.thumbnail((MAX_SIDE, MAX_SIDE), Image.LANCZOS)
        if path.suffix.lower() in {".jpg", ".jpeg"}:
            im.convert("RGB").save(path, "JPEG", quality=82, optimize=True, progressive=True)
        elif path.suffix.lower() == ".png":
            im.save(path, "PNG", optimize=True)
        else:
            im.save(path, "WEBP", quality=82)
    print(f"optimized {path}: {size} -> {path.stat().st_size} bytes")
    changed += 1

print(f"{changed} image(s) optimized")
