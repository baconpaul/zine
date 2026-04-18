#!/usr/bin/env python3
"""Generate 8 example zine pages as both PNG and SVG (8.5 × 11 aspect ratio)."""

from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

OUT_DIR = Path(__file__).parent
WIDTH, HEIGHT = 850, 1100

# (page number, background RGB, hatch RGB, hatch style)
PAGES = [
    (1, (255, 242, 220), (210, 155,  90), 'horizontal'),
    (2, (220, 235, 255), ( 80, 130, 210), 'vertical'),
    (3, (220, 255, 225), ( 60, 160,  80), 'diagonal_fwd'),
    (4, (255, 220, 255), (175,  75, 175), 'diagonal_bwd'),
    (5, (255, 255, 210), (170, 155,  40), 'grid'),
    (6, (215, 255, 255), ( 40, 155, 175), 'crosshatch'),
    (7, (255, 218, 218), (195,  70,  70), 'dots'),
    (8, (238, 228, 255), (120,  70, 200), 'diamond'),
]


def draw_hatch(
    draw: ImageDraw.ImageDraw,
    style: str,
    color: tuple,
    spacing: int = 50,
) -> None:
    w, h, lw = WIDTH, HEIGHT, 2

    if style == 'horizontal':
        for y in range(0, h, spacing):
            draw.line([(0, y), (w, y)], fill=color, width=lw)

    elif style == 'vertical':
        for x in range(0, w, spacing):
            draw.line([(x, 0), (x, h)], fill=color, width=lw)

    elif style == 'diagonal_fwd':
        for d in range(-h, w + h, spacing):
            draw.line([(d, 0), (d + h, h)], fill=color, width=lw)

    elif style == 'diagonal_bwd':
        for d in range(-h, w + h, spacing):
            draw.line([(d + h, 0), (d, h)], fill=color, width=lw)

    elif style == 'grid':
        for y in range(0, h, spacing):
            draw.line([(0, y), (w, y)], fill=color, width=lw)
        for x in range(0, w, spacing):
            draw.line([(x, 0), (x, h)], fill=color, width=lw)

    elif style == 'crosshatch':
        for d in range(-h, w + h, spacing):
            draw.line([(d, 0), (d + h, h)], fill=color, width=lw)
            draw.line([(d + h, 0), (d, h)], fill=color, width=lw)

    elif style == 'dots':
        r = 4
        for y in range(spacing // 2, h, spacing):
            for x in range(spacing // 2, w, spacing):
                draw.ellipse([(x - r, y - r), (x + r, y + r)], fill=color)

    elif style == 'diamond':
        r = spacing // 2
        for row_i, y in enumerate(range(0, h + spacing, spacing)):
            x_offset = (spacing // 2) if row_i % 2 else 0
            for x in range(-spacing // 2 + x_offset, w + spacing, spacing):
                draw.polygon(
                    [(x, y - r), (x + r, y), (x, y + r), (x - r, y)],
                    fill=color,
                )


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        '/System/Library/Fonts/Helvetica.ttc',
        '/System/Library/Fonts/Arial.ttf',
        '/Library/Fonts/Arial Bold.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',
        '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf',
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except (OSError, IOError):
            continue
    # Pillow 10+ default font supports a size argument
    try:
        return ImageFont.load_default(size=size)
    except TypeError:
        return ImageFont.load_default()


def make_page(number: int, bg: tuple, hatch_color: tuple, style: str) -> Image.Image:
    img = Image.new('RGB', (WIDTH, HEIGHT), bg)
    draw = ImageDraw.Draw(img)

    draw_hatch(draw, style, hatch_color)

    font = load_font(420)
    text = str(number)
    bbox = draw.textbbox((0, 0), text, font=font)
    tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]
    tx = (WIDTH  - tw) / 2 - bbox[0]
    ty = (HEIGHT - th) / 2 - bbox[1]

    # Soft drop shadow
    draw.text((tx + 8, ty + 8), text, font=font, fill=(0, 0, 0, 50))
    # Number in dark ink
    draw.text((tx, ty), text, font=font, fill=(25, 25, 25))

    return img


def rgb_hex(t: tuple) -> str:
    return '#{:02x}{:02x}{:02x}'.format(*t)


def svg_pattern(style: str, color: str, spacing: int = 50) -> str:
    s = spacing
    lw = 2
    h = s  # pattern tile height = spacing

    if style == 'horizontal':
        tile = f'<line x1="0" y1="0" x2="{s}" y2="0" stroke="{color}" stroke-width="{lw}"/>'
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'vertical':
        tile = f'<line x1="0" y1="0" x2="0" y2="{s}" stroke="{color}" stroke-width="{lw}"/>'
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'diagonal_fwd':
        # / diagonal — use patternTransform so the line tiles seamlessly
        tile = f'<line x1="0" y1="{s}" x2="{s}" y2="0" stroke="{color}" stroke-width="{lw}"/>'
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'diagonal_bwd':
        tile = f'<line x1="0" y1="0" x2="{s}" y2="{s}" stroke="{color}" stroke-width="{lw}"/>'
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'grid':
        tile = (
            f'<line x1="0" y1="0" x2="{s}" y2="0" stroke="{color}" stroke-width="{lw}"/>'
            f'<line x1="0" y1="0" x2="0" y2="{s}" stroke="{color}" stroke-width="{lw}"/>'
        )
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'crosshatch':
        tile = (
            f'<line x1="0" y1="{s}" x2="{s}" y2="0" stroke="{color}" stroke-width="{lw}"/>'
            f'<line x1="0" y1="0" x2="{s}" y2="{s}" stroke="{color}" stroke-width="{lw}"/>'
        )
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'dots':
        r = 4
        tile = f'<circle cx="{s//2}" cy="{s//2}" r="{r}" fill="{color}"/>'
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    elif style == 'diamond':
        r = s // 2
        pts = f'0,{r} {r},0 {s},{r} {r},{s}'
        tile = f'<polygon points="{pts}" fill="{color}"/>'
        return f'<pattern id="hatch" width="{s}" height="{s}" patternUnits="userSpaceOnUse">{tile}</pattern>'

    return ''


def make_svg_page(number: int, bg: tuple, hatch_color: tuple, style: str) -> str:
    w, h = WIDTH, HEIGHT
    bg_hex = rgb_hex(bg)
    hatch_hex = rgb_hex(hatch_color)
    pattern = svg_pattern(style, hatch_hex)

    # Font size chosen to fill ~38% of the width
    font_size = 380
    # Approximate centre — SVG dominant-baseline centres vertically
    cx, cy = w / 2, h / 2

    return f'''<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg"
     width="{w}" height="{h}" viewBox="0 0 {w} {h}">
  <defs>
    {pattern}
  </defs>
  <rect width="{w}" height="{h}" fill="{bg_hex}"/>
  <rect width="{w}" height="{h}" fill="url(#hatch)"/>
  <!-- drop shadow -->
  <text x="{cx + 8}" y="{cy + 8}"
        font-family="Helvetica, Arial, sans-serif" font-size="{font_size}"
        font-weight="bold" text-anchor="middle" dominant-baseline="central"
        fill="rgba(0,0,0,0.18)">{number}</text>
  <!-- number -->
  <text x="{cx}" y="{cy}"
        font-family="Helvetica, Arial, sans-serif" font-size="{font_size}"
        font-weight="bold" text-anchor="middle" dominant-baseline="central"
        fill="#191919">{number}</text>
</svg>
'''


def main() -> None:
    for number, bg, hatch_color, style in PAGES:
        img = make_page(number, bg, hatch_color, style)
        png_out = OUT_DIR / f'page{number}.png'
        img.save(png_out)
        print(f"Saved {png_out}")

        svg_out = OUT_DIR / f'page{number}.svg'
        svg_out.write_text(make_svg_page(number, bg, hatch_color, style), encoding='utf-8')
        print(f"Saved {svg_out}")


if __name__ == '__main__':
    main()
