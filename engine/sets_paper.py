"""Nico's house in 'Door 24' (ep020): the hall with the stairs, his bedroom with the desk, and the paper advent calendar.

Set `phall` (metres, y up): x -1.7..1.7, z 0..6.2, ceiling 2.7. Front door in the wall z = 0 (x -1.15..-0.2). The stairs go up along
  the right wall (x 0.55..1.7) away from the front door: 13 steps from z = 1.7, STEP(i) = (y, z). Dark kitchen doorway in the back wall.
  slot 0..1 the flap of the mail slot swings in;  drift 0..1 snow blowing in through it;  lamp 0..1
Set `pbed`: x -2.2..2.2, z 0..4.6, ceiling 2.6. Desk + calendar against the back wall (left), window in the back wall, bed along the
  right wall (x 0.9..2.2, z 2.1..4.5), bedroom door in the left wall (z 1.0..1.9), closet in the front wall z = 0.
  lamp 0..1 desk lamp, night 1 = only moon, fairy lights and the light under the door, dawn 0..1 morning sun, bolt 0..1,
  cal = {"open": {"20": 0..1}, "tape": {"23": 1}} the calendar on the desk, gone = the bed is empty / unmade, under 0..1 a flat shadow in the
  light under the door
Both: camera ex ey ez / tx ty tz (or pitch, yaw) / F;  pman = {...} the paper man standing (chars_paper.sheet), slide = {...} the paper man
  sliding over the floor (chars_paper.flat).
Set `calendar`: the calendar face on, 640 x 1120 at (40, 80); the shot's cam zooms and pans over it. open = {"21": 0..1},
  tape = {"23": 0..1 (on), ...}, tear = {"23": 0..1}, you_turn / you_eyes / reach = the picture behind door 24. DOOR(n) = centre of door n.
Set `youpic`: what is behind door 24.
"""
import math
from PIL import Image, ImageDraw, ImageEnhance, ImageOps, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props
from . import chars_paper as cp

WALL = (164, 140, 120)
WAIN = (214, 204, 186)
FLOOR = (128, 88, 60)
CEILC = (206, 200, 190)
WOOD = (112, 72, 48)
DOORC = (150, 44, 46)
TRIM = (226, 220, 206)

HX0, HX1, HZ1, HCEIL = -1.7, 1.7, 6.2, 2.7
SX = .55
NST = 13


def STEP(i):
    """Top of step i (0..12) and the z of its middle."""
    return .208 * (i + 1), 1.7 + .27 * i + .135


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def _cam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", .4))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 4.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def _corners(P, d, c, x0, x1, y1, z0, z1, col=(58, 46, 42)):
    for a, b in (((x0, 0, z0), (x0, 0, z1)), ((x1, 0, z0), (x1, 0, z1)), ((x0, 0, z1), (x1, 0, z1)), ((x0, y1, z1), (x1, y1, z1)),
                 ((x0, y1, z0), (x0, y1, z1)), ((x1, y1, z0), (x1, y1, z1)), ((x0, 0, z1), (x0, y1, z1)), ((x1, 0, z1), (x1, y1, z1)),
                 ((x0, 0, z0), (x1, 0, z0)), ((x0, y1, z0), (x1, y1, z0)), ((x0, 0, z0), (x0, y1, z0)), ((x1, 0, z0), (x1, y1, z0))):
        P.seg(d, c, a, b, w=1.6, fill=col)


def _shadow(P, d, c, x, y, z, r=.34, a=.35):
    dep = P.depth(x, y, z)
    if dep > .5 and abs(P.f[1]) < .95:
        glow(d, c, [P.p(x + math.cos(q) * r, y + .004, z + math.sin(q) * r * .65) for q in [i * math.pi / 8 for i in range(16)]],
             col=(16, 10, 14), alpha=a, blur=P.F * .03 / dep)


def _bulb(P, d, c, x, y, z, col, k=1.0, r=.028):
    dep = P.depth(x, y, z)
    if dep < .25:
        return
    sx, sy = P.p(x, y, z)
    q = max(1.4, P.F * r / dep)
    if k > .05:
        glow(d, c, circle=(sx, sy, q * 3.2), col=col, alpha=.3 * k, blur=q * 1.6)
    circ(d, c, sx, sy, q, fill=mix(shade(col, .45), mix(col, (255, 255, 255), .25), k), w=max(.8, q * .25))


FAIRY = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))


# ------------------------------------------------------------------ the hall
def hall_light(kw):
    k = kw.get("lamp", 1.0)
    L = [(-1.35, 1.35, 3.0, .7 * k, (1.12, .86, .56), 1.7), (0, 2.5, 1.2, .3 * k, (1.1, .9, .65), 1.6),
         (1.1, 4.2, 5.6, .35 * k, (1.0, .82, .6), 1.8), (-.7, 1.2, .1, .22, (.6, .75, 1.1), 1.2)]
    return Lamps((.24 + .1 * k, .23 + .09 * k, .32 + .06 * k), L)


def _hshell(P, d, c, L, kw):
    def fl(u, v):
        return shade(FLOOR, .9 + .16 * _h(int((u + 9) / .17)) )

    def wl(u, v):
        if v < .1:
            return WAIN
        if v < .95:
            return shade(WAIN, .93 if int((u + 20) / .38) % 2 else 1.0)
        return shade(WALL, .96 + .06 * ((int((u + 20) / .19)) % 2))
    _grid(P, d, c, L, FLOOR, "y", 0, HX0, HX1, 0, HZ1, 20, 22, pat=fl)
    # upstairs, seen through the stairwell: a dim landing
    for pts, k in (([(SX, HCEIL, HZ1), (HX1, HCEIL, HZ1), (HX1, 5.2, HZ1), (SX, 5.2, HZ1)], .8),
                   ([(SX, HCEIL, 2.7), (SX, HCEIL, HZ1), (SX, 5.2, HZ1), (SX, 5.2, 2.7)], .66),
                   ([(HX1, HCEIL, 2.7), (HX1, HCEIL, HZ1), (HX1, 5.2, HZ1), (HX1, 5.2, 2.7)], .72),
                   ([(SX, HCEIL, 2.7), (HX1, HCEIL, 2.7), (HX1, 5.2, 2.7), (SX, 5.2, 2.7)], .62 if P.pos[2] > 2.7 else 0),
                   ([(SX, 5.2, 2.7), (HX1, 5.2, 2.7), (HX1, 5.2, HZ1), (SX, 5.2, HZ1)], .6)):
        if k:
            _q(P, d, c, L, pts, shade(WALL, k), w=1.2)
    _grid(P, d, c, L, CEILC, "y", HCEIL, HX0, HX1, 0, HZ1, 20, 22, holes=[(SX, HX1 + .01, 2.7, HZ1 + .01)])
    arch = kw.get("arch")  # ep023: the lit archway to the living room in the left wall
    if arch:
        _arch(P, d, c, L, kw, frame=False)
    _grid(P, d, c, L, WALL, "x", HX0, 0, HZ1, 0, HCEIL, 33, 14, pat=wl, holes=[(ARCHZ[0], ARCHZ[1], 0, ARCHZ[2])] if arch else ())
    _grid(P, d, c, L, WALL, "x", HX1, 0, HZ1, 0, HCEIL, 33, 14, pat=wl)
    if arch:
        _arch(P, d, c, L, kw, frame=True)
    if kw.get("mdoor") is not None:
        _mdoor(P, d, c, L, kw)
    if P.pos[2] < HZ1:
        _grid(P, d, c, L, WALL, "z", HZ1, HX0, HX1, 0, HCEIL, 18, 14, holes=[(-1.25, -.3, 0, 2.1)], pat=wl)
        # the kitchen beyond, dark
        for pts, col in (([(-1.6, 0, HZ1 + 2.2), (.1, 0, HZ1 + 2.2), (.1, 2.5, HZ1 + 2.2), (-1.6, 2.5, HZ1 + 2.2)], (26, 24, 34)),):
            _q(P, d, c, None, [(-1.25, 0, HZ1 + .02), (-.3, 0, HZ1 + .02), (-.3, 2.1, HZ1 + .02), (-1.25, 2.1, HZ1 + .02)], (22, 20, 28), w=0)
        for a, b, g, h in ((-1.35, -1.25, 0, 2.2), (-.3, -.2, 0, 2.2), (-1.25, -.3, 2.1, 2.2)):
            _q(P, d, c, L, [(a, g, HZ1 - .01), (b, g, HZ1 - .01), (b, h, HZ1 - .01), (a, h, HZ1 - .01)], TRIM, w=1.2)
    _grid(P, d, c, L, WALL, "z", 0, HX0, HX1, 0, HCEIL, 18, 14, pat=wl)
    _corners(P, d, c, HX0, HX1, HCEIL, 0, HZ1)
    for xx in (HX0 + .003, HX1 - .003):
        P.seg(d, c, (xx, .95, 0), (xx, .95, HZ1 if xx < 0 else 2.0), w=3, fill=L.tone(TRIM, xx, 1, 3))
    # the runner
    for j in range(10):
        z0, z1 = .7 + j * .52, .7 + (j + 1) * .52
        _q(P, d, c, L, [(-1.15, .006, z0), (-.15, .006, z0), (-.15, .006, z1), (-1.15, .006, z1)], (128, 44, 46), w=0)
        for a, b in ((-1.1, -1.04), (-.26, -.2)):
            _q(P, d, c, L, [(a, .008, z0), (b, .008, z0), (b, .008, z1), (a, .008, z1)], (214, 176, 96), w=0)
    # frames on the left wall
    for z, y, w_, h_, col in ((1.2, 1.55, .42, .5, (84, 112, 120)),) + ((() if arch else ((4.3, 1.55, .5, .62, (120, 96, 72)),))):
        x = HX0 + .015
        _q(P, d, c, L, [(x, y - h_ / 2, z - w_ / 2), (x, y - h_ / 2, z + w_ / 2), (x, y + h_ / 2, z + w_ / 2), (x, y + h_ / 2, z - w_ / 2)], (70, 48, 34), w=1.6)
        _q(P, d, c, L, [(x + .004, y - h_ / 2 + .05, z - w_ / 2 + .05), (x + .004, y - h_ / 2 + .05, z + w_ / 2 - .05), (x + .004, y + h_ / 2 - .05, z + w_ / 2 - .05), (x + .004, y + h_ / 2 - .05, z - w_ / 2 + .05)], col, w=1.2)
        _q(P, d, c, L, [(x + .006, y - h_ / 2 + .05, z - w_ / 2 + .05), (x + .006, y - h_ / 2 + .05, z + w_ / 2 - .05), (x + .006, y - .02, z + w_ / 2 - .05), (x + .006, y - .08, z - w_ / 2 + .05)], shade(col, .6), w=0)


