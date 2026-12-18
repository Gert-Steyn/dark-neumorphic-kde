"""Plasma 6 desktop theme (panel, popups, tooltips, widgets, Plasma Components controls).

Anything not drawn here falls back to Breeze, recoloured by the theme's `colors` file
(which is our colour scheme), so icons, arrows and clocks still match.
"""
from __future__ import annotations

import json

from . import tokens as T
from .svg import (Frame, Grad, Layer, RGrad, Shadow, SvgDoc, accent_grad, ellipse_poly, glow_shadows,
                  inset_layers, margins, raised_layers, raised_shadows, ring_layer, roundrect_poly,
                  shadow_extent)

SIDES = ("north", "south", "east", "west")


def finish(doc: SvgDoc):
    """Plasma tiles edge pieces unless told otherwise; all our edges are gradients, so stretch."""
    doc.hint("hint-stretch-borders", 0, doc.cursor_y, 4, 4)
    doc.cursor_y += 8
    return doc.tostring()


def single(doc: SvgDoc, eid, w, h, layers=(), shadows=(), x0=0.0, y0=0.0):
    """A non-sliced element covering [x0, x0+w] x [y0, y0+h] in its own local coordinates."""
    ox, oy = doc.place(w + 12, h, 12)
    doc.element(eid, (x0, y0, x0 + w, y0 + h), list(layers), list(shadows), dx=ox - x0, dy=oy - y0)


def soft_hover_layers(W, H, r):
    """Hover: the surface lifts a little (lighter material + catch-light), no drop shadow."""
    return raised_layers(W, H, r, top="#33363c", btm="#2b2e33")


def underline(W, H, k, side, thickness=2.5, inset=1.5):
    """Gradient indicator bar along one edge, inside the shape, spanning the stretchable edge."""
    if side == "south":
        poly = [(k - 0.01, H - inset - thickness), (W - k + 0.01, H - inset - thickness), (W - k + 0.01, H - inset), (k - 0.01, H - inset)]
        g = accent_grad(k, 0, W - k, 0)
    elif side == "north":
        poly = [(k - 0.01, inset), (W - k + 0.01, inset), (W - k + 0.01, inset + thickness), (k - 0.01, inset + thickness)]
        g = accent_grad(k, 0, W - k, 0)
    elif side == "west":
        poly = [(inset, k - 0.01), (inset + thickness, k - 0.01), (inset + thickness, H - k + 0.01), (inset, H - k + 0.01)]
        g = accent_grad(0, k, 0, H - k)
    else:  # east
        poly = [(W - inset - thickness, k - 0.01), (W - inset, k - 0.01), (W - inset, H - k + 0.01), (W - inset - thickness, H - k + 0.01)]
        g = accent_grad(0, k, 0, H - k)
    return Layer([poly], g)


# ======================================================================= surfaces

def surface_svg(r, k, margin, shadow_size, shadow_alpha=1.0, contact=True):
    """Shared recipe for dialogs, panel, tooltips and desktop widgets: a raised card + its shadow."""
    doc = SvgDoc()
    fr = Frame(k=k, L=48)
    fr.layers = raised_layers(fr.W, fr.H, r)
    fr.emit(doc, "")
    margins(doc, "", margin, margin, margin, margin)
    margins(doc, "", 0, 0, 0, 0, kind="inset")
    # mask (used for blur regions / input shape): the plain rounded shape
    mk = Frame(k=k, L=48)
    mk.layers = [Layer([roundrect_poly(0, 0, mk.W, mk.H, r)], "#000000")]
    mk.emit(doc, "mask")

    sh = Frame(k=k, L=48, knockout=r)
    sh.shadows = raised_shadows(sh.W, sh.H, r, size=shadow_size, alpha=shadow_alpha)
    if contact:
        # a hairline of ambient occlusion so same-coloured surfaces still separate
        sh.shadows.append(Shadow((0, 0, sh.W, sh.H), r, blur=2, spread=0.5, alpha=0.45))
    sh.pad = shadow_extent(sh.shadows)
    sh.emit(doc, "shadow")
    t, rr, b, l = sh.pad
    margins(doc, "shadow", t, rr, b, l)
    margins(doc, "shadow", 0, 0, 0, 0, kind="inset")
    return doc


