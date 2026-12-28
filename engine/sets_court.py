"""'Not Me' (ep029): Grandma's old apartment building and the one facing it across a snowy courtyard. One 3D world.

World (metres, y up, courtyard snow at y = 0):
  Grandma's building: front wall z = 0 facing +z, x -12..12, four floors (0, 3, 6, 9), roof 12. Nico's spare room is on the
  third floor: x -2..2, z -4..0, floor y = 6.0, ceiling 8.6, window NW (x -0.7..0.7, y 6.85..8.15). The bed stands against the
  right wall (x .55..2, z -3.7..-1.6) on legs, 0.32 m of dark space under it; the wall socket is under the bed (SOCKET); the cord
  of the little window lights runs along the floor from the window to it.
  Mr. Webb's building: front wall z = 18 facing -z. His third-floor windows: WL (lit living room, the big Christmas bulbs
  around its frame) and WR (his dark bedroom). Rooms behind them z 18..21.
Set `court`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  morse   {"text", "unit", "t0", "loop", "gap", "pre"} = the big bulbs round Mr. Webb's window blink this (engine/morse.py);
          without it `wlights` 0..1 is a steady level.   wlamp 0..1 = the lamp in his living room;  wdark 0..1 = bedroom glow
  nmorse  the same for the little lights round Nico's own window (`nlights` steady level);  lamp 0..1 = his bedside lamp
  phone   [x, y, z, k] = his phone's light;  snowfall 0..1;  plug 0..1 = how far the plug sits in the socket (1 = in)
Top layer: grab = {"k"} (one long hand grips the lens from under the bed), black 0..1 (the room light dies).
Overlay type "morse" (scene.draw_overlay): the letters being decoded, in sync with the same spec.
"""
import math
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import morse as M
from . import props

FLOOR, CEIL = 6.0, 8.6
RX0, RX1, RZ0, RZ1 = -2.0, 2.0, -4.0, 0.0
NW = (-0.7, 0.7, 6.85, 8.15)
WZ = 18.0
WL = (-1.3, 0.1, 6.85, 8.15)
WR = (1.1, 2.5, 6.85, 8.15)
BED = (0.55, 2.0, -3.7, -1.6)        # x0, x1, z0, z1
BED_CLR = 0.32                         # free height under the bed frame
SOCKET = (1.995, 6.2, -1.45)
BRICK = (128, 70, 58)
BRICK2 = (150, 118, 92)
SNOW = (226, 232, 246)
TRIM = (210, 204, 190)
WALLP = (150, 152, 126)
CARPET = (110, 86, 72)
BULBS = ((255, 70, 60), (70, 220, 110), (80, 140, 255), (255, 170, 50), (255, 230, 90))


