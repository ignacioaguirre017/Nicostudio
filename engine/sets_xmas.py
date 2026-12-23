"""'Santa Is in Your House' (ep023): the living room on Christmas Eve, the Santa tracker app, the chimney flue, and the
hall from 'Door 24' (sets_paper.phall) with the thing on its ceiling.

Set `lroom` (metres, y up, floor 0, ceiling CEIL = 2.6): x -2.6..2.6, z 0..5.6. Fireplace in the back wall (chimney breast
  x -1.0..0.4, z 5.25..5.6, firebox x -0.55..0.15, y 0..0.75), tree in the back-right corner (1.85, 4.65), window in the right
  wall (z 1.6..3.0), couch facing the fireplace (x -1.15..1.15, z 1.55..2.45, seat .45), coffee table (x -.6..6, z 3.2..3.8,
  top .42) with the plate of cookies and the glass of milk, archway to the hall in the left wall (z .6..1.8), pendant lamp.
  camera ex ey ez / tx ty tz (or pitch, yaw) / F.  lamp 0..1, tree 0..1 (its lights), swing (the pendant swings, degrees),
  dust = {"u": 0..1 along the roof path, "k"}: plaster dust shaken down by steps on the roof, soot 0..1 falling into the
  firebox, pile 0..1 soot on the hearth, bite 0..1 one cookie bitten, prints 0..1 grey fingerprints on the glass,
  inside 1 = the camera is inside the firebox (its sooty mouth frames the picture), tab = {...} a first-person tablet
  (chars_xmas.pov_tablet: app, shake, y_off, drop) drawn over everything.
Set `xhall`: sets_paper.phall (+ arch = the lit archway to the living room in its left wall, mdoor = Mia's door on the landing)
  plus ash = {...} the thing on the ceiling (chars_xmas.ash), tab = {...} as above, grab 0..1.
Set `tracker`: the tablet face on, filling the frame. app = {...} (draw_app), dust 0..1, drop 0..1.
Set `flue`: looking straight up the chimney from the firebox: brick walls to a square of night sky; climb = {"k": 0..1 how far
  down it has come, "walk"}; soot 0..1.
draw_app(d, c, t, app, w, h): the tracker's screen. app = {"mode": "street"|"plan", "banner", "sub", "u" (sleigh 0..1 on its
  way to the roof), "red": [x, y], "blue": [x, y] (plan coordinates 0..1), "trail": [[x, y], ...] + "tu" (the red dot moves
  along it), "alert" 0..1 (banner flashes), "time"}.
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp, ease, limb
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props
from . import chars_xmas as cx

CEIL = 2.6
RX0, RX1, RZ1 = -2.6, 2.6, 5.6
WALL = (150, 118, 104)
WAINS = (196, 180, 160)
FLOORC = (118, 84, 58)
CEILC = (204, 196, 184)
BRICK = (150, 78, 60)
BRICK_D = (112, 56, 44)
WOOD = (110, 72, 48)
COUCH = (66, 92, 104)
TREE = (40, 92, 58)
FAIRY = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))
FB = (-0.55, 0.15, 0.75)           # firebox x0, x1, top
CB = (-1.0, 0.4, 5.0)              # chimney breast x0, x1, front z
TREEP = (1.85, 4.65)
ARCH = (0.6, 1.8, 2.15)            # archway z0, z1, height (left wall)
WINR = (1.6, 3.0, .95, 2.1)        # window on the right wall: z0, z1, y0, y1
ROOFPATH = [(2.2, 1.0), (1.0, 2.6), (0.2, 3.8), (-.3, 5.0)]   # the steps on the roof, seen on the ceiling (x, z)


def _deep(v):
    """Resolve animated values at any depth (the app state inside tab / ash dicts)."""
    from .scene import CUR, val
    p = CUR.get("p", 0.0)
    if isinstance(v, dict):
        if "ab" in v or "keys" in v:
            return val(v, p)
        return {k: _deep(x) for k, x in v.items()}
    if isinstance(v, list):
        if len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
            return v
        return [_deep(x) for x in v]
    return v


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def lcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", .5))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.0), kw.get("tz", 4.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light(kw):
    lamp, tr = kw.get("lamp", 1.0), kw.get("tree", 1.0)
    L = [(0, 2.1, 3.0, .55 * lamp, (1.12, .9, .62), 2.0), (-1.75, 1.5, 1.4, .45 * lamp, (1.12, .86, .56), 1.4),
         (TREEP[0], 1.1, TREEP[1], .55 * tr, (1.0, .7, .7), 1.2), (TREEP[0] - .3, 1.6, TREEP[1] - .3, .35 * tr, (.7, .9, 1.1), 1.1),
         (RX1, 1.5, 2.3, .25, (.55, .7, 1.15), 1.4), (RX0, 1.2, 1.2, .18, (1.0, .9, .7), 1.0)]
    amb = (.26 + .08 * lamp, .25 + .07 * lamp, .32 + .04 * lamp)
    return Lamps(amb, L)


def actor_light(kw):
    L = light(kw)
    return lambda x, y, z: L.mul(x, y, z)


def _glowpt(P, d, c, q, col, k, r=.03, halo=3.2):
    dep = P.depth(*q)
    if dep < .15:
        return
    sx, sy = P.p(*q)
    rr = max(1.2, P.F * r / dep)
    if k > .05:
        glow(d, c, circle=(sx, sy, rr * halo), col=col, alpha=.32 * k, blur=rr * 1.5)
    circ(d, c, sx, sy, rr, fill=mix(shade(col, .4), mix(col, (255, 255, 255), .3), k), w=max(.8, rr * .25))


def _shadow(P, d, c, x, z, r=.34, a=.32):
    dep = P.depth(x, 0, z)
    if dep > .4 and abs(P.f[1]) < .97:
        glow(d, c, [P.p(x + math.cos(q) * r, .004, z + math.sin(q) * r * .65) for q in [i * math.pi / 8 for i in range(16)]],
             col=(16, 10, 14), alpha=a, blur=P.F * .03 / dep)


# ------------------------------------------------------------------ room shell
def _shell(P, d, c, L, kw, t):
    def fl(u, v):
        return shade(FLOORC, .9 + .16 * _h(int((u + 9) / .16), 2))

    def wl(u, v):
        if v < .12:
            return WAINS
        return shade(WALL, .96 + .05 * (int((u + 20) / .3) % 2))
    _grid(P, d, c, L, FLOORC, "y", 0, RX0, RX1, 0, RZ1, 20, 20, pat=fl)
    _grid(P, d, c, L, CEILC, "y", CEIL, RX0, RX1, 0, RZ1, 16, 16)
    if P.pos[1] < CEIL:
        for zz in (1.2, 2.4, 3.6, 4.8):  # plaster board seams
            P.seg(d, c, (RX0, CEIL - .002, zz), (RX1, CEIL - .002, zz), w=1.2, fill=L.tone((176, 168, 158), 0, CEIL, zz))
        for x0_, z0_, pts in ((.8, 2.0, ((.8, 2.0), (.95, 2.3), (.9, 2.6), (1.1, 2.9))), (-.6, 4.1, ((-.6, 4.1), (-.4, 4.3), (-.45, 4.6)))):
            P.seg(d, c, (pts[0][0], CEIL - .002, pts[0][1]), (pts[1][0], CEIL - .002, pts[1][1]), w=1.2, fill=(150, 142, 134))
            for a_, b_ in zip(pts[1:], pts[2:]):
                P.seg(d, c, (a_[0], CEIL - .002, a_[1]), (b_[0], CEIL - .002, b_[1]), w=1.2, fill=(150, 142, 134))
    _grid(P, d, c, L, WALL, "z", RZ1, RX0, RX1, 0, CEIL, 18, 10, pat=wl)
    _grid(P, d, c, L, WALL, "x", RX1, 0, RZ1, 0, CEIL, 18, 10, holes=[(WINR[0], WINR[1], WINR[2], WINR[3])], pat=wl)
    _grid(P, d, c, L, WALL, "x", RX0, 0, RZ1, 0, CEIL, 18, 10, holes=[(ARCH[0], ARCH[1], 0, ARCH[2])], pat=wl)
    _grid(P, d, c, L, WALL, "z", 0, RX0, RX1, 0, CEIL, 18, 10, pat=wl)
    col = (58, 44, 40)
    for a, b in (((RX0, 0, RZ1), (RX1, 0, RZ1)), ((RX0, CEIL, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, RZ1), (RX0, CEIL, RZ1)),
                 ((RX1, 0, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, 0), (RX0, 0, RZ1)), ((RX1, 0, 0), (RX1, 0, RZ1)),
                 ((RX0, CEIL, 0), (RX0, CEIL, RZ1)), ((RX1, CEIL, 0), (RX1, CEIL, RZ1)), ((RX0, 0, 0), (RX1, 0, 0)),
                 ((RX0, CEIL, 0), (RX1, CEIL, 0)), ((RX0, 0, 0), (RX0, CEIL, 0)), ((RX1, 0, 0), (RX1, CEIL, 0))):
        P.seg(d, c, a, b, w=1.6, fill=col)
    # chair rail
    for pts in (((RX0 + .004, .9, 0), (RX0 + .004, .9, ARCH[0])), ((RX0 + .004, .9, ARCH[1]), (RX0 + .004, .9, RZ1)),
                ((RX1 - .004, .9, 0), (RX1 - .004, .9, RZ1)), ((RX0, .9, RZ1 - .004), (CB[0], .9, RZ1 - .004)),
                ((CB[1], .9, RZ1 - .004), (RX1, .9, RZ1 - .004)), ((RX0, .9, .004), (RX1, .9, .004))):
        P.seg(d, c, *pts, w=2.5, fill=L.tone((226, 214, 196), *pts[0]))
    # archway: the dark hall beyond, a warm slice of its lamp
    z0, z1, h = ARCH
    _q(P, d, c, None, [(RX0 - .02, 0, z0), (RX0 - .02, 0, z1), (RX0 - .02, h, z1), (RX0 - .02, h, z0)], (40, 32, 34), w=0)
    if P.pos[0] > RX0:
        _q(P, d, c, None, [(RX0 - 1.6, .002, z0), (RX0 - .02, .002, z0), (RX0 - .02, .002, z1), (RX0 - 1.6, .002, z1)], (58, 44, 40), w=0)
        _q(P, d, c, None, [(RX0 - 1.6, 0, z1 + .02), (RX0 - .02, 0, z1 + .02), (RX0 - .02, h, z1 + .02), (RX0 - 1.6, h, z1 + .02)], (70, 56, 50), w=0)
        _q(P, d, c, None, [(RX0 - 1.6, 0, z0 - .02), (RX0 - 1.6, 0, z1), (RX0 - 1.6, h, z1), (RX0 - 1.6, h, z0 - .02)], (52, 40, 40), w=0)
    for a_, b_, g, k in ((z0 - .1, z0, 0, h + .1), (z1, z1 + .1, 0, h + .1), (z0, z1, h, h + .1)):
        _box(P, d, c, L, RX0, g, a_, RX0 + .03, k, b_, (226, 216, 198), w=1.4)
    # window: night, snow on the sill, curtains
    z0, z1, y0, y1 = WINR
    _q(P, d, c, None, [(RX1 + .02, y0, z0), (RX1 + .02, y0, z1), (RX1 + .02, y1, z1), (RX1 + .02, y1, z0)], (34, 46, 86), w=0)
    if P.pos[0] < RX1:
        _q(P, d, c, None, [(RX1 + .02, y0, z0), (RX1 + .02, y0, z1), (RX1 + .02, y0 + .22, z1), (RX1 + .02, y0 + .3, z0)], (150, 166, 206), w=0)
        for i in range(12):
            u = (t * (.08 + .05 * _h(i, 1)) + _h(i, 2)) % 1.0
            q = (RX1 + .015, y1 - u * (y1 - y0), z0 + _h(i, 3) * (z1 - z0))
            if P.depth(*q) > .2:
                circ(d, c, *P.p(*q), max(1.0, P.F * .008 / P.depth(*q)), fill=(230, 236, 252), w=0)
    for a_, b_, g, k in ((z0 - .06, z1 + .06, y0 - .06, y0), (z0 - .06, z1 + .06, y1, y1 + .06), (z0 - .06, z0, y0, y1),
                         (z1, z1 + .06, y0, y1), ((z0 + z1) / 2 - .015, (z0 + z1) / 2 + .015, y0, y1)):
        _q(P, d, c, L, [(RX1 - .01, g, a_), (RX1 - .01, g, b_), (RX1 - .01, k, b_), (RX1 - .01, k, a_)], (226, 222, 210), w=1.4)
    for zz0, zz1 in ((z0 - .38, z0 - .02), (z1 + .02, z1 + .38)):
        for j in range(4):
            a_, b_ = zz0 + (zz1 - zz0) * j / 4, zz0 + (zz1 - zz0) * (j + 1) / 4
            _q(P, d, c, L, [(RX1 - .05, .02, a_), (RX1 - .05, .02, b_), (RX1 - .05, y1 + .3, b_), (RX1 - .05, y1 + .3, a_)],
               shade((150, 40, 46), .88 if j % 2 else 1.0), w=1.0 if j else 1.6)
    # rug
    ring = [(0 + math.cos(a) * 1.5, .006, 3.0 + math.sin(a) * 1.1) for a in [i * math.pi / 16 for i in range(32)]]
    if all(P.depth(*q) > .1 for q in ring):
        P.quad(d, c, ring, L.tone((124, 58, 52), 0, 0, 3.0), w=1.6)
        ring2 = [(x * .82, .008, 3.0 + (z - 3.0) * .82) for x, _, z in ring]
        P.quad(d, c, ring2, L.tone((150, 80, 66), 0, 0, 3.0), w=1.0)
    # front wall: a bookcase and a family picture
    _box(P, d, c, L, .5, 0, 0, 1.7, 1.9, .32, WOOD, w=1.6)
    for k in range(4):
        y = .1 + k * .45
        _q(P, d, c, L, [(.56, y, .325), (1.64, y, .325), (1.64, y + .38, .325), (.56, y + .38, .325)], (52, 36, 28), w=1.2)
        for j in range(9):
            xx = .6 + j * .115
            hh = .24 + .1 * _h(j, k)
            _q(P, d, c, L, [(xx, y, .33), (xx + .09, y, .33), (xx + .09, y + hh, .33), (xx, y + hh, .33)],
               ((150, 60, 50), (60, 90, 120), (190, 160, 90), (80, 120, 80))[(j + k) % 4], w=.8)
    _q(P, d, c, L, [(-1.4, 1.3, .012), (-.5, 1.3, .012), (-.5, 1.95, .012), (-1.4, 1.95, .012)], (86, 58, 40), w=1.6)
    _q(P, d, c, L, [(-1.33, 1.36, .016), (-.57, 1.36, .016), (-.57, 1.89, .016), (-1.33, 1.89, .016)], (190, 170, 140), w=1.0)


# ------------------------------------------------------------------ fireplace
def _fireplace(P, d, c, L, kw, t):
    x0, x1, zf = CB
    fx0, fx1, ftop = FB
    inside = kw.get("inside", 0)
    # chimney breast
    if not inside:
        def br(u, v):
            return shade(BRICK, .9 + .16 * _h(int(v / .075) * 31 + int((u + (.06 if int(v / .075) % 2 else 0)) / .22)))
        _grid(P, d, c, L, BRICK, "z", zf, x0, x1, 0, CEIL, 7, 34, holes=[(fx0, fx1, 0, ftop)], pat=br)
        for xx in (x0, x1):
            if (P.pos[0] < xx) == (xx == x0):
                _grid(P, d, c, L, BRICK, "x", xx, zf, RZ1, 0, CEIL, 2, 34, pat=lambda u, v: shade(BRICK, .82 + .1 * _h(int(v / .075))))
        # firebox inside: dark sooty
        _q(P, d, c, L, [(fx0, 0, RZ1 - .05), (fx1, 0, RZ1 - .05), (fx1, ftop, RZ1 - .05), (fx0, ftop, RZ1 - .05)], (34, 26, 26), w=1.4)
        for xx, s_ in ((fx0, 1), (fx1, -1)):
            _q(P, d, c, L, [(xx, 0, zf), (xx, 0, RZ1 - .05), (xx, ftop, RZ1 - .05), (xx, ftop, zf)], (48, 36, 34), w=1.2)
        _q(P, d, c, L, [(fx0, ftop, zf), (fx1, ftop, zf), (fx1, ftop, RZ1 - .05), (fx0, ftop, RZ1 - .05)], (22, 18, 20), w=1.2)
        _q(P, d, c, L, [(fx0, .003, zf), (fx1, .003, zf), (fx1, .003, RZ1 - .05), (fx0, .003, RZ1 - .05)], (52, 46, 46), w=1.0)
    _grate(P, d, c, L, kw, t)
    if not inside:
        # hearth slab and mantel
        _box(P, d, c, L, x0 - .1, 0, zf - .42, x1 + .1, .06, zf, (120, 112, 106), w=1.6)
        _box(P, d, c, L, x0 - .12, 1.08, zf - .2, x1 + .12, 1.16, zf, shade(WOOD, 1.15), w=1.6)
        _box(P, d, c, L, x0 - .05, ftop, zf - .03, x1 + .05, 1.08, zf, shade(BRICK, .96), w=0)
        # garland with lights on the mantel
        n = 20
        for i in range(n):
            u = i / (n - 1)
            q = (x0 - .08 + u * (x1 - x0 + .16), 1.16 + .03 * math.sin(i * 2.1), zf - .1)
            dep = P.depth(*q)
            if dep > .3:
                sx, sy = P.p(*q)
                r = P.F * .05 / dep
                poly(d, c, [(sx + math.cos(j * math.pi / 5 + i) * r * (1 if j % 2 else .6), sy + math.sin(j * math.pi / 5 + i) * r * (1 if j % 2 else .6)) for j in range(10)],
                     L.tone((44, 96, 62) if i % 2 else (36, 80, 54), *q), w=1.2)
        for i in range(1, n, 3):
            u = i / (n - 1)
            _glowpt(P, d, c, (x0 - .08 + u * (x1 - x0 + .16), 1.13, zf - .19), FAIRY[i % 4], kw.get("tree", 1.0), r=.016)
        # two stockings
        for xx, col, nm in ((-.75, (176, 36, 44), "NICO"), (.15, (40, 110, 70), "MIA")):
            q = (xx, 1.08, zf - .2)
            if P.depth(*q) > .3:
                pts = [(xx - .08, 1.1, zf - .21), (xx + .08, 1.1, zf - .21), (xx + .08, .72, zf - .21), (xx + .14, .62, zf - .21),
                       (xx + .1, .55, zf - .21), (xx - .06, .6, zf - .21), (xx - .08, .7, zf - .21)]
                P.quad(d, c, pts, L.tone(col, *q), w=1.6)
                P.quad(d, c, [(xx - .09, 1.11, zf - .215), (xx + .09, 1.11, zf - .215), (xx + .09, 1.0, zf - .215), (xx - .09, 1.0, zf - .215)],
                       L.tone((236, 232, 224), *q), w=1.4)


def _grate(P, d, c, L, kw, t):
    fx0, fx1, ftop = FB
    zf = CB[2]
    # cold logs and ash
    for i, (a_, b_) in enumerate((((-.42, .1, 5.42), (.02, .1, 5.36)), ((-.36, .2, 5.38), (.0, .17, 5.44)))):
        _seg(P, d, c, L, a_, b_, .1, (82, 56, 40))
    pile = kw.get("pile", 0.0)
    if pile > 0:
        for i in range(14):
            x = fx0 + .05 + _h(i, 5) * (fx1 - fx0 - .1)
            z = zf - .25 + _h(i, 6) * .5
            r = .06 + .1 * _h(i, 7) * pile
            q = (x, .02, z)
            if P.depth(*q) > .15:
                sx, sy = P.p(*q)
                k = P.F / P.depth(*q)
                ell(d, c, sx, sy, r * k, r * k * .35, fill=L.tone((70, 66, 66), *q), w=0)
    # the iron grate bars in front of the logs
    for i in range(5):
        x = fx0 + .08 + i * (fx1 - fx0 - .16) / 4
        _seg(P, d, c, L, (x, .02, zf + .08), (x, .24, zf + .06), .016, (36, 34, 36))
    _seg(P, d, c, L, (fx0 + .04, .24, zf + .06), (fx1 - .04, .24, zf + .06), .02, (36, 34, 36))
    # soot pouring down from the flue
    so = kw.get("soot", 0.0)
    if so > 0:
        for i in range(int(60 * so)):
            u = (t * (.9 + .5 * _h(i, 1)) + _h(i, 2)) % 1.0
            q = (fx0 + .08 + _h(i, 3) * (fx1 - fx0 - .16), ftop + .05 - u * (ftop + .05), zf + .05 + _h(i, 4) * .4)
            dep = P.depth(*q)
            if dep > .1:
                sx, sy = P.p(*q)
                circ(d, c, sx, sy, max(1.0, P.F * (.006 + .008 * _h(i, 8)) / dep), fill=(40, 38, 40), w=0)


def _seg(P, d, c, L, a, b, wm, col):
    cx._seg3(P, d, c, L, a, b, wm, col)


# ------------------------------------------------------------------ furniture
def _couch(P, d, c, L, kw):
    x0, x1, z0, z1 = -1.15, 1.15, 1.55, 2.45
    _box(P, d, c, L, x0, .08, z0, x1, .42, z1, COUCH, w=1.8)                       # base + seat
    _box(P, d, c, L, x0 + .2, .42, z0 + .2, x1 - .2, .5, z1 - .02, shade(COUCH, 1.12), w=1.6)   # cushions
    P.seg(d, c, (0, .5, z0 + .2), (0, .5, z1 - .02), w=1.6, fill=shade(COUCH, .7))
    _box(P, d, c, L, x0, .08, z0, x1, .98, z0 + .22, shade(COUCH, .92), w=1.8)    # back
    for xx in (x0, x1 - .2):
        _box(P, d, c, L, xx, .08, z0, xx + .2, .66, z1, shade(COUCH, .98), w=1.8)  # arms
    for xx in (x0 + .05, x1 - .05):
        for zz in (z0 + .05, z1 - .05):
            _box(P, d, c, L, xx - .03, 0, zz - .03, xx + .03, .08, zz + .03, (40, 30, 24), w=1.0)
    # a blanket over the back
    _box(P, d, c, L, .2, .55, z0 - .02, .8, 1.0, z0 + .24, (176, 150, 96), w=1.4)


def _table(P, d, c, L, kw, t):
    x0, x1, z0, z1, y = -.6, .6, 3.2, 3.8, .42
    for xx in (x0 + .05, x1 - .05):
        for zz in (z0 + .05, z1 - .05):
            _box(P, d, c, L, xx - .03, 0, zz - .03, xx + .03, y - .04, zz + .03, WOOD, w=1.2)
    _box(P, d, c, L, x0, y - .04, z0, x1, y, z1, shade(WOOD, 1.2), w=1.6)
    # plate with three cookies
    px, pz = -.18, 3.5
    ring = [(px + math.cos(a) * .14, y + .006, pz + math.sin(a) * .14) for a in [i * math.pi / 14 for i in range(28)]]
    if all(P.depth(*q) > .05 for q in ring):
        P.quad(d, c, ring, L.tone((240, 238, 232), px, y, pz), w=1.4)
        P.quad(d, c, [(px + (x - px) * .7, y + .008, pz + (z - pz) * .7) for x, _, z in ring], L.tone((226, 222, 214), px, y, pz), w=.8)
    bite = kw.get("bite", 0.0)
    for i, (dx, dz) in enumerate(((-.05, -.04), (.055, -.03), (0.0, .06))):
        cxx, czz = px + dx, pz + dz
        pts = []
        for j in range(24):
            a = j * math.pi * 2 / 24
            rr = .052
            if i == 2 and bite > 0:  # a big bite out of its front edge: three round tooth marks
                ang = math.atan2(math.sin(a), math.cos(a))
                if -2.25 < ang < -.85:
                    rr -= .034 * bite * (.75 + .25 * math.cos((ang + 1.55) * 9))
            pts.append((cxx + math.cos(a) * rr, y + .02, czz + math.sin(a) * rr))
        if all(P.depth(*q) > .05 for q in pts):
            P.quad(d, c, pts, L.tone((196, 140, 76), cxx, y, czz), w=1.2)
            for k_ in range(4):
                q = (cxx + .025 * math.cos(k_ * 1.7 + i), y + .022, czz + .025 * math.sin(k_ * 1.7 + i))
                if P.depth(*q) > .05:
                    circ(d, c, *P.p(*q), max(1.0, P.F * .006 / P.depth(*q)), fill=(70, 40, 28), w=0)
    if bite > 0:  # crumbs
        for k_ in range(8):
            q = (px + .05 + .1 * _h(k_, 3), y + .004, pz + .1 + .08 * _h(k_, 4))
            if P.depth(*q) > .05:
                circ(d, c, *P.p(*q), max(.8, P.F * .004 / P.depth(*q)), fill=(196, 140, 76), w=0)
    # glass of milk
    gx, gz = .2, 3.48
    gpts = []
    for yy in (y + .005, y + .16):
        gpts.append([(gx + math.cos(a) * .045, yy, gz + math.sin(a) * .045) for a in [i * math.pi / 10 for i in range(20)]])
    if all(P.depth(*q) > .05 for q in gpts[0] + gpts[1]):
        bot = [P.p(*q) for q in gpts[0]]
        top = [P.p(*q) for q in gpts[1]]
        hull = cx._hull(bot + top)
        poly(d, c, hull, L.tone((236, 236, 232), gx, y + .1, gz), w=1.6)
        milk = [P.p(gx + math.cos(a) * .043, y + .12, gz + math.sin(a) * .043) for a in [i * math.pi / 10 for i in range(20)]]
        poly(d, c, milk, L.tone((250, 250, 246), gx, y + .12, gz), w=1.0)
        pr = kw.get("prints", 0.0)
        if pr > 0:  # grey fingerprints, too long, wrapped round the glass
            for j in range(4):
                a = -1.9 + j * .32
                q = (gx + math.cos(a) * .047, y + .07 + .03 * math.sin(j), gz + math.sin(a) * .047)
                if P.depth(*q) > .05 and math.cos(a) * (P.pos[0] - gx) + math.sin(a) * (P.pos[2] - gz) > 0:
                    sx, sy = P.p(*q)
                    k = P.F / P.depth(*q)
                    ell(d, c, sx, sy, .009 * k, .022 * k, fill=mix((236, 236, 232), (96, 94, 92), .7 * pr), w=0)


def _tree(P, d, c, L, kw, t):
    x, z = TREEP
    on = kw.get("tree", 1.0)
    # presents
    for i, (dx, dz, w_, h_, col) in enumerate(((-.45, -.35, .32, .22, (176, 40, 50)), (.05, -.55, .26, .3, (60, 110, 160)),
                                                (-.1, -.25, .22, .16, (220, 190, 80)))):
        _box(P, d, c, L, x + dx - w_ / 2, 0, z + dz - w_ / 2, x + dx + w_ / 2, h_, z + dz + w_ / 2, col, w=1.4)
        P.seg(d, c, (x + dx, h_ + .002, z + dz - w_ / 2), (x + dx, h_ + .002, z + dz + w_ / 2), w=2, fill=(250, 240, 220))
    _box(P, d, c, L, x - .06, 0, z - .06, x + .06, .3, z + .06, (70, 46, 30), w=1.2)
    _box(P, d, c, L, x - .22, 0, z - .22, x + .22, .14, z + .22, (150, 40, 40), w=1.4)
    # layered cone, seen round from any side
    sx0, sy0 = P.p(x, 0, z)
    dep = P.depth(x, 1.0, z)
    if dep < .3:
        return
    k = P.F / dep
    for i in range(6):
        yb = .3 + i * .3
        rb = .78 - i * .12
        yt = yb + .48
        base = [P.p(x + math.cos(a) * rb, yb, z + math.sin(a) * rb) for a in [j * math.pi / 12 for j in range(24)]]
        tip = P.p(x, yt, z)
        hull = cx._hull(base + [tip])
        poly(d, c, hull, L.tone(shade(TREE, .86 + .05 * i), x, yb + .2, z), w=1.6)
        # zig-zag needle edge along the bottom (front part)
        edge = []
        for j in range(25):
            a = math.atan2(P.pos[2] - z, P.pos[0] - x) + (j - 12) * math.pi / 15
            rr = rb * (1.0 + (.05 if j % 2 else -.03))
            edge.append(P.p(x + math.cos(a) * rr, yb - (.03 if j % 2 else 0), z + math.sin(a) * rr))
        line(d, c, edge, w=1.4, fill=L.tone(shade(TREE, .6), x, yb, z))
        # lights on the front of this layer
        for j in range(7):
            a = math.atan2(P.pos[2] - z, P.pos[0] - x) + (j - 3) * .42 + i * .3
            q = (x + math.cos(a) * rb * .86, yb + .08, z + math.sin(a) * rb * .86)
            bl = .6 + .4 * math.sin(t * 2.0 + i * 1.3 + j)
            _glowpt(P, d, c, q, FAIRY[(i + j) % 4], on * bl, r=.022)
    # star
    q = (x, 2.18, z)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .08 / P.depth(*q)
        poly(d, c, [(sx + math.cos(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45),
                     sy + math.sin(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45)) for j in range(10)], (255, 214, 90), w=1.6)
        glow(d, c, circle=(sx, sy, r * 2.4), col=(255, 220, 120), alpha=.3 * on, blur=r)


def _lamp(P, d, c, L, kw, t):
    sw = math.radians(kw.get("swing", 0.0) * math.sin(t * 2.6))
    top = (0, CEIL, 3.0)
    bot = (math.sin(sw) * .5, CEIL - .5 * math.cos(sw), 3.0)
    P.seg(d, c, top, bot, w=2, fill=(30, 30, 34))
    q = bot
    dep = P.depth(*q)
    if dep > .25:
        sx, sy = P.p(*q)
        k = P.F / dep
        on = kw.get("lamp", 1.0)
        poly(d, c, [(sx - .07 * k, sy), (sx + .07 * k, sy), (sx + .19 * k, sy + .16 * k), (sx - .19 * k, sy + .16 * k)],
             mix((150, 120, 90), (255, 220, 160), on), w=1.8)
        if on > .1:
            glow(d, c, circle=(sx, sy + .14 * k, .6 * k), col=(255, 210, 140), alpha=.18 * on, blur=.25 * k)
    # ceiling rose
    ring = [(math.cos(a) * .12, CEIL - .003, 3.0 + math.sin(a) * .12) for a in [i * math.pi / 8 for i in range(16)]]
    if all(P.depth(*q) > .1 for q in ring):
        P.quad(d, c, ring, L.tone((220, 214, 204), 0, CEIL, 3.0), w=1.2)


def _floorlamp(P, d, c, L, kw):
    x, z = -1.75, 1.4
    P.seg(d, c, (x, 0, z), (x, 1.45, z), w=max(2, P.F * .02 / max(.3, P.depth(x, .7, z))), fill=(40, 40, 44))
    q = (x, 1.45, z)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        k = P.F / P.depth(*q)
        on = kw.get("lamp", 1.0)
        poly(d, c, [(sx - .1 * k, sy - .22 * k), (sx + .1 * k, sy - .22 * k), (sx + .17 * k, sy + .02 * k), (sx - .17 * k, sy + .02 * k)],
             mix((150, 128, 96), (255, 226, 168), on), w=1.8)
        if on > .1:
            glow(d, c, circle=(sx, sy - .1 * k, .7 * k), col=(255, 206, 130), alpha=.2 * on, blur=.3 * k)
    if P.depth(x, 0, z) > .3:
        sx, sy = P.p(x, 0, z)
        k = P.F / P.depth(x, 0, z)
        ell(d, c, sx, sy, .16 * k, .05 * k, fill=(40, 40, 44), w=1.4)


def _dust(P, d, c, L, kw, t):
    ds = kw.get("dust")
    if not ds:
        return
    u, k = ds.get("u", 0.0), ds.get("k", 1.0)
    pts = ROOFPATH
    # each step left a little crack and a puff of plaster dust drifting down
    nst = 9
    for i in range(nst):
        v = i / (nst - 1)
        if v > u + 1e-3:
            break
        seg = min(len(pts) - 2, int(v * (len(pts) - 1)))
        w_ = v * (len(pts) - 1) - seg
        x = lerp(pts[seg][0], pts[seg + 1][0], w_) + (.15 if i % 2 else -.15)
        z = lerp(pts[seg][1], pts[seg + 1][1], w_)
        age = (u - v) * 6.0
        q = (x, CEIL - .003, z)
        if P.depth(*q) > .2:
            pts3 = [(x - .12, z + .03), (x - .04, z - .02), (x + .02, z + .05), (x + .11, z - .01), (x + .16, z + .06)]
            P.seg(d, c, (pts3[0][0], CEIL - .003, pts3[0][1]), (pts3[1][0], CEIL - .003, pts3[1][1]), w=1.8, fill=(110, 100, 94))
            for a_, b_ in zip(pts3[1:], pts3[2:]):
                P.seg(d, c, (a_[0], CEIL - .003, a_[1]), (b_[0], CEIL - .003, b_[1]), w=1.8, fill=(110, 100, 94))
            pa = max(0.0, 1 - age / 2.5) * k
            if pa > 0:
                sx, sy = P.p(x, CEIL - .1 - .15 * min(1, age), z)
                kk = P.F / max(.3, P.depth(x, CEIL - .1, z))
                glow(d, c, circle=(sx, sy, (.12 + .15 * min(1.0, age)) * kk), col=(236, 230, 220), alpha=.35 * pa, blur=.06 * kk)
        for j in range(16):
            fall = age * (.4 + .4 * _h(j, i)) + .02
            if fall > 1.8:
                continue
            q = (x + (_h(j, i + 3) - .5) * .25, CEIL - fall, z + (_h(j, i + 5) - .5) * .25)
            dep = P.depth(*q)
            if dep > .15:
                a = max(0.0, 1 - fall / 1.8) * k
                circ(d, c, *P.p(*q), max(1.4, P.F * .014 / dep), fill=mix((90, 84, 80), (240, 234, 224), a), w=0)


def lroom(d, c, t=0.0, _cast=(), **kw):
    P = lcam(kw)
    L = light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(14, 12, 14), w=0)
    _shell(P, d, c, L, kw, t)
    _fireplace(P, d, c, L, kw, t)
    _dust(P, d, c, L, kw, t)
    items = [(P.depth(0, .5, 2.0), lambda: _couch(P, d, c, L, kw)),
             (P.depth(0, .3, 3.5), lambda: _table(P, d, c, L, kw, t)),
             (P.depth(TREEP[0], 1.0, TREEP[1]), lambda: _tree(P, d, c, L, kw, t)),
             (P.depth(-1.75, .7, 1.4), lambda: _floorlamp(P, d, c, L, kw)),
             (P.depth(0, 2.3, 3.0), lambda: _lamp(P, d, c, L, kw, t))]
    a = _deep(kw.get("ash"))
    if a:
        items.append((P.depth(a.get("x", 0.0), CEIL - .2, a.get("z", 3.0)), lambda: cx.ash(P, d, c, L, dict(a, ceil=CEIL), t)))
    for x, y, z, fn in _cast:
        def go(x=x, z=z, fn=fn):
            _shadow(P, d, c, x, z)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def lroom_front(d, c, t=0.0, **kw):
    if kw.get("inside"):
        _firebox_frame(d, c, t, kw)


def _firebox_frame(d, c, t, kw):
    """Inside the firebox: the sooty brick mouth frames the room; soot falls past the lens."""
    P = lcam(kw)
    fx0, fx1, ftop = FB
    zf = CB[2]
    corners = [P.p(fx0, 0, zf), P.p(fx1, 0, zf), P.p(fx1, ftop, zf), P.p(fx0, ftop, zf)]
    img = d._image
    from PIL import Image as _I, ImageDraw as _D
    m = _I.new("L", img.size, 255)
    md = _D.Draw(m)
    md.polygon([c.p(*q) for q in corners], fill=0)
    tex = _I.new("RGB", img.size, (30, 22, 22))
    td = _D.Draw(tex)
    for i in range(70):
        y0 = i * img.size[1] / 40
        off = (i % 2) * 60 * c.ss
        for j in range(-1, 12):
            x0 = j * 120 * c.ss + off
            col = shade((70, 40, 34), .7 + .5 * _h(i * 13 + j))
            td.rectangle([x0 + 3, y0 + 3, x0 + 120 * c.ss - 3, y0 + img.size[1] / 40 - 3], fill=col)
    img.paste(tex, (0, 0), m)
    d2 = ImageDraw.Draw(img)
    poly(d2, c, corners, None, w=5)
    # the grate in front of the lens, out of focus
    so = kw.get("soot", 0.0)
    for i in range(int(40 * so)):
        u = (t * (.6 + .4 * _h(i, 1)) + _h(i, 2)) % 1.0
        x = 360 + (_h(i, 3) - .5) * 900
        y = -100 + u * 1500
        r = 3 + 9 * _h(i, 4)
        circ(d2, c, x, y, r, fill=(26, 24, 26), w=0)


# ------------------------------------------------------------------ the hall (from 'Door 24')
def xhall(d, c, t=0.0, _cast=(), **kw):
    from . import sets_paper as sp
    cast = list(_cast)
    a = _deep(kw.get("ash"))
    if a:
        P = sp._cam(kw)
        L = sp.hall_light(kw)
        cast.append((a.get("x", 0.0), 1.8, a.get("z", 1.0), lambda: cx.ash(P, d, c, L, dict(a, ceil=sp.HCEIL), t)))
    sp.phall(d, c, t, _cast=cast, **{k: v for k, v in kw.items() if k not in ("ash", "tab", "grab")})


def xhall_top(d, c, t=0.0, **kw):
    _top(d, c, t, kw)


def _top(d, c, t, kw):
    tab = _deep(kw.get("tab"))
    if tab:
        cx.pov_tablet(d, c, t, tab.get("app", {}), shake=tab.get("shake", 0.0), y_off=tab.get("y_off", 0.0),
                      dark=tab.get("dark", 0.0), drop=tab.get("drop", 0.0), drop_xy=tuple(tab.get("drop_xy", (420, 900))))
    g = kw.get("grab", 0.0)
    if g > 0:
        cx.grab(d, c, g, t)


def lroom_top(d, c, t=0.0, **kw):
    _top(d, c, t, kw)


# ------------------------------------------------------------------ the app
NAVY = (18, 28, 56)
RED = (232, 52, 48)
BLUE = (64, 150, 255)


def draw_app(d, c, t, app, w=720, h=1280):
    mode = app.get("mode", "street")
    small = h < 900
    hh = 92 if small else 120
    rect(d, c, 0, 0, w, h, fill=NAVY, w=0)
    # header
    rect(d, c, 0, 0, w, hh, fill=(190, 30, 40), w=0)
    _hat(d, c, 62, hh / 2 + 4, .85 if small else 1.0)
    props.fit_text(d, c, "SANTA TRACKER", 112, hh * .2, w - 200, hh * .8, color=(255, 255, 255), max_px=44, align="left")
    props.fit_text(d, c, app.get("time", "11:58 PM"), w - 180, hh * .28, w - 24, hh * .72, color=(255, 230, 230), max_px=30)
    b0, b1 = (hh + 14, hh + 128) if small else (hh + 20, hh + 162)
    m0, m1 = b1 + 16, h - (52 if small else 70)
    if mode == "street":
        _street(d, c, t, app, 0, m0, w, m1)
    else:
        _plan(d, c, t, app, 0, m0, w, m1)
    # banner
    al = app.get("alert", 0.0)
    flash = .5 + .5 * math.sin(t * 9) if al > 0 else 0
    rrect(d, c, 24, b0, w - 24, b1, 22, fill=mix((255, 255, 255), (255, 226, 120), al * flash), w=4)
    sub = app.get("sub", "")
    props.fit_text(d, c, app.get("banner", "Santa is on his way!"), 46, b0 + 8, w - 46, b1 - (40 if sub else 8), color=(150, 20, 30), max_px=50 if small else 46)
    if sub:
        props.fit_text(d, c, sub, 46, b1 - 42, w - 46, b1 - 8, color=(70, 70, 90), max_px=30)
    rect(d, c, 0, m1, w, h, fill=(12, 18, 38), w=0)
    props.fit_text(d, c, "LIVE", 30, m1 + 10, 120, h - 10, color=(255, 90, 80), max_px=28)
    circ(d, c, 140, (m1 + h) / 2, 8, fill=(255, 80, 70) if math.sin(t * 5) > 0 else (120, 40, 40), w=0)


def _hat(d, c, x, y, s):
    poly(d, c, [(x - 34 * s, y + 18 * s), (x + 30 * s, y + 18 * s), (x + 10 * s, y - 26 * s), (x + 34 * s, y - 14 * s), (x - 6 * s, y - 34 * s)], (230, 40, 44), w=3 * s)
    rrect(d, c, x - 38 * s, y + 12 * s, x + 34 * s, y + 28 * s, 6 * s, fill=(255, 255, 255), w=3 * s)
    circ(d, c, x + 36 * s, y - 14 * s, 9 * s, fill=(255, 255, 255), w=3 * s)


def _street(d, c, t, app, x0, y0, x1, y1):
    """A night map of the neighbourhood: snowy blocks, dark streets, little roofs, HOME glowing."""
    from PIL import Image as _I
    rect(d, c, x0, y0, x1, y1, fill=(52, 66, 104), w=0)
    hgt = y1 - y0
    hx, hy = x0 + (x1 - x0) * .56, y0 + hgt * .62
    gx = [x0 + (x1 - x0) * q for q in (.08, .38, .7, .98)]
    gy = [y0 + hgt * q for q in (.12, .44, .8)]
    # blocks between the streets
    for i in range(len(gx) - 1):
        for j in range(-1, len(gy)):
            ya = gy[j] if j >= 0 else y0 - 400
            yb = gy[j + 1] if j + 1 < len(gy) else y1 + 400
            rrect(d, c, gx[i] + 22, max(y0, ya + 22), gx[i + 1] - 22, min(y1, yb - 22), 14, fill=(70, 88, 132), w=0)
    for xx in gx:
        rect(d, c, xx - 13, y0, xx + 13, y1, fill=(30, 40, 72), w=0)
    for yy in gy:
        rect(d, c, x0, yy - 13, x1, yy + 13, fill=(30, 40, 72), w=0)
    # houses: little roofs in rows
    for i in range(len(gx) - 1):
        for j in range(-1, len(gy)):
            ya = gy[j] if j >= 0 else y0 - 400
            yb = gy[j + 1] if j + 1 < len(gy) else y1 + 400
            n = 3
            for k in range(n):
                cxp = gx[i] + 22 + (gx[i + 1] - gx[i] - 44) * (k + .5) / n
                for cyp in (ya + 70, yb - 70):
                    if y0 + 30 < cyp < y1 - 30 and abs(cxp - hx) + abs(cyp - hy) > 30:
                        _roof(d, c, cxp, cyp, 1.0, (190, 200, 222), (150, 162, 192))
    # trees
    for k in range(14):
        tx_ = x0 + _h(k, 21) * (x1 - x0)
        ty_ = y0 + _h(k, 22) * hgt
        if min(abs(tx_ - q) for q in gx) > 30 and min(abs(ty_ - q) for q in gy) > 30 and abs(tx_ - hx) + abs(ty_ - hy) > 70:
            circ(d, c, tx_, ty_, 9, fill=(60, 110, 90), w=2)
    glow(d, c, circle=(hx, hy, 70), col=(255, 220, 120), alpha=.35, blur=24)
    _roof(d, c, hx, hy, 1.25, (255, 226, 130), (230, 190, 90))
    # the pin over home
    poly(d, c, [(hx, hy - 30), (hx - 26, hy - 70), (hx + 26, hy - 70)], BLUE, w=3)
    circ(d, c, hx, hy - 86, 34, fill=BLUE, w=3)
    props.fit_text(d, c, "HOME", hx - 27, hy - 102, hx + 27, hy - 70, color=(255, 255, 255), max_px=20)
    # the sleigh flying in along a curve and landing on the roof
    u = app.get("u", 1.0)
    path = [(x0 - 120, y0 + 20), (x0 + 220, y0 + 40), (x0 + 120, hy - 40), (hx - 4, hy - 6)]

    def bez(v):
        a, b, c_, d_ = path
        return tuple((1 - v) ** 3 * a[i] + 3 * (1 - v) ** 2 * v * b[i] + 3 * (1 - v) * v * v * c_[i] + v ** 3 * d_[i] for i in range(2))
    for k in range(22):
        v = u - k * .02
        if v < 0:
            break
        q = bez(v)
        circ(d, c, q[0], q[1], max(1.5, 7 - k * .3), fill=mix((255, 230, 120), (52, 66, 104), k / 22), w=0)
    sx, sy = bez(u)
    _sleigh(d, c, sx, sy, 1.0)


def _roof(d, c, x, y, s, col, col_d):
    w_, h_ = 34 * s, 26 * s
    poly(d, c, [(x - w_, y - h_), (x + w_, y - h_), (x + w_, y + h_), (x - w_, y + h_)], col_d, w=2.5)
    poly(d, c, [(x - w_, y - h_), (x + w_, y - h_), (x + w_ * .55, y), (x - w_ * .55, y)], col, w=0)
    poly(d, c, [(x - w_, y + h_), (x + w_, y + h_), (x + w_ * .55, y), (x - w_ * .55, y)], col, w=0)
    line(d, c, [(x - w_ * .55, y), (x + w_ * .55, y)], w=2.5, fill=shade(col_d, .7))
    rect(d, c, x + w_ * .3, y - h_ * .8, x + w_ * .55, y - h_ * .3, fill=(120, 70, 60), w=2)


def _sleigh(d, c, x, y, s):
    glow(d, c, circle=(x, y, 60 * s), col=(255, 80, 70), alpha=.35, blur=20 * s)
    poly(d, c, [(x - 40 * s, y - 14 * s), (x + 26 * s, y - 14 * s), (x + 34 * s, y + 10 * s), (x - 34 * s, y + 10 * s)], RED, w=3 * s)
    line(d, c, [(x - 44 * s, y + 20 * s), (x + 40 * s, y + 20 * s), (x + 50 * s, y + 8 * s)], w=4 * s)
    _hat(d, c, x - 6 * s, y - 34 * s, .55 * s)


ROOMS = [  # name, x0, y0, x1, y1 (plan units 0..1)
    ("KITCHEN", 0.0, 0.0, 0.52, 0.34),
    ("LIVING ROOM", 0.0, 0.34, 0.52, 1.0),
    ("HALL", 0.52, 0.34, 1.0, 1.0),
    ("UPSTAIRS", 0.52, 0.0, 1.0, 0.34),
]


def _plan(d, c, t, app, x0, y0, x1, y1):
    rect(d, c, x0, y0, x1, y1, fill=(24, 36, 70), w=0)
    pad = 40
    X = lambda u: x0 + pad + u * (x1 - x0 - 2 * pad)
    Y = lambda v: y0 + pad + v * (y1 - y0 - 2 * pad)
    for nm, a, b, e, f in ROOMS:
        up = nm == "UPSTAIRS"
        rect(d, c, X(a), Y(b), X(e), Y(f), fill=(34, 52, 96) if not up else (30, 44, 82), outline=(170, 200, 255), w=4)
    # stairs: steps up the hall's right side to the upstairs box
    for i in range(10):
        yy = Y(.9 - i * .06)
        line(d, c, [(X(.82), yy), (X(.98), yy)], w=2, fill=(120, 150, 210))
    line(d, c, [(X(.82), Y(.3)), (X(.82), Y(.92))], w=2, fill=(120, 150, 210))
    poly(d, c, [(X(.9), Y(.24)), (X(.87), Y(.3)), (X(.93), Y(.3))], (170, 200, 255), w=0)
    # Mia's door upstairs, fireplace, front door, tree, couch
    rect(d, c, X(.6), Y(.05), X(.78), Y(.25), fill=(46, 66, 116), outline=(170, 200, 255), w=3)
    props.fit_text(d, c, "MIA", X(.6), Y(.1), X(.78), Y(.2), color=(200, 220, 255), max_px=24)
    rect(d, c, X(.16), Y(.34) - 6, X(.3), Y(.34) + 18, fill=(150, 80, 60), w=3)
    rect(d, c, X(.62), Y(1.0) - 6, X(.76), Y(1.0) + 6, fill=(150, 44, 46), w=2)
    rect(d, c, X(.08), Y(.62), X(.44), Y(.7), fill=(60, 90, 110), w=2)
    poly(d, c, [(X(.44), Y(.4)), (X(.48), Y(.48)), (X(.4), Y(.48))], (60, 140, 90), w=2)
    for nm, a, b, e, f in ROOMS:
        if nm == "UPSTAIRS":
            props.fit_text(d, c, "UPSTAIRS", X(a), Y(b) + 6, X(e), Y(b) + 40, color=(170, 200, 255), max_px=22)
        else:
            props.fit_text(d, c, nm, X(a), Y(f) - 44, X(e), Y(f) - 8, color=(170, 200, 255), max_px=24)
    # dots
    blue = app.get("blue")
    red = app.get("red")
    tr = app.get("trail")
    if tr:
        tu = app.get("tu", 0.0)
        n = len(tr) - 1
        sg = min(n - 1, int(tu * n))
        w_ = tu * n - sg
        red = [lerp(tr[sg][0], tr[sg + 1][0], w_), lerp(tr[sg][1], tr[sg + 1][1], w_)]
    for pos, col, lab in ((blue, BLUE, "YOU"), (red, RED, "SANTA")):
        if not pos:
            continue
        px, py = X(pos[0]), Y(pos[1])
        ph = (t * 1.2 + (0 if col == BLUE else .5)) % 1.0
        circ(d, c, px, py, 22 + 46 * ph, fill=None, outline=col, w=max(1, 5 * (1 - ph)))
        circ(d, c, px, py, 20, fill=col, w=4)
        if col == RED:
            _hat(d, c, px + 2, py - 30, .45)
        same = blue and red and abs(blue[0] - red[0]) + abs(blue[1] - red[1]) < .06
        if same and col == RED:  # on top of each other: SANTA above, YOU below
            props.fit_text(d, c, lab, px - 70, py - 92, px + 70, py - 62, color=(255, 140, 130), max_px=24)
        else:
            props.fit_text(d, c, lab, px - 70, py + 26, px + 70, py + 56, color=(255, 255, 255), max_px=24)


def tracker(d, c, t=0.0, app=None, dust=0.0, drop=0.0, **kw):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(16, 14, 18), w=0)
    glow(d, c, circle=(360, 640, 520), col=(60, 80, 150), alpha=.25, blur=120)
    x0, y0, x1, y1 = 40, 70, 680, 1210
    rrect(d, c, x0 - 22, y0 - 22, x1 + 22, y1 + 22, 40, fill=(28, 30, 36), w=5)
    rect(d, c, x0, y0, x1, y1, fill=(0, 0, 0), w=0)
    cx._app_in_rect(d, c, _deep(app or {}), t, x0, y0, x1, y1)
    glow(d, c, [(x0 + 40, y0), (x0 + 220, y0), (x0 + 100, y1), (x0 - 40, y1)], col=(255, 255, 255), alpha=.04)
    if dust > 0:  # plaster dust shaken down from the ceiling drifts across the screen
        for i in range(60):  # dust = how far the cloud has fallen (0 = all still above the frame)
            y = -60 + (dust * 1.7 - _h(i, 2) * .7) * 1400
            if -60 < y < 1340:
                x = _h(i, 3) * 720 + math.sin(t * 1.3 + i) * 20
                circ(d, c, x, y, 1.5 + 3 * _h(i, 4), fill=(214, 206, 196), w=0)


def flue(d, c, t=0.0, climb=None, soot=0.0, **kw):
    """Looking straight up the chimney from the firebox."""
    rect(d, c, -900, -900, W + 900, H + 900, fill=(20, 14, 14), w=0)
    vx, vy = 360, 560
    near = [(-500, -500), (1220, -500), (1220, 1800), (-500, 1800)]
    far_s = .14
    far = [(vx + (x - vx) * far_s, vy + (y - vy) * far_s) for x, y in near]
    # the square of sky
    poly(d, c, far, (30, 40, 78), w=4)
    for i in range(14):
        sx = far[0][0] + _h(i, 1) * (far[1][0] - far[0][0])
        sy = far[0][1] + _h(i, 2) * (far[2][1] - far[0][1])
        circ(d, c, sx, sy, 1.6, fill=(220, 226, 255), w=0)
    for i in range(10):
        u = (t * .1 + _h(i, 3)) % 1.0
        circ(d, c, far[0][0] + _h(i, 4) * (far[1][0] - far[0][0]), far[0][1] + u * (far[2][1] - far[0][1]), 1.4, fill=(236, 240, 255), w=0)
    # four brick walls receding: rows at 1/z spacing
    for wi in range(4):
        a, b = near[wi], near[(wi + 1) % 4]
        fa, fb = far[wi], far[(wi + 1) % 4]
        poly(d, c, [a, b, fb, fa], shade((78, 44, 36), .8 + .1 * (wi % 2)), w=0)
        nrow = 26
        prev = None
        for r in range(nrow + 1):
            z = 1.0 / (1.0 + r * .32)
            k = (z - far_s) / (1 - far_s)
            k = max(0.0, k) if z > far_s else 0.0
            pa = (fa[0] + (a[0] - fa[0]) * k, fa[1] + (a[1] - fa[1]) * k)
            pb = (fb[0] + (b[0] - fb[0]) * k, fb[1] + (b[1] - fb[1]) * k)
            line(d, c, [pa, pb], w=max(1.0, 3 * k), fill=(40, 24, 22))
            if prev:
                for j in range(1, 5):
                    v = (j + (.5 if r % 2 else 0)) / 5
                    if v < 1:
                        q0 = (prev[0][0] + (prev[1][0] - prev[0][0]) * v, prev[0][1] + (prev[1][1] - prev[0][1]) * v)
                        q1 = (pa[0] + (pb[0] - pa[0]) * v, pa[1] + (pb[1] - pa[1]) * v)
                        line(d, c, [q0, q1], w=max(1.0, 2.2 * k), fill=(44, 26, 24))
            prev = (pa, pb)
    for i in range(4):
        line(d, c, [near[i], far[i]], w=3, fill=(16, 10, 10))
    cl = climb or {}
    k = cl.get("k", 0.0)
    if k > 0:
        _climber(d, c, t, vx, vy, far_s, k, cl.get("walk", 1.0), cl.get("look", 0.0))
    if soot > 0:
        for i in range(int(70 * soot)):
            u = (t * (.35 + .3 * _h(i, 1)) + _h(i, 2)) % 1.0
            ang = _h(i, 3) * math.pi * 2
            rr = (u ** 2) * 900
            x, y = vx + math.cos(ang) * rr, vy + math.sin(ang) * rr
            circ(d, c, x, y, 1 + 9 * u * u * (.5 + _h(i, 4)), fill=(22, 18, 18), w=0)


def _climber(d, c, t, vx, vy, far_s, k, walk, look):
    """Something coming down the flue head first, seen from below: its face in the middle looking down at us, the arms
    braced against the walls round it, the legs further up against the sky."""
    z = far_s + (.8 - far_s) * ease(min(1.0, k))
    zl = z * .62            # the legs are further up the flue
    col = (44, 42, 42)
    col_d = (32, 30, 30)
    ph = t * 2.4 * walk

    def at(x, y, zz):
        return (vx + x * 640 * zz, vy + y * 640 * zz)
    s = z / far_s * .16
    # legs first (further away): knees bent out, feet flat on the side walls
    for side in (-1, 1):
        q = ph + (0 if side > 0 else math.pi)
        dy = math.sin(q) * .1
        hip = at(side * .12, -.05, zl)
        knee = at(side * .6, -.3 + dy, zl)
        foot = at(side * 1.0, -.45 + dy, zl)
        limb(d, c, hip, knee, max(3, 30 * s * zl / z), col_d)
        limb(d, c, knee, foot, max(3, 26 * s * zl / z), col_d)
        ell(d, c, foot[0], foot[1], max(2, 14 * s), max(3, 24 * s * zl / z), fill=col_d, w=max(1.5, 3 * s))
    # the body between, foreshortened
    sh_l, sh_r = at(-.24, .05, z), at(.24, .05, z)
    hp = at(0, -.05, zl)
    poly(d, c, [sh_l, sh_r, (hp[0] + 30 * s, hp[1]), (hp[0] - 30 * s, hp[1])], col_d, w=max(2, 4 * s))
    # arms braced on the side walls, the hands spread on the bricks
    for side in (-1, 1):
        q = ph + (math.pi if side > 0 else 0)
        dy = math.sin(q) * .12
        sh = at(side * .24, .05, z)
        el = at(side * .62, .32 + dy * .4, z * .9)
        hand = at(side * 1.0, .18 + dy, z * .95)
        limb(d, c, sh, el, max(3, 36 * s), col)
        limb(d, c, el, hand, max(3, 30 * s), col)
        circ(d, c, el[0], el[1], max(2, 19 * s), fill=col, w=max(1.5, 4 * s))
        for f_ in range(4):
            a = math.radians((f_ - 1.5) * 24)
            tip = (hand[0] - side * 6 * s, hand[1] + math.sin(a) * 64 * s)
            line(d, c, [hand, tip], w=max(2.5, 14 * s), fill=OUT)
            line(d, c, [hand, tip], w=max(1.5, 9 * s), fill=col)
        circ(d, c, hand[0], hand[1], max(2, 18 * s), fill=col, w=max(1.5, 4 * s))
    # the head, nearest, face down at us; the beard hanging towards the lens
    hx, hy = at(0, .1, z * 1.05)
    hr = .17 * 640 * z
    circ(d, c, hx, hy, hr, fill=shade(col, 1.12), w=max(2, 5 * s))
    for side in (-1, 1):
        ell(d, c, hx + side * hr * .36, hy - hr * .18, hr * .2, hr * .15, fill=(16, 14, 16), w=0)
        circ(d, c, hx + side * hr * .36 + hr * .04, hy - hr * .2, max(1.0, hr * .04), fill=(236, 236, 226), w=0)
    for i in range(16):  # a shaggy grey beard, strands pointing at us
        a = math.pi * (.15 + .7 * i / 15)
        r0 = hr * .45
        p0 = (hx + math.cos(a) * r0 * 1.2, hy + hr * .25 + math.sin(a) * r0 * .5)
        p1 = (hx + math.cos(a) * hr * 1.35 + math.sin(t * 1.4 + i) * 3 * s, hy + hr * .35 + math.sin(a) * hr * 1.05)
        line(d, c, [p0, p1], w=max(2.5, 20 * s), fill=OUT)
        line(d, c, [p0, p1], w=max(1.5, 14 * s), fill=(84, 82, 78) if i % 2 else (64, 62, 60))


SETS = {"lroom": (lroom, lroom_front, lroom_top), "xhall": (xhall, None, xhall_top), "tracker": (tracker, None),
        "flue": (flue, None)}
WORLD = {"lroom": lcam}
LIGHTS = {"lroom": actor_light}


def _xhall_cam(kw):
    from . import sets_paper as sp
    return sp._cam(kw)


def _xhall_light(kw):
    from . import sets_paper as sp
    L = sp.hall_light(kw)
    return lambda x, y, z: L.mul(x, y, z)


WORLD["xhall"] = _xhall_cam
LIGHTS["xhall"] = _xhall_light