def panel_svg():
    doc = surface_svg(r=14, k=16, margin=5, shadow_size=0.45)
    return doc


# ======================================================================= controls

def button_svg():
    doc = SvgDoc()
    # k <= 8: the same frame is the 16px checkbox box (CheckIndicator), corners must fit
    r, k = 7, 8
    mt, mr, mb, ml = 5, 8, 5, 8

    def frame(name, layers, pad=(0, 0, 0, 0), shadows=(), m=(mt, mr, mb, ml)):
        fr = Frame(k=k, L=40, pad=pad)
        fr.layers = layers(fr.W, fr.H) if callable(layers) else layers
        if shadows:
            fr.shadows = shadows(fr.W, fr.H)
        fr.emit(doc, name)
        margins(doc, name, *m)

    frame("normal", lambda W, H: raised_layers(W, H, r))
    frame("pressed", lambda W, H: inset_layers(W, H, r, depth=6))
    frame("toolbutton-hover", lambda W, H: soft_hover_layers(W, H, r))
    frame("toolbutton-pressed", lambda W, H: inset_layers(W, H, r, depth=6))
    # Rings live outside the control: the item is grown by its own margins.
    frame("hover", lambda W, H: [ring_layer(W, H, r, 2, 1, "#ffffff", 0.10)], pad=(2, 2, 2, 2), m=(2, 2, 2, 2))
    frame("focus", lambda W, H: [ring_layer(W, H, r, 3, 2, accent_grad(0, -3, 0, H + 3))], pad=(3, 3, 3, 3), m=(3, 3, 3, 3))
    frame("toolbutton-focus", lambda W, H: [ring_layer(W, H, r, 3, 2, accent_grad(0, -3, 0, H + 3))], pad=(3, 3, 3, 3), m=(3, 3, 3, 3))

    # Drop shadow under raised buttons (drawn by ButtonShadow behind the 'normal' frame)
    fr = Frame(k=k, L=40, knockout=r)
    fr.shadows = raised_shadows(fr.W, fr.H, r, size=0.26) + [Shadow((0, 0, fr.W, fr.H), r, blur=1.5, spread=0.3, alpha=0.35)]
    fr.pad = shadow_extent(fr.shadows)
    fr.emit(doc, "shadow")
    margins(doc, "shadow", *fr.pad)
    return doc


def lineedit_svg():
    doc = SvgDoc()
    r, k = 9, 10
    m = (5, 8, 5, 8)
    fr = Frame(k=k, L=40)
    fr.layers = inset_layers(fr.W, fr.H, r, depth=6)
    fr.emit(doc, "base")
    margins(doc, "base", *m)
    # Rings sit just inside the field's edge, not outside it: fields often fill their container
    # (the Kickoff search bar does), and anything drawn outside gets clipped.
    for name, layer in (
        ("hover", lambda W, H: ring_layer(W, H, r, 0, 1, "#ffffff", 0.12)),
        ("focus", lambda W, H: ring_layer(W, H, r, 0, 1.8, accent_grad(0, 0, 0, H))),
    ):
        fr = Frame(k=k, L=40)
        fr.layers = [layer(fr.W, fr.H)]
        fr.emit(doc, name)
        margins(doc, name, 0, 0, 0, 0)
    doc.hint("hint-focus-over-base", 0, doc.cursor_y, 4, 4)
    doc.cursor_y += 8
    return doc


def viewitem_svg():
    """List highlights (Kickoff, menus, system tray). Selected = pressed into the surface + gradient tab."""
    doc = SvgDoc()
    r, k = 8, 10

    def tab(W, H):
        return selection_tab(W, H, k)

    states = {
        "normal": lambda W, H: [],
        "hover": lambda W, H: soft_hover_layers(W, H, r),
        "selected": lambda W, H: inset_layers(W, H, r, depth=6) + [tab(W, H)],
        "selected+hover": lambda W, H: inset_layers(W, H, r, depth=6, strength=1.2) + [tab(W, H)],
    }
    for name, fn in states.items():
        fr = Frame(k=k, L=40)
        fr.layers = fn(fr.W, fr.H)
        fr.emit(doc, name)
        margins(doc, name, 4, 6, 4, 8)
    return doc


