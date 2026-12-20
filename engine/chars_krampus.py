"""Characters for ep019 'Thirteen Came Back' (the Krampus costumes in the fire hall basement).

krampus   a Krampus: shaggy fur suit, carved red mask with goat horns, fangs and a long tongue, cowbells on the belt.
          (x, y) = the floor point under it; at s = 1 its shoulders are 2.0 m up, the horn tips 2.7 m (200 px per metre).
          hang 0..1        1 = an empty costume on its hanger: hooves dangle 0.25 m above the floor, arms straight down,
                           mask lolled (loll, degrees). 0 = standing on its hooves (knees bent like a goat's).
          hanger           draw the wire hanger + hook above the head (empty costumes); tag = its number tag ("7")
          eyes 0..1        0 = the empty black eye holes of a costume, 1 = wet yellow eyes with goat pupils
          blink, look, looky, turn (head yaw in degrees: 0 faces the camera, 180 = the back of the head), drop (chin
          down 0..1), loll (roll, degrees), tongue (length: 1 = to the chin, 4 = far too long), steam 0..1 (breath
          clouds from the nostrils), breath 0..1 (chest rises), sniff 0..1 (head lifts and twitches)
          walk (leg cycle, 0..1.5), rate, crouch 0..1 (stoops 0.5 m lower), rear (seen from behind), basket (wicker
          basket on its back), basket_nico (Nico's sneakers kicking out of it), hl / hr = wrist targets [dx, dy] in
          px at s = 1 from (x, y) (None = hanging), grip 0..1 (fingers curl), ring 0..1 (the cowbells swing),
          fur = body colour, horn = horn colour, chain (draped over the chest), nico_in (Nico wearing the costume:
          his own scared eyes in the holes, sneakers instead of hooves, a smaller body), shiver
kmask     a costume mask on its own (held in Nico's hands while he pulls it on)
pov_phone first person: his hand holding the phone up with its flashlight on (bottom right)
kgrab     top layer: two furry clawed hands come in and grip the edges of the picture (k 0..1)
eyeholes  top layer: the picture seen through the eye holes of a mask (k 0..1 closes in from the full frame)
pov_blanket  first person in bed: the blanket edge across the bottom, both his hands gripping it
coat, backpack   things hanging on a hook (Nico's bedroom door)
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated
from .characters import NICO, SKIN
from . import characters as ch

FURS = {"brown": (78, 54, 40), "black": (46, 40, 42), "grey": (104, 98, 94), "red": (98, 60, 44), "dark": (58, 44, 38)}
MASK = (164, 52, 42)
MASK_D = (112, 32, 30)
HORN = (64, 54, 46)
HORN_L = (176, 160, 132)
FANG = (238, 228, 204)
TONGUE = (198, 44, 62)
TONGUE_D = (140, 26, 44)
EYE_Y = (246, 204, 64)
BELL = (150, 118, 52)
BELL_D = (96, 74, 34)
CLAW = (226, 218, 196)
HOOF = (30, 26, 26)
HOOD, HOOD_D = NICO["top"], NICO["top_d"]


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def _limb(d, c, pts, w, col, ow=4):
    line(d, c, pts, w=w + ow, fill=OUT)
    line(d, c, pts, w=w, fill=col)


def _shag(pts, amp, seed=0, step=14.0, closed=True):
    """Jagged fur outline: every edge cut into small teeth that stick out (amp px) and in."""
    out = []
    n = len(pts)
    m = n if closed else n - 1
    k = 0
    for i in range(m):
        a, b = pts[i], pts[(i + 1) % n]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy)
        cnt = max(1, int(L / step))
        nx, ny = (dy / L, -dx / L) if L > 1e-6 else (0.0, 0.0)
        for j in range(cnt):
            u = j / cnt
            px, py = a[0] + dx * u, a[1] + dy * u
            out.append((px, py))
            uu = (j + .5) / cnt
            q = amp * (.55 + .45 * _h(k, seed))
            out.append((a[0] + dx * uu + nx * q, a[1] + dy * uu + ny * q))
            k += 1
    if not closed:
        out.append(pts[-1])
    return out


def _signed_area(pts):
    return sum(pts[i][0] * pts[(i + 1) % len(pts)][1] - pts[(i + 1) % len(pts)][0] * pts[i][1] for i in range(len(pts))) / 2


def fur(d, c, pts, col, s, amp=7.0, seed=0, w=3.0, step=14.0):
    """A shaggy fur shape (teeth always point outwards)."""
    if _signed_area(pts) > 0:
        pts = pts[::-1]
    sh = _shag(pts, amp * s, seed, step * s)
    poly(d, c, sh, col, w=w * s)
    return sh


def _strands(d, c, x0, y0, x1, y1, s, col, n=10, seed=0, ln=16):
    """Little fur strokes inside an area."""
    for i in range(n):
        x = x0 + (x1 - x0) * _h(i, seed)
        y = y0 + (y1 - y0) * _h(i, seed + 1)
        a = math.pi / 2 + (_h(i, seed + 2) - .5) * .7
        line(d, c, [(x, y), (x + math.cos(a) * ln * s * .3, y + math.sin(a) * ln * s)], w=2.2 * s, fill=col)


# ------------------------------------------------------------------ the head (a rough 3D mask: features ride on a sphere)
class _Head:
    def __init__(self, hx, hy, R, turn, drop):
        self.hx, self.hy, self.R = hx, hy, R
        self.turn = math.radians(turn)
        self.drop = drop
        self.ry = 1.18  # the face is longer than it is wide

    def pt(self, phi, lat, r=1.0):
        """(phi, lat) in degrees on the mask (phi 0 = the middle of the face, + = its left = screen right when facing
        us); returns screen (x, y) and how much that spot faces the camera (cos)."""
        a = math.radians(phi) + self.turn
        la = math.radians(lat - 24 * self.drop)
        x = self.hx + self.R * r * math.sin(a) * math.cos(la)
        y = self.hy - self.R * self.ry * r * math.sin(la) + self.R * .18 * self.drop
        return (x, y), math.cos(a) * math.cos(la)


def _horn(d, c, base, side, s, R, col, turnk, up=1.0, seed=0, lx=0.0):
    """A ridged goat horn from base sweeping up, out and back. turnk = cos of the head yaw (foreshortens the sweep)."""
    bx, by = base
    pts = []
    n = 9
    for i in range(n + 1):
        u = i / n
        ox = max(-1.0, min(1.0, side)) * R * (.25 + .9 * math.sin(u * 2.3)) + lx * R * u
        oy = -R * (1.75 * u - .25 * u * u) * up
        pts.append((bx + ox * (u ** .8), by + oy))
    wid = [R * .26 * (1 - .85 * (i / n)) for i in range(n + 1)]
    left, right = [], []
    for i, (px, py) in enumerate(pts):
        a = pts[min(n, i + 1)]
        b = pts[max(0, i - 1)]
        tx, ty = a[0] - b[0], a[1] - b[1]
        L = math.hypot(tx, ty) or 1
        nx, ny = -ty / L, tx / L
        left.append((px + nx * wid[i], py + ny * wid[i]))
        right.append((px - nx * wid[i], py - ny * wid[i]))
    poly(d, c, left + right[::-1], col, w=max(1.5, 3 * s))
    for i in range(1, n - 1):  # ridges
        line(d, c, [left[i], right[i]], w=max(1.0, 2 * s), fill=shade(col, .7))
    line(d, c, [((left[1][0] + pts[1][0]) / 2, (left[1][1] + pts[1][1]) / 2), ((left[n - 2][0] + pts[n - 2][0]) / 2, (left[n - 2][1] + pts[n - 2][1]) / 2)],
         w=max(1.0, 2.5 * s), fill=shade(col, 1.25))


def head(d, c, hx, hy, s=1.0, t=0.0, turn=0.0, drop=0.0, loll=0.0, eyes=0.0, blink=0.0, look=0.0, looky=0.0, tongue=1.0,
         steam=0.0, sniff=0.0, furcol=FURS["brown"], horncol=HORN, mask=MASK, seed=0, nico_eyes=False, grin=0.0, **_):
    R = 62 * s
    if sniff > 0:
        hy -= (math.sin(t * 9) ** 2 * 7 + 6) * s * sniff
        hx += math.sin(t * 4.3) * 4 * s * sniff
        drop -= .3 * sniff

    def draw(dd):
        _head(dd, c, hx, hy, R, s, t, turn, drop, eyes, blink, look, looky, tongue, steam, furcol, horncol, mask, seed, nico_eyes, grin)
    if abs(loll) > .2:
        rotated(d, c, hx, hy + R * 1.2, -loll, draw)
    else:
        draw(d)


def _head(d, c, hx, hy, R, s, t, turn, drop, eyes, blink, look, looky, tongue, steam, furcol, horncol, mask, seed, nico_eyes, grin):
    Hd = _Head(hx, hy, R, turn, drop)
    tk = math.cos(math.radians(turn))
    # goat ears (behind), mane + beard (behind), horns
    for side in (-1, 1):
        (ex, ey), cs = Hd.pt(side * 96, 22)
        tip = (ex + R * .75 * math.sin(math.radians(side * 96 + turn)), ey + R * .28)
        poly(d, c, [(ex, ey - R * .14), tip, (ex, ey + R * .14)], shade(mask, .82), w=max(1.4, 3 * s))
        line(d, c, [(ex + (tip[0] - ex) * .2, ey), (ex + (tip[0] - ex) * .8, ey + R * .2)], w=max(1, 2 * s), fill=shade(mask, .6))
    mane = [(hx + math.cos(a) * R * 1.28, hy + R * .25 + math.sin(a) * R * 1.18) for a in [i * math.pi / 9 for i in range(18)]]
    fur(d, c, mane, shade(furcol, .92), s, amp=12, seed=seed + 5, step=16)
    # beard under the chin (goat), follows the chin
    (cx_, cy_), _ = Hd.pt(0, -70)
    fur(d, c, [(cx_ - R * .42, cy_ - R * .3), (cx_ + R * .42, cy_ - R * .3), (cx_ + R * .18, cy_ + R * .75), (cx_, cy_ + R * .95), (cx_ - R * .18, cy_ + R * .75)],
        shade(furcol, 1.12), s, amp=7, seed=seed + 7, step=10)
    for side in (-1, 1):
        (bx, by), _ = Hd.pt(side * 48, 62)
        _horn(d, c, (bx, by + R * .1), math.sin(math.radians(side * 48 + turn)) * 1.25, s, R, horncol, 1.0, seed=seed + side)
    # the head: fur all round (the back of the head), the carved face on the front half
    back = [(hx + math.cos(a) * R, hy + math.sin(a) * R * Hd.ry) for a in [i * math.pi / 14 for i in range(28)]]
    fur(d, c, back, shade(furcol, .85), s, amp=5, seed=seed + 9, step=11)
    if abs(turn) > 60:  # strands of the hair on the back of the head
        for i in range(14):
            ph = 100 + i * 12
            la = 60 - (i % 5) * 24
            (px, py), cs = Hd.pt(ph, la)
            if cs > .15:
                line(d, c, [(px, py), (px + (_h(i, 4) - .5) * R * .2, py + R * .22)], w=max(1.0, 2.4 * s), fill=shade(furcol, .62))
    a1 = max(-82 + turn, -89.5)
    a2 = min(82 + turn, 89.5)
    if a2 > a1 + 2:
        def mer(a):
            return [(hx + R * math.sin(math.radians(a)) * math.cos(math.radians(la)), hy - R * Hd.ry * math.sin(math.radians(la)))
                    for la in range(-88, 89, 8)]
        face = mer(a1) + mer(a2)[::-1]
        poly(d, c, face, mask, w=max(1.4, 3 * s))
        # forehead fur fringe over the top of the face
        fr = []
        for i in range(9):
            ph = -70 + i * 17.5
            p, cs = Hd.pt(ph, 66)
            if cs > -.05:
                fr.append(p)
        if len(fr) > 2:
            fur(d, c, fr + [(hx, hy - R * Hd.ry * .98)], shade(furcol, .95), s, amp=6, seed=seed + 3, step=9)
    _features(d, c, Hd, R, s, t, turn, eyes, blink, look, looky, tongue, steam, mask, nico_eyes, grin)


def _features(d, c, Hd, R, s, t, turn, eyes, blink, look, looky, tongue, steam, mask, nico_eyes, grin):
    W_ = max(1.2, 3 * s)

    def P(ph, la, r=1.0):
        return Hd.pt(ph, la, r)

    def patch(pts_spec, col, w=0.0, minc=.05):
        pts = [P(*q) for q in pts_spec]
        if min(cs for _, cs in pts) < minc:
            return False
        poly(d, c, [p for p, _ in pts], col, w=w)
        return True
    # carved shading: a darker rim round the face, a lighter middle
    patch([(-55, 50), (0, 58), (55, 50), (62, 0), (40, -60), (0, -72), (-40, -60), (-62, 0)], shade(mask, 1.1), 0, minc=-.2)
    # cheekbones
    for side in (-1, 1):
        patch([(side * 30, -2), (side * 58, 6), (side * 56, -16), (side * 36, -24)], shade(mask, 1.22), 0)
        a, ca = P(side * 44, -18)
        b, cb = P(side * 26, -46)
        if min(ca, cb) > .08:
            line(d, c, [a, b], w=W_ * .9, fill=shade(mask, .55))
    # deep eye sockets, slanted up and out (angry), the heavy brow ridge over them meeting in a V
    for side in (-1, 1):
        patch([(side * 8, 22), (side * 22, 30), (side * 48, 38), (side * 50, 18), (side * 34, 6), (side * 14, 8)], shade(mask, .5), 0)
        patch([(side * 4, 26), (side * 24, 36), (side * 54, 46), (side * 56, 38), (side * 26, 26), (side * 6, 16)], shade(mask, .82), W_ * .8)
    for i in (-1, 0, 1):  # wrinkles between the brows
        a, ca = P(i * 5, 30)
        b, cb = P(i * 7, 46)
        if min(ca, cb) > .1:
            line(d, c, [a, b], w=W_ * .7, fill=shade(mask, .55))
    # eyes
    for side in (-1, 1):
        (ex, ey), ce = Hd.pt(side * 27, 18)
        if ce < .06:
            continue
        rx, ry = R * .17 * max(.15, ce), R * .12
        if nico_eyes:  # Nico's own eyes behind the holes: white, wide, a small pupil
            ell(d, c, ex, ey, rx * 1.15, ry * 1.4, fill=(8, 6, 8), w=W_)
            ell(d, c, ex, ey + ry * .05, rx * .85, ry * 1.1, fill=(250, 250, 250), w=0)
            circ(d, c, ex + look * rx * .4, ey + ry * .1 + looky * ry * .3, ry * .35, fill=OUT, w=0)
            continue
        if eyes <= .5:  # empty eye holes of a costume
            ell(d, c, ex, ey, rx, ry, fill=(8, 4, 6), w=W_)
            continue
        ell(d, c, ex, ey, rx, ry, fill=EYE_Y, w=W_)
        px, py = ex + look * rx * .35, ey + looky * ry * .3
        ell(d, c, px, py, rx * .66, ry * .22, fill=(14, 10, 8), w=0)  # the goat's sideways pupil
        circ(d, c, ex - rx * .38, ey - ry * .4, max(1.0, ry * .22), fill=(255, 255, 240), w=0)
        if blink > 0:  # dark lids close over the yellow
            top = ey - ry - 1
            yl = top + 2 * ry * min(1.0, blink) + 2
            pts = [(ex - rx - 2, top - 3), (ex + rx + 2, top - 3), (ex + rx + 2, yl - ry * .3), (ex, yl), (ex - rx - 2, yl - ry * .3)]
            poly(d, c, pts, shade(mask, .45), w=W_ * .7)
            ell(d, c, ex, ey, rx, ry, fill=None, w=W_)
    # snout: a long carved nose ridge widening into a flat goat nose with flared, slanted nostrils
    patch([(-5, 26), (5, 26), (14, -4), (16, -14), (0, -18), (-16, -14), (-14, -4)], shade(mask, 1.14), W_ * .8, minc=-.1)
    line(d, c, [P(0, 22)[0], P(0, -8)[0]], w=W_ * .6, fill=shade(mask, .7)) if min(P(0, 22)[1], P(0, -8)[1]) > .1 else None
    for side in (-1, 1):
        (qx, qy), cq = Hd.pt(side * 8, -11, 1.02)
        if cq > .1:
            poly(d, c, [(qx - side * R * .02, qy - R * .05), (qx + side * R * .09 * cq, qy - R * .01), (qx + side * R * .05 * cq, qy + R * .05), (qx - side * R * .03, qy + R * .03)], (24, 8, 10), w=0)
    # mouth: wide open, fangs, the tongue hanging out
    up = [Hd.pt(ph, -30 - 6 * (abs(ph) / 50) ** 2 * 0 + 8 * (abs(ph) / 50) ** 2) for ph in range(-50, 51, 10)]
    lo = [Hd.pt(ph, -50 - 14 * grin - 10 * math.cos(math.radians(ph * 1.8)) + 8 * (abs(ph) / 50) ** 2) for ph in range(50, -51, -10)]
    vis = [p for p, cs in up + lo if cs > .02]
    if len(vis) > 4:
        poly(d, c, vis, (40, 10, 16), w=W_)
        for i, (p, cs) in enumerate(up):  # upper fangs
            if cs < .1 or i in (0, len(up) - 1):
                continue
            ln = R * (.3 if i in (2, len(up) - 3) else .1)
            wd = R * (.08 if i in (2, len(up) - 3) else .055) * cs
            poly(d, c, [(p[0] - wd, p[1] - 1), (p[0] + wd, p[1] - 1), (p[0], p[1] + ln)], FANG, w=max(1.0, 2 * s))
        for i, (p, cs) in enumerate(lo):
            if cs < .1 or i in (0, len(lo) - 1) or i % 2:
                continue
            ln = R * (.16 if i in (2, len(lo) - 3) else .08)
            wd = R * .06 * cs
            poly(d, c, [(p[0] - wd, p[1] + 1), (p[0] + wd, p[1] + 1), (p[0], p[1] - ln)], FANG, w=max(1.0, 2 * s))
    (mx, my), cm = Hd.pt(0, -46)
    if tongue > 0 and cm > -.1:
        L = R * (.75 * tongue)
        sw = math.sin(t * 2.1) * R * .1 * min(2.0, tongue)
        pts = []
        n = 8
        for i in range(n + 1):
            u = i / n
            pts.append((mx + sw * u * u + math.sin(u * 3 + t * 1.3) * R * .04 * tongue, my + L * u))
        wd = R * .17
        left = [(x - wd * (1 - .45 * i / n), y) for i, (x, y) in enumerate(pts)]
        right = [(x + wd * (1 - .45 * i / n), y) for i, (x, y) in enumerate(pts)]
        tip = (pts[-1][0], pts[-1][1] + wd * .6)
        poly(d, c, left + [tip] + right[::-1], TONGUE, w=W_)
        line(d, c, [pts[0], pts[-1]], w=max(1.0, 2 * s), fill=TONGUE_D)
    if steam > 0:
        for i in range(3):
            u = (t * .5 + i / 3) % 1.0
            for side in (-1, 1):
                (qx, qy), cq = Hd.pt(side * 9, -9, 1.07)
                if cq < 0:
                    continue
                gx = qx + side * R * (.7 + 1.4 * u) + math.sin(t * 1.3 + i) * R * .1
                gy = qy + R * (.3 * u) - R * .9 * u * u
                r = R * (.1 + .32 * u)
                glow(d, c, circle=(gx, gy, r * .8), col=(236, 240, 248), alpha=.5 * steam * math.sin(math.pi * u) ** 1.5, blur=r * .16)


# ------------------------------------------------------------------ the body
def _bell(d, c, x, y, s, ang, big=1.0):
    """A cowbell hanging from (x, y) by its strap, rotated by ang (radians, swinging)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(px, py):
        return (x + px * ca - py * sa, y + px * sa + py * ca)
    k = s * big
    line(d, c, [P(0, 0), P(0, 8 * k)], w=4 * k, fill=(50, 34, 24))
    pts = [P(-11 * k, 8 * k), P(11 * k, 8 * k), P(17 * k, 40 * k), P(-17 * k, 40 * k)]
    poly(d, c, pts, BELL, w=3 * k)
    poly(d, c, [P(-9 * k, 12 * k), P(-3 * k, 12 * k), P(-6 * k, 36 * k), P(-13 * k, 36 * k)], shade(BELL, 1.3), w=0)
    ell(d, c, *P(0, 40 * k), 17 * k * abs(ca) + 2 * k, 4 * k, fill=BELL_D, w=2 * k)
    circ(d, c, *P(math.sin(ang * 3) * 6 * k, 42 * k), 4.5 * k, fill=(40, 36, 30), w=0)


