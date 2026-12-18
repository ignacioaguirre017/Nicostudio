"""Jumpin' Jungle play center after closing (ep018 'Ready or Not'): one 3D world, free camera.

World (metres): floor y = 0, ceiling 6. Front wall with the glass doors at z = 0, back wall z = 18, side walls x = -9 / 9.
The front desk with the camera monitor: x 3.8..6.8, z 1.2..1.9. The play structure: two parallel tubes 2.9 m up
(radius .45): tube A (yellow) on x = -1.0 and tube B (red) on x = 0.9, both from z 6.5 to 13.5, with round bubble windows
on both sides at z = 8, 10, 12. Platforms at y = 2.45 in front (z 5.2..6.5) and behind (z 13.5..14.8). The big slide goes
from the back platform down into the ball pit (x -7..-3, z 8..13, the balls' surface at y = .78).

Set `fun`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lamp 0..1 (the play lights; 0 = closed for the night)    phone = [x, y, z, k] Nico's phone light
  prints 0..1 how much of the handprint trail shows in tube A    ripple = {"x", "z", "k"} something moving under the balls
  hole = [x, z, r] the balls part round something standing in the pit    splash = {"x", "z", "k"} balls thrown up
  bulge = {"x", "z", "k"} the balls heave over something about to come up
Actors with wx / wz stand in the same world. Inside a tube give wy = 2.45 (its floor). In the pit (wy = 0, feet on the pit
floor) everything below the balls is hidden.
Set `clipboard`: the closing sheet on the counter (2D).
"""
import math, random
from PIL import Image, ImageDraw
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc
from .proj import Proj, NEAR
from . import props
from .sets_xray import Lamps, _grid, _q, _box, _look

TUBES = {"A": dict(x=-0.5, y=2.9, r=.45, z0=6.5, z1=13.5, col=(246, 196, 50)),
         "B": dict(x=0.5, y=2.9, r=.45, z0=6.5, z1=13.5, col=(220, 60, 56))}
WINS = [(0.0, 8.0), (0.0, 10.0), (0.0, 12.0), (math.pi, 8.0), (math.pi, 10.0), (math.pi, 12.0)]
WIN_R = .19
PIT = (-7.0, -3.0, 8.0, 13.0)
SURF = .78
PLAT_Y = 2.45
FLOOR_C = [(60, 120, 200), (240, 190, 60), (220, 70, 70), (80, 170, 100)]
SLIDE = ((-2.3, PLAT_Y, 13.9), (-4.9, .98, 11.0))
BCOL = [(230, 60, 60), (250, 200, 50), (60, 130, 230), (80, 190, 100), (240, 120, 200)]


