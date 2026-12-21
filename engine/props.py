"""Props, and text that always fits inside its box."""
import math, random
from PIL import ImageFont
from .draw import OUT, rect, rrect, poly, circ, ell, line, shade, arc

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
    elif name == "phone_back":  # phone seen from behind (its screen faces the holder and lights his face)
        px_, py_ = x + f * 2 * s, y - 26 * s
        rrect(d, c, px_ - 22 * s, py_ - 40 * s, px_ + 22 * s, py_ + 40 * s, 7 * s, fill=(38, 40, 48), w=3 * s)
        rrect(d, c, px_ - 16 * s, py_ - 34 * s, px_ - 2 * s, py_ - 18 * s, 4 * s, fill=(20, 20, 24), w=1.5 * s)
        circ(d, c, px_ - 9 * s, py_ - 26 * s, 3.5 * s, fill=(70, 80, 100), w=1 * s)
    elif name == "flashlight":
        flashlight(d, c, x, y - 14 * s, s=1.15 * s, f=f)
    elif name == "flash_side":  # a flashlight held level, pointing the way he faces (lens against a window)
        rrect(d, c, min(x - f * 26 * s, x + f * 30 * s), y - 9 * s, max(x - f * 26 * s, x + f * 30 * s), y + 11 * s, 5 * s, fill=(70, 74, 86), w=3 * s)
        poly(d, c, [(x + f * 28 * s, y - 10 * s), (x + f * 46 * s, y - 18 * s), (x + f * 46 * s, y + 20 * s), (x + f * 28 * s, y + 12 * s)], (50, 52, 62), w=3 * s)
        ell(d, c, x + f * 47 * s, y + 1 * s, 5 * s, 18 * s, fill=(255, 246, 206), w=2.4 * s)
        from .draw import glow as _gl
        _gl(d, c, [(x + f * 48 * s, y - 16 * s), (x + f * 48 * s, y + 18 * s), (x + f * 190 * s, y + 62 * s), (x + f * 190 * s, y - 62 * s)], col=(255, 246, 210), alpha=.22, blur=8 * s)
    elif name == "mug":
        rrect(d, c, x - 12 * s, y - 30 * s, x + 14 * s, y + 2 * s, 3 * s, fill=(236, 236, 230), w=3 * s)
        arc(d, c, x + 16 * s, y - 14 * s, 9 * s, -80, 80, w=3 * s)
        if kw.get("steam", True):
            k = (t * 0.8) % 1.0
            line(d, c, [(x - 2 * s, y - 36 * s - k * 20 * s), (x + 4 * s, y - 46 * s - k * 20 * s),
                        (x - 2 * s, y - 56 * s - k * 20 * s)], w=2 * s, fill=(200, 200, 210))
    elif name == "mop":
        top, bot = (x - f * 14 * s, y - 96 * s), (x + f * 44 * s, y + 146 * s)
        line(d, c, [top, bot], w=9 * s, fill=OUT)
        line(d, c, [top, bot], w=5 * s, fill=(170, 130, 80))
        rect(d, c, bot[0] - 26 * s, bot[1] - 4 * s, bot[0] + 26 * s, bot[1] + 6 * s, fill=(90, 90, 96), w=2 * s)
        for i in range(7):
            sx = bot[0] - 24 * s + i * 8 * s
            line(d, c, [(sx, bot[1] + 4 * s), (sx + math.sin(t * 3 + i) * 3 * s, bot[1] + 22 * s)], w=4 * s,
                 fill=(214, 210, 196))
    elif name == "rod":  # short ice-fishing rod; the line drops to kw['line_to'] (the hole)
        dx, dy = kw.get("dir", (1.0, 0.55))
        n = math.hypot(dx, dy)
        tip = (x + f * dx / n * 96 * s, y + dy / n * 96 * s)
        line(d, c, [(x - f * dx / n * 26 * s, y - dy / n * 26 * s), tip], w=6 * s, fill=OUT)
        line(d, c, [(x - f * dx / n * 26 * s, y - dy / n * 26 * s), (x + f * dx / n * 20 * s, y + dy / n * 20 * s)],
             w=4 * s, fill=(60, 50, 44))
        line(d, c, [(x + f * dx / n * 20 * s, y + dy / n * 20 * s), tip], w=3 * s, fill=(230, 200, 60))
        circ(d, c, x + f * 4 * s, y + 6 * s, 7 * s, fill=(150, 150, 160), w=2 * s)  # reel
        lt = kw.get("line_to")
        if lt:
            line(d, c, [tip, (lt[0], lt[1])], w=1.2, fill=(220, 220, 230), round_caps=False)
    elif name == "lantern":
        lantern(d, c, x + (0 if kw.get("hang") else f * 4 * s), y + (88 if kw.get("hang") else 34) * s, s=0.9 * s, t=t, on=kw.get("on", True))
    elif name == "monitor":  # handheld baby monitor; seen from the back unless kw['screen'] (facing us)
        mx, my = x - f * 6 * s, y - 14 * s
        line(d, c, [(mx - 14 * s, my - 30 * s), (mx - 14 * s, my - 50 * s)], w=5 * s, fill=OUT)
        line(d, c, [(mx - 14 * s, my - 30 * s), (mx - 14 * s, my - 50 * s)], w=3 * s, fill=(230, 230, 226))
        rrect(d, c, mx - 24 * s, my - 32 * s, mx + 24 * s, my + 32 * s, 9 * s, fill=(238, 238, 234), w=3 * s)
        if kw.get("screen"):
            rect(d, c, mx - 18 * s, my - 24 * s, mx + 18 * s, my + 4 * s, fill=(150, 200, 160), w=2 * s)
        else:
            for i in range(3):
                line(d, c, [(mx - 12 * s, my - 8 * s + i * 8 * s), (mx + 12 * s, my - 8 * s + i * 8 * s)], w=2 * s,
                     fill=(200, 200, 196))
            circ(d, c, mx + 14 * s, my - 24 * s, 3 * s, fill=(80, 255, 120), w=0)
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