def _hand(d, c, x, y, s, ang, col, grip=0.0, side=1):
    """A furry glove / paw: four long dark fingers with pale claws, pointing along ang (radians)."""
    ux, uy = math.cos(ang), math.sin(ang)
    vx, vy = -uy, ux
    fur(d, c, [(x + vx * 17 * s - ux * 12 * s, y + vy * 17 * s - uy * 12 * s), (x - vx * 17 * s - ux * 12 * s, y - vy * 17 * s - uy * 12 * s),
               (x - vx * 15 * s + ux * 14 * s, y - vy * 15 * s + uy * 14 * s), (x + vx * 15 * s + ux * 14 * s, y + vy * 15 * s + uy * 14 * s)],
        col, s, amp=4, seed=3, step=8)
    for j in range(4):
        off = (j - 1.5) * 9 * s
        bx, by = x + vx * off + ux * 10 * s, y + vy * off + uy * 10 * s
        a = ang + (j - 1.5) * .14
        L = (30 if j in (1, 2) else 25) * s
        m = (bx + math.cos(a) * L * .55, by + math.sin(a) * L * .55)
        b2 = a + grip * 1.5 * (1 if side > 0 else -1) * .0 + grip * 1.4
        tip = (m[0] + math.cos(b2) * L * .5, m[1] + math.sin(b2) * L * .5)
        _limb(d, c, [(bx, by), m, tip], 8 * s, (52, 42, 40), ow=3 * s)
        cl = (tip[0] + math.cos(b2 + .5) * 11 * s, tip[1] + math.sin(b2 + .5) * 11 * s)
        poly(d, c, [(tip[0] - 3 * s * math.sin(b2), tip[1] + 3 * s * math.cos(b2)), (tip[0] + 3 * s * math.sin(b2), tip[1] - 3 * s * math.cos(b2)), cl], CLAW, w=max(1.0, 1.6 * s))
    # thumb
    th = (x - vx * 16 * s * side + ux * 4 * s, y - vy * 16 * s * side + uy * 4 * s)
    a = ang - side * .9
    _limb(d, c, [th, (th[0] + math.cos(a) * 18 * s, th[1] + math.sin(a) * 18 * s)], 8 * s, (52, 42, 40), ow=3 * s)


