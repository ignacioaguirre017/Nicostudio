"""The Rialto, an old single-screen movie theater after closing (ep011, 'Seat H13').

One 3D world (engine/proj.py, metres). X across the room, Y up, Z from the screen wall (z = 0) to the back
wall (z = 17) where the projection booth's little window (the port) and the exit doors are.
Facing the screen, seat 1 is on the left (+X) and seat 14 on the right (-X); the right-hand aisle runs at
X = -5. Rows A..L; the floor rises towards the back. Empty seats are folded up (spring seats); set_kw
"seats": {"H13": 0.0} puts a seat down (0 = down, 1 = up, animatable with {"ab"}).

The screen can show a film: set_kw "film" = a whole shot dict (usually this same set from view "screen",
with "film": {} so it is drawn as old black-and-white film), rendered at the current shot progress and
warped in perspective onto the screen.

Layers: everything is depth-sorted; set_kw "split" = depth (or [near, far]) sends the seats nearer than it
to the front (and top) layer, so characters standing between rows are covered correctly.
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow
from .proj import Proj
from . import props

SW = 8.0 / 14          # seat width
Z0, RS = 3.6, 1.05     # row A and the row spacing
ROWS = "ABCDEFGHIJKL"
ZB = 17.0              # back wall
XW = 6.2               # side walls
CEIL = 8.6
SCR = (-4.4, 2.1, 4.4, 7.0)  # screen x0, y0, x1, y1 (on the wall z = 0.06)
PORT = (0.0, 6.1, ZB)
AISLE_X = -5.0
DOOR = (-5.75, -3.85)  # exit door (two leaves) on the back wall, x range

WALL = (84, 26, 34)
WALL_D = (62, 18, 26)
GOLD = (150, 112, 62)
CEILC = (24, 16, 22)
CARPET = (96, 26, 32)
CARPET_L = (128, 74, 46)
FLOORC = (44, 26, 28)
SEAT = (150, 30, 40)
SEAT_D = (112, 22, 32)
WOOD = (54, 36, 30)
CURT = (126, 22, 32)
CURT_D = (92, 14, 24)
STAGE = (58, 38, 30)
SCREEN_OFF = (50, 52, 58)


def fl(z):
    """Floor height at z (flat at the front, rising through the rows, flat cross aisle at the back)."""
    return max(0.0, min(2.05, (z - 3.0) * 0.16))


def row_z(r):
    if isinstance(r, str):
        r = ROWS.index(r)
    return Z0 + r * RS


def seat_x(n):
    return 4.0 - (n - 0.5) * SW


def _look(pos, tgt):
    dx, dy, dz = tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]
    yaw = math.degrees(math.atan2(dx, dz))
    pitch = -math.degrees(math.atan2(dy, math.hypot(dx, dz)))
    return pitch, yaw


ZH = row_z("H")
VIEWS = {
    # name: (pos, target, F)
    "cctv": ((5.7, 7.7, 16.7), (-3.0, fl(ZH) + 1.0, ZH - 1.0), 470),
    "stage": ((1.2, 2.5, 1.3), (-1.8, 3.1, 15.0), 560),
    "aisle": ((AISLE_X, fl(16.5) + 1.25, 16.5), None, 560),   # behind Nico walking down the aisle (cam_z moves)
    "row": ((-5.55, fl(ZH - 0.6) + 1.55, ZH - 0.55), (-3.2, fl(ZH) + 0.55, ZH + 0.05), 620),
    "shoulder": ((-5.3, fl(ZH + 0.9) + 1.62, ZH + 0.9), (-0.6, 4.4, 0.0), 560),
    "screen": ((0.4, 4.6, 0.4), (-4.6, fl(ZH) + 1.05, ZH), 980),
    "pov_back": ((AISLE_X, fl(ZH) + 1.55, ZH), None, 520),
    "port": ((0.0, 6.05, 16.75), (-4.8, fl(12.0) + 0.9, 12.0), 700),
    "doors": ((-1.9, fl(16.6) + 1.55, 15.2), (-4.75, 3.3, 17.0), 560),
    "at_door": ((-4.75, fl(17) + 1.62, 16.55), (-4.75, fl(17) + 1.5, 10.0), 560),
    "h13_back": ((-2.65, fl(ZH + 2.1) + 1.2, ZH + 2.25), (-0.8, 4.6, 0.0), 560),
}


def cine_cam(view, kw):
    pos, tgt, F = VIEWS.get(view, VIEWS["stage"])
    x, y, z = kw.get("cam_x", pos[0]), kw.get("cam_y", pos[1]), kw.get("cam_z", pos[2])
    if view in ("aisle", "pov_back") and "cam_z" in kw:
        y = fl(z) + kw.get("cam_h", 1.25 if view == "aisle" else 1.55)
    if "tx" in kw or tgt is not None:
        tgt = (kw.get("tx", tgt[0] if tgt else 0), kw.get("ty", tgt[1] if tgt else 0), kw.get("tz", tgt[2] if tgt else 0))
        pitch, yaw = _look((x, y, z), tgt)
    else:
        pitch, yaw = 8.0, 180.0
    pitch, yaw = kw.get("pitch", pitch), kw.get("yaw", yaw)
    return Proj((x, y, z), pitch=pitch, yaw=yaw, F=kw.get("F", F))


def place(view, X, Z, Y=None, k=1.0, **kw):
    """Screen position and sprite scale of a floor point (used when writing story JSON)."""
    P = cine_cam(view, kw)
    (sx, sy), s = P.place(X, Z, Y=fl(Z) if Y is None else Y, k=k)
    return sx, sy, s


# ------------------------------------------------------------------ solids
def _solid(P, d, c, o, a, b, cv, col, w=2, lit=1.0):
    """Parallelepiped o + i*a + j*b + k*cv; draws the faces turned towards the camera, far ones first."""
    V = [tuple(o[q] + (i & 1) * a[q] + ((i >> 1) & 1) * b[q] + ((i >> 2) & 1) * cv[q] for q in range(3)) for i in range(8)]
    cen = tuple(sum(v[q] for v in V) / 8 for q in range(3))
    faces = ([0, 1, 3, 2], [4, 5, 7, 6], [0, 1, 5, 4], [2, 3, 7, 6], [0, 2, 6, 4], [1, 3, 7, 5])
    vis = []
    for f in faces:
        pts = [V[i] for i in f]
        fc = tuple(sum(p[q] for p in pts) / 4 for q in range(3))
        u = [pts[1][q] - pts[0][q] for q in range(3)]
        v = [pts[3][q] - pts[0][q] for q in range(3)]
        n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
        if sum(n[q] * (fc[q] - cen[q]) for q in range(3)) < 0:
            n = [-x for x in n]
        ln = math.sqrt(sum(x * x for x in n)) or 1.0
        n = [x / ln for x in n]
        to = [P.pos[q] - fc[q] for q in range(3)]
        if sum(n[q] * to[q] for q in range(3)) > 1e-6:
            k = (0.72 + 0.28 * n[1] - 0.12 * n[2] + 0.06 * n[0]) * lit
            vis.append((P.depth(*fc), pts, k))
    for _, pts, k in sorted(vis, key=lambda v: -v[0]):
        P.quad(d, c, pts, shade(col, k), w=w)


def _seat_items(P, seats, glow_k):
    """(depth, draw function) for every seat part, armrest and row end."""
    items = []
    for r, rn in enumerate(ROWS):
        z = row_z(r)
        f = fl(z)
        if P.depth(0, f + 0.5, z) < -14:
            continue
        for n in range(1, 15):
            x0 = seat_x(n) - SW / 2 + 0.035
            wd = SW - 0.07
            up = seats.get(f"{rn}{n}", 1.0)
            th = math.radians(84 * max(0.0, min(1.0, up)))
            hz, hy = z + 0.17, f + 0.44
            ud = (0.0, math.sin(th) * 0.46, -math.cos(th) * 0.46)
            nn = (0.0, math.cos(th) * 0.1, math.sin(th) * 0.1)
            o = (x0, hy - nn[1], hz - nn[2])
            cen_c = (x0 + wd / 2, hy + ud[1] / 2, hz + ud[2] / 2)
            items.append((P.depth(*cen_c), "c", (o, (wd, 0, 0), ud, nn)))
            ob = (x0 - 0.01, f + 0.44, z + 0.2)
            items.append((P.depth(x0 + wd / 2, f + 0.75, z + 0.3), "b", (ob, (wd + 0.02, 0, 0), (0, 0.62, 0.09), (0, 0, 0.13), n)))
        for k in range(15):
            xb = 4.0 - k * SW
            end = k in (0, 14)
            hh = 0.92 if end else 0.7
            ww = 0.09 if end else 0.06
            o = (xb - ww / 2, f, z - 0.2)
            items.append((P.depth(xb, f + 0.4, z + 0.05), "e" if end else "a", (o, (ww, 0, 0), (0, hh, 0), (0, 0, 0.5), k, z, f)))
    return items


def _draw_item(P, d, c, kind, args, t, lit):
    if kind == "c":
        o, a, b, cv = args
        _solid(P, d, c, o, a, b, cv, SEAT, w=2, lit=lit)
    elif kind == "b":
        o, a, b, cv = args[:4]
        _solid(P, d, c, o, a, b, cv, SEAT_D, w=2, lit=lit)
        # the curved top of the backrest (a darker roll)
        top = (o[0], o[1] + b[1], o[2] + b[2])
        _solid(P, d, c, (top[0], top[1] - 0.02, top[2] - 0.01), a, (0, 0.05, 0), (0, 0, 0.15), shade(SEAT_D, 0.8), w=2, lit=lit)
        # a little brass number plate on the front of the backrest, just under the roll
        if len(args) > 4 and P.pos[2] < o[2]:
            num = args[4]
            xm = o[0] + a[0] / 2
            yp, zp = top[1] - 0.1, top[2] - 0.005 - 0.015
            q = [(xm + 0.06, yp - 0.035, zp), (xm - 0.06, yp - 0.035, zp), (xm - 0.06, yp + 0.035, zp), (xm + 0.06, yp + 0.035, zp)]
            sp = P.quad(d, c, q, shade((176, 140, 70), lit), w=1)
            if len(sp) == 4:
                xs = [v[0] for v in sp]; ys = [v[1] for v in sp]
                if max(xs) - min(xs) > 16:
                    props.fit_text(d, c, str(num), min(xs) + 2, min(ys) + 1, max(xs) - 2, max(ys) - 1, color=(40, 26, 10),
                                   max_px=60)
    else:
        o, a, b, cv, k, z, f = args
        _solid(P, d, c, o, a, b, cv, WOOD, w=2, lit=lit)
        if kind == "e":  # art-deco row end: a gold fan and, on the aisle side, a little amber step light
            xm = o[0] + a[0] / 2
            side = 1 if k == 0 else -1
            X = xm + side * (a[0] / 2 + 0.003)
            for j in range(3):
                P.seg(d, c, (X, f + 0.25, z + 0.05), (X, f + 0.75, z - 0.12 + j * 0.17), w=1.5, fill=shade(GOLD, lit))
            if k == 14:
                sx, sy = P.p(X - 0.01, f + 0.14, z + 0.05)
                dep = P.depth(X, f + 0.14, z + 0.05)
                if dep > 0.3:
                    r = max(1.2, P.F * 0.03 / dep)
                    circ(d, c, sx, sy, r, fill=(255, 190, 90), w=0)
                    glow(d, c, circle=(sx, sy, r * 4), col=(255, 160, 70), alpha=0.25, blur=r * 2)


def _room(P, d, c, t, kw):
    lit = kw.get("lit", 1.0)
    # ceiling, floor (front flat, the rows' ramp, the back cross aisle)
    P.quad(d, c, [(-XW, CEIL, 0), (XW, CEIL, 0), (XW, CEIL, ZB), (-XW, CEIL, ZB)], CEILC, w=0)
    for zz in range(2, 17, 3):  # plaster ribs across the ceiling
        P.seg(d, c, (-XW, CEIL - 0.01, zz), (XW, CEIL - 0.01, zz), w=2, fill=shade(GOLD, 0.35))
    zs = [1.8, 3.0, 15.8, ZB]
    for z0, z1 in zip(zs, zs[1:]):
        P.quad(d, c, [(-XW, fl(z0), z0), (XW, fl(z0), z0), (XW, fl(z1), z1), (-XW, fl(z1), z1)], FLOORC, w=0)
    for xa, xb in ((-XW, -4.08), (4.08, XW)):  # aisle carpets
        P.quad(d, c, [(xa, fl(1.8) + 0.004, 1.8), (xb, fl(1.8) + 0.004, 1.8), (xb, fl(3.0) + 0.004, 3.0),
                      (xa, fl(3.0) + 0.004, 3.0)], CARPET, w=0)
        P.quad(d, c, [(xa, fl(3.0) + 0.004, 3.0), (xb, fl(3.0) + 0.004, 3.0), (xb, fl(15.8) + 0.004, 15.8),
                      (xa, fl(15.8) + 0.004, 15.8)], CARPET, w=0)
        for i in range(int((15.8 - 1.8) / 0.7)):  # diamond pattern lines
            z = 1.8 + i * 0.7
            P.seg(d, c, (xa + 0.1, fl(z) + 0.006, z), (xb - 0.1, fl(z + 0.35) + 0.006, z + 0.35), w=1.2,
                  fill=shade(CARPET_L, 0.55))
            P.seg(d, c, (xb - 0.1, fl(z + 0.35) + 0.006, z + 0.35), (xa + 0.1, fl(z + 0.7) + 0.006, z + 0.7), w=1.2,
                  fill=shade(CARPET_L, 0.55))
    P.quad(d, c, [(-XW, fl(15.8) + 0.004, 15.8), (XW, fl(15.8) + 0.004, 15.8), (XW, 2.054, ZB), (-XW, 2.054, ZB)],
           CARPET, w=0)
    # side walls with pilasters and sconces
    for sx_ in (-1, 1):
        X = sx_ * XW
        P.quad(d, c, [(X, 0, 0), (X, 0, ZB), (X, CEIL, ZB), (X, CEIL, 0)], WALL_D, w=2)
        for zz in (2.2, 5.6, 9.0, 12.4, 15.8):
            P.quad(d, c, [(X - sx_ * 0.02, fl(zz), zz - 0.25), (X - sx_ * 0.02, fl(zz), zz + 0.25),
                          (X - sx_ * 0.02, CEIL, zz + 0.25), (X - sx_ * 0.02, CEIL, zz - 0.25)], shade(WALL, 0.9), w=1.5)
            for yy in (fl(zz) + 0.6, CEIL - 0.6):
                P.seg(d, c, (X - sx_ * 0.03, yy, zz - 0.25), (X - sx_ * 0.03, yy, zz + 0.25), w=1.5, fill=shade(GOLD, 0.6))
        for zz in (3.9, 7.3, 10.7, 14.1):  # sconces: a little gold shell with a dim warm bulb
            y = fl(zz) + 3.0
            pts = [(X - sx_ * 0.03, y - 0.18, zz), (X - sx_ * 0.03, y + 0.12, zz - 0.22), (X - sx_ * 0.03, y + 0.2, zz),
                   (X - sx_ * 0.03, y + 0.12, zz + 0.22)]
            P.quad(d, c, pts, shade(GOLD, 0.9), w=1.5)
            if P.depth(X, y, zz) > 0.5:
                gx, gy = P.p(X - sx_ * 0.1, y + 0.25, zz)
                rr = P.F * 0.9 / P.depth(X, y, zz)
                glow(d, c, circle=(gx, gy, rr), col=(255, 170, 110), alpha=0.16 * kw.get("sconce", 1.0), blur=rr * 0.5)
    # front wall around the screen, the proscenium, the curtains and the stage
    P.quad(d, c, [(-XW, 0, 0.0), (XW, 0, 0.0), (XW, CEIL, 0.0), (-XW, CEIL, 0.0)], WALL_D, w=0)
    P.quad(d, c, [(-XW, 0.9, 1.8), (XW, 0.9, 1.8), (XW, 0.9, 0), (-XW, 0.9, 0)], STAGE, w=2)
    P.quad(d, c, [(-XW, 0, 1.8), (XW, 0, 1.8), (XW, 0.9, 1.8), (-XW, 0.9, 1.8)], shade(STAGE, 0.7), w=2)
    for i in range(1, 12):
        x = -XW + i * XW * 2 / 12
        P.seg(d, c, (x, 0.9, 1.8), (x, 0.9, 0.05), w=1.2, fill=shade(STAGE, 0.75))
    _screen(P, d, c, t, kw)
    for sx_ in (-1, 1):  # curtains gathered at the sides, in velvet folds
        for i in range(7):
            xa = sx_ * (4.55 + i * 0.24)
            xb = sx_ * (4.55 + (i + 1) * 0.24)
            col = CURT if i % 2 == 0 else CURT_D
            P.quad(d, c, [(xa, 0.9, 0.3 + 0.05 * (i % 2)), (xb, 0.9, 0.3), (xb, 7.4, 0.3), (xa, 7.4, 0.3 + 0.05 * (i % 2))],
                   col, w=1.5)
    P.quad(d, c, [(-XW, 7.25, 0.32), (XW, 7.25, 0.32), (XW, CEIL, 0.32), (-XW, CEIL, 0.32)], CURT_D, w=2)
    for i in range(14):  # swags on the valance
        xa = -XW + i * XW * 2 / 14
        P.seg(d, c, (xa, 7.3, 0.34), (xa + XW / 14, 7.12, 0.34), w=2.5, fill=GOLD)
        P.seg(d, c, (xa + XW / 14, 7.12, 0.34), (xa + XW * 2 / 14, 7.3, 0.34), w=2.5, fill=GOLD)
    # back wall: the booth ports, exit door and its sign
    P.quad(d, c, [(-XW, 0, ZB), (XW, 0, ZB), (XW, CEIL, ZB), (-XW, CEIL, ZB)], WALL, w=2)
    for zz_x in (-4.0, 4.0):
        P.quad(d, c, [(zz_x - 0.25, 2.05, ZB - 0.02), (zz_x + 0.25, 2.05, ZB - 0.02), (zz_x + 0.25, CEIL, ZB - 0.02),
                      (zz_x - 0.25, CEIL, ZB - 0.02)], shade(WALL, 0.9), w=1.5)
    proj = kw.get("proj", 0.0)
    for px_, main in ((PORT[0], True), (1.3, False)):
        hw, hh = (0.38, 0.24) if main else (0.22, 0.16)
        col = mix((14, 12, 16), (255, 246, 220), proj if main else 0.0)
        P.quad(d, c, [(px_ - hw, PORT[1] - hh, ZB - 0.02), (px_ + hw, PORT[1] - hh, ZB - 0.02), (px_ + hw, PORT[1] + hh, ZB - 0.02),
                      (px_ - hw, PORT[1] + hh, ZB - 0.02)], col, w=3)
    if proj > 0 and P.depth(*PORT) > 0.3:
        gx, gy = P.p(*PORT)
        rr = P.F * 1.1 / P.depth(*PORT)
        glow(d, c, circle=(gx, gy, rr), col=(255, 240, 210), alpha=0.5 * proj, blur=rr * 0.4)
    _door(P, d, c, t, kw)
    # the CCTV camera itself, high in the corner (a small dome)
    cx_, cy_ = P.p(5.9, 7.95, 16.8)
    if P.depth(5.9, 7.95, 16.8) > 0.5:
        r = P.F * 0.09 / P.depth(5.9, 7.95, 16.8)
        ell(d, c, cx_, cy_, r, r * 0.7, fill=(40, 40, 46), w=1.5)
        if (t % 1.0) < 0.5:
            circ(d, c, cx_ + r * 0.4, cy_ - r * 0.2, max(1.0, r * 0.15), fill=(255, 40, 30), w=0)


def _door(P, d, c, t, kw):
    x0, x1 = DOOR
    y0, y1 = 2.05, 4.35
    z = ZB - 0.03
    P.quad(d, c, [(x0 - 0.12, y0, z + 0.01), (x1 + 0.12, y0, z + 0.01), (x1 + 0.12, y1 + 0.12, z + 0.01),
                  (x0 - 0.12, y1 + 0.12, z + 0.01)], (40, 28, 24), w=2)
    xm = (x0 + x1) / 2
    for a, b in ((x0, xm), (xm, x1)):
        P.quad(d, c, [(a + 0.02, y0, z), (b - 0.02, y0, z), (b - 0.02, y1, z), (a + 0.02, y1, z)], (110, 60, 46), w=2.5)
        P.quad(d, c, [(a + 0.18, y0 + 1.6, z - 0.005), (b - 0.18, y0 + 1.6, z - 0.005), (b - 0.18, y0 + 2.05, z - 0.005),
                      (a + 0.18, y0 + 2.05, z - 0.005)], (60, 34, 28), w=1.5)  # small dark panes (painted over)
        # push bar
        P.quad(d, c, [(a + 0.12, y0 + 0.98, z - 0.07), (b - 0.12, y0 + 0.98, z - 0.07), (b - 0.12, y0 + 1.08, z - 0.07),
                      (a + 0.12, y0 + 1.08, z - 0.07)], (170, 170, 176), w=2)
    # chain through the bars (locked)
    if kw.get("chain", True):
        for i in range(9):
            xx = xm - 0.42 + i * 0.105
            X, Y = P.p(xx, y0 + 1.03 + 0.03 * math.sin(i * 1.3), z - 0.09)
            dep = P.depth(xx, y0 + 1.03, z - 0.09)
            if dep > 0.2:
                r = P.F * 0.03 / dep
                ell(d, c, X, Y, r * 1.3, r, fill=None, outline=(150, 150, 160), w=max(1.0, r * 0.35))
        X, Y = P.p(xm, y0 + 0.92, z - 0.1)
        dep = P.depth(xm, y0 + 0.92, z - 0.1)
        if dep > 0.2:
            r = P.F * 0.05 / dep
            rrect(d, c, X - r, Y - r * 0.6, X + r, Y + r * 1.2, r * 0.3, fill=(176, 150, 70), w=2)
    # EXIT sign
    sy0, sy1 = y1 + 0.22, y1 + 0.55
    sp = [(xm - 0.42, sy0, z), (xm + 0.42, sy0, z), (xm + 0.42, sy1, z), (xm - 0.42, sy1, z)]
    P.quad(d, c, sp, (60, 10, 12), w=2)
    if P.depth(xm, (sy0 + sy1) / 2, z) > 0.4:
        a, b = P.p(xm + 0.36, sy1 - 0.04, z), P.p(xm - 0.36, sy0 + 0.04, z)
        x_0, x_1 = sorted((a[0], b[0]))
        y_0, y_1 = sorted((a[1], b[1]))
        if x_1 - x_0 > 8:
            props.fit_text(d, c, "EXIT", x_0, y_0, x_1, y_1, color=(255, 70, 60), max_px=200)
        gx, gy = P.p(xm, (sy0 + sy1) / 2, z)
        rr = P.F * 0.8 / P.depth(xm, (sy0 + sy1) / 2, z)
        glow(d, c, circle=(gx, gy, rr), col=(255, 40, 30), alpha=0.16, blur=rr * 0.4)
    # shadows cast on the doors by the bright screen (Nico's and the second one); drawn by the story as
    # actors with "silhouette"; the door just gets the pale light of the screen when it's on
    sk = kw.get("screen_light", 0.0)
    if sk > 0:
        pts = [P.p(x, y, z - 0.004) for x, y in ((x0 - 0.6, y0), (x1 + 0.6, y0), (x1 + 0.6, y1 + 0.9), (x0 - 0.6, y1 + 0.9))]
        glow(d, c, pts, col=(200, 214, 240), alpha=0.13 * sk, blur=30)


def _screen(P, d, c, t, kw):
    x0, y0, x1, y1 = SCR
    z = 0.06
    corners = [(x1, y1, z), (x0, y1, z), (x0, y0, z), (x1, y0, z)]  # TL, TR, BR, BL as seen from the seats (+X is left)
    P.quad(d, c, [(x0 - 0.12, y0 - 0.12, z + 0.01), (x1 + 0.12, y0 - 0.12, z + 0.01), (x1 + 0.12, y1 + 0.12, z + 0.01),
                  (x0 - 0.12, y1 + 0.12, z + 0.01)], (10, 10, 12), w=0)
    white = kw.get("screen_white", 0.0)
    P.quad(d, c, corners, mix(SCREEN_OFF, (236, 240, 248), white), w=0)
    film = kw.get("film")
    if film and all(P.depth(*q) > 0.2 for q in corners):
        from . import scene
        from PIL import Image
        cur = scene.CUR
        inner = dict(film)
        inner["_inner"] = True
        p = cur.get("p", 0.0)
        sub = scene.render_frame(inner, t, p, lt=cur.get("lt", 0.0), dur=cur.get("dur", 4.0), ss=1)
        cy0 = film.get("band_y", 640) - 405 / 2  # a landscape band of the portrait frame (the film is 16:9)
        sub = sub.crop((0, int(cy0), 720, int(cy0 + 405)))
        k = kw.get("film_k", 1.0)
        if k < 1:
            sub = Image.blend(Image.new("RGB", sub.size, (236, 240, 248)), sub, k)
        img = d._image
        dst = [c.p(*P.p(*q)) for q in corners]
        _warp_paste(img, sub, dst)
    elif white > 0 and P.depth(0, 4.5, z) > 0.3:
        gx, gy = P.p(0, 4.5, z)
        rr = P.F * 4.0 / P.depth(0, 4.5, z)
        glow(d, c, circle=(gx, gy, rr), col=(230, 236, 255), alpha=0.12 * white, blur=rr * 0.5)


def _warp_paste(img, sub, dst):
    """Paste sub into the quad dst (TL, TR, BR, BL, image pixels) in perspective."""
    import numpy as np
    from PIL import Image
    w, h = sub.size
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    A, B = [], []
    for (X, Y), (u, v) in zip(dst, src):
        A.append([X, Y, 1, 0, 0, 0, -u * X, -u * Y]); B.append(u)
        A.append([0, 0, 0, X, Y, 1, -v * X, -v * Y]); B.append(v)
    try:
        coef = np.linalg.solve(np.array(A, float), np.array(B, float))
    except np.linalg.LinAlgError:
        return
    xs = [q[0] for q in dst]; ys = [q[1] for q in dst]
    bx0, by0 = int(max(0, min(xs))), int(max(0, min(ys)))
    bx1, by1 = int(min(img.size[0], max(xs) + 1)), int(min(img.size[1], max(ys) + 1))
    if bx1 - bx0 < 2 or by1 - by0 < 2:
        return
    # transform in the bounding box only (fast)
    a, b, c_, d_, e, f, g, h_ = coef
    c2 = c_ + a * bx0 + b * by0
    f2 = f + d_ * bx0 + e * by0
    den = 1 + g * bx0 + h_ * by0
    co = [a / den, b / den, c2 / den, d_ / den, e / den, f2 / den, g / den, h_ / den]
    size = (bx1 - bx0, by1 - by0)
    warped = sub.transform(size, Image.PERSPECTIVE, co, Image.BILINEAR)
    mask = Image.new("L", sub.size, 255).transform(size, Image.PERSPECTIVE, co, Image.BILINEAR)
    img.paste(warped, (bx0, by0), mask)


def _beam(P, d, c, t, k):
    """The projector beam: a pale haze from the port to the screen, with dust turning in it."""
    if k <= 0:
        return
    x0, y0, x1, y1 = SCR
    pts = []
    for s in (0.0, 0.05, 0.15, 0.3, 0.5, 0.75, 1.0):
        for (X, Y) in ((x0, y0), (x1, y0), (x1, y1), (x0, y1)):
            q = (PORT[0] + (X - PORT[0]) * s, PORT[1] + (Y - PORT[1]) * s, PORT[2] + (0.06 - PORT[2]) * s)
            if P.depth(*q) > 2.2:  # (near the camera the cone would cover the whole frame as flat grey)
                pts.append(P.p(*q))
    if len(pts) >= 3:
        hull = _hull(pts)
        glow(d, c, hull, col=(220, 228, 255), alpha=0.1 * k, blur=26)
        # a brighter core near the port
        core = []
        for s in (0.0, 0.05, 0.12):
            for (X, Y) in ((x0 * 0.4, y0), (x1 * 0.4, y0), (x1 * 0.4, y1), (x0 * 0.4, y1)):
                q = (PORT[0] + (X - PORT[0]) * s, PORT[1] + (Y - PORT[1]) * s, PORT[2] + (0.06 - PORT[2]) * s)
                if P.depth(*q) > 0.15:
                    core.append(P.p(*q))
        if len(core) >= 3:
            glow(d, c, _hull(core), col=(255, 250, 235), alpha=0.12 * k, blur=14)
    elif P.depth(0, 4.5, 8) > 0 and P.pos[2] > 15:  # the camera is in the beam itself
        glow(d, c, [(-200, -200), (W + 200, -200), (W + 200, H + 200), (-200, H + 200)], col=(220, 228, 255), alpha=0.06 * k)
    rnd = random.Random(11)
    for i in range(46):
        s = rnd.uniform(0.15, 0.95)
        u, v = rnd.uniform(-0.45, 0.45), rnd.uniform(-0.45, 0.45)
        X = PORT[0] + (u * (x1 - x0)) * s + math.sin(t * 0.3 + i) * 0.12
        Y = PORT[1] + (4.55 + v * (y1 - y0) - PORT[1]) * s + math.sin(t * 0.21 + i * 2.1) * 0.15
        Z = PORT[2] + (0.06 - PORT[2]) * s
        dep = P.depth(X, Y, Z)
        if dep < 2.2:
            continue
        sx, sy = P.p(X, Y, Z)
        if -20 < sx < W + 20 and -20 < sy < H + 20:
            r = max(0.8, P.F * 0.012 / dep)
            tw = 0.5 + 0.5 * math.sin(t * 1.7 + i * 3.3)
            circ(d, c, sx, sy, r, fill=mix((120, 120, 140), (240, 242, 255), tw * k), w=0)


def _hull(pts):
    pts = sorted(set((round(x, 1), round(y, 1)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cross(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _layer(d, c, t, layer, view="stage", seats=None, split=None, **kw):
    P = cine_cam(view, kw)
    lit = kw.get("lit", 1.0)
    if layer == 0:
        _room(P, d, c, t, kw)
    if split is None:
        lo, hi = -1e9, -1e9
    elif isinstance(split, (list, tuple)):
        lo, hi = split
    else:
        lo, hi = -1e9, split
    items = _seat_items(P, seats or {}, 0)
    for dep, kind, args in sorted(items, key=lambda v: -v[0]):
        if layer == 0 and dep <= hi:
            continue
        if layer == 1 and not (lo < dep <= hi):
            continue
        if layer == 2 and dep > lo:
            continue
        _draw_item(P, d, c, kind, args, t, lit)
    if layer == 2:
        _beam(P, d, c, t, kw.get("beam", 0.0))
        sk = kw.get("screen_light", 0.0)
        if sk > 0:  # the screen's flickering light over the room
            fk = sk * (0.85 + 0.15 * math.sin(t * 23.0) * math.sin(t * 7.3))
            glow(d, c, [(-200, -200), (W + 200, -200), (W + 200, H + 200), (-200, H + 200)], col=(190, 205, 240),
                 alpha=0.07 * fk)


def cinema(d, c, t=0.0, **kw):
    _layer(d, c, t, 0, **kw)


def cinema_front(d, c, t=0.0, **kw):
    _layer(d, c, t, 1, **kw)


def cinema_top(d, c, t=0.0, **kw):
    _layer(d, c, t, 2, **kw)


# ------------------------------------------------------------------ the ticket stub on the carpet (macro)
def ticket(d, c, t=0.0, name="NICO", seat="H13", date="DEC 15", **_):
    rect(d, c, -300, -300, W + 300, H + 300, fill=(70, 18, 24), w=0)
    rnd = random.Random(3)
    for i in range(-6, 12):  # carpet: gold diamonds on dark red, a few popcorn kernels
        for j in range(-4, 20):
            x, y = i * 90 + (j % 2) * 45, j * 80
            poly(d, c, [(x, y - 30), (x + 30, y), (x, y + 30), (x - 30, y)], (92, 30, 32), w=0)
            poly(d, c, [(x, y - 10), (x + 10, y), (x, y + 10), (x - 10, y)], (128, 82, 46), w=0)
    for i in range(7):
        x, y = rnd.uniform(40, 680), rnd.uniform(200, 1200)
        if 150 < x < 570 and 440 < y < 860:
            continue
        for k in range(3):
            circ(d, c, x + rnd.uniform(-8, 8), y + rnd.uniform(-8, 8), rnd.uniform(6, 9), fill=(246, 232, 190), w=1.5)

    def draw(dd):
        from .draw import Cam
        x0, y0, x1, y1 = 165, 470, 555, 830
        rect(dd, c, x0 + 10, y0 + 12, x1 + 10, y1 + 12, fill=(30, 8, 10), w=0)
        rect(dd, c, x0, y0, x1, y1, fill=(236, 214, 170), w=4)
        for yy in range(int(y0) + 8, int(y1), 18):  # torn perforated edge at the bottom
            pass
        rect(dd, c, x0 + 14, y0 + 14, x1 - 14, y1 - 14, fill=None, outline=(150, 40, 40), w=3)
        props.fit_text(dd, c, "RIALTO THEATER", x0 + 30, y0 + 26, x1 - 30, y0 + 80, color=(150, 40, 40), max_px=40)
        props.fit_text(dd, c, "ADMIT ONE", x0 + 30, y0 + 90, x1 - 30, y0 + 150, color=(40, 30, 30), max_px=54)
        line(dd, c, [(x0 + 30, y0 + 165), (x1 - 30, y0 + 165)], w=2, fill=(150, 40, 40))
        props.fit_text(dd, c, f"ROW {seat[0]}   SEAT {seat[1:]}", x0 + 30, y0 + 178, x1 - 30, y0 + 228, color=(40, 30, 30),
                       max_px=40)
        props.fit_text(dd, c, date + "  ·  12:00 AM", x0 + 30, y0 + 234, x1 - 30, y0 + 270, color=(90, 70, 60), max_px=26)
        props.fit_text(dd, c, name, x0 + 30, y0 + 280, x1 - 30, y0 + 342, color=(20, 20, 24), max_px=56)
        for i in range(14):  # perforation along the right edge
            circ(dd, c, x1 - 4, y0 + 14 + i * 25, 4, fill=(70, 18, 24), w=0)
    from .draw import rotated
    rotated(d, c, 360, 650, -8, draw)


SETS = {
    "cinema": (cinema, cinema_front, cinema_top),
    "ticket": (ticket, None),
}
