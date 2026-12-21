"""Maple Court in the snow (ep017 'Who Built the Snowman?'): Nico's house, the street, the Millers' house across it and
Nico's bedroom upstairs. One 3D world, free camera.

World (metres): Y up, ground y = 0. Nico's house front wall is the plane z = 0 (house behind it, z < 0), x -7..7.
His bedroom is upstairs: x -2..2, z -4..0, floor y = 3.0, ceiling 5.5, window in the front wall x -0.65..0.65,
y 3.75..4.95. Front door downstairs x 2.6..3.6. Front yard z 0..7, sidewalk 7..8.4, street 8.4..15.6, sidewalk
15.6..17, the Millers' yard 17..25, their house front wall at z = 25 (facing -z). Street lamps at (-6.5, 8.0) and (18, 16.2).

Set `snow`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  sman = {"x", "z", "y" (floor), "yaw" (0 = facing -z), "hyaw", "hpitch" (tilt back), "hroll", "breath" 0..1, "puff" 0..1,
          "shudder" 0..1, "chunk": {"a", "b", "k"}, "wet" 0..1, "droop" 0..1, "headoff" 0..1 (the snow on its head
          splits and falls), "slump" 0..1 (the body snow sinks into a pile), "rise" (the thing inside stands up, metres),
          "grin" 0..1 (mouth opens), "blink" 0..1, "eyes" 0 = coal, 1 = wet real eyes, "wave" 0..1 (its long hand waves),
          "look" (pupil shift)}
  trail 0..1      the smooth groove from the Millers' yard to the window (2 = it goes on to the front door)
  spot_a 0..1     the round dent where it stood in the Millers' yard;  spot_b under the window
  door 0..1       Nico's front door;   room 0..1 bedroom lamp;  bdoor 0..1 the bedroom door;  slush 0..1 the wet trail
                  on the carpet from the bedroom door to the corner;  puddle 0..1 under it in the corner
  fog 0..1        his breath fogging the window glass (camera inside);   snowfall 0..1
  frost 0..1      ice grows over the lens (top layer);   grab 0..1 grey hands grip the camera (top layer)
  phone_flash     p of a phone flash in the window (seen from outside)
Actors with wx / wz stand in the same world (in the bedroom wy = 3.0).
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look

SNOW = (232, 238, 248)
SNOW_D = (196, 208, 228)
ROAD = (92, 98, 112)
SIDING = (148, 162, 184)
SIDING_M = (170, 150, 132)
TRIM = (230, 232, 236)
ROOF = (70, 72, 84)
CARPET = (98, 112, 140)
RWALL = (196, 186, 168)
SKINF = (172, 188, 204)
COAL = (22, 22, 28)
CARROT = (236, 120, 38)
SCARF = (178, 36, 44)

FLOOR_Y, CEIL_Y = 3.0, 5.5
RX0, RX1, RZ0, RZ1 = -2.0, 2.0, -4.0, 0.0
WIN = (-0.65, 0.65, 3.75, 4.95)   # x0, x1, y0, y1 on the front wall
BDOOR = (-3.6, -2.8, 3.0, 5.1)    # bedroom door on the left wall x = -2: z0, z1, y0, y1
FDOOR = (2.6, 3.6, 0.0, 2.2)      # front door x0, x1, y0, y1
MZ = 25.0


def scam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", 12.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 21.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def inside(x, y, z):
    return RX0 - .02 <= x <= RX1 + .02 and RZ0 - .02 <= z <= RZ1 + .05 and FLOOR_Y - .3 <= y <= CEIL_Y + .1


def out_light(kw):
    L = [(-6.5, 4.8, 8.0, .9 * kw.get("lamp", 1.0), (1.05, .78, .45), 5.0), (18, 4.8, 16.2, .7, (1.05, .78, .45), 5.0),
         (3.9, 2.4, .5, .45 * kw.get("porch", 1.0), (1.05, .85, .6), 1.6),
         (0, 4.3, .6, .55 * kw.get("room", 1.0), (1.05, .88, .62), 1.7)]
    fl = kw.get("flash")
    if fl:  # Nico's flashlight: a point in front of him
        L.append((fl[0], fl[1], fl[2], fl[3] if len(fl) > 3 else .9, (1.0, .97, .88), fl[4] if len(fl) > 4 else 1.1))
    return Lamps((.40, .47, .66), L)


def room_light(kw):
    k = kw.get("room", 1.0)
    L = [(-1.6, 4.35, -1.15, .55 * k, (1.1, .9, .62), 2.6), (0, 4.4, .4, .3, (.6, .72, 1.0), 1.8),
         (-2.6, 4.2, -3.2, .25 * kw.get("hall", 0.0), (1.0, .9, .7), 1.2)]
    return Lamps((.30 + .18 * k, .30 + .16 * k, .38 + .1 * k), L)


def actor_light(kw):
    Lo, Lr = out_light(kw), room_light(kw)
    return lambda x, y, z: (Lr if inside(x, y, z) else Lo).mul(x, y, z)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


# ------------------------------------------------------------------ sky + ground
def _sky(P, d, c, t, kw):
    top, hor = (14, 18, 34), (66, 60, 74)
    rect(d, c, -900, -1500, W + 900, H + 1500, fill=(40, 42, 58), w=0)
    if abs(P.f[1]) > .9:
        return
    f = (P.f[0], 0, P.f[2])
    hy = P.p(P.pos[0] + f[0] * 900, P.pos[1], P.pos[2] + f[2] * 900)[1]
    rect(d, c, -900, -1500, W + 900, hy - 700, fill=top, w=0)
    n = 30
    for i in range(n):
        k = i / (n - 1)
        rect(d, c, -900, hy - 701 + i * 700 / n, W + 900, hy + 3, fill=mix(top, hor, k ** 1.6), w=0)


def _ground(P, d, c, L, kw):
    def pat(u, v):
        if 8.4 < v < 15.6:
            lane = abs((v - 12.0))
            tire = any(abs(v - q) < .22 for q in (9.6, 11.0, 13.0, 14.4))
            return shade(ROAD, .88) if tire else mix(ROAD, SNOW_D, .55 if lane > .3 else .45)
        if 7.0 < v < 8.4 or 15.6 < v < 17.0:
            return shade(SNOW, .95)
        return SNOW
    # far ground first, coarser
    _grid(P, d, c, L, SNOW, "y", 0, -40, 40, -10, 50, 40, 60, pat=pat)
    for zz in (8.4, 15.6):  # curbs
        _q(P, d, c, L, [(-40, .0, zz - .06), (40, .0, zz - .06), (40, .12, zz - .06), (-40, .12, zz - .06)], SNOW_D, w=1.2)


def _decal(P, d, c, L, pts, col, w=0, outline=OUT):
    pts = [(x, .006, z) for x, z in pts]
    if all(P.depth(*q) < .1 for q in pts):
        return
    m = [sum(q[i] for q in pts) / len(pts) for i in range(3)]
    P.quad(d, c, pts, L.tone(col, *m), w=w, outline=outline)


def _trail(P, d, c, L, kw):
    k = kw.get("trail", 0.0)
    if k <= 0:
        return
    # the groove: from the Millers' yard (0, 21) across the street to under the window (0, 1.1), then (2) to the door
    pts = [(0.0, 21.0), (.25, 17.5), (.5, 14.0), (.3, 10.0), (-.15, 6.5), (0.0, 3.5), (0.0, 1.1)]
    if k > 1.0:
        pts += [(1.2, 1.0), (2.4, .9), (3.1, .55), (3.1, .02)]
    for (x0, z0), (x1, z1) in zip(pts, pts[1:]):
        n = max(1, int(math.hypot(x1 - x0, z1 - z0) / .5))
        for i in range(n):
            a, b = i / n, (i + 1) / n
            xa, za = x0 + (x1 - x0) * a, z0 + (z1 - z0) * a
            xb, zb = x0 + (x1 - x0) * b, z0 + (z1 - z0) * b
            dx, dz = xb - xa, zb - za
            ln = math.hypot(dx, dz) or 1
            nx, nz = -dz / ln, dx / ln
            for wd, col in ((.36, shade(SNOW_D, .86)), (.24, shade(SNOW_D, .74))):
                _decal(P, d, c, L, [(xa + nx * wd, za + nz * wd), (xb + nx * wd, zb + nz * wd), (xb - nx * wd, zb - nz * wd), (xa - nx * wd, za - nz * wd)], col, w=0)


def _spot(P, d, c, L, x, z, k):
    if k <= 0:
        return
    ring = [(x + math.cos(a) * .7, z + math.sin(a) * .64) for a in [i * math.pi / 12 for i in range(24)]]
    _decal(P, d, c, L, ring, shade(SNOW, 1.04), w=0)
    ring = [(x + math.cos(a) * .56, z + math.sin(a) * .5) for a in [i * math.pi / 12 for i in range(24)]]
    _decal(P, d, c, L, ring, shade(SNOW_D, .62), w=1.4, outline=shade(SNOW_D, .5))
    ring = [(x + math.cos(a) * .38, z - .05 + math.sin(a) * .32) for a in [i * math.pi / 12 for i in range(24)]]
    _decal(P, d, c, L, ring, shade(SNOW_D, .74), w=0)


NPATH = [(3.1, .25), (3.05, .7), (2.4, .9), (1.7, 1.1), (1.15, 1.25)]


def _nprints(P, d, c, L, u):
    """Nico's own sneaker prints from the front door to the snowman (u = how far they go, 0..1)."""
    if u <= 0:
        return
    tot = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(NPATH, NPATH[1:]))
    n = int(tot / .32)
    for i in range(n + 1):
        s_ = i / n
        if s_ > u:
            break
        dist = s_ * tot
        for a, b in zip(NPATH, NPATH[1:]):
            ln = math.hypot(b[0] - a[0], b[1] - a[1])
            if dist <= ln:
                k = dist / ln
                x, z = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
                dx, dz = (b[0] - a[0]) / ln, (b[1] - a[1]) / ln
                break
            dist -= ln
        side = .11 if i % 2 else -.11
        x, z = x - dz * side, z + dx * side
        pts = [(x + dx * .14 - dz * .05, z + dz * .14 + dx * .05), (x + dx * .14 + dz * .05, z + dz * .14 - dx * .05),
               (x - dx * .14 + dz * .05, z - dz * .14 - dx * .05), (x - dx * .14 - dz * .05, z - dz * .14 + dx * .05)]
        _decal(P, d, c, L, pts, shade(SNOW_D, .82), w=0)