def _ik(a, b, l1, l2, side):
    dx, dy = b[0] - a[0], b[1] - a[1]
    D = max(1e-3, math.hypot(dx, dy))
    if D >= (l1 + l2) * .999:
        return (a[0] + dx * l1 / (l1 + l2), a[1] + dy * l1 / (l1 + l2))
    k = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0.0, l1 * l1 - k * k))
    m = (a[0] + dx * k / D, a[1] + dy * k / D)
    n1, n2 = (m[0] - dy / D * h, m[1] + dx / D * h), (m[0] + dy / D * h, m[1] - dx / D * h)
    return max((n1, n2), key=lambda q: q[0] * side)


def _shoe(d, c, x, y, s, side):
    ell(d, c, x + side * 2 * s, y - 9 * s, 20 * s, 12 * s, fill=(240, 240, 240), w=3 * s)
    line(d, c, [(x - 19 * s, y - 1 * s), (x + 21 * s, y - 1 * s)], w=4 * s, fill=(190, 55, 45))


def _hoof(d, c, x, y, s, hang, col=HOOF):
    """Split goat hoof. hang 1 = dangling, toe down."""
    if hang > .5:
        pts = [(x - 15 * s, y - 26 * s), (x + 15 * s, y - 26 * s), (x + 12 * s, y), (x - 12 * s, y)]
        poly(d, c, pts, col, w=3 * s)
        line(d, c, [(x, y - 14 * s), (x, y)], w=2.5 * s, fill=(70, 64, 62))
    else:
        pts = [(x - 20 * s, y - 24 * s), (x + 18 * s, y - 24 * s), (x + 22 * s, y), (x - 22 * s, y)]
        poly(d, c, pts, col, w=3 * s)
        line(d, c, [(x, y - 12 * s), (x, y)], w=2.5 * s, fill=(70, 64, 62))


