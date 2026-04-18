#!/usr/bin/env python3
"""
make_zine.py — Arrange 8 images into a printable single-sheet foldable zine.

Usage:
    python scripts/make_zine.py [--no-foldlines] page1.png page2.png ... page8.png output.pdf

Accepts .png, .jpg / .jpeg, and .svg (requires cairosvg: pip install cairosvg).

Layout printed on one side of a portrait 8.5 × 11 sheet (2 columns × 4 rows):

    ┌──────────┬──────────┐  ← top of sheet
    │  p2  CW  │  p1  CCW │
    ├──────────┼──────────┤
    │  p3  CW  │  p8  CCW │
    ├──────────┼──────────┤
    │  p4  CW  │  p7  CCW │
    ├──────────┼──────────┤
    │  p5  CW  │  p6  CCW │
    └──────────┴──────────┘  ← bottom of sheet

    Left column  (CW 90°):  bottom of each image faces the left  (outer) edge.
    Right column (CCW 90°): bottom of each image faces the right (outer) edge.

Assembly:
    1. Print on one side.
    2. Fold in half vertically (left edge meets right edge).
    3. Fold in half twice horizontally.
    4. You now hold an 8-page mini zine; page 1 is the cover.
"""

import argparse
import io
import sys
from pathlib import Path

from PIL import Image
from reportlab.lib.pagesizes import letter
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas

# (col, row, 0-based page index, PIL rotation degrees)
# PIL: positive angle = counterclockwise, negative = clockwise
LAYOUT = [
    # Left column — CW 90° (bottom faces left / outer edge)
    (0, 0, 1, -90),   # page 2
    (0, 1, 2, -90),   # page 3
    (0, 2, 3, -90),   # page 4
    (0, 3, 4, -90),   # page 5
    # Right column — CCW 90° (bottom faces right / outer edge)
    (1, 0, 0,  90),   # page 1
    (1, 1, 7,  90),   # page 8
    (1, 2, 6,  90),   # page 7
    (1, 3, 5,  90),   # page 6
]


def load_image(path: Path) -> Image.Image:
    if path.suffix.lower() == '.svg':
        try:
            import cairosvg
        except ImportError:
            sys.exit(
                "SVG support requires cairosvg.  Install it with:\n"
                "  pip install cairosvg\n"
                f"Cannot load: {path}"
            )
        data = cairosvg.svg2png(url=str(path.resolve()))
        return Image.open(io.BytesIO(data))
    return Image.open(path)


def to_rgb(img: Image.Image) -> Image.Image:
    if img.mode == 'RGB':
        return img
    if img.mode in ('RGBA', 'LA', 'PA'):
        bg = Image.new('RGB', img.size, (255, 255, 255))
        bg.paste(img.convert('RGBA'), mask=img.convert('RGBA').split()[3])
        return bg
    return img.convert('RGB')


def make_zine(image_paths: list[Path], output_path: Path, fold_lines: bool = True) -> None:
    if len(image_paths) != 8:
        sys.exit(f"Expected 8 images, got {len(image_paths)}.")

    images = [to_rgb(load_image(p)) for p in image_paths]

    page_w, page_h = letter   # 612 × 792 pts  (8.5 × 11 in)
    col_w = page_w / 2        # 306 pts
    row_h = page_h / 4        # 198 pts

    c = canvas.Canvas(str(output_path), pagesize=letter)

    for col, row, idx, rotation in LAYOUT:
        img = images[idx].rotate(rotation, expand=True)

        iw, ih = img.size
        scale = min(col_w / iw, row_h / ih)
        draw_w, draw_h = iw * scale, ih * scale

        # ReportLab origin is bottom-left; row 0 is the topmost visual row.
        cell_x = col * col_w
        cell_y = page_h - (row + 1) * row_h
        x = cell_x + (col_w - draw_w) / 2
        y = cell_y + (row_h - draw_h) / 2

        buf = io.BytesIO()
        img.save(buf, format='PNG')
        buf.seek(0)
        c.drawImage(ImageReader(buf), x, y, width=draw_w, height=draw_h)

    if fold_lines:
        c.setStrokeColorRGB(0.7, 0.7, 0.7)
        c.setDash(6, 4)
        c.setLineWidth(0.5)
        c.line(page_w / 2, 0, page_w / 2, page_h)
        for i in range(1, 4):
            c.line(0, i * row_h, page_w, i * row_h)

    c.save()
    print(f"Written: {output_path}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description='Arrange 8 images into a printable single-sheet zine.'
    )
    parser.add_argument('images', nargs=8, metavar='PAGE',
                        help='Page images in reading order (1=cover … 8=back)')
    parser.add_argument('output', metavar='OUTPUT.pdf')
    parser.add_argument('--no-foldlines', action='store_true',
                        help='Omit the dashed fold guides from the PDF')
    args = parser.parse_args()

    paths = [Path(p) for p in args.images]
    for p in paths:
        if not p.exists():
            sys.exit(f"File not found: {p}")

    make_zine(paths, Path(args.output), fold_lines=not args.no_foldlines)


if __name__ == '__main__':
    main()