def selection_tab(W, H, k):
    """Small vertical gradient pill on the left edge of a selected row."""
    poly = [(3, k - 0.01), (6, k - 0.01), (6, H - k + 0.01), (3, H - k + 0.01)]
    return Layer([poly], accent_grad(0, k, 0, H - k))


def listitem_svg():
    doc = SvgDoc()
    r, k = 8, 10
    for name, fn in {
        "normal": lambda W, H: [],
        "hover": lambda W, H: soft_hover_layers(W, H, r),
        # 'pressed' is also the highlighted/current row (ItemDelegate.highlighted)
        "pressed": lambda W, H: inset_layers(W, H, r, depth=6) + [selection_tab(W, H, k)],
        "section": lambda W, H: [],
    }.items():
        fr = Frame(k=k, L=40)
        fr.layers = fn(fr.W, fr.H)
        fr.emit(doc, name)
        margins(doc, name, 4, 6, 4, 6)
    single(doc, "separator", 64, 2, [Layer([[(0, 0), (64, 0), (64, 1), (0, 1)]], T.ENGRAVED, 0.9),
                                     Layer([[(0, 1), (64, 1), (64, 2), (0, 2)]], "#ffffff", 0.05)])
    return doc


def menubaritem_svg():
    doc = SvgDoc()
    r, k = 7, 8
    for name, fn in {
        "normal": lambda W, H: [],
        "hover": lambda W, H: soft_hover_layers(W, H, r),
        "pressed": lambda W, H: inset_layers(W, H, r, depth=5),
    }.items():
        fr = Frame(k=k, L=32)
        fr.layers = fn(fr.W, fr.H)
        fr.emit(doc, name)
        margins(doc, name, 4, 8, 4, 8)
    return doc


def tasks_svg():
    """Task manager. Active window = pressed in, with a gradient bar on the edge facing the screen edge."""
    doc = SvgDoc()
    r, k = 7, 8
    states = {
        "normal": lambda W, H, s: [],
        "hover": lambda W, H, s: soft_hover_layers(W, H, r),
        "focus": lambda W, H, s: inset_layers(W, H, r, depth=6) + [underline(W, H, k, s)],
        "attention": lambda W, H, s: inset_layers(W, H, r, depth=6)
        + [Layer([roundrect_poly(0, 0, W, H, r)], accent_grad(0, 0, W, H), 0.22), underline(W, H, k, s, thickness=3)],
        "minimized": lambda W, H, s: [],
        "progress": lambda W, H, s: [Layer([roundrect_poly(0, 0, W, H, r)], accent_grad(0, 0, W, 0), 0.30)],
    }
    for name, fn in states.items():
        for side in ("",) + SIDES:
            s = side or "south"
            fr = Frame(k=k, L=32)
            fr.layers = fn(fr.W, fr.H, s)
            pre = f"{side}-{name}" if side else name
            fr.emit(doc, pre)
            margins(doc, pre, 4, 4, 4, 4)
    return doc


def tabbar_svg():
    doc = SvgDoc()
    r, k = 8, 10
    facing = {"north": "south", "south": "north", "east": "west", "west": "east"}
    for side in SIDES:
        fr = Frame(k=k, L=32)
        fr.layers = inset_layers(fr.W, fr.H, r, depth=6) + [underline(fr.W, fr.H, k, facing[side])]
        fr.emit(doc, f"{side}-active-tab")
        margins(doc, f"{side}-active-tab", 5, 8, 5, 8)
    return doc


def frame_svg():
    doc = SvgDoc()
    r, k = 10, 12
    for name, fn in {
        "plain": lambda W, H: inset_layers(W, H, r, depth=5, strength=0.45),
        "sunken": lambda W, H: inset_layers(W, H, r, depth=7),
        "raised": lambda W, H: raised_layers(W, H, r),
    }.items():
        fr = Frame(k=k, L=40)
        fr.layers = fn(fr.W, fr.H)
        fr.emit(doc, name)
        margins(doc, name, 6, 6, 6, 6)
    return doc


