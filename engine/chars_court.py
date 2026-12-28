"""'Not Me' (ep029): the thing that wears Mr. Webb's cardigan and his thick glasses.

tallman   standing (2.6 m): in his bedroom window it is too tall, so its long neck bends forward and its head hangs in front
          of its chest. look -1..1 (head yaw: -1 = towards the left of the picture), bend 0..1, smile 0..1, eyes 0..1 (how much
          the thick lenses magnify its eyes), tilt (head roll, degrees), blink 0..1.
bedthing  lying on its back under the bed, its head at (x, y), the body going off to dirx (+1 = to the right of the picture).
          turn 0..1 (its face turns from the ceiling to us), smile, eyes, hr = (dx, dy) of the hand on the plug (in s units),
          reach 0..1 = the near arm comes at the camera.
lens_grab one long grey hand grips the lens (k 0..1).
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow
from .chars_house import _arm, _grip_hand

SK = (182, 178, 162)       # its skin: old candle-wax grey
SK_D = (150, 146, 132)
CARD = (150, 118, 66)      # Mr. Webb's mustard cardigan
CARD_D = (120, 92, 50)
PANTS = (88, 86, 90)
HAIR = (226, 226, 222)
FRAME = (40, 34, 30)


def head(d, c, hx, hy, s, turn=0.0, smile=0.0, eyes=0.0, blink=0.0, ang=0.0, glint=0.0):
    """Its head facing us (turn 0) or turning to profile (+-1). Drawn on a layer and rotated by ang degrees round its
    centre, so the whole face (features, glasses, mouth) stays in one piece."""
    def draw(dd):
        _head(dd, c, hx, hy, s, turn, smile, eyes, blink, glint)
    if abs(ang) < .5:
        draw(d)
    else:
        from .draw import rotated
        rotated(d, c, hx, hy, ang, draw)


def _head(d, c, hx, hy, s, turn, smile, eyes, blink, glint):
    rx = 50 * s
    ry = (60 + 26 * smile) * s           # the head stretches as the smile grows
    cy = hy + 10 * smile * s
    tw = max(-1.0, min(1.0, turn))
    off = tw * rx * .62
    # ears (the far one hides when it turns)
    for sx in (-1, 1):
        if tw * sx < -.4:
            continue
        ex = hx + sx * rx * (1 - .5 * abs(tw)) + off * .15
        ell(d, c, ex, cy + 2 * s, 9 * s, 16 * s, fill=SK_D, w=2.5 * s)
    ell(d, c, hx, cy, rx * (1 - .1 * abs(tw)), ry, fill=SK, w=3.5 * s)
    # a few thin white hairs combed over (Mr. Webb's)
    for i in range(4):
        a0 = hx - 26 * s + i * 11 * s + off * .3
        line(d, c, [(a0, cy - ry * .66), (a0 + 10 * s, cy - ry * .8), (a0 + 20 * s, cy - ry * .66)], w=2.2 * s, fill=HAIR)
    # glasses: two big round lenses, thick black frames; the lenses magnify its eyes until they fill them
    ey = cy - ry * .12
    lr = 25 * s
    for sx in (-1, 1):
        if tw * sx < -.75:
            continue
        ex = hx + sx * 24 * s * (1 - .35 * abs(tw)) + off
        sq = 1 - .45 * max(0.0, -tw * sx)        # the far lens foreshortens
        ell(d, c, ex, ey, lr * sq, lr, fill=(236, 236, 228), w=0)
        er = lr * (.42 + .52 * eyes)
        ell(d, c, ex, ey, er * sq, er * (1 - blink), fill=(250, 248, 238), w=max(1.0, 1.5 * s))
        if blink < .8:
            pr = er * (.32 - .08 * eyes)
            circ(d, c, ex + tw * er * .25, ey, pr, fill=(20, 18, 18), w=0)
            circ(d, c, ex + tw * er * .25 - pr * .35, ey - pr * .4, pr * .3, fill=(255, 255, 255), w=0)
        ell(d, c, ex, ey, lr * sq, lr, fill=None, outline=FRAME, w=5 * s)
        if glint > 0:
            glow(d, c, circle=(ex - lr * .3, ey - lr * .35, lr * .5), col=(255, 255, 255), alpha=.45 * glint, blur=2 * s)
    if abs(tw) < .75:
        line(d, c, [(hx - 2 * s + off, ey - 4 * s), (hx + 2 * s + off, ey - 4 * s)], w=4 * s, fill=FRAME)
    # nose: a small grey bump
    line(d, c, [(hx + off * 1.05, ey + 12 * s), (hx + off * 1.05 + tw * 8 * s, ey + 26 * s), (hx + off * 1.05, ey + 30 * s)], w=3 * s, fill=SK_D)
    # mouth: a thin closed line that becomes a wide, wide smile with small square teeth
    my = cy + ry * .5
    if smile < .05:
        line(d, c, [(hx - 12 * s + off, my), (hx + 12 * s + off, my)], w=3.5 * s)
    else:
        mw = (14 + 32 * smile) * s
        mh = (4 + 24 * smile) * s
        n = 18
        xs = [-1 + 2 * i / n for i in range(n + 1)]
        topy = [my - 4 * s - smile * 10 * s * u * u for u in xs]
        top = [(hx + off + mw * u, ty) for u, ty in zip(xs, topy)]
        bot = [(hx + off + mw * u, ty + mh * math.sqrt(max(0.0, 1 - u * u))) for u, ty in zip(xs, topy)]
        poly(d, c, top + bot[::-1], (36, 22, 24), w=0)
        nt = 9
        for i in range(nt):  # small yellowed teeth hanging from the top lip
            u0, u1 = -0.9 + 1.8 * i / nt, -0.9 + 1.8 * (i + 1) / nt
            um = (u0 + u1) / 2
            ty = my - 4 * s - smile * 10 * s * um * um
            th = mh * .34 * math.sqrt(max(0.0, 1 - um * um))
            poly(d, c, [(hx + off + mw * u0 + .6 * s, ty), (hx + off + mw * u1 - .6 * s, ty), (hx + off + mw * um + .8 * s, ty + th),
                        (hx + off + mw * um - .8 * s, ty + th)], (232, 226, 200), w=1.0 * s)
        line(d, c, top + bot[::-1] + [top[0]], w=3 * s, fill=OUT)


def tallman(d, c, x, y, t=0.0, s=1.0, look=0.0, bend=1.0, smile=0.0, eyes=0.0, blink=0.0, tilt=12.0, glint=0.0, sway=1.0,
            hr=None, **_):
    """Standing, 2.6 m. (x, y) = between its feet."""
    sw = math.sin(t * .9) * 3 * s * sway
    hip = (x, y - 250 * s)
    sh_y = y - 452 * s
    # legs: long and thin, grey trousers, old brown slippers
    for sx in (-1, 1):
        limb(d, c, (x + sx * 18 * s, hip[1]), (x + sx * 24 * s, y - 14 * s), 26 * s, PANTS)
        ell(d, c, x + sx * 30 * s, y - 8 * s, 30 * s, 12 * s, fill=(90, 64, 46), w=3 * s)
    # torso in the cardigan (narrow, too long)
    poly(d, c, [(x - 64 * s + sw, sh_y), (x + 64 * s + sw, sh_y), (x + 56 * s, hip[1] + 26 * s), (x - 56 * s, hip[1] + 26 * s)], CARD, w=3.5 * s)
    poly(d, c, [(x - 14 * s + sw, sh_y + 2 * s), (x + 14 * s + sw, sh_y + 2 * s), (x + 4 * s, hip[1] + 24 * s), (x - 4 * s, hip[1] + 24 * s)], (200, 196, 186), w=2 * s)  # shirt
    line(d, c, [(x - 14 * s + sw, sh_y + 2 * s), (x - 4 * s, hip[1] + 24 * s)], w=3 * s)
    line(d, c, [(x + 14 * s + sw, sh_y + 2 * s), (x + 4 * s, hip[1] + 24 * s)], w=3 * s)
    for i in range(5):
        circ(d, c, x - 9 * s + sw * (1 - i / 5), sh_y + 40 * s + i * 34 * s, 4 * s, fill=(220, 200, 150), w=1.5 * s)
    for sx in (-1, 1):  # pockets
        rect(d, c, x + sx * 46 * s - 16 * s, hip[1] - 20 * s, x + sx * 46 * s + 16 * s, hip[1] + 6 * s, fill=CARD_D, w=2 * s)
    # arms hanging far too low, hands past the knees
    for sx in (-1, 1):
        shp = (x + sx * 60 * s + sw, sh_y + 16 * s)
        hand = (x + sx * 80 * s, y - 205 * s + math.sin(t * .8 + sx) * 3 * s)
        if hr is not None and sx > 0:
            hand = (x + hr[0] * s, y + hr[1] * s)
        _arm(d, c, shp, hand, math.dist(shp, hand) * 1.04, 24 * s, CARD, bend=-sx)
        _long_hand(d, c, hand[0], hand[1], s * 1.2, 90 + sx * 6, curl=.25)
    # the neck goes up, then bends forward and down: the head hangs in front of its chest (the window is too low for it)
    top = (x + sw, sh_y - 34 * s)
    hx = x + sw + 6 * s * look
    hy = sh_y - 34 * s + 170 * s * bend - 40 * s * (1 - bend)
    limb(d, c, (x + sw, sh_y + 4 * s), top, 30 * s, SK)
    if bend > .05:  # the neck curls over like a hook: up, forward (a bulge), down to the back of the head
        mid = (x + sw + 3 * s * look, sh_y - 44 * s)
        line(d, c, [top, mid, (hx, hy - 40 * s)], w=34 * s, fill=OUT)
        line(d, c, [top, mid, (hx, hy - 40 * s)], w=27 * s, fill=SK)
    head(d, c, hx, hy, s, turn=look, smile=smile, eyes=eyes, blink=blink, ang=tilt * bend, glint=glint)


def _long_hand(d, c, x, y, s, ang, col=SK, spread=1.0, curl=0.0):
    """One solid bony hand: palm and four long fingers drawn as one silhouette (outline first, then fill)."""
    pts = []
    fingers = []
    for i in range(4):
        a = math.radians(ang + (i - 1.5) * 11 * spread)
        k = math.radians(ang + (i - 1.5) * 11 * spread + 35 * curl)
        L1, L2 = (30 + (i in (1, 2)) * 7) * s, 24 * s
        p1 = (x + math.cos(a) * L1, y + math.sin(a) * L1)
        p2 = (p1[0] + math.cos(k) * L2, p1[1] + math.sin(k) * L2)
        fingers.append([(x, y), p1, p2])
    th = math.radians(ang - 60)
    thumb = [(x, y), (x + math.cos(th) * 22 * s, y + math.sin(th) * 22 * s)]
    for f in fingers + [thumb]:
        line(d, c, f, w=10 * s, fill=OUT)
    ell(d, c, x, y, 14 * s, 14 * s, fill=OUT, w=0)
    for f in fingers + [thumb]:
        line(d, c, f, w=6.5 * s, fill=col)
    ell(d, c, x, y, 11 * s, 11 * s, fill=col, w=0)


def bedthing(d, c, x, y, t=0.0, s=1.0, turn=0.0, smile=0.0, eyes=1.0, blink=0.0, dirx=1, hr=None, reach=0.0, breath=1.0, glint=0.0, shadow=1.0,
             reach_xy=(360, 860), part="all", **_):
    """Lying flat on its back under the bed. (x, y) = the centre of its head. Long, but thin enough for the gap."""
    f = dirx
    q = .62                                   # thickness / head scale
    if part == "reach":
        _reach(d, c, x, y, s * q, s, f, reach, reach_xy, shadow)
        return
    br = math.sin(t * 1.6) * 3 * s * q * breath
    sh = (x + f * 82 * s, y + 6 * s * q)
    hip = (x + f * 250 * s, y + 10 * s * q)
    knee = (x + f * 345 * s, y - 4 * s * q)
    foot = (x + f * 440 * s, y + 14 * s * q)
    # far leg, far arm (stretched over its head to the plug) first
    limb(d, c, hip, knee, 30 * s * q, shade(PANTS, .8))
    limb(d, c, knee, foot, 26 * s * q, shade(PANTS, .8))
    if hr is not None:
        hand = (x + hr[0] * s, y + hr[1] * s)
        s0 = (sh[0], sh[1] - 12 * s * q)
        _arm(d, c, s0, hand, max(math.dist(s0, hand) * 1.3, 40 * s), 22 * s * q, shade(CARD, .8), bend=f)
        ang = math.degrees(math.atan2(hand[1] - s0[1], hand[0] - s0[0]))
        _long_hand(d, c, hand[0], hand[1], s * q * .8, ang, col=SK, curl=.9)
    # torso (cardigan) lying along the floor: its chest rises and falls
    tq = s * q
    poly(d, c, [(sh[0] - f * 26 * tq, y - 30 * tq - br), (hip[0], y - 24 * tq - br * .5), (hip[0] + f * 10 * tq, y + 34 * tq), (sh[0] - f * 26 * tq, y + 40 * tq)], CARD, w=3.5 * tq)
    for i in range(4):
        circ(d, c, sh[0] + f * (20 + i * 40) * s, y - 26 * tq - br * (1 - i / 5), 4 * tq, fill=(220, 200, 150), w=1.5 * tq)
    limb(d, c, hip, (knee[0] + f * 10 * s, knee[1] + 8 * tq), 32 * tq, PANTS)
    limb(d, c, (knee[0] + f * 10 * s, knee[1] + 8 * tq), (foot[0] + f * 20 * s, foot[1]), 28 * tq, PANTS)
    ell(d, c, foot[0] + f * 30 * s, foot[1] - 4 * tq, 14 * tq, 26 * tq, fill=(90, 64, 46), w=3 * tq)
    # neck
    limb(d, c, (x + f * 20 * tq, y + 8 * tq), sh, 30 * tq, SK)
    # the near arm: lies along its side ...
    r = reach
    sh2 = (sh[0] + f * 10 * tq, y + 26 * tq)
    rest = (x + f * 230 * s, y + 40 * tq)
    if r <= 0:
        _arm(d, c, sh2, rest, math.dist(sh2, rest) * 1.06, 24 * tq, CARD, bend=f)
        _long_hand(d, c, rest[0], rest[1], tq, math.degrees(math.atan2(rest[1] - sh2[1], rest[0] - sh2[0])), curl=.2)
    # the far end of it stays in the dark under the bed
    glow(d, c, [(sh[0] + f * 50 * s, y - 70 * s), (foot[0] + f * 80 * s, y - 70 * s), (foot[0] + f * 80 * s, y + 70 * s), (sh[0] + f * 50 * s, y + 70 * s)],
         col=(10, 8, 10), alpha=.55 * shadow, blur=50 * s)
    # the head: crown towards dirx's opposite side, face turning from the ceiling to us
    head(d, c, x, y, tq, turn=0.0, smile=smile, eyes=eyes, blink=blink, ang=f * (90 - 70 * turn), glint=glint)
    if r > 0 and part == "all":
        _reach(d, c, x, y, tq, s, f, r, reach_xy, shadow)


def _reach(d, c, x, y, tq, s, f, r, reach_xy, shadow):
    """The near arm leaves its side and comes at the camera; its hand grips the bottom of the lens (drawn over the bed)."""
    if r <= 0:
        return
    sh = (x + f * 82 * s, y + 6 * tq)
    sh2 = (sh[0] + f * 10 * tq, y + 26 * tq)
    rest = (x + f * 230 * s, y + 40 * tq)
    e = r * r * (3 - 2 * r)
    hand = (rest[0] + (reach_xy[0] - rest[0]) * e, rest[1] + (reach_xy[1] - rest[1]) * e)
    wd = (24 + 150 * e) * tq
    _arm(d, c, sh2, hand, math.dist(sh2, hand) * (1.06 - .04 * e), wd, CARD, bend=f)
    if e < .55:
        ang = math.degrees(math.atan2(hand[1] - sh2[1], hand[0] - sh2[0]))
        _long_hand(d, c, hand[0], hand[1], tq * (1 + 3 * e), ang, curl=.2 + .4 * e)
    if shadow > 0 and e < .5:
        glow(d, c, circle=(rest[0], rest[1], 90 * s), col=(10, 8, 10), alpha=.5 * shadow * (1 - 2 * e), blur=40 * s)
    if e >= .55:  # the palm turns to us and the long fingers curl over the bottom edge of the lens
        g = (e - .55) / .45
        _grip_hand(d, c, hand[0], hand[1] - 30 * g, 2.2 + 2.0 * g, -f, SK, g=g)


def lens_grab(d, c, k, t, g=None):
    """One long grey hand comes up from the bottom of the picture and grips the lens; then its fingers curl over it."""
    if k <= 0:
        return
    g = g or {}
    e = min(1.0, k * 1.25)
    hx = g.get("x", 330) + 40 * (1 - e)
    hy = g.get("y", 700) + 900 * (1 - e) ** 2
    limb(d, c, (hx + 260, 1700), (hx + 40, hy + 40), 120, CARD)
    _grip_hand(d, c, hx, hy, 4.6, 1, SK, g=min(1.0, k * 1.5))


ACTORS = {"tallman": tallman, "bedthing": bedthing}