def _lump(P, d, c, L, x, z):
    """The chunk of snow that fell off it, lying where it landed."""
    if P.depth(x, .05, z) < .2:
        return
    sx, sy = P.p(x, .05, z)
    R = P.F * .15 / P.depth(x, .05, z)
    lit = shade(L.tone(SNOW, x, .1, z), 1.1)
    pts = [(sx + math.cos(q) * R * (1 + .2 * math.sin(i * 2.9)), sy + math.sin(q) * R * .5) for i, q in enumerate([j / 11 * 2 * math.pi for j in range(11)])]
    poly(d, c, pts, shade(mix(lit, (110, 130, 170), .35), .82), w=1.6)
    poly(d, c, [(sx + (x_ - sx) * .75 - R * .06, sy + (y_ - sy) * .6 - R * .1) for x_, y_ in pts], lit, w=0)


def _prints(P, d, c, L):
    """Someone walked a dog along the far sidewalk days ago: soft old prints that never turn towards the yard."""
    for i in range(34):
        x = -14 + i * .78
        z = 16.1 + (.14 if i % 2 else -.14)
        _decal(P, d, c, L, [(x - .14, z - .07), (x + .14, z - .07), (x + .14, z + .07), (x - .14, z + .07)], shade(SNOW_D, .74), w=0)


# ------------------------------------------------------------------ houses
def _window(P, d, c, L, x0, x1, y0, y1, z, col, nz=1, frame=TRIM, snow=True):
    _q(P, d, c, L, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], col, w=1.6)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    P.seg(d, c, (xm, y0, z + nz * .01), (xm, y1, z + nz * .01), w=2.2, fill=L.tone(frame, xm, ym, z))
    P.seg(d, c, (x0, ym, z + nz * .01), (x1, ym, z + nz * .01), w=2.2, fill=L.tone(frame, xm, ym, z))
    for a, b, g, h in ((x0 - .08, x1 + .08, y0 - .1, y0), (x0 - .08, x1 + .08, y1, y1 + .08), (x0 - .08, x0, y0, y1), (x1, x1 + .08, y0, y1)):
        _q(P, d, c, L, [(a, g, z + nz * .02), (b, g, z + nz * .02), (b, h, z + nz * .02), (a, h, z + nz * .02)], frame, w=1.2)
    if snow:  # snow on the sill
        _box(P, d, c, L, x0 - .1, y0 - .02, z + (0 if nz > 0 else -.14), x1 + .1, y0 + .05, z + (.14 if nz > 0 else 0), SNOW, w=1.2)


def _house_box(P, d, c, L, x0, x1, z0, z1, h, ridge, col, front_z, nz, roof_only=False):
    """Walls other than the front, and the roof, culled toward the camera."""
    cx, cz = P.pos[0], P.pos[2]
    if roof_only:
        pass
    elif cx < x0:
        _q(P, d, c, L, [(x0, 0, z0), (x0, 0, z1), (x0, h, z1), (x0, h, z0)], shade(col, .84), w=2)
        _q(P, d, c, L, [(x0, h, z0), (x0, h, z1), (x0, ridge, (z0 + z1) / 2)], shade(col, .84), w=2)
    if cx > x1 and not roof_only:
        _q(P, d, c, L, [(x1, 0, z0), (x1, 0, z1), (x1, h, z1), (x1, h, z0)], shade(col, .84), w=2)
        _q(P, d, c, L, [(x1, h, z0), (x1, h, z1), (x1, ridge, (z0 + z1) / 2)], shade(col, .84), w=2)
    if P.pos[1] > h and not roof_only:
        return
    zm = (z0 + z1) / 2
    # roof: two slopes, snow on top; the one facing the camera last
    far_first = sorted([(z0, -1), (z1, 1)], key=lambda q: -abs(q[0] - cz))
    for zz, sg in far_first:
        e = .35 * sg
        pts = [(x0 - .35, h - .05, zz + e), (x1 + .35, h - .05, zz + e), (x1 + .35, ridge, zm), (x0 - .35, ridge, zm)]
        _q(P, d, c, L, pts, SNOW, w=2)
        _q(P, d, c, L, [(x0 - .35, h - .05, zz + e), (x1 + .35, h - .05, zz + e), (x1 + .35, h + .12, zz + e * .7), (x0 - .35, h + .12, zz + e * .7)], ROOF, w=1.4)


def _nico_house_front(P, d, c, t, L, kw):
    z = 0.0
    holes = [(WIN[0], WIN[1], WIN[2], WIN[3]), (FDOOR[0], FDOOR[1], FDOOR[2], FDOOR[3])]

    def sid(u, v):
        return SIDING if int(v / .25) % 2 else shade(SIDING, .95)
    _grid(P, d, c, L, SIDING, "z", z, -7, 7, 0, 5.8, 28, 23, holes=holes, pat=sid)
    for a, b in (((-7, 5.8, z), (7, 5.8, z)), ((-7, 0, z), (-7, 5.8, z)), ((7, 0, z), (7, 5.8, z)), ((-7, 3.0, z), (7, 3.0, z))):
        P.seg(d, c, a, b, w=2, fill=(40, 44, 56))
    # the bedroom window frame (the opening is a hole: the room shows through)
    x0, x1, y0, y1 = WIN
    for a, b, g, h in ((x0 - .1, x1 + .1, y0 - .14, y0), (x0 - .1, x1 + .1, y1, y1 + .1), (x0 - .1, x0, y0, y1), (x1, x1 + .1, y0, y1)):
        _q(P, d, c, L, [(a, g, .02), (b, g, .02), (b, h, .02), (a, h, .02)], TRIM, w=1.4)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    _box(P, d, c, L, x0 - .14, y0 - .18, 0, x1 + .14, y0 - .1, .16, TRIM, w=1.2)
    _box(P, d, c, L, x0 - .12, y0 - .1, 0, x1 + .12, y0 - .04, .14, SNOW, w=1.0)
    # glass sheen + reflections (seen from outside)
    if P.pos[2] > 0:
        glow(d, c, [P.p(x0, y1, .005), P.p(x0 + .5, y1, .005), P.p(x0 + .1, y0, .005), P.p(x0, y0, .005)], col=(255, 240, 210), alpha=.08, blur=2)
    # other windows downstairs and upstairs (dark)
    for (a, b, g, h) in ((-5.2, -3.4, 1.0, 2.2), (-1.6, .4, 1.0, 2.2), (-5.2, -3.6, 3.75, 4.95), (3.4, 5.0, 3.75, 4.95), (4.6, 6.0, 1.0, 2.2)):
        _window(P, d, c, L, a, b, g, h, 0, (40, 46, 62))
    # front door frame, step, porch light
    a, b, g, h = FDOOR
    for p0, p1, q0, q1 in ((a - .12, a, 0, h + .12), (b, b + .12, 0, h + .12), (a, b, h, h + .12)):
        _q(P, d, c, L, [(p0, q0, .02), (p1, q0, .02), (p1, q1, .02), (p0, q1, .02)], TRIM, w=1.4)
    _box(P, d, c, L, a - .4, 0, 0, b + .4, .16, .7, SNOW, w=1.4)
    _box(P, d, c, L, 3.86, 2.3, 0, 3.98, 2.5, .1, (60, 60, 66), w=1.2)
    glow(d, c, circle=(*P.p(3.92, 2.4, .12), P.F * .18 / max(.5, P.depth(3.92, 2.4, .12))), col=(255, 210, 140), alpha=.35 * kw.get("porch", 1.0), blur=P.F * .08 / max(.5, P.depth(3.92, 2.4, .12)))


def _front_hall(P, d, c, L, kw):
    """The dark hall behind the front door (seen when it is open)."""
    a, b, g, h = FDOOR
    _q(P, d, c, None, [(a - .6, 0, -2.5), (b + .6, 0, -2.5), (b + .6, h + .3, -2.5), (a - .6, h + .3, -2.5)], (60, 46, 40), w=0)
    _q(P, d, c, None, [(a - .6, 0, 0), (b + .6, 0, 0), (b + .6, 0, -2.5), (a - .6, 0, -2.5)], (44, 34, 32), w=0)
    for xx in (a - .6, b + .6):
        _q(P, d, c, None, [(xx, 0, 0), (xx, 0, -2.5), (xx, h + .3, -2.5), (xx, h + .3, 0)], (36, 28, 28), w=0)


def _front_door(P, d, c, L, kw):
    a, b, g, h = FDOOR
    op = kw.get("door", 0.0)
    ang = math.radians(100 * op)

    def D(x, y):  # hinge at x = a, swings into the house
        u = x - a
        return (a + u * math.cos(ang), y, -u * math.sin(ang))
    _q(P, d, c, L, [D(a, 0), D(b, 0), D(b, h), D(a, h)], (120, 40, 44), w=1.8)
    for yy in (.5, 1.4):
        _q(P, d, c, L, [D(a + .14, yy), D(b - .14, yy), D(b - .14, yy + .62), D(a + .14, yy + .62)], (104, 34, 38), w=1.2)
    if kw.get("slotk"):  # the brass mail slot (ep020)
        _q(P, d, c, L, [D(a + .28, 1.13), D(b - .28, 1.13), D(b - .28, 1.27), D(a + .28, 1.27)], (206, 170, 90), w=1.4)
        _q(P, d, c, L, [D(a + .33, 1.17), D(b - .33, 1.17), D(b - .33, 1.23), D(a + .33, 1.23)], (90, 70, 40), w=1)
    q = D(b - .12, 1.05)
    if P.depth(*q) > .2:
        circ(d, c, *P.p(q[0], q[1], q[2] + .02), P.F * .03 / P.depth(*q), fill=(200, 176, 90), w=1.2)