ARCHZ = (3.7, 4.9, 2.15)


def _arch(P, d, c, L, kw, frame=True):
    """ep023: an archway in the left wall into the living room (warm lamp light and the tree's colours beyond)."""
    z0, z1, h = ARCHZ
    x = HX0
    if P.pos[0] > x and not frame:
        warm = (150, 104, 70)
        _q(P, d, c, None, [(x - 2.0, 0, z1 + .3), (x - .01, 0, z1), (x - .01, h, z1), (x - 2.0, h, z1 + .3)], shade(warm, .9), w=0)
        _q(P, d, c, None, [(x - 2.0, 0, z0 - .3), (x - 2.0, 0, z1 + .3), (x - 2.0, 2.6, z1 + .3), (x - 2.0, 2.6, z0 - .3)], warm, w=0)
        _q(P, d, c, None, [(x - 2.0, .002, z0 - .3), (x - .01, .002, z0), (x - .01, .002, z1), (x - 2.0, .002, z1 + .3)], (112, 80, 56), w=0)
        _q(P, d, c, None, [(x - 2.0, 0, z0 - .3), (x - .01, 0, z0), (x - .01, h, z0), (x - 2.0, h, z0 - .3)], shade(warm, .8), w=0)
        q = (x - 1.6, 1.0, z0 + .3)
        if P.depth(*q) > .3:
            sx, sy = P.p(*q)
            glow(d, c, circle=(sx, sy, P.F * .5 / P.depth(*q)), col=(255, 200, 130), alpha=.2, blur=P.F * .2 / P.depth(*q))
        for i, col in enumerate(FAIRY * 2):
            q = (x - 1.7, .5 + i * .2, z1 + .1 - (i % 3) * .12)
            _bulb(P, d, c, *q, col, .8, r=.02)
    if not frame:
        return
    for a, b, g, k in ((z0 - .1, z0, 0, h + .1), (z1, z1 + .1, 0, h + .1), (z0, z1, h, h + .1)):
        _box(P, d, c, L, x, g, a, x + .04, k, b, TRIM, w=1.4)


def _mdoor(P, d, c, L, kw):
    """ep023: Mia's door on the landing (back wall upstairs), with a paper star taped on it. mdoor 0..1 = how far it is open."""
    x0, x1, y0, y1, z = .82, 1.5, STEP(NST - 1)[0], STEP(NST - 1)[0] + 2.0, HZ1 - .01
    _q(P, d, c, L, [(x0 - .07, y0, z), (x1 + .07, y0, z), (x1 + .07, y1 + .07, z), (x0 - .07, y1 + .07, z)], TRIM, w=1.4)
    op = kw.get("mdoor", 0.0)
    _q(P, d, c, None, [(x0, y0, z - .005), (x1, y0, z - .005), (x1, y1, z - .005), (x0, y1, z - .005)], (14, 12, 20), w=1.2)
    a = math.radians(80 * op)
    xe = x0 + (x1 - x0) * math.cos(a)
    ze = z - .006 - (x1 - x0) * math.sin(a)
    _q(P, d, c, L, [(x0, y0, z - .006), (xe, y0, ze), (xe, y1, ze), (x0, y1, z - .006)], (226, 212, 196), w=1.6)
    if op < .2:
        m = ((x0 + x1) / 2, y0 + 1.45, z - .008)
        if P.depth(*m) > .3:
            sx, sy = P.p(*m)
            r = P.F * .11 / P.depth(*m)
            poly(d, c, [(sx + math.cos(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45),
                         sy + math.sin(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45)) for j in range(10)], L.tone((255, 214, 90), *m), w=1.4)
        q = (x1 - .08, y0 + 1.0, z - .02)
        if P.depth(*q) > .3:
            circ(d, c, *P.p(*q), P.F * .03 / P.depth(*q), fill=L.tone((206, 172, 92), *q), w=1.4)


def _fdoor(P, d, c, L, kw, t):
    """The front door from the inside: panels, bolt, chain and the brass mail slot whose flap swings."""
    a, b, h = -1.15, -.2, 2.1
    z = .02
    for x0, x1, y0, y1 in ((a - .11, a, 0, h + .11), (b, b + .11, 0, h + .11), (a, b, h, h + .11)):
        _box(P, d, c, L, x0, y0, 0, x1, y1, .05, TRIM, w=1.4)
    _q(P, d, c, L, [(a, 0, z), (b, 0, z), (b, h, z), (a, h, z)], DOORC, w=1.8)
    xm = (a + b) / 2
    for x0, x1, y0, y1 in ((a + .12, xm - .05, 1.28, 1.92), (xm + .05, b - .12, 1.28, 1.92), (a + .12, xm - .05, .16, .78), (xm + .05, b - .12, .16, .78)):
        _q(P, d, c, L, [(x0, y0, z + .004), (x1, y0, z + .004), (x1, y1, z + .004), (x0, y1, z + .004)], shade(DOORC, .84), w=1.6)
    brass = (214, 176, 92)
    # mail slot: plate, dark opening, flap hinged at its top edge
    x0, x1, y0, y1 = xm - .19, xm + .19, .95, 1.07
    _q(P, d, c, L, [(x0 - .04, y0 - .035, z + .008), (x1 + .04, y0 - .035, z + .008), (x1 + .04, y1 + .035, z + .008), (x0 - .04, y1 + .035, z + .008)], shade(brass, .86), w=1.6)
    _q(P, d, c, None, [(x0, y0, z + .01), (x1, y0, z + .01), (x1, y1, z + .01), (x0, y1, z + .01)], (20, 24, 44), w=1.4)
    s = kw.get("slot", 0.0)
    if s != 0 or True:
        an = math.radians(75 * max(0.0, s))
        fy, fz = y1 - (y1 - y0) * math.cos(an), z + .014 + (y1 - y0) * math.sin(an)
        _q(P, d, c, L, [(x0, y1, z + .014), (x1, y1, z + .014), (x1, fy, fz), (x0, fy, fz)], shade(brass, 1.0 + .15 * s), w=1.8)
        _q(P, d, c, L, [(x0 + .03, y1 - (y1 - fy) * .3, z + .016 + (fz - z - .014) * .3), (x1 - .03, y1 - (y1 - fy) * .3, z + .016 + (fz - z - .014) * .3),
                        (x1 - .03, y1 - (y1 - fy) * .45, z + .016 + (fz - z - .014) * .45), (x0 + .03, y1 - (y1 - fy) * .45, z + .016 + (fz - z - .014) * .45)], shade(brass, .7), w=0)
    # deadbolt (shut), knob, chain (on)
    _box(P, d, c, L, b - .2, 1.18, z, b - .02, 1.26, z + .035, (170, 172, 180), w=1.4)
    _box(P, d, c, L, b - .06, 1.2, z + .02, b + .07, 1.24, z + .05, (206, 208, 214), w=1.2)
    q = (b - .1, 1.0, z + .06)
    dep = P.depth(*q)
    if dep > .2:
        sx, sy = P.p(*q)
        r = P.F * .036 / dep
        circ(d, c, sx, sy, r, fill=L.tone(brass, *q), w=1.8)
        circ(d, c, sx - r * .3, sy - r * .3, r * .3, fill=(255, 240, 190), w=0)
    n = 9
    pts = [(b - .22 + (.26) * i / n, 1.66 - .10 * math.sin(math.pi * i / n) - .02 * i / n, z + .05) for i in range(n + 1)]
    if P.depth(*pts[0]) > .2:
        for q in pts:
            r = P.F * .012 / P.depth(*q)
            ell(d, c, *P.p(*q), r * 1.5, r, fill=None, outline=(24, 22, 24), w=max(1.6, r * .9))
            ell(d, c, *P.p(*q), r * 1.5, r, fill=None, outline=L.tone((230, 226, 214), *q), w=max(1.0, r * .5))
    for xx in (b - .24, b + .03):
        _box(P, d, c, L, xx - .015, 1.6, z, xx + .035, 1.7, z + .05, (190, 190, 196), w=1.2)
    # snow blowing in through the slot, melting on the mat
    dr = kw.get("drift", 0.0)
    if dr > 0:
        for i in range(26):
            u = (t * (.35 + .25 * _h(i, 1)) + _h(i, 2)) % 1.0
            q = (x0 + .03 + _h(i, 3) * (x1 - x0 - .06) + math.sin(u * 5 + i) * .05 * u, y0 + .05 - u * u * .95, z + .03 + u * (.5 + .4 * _h(i, 4)))
            dep = P.depth(*q)
            if dep > .15 and q[1] > 0:
                circ(d, c, *P.p(*q), max(1.4, P.F * .008 / dep) * min(1.0, 6 * u) * min(1.0, (1 - u) * 6), fill=(236, 242, 255), w=0)
    # door mat
    _q(P, d, c, L, [(a + .05, .01, .12), (b - .05, .01, .12), (b - .05, .01, .68), (a + .05, .01, .68)], (92, 80, 62), w=1.4)


