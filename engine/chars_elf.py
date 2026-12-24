"""'Who Moves the Elf?' (ep025): the Parkers' handmade Christmas elf, the tall thing in the same felt suit, their cat, Lily on
the video call, and its gloved hands on the camera.

Actors (x, y = the floor point between the feet unless said otherwise; s = 1 is 200 px per metre, like Nico):
  doll     the little felt elf (0.34 m). pose "sit" (y = the edge it sits on; legs hang over it), "lie" (spread out on its back,
           for straight-down cameras), "stand". cap 0..1 = a tiny black cap with a yellow patch instead of its hat, wet 0..1 =
           the painted face shines, thumb 0..1 = a big thumbprint smudged into the wet paint, look (painted eyes glance), tilt
           (deg), arms "down" | "up" | "edge" (hands on the edge beside it).
  elfman   the tall thing (2.05 m without the hat). face 0 front / 1 right / -1 left. walk 0..1 (stiff long strides), step 0..1
           (one knee frozen in the air mid-step), crouch 0..1 (knees splay, it sinks to a boy's height), sit 1 (y = the edge it
           sits on, shins hang), hunch 0..1 (head pushed down in front of the chest under a low ceiling), arms: pose "down" |
           "reach" | "phone" | "knees" | "carry" | "edge" or hl / hr = hand points relative to the shoulders, tilt (head, deg),
           eyes_open 0..1 (real eyes open under the paint), grin 0..1 (the painted smile splits into a real mouth, the head
           stretches with it), crack 0..1 (paint cracks), breath 0..1, jingle 0..1 (the bell on the hat swings), doll 1 = holds
           the little elf in its right hand.
  elfhead  just its head (close-ups): x, y = head centre, s, same face keywords.
  ecat     Pepper, a black cat. mode "sit" | "hiss" (arched, tail up), face 1 / -1, look.
  lily     Lily (7) on the beach holding up her elf: x, y = chin; s.
  egrab    (top) its gloved hands come in from both sides and grip the camera: k 0..1.
"""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, arc, glow, shade, mix, rotated, rrect, rect
from . import props

FELT = (58, 96, 62)        # green felt
FELT_D = (40, 66, 44)
RED = (168, 44, 46)
STRIPE_W = (222, 214, 196)
GLOVE = (214, 204, 178)
FACE = (236, 230, 214)
CHEEK = (238, 136, 150)
PAINT = (20, 20, 24)
LIP = (196, 36, 44)
GOLD = (226, 186, 70)
SKIN = (250, 250, 250)
CAT = (34, 32, 38)