def _millers(P, d, c, t, L, kw):
    z = MZ
    _house_box(P, d, c, L, -7.5, 7.5, z, z + 9, 5.8, 8.2, SIDING_M, z, -1)
    holes = []

    def sid(u, v):
        return SIDING_M if int(v / .25) % 2 else shade(SIDING_M, .95)
    _grid(P, d, c, L, SIDING_M, "z", z, -7.5, 7.5, 0, 5.8, 20, 16, pat=sid)
    for (a, b, g, h) in ((-5.6, -3.6, 1.0, 2.2), (3.4, 5.4, 1.0, 2.2), (-5.4, -3.8, 3.75, 4.95), (-.8, .8, 3.75, 4.95), (3.6, 5.2, 3.75, 4.95)):
        _window(P, d, c, L, a, b, g, h, z, (30, 34, 46), nz=-1)
    # front door with a wreath, porch roof
    _q(P, d, c, L, [(-.5, 0, z - .01), (.5, 0, z - .01), (.5, 2.2, z - .01), (-.5, 2.2, z - .01)], (54, 70, 64), w=1.8)
    wx, wy = P.p(0, 1.55, z - .03)
    dep = P.depth(0, 1.55, z)
    if dep > .5:
        r = P.F * .22 / dep
        circ(d, c, wx, wy, r, fill=L.tone((40, 86, 52), 0, 1.5, z), w=1.6)
        circ(d, c, wx, wy, r * .5, fill=L.tone((54, 70, 64), 0, 1.5, z), w=1.4)
        circ(d, c, wx, wy + r * .8, r * .22, fill=L.tone((180, 40, 44), 0, 1.5, z), w=1.2)
    _box(P, d, c, L, -1.4, 0, z - 1.0, 1.4, .18, z, SNOW, w=1.4)
    _box(P, d, c, L, -1.5, 2.5, z - 1.1, 1.5, 2.7, z, SNOW, w=1.4)
    for xx in (-1.3, 1.3):
        _box(P, d, c, L, xx - .06, .18, z - 1.0, xx + .06, 2.5, z - .88, TRIM, w=1.2)
    if P.pos[1] > 5.8:
        _house_box(P, d, c, L, -7.5, 7.5, z, z + 9, 5.8, 8.2, SIDING_M, z, -1, roof_only=True)


def _nico_house(P, d, c, t, L, kw, inside_cast):
    _house_box(P, d, c, L, -7, 7, -9, 0, 5.8, 8.2, SIDING, 0, 1)
    if P.pos[2] > 0:
        _room(P, d, c, t, kw, inside_cast, from_out=True)
        _front_hall(P, d, c, L, kw)
        for fn in inside_cast:
            if fn[2] < 0 and not inside(fn[0], fn[1] + .5, fn[2]):
                fn[3]()
        _front_door(P, d, c, L, kw)
    _nico_house_front(P, d, c, t, L, kw)
    if P.pos[1] > 5.8:
        _house_box(P, d, c, L, -7, 7, -9, 0, 5.8, 8.2, SIDING, 0, 1, roof_only=True)


# ------------------------------------------------------------------ props in the street
def _lamp_post(P, d, c, L, x, z, kw):
    _box(P, d, c, L, x - .07, 0, z - .07, x + .07, 4.6, z + .07, (40, 42, 50), w=1.4)
    P.seg(d, c, (x, 4.6, z), (x + .6, 4.8, z), w=max(1.5, P.F * .05 / max(1, P.depth(x, 4.6, z))), fill=(40, 42, 50))
    q = (x + .6, 4.72, z)
    dep = P.depth(*q)
    if dep > .5:
        sx, sy = P.p(*q)
        r = P.F * .16 / dep
        glow(d, c, circle=(sx, sy, r * 6), col=(255, 190, 110), alpha=.18, blur=r * 3)
        ell(d, c, sx, sy, r, r * .45, fill=(255, 226, 170), w=1.2)
        # the cone of light falling through the snow
        g = [P.p(x + .45, 4.7, z), P.p(x + .75, 4.7, z), P.p(x + 2.4, 0, z), P.p(x - 1.2, 0, z)]
        if all(P.depth(x + a, yy, z) > .3 for a, yy in ((.45, 4.7), (2.4, 0), (-1.2, 0))):
            glow(d, c, g, col=(255, 200, 130), alpha=.07, blur=r * 2)


def _pine(P, d, c, L, x, z, h, seed):
    dep = P.depth(x, h * .5, z)
    if dep < .3:
        return
    _box(P, d, c, L, x - .1, 0, z - .1, x + .1, h * .25, z + .1, (70, 52, 40), w=1.2)
    for i in range(4):
        y0 = h * (.2 + i * .19)
        r = h * (.34 - i * .07)
        base = [P.p(x + math.cos(a) * r, y0, z + math.sin(a) * r) for a in (math.pi, 0)]
        tip = P.p(x, y0 + h * .32, z)
        poly(d, c, [base[0], tip, base[1]], L.tone((30, 62, 50), x, y0, z), w=1.6)
        poly(d, c, [(tip[0], tip[1]), (tip[0] + (base[1][0] - tip[0]) * .45, tip[1] + (base[1][1] - tip[1]) * .45 - 2),
                    (tip[0] + (base[0][0] - tip[0]) * .45, tip[1] + (base[0][1] - tip[1]) * .45 - 2)], L.tone(SNOW, x, y0 + h * .2, z), w=1.2)


def _mailbox(P, d, c, L, x, z):
    _box(P, d, c, L, x - .04, 0, z - .04, x + .04, 1.0, z + .04, (60, 54, 50), w=1.2)
    _box(P, d, c, L, x - .14, 1.0, z - .26, x + .14, 1.22, z + .26, (36, 40, 52), w=1.4)
    _box(P, d, c, L, x - .15, 1.22, z - .27, x + .15, 1.28, z + .27, SNOW, w=1.2)


def _flakes(P, d, c, L, t, kw):
    k = kw.get("snowfall", 1.0)
    if k <= 0:
        return
    cx, cy, cz = P.pos
    n = int(420 * k)
    span = 14.0
    for i in range(n):
        h1, h2, h3, h4 = _h(i, 1), _h(i, 2), _h(i, 3), _h(i, 4)
        # a cell grid around the camera so flakes never wrap in view: each flake lives in its own 14 m cube
        X = cx + ((h1 * span - (cx % span)) % span) - span / 2
        Z = cz + ((h2 * span - (cz % span)) % span) - span / 2
        fall = (h3 * 9.0 - t * (.55 + .35 * h4)) % 9.0
        Y = fall - .3
        X += math.sin(t * .7 + i) * .25
        if Y < 0:
            continue
        dep = P.depth(X, Y, Z)
        if dep < 1.0 or dep > 26:
            continue
        sx, sy = P.p(X, Y, Z)
        if not (-20 < sx < W + 20 and -20 < sy < H + 20):
            continue
        r = min(4.5, max(.6, P.F * .022 / dep))
        a = min(1.0, (Y / .8)) * min(1.0, (9 - fall) / 1.2) * min(1.0, (26 - dep) / 6)
        circ(d, c, sx, sy, r, fill=mix(L.tone((120, 130, 160), X, Y, Z), (245, 248, 255), .55 + .4 * a), w=0)


# ------------------------------------------------------------------ the bedroom
def _room(P, d, c, t, kw, cast, from_out=False):
    L = room_light(kw)
    x0, x1, y0, y1 = WIN
    bz0, bz1, by0, by1 = BDOOR
    # the dark hall behind the bedroom door (drawn first: only the doorway shows it)
    hk = kw.get("hall", 0.0)
    if P.pos[0] > RX0:
        hx0, hz0, hz1, hy1 = RX0 - 1.6, -7.0, 0.5, CEIL_Y
        _q(P, d, c, None, [(hx0, by0, hz0), (hx0, by0, hz1), (hx0, hy1, hz1), (hx0, hy1, hz0)], mix((30, 28, 34), (90, 76, 60), hk), w=0)
        for zz, col in ((hz0, (22, 20, 26)), (hz1, (26, 24, 30))):
            _q(P, d, c, None, [(hx0, by0, zz), (RX0, by0, zz), (RX0, hy1, zz), (hx0, hy1, zz)], mix(col, (80, 70, 58), hk), w=0)
        _q(P, d, c, None, [(RX0, by0, hz0), (hx0, by0, hz0), (hx0, by0, hz1), (RX0, by0, hz1)], mix((36, 34, 42), (80, 72, 62), hk), w=0)
        _q(P, d, c, None, [(RX0, hy1, hz0), (hx0, hy1, hz0), (hx0, hy1, hz1), (RX0, hy1, hz1)], mix((20, 18, 22), (80, 72, 62), hk), w=0)
        if kw.get("slush", 0) > 0:  # the wet marks go on out into the dark hall
            for i in range(4):
                xx, zz = RX0 - .25 - i * .38, bz0 + .3 + (i % 2) * .12
                g = [(xx + math.cos(a) * .16, by0 + .004, zz + math.sin(a) * .11) for a in [q * math.pi / 8 for q in range(16)]]
                if all(P.depth(*q) > .1 for q in g):
                    P.quad(d, c, g, (22, 24, 34), w=0)
    _grid(P, d, c, L, CARPET, "y", FLOOR_Y, RX0, RX1, RZ0, RZ1, 16, 16)
    _grid(P, d, c, L, (226, 222, 210), "y", CEIL_Y, RX0, RX1, RZ0, RZ1, 16, 16)

    def wl(u, v):
        return RWALL if v > FLOOR_Y + .12 else (236, 232, 220)
    _grid(P, d, c, L, RWALL, "z", RZ0, RX0, RX1, FLOOR_Y, CEIL_Y, 16, 12, pat=wl)
    _grid(P, d, c, L, RWALL, "x", RX1, RZ0, RZ1, FLOOR_Y, CEIL_Y, 16, 12, pat=wl)
    _grid(P, d, c, L, RWALL, "x", RX0, RZ0, RZ1, FLOOR_Y, CEIL_Y, 16, 12, holes=[(bz0, bz1, by0, by1)], pat=wl)
    if not from_out:
        _grid(P, d, c, L, RWALL, "z", RZ1, RX0, RX1, FLOOR_Y, CEIL_Y, 16, 12, holes=[(x0, x1, y0, y1)], pat=wl)
    for a, b in (((RX0, FLOOR_Y, RZ0), (RX1, FLOOR_Y, RZ0)), ((RX0, FLOOR_Y, RZ0), (RX0, FLOOR_Y, RZ1)), ((RX1, FLOOR_Y, RZ0), (RX1, FLOOR_Y, RZ1)),
                 ((RX0, CEIL_Y, RZ0), (RX1, CEIL_Y, RZ0)), ((RX0, FLOOR_Y, RZ0), (RX0, CEIL_Y, RZ0)), ((RX1, FLOOR_Y, RZ0), (RX1, CEIL_Y, RZ0)),
                 ((RX0, CEIL_Y, RZ0), (RX0, CEIL_Y, RZ1)), ((RX1, CEIL_Y, RZ0), (RX1, CEIL_Y, RZ1))):
        P.seg(d, c, a, b, w=1.6, fill=(70, 62, 56))
    items = []
    items.append((P.depth(RX0 + .02, 4.0, (bz0 + bz1) / 2), lambda: _bdoor(P, d, c, L, kw)))
    items.append((P.depth(1.5, 3.4, -1.2), lambda: _bed(P, d, c, L, kw)))
    items.append((P.depth(-1.7, 3.6, -1.1), lambda: _desk(P, d, c, t, L, kw)))
    if not from_out:
        items.append((P.depth(0, 4.3, -.05) + 9, lambda: _win_inside(P, d, c, t, L, kw)))
    # posters on the back wall
    for (a, b, g, h, col) in (() if kw.get("pegs") else ((-1.2, -.4, 3.9, 5.0, (40, 60, 110)), (.1, .7, 4.0, 4.8, (150, 60, 40)))):
        _q(P, d, c, L, [(a, g, RZ0 + .01), (b, g, RZ0 + .01), (b, h, RZ0 + .01), (a, h, RZ0 + .01)], col, w=1.4)
        _q(P, d, c, L, [(a + .1, g + .15, RZ0 + .015), (b - .1, g + .15, RZ0 + .015), (b - .1, g + .4, RZ0 + .015), (a + .1, g + .4, RZ0 + .015)], shade(col, 1.5), w=0)
    if kw.get("pegs"):  # a wooden peg rail on the back wall (his jacket and backpack hang from it)
        _box(P, d, c, L, -1.1, FLOOR_Y + 1.62, RZ0, 1.7, FLOOR_Y + 1.76, RZ0 + .03, (150, 112, 74), w=1.4)
        for xx in (-.75, -.4, -.05, .6, 1.25):
            _box(P, d, c, L, xx - .025, FLOOR_Y + 1.66, RZ0 + .03, xx + .025, FLOOR_Y + 1.72, RZ0 + .12, (120, 88, 58), w=1.0)
    _slush(P, d, c, t, L, kw)
    for q in cast:
        if inside(q[0], q[1] + .5, q[2]):
            items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    sm = kw.get("sman")
    if sm and inside(sm.get("x", 0), sm.get("y", 0) + .5, sm.get("z", 0)):
        items.append((P.depth(sm["x"], sm.get("y", 0) + 1.0, sm["z"]), lambda: snowman(P, d, c, L, t, sm, kw)))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    return L


