"""Characters of ep013: Mr. Hale (the real one, muddy and hatless, and the thing that looks like him), his head
opening like a flower (petals pushing out behind it, the face folding back in wedges, a disc of seeds where every
seed is an eye), Nico crouching in the stalks, boots with roots, and the new sunflower with Nico's cap."""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, ease, rotated
from . import characters as ch, props

SKIN = (250, 250, 250)
PLAID = (158, 52, 46)
PLAID_D = (112, 34, 34)
DENIM = (62, 84, 128)
DENIM_D = (46, 62, 98)
STRAW = (226, 190, 110)
STRAW_D = (186, 146, 76)
BEARD = (206, 206, 208)
BOOT = (104, 70, 44)
MUD = (104, 76, 54)
PETAL = (250, 196, 44)
PETAL_D = (220, 150, 28)
DISC = (58, 34, 22)
SEEDC = (34, 20, 14)
GREEN = (84, 122, 56)
HOOD = (226, 98, 42)
HOOD_D = (176, 70, 30)
JEANS = (70, 92, 140)


# ------------------------------------------------------------------ Mr. Hale's face
def _hat(d, c, hx, hy, s):
    """Straw hat: ragged brim (it looks a little like petals), crown, red band."""
    poly(d, c, [(hx - 46 * s, hy - 36 * s), (hx - 40 * s, hy - 82 * s), (hx - 14 * s, hy - 92 * s), (hx + 16 * s, hy - 90 * s),
                (hx + 42 * s, hy - 80 * s), (hx + 47 * s, hy - 36 * s)], STRAW, w=3.5 * s)
    poly(d, c, [(hx - 46 * s, hy - 38 * s), (hx - 44 * s, hy - 54 * s), (hx + 45 * s, hy - 54 * s), (hx + 47 * s, hy - 38 * s)],
         (150, 48, 42), w=2.5 * s)
    brim = []
    n = 26
    for i in range(n):
        a = 2 * math.pi * i / n
        r = 1.0 + (0.05 if i % 2 else -0.03)
        brim.append((hx + math.cos(a) * 104 * s * r, hy - 34 * s + math.sin(a) * 19 * s * r - abs(math.cos(a)) * 6 * s))
    poly(d, c, brim, STRAW, w=3.5 * s)
    for k in (0.55, 0.8):
        arc_pts = [(hx + math.cos(a) * 104 * s * k, hy - 34 * s + math.sin(a) * 19 * s * k - abs(math.cos(a)) * 6 * s)
                   for a in [math.pi * j / 12 for j in range(13)]]
        line(d, c, arc_pts, w=1.6 * s, fill=STRAW_D)


def _face(d, c, hx, hy, s, look=0.0, smile=0.0, eyes="normal", talk=0.0, mud=False, t=0.0):
    """Hale's face on its white head: grey fringe, bushy brows, big grey beard. smile 0..1 = too wide."""
    for sx in (-1, 1):  # ears and hair over them
        ell(d, c, hx + sx * 57 * s, hy + 4 * s, 10 * s, 15 * s, fill=SKIN, w=3 * s)
        poly(d, c, [(hx + sx * 44 * s, hy - 40 * s), (hx + sx * 66 * s, hy - 24 * s), (hx + sx * 70 * s, hy - 4 * s),
                    (hx + sx * 60 * s, hy - 8 * s), (hx + sx * 58 * s, hy + 6 * s), (hx + sx * 46 * s, hy - 10 * s)], BEARD, w=2.5 * s)
    circ(d, c, hx, hy, 58 * s, fill=SKIN, w=4 * s)
    # beard
    bd = [(-56, -2), (-59, 22), (-54, 46), (-40, 66), (-30, 64), (-18, 80), (-4, 74), (8, 84), (22, 72), (34, 70), (44, 54),
          (57, 36), (59, 14), (56, -2), (44, 12), (26, 20), (0, 16), (-26, 20), (-44, 12)]
    poly(d, c, [(hx + a * s, hy + b * s) for a, b in bd], BEARD, w=3.5 * s)
    for a in (-34, -14, 10, 32):
        line(d, c, [(hx + a * s, hy + 50 * s), (hx + (a * 1.05) * s, hy + 64 * s)], w=2 * s, fill=(160, 160, 166))
    # mouth inside the beard
    mw = (14 + 30 * smile) * s
    my = hy + 36 * s
    if smile > 0.05:
        up = 14 * smile * s
        n = 10
        top = [(hx - mw + 2 * mw * i / n, my - up * (2 * i / n - 1) ** 2) for i in range(n + 1)]
        bot = [(hx - mw + 2 * mw * i / n, my - up * (2 * i / n - 1) ** 2 + (12 * smile + 4) * s * (1 - (2 * i / n - 1) ** 2)) for i in range(n, -1, -1)]
        poly(d, c, top + bot, (252, 252, 246), w=3 * s)
        for i in range(1, n):
            x = top[i][0]
            line(d, c, [(x, top[i][1]), (x, bot[n - i][1])], w=1.5 * s, round_caps=False)
    else:
        o = 4 + 12 * talk
        ell(d, c, hx, my, 13 * s, o * s, fill=OUT, w=0)
    # moustache + nose
    poly(d, c, [(hx, hy + 20 * s), (hx + 20 * s, hy + 18 * s), (hx + 38 * s, hy + 28 * s), (hx + 20 * s, hy + 31 * s), (hx, hy + 27 * s),
                (hx - 20 * s, hy + 31 * s), (hx - 38 * s, hy + 28 * s), (hx - 20 * s, hy + 18 * s)], shade(BEARD, 1.1), w=2.5 * s)
    ell(d, c, hx, hy + 15 * s, 10 * s, 8 * s, fill=SKIN, w=3 * s)
    # eyes
    big = eyes in ("scared", "fixed")
    for i, ex in enumerate((hx - 21 * s, hx + 21 * s)):
        ey = hy - 8 * s
        if eyes == "closed":
            arc(d, c, ex, ey - 4 * s, 12 * s, 20, 160, w=4 * s)
            continue
        rx, ry = (16, 20) if big else (13, 15)
        ell(d, c, ex, ey, rx * s, ry * s, fill=(255, 255, 255), w=3.5 * s)
        circ(d, c, ex + look * 6 * s, ey + 1 * s, (4.5 if big else 6.5) * s, fill=OUT, w=0)
    lift = 8 if eyes == "scared" else 3 if eyes == "fixed" else 0
    for sx in (-1, 1):  # brows
        poly(d, c, [(hx + sx * 8 * s, hy - (28 + lift) * s), (hx + sx * 38 * s, hy - (32 + lift * 0.4) * s), (hx + sx * 40 * s, hy - (25 + lift * 0.4) * s),
                    (hx + sx * 8 * s, hy - (21 + lift) * s)], BEARD, w=2 * s)
    if mud:
        for a, b, r1, r2 in ((-38, -26, 15, 8), (40, 2, 10, 16), (-30, 8, 8, 5), (14, -46, 18, 7), (20, 60, 14, 9)):
            ell(d, c, hx + a * s, hy + b * s, r1 * s, r2 * s, fill=MUD, w=0)