def plasmoidheading_svg():
    """Popup header/footer: no separate colour (one material), just an engraved groove."""
    doc = SvgDoc()
    k = 8

    def groove(W, H, at_bottom):
        y = H - 2 if at_bottom else 0
        dark = [(-1, y), (W + 1, y), (W + 1, y + 1), (-1, y + 1)]
        light = [(-1, y + 1), (W + 1, y + 1), (W + 1, y + 2), (-1, y + 2)]
        return [Layer([dark], T.ENGRAVED, 0.85), Layer([light], "#ffffff", 0.045)]

    for name, bottom in (("header", True), ("footer", False)):
        fr = Frame(k=k, L=32)
        fr.layers = groove(fr.W, fr.H, bottom)
        fr.emit(doc, name)
    margins(doc, "", 6, 6, 6, 6)
    return doc


# ----------------------------------------------------------------- knobs

def knob_layers(cx, cy, d, state="normal"):
    """The kit's silver knob: radial highlight at 40%/30%, light inner ring."""
    rad = d / 2
    if state == "active":
        body = Grad(cx + rad, cy - rad, cx - rad, cy + rad, [(0, T.PINK, 1), (0.45, T.VIOLET, 1), (1, T.BLUE, 1)])
        ring = ("#ffffff", 0.14)
    else:
        hi, mid, lo = {"normal": (T.KNOB_HI, T.KNOB_MID, T.KNOB_LO),
                       "hover": ("#ffffff", "#c9cbd0", "#a8aab0"),
                       "pressed": ("#d8d9dc", "#a3a5ab", "#8a8c92")}[state]
        body = RGrad(cx - 0.2 * d, cy - 0.3 * d, d * 0.95, [(0, hi, 1), (0.7, mid, 1), (1, lo, 1)])
        ring = (T.KNOB_RING, 0.9 if state != "pressed" else 0.6)
    outer = ellipse_poly(cx, cy, rad, rad)
    inner = ellipse_poly(cx, cy, rad - max(1.2, d * 0.075), rad - max(1.2, d * 0.075))
    return [Layer([outer], body), Layer([outer, inner], ring[0], ring[1])]


def knob_shadow(cx, cy, d, active=False):
    rad = d / 2
    out = [Shadow((cx - rad, cy - rad, d, d), rad, dy=d * 0.16, blur=d * 0.3, alpha=0.6, ellipse=True)]
    if active:
        out.insert(0, Shadow((cx - rad, cy - rad, d, d), rad, dy=d * 0.15, blur=d * 0.45, color=T.GLOW, alpha=0.55, ellipse=True))
    return out


def focus_ring(cx, cy, d, gap=2, width=2):
    rad = d / 2 + gap + width
    return [Layer([ellipse_poly(cx, cy, rad, rad), ellipse_poly(cx, cy, rad - width, rad - width)],
                  accent_grad(cx, cy - rad, cx, cy + rad))]


def slider_svg():
    doc = SvgDoc()
    gk = 3  # groove thickness 6
    g = Frame(k=gk, L=48)
    g.layers = inset_layers(g.W, g.H, gk, depth=3, strength=1.1)
    g.emit(doc, "groove")
    gh = Frame(k=gk, L=48)
    gh.layers = [Layer([roundrect_poly(0, 0, gh.W, gh.H, gk)], accent_grad(0, 0, gh.W, 0))]
    gh.emit(doc, "groove-highlight")

    d, box = 18, 22
    c = box / 2
    for o in ("horizontal", "vertical"):
        single(doc, f"{o}-slider-handle", box, box, knob_layers(c, c, d))
        single(doc, f"{o}-slider-hover", box, box, knob_layers(c, c, d, "hover"))
        sbox = 34
        single(doc, f"{o}-slider-shadow", sbox, sbox, shadows=knob_shadow(sbox / 2, sbox / 2, d))
        fbox = d + 10
        single(doc, f"{o}-slider-focus", fbox, fbox, focus_ring(fbox / 2, fbox / 2, d))
    doc.hint("hint-handle-size", 0, doc.cursor_y, box, box)
    doc.cursor_y += box + 8
    return doc