# ------------------------------------------------------------------ gas station / livestream props
def car(d, c, x, y, s=1.0, t=0.0, dome=False, exhaust=True, col=(28, 30, 38)):
    """Dark sedan seen from the side, facing left. (x, y) = ground point under the middle."""
    win = (14, 16, 24) if not dome else (120, 104, 60)
    # body
    poly(d, c, [(x - 170 * s, y - 34 * s), (x - 160 * s, y - 78 * s), (x - 80 * s, y - 88 * s),
                (x - 44 * s, y - 140 * s), (x + 70 * s, y - 140 * s), (x + 120 * s, y - 92 * s),
                (x + 172 * s, y - 84 * s), (x + 176 * s, y - 34 * s)], col, w=3 * s)
    # windows (one split by the pillar)
    poly(d, c, [(x - 66 * s, y - 92 * s), (x - 38 * s, y - 130 * s), (x + 4 * s, y - 130 * s), (x + 4 * s, y - 92 * s)],
         win, w=3 * s)
    poly(d, c, [(x + 16 * s, y - 92 * s), (x + 16 * s, y - 130 * s), (x + 64 * s, y - 130 * s), (x + 104 * s, y - 92 * s)],
         win, w=3 * s)
    if dome:  # empty seats lit by the dome light
        for sx in (-22, 50):
            poly(d, c, [(x + (sx - 14) * s, y - 92 * s), (x + (sx - 10) * s, y - 122 * s),
                        (x + (sx + 4) * s, y - 122 * s), (x + (sx + 8) * s, y - 92 * s)], (70, 58, 40), w=2 * s)
        circ(d, c, x + 10 * s, y - 128 * s, 4 * s, fill=(255, 240, 170), w=0)
    line(d, c, [(x + 10 * s, y - 88 * s), (x + 10 * s, y - 40 * s)], w=2 * s, fill=(10, 10, 14))  # door seam
    line(d, c, [(x - 70 * s, y - 88 * s), (x - 70 * s, y - 40 * s)], w=2 * s, fill=(10, 10, 14))
    rect(d, c, x - 40 * s, y - 72 * s, x - 22 * s, y - 66 * s, fill=(90, 92, 100), w=1 * s)  # handles
    rect(d, c, x + 30 * s, y - 72 * s, x + 48 * s, y - 66 * s, fill=(90, 92, 100), w=1 * s)
    rect(d, c, x - 172 * s, y - 70 * s, x - 158 * s, y - 56 * s, fill=(60, 60, 64), w=2 * s)  # headlight (off)
    rect(d, c, x + 164 * s, y - 76 * s, x + 176 * s, y - 60 * s, fill=(90, 20, 20), w=2 * s)  # tail light
    for wx in (-112, 112):
        circ(d, c, x + wx * s, y - 30 * s, 32 * s, fill=(10, 10, 12), w=3 * s)
        circ(d, c, x + wx * s, y - 30 * s, 14 * s, fill=(80, 82, 90), w=2 * s)
    if exhaust:  # engine running: puffs drift up from the tailpipe
        for i in range(3):
            k = (t * 0.6 + i / 3.0) % 1.0
            circ(d, c, x + (186 + k * 40) * s, y - (26 + k * 70) * s, (6 + k * 16) * s,
                 fill=shade((150, 150, 160), 0.5 + 0.5 * (1 - k)), w=0)


