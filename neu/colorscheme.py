"""KDE colour scheme (.colors). Drives Qt widget styles, Plasma text colours and window titles.

A colour scheme can't hold gradients, so the accent becomes the middle stop (violet)
wherever KDE asks for a single colour: selection, focus, hover decoration.
"""
from . import tokens as T


def rgb(h):
    h = h.lstrip("#")
    return ",".join(str(int(h[i:i + 2], 16)) for i in (0, 2, 4))


def section(name, bg, bg_alt, fg=T.TEXT, fg_inactive=T.TEXT_MUTED, fg_active=T.PINK):
    return f"""[Colors:{name}]
BackgroundAlternate={rgb(bg_alt)}
BackgroundNormal={rgb(bg)}
DecorationFocus={rgb(T.VIOLET)}
DecorationHover={rgb(T.VIOLET)}
ForegroundActive={rgb(fg_active)}
ForegroundInactive={rgb(fg_inactive)}
ForegroundLink={rgb(T.LINK)}
ForegroundNegative={rgb(T.NEGATIVE)}
ForegroundNeutral={rgb(T.NEUTRAL)}
ForegroundNormal={rgb(fg)}
ForegroundPositive={rgb(T.POSITIVE)}
ForegroundVisited={rgb(T.VISITED)}
"""


def build():
    parts = [
        """[ColorEffects:Disabled]
Color=41,44,49
ColorAmount=0.35
ColorEffect=2
ContrastAmount=0.6
ContrastEffect=1
IntensityAmount=0
IntensityEffect=0

[ColorEffects:Inactive]
ChangeSelectionColor=true
Color=41,44,49
ColorAmount=0
ColorEffect=0
ContrastAmount=0
ContrastEffect=0
Enable=false
IntensityAmount=0
IntensityEffect=0
""",
        section("Button", T.SURFACE_TOP, T.SURFACE_BTM),
        section("Complementary", T.BG, T.SURFACE_BTM),
        section("Header", T.BG, T.SURFACE_BTM),
        section("Header][Inactive", T.BG, T.SURFACE_BTM),
        # Selection: violet; text on it must stay white
        section("Selection", T.VIOLET, "#6f42d9", fg="#ffffff", fg_inactive="#e6dcff", fg_active="#ffffff"),
        section("Tooltip", T.SURFACE_TOP, T.BG),
        # Views (lists, text areas) are recessed wells
        section("View", T.WELL, T.SURFACE_BTM),
        section("Window", T.BG, T.SURFACE_TOP),
        f"""[General]
ColorScheme={T.ID}
Name={T.NAME}
shadeSortColumn=true

[KDE]
contrast=4

[WM]
activeBackground={rgb(T.BG)}
activeBlend={rgb(T.BG)}
activeForeground={rgb(T.TEXT)}
inactiveBackground={rgb(T.BG)}
inactiveBlend={rgb(T.BG)}
inactiveForeground={rgb(T.TEXT_DIM)}
""",
    ]
    return "\n".join(parts)