def _steps(P, d, c, L, kw):
    # wall under the stairs
    top = [(SX, STEP(i)[0] - .02, 1.7 + .27 * i) for i in range(NST)]
    for i in range(NST):
        y = STEP(i)[0]
        z0, z1 = 1.7 + .27 * i, 1.7 + .27 * (i + 1)
        if P.pos[0] < SX:
            _q(P, d, c, L, [(SX, 0, z0), (SX, 0, z1), (SX, y, z1), (SX, y, z0)], shade(WAIN, .9 if i % 2 else .94), w=0)
    if P.pos[0] < SX:  # the space behind the last step up to the back wall
        _q(P, d, c, L, [(SX, 0, 1.7 + .27 * NST), (SX, 0, HZ1), (SX, HCEIL, HZ1), (SX, HCEIL, 1.7 + .27 * NST)], shade(WAIN, .9), w=0)
    for i in reversed(range(NST)):
        y = STEP(i)[0]
        z0, z1 = 1.7 + .27 * i, 1.7 + .27 * (i + 1)
        if P.pos[1] > y:
            _q(P, d, c, L, [(SX, y, z0 - .03), (HX1, y, z0 - .03), (HX1, y, z1), (SX, y, z1)], shade(WOOD, 1.25), w=1.4)
        if P.pos[1] > y:
            _q(P, d, c, L, [(.82, y + .003, z0 - .03), (1.44, y + .003, z0 - .03), (1.44, y + .003, z1), (.82, y + .003, z1)], (140, 48, 50), w=0)
        _q(P, d, c, L, [(SX, y - .208, z0), (HX1, y - .208, z0), (HX1, y - .035, z0), (SX, y - .035, z0)], shade(WAIN, .98), w=1.2)
        _q(P, d, c, L, [(.82, y - .208, z0 - .004), (1.44, y - .208, z0 - .004), (1.44, y - .035, z0 - .004), (.82, y - .035, z0 - .004)], (116, 38, 42), w=0)
        _q(P, d, c, L, [(SX, y - .035, z0 - .03), (HX1, y - .035, z0 - .03), (HX1, y, z0 - .03), (SX, y, z0 - .03)], shade(WOOD, 1.1), w=1.2)
        if P.pos[0] < SX:
            P.seg(d, c, (SX, y, z0 - .03), (SX, y, z1), w=2, fill=(50, 34, 28))
            P.seg(d, c, (SX, y - .208, z0), (SX, y, z0), w=2, fill=(50, 34, 28))