def _ik(a, b, l1, l2, bend):
    """Knee / elbow between a and b for segments l1, l2; bend = +1 / -1 picks the side (screen space)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    dd = math.hypot(dx, dy) or 1e-6
    if dd >= l1 + l2:
        k = l1 / (l1 + l2)
        return (a[0] + dx * k, a[1] + dy * k)
    x = (l1 * l1 - l2 * l2 + dd * dd) / (2 * dd)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    ux, uy = dx / dd, dy / dd
    return (a[0] + ux * x - uy * h * bend, a[1] + uy * x + ux * h * bend)


def _striped(d, c, a, b, w, cols=(RED, STRIPE_W), n=7, ow=4):
    """A leg in red and white stripes: one outline, then alternating bands."""
    line(d, c, [a, b], w=w + ow, fill=OUT)
    for i in range(n):
        u0, u1 = i / n, (i + 1) / n
        p0 = (a[0] + (b[0] - a[0]) * u0, a[1] + (b[1] - a[1]) * u0)
        p1 = (a[0] + (b[0] - a[0]) * u1, a[1] + (b[1] - a[1]) * u1)
        line(d, c, [p0, p1], w=w, fill=cols[i % 2], round_caps=(i in (0, n - 1)))


def _glove(d, c, x, y, s, ang=90.0, curl=0.3, col=GLOVE, spread=1.0, thumb=1):
    """A white felt glove: one solid silhouette (palm, four long fingers, thumb). ang = direction the fingers point (deg)."""
    from .sets_house import _silhouette
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    shapes = [("poly", [(x + px * 11 * s - ux * 6 * s, y + py * 11 * s - uy * 6 * s), (x - px * 11 * s - ux * 6 * s, y - py * 11 * s - uy * 6 * s),
                        (x - px * 12 * s + ux * 14 * s, y - py * 12 * s + uy * 14 * s), (x + px * 12 * s + ux * 14 * s, y + py * 12 * s + uy * 14 * s)])]
    for i in range(4):
        o = (i - 1.5) * 6.5 * s * spread
        b0 = (x + ux * 12 * s + px * o, y + uy * 12 * s + py * o)
        fa = a + math.radians((i - 1.5) * 7 * spread)
        L1, L2 = (20 - abs(i - 1.5) * 2) * s, (14 - abs(i - 1.5) * 2) * s
        k1 = (b0[0] + math.cos(fa) * L1, b0[1] + math.sin(fa) * L1)
        fb = fa + curl * 1.2 * (1 if thumb > 0 else -1)
        k2 = (k1[0] + math.cos(fb) * L2, k1[1] + math.sin(fb) * L2)
        shapes.append(("line", [b0, k1, k2], 6.5 * s))
    if thumb:
        t0 = (x + px * 9 * s * thumb, y + py * 9 * s * thumb)
        ta = a + math.radians(-55 * thumb)
        t1 = (t0[0] + math.cos(ta) * 15 * s, t0[1] + math.sin(ta) * 15 * s)
        shapes.append(("line", [t0, t1], 7 * s))
    _silhouette(d, c, shapes, col, w=3 * s)


# ------------------------------------------------------------------ the head (shared by the tall thing and the doll)
def _hat(d, c, hx, hy, r, s, face, t, jingle, flop=1.0, cap=0.0):
    """Green felt hat: a white fur band over the brow, a long cone that flops over to one side, a small bell on the tip."""
    if cap > 0.5:
        return
    side = -1 if face < 0 else 1
    sw = math.sin(t * 13.0) * jingle * .35
    base_l = (hx - r * .98, hy - r * .42)
    base_r = (hx + r * .98, hy - r * .42)
    top = (hx + side * r * .2, hy - r * 1.9)
    tipa = -math.pi / 2 + side * (1.25 * flop) + sw
    tip = (top[0] + math.cos(tipa) * r * 1.35, top[1] + math.sin(tipa) * r * 1.35)
    pts = [base_l, (hx - r * .6, hy - r * 1.35), top, tip, (top[0] + side * r * .28, top[1] + r * .32), (hx + r * .62, hy - r * 1.2), base_r]
    if side < 0:
        pts = [base_l, (hx - r * .62, hy - r * 1.2), (top[0] + side * r * .28, top[1] + r * .32), tip, top, (hx + r * .6, hy - r * 1.35), base_r]
    poly(d, c, pts, FELT, w=3 * s)
    line(d, c, [(hx - r * .25, hy - r * .9), top], w=2 * s, fill=FELT_D)
    mid = (top[0] + (tip[0] - top[0]) * .45, top[1] + (tip[1] - top[1]) * .45)
    line(d, c, [mid, tip], w=r * .2 + 3 * s, fill=OUT)   # the floppy tip is a solid felt tube (never a hair-thin point)
    line(d, c, [mid, tip], w=r * .2, fill=FELT)
    circ(d, c, tip[0], tip[1] + r * .06, r * .17, fill=GOLD, w=2.5 * s)
    line(d, c, [(tip[0] - r * .08, tip[1] + r * .12), (tip[0] + r * .08, tip[1] + r * .12)], w=1.6 * s)
    # the fur band
    band = [(hx - r * 1.04, hy - r * .3), (hx - r * .9, hy - r * .66), (hx, hy - r * .82), (hx + r * .9, hy - r * .66), (hx + r * 1.04, hy - r * .3),
            (hx + r * .8, hy - r * .4), (hx, hy - r * .5), (hx - r * .8, hy - r * .4)]
    poly(d, c, band, STRIPE_W, w=3 * s)


def _mini_cap(d, c, hx, hy, r, face):
    """Nico's cap, tiny: black, yellow patch, the brim to the side."""
    s = r / 58.0
    cap = [(hx - 60 * s, hy - 24 * s), (hx - 50 * s, hy - 56 * s), (hx - 10 * s, hy - 72 * s), (hx + 34 * s, hy - 64 * s),
           (hx + 58 * s, hy - 34 * s), (hx + 58 * s, hy - 22 * s)]
    poly(d, c, cap, (30, 30, 36), w=3 * s)
    line(d, c, cap[:5], w=2 * s, fill=(140, 140, 155))
    poly(d, c, [(hx - 26 * s, hy - 58 * s), (hx + 2 * s, hy - 62 * s), (hx + 4 * s, hy - 36 * s), (hx - 24 * s, hy - 32 * s)], (255, 205, 40), w=2.5 * s)
    bx = 1 if face >= 0 else -1
    poly(d, c, [(hx + bx * 46 * s, hy - 30 * s), (hx + bx * 100 * s, hy - 26 * s), (hx + bx * 96 * s, hy - 16 * s), (hx + bx * 50 * s, hy - 18 * s)],
         (70, 70, 80), w=3 * s)