def _bald(d, c, hx, hy, s):
    for k in (-1, 0, 1):  # three combed-over hairs
        arc(d, c, hx + k * 10 * s, hy - 46 * s, 16 * s, 200, 320, w=2.2 * s, fill=(160, 160, 166))


# ------------------------------------------------------------------ the flower under the face
def _petal2(d, c, cx, cy, ang, r0, r1, w, col, curl=0.0, ow=3.0):
    """One long petal: grows from r0 to r1 along ang; curl bends its tip sideways (like a finger)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(r, o):
        k = max(0.0, (r - r0) / max(1e-6, r1 - r0))
        o += curl * k * k * (r1 - r0)
        return (cx + ca * r - sa * o, cy + sa * r + ca * o)
    L = r1 - r0
    pts = [P(r0, -w * .55), P(r0 + L * .3, -w), P(r0 + L * .65, -w * .8), P(r1, 0), P(r0 + L * .65, w * .8), P(r0 + L * .3, w), P(r0, w * .55)]
    poly(d, c, pts, col, w=ow)
    line(d, c, [P(r0 + L * .1, 0), P(r0 + L * .5, 0), P(r0 + L * .82, 0)], w=max(.8, ow * .55), fill=shade(col, .78))


def petal_ring(d, c, cx, cy, R, k, t, s, n=20, length=0.95, dark=1.0, seed=0.0, wig=1.0):
    """Two rows of petals growing out from behind the head (k 0..1 = how far they have pushed out)."""
    if k <= 0:
        return
    for row, (cc, ln, ph) in enumerate(((PETAL_D, 1.08, 0.5), (PETAL, 1.0, 0.0))):
        for i in range(n):
            a = (i + ph) * 2 * math.pi / n + seed
            kk = ease(max(0.0, min(1.0, k * 1.5 - 0.5 * ((i * 7 + row * 3) % n) / n)))
            if kk <= 0.01:
                continue
            r1 = R * (0.9 + kk * length * ln * (1 + 0.1 * math.sin(i * 4.7)))
            curl = 0.16 * math.sin(t * 2.3 + i * 1.9 + row) * wig
            _petal2(d, c, cx, cy, a, R * 0.72, r1, R * 0.17, shade(cc, dark), curl=curl, ow=3 * s)


def seed_disc(d, c, cx, cy, R, t, s, eyes=0.0, blink=0.0, look=(0.0, 0.0), n=96, seed=0.0, order="out"):
    """The dark disc; every seed can open into an eye. eyes 0..1 = the wave of opening."""
    circ(d, c, cx, cy, R, fill=DISC, w=4 * s)
    circ(d, c, cx, cy, R * 0.55, fill=shade(DISC, .8), w=0)
    for i in range(n - 1, -1, -1):
        rr = R * 0.87 * math.sqrt((i + 0.6) / n)
        a = i * 2.39996 + seed
        x, y = cx + math.cos(a) * rr, cy + math.sin(a) * rr
        e = R * (0.062 + 0.036 * rr / R)
        u = (rr / R) if order == "out" else ((i * 37) % n) / n
        k = ease(max(0.0, min(1.0, eyes * 1.7 - u * 0.7)))
        ca, sa = math.cos(a), math.sin(a)
        if k < 0.04:
            poly(d, c, [(x + ca * e * .9, y + sa * e * .9), (x - sa * e * .5, y + ca * e * .5), (x - ca * e * .9, y - sa * e * .9),
                        (x + sa * e * .5, y - ca * e * .5)], SEEDC, w=0)
            line(d, c, [(x - ca * e * .4, y - sa * e * .4), (x + ca * e * .4, y + sa * e * .4)], w=e * .16, fill=(120, 84, 50))
            continue
        op = k * (1 - blink)
        ell(d, c, x, y, e * 1.08, e * 1.08, fill=SEEDC, w=0)
        if op > 0.08:
            ell(d, c, x, y, e, e * op, fill=(250, 246, 226), w=max(.8, e * .12))
            pr = e * 0.42 * min(1.0, op * 1.6)
            circ(d, c, x + look[0] * e * .42, y + look[1] * e * .42 * op, pr, fill=(10, 8, 10), w=0)
        else:
            line(d, c, [(x - e * .8, y), (x + e * .8, y)], w=max(.8, e * .2), fill=(130, 92, 56))


def _fold_face(d, c, cx, cy, R, k, draw_face, s, n=9, t=0.0):
    """The face opens in n wedges hinged at the rim: each one folds outwards (k 0..1 = 0..165 degrees) and shows
    its yellow inside once it has gone past the edge-on point."""
    import numpy as np
    from PIL import Image, ImageDraw
    img = d._image
    ss = c.ss
    X, Y = c.p(cx, cy)
    RR = c.s(R)
    half = int(RR * 1.75) + 4
    x0, y0 = int(X) - half, int(Y) - half
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw_face(ImageDraw.Draw(layer))
    src = np.asarray(layer)
    Hh, Ww = src.shape[:2]
    back, front = [], []
    out = np.zeros((2 * half, 2 * half, 4), np.uint8)
    ys, xs = np.mgrid[0:2 * half, 0:2 * half]
    dx, dy = xs + x0 - X, ys + y0 - Y
    r = np.hypot(dx, dy) + 1e-6
    ph = np.arctan2(dy, dx)
    Rh = RR * 1.0
    for i in range(n):
        dly = ((i * 5) % n) / n * 0.3
        kk = ease(max(0.0, min(1.0, k * 1.3 - dly)))
        th = math.radians(165 * kk)
        ac = -math.pi / 2 + (i + .5) * 2 * math.pi / n
        if th < math.radians(88):
            ct = math.cos(th)
            rs = Rh - (Rh - r) / ct          # source radius of this pixel
            dphi = (ph - ac + math.pi) % (2 * math.pi) - math.pi
            ps = dphi * r / np.maximum(rs, 1e-3)   # the wedge keeps its width while it tips over
            lim = math.pi / n
            ok = (rs > 0) & (rs < Rh * 1.7) & (np.abs(ps) <= lim * 1.02)
            # outside the rim (beard, hair, ears) the piece tips back with its wedge
            sx = np.clip((X + np.cos(ac + ps) * rs), 0, Ww - 1).astype(int)
            sy = np.clip((Y + np.sin(ac + ps) * rs), 0, Hh - 1).astype(int)
            px = src[sy, sx]
            m = ok & (px[..., 3] > 10)
            if kk > 0.01:
                edge = ok & (np.abs(np.abs(ps) - lim) * rs < c.s(2.2 * s)) & (rs < Rh * 1.35) & (px[..., 3] > 10)
                px = px.copy()
                px[..., :3] = np.where(m[..., None], (px[..., :3] * (1 - 0.45 * (1 - ct))).astype(np.uint8), px[..., :3])
                px[edge] = (*OUT, 255)
            out[m] = px[m]
        else:
            back.append((ac, -math.cos(th)))
    for ac, cs in back:  # folded past the rim: we see the yellow inside of the wedge
        _petal2(d, c, cx, cy, ac, R * .93, R * (.97 + 0.82 * cs), R * .33, PETAL, ow=3.2 * s, curl=0.05 * math.sin(t * 2 + ac * 3))
    img.paste(Image.fromarray(out, "RGBA"), (x0, y0), Image.fromarray(out, "RGBA"))


def hale(d, c, x, y, t=0.0, s=1.0, smile=0.0, real=False, hat=0.0, petals=0.0, open_=0.0, eyes_open=0.0, blink=0.0,
         lookxy=None, talk=False, eyes="normal", look=0.0, part="all", finger=0.0, crouch=False,
         nohead=False, **kw):
    """Mr. Hale, full body. real = muddy and without his hat. hat 0 = on his head, 0..1 = slides off and falls.
    petals / open_ / eyes_open: the change. part 'arms' draws only his arms (a hand in front of somebody)."""
    gy = y
    if crouch:  # sitting on the ground with his knees up
        y = y + 78 * s
        kw.update(sit_knee=0, sit_foot=0, legs=False)
    tk = (0.5 + 0.5 * math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 7.3)) if talk else 0.0

    def _hale_head(dd, cc, hx, hy, ss):
        if nohead:  # the head has left on its long green neck (bloom, drawn in front)
            return
        fk = dict(smile=smile, talk=tk, mud=real)
        R = 58 * ss
        if petals > 0 or open_ > 0:
            petal_ring(dd, cc, hx, hy, R, petals, t, ss)
        if open_ <= 0:
            _face(dd, cc, hx, hy, ss, look=look, eyes=eyes, t=t, **fk)
            _bald(dd, cc, hx, hy, ss)
        else:
            lk = lookxy or (look, 0.0)
            seed_disc(dd, cc, hx, hy, R * .97, t, ss, eyes=eyes_open, blink=blink, look=lk)
            if open_ < 1.0:
                def fc(d3):
                    _face(d3, cc, hx, hy, ss, look=look, eyes=eyes, t=t, **fk)
                    _bald(d3, cc, hx, hy, ss)
                _fold_face(dd, cc, hx, hy, R, open_, fc, ss, t=t)
            else:
                for i in range(9):
                    ac = -math.pi / 2 + (i + .5) * 2 * math.pi / 9
                    _petal2(dd, cc, hx, hy, ac, R * .9, R * (.97 + .82 * .966), R * .33, PETAL, ow=3.2 * ss,
                            curl=0.05 * math.sin(t * 2 + ac * 3))
                seed_disc(dd, cc, hx, hy, R * .97, t, ss, eyes=eyes_open, blink=blink, look=lk)

    def torso(dd, cc, x0, sh_y, hip_y, ss):
        for k in (-30, -8, 14, 36):  # plaid
            line(dd, cc, [(x0 + k * ss, sh_y + 4 * ss), (x0 + k * .92 * ss, hip_y)], w=2.4 * ss, fill=PLAID_D, round_caps=False)
        for k in (20, 44):
            line(dd, cc, [(x0 - 45 * ss, sh_y + k * ss), (x0 + 45 * ss, sh_y + k * ss)], w=2.4 * ss, fill=PLAID_D, round_caps=False)
        poly(dd, cc, [(x0 - 30 * ss, sh_y + 34 * ss), (x0 + 30 * ss, sh_y + 34 * ss), (x0 + 34 * ss, sh_y + 66 * ss), (x0 + 44 * ss, hip_y + 8 * ss),
                      (x0 - 44 * ss, hip_y + 8 * ss), (x0 - 34 * ss, sh_y + 66 * ss)], DENIM, w=3 * ss)
        for sx in (-1, 1):
            line(dd, cc, [(x0 + sx * 34 * ss, sh_y + 1 * ss), (x0 + sx * 24 * ss, sh_y + 38 * ss)], w=12 * ss, fill=OUT, round_caps=False)
            line(dd, cc, [(x0 + sx * 34 * ss, sh_y + 2 * ss), (x0 + sx * 24 * ss, sh_y + 38 * ss)], w=8 * ss, fill=DENIM, round_caps=False)
            circ(dd, cc, x0 + sx * 24 * ss, sh_y + 41 * ss, 5 * ss, fill=(214, 186, 96), w=1.6 * ss)
        rrect(dd, cc, x0 - 17 * ss, sh_y + 52 * ss, x0 + 17 * ss, sh_y + 76 * ss, 4 * ss, fill=DENIM_D, w=2 * ss)
        if real:
            for a, b, r1, r2 in ((-24, 30, 14, 9), (26, 84, 18, 10), (-20, 98, 22, 9)):
                ell(dd, cc, x0 + a * ss, sh_y + b * ss, r1 * ss, r2 * ss, fill=MUD, w=0)
    style = dict(hair=BEARD, cap=None, top=PLAID, top_d=PLAID_D, legs=DENIM, shoe=BOOT, sole=(52, 34, 24), badge=False, style="hale",
                 head=_hale_head, torso=torso)
    r = ch.person(d, c, x, y, t, style=style, s=s, look=look, part=part, **kw)
    if crouch:
        _folded_legs(d, c, x, gy, s, DENIM, BOOT, (52, 34, 24))
        for hnd in r["hands"]:  # a hand resting on the knee stays in front of it
            if hnd[1] > gy - 110 * s:
                circ(d, c, hnd[0], hnd[1] + 4 * s, 11 * s, fill=SKIN, w=3 * s)
    if finger > 0:  # the index finger of his raised hand
        fx_, fy_ = r["hands"][1 if kw.get("face", 1) >= 0 else 0]
        for wd, cc in ((13, OUT), (8, SKIN)):
            line(d, c, [(fx_, fy_ - 2 * s), (fx_, fy_ - (8 + 26 * finger) * s)], w=wd * s, fill=cc)
        circ(d, c, fx_, fy_ + 4 * s, 11 * s, fill=SKIN, w=0)
    if real:  # mud on his hands as well
        for i, hnd in enumerate(r["hands"]):
            m = 1 if i else -1
            for a, b, e, f, wd in ((-8, 4, 3, -2, 5.5), (1, 11, 7, 7, 3.0)):  # streaks, not dots
                line(d, c, [(hnd[0] + a * m * s, hnd[1] + b * s), (hnd[0] + e * m * s, hnd[1] + f * s)], w=wd * s, fill=MUD)
    if real or part == "arms" or nohead:
        return r
    hx, hy = r["head"]
    if hat <= 0:
        _hat(d, c, hx, hy, s)
    elif hat < 1:
        u = hat
        dx, dy = 250 * s * u, (-90 * u + 620 * u * u) * s
        rotated(d, c, hx + dx, hy - 50 * s + dy, -150 * u, lambda dd: _hat(dd, c, hx + dx, hy + dy, s))
    return r


def hale_top(d, c, x, y, t=0.0, s=1.0, walk=0.0, ang=0.0, lantern=True, real=False, roots=0.0):
    """The thing that looks like Mr. Hale from straight above: the straw hat, the plaid shoulders, the lantern."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):
        return (x + u * ca + v * sa, y - v * ca + u * sa)
    ph = math.sin(t * 6.0) * walk
    if roots > 0:
        for i in range(9):
            a = i * 2 * math.pi / 9 + .3
            pts = [(x + math.cos(a + .25 * math.sin(j * 1.7 + i + t)) * 92 * s * roots * j / 5, y + math.sin(a + .25 * math.sin(j * 1.7 + i + t)) * 92 * s * roots * j / 5) for j in range(6)]
            _root(d, c, pts, 15 * s, s)
    for side, k in ((-1, 1), (1, -1)):
        a, b = P(side * 15 * s, k * ph * 38 * s - 6 * s), P(side * 15 * s, k * ph * 38 * s + 26 * s)
        line(d, c, [a, b], w=20 * s, fill=OUT)
        line(d, c, [a, b], w=14 * s, fill=BOOT)
    a0, a1 = P(-46 * s, 0), P(-50 * s, -ph * 30 * s)
    for wd, cc in ((20, OUT), (15, PLAID)):
        line(d, c, [a0, a1], w=wd * s, fill=cc)
    a0, a1 = P(46 * s, 0), P(52 * s, 46 * s)
    for wd, cc in ((20, OUT), (15, PLAID)):
        line(d, c, [a0, a1], w=wd * s, fill=cc)
    if lantern:
        lx, ly = P(54 * s, 62 * s)
        glow(d, c, circle=(lx, ly, 70 * s), col=(255, 210, 130), alpha=.5, blur=26 * s)
        circ(d, c, lx, ly, 17 * s, fill=(40, 60, 50), w=2.5 * s)
        circ(d, c, lx, ly, 11 * s, fill=(255, 230, 160), w=0)
    circ(d, c, *P(53 * s, 50 * s), 8 * s, fill=SKIN, w=2.5 * s)
    poly(d, c, [P(-52 * s, -4 * s), P(-44 * s, 20 * s), P(44 * s, 20 * s), P(52 * s, -4 * s), P(38 * s, -22 * s), P(-38 * s, -22 * s)], PLAID, w=3 * s)
    cx_, cy_ = P(0, 2 * s)
    if real:  # bald on top, grey fringe, mud
        circ(d, c, cx_, cy_, 33 * s, fill=BEARD, w=3 * s)
        circ(d, c, cx_, cy_, 25 * s, fill=SKIN, w=2 * s)
        ell(d, c, cx_ + 8 * s, cy_ - 6 * s, 9 * s, 6 * s, fill=MUD, w=0)
        return
    n = 26
    poly(d, c, [(cx_ + math.cos(2 * math.pi * i / n) * 56 * s * (1.04 if i % 2 else .97), cy_ + math.sin(2 * math.pi * i / n) * 56 * s * (1.04 if i % 2 else .97))
                for i in range(n)], STRAW, w=3 * s)
    circ(d, c, cx_, cy_, 42 * s, fill=None, outline=STRAW_D, w=2 * s)
    circ(d, c, cx_, cy_, 30 * s, fill=(150, 48, 42), w=2.5 * s)
    circ(d, c, cx_, cy_, 25 * s, fill=shade(STRAW, 1.06), w=2 * s)