def _rail(P, d, c, L, kw, t, lights=1.0):
    """Newel post, balusters, the hand rail with a garland and small lights."""
    x = SX + .03
    pts = []
    for i in range(NST):
        y, z = STEP(i)
        if y + .9 > HCEIL and z > 2.7:
            pass
        P.seg(d, c, (x, y, z), (x, y + .84, z), w=max(2.2, P.F * .045 / max(.4, P.depth(x, y + .4, z))) + 2.5, fill=OUT)
        P.seg(d, c, (x, y, z), (x, y + .84, z), w=max(2.2, P.F * .045 / max(.4, P.depth(x, y + .4, z))), fill=L.tone(TRIM, x, y + .4, z))
    a, b = (x, .95, 1.62), (x, STEP(NST - 1)[0] + .86, STEP(NST - 1)[1])
    wd = max(3.0, P.F * .075 / max(.5, P.depth(x, 1.4, 2.4)))
    P.seg(d, c, a, b, w=wd + 3, fill=OUT)
    P.seg(d, c, a, b, w=wd, fill=L.tone(shade(WOOD, 1.1), x, 1.4, 2.6))
    _box(P, d, c, L, x - .065, 0, 1.52, x + .065, 1.08, 1.65, shade(WOOD, 1.05), w=1.8)
    q = (x, 1.15, 1.585)
    if P.depth(*q) > .2:
        circ(d, c, *P.p(*q), P.F * .075 / P.depth(*q), fill=L.tone(shade(WOOD, 1.2), *q), w=1.8)
    # garland
    n = 46
    for i in range(n):
        u = i / (n - 1)
        q = (x - .03, a[1] + (b[1] - a[1]) * u - .05 - .07 * abs(math.sin(u * math.pi * 6)), a[2] + (b[2] - a[2]) * u)
        dep = P.depth(*q)
        if dep < .3:
            continue
        sx, sy = P.p(*q)
        r = P.F * .062 / dep
        g = [(sx + math.cos(j * math.pi / 5 + i) * r * (1.0 if j % 2 else .62), sy + math.sin(j * math.pi / 5 + i) * r * (1.0 if j % 2 else .62)) for j in range(10)]
        poly(d, c, g, L.tone((44, 96, 62) if i % 2 else (36, 80, 54), *q), w=1.2)
    for i in range(2, n, 5):
        u = i / (n - 1)
        _bulb(P, d, c, x - .06, a[1] + (b[1] - a[1]) * u - .07 - .07 * abs(math.sin(u * math.pi * 6)), a[2] + (b[2] - a[2]) * u - .03, FAIRY[(i // 5) % 4], lights, r=.022)


def _console(P, d, c, L, kw):
    """A narrow table with a lamp on the left wall."""
    z0, z1 = 2.55, 3.45
    for zz in (z0 + .05, z1 - .05):
        _box(P, d, c, L, HX0 + .3, 0, zz - .025, HX0 + .35, .76, zz + .025, WOOD, w=1.2)
    _box(P, d, c, L, HX0, .76, z0, HX0 + .38, .81, z1, shade(WOOD, 1.15), w=1.6)
    q = (HX0 + .2, .81, 3.0)
    dep = P.depth(*q)
    if dep > .4:
        sx, sy = P.p(*q)
        k = P.F / dep / 200
        ell(d, c, sx, sy - 14 * k, 15 * k, 17 * k, fill=L.tone((70, 110, 120), *q), w=1.6)
        on = kw.get("lamp", 1.0)
        poly(d, c, [(sx - 22 * k, sy - 72 * k), (sx + 22 * k, sy - 72 * k), (sx + 36 * k, sy - 28 * k), (sx - 36 * k, sy - 28 * k)], mix((130, 110, 84), (255, 226, 160), on), w=1.8)
        if on > .1:
            glow(d, c, circle=(sx, sy - 50 * k, 120 * k), col=(255, 206, 130), alpha=.22 * on, blur=46 * k)


def phall(d, c, t=0.0, _cast=(), **kw):
    P = _cam(kw)
    L = hall_light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(12, 10, 14), w=0)
    _hshell(P, d, c, L, kw)
    _fdoor(P, d, c, L, kw, t)
    items = []

    def on_stairs(x, y, z):
        return x > SX and z > 1.55
    pm = kw.get("pman")
    cast = [(x, y, z, fn) for x, y, z, fn in _cast]
    if pm:
        def pfn():
            if abs(math.cos(math.radians(pm.get("yaw", 0)))) > .2:
                _shadow(P, d, c, pm["x"], pm.get("y", 0.0), pm["z"], r=.3)
            cp.sheet(d, c, P, L, pm)
        cast.append((pm["x"], pm.get("y", 0.0), pm["z"], pfn))
    _steps(P, d, c, L, kw)
    for x, y, z, fn in sorted([q for q in cast if on_stairs(*q[:3])], key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
        if P.pos[2] < z:
            fn()
    _rail(P, d, c, L, kw, t)
    items.append((P.depth(HX0 + .2, .5, 3.0), lambda: _console(P, d, c, L, kw)))
    for x, y, z, fn in cast:
        if not on_stairs(x, y, z):
            def go(x=x, y=y, z=z, fn=fn):
                if fn is not (pfn if pm else None):
                    _shadow(P, d, c, x, y, z)
                fn()
            items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


# ------------------------------------------------------------------ the bedroom
BX0, BX1, BZ1, BCEIL = -2.2, 2.2, 4.6, 2.6
BWALL = (108, 124, 150)
BFLOOR = (134, 96, 68)
BD = (1.0, 1.9, 2.05)          # bedroom door on the wall x = BX0: z0, z1, height
BW = (.0, .8, 1.15, 2.1)       # window on the back wall
CALX, CALY, CALW, CALH = -1.12, .775, .62, 1.085


def bed_light(kw):
    lamp, dawn = kw.get("lamp", 1.0), kw.get("dawn", 0.0)
    f = kw.get("fairy", 1.0)
    L = [(-1.6, 1.25, 4.15, .75 * lamp, (1.14, .9, .6), 1.6), (.4, 1.7, 4.4, .42 + .9 * dawn, mix3((.55, .7, 1.15), (1.15, 1.02, .85), dawn), 1.7 + dawn),
         (-1.0, 2.3, 4.5, .26 * f, (1.1, .8, .7), 1.5), (1.4, 2.3, 4.5, .2 * f, (1.0, .85, .7), 1.4), (BX0, .1, 1.45, .3 * kw.get("crack", 1.0), (1.1, .85, .55), .7)]
    fl = kw.get("flash")
    if fl:
        L.append((fl[0], fl[1], fl[2], fl[3], (1.0, .98, .9), fl[4] if len(fl) > 4 else 1.4))
    a = (.29 + .07 * lamp + .33 * dawn, .32 + .03 * lamp + .32 * dawn, .5 - .08 * lamp + .24 * dawn)
    if kw.get("pman"):  # the light from under the door catches him
        L.append((-1.5, 1.6, 2.3, .34 * (1 - lamp) * (1 - dawn), (1.15, .92, .66), 1.3))
    return Lamps(tuple(q * kw.get("dim", 1.0) for q in a), [(x, y, z, k * kw.get("dim", 1.0), col, r) for x, y, z, k, col, r in L])


def mix3(a, b, k):
    return tuple(x + (y - x) * k for x, y in zip(a, b))


def _cal_img(cal, px=900):
    """The calendar as a picture (for the desk)."""
    op, tp = cal.get("open", {}), cal.get("tape", {})
    key = (repr(sorted(op.items())), repr(sorted(tp.items())), px)
    if key not in _CAL:
        if len(_CAL) > 12:
            _CAL.clear()
        k = px / 1120.0
        im = Image.new("RGB", (int(640 * k), int(1120 * k)), (0, 0, 0))
        cc = Cam(cx=W / 2 + 40, cy=H / 2 + 80, ss=k)
        draw_calendar(ImageDraw.Draw(im), cc, 0.0, {q: float(v) for q, v in op.items()}, tp, {}, small=True)
        _CAL[key] = im
    return _CAL[key]


_CAL = {}


def _bshell(P, d, c, L, kw, t):
    def fl(u, v):
        return shade(BFLOOR, .9 + .16 * _h(int((v + 9) / .19), 4))

    def wl(u, v):
        return TRIM if v < .11 else shade(BWALL, .97 + .05 * (int((u + 20) / .22) % 2))
    x0, x1, y0, y1 = BW
    # outside the window
    dawn = kw.get("dawn", 0.0)
    _q(P, d, c, None, [(x0 - .1, y0 - .1, BZ1 + .06), (x1 + .1, y0 - .1, BZ1 + .06), (x1 + .1, y1 + .1, BZ1 + .06), (x0 - .1, y1 + .1, BZ1 + .06)], mix((34, 46, 84), (222, 226, 232), dawn), w=0)
    if P.f[2] > .1:
        _q(P, d, c, None, [(x0 - .1, y0 - .1, BZ1 + .05), (x1 + .1, y0 - .1, BZ1 + .05), (x1 + .1, y0 + .22, BZ1 + .05), (x0 - .1, y0 + .3, BZ1 + .05)], mix((110, 128, 170), (246, 246, 248), dawn), w=0)
        for i in range(16):
            u = (t * (.1 + .06 * _h(i, 1)) + _h(i, 2)) % 1.0
            q = (x0 + _h(i, 3) * (x1 - x0), y1 - u * (y1 - y0), BZ1 + .04)
            if P.depth(*q) > .2:
                circ(d, c, *P.p(*q), max(1.0, P.F * .008 / P.depth(*q)), fill=(236, 240, 252), w=0)
    _grid(P, d, c, L, BFLOOR, "y", 0, BX0, BX1, 0, BZ1, 18, 24, pat=fl)
    _grid(P, d, c, L, CEILC, "y", BCEIL, BX0, BX1, 0, BZ1, 18, 18)
    _grid(P, d, c, L, BWALL, "z", BZ1, BX0, BX1, 0, BCEIL, 20, 14, holes=[(x0, x1, y0, y1)], pat=wl)
    _grid(P, d, c, L, BWALL, "x", BX0, 0, BZ1, 0, BCEIL, 21, 14, pat=wl)
    _grid(P, d, c, L, BWALL, "x", BX1, 0, BZ1, 0, BCEIL, 21, 14, pat=wl)
    _grid(P, d, c, L, BWALL, "z", 0, BX0, BX1, 0, BCEIL, 20, 14, pat=wl)
    _corners(P, d, c, BX0, BX1, BCEIL, 0, BZ1)
    # window frame + sill
    z = BZ1 - .01
    for a, b, g, h in ((x0 - .08, x1 + .08, y0 - .08, y0), (x0 - .08, x1 + .08, y1, y1 + .08), (x0 - .08, x0, y0, y1), (x1, x1 + .08, y0, y1), ((x0 + x1) / 2 - .015, (x0 + x1) / 2 + .015, y0, y1), (x0, x1, (y0 + y1) / 2 - .015, (y0 + y1) / 2 + .015)):
        _q(P, d, c, L, [(a, g, z), (b, g, z), (b, h, z), (a, h, z)], TRIM, w=1.4)
    # moonlight / morning light on the floor
    if P.depth(.3, 0, 2.6) > .3 and P.depth(.9, 0, 3.6) > .3:
        g = [(x0 - .5, .005, 3.2), (x1 - .5, .005, 3.2), (x1 - 1.1, .005, 1.9), (x0 - 1.1, .005, 1.9)]
        if all(P.depth(*q) > .1 for q in g):
            glow(d, c, [P.p(*q) for q in g], col=mix((150, 176, 255), (255, 240, 206), dawn), alpha=.13 + .25 * dawn, blur=max(8, P.F * .05 / max(.5, P.depth(0, 0, 2.6))))
    # rug
    ring = [(.0 + math.cos(a) * .95, .006, 2.3 + math.sin(a) * .7) for a in [i * math.pi / 14 for i in range(28)]]
    if all(P.depth(*q) > .1 for q in ring):
        P.quad(d, c, ring, L.tone((86, 70, 96), 0, 0, 2.3), w=1.6)
        ring = [(.0 + (x - .0) * .8, .008, 2.3 + (zz - 2.3) * .8) for x, _, zz in ring]
        P.quad(d, c, ring, L.tone((120, 96, 116), 0, 0, 2.3), w=1.2)
    # the closet in the front wall
    for a, b in ((-.3, .45), (.45, 1.2)):
        _q(P, d, c, L, [(a, 0, .012), (b, 0, .012), (b, 2.1, .012), (a, 2.1, .012)], (204, 196, 180), w=1.6)
        for g, h in ((.18, .95), (1.1, 1.95)):
            _q(P, d, c, L, [(a + .12, g, .016), (b - .12, g, .016), (b - .12, h, .016), (a + .12, h, .016)], (184, 176, 160), w=1.3)
        kx = b - .07 if a < 0 else a + .07
        if P.depth(kx, 1.0, .04) > .2:
            circ(d, c, *P.p(kx, 1.0, .04), P.F * .022 / P.depth(kx, 1.0, .04), fill=(200, 172, 90), w=1.2)
    # a poster on the front wall and one over the bed
    for pts, col in (([(-1.75, 1.15, .012), (-.95, 1.15, .012), (-.95, 2.1, .012), (-1.75, 2.1, .012)], (170, 86, 52)),
                     ([(BX1 - .012, 1.3, 2.7), (BX1 - .012, 1.3, 3.5), (BX1 - .012, 2.1, 3.5), (BX1 - .012, 2.1, 2.7)], (62, 104, 112))):
        _q(P, d, c, L, pts, col, w=1.6)
        m = [sum(q[i] for q in pts) / 4 for i in range(3)]
        _q(P, d, c, L, [tuple(m[i] + (q[i] - m[i]) * .62 for i in range(3)) for q in pts], shade(col, 1.35), w=0)
    # fairy lights along the back wall
    n = 15
    f = kw.get("fairy", 1.0)
    prev = None
    for i in range(n * 4 + 1):
        u = i / (n * 4)
        q = (BX0 + .05 + u * (BX1 - BX0 - .1), 2.42 - .1 * abs(math.sin(u * math.pi * 4)), BZ1 - .03)
        if prev and P.depth(*q) > .2 and P.depth(*prev) > .2:
            P.seg(d, c, prev, q, w=1.4, fill=(24, 36, 30))
        prev = q
    for i in range(n):
        u = (i + .5) / n
        _bulb(P, d, c, BX0 + .05 + u * (BX1 - BX0 - .1), 2.39 - .1 * abs(math.sin(u * math.pi * 4)), BZ1 - .05, FAIRY[i % 4], f, r=.026)


def _bdoor(P, d, c, L, kw):
    z0, z1, h = BD
    x = BX0
    for a, b, g, k in ((z0 - .1, z0, 0, h + .1), (z1, z1 + .1, 0, h + .1), (z0, z1, h, h + .1)):
        _box(P, d, c, L, x, g, a, x + .04, k, b, TRIM, w=1.4)
    _q(P, d, c, L, [(x + .015, .025, z0), (x + .015, .025, z1), (x + .015, h, z1), (x + .015, h, z0)], (196, 186, 168), w=1.8)
    zm = (z0 + z1) / 2
    for a, b in ((z0 + .12, zm - .05), (zm + .05, z1 - .12)):
        for g, k in ((.2, .9), (1.12, 1.88)):
            _q(P, d, c, L, [(x + .018, g, a), (x + .018, g, b), (x + .018, k, b), (x + .018, k, a)], (178, 168, 150), w=1.3)
    ck = kw.get("crack", 1.0)  # hall light under the door
    if P.pos[0] > x + .05:
        _q(P, d, c, None, [(x + .02, 0, z0), (x + .02, 0, z1), (x + .02, .028, z1), (x + .02, .028, z0)], mix((14, 10, 10), (255, 214, 140), ck), w=0)
        g = [(x + .03, .004, z0 + .03), (x + .03, .004, z1 - .03), (x + .75, .004, z1 + .12), (x + .75, .004, z0 - .12)]
        if ck > 0 and all(P.depth(*q) > .1 for q in g):
            glow(d, c, [P.p(*q) for q in g], col=(255, 200, 120), alpha=.3 * ck, blur=max(10, P.F * .07 / max(.4, P.depth(x + .4, 0, 1.45))))
    q = (x + .07, 1.0, z1 - .1)
    if P.depth(*q) > .2:
        r = P.F * .034 / P.depth(*q)
        circ(d, c, *P.p(*q), r, fill=L.tone((206, 172, 92), *q), w=1.6)
    bo = kw.get("bolt", 1.0)
    _box(P, d, c, L, x + .02, 1.22, z1 - .24, x + .045, 1.3, z1 - .04, (150, 152, 160), w=1.2)
    _box(P, d, c, L, x + .045, 1.245, z1 - .2 + .1 * bo, x + .065, 1.275, z1 - .04 + .1 * bo, (216, 218, 224), w=1.2)


def _bdesk(P, d, c, L, kw, t):
    x0, x1, z0, z1, y = -1.85, -.2, 3.98, BZ1 - .02, .74
    for xx in (x0 + .05, x1 - .05):
        for zz in (z1 - .05, z0 + .05):
            _box(P, d, c, L, xx - .03, 0, zz - .03, xx + .03, y, zz + .03, WOOD, w=1.4)
    _box(P, d, c, L, x0, y - .12, z0 + .02, x1, y - .02, z1, shade(WOOD, 1.05), w=1.4)
    _box(P, d, c, L, x0, y - .02, z0, x1, y + .03, z1, shade(WOOD, 1.3), w=1.6)
    cal = kw.get("cal", {})
    if cal is not None:  # the calendar leans against the wall
        im = _cal_img(cal)
        x_, y_, w_, h_ = CALX, CALY, CALW / 2, CALH
        zt, zb = BZ1 - .05, BZ1 - .22
        pts = [(x_ - w_, y_ + h_, zt), (x_ + w_, y_ + h_, zt), (x_ + w_, y_, zb), (x_ - w_, y_, zb)]
        _q(P, d, c, L, [(x_ - w_ - .012, y_ + h_ + .012, zt + .01), (x_ + w_ + .012, y_ + h_ + .012, zt + .01), (x_ + w_ + .012, y_ - .004, zb), (x_ - w_ - .012, y_ - .004, zb)], (236, 228, 208), w=2)
        if all(P.depth(*q) > .1 for q in pts):
            m = L.mul(x_, y_ + .5, zb - .1)
            r, g, b = im.split()
            sub = Image.merge("RGB", [ch.point(lambda v, k=k: int(min(255, v * k))) for ch, k in zip((r, g, b), m)])
            cp._paste_quad(d._image, sub.convert("RGBA"), [c.p(*P.p(*q)) for q in pts])
    # lamp
    on = kw.get("lamp", 1.0)
    q = (-1.64, y + .03, 4.22)
    dep = P.depth(*q)
    if dep > .3:
        sx, sy = P.p(*q)
        k = P.F / dep / 200
        ell(d, c, sx, sy - 4 * k, 20 * k, 7 * k, fill=L.tone((60, 60, 70), *q), w=1.6)
        line(d, c, [(sx, sy - 6 * k), (sx, sy - 52 * k)], w=5 * k, fill=(40, 40, 46))
        poly(d, c, [(sx - 17 * k, sy - 88 * k), (sx + 17 * k, sy - 88 * k), (sx + 31 * k, sy - 48 * k), (sx - 31 * k, sy - 48 * k)], mix(L.tone((150, 60, 50), *q), (255, 176, 110), on * .8), w=1.8)
        if on > .1:
            glow(d, c, circle=(sx, sy - 56 * k, 110 * k), col=(255, 210, 140), alpha=.24 * on, blur=42 * k)
    # the brown envelope it came in
    _q(P, d, c, L, [(-.72, y + .034, 4.02), (-.5, y + .034, 4.06), (-.56, y + .034, 4.3), (-.78, y + .034, 4.26)], (186, 146, 98), w=1.4)


def _bbed(P, d, c, L, kw):
    x0, x1, z0, z1 = .95, BX1, 2.15, BZ1 - .02
    _box(P, d, c, L, x0, .12, z0, x1, .34, z1, WOOD, w=1.6)
    for xx in (x0 + .05,):
        for zz in (z0 + .06, z1 - .1):
            _box(P, d, c, L, xx - .04, 0, zz - .04, xx + .04, .12, zz + .04, WOOD, w=1.2)
    _box(P, d, c, L, x0 + .02, .34, z0 + .02, x1, .5, z1 - .08, (226, 226, 230), w=1.6)
    _box(P, d, c, L, x0, 0.1, z1 - .06, x1, 1.0, z1, shade(WOOD, 1.1), w=1.6)
    _box(P, d, c, L, x0 + .15, .5, z1 - .55, x1 - .12, .63, z1 - .12, (240, 240, 244), w=1.6)
    # blanket: thrown back when he is up
    g = kw.get("gone", 1.0)
    ze = z1 - .75 if g < .5 else z0 + 1.15
    _box(P, d, c, L, x0 - .02, .2, z0 - .02, x1, .56, ze, (150, 64, 56), w=1.8)
    if g >= .5:
        _box(P, d, c, L, x0 - .02, .5, ze - .3, x1, .68, ze + .08, (172, 82, 70), w=1.8)
    for i in range(1, 4):
        zz = z0 + (ze - z0) * i / 4
        P.seg(d, c, (x0 - .022, .22, zz), (x0 - .022, .55, zz), w=1.6, fill=L.tone((110, 44, 40), x0, .4, zz))
        if P.pos[1] > .6:
            P.seg(d, c, (x0, .563, zz), (x1, .563, zz), w=1.6, fill=L.tone((120, 48, 44), x0, .5, zz))


def pbed(d, c, t=0.0, _cast=(), **kw):
    P = _cam(kw)
    L = bed_light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 10, 16), w=0)
    _bshell(P, d, c, L, kw, t)
    _bdoor(P, d, c, L, kw)
    sl = kw.get("slide")
    if sl:
        cp.flat(d, c, P, L, sl)
    items = [(P.depth(-1.0, .5, 4.3), lambda: _bdesk(P, d, c, L, kw, t)), (P.depth(1.55, .4, 3.3), lambda: _bbed(P, d, c, L, kw))]
    if kw.get("cap_x") is not None:
        cx_, cz_ = kw["cap_x"], kw["cap_z"]

        def capfn():
            from .chars_aqua import cap_lost
            (sx, sy), k = P.place(cx_, cz_)
            _shadow(P, d, c, cx_, 0, cz_, r=.2, a=.4)
            cap_lost(d, c, sx, sy, 0.0, k, ang=0.0)
        items.append((P.depth(cx_, .1, cz_), capfn))
    pm = kw.get("pman")
    if pm:
        def pfn():
            if abs(math.cos(math.radians(pm.get("yaw", 0)) - math.radians(kw.get("yaw", 0)))) > .25 and pm.get("curl", 0) < .1:
                _shadow(P, d, c, pm["x"], 0, pm["z"], r=.3)
            cp.sheet(d, c, P, L, pm)
        items.append((P.depth(pm["x"], 1.2, pm["z"]), pfn))
        if "split" in pm and pm.get("curl", 0) > 0:
            items.append((.01, lambda: cp.sheet(d, c, P, L, dict(pm, over=1))))
    for x, y, z, fn in _cast:
        def go(x=x, y=y, z=z, fn=fn):
            if not getattr(fn, "_noshadow", False):
                _shadow(P, d, c, x, y, z)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


# ------------------------------------------------------------------ the calendar, face on
DW, DH, GX, GY = 118, 140, 24, 15
X0C, Y0C = 88, 226


def DOOR(n):
    i = n - 1
    return X0C + (i % 4) * (DW + GX) + DW / 2, Y0C + (i // 4) * (DH + GY) + DH / 2


ICONS = ("star", "bell", "tree", "candle", "holly", "house")
DCOL = ((150, 40, 44), (36, 84, 72), (52, 66, 118), (176, 120, 48), (96, 52, 92))


def _icon(d, c, x, y, k, s=1.0):
    gold = (240, 204, 110)
    if k == "star":
        poly(d, c, [(x + math.cos(-math.pi / 2 + j * math.pi / 5) * (17 if j % 2 == 0 else 7) * s, y + math.sin(-math.pi / 2 + j * math.pi / 5) * (17 if j % 2 == 0 else 7) * s) for j in range(10)], gold, w=1.6)
    elif k == "bell":
        poly(d, c, [(x - 5 * s, y - 14 * s), (x + 5 * s, y - 14 * s), (x + 10 * s, y + 4 * s), (x + 16 * s, y + 11 * s), (x - 16 * s, y + 11 * s), (x - 10 * s, y + 4 * s)], gold, w=1.6)
        circ(d, c, x, y + 14 * s, 4 * s, fill=gold, w=1.4)
    elif k == "tree":
        for j in range(3):
            poly(d, c, [(x, y - 18 * s + j * 9 * s), (x + (8 + j * 4) * s, y - 4 * s + j * 9 * s), (x - (8 + j * 4) * s, y - 4 * s + j * 9 * s)], (70, 140, 90), w=1.4)
    elif k == "candle":
        rect(d, c, x - 6 * s, y - 4 * s, x + 6 * s, y + 16 * s, fill=(240, 232, 214), w=1.6)
        ell(d, c, x, y - 11 * s, 4 * s, 7 * s, fill=(255, 190, 80), w=1.2)
    elif k == "holly":
        for sx in (-1, 1):
            ell(d, c, x + sx * 10 * s, y - 3 * s, 10 * s, 6 * s, fill=(70, 140, 90), w=1.4)
        for sx, sy in ((-4, 6), (4, 6), (0, 0)):
            circ(d, c, x + sx * s, y + sy * s, 4.5 * s, fill=(214, 52, 50), w=1.2)
    else:
        rect(d, c, x - 12 * s, y - 2 * s, x + 12 * s, y + 15 * s, fill=(214, 170, 120), w=1.6)
        poly(d, c, [(x - 16 * s, y - 2 * s), (x, y - 16 * s), (x + 16 * s, y - 2 * s)], (236, 240, 248), w=1.6)


def _perf(d, c, x0, y0, x1, y1, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0)) / 9)
    for i in range(n):
        a, b = i / n, (i + .55) / n
        line(d, c, [(x0 + (x1 - x0) * a, y0 + (y1 - y0) * a), (x0 + (x1 - x0) * b, y0 + (y1 - y0) * b)], w=1.8, fill=col, round_caps=False)