def krampus(d, c, x, y, t=0.0, s=1.0, hang=0.0, hanger=False, tag=None, eyes=0.0, blink=0.0, look=0.0, looky=0.0, turn=0.0,
            drop=0.0, loll=0.0, tongue=1.0, steam=0.0, breath=0.0, sniff=0.0, walk=0.0, rate=1.0, crouch=0.0, rear=False,
            basket=False, basket_nico=0.0, hl=None, hr=None, grip=0.0, ring=0.0, ring_ph=0.0, fur_name="brown", horn_name="dark",
            chain=False, mask_col=None, nico_in=False, shiver=False, sway=1.0, seed=0, grin=0.0, kick=0.0, part="all", head_only=False, **_):
    furcol = FURS.get(fur_name, FURS["brown"])
    horncol = HORN if horn_name == "dark" else HORN_L
    mcol = tuple(mask_col) if mask_col else MASK
    if nico_in:  # Nico inside a costume: a smaller figure on his own sneakers
        s = s * .74
    jit = math.sin(t * 55) * 2.0 * s if shiver else 0.0
    hang = max(0.0, min(1.0, hang))
    ph = t * 4.6 * rate
    bob = abs(math.sin(ph)) * 8 * s * min(1.0, walk)
    brt = math.sin(t * 1.25) * 4 * s * breath
    lift = 80 * s * hang  # hooves off the floor (0.4 m)
    low = crouch * 100 * s
    pend = math.sin(t * 1.1 + seed) * 2.5 * s * hang * sway  # an empty suit sways a little on its hanger
    x0 = x + jit + pend * .3
    sh_y = y - 400 * s + low + bob * .5 - brt
    hip_y = y - 240 * s + low * 1.3 + bob * .4
    hx, hy = x0 + pend, sh_y - 52 * s + low * .1 + max(0.0, drop) * 26 * s
    if head_only:
        head(d, c, hx, hy, s, t, turn=turn, drop=drop, loll=loll, eyes=eyes, blink=blink, look=look, looky=looky, tongue=tongue,
             steam=steam, sniff=sniff, furcol=furcol, horncol=horncol, mask=mcol, seed=seed, nico_eyes=nico_in, grin=grin)
        return
    # hanger hook above the head
    if hanger and not rear:
        hk = hy - 120 * s
        line(d, c, [(hx, hy - 50 * s), (hx, hk)], w=3.2 * s, fill=(150, 152, 160))
        arc(d, c, hx + 7 * s, hk, 7 * s, 180, 360, w=3.2 * s, fill=(150, 152, 160))
        if tag:
            ty = hy - 96 * s
            line(d, c, [(hx, hy - 88 * s), (hx + 14 * s, ty)], w=1.4 * s, fill=(200, 200, 190))
            rrect(d, c, hx + 8 * s, ty, hx + 38 * s, ty + 24 * s, 3 * s, fill=(246, 236, 200), w=2 * s)
            from .props import fit_text
            fit_text(d, c, str(tag), hx + 10 * s, ty + 2 * s, hx + 36 * s, ty + 22 * s, color=(30, 30, 40), max_px=max(6, int(20 * s)))
    # basket behind the shoulders (seen from the front: its rim shows above them)
    if basket and not rear:
        poly(d, c, [(x0 - 82 * s, sh_y - 64 * s), (x0 + 82 * s, sh_y - 64 * s), (x0 + 70 * s, sh_y + 40 * s), (x0 - 70 * s, sh_y + 40 * s)], (150, 112, 64), w=3 * s)
        ell(d, c, x0, sh_y - 64 * s, 82 * s, 16 * s, fill=(110, 80, 46), w=3 * s)
    # legs
    for side in (-1, 1):
        q = ph + (0 if side < 0 else math.pi)
        up_ = max(0.0, math.sin(q)) * 26 * s * min(1.0, walk)
        fwd = math.cos(q) * 10 * s * min(1.0, walk)
        hip = (x0 + side * 34 * s, hip_y)
        if nico_in:
            kk = math.sin(t * 8 + side * 1.7) * 22 * s * kick
            foot = (x0 + side * 30 * s + kk, y - abs(kk) * .4)
            knee = (x0 + side * 34 * s, (hip_y + y) / 2)
            fur(d, c, [(hip[0] - 22 * s, hip[1]), (hip[0] + 22 * s, hip[1]), (foot[0] + 22 * s, foot[1] - 22 * s), (foot[0] - 22 * s, foot[1] - 22 * s)], furcol, s, amp=6, seed=seed + side)
            _shoe(d, c, foot[0], foot[1], s, side)
            continue
        foot_h = (x0 + side * 28 * s, y - lift)
        foot_s = (x0 + side * (36 + crouch * 30) * s + fwd * side * .3, y - up_)
        foot = (foot_h[0] + (foot_s[0] - foot_h[0]) * (1 - hang), foot_h[1] + (foot_s[1] - foot_h[1]) * (1 - hang))
        knee_s = (x0 + side * (48 + crouch * 40) * s, hip_y + (y - hip_y) * .45 - up_ * .5)
        hock_s = (x0 + side * (30 + crouch * 22) * s, y - 60 * s - up_)
        knee_h = (x0 + side * 31 * s, hip_y + (foot_h[1] - hip_y) * .45)
        hock_h = (x0 + side * 29 * s, foot_h[1] - 50 * s)
        knee = (knee_h[0] + (knee_s[0] - knee_h[0]) * (1 - hang), knee_h[1] + (knee_s[1] - knee_h[1]) * (1 - hang))
        hock = (hock_h[0] + (hock_s[0] - hock_h[0]) * (1 - hang), hock_h[1] + (hock_s[1] - hock_h[1]) * (1 - hang))
        col = furcol if side > 0 else shade(furcol, .9)
        # thigh: a wide shaggy trouser
        th = [(hip[0] - 30 * s, hip[1] - 6 * s), (hip[0] + 30 * s, hip[1] - 6 * s), (knee[0] + 26 * s, knee[1]), (knee[0] - 26 * s, knee[1])]
        fur(d, c, th, col, s, amp=8, seed=seed + 10 + side)
        # shin down to the hoof (goat: thinner, with a long fringe)
        _limb(d, c, [knee, hock, (foot[0], foot[1] - 18 * s)], 30 * s, col, ow=5 * s)
        fur(d, c, [(hock[0] - 20 * s, hock[1] - 8 * s), (hock[0] + 20 * s, hock[1] - 8 * s), (foot[0] + 17 * s, foot[1] - 20 * s), (foot[0] - 17 * s, foot[1] - 20 * s)],
            shade(col, 1.06), s, amp=6, seed=seed + 20 + side, step=10)
        _hoof(d, c, foot[0], foot[1], s, hang)
    # torso: a big shaggy chest, narrower at the belt
    tor = [(x0 - 74 * s, sh_y + 6 * s), (x0 - 40 * s, sh_y - 16 * s), (x0 + 40 * s, sh_y - 16 * s), (x0 + 74 * s, sh_y + 6 * s),
           (x0 + 64 * s, hip_y + 4 * s), (x0 - 64 * s, hip_y + 4 * s)]
    if hang > .5 and not nico_in:  # an empty suit: the chest falls in a little
        tor = [(px + (x0 - px) * .08 * hang, py) for px, py in tor]
    fur(d, c, tor, furcol, s, amp=9, seed=seed + 30)
    if not rear:
        fur(d, c, [(x0 - 34 * s, sh_y + 14 * s), (x0 + 34 * s, sh_y + 14 * s), (x0 + 28 * s, hip_y - 40 * s), (x0 - 28 * s, hip_y - 40 * s)],
            shade(furcol, 1.18), s, amp=6, seed=seed + 31, step=11)
        _strands(d, c, x0 - 50 * s, sh_y + 20 * s, x0 + 50 * s, hip_y - 20 * s, s, shade(furcol, .75), n=12, seed=seed + 32)
    else:
        _strands(d, c, x0 - 60 * s, sh_y + 10 * s, x0 + 60 * s, hip_y - 10 * s, s, shade(furcol, .75), n=16, seed=seed + 33)
    if basket and rear:  # the round wicker basket on its back, seen from behind
        bt, bb = sh_y - 70 * s, hip_y - 10 * s
        u = max(0.0, min(1.0, basket_nico - 1.0)) if basket_nico > 0 else 0.0
        if basket_nico > 0:  # Nico (in his costume) peeking over the rim: dropped in from above
            nhy = bt - 30 * s - u * 170 * s + math.sin(t * 6) * 2 * s
            nx = x0 + 58 * s
            fur(d, c, [(nx - 46 * s, nhy + 40 * s), (nx + 46 * s, nhy + 40 * s), (nx + 56 * s, nhy + 160 * s), (nx - 56 * s, nhy + 160 * s)],
                FURS["brown"], s, amp=6, seed=71)
            head(d, c, nx, nhy, s * .82, t, eyes=0.0, tongue=.8, furcol=FURS["brown"], mask=(150, 56, 44), seed=55, nico_eyes=True, loll=6)
        bk = [(x0 - 86 * s, bt)] + [(x0 + math.cos(a_) * 84 * s, bt + (bb - bt) * .55 + math.sin(a_) * (bb - bt) * .5) for a_ in [math.pi - i * math.pi / 10 for i in range(11)]] + [(x0 + 86 * s, bt)]
        bk = [bk[0]] + [(px, max(py, bt)) for px, py in bk[1:-1]] + [bk[-1]]
        poly(d, c, bk, (156, 116, 66), w=3 * s)
        rows = 8
        for r in range(rows):  # the weave: staggered strips
            yy0 = bt + 8 * s + r * (bb - bt) / rows
            yy1 = yy0 + (bb - bt) / rows - 2 * s
            wd = 84 * math.sqrt(max(0.0, 1 - max(0.0, ((yy0 - bt) / (bb - bt) - .45) / .58) ** 2))
            n = 7
            for i in range(n):
                xa = x0 - wd * s + (2 * wd * s) * i / n
                xb = xa + 2 * wd * s / n - 2 * s
                if (i + r) % 2:
                    rrect(d, c, xa, yy0, xb, yy1, 4 * s, fill=(128, 92, 50), w=0)
        poly(d, c, bk, None, w=3 * s)
        ell(d, c, x0, bt, 86 * s, 15 * s, fill=(96, 68, 38), w=3 * s)
        if basket_nico > 0 and u < .4:  # his gloved hands gripping the rim
            for side in (-1, 1):
                gx = x0 + side * 52 * s
                fur(d, c, [(gx - 16 * s, bt - 12 * s), (gx + 16 * s, bt - 12 * s), (gx + 14 * s, bt + 12 * s), (gx - 14 * s, bt + 12 * s)], FURS["brown"], s, amp=3, seed=80 + side, step=7)
                for j in range(3):
                    line(d, c, [(gx - 10 * s + j * 10 * s, bt - 4 * s), (gx - 10 * s + j * 10 * s, bt + 14 * s)], w=6 * s, fill=(52, 42, 40))
    # belt and cowbells
    line(d, c, [(x0 - 66 * s, hip_y - 6 * s), (x0 + 66 * s, hip_y - 6 * s)], w=12 * s, fill=OUT)
    line(d, c, [(x0 - 64 * s, hip_y - 6 * s), (x0 + 64 * s, hip_y - 6 * s)], w=8 * s, fill=(70, 44, 30))
    for i, bx in enumerate((-46, 2, 50) if not rear else (-50, 48)):
        amp = (.9 * ring + .35 * min(1.0, walk)) * (1 if i % 2 else -1)
        ang = amp * math.sin(t * 9 + i * 1.3 + ring_ph)
        _bell(d, c, x0 + bx * s, hip_y - 2 * s, s, ang, big=1.15 if i == 1 else 1.0)
    if chain and not rear:
        pts = [(x0 - 62 * s + i * 13 * s, sh_y + 12 * s + i * 17 * s + math.sin(i * .5) * 4 * s) for i in range(10)]
        for i, (px, py) in enumerate(pts):
            ell(d, c, px, py, (7 if i % 2 else 4) * s, (5 if i % 2 else 8) * s, fill=None, w=3 * s, outline=(150, 150, 156))
    # head (behind the arms only when they come up in front of it)
    def do_head():
        head(d, c, hx, hy, s * (1.22 if nico_in else 1.0), t, turn=180 if rear and turn == 0 else turn, drop=drop, loll=loll, eyes=eyes, blink=blink, look=look,
             looky=looky, tongue=tongue, steam=steam, sniff=sniff, furcol=furcol, horncol=horncol, mask=mcol, seed=seed, nico_eyes=nico_in, grin=grin)
    do_head()
    # arms
    for side, tgt in ((-1, hl), (1, hr)):
        shp = (x0 + side * 72 * s, sh_y + 12 * s)
        if tgt is not None:
            wr = (x + tgt[0] * s, y + tgt[1] * s)
        else:
            sw = math.sin(ph + (0 if side > 0 else math.pi)) * 14 * s * min(1.0, walk)
            wr = (x0 + side * (84 - 10 * hang) * s + sw * .2, sh_y + (200 + 8 * hang) * s - sw * .3 + pend * .2)
        el = _ik(shp, wr, 100 * s, 100 * s, side)
        col = furcol if side > 0 else shade(furcol, .92)
        fur(d, c, [(shp[0] - 24 * s, shp[1] - 10 * s), (shp[0] + 24 * s, shp[1] - 10 * s), (el[0] + 20 * s, el[1]), (el[0] - 20 * s, el[1])], col, s, amp=7, seed=seed + 40 + side)
        fur(d, c, [(el[0] - 19 * s, el[1] - 4 * s), (el[0] + 19 * s, el[1] - 4 * s), (wr[0] + 16 * s, wr[1]), (wr[0] - 16 * s, wr[1])], col, s, amp=7, seed=seed + 50 + side)
        circ(d, c, el[0], el[1], 18 * s, fill=col, w=0)
        a = math.atan2(wr[1] - el[1], wr[0] - el[0])
        _hand(d, c, wr[0], wr[1], s, a, col, grip=grip, side=side)