def nico_above(d, c, x, y, t=0.0, s=1.0, walk=0.0, ang=0.0, lantern=True):
    """Nico from straight above with the lantern in his hand."""
    from .chars_house import nico_top
    if lantern:
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

        def P(u, v):
            return (x + u * ca + v * sa, y - v * ca + u * sa)
        lx, ly = P(56 * s, 52 * s)
        glow(d, c, circle=(lx, ly, 80 * s), col=(255, 210, 130), alpha=.5, blur=28 * s)
        line(d, c, [P(44 * s, 0), P(54 * s, 40 * s)], w=19 * s, fill=OUT)
        line(d, c, [P(44 * s, 0), P(54 * s, 40 * s)], w=14 * s, fill=HOOD)
        circ(d, c, lx, ly, 17 * s, fill=(40, 60, 50), w=2.5 * s)
        circ(d, c, lx, ly, 11 * s, fill=(255, 230, 160), w=0)
        circ(d, c, *P(54 * s, 40 * s), 8 * s, fill=SKIN, w=2.5 * s)
    nico_top(d, c, x, y, t, s=s, walk=walk, ang=ang, hold=None)


def _folded_legs(d, c, x, y, s, col, shoe, sole):
    """Sitting on the ground: hips down, knees up in front of the chest, feet flat on the soil."""
    poly(d, c, [(x - 30 * s, y - 60 * s), (x + 30 * s, y - 60 * s), (x + 24 * s, y - 3 * s), (x - 24 * s, y - 3 * s)], shade(col, .62), w=0)
    for sx in (-1, 1):
        hip, knee, foot = (x + sx * 30 * s, y - 14 * s), (x + sx * 30 * s, y - 84 * s), (x + sx * 25 * s, y - 2 * s)
        limb(d, c, hip, knee, 26 * s, shade(col, .86))
        limb(d, c, knee, (foot[0], foot[1] - 10 * s), 25 * s, col)
        ell(d, c, foot[0] + sx * 3 * s, foot[1] - 3 * s, 21 * s, 13 * s, fill=shoe, w=3 * s)
        line(d, c, [(foot[0] - 17 * s, foot[1] + 6 * s), (foot[0] + 22 * s, foot[1] + 6 * s)], w=4 * s, fill=sole)