def _door_art(d, c, n, a, b, col):
    """The printed front of door n with its top left corner at (a, b)."""
    e, f = a + DW, b + DH
    cx, cy = a + DW / 2, b + DH / 2
    rect(d, c, a, b, e, f, fill=col, outline=mix(col, (0, 0, 0), .35), w=1.4)
    for q in ((a, b, e, b), (a, f, e, f), (e, b, e, f)):
        _perf(d, c, *q, (250, 240, 214))
    circ(d, c, a + 30, b + 32, 22, fill=(248, 236, 200), w=1.8)
    props.fit_text(d, c, str(n), a + 11, b + 13, a + 49, b + 51, color=(60, 30, 30), max_px=30)
    _icon(d, c, cx + 14, cy + 28, ICONS[(n * 5) % 6], 1.35)
    ell(d, c, e - 6, cy, 5, 9, fill=(40, 26, 30), w=0)  # thumb notch


_FACE = {}


def _door_face(n, col, c):
    k = min(9.0, max(1.0, math.ceil(c.z * c.ss)))
    if (n, k) not in _FACE:
        im = Image.new("RGBA", (int(DW * k), int(DH * k)), (*col, 255))
        _door_art(ImageDraw.Draw(im), Cam(ss=k), n, 0, 0, col)
        _FACE[(n, k)] = im
    return _FACE[(n, k)]