def _bdoor(P, d, c, L, kw):
    bz0, bz1, by0, by1 = BDOOR
    op = kw.get("bdoor", 0.7)
    a = math.radians(95 * op)

    def D(zz, y):  # hinge at bz0, the leaf opens into the room
        u = zz - bz0
        return (RX0 + u * math.sin(a), y, bz0 + u * math.cos(a))
    for p0, p1, q0, q1 in ((bz0 - .08, bz0, by0, by1 + .08), (bz1, bz1 + .08, by0, by1 + .08), (bz0, bz1, by1, by1 + .08)):
        _q(P, d, c, L, [(RX0 + .01, q0, p0), (RX0 + .01, q0, p1), (RX0 + .01, q1, p1), (RX0 + .01, q1, p0)], (236, 232, 220), w=1.2)
    _q(P, d, c, L, [D(bz0, by0), D(bz1, by0), D(bz1, by1), D(bz0, by1)], (214, 206, 190), w=1.6)
    q = D(bz1 - .08, 4.0)
    if P.depth(*q) > .2:
        circ(d, c, *P.p(*q), P.F * .025 / P.depth(*q), fill=(200, 176, 90), w=1.2)


def _bed(P, d, c, L, kw):
    _box(P, d, c, L, .9, FLOOR_Y, -2.4, RX1, FLOOR_Y + .42, -.3, (120, 90, 70), w=1.6)
    _box(P, d, c, L, .92, FLOOR_Y + .42, -2.38, RX1 - .02, FLOOR_Y + .56, -.32, (60, 90, 150), w=1.6)
    _box(P, d, c, L, 1.05, FLOOR_Y + .56, -.75, RX1 - .1, FLOOR_Y + .66, -.36, (236, 236, 240), w=1.4)
    _box(P, d, c, L, .9, FLOOR_Y, -.3, RX1, FLOOR_Y + 1.05, -.22, (110, 80, 62), w=1.6)


def _desk(P, d, c, t, L, kw):
    _box(P, d, c, L, RX0, FLOOR_Y + .72, -1.7, RX0 + .6, FLOOR_Y + .78, -.6, (150, 116, 84), w=1.6)
    for zz in (-1.66, -.68):
        _box(P, d, c, L, RX0 + .5, FLOOR_Y, zz - .03, RX0 + .56, FLOOR_Y + .72, zz + .03, (120, 92, 66), w=1.2)
    _box(P, d, c, L, RX0 + .08, FLOOR_Y + .78, -1.32, RX0 + .2, FLOOR_Y + .82, -1.0, (50, 50, 56), w=1.2)
    P.seg(d, c, (RX0 + .14, FLOOR_Y + .82, -1.16), (RX0 + .24, FLOOR_Y + 1.25, -1.16), w=max(1.2, P.F * .02 / max(.4, P.depth(-1.8, 3.9, -1.16))), fill=(50, 50, 56))
    k = kw.get("room", 1.0)
    q = (RX0 + .34, FLOOR_Y + 1.2, -1.16)
    if P.depth(*q) > .2:
        sx, sy = P.p(*q)
        r = P.F * .09 / P.depth(*q)
        poly(d, c, [(sx - r, sy + r * .6), (sx + r, sy + r * .6), (sx + r * .45, sy - r * .5), (sx - r * .45, sy - r * .5)], (220, 150, 60), w=1.4)
        if k > .05:
            glow(d, c, circle=(sx, sy + r * .8, r * 2.6), col=(255, 210, 140), alpha=.25 * k, blur=r)


def _win_inside(P, d, c, t, L, kw):
    """Window frame seen from inside: casing, cross bars, sill, curtains; the glass fogs with his breath."""
    x0, x1, y0, y1 = WIN
    z = -.02
    for a, b, g, h in ((x0 - .1, x1 + .1, y0 - .1, y0), (x0 - .1, x1 + .1, y1, y1 + .1), (x0 - .1, x0, y0, y1), (x1, x1 + .1, y0, y1)):
        _q(P, d, c, L, [(a, g, z), (b, g, z), (b, h, z), (a, h, z)], (240, 238, 230), w=1.4)
    _box(P, d, c, L, x0 - .16, y0 - .06, -.2, x1 + .16, y0, 0, (240, 238, 230), w=1.4)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    fog = kw.get("fog", 0.0)
    if fog > 0 and P.depth(xm, ym, 0) > .05:
        k = fog * (.75 + .25 * math.sin(t * 2.3))
        fx, fy = kw.get("fogx", 0.0), kw.get("fogy", 4.15)
        g = [P.p(fx + math.cos(a) * .2, fy + math.sin(a) * .13, -.004) for a in [i * math.pi / 10 for i in range(20)]]
        glow(d, c, g, col=(220, 226, 236), alpha=.35 * k, blur=P.F * .05 / max(.2, P.depth(fx, fy, 0)))
    # curtains, pulled to the sides
    for sx, xa, xb in ((-1, x0 - .5, x0 - .02), (1, x1 + .02, x1 + .5)):
        n = 6
        for i in range(n):
            a, b = xa + (xb - xa) * i / n, xa + (xb - xa) * (i + 1) / n
            zz = -.08 - .05 * (i % 2)
            _q(P, d, c, L, [(a, y0 - .5, zz), (b, y0 - .5, zz), (b, y1 + .22, zz), (a, y1 + .22, zz)], (80, 96, 140) if i % 2 else (90, 108, 152), w=1.2)


def _slush(P, d, c, t, L, kw):
    """The wet trail on the carpet from the bedroom door to the corner, and the puddle there."""
    k = kw.get("slush", 0.0)
    if k > 0:
        pts = [(-1.9, -3.2), (-1.5, -3.05), (-1.1, -2.95), (-.7, -2.95), (-.3, -3.02), (.1, -3.1), (.5, -3.2), (.9, -3.3), (1.25, -3.38)]
        for i, (x, z) in enumerate(pts):
            for j in range(2):
                xx, zz = x + (_h(i * 3 + j, 5) - .5) * .25, z + (_h(i * 3 + j, 6) - .5) * .22
                r = .17 + _h(i * 3 + j, 7) * .1
                g = [(xx + math.cos(a) * r, FLOOR_Y + .004, zz + math.sin(a) * r * .7) for a in [q * math.pi / 8 for q in range(16)]]
                if all(P.depth(*q) > .1 for q in g):
                    P.quad(d, c, g, L.tone(shade(CARPET, .55), xx, FLOOR_Y, zz), w=0)
                for m in range(2):
                    q = (xx + (_h(i * 7 + j + m, 9) - .5) * .2, FLOOR_Y + .025, zz + (_h(i * 7 + j + m, 10) - .5) * .12)
                    if P.depth(*q) > .15:
                        ell(d, c, *P.p(*q), max(1.0, P.F * .022 / P.depth(*q)), max(.8, P.F * .012 / P.depth(*q)), fill=L.tone((214, 226, 246), *q), w=0)
    pk = kw.get("puddle", 0.0)
    if pk > 0:
        sm = kw.get("sman") or {}
        x, z = sm.get("x", 1.42), sm.get("z", -3.42)
        r = .4 + .35 * pk
        g = [(x + math.cos(a) * r, FLOOR_Y + .005, z + math.sin(a) * r * .8) for a in [q * math.pi / 10 for q in range(20)]]
        if all(P.depth(*q) > .1 for q in g):
            P.quad(d, c, g, L.tone(shade(CARPET, .5), x, FLOOR_Y, z), w=0)
            glow(d, c, [P.p(x - .2, FLOOR_Y + .006, z + .1), P.p(x + .1, FLOOR_Y + .006, z + .1), P.p(x, FLOOR_Y + .006, z + .2)], col=(200, 210, 230), alpha=.25, blur=2)