def switch_svg():
    """The kit's toggle: inset pill track, silver knob that turns into the gradient when on."""
    doc = SvgDoc()
    th, tw = 18, 36
    rr = th / 2
    tr = Frame(k=rr, L=32, H=th, three=True)
    tr.layers = inset_layers(tr.W, tr.H, rr, depth=5)
    tr.emit(doc, "inactive", positions=("left", "center", "right"))
    ta = Frame(k=rr, L=32, H=th, three=True)
    ta.layers = inset_layers(ta.W, ta.H, rr, depth=5) + [
        Layer([roundrect_poly(0, 0, ta.W, ta.H, rr)], accent_grad(0, 0, ta.W, 0), 0.28)]
    ta.emit(doc, "active", positions=("left", "center", "right"))
    doc.hint("hint-bar-size", 0, doc.cursor_y, tw, th)
    doc.cursor_y += th + 8

    d, box = 20, 22
    c = box / 2
    single(doc, "handle", box, box, knob_layers(c, c, d))
    single(doc, "handle-hover", box, box, knob_layers(c, c, d, "hover"))
    single(doc, "handle-pressed", box, box, knob_layers(c, c, d, "pressed"))
    single(doc, "handle-active", box, box, knob_layers(c, c, d, "active"))
    sbox = 38
    single(doc, "handle-shadow", sbox, sbox, shadows=knob_shadow(sbox / 2, sbox / 2, d))
    fbox = d + 10
    single(doc, "handle-focus", fbox, fbox, focus_ring(fbox / 2, fbox / 2, d))
    return doc


def radiobutton_svg():
    doc = SvgDoc()
    s = 18
    c = s / 2
    rad = c - 1
    circle = ellipse_poly(c, c, rad, rad)

    def well(strength=1.0):
        return [
            Layer([circle], Grad(0, c - rad, 0, c + rad, [(0, T.WELL, 1), (1, T.BG, 1)])),
            Layer([circle], RGrad(c + 1.2, c + 1.8, rad + 1, [(0.72, "#000000", 0), (1, "#000000", 0.55 * strength)])),
        ]

    single(doc, "normal", s, s, well())
    single(doc, "shadow", s, s, [])
    single(doc, "checked", s, s, well(1.15))
    single(doc, "hover", s, s, [Layer([circle, ellipse_poly(c, c, rad - 1, rad - 1)], "#ffffff", 0.12)])
    fs = s + 8
    single(doc, "focus", fs, fs, focus_ring(fs / 2, fs / 2, 2 * rad, gap=1.5, width=1.5))
    dot = 8
    single(doc, "symbol", s, s, [Layer([ellipse_poly(c, c, dot / 2, dot / 2)], accent_grad(c + 4, c - 4, c - 4, c + 4))],
           shadows=[Shadow((c - dot / 2, c - dot / 2, dot, dot), dot / 2, dy=1.5, blur=6, color=T.GLOW, alpha=0.7, ellipse=True)])
    doc.hint("hint-size", 0, doc.cursor_y, s, s)
    doc.cursor_y += s + 8
    return doc


def checkmarks_svg():
    """Glyphs drawn on top of the checkbox (the box itself is widgets/button 'normal')."""
    doc = SvgDoc()
    s = 16
    ox, oy = doc.place(s + 12, s, 12)
    gid = doc.grad_id(accent_grad(s, 0, 0, s), ox, oy)
    doc.raw(f'<g id="checkbox"><rect x="{ox}" y="{oy}" width="{s}" height="{s}" fill="none"/>'
            f'<path d="M{ox + 3.5},{oy + 8.5} L{ox + 6.8},{oy + 11.8} L{ox + 12.8},{oy + 4.6}" fill="none" '
            f'stroke="url(#{gid})" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></g>')
    ox, oy = doc.place(s + 12, s, 12)
    gid = doc.grad_id(accent_grad(s, 0, 0, s), ox, oy)
    doc.raw(f'<g id="radiobutton"><rect x="{ox}" y="{oy}" width="{s}" height="{s}" fill="none"/>'
            f'<circle cx="{ox + 8}" cy="{oy + 8}" r="4" fill="url(#{gid})"/></g>')
    return doc


def scrollbar_svg():
    doc = SvgDoc()
    size = 10
    k = 5
    for o in ("vertical", "horizontal"):
        fr = Frame(k=k, L=40)
        fr.layers = inset_layers(fr.W, fr.H, k, depth=4, strength=0.8)
        fr.emit(doc, f"background-{o}")
    # Thumb: a small raised pill inset 2px into the track. Grey, not gradient: it isn't "active".
    for name, top, btm in (("slider", "#474b53", "#3a3e45"), ("mouseover-slider", "#5b6069", "#4a4e56")):
        fr = Frame(k=k, L=40, pad=(0, 0, 0, 0))
        inner = roundrect_poly(2, 2, fr.W - 4, fr.H - 4, k - 2)
        fr.layers = [Layer([inner], Grad(0, 2, 0, fr.H - 2, [(0, top, 1), (1, btm, 1)])),
                     Layer([inner, roundrect_poly(2, 3, fr.W - 4, fr.H - 5, k - 2)], "#ffffff", 0.08)]
        fr.emit(doc, name)
    doc.hint("hint-scrollbar-size", 0, doc.cursor_y, size, size)
    doc.cursor_y += size + 8
    return doc


