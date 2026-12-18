"""Tiny SVG toolkit for 9-slice theme frames.

Every themed surface in KDE (Plasma FrameSvg, Aurorae, Kvantum) is a 9-slice:
four corners, four stretchable edges and a stretchable centre, each a separate
SVG element whose bounding box is its tile size. This module draws a whole
"template" surface once, from vector layers (polygons with solid or gradient
paint) and raster layers (blurred drop shadows / glows), then cuts it into the
nine pieces and emits them with the right ids.

Shapes are polygonised (arcs become 24 segments per quarter), which lets us
clip any layer to any tile with Sutherland-Hodgman and keeps edges crisp at any
scale. Shadows are rasterised at 3x with a real gaussian blur and embedded as
PNG data URIs: they are soft anyway, so upscaling them is invisible.
"""
from __future__ import annotations

import base64
import io
import math
from dataclasses import dataclass, field

import numpy as np
from PIL import Image

from . import tokens as T

RASTER_SCALE = 3
ARC_SEGMENTS = 24
POSITIONS = ["topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright"]


def f(v: float) -> str:
    """Format a number compactly."""
    s = f"{v:.3f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


# ---------------------------------------------------------------- geometry

def roundrect_poly(x, y, w, h, r, rb=None, seg=None):
    """Convex polygon for a rounded rectangle (clockwise in screen coords). rb = bottom radius."""
    r = max(0.0, min(r, w / 2, h / 2))
    rb = r if rb is None else max(0.0, min(rb, w / 2, h / 2))
    pts = []
    corners = [  # centre, start angle, radius
        (x + w - r, y + r, -90, r),
        (x + w - rb, y + h - rb, 0, rb),
        (x + rb, y + h - rb, 90, rb),
        (x + r, y + r, 180, r),
    ]
    for cx, cy, a0, r in corners:
        if seg is None:
            seg_n = max(4, min(ARC_SEGMENTS, int(math.ceil(r * 1.5))))
        else:
            seg_n = seg
        if r == 0:
            pts.append((cx, cy))
            continue
        for i in range(seg_n + 1):
            a = math.radians(a0 + 90 * i / seg_n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def ellipse_poly(cx, cy, rx, ry, seg=96):
    return [(cx + rx * math.cos(2 * math.pi * i / seg), cy + ry * math.sin(2 * math.pi * i / seg)) for i in range(seg)]


def clip_poly(poly, x0, y0, x1, y1):
    """Sutherland-Hodgman clip of a polygon to an axis-aligned rectangle."""
    def clip(pts, inside, inter):
        out = []
        if not pts:
            return out
        prev = pts[-1]
        for cur in pts:
            if inside(cur):
                if not inside(prev):
                    out.append(inter(prev, cur))
                out.append(cur)
            elif inside(prev):
                out.append(inter(prev, cur))
            prev = cur
        return out

    def ix(xc):
        return lambda p, q: (xc, p[1] + (q[1] - p[1]) * (xc - p[0]) / (q[0] - p[0]))

    def iy(yc):
        return lambda p, q: (p[0] + (q[0] - p[0]) * (yc - p[1]) / (q[1] - p[1]), yc)

    pts = poly
    pts = clip(pts, lambda p: p[0] >= x0, ix(x0))
    pts = clip(pts, lambda p: p[0] <= x1, ix(x1))
    pts = clip(pts, lambda p: p[1] >= y0, iy(y0))
    pts = clip(pts, lambda p: p[1] <= y1, iy(y1))
    return pts


def poly_d(poly, dx=0.0, dy=0.0):
    if len(poly) < 3:
        return ""
    return "M" + " L".join(f"{f(px + dx)},{f(py + dy)}" for px, py in poly) + " Z"


# ---------------------------------------------------------------- paints

@dataclass
class Grad:
    """Linear gradient in template (user space) coordinates."""
    x1: float
    y1: float
    x2: float
    y2: float
    stops: list  # [(offset, color, opacity)]


@dataclass
class RGrad:
    """Radial gradient in template coordinates (focal point = centre)."""
    cx: float
    cy: float
    r: float
    stops: list


@dataclass
class Layer:
    """A vector layer: one or more polygons (even-odd) painted with a colour or gradient."""
    polys: list
    paint: object  # "#rrggbb" or Grad
    opacity: float = 1.0


@dataclass
class Shadow:
    """A raster drop shadow / glow of a rounded rect (CSS box-shadow semantics)."""
    rect: tuple  # x, y, w, h of the casting shape
    radius: float
    dx: float = 0
    dy: float = 0
    blur: float = 0  # CSS blur radius (sigma = blur / 2)
    spread: float = 0
    color: str = "#000000"
    alpha: float = 0.5
    ellipse: bool = False


# ---------------------------------------------------------------- raster

def _gauss_kernel(sigma):
    if sigma <= 0:
        return np.array([1.0])
    rad = int(math.ceil(sigma * 3))
    x = np.arange(-rad, rad + 1)
    k = np.exp(-(x * x) / (2 * sigma * sigma))
    return k / k.sum()


def _blur(a, sigma):
    if sigma <= 0:
        return a
    k = _gauss_kernel(sigma)
    a = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 0, a)
    a = np.apply_along_axis(lambda m: np.convolve(m, k, mode="same"), 1, a)
    return a