_PIC = {}


def pic_specs():
    """The pictures behind the doors: real views of his own house."""
    snow = {"ex": 3.1, "ey": 1.75, "ez": 5.6, "tx": 3.1, "ty": 1.45, "tz": 0, "F": 760, "room": 0.0, "porch": 1.0, "snowfall": 0.0, "slotk": 1}
    return {
        "20": {"set": "snow", "set_kw": dict(snow, pman={"x": 3.1, "z": 1.5, "y": .0, "yaw": 180.0, "al": 6, "ar": 6})},
        "21": {"set": "phall", "set_kw": dict(V21, pman={"x": -.62, "z": 3.55, "yaw": 0.0})},
        "22": {"set": "phall", "set_kw": dict(V22, pman={"x": 1.12, "y": STEP(6)[0], "z": STEP(6)[1], "yaw": 0.0, "al": 10, "ar": 34, "br": 58})},
        "23": {"set": "pbed", "set_kw": dict(V23, pman={"x": -.5, "z": 1.95, "yaw": 180.0, "al": 24, "ar": 8, "bl": 10, "br": 4}),
               "actors": [{"who": "nico", "wx": -1.13, "wz": 2.72, "face": 0, "eyes": "afraid", "pose": "idle"}]},
        "1": {"set": "pbed", "set_kw": {"ex": -1.9, "ey": 1.5, "ez": .3, "tx": 1.2, "ty": .9, "tz": 4.0, "F": 620}},
        "2": {"set": "phall", "set_kw": {"ex": -.7, "ey": 1.5, "ez": 5.8, "tx": -.6, "ty": 1.2, "tz": 0, "F": 760}},
        "6": {"set": "snow", "set_kw": {"ex": 1.0, "ey": 2.2, "ez": 15.5, "tx": .4, "ty": 3.0, "tz": 0, "F": 640, "room": 1.0, "snowfall": 0.0}},
        "9": {"set": "phall", "set_kw": {"ex": -.2, "ey": 1.5, "ez": 1.0, "tx": -1.7, "ty": 1.0, "tz": 3.2, "F": 640}},
        "11": {"set": "pbed", "set_kw": {"ex": .6, "ey": 1.45, "ez": 1.6, "tx": -1.0, "ty": 1.05, "tz": 4.5, "F": 640, "cal": None}},
        "14": {"set": "pbed", "set_kw": {"ex": -.6, "ey": 1.4, "ez": 3.6, "tx": .4, "ty": 1.0, "tz": 0, "F": 560}},
        "16": {"set": "phall", "set_kw": {"ex": -.4, "ey": 2.2, "ez": 1.0, "tx": 1.2, "ty": 2.0, "tz": 4.2, "F": 560}},
        "19": {"set": "snow", "set_kw": {"ex": -2.5, "ey": 1.6, "ez": 9.0, "tx": 1.6, "ty": 2.2, "tz": 0, "F": 600, "room": 1.0, "snowfall": 0.0}},
    }