def bar_meter_svg(vertical=False):
    doc = SvgDoc()
    k = 4
    fr = Frame(k=k, L=48)
    fr.layers = inset_layers(fr.W, fr.H, k, depth=4)
    fr.emit(doc, "bar-inactive")
    fr = Frame(k=k, L=48)
    g = accent_grad(0, 0, 0, fr.H) if vertical else accent_grad(0, 0, fr.W, 0)
    fr.layers = [Layer([roundrect_poly(0, 0, fr.W, fr.H, k)], g)]
    fr.emit(doc, "bar-active")
    w, h = (8, 64) if vertical else (64, 8)
    doc.hint("hint-bar-size", 0, doc.cursor_y, w, h)
    doc.cursor_y += h + 8
    return doc


# ======================================================================= package

def metadata():
    return {
        "KPlugin": {
            "Authors": [{"Name": "Neu Dark contributors"}],
            "Category": "",
            "Description": "Dark neumorphic soft UI: one charcoal material, magenta-violet-blue accents",
            "EnabledByDefault": True,
            "Id": T.ID,
            "License": "GPL-2.0-or-later",
            "Name": T.NAME,
            "Version": "1.0",
            "Website": "",
        },
        "X-Plasma-API": "5.0",
        "X-Plasma-API-Minimum-Version": "6.0",
    }


PLASMARC = """[Wallpaper]
defaultWallpaperTheme=NeuDark
defaultFileSuffix=.png
defaultWidth=3840
defaultHeight=2160

[AdaptiveTransparency]
enabled=false

[ContrastEffect]
enabled=false

[BlurBehindEffect]
enabled=false
"""


def build():
    """Returns {relative path: text} for the desktop theme package."""
    files = {}
    dialog = finish(surface_svg(r=14, k=16, margin=8, shadow_size=0.5))
    panel = finish(panel_svg())
    tooltip = finish(surface_svg(r=10, k=12, margin=8, shadow_size=0.4))
    widget_bg = finish(surface_svg(r=22, k=24, margin=14, shadow_size=0.6, shadow_alpha=0.9))
    for base in ("", "solid/", "opaque/", "translucent/"):
        files[f"{base}dialogs/background.svg"] = dialog
        files[f"{base}widgets/panel-background.svg"] = panel
        files[f"{base}widgets/tooltip.svg"] = tooltip
        if base != "opaque/":
            files[f"{base}widgets/background.svg"] = widget_bg
    files["widgets/button.svg"] = finish(button_svg())
    files["widgets/lineedit.svg"] = finish(lineedit_svg())
    files["widgets/viewitem.svg"] = finish(viewitem_svg())
    files["widgets/listitem.svg"] = finish(listitem_svg())
    files["widgets/menubaritem.svg"] = finish(menubaritem_svg())
    files["widgets/tasks.svg"] = finish(tasks_svg())
    files["widgets/tabbar.svg"] = finish(tabbar_svg())
    files["widgets/frame.svg"] = finish(frame_svg())
    files["widgets/plasmoidheading.svg"] = finish(plasmoidheading_svg())
    files["widgets/slider.svg"] = finish(slider_svg())
    files["widgets/switch.svg"] = finish(switch_svg())
    files["widgets/radiobutton.svg"] = finish(radiobutton_svg())
    files["widgets/checkmarks.svg"] = finish(checkmarks_svg())
    files["widgets/scrollbar.svg"] = finish(scrollbar_svg())
    files["widgets/bar_meter_horizontal.svg"] = finish(bar_meter_svg())
    files["widgets/bar_meter_vertical.svg"] = finish(bar_meter_svg(vertical=True))
    files["metadata.json"] = json.dumps(metadata(), indent=4) + "\n"
    files["plasmarc"] = PLASMARC
    return files
