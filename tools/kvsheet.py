#!/usr/bin/env python3
"""Contact sheet for the Kvantum SVG: assembles 9-slice frames with QSvgRenderer (what Kvantum uses)."""
import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QGuiApplication, QImage, QPainter
from PySide6.QtSvg import QSvgRenderer

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
svg = os.path.join(here, "dist/Kvantum/NeuDark/NeuDark.svg")
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "preview/kvantum.png")
app = QGuiApplication([])
r = QSvgRenderer(svg)
missing = []


def el(p, eid, rect):
    if not r.elementExists(eid):
        missing.append(eid)
        return
    if rect.width() <= 0 or rect.height() <= 0:
        return  # a zero-size target makes QSvgRenderer scale to infinity (Kvantum skips these too)
    r.render(p, eid, rect)


def frame(p, base, x, y, w, h, fw):
    t, rt, b, l = fw
    el(p, f"{base}-topleft", QRectF(x, y, l, t)); el(p, f"{base}-top", QRectF(x + l, y, w - l - rt, t))
    el(p, f"{base}-topright", QRectF(x + w - rt, y, rt, t)); el(p, f"{base}-left", QRectF(x, y + t, l, h - t - b))
    el(p, base, QRectF(x + l, y + t, w - l - rt, h - t - b)); el(p, f"{base}-right", QRectF(x + w - rt, y + t, rt, h - t - b))
    el(p, f"{base}-bottomleft", QRectF(x, y + h - b, l, b)); el(p, f"{base}-bottom", QRectF(x + l, y + h - b, w - l - rt, b))
    el(p, f"{base}-bottomright", QRectF(x + w - rt, y + h - b, rt, b))


cfg = open(svg.replace(".svg", ".kvconfig")).read()


def fw(section):
    blk = cfg.split(f"[{section}]")[1].split("\n[")[0]
    get = lambda k: float(blk.split(f"frame.{k}=")[1].split("\n")[0])
    return get("top"), get("right"), get("bottom"), get("left")


S = 2
img = QImage(900 * S, 520 * S, QImage.Format_ARGB32_Premultiplied)
img.fill(QColor("#292c31"))
p = QPainter(img)
p.scale(S, S)
p.setRenderHint(QPainter.Antialiasing)
font = QFont("Noto Sans", 9)
p.setFont(font)


def label(x, y, text, color="#f4f5f7"):
    p.setPen(QColor(color))
    p.drawText(QRectF(x, y, 200, 20), Qt.AlignLeft | Qt.AlignVCenter, text)


x = 20
for i, st in enumerate(["normal", "focused", "pressed", "toggled", "disabled"]):
    frame(p, f"button-{st}", x + i * 120, 20, 108, 38, fw("PanelButtonCommand"))
    label(x + i * 120 + 14, 28, st)
frame(p, "button-default", x + 600, 20, 108, 38, fw("PanelButtonCommand"))
label(x + 614, 28, "Default", "#ffffff")
for i, st in enumerate(["normal", "focused", "pressed"]):
    frame(p, f"tbutton-{st}", x + i * 60, 72, 48, 34, fw("PanelButtonTool"))
for i, st in enumerate(["normal", "focused"]):
    frame(p, f"lineedit-{st}", x + 200 + i * 200, 70, 188, 36, fw("LineEdit"))
    label(x + 212 + i * 200, 78, "Search files…" if st == "normal" else "typing", "#9097a1")
# tabs
for i, st in enumerate(["toggled", "normal", "focused"]):
    frame(p, f"tab-{st}", x + i * 110, 124, 104, 34, fw("Tab"))
    label(x + 20 + i * 110, 130, ["Overview", "Details", "Hover"][i], "#ffffff" if i == 0 else "#9097a1")
# item view rows
frame(p, "common-normal", x + 360, 120, 260, 150, fw("GenericFrame"))
for i, st in enumerate(["normal", "focused", "toggled", "normal"]):
    frame(p, f"itemview-{st}", x + 368, 128 + i * 32, 244, 30, fw("ItemView"))
    label(x + 380, 133 + i * 32, ["Documents", "Downloads (hover)", "Pictures (selected)", "Music"][i])
# header
for i in range(3):
    frame(p, "header-normal", x + 640 + i * 76, 120, 76, 28, fw("HeaderSection"))
    label(x + 650 + i * 76, 124, ["Name", "Size", "Date"][i], "#9097a1")
# indicators
y = 180
for i, st in enumerate(["normal", "focused", "pressed", "disabled"]):
    el(p, f"checkbox-{st}", QRectF(x + i * 28, y, 18, 18))
    el(p, f"checkbox-checked-{st}", QRectF(x + i * 28, y + 28, 18, 18))
    el(p, f"radio-{st}", QRectF(x + 130 + i * 28, y, 18, 18))
    el(p, f"radio-checked-{st}", QRectF(x + 130 + i * 28, y + 28, 18, 18))
el(p, "checkbox-tristate-normal", QRectF(x + 112, y, 18, 18))
for i, a in enumerate(["down", "up", "left", "right"]):
    el(p, f"arrow-{a}-normal", QRectF(x + 260 + i * 22, y, 18, 18))
    el(p, f"arrow-{a}-focused", QRectF(x + 260 + i * 22, y + 28, 18, 18))
# slider + progress
y = 300
frame(p, "slider-normal", x, y, 300, 6, fw("Slider"))
frame(p, "slider-toggled", x, y, 190, 6, fw("Slider"))
el(p, "slidercursor-normal", QRectF(x + 178, y - 9, 24, 24))
frame(p, "slider-normal", x, y + 40, 300, 6, fw("Slider"))
frame(p, "slider-toggled", x, y + 40, 90, 6, fw("Slider"))
el(p, "slidercursor-pressed", QRectF(x + 78, y + 31, 24, 24))
frame(p, "progress-normal", x, y + 80, 300, 8, fw("Progressbar"))
frame(p, "progress-pattern-normal", x, y + 80, 210, 8, fw("ProgressbarContents"))
# scrollbar
frame(p, "scrollbargroove-normal", x + 330, y - 10, 10, 120, fw("ScrollbarGroove"))
frame(p, "scrollbarslider-normal", x + 330, y + 10, 10, 50, fw("ScrollbarSlider"))
frame(p, "scrollbargroove-normal", x + 350, y - 10, 10, 120, fw("ScrollbarGroove"))
frame(p, "scrollbarslider-focused", x + 350, y + 40, 10, 50, fw("ScrollbarSlider"))
# group box
frame(p, "group-normal", x + 640, 170, 220, 120, fw("GroupBox"))
label(x + 656, 180, "GROUP", "#9097a1")
# menu
mf = fw("Menu")
frame(p, "menu-normal", x + 400 - mf[3], 300 - mf[0], 200 + mf[1] + mf[3], 150 + mf[0] + mf[2], mf)
for i, st in enumerate(["normal", "focused", "normal", "normal"]):
    frame(p, f"menuitem-{st}", x + 406, 306 + i * 34, 188, 30, fw("MenuItem"))
    label(x + 420, 311 + i * 34, ["New Tab", "Open… (hover)", "Save", "Quit"][i])
tf = fw("ToolTip")
frame(p, "tooltip-normal", x + 660 - tf[3], 330 - tf[0], 160 + tf[1] + tf[3], 34 + tf[0] + tf[2], tf)
label(x + 676, 337, "Tooltip")
p.end()
os.makedirs(os.path.dirname(out), exist_ok=True)
img.save(out)
print("missing:", sorted(set(missing)) or "none")
print("wrote", out)
