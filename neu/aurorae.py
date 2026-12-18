"""Aurorae window decoration: the titlebar is the same raised material as everything else,
buttons are small raised discs with engraved glyphs. Close lights up with the gradient on hover,
toggled buttons (keep above, on all desktops) sink in and show a gradient glyph."""
from __future__ import annotations

import json

from . import tokens as T
from .colorscheme import rgb
from .svg import (Frame, Grad, Layer, RGrad, Shadow, SvgDoc, accent_grad, ellipse_poly, f, raised_shadows,
                  roundrect_poly, shadow_extent)

R = 12               # top corner radius
BORDER = 2           # side/bottom borders (same material, just enough to grab)
TITLE_EDGE = 5
TITLE_H = 22
TOP = TITLE_EDGE * 2 + TITLE_H
BTN = 22             # button box
DISC = 16


def window_shadows(W, H):
    return raised_shadows(W, H, R, size=0.8) + [Shadow((0, 0, W, H), R, blur=2, spread=0.5, alpha=0.5)]


def titlebar_layers(W, H, active=True):
    shape = roundrect_poly(0, 0, W, H, R, rb=0)
    top = T.SURFACE_TOP if active else "#2b2e33"
    layers = [Layer([shape], Grad(0, 0, 0, TOP, [(0, top, 1), (1, T.BG, 1)]))]
    if active:
        inner = roundrect_poly(0, 1, W, H - 1, R, rb=0)
        layers.append(Layer([shape, inner], Grad(0, 0, 0, R + 2, [(0, "#ffffff", 0.08), (0.6, "#ffffff", 0), (1, "#ffffff", 0)])))
    return layers


def decoration_svg():
    doc = SvgDoc()
    probe = Frame(k=R, ky=TOP, kb=BORDER, L=64)
    pad = shadow_extent(window_shadows(probe.W, probe.H))
    for name, active in (("decoration", True), ("decoration-inactive", False)):
        fr = Frame(k=R, ky=TOP, kb=BORDER, L=64, pad=pad)
        fr.shadows = window_shadows(fr.W, fr.H)
        fr.layers = titlebar_layers(fr.W, fr.H, active)
        fr.emit(doc, name)
    # Maximised: no shadow, no rounding; only the centre is drawn (NoBorder)
    for name, top in (("decoration-maximized", T.SURFACE_TOP), ("decoration-maximized-inactive", "#2b2e33")):
        fr = Frame(k=1, L=TOP, H=TOP)
        fr.layers = [Layer([roundrect_poly(0, 0, fr.W, fr.H, 0)], Grad(0, 0, 0, fr.H, [(0, top, 1), (1, T.BG, 1)]))]
        fr.emit(doc, name)
    return doc, pad


# ----------------------------------------------------------------- buttons

GLYPHS = {
    "close": "M8,7.5 L14,13.5 M14,7.5 L8,13.5",
    "maximize": "M7.5,12.2 L11,8.7 L14.5,12.2",
    "minimize": "M7.5,8.8 L11,12.3 L14.5,8.8",
    "restore": "M11,7 L14.5,10.5 L11,14 L7.5,10.5 Z",
    "keepabove": "M8,10 L11,7 L14,10 M8,14 L11,11 L14,14",
    "keepbelow": "M8,7 L11,10 L14,7 M8,11 L11,14 L14,11",
    "shade": "M7.5,8 L14.5,8 M7.5,11.5 L11,14 L14.5,11.5",
    "help": "M8.9,8.7 C8.9,6.4 13.3,6.4 13.3,8.7 C13.3,10.4 11.1,10.3 11.1,12",
    "alldesktops": "",  # drawn as a dot
}


def disc_layers(cx, cy, state):
    """Raised (normal/hover), inset (pressed) or accent (close hover) disc."""
    rad = DISC / 2
    circle = ellipse_poly(cx, cy, rad, rad, seg=64)
    if state == "accent":
        return [Layer([circle], Grad(cx + rad, cy - rad, cx - rad, cy + rad,
                                     [(0, T.PINK, 1), (0.45, T.VIOLET, 1), (1, T.BLUE, 1)])),
                Layer([circle, ellipse_poly(cx, cy, rad - 1.2, rad - 1.2, seg=64)], "#ffffff", 0.14)]
    if state == "pressed":
        return [Layer([circle], Grad(0, cy - rad, 0, cy + rad, [(0, T.WELL, 1), (1, T.BG, 1)])),
                Layer([circle], RGrad(cx + 1.2, cy + 1.8, rad + 1.2, [(0.7, "#000000", 0), (1, "#000000", 0.6)]))]
    top, btm = {"normal": (T.SURFACE_TOP, T.SURFACE_BTM), "hover": ("#363a41", "#2c2f35"),
                "flat": ("#2b2e33", "#282b30")}[state]
    out = [Layer([circle], Grad(0, cy - rad, 0, cy + rad, [(0, top, 1), (1, btm, 1)]))]
    if state != "flat":
        out.append(Layer([circle, ellipse_poly(cx, cy + 0.9, rad, rad - 0.4, seg=64)], "#ffffff", 0.07))
    return out