def _face(d, c, hx, hy, r, s, face=0, look=1.0, eyes_open=0.0, grin=0.0, crack=0.0, wet=0.0, thumb=0.0, t=0.0, doll=False):
    """The painted face. Front (face 0) or profile (+-1). The head is drawn as an ellipse of radius r (x) and ry (y): a real
    mouth that opens (grin) stretches the head down so the face stays whole."""
    ry = r * (1.0 + .5 * grin)
    cy = hy + (ry - r) * .5
    side = 1 if face >= 0 else -1
    # ears: pointed, behind the head
    for sx in ((-1, 1) if face == 0 else (-side,)):
        ex0 = hx + sx * r * (.9 if face == 0 else .15)
        poly(d, c, [(ex0, cy - r * .12), (ex0 + sx * r * (.55 if face == 0 else .35), cy - r * .62), (ex0 + sx * r * .05, cy + r * .28)], FACE, w=3 * s)
    ell(d, c, hx, cy, r, ry, fill=FACE, w=4 * s)
    if not doll:  # it is a face under greasepaint: a grey shadow of stubble round the jaw and in the eye sockets
        glow(d, c, [(hx - r * .9, cy + ry * .35), (hx + r * .9, cy + ry * .35), (hx + r * .5, cy + ry * .95), (hx - r * .5, cy + ry * .95)],
             col=(150, 146, 140), alpha=.35, blur=r * .15)
        for exx_ in ((hx - r * .4, hx + r * .4) if face == 0 else (hx + side * r * .42,)):
            glow(d, c, circle=(exx_, cy - r * .06, r * .3), col=(160, 150, 146), alpha=.3, blur=r * .1)
    if wet > 0:  # the paint still wet: glossy streaks, and a pink drip running down from one cheek
        glow(d, c, circle=(hx - r * .35, cy - r * .4, r * .3), col=(255, 255, 255), alpha=.7 * wet, blur=r * .06)
        for k_ in range(3):
            line(d, c, [(hx - r * (.62 - .1 * k_), cy - r * (.15 + .12 * k_)), (hx - r * (.55 - .1 * k_), cy - r * (.0 + .12 * k_))], w=r * .05, fill=mix(FACE, (255, 255, 255), wet))
    ex_off = (r * .4) if face == 0 else r * .3
    eye_xs = (hx - ex_off, hx + ex_off) if face == 0 else (hx + side * r * .42,)
    ey = cy - r * .08
    # cheeks
    for exx in eye_xs:
        circ(d, c, exx + (side * r * .1 if face else 0), cy + r * .36, r * .19, fill=CHEEK, w=0)
    if thumb > 0:  # a big adult thumbprint smudged into the wet paint of its cheek
        tx_, ty_ = hx + r * .34, cy + r * .28
        for i in range(6):
            arc(d, c, tx_, ty_, r * (.06 + .045 * i), 200 + i * 6, 520 - i * 8, w=1.3 * s, fill=mix(FACE, (150, 120, 118), thumb))
    # painted brows: high, thin, surprised
    for exx in eye_xs:
        arc(d, c, exx, ey - r * .2 - r * .25 * eyes_open, r * .26, 205, 335, w=2.6 * s, fill=PAINT)
    # eyes: painted on the closed lids (doll eyes glancing sideways); real eyes open underneath
    for exx in eye_xs:
        er = r * .2
        if eyes_open > 0:
            # the real eye under the lid
            oy = ey + r * .06
            ell(d, c, exx, oy, er * 1.05, er * .62 * eyes_open + .5, fill=(236, 228, 220), w=2.5 * s)
            if eyes_open > .25:
                circ(d, c, exx + look * er * .2, oy, er * .42 * min(1.0, eyes_open * 1.3), fill=(110, 116, 104), w=1.6 * s)
                circ(d, c, exx + look * er * .2, oy, er * .2, fill=PAINT, w=0)
                circ(d, c, exx + look * er * .2 - er * .15, oy - er * .15, max(1.0, er * .09), fill=(255, 255, 255), w=0)
            for k in (-1, 1):  # red-rimmed lids
                arc(d, c, exx, oy, er * 1.05, 200 if k < 0 else 20, 340 if k < 0 else 160, w=1.6 * s, fill=(190, 120, 120))
        # the painted eye rides up on the lid as it opens
        py = ey - r * .3 * eyes_open
        sq = 1 - .55 * eyes_open
        if doll:
            ell(d, c, exx, py, er * .78, er * 1.02 * sq, fill=PAINT, w=0)
            circ(d, c, exx + look * er * .3 + er * .22, py - er * .35 * sq, max(1.0, er * .2), fill=(255, 255, 255), w=0)
        else:  # a ventriloquist-doll eye: white almond, black iris stuck in a sideways glance
            ell(d, c, exx, py, er * 1.08, er * .78 * sq, fill=(250, 248, 240), w=2.2 * s)
            ell(d, c, exx + look * er * .5, py + er * .04, er * .44, er * .62 * sq, fill=PAINT, w=0)
            circ(d, c, exx + look * er * .5 - er * .14, py - er * .2 * sq, max(1.0, er * .12), fill=(255, 255, 255), w=0)
        for k in range(4 if not doll else 3):  # painted lashes
            a = math.radians(-135 + k * (30 if doll else 30))
            line(d, c, [(exx + math.cos(a) * er * .9, py + math.sin(a) * er * .8 * sq),
                        (exx + math.cos(a) * er * 1.4, py + math.sin(a) * er * 1.45 * sq)], w=(1.6 if doll else 2.2) * s, fill=PAINT)
    # nose: a red painted dot
    nx = hx + (side * r * .86 if face else 0)
    circ(d, c, nx, cy + r * .15, r * .08, fill=LIP, w=1.4 * s)
    # mouth: a thin painted smile; grin opens a real mouth along it
    wide = .62 if doll else .86
    if face == 0:
        mx0, mx1 = hx - r * wide, hx + r * wide
    else:
        mx0, mx1 = (hx + side * r * .15, hx + side * r * .9) if side > 0 else (hx + side * r * .9, hx + side * r * .15)
    my = cy + r * .42
    n = 14
    lift = .06 if doll else .2
    upper = [(mx0 + (mx1 - mx0) * i / (n - 1), my + math.sin(math.pi * i / (n - 1)) * r * .16 - r * lift * (1 - math.sin(math.pi * i / (n - 1))) ** 2)
             for i in range(n)]
    if grin > .02:
        open_ = ry * .42 * grin
        lower = [(x_, y_ + math.sin(math.pi * i / (n - 1)) * open_ + open_ * .12) for i, (x_, y_) in enumerate(upper)]
        poly(d, c, upper + lower[::-1], (30, 12, 16), w=2.5 * s)
        # small square human teeth, top and bottom
        for row, pts, dirn in ((0, upper, 1), (1, lower, -1)):
            for i in range(2, n - 2):
                x_, y_ = pts[i]
                tw = (mx1 - mx0) / (n - 1) * .9
                th = r * .1 * min(1.0, grin * 2)
                poly(d, c, [(x_ - tw / 2, y_), (x_ + tw / 2, y_), (x_ + tw / 2, y_ + dirn * th), (x_ - tw / 2, y_ + dirn * th)], (232, 226, 206), w=1.2 * s)
        line(d, c, upper, w=2.6 * s, fill=LIP)
        line(d, c, lower, w=2.2 * s, fill=LIP)
    else:
        line(d, c, upper, w=3 * s, fill=LIP)
        for x_, y_ in (upper[0], upper[-1]):  # painted dimples
            arc(d, c, x_, y_ - r * .05, r * .07, 90, 270 if x_ < hx else 450, w=1.6 * s, fill=LIP)
    if crack > 0:  # the paint cracking (thin grey lines out from the eyes and the mouth corners)
        cc = mix(FACE, (120, 112, 108), min(1.0, crack))
        for i, (ox, oy, a0) in enumerate(((-.4, -.05, 200), (.42, -.02, -20), (-.6, .42, 150), (.62, .42, 30), (0.1, -.55, -80))):
            if face and ox * side < -.1:
                continue
            x_, y_ = hx + ox * r, cy + oy * r
            a = math.radians(a0)
            L = r * .35 * crack
            p1 = (x_ + math.cos(a) * L * .5, y_ + math.sin(a) * L * .5)
            p2 = (p1[0] + math.cos(a + .5) * L * .5, p1[1] + math.sin(a + .5) * L * .5)
            line(d, c, [(x_, y_), p1, p2], w=1.3 * s, fill=cc)
    return cy, ry


