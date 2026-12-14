"""Ski mountain at dusk (ep010, 'Last Chair'): the chairlift stopped halfway up, the slope 40 ft below,
the towers with their lamps and speakers, the dark operator's booth at the bottom and the lodge lights.

Everything is one 3D world (engine/proj.py, metres). Z runs uphill, Y up, X across the slope.
The ground is a plane y = SL * z (a 23 degree slope) that flattens into the valley at the bottom.
Up line (the one Nico rides, riders face +Z) at X = 0, down line at X = -5 (riders face -Z).
Chairs every 14 m; Nico's chair (chair 40) is the one at z = run (run = how far the lift has moved).
The seat hangs 2.4 m under the cable, 12 m (40 ft) above the snow. Nico sits on the left half (X = -0.3),
the right half (X = +0.3) is empty.

Views on Nico's chair move with it (run): pov_up (his eyes looking up the line at the chair ahead),
pov_down (his eyes looking down between his knees), front (in front of the chair, facing him), side_close
(beside the chair), ahead (close on the chair ahead). Other views: side (wide, from across the slope),
under (from the snow, looking up), tower (the next tower's lamp and speaker), booth (telephoto down to the
operator's booth), ground (on the snow: cam_x / cam_y above the snow / cam_z / yaw / pitch / F).
Any view takes cam_x / cam_y / cam_z / yaw / pitch / F overrides.
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow
from .proj import Proj

SL = 0.42           # slope (rise per metre uphill)
CAB = 14.4          # cable height above the snow
HANG = 2.4          # grip to seat
SPACING = 10.0
DOWN_X = -5.0
TOWERS = [-84.0, 28.0, 84.0, 140.0, 196.0]
VALLEY_Z = -120.0
TOP_Z = 250.0

SKY_TOP = (12, 16, 40)
SKY_MID = (34, 38, 84)
SKY_LOW = (96, 72, 112)
GLOWC = (196, 120, 110)
SNOW = (200, 210, 232)
SNOW_D = (150, 162, 196)
FOG = (58, 62, 104)
PINE = (18, 32, 38)
PINE_L = (30, 50, 56)
STEEL = (84, 90, 106)
STEEL_D = (56, 60, 74)
SEAT = (40, 66, 120)
SEAT_D = (28, 46, 88)
LAMP = (255, 214, 150)
JEANS = (70, 92, 140)
GREY = (150, 152, 160)


def gy(z):
    """Snow height at z (the slope, flat in the valley)."""
    if z < VALLEY_Z:
        return SL * VALLEY_Z
    return SL * min(z, TOP_Z)


def cable_y(z):
    return SL * z + CAB


def seat_y(z):
    return cable_y(z) - HANG


def fogc(col, dep, k=1.0):
    return mix(col, FOG, max(0.0, min(0.82, (dep - 10) / 170 * k)))


ON_CHAIR = ("pov_up", "pov_down", "front", "side_close", "ahead", "back", "behind", "booth", "side_mid", "side_near", "side_arrive", "drop")


def lift_cam(view, kw):
    run = kw.get("run", 0.0)
    v = dict(
        pov_up=((-0.3, 12.82, 0.1), 20, 0, 520),
        pov_down=((-0.3, 12.86, 0.16), 70, 0, 520),
        drop=((-0.3, 11.5, 0.2), 82, 0, 560),
        front=((-0.15, 12.95, 3.0), 10, 180, 560),
        side_close=((-3.4, 12.75, 0.25), 12, 90, 520),
        ahead=((-0.6, seat_y(SPACING) - 0.75, SPACING - 2.7), -8, 8, 620),
        behind=((0.3, 13.0, -2.2), -11, -1, 800),
        back=((-0.3, 12.85, 0.0), 26, 180, 1500),
        side=((20.0, 14.5, 7.0), 4, -90, 700),
        under=((2.0, gy(1.5) + 0.3, 1.5), -80, -76, 1300),
        side_near=((7.0, 12.6, 4.0), -9, -90, 520),
        side_arrive=((4.5, 12.6, 1.8), -9, -90, 520),
        tower=((1.0, cable_y(28) - 1.2, 25.0), -4, -45, 700),
        side_mid=((10.0, 14.1, 5.0), 0, -90, 540),
        booth=((-0.3, 12.85, 0.0), 28.0, 173.4, 1700),
        ground=((3.0, 1.4, -6.0), -10, -20, 520),
    ).get(view, ((20.0, 14.5, 7.0), 4, -90, 700))
    (px, py, pz), pitch, yaw, F = v
    px, py, pz = kw.get("cam_x", px), kw.get("cam_y", py), kw.get("cam_z", pz)
    if view == "ground":  # cam_y is the height above the snow there
        py = gy(pz) + kw.get("cam_y", 1.4)
    if view in ON_CHAIR:
        pz += run
        py += SL * run
    return Proj((px, py, pz), pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", F))


# ------------------------------------------------------------------ pieces of the world
def _sky(P, d, c, t):
    rect(d, c, -500, -1500, W + 500, H + 1500, fill=SKY_TOP, w=0)
    th = math.degrees(math.asin(max(-1.0, min(1.0, P.f[1]))))  # camera elevation (positive = looking up)
    bands = [(-30, SKY_LOW), (0, SKY_LOW), (4, mix(SKY_LOW, SKY_MID, 0.5)), (10, SKY_MID), (24, mix(SKY_MID, SKY_TOP, 0.5)),
             (45, SKY_TOP), (90, SKY_TOP)]

    def ys(e):
        a = math.radians(e - th)
        if a > math.radians(84):
            return -2000
        if a < math.radians(-84):
            return 4000
        return P.cy - P.F * math.tan(a)
    for (e0, c0), (e1, c1) in zip(bands, bands[1:]):
        n = 6
        for i in range(n):
            ea, eb = e0 + (e1 - e0) * i / n, e0 + (e1 - e0) * (i + 1) / n
            y0, y1 = ys(eb), ys(ea)
            if y1 < -600 or y0 > H + 600:
                continue
            rect(d, c, -500, max(-1500, y0), W + 500, min(H + 1500, y1 + 1), fill=mix(c0, c1, (i + 0.5) / n), w=0)
    # last light low on the horizon, behind the far ridges (west = -X)
    gx, gy_ = P.p(-900, 40, -300)
    if P.depth(-900, 40, -300) > 0.55 * math.dist(P.pos, (-900, 40, -300)):
        glow(d, c, circle=(gx, gy_, 520), col=GLOWC, alpha=0.18, blur=160)
    rnd = random.Random(7)
    for i in range(120):  # stars in the dark top of the sky
        a, e = rnd.uniform(0, 2 * math.pi), rnd.uniform(18, 80)
        X, Y, Z = math.cos(a) * math.cos(math.radians(e)), math.sin(math.radians(e)), math.sin(a) * math.cos(math.radians(e))
        if P.depth(P.pos[0] + X * 900, P.pos[1] + Y * 900, P.pos[2] + Z * 900) < 1:
            continue
        sx, sy = P.p(P.pos[0] + X * 900, P.pos[1] + Y * 900, P.pos[2] + Z * 900)
        tw = 0.6 + 0.4 * math.sin(t * 2.0 + i * 1.7)
        circ(d, c, sx, sy, 1.1 + 0.6 * (i % 3 == 0), fill=mix(SKY_TOP, (220, 226, 250), min(1.0, (e - 14) / 30) * tw), w=0)


def _ridges(P, d, c):
    """Far mountain ridges all around (silhouettes, lighter with distance)."""
    for dist, hmul, col, seed in ((1400, 1.0, (52, 56, 100), 2), (900, 0.8, (38, 42, 80), 5), (520, 0.55, (28, 32, 62), 9)):
        rnd = random.Random(seed)
        pts = []
        n = 72
        hs = [rnd.uniform(0.3, 1.0) for _ in range(n)]
        for i in range(n + 1):
            a = 2 * math.pi * i / n
            hh = (hs[i % n] * 0.6 + hs[(i + 1) % n] * 0.4) * 160 * hmul + 40
            X, Z = P.pos[0] + math.cos(a) * dist, P.pos[2] + math.sin(a) * dist
            base = gy(VALLEY_Z)
            pts.append(((X, base + hh, Z), (X, base, Z)))
        for (a0, b0), (a1, b1) in zip(pts, pts[1:]):
            mz = (a0[2] + a1[2]) / 2
            mx = (a0[0] + a1[0]) / 2
            if P.depth(mx, a0[1], mz) < 0.35 * dist:
                continue
            P.quad(d, c, [a0, a1, b1, b0], col, w=0)


def _ground(P, d, c, t, view, tracks=None, tk=1.0):
    # valley floor and the slope (lit snow, falling off into blue fog with distance)
    G = 1600
    P.quad(d, c, [(-G, gy(VALLEY_Z), -G), (G, gy(VALLEY_Z), -G), (G, gy(VALLEY_Z), VALLEY_Z), (-G, gy(VALLEY_Z), VALLEY_Z)],
           fogc(SNOW_D, 400), w=0)
    _ridges(P, d, c)
    P.quad(d, c, [(-G, gy(VALLEY_Z), VALLEY_Z), (G, gy(VALLEY_Z), VALLEY_Z), (G, gy(TOP_Z), TOP_Z), (-G, gy(TOP_Z), TOP_Z)],
           fogc(SNOW_D, 200), w=0)
    # the summit: a steeper snowy face above the top of the run, with dark rock bands
    for X0, X1, z1, h1 in ((-260, 40, 330, 190), (-40, 300, 360, 170)):
        dep = max(1.0, P.depth((X0 + X1) / 2, gy(TOP_Z), TOP_Z + 40))
        P.quad(d, c, [(X0 - 60, gy(TOP_Z), TOP_Z), (X1 + 60, gy(TOP_Z), TOP_Z), ((X0 + X1) / 2 + 30, h1, z1),
                      ((X0 + X1) / 2 - 30, h1, z1)], fogc(mix(SNOW_D, SNOW, 0.4), dep * 1.3), w=0)
        for k in range(3):
            u = 0.3 + k * 0.2
            P.seg(d, c, (X0 + (X1 - X0) * 0.2, gy(TOP_Z) + (h1 - gy(TOP_Z)) * u, TOP_Z + (z1 - TOP_Z) * u),
                  ((X0 + X1) / 2, gy(TOP_Z) + (h1 - gy(TOP_Z)) * (u + 0.1), TOP_Z + (z1 - TOP_Z) * (u + 0.1)), w=3,
                  fill=fogc((70, 72, 96), dep * 1.3))
    # distance bands along the slope (strips of constant z)
    zs = [VALLEY_Z, -80, -50, -30, -18, -10, -4, 0, 4, 10, 18, 30, 50, 80, 120, 170, TOP_Z]
    for z0, z1 in zip(zs, zs[1:]):
        X0 = P.pos[0]
        dep = max(1.0, P.depth(X0, gy((z0 + z1) / 2), (z0 + z1) / 2))
        col = fogc(mix(SNOW, SNOW_D, 0.35 + 0.25 * math.sin(z0 * 0.07)), dep)
        P.quad(d, c, [(X0 - 300, gy(z0), z0), (X0 + 300, gy(z0), z0), (X0 + 300, gy(z1), z1), (X0 - 300, gy(z1), z1)], col, w=0)
    # the groomed run under the lift: two soft edges and corduroy lines
    for X in (-9.0, 8.0):
        for z0 in range(-110, 240, 8):
            a, b = (X, gy(z0) + 0.02, z0), (X + 0.6 * math.sin(z0 * 0.1), gy(z0 + 8) + 0.02, z0 + 8)
            dep = P.depth(*a)
            if dep > 1:
                P.seg(d, c, a, b, w=max(1.0, min(4.0, 300 / dep)), fill=fogc(SNOW_D, dep))
    near = view in ("pov_down", "under", "ground")
    for X in [x * 0.9 for x in range(-9, 9)] if near else [x * 1.8 for x in range(-4, 4)]:
        for z0 in range(-40, 60, 6):
            a, b = (X, gy(z0) + 0.01, z0), (X, gy(z0 + 6) + 0.01, z0 + 6)
            dep = P.depth(*a)
            if 1 < dep < 90:
                P.seg(d, c, a, b, w=max(0.8, min(2.4, 120 / dep)), fill=fogc(mix(SNOW, SNOW_D, 0.55), dep))
    # snow lumps / small shadows that give the slope texture
    rnd = random.Random(31)
    for i in range(260):
        X, Z = rnd.uniform(-30, 30), rnd.uniform(-60, 90)
        dep = P.depth(X, gy(Z), Z)
        if dep < 1.5 or dep > 120:
            continue
        r = 0.5 + rnd.random() * 0.9
        pts = [(X + math.cos(a) * r, gy(Z) + 0.01, Z + math.sin(a) * r * 0.6) for a in [k * math.pi / 4 for k in range(8)]]
        P.quad(d, c, pts, fogc(mix(SNOW_D, SNOW, 0.3), dep), w=0)
    if tracks:
        _tracks(P, d, c, tracks, tk)


def _tracks(P, d, c, tracks, tk=1.0):
    """Marks in the snow: [kind, X0, Z0, X1, Z1, k]. kind 'trench' = the furrow someone wading leaves,
    'steps' = a line of footprints, 'hole' = the crater a fall leaves (X0, Z0 = centre, X1 = radius)."""
    for tr in tracks:
        kind = tr[0]
        if kind == "hole":
            X, Z, r = tr[1], tr[2], tr[3]
            pts = [(X + math.cos(a) * r, gy(Z) + 0.02, Z + math.sin(a) * r) for a in [k * math.pi / 10 for k in range(20)]]
            rnd_ = random.Random(int(X * 100 + Z * 10))
            for k in range(14):  # chunks of snow thrown up round the rim
                a_ = 2 * math.pi * k / 14 + rnd_.random() * 0.3
                rr = r * (1.15 + 0.35 * rnd_.random())
                cx_, cz_ = X + math.cos(a_) * rr, Z + math.sin(a_) * rr
                lump = [(cx_ + math.cos(b_) * 0.2, gy(cz_) + 0.05, cz_ + math.sin(b_) * 0.15) for b_ in [m * math.pi / 4 for m in range(8)]]
                sh_ = [(px_ + 0.05, py_ - 0.02, pz_ - 0.05) for px_, py_, pz_ in lump]
                P.quad(d, c, sh_, mix(SNOW_D, (90, 100, 140), 0.3), w=0)
                P.quad(d, c, lump, mix(SNOW, (250, 252, 255), 0.5), w=0)
            P.quad(d, c, pts, mix(SNOW_D, (70, 80, 120), 0.45), w=2)
            inner = [(X + math.cos(a) * r * 0.62, gy(Z) + 0.02, Z + math.sin(a) * r * 0.62 + 0.1) for a in [k * math.pi / 10 for k in range(20)]]
            P.quad(d, c, inner, (60, 70, 110), w=0)
            continue
        X0, Z0, X1, Z1 = tr[1:5]
        k = tr[5] if len(tr) > 5 else 1.0
        if k == "tk":  # grows with the set's tk (a trench being dug as he wades)
            k = tk
        if k <= 0:
            continue
        X1 = X0 + (X1 - X0) * k
        Z1 = Z0 + (Z1 - Z0) * k
        if kind == "trench":
            L = math.hypot(X1 - X0, Z1 - Z0) or 1e-3
            nx, nz = -(Z1 - Z0) / L * 0.42, (X1 - X0) / L * 0.42
            q = [(X0 + nx, gy(Z0) + 0.02, Z0 + nz), (X1 + nx, gy(Z1) + 0.02, Z1 + nz),
                 (X1 - nx, gy(Z1) + 0.02, Z1 - nz), (X0 - nx, gy(Z0) + 0.02, Z0 - nz)]
            P.quad(d, c, q, (88, 100, 146), w=2)
            q2 = [(X0 + nx * 0.4, gy(Z0) + 0.02, Z0 + nz * 0.4), (X1 + nx * 0.4, gy(Z1) + 0.02, Z1 + nz * 0.4),
                  (X1 - nx * 0.4, gy(Z1) + 0.02, Z1 - nz * 0.4), (X0 - nx * 0.4, gy(Z0) + 0.02, Z0 - nz * 0.4)]
            P.quad(d, c, q2, (66, 76, 118), w=0)
        else:  # footprints
            L = math.hypot(X1 - X0, Z1 - Z0)
            n = int(L / 0.7)
            for i in range(n + 1):
                u = i / max(1, n)
                X, Z = X0 + (X1 - X0) * u + (0.16 if i % 2 else -0.16), Z0 + (Z1 - Z0) * u
                pts = [(X + math.cos(a) * 0.13, gy(Z) + 0.02, Z + math.sin(a) * 0.24) for a in [k_ * math.pi / 5 for k_ in range(10)]]
                P.quad(d, c, pts, (92, 104, 150), w=0)


def _trees():
    rnd = random.Random(14)
    out = []
    tries = 0
    while len(out) < 170 and tries < 6000:
        tries += 1
        X = rnd.choice((-1, 1)) * rnd.uniform(9, 90) - 2.5
        Z = rnd.uniform(-150, 240)
        if any(abs(X - a) < 4.5 and abs(Z - b) < 4.5 for a, b, *_ in out):
            continue
        out.append((X, Z, rnd.uniform(8, 15), rnd.random()))
    return out


TREES = _trees()


def _pine(P, d, c, X, Z, h, seed, t, dep):
    base = gy(Z)
    (bx, by) = P.p(X, base, Z)
    tx, ty = P.p(X, base + h, Z)
    sc = P.F / dep
    tw = 0.3 * sc
    pine, pine_l, snow = fogc(PINE, dep), fogc(PINE_L, dep), fogc(SNOW, dep)
    poly(d, c, [(bx - tw, by), (bx + tw, by), (tx + tw * 0.2, ty), (tx - tw * 0.2, ty)], fogc((40, 34, 36), dep), w=1.5)
    rnd = random.Random(int(seed * 1000))
    n = 6
    ux, uz = P.r[0], P.r[2]  # tiers face the camera (billboards), never edge-on
    for i in range(n):
        y0 = base + h * (0.14 + 0.135 * i)
        wd = (2.4 - 0.34 * i) * (0.85 + 0.3 * rnd.random())
        lx, ly = P.p(X - wd * ux, y0, Z - wd * uz)
        rx_, ry_ = P.p(X + wd * ux, y0, Z + wd * uz)
        cx_, cy_ = P.p(X, y0 + 1.9, Z)
        pts = [(lx, ly), (cx_, cy_), (rx_, ry_)]
        poly(d, c, pts, pine, w=1.5 if dep < 60 else 0)
        # a cap of snow lying on each tier
        k = 0.55
        poly(d, c, [(lx + (cx_ - lx) * 0.25, ly + (cy_ - ly) * 0.25), (cx_, cy_), (rx_ + (cx_ - rx_) * 0.25, ry_ + (cy_ - ry_) * 0.25),
                    (cx_ + (rx_ - cx_) * k * 0.5, cy_ + (ry_ - cy_) * k * 0.62), (cx_, cy_ + (ly - cy_) * k * 0.4),
                    (cx_ + (lx - cx_) * k * 0.5, cy_ + (ly - cy_) * k * 0.62)], snow, w=0)
        line(d, c, [(lx, ly), (rx_, ry_)], w=max(1.0, 0.12 * sc), fill=pine_l)


def _pine_top(P, d, c, X, Z, h, seed, t):
    """A pine seen from above (pov_down): a dark star with snow on top."""
    rnd = random.Random(int(seed * 1000) + 3)
    for hh, rr, col in ((0.45, 2.4, PINE), (0.7, 1.6, mix(PINE, SNOW_D, 0.35)), (0.92, 0.8, SNOW)):
        cx_, cy_ = P.p(X, gy(Z) + h * hh, Z)
        dep = P.depth(X, gy(Z) + h * hh, Z)
        if dep < 0.5:
            continue
        sc = P.F / dep
        pts = []
        nb = 9
        for i in range(nb * 2):
            a = math.pi * i / nb + seed * 3
            r = rr * (1.0 if i % 2 == 0 else 0.55) * (0.85 + 0.3 * rnd.random())
            pts.append((cx_ + math.cos(a) * r * sc, cy_ + math.sin(a) * r * sc * 0.8))
        poly(d, c, pts, fogc(col, dep), w=1.5)


def _tower(P, d, c, z, t, lamp=1.0, speaker=True):
    X = -2.5
    top = cable_y(z) + 0.5
    base = gy(z)
    dep = P.depth(X, (top + base) / 2, z)
    if dep < 0.3:
        return
    col = fogc(STEEL, dep)
    P.box(d, c, X - 0.32, base, z - 0.32, X + 0.32, top, z + 0.32, col, w=2)
    P.box(d, c, -5.9, top - 0.25, z - 0.2, 0.9, top + 0.15, z + 0.2, fogc(STEEL_D, dep), w=2)   # crossarm
    for lx in (0.0, DOWN_X):  # sheave trains under the cable
        P.box(d, c, lx - 0.12, cable_y(z) - 0.25, z - 1.1, lx + 0.12, top - 0.25, z + 1.1, fogc(STEEL_D, dep), w=1.5)
        for k in (-0.8, -0.27, 0.27, 0.8):
            sx, sy = P.p(lx, cable_y(z) - 0.02, z + k)
            circ(d, c, sx, sy, max(1.5, 0.17 * P.F / dep), fill=fogc((30, 32, 40), dep), w=1)
    # ladder rungs up the pole
    for k in range(int((top - base) / 0.9)):
        yy = base + 1.2 + k * 0.9
        P.seg(d, c, (X - 0.33, yy, z - 0.33), (X + 0.33, yy, z - 0.33), w=max(1.0, 0.04 * P.F / dep), fill=fogc(STEEL_D, dep))
    # lamp on top of the crossarm
    lx_, ly_ = P.p(X, top + 0.5, z)
    P.box(d, c, X - 0.25, top + 0.15, z - 0.2, X + 0.25, top + 0.5, z + 0.2, fogc((40, 42, 50), dep), w=1.5)
    if lamp > 0:
        r = max(3.0, 0.22 * P.F / dep)
        glow(d, c, circle=(lx_, ly_ + r * 0.6, r * 9), col=LAMP, alpha=0.16 * lamp, blur=r * 4)
        ell(d, c, lx_, ly_ + r * 0.5, r * 1.3, r * 0.7, fill=mix((70, 60, 50), LAMP, lamp), w=1)
    if speaker:  # a horn loudspeaker on the pole, facing down the line
        hy = cable_y(z) - 1.6
        a = P.p(X + 0.33, hy, z - 0.05)
        b = P.p(X + 1.0, hy - 0.35, z + 0.55)
        r0, r1 = 0.1 * P.F / dep, 0.42 * P.F / dep
        ang = math.atan2(b[1] - a[1], b[0] - a[0])
        nx, ny = -math.sin(ang), math.cos(ang)
        poly(d, c, [(a[0] + nx * r0, a[1] + ny * r0), (b[0] + nx * r1, b[1] + ny * r1), (b[0] - nx * r1, b[1] - ny * r1),
                    (a[0] - nx * r0, a[1] - ny * r0)], fogc((190, 190, 196), dep), w=2)
        ell(d, c, b[0], b[1], r1 * 0.45, r1, fill=fogc((30, 30, 36), dep), w=2)
        for k in (-0.5, 0.0, 0.5):  # grille
            line(d, c, [(b[0] - r1 * 0.3, b[1] + k * r1 * 0.8), (b[0] + r1 * 0.3, b[1] + k * r1 * 0.8)], w=1.5, fill=(80, 80, 90))
        P.seg(d, c, (X + 0.33, hy + 0.15, z), (X + 0.33, hy - 1.2, z), w=max(1.0, 0.03 * P.F / dep), fill=(20, 20, 24))  # cable


def _rot(G, p, sw):
    """Rotate point p round the grip G about the X axis by sw degrees (the chair swinging fore and aft)."""
    a = math.radians(sw)
    dy, dz = p[1] - G[1], p[2] - G[2]
    return (p[0], G[1] + dy * math.cos(a) - dz * math.sin(a), G[2] + dy * math.sin(a) + dz * math.cos(a))


def chair_pts(z, X=0.0, face=1, sw=0.0):
    """Key points of a chair hanging at cable position z (face +1 = riders face +Z)."""
    G = (X, cable_y(z), z)
    S = seat_y(z)

    def q(x, y, zz):  # local (x across, y up from the seat, zz forward) -> world
        return _rot(G, (X + x * face, S + y, z + zz * face), sw)
    return G, q


def _chair(P, d, c, z, X=0.0, face=1, sw=0.0, part="all", legs=None, t=0.0):
    """A double chair. part 'all', 'back' (hanger, top bar, backrest, seat) or 'bar' (the safety bar, drawn over
    the riders). legs = dict(k, swing, who, rate) : legs hanging under the empty seat (who 'mimic' / 'both')."""
    G, q = chair_pts(z, X, face, sw)
    dep = P.depth(*q(0, 0.3, 0))
    if dep < 0.15:
        return
    wpx = lambda m: max(1.0, m * P.F / max(0.2, dep))
    metal = fogc(STEEL_D, dep, 0.6)
    behind = P.depth(*q(0, 0.3, 0.6)) > P.depth(*q(0, 0.3, -0.6))  # camera is behind the chair (sees the backrest)
    if part in ("all", "back"):
        if legs and legs.get("k", 0) > 0 and behind:
            _hanging_legs(P, d, c, q, legs, t, dep)
        P.seg(d, c, G, q(0, 1.3, -0.36), w=wpx(0.07), fill=metal)                    # hanger
        P.seg(d, c, q(-0.64, 1.3, -0.36), q(0.64, 1.3, -0.36), w=wpx(0.05), fill=metal)   # top bar, high over the heads
        for sx in (-1, 1):
            P.seg(d, c, q(sx * 0.64, 1.3, -0.36), q(sx * 0.64, 0.02, -0.3), w=wpx(0.045), fill=metal)
            P.seg(d, c, q(sx * 0.64, 0.02, -0.3), q(sx * 0.64, 0.02, 0.27), w=wpx(0.045), fill=metal)
        back_q = [q(-0.6, 0.1, -0.31), q(0.6, 0.1, -0.31), q(0.6, 0.66, -0.36), q(-0.6, 0.66, -0.36)]
        seat_top = [q(-0.6, 0.0, -0.3), q(0.6, 0.0, -0.3), q(0.6, 0.0, 0.26), q(-0.6, 0.0, 0.26)]
        seat_front = [q(-0.6, 0.0, 0.26), q(0.6, 0.0, 0.26), q(0.6, -0.11, 0.28), q(-0.6, -0.11, 0.28)]
        seat_under = [q(-0.6, -0.11, 0.28), q(0.6, -0.11, 0.28), q(0.6, -0.11, -0.3), q(-0.6, -0.11, -0.3)]
        seat_back = [q(-0.6, 0.0, -0.3), q(0.6, 0.0, -0.3), q(0.6, -0.11, -0.3), q(-0.6, -0.11, -0.3)]
        cam_above = P.pos[1] > q(0, 0.0, 0)[1]
        faces = []
        faces.append((P.depth(*q(0, 0.38, -0.33)), back_q, fogc(SEAT, dep, 0.6), "back"))
        if cam_above:
            faces.append((P.depth(*q(0, 0, 0)), seat_top, fogc(shade(SEAT, 1.12), dep, 0.6), "top"))
        else:
            faces.append((P.depth(*q(0, -0.11, 0)), seat_under, fogc(SEAT_D, dep, 0.6), "under"))
        if not behind:
            faces.append((P.depth(*q(0, -0.05, 0.27)), seat_front, fogc(SEAT_D, dep, 0.6), "front"))
        else:
            faces.append((P.depth(*q(0, -0.05, -0.3)), seat_back, fogc(SEAT_D, dep, 0.6), "sback"))
        for _, pts, col, nm in sorted(faces, key=lambda f: -f[0]):
            P.quad(d, c, pts, col, w=wpx(0.012))
            if nm == "back":  # padding seam
                P.seg(d, c, q(-0.6, 0.38, -0.335), q(0.6, 0.38, -0.335), w=wpx(0.01), fill=fogc(SEAT_D, dep, 0.6))
                P.seg(d, c, q(0, 0.1, -0.31), q(0, 0.66, -0.36), w=wpx(0.01), fill=fogc(SEAT_D, dep, 0.6))
        if legs and legs.get("k", 0) > 0 and not behind:
            _hanging_legs(P, d, c, q, legs, t, dep)
        # grip on the cable
        P.box(d, c, X - 0.09, cable_y(z) - 0.12, z - 0.18, X + 0.09, cable_y(z) + 0.08, z + 0.18, metal, w=1)
    if part in ("all", "bar"):
        for sx in (-1, 1):  # restraint bar: pivots on the top bar, comes forward over the heads, then down in front
            P.seg(d, c, q(sx * 0.64, 1.3, -0.36), q(sx * 0.64, 1.3, 0.5), w=wpx(0.04), fill=metal)
            P.seg(d, c, q(sx * 0.64, 1.3, 0.5), q(sx * 0.64, 0.42, 0.5), w=wpx(0.04), fill=metal)
        P.seg(d, c, q(-0.64, 0.42, 0.5), q(0.64, 0.42, 0.5), w=wpx(0.045), fill=metal)


def _hanging_legs(P, d, c, q, legs, t, dep):
    """Long legs hanging under an empty seat: jeans, a strip of grey shin, white sneakers with red soles.
    who 'mimic' (one pair at x = 0), 'both' (two pairs: the thing's and Nico's), 'nico' (Nico's only)."""
    from .chars_lift import shoe3d
    k = legs.get("k", 1.0)
    amp = legs.get("swing", 1.0)
    rate = legs.get("rate", 2.6)
    who = legs.get("who", "mimic")
    pairs = {"mimic": [(0.0, "mimic")], "both": [(-0.3, "nico"), (0.3, "mimic")], "nico": [(-0.3, "nico")],
             "sit": [(-0.3, "sit")], "sit_both": [(-0.3, "sit"), (0.3, "sit_m")]}[who]
    for cx_, kind in pairs:
        if kind in ("sit", "sit_m"):  # someone sitting: shins hang from the front edge of the seat
            for side in (-1, 1):
                a = amp * 0.55 * math.sin(t * rate + legs.get("ph", 0.0) + (0.0 if side < 0 else math.pi))
                kn = q(cx_ + side * 0.1, -0.02, 0.3)
                L = 0.46 if kind == "sit" else 0.62
                ft = (kn[0], kn[1] - L * math.cos(a), kn[2] + L * math.sin(a))
                wj = max(1.5, 0.12 * P.F / dep)
                P.seg(d, c, kn, ft, w=wj + 3, fill=OUT)
                P.seg(d, c, kn, ft, w=wj, fill=fogc(JEANS, dep, 0.6))
                if kind == "sit_m":
                    mid = (kn[0] + (ft[0] - kn[0]) * 0.45, kn[1] + (ft[1] - kn[1]) * 0.45, kn[2] + (ft[2] - kn[2]) * 0.45)
                    P.seg(d, c, mid, ft, w=wj * 0.7 + 3, fill=OUT)
                    P.seg(d, c, mid, ft, w=wj * 0.7, fill=fogc(GREY, dep, 0.6))
                shoe3d(P, d, c, ft, a, dep)
            continue
        long = kind == "mimic"
        thigh, shin = (0.55, 0.62) if long else (0.42, 0.46)
        ph_off = legs.get("ph", 0.0) + (legs.get("ph2", 0.0) if kind == "nico" else 0.0)
        kick = legs.get("kick", 0.0) if kind == "nico" else 0.0
        for side in (-1, 1):
            a = amp * 0.55 * math.sin(t * rate + ph_off + (0.0 if side < 0 else math.pi))
            a += kick * 0.6 * math.sin(t * 11 + side)
            hip = q(cx_ + side * 0.1, -0.12, 0.05)
            # thighs come down steeply from under the seat (it hangs on underneath), shins swing from the knee
            kn = q(cx_ + side * 0.12, -0.12 - thigh * k, 0.12)
            ft = (kn[0], kn[1] - shin * math.cos(a) * k, kn[2] + shin * math.sin(a) * k)
            mid = (kn[0] + (ft[0] - kn[0]) * 0.45, kn[1] + (ft[1] - kn[1]) * 0.45, kn[2] + (ft[2] - kn[2]) * 0.45)
            wj = max(1.5, 0.13 * P.F / dep)
            P.seg(d, c, hip, kn, w=wj + 3, fill=OUT)
            P.seg(d, c, hip, kn, w=wj, fill=fogc(JEANS, dep, 0.6))
            if long:  # its jeans are too short: a strip of grey shin above the shoe
                P.seg(d, c, kn, ft, w=wj * 0.7 + 3, fill=OUT)
                P.seg(d, c, kn, ft, w=wj * 0.7, fill=fogc(GREY, dep, 0.6))
                P.seg(d, c, kn, mid, w=wj * 0.95 + 3, fill=OUT)
                P.seg(d, c, kn, mid, w=wj * 0.95, fill=fogc(JEANS, dep, 0.6))
            else:
                P.seg(d, c, kn, ft, w=wj * 0.95 + 3, fill=OUT)
                P.seg(d, c, kn, ft, w=wj * 0.95, fill=fogc(JEANS, dep, 0.6))
            shoe3d(P, d, c, ft, a, dep)


def _lodge(P, d, c, t):
    """Bottom station (bull wheel shed + the operator's booth) and the lodge with its warm windows."""
    z0 = -112.0
    base = gy(z0)
    dep = P.depth(-2.5, base + 3, z0)
    if dep < 1:
        return
    P.box(d, c, -8.0, base, z0 - 6, 2.5, base + 5.5, z0 + 2, fogc((70, 74, 92), dep), w=1.5)       # shed
    P.box(d, c, -8.6, base + 5.5, z0 - 6.5, 3.1, base + 6.2, z0 + 2.5, fogc(SNOW, dep), w=1.5)      # snowy roof
    # the operator's booth: dark windows, door ajar
    bx0, bx1, bz0, bz1 = 11.0, 13.6, -110.5, -108.0
    P.box(d, c, bx0, base, bz0, bx1, base + 2.6, bz1, fogc((120, 70, 52), dep), w=1.5)
    P.box(d, c, bx0 - 0.3, base + 2.6, bz0 - 0.3, bx1 + 0.3, base + 2.9, bz1 + 0.3, fogc(SNOW, dep), w=1.2)
    # a lamp over the door, switched off, and the lift number on a sign
    P.box(d, c, bx0 + 0.4, base + 2.95, bz1 - 0.2, bx1 - 0.4, base + 3.5, bz1 + 0.02, fogc((230, 230, 220), dep), w=1)
    for wx in (bx0 + 0.3, bx0 + 1.4):
        P.quad(d, c, [(wx, base + 1.2, bz1 + 0.01), (wx + 0.9, base + 1.2, bz1 + 0.01), (wx + 0.9, base + 2.2, bz1 + 0.01),
                      (wx, base + 2.2, bz1 + 0.01)], (14, 16, 24), w=1)
    P.quad(d, c, [(bx0 - 0.01, base, bz1 - 0.4), (bx0 - 0.01, base, bz1 - 1.3), (bx0 - 0.6, base + 2.1, bz1 - 1.5),
                  (bx0 - 0.01, base + 2.1, bz1 - 0.4)], fogc((90, 56, 44), dep), w=1)  # door hanging open
    P.quad(d, c, [(bx0 - 0.005, base, bz1 - 0.4), (bx0 - 0.005, base, bz1 - 1.3), (bx0 - 0.005, base + 2.1, bz1 - 1.3),
                  (bx0 - 0.005, base + 2.1, bz1 - 0.4)], (8, 8, 12), w=0)
    # the operator's footprints: out of the open door, across the snow, towards the lift line... and they stop
    for i in range(9):
        u = i / 8
        fx_ = bx0 - 0.5 - u * 6.5 + (0.18 if i % 2 else -0.18)
        fz_ = bz1 - 0.9 + u * 3.0
        pts = [(fx_ + math.cos(a_) * 0.14, gy(fz_) + 0.03, fz_ + math.sin(a_) * 0.26) for a_ in [k_ * math.pi / 5 for k_ in range(10)]]
        P.quad(d, c, pts, (80, 90, 132), w=0)
    # a chair knocked over beside the door, the operator's radio lying in the snow
    P.box(d, c, bx0 - 1.6, base, bz1 - 0.6, bx0 - 1.15, base + 0.45, bz1 - 0.15, fogc((60, 40, 32), dep), w=1)
    P.box(d, c, bx0 - 2.6, base, bz1 + 0.4, bx0 - 2.45, base + 0.08, bz1 + 0.65, (24, 24, 28), w=1)
    rx_, ry_ = P.p(bx0 - 2.5, base + 0.1, bz1 + 0.5)
    glow(d, c, circle=(rx_, ry_, max(2.0, 0.12 * P.F / dep)), col=(255, 60, 40), alpha=0.8, blur=1)
    # the lodge further down, every window lit
    lz0, lz1, lx0, lx1 = -150.0, -132.0, -40.0, -14.0
    base = gy(VALLEY_Z)
    dep2 = P.depth((lx0 + lx1) / 2, base + 4, (lz0 + lz1) / 2)
    P.box(d, c, lx0, base, lz0, lx1, base + 7, lz1, fogc((92, 64, 50), dep2), w=1.5)
    P.quad(d, c, [(lx0 - 1, base + 7, lz1 + 1), (lx1 + 1, base + 7, lz1 + 1), (lx1 + 1, base + 11, (lz0 + lz1) / 2),
                  (lx0 - 1, base + 11, (lz0 + lz1) / 2)], fogc(SNOW, dep2), w=1.5)
    for i in range(7):
        for j in range(2):
            wx = lx0 + 1.5 + i * 3.5
            wy = base + 1.2 + j * 3
            P.quad(d, c, [(wx, wy, lz1 + 0.02), (wx + 1.8, wy, lz1 + 0.02), (wx + 1.8, wy + 1.6, lz1 + 0.02),
                          (wx, wy + 1.6, lz1 + 0.02)], (255, 196, 110), w=1)
    gx, gy_ = P.p((lx0 + lx1) / 2, base + 3, lz1)
    glow(d, c, circle=(gx, gy_, 0.6 * P.F * 16 / dep2), col=(255, 170, 90), alpha=0.16, blur=0.3 * P.F * 16 / dep2)


def _drop(P, d, c, dr):
    """Clumps of snow shaken off the cable one after another between z0 and z1 (k 0..1 = how far the shaking
    has travelled): each clump falls and breaks up as it goes."""
    z0, z1, k = dr["z0"], dr["z1"], dr.get("k", 0.0)
    n = int(abs(z1 - z0) / 0.7)
    rnd = random.Random(9)
    for i in range(n + 1):
        u = i / max(1, n)
        z = z0 + (z1 - z0) * u
        X = dr.get("x", 0.0)
        if k < u:  # still lying on the cable
            a = P.p(X, cable_y(z) + 0.05, z)
            dep = P.depth(X, cable_y(z), z)
            if dep > 0.3:
                ell(d, c, a[0], a[1], max(2.0, 0.12 * P.F / dep), max(1.5, 0.06 * P.F / dep), fill=SNOW, w=0)
            continue
        fall = (k - u) * dr.get("speed", 30.0)
        y = cable_y(z) - fall * fall * 0.5
        if y < gy(z):
            continue
        dep = P.depth(X, y, z)
        if dep < 0.3:
            continue
        for j in range(3):  # it breaks into a few pieces
            jx = (rnd.random() - 0.5) * 0.25 * min(1.0, fall)
            a = P.p(X + jx, y - j * 0.12 * min(1.0, fall), z + (rnd.random() - 0.5) * 0.2)
            circ(d, c, a[0], a[1], max(1.5, (0.09 - j * 0.02) * P.F / dep), fill=SNOW, w=0)


def _snowfall(d, c, t, k=1.0, seed=4):
    """Light snow drifting down in front of everything (screen space, enters above the frame, leaves below)."""
    if k <= 0:
        return
    rnd = random.Random(seed)
    for i in range(int(70 * k)):
        x0, y0 = rnd.uniform(-60, W + 60), rnd.uniform(0, H + 240)
        sp = rnd.uniform(40, 110)
        r = rnd.uniform(1.4, 3.6) * (sp / 80)
        y = (y0 + t * sp) % (H + 240) - 120
        x = x0 + math.sin(t * 0.8 + i) * 18
        circ(d, c, x, y, r, fill=(232, 236, 250), w=0)


# ------------------------------------------------------------------ the set
def lift(d, c, t=0.0, view="side", run=0.0, swing=0.0, sw0=0.0, legs=None, legs_ahead=None, lamp=1.0, tracks=None,
         lamp_z=None, hide_ahead=False, chair_front=False, **kw):
    """Back layer. run = metres the lift has moved since it stopped (animate it to move the chairs).
    swing = how much the other chairs rock (degrees) after the stop; sw0 = Nico's chair (only in views not on it).
    legs = legs hanging under Nico's chair (dict, see _hanging_legs); legs_ahead = under the chair ahead.
    tracks = marks in the snow (see _tracks)."""
    kw["run"] = run
    P = lift_cam(view, kw)
    _sky(P, d, c, t)
    _ground(P, d, c, t, view, tracks, kw.get("tk", 1.0))
    items = []
    for (X, Z, h, seed) in TREES:
        dep = P.depth(X, gy(Z) + h * 0.5, Z)
        if dep > 0.5:
            items.append((dep, "tree", (X, Z, h, seed)))
    for z in TOWERS:
        items.append((P.depth(-2.5, cable_y(z) - 4, z), "tower", z))
    items.append((P.depth(-2.5, gy(VALLEY_Z) + 3, -112), "lodge", None))
    # chairs on both lines
    for k in range(-9, 13) if view != "booth" else ():
        z = k * SPACING + run
        if k == 0:
            continue
        if hide_ahead and k == 1:
            continue
        sw = swing * math.sin(t * 2.1 + k * 1.3)
        items.append((P.depth(0, seat_y(z), z), "chair", (z, 0.0, 1, sw, legs_ahead if k == 1 else None)))
        zd = k * SPACING + 7 - run
        items.append((P.depth(DOWN_X, seat_y(zd), zd), "chair", (zd, DOWN_X, -1, -swing * math.sin(t * 2.1 + k), None)))
    if view != "booth":
        items.append((P.depth(0, seat_y(run), run), "nico_chair", None))
    items.sort(key=lambda v: -v[0])
    # the two cables first (thin lines, behind everything hanging from them)
    for X in (0.0, DOWN_X):
        a, b = (X, cable_y(-200), -200), (X, cable_y(320), 320)
        P.seg(d, c, a, b, w=2.2, fill=(24, 26, 34))
    if kw.get("drop"):
        _drop(P, d, c, kw["drop"])
    lift._front = []
    for dep, kind, args in items:
        if dep < 0.2 and kind != "nico_chair":
            continue
        if kind == "tree":
            if dep < (6 if view == "ground" else 4):
                continue
            X_, Z_, h_, _ = args
            if P.depth(X_, gy(Z_), Z_) < 1.0 or P.depth(X_, gy(Z_) + h_, Z_) < 1.0:
                continue
            if view in ("pov_down", "drop"):
                _pine_top(P, d, c, *args, t)
            else:
                _pine(P, d, c, *args, t, dep)
        elif kind == "tower":
            _tower(P, d, c, args, t, lamp=lamp)
        elif kind == "lodge":
            _lodge(P, d, c, t)
        elif kind == "chair":
            z, X, face, sw, lg = args
            _chair(P, d, c, z, X, face, sw, legs=lg, t=t)
        elif kind == "nico_chair":
            if view in ("pov_down", "pov_up", "booth", "back", "drop") or chair_front:
                continue  # we are sitting in it / it is drawn over the actors (seen from behind)
            _chair(P, d, c, run, 0.0, 1, sw0, part="back", legs=legs, t=t)
    if lamp_z is not None:  # a tower lamp right overhead: a pool of warm light
        pass


def lift_front(d, c, t=0.0, view="side", run=0.0, sw0=0.0, snow=1.0, pov=None, cover=None, chair_front=False, legs=None,
               no_bar=False, **kw):
    """Front layer: Nico's safety bar (over him), his own legs in the first-person views (pov = dict(swing,
    rate, ph, grip)), the snow in front of whoever is standing in it (cover = depth: snow nearer than this),
    and falling snow."""
    kw["run"] = run
    P = lift_cam(view, kw)
    if view in ("side_close", "side_near", "side_arrive", "side_mid", "side") and not chair_front:
        # the near side of the seat and its rail pass in front of whoever sits on it
        G, q = chair_pts(run, 0.0, 1, sw0)
        nx_ = -0.6 if P.pos[0] < 0 else 0.6
        dep = max(0.3, P.depth(*q(nx_, 0, 0)))
        P.quad(d, c, [q(nx_, 0.0, -0.3), q(nx_, 0.0, 0.26), q(nx_, -0.11, 0.28), q(nx_, -0.11, -0.3)], fogc(SEAT_D, dep, 0.6),
               w=max(1.0, 0.012 * P.F / dep))
        P.seg(d, c, q(nx_ * 1.07, 0.02, -0.3), q(nx_ * 1.07, 0.02, 0.27), w=max(1.0, 0.045 * P.F / dep), fill=fogc(STEEL_D, dep, 0.6))
    if chair_front:  # seen from behind: the whole chair (backrest) goes over whoever sits in it
        _chair(P, d, c, run, 0.0, 1, sw0, part="all", legs=legs, t=t)
    elif view not in ("pov_down", "pov_up", "under", "ground", "booth", "tower") and not no_bar:
        _chair(P, d, c, run, 0.0, 1, sw0, part="bar", t=t)
    if view in ("pov_down", "pov_up") and not (pov or {}).get("hide"):
        from .chars_lift import pov_legs
        pv = dict(pov or {})
        pv.pop("hide", None)
        pov_legs(d, c, t, view=view, **pv)
    if cover is not None:
        _cover(P, d, c, cover, kw.get("collars", []))
    if view not in ("booth",):
        _snowfall(d, c, t, snow * (0.5 if view == "side" else 1.0))


def lift_top(d, c, t=0.0, view="side", run=0.0, cover2=None, snow=1.0, **kw):
    """Top layer: snow in front of the nearest actor (cover2 = depth) - for two people standing in deep snow
    (the far one is an 'actor', the near one a 'front_actor')."""
    if cover2 is not None:
        kw["run"] = run
        P = lift_cam(view, kw)
        _cover(P, d, c, cover2, kw.get("collars2", []))


def _cover(P, d, c, split, collars):
    """The snow surface nearer than `split` metres, drawn over the legs of whoever stands sunk in it, plus a
    heaped collar of snow round each body (collars = [[X, Z, r], ...])."""
    fwd = (P.f[0], P.f[2])
    n = math.hypot(*fwd) or 1.0
    fwd = (fwd[0] / n, fwd[1] / n)
    side = (fwd[1], -fwd[0])
    cx_, cz_ = P.pos[0], P.pos[2]
    steps = 14
    for i in range(steps, 0, -1):
        r0, r1 = max(0.05, split * (i - 1) / steps - 0.02), split * i / steps
        q = []
        for r, sgn in ((r0, -1), (r0, 1), (r1, 1), (r1, -1)):
            X = cx_ + fwd[0] * r + side[0] * sgn * 60
            Z = cz_ + fwd[1] * r + side[1] * sgn * 60
            q.append((X, gy(Z) + 0.01, Z))
        dep = (r0 + r1) / 2
        P.quad(d, c, q, fogc(mix(SNOW, SNOW_D, 0.25 + 0.2 * (i / steps)), dep), w=0)
    for X, Z, r in collars:  # only the half of the heap on our side of the body (the far half is behind it)
        a0 = math.atan2(cz_ - Z, cx_ - X)
        pts = []
        for k in range(13):
            a = a0 - math.pi / 2 + math.pi * k / 12
            pts.append((X + math.cos(a) * r, gy(Z) + 0.1 + 0.06 * math.sin(k * 1.9), Z + math.sin(a) * r))
        pts += [(X + math.cos(a0 + math.pi / 2) * r * 0.4, gy(Z) + 0.16, Z + math.sin(a0 + math.pi / 2) * r * 0.4),
                (X + math.cos(a0 - math.pi / 2) * r * 0.4, gy(Z) + 0.16, Z + math.sin(a0 - math.pi / 2) * r * 0.4)]
        dep = P.depth(X, gy(Z), Z)
        P.quad(d, c, pts, fogc(SNOW, dep), w=2)


SETS = {
    "lift": (lift, lift_front, lift_top),
}
