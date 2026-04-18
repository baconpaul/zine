#!/usr/bin/env bash
set -euo pipefail

VENV_DIR="$(dirname "$0")/.zine_venv"

echo "Creating virtual environment at $VENV_DIR..."
python3 -m venv "$VENV_DIR"

echo "Installing dependencies..."
"$VENV_DIR/bin/pip" install --upgrade pip
"$VENV_DIR/bin/pip" install Pillow reportlab cairosvg

echo ""
echo "Done. Activate with:"
echo "  source .zine_venv/bin/activate"
echo ""
echo "Then run:"
echo "  python scripts/make_zine.py page1.png ... page8.png output.pdf"
