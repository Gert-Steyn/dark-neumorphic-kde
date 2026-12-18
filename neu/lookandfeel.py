"""Global theme (look-and-feel package), wallpaper and splash screen."""
from __future__ import annotations

import io
import json

import numpy as np
from PIL import Image

from . import tokens as T
from .svg import Shadow, SvgDoc, Layer, ellipse_poly, accent_grad

LNF_ID = "org.neudark.desktop"


def lnf_metadata():
    return {
        "KPackageStructure": "Plasma/LookAndFeel",
        "KPlugin": {
            "Authors": [{"Name": "Neu Dark contributors"}],
            "Category": "",
            "Description": "Dark neumorphic soft UI: one charcoal material, magenta-violet-blue accents",
            "Id": LNF_ID,
            "License": "GPL-2.0-or-later",
            "Name": T.NAME,
            "Version": "1.0",
            "Website": "",
        },
        "X-Plasma-APIVersion": "2",
    }


def defaults(widget_style="Breeze"):
    return f"""[kdeglobals][KDE]
widgetStyle={widget_style}

[kdeglobals][General]
ColorScheme={T.ID}

[kdeglobals][Icons]
Theme=breeze-dark

[plasmarc][Theme]
name={T.ID}

[Wallpaper]
Image={T.ID}

[kcminputrc][Mouse]
cursorTheme=breeze_cursors

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{T.ID}

[ksplashrc][KSplash]
Theme={LNF_ID}
"""


SPLASH = """import QtQuick

// Neu Dark splash: the gradient orb glowing on charcoal, an inset progress track that fills.
Rectangle {
    id: root
    color: "%(bg)s"
    property int stage

    onStageChanged: {
        if (stage == 2) { intro.running = true }
        if (stage == 5) { introText.opacity = 0 }
    }

    Item {
        id: content
        anchors.fill: parent
        opacity: 0
        OpacityAnimator on opacity { id: intro; running: false; from: 0; to: 1; duration: 600; easing.type: Easing.InOutQuad }

        Image {
            id: orb
            anchors.centerIn: parent
            anchors.verticalCenterOffset: -40
            source: "images/orb.svg"
            sourceSize.width: 220; sourceSize.height: 220
            SequentialAnimation on scale {
                loops: Animation.Infinite
                NumberAnimation { from: 1.0; to: 1.05; duration: 1400; easing.type: Easing.InOutSine }
                NumberAnimation { from: 1.05; to: 1.0; duration: 1400; easing.type: Easing.InOutSine }
            }
        }

        Text {
            id: introText
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: orb.bottom
            anchors.topMargin: 8
            text: "PLASMA"
            color: "%(muted)s"
            font.pixelSize: 13
            font.letterSpacing: 4
            font.family: "Montserrat"
            Behavior on opacity { NumberAnimation { duration: 400 } }
        }

        // inset track
        Rectangle {
            id: track
            anchors.horizontalCenter: parent.horizontalCenter
            anchors.top: introText.bottom
            anchors.topMargin: 28
            width: 200; height: 6; radius: 3
            gradient: Gradient {
                GradientStop { position: 0.0; color: "#1b1d21" }
                GradientStop { position: 1.0; color: "%(bg)s" }
            }
            Rectangle {
                height: parent.height; radius: 3
                width: Math.max(height, parent.width * Math.min(1, root.stage / 6))
                Behavior on width { NumberAnimation { duration: 450; easing.type: Easing.OutCubic } }
                gradient: Gradient {
                    orientation: Gradient.Horizontal
                    GradientStop { position: 0.0; color: "%(pink)s" }
                    GradientStop { position: 0.5; color: "%(violet)s" }
                    GradientStop { position: 1.0; color: "%(blue)s" }
                }
            }
        }
    }
}
""" % {"bg": T.BG, "muted": T.TEXT_MUTED, "pink": T.PINK, "violet": T.VIOLET, "blue": T.BLUE}


