"""Kvantum widget style: gives ordinary Qt apps (Dolphin, Kate, System Settings…) the same
raised buttons, inset fields, silver slider knob and gradient-on-active states as Plasma.

Kvantum element naming: `<element>-<state>` is the interior, `<element>-<state>-<side>` the frame
pieces; states are normal / focused (hover) / pressed / toggled / disabled. Frame widths in the
.kvconfig must match the piece sizes drawn here, so both come from the same numbers.
"""
from __future__ import annotations

import math

from . import tokens as T
from .svg import (POSITIONS, Frame, Grad, Layer, RGrad, Shadow, SvgDoc, accent_grad, ellipse_poly, f, inset_layers,
                  raised_layers, raised_shadows, ring_layer, roundrect_poly, shadow_extent)

STATES = ("normal", "focused", "pressed", "toggled", "disabled")


def soft_hover(W, H, r):
    return raised_layers(W, H, r, top="#33363c", btm="#2b2e33")


def tint(W, H, r, opacity=0.22):
    return Layer([roundrect_poly(0, 0, W, H, r)], T.VIOLET, opacity)


class Kv:
    def __init__(self):
        self.doc = SvgDoc()
        self.frames = {}  # element -> (top, right, bottom, left) frame widths

    def frame(self, element, k, states: dict, pad=(0, 0, 0, 0), shadows=None, L=32, shadow_states=("normal", "focused")):
        """states: {state: fn(W, H) -> layers}. shadows: fn(W, H) -> [Shadow] shared by states."""
        for state, fn in states.items():
            fr = Frame(k=k, L=L, pad=pad)
            fr.layers = fn(fr.W, fr.H)
            if shadows and state in shadow_states:
                fr.shadows = shadows(fr.W, fr.H)
            fr.emit(self.doc, f"{element}-{state}", style="kvantum")
        pt, pr, pb, pl = pad
        self.frames[element] = (k + pt, k + pr, k + pb, k + pl)

    def icon(self, eid, size, layers=(), shadows=(), extra=""):
        ox, oy = self.doc.place(size + 12, size, 12)
        self.doc.element(eid, (0, 0, size, size), list(layers), list(shadows), dx=ox, dy=oy, extra=extra)


def stroke(d, paint, width=1.8, opacity=1.0):
    return (f'<path d="{d}" fill="none" stroke="{paint}" stroke-width="{f(width)}" stroke-linecap="round" '
            f'stroke-linejoin="round" opacity="{f(opacity)}"/>')


