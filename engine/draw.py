"""Drawing primitives. All coordinates are in a 720x1280 logical frame.

Rendering happens at SS times the logical size and is downscaled at the end,
which gives smooth (anti-aliased) lines. Every shape goes through the camera,
so zooms, pans and shakes apply to the whole scene consistently.
"""
import math

W, H = 720, 1280
SS = 2
OUT = (12, 13, 18)  # outline colour used everywhere (one consistent ink)


class Cam:
    def __init__(self, zoom=1.0, cx=W / 2, cy=H / 2, shake=0.0, t=0.0, ss=None):
        self.z = zoom
        self.cx, self.cy = cx, cy
        self.ss = ss or SS
        self.sx = math.sin(t * 61.0) * shake + math.sin(t * 23.0) * shake * 0.5
        self.sy = math.cos(t * 47.0) * shake

    def p(self, x, y):
        return ((W / 2 + (x - self.cx) * self.z + self.sx) * self.ss,
                (H / 2 + (y - self.cy) * self.z + self.sy) * self.ss)

    def s(self, v):
        return v * self.z * self.ss


def ease(t):
    """Smootherstep: starts and stops even more gently than smoothstep (no visible jolt)."""
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (6 * t - 15) + 10)


def lerp(a, b, t):
    return a + (b - a) * t


def shade(col, k):
    return tuple(max(0, min(255, int(c * k))) for c in col)


def mix(a, b, t):
    return tuple(int(lerp(x, y, t)) for x, y in zip(a, b))


def rect(d, c, x0, y0, x1, y1, fill=None, outline=OUT, w=3):
    a, b = c.p(x0, y0), c.p(x1, y1)
    d.rectangle([min(a[0], b[0]), min(a[1], b[1]), max(a[0], b[0]), max(a[1], b[1])],
                fill=fill, outline=outline if w else None, width=max(1, int(c.s(w))) if w else 0)


def rrect(d, c, x0, y0, x1, y1, r, fill=None, outline=OUT, w=3):
    a, b = c.p(x0, y0), c.p(x1, y1)
    d.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=c.s(r), fill=fill,
                        outline=outline if w else None, width=max(1, int(c.s(w))) if w else 0)


def poly(d, c, pts, fill=None, outline=OUT, w=3):
    d.polygon([c.p(*q) for q in pts], fill=fill, outline=outline if w else None,
              width=max(1, int(c.s(w))) if w else 0)


def circ(d, c, x, y, r, fill=None, outline=OUT, w=3):
    X, Y = c.p(x, y)
    R = c.s(r)
    d.ellipse([X - R, Y - R, X + R, Y + R], fill=fill, outline=outline if w else None,
              width=max(1, int(c.s(w))) if w else 0)


def ell(d, c, x, y, rx, ry, fill=None, outline=OUT, w=3):
    X, Y = c.p(x, y)
    d.ellipse([X - c.s(rx), Y - c.s(ry), X + c.s(rx), Y + c.s(ry)], fill=fill,
              outline=outline if w else None, width=max(1, int(c.s(w))) if w else 0)


def line(d, c, pts, w=3, fill=OUT, round_caps=True):
    d.line([c.p(*q) for q in pts], fill=fill, width=max(1, int(c.s(w))), joint="curve")
    if round_caps:
        for q in (pts[0], pts[-1]):
            X, Y = c.p(*q)
            r = c.s(w) / 2
            d.ellipse([X - r, Y - r, X + r, Y + r], fill=fill)


def limb(d, c, a, b, w, col):
    """A thick outlined limb (sleeve, trouser leg)."""
    line(d, c, [a, b], w=w + 5, fill=OUT)
    line(d, c, [a, b], w=w, fill=col)


def arc(d, c, x, y, r, a0, a1, w=3, fill=OUT):
    X, Y = c.p(x, y)
    R = c.s(r)
    d.arc([X - R, Y - R, X + R, Y + R], a0, a1, fill=fill, width=max(1, int(c.s(w))))


def glow(d, c, pts=None, col=(255, 255, 255), alpha=0.4, blur=0.0, circle=None):
    """Translucent shape (light beams, haze, glass glare) blended onto the frame.
    pts: polygon points, or circle=(x, y, r). blur in logical px softens the edge."""
    from PIL import Image, ImageDraw, ImageFilter
    img = d._image
    if circle:
        x, y, r = circle
        pts = [(x - r, y - r), (x + r, y + r)]
    sp = [c.p(*q) for q in pts]
    pad = c.s(blur) * 2 + 4
    x0 = int(max(0, min(p[0] for p in sp) - pad)); x1 = int(min(img.size[0], max(p[0] for p in sp) + pad))
    y0 = int(max(0, min(p[1] for p in sp) - pad)); y1 = int(min(img.size[1], max(p[1] for p in sp) + pad))
    if x1 <= x0 or y1 <= y0 or alpha <= 0:
        return
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    md = ImageDraw.Draw(m)
    loc = [(p[0] - x0, p[1] - y0) for p in sp]
    a = int(255 * max(0.0, min(1.0, alpha)))
    if circle:
        md.ellipse(loc, fill=a)
    else:
        md.polygon(loc, fill=a)
    if blur > 0:
        m = m.filter(ImageFilter.GaussianBlur(c.s(blur)))
    img.paste(col, (x0, y0, x1, y1), m)


def rotated(d, c, px, py, ang, fn):
    """Draw fn(layer_draw) on a transparent layer, rotate it by ang degrees (counter-clockwise) around the
    logical point (px, py) and paste it back. Lets a head tip over smoothly instead of flipping."""
    from PIL import Image, ImageDraw
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(layer))
    if abs(ang) > 0.01:
        X, Y = c.p(px, py)
        layer = layer.rotate(ang, resample=Image.BICUBIC, center=(X, Y))
    img.paste(layer, (0, 0), layer)