def _collar(d, c, x, y, s, rad, n=9):
    pts = []
    for i in range(n * 2):
        a = math.pi * i / (n * 2 - 1)
        rr = rad * (1.0 if i % 2 == 0 else .62)
        pts.append((x - math.cos(a) * rad * 1.15, y + math.sin(a) * rr * .55))
    poly(d, c, pts, RED, w=3 * s)
    pts2 = []
    for i in range(n * 2):
        a = math.pi * i / (n * 2 - 1)
        rr = rad * (.78 if i % 2 == 0 else .5)
        pts2.append((x - math.cos(a) * rad * .9, y + math.sin(a) * rr * .5 - 1 * s))
    poly(d, c, pts2, STRIPE_W, w=2 * s)


# ------------------------------------------------------------------ the tall thing
ARMS = {  # hand points (s px) relative to the shoulder: (left of screen, right of screen), for face = 0 / profile
    "down": ((-16, 205), (16, 205)),
    "reach": ((150, 40), (170, 56)),
    "reach_f": ((-84, 26), (66, 92)),        # front view: both hands in front of it, coming for us (gloves drawn bigger)
    "phone": ((-16, 205), (24, -72)),         # front view: copying Nico: an empty hand up in front of its face like a phone
    "knees": ((-30, 150), (30, 150)),        # sitting: hands on its knees
    "edge": ((-74, 168), (74, 168)),         # sitting: hands flat on the edge beside it
    "carry": ((-16, 205), (36, 92)),
    "point": ((-16, 205), (60, -150)),
}