# ------------------------------------------------------------------ the snowman (and what is inside it)
def _rot(v, yaw, pitch, roll=0.0):
    x, y, z = v
    if roll:
        x, y = x * math.cos(roll) - y * math.sin(roll), x * math.sin(roll) + y * math.cos(roll)
    y, z = y * math.cos(pitch) - z * math.sin(pitch), y * math.sin(pitch) + z * math.cos(pitch)
    x, z = x * math.cos(yaw) - z * math.sin(yaw), x * math.sin(yaw) + z * math.cos(yaw)
    return (x, y, z)


def _dir(a, b):
    return (math.sin(a) * math.cos(b), math.sin(b), -math.cos(a) * math.cos(b))


def _sphere(P, d, c, L, C, r, col, wet=0.0, squash=1.0):
    dep = P.depth(*C)
    if dep < .08:
        return None
    sx, sy = P.p(*C)
    R = P.F * r / dep
    lit = shade(L.tone(col, C[0], C[1] + r * .6, C[2]), 1.12)
    dark = shade(mix(lit, (110, 130, 170), .35), .8)
    ell(d, c, sx, sy, R, R * squash, fill=dark, w=0)
    ell(d, c, sx - R * .08, sy - R * .12 * squash, R * .86, R * .84 * squash, fill=lit, w=0)
    glow(d, c, circle=(sx - R * .25, sy - R * .3 * squash, R * .35), col=(255, 255, 255), alpha=.25 + .35 * wet, blur=R * .2)
    ell(d, c, sx, sy, R, R * squash, fill=None, w=max(1.8, min(4.0, R * .03)))
    return sx, sy, R


def _feature(P, d, c, C, r, a, b, yaw, pitch, roll, size, col=COAL, gloss=0.0, lid=0.0, lid_col=None):
    n = _rot(_dir(a, b), yaw, pitch, roll)
    Q = (C[0] + n[0] * r, C[1] + n[1] * r, C[2] + n[2] * r)
    v = (P.pos[0] - Q[0], P.pos[1] - Q[1], P.pos[2] - Q[2])
    vl = math.sqrt(sum(q * q for q in v)) or 1
    cos = (n[0] * v[0] + n[1] * v[1] + n[2] * v[2]) / vl
    if cos < .08 or P.depth(*Q) < .08:
        return None
    sx, sy = P.p(*Q)
    cx, cy = P.p(*C)
    R = P.F * size / P.depth(*Q)
    ux, uy = sx - cx, sy - cy
    ul = math.hypot(ux, uy) or 1
    ux, uy = ux / ul, uy / ul
    q = max(.2, cos)
    pts = []
    for i in range(9):
        t_ = i / 9 * 2 * math.pi
        rr = R * (1 + .16 * math.sin(i * 2.7 + a * 9))
        lx, ly = math.cos(t_) * rr * q, math.sin(t_) * rr
        pts.append((sx + lx * ux - ly * uy, sy + lx * uy + ly * ux))
    poly(d, c, pts, col, w=max(1.0, min(2.5, R * .12)))
    if gloss > 0:
        circ(d, c, sx - R * .32, sy - R * .34, R * .2 * gloss, fill=(236, 240, 250), w=0)
    if lid > 0:  # an eyelid of grey skin slides down over it
        top = [(sx + math.cos(t_) * R * 1.12, sy + math.sin(t_) * R * 1.12) for t_ in [math.pi + i * math.pi / 8 for i in range(9)]]
        yl = sy - R * 1.12 + 2.24 * R * lid
        lidp = [(x, min(y, yl)) for x, y in top] + [(sx + R * 1.12, min(sy, yl)), (sx - R * 1.12, min(sy, yl))]
        poly(d, c, [(sx - R * 1.12, sy)] + [(x, y) for x, y in top] + [(sx + R * 1.12, sy)] if lid >= .5 else lidp, lid_col or SKINF, w=1.2)
    return sx, sy, R


SK_L = (206, 218, 232)
SK_D = (140, 156, 180)
SK_V = (226, 238, 250)


def _skin_head(P, d, c, L, C, r, rise_k=1.0):
    dep = P.depth(*C)
    if dep < .08:
        return
    sx, sy = P.p(*C)
    R = P.F * r / dep
    lit = shade(L.tone(SK_L, C[0], C[1] + .2, C[2]), 1.3)
    dk = shade(L.tone(SK_D, *C), 1.3)
    ell(d, c, sx, sy, R, R * 1.03, fill=dk, w=0)
    ell(d, c, sx - R * .07, sy - R * .12, R * .84, R * .84, fill=lit, w=0)
    for i in range(9):  # frost veins under the skin
        a0 = _h(i, 11) * 6.28
        pts = [(sx + math.cos(a0 + k * .16 * (1 if i % 2 else -1)) * R * (.25 + .13 * k), sy + math.sin(a0 + k * .16) * R * (.25 + .13 * k)) for k in range(6)]
        line(d, c, pts, w=max(1.0, R * .018), fill=L.tone(SK_V, *C))
    ell(d, c, sx, sy, R, R * 1.03, fill=None, w=max(1.6, min(4.0, R * .03)))


def _limb(d, c, pts, w, col, ow=4):
    line(d, c, pts, w=w + ow, fill=OUT)
    line(d, c, pts, w=w, fill=col)


def _hand(d, c, x, y, ang, kk, col, k=1.0, spread=1.0, curl=0.0):
    """A long four-fingered grey hand at (x, y), pointing along ang (radians)."""
    circ(d, c, x, y, .055 * kk * k, fill=col, w=max(1.4, kk * .008 * k))
    for j in range(4):
        fa = ang + (j - 1.5) * .26 * spread
        ln = (.21 if j in (1, 2) else .17) * kk * k
        mid = (x + math.cos(fa) * ln * .55, y + math.sin(fa) * ln * .55)
        fb = fa + curl * (1.1 if j < 2 else -1.1) * .0 + curl
        tip = (mid[0] + math.cos(fb) * ln * .5, mid[1] + math.sin(fb) * ln * .5)
        _limb(d, c, [(x, y), mid, tip], .026 * kk * k, col, ow=max(3, int(kk * k * .008)))


def _thing_body(d, c, L, P, X, Y0, Z, t, S, kk, head_xy):
    """The thin grey thing that was inside the snow: a long neck, high bony shoulders, ribs, arms that hang past its
    knees. kk = px per metre at its depth. reach 0..1: its arms come at the camera and grip the edges of the picture."""
    hx, hy = head_xy
    lit = shade(L.tone(SK_L, X, Y0 + 1.2, Z), 1.3)
    dk = shade(L.tone(SK_D, X, Y0 + 1.2, Z), 1.3)
    vein = L.tone(SK_V, X, Y0 + 1.2, Z)
    hunch = .05
    sh_y = hy + .34 * kk
    hip_y = hy + 1.0 * kk
    foot_y = P.p(X, Y0, Z)[1]
    sw = math.sin(t * 1.3) * .01 * kk
    # legs: long, the knees bent a little forward
    for sx in (-1, 1):
        hip = (hx + sx * .09 * kk, hip_y)
        knee = (hx + sx * .15 * kk, (hip_y + foot_y) / 2 + .02 * kk)
        foot = (hx + sx * .11 * kk, foot_y)
        _limb(d, c, [hip, knee, foot], .085 * kk, dk)
    # torso: narrow, a sunken belly, ribs showing
    poly(d, c, [(hx - .24 * kk, sh_y - .02 * kk), (hx - .05 * kk, sh_y - .07 * kk), (hx + .05 * kk, sh_y - .07 * kk), (hx + .24 * kk, sh_y - .02 * kk),
                (hx + .16 * kk, sh_y + .3 * kk), (hx + .11 * kk, hip_y), (hx - .11 * kk, hip_y), (hx - .16 * kk, sh_y + .3 * kk)], lit, w=max(1.6, kk * .007))
    for i in range(5):
        yy = sh_y + (.08 + i * .07) * kk
        wd = (.15 - i * .01) * kk
        arc(d, c, hx, yy + .05 * kk, wd, 200, 340, w=max(1.0, kk * .006), fill=dk)
    line(d, c, [(hx, sh_y + .04 * kk), (hx, hip_y - .05 * kk)], w=max(1.0, kk * .005), fill=dk)
    for i in range(6):
        a0 = _h(i, 21) * 6.28
        px_, py_ = hx + (_h(i, 22) - .5) * .25 * kk, sh_y + (_h(i, 23)) * .55 * kk
        line(d, c, [(px_, py_), (px_ + math.cos(a0) * .06 * kk, py_ + math.sin(a0) * .06 * kk)], w=max(1.0, kk * .004), fill=vein)
    # neck
    _limb(d, c, [(hx, hy + .18 * kk), (hx, sh_y - .02 * kk)], .075 * kk, lit)
    # arms
    wave = S.get("wave", 0.0)
    reach = S.get("reach", 0.0)
    for sx in (-1, 1):
        sh = (hx + sx * .23 * kk, sh_y)
        if reach > 0:  # at the camera: the palms go past the edges of the picture, the long fingers curl back in over the lens
            tx_, ty_ = (-110 if sx < 0 else W + 110), 600 + sx * 50
            hd0 = (sh[0] + sx * .12 * kk, sh[1] + .86 * kk)
            hd = (hd0[0] + (tx_ - hd0[0]) * reach, hd0[1] + (ty_ - hd0[1]) * reach)
            el = ((sh[0] + hd[0]) / 2 + sx * .05 * kk, (sh[1] + hd[1]) / 2 + .12 * kk * (1 - reach))
            wd = .07 * kk + (90 - .07 * kk) * reach
            _limb(d, c, [sh, el, hd], wd, lit, ow=5)
            u = max(0.0, (reach - .55) / .45)
            if u > 0:
                circ(d, c, hd[0] - sx * 40 * u, hd[1] - 10, 150, fill=lit, w=5)
                for j in range(4):  # fingers wrapping over the edge of the frame, pointing inwards
                    fy = hd[1] - 110 + j * 70
                    base = (hd[0] - sx * 60 * u, fy)
                    L_ = (230 + 50 * (j in (1, 2))) * u
                    mid = (base[0] - sx * L_ * .6, fy + (j - 1.5) * 8)
                    tip = (base[0] - sx * L_, fy + (j - 1.5) * 18 + 22 * u)
                    _limb(d, c, [base, mid, tip], 46, lit, ow=6)
                    circ(d, c, tip[0], tip[1], 16, fill=shade(lit, .9), w=3)
                    line(d, c, [(mid[0] - sx * 10, mid[1] - 12), (mid[0] + sx * 10, mid[1] - 12)], w=3, fill=dk)
            else:
                _hand(d, c, hd[0], hd[1], math.atan2(hd[1] - el[1], hd[0] - el[0]), kk, lit, k=1 + 3 * reach, spread=.8)
            continue
        if sx > 0 and wave > 0:  # the slow wave (the way Nico waved from his window)
            ws = math.sin(t * 7.5) * wave
            el = (sh[0] + (.1 + .12 * wave) * kk, sh[1] + (.36 - .42 * wave) * kk)
            hd = (el[0] + (.03 + .14 * ws) * kk, el[1] - (.36 * wave - .02) * kk + (1 - wave) * .4 * kk)
            _limb(d, c, [sh, el, hd], .07 * kk, lit)
            _hand(d, c, hd[0], hd[1], -math.pi / 2 + ws * .35, kk, lit, spread=1.1)
            continue
        op = S.get("_open", 1.0)  # folded tight against its sides while the snow is still round it
        el = (sh[0] + sx * (.07 * op - .06 * (1 - op)) * kk, sh[1] + .4 * kk + sw)
        hd = (sh[0] + sx * (.11 * op - .1 * (1 - op)) * kk, sh[1] + (.86 * op + .55 * (1 - op)) * kk + sw)
        _limb(d, c, [sh, el, hd], .07 * kk, lit)
        _hand(d, c, hd[0], hd[1], math.pi / 2 + sx * .1, kk, lit, spread=.7)