V21 = {"ex": -.35, "ey": 1.5, "ez": .3, "tx": -.05, "ty": 1.3, "tz": 4.6, "F": 520}
V22 = {"ex": .75, "ey": 1.25, "ez": .1, "tx": 1.05, "ty": 1.75, "tz": 3.4, "F": 640}
V23 = {"ex": -1.12, "ey": 1.4, "ez": 4.15, "tx": -.8, "ty": 1.42, "tz": 1.0, "F": 520, "lamp": .25, "gone": 1.0}


def printed(im):
    """A photo-like view turned into an old colour print: flatter colours, warm paper."""
    g = ImageOps.autocontrast(im, cutoff=(1, 1))
    im = Image.blend(im, g, .5)
    im = ImageEnhance.Color(im).enhance(.8)
    r, g, b = im.split()
    return Image.merge("RGB", (r.point(lambda v: int(24 + v * .9)), g.point(lambda v: int(18 + v * .87)), b.point(lambda v: int(12 + v * .8))))


def _pic(n, live=None):
    """Picture n (cached). Crop with the shape of a door."""
    from .scene import render_frame
    if live is None and n in _PIC:
        return _PIC[n]
    if live is not None:
        spec = {"set": "youpic", "set_kw": live}
    else:
        spec = pic_specs().get(n)
    if spec is None:
        return None
    spec = dict(spec, _inner=True, vignette=.25)
    im = render_frame(spec, 1.0, 0.0, lt=0.0, dur=4.0, ss=2 if n in ("20", "21", "22", "23", "24") else 1)
    k = im.size[0] / 720
    hh = 720 * DH / DW
    im = im.crop((0, int((640 - hh / 2) * k), int(720 * k), int((640 + hh / 2) * k)))
    im = printed(im) if live is None else im
    if live is None:
        _PIC[n] = im
    return im


def _snow_town(d, c, small):
    """The printed front: a night sky, a big moon, snowy roofs, a gold border."""
    x0, y0, x1, y1 = 40, 80, 680, 1200
    for i in range(28):
        a, b = y0 + (y1 - y0) * i / 28, y0 + (y1 - y0) * (i + 1) / 28
        rect(d, c, x0, a, x1, b + 1, fill=mix((26, 34, 74), (92, 104, 156), i / 27), w=0)
    circ(d, c, 560, 172, 46, fill=(250, 238, 200), w=0)
    circ(d, c, 546, 162, 9, fill=(236, 220, 178), w=0)
    circ(d, c, 574, 186, 6, fill=(236, 220, 178), w=0)
    for i in range(70):
        x, y = x0 + 10 + _h(i, 1) * 620, y0 + 10 + _h(i, 2) * 1090
        circ(d, c, x, y, 1.4 + 2.2 * _h(i, 3), fill=(236, 240, 252), w=0)
    for i, (x, w_, h_) in enumerate(((40, 170, 250), (190, 150, 330), (320, 190, 270), (490, 190, 350))):
        y = 1200 - h_
        rect(d, c, x, y, x + w_, 1200, fill=((108, 70, 62), (84, 74, 96), (120, 84, 56), (74, 84, 92))[i], w=2)
        poly(d, c, [(x - 12, y + 4), (x + w_ / 2, y - 84), (x + w_ + 12, y + 4)], (232, 238, 250), w=2)
    rect(d, c, x0, 1168, x1, 1200, fill=(232, 238, 250), w=0)