def build_svg():
    kv = Kv()
    doc = kv.doc

    # ---- buttons: raised with a small shadow inside the frame ------------------------------
    r, k = 7, 7
    bpad = (1, 3, 5, 3)

    def bshadow(W, H):
        return raised_shadows(W, H, r, size=0.2) + [Shadow((0, 0, W, H), r, blur=1.5, spread=0.3, alpha=0.4)]

    kv.frame("button", k, {
        "normal": lambda W, H: raised_layers(W, H, r),
        "focused": lambda W, H: raised_layers(W, H, r, top="#343840", btm="#2a2d33"),
        "pressed": lambda W, H: inset_layers(W, H, r, depth=6),
        "toggled": lambda W, H: inset_layers(W, H, r, depth=6),
        "disabled": lambda W, H: raised_layers(W, H, r, hilite=False, top="#2b2e33", btm="#282b30"),
    }, pad=bpad, shadows=bshadow)
    # default (primary) button: the one gradient action on a dialog. Kvantum draws it as the
    # 'default' state of the button element: button-default, button-default-top, ...
    kv.frame("button", k, {
        "default": lambda W, H: [Layer([roundrect_poly(0, 0, W, H, r)], accent_grad(W, 0, 0, H)),
                                 Layer([roundrect_poly(0, 0, W, H, r), roundrect_poly(0, 1, W, H - 1, r)], "#ffffff", 0.18)],
    }, pad=bpad, shadows=lambda W, H: [Shadow((0, 0, W, H), r, dy=2.5, blur=7, color=T.GLOW, alpha=0.55)] + bshadow(W, H),
        shadow_states=("default",))

    # flat tool buttons: invisible until hovered
    kv.frame("tbutton", k, {
        "normal": lambda W, H: [],
        "focused": lambda W, H: soft_hover(W, H, r),
        "pressed": lambda W, H: inset_layers(W, H, r, depth=6),
        "toggled": lambda W, H: inset_layers(W, H, r, depth=6),
        "disabled": lambda W, H: [],
    })

    # ---- fields --------------------------------------------------------------------------
    fpad = (2, 2, 2, 2)
    kv.frame("lineedit", k, {
        "normal": lambda W, H: inset_layers(W, H, r, depth=6),
        "focused": lambda W, H: inset_layers(W, H, r, depth=6) + [ring_layer(W, H, r, 2, 1.6, accent_grad(0, -2, 0, H + 2))],
        "pressed": lambda W, H: inset_layers(W, H, r, depth=6) + [ring_layer(W, H, r, 2, 1.6, accent_grad(0, -2, 0, H + 2))],
        "toggled": lambda W, H: inset_layers(W, H, r, depth=6) + [ring_layer(W, H, r, 2, 1.6, accent_grad(0, -2, 0, H + 2))],
        "disabled": lambda W, H: inset_layers(W, H, r, depth=6, strength=0.5),
    }, pad=fpad)

    # ---- views, menus, tabs ----------------------------------------------------------------
    r2, k2 = 6, 6
    kv.frame("itemview", k2, {
        "normal": lambda W, H: [],
        "focused": lambda W, H: soft_hover(W, H, r2),
        "pressed": lambda W, H: inset_layers(W, H, r2, depth=5) + [tint(W, H, r2, 0.28)],
        "toggled": lambda W, H: inset_layers(W, H, r2, depth=5) + [tint(W, H, r2, 0.24)],
        "disabled": lambda W, H: [],
    })
    kv.frame("menuitem", k2, {
        "normal": lambda W, H: [],
        "focused": lambda W, H: inset_layers(W, H, r2, depth=5) + [tint(W, H, r2, 0.18)],
        "pressed": lambda W, H: inset_layers(W, H, r2, depth=5) + [tint(W, H, r2, 0.28)],
        "toggled": lambda W, H: inset_layers(W, H, r2, depth=5) + [tint(W, H, r2, 0.18)],
    })
    kv.frame("menubaritem", k2, {
        "normal": lambda W, H: [],
        "focused": lambda W, H: soft_hover(W, H, r2),
        "pressed": lambda W, H: inset_layers(W, H, r2, depth=5),
        "toggled": lambda W, H: inset_layers(W, H, r2, depth=5),
    })

    def underline(W, H):
        return Layer([[(k - 0.01, H - 4), (W - k + 0.01, H - 4), (W - k + 0.01, H - 1.5), (k - 0.01, H - 1.5)]],
                     accent_grad(k, 0, W - k, 0))

    kv.frame("tab", k, {
        "normal": lambda W, H: [],
        "focused": lambda W, H: soft_hover(W, H, r),
        "pressed": lambda W, H: inset_layers(W, H, r, depth=6) + [underline(W, H)],
        "toggled": lambda W, H: inset_layers(W, H, r, depth=6) + [underline(W, H)],
        "disabled": lambda W, H: [],
    })

    # popups: raised card + soft shadow. Kvantum's convention for translucent popups:
    #   <element>-normal-*       the card alone (used when there is no compositor)
    #   <element>-shadow-*       card edge + shadow, frame.<side> + <popup>_shadow_depth thick
    #   <element>-shadow-hint-*  how much of each -shadow piece is shadow (as a fraction of its size)
    # Without the -shadow pieces Kvantum falls back to its built-in theme's grey shadow box.
    def popup(element, rr, kk, size):
        def shadows(W, H):
            return raised_shadows(W, H, rr, size=size) + [Shadow((0, 0, W, H), rr, blur=2, spread=0.5, alpha=0.45)]
        probe = Frame(k=kk, L=48)
        depth = int(math.ceil(max(shadow_extent(shadows(probe.W, probe.H)))))
        kv.frame(element, kk, {"normal": lambda W, H: raised_layers(W, H, rr)}, L=48)
        fr = Frame(k=kk, L=48, pad=(depth,) * 4)
        fr.layers = raised_layers(fr.W, fr.H, rr)
        fr.shadows = shadows(fr.W, fr.H)
        fr.emit(doc, f"{element}-shadow", style="kvantum", positions=[p for p in POSITIONS if p != "center"])
        piece = kk + depth
        _, oy = doc.place(4 * piece, piece)
        for i, side in enumerate(("left", "top", "right", "bottom")):
            w, h = (depth, piece) if side in ("left", "right") else (piece, depth)
            doc.hint(f"{element}-shadow-hint-{side}", i * piece, oy, w, h)
        return depth

    menu_depth = popup("menu", 10, 10, 0.35)
    tip_depth = popup("tooltip", 8, 8, 0.25)

    # ---- containers ------------------------------------------------------------------------
    kv.frame("common", 8, {"normal": lambda W, H: inset_layers(W, H, 8, depth=6, strength=0.7),
                           "focused": lambda W, H: inset_layers(W, H, 8, depth=6, strength=0.7),
                           "disabled": lambda W, H: inset_layers(W, H, 8, depth=6, strength=0.4)})
    kv.frame("group", 12, {"normal": lambda W, H: raised_layers(W, H, 12)}, L=48)
    kv.frame("tabframe", 10, {"normal": lambda W, H: raised_layers(W, H, 10)}, L=48)

    def engraved_bottom(W, H, right=False):
        out = [Layer([[(-1, H - 2), (W + 1, H - 2), (W + 1, H - 1), (-1, H - 1)]], T.ENGRAVED, 0.8),
               Layer([[(-1, H - 1), (W + 1, H - 1), (W + 1, H), (-1, H)]], "#ffffff", 0.04)]
        if right:
            out += [Layer([[(W - 2, 5), (W - 1, 5), (W - 1, H - 5), (W - 2, H - 5)]], T.ENGRAVED, 0.8),
                    Layer([[(W - 1, 5), (W, 5), (W, H - 5), (W - 1, H - 5)]], "#ffffff", 0.04)]
        return out

    kv.frame("header", 4, {"normal": lambda W, H: engraved_bottom(W, H, True),
                           "focused": lambda W, H: soft_hover(W, H, 0) + engraved_bottom(W, H, True),
                           "pressed": lambda W, H: inset_layers(W, H, 0, depth=4) + engraved_bottom(W, H, True),
                           "toggled": lambda W, H: engraved_bottom(W, H, True)})

    # ---- range controls ---------------------------------------------------------------------
    gk = 3
    kv.frame("slider", gk, {
        "normal": lambda W, H: inset_layers(W, H, gk, depth=3, strength=1.1),
        "focused": lambda W, H: inset_layers(W, H, gk, depth=3, strength=1.1),
        # Kvantum paints the filled part of the groove with the 'toggled' state. It draws slider
        # grooves upright and rotates them for horizontal sliders, so the gradient runs top-to-bottom (top ends up on the left).
        "toggled": lambda W, H: [Layer([roundrect_poly(0, 0, W, H, gk)], accent_grad(0, 0, 0, H))],
        "disabled": lambda W, H: inset_layers(W, H, gk, depth=3, strength=0.6),
    }, L=48)
    pk = 4
    kv.frame("progress", pk, {"normal": lambda W, H: inset_layers(W, H, pk, depth=4),
                              "disabled": lambda W, H: inset_layers(W, H, pk, depth=4, strength=0.5)}, L=48)
    kv.frame("progress-pattern", pk, {"normal": lambda W, H: [Layer([roundrect_poly(0, 0, W, H, pk)], accent_grad(0, 0, W, 0))],
                                      "disabled": lambda W, H: [Layer([roundrect_poly(0, 0, W, H, pk)], T.TEXT_DIM, 0.5)]}, L=48)
    sk = 5
    kv.frame("scrollbargroove", sk, {"normal": lambda W, H: inset_layers(W, H, sk, depth=4, strength=0.8),
                                     "focused": lambda W, H: inset_layers(W, H, sk, depth=4, strength=0.8),
                                     "disabled": lambda W, H: inset_layers(W, H, sk, depth=4, strength=0.4)}, L=40)

    def thumb(top, btm):
        def fn(W, H):
            inner = roundrect_poly(2, 2, W - 4, H - 4, sk - 2)
            return [Layer([inner], Grad(0, 2, 0, H - 2, [(0, top, 1), (1, btm, 1)])),
                    Layer([inner, roundrect_poly(2, 3, W - 4, H - 5, sk - 2)], "#ffffff", 0.08)]
        return fn

    kv.frame("scrollbarslider", sk, {"normal": thumb("#474b53", "#3a3e45"), "focused": thumb("#5b6069", "#4a4e56"),
                                     "pressed": thumb("#6a6f79", "#565b64"), "disabled": thumb("#33363c", "#2e3137")}, L=40)

    # ---- knob (slider handle) ------------------------------------------------------------------
    def knob(state):
        s = 24
        c, d = s / 2, 18
        rad = d / 2
        if state == "pressed":
            body = Grad(c + rad, c - rad, c - rad, c + rad, [(0, T.PINK, 1), (0.45, T.VIOLET, 1), (1, T.BLUE, 1)])
            ring = ("#ffffff", 0.14)
            sh = [Shadow((c - rad, c - rad, d, d), rad, dy=2.5, blur=8, color=T.GLOW, alpha=0.6, ellipse=True)]
        else:
            hi, mid, lo = {"normal": (T.KNOB_HI, T.KNOB_MID, T.KNOB_LO), "focused": ("#ffffff", "#c9cbd0", "#a8aab0"),
                           "disabled": ("#8d8f94", "#6f7176", "#606267")}[state]
            body = RGrad(c - 0.2 * d, c - 0.3 * d, d * 0.95, [(0, hi, 1), (0.7, mid, 1), (1, lo, 1)])
            ring = (T.KNOB_RING if state != "disabled" else "#7a7c80", 0.9)
            sh = []
        sh.append(Shadow((c - rad, c - rad, d, d), rad, dy=2.5, blur=5, alpha=0.6, ellipse=True))
        circle = ellipse_poly(c, c - 1, rad, rad)
        layers = [Layer([circle], body), Layer([circle, ellipse_poly(c, c - 1, rad - 1.4, rad - 1.4)], ring[0], ring[1])]
        kv.icon(f"slidercursor-{state}", s, layers, sh)

    for st in ("normal", "focused", "pressed", "disabled"):
        knob(st)

    # ---- indicators ---------------------------------------------------------------------------
    s = 18
    c = s / 2

    def box_well(rad=5, strength=1.0):
        shape = roundrect_poly(1, 1, s - 2, s - 2, rad)
        return [Layer([shape], Grad(0, 1, 0, s - 1, [(0, T.WELL, 1), (1, T.BG, 1)])),
                Layer([shape], Grad(0, 1, 0, 6, [(0, "#000000", 0.55 * strength), (1, "#000000", 0)])),
                Layer([shape], Grad(1, 0, 5, 0, [(0, "#000000", 0.3 * strength), (1, "#000000", 0)])),
                Layer([shape], Grad(0, s - 1, 0, s - 5, [(0, "#ffffff", 0.05), (1, "#ffffff", 0)]))]

    def box_on(rad=5):
        shape = roundrect_poly(1, 1, s - 2, s - 2, rad)
        return [Layer([shape], accent_grad(s, 0, 0, s)),
                Layer([shape, roundrect_poly(1, 2, s - 2, s - 3, rad)], "#ffffff", 0.2)]

    def hover_ring(rad=5):
        return [Layer([roundrect_poly(1, 1, s - 2, s - 2, rad), roundrect_poly(2, 2, s - 4, s - 4, rad - 1)], "#ffffff", 0.14)]

    glow = [Shadow((1, 1, s - 2, s - 2), 5, dy=1.5, blur=6, color=T.GLOW, alpha=0.6)]
    check = stroke("M5,9.4 L8,12.3 L13.2,6.2", "#ffffff", 2.2)
    dash = stroke("M5.5,9 L12.5,9", "#ffffff", 2.2)
    for st in ("normal", "focused", "pressed", "disabled"):
        dim = st == "disabled"
        kv.icon(f"checkbox-{st}", s, box_well(strength=1.2 if st == "pressed" else 1.0) + (hover_ring() if st == "focused" else []))
        if dim:
            kv.icon(f"checkbox-checked-{st}", s, box_well(), extra=stroke("M5,9.4 L8,12.3 L13.2,6.2", T.TEXT_DIM, 2.2))
            kv.icon(f"checkbox-tristate-{st}", s, box_well(), extra=stroke("M5.5,9 L12.5,9", T.TEXT_DIM, 2.2))
        else:
            kv.icon(f"checkbox-checked-{st}", s, box_on(), glow if st != "pressed" else [], extra=check)
            kv.icon(f"checkbox-tristate-{st}", s, box_on(), glow if st != "pressed" else [], extra=dash)

        circ = ellipse_poly(c, c, c - 1, c - 1)
        well = [Layer([circ], Grad(0, 1, 0, s - 1, [(0, T.WELL, 1), (1, T.BG, 1)])),
                Layer([circ], RGrad(c + 1.2, c + 1.8, c, [(0.7, "#000000", 0), (1, "#000000", 0.6 if st == "pressed" else 0.5)]))]
        ring = [Layer([circ, ellipse_poly(c, c, c - 2, c - 2)], "#ffffff", 0.14)] if st == "focused" else []
        kv.icon(f"radio-{st}", s, well + ring)
        dot = ellipse_poly(c, c, 4, 4)
        dot_paint = T.TEXT_DIM if dim else accent_grad(c + 4, c - 4, c - 4, c + 4)
        kv.icon(f"radio-checked-{st}", s, well + ring + [Layer([dot], dot_paint)],
                [] if dim else [Shadow((c - 4, c - 4, 8, 8), 4, dy=1, blur=5, color=T.GLOW, alpha=0.7, ellipse=True)])

    # arrows (combo boxes, spin boxes, menus, scroll buttons)
    arrows = {"down": "M5,7 L9,11 L13,7", "up": "M5,11 L9,7 L13,11", "left": "M11,5 L7,9 L11,13", "right": "M7,5 L11,9 L7,13"}
    colors = {"normal": T.TEXT_MUTED, "focused": T.TEXT, "pressed": T.TEXT, "toggled": T.TEXT, "disabled": T.TEXT_DIM}
    for name, d in arrows.items():
        for st, col in colors.items():
            kv.icon(f"arrow-{name}-{st}", s, extra=stroke(d, col, 1.8))
    for st, col in colors.items():
        kv.icon(f"carrow-{st}", s, extra=stroke(arrows["down"], col, 1.8))
        kv.icon(f"spin-up-{st}", s, extra=stroke(arrows["up"], col, 1.8))
        kv.icon(f"spin-down-{st}", s, extra=stroke(arrows["down"], col, 1.8))
        kv.icon(f"spin-plus-{st}", s, extra=stroke("M9,5 L9,13 M5,9 L13,9", col, 1.8))
        kv.icon(f"spin-minus-{st}", s, extra=stroke("M5,9 L13,9", col, 1.8))
        kv.icon(f"tree-plus-{st}", s, extra=stroke(arrows["right"], col, 1.6))
        kv.icon(f"tree-minus-{st}", s, extra=stroke(arrows["down"], col, 1.6))

    # keyboard focus ring: Kvantum looks up focus-top, focus-topleft, ... (no state)
    # Kvantum draws it inside the control (around the label), so keep it a soft light line,
    # readable on both the charcoal and the gradient default button.
    fr = Frame(k=6, L=32)
    fr.layers = [ring_layer(fr.W, fr.H, 6, 0, 1.2, "#ffffff", 0.38)]
    fr.emit(doc, "focus", style="kvantum")
    # an empty default-button marker, so Kvantum doesn't draw its fallback corner triangle
    kv.icon("button-default-indicator", 8)
    kv.frames["focus"] = (6, 6, 6, 6)

    return kv, menu_depth, tip_depth


