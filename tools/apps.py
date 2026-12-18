#!/usr/bin/env python3
"""Render a Qt Widgets window with the real Kvantum engine and the theme in ./dist.

Uses a temporary config folder, so your own Kvantum settings are not used or changed.
Needs Kvantum and PySide6. Usage: tools/apps.py [out.png] [scale]
"""
import os
import subprocess
import sys
import tempfile

here = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(here, "preview", "apps.png")
scale = sys.argv[2] if len(sys.argv) > 2 else "1"

if os.environ.get("NEU_APPS_CHILD") != "1":
    # Re-run in a clean environment that points Kvantum at ./dist
    with tempfile.TemporaryDirectory() as cfg:
        os.makedirs(os.path.join(cfg, "Kvantum"))
        os.symlink(os.path.join(here, "dist", "Kvantum", "NeuDark"), os.path.join(cfg, "Kvantum", "NeuDark"))
        with open(os.path.join(cfg, "Kvantum", "kvantum.kvconfig"), "w") as fh:
            fh.write("[General]\ntheme=NeuDark\n")
        env = dict(os.environ, XDG_CONFIG_HOME=cfg, QT_QPA_PLATFORM="offscreen", QT_SCALE_FACTOR=scale,
                   NEU_APPS_CHILD="1")
        sys.exit(subprocess.call([sys.executable, os.path.abspath(__file__), out, scale], env=env))

from PySide6.QtCore import Qt  # noqa: E402
from PySide6.QtWidgets import (QApplication, QCheckBox, QComboBox, QFormLayout, QGroupBox, QHBoxLayout,  # noqa: E402
                               QLabel, QLineEdit, QListWidget, QListWidgetItem, QProgressBar, QPushButton,
                               QRadioButton, QSlider, QSpinBox, QTabWidget, QVBoxLayout, QWidget)
from PySide6.QtGui import QIcon  # noqa: E402

app = QApplication(sys.argv)
app.setStyle("kvantum")
if app.style().name().lower() != "kvantum":
    sys.exit("Kvantum style not available: install the kvantum package")
QIcon.setThemeSearchPaths(QIcon.themeSearchPaths() + ["/usr/share/icons", os.path.expanduser("~/.local/share/icons")])
QIcon.setThemeName("breeze-dark")

w = QWidget()
w.setWindowTitle("Settings")
w.resize(860, 520)
root = QHBoxLayout(w)
root.setContentsMargins(14, 14, 14, 14)
root.setSpacing(14)

nav = QListWidget()
nav.setFixedWidth(210)
for icon, name in (("preferences-desktop-theme", "Appearance"), ("preferences-desktop-sound", "Sound"),
                   ("preferences-system-network", "Network"), ("preferences-desktop-notification", "Notifications"),
                   ("preferences-system-power-management", "Power"), ("preferences-desktop-user", "Users")):
    nav.addItem(QListWidgetItem(QIcon.fromTheme(icon), name))
nav.setCurrentRow(1)
root.addWidget(nav)

right = QVBoxLayout()
right.setSpacing(12)
root.addLayout(right, 1)
search = QLineEdit()
search.setPlaceholderText("Search settings…")
search.setClearButtonEnabled(True)
right.addWidget(search)

tabs = QTabWidget()
right.addWidget(tabs, 1)
page = QWidget()
tabs.addTab(page, "Output")
tabs.addTab(QWidget(), "Input")
tabs.addTab(QWidget(), "Advanced")
pl = QVBoxLayout(page)
pl.setSpacing(12)

box = QGroupBox("Speakers")
form = QFormLayout(box)
form.setHorizontalSpacing(18)
form.setVerticalSpacing(12)
dev = QComboBox()
dev.addItems(["Built-in Audio Analog Stereo", "HDMI Output"])
form.addRow("Device", dev)
vol = QSlider(Qt.Horizontal)
vol.setValue(64)
form.addRow("Volume", vol)
bal = QSlider(Qt.Horizontal)
bal.setRange(-50, 50)
bal.setValue(0)
form.addRow("Balance", bal)
lat = QSpinBox()
lat.setSuffix(" ms")
lat.setRange(0, 500)
lat.setValue(40)
form.addRow("Latency", lat)
pl.addWidget(box)

opts = QHBoxLayout()
c1 = QCheckBox("Raise maximum volume")
c1.setChecked(True)
opts.addWidget(c1)
opts.addWidget(QCheckBox("Play feedback sound"))
pl.addLayout(opts)
radios = QHBoxLayout()
r1 = QRadioButton("Stereo")
r1.setChecked(True)
radios.addWidget(r1)
radios.addWidget(QRadioButton("Surround 5.1"))
radios.addStretch(1)
pl.addLayout(radios)
meter = QProgressBar()
meter.setValue(72)
meter.setFormat("Test tone level %p%")
pl.addWidget(meter)
pl.addStretch(1)

buttons = QHBoxLayout()
buttons.addWidget(QLabel("Changes apply to all applications."), 1)
reset = QPushButton(QIcon.fromTheme("edit-undo"), "Defaults")
buttons.addWidget(reset)
apply_btn = QPushButton(QIcon.fromTheme("dialog-ok-apply"), "Apply")
apply_btn.setDefault(True)
buttons.addWidget(apply_btn)
right.addLayout(buttons)

w.show()
app.processEvents()
os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
w.grab().save(out)
print("wrote", out)