def elfman(d, c, x, y, t=0.0, s=1.0, face=0, walk=0.0, step=0.0, crouch=0.0, sit=0.0, hunch=0.0, arms="down", hl=None, hr=None,
           tilt=0.0, look=1.0, eyes_open=0.0, grin=0.0, crack=0.0, breath=1.0, jingle=0.0, doll=0.0, wet=0.0, flop=1.0, lean=0.0,
           part="all", phase=0.0, doll_cap=0.0, **_):
    f = face
    side = 1 if f >= 0 else -1
    br = math.sin(t * 1.7) * 2.2 * s * breath
    ph = t * 5.2 + phase
    # ---- legs
    hip_y = y - 205 * s if not sit else y
    if crouch > 0 and not sit:
        hip_y += 112 * s * crouch
    sh_y = hip_y - 130 * s + br * .6
    if hunch > 0:
        sh_y += 22 * s * hunch
    hipx = x + (lean * 40 * s)
    shx = hipx + lean * 70 * s
    l1, l2 = 106 * s, 104 * s
    legs = []
    if sit:
        # thighs come towards us over the edge, shins hang down from the knees
        for sx in (-1, 1):
            hp = (hipx + sx * 16 * s, hip_y)
            kn = (hipx + sx * 30 * s, hip_y + 22 * s)
            ft = (hipx + sx * 34 * s, hip_y + 22 * s + 190 * s)
            legs.append((hp, kn, ft, 0.0))
    elif f == 0:
        for sx, pha in ((-1, 0.0), (1, math.pi)):
            hp = (hipx + sx * 16 * s, hip_y)
            lift = max(0.0, math.sin(ph + pha)) * 26 * s * walk
            if sx > 0:
                lift = max(lift, 78 * s * step)
            spread = 26 * s + 62 * s * crouch
            ft = (x + sx * spread, y - lift)
            kn = _ik(hp, ft, l1, l2, -sx if crouch > 0 or lift > 0 else -sx * .3)
            legs.append((hp, kn, ft, lift))
    else:
        for sx, pha in ((-1, 0.0), (1, math.pi)):
            hp = (hipx - side * 4 * s, hip_y)
            sw = math.sin(ph + pha) * 64 * s * walk
            lift = max(0.0, math.cos(ph + pha)) * 26 * s * walk
            fx_ = x + side * sw
            if sx > 0 and step > 0:
                fx_, lift = x + side * 70 * s * step, max(lift, 70 * s * step)
            ft = (fx_ + side * 6 * s * crouch * 6, y - lift)
            kn = _ik(hp, ft, l1, l2, -side)   # knees bend forward
            legs.append((hp, kn, ft, lift))
    if part != "arms":
        order = legs if f >= 0 else legs[::-1]
        for i, (hp, kn, ft, lift) in enumerate(order):
            far = (i == 0 and f != 0)
            cols = (shade(RED, .82), shade(STRIPE_W, .86)) if far else (RED, STRIPE_W)
            _striped(d, c, hp, kn, 17 * s, cols, n=4, ow=4 * s)
            _striped(d, c, kn, (ft[0], ft[1] - 10 * s), 14 * s, cols, n=5, ow=4 * s)
            _shoe(d, c, ft[0], ft[1], s, f if f else (-1 if ft[0] < hipx else 1), sit=sit, far=far, t=t)
    # ---- body
    if part != "arms":
        if f == 0:
            body = [(shx - 40 * s, sh_y), (shx + 40 * s, sh_y), (hipx + 30 * s, hip_y - 6 * s), (hipx + 44 * s, hip_y + 30 * s)]
            hem = []
            for i in range(9):
                u = i / 8
                hem.append((hipx + 44 * s - 88 * s * u, hip_y + (30 if i % 2 == 0 else 14) * s))
            poly(d, c, body + hem + [(hipx - 44 * s, hip_y + 30 * s), (hipx - 30 * s, hip_y - 6 * s)], FELT, w=3 * s)
            line(d, c, [(shx, sh_y + 10 * s), (hipx, hip_y - 20 * s)], w=2 * s, fill=FELT_D)
            for i in range(3):  # gold buttons
                circ(d, c, shx + (hipx - shx) * (i + 1) / 5, sh_y + (hip_y - sh_y) * (i + 1) / 5, 4 * s, fill=GOLD, w=1.6 * s)
            rect(d, c, hipx - 32 * s, hip_y - 14 * s, hipx + 32 * s, hip_y, fill=(26, 24, 26), w=2 * s)
            rect(d, c, hipx - 9 * s, hip_y - 16 * s, hipx + 9 * s, hip_y + 2 * s, fill=None, outline=GOLD, w=3 * s)
        else:
            bk = -side
            body = [(shx + bk * 26 * s, sh_y), (shx - bk * 22 * s, sh_y + 4 * s), (hipx - bk * 26 * s, hip_y - 4 * s), (hipx - bk * 34 * s, hip_y + 30 * s),
                    (hipx - bk * 18 * s, hip_y + 16 * s), (hipx, hip_y + 30 * s), (hipx + bk * 18 * s, hip_y + 14 * s), (hipx + bk * 32 * s, hip_y + 28 * s),
                    (hipx + bk * 26 * s, hip_y - 4 * s)]
            poly(d, c, body, FELT, w=3 * s)
            rect(d, c, hipx - 27 * s, hip_y - 14 * s, hipx + 27 * s, hip_y, fill=(26, 24, 26), w=2 * s)
            rect(d, c, hipx - side * 4 * s + side * 10 * s, hip_y - 16 * s, hipx + side * 22 * s, hip_y + 2 * s, fill=None, outline=GOLD, w=3 * s)
    # ---- head (before the arms: hands come in front of the face)
    neck_top = sh_y - 40 * s
    hrad = 42 * s
    hx = shx + (side * 10 * s if f else 0)
    hy = neck_top - hrad * .82
    if hunch > 0:  # the head pushed down and forward under a low ceiling
        hy += 70 * s * hunch
        hx += (side * 26 * s if f else 0) * hunch
    if part != "arms":
        limb(d, c, (shx, sh_y + 4 * s), (hx, hy + hrad * .5), 15 * s, FACE)
        _collar(d, c, shx, sh_y - 4 * s, s, 40 * s)

        def head(dd):
            _hat(dd, c, hx, hy, hrad, s, f, t, jingle, flop=flop)
            _face(dd, c, hx, hy, hrad, s, face=f, look=look, eyes_open=eyes_open, grin=grin, crack=crack, wet=wet, t=t)
        def draw_head():
            if abs(tilt) > .5:
                rotated(d, c, hx, hy + hrad, tilt, head)
            else:
                head(d)
        if hunch < .3:
            draw_head()
    # ---- arms (thin, long; white gloves)
    if part in ("all", "arms"):
        base = ARMS.get(arms, ARMS["down"]) if not (f and arms in ("reach",)) else ARMS["reach"]
        if f and arms == "reach":
            hands_rel = [(side * 150, 40), (side * 172, 56)]
        else:
            hands_rel = list(base)
        if hl is not None:
            hands_rel[0] = tuple(hl)
        if hr is not None:
            hands_rel[1] = tuple(hr)
        sws = math.sin(ph) * 30 * walk
        shoulders = [(shx - 40 * s, sh_y + 10 * s), (shx + 40 * s, sh_y + 10 * s)] if f == 0 else \
            [(shx - side * 8 * s, sh_y + 10 * s), (shx + side * 6 * s, sh_y + 12 * s)]
        a1, a2 = 112 * s, 108 * s
        for i, (shp, rel) in enumerate(zip(shoulders, hands_rel)):
            rx_, ry_ = rel
            if walk and arms == "down":
                rx_ += (sws if i else -sws) * (side if f else 0)
            hand = (shp[0] + rx_ * s, shp[1] + ry_ * s)
            bend = (1 if i == 0 else -1) if f == 0 else -side
            if arms == "phone" and i == 1:
                bend = 1
            if arms == "reach_f":  # arms pointing at the lens look short (foreshortened)
                dd_ = math.dist(shp, hand)
                el = _ik(shp, hand, dd_ * .56, dd_ * .56, bend)
            elif arms == "phone" and i == 1:  # elbow down at its side, forearm up: the hand held up in front of its face
                el = (shp[0] + 74 * s, shp[1] + 26 * s)
            else:
                el = _ik(shp, hand, a1, a2, bend)
            far = f != 0 and i == 0
            col = shade(FELT, .8) if far else FELT
            limb(d, c, shp, el, 15 * s, col)
            limb(d, c, el, hand, 13 * s, col)
            circ(d, c, el[0], el[1], 8 * s, fill=col, w=0)
            ang = math.degrees(math.atan2(hand[1] - el[1], hand[0] - el[0]))
            # white fur cuff
            cx_, cy_ = el[0] + (hand[0] - el[0]) * .86, el[1] + (hand[1] - el[1]) * .86
            circ(d, c, cx_, cy_, 10 * s, fill=STRIPE_W, w=2.4 * s)
            if doll and i == 1:
                doll_fn(d, c, hand[0] + 8 * s, hand[1] + 42 * s, t, s * 1.0, pose="stand", arms="down", held=1, cap=doll_cap)
                _glove(d, c, hand[0], hand[1], s, ang=ang + 40, curl=1.0, spread=.8)
            elif arms == "phone" and i == 1:
                _glove(d, c, hand[0], hand[1], s, ang=math.degrees(math.atan2(hand[1] - el[1], hand[0] - el[0])), curl=.55, spread=.7, thumb=-1)
            elif arms == "reach_f":  # hands coming at the lens: bigger, palms to us, fingers up and spread
                _glove(d, c, hand[0], hand[1] - 4 * s, s * 1.35, ang=-90 + (-24 if i == 0 else 24), curl=.15, spread=1.3,
                       thumb=1 if i == 0 else -1)
            else:
                _glove(d, c, hand[0], hand[1], s, ang=ang, curl=.25 if arms != "edge" else .6)
    if part != "arms" and hunch >= .3:  # hunched: the head is pushed forward, in front of its own shoulders and arms
        draw_head()
    return dict(head=(hx, hy), hr=48 * s)