def fcam(kw):
    e = (kw.get("ex", 6.0), kw.get("ey", 1.6), kw.get("ez", 1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 2.5), kw.get("tz", 10.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light(kw):
    lk = kw.get("lamp", 0.0)
    L = [(0, 5.6, 4, .5 * lk, (1, 1, .95), 6), (0, 5.6, 12, .5 * lk, (1, 1, .95), 6),
         (5.3, 1.3, 1.5, .55 * kw.get("monitor", 1.0), (.6, .8, 1.1), 1.2),   # the camera monitor's glow at the desk
         (0, 2.6, .2, .4, (.4, 1.1, .5), 1.4),                                # EXIT sign over the doors
         (-8.6, 3.0, 9, .45, (1.0, .7, .4), 3.0), (8.6, 3.0, 12, .35, (1.0, .7, .4), 3.0),  # little night lights
         (0, 4.5, 10, .35, (.55, .5, 1.0), 7.0)]
    ph = kw.get("phone")
    if ph:
        L.append((ph[0], ph[1], ph[2], ph[3] if len(ph) > 3 else 1.0, (1.0, .97, .88), ph[4] if len(ph) > 4 else 1.0))
    return Lamps((.16 + .6 * lk, .15 + .6 * lk, .26 + .5 * lk), L)


def actor_light(kw):
    L = light(kw)
    return lambda x, y, z: L.mul(x, y, z)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


# ------------------------------------------------------------------ the hall
def _shell(P, d, c, L, kw):
    def fl(u, v):
        return FLOOR_C[(int(math.floor(u / 1.5)) + int(math.floor(v / 1.5))) % 4]
    _grid(P, d, c, L, FLOOR_C[0], "y", 0, -9, 9, 0, 18, 24, 24, pat=fl)
    _grid(P, d, c, L, (40, 40, 60), "y", 6, -9, 9, 0, 18, 8, 8)

    def wl(u, v):
        return (120, 190, 200) if v > 1.2 else (70, 140, 170)
    for zz in (0, 18):
        holes = [(-1.4, 1.4, 0, 2.3)] if zz == 0 else []
        _grid(P, d, c, L, (120, 190, 200), "z", zz, -9, 9, 0, 6, 18, 6, holes=holes, pat=wl)
    for xx in (-9, 9):
        _grid(P, d, c, L, (120, 190, 200), "x", xx, 0, 18, 0, 6, 18, 6, pat=wl)
    # murals: a big sun and clouds on the back wall, a jungle of leaves on the left wall
    sx, sy = 4.5, 4.0
    sun = [(sx + math.cos(a) * 1.0, sy + math.sin(a) * 1.0, 17.98) for a in [i * math.pi / 12 for i in range(24)]]
    _q(P, d, c, L, sun, (250, 200, 70), w=2)
    for i in range(12):
        a = i * math.pi / 6
        _q(P, d, c, L, [(sx + math.cos(a - .12) * 1.15, sy + math.sin(a - .12) * 1.15, 17.97), (sx + math.cos(a) * 1.6, sy + math.sin(a) * 1.6, 17.97), (sx + math.cos(a + .12) * 1.15, sy + math.sin(a + .12) * 1.15, 17.97)], (250, 200, 70), w=1.5)
    for (cx, cy, r) in ((-4, 4.6, .8), (-3.1, 4.8, .6), (-5, 4.5, .55)):
        _q(P, d, c, L, [(cx + math.cos(a) * r, cy + math.sin(a) * r * .7, 17.97) for a in [i * math.pi / 10 for i in range(20)]], (240, 244, 250), w=1.5)
    for i in range(7):
        zz, yy = 2 + i * 2.3, 1.6 + (i % 3) * .6
        _q(P, d, c, L, [(-8.98, yy, zz), (-8.98, yy + .5, zz + .7), (-8.98, yy + .2, zz + 1.4), (-8.98, yy - .3, zz + .7)], (60, 150, 80), w=1.5)
    # glass doors (night outside), EXIT sign
    _q(P, d, c, None, [(-1.4, 0, .01), (1.4, 0, .01), (1.4, 2.3, .01), (-1.4, 2.3, .01)], (16, 20, 34), w=2)
    P.seg(d, c, (0, 0, .015), (0, 2.3, .015), w=2.5, fill=(150, 160, 170))
    _q(P, d, c, None, [(-.4, 2.45, .02), (.4, 2.45, .02), (.4, 2.75, .02), (-.4, 2.75, .02)], (30, 160, 70), w=1.5)
    if P.depth(0, 2.6, .02) > .3:
        props.fit_text(d, c, "EXIT", *P.p(-.32, 2.72, .02), *P.p(.32, 2.48, .02), color=(220, 255, 220), max_px=max(6, P.F * .2 / P.depth(0, 2.6, .02)))
    # a sign above the desk
    if P.depth(5.3, 3.4, .02) > .5:
        _q(P, d, c, L, [(3.6, 3.0, .02), (7.0, 3.0, .02), (7.0, 3.8, .02), (3.6, 3.8, .02)], (40, 120, 60), w=2)
        props.fit_text(d, c, "JUMPIN' JUNGLE", *P.p(3.75, 3.7, .025), *P.p(6.85, 3.1, .025), color=(250, 220, 80), max_px=max(8, P.F * .5 / P.depth(5.3, 3.4, .02)))


def _desk(P, d, c, t, L, kw):
    _box(P, d, c, L, 3.8, 0, 1.2, 6.8, 1.05, 1.9, (230, 120, 50), w=2)
    _box(P, d, c, L, 3.75, 1.05, 1.15, 6.85, 1.1, 1.95, (250, 230, 200), w=2)
    # the camera monitor, facing whoever stands behind the desk (towards -z)
    _box(P, d, c, L, 5.0, 1.1, 1.55, 5.7, 1.62, 1.75, (40, 40, 46), w=2)
    _box(P, d, c, L, 5.3, 1.1, 1.7, 5.4, 1.2, 1.8, (40, 40, 46), w=1.5)
    _q(P, d, c, None, [(5.05, 1.15, 1.545), (5.65, 1.15, 1.545), (5.65, 1.57, 1.545), (5.05, 1.57, 1.545)], (20, 50, 30), w=1)
    # the clipboard and a box of wristbands
    _box(P, d, c, L, 4.2, 1.1, 1.3, 4.6, 1.12, 1.6, (200, 170, 120), w=1.5)
    _box(P, d, c, L, 4.24, 1.12, 1.34, 4.56, 1.125, 1.56, (250, 250, 246), w=1)
    _box(P, d, c, L, 6.1, 1.1, 1.4, 6.5, 1.25, 1.7, (60, 150, 220), w=1.5)


# ------------------------------------------------------------------ the structure
def _post(P, d, c, L, x, z, h=4.3, col=(250, 200, 60)):
    _box(P, d, c, L, x - .09, 0, z - .09, x + .09, h, z + .09, col, w=1.6)


def _platform(P, d, c, L, x0, x1, z0, z1):
    _box(P, d, c, L, x0, PLAT_Y - .14, z0, x1, PLAT_Y, z1, (60, 130, 220), w=1.8)


def _net(P, d, c, L, x0, x1, z, y0, y1):
    """A rope net hung across (x0..x1) at z between heights y0 and y1."""
    col = L.tone((40, 50, 70), (x0 + x1) / 2, (y0 + y1) / 2, z)
    n = int((x1 - x0) / .18)
    for i in range(n + 1):
        x = x0 + (x1 - x0) * i / n
        P.seg(d, c, (x, y0, z), (x, y1, z), w=max(1.0, P.F * .012 / max(.5, P.depth(x, y0, z))), fill=col)
    m = int((y1 - y0) / .18)
    for j in range(m + 1):
        y = y0 + (y1 - y0) * j / m
        P.seg(d, c, (x0, y, z), (x1, y, z), w=max(1.0, P.F * .012 / max(.5, P.depth(x0, y, z))), fill=col)


def _structure_items(P, d, c, L, kw):
    """(depth, drawer) for the posts, platforms and nets."""
    it = []
    for x, z in ((-2.0, 5.2), (2.0, 6.45), (-2.0, 14.8), (2.0, 14.8), (2.0, 9.5), (-2.0, 9.5)):
        it.append((P.depth(x, 2, z), lambda x=x, z=z: _post(P, d, c, L, x, z, col=(250, 200, 60) if x > 0 else (90, 190, 110))))
    for (x, z) in ((-0.62, 8.9), (-0.62, 11.1), (0.62, 8.9), (0.62, 11.1)):
        it.append((P.depth(x, 1.2, z), lambda x=x, z=z: _box(P, d, c, L, x - .07, 0, z - .07, x + .07, 2.45, z + .07, (200, 200, 210), w=1.4)))
    it.append((P.depth(0, PLAT_Y, 5.85), lambda: _platform(P, d, c, L, -2.0, 2.0, 5.2, 6.5)))
    it.append((P.depth(-.3, PLAT_Y, 14.15), lambda: _platform(P, d, c, L, -2.6, 2.0, 13.5, 14.8)))
    it.append((P.depth(0, 3.2, 5.2), lambda: _net(P, d, c, L, -2.0, 2.0, 5.2, PLAT_Y, 3.9)))
    # a padded climbing ramp up to the front platform (ridges for the feet)
    it.append((P.depth(1.0, 1.2, 3.2) + 1.5, lambda: _ramp(P, d, c, L)))  # whoever walks on it is always drawn after it
    return it


RAMP = (.4, 1.6, 1.2, 5.2)  # x0, x1, z0 (floor), z1 (platform)


def ramp_y(z):
    x0, x1, z0, z1 = RAMP
    return max(0.0, min(PLAT_Y, (z - z0) / (z1 - z0) * PLAT_Y))


def _ramp(P, d, c, L):
    x0, x1, z0, z1 = RAMP
    col = (60, 130, 220)
    top = [(x0, 0, z0), (x1, 0, z0), (x1, PLAT_Y, z1), (x0, PLAT_Y, z1)]
    for xx in (x0, x1):  # the sides (triangles)
        if (P.pos[0] < x0) == (xx == x0):
            _q(P, d, c, L, [(xx, 0, z0), (xx, PLAT_Y, z1), (xx, 0, z1)], shade(col, .75), w=1.8)
    _q(P, d, c, L, top, col, w=1.8)
    for i in range(1, 12):  # foot ridges
        z = z0 + (z1 - z0) * i / 12
        y = (z - z0) / (z1 - z0) * PLAT_Y
        P.seg(d, c, (x0 + .05, y + .02, z), (x1 - .05, y + .02, z), w=max(1.2, P.F * .03 / max(.5, P.depth(1.0, y, z))), fill=L.tone(shade(col, 1.25), 1.0, y, z))


# ------------------------------------------------------------------ the tubes
def _tube_cells(T, nth=32, dz=.25):
    xc, yc, R, z0, z1 = T["x"], T["y"], T["r"], T["z0"], T["z1"]
    n = int(round((z1 - z0) / dz))
    out = []
    for i in range(nth):
        a, b = i / nth * 2 * math.pi, (i + 1) / nth * 2 * math.pi
        m = (a + b) / 2
        for j in range(n):
            za, zb = z0 + (z1 - z0) * j / n, z0 + (z1 - z0) * (j + 1) / n
            pts = [(xc + R * math.cos(a), yc + R * math.sin(a), za), (xc + R * math.cos(b), yc + R * math.sin(b), za),
                   (xc + R * math.cos(b), yc + R * math.sin(b), zb), (xc + R * math.cos(a), yc + R * math.sin(a), zb)]
            out.append((pts, (math.cos(m), math.sin(m), 0.0), (xc + R * math.cos(m), yc + R * math.sin(m), (za + zb) / 2), j))
    return out


_CELLS = {}


def _cells(name):
    if name not in _CELLS:
        _CELLS[name] = _tube_cells(TUBES[name])
    return _CELLS[name]


def _win_poly(T, th, zw, r=WIN_R, n=20):
    return [(T["x"] + T["r"] * math.cos(th + r * math.cos(q) / T["r"]), T["y"] + T["r"] * math.sin(th + r * math.cos(q) / T["r"]), zw + r * math.sin(q))
            for q in [i * 2 * math.pi / n for i in range(n)]]


def _in_tube(T, x, y, z, m=0.0):
    return math.hypot(x - T["x"], y - T["y"]) < T["r"] + m and T["z0"] - m <= z <= T["z1"] + m


def _punch(P, d, c, snap, pts3):
    if any(P.depth(*q) < NEAR + .02 for q in pts3):
        return None
    sp = [c.p(*P.p(*q)) for q in pts3]
    img = d._image
    xs, ys = [q[0] for q in sp], [q[1] for q in sp]
    x0, y0 = int(max(0, min(xs) - 2)), int(max(0, min(ys) - 2))
    x1, y1 = int(min(img.size[0], max(xs) + 2)), int(min(img.size[1], max(ys) + 2))
    if x1 - x0 < 2 or y1 - y0 < 2:
        return None
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    ImageDraw.Draw(m).polygon([(x - x0, y - y0) for x, y in sp], fill=255)
    img.paste(snap.crop((x0, y0, x1, y1)), (x0, y0), m)
    return [P.p(*q) for q in pts3]


def _rim(P, d, c, L, sp, T, inside=False, cen=None):
    if not sp:
        return
    wd = max(1.5, min(14.0, P.F * .028 / max(.3, P.depth(*cen))))
    line(d, c, sp + [sp[0]], w=wd + 3, fill=OUT)
    line(d, c, sp + [sp[0]], w=wd, fill=shade(T["col"], .8 if inside else 1.05))
    n = len(sp)
    arcp = sp[n // 8: n // 3]
    if len(arcp) > 1:
        line(d, c, arcp, w=max(1.0, wd * .5), fill=(250, 252, 255))


def _hull(pts):
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _cen3(sp, P):
    return (0, 0, 1)


def _prints(P, d, c, L, T, k, t):
    """Handprints on the inside of tube A: little ones near the entrance, bigger and bigger deeper in."""
    if k <= 0:
        return
    n = 14
    for i in range(n):
        if i / n > k:
            break
        u = i / (n - 1)
        z = 7.0 + u * 6.0
        side = -1 if i % 2 else 1
        th = -math.pi / 2 + side * (.42 + .1 * _h(i, 3))
        sc = .55 + 2.2 * u ** 1.6
        _print_one(P, d, c, L, T, th, z, sc, side, u)


def _print_one(P, d, c, L, T, th, z, sc, side, u):
    R = T["r"] * .995

    def pt(a, b):  # a along the tube (+z), b sideways (radians on the surface * R)
        return (T["x"] + R * math.cos(th + b / R), T["y"] + R * math.sin(th + b / R), z + a)
    col = L.tone(mix(shade(T["col"], .32), (60, 50, 56), .55), *pt(0, 0))
    palm = [pt(math.sin(q) * .045 * sc, math.cos(q) * .04 * sc) for q in [i * math.pi / 8 for i in range(16)]]
    if any(P.depth(*q) < .08 for q in palm):
        return
    P.quad(d, c, palm, col, w=0)
    fl = (1.0 + 1.4 * u ** 2)  # the fingers get longer much faster than the palm
    for j in range(5):
        b0 = (j - 2) * .018 * sc
        L_ = (.05 if j in (0, 4) else .065) * sc * fl
        ang = (j - 2) * .16 + (-.9 * side if j == 0 else 0)
        a1, b1 = .03 * sc + math.cos(ang) * L_, b0 + math.sin(ang) * L_
        q0, q1 = pt(.03 * sc, b0), pt(a1, b1)
        if P.depth(*q0) > .08 and P.depth(*q1) > .08:
            line(d, c, [P.p(*q0), P.p(*q1)], w=max(1.2, P.F * .022 * sc / P.depth(*q1)), fill=col)


def _tube(P, d, c, t, L, name, kw, contents):
    """One tube with its windows, from outside or from inside. contents = [(X, Y, Z, fn)] things inside it."""
    T = TUBES[name]
    img = d._image
    cam_in = _in_tube(T, *P.pos)
    cells = _cells(name)
    col = T["col"]
    if cam_in:
        snap = img.copy()
        for pts, n, cen, j in cells:
            k = .5 + .18 * (-n[1]) + .06 * (j % 2)
            P.quad(d, c, pts, L.tone(shade(col, k), *cen), w=0)
        for zz in range(int(T["z0"]) + 1, int(T["z1"]) + 1):  # the joints between the tube sections
            ring = [(T["x"] + T["r"] * math.cos(a), T["y"] + T["r"] * math.sin(a), zz) for a in [i * math.pi / 16 for i in range(33)]]
            sp = [P.p(*q) for q in ring if P.depth(*q) > .06]
            if len(sp) > 1:
                line(d, c, sp, w=max(1.0, P.F * .012 / max(.2, abs(zz - P.pos[2]))), fill=L.tone(shade(col, .4), T["x"], T["y"], zz))
        if name == "A":
            _prints(P, d, c, L, T, kw.get("prints", 0.0), t)
        for th, zw in WINS:
            sp = _punch(P, d, c, snap, _win_poly(T, th, zw))
            if sp:
                _rim(P, d, c, L, sp, T, inside=True, cen=(T["x"] + T["r"] * math.cos(th), T["y"] + T["r"] * math.sin(th), zw))
        for q in sorted(contents, key=lambda q: -P.depth(q[0], q[1] + .3, q[2])):
            q[3]()
        return
    back, front = [], []
    for pts, n, cen, j in cells:
        v = (P.pos[0] - cen[0], P.pos[1] - cen[1], P.pos[2] - cen[2])
        (front if n[0] * v[0] + n[1] * v[1] > 0 else back).append((pts, n, cen, j))
    for pts, n, cen, j in back:
        P.quad(d, c, pts, L.tone(shade(col, .42 + .1 * (-n[1])), *cen), w=0)
    beyond = P.pos[2] > T["z1"] or P.pos[2] < T["z0"]
    if beyond and contents:  # seen past the open end: what is inside shows only through that round opening (drawn last)
        late = contents
        contents = []
    else:
        late = []
    if contents:  # things inside: whatever they draw outside the tube's outline is wiped again
        before = img.copy()
        for q in sorted(contents, key=lambda q: -P.depth(q[0], q[1] + .3, q[2])):
            q[3]()
        hull = _hull([c.p(*P.p(*pts[0])) for pts, n, cen, j in cells if P.depth(*pts[0]) > .1] +
                     [c.p(*P.p(*pts[2])) for pts, n, cen, j in cells if P.depth(*pts[2]) > .1])
        if len(hull) > 2:
            m = Image.new("L", img.size, 255)
            ImageDraw.Draw(m).polygon(hull, fill=0)
            img.paste(before, (0, 0), m)
    vis = []
    for th, zw in WINS:
        n = (math.cos(th), math.sin(th))
        cen = (T["x"] + T["r"] * n[0], T["y"] + T["r"] * n[1], zw)
        v = (P.pos[0] - cen[0], P.pos[1] - cen[1])
        if n[0] * v[0] + n[1] * v[1] > 0:
            vis.append((th, zw))
    snap = img.copy() if vis else None
    for pts, n, cen, j in front:
        k = .82 + .28 * n[1] + .04 * (j % 2)
        P.quad(d, c, pts, L.tone(shade(col, k), *cen), w=0)
    # silhouette edges and joints
    for zz in range(int(T["z0"]) + 1, int(T["z1"]) + 1):
        ring = [(T["x"] + T["r"] * math.cos(a), T["y"] + T["r"] * math.sin(a), zz) for a in [i * math.pi / 16 for i in range(33)]]
        seg = []
        for q in ring:
            v = (P.pos[0] - q[0], P.pos[1] - q[1])
            nn = ((q[0] - T["x"]) / T["r"], (q[1] - T["y"]) / T["r"])
            if nn[0] * v[0] + nn[1] * v[1] > 0 and P.depth(*q) > .1:
                seg.append(P.p(*q))
            elif seg:
                line(d, c, seg, w=1.4, fill=L.tone(shade(col, .55), T["x"], T["y"], zz)); seg = []
        if len(seg) > 1:
            line(d, c, seg, w=1.4, fill=L.tone(shade(col, .55), T["x"], T["y"], zz))
    for zz in (T["z0"], T["z1"]):  # the open ends: a thick rolled rim
        ring = [(T["x"] + T["r"] * math.cos(a), T["y"] + T["r"] * math.sin(a), zz) for a in [i * math.pi / 16 for i in range(33)]]
        sp = [P.p(*q) for q in ring if P.depth(*q) > .1]
        if len(sp) > 2:
            wd = max(2.0, P.F * .05 / max(.4, P.depth(T["x"], T["y"], zz)))
            line(d, c, sp, w=wd + 3, fill=OUT)
            line(d, c, sp, w=wd, fill=L.tone(shade(col, .9), T["x"], T["y"], zz))
    # outline along the top and bottom silhouettes
    vx, vy = P.pos[0] - T["x"], P.pos[1] - T["y"]
    ln = math.hypot(vx, vy) or 1
    for sgn in (-1, 1):
        a = math.atan2(vy, vx) + sgn * math.acos(min(1.0, T["r"] / ln))
        p0 = (T["x"] + T["r"] * math.cos(a), T["y"] + T["r"] * math.sin(a), T["z0"])
        p1 = (p0[0], p0[1], T["z1"])
        P.seg(d, c, p0, p1, w=2.2)
    for th, zw in vis:
        sp = _punch(P, d, c, snap, _win_poly(T, th, zw))
        if sp:
            glow(d, c, sp, col=(200, 220, 255), alpha=.08, blur=1)
            _rim(P, d, c, L, sp, T, cen=(T["x"] + T["r"] * math.cos(th), T["y"] + T["r"] * math.sin(th), zw))
    if late:
        ze = T["z1"] if P.pos[2] > T["z1"] else T["z0"]
        disk = [c.p(*P.p(T["x"] + T["r"] * .97 * math.cos(a), T["y"] + T["r"] * .97 * math.sin(a), ze)) for a in [i * math.pi / 24 for i in range(48)]]
        before = img.copy()
        for q in sorted(late, key=lambda q: -P.depth(q[0], q[1] + .3, q[2])):
            q[3]()
        m = Image.new("L", img.size, 255)
        ImageDraw.Draw(m).polygon(disk, fill=0)
        img.paste(before, (0, 0), m)
        ring = [(T["x"] + T["r"] * math.cos(a), T["y"] + T["r"] * math.sin(a), ze) for a in [i * math.pi / 16 for i in range(33)]]
        sp = [P.p(*q) for q in ring]
        wd = max(2.0, P.F * .05 / max(.4, P.depth(T["x"], T["y"], ze)))
        line(d, c, sp, w=wd + 3, fill=OUT)
        line(d, c, sp, w=wd, fill=L.tone(shade(col, .9), T["x"], T["y"], ze))


# ------------------------------------------------------------------ the slide and the ball pit
def _slide(P, d, c, L, kw):
    (x0, y0, z0), (x1, y1, z1) = SLIDE
    dx, dz = x1 - x0, z1 - z0
    ln = math.hypot(dx, dz)
    nx, nz = -dz / ln * .42, dx / ln * .42
    n = 10
    col = (60, 200, 220)
    for f in (.35, .7):  # legs under it (drawn first: the slide is on top of them)
        q = (x0 + dx * f, y0 + (y1 - y0) * f, z0 + dz * f)
        _box(P, d, c, L, q[0] - .05, 0, q[2] - .05, q[0] + .05, q[1] - .06, q[2] + .05, (200, 200, 210), w=1.2)
    for i in range(n):
        a, b = i / n, (i + 1) / n
        pa = (x0 + dx * a, y0 + (y1 - y0) * a, z0 + dz * a)
        pb = (x0 + dx * b, y0 + (y1 - y0) * b, z0 + dz * b)
        _q(P, d, c, L, [(pa[0] + nx, pa[1], pa[2] + nz), (pb[0] + nx, pb[1], pb[2] + nz), (pb[0] - nx, pb[1], pb[2] - nz), (pa[0] - nx, pa[1], pa[2] - nz)], col, w=0)
    for sg in (-1, 1):  # side rails
        _q(P, d, c, L, [(x0 + sg * nx, y0, z0 + sg * nz), (x1 + sg * nx, y1, z1 + sg * nz), (x1 + sg * nx, y1 + .3, z1 + sg * nz), (x0 + sg * nx, y0 + .3, z0 + sg * nz)], shade(col, .8), w=1.8)
    for sg in (-1, 1):
        P.seg(d, c, (x0 + sg * nx, y0, z0 + sg * nz), (x1 + sg * nx, y1, z1 + sg * nz), w=2)


def _pit_walls(P, d, c, L, front):
    x0, x1, z0, z1 = PIT
    th, h = .22, 1.05
    walls = [((x0 - th, z0 - th, x1 + th, z0), (0, -1)), ((x0 - th, z1, x1 + th, z1 + th), (0, 1)),
             ((x0 - th, z0, x0, z1), (-1, 0)), ((x1, z0, x1 + th, z1), (1, 0))]
    for (a, b, e, f), n in walls:
        cx, cz = (a + e) / 2, (b + f) / 2
        faces_cam = n[0] * (P.pos[0] - cx) + n[1] * (P.pos[2] - cz) > 0
        if faces_cam == front:
            _box(P, d, c, L, a, 0, b, e, h, f, (60, 110, 210), w=1.8)
            _box(P, d, c, L, a - .02, h, b - .02, e + .02, h + .06, f + .02, (240, 200, 60), w=1.4)


_BALLS = None


def _ball_grid():
    global _BALLS
    if _BALLS is None:
        x0, x1, z0, z1 = PIT
        sp = .09
        out = []
        i = 0
        z = z0 + .05
        row = 0
        while z < z1 - .04:
            x = x0 + .05 + (sp / 2 if row % 2 else 0)
            while x < x1 - .04:
                out.append((x + (_h(i, 1) - .5) * .03, z + (_h(i, 2) - .5) * .03, (_h(i, 3) - .5) * .04, BCOL[int(_h(i, 4) * 5) % 5]))
                x += sp
                i += 1
            z += sp * .87
            row += 1
        _BALLS = out
    return _BALLS


def _pit(P, d, c, t, L, kw, actors):
    """The balls, with whatever is in the pit sorted in among them (hidden below the surface)."""
    _pit_walls(P, d, c, L, False)
    rp = kw.get("ripple")
    wake = []
    if rp and rp.get("path"):  # something moving along a path under the balls: a hump at its head, a furrow behind it
        path = rp["path"]
        segs = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(path, path[1:])]
        tot = sum(segs) or 1

        def at(u):
            dist = max(0.0, min(1.0, u)) * tot
            for (a, b), ln in zip(zip(path, path[1:]), segs):
                if dist <= ln:
                    f = dist / ln if ln else 0
                    return (a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f)
                dist -= ln
            return tuple(path[-1])
        u = rp.get("u", 1.0)
        hx_, hz_ = at(u)
        rp = dict(rp, x=hx_, z=hz_)
        for i in range(1, 14):
            uu = u - i * .025
            if uu < 0:
                break
            wake.append((*at(uu), 1 - i / 14))
    sp = kw.get("splash")
    hl = kw.get("hole")
    bg = kw.get("bulge")
    items = []
    br = .046
    W2, H2 = W * 1.0, H * 1.0
    for (x, z, jy, col) in _ball_grid():
        y = SURF + jy
        lift = 0.0
        if rp and rp.get("k", 0) > 0:
            dx_, dz_ = x - rp["x"], z - rp["z"]
            dd = math.hypot(dx_, dz_)
            e = rp["k"] * math.exp(-dd * dd / .07)
            if dd > 1e-3:
                push = .07 * e
                x += dx_ / dd * push
                z += dz_ / dd * push
            y += .12 * e
            lift = max(lift, e)
            for wx_, wz_, age in wake:  # the furrow: balls pushed apart, the dark floor shows between them
                dx2, dz2 = x - wx_, z - wz_
                dd2 = math.hypot(dx2, dz2)
                if dd2 < .16 and dd2 > 1e-3:
                    f = (.16 - dd2) / .16 * age * rp["k"]
                    x += dx2 / dd2 * .11 * f
                    z += dz2 / dd2 * .11 * f
                    y -= .03 * f
        if bg and bg.get("k", 0) > 0:
            dd = (x - bg["x"]) ** 2 + (z - bg["z"]) ** 2
            y += .14 * bg["k"] * math.exp(-dd / .06)
        for hh in (hl, kw.get("hole2")):
            if not hh or hh[2] <= .01:
                continue
            hx, hz, hr = hh
            dd = math.hypot(x - hx, z - hz)
            if dd < hr:
                if dd < 1e-3:
                    continue
                f = hr / dd
                x, z = hx + (x - hx) * f, hz + (z - hz) * f
                y += .03
        if sp and sp.get("k", 0) > 0:
            dd = math.hypot(x - sp["x"], z - sp["z"])
            if dd < .7:
                u = sp["k"]
                hgt = (1 - dd / .7) * (.5 + .7 * _h(int(x * 97 + z * 31), 7))
                y += hgt * math.sin(math.pi * min(1.0, u)) * 1.2
                x += (x - sp["x"]) * u * .8
                z += (z - sp["z"]) * u * .8
        dep = P.depth(x, y, z)
        if dep < .1:
            continue
        sx, sy = P.p(x, y, z)
        R = P.F * br / dep
        if sx < -R or sx > W2 + R or sy < -R or sy > H2 + R:
            continue
        items.append((dep, sx, sy, R, col if not lift else tuple(min(255, int(v * (1 + .5 * lift))) for v in col), (x, y, z)))
    x0, x1, z0, z1 = PIT
    _q(P, d, c, None, [(x0, SURF - .12, z0), (x1, SURF - .12, z0), (x1, SURF - .12, z1), (x0, SURF - .12, z1)], (12, 10, 20), w=0)
    over = abs(P.f[1]) > .9  # from straight above: whoever is in the pit sticks out above the balls
    acts = [(P.depth(q[0], SURF + (.3 if over else 0.0), q[2]), q) for q in actors]
    items.sort(key=lambda v: -v[0])
    acts.sort(key=lambda v: -v[0])
    ai = 0
    shade_k = L.mul(-5, SURF, 10.5)
    for dep, sx, sy, R, col, pos in items:
        while ai < len(acts) and acts[ai][0] >= dep:
            _pit_actor(P, d, c, acts[ai][1])
            ai += 1
        cc = tuple(int(min(255, a * b)) for a, b in zip(col, shade_k))
        circ(d, c, sx, sy, R, fill=cc, w=max(.8, min(2.0, R * .12)))
        if R > 3:
            circ(d, c, sx - R * .3, sy - R * .35, R * .3, fill=shade(cc, 1.3), w=0)
    while ai < len(acts):
        _pit_actor(P, d, c, acts[ai][1])
        ai += 1
    _pit_walls(P, d, c, L, True)


def _pit_actor(P, d, c, q):
    """An actor standing in the pit: whatever it draws below the balls' surface is wiped again (restored from before)."""
    X, Y, Z, fn = q
    img = d._image
    if abs(P.f[1]) > .9:
        fn()
        return
    before = img.copy()
    fn()
    a, b = P.p(X - 1.0, SURF + .02, Z), P.p(X + 1.0, SURF + .02, Z)
    up = P.p(X, SURF + 1.5, Z)
    A, B, U = c.p(*a), c.p(*b), c.p(*up)
    dx, dy = B[0] - A[0], B[1] - A[1]
    dl = math.hypot(dx, dy) or 1
    ux, uy = dx / dl, dy / dl
    nx, ny = -uy, ux
    if (U[0] - A[0]) * nx + (U[1] - A[1]) * ny > 0:  # n points away from 'up' (into the balls)
        pass
    else:
        nx, ny = -nx, -ny
    L_ = 1e5
    below = [(A[0] - ux * L_, A[1] - uy * L_), (A[0] + ux * L_, A[1] + uy * L_), (A[0] + ux * L_ - nx * L_, A[1] + uy * L_ - ny * L_),
             (A[0] - ux * L_ - nx * L_, A[1] - uy * L_ - ny * L_)]
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon(below, fill=255)
    img.paste(before, (0, 0), m)


# ------------------------------------------------------------------ the set
def fun(d, c, t=0.0, _cast=(), **kw):
    P = fcam(kw)
    L = light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 10, 16), w=0)
    _shell(P, d, c, L, kw)
    inA = {k: [] for k in TUBES}
    pit_cast, floor_cast = [], []
    for q in _cast:
        X, Y, Z, fn = q
        put = False
        for k, T in TUBES.items():
            if _in_tube(T, X, Y + .3, Z, .05):
                inA[k].append(q)
                put = True
                break
        if put:
            continue
        x0, x1, z0, z1 = PIT
        if x0 <= X <= x1 and z0 <= Z <= z1 and Y < SURF + .3:
            pit_cast.append(q)
        else:
            floor_cast.append(q)
    cam_tube = next((k for k, T in TUBES.items() if _in_tube(T, *P.pos)), None)
    items = [(P.depth(5.3, .8, 1.55), lambda: _desk(P, d, c, t, L, kw))]
    items += _structure_items(P, d, c, L, kw)
    items.append((P.depth(-3.6, 1.6, 12.4), lambda: _slide(P, d, c, L, kw)))
    items.append((P.depth(-5, .5, 10.5), lambda: _pit(P, d, c, t, L, kw, pit_cast)))
    for k, T in TUBES.items():
        if k == cam_tube:
            continue
        zc = min(T["z1"], max(T["z0"], P.pos[2]))
        items.append((P.depth(T["x"], T["y"], zc) + .3, lambda k=k: _tube(P, d, c, t, L, k, kw, inA[k])))
    for q in floor_cast:
        x, y, z, fn = q
        items.append((P.depth(x, y + .9, z), fn))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if cam_tube:
        _tube(P, d, c, t, L, cam_tube, kw, inA[cam_tube])