def _pile(P, d, c, L, X, Y0, Z, k, wet):
    """The snow of its body, collapsed into wet lumps round its feet."""
    if k <= 0:
        return
    items = []
    for i in range(8):
        a = i / 8 * 2 * math.pi + .4
        r = .22 + .12 * _h(i, 31)
        cx, cz = X + math.cos(a) * r * (.5 + .5 * k), Z + math.sin(a) * r * .8 * (.5 + .5 * k)
        rr = (.15 + .08 * _h(i, 32)) * (.4 + .6 * k)
        items.append((P.depth(cx, Y0, cz), cx, cz, rr))
    for dep, cx, cz, rr in sorted(items, key=lambda v: -v[0]):
        _sphere(P, d, c, L, (cx, Y0 + rr * .45, cz), rr, SNOW, wet, squash=.6)


def _sticks_floor(P, d, c, L, X, Y0, Z, yaw, u):
    """The twig arms after they fell: lying on the floor on both sides."""
    for side in (-1, 1):
        a = yaw + side * math.pi / 2
        A = (X + math.sin(a) * .4, Y0 + .02, Z - math.cos(a) * .4)
        E = (A[0] + math.sin(a + side * .5) * .55, Y0 + .02, A[2] - math.cos(a + side * .5) * .55)
        if min(P.depth(*A), P.depth(*E)) < .1:
            continue
        wd = max(1.2, P.F * .022 / P.depth(*A))
        col = L.tone((84, 60, 42), *A)
        _limb(d, c, [P.p(*A), P.p(*E)], wd, col, ow=3)


def snowman(P, d, c, L, t, S, kw=None):
    X, Z, Y0 = S.get("x", 0.0), S.get("z", 21.0), S.get("y", 0.0)
    yaw = math.radians(S.get("yaw", 0.0))
    hyaw = yaw + math.radians(S.get("hyaw", 0.0))
    hp = math.radians(S.get("hpitch", 0.0))
    hr = math.radians(S.get("hroll", 0.0))
    br = S.get("breath", 0.0)
    bph = math.sin(t * 1.7)
    sh = S.get("shudder", 0.0)
    X += math.sin(t * 43) * .012 * sh
    wet = S.get("wet", 0.0)
    slump = S.get("slump", 0.0)
    headoff = S.get("headoff", 0.0)
    rise = S.get("rise", 0.0)
    Cb = (X, Y0 + .44 - .3 * slump, Z)
    Cm = (X, Y0 + 1.08 + .012 * br * bph, Z)
    Rm = .34 * (1 + .03 * br * bph)
    Ch = (X, Y0 + 1.58 + .014 * br * bph * (1 - slump) + rise, Z)
    Rh = .25
    thing = headoff > 0 or slump > 0
    if P.depth(X, Y0, Z) > .3:  # contact shadow on the snow / carpet
        rr = .62 + .15 * slump
        g = [(X + math.cos(a) * rr, Y0 + .008, Z + math.sin(a) * rr * .9) for a in [i * math.pi / 10 for i in range(20)]]
        if all(P.depth(*q) > .1 for q in g):
            glow(d, c, [P.p(*q) for q in g], col=(40, 50, 80), alpha=.45, blur=P.F * .04 / P.depth(X, Y0, Z))
    kk = P.F / max(.1, P.depth(*Ch))
    if headoff >= 1:
        _halves_floor(P, d, c, L, X, Y0, Z, yaw)
    if slump > 0 or S.get("reach", 0) > 0:  # the thing inside is drawn first: the snow is around / in front of it
        _thing_body(d, c, L, P, X, Y0, Z, t, dict(S, _open=min(1.0, slump / .7)), kk, P.p(*Ch))

    def arm(side, front):
        a = yaw + side * math.pi / 2
        drop = min(1.0, slump / .45) ** 2
        A0 = (Cm[0] + math.sin(a) * Rm * .95, Cm[1] + .08, Cm[2] - math.cos(a) * Rm * .95)
        E0 = (A0[0] + math.sin(a) * .5, A0[1] + .32, A0[2] - math.cos(a) * .5)
        A1 = (X + math.sin(a) * .5, Y0 + .03, Z - math.cos(a) * .5)
        E1 = (A1[0] + math.sin(a + side * .5) * .58, Y0 + .03, A1[2] - math.cos(a + side * .5) * .58)
        A = tuple(A0[i] + (A1[i] - A0[i]) * drop for i in range(3))
        E = tuple(E0[i] + (E1[i] - E0[i]) * drop for i in range(3))
        dep = (P.depth(*A) + P.depth(*E)) / 2
        if (dep < P.depth(*Cm)) != front or min(P.depth(*A), P.depth(*E)) < .1:
            return
        wd = max(1.2, P.F * .025 / dep)
        sa, se = P.p(*A), P.p(*E)
        col = L.tone((84, 60, 42), *E)
        _limb(d, c, [sa, se], wd, col, ow=3)
        for fa, ln in ((.5, .14), (-.4, .12), (0.0, .16)):
            F_ = (E[0] + math.sin(a + fa) * ln * .6, E[1] + ln * .8 * (1 - drop) + fa * .1, E[2] - math.cos(a + fa) * ln * .6)
            if P.depth(*F_) > .1:
                _limb(d, c, [se, P.p(*F_)], wd * .6, col, ow=2)
        mid = tuple(A[i] + (E[i] - A[i]) * .55 for i in range(3))
        tw = (mid[0], mid[1] + .14, mid[2])
        _limb(d, c, [P.p(*mid), P.p(*tw)], wd * .5, col, ow=2)

    for side in (-1, 1):
        arm(side, False)
    if slump < .8:
        q = 1 - slump / .8
        _sphere(P, d, c, L, (Cb[0], Y0 + .44 * q, Cb[2]), .46 * (.35 + .65 * q), SNOW, wet, squash=1 - .3 * slump)
        _sphere(P, d, c, L, (Cm[0], Y0 + .2 + (Cm[1] - Y0 - .2) * q, Cm[2]), Rm * q, SNOW, wet, squash=1 - .3 * slump)
    if slump < .3:  # buttons
        for b in (.35, .02, -.3):
            _feature(P, d, c, Cm, Rm, 0.0, b, yaw, 0.0, 0.0, .028)
    _pile(P, d, c, L, X, Y0, Z, max(0.0, (slump - .25) / .75) if slump > .25 else 0.0, wet)
    if S.get("chunk_k", 0) > 0:
        _chunk(P, d, c, L, t, Cm, Rm, yaw, {"a": S.get("chunk_a", 1.45), "b": S.get("chunk_b", .05), "k": S["chunk_k"]})
    for side in (-1, 1):
        arm(side, True)
    # scarf (it stays round its neck), head, coal
    sc_y = Ch[1] - Rh * .98 if thing else Cm[1] + Rm * .86
    rs = .2 if not thing else .13
    ring = [(X + math.cos(q) * rs, sc_y + .02 * math.sin(q * 2), Z + math.sin(q) * rs * .95) for q in [i * math.pi / 12 for i in range(25)]]
    dz = P.depth(X, sc_y, Z)
    sw = P.F * (.075 if not thing else .065) / max(.2, dz)

    def scarf(front):
        seg = []
        for q in ring:
            if (P.depth(*q) < dz) == front and P.depth(*q) > .1:
                seg.append(P.p(*q))
            elif seg:
                _scarf_line(d, c, seg, sw, L.tone(SCARF, X, sc_y, Z))
                seg = []
        if seg:
            _scarf_line(d, c, seg, sw, L.tone(SCARF, X, sc_y, Z))
        if front:  # the knot and the hanging end
            a = hyaw + .6
            K0 = (X + math.sin(a) * rs, sc_y, Z - math.cos(a) * rs)
            K1 = (K0[0] + math.sin(a) * .03, K0[1] - .3, K0[2] - math.cos(a) * .03)
            if P.depth(*K0) < dz and P.depth(*K0) > .1:
                _scarf_line(d, c, [P.p(*K0), P.p(*K1)], sw * .9, L.tone(SCARF, X, sc_y, Z))
    scarf(False)
    if thing:
        _skin_head(P, d, c, L, Ch, Rh * .97)
    nb = _rot(_dir(0, -.02), hyaw, hp, hr)
    B = (Ch[0] + nb[0] * Rh * .96, Ch[1] + nb[1] * Rh * .96, Ch[2] + nb[2] * Rh * .96)
    droop = S.get("droop", 0.0)
    Tn = (Ch[0] + nb[0] * (Rh + .21), Ch[1] + nb[1] * (Rh + .21) - .09 * droop, Ch[2] + nb[2] * (Rh + .21))
    away = (nb[0] * (P.pos[0] - B[0]) + nb[1] * (P.pos[1] - B[1]) + nb[2] * (P.pos[2] - B[2])) < 0
    if headoff <= 0:
        if away:
            _carrot(P, d, c, L, B, Tn)
        _sphere(P, d, c, L, Ch, Rh, SNOW, wet)
    if 0 < headoff < 1:
        _head_halves(P, d, c, L, t, X, Y0, Z, yaw, Ch, Rh, headoff, wet, B, Tn)
    gl = S.get("eyes", 0.0)
    blink = S.get("blink", 0.0)
    lk = S.get("look", 0.0)
    for sx in (-1, 1):
        _feature(P, d, c, Ch, Rh, sx * .36 + lk * .08, .2, hyaw, hp, hr, .046 + .008 * gl, gloss=.3 * gl, lid=blink if gl > 0 else 0.0, lid_col=L.tone(SK_L, *Ch))
    mb = S.get("mouth_breath", 0.0)  # the coal smile parts a little with every breath: there is a mouth behind it
    _mouth(P, d, c, L, Ch, Rh, hyaw, hp, hr, S.get("grin", 0.0) + mb * .34 * max(0.0, math.sin(t * 1.7)) ** 2, gl)
    if headoff <= 0 and not away:
        _carrot(P, d, c, L, B, Tn)
    scarf(True)
    pf = S.get("puff", 0.0)
    if pf > 0:  # breath: puffs of vapour from between the coals
        nm = _rot(_dir(0, -.32), hyaw, hp, hr)
        M = (Ch[0] + nm[0] * Rh, Ch[1] + nm[1] * Rh, Ch[2] + nm[2] * Rh)
        for i in range(3):
            u = (t * .55 + i / 3) % 1.0
            Q = (M[0] + nm[0] * .1 * u + .3 * u, M[1] + nm[1] * .1 * u + .12 * u, M[2] + nm[2] * .1 * u + .1 * u)  # drifting off in the wind
            if P.depth(*Q) > .1:
                r = min(150.0, P.F * (.05 + .14 * u) / P.depth(*Q))
                glow(d, c, circle=(*P.p(*Q), r), col=(248, 251, 255), alpha=.75 * pf * math.sin(math.pi * u) ** 1.6, blur=r * .35)
    if wet > 0:  # meltwater drips
        for i in range(4):
            u = (t * .9 + i * .27) % 1.0
            a = i * 1.7 + yaw
            Q = (X + math.sin(a) * .4, Y0 + .3 - .3 * u, Z - math.cos(a) * .4)
            if P.depth(*Q) > .1:
                circ(d, c, *P.p(*Q), max(1.0, P.F * .012 / P.depth(*Q)), fill=(200, 220, 255), w=0)