def _shoe(d, c, x, y, s, f, sit=0.0, far=False, t=0.0, bell=True):
    col = shade(FELT, .8) if far else FELT
    if sit or f == 0:
        poly(d, c, [(x - 13 * s, y - 16 * s), (x + 13 * s, y - 16 * s), (x + 15 * s, y), (x - 15 * s, y)], col, w=3 * s)
        if not bell:
            return
        circ(d, c, x, y - 18 * s, 4.5 * s, fill=GOLD, w=1.6 * s)   # the little bell sewn onto the toe
        return
    sd = 1 if f > 0 else -1
    pts = [(x - sd * 16 * s, y - 16 * s), (x + sd * 14 * s, y - 14 * s), (x + sd * 34 * s, y - 6 * s), (x + sd * 46 * s, y - 20 * s),
           (x + sd * 44 * s, y - 4 * s), (x + sd * 36 * s, y), (x - sd * 18 * s, y)]
    poly(d, c, pts, col, w=3 * s)
    circ(d, c, x + sd * 44 * s, y - 17 * s, 4.5 * s, fill=GOLD, w=1.6 * s)


def elfhead(d, c, x, y, t=0.0, s=1.0, face=0, look=1.0, eyes_open=0.0, grin=0.0, crack=0.0, tilt=0.0, jingle=0.0, wet=0.0, flop=1.0, collar=1, **_):
    r = 48 * s

    def head(dd):
        if collar:
            # its body goes on down out of the picture (the head is never a floating head)
            yb = y + r * 1.62
            poly(dd, c, [(x - 40 * s, yb), (x + 40 * s, yb), (x + 52 * s, yb + 420 * s), (x - 52 * s, yb + 420 * s)], FELT, w=3 * s)
            for i in range(3):
                circ(dd, c, x, yb + (40 + 46 * i) * s, 4 * s, fill=GOLD, w=1.6 * s)
            limb(dd, c, (x, y + r * 1.6), (x, y + r * .5), 15 * s, FACE)
            _collar(dd, c, x, y + r * 1.62, s, 40 * s)
        _hat(dd, c, x, y, r, s, face, t, jingle, flop=flop)
        _face(dd, c, x, y, r, s, face=face, look=look, eyes_open=eyes_open, grin=grin, crack=crack, wet=wet, t=t)
    if abs(tilt) > .5:
        rotated(d, c, x, y + r, tilt, head)
    else:
        head(d)