def orb_svg():
    """The kit's gradient orb with its glow, as a standalone SVG."""
    doc = SvgDoc()
    size, d = 220, 120
    c = size / 2
    rad = d / 2
    doc.element("orb", (0, 0, size, size),
                [Layer([ellipse_poly(c, c, rad, rad, seg=180)],
                       accent_grad(c + rad, c - rad, c - rad, c + rad)),
                 Layer([ellipse_poly(c, c, rad, rad, seg=180), ellipse_poly(c, c + 1.5, rad, rad - 0.8, seg=180)], "#ffffff", 0.18)],
                [Shadow((c - rad, c - rad, d, d), rad, dy=14, blur=34, color=T.GLOW, alpha=0.55, ellipse=True)])
    doc.width, doc.cursor_y = size, size
    return doc.tostring()


def wallpaper_png(w=3840, h=2160):
    """Charcoal with one soft gradient glow low on the right, like light spilling from the orb.
    Computed at quarter size (it is all soft) and dithered so the gradient doesn't band."""
    sw, sh = w // 4, h // 4
    y, x = np.mgrid[0:sh, 0:sw].astype(float)
    x /= sw
    y /= sh
    aspect = w / h
    base = np.array([0x29, 0x2c, 0x31], float)

    def blob(cx, cy, r):
        dist = np.hypot((x - cx) * aspect, y - cy) / r
        return np.exp(-dist ** 2 * 2.2)

    pink, violet, blue = (np.array([0xdc, 0x5c, 0xff], float), np.array([0x8b, 0x52, 0xff], float),
                          np.array([0x2a, 0x6b, 0xff], float))
    img = base[None, None, :] * np.ones((sh, sw, 1))
    for col, (cx, cy, r, a) in ((blue, (0.86, 0.86, 0.55, 0.20)), (violet, (0.80, 0.76, 0.42, 0.22)),
                                (pink, (0.74, 0.66, 0.26, 0.16))):
        m = blob(cx, cy, r)[..., None] * a
        img = img * (1 - m) + col * m
    # faint top light and edge vignette: the "lit from above" material
    img += (1 - y[..., None]) * 3.0
    vig = np.hypot(x - 0.5, y - 0.45)
    img *= (1 - 0.18 * np.clip(vig - 0.25, 0, 1)[..., None])
    small = Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), "RGB")
    # upscale in float to keep smoothness, then dither
    big = np.asarray(small.resize((w, h), Image.BICUBIC), dtype=float)
    rng = np.random.default_rng(7)
    big += rng.uniform(-0.6, 0.6, big.shape)
    out = Image.fromarray(np.clip(big + 0.5, 0, 255).astype(np.uint8), "RGB")
    buf = io.BytesIO()
    out.save(buf, "PNG", optimize=True)
    thumb = io.BytesIO()
    out.resize((400, 225), Image.LANCZOS).save(thumb, "PNG")
    return buf.getvalue(), thumb.getvalue()


def wallpaper_metadata():
    return {"KPlugin": {"Authors": [{"Name": "Neu Dark contributors"}], "Id": T.ID, "License": "CC-BY-SA-4.0",
                        "Name": T.NAME}}


def build(preview_png: bytes | None):
    """Returns ({path: text}, {path: bytes}) relative to the dist root."""
    text, binary = {}, {}
    base = f"plasma/look-and-feel/{LNF_ID}"
    text[f"{base}/metadata.json"] = json.dumps(lnf_metadata(), indent=4) + "\n"
    text[f"{base}/contents/defaults"] = defaults()
    text[f"{base}/contents/splash/Splash.qml"] = SPLASH
    text[f"{base}/contents/splash/images/orb.svg"] = orb_svg()
    wp, thumb = wallpaper_png()
    binary[f"wallpapers/{T.ID}/contents/images/3840x2160.png"] = wp
    binary[f"wallpapers/{T.ID}/contents/screenshot.png"] = thumb
    text[f"wallpapers/{T.ID}/metadata.json"] = json.dumps(wallpaper_metadata(), indent=4) + "\n"
    if preview_png:
        binary[f"{base}/contents/previews/preview.png"] = preview_png
        binary[f"{base}/contents/previews/fullscreenpreview.jpg"] = preview_png
    return text, binary