def pump(d, c, x, y, s=1.0, num="4"):
    """Gas pump, feet at (x, y)."""
    rrect(d, c, x - 40 * s, y - 210 * s, x + 40 * s, y, 8 * s, fill=(200, 60, 50), w=3 * s)
    rect(d, c, x - 28 * s, y - 192 * s, x + 28 * s, y - 150 * s, fill=(30, 40, 50), w=2 * s)
    fit_text(d, c, "2.99", x - 24 * s, y - 188 * s, x + 24 * s, y - 154 * s, color=(120, 230, 140), max_px=16 * s)
    rect(d, c, x - 22 * s, y - 132 * s, x + 22 * s, y - 100 * s, fill=(240, 240, 240), w=2 * s)
    fit_text(d, c, num, x - 20 * s, y - 130 * s, x + 20 * s, y - 102 * s, color=OUT, max_px=26 * s)
    line(d, c, [(x + 40 * s, y - 120 * s), (x + 58 * s, y - 80 * s), (x + 50 * s, y - 30 * s)], w=5 * s)
    rect(d, c, x - 48 * s, y - 6 * s, x + 48 * s, y + 6 * s, fill=(90, 90, 96), w=2 * s)


def phone_stand(d, c, x, y, s=1.0, t=0.0):
    """Phone on a little tripod seen from behind (camera side towards us). Feet at (x, y)."""
    for dx in (-22, 0, 22):
        line(d, c, [(x, y - 60 * s), (x + dx * s, y)], w=4 * s, fill=(40, 40, 46))
    rrect(d, c, x - 22 * s, y - 120 * s, x + 22 * s, y - 52 * s, 6 * s, fill=(36, 36, 44), w=3 * s)
    circ(d, c, x - 9 * s, y - 108 * s, 5 * s, fill=(10, 10, 14), w=2 * s)  # lens
    on = (t * 1.5) % 1 < 0.6
    circ(d, c, x + 11 * s, y - 108 * s, 3.5 * s, fill=(255, 50, 40) if on else (90, 30, 30), w=0)