def nico_crouch(d, c, x, y, t=0.0, s=1.0, look=0.0, eyes="scared", mouth="flat", shiver=True, mouth_hidden=False, lantern=0.0,
                up=0.0, **_):
    """Nico sitting on the ground, knees pulled up to his chest, arms around them. (x, y) = the ground under him.
    lantern > 0: an unlit (1) lantern standing on the ground beside him."""
    if lantern > 0:
        props.lantern(d, c, x - 104 * s, y + 4 * s, s=.95 * s, t=t, on=lantern > 1)
    # body low: hips on the ground. person() without legs, then the folded legs in front
    r = ch.person(d, c, x, y + 78 * s, t, style=ch.NICO, s=s, face=0, pose="idle", eyes=eyes, mouth=mouth, look=look, shiver=shiver,
                  sit_knee=0, sit_foot=0, legs=False, hands=[(x - 40 * s, y - 64 * s), (x + 40 * s, y - 64 * s)])
    _folded_legs(d, c, x, y, s, JEANS, (240, 240, 240), (190, 55, 45))
    # forearms wrapped round the shins, hands clasped in front
    jit = math.sin(t * 55) * 2.0 * s if shiver else 0.0
    for sx in (-1, 1):
        limb(d, c, (x + sx * 56 * s + jit, y - 84 * s), (x + sx * 13 * s + jit, y - 50 * s), 21 * s, HOOD)
        line(d, c, [(x + sx * 46 * s + jit, y - 112 * s), (x + sx * 56 * s + jit, y - 84 * s)], w=22 * s, fill=HOOD)
    for sx in (-1, 1):
        circ(d, c, x + sx * 9 * s + jit, y - 47 * s, 12 * s, fill=SKIN, w=3 * s)
    return r