def draw_calendar(d, c, t, opens, tape, tear, small=False, kw=None):
    kw = kw or {}
    x0, y0, x1, y1 = 40, 80, 680, 1200
    if not small:
        rrect(d, c, x0 - 9, y0 - 9, x1 + 9, y1 + 9, 8, fill=(236, 226, 202), w=4)
    _snow_town(d, c, small)
    gold = (226, 184, 92)
    for q in (10, 17):
        rect(d, c, x0 + q, y0 + q, x1 - q, y1 - q, fill=None, outline=gold, w=2.4 if q == 10 else 1.4)
    props.fit_text(d, c, "24 Days", 80, 104, 480, 164, color=(250, 236, 196), max_px=54, align="left")
    props.fit_text(d, c, "till Christmas", 82, 164, 480, 206, color=gold, max_px=30, align="left")
    order = sorted(range(1, 25), key=lambda n: (opens.get(str(n), 0) > .001, n))
    for n in order:
        cx, cy = DOOR(n)
        a, b, e, f = cx - DW / 2, cy - DH / 2, cx + DW / 2, cy + DH / 2
        col = DCOL[(n * 3 + n // 4) % 5]
        o = opens.get(str(n), 0.0)
        if o > .001:  # the picture behind it
            rect(d, c, a, b, e, f, fill=(20, 16, 18), w=0)
            live = None
            if n == 24 and not small:
                live = {"turn": kw.get("you_turn", 0.0), "eyes": kw.get("you_eyes", 0.0), "close": kw.get("you_close", 0.0)}
            im = _pic(str(n), {} if n == 24 and small else live)
            if im is not None:
                X, Y = c.p(a, b)
                X2, Y2 = c.p(e, f)
                w_, h_ = int(round(X2 - X)), int(round(Y2 - Y))
                iw, ih = d._image.size
                vx0, vy0, vx1, vy1 = max(0, int(X)), max(0, int(Y)), min(iw, int(X) + w_), min(ih, int(Y) + h_)
                if vx1 > vx0 and vy1 > vy0 and w_ > 1:
                    bx = ((vx0 - X) / w_ * im.size[0], (vy0 - Y) / h_ * im.size[1], (vx1 - X) / w_ * im.size[0], (vy1 - Y) / h_ * im.size[1])
                    bx = (max(0, bx[0]), max(0, bx[1]), min(im.size[0], bx[2]), min(im.size[1], bx[3]))
                    d._image.paste(im.resize((vx1 - vx0, vy1 - vy0), Image.BICUBIC, box=bx), (vx0, vy0))
            elif small:
                rect(d, c, a, b, e, f, fill=(70, 56, 52), w=0)
                rect(d, c, cx - 7, cy - 38, cx + 7, cy + 44, fill=(44, 84, 66), w=1)
            for j, al_ in ((7, .5), (3, .5)):  # the thickness of the card throws a shadow on the picture
                if not small:
                    glow(d, c, [(a, b), (e, b), (e, b + j), (a, b + j)], col=(0, 0, 0), alpha=al_ * .6, blur=1.5)
                    glow(d, c, [(a, b), (a + j, b), (a + j, f), (a, f)], col=(0, 0, 0), alpha=al_ * .6, blur=1.5)
            rect(d, c, a, b, e, f, fill=None, outline=(236, 228, 208), w=2.2)
        # the little door itself
        an = math.radians(118 * o)
        ca, sa = math.cos(an), math.sin(an)
        fx = a + DW * ca
        sk = DH * .11 * sa
        pts = [(a, b), (fx, b - sk), (fx, f + sk), (a, f)]
        back = ca < 0
        if o > .001 and not small:
            glow(d, c, [(a, b + 6), (a + DW * max(ca, 0) + 16 * sa, b + 8), (a + DW * max(ca, 0) + 16 * sa, f + 12), (a, f + 10)], col=(0, 0, 0), alpha=.35 * sa, blur=5)
        if back:
            poly(d, c, pts, (214, 204, 182), w=2.4)
            line(d, c, [(a - 5, b + 8), (a - 5, f - 8)], w=1.4, fill=(170, 158, 134))
        elif o <= .001:
            _door_art(d, c, n, a, b, col)
        elif ca > .02:  # the whole printed door turns
            face = _door_face(n, col, c)
            cp._paste_quad(d._image, cp._tint(face, (1 - .28 * sa,) * 3), [c.p(*q) for q in pts])
            poly(d, c, pts, None, w=2.4)
        tk = tape.get(str(n), 0.0)
        if tk > 0:  # strips of clear tape over the door's free edge
            tr = tear.get(str(n), 0.0)
            for j, yy in enumerate((cy - 34, cy + 36)):
                k_ = min(1.0, max(0.0, tk * 2 - j))
                if k_ <= 0:
                    continue
                L_, R_ = fx - 46 * ca, e + 19
                if tr > 0:  # torn: the left half goes with the door, the right half curls on the card
                    zig = [(e + 2 + 5 * ((q % 2) - .5) * 2, yy - 13 + q * 26 / 5) for q in range(6)]
                    poly(d, c, [(R_, yy - 13), (R_, yy + 13)] + zig[::-1], (226, 224, 200), outline=(150, 146, 120), w=1.4)
                    if ca > .1:
                        zz = [(fx + 5 * ((q % 2) - .5) * 2, yy - 13 + q * 26 / 5) for q in range(6)]
                        poly(d, c, [(L_, yy - 13)] + zz + [(L_, yy + 13)], (226, 224, 200), outline=(150, 146, 120), w=1.4)
                else:
                    X = L_ + (R_ - L_) * k_
                    bow = 7 * math.sin(math.pi * min(1.0, o * 7)) if o > 0 else 0
                    poly(d, c, [(L_, yy - 13 - bow), (X, yy - 13), (X, yy + 13), (L_, yy + 13 - bow)], (226, 224, 200), outline=(150, 146, 120), w=1.4)
                    line(d, c, [(L_ + 6, yy - 6), (X - 8, yy - 6)], w=2, fill=(250, 250, 236))


def calendar(d, c, t=0.0, open=None, tape=None, tear=None, dark=0.0, reach=0.0, tint=(1.0, 1.0, 1.0), **kw):
    """Close-up of the calendar on the desk."""
    for i in range(20):
        rect(d, c, -900, -300 + i * 90, W + 900, -210 + i * 90 + 2, fill=mix((44, 48, 66), (62, 58, 72), i / 19), w=0)
    rect(d, c, -900, 1206, W + 900, H + 900, fill=(120, 80, 54), w=4)
    for i in range(8):
        line(d, c, [(-900, 1230 + i * 26), (W + 900, 1230 + i * 26)], w=2, fill=(100, 64, 44))
    glow(d, c, [(20, 1196), (700, 1196), (740, 1240), (0, 1240)], col=(0, 0, 0), alpha=.5, blur=12)
    draw_calendar(d, c, t, {k: v for k, v in (open or {}).items()}, tape or {}, tear or {}, kw=kw)
    if kw.get("hand_x") is not None:  # his hand smoothing a strip of tape down
        from .draw import limb
        hx, hy = kw["hand_x"], kw["hand_y"]
        limb(d, c, (hx + 240, hy + 480), (hx + 9, hy + 12), 26, (226, 98, 42))
        circ(d, c, hx + 4, hy + 4, 14, fill=(250, 250, 250), w=3)
    if min(tint) < .99:
        img = d._image
        r, g, b = img.split()
        img.paste(Image.merge("RGB", [q.point(lambda v, k=k: int(v * k)) for q, k in zip((r, g, b), tint)]))
    if reach > 0:  # his hand of card comes out of the little door
        cx, cy = DOOR(24)
        u = reach
        x0, y0 = cx + 33, cy + 56   # the brass pin of his shoulder
        v = max(0.0, u - 1)
        g = min(1.0, u * 5)  # it grows out of the pin
        q = min(1.0, u)
        ex, ey = x0 + 10 * q, y0 + 44 * q - 6 * v          # over the edge of the little door ...
        x1, y1 = ex - 34 * q - 16 * v, ey - 6 * q - 10 * v    # ... and back up towards us
        cp.paper_arm(d, c, x0, y0, x0 + (ex - x0) * g, y0 + (ey - y0) * g, x0 + (x1 - x0) * g, y0 + (y1 - y0) * g, 8 * g, (7 + 7 * q + 30 * v) * g)
        cp._brad(d, c, x0, y0, 3.4 * g)


# ------------------------------------------------------------------ behind door 24
def youpic(d, c, t=0.0, turn=0.0, eyes=0.0, close=0.0, **kw):
    """Somebody in the dark, seen from behind, holding a phone. A thin line stands behind them - and turns."""
    for i in range(22):
        rect(d, c, -60, i * 60 - 10, W + 60, i * 60 + 52, fill=mix((26, 28, 50), (40, 38, 62), i / 21), w=0)
    # the far wall: a window with the moon, a shelf, a dark doorway
    rect(d, c, 90, 300, 290, 560, fill=(62, 82, 132), w=5, outline=(90, 90, 110))
    line(d, c, [(190, 300), (190, 560)], w=6, fill=(90, 90, 110)); line(d, c, [(90, 430), (290, 430)], w=6, fill=(90, 90, 110))
    circ(d, c, 240, 360, 20, fill=(226, 230, 220), w=0)
    rect(d, c, -60, 900, W + 60, H + 60, fill=(40, 36, 52), w=0)
    # the bed and the person: hood up, blanket round the shoulders, the phone held up in front
    glow(d, c, circle=(330, 610, 260), col=(130, 180, 255), alpha=.4, blur=90)
    rrect(d, c, -40, 960, 640, 1400, 60, fill=(70, 74, 112), w=6)
    # phone (over the shoulder), the calendar on its screen
    rrect(d, c, 372, 500, 512, 742, 18, fill=(16, 16, 20), w=5)
    rect(d, c, 382, 516, 502, 726, fill=(150, 170, 226), w=0)
    for i in range(3):
        for j in range(4):
            rect(d, c, 392 + i * 36, 528 + j * 48, 420 + i * 36, 564 + j * 48, fill=DCOL[(i + j * 2) % 5], w=2)
    # the arm that holds it, then head and shoulders from behind
    line(d, c, [(400, 1040), (500, 900), (474, 756)], w=74, fill=OUT)
    line(d, c, [(400, 1040), (500, 900), (474, 756)], w=66, fill=(84, 88, 104))
    circ(d, c, 462, 738, 27, fill=(222, 206, 196), w=4)
    ell(d, c, 494, 706, 11, 20, fill=(222, 206, 196), w=4)
    poly(d, c, [(40, 1330), (66, 1020), (150, 914), (330, 914), (418, 1020), (446, 1330)], (84, 88, 104), w=6)
    ell(d, c, 240, 800, 112, 134, fill=(94, 98, 116), w=6)  # the hood
    arc(d, c, 240, 800, 104, 300, 20, w=8, fill=(150, 180, 236))
    line(d, c, [(240, 676), (236, 800), (240, 926)], w=4, fill=(66, 70, 86))
    # the line: right behind them, close to us
    k = 1.0 + .55 * close
    cx, top, bot = 540, 330 - 190 * close, 1700
    w = abs(math.sin(math.radians(90 * turn)))
    if w < .03:
        rect(d, c, cx - 6, top + 10, cx + 6, bot, fill=(8, 8, 12), w=0)
        return
    res = 420
    tex = cp.texture(res, eyes=eyes, grin=1.0 if eyes > .5 else max(0.0, eyes * 2 - .0) * .99, ex=0.0, ey=0.1)
    s = 3.3 * k
    tw, th = cp.CW * s * w * cp.WID, cp.CH * s
    X, Y = c.p(cx - 90 * close - tw / 2, top - 172 * s)
    sub = tex.resize((max(1, int(c.s(tw))), int(c.s(th))), Image.BILINEAR)
    sub = cp._tint(sub, (.86, .9, 1.02))
    d._image.paste(sub, (int(X), int(Y)), sub)


SETS = {"phall": (phall, None), "pbed": (pbed, None), "calendar": (calendar, None), "youpic": (youpic, None)}
WORLD = {"phall": _cam, "pbed": _cam}
LIGHTS = {"phall": lambda kw: hall_light(kw).mul, "pbed": lambda kw: bed_light(kw).mul}