def ccam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 7.5), kw.get("ez", -1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 7.5), kw.get("tz", 18.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def _lt():
    from .scene import CUR
    return CUR.get("lt", 0.0)


def wk(kw):
    """Brightness of Mr. Webb's big bulbs now."""
    if kw.get("morse"):
        return M.level(kw["morse"], _lt())
    return kw.get("wlights", 1.0)


def nk(kw):
    if kw.get("nmorse"):
        return M.level(kw["nmorse"], _lt())
    return kw.get("nlights", 1.0)


def in_room(x, y, z):
    return RX0 - .05 <= x <= RX1 + .05 and RZ0 - .05 <= z <= RZ1 + .05 and FLOOR - .4 <= y <= CEIL + .1


def in_webb(x, y, z):
    return -2.6 <= x <= 3.8 and WZ - .05 <= z <= 21.1 and FLOOR - .4 <= y <= CEIL + .1


def under_bed(x, y, z):
    return BED[0] - .02 <= x <= BED[1] + .05 and BED[2] - .05 <= z <= BED[3] + .02 and y < FLOOR + BED_CLR


def out_light(kw):
    w = wk(kw)
    L = [(5.2, 4.3, 9.0, .8 * kw.get("post", 1.0), (1.05, .8, .5), 5.0),
         (-.6, 7.5, 17.3, .55 * w, (1.0, .75, .55), 2.4),
         (0.0, 7.4, -.3, .3 + .2 * kw.get("lamp", 1.0), (1.0, .85, .6), 1.6)]
    return Lamps((.30, .36, .54), L)


def room_light(kw):
    lk, n = kw.get("lamp", 1.0) * (1 - kw.get("black", 0.0)), nk(kw)
    L = [(-1.7, 6.9, -3.5, .7 * lk, (1.1, .86, .58), 2.6),
         (0.0, 7.5, -.15, .45 * n, (1.1, .86, .66), 1.9),
         (0.0, 7.4, .4, .22 * (1 - kw.get("black", 0.0)), (.6, .7, 1.0), 2.0)]
    ph = kw.get("phone")
    if ph and ph[3] > 0:
        L.append((ph[0], ph[1], ph[2], ph[3], (.95, 1.0, 1.1), .9))
    amb = .12 + .26 * lk
    return Lamps((amb, amb * .95, amb * 1.1), L)


def webb_light(kw):
    lk = kw.get("wlamp", 1.0)
    return Lamps((.1 + .08 * kw.get("wdark", 1.0), .1 + .08 * kw.get("wdark", 1.0), .14 + .1 * kw.get("wdark", 1.0)),
                 [(-2.0, 7.0, 20.4, .9 * lk, (1.1, .85, .55), 2.4), (-.6, 7.5, 18.2, .5 * wk(kw), (1.0, .7, .6), 1.5)])


def actor_light(kw):
    Lo, Lr, Lw = out_light(kw), room_light(kw), webb_light(kw)

    def f(x, y, z):
        if in_room(x, y - 1.0, z):
            m = Lr.mul(x, y, z)
            if under_bed(x, y - 1.15, z):  # the dark under the bed: only the phone (and the blinking) reach in
                ph = kw.get("phone")
                b = .22 + .3 * nk(kw)
                if ph and ph[3] > 0:
                    dd = math.dist((x, y - 1.1, z), ph[:3])
                    b += ph[3] * 1.05 / (1 + (dd / .9) ** 2)
                m = tuple(min(1.1, q * b * 1.6) for q in m)
            return m
        if in_webb(x, y - 1.0, z):
            return Lw.mul(x, y, z)
        return Lo.mul(x, y, z)
    return f


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


# ------------------------------------------------------------------ outside
def _sky(P, d, c, t):
    rect(d, c, -900, -1500, W + 900, H + 1500, fill=(24, 26, 44), w=0)
    if abs(P.f[1]) > .97:
        return
    for i in range(70):
        q = (-30 + _h(i, 1) * 60, 13 + _h(i, 2) * 30, -10 + _h(i, 3) * 50)
        if P.depth(*q) > 1:
            sx, sy = P.p(*q)
            circ(d, c, sx, sy, .9 + _h(i, 4) * 1.1, fill=(200, 206, 230), w=0)


def _ground(P, d, c, L, kw):
    def pat(u, v):
        if -1.0 < u < 1.0 and 0 < v < 18:  # the shovelled path across the courtyard
            return (170, 176, 196)
        return SNOW
    _grid(P, d, c, L, SNOW, "y", 0, -12, 12, 0, 18, 24, 18, pat=pat)


def _window_glass(P, d, c, L, x0, x1, y0, y1, z, col, nz):
    _q(P, d, c, None, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col, w=1.4)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    P.seg(d, c, (xm, y0, z + nz * .01), (xm, y1, z + nz * .01), w=max(1.2, P.F * .04 / max(1, P.depth(xm, ym, z))), fill=L.tone(TRIM, xm, ym, z))


def _frame(P, d, c, L, x0, x1, y0, y1, z, nz, sill=True):
    e = nz * .02
    for a, b, g, h in ((x0 - .1, x1 + .1, y0 - .1, y0), (x0 - .1, x1 + .1, y1, y1 + .1), (x0 - .1, x0, y0, y1), (x1, x1 + .1, y0, y1)):
        _q(P, d, c, L, [(a, g, z + e), (b, g, z + e), (b, h, z + e), (a, h, z + e)], TRIM, w=1.2)
    if sill:
        zz = (z, z + nz * .16)
        _box(P, d, c, L, x0 - .16, y0 - .16, min(zz), x1 + .16, y0 - .08, max(zz), TRIM, w=1.2)
        zz = (z, z + nz * .14)
        _box(P, d, c, L, x0 - .14, y0 - .08, min(zz), x1 + .14, y0 - .02, max(zz), SNOW, w=1.0)


GB_COLS = (-9.0, -6.0, -3.0, 0.0, 3.0, 6.0, 9.0)
WB_COLS = (-9.0, -6.0, -3.6, -.6, 1.8, 5.0, 8.4)


def _deco(P, d, c, L, cx, fy, z, nz, seed, t):
    """Another flat's window: dark, a warm lamp, a wreath or a steady string of little lights."""
    x0, x1, y0, y1 = cx - .7, cx + .7, fy + .85, fy + 2.15
    r = _h(seed, 9)
    col = (36, 40, 58) if r < .45 else (150, 110, 70) if r < .75 else (110, 84, 64)
    _window_glass(P, d, c, L, x0, x1, y0, y1, z, col, nz)
    _frame(P, d, c, L, x0, x1, y0, y1, z, nz)
    if r > .5 and _h(seed, 3) < .5:  # a steady string of lights (they never blink)
        n = 16
        for i in range(n):
            u = i / (n - 1)
            q = (x0 + (x1 - x0) * u, y1 - .06 - .08 * math.sin(u * math.pi), z + nz * .03)
            if P.depth(*q) > 1:
                sx, sy = P.p(*q)
                rr = max(.8, P.F * .018 / P.depth(*q))
                circ(d, c, sx, sy, rr, fill=BULBS[(i + seed) % 5], w=0)
    elif r < .3 and _h(seed, 4) < .5:  # a wreath
        q = ((x0 + x1) / 2, (y0 + y1) / 2 + .1, z + nz * .04)
        if P.depth(*q) > 1:
            sx, sy = P.p(*q)
            rr = P.F * .22 / P.depth(*q)
            circ(d, c, sx, sy, rr, fill=None, outline=L.tone((40, 100, 60), *q), w=max(1.5, rr * .35))
            circ(d, c, sx, sy + rr, rr * .22, fill=L.tone((190, 40, 40), *q), w=1)


def _brick(u, v):
    row = int(v / .25)
    return BRICK if (int((u + (row % 2) * .2) / .4) + row) % 5 else shade(BRICK, .9)


def _facade(P, d, c, L, t, z, nz, cols, skip, kw):
    holes = [(cx - .7, cx + .7, fy + .85, fy + 2.15) for cx in cols for fy in (0, 3, 6, 9)]
    _grid(P, d, c, L, BRICK, "z", z, -12, 12, 0, 12, 24, 24, holes=holes, pat=_brick)
    for fy in (3, 6, 9, 12):  # stone bands
        _q(P, d, c, L, [(-12, fy - .08, z + nz * .03), (12, fy - .08, z + nz * .03), (12, fy + .06, z + nz * .03), (-12, fy + .06, z + nz * .03)], BRICK2, w=1.0)
    for i, cx in enumerate(cols):
        for j, fy in enumerate((0, 3, 6, 9)):
            if (cx, fy) in skip:
                continue
            _deco(P, d, c, L, cx, fy, z, nz, i * 7 + j * 3 + (1 if nz > 0 else 50), t)
    # the roof edge with snow
    _box(P, d, c, L, -12.2, 12, min(z, z + nz * .3), 12.2, 12.25, max(z, z + nz * .3), (90, 80, 76), w=1.2)
    _box(P, d, c, L, -12.2, 12.25, min(z, z + nz * .3), 12.2, 12.4, max(z, z + nz * .3), SNOW, w=1.0)


def _side_walls(P, d, c, L):
    for xx, sg in ((-12, 1), (12, -1)):
        if (P.pos[0] - xx) * sg > 0:
            _grid(P, d, c, L, shade(BRICK, .85), "x", xx, 0, 18, 0, 12, 9, 12, pat=lambda u, v: shade(_brick(u, v), .85))


def _tree(P, d, c, L, x, z):
    if P.depth(x, 2, z) < .5:
        return
    P.seg(d, c, (x, 0, z), (x, 3.2, z), w=max(2, P.F * .18 / P.depth(x, 1.5, z)), fill=L.tone((60, 48, 44), x, 1.5, z))
    for i in range(7):
        a = _h(i, 11) * 6.28
        y0 = 1.8 + i * .25
        e = (x + math.cos(a) * (1.0 + _h(i, 12)), y0 + .9 + _h(i, 13) * .8, z + math.sin(a) * (1.0 + _h(i, 12)))
        if P.depth(*e) > .3:
            P.seg(d, c, (x, y0, z), e, w=max(1.2, P.F * .06 / P.depth(x, y0, z)), fill=L.tone((60, 48, 44), x, y0, z))
            P.seg(d, c, (x, y0 + .03, z), (e[0], e[1] + .03, e[2]), w=max(1.0, P.F * .025 / P.depth(x, y0, z)), fill=L.tone(SNOW, x, y0, z))


def _post(P, d, c, L, x, z, kw):
    _box(P, d, c, L, x - .06, 0, z - .06, x + .06, 4.2, z + .06, (40, 42, 50), w=1.2)
    q = (x, 4.3, z)
    if P.depth(*q) > .5:
        sx, sy = P.p(*q)
        r = P.F * .2 / P.depth(*q)
        glow(d, c, circle=(sx, sy, r * 5), col=(255, 200, 130), alpha=.22, blur=r * 2)
        circ(d, c, sx, sy, r, fill=(255, 228, 170), w=1.2)


def _bench(P, d, c, L, x, z):
    _box(P, d, c, L, x - .9, .42, z - .25, x + .9, .5, z + .25, (100, 76, 56), w=1.2)
    _box(P, d, c, L, x - .9, .5, z - .23, x + .9, .58, z + .23, SNOW, w=1.0)
    for xx in (x - .75, x + .75):
        _box(P, d, c, L, xx - .04, 0, z - .2, xx + .04, .42, z + .2, (40, 40, 46), w=1.0)


def _bulb(P, d, c, q, col, k, r):
    if P.depth(*q) < .2:
        return
    sx, sy = P.p(*q)
    rr = max(1.0, P.F * r / P.depth(*q))
    if k > .02:
        glow(d, c, circle=(sx, sy, rr * 4.5), col=col, alpha=.32 * k, blur=rr * 1.6)
    ell(d, c, sx, sy, rr * .8, rr, fill=mix(shade(col, .28), mix(col, (255, 255, 240), .35), k), w=max(1.0, rr * .18))


def _webb_bulbs(P, d, c, kw, t):
    x0, x1, y0, y1 = WL
    k = wk(kw)
    z = WZ - .06
    pts = []
    m = .14
    for i in range(8):
        pts.append((x0 - m + (x1 - x0 + 2 * m) * i / 7, y1 + m))
    for i in range(1, 6):
        pts.append((x1 + m, y1 + m - (y1 - y0 + 2 * m) * i / 6))
    for i in range(8):
        pts.append((x1 + m - (x1 - x0 + 2 * m) * i / 7, y0 - m))
    for i in range(1, 6):
        pts.append((x0 - m, y0 - m + (y1 - y0 + 2 * m) * i / 6))
    # the wire
    wire = [P.p(x, y, z + .01) for x, y in pts] + [P.p(*pts[0], z + .01)]
    if all(P.depth(x, y, z) > .2 for x, y in pts):
        line(d, c, wire, w=max(1.0, P.F * .01 / P.depth(0, 7.5, z)), fill=(30, 50, 34))
    if k > .02:  # the wall and the snow on the sill light up in the bulbs' colours
        g = [P.p(x0 - .5, y0 - .5, z), P.p(x1 + .5, y0 - .5, z), P.p(x1 + .5, y1 + .5, z), P.p(x0 - .5, y1 + .5, z)]
        glow(d, c, g, col=(255, 150, 110), alpha=.16 * k, blur=P.F * .2 / max(1, P.depth(0, 7.5, z)))
    for i, (x, y) in enumerate(pts):
        _bulb(P, d, c, (x, y, z), BULBS[i % 5], k, .055)


def _webb_rooms(P, d, c, kw, cast):
    """The two rooms behind his windows (drawn before the facade: only the windows show them)."""
    Lw = webb_light(kw)
    for (a, b) in ((-2.6, .6), (.6, 3.8)):
        _grid(P, d, c, Lw, (150, 140, 120), "z", 21, a, b, FLOOR, CEIL, 4, 3)
        _grid(P, d, c, Lw, (120, 96, 76), "y", FLOOR, a, b, WZ, 21, 4, 3)
        _grid(P, d, c, Lw, (170, 164, 150), "y", CEIL, a, b, WZ, 21, 4, 3)
    _grid(P, d, c, Lw, (140, 130, 112), "x", .6, WZ, 21, FLOOR, CEIL, 3, 3)
    _grid(P, d, c, Lw, (140, 130, 112), "x", -2.6, WZ, 21, FLOOR, CEIL, 3, 3)
    _grid(P, d, c, Lw, (140, 130, 112), "x", 3.8, WZ, 21, FLOOR, CEIL, 3, 3)
    # living room: lamp, armchair, his old radio on a shelf, a framed photo
    lk = kw.get("wlamp", 1.0)
    _box(P, d, c, Lw, -2.5, FLOOR, 20.2, -1.6, FLOOR + .6, 20.9, (120, 70, 50), w=1.2)
    _box(P, d, c, Lw, -2.5, FLOOR + .6, 20.6, -1.6, FLOOR + 1.3, 20.9, (120, 70, 50), w=1.2)
    _box(P, d, c, Lw, -.9, FLOOR + 1.0, 20.7, .3, FLOOR + 1.06, 21, (110, 84, 60), w=1.0)
    _box(P, d, c, Lw, -.7, FLOOR + 1.06, 20.75, -.1, FLOOR + 1.36, 21, (70, 72, 66), w=1.0)
    for i in range(3):
        q = (-.6 + i * .2, FLOOR + 1.2, 20.74)
        if P.depth(*q) > .3:
            circ(d, c, *P.p(*q), max(1, P.F * .03 / P.depth(*q)), fill=(220, 200, 120) if i == 1 else (200, 200, 190), w=1)
    q = (-2.0, FLOOR + 1.6, 20.6)
    _box(P, d, c, Lw, -2.03, FLOOR, 20.57, -1.97, FLOOR + 1.45, 20.63, (60, 50, 40), w=1.0)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .16 / P.depth(*q)
        poly(d, c, [(sx - r, sy + r * .5), (sx + r, sy + r * .5), (sx + r * .55, sy - r * .6), (sx - r * .55, sy - r * .6)], mix((90, 80, 60), (250, 210, 150), lk), w=1.2)
        if lk > .05:
            glow(d, c, circle=(sx, sy, r * 4), col=(255, 210, 150), alpha=.3 * lk, blur=r * 1.5)
    # bedroom: a wardrobe, the end of a bed
    _box(P, d, c, Lw, 2.9, FLOOR, 20.3, 3.7, FLOOR + 2.1, 20.95, (90, 66, 50), w=1.2)
    _box(P, d, c, Lw, .8, FLOOR, 19.6, 2.0, FLOOR + .5, 20.95, (180, 176, 168), w=1.2)
    for fn in cast:
        fn()


def _webb_facade(P, d, c, L, t, kw, cast):
    if P.pos[2] < WZ:
        _webb_rooms(P, d, c, kw, [q[3] for q in cast if in_webb(q[0], q[1] + .5, q[2])])
        x0, x1, y0, y1 = WL
        glass = [(x0, y0, WZ), (x1, y0, WZ), (x1, y1, WZ), (x0, y1, WZ)]
        for (a, b, g, h) in (WL, WR):
            glow(d, c, [P.p(a, g, WZ - .01), P.p(b, g, WZ - .01), P.p(b, h, WZ - .01), P.p(a, h, WZ - .01)], col=(150, 170, 210), alpha=.07, blur=1)
        _facade(P, d, c, L, t, WZ, -1, WB_COLS, {(-.6, 6), (1.8, 6)}, kw)
        for (a, b, g, h) in (WL, WR):
            xm = (a + b) / 2
            P.seg(d, c, (xm, g, WZ - .01), (xm, h, WZ - .01), w=max(1.2, P.F * .04 / max(1, P.depth(xm, 7.5, WZ))), fill=L.tone(TRIM, xm, 7.5, WZ))
            _frame(P, d, c, L, a, b, g, h, WZ, -1)
        _webb_bulbs(P, d, c, kw, t)


def _nico_window_lights(P, d, c, kw, z, inside):
    """The little string of lights round Nico's window (Grandma put them up). z = where they hang."""
    x0, x1, y0, y1 = NW
    k = nk(kw)
    m = .06
    pts = []
    for i in range(12):
        pts.append((x0 - m + (x1 - x0 + 2 * m) * i / 11, y1 + m - .03 * math.sin(i / 11 * math.pi)))
    for i in range(1, 10):
        pts.append((x1 + m, y1 + m - (y1 - y0 + 2 * m) * i / 9))
    for i in range(1, 10):
        pts.append((x0 - m, y1 + m - (y1 - y0 + 2 * m) * i / 9))
    ok = all(P.depth(x, y, z) > .1 for x, y in pts)
    if not ok:
        return
    for seq in (pts[:12], [pts[11]] + pts[12:21], [pts[0]] + pts[21:]):
        line(d, c, [P.p(x, y, z) for x, y in seq], w=max(1.0, P.F * .006 / max(.3, P.depth(0, 7.5, z))), fill=(40, 60, 44))
    for i, (x, y) in enumerate(pts):
        _bulb(P, d, c, (x, y, z), BULBS[(i * 2) % 5], k, .022)


def _gb_facade(P, d, c, L, t, kw, cast):
    if P.pos[2] > 0:
        _room(P, d, c, t, kw, cast, from_out=True)
        _facade(P, d, c, L, t, 0.0, 1, GB_COLS, {(0.0, 6)}, kw)
        x0, x1, y0, y1 = NW
        _frame(P, d, c, L, x0, x1, y0, y1, 0.0, 1)
        glow(d, c, [P.p(x0, y0, .01), P.p(x0 + .5, y0, .01), P.p(x0 + .2, y1, .01), P.p(x0, y1, .01)], col=(255, 240, 220), alpha=.05, blur=2)


# ------------------------------------------------------------------ Nico's spare room at Grandma's
def _room(P, d, c, t, kw, cast, from_out=False):
    L = room_light(kw)
    x0, x1, y0, y1 = NW

    def wp(u, v):  # old striped wallpaper, a wood skirting board
        if v < FLOOR + .12:
            return (120, 92, 70)
        return WALLP if int(u / .18) % 2 else shade(WALLP, .93)
    _grid(P, d, c, L, CARPET, "y", FLOOR, RX0, RX1, RZ0, RZ1, 12, 12)
    _grid(P, d, c, L, (210, 204, 190), "y", CEIL, RX0, RX1, RZ0, RZ1, 8, 8)
    _grid(P, d, c, L, WALLP, "z", RZ0, RX0, RX1, FLOOR, CEIL, 16, 8, pat=wp)
    _grid(P, d, c, L, WALLP, "x", RX0, RZ0, RZ1, FLOOR, CEIL, 16, 8, pat=lambda u, v: wp(u, v))
    _grid(P, d, c, L, WALLP, "x", RX1, RZ0, RZ1, FLOOR, CEIL, 16, 8, pat=lambda u, v: wp(u, v))
    if not from_out:
        _grid(P, d, c, L, WALLP, "z", RZ1, RX0, RX1, FLOOR, CEIL, 16, 8, holes=[(x0, x1, y0, y1)], pat=wp)
    _cord(P, d, c, L, kw, "out")
    items = []
    items.append((P.depth(-1.7, FLOOR + .6, -3.5), lambda: _nightstand(P, d, c, L, kw)))
    items.append((P.depth(-1.75, FLOOR + .6, -1.6), lambda: _dresser(P, d, c, L, kw)))
    # a picture of Grandma's late husband on the back wall, a radiator under the window
    _q(P, d, c, L, [(-.5, 7.2, RZ0 + .01), (.3, 7.2, RZ0 + .01), (.3, 7.9, RZ0 + .01), (-.5, 7.9, RZ0 + .01)], (120, 90, 50), w=1.4)
    _q(P, d, c, L, [(-.42, 7.28, RZ0 + .015), (.22, 7.28, RZ0 + .015), (.22, 7.82, RZ0 + .015), (-.42, 7.82, RZ0 + .015)], (170, 160, 140), w=1.0)
    bed_cast = [q[3] for q in cast if under_bed(q[0], q[1], q[2])]
    others = [q for q in cast if not under_bed(q[0], q[1], q[2])]
    items.append((P.depth(1.3, FLOOR + .5, -2.6) if not (BED[0] < P.pos[0] < BED[1] and BED[2] < P.pos[2] < BED[3]) else 1e3,
                  lambda: _bed(P, d, c, L, kw, bed_cast)))
    if not from_out:
        items.append((P.depth(0, 7.5, -.05) + 50, lambda: _win_inside(P, d, c, t, L, kw)))
    else:
        items.append((P.depth(0, 7.5, -.1) + 50, lambda: _win_from_out_lights(P, d, c, kw)))
    for q in others:
        items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    _q(P, d, c, L, [(x0 + .05, FLOOR + .12, -.08), (x1 - .05, FLOOR + .12, -.08), (x1 - .05, FLOOR + .7, -.08), (x0 + .05, FLOOR + .7, -.08)], (200, 196, 186), w=1.2)
    for i in range(7):
        xx = x0 + .15 + i * .18
        P.seg(d, c, (xx, FLOOR + .14, -.09), (xx, FLOOR + .68, -.09), w=max(1.0, P.F * .015 / max(.3, P.depth(xx, 6.4, 0))), fill=L.tone((150, 146, 138), xx, 6.4, 0))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    return L


def _win_from_out_lights(P, d, c, kw):
    _nico_window_lights(P, d, c, kw, -.05, False)


def _socket(P, d, c, L, kw):
    x, y, z = SOCKET
    if P.pos[0] > x:
        return
    pts = [(x - .005, y - .06, z - .045), (x - .005, y - .06, z + .045), (x - .005, y + .06, z + .045), (x - .005, y + .06, z - .045)]
    if all(P.depth(*q) > .05 for q in pts):
        P.quad(d, c, pts, L.tone((226, 220, 206), x, y, z, k=.8), w=max(1.0, P.F * .004 / max(.2, P.depth(x, y, z))))
        for dz in (-.012, .012):
            for yy in (y + .025, y - .025):
                a, b = P.p(x - .006, yy - .008, z + dz), P.p(x - .006, yy + .008, z + dz)
                line(d, c, [a, b], w=max(1.0, P.F * .004 / max(.2, P.depth(x, y, z))), fill=(30, 30, 30))


def plug_pos(kw):
    """Where the plug of the window lights is (pulled out by `plug` 1 = in, 0 = out 6 cm)."""
    k = kw.get("plug", 1.0)
    x, y, z = SOCKET
    return (x - .02 - .07 * (1 - k), y - .025, z)


def under_light(kw):
    """The dark under the bed: a little of the room, the blinking window lights, the phone."""
    ph = kw.get("phone")
    L = [(0.0, 6.3, -.3, .35 * nk(kw), (1.1, .7, .7), 1.6)]
    if ph and ph[3] > 0:
        L.append((ph[0], ph[1], ph[2], ph[3] * 1.1, (.95, 1.0, 1.1), .9))
    a = .12 + .12 * kw.get("lamp", 1.0) * (1 - kw.get("black", 0.0)) + .14 * nk(kw)
    return Lamps((a, a * .95, a * 1.1), L)


def _cord(P, d, c, L, kw, part="all"):
    """The cord: from the window's bottom right corner down the wall, along the floor to the corner, then along the right wall
    under the bed to the socket."""
    px, py, pz = plug_pos(kw)
    pts = [(NW[1] + .04, NW[2] + .02, -.03), (NW[1] + .12, FLOOR + .7, -.03), (NW[1] + .14, FLOOR + .01, -.04),
           (RX1 - .04, FLOOR + .01, -.05), (RX1 - .04, FLOOR + .01, -1.2), (RX1 - .05, FLOOR + .01, pz + .25), (px - .05, py - .01, pz + .08),
           (px - .03, py, pz)]
    segs = list(zip(pts, pts[1:]))
    if part == "out":
        segs = segs[:4]
    elif part == "in":
        segs = segs[4:]
    for a, b in segs:
        if P.depth(*a) > .05 and P.depth(*b) > .05:
            dep = max(.12, min(P.depth(*a), P.depth(*b)))
            P.seg(d, c, a, b, w=max(1.0, P.F * .012 / dep) + 1.5, fill=OUT)
            P.seg(d, c, a, b, w=max(1.0, P.F * .012 / dep), fill=L.tone((60, 90, 62), *a))
    if part == "out":
        return
    # the plug body
    q0, q1 = (px - .03, py - .015, pz - .02), (px + .015, py + .015, pz + .02)
    if P.depth(*q0) > .05:
        _box(P, d, c, L, q0[0], q0[1], q0[2], q1[0], q1[1], q1[2], (236, 232, 222), w=max(.8, P.F * .003 / max(.2, P.depth(*q0))))
        if kw.get("plug", 1.0) < .98:  # the shiny prongs show when it is pulled out
            for dz in (-.008, .008):
                P.seg(d, c, (px + .015, py, pz + dz), (px + .015 + .04 * (1 - kw.get("plug", 1.0)), py, pz + dz),
                      w=max(1.0, P.F * .004 / max(.2, P.depth(*q0))), fill=(210, 190, 110))


def _nightstand(P, d, c, L, kw):
    _box(P, d, c, L, -1.98, FLOOR, -3.95, -1.4, FLOOR + .6, -3.3, (120, 84, 60), w=1.4)
    lk = kw.get("lamp", 1.0) * (1 - kw.get("black", 0.0))
    _box(P, d, c, L, -1.74, FLOOR + .6, -3.66, -1.64, FLOOR + .9, -3.56, (190, 170, 120), w=1.0)
    q = (-1.69, FLOOR + 1.0, -3.61)
    if P.depth(*q) > .2:
        sx, sy = P.p(*q)
        r = P.F * .14 / P.depth(*q)
        poly(d, c, [(sx - r, sy + r * .6), (sx + r, sy + r * .6), (sx + r * .55, sy - r * .55), (sx - r * .55, sy - r * .55)], mix((120, 100, 80), (250, 220, 170), lk), w=1.2)
        if lk > .05:
            glow(d, c, circle=(sx, sy, r * 3), col=(255, 210, 150), alpha=.28 * lk, blur=r)


def _dresser(P, d, c, L, kw):
    _box(P, d, c, L, -1.98, FLOOR, -2.3, -1.45, FLOOR + 1.0, -.9, (130, 96, 70), w=1.4)
    for yy in (FLOOR + .2, FLOOR + .5, FLOOR + .8):
        P.seg(d, c, (-1.44, yy, -1.9), (-1.44, yy, -1.3), w=max(1.0, P.F * .01 / max(.3, P.depth(-1.44, yy, -1.6))), fill=(90, 64, 46))


def _bed(P, d, c, L, kw, under_cast):
    x0, x1, z0, z1 = BED
    cam_low = in_room(*P.pos) and P.pos[1] < FLOOR + BED_CLR + .02
    ty = FLOOR + BED_CLR
    # the dark under the bed (a soft shadow on the carpet)
    sh = [(x0 - .05, FLOOR + .003, z0), (x1, FLOOR + .003, z0), (x1, FLOOR + .003, z1 + .05), (x0 - .05, FLOOR + .003, z1 + .05)]
    if all(P.depth(*q) > .03 for q in sh):
        glow(d, c, [P.p(*q) for q in sh], col=(18, 14, 16), alpha=.72, blur=P.F * .05 / max(.3, P.depth(1.2, FLOOR, -2.6)))
    # the wall behind it, deeper in shadow (under the frame)
    wpts = [(x1 - .004, FLOOR, z0), (x1 - .004, FLOOR, z1), (x1 - .004, ty, z1), (x1 - .004, ty, z0)]
    if P.pos[0] < x1 and all(P.depth(*q) > .03 for q in wpts):
        glow(d, c, [P.p(*q) for q in wpts], col=(20, 16, 18), alpha=.55, blur=1)
    Lu = under_light(kw)
    _socket(P, d, c, Lu, kw)
    _cord(P, d, c, Lu, kw, "in")
    legs = [(x0 + .04, z0 + .04), (x1 - .04, z0 + .04), (x0 + .04, z1 - .04), (x1 - .04, z1 - .04)]
    legs.sort(key=lambda q: -P.depth(q[0], FLOOR + .1, q[1]))

    def leg(q):
        _box(P, d, c, L, q[0] - .04, FLOOR, q[1] - .04, q[0] + .04, ty, q[1] + .04, (96, 66, 48), w=1.2)

    def frame_and_top():
        _box(P, d, c, L, x0, ty, z0, x1, ty + .14, z1, (120, 84, 60), w=1.4)
        _box(P, d, c, L, x0 + .02, ty + .14, z0 + .02, x1 - .02, ty + .36, z1 - .02, (236, 232, 222), w=1.4)
        _box(P, d, c, L, x0 - .03, ty + .26, z0 + .5, x1, ty + .42, z1 + .03, (150, 60, 66), w=1.4)  # quilt
        if P.pos[0] < x0:  # the quilt hangs down the open side
            _q(P, d, c, L, [(x0 - .03, ty + .06, z0 + .5), (x0 - .03, ty + .06, z1 + .03), (x0 - .03, ty + .28, z1 + .03), (x0 - .03, ty + .28, z0 + .5)], shade((150, 60, 66), .85), w=1.2)
        _box(P, d, c, L, x0 + .15, ty + .36, z0 + .08, x1 - .15, ty + .5, z0 + .45, (240, 240, 236), w=1.2)  # pillow
        _box(P, d, c, L, x0 - .02, FLOOR, z0 - .08, x1, ty + .8, z0, (110, 76, 56), w=1.4)  # headboard

    def underside():  # slats seen from below
        for i in range(8):
            zz = z0 + .12 + i * (z1 - z0 - .24) / 7
            _box(P, d, c, Lu, x0 + .05, ty - .03, zz - .04, x1 - .05, ty, zz + .04, (58, 44, 36), w=1.0)
    if cam_low:
        _q(P, d, c, Lu, [(x0, ty, z0), (x1, ty, z0), (x1, ty, z1), (x0, ty, z1)], (120, 100, 90), w=0)
        underside()
        far = [q for q in legs if P.depth(q[0], FLOOR + .1, q[1]) > P.depth(1.25, FLOOR + .1, -2.6)]
        near = [q for q in legs if q not in far]
        for q in far:
            leg(q)
        for fn in under_cast:
            fn()
        for q in near:
            leg(q)
        frame_and_top()
    else:
        for q in legs[:2]:
            leg(q)
        for fn in under_cast:
            fn()
        for q in legs[2:]:
            leg(q)
        frame_and_top()


def _win_inside(P, d, c, t, L, kw):
    x0, x1, y0, y1 = NW
    z = -.02
    for a, b, g, h in ((x0 - .1, x1 + .1, y0 - .1, y0), (x0 - .1, x1 + .1, y1, y1 + .1), (x0 - .1, x0, y0, y1), (x1, x1 + .1, y0, y1)):
        _q(P, d, c, L, [(a, g, z), (b, g, z), (b, h, z), (a, h, z)], (236, 232, 222), w=1.4)
    xm = (x0 + x1) / 2
    P.seg(d, c, (xm, y0, z), (xm, y1, z), w=max(1.2, P.F * .03 / max(.2, P.depth(xm, 7.5, z))), fill=L.tone((236, 232, 222), xm, 7.5, z))
    _box(P, d, c, L, x0 - .16, y0 - .06, -.2, x1 + .16, y0, 0, (236, 232, 222), w=1.4)
    # lace curtains pulled to the sides
    for xa, xb in ((x0 - .45, x0 - .03), (x1 + .03, x1 + .45)):
        for i in range(5):
            a, b = xa + (xb - xa) * i / 5, xa + (xb - xa) * (i + 1) / 5
            zz = -.1 - .04 * (i % 2)
            _q(P, d, c, L, [(a, y0 - .35, zz), (b, y0 - .35, zz), (b, y1 + .2, zz), (a, y1 + .2, zz)], (226, 222, 214) if i % 2 else (210, 206, 198), w=1.0)
    _nico_window_lights(P, d, c, kw, -.06, True)


# ------------------------------------------------------------------ the set
def court(d, c, t=0.0, _cast=(), **kw):
    P = ccam(kw)
    Lo = out_light(kw)
    cam_in = in_room(*P.pos)
    _sky(P, d, c, t)
    _ground(P, d, c, Lo, kw)
    _side_walls(P, d, c, Lo)
    _webb_facade(P, d, c, Lo, t, kw, _cast)
    items = []
    items.append((P.depth(-4.0, 2, 8.5), lambda: _tree(P, d, c, Lo, -4.0, 8.5)))
    items.append((P.depth(5.2, 2, 9.0), lambda: _post(P, d, c, Lo, 5.2, 9.0, kw)))
    items.append((P.depth(-6.5, .4, 13.0), lambda: _bench(P, d, c, Lo, -6.5, 13.0)))
    items.append((P.depth(6.5, .4, 4.0), lambda: _bench(P, d, c, Lo, 6.5, 4.0)))
    for q in _cast:
        if not in_room(q[0], q[1] + .5, q[2]) and not in_webb(q[0], q[1] + .5, q[2]):
            items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    _flakes(P, d, c, Lo, t, kw)
    room_cast = [q for q in _cast if in_room(q[0], q[1] + .5, q[2])]
    if cam_in:
        _room(P, d, c, t, kw, room_cast)
    else:
        _gb_facade(P, d, c, Lo, t, kw, room_cast)


def _flakes(P, d, c, L, t, kw):
    k = kw.get("snowfall", 1.0)
    if k <= 0:
        return
    cx, cy, cz = P.pos
    span = 16.0
    for i in range(int(380 * k)):
        h1, h2, h3, h4 = _h(i, 1), _h(i, 2), _h(i, 3), _h(i, 4)
        X = cx + ((h1 * span - (cx % span)) % span) - span / 2
        Z = max(.3, cz) + ((h2 * span - (max(.3, cz) % span)) % span) - span / 2
        if Z < .2 or Z > WZ - .2:
            continue
        fall = (h3 * 13.0 - t * (.5 + .3 * h4)) % 13.0
        Y = fall
        X += math.sin(t * .7 + i) * .2
        dep = P.depth(X, Y, Z)
        if dep < .8 or dep > 40:
            continue
        sx, sy = P.p(X, Y, Z)
        if not (-20 < sx < W + 20 and -20 < sy < H + 20):
            continue
        r = min(4.0, max(.6, P.F * .018 / dep))
        a = min(1.0, (13 - fall) / 1.5) * min(1.0, Y / .5)
        circ(d, c, sx, sy, r, fill=mix(L.tone((120, 130, 160), X, Y, Z), (240, 244, 255), .5 + .4 * a), w=0)


def court_top(d, c, t=0.0, **kw):
    b = kw.get("black", 0.0)
    g = kw.get("grab")
    if g and g.get("k", 0) > 0:
        from .chars_court import lens_grab
        lens_grab(d, c, g["k"], t, g)


def morse_overlay(d, c, o, p):
    """The letters being read off the blinking lights: a dark strip at the top with the Morse marks of the letter coming in
    (white) and the letters received so far (yellow)."""
    from .scene import CUR
    spec = {k: o[k] for k in ("text", "unit", "t0", "loop", "gap", "keep") if k in o}
    got, cur = M.decoded(spec, CUR.get("lt", 0.0))
    if o.get("hide_after") is not None and p > o["hide_after"]:
        return
    k = min(1.0, max(0.0, (CUR.get("lt", 0.0) - spec.get("t0", 0.0) + .25) / .25))
    if k <= 0:
        return
    y = o.get("y", 150)
    from .draw import rrect as _rr
    _rr(d, c, 70, y - 82, 650, y + 70, 26, fill=(8, 10, 16), w=4)
    # the marks of the letter coming in
    x = 360 - (len(cur) * 34) / 2 + 17
    for ch in cur:
        if ch == ".":
            circ(d, c, x, y - 44, 9, fill=(255, 255, 255), w=0)
        else:
            rrect(d, c, x - 15, y - 50, x + 15, y - 38, 6, fill=(255, 255, 255), w=0)
        x += 34
    txt = got if got else " "
    props.fit_text(d, c, txt, 90, y - 26, 630, y + 56, color=tuple(o.get("color", (255, 214, 60))), max_px=o.get("px", 64))


SETS = {"court": (court, None, court_top)}
WORLD = {"court": ccam}
LIGHTS = {"court": actor_light}