def cover_arm(d, c, x, y, t=0.0, s=1.0, fx=0.0, fy=0.0, k=1.0, **_):
    """The real Mr. Hale's muddy arm: the sleeve comes from (fx, fy) [offset, already out of sight there] and the hand
    closes over a mouth at (x, y)."""
    sx, sy = x + fx * s, y + fy * s
    ex, ey = sx + (x - sx) * k, sy + (y - sy) * k
    dx, dy = ex - sx, ey - sy
    L = math.hypot(dx, dy) + 1e-6
    ux, uy = dx / L, dy / L
    wx, wy = ex - ux * 34 * s, ey - uy * 34 * s
    line(d, c, [(sx - ux * 60 * s, sy - uy * 60 * s), (wx, wy)], w=37 * s, fill=OUT)
    line(d, c, [(sx - ux * 60 * s, sy - uy * 60 * s), (wx, wy)], w=31 * s, fill=PLAID)
    for q in (30, 62, 94, 126):
        if q * s < L:
            px, py = wx - ux * q * s, wy - uy * q * s
            line(d, c, [(px - uy * 14 * s, py + ux * 14 * s), (px + uy * 14 * s, py - ux * 14 * s)], w=3 * s, fill=PLAID_D, round_caps=False)
    rotated_hand(d, c, ex, ey, math.atan2(uy, ux), s)