def _scarf_line(d, c, seg, wd, col):
    if len(seg) < 2:
        return
    line(d, c, seg, w=wd + 4, fill=OUT)
    line(d, c, seg, w=wd, fill=col)
    line(d, c, seg, w=max(1.0, wd * .18), fill=shade(col, .75))


def _carrot(P, d, c, L, B, T):
    if P.depth(*B) < .08 or P.depth(*T) < .08:
        return
    b, tp = P.p(*B), P.p(*T)
    dx, dy = tp[0] - b[0], tp[1] - b[1]
    ln = math.hypot(dx, dy) or 1
    wpx = P.F * .036 / P.depth(*B)
    nx, ny = -dy / ln * wpx, dx / ln * wpx
    col = L.tone(CARROT, *B)
    poly(d, c, [(b[0] + nx, b[1] + ny), (tp[0], tp[1]), (b[0] - nx, b[1] - ny)], col, w=max(1.2, wpx * .14))
    for f in (.35, .6):
        p0 = (b[0] + dx * f + nx * (1 - f), b[1] + dy * f + ny * (1 - f))
        p1 = (b[0] + dx * f - nx * (1 - f) * .3, b[1] + dy * f - ny * (1 - f) * .3)
        line(d, c, [p0, p1], w=max(1.0, wpx * .1), fill=shade(col, .7))


def _mouth(P, d, c, L, C, r, yaw, pitch, roll, grin, gl):
    """The coal smile. When it grins the lower row drops: they are teeth, and there is a mouth behind them."""
    n = 7 + int(round(2 * grin))
    span = .55 + .2 * grin
    up, lo = [], []
    for i in range(n):
        a = -span + 2 * span * i / (n - 1)
        cv = max(0.0, 1 - (a / span) ** 2)
        b_up = -.3 - .12 * cv
        b_lo = b_up - .26 * grin * cv ** .6
        up.append((a, b_up))
        lo.append((a, b_lo))
    if grin > .02:
        pts = []
        for (a, b) in up + lo[::-1]:
            n_ = _rot(_dir(a, b), yaw, pitch, roll)
            Q = (C[0] + n_[0] * r * 1.002, C[1] + n_[1] * r * 1.002, C[2] + n_[2] * r * 1.002)
            if P.depth(*Q) < .08:
                pts = []
                break
            pts.append(P.p(*Q))
        if len(pts) > 3:
            poly(d, c, pts, (30, 10, 16), w=1.6)
    sz = .029 + .011 * gl
    for (a, b) in up:
        _feature(P, d, c, C, r, a, b, yaw, pitch, roll, sz)
    if grin > .02:
        for (a, b) in lo:
            _feature(P, d, c, C, r, a, b, yaw, pitch, roll, sz * .92)


def _half_pts(R, side, u):
    """A half disc (the snow of half the head) seen face-on, its flat crack side towards the middle."""
    pts = []
    for i in range(13):
        a = (-math.pi / 2 + i * math.pi / 12) if side > 0 else (math.pi / 2 + i * math.pi / 12)
        pts.append((math.cos(a) * R, math.sin(a) * R))
    crack = [(side * R * .07 * math.sin(j * 2.1), -R + j * 2 * R / 6) for j in range(7)]
    return pts + crack[::-1] if side > 0 else pts + crack


def _halves_floor(P, d, c, L, X, Y0, Z, yaw):
    for side in (-1, 1):
        a = yaw + side * math.pi / 2 + side * .5
        Q = (X + math.sin(a) * .62, Y0 + .1, Z - math.cos(a) * .62)
        if P.depth(*Q) < .15:
            continue
        sx, sy = P.p(*Q)
        R = P.F * .25 / P.depth(*Q)
        pts = _half_pts(R, side, 1.0)
        sp = [(sx + x, sy + y * .45) for x, y in pts]
        poly(d, c, sp, shade(L.tone(SNOW, *Q), 1.05), w=max(1.4, min(4.0, R * .03)))


def _head_halves(P, d, c, L, t, X, Y0, Z, yaw, C, r, k, wet, B, T):
    """The snow of the head cracks in two and falls away to the floor; the carrot goes with the right half."""
    for side in (-1, 1):
        a = yaw + side * math.pi / 2 + side * .5
        F_ = (X + math.sin(a) * .62, Y0 + .1, Z - math.cos(a) * .62)
        u = k * k
        # sideways first, then dropping
        rgt = _rot((side * 1.0, 0, 0), yaw, 0, 0)
        Q0 = (C[0] + rgt[0] * .05, C[1], C[2] + rgt[2] * .05)
        Q = (Q0[0] + (F_[0] - Q0[0]) * min(1.0, k * 1.4), Q0[1] + (F_[1] - Q0[1]) * u, Q0[2] + (F_[2] - Q0[2]) * min(1.0, k * 1.4))
        if P.depth(*Q) < .1:
            continue
        sx, sy = P.p(*Q)
        R = P.F * r / P.depth(*Q)
        ang = side * k * 70
        flat = 1 - .55 * u
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        cx0, cy0 = P.p(*C)
        sp = []
        for x, y in _half_pts(R, side, k):
            y *= flat
            sp.append((sx + x * ca - y * sa, sy + x * sa + y * ca))
        _sp_lit = shade(L.tone(SNOW, *Q), 1.08)
        poly(d, c, sp, shade(mix(_sp_lit, (110, 130, 170), .35), .8), w=max(1.4, min(4.0, R * .03)))
        mx_ = sum(q[0] for q in sp) / len(sp)
        my_ = sum(q[1] for q in sp) / len(sp)
        poly(d, c, [(mx_ + (x - mx_) * .82 - R * .04, my_ + (y - my_) * .82 - R * .06) for x, y in sp], _sp_lit, w=0)
        if side > 0 and P.depth(*B) > .1 and P.depth(*T) > .1:  # the carrot rides on this half
            b, tp = P.p(*B), P.p(*T)
            b2 = (sx + (b[0] - cx0) * ca - (b[1] - cy0) * sa, sy + (b[0] - cx0) * sa + (b[1] - cy0) * ca)
            t2 = (sx + (tp[0] - cx0) * ca - (tp[1] - cy0) * sa, sy + (tp[0] - cx0) * sa + (tp[1] - cy0) * ca)
            dx, dy = t2[0] - b2[0], t2[1] - b2[1]
            ln = math.hypot(dx, dy) or 1
            wpx = P.F * .036 / P.depth(*Q)
            nx, ny = -dy / ln * wpx, dx / ln * wpx
            poly(d, c, [(b2[0] + nx, b2[1] + ny), t2, (b2[0] - nx, b2[1] - ny)], L.tone(CARROT, *C), w=1.6)