# ------------------------------------------------------------------ the little elf
def doll_fn(d, c, x, y, t=0.0, s=1.0, pose="sit", cap=0.0, wet=0.0, thumb=0.0, look=1.0, tilt=0.0, arms="down", face=0, held=0, **_):
    """The doll is drawn at the same 200 px / m: 0.34 m tall standing. Long floppy felt limbs, a big round painted head."""
    k = s
    hr = 15 * k
    if pose == "stand":
        hip = (x, y - 26 * k)
        sh = (x, y - 46 * k)
    elif pose == "lie":  # seen from straight above: spread out like a snow angel
        hip = (x, y)
        sh = (x, y - 22 * k)
    else:  # sitting on an edge at y
        hip = (x, y - 2 * k)
        sh = (x, y - 22 * k)
    hx, hy = sh[0], sh[1] + 1 * k - hr
    # legs
    if pose == "sit":
        for sx in (-1, 1):
            kn = (hip[0] + sx * 6 * k, hip[1] + 4 * k)
            ft = (hip[0] + sx * 8 * k, hip[1] + 30 * k)
            _striped(d, c, (hip[0] + sx * 4 * k, hip[1]), kn, 5.5 * k, n=2, ow=2.5 * k)
            _striped(d, c, kn, ft, 5 * k, n=4, ow=2.5 * k)
            _shoe(d, c, ft[0], ft[1] + 4 * k, k * .32, 0, bell=False)
    elif pose == "lie":
        for sx in (-1, 1):
            ft = (hip[0] + sx * 20 * k, hip[1] + 26 * k)
            _striped(d, c, (hip[0] + sx * 4 * k, hip[1]), ft, 5.5 * k, n=5, ow=2.5 * k)
            _shoe(d, c, ft[0], ft[1] + 4 * k, k * .32, 0, bell=False)
    else:
        for sx in (-1, 1):
            ft = (x + sx * 6 * k, y)
            _striped(d, c, (hip[0] + sx * 4 * k, hip[1]), (ft[0], ft[1] - 3 * k), 5.5 * k, n=5, ow=2.5 * k)
            _shoe(d, c, ft[0], ft[1], k * .32, 0, bell=False)
    # body
    poly(d, c, [(sh[0] - 10 * k, sh[1]), (sh[0] + 10 * k, sh[1]), (hip[0] + 12 * k, hip[1] + 4 * k), (hip[0] + 6 * k, hip[1] + 1 * k),
                (hip[0], hip[1] + 4 * k), (hip[0] - 6 * k, hip[1] + 1 * k), (hip[0] - 12 * k, hip[1] + 4 * k)], FELT, w=2.4 * k)
    line(d, c, [(hip[0] - 9 * k, hip[1] - 3 * k), (hip[0] + 9 * k, hip[1] - 3 * k)], w=2.6 * k, fill=(26, 24, 26))
    # arms
    if not held:
        for sx in (-1, 1):
            a0 = (sh[0] + sx * 9 * k, sh[1] + 2 * k)
            if pose == "lie":
                hnd = (a0[0] + sx * 24 * k, a0[1] - 14 * k)
            elif arms == "up":
                hnd = (a0[0] + sx * 12 * k, a0[1] - 18 * k)
            elif arms == "edge":
                hnd = (a0[0] + sx * 12 * k, hip[1] - 1 * k)
            else:
                hnd = (a0[0] + sx * 5 * k, a0[1] + 20 * k)
            limb(d, c, a0, hnd, 4.5 * k, FELT)
            circ(d, c, hnd[0], hnd[1], 3.6 * k, fill=GLOVE, w=1.6 * k)
    _collar(d, c, sh[0], sh[1] - 1 * k, k * .35, 11 * k, n=6)

    def head(dd):
        _hat(dd, c, hx, hy, hr, k * .35, face, t, 0.0, cap=cap)
        _face(dd, c, hx, hy, hr, k * .35, face=face, look=look, wet=wet, thumb=thumb, t=t, doll=True)
        if cap > 0.5:
            _mini_cap(dd, c, hx, hy, hr, face)
    if abs(tilt) > .5:
        rotated(d, c, hx, hy + hr, tilt, head)
    else:
        head(d)


# ------------------------------------------------------------------ Pepper
def ecat(d, c, x, y, t=0.0, s=1.0, mode="sit", face=1, look=0.0, **_):
    f = 1 if face >= 0 else -1
    k = s
    eye = (196, 210, 80)
    tail_w = math.sin(t * 3.0) * 6 * k
    if mode == "hiss":
        # arched back, legs stiff, tail straight up and puffed
        legs = [(x - f * 26 * k, y), (x - f * 12 * k, y), (x + f * 14 * k, y), (x + f * 26 * k, y)]
        for i, (lx, ly) in enumerate(legs):
            limb(d, c, (lx, ly - 34 * k), (lx, ly - 2 * k), 6 * k, CAT if i % 2 else shade(CAT, .8))
        poly(d, c, [(x - f * 34 * k, y - 30 * k), (x - f * 20 * k, y - 52 * k), (x, y - 60 * k), (x + f * 22 * k, y - 50 * k), (x + f * 30 * k, y - 30 * k),
                    (x, y - 28 * k)], CAT, w=2.4 * k)
        pts = [(x - f * 32 * k, y - 40 * k), (x - f * 44 * k + tail_w, y - 66 * k), (x - f * 40 * k + tail_w, y - 92 * k)]
        line(d, c, pts, w=13 * k, fill=OUT)
        line(d, c, pts, w=9 * k, fill=CAT)
        hx, hy = x + f * 36 * k, y - 38 * k
    else:
        poly(d, c, [(x - f * 18 * k, y), (x - f * 20 * k, y - 26 * k), (x - f * 8 * k, y - 46 * k), (x + f * 10 * k, y - 44 * k), (x + f * 16 * k, y - 20 * k),
                    (x + f * 14 * k, y)], CAT, w=2.4 * k)
        pts = [(x - f * 16 * k, y - 4 * k), (x - f * 34 * k, y - 2 * k + tail_w * .3), (x - f * 30 * k, y + 4 * k)]
        line(d, c, pts, w=8 * k, fill=OUT)
        line(d, c, pts, w=5 * k, fill=CAT)
        hx, hy = x + f * 4 * k, y - 54 * k
    for sx in (-1, 1):
        poly(d, c, [(hx + sx * 13 * k, hy - 6 * k), (hx + sx * 15 * k - (f * 6 * k if mode == "hiss" else 0), hy - 26 * k), (hx + sx * 3 * k, hy - 13 * k)], CAT, w=2.2 * k)
    circ(d, c, hx, hy, 15 * k, fill=CAT, w=2.4 * k)
    for sx in (-1, 1):
        ex = hx + sx * 6 * k + look * 3 * k
        ell(d, c, ex, hy - 1 * k, 4 * k, 3.6 * k, fill=eye, w=0)
        ell(d, c, ex, hy - 1 * k, 1 * k, 3 * k, fill=OUT, w=0)
    if mode == "hiss":
        ell(d, c, hx + f * 4 * k, hy + 8 * k, 5 * k, 4 * k, fill=(150, 50, 60), w=1.4 * k)
        for sx in (-1, 1):
            line(d, c, [(hx + sx * 8 * k, hy + 5 * k), (hx + sx * 22 * k, hy + 2 * k)], w=1 * k, fill=(200, 200, 200))