def kmask(d, c, x, y, t=0.0, s=1.0, turn=0.0, fur_name="brown", seed=0, hood=True, **_):
    """A costume mask on its own (no body): the mane hangs under it like a hood."""
    furcol = FURS.get(fur_name, FURS["brown"])
    if hood:
        fur(d, c, [(x - 70 * s, y + 20 * s), (x + 70 * s, y + 20 * s), (x + 86 * s, y + 150 * s), (x - 86 * s, y + 150 * s)], shade(furcol, .9), s, amp=9, seed=seed + 60)
    head(d, c, x, y, s, t, turn=turn, eyes=0.0, tongue=1.0, furcol=furcol, seed=seed)


def pov_phone(d, c, x=520, y=1120, t=0.0, s=1.0, sway=1.0, light=True, **_):
    """First person: his right hand holds the phone up in front of him, its back to the scene, the flash on."""
    jx = math.sin(t * 1.7) * 6 * sway
    jy = math.sin(t * 1.1 + 1) * 5 * sway
    px, py = x + jx, y + jy
    _limb(d, c, [(px + 150 * s, H + 260), (px + 40 * s, py + 150 * s)], 120 * s, HOOD, ow=6)
    line(d, c, [(px - 30 * s, py + 170 * s), (px + 110 * s, py + 130 * s)], w=6 * s, fill=HOOD_D)
    # the phone, its screen to him (the flashlight app), the light shining out of its far end into the room
    if light:
        glow(d, c, [(px - 60 * s, py - 150 * s), (px + 60 * s, py - 150 * s), (px + 260 * s, py - 900 * s), (px - 300 * s, py - 900 * s)],
             col=(255, 250, 230), alpha=.1, blur=40 * s)
    rrect(d, c, px - 70 * s, py - 150 * s, px + 70 * s, py + 110 * s, 22 * s, fill=(30, 32, 38), w=5 * s)
    rrect(d, c, px - 58 * s, py - 136 * s, px + 58 * s, py + 96 * s, 14 * s, fill=(18, 20, 26), w=0)
    circ(d, c, px, py - 30 * s, 34 * s, fill=(245, 245, 240) if light else (80, 80, 86), w=3 * s)
    line(d, c, [(px - 12 * s, py - 40 * s), (px + 4 * s, py - 40 * s), (px - 4 * s, py - 18 * s), (px + 12 * s, py - 18 * s)], w=4 * s, fill=(30, 30, 36))
    rrect(d, c, px - 22 * s, py - 132 * s, px + 22 * s, py - 122 * s, 5 * s, fill=(8, 8, 10), w=0)
    # one solid hand round it: palm behind, thumb on the left edge, four fingers over the right edge
    poly(d, c, [(px - 66 * s, py + 30 * s), (px + 74 * s, py + 30 * s), (px + 84 * s, py + 150 * s), (px - 40 * s, py + 160 * s)], SKIN, w=4 * s)
    _limb(d, c, [(px - 60 * s, py + 50 * s), (px - 82 * s, py - 10 * s), (px - 74 * s, py - 50 * s)], 24 * s, SKIN, ow=4 * s)
    for j in range(4):
        fy = py - 60 * s + j * 30 * s
        _limb(d, c, [(px + 80 * s, fy + 70 * s), (px + 86 * s, fy + 20 * s), (px + 62 * s, fy)], 22 * s, SKIN, ow=4 * s)