def config(kv: Kv, menu_depth, tip_depth):
    fw = kv.frames

    def frame(el):
        t, r, b, l = fw[el]
        return f"frame.top={f(t)}\nframe.right={f(r)}\nframe.bottom={f(b)}\nframe.left={f(l)}"

    text = (f"text.normal.color={T.TEXT}\ntext.focus.color=#ffffff\ntext.press.color=#ffffff\n"
            f"text.toggle.color=#ffffff\ntext.disabled.color={T.TEXT_DIM}")
    return f"""[%General]
author=Neu Dark contributors
comment=Dark neumorphic soft UI: one charcoal material, magenta-violet-blue accents
x11drag=menubar_and_primary_toolbar
alt_mnemonic=true
left_tabs=false
attach_active_tab=false
mirror_doc_tabs=true
group_toolbar_buttons=false
toolbar_item_spacing=2
toolbar_interior_spacing=4
spread_progressbar=true
composite=true
menu_shadow_depth={menu_depth}
tooltip_shadow_depth={tip_depth}
spread_menuitems=false
splitter_width=6
scroll_width=10
scroll_min_extent=40
slider_width=6
slider_handle_width=24
slider_handle_length=24
check_size=18
center_toolbar_handle=true
textless_progressbar=false
progressbar_thickness=8
menubar_mouse_tracking=true
toolbutton_style=0
double_click=false
translucent_windows=false
blurring=false
popup_blurring=false
vertical_spin_indicators=false
inline_spin_indicators=false
spin_button_width=22
fill_rubberband=false
merge_menubar_with_toolbar=true
small_icon_size=16
large_icon_size=32
button_icon_size=16
toolbar_icon_size=22
combo_as_lineedit=true
combo_menu=true
hide_combo_checkboxes=true
combo_focus_rect=false
animate_states=true
button_contents_shift=false
groupbox_top_label=true
joined_inactive_tabs=false
layout_spacing=6
layout_margin=10
scrollbar_in_view=true
transient_scrollbar=true
transient_groove=true
submenu_overlap=0
tooltip_delay=-1
tree_branch_line=false
no_window_pattern=true
respect_DE=true
scrollable_menu=true
submenu_delay=250
no_inactiveness=true
reduce_window_opacity=0
reduce_menu_opacity=0
click_behavior=0
contrast=1.00
intensity=1.00
saturation=1.00
dialog_button_layout=0
shadowless_popup=false
drag_from_buttons=false
menu_blur_radius=0
tooltip_blur_radius=0
dark_titlebar=true

[GeneralColors]
window.color={T.BG}
base.color={T.WELL}
alt.base.color={T.SURFACE_BTM}
button.color={T.SURFACE_TOP}
light.color=#3a3e45
mid.light.color=#33363c
dark.color={T.ENGRAVED}
mid.color=#1f2125
highlight.color={T.VIOLET}
inactive.highlight.color=#6f42d9
text.color={T.TEXT}
window.text.color={T.TEXT}
button.text.color={T.TEXT}
disabled.text.color={T.TEXT_DIM}
tooltip.base.color={T.SURFACE_TOP}
tooltip.text.color={T.TEXT}
highlight.text.color=#ffffff
link.color={T.LINK}
link.visited.color={T.VISITED}
progress.indicator.text.color=#ffffff

[Hacks]
transparent_dolphin_view=false
transparent_ktitle_label=true
transparent_menutitle=true
respect_darkness=true
kcapacitybar_as_progressbar=true
force_size_grip=false
iconless_pushbutton=false
iconless_menu=false
disabled_icon_opacity=60
normal_default_pushbutton=false
single_top_toolbar=true
tint_on_mouseover=0
no_selection_tint=true
transparent_arrow_button=true
middle_click_scroll=false
kinetic_scrolling=false
noninteger_translucency=false
style_vertical_toolbars=false
blur_only_active_window=false

[PanelButtonCommand]
frame=true
frame.element=button
{frame("button")}
frame.expansion=0
interior=true
interior.element=button
indicator.element=arrow
indicator.size=10
{text}
text.shadow=false
text.margin.top=3
text.margin.bottom=3
text.margin.left=8
text.margin.right=8
text.iconspacing=6
min_width=+0.5font
min_height=+0.4font

[PanelButtonTool]
inherits=PanelButtonCommand
frame.element=tbutton
interior.element=tbutton
{frame("tbutton")}
text.margin.left=4
text.margin.right=4
min_width=0
min_height=0

[ToolbarButton]
inherits=PanelButtonTool

[DropDownButton]
inherits=PanelButtonCommand
indicator.element=arrow-down

[ComboBox]
inherits=PanelButtonCommand
indicator.element=carrow
indicator.size=15

[LineEdit]
frame=true
frame.element=lineedit
{frame("lineedit")}
interior=true
interior.element=lineedit
text.margin.left=6
text.margin.right=6

[IndicatorSpinBox]
inherits=PanelButtonCommand
frame=true
interior=true
indicator.element=spin
indicator.size=15
text.margin.left=0
text.margin.right=0
min_width=0

[RadioButton]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=radio
{text}
text.margin.left=4

[CheckBox]
inherits=PanelButtonCommand
frame=false
interior=true
interior.element=checkbox
{text}
text.margin.left=4

[Focus]
frame=true
frame.element=focus
{frame("focus")}
frame.patternsize=0

[GenericFrame]
frame=true
frame.element=common
{frame("common")}
interior=false

[TabFrame]
frame=true
frame.element=tabframe
{frame("tabframe")}
interior=true
interior.element=tabframe

[GroupBox]
frame=true
frame.element=group
{frame("group")}
interior=true
interior.element=group
text.bold=false
text.normal.color={T.TEXT_MUTED}

[TabBarFrame]
frame=false
interior=false

[Tab]
frame=true
frame.element=tab
{frame("tab")}
interior=true
interior.element=tab
text.normal.color={T.TEXT_MUTED}
text.focus.color={T.TEXT}
text.press.color=#ffffff
text.toggle.color=#ffffff
text.margin.top=4
text.margin.bottom=4
text.margin.left=10
text.margin.right=10
indicator.element=arrow

[ToolboxTab]
inherits=PanelButtonCommand

[ItemView]
frame=true
frame.element=itemview
{frame("itemview")}
interior=true
interior.element=itemview
{text}
text.margin.left=4
text.margin.right=4
min_width=+0.3font
min_height=+0.3font

[HeaderSection]
frame=true
frame.element=header
{frame("header")}
interior=true
interior.element=header
text.normal.color={T.TEXT_MUTED}
text.focus.color={T.TEXT}
text.bold=false
indicator.element=arrow
text.margin.left=6
text.margin.right=6

[MenuItem]
frame=true
frame.element=menuitem
{frame("menuitem")}
interior=true
interior.element=menuitem
indicator.element=arrow
{text}
text.margin.top=4
text.margin.bottom=4
text.margin.left=6
text.margin.right=6
min_height=+0.4font

[Menu]
frame=true
frame.element=menu
{frame("menu")}
interior=true
interior.element=menu
frame.expansion=0

[MenuBarItem]
frame=true
frame.element=menubaritem
{frame("menubaritem")}
interior=true
interior.element=menubaritem
{text}
text.margin.left=8
text.margin.right=8

[MenuBar]
frame=false
interior=false

[ToolTip]
frame=true
frame.element=tooltip
{frame("tooltip")}
interior=true
interior.element=tooltip
text.normal.color={T.TEXT}
text.margin.left=4
text.margin.right=4

[Toolbar]
frame=false
interior=false
indicator.element=toolbar

[Dock]
frame=false
interior=false

[DockTitle]
frame=false
interior=false
text.normal.color={T.TEXT_MUTED}

[TitleBar]
frame=false
interior=false

[StatusBar]
frame=false
interior=false

[Window]
interior=false
frame=false

[Splitter]
frame=false
interior=false

[SizeGrip]
indicator.element=resize-grip

[Scrollbar]
indicator.element=arrow
indicator.size=10

[ScrollbarGroove]
frame=true
frame.element=scrollbargroove
{frame("scrollbargroove")}
interior=true
interior.element=scrollbargroove

[ScrollbarSlider]
frame=true
frame.element=scrollbarslider
{frame("scrollbarslider")}
interior=true
interior.element=scrollbarslider

[Slider]
frame=true
frame.element=slider
{frame("slider")}
interior=true
interior.element=slider
frame.expansion=0

[SliderCursor]
frame=false
interior=true
interior.element=slidercursor

[Progressbar]
frame=true
frame.element=progress
{frame("progress")}
interior=true
interior.element=progress
text.normal.color={T.TEXT}
text.bold=false
frame.expansion=0

[ProgressbarContents]
frame=true
frame.element=progress-pattern
{frame("progress-pattern")}
interior=true
interior.element=progress-pattern
frame.expansion=0

[IndicatorArrow]
indicator.element=arrow
indicator.size=10

[TreeExpander]
indicator.element=tree
indicator.size=12

[RubberBand]
frame=false
interior=false
"""


def build():
    kv, md, td = build_svg()
    return {f"{T.ID}.svg": kv.doc.tostring(), f"{T.ID}.kvconfig": config(kv, md, td)}