def _rr_coverage(xs, ys, x, y, w, h, r):
    """Anti-aliased coverage of a rounded rect sampled at pixel centres (in template units)."""
    r = max(0.0, min(r, w / 2, h / 2))
    cx, cy = x + w / 2, y + h / 2
    qx = np.abs(xs - cx) - (w / 2 - r)
    qy = np.abs(ys - cy) - (h / 2 - r)
    outside = np.hypot(np.maximum(qx, 0), np.maximum(qy, 0))
    inside = np.minimum(np.maximum(qx, qy), 0)
    d = outside + inside - r  # signed distance, template units
    return np.clip(0.5 - d * RASTER_SCALE, 0, 1)


def _ellipse_coverage(xs, ys, x, y, w, h):
    cx, cy, rx, ry = x + w / 2, y + h / 2, w / 2, h / 2
    k = np.hypot((xs - cx) / rx, (ys - cy) / ry)
    d = (k - 1) * min(rx, ry)
    return np.clip(0.5 - d * RASTER_SCALE, 0, 1)


def hex_rgb(c):
    c = c.lstrip("#")
    return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))


def render_shadows(shadows, x0, y0, x1, y1, knockout=None):
    """Composite shadows into an RGBA float image covering [x0,x1]x[y0,y1].

    knockout=(x, y, w, h, r) cuts the casting shape out, like CSS box-shadow: Plasma sometimes
    paints the shadow item above the surface, so the shadow must not darken it."""
    s = RASTER_SCALE
    W, H = int(round((x1 - x0) * s)), int(round((y1 - y0) * s))
    rgb = np.zeros((H, W, 3))
    a = np.zeros((H, W))
    for sh in shadows:
        sigma = sh.blur / 2 * s
        p = int(math.ceil(sigma * 3)) + 2  # sample beyond the tile so the blur sees the whole shape
        xs = x0 + (np.arange(-p, W + p) + 0.5) / s
        ys = y0 + (np.arange(-p, H + p) + 0.5) / s
        XS, YS = np.meshgrid(xs, ys)
        x, y, w, h = sh.rect
        x, y, w, h = x + sh.dx - sh.spread, y + sh.dy - sh.spread, w + 2 * sh.spread, h + 2 * sh.spread
        if sh.ellipse:
            cov = _ellipse_coverage(XS, YS, x, y, w, h)
        else:
            cov = _rr_coverage(XS, YS, x, y, w, h, sh.radius + sh.spread)
        cov = _blur(cov, sigma)[p:p + H, p:p + W] * sh.alpha
        col = np.array(hex_rgb(sh.color)) / 255.0
        # CSS order: the first shadow is on top
        new_a = a + cov * (1 - a)
        rgb = np.where(new_a[..., None] > 0,
                       (rgb * a[..., None] + col * cov[..., None] * (1 - a[..., None])) / np.maximum(new_a, 1e-9)[..., None],
                       rgb)
        a = new_a
    if knockout is not None:
        xs = x0 + (np.arange(W) + 0.5) / s
        ys = y0 + (np.arange(H) + 0.5) / s
        XS, YS = np.meshgrid(xs, ys)
        kx, ky, kw, kh, kr = knockout
        # shrink by a hair so the anti-aliased rim of the surface still gets a contact shadow
        a = a * (1 - _rr_coverage(XS, YS, kx + 0.5, ky + 0.5, kw - 1, kh - 1, max(0, kr - 0.5)))
    return np.dstack([rgb, a[..., None]])