def disc_shadows(cx, cy, state):
    rad = DISC / 2
    rect = (cx - rad, cy - rad, DISC, DISC)
    if state == "accent":
        return [Shadow(rect, rad, dy=2, blur=8, color=T.GLOW, alpha=0.75, ellipse=True),
                Shadow(rect, rad, dy=1.5, blur=3, alpha=0.45, ellipse=True)]
    if state in ("normal", "hover"):
        return [Shadow(rect, rad, dy=1.5, blur=3.5, alpha=0.55, ellipse=True),
                Shadow(rect, rad, dy=0, blur=1, alpha=0.35, ellipse=True)]
    return []


def glyph(doc, name, paint, width=1.7, opacity=1.0):
    if name == "alldesktops":
        return f'<circle cx="11" cy="10.5" r="2.6" fill="{paint}" opacity="{f(opacity)}"/>'
    d = GLYPHS[name]
    out = (f'<path d="{d}" fill="none" stroke="{paint}" stroke-width="{f(width)}" stroke-linecap="round" '
           f'stroke-linejoin="round" opacity="{f(opacity)}"/>')
    if name == "help":
        out += f'<circle cx="11.1" cy="14.6" r="1.1" fill="{paint}" opacity="{f(opacity)}"/>'
    return out


def button_svg(name):
    doc = SvgDoc()
    cx, cy = BTN / 2, BTN / 2 - 0.5
    grad = f"url(#{doc.grad_id(accent_grad(cx + 6, cy - 6, cx - 6, cy + 6), 0, 0)})"
    is_close = name == "close"
    states = {
        # prefix: (disc state, glyph paint, glyph opacity)
        "active": ("normal", T.TEXT_MUTED, 1),
        "hover": ("accent" if is_close else "hover", "#ffffff" if is_close else T.TEXT, 1),
        "pressed": ("pressed", grad, 1),
        "deactivated": ("flat", T.TEXT_DIM, 0.6),
        "inactive": ("flat", T.TEXT_DIM, 1),
        "hover-inactive": ("accent" if is_close else "hover", "#ffffff" if is_close else T.TEXT, 1),
        "pressed-inactive": ("pressed", grad, 1),
        "deactivated-inactive": ("flat", T.TEXT_DIM, 0.4),
    }
    for prefix, (disc, paint, op) in states.items():
        ox, oy = doc.place(BTN + 12, BTN, 12)
        doc.element(f"{prefix}-center", (0, 0, BTN, BTN), disc_layers(cx, cy, disc), disc_shadows(cx, cy, disc),
                    dx=ox, dy=oy, extra=glyph(doc, name, paint, opacity=op))
    return doc


# ----------------------------------------------------------------- package

def rc(pad):
    pt, pr, pb, pl = pad
    return f"""[General]
ActiveTextColor={rgb(T.TEXT)}
InactiveTextColor={rgb(T.TEXT_DIM)}
TitleAlignment=Center
TitleVerticalAlignment=Center
Animation=140
UseTextShadow=false
HaloActive=false
HaloInactive=false

[Layout]
BorderLeft={BORDER}
BorderRight={BORDER}
BorderBottom={BORDER}
TitleEdgeTop={TITLE_EDGE}
TitleEdgeBottom={TITLE_EDGE}
TitleEdgeLeft=10
TitleEdgeRight=10
TitleEdgeTopMaximized=3
TitleEdgeBottomMaximized=3
TitleEdgeLeftMaximized=8
TitleEdgeRightMaximized=8
TitleBorderLeft=10
TitleBorderRight=10
TitleHeight={TITLE_H}
ButtonWidth={BTN}
ButtonHeight={BTN}
ButtonSpacing=6
ButtonMarginTop=0
ButtonMarginTopMaximized=0
ExplicitButtonSpacer=10
PaddingTop={pt}
PaddingBottom={pb}
PaddingLeft={pl}
PaddingRight={pr}
"""


def metadata():
    return {
        "KPlugin": {
            "Authors": [{"Name": "Neu Dark contributors"}],
            "Description": "Dark neumorphic window decoration",
            "Id": T.ID,
            "License": "GPL-2.0-or-later",
            "Name": T.NAME,
            "Version": "1.0",
        },
    }


def build():
    files = {}
    doc, pad = decoration_svg()
    files["decoration.svg"] = doc.tostring()
    for name in ("close", "maximize", "restore", "minimize", "keepabove", "keepbelow", "shade", "help", "alldesktops"):
        files[f"{name}.svg"] = button_svg(name).tostring()
    files[f"{T.ID}rc"] = rc(pad)
    files["metadata.desktop"] = f"""[Desktop Entry]
Name={T.NAME}
Comment=Dark neumorphic window decoration
X-KDE-PluginInfo-Author=Neu Dark contributors
X-KDE-PluginInfo-Name={T.ID}
X-KDE-PluginInfo-Version=1.0
X-KDE-PluginInfo-License=GPL-2.0-or-later
X-KDE-PluginInfo-Category=
X-KDE-PluginInfo-EnabledByDefault=true
X-Plasma-API=declarativeappletscript
"""
    files["metadata.json"] = json.dumps(metadata(), indent=4) + "\n"
    return files
