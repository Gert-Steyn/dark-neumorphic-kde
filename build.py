#!/usr/bin/env python3
"""Generate the Neu Dark KDE Plasma 6 theme into ./dist (see README.md).

All colours and shadow recipes live in neu/tokens.py and neu/svg.py; edit those and rebuild.
"""
import io
import shutil
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).parent
sys.path.insert(0, str(ROOT))
from neu import aurorae, colorscheme, kvantum, lookandfeel, plasma, tokens as T  # noqa: E402

DIST = ROOT / "dist"


def write(rel, data):
    p = DIST / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(data, bytes):
        p.write_bytes(data)
    else:
        p.write_text(data)


def previews():
    """Global-theme thumbnails from screenshots/desktop.png (or a fresh tools/preview.sh render)."""
    for src in (ROOT / "screenshots" / "desktop.png", ROOT / "preview" / "desktop.png"):
        if src.exists():
            break
    else:
        return None, None
    im = Image.open(src).convert("RGB")
    small = io.BytesIO()
    im.resize((600, int(600 * im.height / im.width)), Image.LANCZOS).save(small, "PNG")
    full = io.BytesIO()
    im.save(full, "JPEG", quality=90)
    return small.getvalue(), full.getvalue()


def main():
    if DIST.exists():
        shutil.rmtree(DIST)
    scheme = colorscheme.build()
    write(f"color-schemes/{T.ID}.colors", scheme)
    for rel, text in plasma.build().items():
        write(f"plasma/desktoptheme/{T.ID}/{rel}", text)
    write(f"plasma/desktoptheme/{T.ID}/colors", scheme)
    for rel, text in aurorae.build().items():
        write(f"aurorae/themes/{T.ID}/{rel}", text)
    for rel, text in kvantum.build().items():
        write(f"Kvantum/{T.ID}/{rel}", text)
    text, binary = lookandfeel.build(None)
    for rel, data in {**text, **binary}.items():
        write(rel, data)
    small, full = previews()
    if small:
        base = f"plasma/look-and-feel/{lookandfeel.LNF_ID}/contents/previews"
        write(f"{base}/preview.png", small)
        write(f"{base}/fullscreenpreview.jpg", full)
    n = sum(1 for p in DIST.rglob("*") if p.is_file())
    print(f"built {n} files into {DIST}")


if __name__ == "__main__":
    main()