def png_uri(img):
    arr = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    buf = io.BytesIO()
    Image.fromarray(arr, "RGBA").save(buf, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


# ---------------------------------------------------------------- document

class SvgDoc:
    """Collects gradient defs and elements; assigns sheet positions so the file stays browsable."""

    def __init__(self):
        self.defs: list[str] = []
        self.body: list[str] = []
        self._gid = 0
        self._grad_cache: dict = {}
        self.cursor_y = 0.0
        self.width = 0.0

    def grad_id(self, g: Grad, dx: float, dy: float) -> str:
        key = (g.x1 + dx, g.y1 + dy, g.x2 + dx, g.y2 + dy, tuple(g.stops))
        if key in self._grad_cache:
            return self._grad_cache[key]
        self._gid += 1
        gid = f"g{self._gid}"
        stops = "".join(
            f'<stop offset="{f(o)}" stop-color="{c}" stop-opacity="{f(op)}"/>' for o, c, op in g.stops)
        self.defs.append(
            f'<linearGradient id="{gid}" gradientUnits="userSpaceOnUse" x1="{f(g.x1 + dx)}" y1="{f(g.y1 + dy)}" '
            f'x2="{f(g.x2 + dx)}" y2="{f(g.y2 + dy)}">{stops}</linearGradient>')
        self._grad_cache[key] = gid
        return gid

    def paint(self, p, dx, dy):
        if isinstance(p, RGrad):
            key = ("r", p.cx + dx, p.cy + dy, p.r, tuple(p.stops))
            if key not in self._grad_cache:
                self._gid += 1
                gid = f"g{self._gid}"
                stops = "".join(f'<stop offset="{f(o)}" stop-color="{c}" stop-opacity="{f(op)}"/>' for o, c, op in p.stops)
                self.defs.append(f'<radialGradient id="{gid}" gradientUnits="userSpaceOnUse" cx="{f(p.cx + dx)}" '
                                 f'cy="{f(p.cy + dy)}" r="{f(p.r)}">{stops}</radialGradient>')
                self._grad_cache[key] = gid
            return f"url(#{self._grad_cache[key]})"
        if isinstance(p, Grad):
            return f"url(#{self.grad_id(p, dx, dy)})"
        return p

    def place(self, w, h, gap=12):
        """Reserve a strip of the sheet; returns the offset to draw a template at."""
        oy = self.cursor_y
        self.cursor_y += h + gap
        self.width = max(self.width, w)
        return 0.0, oy

    def layer_paths(self, layers, clip, dx, dy):
        out = []
        x0, y0, x1, y1 = clip
        for L in layers:
            ds = []
            for poly in L.polys:
                c = clip_poly(poly, x0, y0, x1, y1)
                d = poly_d(c, dx, dy)
                if d:
                    ds.append(d)
            if not ds:
                continue
            op = f' opacity="{f(L.opacity)}"' if L.opacity < 1 else ""
            out.append(f'<path d="{" ".join(ds)}" fill="{self.paint(L.paint, dx, dy)}" fill-rule="evenodd"{op}/>')
        return out

    def element(self, eid, rect, layers=(), shadows=(), dx=0.0, dy=0.0, shadow_img=None, extra=""):
        """Emit one element: invisible bounds rect + raster shadows + clipped vector layers."""
        x0, y0, x1, y1 = rect
        parts = [f'<rect x="{f(x0 + dx)}" y="{f(y0 + dy)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" fill="none"/>']
        if shadows:
            img = render_shadows(shadows, x0, y0, x1, y1) if shadow_img is None else shadow_img
            if img[..., 3].max() > 1 / 255:
                parts.append(
                    f'<image x="{f(x0 + dx)}" y="{f(y0 + dy)}" width="{f(x1 - x0)}" height="{f(y1 - y0)}" '
                    f'preserveAspectRatio="none" xlink:href="{png_uri(img)}"/>')
        parts += self.layer_paths(layers, rect, dx, dy)
        if extra:
            parts.append(f'<g transform="translate({f(dx)},{f(dy)})">{extra}</g>')
        self.body.append(f'<g id="{eid}">' + "".join(parts) + "</g>")

    def hint(self, eid, x, y, w, h):
        """Hint elements (margins, sizes): only their size matters. Drawn invisible.

        A zero size must be written as a tiny non-zero number (as Breeze does): KSvg treats a
        0-sized element as missing and falls back to the corner-tile size."""
        def size(v):
            return f(v) if v > 0 else "1e-8"
        self.body.append(f'<rect id="{eid}" x="{f(x)}" y="{f(y)}" width="{size(w)}" height="{size(h)}" fill="none"/>')

    def raw(self, s):
        self.body.append(s)

    def tostring(self):
        w = max(self.width, 10)
        h = max(self.cursor_y, 10)
        return (
            '<?xml version="1.0" encoding="UTF-8"?>\n'
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="{f(w)}" height="{f(h)}" viewBox="0 0 {f(w)} {f(h)}">\n'
            f'<defs>{"".join(self.defs)}</defs>\n' + "\n".join(self.body) + "\n</svg>\n")


# ---------------------------------------------------------------- frames

@dataclass
class Frame:
    """A 9-slice surface.

    The visible shape sits at [0,W]x[0,H] with W = H = 2*k + L. `pad` extends the
    image outward (top, right, bottom, left) to hold shadows or rings. Tiles are cut
    at -pad, k, W-k, W+pad. `layers` / `shadows` are in template coordinates.
    """
    k: float
    L: float = 32
    pad: tuple = (0, 0, 0, 0)
    layers: list = field(default_factory=list)
    shadows: list = field(default_factory=list)
    ky: float | None = None   # vertical cut (defaults to k)
    kb: float | None = None   # bottom cut (defaults to ky)
    W: float | None = None    # template shape size (defaults to 2k + L)
    H: float | None = None
    three: bool = False       # horizontal 3-slice: left / center / right only
    knockout: float | None = None  # radius: cut the shape [0,W]x[0,H] out of the shadows

    def __post_init__(self):
        if self.ky is None:
            self.ky = self.k
        if self.kb is None:
            self.kb = self.ky
        if self.W is None:
            self.W = 2 * self.k + self.L
        if self.H is None:
            self.H = self.ky + self.kb + self.L

    def cuts(self):
        pt, pr, pb, pl = self.pad
        xs = [-pl, self.k, self.W - self.k, self.W + pr]
        if self.three:
            ys = [-pt, -pt, self.H + pb, self.H + pb]
        else:
            ys = [-pt, self.ky, self.H - self.kb, self.H + pb]
        return xs, ys

    def emit(self, doc: SvgDoc, name, style="plasma", positions=POSITIONS, gap=12):
        """style 'plasma': prefix-topleft / center is prefix-center (or bare names when name == '').
        style 'kvantum': name-topleft / centre is just name."""
        xs, ys = self.cuts()
        tw, th = xs[-1] - xs[0], ys[-1] - ys[0]
        ox, oy = doc.place(tw + 3 * gap, th + 2 * gap, gap)
        full = None
        if self.shadows:
            ko = None if self.knockout is None else (0, 0, self.W, self.H, self.knockout)
            full = render_shadows(self.shadows, xs[0], ys[0], xs[-1], ys[-1], knockout=ko)
        idx = 0
        for row in range(3):
            for col in range(3):
                pos = POSITIONS[idx]
                idx += 1
                if pos not in positions:
                    continue
                x0, x1 = xs[col], xs[col + 1]
                y0, y1 = ys[row], ys[row + 1]
                if x1 - x0 <= 0 or y1 - y0 <= 0:
                    continue
                # spread tiles apart on the sheet for readability
                dx = ox - xs[0] + col * gap
                dy = oy - ys[0] + row * gap
                if style == "kvantum":
                    eid = name if pos == "center" else f"{name}-{pos}"
                else:
                    eid = pos if not name else f"{name}-{pos}"
                img = None
                if full is not None:
                    s = RASTER_SCALE
                    img = full[int(round((y0 - ys[0]) * s)):int(round((y1 - ys[0]) * s)),
                               int(round((x0 - xs[0]) * s)):int(round((x1 - xs[0]) * s))]
                doc.element(eid, (x0, y0, x1, y1), self.layers, self.shadows, dx, dy, shadow_img=img)
        return ox, oy


def margins(doc: SvgDoc, prefix, t, r, b, l, kind="margin"):
    """Plasma hint-{side}-margin / -inset elements."""
    p = f"{prefix}-" if prefix else ""
    oy = doc.cursor_y
    doc.hint(f"{p}hint-top-{kind}", 0, oy, 4, t)
    doc.hint(f"{p}hint-bottom-{kind}", 8, oy, 4, b)
    doc.hint(f"{p}hint-left-{kind}", 16, oy, l, 4)
    doc.hint(f"{p}hint-right-{kind}", 24 + l, oy, r, 4)
    doc.cursor_y += max(t, b, 4) + 8


# ---------------------------------------------------------------- recipes

def body_grad(H, top=T.SURFACE_TOP, btm=T.SURFACE_BTM):
    return Grad(0, 0, 0, H, [(0, top, 1), (1, btm, 1)])


def well_grad(H):
    return Grad(0, 0, 0, H, [(0, T.WELL, 1), (1, T.BG, 1)])


def accent_grad(x1, y1, x2, y2, opacity=1.0):
    return Grad(x1, y1, x2, y2, [(0, T.PINK, opacity), (0.5, T.VIOLET, opacity), (1, T.BLUE, opacity)])


def raised_layers(W, H, r, hilite=True, top=T.SURFACE_TOP, btm=T.SURFACE_BTM):
    """Raised surface: same material as the background, lit from above."""
    shape = roundrect_poly(0, 0, W, H, r)
    out = [Layer([shape], body_grad(H, top, btm))]
    if hilite:
        # 1px catch-light along the top edge, fading out down the corners
        inner = roundrect_poly(0, 1, W, H - 1, r)
        out.append(Layer([shape, inner], Grad(0, 0, 0, r + 2, [(0, "#ffffff", 0.075), (0.6, "#ffffff", 0.0), (1, "#ffffff", 0)])))
    return out


def inset_layers(W, H, r, depth=7, strength=1.0):
    """Recessed well: darker floor, inner shadow from the top-left, faint light at the bottom-right."""
    shape = roundrect_poly(0, 0, W, H, r)
    a = 0.5 * strength
    return [
        Layer([shape], well_grad(H)),
        Layer([shape], Grad(0, 0, 0, depth, [(0, "#000000", a), (1, "#000000", 0)])),
        Layer([shape], Grad(0, 0, depth * 0.8, 0, [(0, "#000000", a * 0.6), (1, "#000000", 0)])),
        Layer([shape], Grad(0, H, 0, H - depth * 0.7, [(0, "#ffffff", 0.05 * strength), (1, "#ffffff", 0)])),
        Layer([shape], Grad(W, 0, W - depth * 0.6, 0, [(0, "#ffffff", 0.035 * strength), (1, "#ffffff", 0)])),
    ]


def ring_layer(W, H, r, out, width, paint, opacity=1.0):
    """A ring sitting `out` px outside the shape, `width` px thick."""
    o = roundrect_poly(-out, -out, W + 2 * out, H + 2 * out, r + out)
    i = roundrect_poly(-out + width, -out + width, W + 2 * (out - width), H + 2 * (out - width), max(0, r + out - width))
    return Layer([o, i], paint, opacity)


def raised_shadows(W, H, r, size=1.0, alpha=1.0):
    """The kit's --neu-raised recipe, scaled for desktop density."""
    return [
        Shadow((0, 0, W, H), r, dy=6 * size, blur=10 * size, color="#000000", alpha=0.35 * alpha),
        Shadow((0, 0, W, H), r, dy=18 * size, blur=30 * size, spread=-6 * size, color="#000000", alpha=0.5 * alpha),
    ]


def glow_shadows(W, H, r, size=1.0, alpha=1.0, ellipse=False):
    return [Shadow((0, 0, W, H), r, dy=10 * size, blur=28 * size, color=T.GLOW, alpha=0.45 * alpha, ellipse=ellipse)]


def shadow_extent(shadows):
    """(top, right, bottom, left) reach of a set of shadows beyond the shape, rounded up."""
    t = r = b = l = 0
    for s in shadows:
        reach = 1.5 * s.blur + s.spread  # ~3 sigma
        t = max(t, reach - s.dy)
        b = max(b, reach + s.dy)
        l = max(l, reach - s.dx)
        r = max(r, reach + s.dx)
    return tuple(int(math.ceil(max(0, v))) for v in (t, r, b, l))