def kgrab(d, c, x=360, y=640, t=0.0, s=1.0, k=1.0, fur_name="brown", ln=1.0, **_):
    """Two furry hands come in from the sides and grip the edges of the picture; the claws curl in over the lens."""
    if k <= 0:
        return
    furcol = FURS.get(fur_name, FURS["brown"])
    for side in (-1, 1):
        u = max(0.0, min(1.0, k * 1.35 - (.25 if side > 0 else 0)))
        if u <= 0:
            continue
        ex = W / 2 + side * (W / 2 + 40)
        yy = y + side * 50
        px = ex - side * 130 * u
        fur(d, c, [(ex + side * 300, yy + 380), (ex + side * 300, yy + 160), (px + side * 10, yy - 70), (px - side * 30, yy + 110)], furcol, 1.0, amp=14, seed=70 + side, step=22)
        for j in range(4):
            fy = yy - 60 + j * 48
            base = (px - side * 10, fy + 10)
            mid = (px - side * 90 * u * ln, fy + 4 + (j - 1.5) * 6)
            tip = (px - side * (150 + 25 * (j in (1, 2))) * u * ln, fy + 26 + (j - 1.5) * 14)
            _limb(d, c, [base, mid, tip], 30, (52, 42, 40), ow=6)
            a = math.atan2(tip[1] - mid[1], tip[0] - mid[0]) + side * .9
            cl = (tip[0] + math.cos(a) * 34, tip[1] + math.sin(a) * 34)
            poly(d, c, [(tip[0] - 7, tip[1] - 6), (tip[0] + 7, tip[1] + 6), cl], CLAW, w=3)