def chat_panel(d, c, x0, y0, x1, y1, msgs, viewers=5, t=0.0, preview=None, new_k=1.0):
    """Livestream screen: video preview on top, chat underneath.
    msgs: list of (user, text, colour). preview: dict for the mini video (door: 0..1 restroom door)."""
    from .draw import mix
    rrect(d, c, x0 - 12, y0 - 12, x1 + 12, y1 + 12, 26, fill=(14, 14, 18), w=5)
    rect(d, c, x0, y0, x1, y1, fill=(24, 24, 30), w=0)
    ph = (y1 - y0) * 0.32
    pv = preview or {}
    # mini video: back wall, restroom door behind Nico's head
    rect(d, c, x0, y0, x1, y0 + ph, fill=(150, 160, 150), w=0)
    dx0, dx1 = x0 + 30, x0 + 130
    rect(d, c, dx0, y0 + 40, dx1, y0 + ph, fill=(70, 96, 110), w=2)
    dk = pv.get("door", 0.0)
    if dk > 0:
        rect(d, c, dx0 + 2, y0 + 42, dx0 + 2 + (dx1 - dx0 - 4) * dk, y0 + ph, fill=(4, 4, 6), w=0)
    if pv.get("door_light"):
        rect(d, c, dx0, y0 + ph - 5, dx1, y0 + ph, fill=(255, 230, 150), w=0)
    import engine.characters as ch  # late import (characters imports props)
    hx, hy = (x0 + x1) / 2 + 30, y0 + ph * 0.55
    poly(d, c, [(hx - 70, y0 + ph), (hx - 60, hy + 50), (hx + 60, hy + 50), (hx + 70, y0 + ph)], (226, 98, 42), w=2)
    ch._head(d, c, hx, hy, 46, 0.8, 1, 0, 0.0, pv.get("eyes", "normal"), pv.get("mouth", "flat"), ch.NICO, t)
    rrect(d, c, x0 + 14, y0 + 14, x0 + 84, y0 + 44, 8, fill=(230, 40, 40), w=0)
    fit_text(d, c, "LIVE", x0 + 16, y0 + 16, x0 + 82, y0 + 42, color=(255, 255, 255), max_px=20)
    rrect(d, c, x1 - 110, y0 + 14, x1 - 14, y0 + 44, 8, fill=(0, 0, 0), w=0)
    circ(d, c, x1 - 92, y0 + 29, 6, fill=(255, 255, 255), w=0)
    circ(d, c, x1 - 92, y0 + 29, 2.5, fill=(0, 0, 0), w=0)
    fit_text(d, c, str(viewers), x1 - 80, y0 + 16, x1 - 18, y0 + 42, color=(255, 255, 255), max_px=20)
    # chat lines (newest at the bottom)
    rowh = 76
    top = y0 + ph + 14
    n = int((y1 - 70 - top) // rowh)
    shown = msgs[-n:]
    for i, (user, text, col) in enumerate(shown):
        yy = top + i * rowh
        if i == len(shown) - 1 and new_k < 1:
            yy += (1 - new_k) * 20
        circ(d, c, x0 + 30, yy + 30, 16, fill=tuple(col), w=0)
        f = font(c.s(26))
        d.text(c.p(x0 + 56, yy + 2), user, font=f, fill=tuple(col))
        fit_text(d, c, text, x0 + 56, yy + 32, x1 - 14, yy + 72, color=(245, 245, 245), max_px=30, bold=False,
                 align="left")
    rrect(d, c, x0 + 14, y1 - 58, x1 - 14, y1 - 14, 20, fill=(44, 44, 54), w=0)
    fit_text(d, c, "Say something...", x0 + 34, y1 - 52, x1 - 30, y1 - 20, color=(130, 130, 140), max_px=20,
             bold=False, align="left")


# ------------------------------------------------------------------ elevator props
def elevator_buttons(d, c, x0, y0, x1, y1, lit=(), pressed=None, w=3):
    """Two columns of floor buttons 1..10, bottom to top. lit: floors glowing."""
    rrect(d, c, x0, y0, x1, y1, 8, fill=(150, 154, 162), w=w)
    rows = 5
    bw = (x1 - x0) / 2
    bh = (y1 - y0 - 30) / (rows + 0.6)
    for n in range(1, 11):
        col_i = (n - 1) % 2
        row = (n - 1) // 2
        cx = x0 + bw * (col_i + 0.5)
        cy = y1 - 20 - bh * (row + 0.5) - bh * 0.6
        r = min(bw, bh) * 0.32
        on = n in lit
        if pressed == n:
            circ(d, c, cx, cy, r * 1.5, fill=(255, 210, 120), w=0)
        circ(d, c, cx, cy, r, fill=(255, 200, 90) if on else (200, 202, 210), w=w * 0.8)
        fit_text(d, c, str(n), cx - r * 0.8, cy - r * 0.7, cx + r * 0.8, cy + r * 0.7,
                 color=(60, 30, 0) if on else (40, 40, 46), max_px=r * 1.1)
    # alarm bell button at the bottom
    cy = y1 - 18 - bh * 0.25
    circ(d, c, (x0 + x1) / 2, cy, min(bw, bh) * 0.22, fill=(200, 50, 40), w=w * 0.8)


def floor_display(d, c, x0, y0, x1, y1, floor="1", arrow=0, red=False):
    rrect(d, c, x0, y0, x1, y1, 6, fill=(16, 14, 14), w=3)
    col = (255, 60, 40) if red else (255, 150, 40)
    fit_text(d, c, str(floor), x0 + (x1 - x0) * 0.35, y0 + 4, x1 - 6, y1 - 4, color=col, max_px=(y1 - y0) * 0.75)
    ax, ay, h = x0 + (x1 - x0) * 0.2, (y0 + y1) / 2, (y1 - y0) * 0.28
    if arrow > 0:
        poly(d, c, [(ax - h, ay + h * 0.6), (ax + h, ay + h * 0.6), (ax, ay - h)], col, w=0)
    elif arrow < 0:
        poly(d, c, [(ax - h, ay - h * 0.6), (ax + h, ay - h * 0.6), (ax, ay + h)], col, w=0)


def phone_post(d, c, x, y, title, lines, s=1.0, k=1.0):
    """Big phone showing a forum post: title bar and numbered rules."""
    w, h = 270 * s, 420 * s
    rrect(d, c, x - w, y - h, x + w, y + h, 40 * s, fill=(16, 16, 20), w=5)
    rect(d, c, x - w + 18 * s, y - h + 50 * s, x + w - 18 * s, y + h - 40 * s, fill=(236, 236, 240), w=0)
    rect(d, c, x - w + 18 * s, y - h + 50 * s, x + w - 18 * s, y - h + 140 * s, fill=(40, 40, 52), w=0)
    fit_text(d, c, title, x - w + 34 * s, y - h + 58 * s, x + w - 34 * s, y - h + 132 * s, color=(255, 80, 60),
             max_px=40 * s)
    n = len(lines)
    top, bot = y - h + 160 * s, y + h - 60 * s
    rh = (bot - top) / max(1, n)
    for i, ln in enumerate(lines):
        if k < (i + 1) / (n + 0.5):
            break
        fit_text(d, c, ln, x - w + 34 * s, top + i * rh + 6 * s, x + w - 34 * s, top + (i + 1) * rh - 6 * s,
                 color=(20, 20, 30), max_px=40 * s, align="left")


def lantern(d, c, x, y, s=1.0, t=0.0, on=True):
    """Camping lantern; (x, y) = bottom centre. Its bail handle goes up to the hand / hook."""
    from .draw import glow
    arc(d, c, x, y - 70 * s, 22 * s, 180, 360, w=3 * s)
    rect(d, c, x - 20 * s, y - 70 * s, x + 20 * s, y - 60 * s, fill=(40, 60, 50), w=2.5 * s)
    if on:
        fl = 0.9 + 0.1 * math.sin(t * 13) * math.sin(t * 7)
        glow(d, c, circle=(x, y - 38 * s, 70 * s), col=(255, 210, 130), alpha=0.35 * fl, blur=24 * s)
    rrect(d, c, x - 16 * s, y - 60 * s, x + 16 * s, y - 14 * s, 6 * s,
          fill=(255, 226, 150) if on else (70, 80, 90), w=2.5 * s)
    if on:
        ell(d, c, x, y - 36 * s, 5 * s, 10 * s, fill=(255, 250, 220), w=0)
    for dx in (-12, 12):
        line(d, c, [(x + dx * s, y - 60 * s), (x + dx * s, y - 14 * s)], w=2 * s, fill=(40, 60, 50))
    rect(d, c, x - 20 * s, y - 14 * s, x + 20 * s, y, fill=(40, 60, 50), w=2.5 * s)


# ------------------------------------------------------------------ mall props (ep005)
def janitor_cart(d, c, x, y, s=1.0, keys=True, t=0.0):
    """Yellow mop bucket + grey cart with a trash bag and a key ring hanging on the side. (x, y) = floor centre."""
    rect(d, c, x - 70 * s, y - 150 * s, x + 50 * s, y - 40 * s, fill=(110, 116, 124), w=3 * s)
    rect(d, c, x - 64 * s, y - 210 * s, x + 44 * s, y - 150 * s, fill=(30, 30, 34), w=3 * s)  # trash bag
    poly(d, c, [(x - 40 * s, y - 210 * s), (x - 20 * s, y - 232 * s), (x, y - 210 * s)], (30, 30, 34), w=3 * s)
    for wx in (-60, 40):
        circ(d, c, x + wx * s, y - 14 * s, 14 * s, fill=(20, 20, 22), w=3 * s)
    rect(d, c, x + 50 * s, y - 100 * s, x + 130 * s, y - 24 * s, fill=(240, 200, 40), w=3 * s)  # mop bucket
    rect(d, c, x + 56 * s, y - 92 * s, x + 124 * s, y - 84 * s, fill=(110, 150, 170), w=0)
    line(d, c, [(x + 120 * s, y - 100 * s), (x + 150 * s, y - 260 * s)], w=8 * s, fill=OUT)
    line(d, c, [(x + 120 * s, y - 100 * s), (x + 150 * s, y - 260 * s)], w=4 * s, fill=(170, 130, 80))
    if keys:
        sw = math.sin(t * 2) * 2 * s
        circ(d, c, x - 76 * s + sw, y - 116 * s, 9 * s, fill=None, w=3 * s)
        for i in range(3):
            rect(d, c, x - 80 * s + i * 5 * s + sw, y - 108 * s, x - 77 * s + i * 5 * s + sw, y - 84 * s,
                 fill=(220, 190, 80), w=1.5 * s)


def wet_floor(d, c, x, y, s=1.0):
    poly(d, c, [(x - 36 * s, y), (x - 10 * s, y - 120 * s), (x + 10 * s, y - 120 * s), (x + 36 * s, y)], (250, 210, 40), w=3 * s)
    poly(d, c, [(x - 10 * s, y - 92 * s), (x + 10 * s, y - 92 * s), (x, y - 108 * s)], OUT, w=0)
    fit_text(d, c, "CAUTION WET FLOOR", x - 22 * s, y - 80 * s, x + 22 * s, y - 20 * s, color=OUT, max_px=14 * s)


def photo(d, c, x0, y0, x1, y1, kind="kid", t=0.0, stamp=None, style=0, eye=0.0, smile=0.0):
    """One photo-booth picture, clipped to its frame. kind: 'kid' (a crying child on Santa's lap),
    'watch' (Santa alone, his head turned to Nico mopping far behind), 'nico' (Nico on its lap)."""
    from PIL import Image, ImageDraw
    from .draw import Cam
    import engine.characters as ch
    img = d._image
    layer = img.copy()
    ld = ImageDraw.Draw(layer)
    w, h = x1 - x0, y1 - y0
    # booth backdrop: red curtain with gold stars
    rect(ld, c, x0, y0, x1, y1, fill=(120, 26, 36), w=0)
    for i in range(9):
        line(ld, c, [(x0 + w * (i + 0.5) / 9, y0), (x0 + w * (i + 0.5) / 9 + 4, y1)], w=3, fill=(100, 20, 30))
    for i in range(7):
        sx, sy = x0 + w * ((i * 0.37) % 1), y0 + h * ((i * 0.53 + 0.1) % 0.6)
        circ(ld, c, sx, sy, 3, fill=(230, 190, 80), w=0)
    sc = h / 560.0
    cx = x0 + w * 0.5
    if kind == "watch":
        # the empty mall far behind: dark floor, a tiny Nico mopping
        rect(ld, c, x0 + w * 0.62, y0 + h * 0.2, x1, y1, fill=(36, 40, 52), w=0)
        rect(ld, c, x0 + w * 0.62, y0 + h * 0.75, x1, y1, fill=(70, 72, 80), w=0)
        ch.nico(ld, c, x0 + w * 0.82, y0 + h * 0.93, t, s=sc * 0.62, pose="mop", hold="mop", face=-1)
        ch.santa(ld, c, x0 + w * 0.36, y1 + 110 * sc, t, s=sc * 1.25, look=1.0, eyes="glint")
    elif kind == "nico":
        ch.santa(ld, c, cx - 30 * sc, y1 + 200 * sc, t, s=sc * 1.35, tall=0.4, eyes="void", smile=smile, look=eye)
        ch.nico(ld, c, cx + 40 * sc, y1 + 40 * sc, t, s=sc * 0.85, eyes="scared", mouth="wobble", face=0, pose="scared",
                sweat=True)
        for j in range(4):  # its long white fingers resting on Nico's shoulder
            fx_ = cx + (0 + j * 14) * sc
            pts = [(fx_ - 10 * sc, y1 - 190 * sc), (fx_ + 2 * sc, y1 - 160 * sc), (fx_ + 6 * sc, y1 - 128 * sc)]
            line(ld, c, pts, w=12 * sc, fill=OUT)
            line(ld, c, pts, w=8 * sc, fill=(244, 242, 236))
    else:
        ch.santa(ld, c, cx, y1 + 200 * sc, t, s=sc * 1.35, eyes="glint", look=eye)
        ch.kid(ld, c, cx + 50 * sc, y1 - 30 * sc, t, s=sc * 1.25, style=style, cry=True)
    if stamp:
        fit_text(ld, c, stamp, x0 + w * 0.04, y0 + h * 0.02, x0 + w * 0.42, y0 + h * 0.14, color=(255, 150, 40),
                 max_px=h * 0.09)
    mask = Image.new("L", img.size, 0)
    a, b = c.p(x0, y0), c.p(x1, y1)
    ImageDraw.Draw(mask).rectangle([a[0], a[1], b[0], b[1]], fill=255)
    img.paste(layer, (0, 0), mask)
    rect(d, c, x0, y0, x1, y1, fill=None, w=3)


def photo_strip(d, c, x, y, frames, s=1.0, t=0.0, k=1.0):
    """A photo-booth strip hanging down from (x, y): white paper with one picture per frame.
    frames: list of dicts {kind, stamp, style, eye, smile}. k 0..1: how much has printed out."""
    fw, fh, gap = 200 * s, 190 * s, 16 * s
    total = gap + len(frames) * (fh + gap) + 30 * s
    shown = total * k
    if shown <= 2:
        return
    from PIL import Image, ImageDraw
    img = d._image
    layer = img.copy()
    ld = ImageDraw.Draw(layer)
    top = y - (total - shown)
    rect(ld, c, x - fw / 2 - gap, top, x + fw / 2 + gap, top + total, fill=(246, 244, 236), w=3)
    for i, fr in enumerate(frames):
        fy = top + gap + i * (fh + gap)
        photo(ld, c, x - fw / 2, fy, x + fw / 2, fy + fh, kind=fr.get("kind", "kid"), t=t, stamp=fr.get("stamp"),
              style=fr.get("style", i), eye=fr.get("eye", 0.0), smile=fr.get("smile", 0.0))
    fit_text(ld, c, "NORTHGATE MALL", x - fw / 2, top + total - 26 * s, x + fw / 2, top + total - 6 * s,
             color=(150, 40, 40), max_px=14 * s)
    mask = Image.new("L", img.size, 0)
    a, b = c.p(-400, y), c.p(1120, 2000)
    ImageDraw.Draw(mask).rectangle([a[0], a[1], b[0], b[1]], fill=255)
    img.paste(layer, (0, 0), mask)


# ------------------------------------------------------------------ text messages (phone held up to the camera)
def texts(d, c, x, y, name, msgs, s=1.0, t=0.0, typing=False, sub="", k=1.0):
    """Big phone with a chat: msgs = list of (text, side) with side 'in' (grey, left) or 'out' (blue, right)."""
    w, h = 270 * s, 340 * s
    rrect(d, c, x - w, y - h, x + w, y + h, 40 * s, fill=(16, 16, 20), w=5)
    rect(d, c, x - w + 18 * s, y - h + 50 * s, x + w - 18 * s, y + h - 40 * s, fill=(244, 244, 248), w=0)
    rect(d, c, x - w + 18 * s, y - h + 50 * s, x + w - 18 * s, y - h + 150 * s, fill=(232, 232, 238), w=0)
    circ(d, c, x, y - h + 88 * s, 26 * s, fill=(150, 156, 170), w=0)
    fit_text(d, c, name[:1].upper(), x - 20 * s, y - h + 66 * s, x + 20 * s, y - h + 110 * s, color=(255, 255, 255),
             max_px=30 * s)
    fit_text(d, c, name, x - w + 40 * s, y - h + 116 * s, x + w - 40 * s, y - h + 146 * s, color=(30, 30, 40),
             max_px=24 * s)
    if sub:
        fit_text(d, c, sub, x - w + 40 * s, y - h + 22 * s, x + w - 40 * s, y - h + 46 * s, color=(200, 200, 210),
                 max_px=18 * s, bold=False)
    yy = y - h + 176 * s
    for i, (txt, side) in enumerate(msgs):
        n = len(txt)
        lines = max(1, int(n / 16) + 1)
        bh = (34 + lines * 44) * s
        bw = min(w * 2 - 80 * s, (90 + min(n, 16) * 24) * s)
        if side == "out":
            bx0, bx1, col, tc = x + w - 34 * s - bw, x + w - 34 * s, (40, 130, 250), (255, 255, 255)
        else:
            bx0, bx1, col, tc = x - w + 34 * s, x - w + 34 * s + bw, (222, 222, 228), (20, 20, 26)
        pop = 1.0 if i < len(msgs) - 1 else k
        if pop <= 0:
            break
        yo = (1 - pop) * 16 * s
        rrect(d, c, bx0, yy + yo, bx1, yy + bh + yo, 24 * s, fill=col, w=0)
        fit_text(d, c, txt, bx0 + 20 * s, yy + 12 * s + yo, bx1 - 20 * s, yy + bh - 12 * s + yo, color=tc,
                 max_px=38 * s, align="left", bold=False)
        yy += bh + 18 * s
    if typing:
        rrect(d, c, x - w + 34 * s, yy, x - w + 150 * s, yy + 60 * s, 24 * s, fill=(222, 222, 228), w=0)
        for j in range(3):
            up = math.sin(t * 8 - j) * 4 * s
            circ(d, c, x - w + 64 * s + j * 28 * s, yy + 30 * s - max(0, up), 7 * s, fill=(140, 140, 150), w=0)


def cracks(d, c, impacts, p, seed=3):
    """Cracked glass over the whole frame. impacts: [[x, y, at], ...]; each one spreads quickly after p >= at."""
    rnd = random.Random(seed)
    for i, (ix, iy, at) in enumerate(impacts):
        if p < at:
            continue
        g = min(1.0, (p - at) / 0.05)
        n = 9
        for j in range(n):
            a = 2 * math.pi * j / n + rnd.random() * 0.5
            ln = (160 + rnd.random() * 300) * g
            pts = [(ix, iy)]
            px_, py_ = ix, iy
            segs = 5
            for q in range(segs):
                a += (rnd.random() - 0.5) * 0.6
                px_ += math.cos(a) * ln / segs
                py_ += math.sin(a) * ln / segs
                pts.append((px_, py_))
            line(d, c, pts, w=4, fill=(20, 22, 30))
            line(d, c, pts, w=1.6, fill=(235, 245, 255))
        for r in (26, 60):  # rings around the impact
            rr = r * g
            pts = [(ix + math.cos(a) * rr * (0.85 + 0.3 * rnd.random()), iy + math.sin(a) * rr * (0.85 + 0.3 * rnd.random()))
                   for a in [2 * math.pi * q / 10 for q in range(11)]]
            line(d, c, pts, w=1.6, fill=(235, 245, 255))
        circ(d, c, ix, iy, 8 * g, fill=(235, 245, 255), w=0)