def rotated_hand(d, c, x, y, a, s):
    """A broad old hand, palm flat against the face: back of the hand, four fingers together, thumb apart."""
    ca, sa = math.cos(a), math.sin(a)

    def P(u, v):
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    line(d, c, [P(-8, -14), P(10, -32)], w=19 * s, fill=OUT)
    line(d, c, [P(-8, -14), P(10, -32)], w=13 * s, fill=SKIN)
    for v, l in ((-13, 42), (-3, 48), (8, 46), (18, 38)):
        line(d, c, [P(0, v), P(l, v * 1.12)], w=17 * s, fill=OUT)
    poly(d, c, [P(-34, -15), P(-20, -23), P(6, -22), P(8, 25), P(-20, 25), P(-34, 15)], SKIN, w=3 * s)
    for v, l in ((-13, 42), (-3, 48), (8, 46), (18, 38)):
        line(d, c, [P(0, v), P(l, v * 1.12)], w=11.5 * s, fill=SKIN)
    for a, b, wd in (((-30, -6), (-12, 8), 12), ((-18, 12), (2, 16), 8), ((4, -14), (30, -15), 7), ((12, 8), (36, 8), 8), ((20, -3), (44, -4), 6)):
        line(d, c, [P(*a), P((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 2.5), P(*b)], w=wd * s, fill=MUD)  # streaks of mud


def _root(d, c, pts, w, s):
    for i in range(len(pts) - 1):
        ww = w * (1 - i / (len(pts) - 1) * .75)
        line(d, c, [pts[i], pts[i + 1]], w=ww + 4 * s, fill=OUT)
    for i in range(len(pts) - 1):
        ww = w * (1 - i / (len(pts) - 1) * .75)
        line(d, c, [pts[i], pts[i + 1]], w=ww, fill=(120, 92, 62))


def boots(d, c, x, y, t=0.0, s=1.0, walk=0.0, roots=0.0, step=1.0, rate=5.0, **_):
    """His boots from the side at ground level (legs leave the frame at the top). roots 0..1: pale roots push out of
    the soles and dig into the soil."""
    for side in (-1, 1):
        ph = t * rate + (0 if side < 0 else math.pi)
        sw = math.sin(ph) * 46 * s * walk
        lift = max(0.0, math.cos(ph)) * 34 * s * walk
        fx_, fy_ = x + side * 34 * s + sw, y - lift + (6 * s if side > 0 else -4 * s)
        col = DENIM if side > 0 else shade(DENIM, .8)
        bc = BOOT if side > 0 else shade(BOOT, .82)
        limb(d, c, (x + side * 12 * s, y - 1500 * s), (fx_ + 4 * s, fy_ - 130 * s), 66 * s, col)
        if roots > 0:
            for i in range(7):
                k = ease(max(0.0, min(1.0, roots * 1.5 - .5 * ((i * 3) % 7) / 7)))
                if k <= .02:
                    continue
                a0 = fx_ + (-46 + i * 17) * s
                dr = (-1 if i < 3 else 1) * (0.6 + .5 * ((i * 5) % 4) / 3)
                pts = [(a0, fy_ - 6 * s)]
                for j in range(1, 6):
                    u = j / 5 * k
                    pts.append((a0 + dr * 165 * u * s + math.sin(t * 2.4 + i + j) * 4 * s * u, fy_ + (6 - 44 * math.sin(u * 3.0) + 46 * u) * s))
                _root(d, c, pts, 19 * s, s)
        poly(d, c, [(fx_ - 40 * s, fy_ - 132 * s), (fx_ + 40 * s, fy_ - 132 * s), (fx_ + 42 * s, fy_ - 66 * s), (fx_ + 8 * s, fy_ - 60 * s)][:3] +
             [(fx_ + 44 * s, fy_ - 8 * s), (fx_ - 82 * s, fy_ - 8 * s), (fx_ - 92 * s, fy_ - 34 * s), (fx_ - 72 * s, fy_ - 54 * s), (fx_ - 38 * s, fy_ - 64 * s)],
             bc, w=4 * s)
        poly(d, c, [(fx_ - 90 * s, fy_ - 14 * s), (fx_ + 46 * s, fy_ - 14 * s), (fx_ + 46 * s, fy_), (fx_ - 90 * s, fy_)], (52, 34, 24), w=3.5 * s)
        rect(d, c, fx_ - 43 * s, fy_ - 142 * s, fx_ + 43 * s, fy_ - 124 * s, fill=shade(bc, .8), w=3.5 * s)
        for i in range(4):
            yy = fy_ - 116 * s + i * 15 * s
            line(d, c, [(fx_ - 40 * s - i * 1.5 * s, yy), (fx_ - 20 * s, yy + 7 * s)], w=4 * s, fill=(222, 206, 170))


def bloom(d, c, x, y, t=0.0, s=1.0, eyes=0.0, blink=0.0, look=0.0, looky=0.0, hat=False, stem=0.0, stem_x=0.0, stem_y=-900.0, petals=1.0,
          close=0.0, reach=0.0, stem_to=None, inner=0.0, **_):
    """Her real face, head only. stem > 0: the green neck it hangs from, going to (stem_x, stem_y) off the frame.
    reach 0..1: the petals stretch into long fingers towards the edges. close 0..1: they shut around the lens."""
    R = 58 * s
    if stem > 0:
        pts = []
        if stem_to:  # a neck from a fixed point (the collar) to the head
            stem_x, stem_y = (stem_to[0] - x) / s, (stem_to[1] - y) / s
        for i in range(13):
            u = i / 12
            bx = x + stem_x * s * u + math.sin(u * math.pi) * 60 * s * (1 if stem_x >= 0 else -1)
            pts.append((bx, y + stem_y * s * u))
        line(d, c, pts, w=34 * s, fill=OUT)
        line(d, c, pts, w=28 * s, fill=GREEN)
        line(d, c, [(a - 7 * s, b) for a, b in pts], w=4 * s, fill=shade(GREEN, 1.25))
    petal_ring(d, c, x, y, R, petals, t, s, length=0.95 + 1.5 * reach, wig=1 + reach)
    for i in range(9):
        ac = -math.pi / 2 + (i + .5) * 2 * math.pi / 9
        _petal2(d, c, x, y, ac, R * .9, R * (1.76 + 1.1 * reach), R * .33, PETAL, ow=3.2 * s, curl=(0.05 + .1 * reach) * math.sin(t * 2 + ac * 3))
    seed_disc(d, c, x, y, R * .97, t, s, eyes=eyes, blink=blink, look=(look, looky))
    if hat:
        _hat(d, c, x, y - 14 * s, s)
    if close > 0:
        petal_close(d, c, close, t)
    if inner > 0:  # eyes opening on the inside of the closed petals
        for i in range(15):
            a, rr = i * 2.39996 + .6, (70 + 148 * math.sqrt(i)) / c.z
            k = ease(max(0.0, min(1.0, inner * 1.6 - .6 * ((i * 7) % 15) / 15)))
            if k <= .06:
                continue
            ex, ey = c.cx + math.cos(a) * rr * .72, c.cy + math.sin(a) * rr
            if (ey - c.cy) * c.z < -400:  # the caption lives up there
                continue
            e = (36 + 11 * ((i * 5) % 4)) / c.z
            ell(d, c, ex, ey, e, e * .95 * k, fill=(250, 244, 220), w=5 / c.z)
            ell(d, c, ex, ey, e * .4, e * .42 * k, fill=(10, 8, 10), w=0)


def petal_close(d, c, k, t, n=12):
    """Huge petals folding in from outside the frame until they cover the lens."""
    cx, cy = c.cx, c.cy
    z = 1 / c.z
    far = 980 * z
    for row in (0, 1):
        for i in range(n):
            a = (i + .5 * row) * 2 * math.pi / n + .13
            kk = ease(max(0.0, min(1.0, k * 1.25 - .25 * ((i * 5) % n) / n)))
            tip = far * (1 - kk) - 60 * z * kk
            ca, sa = math.cos(a), math.sin(a)
            w = 250 * z
            def P(r, o):
                return (cx + ca * r - sa * o, cy + sa * r + ca * o)
            col = mix(PETAL if row else PETAL_D, (22, 10, 6), .35 + .5 * kk)
            poly(d, c, [P(far * 1.25, -w), P(tip + (far - tip) * .55, -w * .95), P(tip + (far - tip) * .2, -w * .5), P(tip, 0),
                        P(tip + (far - tip) * .2, w * .5), P(tip + (far - tip) * .55, w * .95), P(far * 1.25, w)], col, w=4 * z)
            line(d, c, [P(far * 1.2, 0), P(tip + (far - tip) * .12, 0)], w=3 * z, fill=shade(col, .75))


def new_flower(d, c, x, y, t=0.0, s=1.0, kind="nico", eyes=0.0, look=0.0, turn=0.0, blink=0.0, dark=1.0, **_):
    """One of the two new sunflowers (x, y = the ground). turn -1..1: how far its head is turned to the side.
    kind nico = black cap with the yellow patch; hale = grey beard. eyes 0..1: round eyes open among the seeds."""
    H_ = 330 * s
    ell(d, c, x, y + 3 * s, 34 * s, 11 * s, fill=(112, 76, 50), w=2.5 * s)  # fresh soil heaped round the stem
    sway = math.sin(t * .9) * 4 * s
    hx, hy = x + sway, y - H_
    pts = [(x + (hx - x) * (i / 8) ** 2, y - (H_ - 8 * s) * i / 8) for i in range(9)]
    line(d, c, pts, w=17 * s, fill=OUT)
    line(d, c, pts, w=12 * s, fill=GREEN)
    for side, k, ln in ((-1, .38, 96), (1, .5, 104), (-1, .62, 78), (1, .3, 84)):
        ax, ay = x + (hx - x) * k * k, y - H_ * k
        tip = (ax + side * ln * s, ay + 22 * s + math.sin(t * 1.3 + k * 9) * 3 * s)
        poly(d, c, [(ax, ay), (ax + side * ln * .45 * s, ay - 24 * s), tip, (ax + side * ln * .5 * s, ay + 26 * s)], shade(GREEN, .92), w=3 * s)
        line(d, c, [(ax, ay), tip], w=2 * s, fill=shade(GREEN, .7))
    poly(d, c, [(x - 24 * s, y + 8 * s), (x - 14 * s, y - 9 * s), (x, y - 13 * s), (x + 15 * s, y - 8 * s), (x + 25 * s, y + 8 * s)], (128, 88, 58), w=2.5 * s)
    R = 60 * s
    q = math.cos(turn * 1.1)          # foreshortening while it is turned away
    off = math.sin(turn * 1.1)

    def E(u, v):
        return (hx + u * q + off * 12 * s, hy + v)
    for row, (cc, rr, ph) in enumerate(((PETAL_D, 1.0, .5), (PETAL, .95, 0))):
        for i in range(16):
            a = (i + ph) * 2 * math.pi / 16
            da = math.pi / 16
            r1 = R * 1.62 * rr * (1 + .06 * math.sin(i * 5))
            poly(d, c, [E(math.cos(a - da) * R * .8, math.sin(a - da) * R * .8), E(math.cos(a - da * .9) * R * 1.22, math.sin(a - da * .9) * R * 1.22),
                        E(math.cos(a) * r1, math.sin(a) * r1), E(math.cos(a + da * .9) * R * 1.22, math.sin(a + da * .9) * R * 1.22),
                        E(math.cos(a + da) * R * .8, math.sin(a + da) * R * .8)], cc, w=2.6 * s)
    X, Y = hx + off * 14 * s, hy
    ell(d, c, X, Y, R * .95 * q, R * .95, fill=DISC, w=4 * s)
    ell(d, c, X, Y, R * .5 * q, R * .5, fill=shade(DISC, .82), w=0)
    for i in range(70):
        rr = R * .88 * math.sqrt((i + .5) / 70)
        a = i * 2.39996
        circ(d, c, X + math.cos(a) * rr * q, Y + math.sin(a) * rr, 3.0 * s, fill=(122, 82, 46) if i % 2 else SEEDC, w=0)
    if kind == "hale":
        bd = [(-50, 6), (-54, 30), (-44, 56), (-28, 64), (-14, 82), (2, 74), (16, 84), (30, 66), (44, 58), (54, 30), (50, 6), (26, 22), (0, 18), (-26, 22)]
        poly(d, c, [(X + a * s * q, Y + b * s) for a, b in bd], BEARD, w=3 * s)
        for sx in (-1, 1):
            poly(d, c, [(X + sx * 8 * s * q, Y - 24 * s), (X + sx * 36 * s * q, Y - 30 * s), (X + sx * 38 * s * q, Y - 22 * s), (X + sx * 8 * s * q, Y - 17 * s)], BEARD, w=2 * s)
    if eyes > 0:
        op = eyes * (1 - blink)
        for sx in (-1, 1):
            ex, ey = X + sx * 22 * s * q, Y + 6 * s
            if op > .06:
                ell(d, c, ex, ey, 17 * s * q, 23 * s * op, fill=(255, 255, 255), w=4 * s)
                circ(d, c, ex + look * 6 * s, ey + 2 * s * op, 5 * s * min(1, op * 1.5), fill=OUT, w=0)
            else:
                line(d, c, [(ex - 15 * s * q, ey), (ex + 15 * s * q, ey)], w=3.5 * s)
    if kind == "nico":  # his cap pulled down over the top petals, tufts of his brown hair under it
        cxp = X
        for sx in (-1, 1):
            poly(d, c, [(cxp + sx * 56 * s * q, Y - 30 * s), (cxp + sx * 72 * s * q, Y - 4 * s), (cxp + sx * 56 * s * q, Y - 8 * s),
                        (cxp + sx * 58 * s * q, Y + 14 * s), (cxp + sx * 42 * s * q, Y - 8 * s), (cxp + sx * 34 * s * q, Y - 34 * s)], (70, 46, 32), w=2.5 * s)
        cap = [(-66, -28), (-56, -66), (-12, -84), (38, -74), (64, -42), (64, -26)]
        poly(d, c, [(cxp + a * s * q, Y + b * s) for a, b in cap], (30, 30, 36), w=3.5 * s)
        line(d, c, [(cxp + a * s * q, Y + b * s) for a, b in cap[:5]], w=2.4 * s, fill=(140, 140, 155))
        poly(d, c, [(cxp + a * s * q, Y + b * s) for a, b in ((-38, -58), (-18, -62), (-16, -44), (-36, -40))], (255, 205, 40), w=2.4 * s)
        poly(d, c, [(cxp + a * s * q, Y + b * s) for a, b in ((50, -36), (112, -31), (107, -19), (54, -22))], (70, 70, 80), w=3 * s)
        circ(d, c, cxp - 10 * s * q, Y - 84 * s, 5.5 * s, fill=(70, 70, 80), w=2 * s)


def nico_walkaway(d, c, x, y, t=0.0, s=1.0, walk=0.0, run=False, shiver=False, look=0.0, lantern=True, **_):
    """Nico from behind with the lantern held out at his side."""
    from .chars_cinema import nico_rear
    nico_rear(d, c, x, y, t, s=s, walk=walk, run=run, look=look, shiver=shiver, lantern=1 if lantern else 0)


def pov_lantern(d, c, x, y, t=0.0, s=1.0, sway=1.0, **_):
    """First person: Nico's own arm coming from the bottom right corner, the lantern hanging from his fist."""
    dx, dy = math.sin(t * 1.4) * 7 * s * sway, math.sin(t * 2.1) * 4 * s * sway
    hx, hy = x + dx, y + dy
    a, b = (hx + 250 * s, hy + 330 * s), (hx + 22 * s, hy + 34 * s)
    line(d, c, [a, b], w=104 * s, fill=OUT)
    line(d, c, [a, b], w=95 * s, fill=HOOD)
    q = (hx + 52 * s, hy + 74 * s)
    line(d, c, [(q[0] - 34 * s, q[1] + 26 * s), (q[0] + 34 * s, q[1] - 22 * s)], w=26 * s, fill=OUT)
    line(d, c, [(q[0] - 34 * s, q[1] + 26 * s), (q[0] + 34 * s, q[1] - 22 * s)], w=19 * s, fill=HOOD_D)
    props.lantern(d, c, hx - 2 * s, hy + 250 * s, s=2.65 * s, t=t, on=True)
    # the fist: back of the hand, four fingers closed over the handle one after another, the thumb below
    poly(d, c, [(hx - 30 * s, hy - 24 * s), (hx + 30 * s, hy - 30 * s), (hx + 62 * s, hy + 18 * s), (hx + 60 * s, hy + 58 * s),
                (hx + 26 * s, hy + 64 * s), (hx - 24 * s, hy + 40 * s)], SKIN, w=5 * s)
    a0, b0 = (hx + 36 * s, hy + 50 * s), (hx - 14 * s, hy + 48 * s)
    line(d, c, [a0, b0], w=31 * s, fill=OUT)
    line(d, c, [a0, b0], w=22 * s, fill=SKIN)
    for i in range(4):
        fx_ = hx - 40 * s + i * 23 * s
        p0, p1 = (fx_ + 2 * s, hy - 18 * s - i * 2 * s), (fx_, hy + 22 * s - i * 1 * s)
        line(d, c, [p0, p1], w=32 * s, fill=OUT)
        line(d, c, [p0, p1], w=23 * s, fill=SKIN)


ACTORS = {"pov_lantern": pov_lantern, "hale": hale, "hale_top": hale_top, "nico_above": nico_above, "nico_crouch": nico_crouch, "cover_arm": cover_arm,
          "boots": boots, "bloom": bloom, "new_flower": new_flower, "nico_walkaway": nico_walkaway}