# ------------------------------------------------------------------ the closing sheet (2D close-up)
def clipboard(d, c, t=0.0, k=1.0, **kw):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(150, 80, 36), w=0)
    for i in range(14):  # the counter top
        line(d, c, [(-100, i * 110), (W + 100, i * 110 + 30)], w=2, fill=(170, 96, 46))
    rrect(d, c, 70, 150, 650, 1180, 26, fill=(180, 140, 90), w=5)
    rrect(d, c, 250, 120, 470, 200, 14, fill=(170, 170, 180), w=4)
    rect(d, c, 110, 210, 610, 1150, fill=(250, 250, 244), w=3)
    props.fit_text(d, c, "CLOSING CHECK", 130, 240, 590, 310, color=(30, 30, 40), max_px=48)
    props.fit_text(d, c, "Saturday night", 130, 310, 590, 360, color=(90, 90, 110), max_px=32, bold=False)
    rows = [("Kids checked in", "31"), ("Kids picked up", "31"), ("Kids still inside", "0")]
    for i, (a, b) in enumerate(rows):
        y = 430 + i * 150
        line(d, c, [(130, y + 70), (590, y + 70)], w=2, fill=(170, 190, 220))
        props.fit_text(d, c, a, 130, y, 430, y + 64, color=(40, 40, 60), max_px=36, bold=False, align="left")
        props.fit_text(d, c, b, 440, y - 6, 590, y + 66, color=(30, 60, 170), max_px=60)
    # tally marks for 31
    for g in range(6):
        gx = 140 + g * 72
        for j in range(5 if g < 6 else 1):
            if g * 5 + j >= 31:
                break
            line(d, c, [(gx + j * 11, 900), (gx + j * 11 + 3, 960)], w=4, fill=(30, 60, 170))
        if g * 5 + 5 <= 31:
            line(d, c, [(gx - 6, 950), (gx + 52, 908)], w=4, fill=(30, 60, 170))
    line(d, c, [(140, 968), (146, 1028)], w=4, fill=(30, 60, 170))


SETS = {"fun": (fun, None), "clipboard": (clipboard, None)}
WORLD = {"fun": fcam}
LIGHTS = {"fun": actor_light}