def _chunk(P, d, c, L, t, Cm, Rm, yaw, ck):
    a0, b0, k = ck.get("a", 1.2), ck.get("b", .05), ck["k"]
    # grey skin where the snow came off (it twitches)
    edge = []
    for i in range(14):
        q = i / 14 * 2 * math.pi
        rr = .42 * (1 + .18 * math.sin(i * 2.3))
        edge.append((a0 + math.cos(q) * rr, b0 + math.sin(q) * rr * .9))
    pts, ok = [], True
    for a, b in edge:
        n = _rot(_dir(a, b), yaw, 0, 0)
        Q = (Cm[0] + n[0] * Rm, Cm[1] + n[1] * Rm, Cm[2] + n[2] * Rm)
        v = (P.pos[0] - Q[0], P.pos[1] - Q[1], P.pos[2] - Q[2])
        if n[0] * v[0] + n[1] * v[1] + n[2] * v[2] < -.05 or P.depth(*Q) < .1:
            ok = False
            break
        pts.append(P.p(*Q))
    sk = min(1.0, k * 4)
    if ok and sk > 0:
        cx = sum(q[0] for q in pts) / len(pts)
        cy = sum(q[1] for q in pts) / len(pts)
        tw = 1 + .04 * math.sin(t * 9) * (k > .3)
        sp = [(cx + (x - cx) * sk * tw, cy + (y - cy) * sk * tw) for x, y in pts]
        poly(d, c, sp, (104, 106, 114), w=2.4)
        poly(d, c, [(cx + (x - cx) * .7, cy + (y - cy) * .7 - 2) for x, y in sp], (128, 130, 138), w=0)
        R_ = max(abs(x - cx) for x, _ in sp) or 1
        for j in range(4):  # frost cracks; the skin flexes
            ca = j * 1.6 + .4
            line(d, c, [(cx + math.cos(ca) * R_ * .15, cy + math.sin(ca) * R_ * .15), (cx + math.cos(ca + .3) * R_ * .7, cy + math.sin(ca + .3) * R_ * .7 * tw)], w=1.4, fill=(80, 82, 90))
    # the slab itself: pushed out, then falling to the snow
    n = _rot(_dir(a0, b0), yaw, 0, 0)
    u = min(1.0, k)
    fall = max(0.0, u - .1) / .9
    Y = Cm[1] + n[1] * Rm - (Cm[1] + n[1] * Rm - .08) * fall ** 2
    Q = (Cm[0] + n[0] * (Rm + .05 + .35 * u), Y, Cm[2] + n[2] * (Rm + .05 + .35 * u))
    if P.depth(*Q) < .1:
        return
    sx, sy = P.p(*Q)
    R = P.F * .15 / P.depth(*Q)
    ang = fall * 1.6
    flat = 1 - .4 * min(1.0, fall)
    lit = shade(L.tone(SNOW, *Q), 1.1)
    pts = []
    for i in range(11):
        q = i / 11 * 2 * math.pi
        rr = R * (1 + .22 * math.sin(i * 2.9) + .1 * math.cos(i * 5.1))
        x, y = math.cos(q) * rr, math.sin(q) * rr * .8 * flat
        pts.append((sx + x * math.cos(ang) - y * math.sin(ang), sy + x * math.sin(ang) + y * math.cos(ang)))
    poly(d, c, pts, shade(mix(lit, (110, 130, 170), .35), .82), w=1.8)
    poly(d, c, [(sx + (x - sx) * .75 - R * .08, sy + (y - sy) * .7 - R * .12) for x, y in pts], lit, w=0)


# ------------------------------------------------------------------ the top layer: hands on the lens, frost
def _grab(d, c, t, k):
    if k <= 0:
        return
    for side in (-1, 1):
        u = min(1.0, k * 1.4 - (.2 if side > 0 else 0))
        if u <= 0:
            continue
        ex = W / 2 + side * (W / 2 + 30)
        y = 560 + side * 40
        px = ex - side * 150 * u
        arm = [(ex + side * 200, y + 260), (px, y + 40)]
        line(d, c, arm, w=74, fill=OUT)
        line(d, c, arm, w=66, fill=SKINF)
        circ(d, c, px, y + 20, 46, fill=SKINF, w=3)
        for j in range(4):  # long fingers curling round the edge of the picture
            fy = y - 70 + j * 44
            tip = (px - side * (120 + 30 * (j in (1, 2))) * u, fy - 10)
            mid = (px - side * 60 * u, fy + 6)
            line(d, c, [(px, y + 10 + j * 6), mid, tip], w=30, fill=OUT)
            line(d, c, [(px, y + 10 + j * 6), mid, tip], w=23, fill=SKINF)
            circ(d, c, tip[0], tip[1], 11, fill=shade(SKINF, .9), w=2)


def _frost(d, c, t, k, hx=360.0, hy=590.0):
    """Ice growing over the lens from its edges: a white haze and feathery crystals; a last clear hole round (hx, hy)."""
    if k <= 0:
        return
    rnd = random.Random(17)
    img = d._image
    from PIL import Image, ImageDraw, ImageFilter
    ss = c.ss
    m = Image.new("L", (W * ss // 4, H * ss // 4), 0)
    bd = ImageDraw.Draw(m)
    hole_w, hole_h = m.size[0] * (.2 + (1 - k) * .55), m.size[1] * (.075 + (1 - k) * .48)
    cx, cy = hx / W * m.size[0], hy / H * m.size[1]
    bd.rectangle([0, 0, m.size[0], m.size[1]], fill=int(238 * min(1.0, k * 1.3)))
    bd.ellipse([cx - hole_w, cy - hole_h, cx + hole_w, cy + hole_h], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(m.size[0] * .045))
    img.paste((222, 234, 248), (0, 0), m.resize(img.size, Image.BILINEAR))
    # feathery crystals: a stem from the edge with needles on both sides, growing toward the hole
    def fern(x, y, a, ln, wd, depth):
        n = 7
        pts = [(x, y)]
        for j in range(n):
            x += math.cos(a) * ln / n
            y += math.sin(a) * ln / n
            pts.append((x, y))
            if depth > 0 and j % 2 == 1:
                for sb in (-1, 1):
                    fern(x, y, a + sb * (.95 + rnd.uniform(-.15, .15)), ln * .32 * (1 - j / n * .5), wd * .55, depth - 1)
            a += rnd.uniform(-.12, .12)
        line(d, c, pts, w=wd, fill=(250, 252, 255))
    for i in range(34):
        side = i % 4
        u = rnd.random()
        if side == 0:
            x, y = u * W, -6
        elif side == 1:
            x, y = u * W, H + 6
        elif side == 2:
            x, y = -6, u * H
        else:
            x, y = W + 6, u * H
        a = math.atan2(hy - y, hx - x) + rnd.uniform(-.5, .5)
        dist = math.hypot(hx - x, hy - y)
        ln = max(0.0, dist - 140) * (.4 + .5 * rnd.random()) * min(1.0, k * 1.15)
        if ln > 8:
            fern(x, y, a, ln, 3.4, 2)


def snow_top(d, c, t=0.0, **kw):
    _grab(d, c, t, kw.get("grab", 0.0))
    _frost(d, c, t, kw.get("frost", 0.0), kw.get("frost_x", 360.0), kw.get("frost_y", 590.0))


# ------------------------------------------------------------------ the set
def snow(d, c, t=0.0, _cast=(), **kw):
    P = scam(kw)
    Lo = out_light(kw)
    cam_in = inside(*P.pos)
    _sky(P, d, c, t, kw)
    _ground(P, d, c, Lo, kw)
    _trail(P, d, c, Lo, kw)
    _prints(P, d, c, Lo)
    _spot(P, d, c, Lo, 0.0, 21.0, kw.get("spot_a", 0.0))
    _spot(P, d, c, Lo, 0.0, 1.15, kw.get("spot_b", 0.0))
    _nprints(P, d, c, Lo, kw.get("nprints", 0.0))
    if kw.get("lump_x") is not None:
        _lump(P, d, c, Lo, kw["lump_x"], kw.get("lump_z", 1.06))
    if P.pos[2] < MZ:
        _millers(P, d, c, t, Lo, kw)
    if not cam_in and P.pos[2] > 0:
        _nico_house(P, d, c, t, Lo, kw, _cast)
    items = []
    for x, z in ((-6.5, 8.0), (18, 16.2)):
        items.append((P.depth(x, 2, z), (lambda x=x, z=z: _lamp_post(P, d, c, Lo, x, z, kw))))
    for i, (x, z, h) in enumerate(((-10.5, 21.5, 5.5), (10.0, 22.0, 6.2), (-9.5, 3.5, 5.0), (9.6, 4.2, 5.8), (-16, 19, 6.5), (16, 2.5, 6.0))):
        items.append((P.depth(x, 2, z), (lambda x=x, z=z, h=h, i=i: _pine(P, d, c, Lo, x, z, h, i))))
    items.append((P.depth(-3.0, .6, 16.75), lambda: _mailbox(P, d, c, Lo, -3.0, 16.75)))
    sm = kw.get("sman")
    if sm and not inside(sm.get("x", 0), sm.get("y", 0) + .5, sm.get("z", 0)):
        items.append((P.depth(sm.get("x", 0), 1.0, sm.get("z", 21)), lambda: snowman(P, d, c, Lo, t, sm, kw)))
    pm = kw.get("pman")
    if pm:  # the paper man in the yard (ep020)
        from .chars_paper import sheet
        items.append((P.depth(pm["x"], 1.0, pm["z"]), lambda: sheet(d, c, P, Lo, pm)))
    for q in _cast:
        if q[2] >= 0 or cam_in and not inside(q[0], q[1] + .5, q[2]):
            x, y, z, fn = q

            def go(x=x, y=y, z=z, fn=fn):
                dep = P.depth(x, y, z)
                if dep > .5 and abs(P.f[1]) < .95:
                    glow(d, c, [P.p(x + math.cos(a) * .34, y + .004, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]],
                         col=(70, 84, 120), alpha=.35, blur=P.F * .03 / dep)
                fn()
            items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    _flakes(P, d, c, Lo, t, kw)
    if cam_in:
        _room(P, d, c, t, kw, _cast)


SETS = {"snow": (snow, None, snow_top)}
WORLD = {"snow": scam}
LIGHTS = {"snow": actor_light}