# ------------------------------------------------------------------ Lily on the beach (inside the phone)
def lily(d, c, x, y, t=0.0, s=1.0, wave=1.0, **_):
    """Lily (7) from the chest up, sunglasses pushed up on her hair, holding the family's elf up to the camera.
    (x, y) = her chin."""
    hair = (150, 96, 50)
    top = (90, 186, 200)
    # shoulders + swimsuit top
    # shoulders and arms in skin, a swimsuit top with straps (her body fills the bottom of the screen)
    poly(d, c, [(x - 130 * s, y + 420 * s), (x - 118 * s, y + 70 * s), (x - 80 * s, y + 22 * s), (x + 80 * s, y + 22 * s), (x + 118 * s, y + 70 * s),
                (x + 130 * s, y + 420 * s)], SKIN, w=3 * s)
    poly(d, c, [(x - 84 * s, y + 420 * s), (x - 80 * s, y + 120 * s), (x + 80 * s, y + 120 * s), (x + 84 * s, y + 420 * s)], top, w=3 * s)
    for sx in (-1, 1):
        line(d, c, [(x + sx * 60 * s, y + 122 * s), (x + sx * 52 * s, y + 26 * s)], w=7 * s, fill=OUT)
        line(d, c, [(x + sx * 60 * s, y + 122 * s), (x + sx * 52 * s, y + 26 * s)], w=4 * s, fill=top)
    limb(d, c, (x, y + 10 * s), (x, y + 30 * s), 26 * s, SKIN)
    # hair behind: two long locks either side of her face
    for sx in (-1, 1):
        poly(d, c, [(x + sx * 40 * s, y - 100 * s), (x + sx * 70 * s, y - 70 * s), (x + sx * 84 * s, y + 50 * s), (x + sx * 52 * s, y + 60 * s),
                    (x + sx * 40 * s, y - 20 * s)], hair, w=3 * s)
    hx, hy = x, y - 50 * s
    ell(d, c, hx, hy, 58 * s, 54 * s, fill=SKIN, w=3.5 * s)
    poly(d, c, [(hx - 60 * s, hy - 6 * s), (hx - 50 * s, hy - 46 * s), (hx, hy - 60 * s), (hx + 50 * s, hy - 46 * s), (hx + 60 * s, hy - 6 * s),
                (hx + 30 * s, hy - 30 * s), (hx - 10 * s, hy - 24 * s)], hair, w=2.5 * s)
    # sunglasses on her head
    for sx in (-1, 1):
        ell(d, c, hx + sx * 22 * s, hy - 48 * s, 18 * s, 11 * s, fill=(40, 40, 50), w=2.5 * s)
    for sx in (-1, 1):
        ell(d, c, hx + sx * 20 * s, hy + 4 * s, 7 * s, 9 * s, fill=OUT, w=0)
        circ(d, c, hx + sx * 20 * s + 2 * s, hy + 1 * s, 2.4 * s, fill=(255, 255, 255), w=0)
        circ(d, c, hx + sx * 34 * s, hy + 22 * s, 8 * s, fill=(250, 190, 190), w=0)
    arc(d, c, hx, hy + 18 * s, 20 * s, 20, 160, w=3.5 * s)
    # her arm raising the elf up beside her face
    ex_, ey_ = x + 118 * s, y - 10 * s + math.sin(t * 6) * 4 * s * wave
    doll_fn(d, c, ex_, ey_ + 30 * s, t, s * 2.2, pose="stand", arms="up")
    gy = ey_ + 30 * s - 50 * s * 2.2 * .5
    elb = (x + 150 * s, y + 150 * s)   # her arm: from the shoulder down to the elbow, then up to the elf
    limb(d, c, (x + 104 * s, y + 60 * s), elb, 24 * s, SKIN)
    limb(d, c, elb, (ex_ + 4 * s, gy + 14 * s), 22 * s, SKIN)
    circ(d, c, elb[0], elb[1], 12 * s, fill=SKIN, w=0)
    ell(d, c, ex_ + 2 * s, gy, 17 * s, 14 * s, fill=SKIN, w=3 * s)   # her fist round its waist
    for j in range(3):
        line(d, c, [(ex_ - 12 * s, gy - 8 * s + j * 7 * s), (ex_ + 8 * s, gy - 8 * s + j * 7 * s)], w=1.6 * s, fill=(200, 196, 196))


# ------------------------------------------------------------------ hands on the lens
def egrab(d, c, x=360, y=640, t=0.0, k=1.0, **_):
    """Its gloved hands come in from both sides of the picture and grip the camera's edges."""
    if k <= 0:
        return
    from .chars_house import _grip_hand
    for sx in (-1, 1):
        e = min(1.0, k * 1.15 - (.12 if sx > 0 else 0))
        if e <= 0:
            continue
        hx = 360 + sx * (640 - 240 * e)
        hy = 1080 - 70 * e
        sh = (360 + sx * 780, 560)
        limb(d, c, sh, (hx + sx * 30, hy - 10), 104, FELT)
        circ(d, c, hx + sx * 40, hy - 6, 44, fill=STRIPE_W, w=4)
        _grip_hand(d, c, hx, hy, 4.4, sx, GLOVE, g=min(1.0, k * 1.4))


def _doll_actor(d, c, x, y, t=0.0, **kw):
    doll_fn(d, c, x, y, t, **kw)


ACTORS = {"doll": _doll_actor, "elfman": elfman, "elfhead": elfhead, "ecat": ecat, "lily": lily, "egrab": egrab}
