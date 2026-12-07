"""Props, and text that always fits inside its box."""
import math
from PIL import ImageFont
from .draw import OUT, rect, rrect, poly, circ, ell, line, shade

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT_REG = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
_fc = {}


def font(px, bold=True):
    key = (int(px), bold)
    if key not in _fc:
        _fc[key] = ImageFont.truetype(FONT if bold else FONT_REG, max(6, int(px)))
    return _fc[key]


def fit_text(d, c, text, x0, y0, x1, y1, color=OUT, max_px=40, bold=True, align="center", spacing=1.18):
    """Wrap and shrink text until it fits inside the logical box (x0,y0)-(x1,y1)."""
    bw, bh = c.s(x1 - x0), c.s(y1 - y0)
    px = c.s(max_px)
    words = text.split()
    lines = [text]
    while True:
        f = font(px, bold)
        lines, cur = [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if d.textlength(trial, font=f) <= bw or not cur:
                cur = trial
            else:
                lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
        lh = px * spacing
        if len(lines) * lh <= bh and all(d.textlength(l, font=f) <= bw for l in lines):
            break
        if px <= 6:
            break
        px *= 0.9
    f = font(px, bold)
    X0, Y0 = c.p(x0, y0)
    total = len(lines) * px * spacing
    y = Y0 + (bh - total) / 2
    for l in lines:
        tw = d.textlength(l, font=f)
        x = X0 + (bw - tw) / 2 if align == "center" else X0
        d.text((x, y), l, font=f, fill=color)
        y += px * spacing


def walkie(d, c, x, y, s=1.0, t=0.0, on=False, angle=0.0):
    """Walkie-talkie centred at (x, y)."""
    body = (54, 58, 52)
    line(d, c, [(x + 10 * s, y - 34 * s), (x + 12 * s, y - 70 * s)], w=6 * s)  # antenna
    rrect(d, c, x - 18 * s, y - 36 * s, x + 18 * s, y + 34 * s, 6 * s, fill=body, w=3 * s)
    for i in range(4):
        line(d, c, [(x - 10 * s, y - 24 * s + i * 7 * s), (x + 10 * s, y - 24 * s + i * 7 * s)], w=2 * s,
             fill=(30, 32, 30), round_caps=False)
    rect(d, c, x - 11 * s, y + 6 * s, x + 11 * s, y + 20 * s, fill=(120, 150, 110) if on else (60, 70, 60), w=2 * s)
    if on:
        fit_text(d, c, "CH 6", x - 10 * s, y + 7 * s, x + 10 * s, y + 19 * s, color=(20, 40, 20), max_px=9 * s)
    led = (255, 60, 50) if (on and (t * 2) % 1 < 0.6) else (90, 30, 30)
    circ(d, c, x + 11 * s, y - 30 * s, 3.5 * s, fill=led, w=1.5 * s)


def phone(d, c, x, y, s=1.0, t=0.0, screen=None, light=True):
    """Phone held upright, centred at (x, y). screen: text shown on it."""
    rrect(d, c, x - 22 * s, y - 40 * s, x + 22 * s, y + 40 * s, 7 * s, fill=(22, 22, 28), w=3 * s)
    glow = (120, 175, 255) if light else (40, 45, 60)
    rrect(d, c, x - 17 * s, y - 33 * s, x + 17 * s, y + 33 * s, 4 * s, fill=glow, w=0)
    if screen:
        fit_text(d, c, screen, x - 15 * s, y - 28 * s, x + 15 * s, y + 28 * s, color=(15, 25, 50), max_px=10 * s)


def flashlight(d, c, x, y, s=1.0, f=1):
    rrect(d, c, x - 8 * s, y - 26 * s, x + 8 * s, y + 18 * s, 4 * s, fill=(70, 70, 78), w=3 * s)
    rect(d, c, x - 11 * s, y - 34 * s, x + 11 * s, y - 24 * s, fill=(110, 110, 120), w=3 * s)


def held(d, c, name, x, y, s, f, t, **kw):
    if name == "walkie":
        walkie(d, c, x + f * 4 * s, y - 18 * s, s=1.15 * s, t=t, on=kw.get("on", True))
    elif name == "phone":
        phone(d, c, x + f * 2 * s, y - 26 * s, s=1.1 * s, t=t, screen=kw.get("screen"), light=kw.get("light", True))
    elif name == "flashlight":
        flashlight(d, c, x, y - 14 * s, s=1.15 * s, f=f)
    elif name == "keys":
        circ(d, c, x + f * 8 * s, y + 14 * s, 8 * s, fill=None, w=3 * s)
        for i in range(2):
            poly(d, c, [(x + f * (10 + i * 6) * s, y + 18 * s), (x + f * (14 + i * 6) * s, y + 18 * s),
                        (x + f * (14 + i * 6) * s, y + 40 * s), (x + f * (10 + i * 6) * s, y + 40 * s)],
                 (220, 190, 80), w=2 * s)


def note(d, c, x, y, text, s=1.0, k=1.0):
    """Paper note with hand-written text, (x, y) centre. k = scale-in amount."""
    if k <= 0:
        return
    w, h = 150 * s * k, 96 * s * k
    poly(d, c, [(x - w, y - h), (x + w, y - h - 6 * s), (x + w + 4 * s, y + h), (x - w + 3 * s, y + h + 5 * s)],
         (246, 236, 196), w=3 * s)
    rect(d, c, x - 30 * s * k, y - h - 14 * s, x + 30 * s * k, y - h + 10 * s, fill=(210, 210, 190), w=0)
    if k > 0.6:
        fit_text(d, c, text, x - w + 18 * s, y - h + 22 * s, x + w - 18 * s, y + h - 16 * s, color=(30, 30, 40),
                 max_px=30 * s)


def chair(d, c, x, y, s=1.0, col=(96, 70, 48)):
    """Old wooden chair seen from the front, feet at y."""
    for dx in (-36, 36):
        line(d, c, [(x + dx * s, y - 90 * s), (x + dx * s, y)], w=8 * s, fill=OUT)
        line(d, c, [(x + dx * s, y - 90 * s), (x + dx * s, y)], w=4 * s, fill=col)
    poly(d, c, [(x - 50 * s, y - 92 * s), (x + 50 * s, y - 92 * s), (x + 40 * s, y - 118 * s), (x - 40 * s, y - 118 * s)],
         shade(col, 1.15), w=3 * s)
    rect(d, c, x - 50 * s, y - 92 * s, x + 50 * s, y - 80 * s, fill=col, w=3 * s)
    for dx in (-36, 36):
        line(d, c, [(x + dx * s, y - 100 * s), (x + dx * s, y - 200 * s)], w=8 * s, fill=OUT)
        line(d, c, [(x + dx * s, y - 100 * s), (x + dx * s, y - 200 * s)], w=4 * s, fill=col)
    for i in range(3):
        rect(d, c, x - 38 * s, y - 196 * s + i * 30 * s, x + 38 * s, y - 184 * s + i * 30 * s, fill=col, w=2.5 * s)