def eyeholes(d, c, x=360, y=600, t=0.0, s=1.0, k=1.0, gap=400, rx=222, ry=205, sway=1.0, fog=0.0, down=1.0, **_):
    """Looking out through the eye holes of a mask: everything else is the dark inside of the mask.
    down 0..1: the mask is being pulled down over the head (its dark inside slides down from the top of the picture)."""
    if k <= 0 or down <= 0:
        return
    if down < 1:
        y = y - (1 - down) * 1500
    img = d._image
    ss = c.ss
    jx = math.sin(t * 1.3) * 7 * sway
    jy = math.sin(t * .9 + 1) * 5 * sway
    m = Image.new("L", (W * ss // 2, H * ss // 2), 255)
    md = ImageDraw.Draw(m)
    if down < 1:  # below the mask's chin the picture is still open
        md.rectangle([0, (y + 520) * ss / 2, W * ss / 2, H * ss / 2], fill=0)
    grow = 1 + (1 - k) * 6
    for side in (-1, 1):
        cx, cy = (x + side * gap / 2 * (1 + (1 - k) * 2) + jx) * ss / 2, (y + jy) * ss / 2
        rxx, ryy = rx * grow * ss / 2, ry * grow * ss / 2
        # almond holes, a little slanted like the mask's angry brows
        pts = []
        for i in range(24):
            a = i / 24 * 2 * math.pi
            py_ = math.sin(a) * ryy * (1 - .25 * max(0.0, -math.sin(a)) * 0)
            px_ = math.cos(a) * rxx
            py_ += -side * px_ * .18 if math.sin(a) < 0 else 0
            pts.append((cx + px_, cy + py_))
        md.polygon(pts, fill=0)
    m = m.filter(ImageFilter.GaussianBlur(6 * ss / 2))
    m = m.resize(img.size, Image.BILINEAR)
    dark = Image.new("RGB", img.size, (14, 8, 8))
    img.paste(dark, (0, 0), m.point(lambda v: int(v * min(1.0, k * 1.5))))
    if fog > 0:  # his breath fogging the inside of the mask
        glow(d, c, circle=(x + jx, y + jy + 200, 300), col=(60, 50, 50), alpha=.3 * fog * (.6 + .4 * math.sin(t * 2.2)), blur=80)


def pov_blanket(d, c, x=360, y=1110, t=0.0, s=1.0, shiver=True, **_):
    """First person in bed: the blanket pulled up to his chin, both hands gripping its edge."""
    jit = math.sin(t * 50) * 1.5 if shiver else 0.0
    edge = [(-40, y + 30), (120, y - 10), (260, y + 12), (430, y - 6), (580, y + 18), (W + 40, y - 4)]
    poly(d, c, edge + [(W + 40, H + 40), (-40, H + 40)], (60, 90, 150), w=5)
    for i in range(5):
        xx = 60 + i * 150
        line(d, c, [(xx, y + 60), (xx + 40, H + 20)], w=3, fill=(48, 74, 126))
    for side in (-1, 1):
        hx = x + side * 120 + jit
        hy = y + 6
        for j in range(4):
            fx = hx - 42 + j * 28
            _limb(d, c, [(fx, hy + 40), (fx + 2, hy - 18), (fx + 6, hy - 2)], 22, SKIN, ow=4)
        poly(d, c, [(hx - 58, hy + 30), (hx + 58, hy + 30), (hx + 52, hy + 90), (hx - 52, hy + 90)], SKIN, w=4)
        _limb(d, c, [(hx - side * 50, hy + 50), (hx - side * 70, hy + 6)], 22, SKIN, ow=4)


def coat(d, c, x, y, t=0.0, s=1.0, col=(46, 70, 110), **_):
    """A winter jacket hanging from a hook. (x, y) = the hook."""
    circ(d, c, x, y, 5 * s, fill=(150, 150, 156), w=2 * s)
    poly(d, c, [(x - 10 * s, y + 4 * s), (x + 10 * s, y + 4 * s), (x + 56 * s, y + 40 * s), (x + 50 * s, y + 240 * s), (x - 50 * s, y + 240 * s), (x - 56 * s, y + 40 * s)], col, w=3 * s)
    line(d, c, [(x, y + 20 * s), (x, y + 236 * s)], w=3 * s, fill=shade(col, .65))
    for side in (-1, 1):
        _limb(d, c, [(x + side * 50 * s, y + 44 * s), (x + side * 58 * s, y + 200 * s)], 26 * s, shade(col, .9), ow=4 * s)
    poly(d, c, [(x - 30 * s, y + 4 * s), (x + 30 * s, y + 4 * s), (x + 22 * s, y + 30 * s), (x - 22 * s, y + 30 * s)], (220, 210, 196), w=2 * s)


def backpack(d, c, x, y, t=0.0, s=1.0, col=(40, 120, 90), **_):
    """A school backpack hanging by its loop. (x, y) = the hook."""
    circ(d, c, x, y, 5 * s, fill=(150, 150, 156), w=2 * s)
    line(d, c, [(x, y), (x, y + 24 * s)], w=4 * s, fill=OUT)
    rrect(d, c, x - 54 * s, y + 20 * s, x + 54 * s, y + 170 * s, 26 * s, fill=col, w=3 * s)
    rrect(d, c, x - 40 * s, y + 96 * s, x + 40 * s, y + 158 * s, 12 * s, fill=shade(col, .85), w=2.5 * s)
    line(d, c, [(x - 36 * s, y + 104 * s), (x + 36 * s, y + 104 * s)], w=3 * s, fill=(200, 200, 200))


ACTORS = {"krampus": krampus, "kmask": kmask, "pov_phone": pov_phone, "kgrab": kgrab, "eyeholes": eyeholes, "pov_blanket": pov_blanket,
          "coat": coat, "backpack": backpack}


def badge(d, c, x, y, t=0.0, s=1.0, n=1, k=1.0, red=False, **_):
    """A counting number popping up over something (screen coordinates)."""
    if k <= 0:
        return
    r = 30 * s * (min(1.0, k) + .25 * math.sin(math.pi * min(1.0, k)))
    circ(d, c, x, y, r, fill=(200, 30, 36) if red else (255, 214, 60), w=max(2.0, r * .12))
    from .props import fit_text
    fit_text(d, c, str(n), x - r * .8, y - r * .7, x + r * .8, y + r * .75, color=(255, 255, 255) if red else (20, 20, 26), max_px=int(r * 1.2))


ACTORS["badge"] = badge


def kclaw(d, c, x, y, t=0.0, s=1.0, fur_name="dark", bx=-160.0, by=1460.0, **_):
    """Its long arm reaching in from off the picture (bx, by) to (x, y): one long claw out, tapping there."""
    furcol = FURS.get(fur_name, FURS["dark"])
    a = math.atan2(y - by, x - bx)
    ux, uy = math.cos(a), math.sin(a)
    wr = (x - ux * 120 * s, y - uy * 120 * s)
    el = ((bx + wr[0]) / 2 - uy * 60 * s, (by + wr[1]) / 2 + ux * 60 * s)
    fur(d, c, [(bx - 70 * s, by), (bx + 70 * s, by), (el[0] + 50 * s, el[1]), (el[0] - 50 * s, el[1])], furcol, s, amp=10, seed=91, step=18)
    fur(d, c, [(el[0] - 48 * s, el[1]), (el[0] + 48 * s, el[1]), (wr[0] + 38 * s * abs(uy) + 10 * s, wr[1] - 30 * s * ux), (wr[0] - 38 * s * abs(uy) - 10 * s, wr[1] + 30 * s * ux)],
        furcol, s, amp=9, seed=92, step=16)
    circ(d, c, el[0], el[1], 46 * s, fill=furcol, w=0)
    # the hand: three fingers curled under, the long index finger and its claw pointing at (x, y)
    circ(d, c, wr[0], wr[1], 38 * s, fill=furcol, w=4 * s)
    vx, vy = -uy, ux
    for j in (-1, 0, 1):
        b = (wr[0] + vx * j * 22 * s + ux * 20 * s, wr[1] + vy * j * 22 * s + uy * 20 * s)
        m = (b[0] + ux * 30 * s + vx * 10 * s, b[1] + uy * 30 * s + vy * 10 * s)
        tp = (m[0] - ux * 6 * s + vx * 24 * s, m[1] - uy * 6 * s + vy * 24 * s)
        _limb(d, c, [b, m, tp], 18 * s, (52, 42, 40), ow=4 * s)
    b = (wr[0] - vx * 30 * s + ux * 20 * s, wr[1] - vy * 30 * s + uy * 20 * s)
    tip = (x - ux * 26 * s, y - uy * 26 * s)
    _limb(d, c, [b, ((b[0] + tip[0]) / 2, (b[1] + tip[1]) / 2 - 6 * s), tip], 18 * s, (52, 42, 40), ow=4 * s)
    poly(d, c, [(tip[0] - vx * 11 * s, tip[1] - vy * 11 * s), (tip[0] + vx * 11 * s, tip[1] + vy * 11 * s), (x + ux * 14 * s, y + uy * 14 * s)], CLAW, w=3 * s)


ACTORS["kclaw"] = kclaw
