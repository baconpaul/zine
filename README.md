# zine

A Python script that lays out 8 portrait images onto a single 8.5 × 11 sheet for printing as a foldable mini zine — like the ones described at the [ICA Boston mini zine guide](https://www.icaboston.org/articles/make-your-own-mini-zine/).

## How it works

`scripts/make_zine.py` takes 8 images (pages 1–8) and arranges them in a 2-column × 4-row grid on one side of a standard letter sheet.  Each image is rotated 90° so that after folding the sheet into a booklet all pages read the right way up.

```
┌──────────┬──────────┐  ← top of printed sheet
│  p2  CW  │  p1  CCW │
├──────────┼──────────┤
│  p3  CW  │  p8  CCW │
├──────────┼──────────┤
│  p4  CW  │  p7  CCW │
├──────────┼──────────┤
│  p5  CW  │  p6  CCW │
└──────────┴──────────┘  ← bottom of printed sheet
```

Left column rotated CW 90° (bottom faces the left / outer edge).  
Right column rotated CCW 90° (bottom faces the right / outer edge).

Dashed fold guides are printed on the sheet.

## Assembly

1. Print the PDF on one side of a letter sheet.
2. Fold in half **vertically** (left edge meets right edge).
3. Fold in half **horizontally** (top meets bottom).
4. Fold in half **horizontally** again.
5. You now hold an 8-page mini zine; page 1 is the cover.

## Setup

Run once to create a local virtual environment and install dependencies:

```bash
bash setup.sh
```

Then activate it at the start of each session:

```bash
source .zine_venv/bin/activate
```

## Usage

```bash
python scripts/make_zine.py \
    page1.png page2.png page3.png page4.png \
    page5.png page6.png page7.png page8.png \
    output.pdf
```

Input files can be `.png`, `.jpg` / `.jpeg`, or `.svg`.  
Pages must be supplied in reading order (1 = cover, 8 = back cover).

By default dashed fold guides are printed on the sheet.  Pass `--no-foldlines` to omit them for a clean final print:

```bash
python scripts/make_zine.py --no-foldlines page1.png ... page8.png output.pdf
```

## Example pages

The `examples/` directory contains a generator script and 8 pre-generated example pages — each is an 850 × 1100 px (8.5 × 11 aspect ratio) PNG with a large page number over a distinctive cross-hatch background.

Re-generate the examples:

```bash
python examples/make_examples.py
```

Build the example zine PDF:

```bash
python scripts/make_zine.py examples/page{1..8}.png examples/zine_example.pdf
```

## License

MIT — see [LICENSE](LICENSE).
