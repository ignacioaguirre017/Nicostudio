"""The fire hall basement after the town's Krampus parade (ep019 'Thirteen Came Back'). One 3D world, free camera.

World (metres): floor y = 0, ceiling y = 3.1. The room is x -5.5..5.5, z 0..8 (front wall z = 0, back wall z = 8).
The costume rack runs along x at z = RZ (5.6): bar at y = 2.75 from x -3.75 to 3.75, posts at x = +-3.8, 13 slots at
x = SLOT(i) = -3.3 + 0.55 i (i = 0..12; the 13th, i = 12, at x = 3.3). The wooden stairs run up along the right wall
(x 4.4..5.4) from the bottom step at z = 3.2 towards the front wall; the stairwell goes on above the ceiling to the
door at the top (y 3.1..5.2, in the front wall) - the only way out. Left wall: metal shelves of spare masks (z 1.6..4).
Back wall: a small high window (snow outside), the boiler (back left), the KRAMPUS RUN banner. Folding table front left.

Set `basement`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lamp 0..1       the fluorescent tube over the rack;  flick 0..1 = it flickers;  stairs_light 0..1 = light under the
                  door at the top of the stairs;  door 0..1 = that door opens (cold light pours down)
  flash           [x, y, z, k, radius] Nico's phone light (lights actors near it)
  count           0..13: the numbers 1..N pop up over the slots (top layer);  count_y = their height
  dark 0..1       extra darkness (blackout) on top of everything except lights
Actors with wx / wz (wy = 0) stand in this world; costumes are `krampus` actors with hang = 1 and hanger = true.
"""
import math
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props

RX0, RX1, RZ0, RZ1, CEIL = -5.5, 5.5, 0.0, 8.0, 3.1
RZ = 5.6            # the rack line
BAR_Y = 2.75
ST_X0, ST_X1, ST_Z0, ST_N = 4.4, 5.4, 3.2, 12   # stairs: x range, z of the bottom step, number of steps
ST_D, ST_R = 0.27, CEIL / 12                      # step depth, rise
WALL = (122, 128, 118)
WALL_L = (168, 166, 156)
FLOOR = (104, 102, 98)
CEILC = (110, 110, 106)
WOOD = (150, 112, 74)
STEEL = (150, 154, 162)


def SLOT(i):
    return -3.3 + 0.55 * i


def kcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", 1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.4), kw.get("tz", RZ)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def _lamp_k(kw, t):
    k = kw.get("lamp", 1.0)
    fl = kw.get("flick", 0.0)
    if fl > 0:  # an old tube: it stutters
        n = math.sin(t * 37) * math.sin(t * 13.3 + 1) * math.sin(t * 5.1)
        k *= 1 - fl * (.55 if n > .25 else .0) - fl * .15 * (math.sin(t * 61) > .6)
    return max(0.0, k)


def light(kw, t=0.0):
    lamp = _lamp_k(kw, t)
    dk = 1 - .85 * kw.get("dark", 0.0)
    nt = kw.get("night", 0.0)  # the tube is off: only the cold window and the door light the room
    amb = tuple((a + b * lamp + n * nt) * dk for a, b, n in zip((.12, .13, .2), (.2, .21, .2), (.26, .28, .36)))
    L = [(0.0, 2.95, 4.6, .62 * lamp, (.92, 1.0, 1.05), 3.6), (-2.6, 2.9, 2.2, .18 * lamp, (.9, 1.0, 1.0), 2.0),
         (4.9, 3.3, .4, .55 * kw.get("stairs_light", 1.0) + 1.2 * kw.get("door", 0.0), (1.1, .86, .58), 2.6),
         (-.4, 2.55, 7.85, .3, (.62, .74, 1.05), 2.4)]
    fl = kw.get("flash")
    if fl:
        L.append((fl[0], fl[1], fl[2], fl[3] if len(fl) > 3 else 1.0, (1.05, 1.02, .95), fl[4] if len(fl) > 4 else 1.6))
    return Lamps(amb, L)


def actor_light(kw):
    from . import scene
    return light(kw, scene.CUR.get("lt", 0.0)).mul


CUR_T = [0.0]


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


# ------------------------------------------------------------------ the room
def _shell(P, d, c, L, kw):
    def floor(u, v):
        st = _h(int(u * 1.3) * 31 + int(v * 1.3), 3)
        return shade(FLOOR, .9 + .1 * st) if (int((u + 20) / 1.5) + int(v / 1.5)) % 2 else shade(FLOOR, .96 + .08 * st)
    _grid(P, d, c, L, FLOOR, "y", 0.0, RX0, RX1, RZ0, RZ1, 33, 24, pat=floor)
    # ceiling with an opening over the stairs
    _grid(P, d, c, L, CEILC, "y", CEIL, RX0, RX1, RZ0, RZ1, 33, 24, holes=[(ST_X0, RX1 + .01, RZ0 - .01, ST_Z0 + .02)])

    def block(u, v):  # painted cinder blocks
        row = int(v / .2)
        col = int((u + (.2 if row % 2 else 0)) / .4)
        return shade(WALL, .95 + .07 * _h(row * 57 + col, 1)) if v > .3 else shade(WALL, .72)
    _grid(P, d, c, L, WALL, "z", RZ1, RX0, RX1, 0, CEIL, 22, 12, holes=[(-1.0, .2, 2.3, 2.8)], pat=block)
    _grid(P, d, c, L, WALL, "x", RX0, RZ0, RZ1, 0, CEIL, 16, 12, pat=lambda u, v: block(u, v))
    _grid(P, d, c, L, WALL, "x", RX1, RZ0, RZ1, 0, CEIL, 16, 12, pat=lambda u, v: block(u, v))
    if P.pos[2] > .3:
        pass
    else:
        _grid(P, d, c, L, WALL, "z", RZ0, RX0, RX1, 0, CEIL, 22, 12, pat=block)
    _grid(P, d, c, L, WALL, "z", RZ0, RX0, ST_X0, 0, CEIL, 18, 12, pat=block) if P.pos[2] > .3 and P.f[2] < -.05 else None
    # corner lines
    for a, b in (((RX0, 0, RZ1), (RX1, 0, RZ1)), ((RX0, CEIL, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, RZ1), (RX0, CEIL, RZ1)),
                 ((RX1, 0, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, RZ0), (RX0, 0, RZ1)), ((RX1, 0, ST_Z0), (RX1, 0, RZ1)),
                 ((RX0, CEIL, RZ0), (RX0, CEIL, RZ1)), ((RX1, CEIL, ST_Z0), (RX1, CEIL, RZ1))):
        P.seg(d, c, a, b, w=1.6, fill=(60, 58, 56))
    # the floor drain and a few old stains
    for (x, z, r, col) in ((.6, 3.4, .16, (70, 70, 72)),):
        g = [(x + math.cos(a) * r, .004, z + math.sin(a) * r * .8) for a in [i * math.pi / 8 for i in range(16)]]
        if all(P.depth(*q) > .1 for q in g):
            P.quad(d, c, g, L.tone(col, x, 0, z), w=1 if r < .2 else 0)


def _window(P, d, c, L, t, kw):
    """The small high window in the back wall: snow piled outside, the street lamp's cold light."""
    x0, x1, y0, y1, z = -1.0, .2, 2.3, 2.8, RZ1
    _q(P, d, c, None, [(x0, y0, z + .02), (x1, y0, z + .02), (x1, y1, z + .02), (x0, y1, z + .02)], (40, 52, 84), w=2)
    _q(P, d, c, None, [(x0, y0, z + .015), (x1, y0, z + .015), (x1, y0 + .22, z + .015), (x0, y0 + .22, z + .015)], (200, 212, 236), w=0)
    for i in range(6):  # snowflakes beyond the glass
        u = (t * .18 + _h(i, 2)) % 1.0
        q = (x0 + .1 + _h(i, 3) * 1.0, y1 - .05 - u * .3, z + .01)
        if P.depth(*q) > .2:
            circ(d, c, *P.p(*q), max(1.0, P.F * .008 / P.depth(*q)), fill=(230, 236, 250), w=0)
    for a, b in (((x0, y0, z), (x1, y0, z)), ((x0, y1, z), (x1, y1, z)), ((x0, y0, z), (x0, y1, z)), ((x1, y0, z), (x1, y1, z)), (((x0 + x1) / 2, y0, z), ((x0 + x1) / 2, y1, z))):
        P.seg(d, c, (a[0], a[1], a[2] - .01), (b[0], b[1], b[2] - .01), w=2.4, fill=(200, 200, 196))
    if P.depth(-.4, 2.55, z) > .5:
        glow(d, c, [P.p(x0, y1, z - .01), P.p(x1, y1, z - .01), P.p(x1 + .4, .0, z - 1.8), P.p(x0 - .2, 0, z - 1.8)], col=(170, 190, 255), alpha=.05, blur=8)


def _banner(P, d, c, L):
    x0, x1, y0, y1, z = -3.6, -1.4, 2.25, 2.75, RZ1 - .02
    _q(P, d, c, L, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (150, 30, 34), w=1.6)
    pts = [P.p(x0 + .08, y1 - .06, z - .01), P.p(x1 - .08, y0 + .06, z - .01)]
    if P.depth(x0, y0, z) > .4 and P.depth(x1, y0, z) > .4 and P.f[2] > .3:
        props.fit_text(d, c, "KRAMPUS RUN 2026", pts[0][0], pts[0][1], pts[1][0], pts[1][1], color=L.tone((250, 236, 200), -2.5, 2.5, z), max_px=60)


def _boiler(P, d, c, L, kw, t):
    x, z, r = -4.6, 7.2, .48
    n = 16
    items = []
    for i in range(n):
        a0, a1 = i / n * 2 * math.pi, (i + 1) / n * 2 * math.pi
        pts = [(x + math.cos(a0) * r, 0, z + math.sin(a0) * r), (x + math.cos(a1) * r, 0, z + math.sin(a1) * r),
               (x + math.cos(a1) * r, 1.9, z + math.sin(a1) * r), (x + math.cos(a0) * r, 1.9, z + math.sin(a0) * r)]
        nx, nz = math.cos((a0 + a1) / 2), math.sin((a0 + a1) / 2)
        if nx * (P.pos[0] - x) + nz * (P.pos[2] - z) > 0:
            items.append((P.depth(x + nx * r, 1, z + nz * r), pts, .8 + .25 * max(0.0, nx)))
    for _, pts, k in sorted(items, key=lambda v: -v[0]):
        P.quad(d, c, pts, L.tone(shade((176, 170, 160), k), x, 1, z), w=1.2)
    top = [(x + math.cos(a) * r, 1.9, z + math.sin(a) * r) for a in [i * math.pi / 8 for i in range(16)]]
    if all(P.depth(*q) > .1 for q in top) and P.pos[1] > 1.9:
        P.quad(d, c, top, L.tone((190, 186, 176), x, 1.9, z), w=1.2)
    P.seg(d, c, (x, 1.9, z), (x, CEIL, z), w=max(1.5, P.F * .08 / max(.5, P.depth(x, 2.4, z))), fill=L.tone((110, 110, 110), x, 2.4, z))
    q = (x + .3, .3, z - .38)
    if P.depth(*q) > .3:  # the pilot light
        circ(d, c, *P.p(*q), max(1.5, P.F * .02 / P.depth(*q)), fill=(90, 160, 255), w=0)
        glow(d, c, circle=(*P.p(*q), P.F * .1 / P.depth(*q)), col=(90, 150, 255), alpha=.35, blur=P.F * .03 / P.depth(*q))


def _pipes(P, d, c, L):
    for (y, z, col, w) in ((2.98, 6.6, (120, 120, 116), .09), (2.92, 7.4, (150, 96, 60), .06), (2.95, 1.2, (120, 120, 116), .08)):
        P.seg(d, c, (RX0, y, z), (RX1 if z > ST_Z0 else ST_X0, y, z), w=max(1.5, P.F * w / max(.6, P.depth(0, y, z))), fill=L.tone(col, 0, y, z))


def _tube(P, d, c, L, kw, t):
    """The fluorescent fixture over the rack (and a dead one over the table)."""
    for (x0, x1, z, on) in ((-1.2, 1.2, 4.6, _lamp_k(kw, t)), (-3.4, -1.8, 2.2, kw.get("lamp", 1.0) * .25)):
        _box(P, d, c, L, x0, CEIL - .08, z - .12, x1, CEIL, z + .12, (196, 196, 190), w=1.2)
        a, b = P.p(x0 + .05, CEIL - .09, z), P.p(x1 - .05, CEIL - .09, z)
        if P.depth(x0, CEIL, z) > .2 and P.depth(x1, CEIL, z) > .2:
            col = mix((120, 124, 130), (250, 252, 255), min(1.0, on))
            line(d, c, [a, b], w=max(2.0, P.F * .05 / max(.4, P.depth(0, CEIL, z))), fill=col)
            if on > .2:
                glow(d, c, [P.p(x0, CEIL - .1, z - .25), P.p(x1, CEIL - .1, z - .25), P.p(x1, CEIL - .1, z + .25), P.p(x0, CEIL - .1, z + .25)], col=(230, 240, 255), alpha=.25 * on, blur=10)


def _stairs(P, d, c, L, kw):
    """The open wooden stairs along the right wall, the stairwell above the ceiling and the door at the top."""
    op = kw.get("door", 0.0)
    sl = kw.get("stairs_light", 1.0)
    # stairwell walls above the ceiling + the door (drawn first: only the opening shows them)
    top_y = CEIL + 2.3
    _q(P, d, c, L, [(ST_X0, CEIL, RZ0), (ST_X0, CEIL, ST_Z0), (ST_X0, top_y, ST_Z0), (ST_X0, top_y, RZ0)], shade(WALL, .8), w=1.2) if P.pos[0] < ST_X0 else None
    _q(P, d, c, L, [(RX1, CEIL, RZ0), (RX1, CEIL, ST_Z0), (RX1, top_y, ST_Z0), (RX1, top_y, RZ0)], shade(WALL, .7), w=1.2)
    _q(P, d, c, L, [(ST_X0, top_y, RZ0), (RX1, top_y, RZ0), (RX1, top_y, ST_Z0), (ST_X0, top_y, ST_Z0)], shade(CEILC, .6), w=1.2)
    _q(P, d, c, L, [(ST_X0, CEIL - 2.6, ST_Z0), (RX1, CEIL - 2.6, ST_Z0), (RX1, top_y, ST_Z0), (ST_X0, top_y, ST_Z0)], shade(WALL, .75), w=1.2) if P.pos[2] < ST_Z0 else None
    # the front wall of the stairwell with the door
    dx0, dx1, dy0, dy1 = 4.55, 5.25, CEIL, CEIL + 2.05
    _q(P, d, c, L, [(ST_X0, 0, RZ0 + .01), (RX1, 0, RZ0 + .01), (RX1, top_y, RZ0 + .01), (ST_X0, top_y, RZ0 + .01)], shade(WALL, .9), w=1.2)
    _q(P, d, c, None, [(dx0, dy0, RZ0 + .02), (dx1, dy0, RZ0 + .02), (dx1, dy1, RZ0 + .02), (dx0, dy1, RZ0 + .02)],
       mix((20, 18, 18), (238, 242, 250), op), w=1.6)
    ang = math.radians(100 * op)

    def D(x, y):  # hinged at dx0, opens away from us (out of the stairwell)
        u = x - dx0
        return (dx0 + u * math.cos(ang), y, RZ0 + .02 - u * math.sin(ang))
    _q(P, d, c, L, [D(dx0, dy0), D(dx1, dy0), D(dx1, dy1), D(dx0, dy1)], (96, 70, 50), w=1.6)
    q = D(dx1 - .08, dy0 + 1.0)
    if P.depth(*q) > .2:
        circ(d, c, *P.p(q[0], q[1], q[2] + .02), max(1.2, P.F * .025 / P.depth(*q)), fill=(200, 176, 90), w=1)
    if sl > 0 and op < .05:  # warm light under the door
        a, b = P.p(dx0 + .03, dy0 + .015, RZ0 + .04), P.p(dx1 - .03, dy0 + .015, RZ0 + .04)
        if P.depth(dx0, dy0, RZ0 + .04) > .2:
            line(d, c, [a, b], w=max(1.5, P.F * .02 / max(.4, P.depth(dx0, dy0, RZ0))), fill=(255, 210, 140))
            glow(d, c, [P.p(dx0 - .2, dy0, RZ0 + .05), P.p(dx1 + .1, dy0, RZ0 + .05), P.p(dx1 + .1, dy0, RZ0 + .9), P.p(dx0 - .2, dy0, RZ0 + .9)], col=(255, 200, 130), alpha=.18 * sl, blur=10)
    if op > 0:  # snow blows in through the open door
        for i in range(40):
            u = (CUR_T[0] * (.35 + .2 * _h(i, 5)) + _h(i, 6)) % 1.0
            q = (dx0 + .05 + _h(i, 7) * (dx1 - dx0 - .1), dy1 - .1 - u * 2.4, RZ0 + .15 + u * 1.6)
            if P.depth(*q) > .3:
                circ(d, c, *P.p(*q), max(1.2, P.F * .012 / P.depth(*q)) * min(1.0, op * 2), fill=(236, 242, 255), w=0)
    if op > 0:  # cold snow-light pours down the stairs
        glow(d, c, [P.p(dx0, dy1, RZ0 + .03), P.p(dx1, dy1, RZ0 + .03), P.p(dx1, 0, ST_Z0 + 1.2), P.p(dx0 - .3, 0, ST_Z0 + 1.2)], col=(220, 232, 255), alpha=.22 * op, blur=16)
    # steps, far ones first (top of the stairs is nearest the front wall)
    steps = []
    for i in range(ST_N):
        z1 = ST_Z0 - i * ST_D   # front edge of step i
        z0 = z1 - ST_D
        y = (i + 1) * ST_R
        steps.append((P.depth((ST_X0 + ST_X1) / 2, y, (z0 + z1) / 2), i, z0, z1, y))
    for _, i, z0, z1, y in sorted(steps, key=lambda v: -v[0]):
        _box(P, d, c, L, ST_X0, y - .05, z0, ST_X1, y, z1 + .02, shade(WOOD, 1.05), w=1.2)
        if P.pos[2] > z1:  # riser (seen from the room side)
            _q(P, d, c, L, [(ST_X0, y - ST_R, z1), (ST_X1, y - ST_R, z1), (ST_X1, y - .05, z1), (ST_X0, y - .05, z1)], (40, 32, 28), w=1.0)
    # stringer (the side beam) and the handrail
    _q(P, d, c, L, [(ST_X0 - .02, 0, ST_Z0 + .02), (ST_X0 - .02, ST_R, ST_Z0 + .02), (ST_X0 - .02, CEIL + ST_R, ST_Z0 - ST_N * ST_D), (ST_X0 - .02, CEIL - .3, ST_Z0 - ST_N * ST_D)], shade(WOOD, .78), w=1.6)
    for i in range(0, ST_N + 1, 3):
        z = ST_Z0 - i * ST_D
        y = i * ST_R
        P.seg(d, c, (ST_X0 - .02, y + ST_R, z), (ST_X0 - .02, y + 1.05, z), w=max(1.2, P.F * .04 / max(.5, P.depth(ST_X0, y + .5, z))), fill=L.tone(WOOD, ST_X0, y + .5, z))
    P.seg(d, c, (ST_X0 - .02, 1.05 + ST_R, ST_Z0), (ST_X0 - .02, CEIL + 1.05, ST_Z0 - ST_N * ST_D), w=max(1.4, P.F * .05 / max(.5, P.depth(ST_X0, 1.6, 1.6))), fill=L.tone(shade(WOOD, 1.1), ST_X0, 1.6, 1.6))


def _shelves(P, d, c, L, kw, t):
    """Metal shelves on the left wall with the spare masks on them (all staring into the room)."""
    from .chars_krampus import head
    x0, x1, z0, z1 = RX0 + .02, RX0 + .5, 1.6, 4.0
    for zz in (z0, z1):
        P.seg(d, c, (x1, 0, zz), (x1, 2.2, zz), w=max(1.2, P.F * .03 / max(.5, P.depth(x1, 1, zz))), fill=L.tone(STEEL, x1, 1, zz))
    for k, y in enumerate((.1, .8, 1.5, 2.2)):
        _box(P, d, c, L, x0, y, z0, x1, y + .04, z1, STEEL, w=1.2)
        if k in (1, 2):
            for j in range(4):
                z = z0 + .35 + j * .58
                q = (x0 + .26, y + .28, z)
                dep = P.depth(*q)
                if dep < .3:
                    continue
                sx, sy = P.p(*q)
                sc = P.F / (dep * 200.0) * .55
                head(d, c, sx, sy, sc, t, turn=_face_turn(P, q),
                     eyes=0.0, tongue=.9, furcol=[(78, 54, 40), (46, 40, 42), (104, 98, 94), (98, 60, 44)][(j + k) % 4], seed=j * 3 + k)


def _face_turn(P, q):
    """Yaw (degrees) that makes a thing on the left wall, facing +x (into the room), look the way it does from the camera."""
    vx, vz = P.pos[0] - q[0], P.pos[2] - q[2]
    # facing +x: when the camera is straight in front (along +x) we see its face (turn 0)
    a = math.degrees(math.atan2(vz, vx))  # 0 when the camera is straight out along +x
    return max(-89.0, min(89.0, -a))


def _table(P, d, c, L, kw, t):
    x0, x1, z0, z1, y = -2.6, -.9, 1.9, 2.7, .74
    for (x, z) in ((x0 + .06, z0 + .06), (x1 - .06, z0 + .06), (x0 + .06, z1 - .06), (x1 - .06, z1 - .06)):
        P.seg(d, c, (x, 0, z), (x, y, z), w=max(1.2, P.F * .025 / max(.5, P.depth(x, .4, z))), fill=L.tone(STEEL, x, .4, z))
    _box(P, d, c, L, x0, y, z0, x1, y + .04, z1, (196, 190, 176), w=1.4)
    # a cardboard box of spare cowbells, a coiled chain, a thermos
    _box(P, d, c, L, -2.4, y + .04, 2.0, -1.85, y + .34, 2.45, (176, 140, 92), w=1.4)
    for i in range(3):
        q = (-2.3 + i * .17, y + .38, 2.2)
        if P.depth(*q) > .3:
            sx, sy = P.p(*q)
            k = P.F * .0042 / P.depth(*q)
            from .chars_krampus import _bell
            _bell(d, c, sx, sy - 20 * k, k, .3 * (i - 1))
    for i in range(10):
        a = i / 10 * 2 * math.pi
        q = (-1.45 + math.cos(a) * .16, y + .05, 2.3 + math.sin(a) * .12)
        if P.depth(*q) > .3:
            r = P.F * .018 / P.depth(*q)
            ell(d, c, *P.p(*q), r * 1.4, r, fill=None, outline=L.tone((170, 170, 176), *q), w=max(1.0, r * .5))
    _box(P, d, c, L, -1.15, y + .04, 2.05, -1.03, y + .34, 2.17, (40, 90, 60), w=1.2)


def _rack(P, d, c, L, kw, cast):
    """The bar, its posts and wheeled feet; the costumes (cast) hang between them, sorted by depth."""
    items = []
    bx0, bx1 = -3.8, 3.8
    for x in (bx0, bx1):
        def post(x=x):
            P.seg(d, c, (x, .12, RZ), (x, BAR_Y, RZ), w=max(1.6, P.F * .045 / max(.4, P.depth(x, 1.4, RZ))), fill=L.tone(STEEL, x, 1.4, RZ))
            P.seg(d, c, (x, .1, RZ - .45), (x, .1, RZ + .45), w=max(1.6, P.F * .045 / max(.4, P.depth(x, .1, RZ))), fill=L.tone(STEEL, x, .1, RZ))
            for zz in (RZ - .45, RZ + .45):
                q = (x, .05, zz)
                if P.depth(*q) > .2:
                    circ(d, c, *P.p(*q), max(1.5, P.F * .05 / P.depth(*q)), fill=(30, 30, 34), w=1.2)
        items.append((P.depth(x, 1.4, RZ), post))
    # the bar itself: drawn before the costumes (their hooks wrap round it)
    P.seg(d, c, (bx0, BAR_Y, RZ), (bx1, BAR_Y, RZ), w=max(1.6, P.F * .04 / max(.4, P.depth(0, BAR_Y, RZ))), fill=L.tone(shade(STEEL, 1.1), 0, BAR_Y, RZ))
    return items


# ------------------------------------------------------------------ the set
def basement(d, c, t=0.0, _cast=(), **kw):
    from . import scene
    P = kcam(kw)
    CUR_T[0] = t
    t = scene.CUR.get("lt", t) if kw.get("flick") else t
    L = light(kw, t)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 10, 12), w=0)
    _shell(P, d, c, L, kw)
    _window(P, d, c, L, t, kw)
    _banner(P, d, c, L)
    _pipes(P, d, c, L)
    _tube(P, d, c, L, kw, t)
    if P.pos[0] < ST_X0 or P.pos[2] > ST_Z0:
        _stairs(P, d, c, L, kw)
    items = _rack(P, d, c, L, kw, _cast)
    items.append((P.depth(-4.6, 1.0, 7.2), lambda: _boiler(P, d, c, L, kw, t)))
    items.append((P.depth(RX0 + .3, 1.1, 2.8), lambda: _shelves(P, d, c, L, kw, t)))
    items.append((P.depth(-1.75, .5, 2.3), lambda: _table(P, d, c, L, kw, t)))
    for q in _cast:
        x, y, z, fn = q

        def go(x=x, y=y, z=z, fn=fn):
            dep = P.depth(x, y, z)
            if dep > .5 and abs(P.f[1]) < .95 and y < .05:  # soft contact shadow on the floor
                glow(d, c, [P.p(x + math.cos(a) * .34, y + .004, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]],
                     col=(30, 30, 34), alpha=.3, blur=P.F * .03 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def basement_top(d, c, t=0.0, **kw):
    """Top layer: the count numbers over the slots."""
    n = kw.get("count", 0.0)
    if n <= 0:
        return
    P = kcam(kw)
    yy = kw.get("count_y", 3.0)
    for i in range(13):
        u = n - i
        if u <= 0:
            break
        k = min(1.0, u * 1.6)
        q = (SLOT(i), yy, RZ - .1)
        if P.depth(*q) < .3:
            continue
        sx, sy = P.p(*q)
        r = max(9.0, P.F * .13 / P.depth(*q)) * (.4 + .6 * k + .25 * math.sin(math.pi * min(1.0, u * 1.6)))
        red = i == 12
        circ(d, c, sx, sy, r, fill=(200, 30, 36) if red else (255, 214, 60), w=max(2.0, r * .12))
        props.fit_text(d, c, str(i + 1), sx - r * .8, sy - r * .7, sx + r * .8, sy + r * .75, color=(255, 255, 255) if red else (20, 20, 26), max_px=int(r * 1.2))


def basket(d, c, t=0.0, claws=0.0, turn=180.0, tongue=1.0, eyes=1.0, blink=0.0, grin=0.0, hx=360.0, hy=250.0, hs=2.6, steam=0.0,
           snow=1.0, bob=1.0, look=0.0, looky=0.0, **kw):
    """First person from inside the wicker basket on its back: the round opening above, the night sky and falling snow
    in it, its horned head over the rim (turn 180 = the back of its head, 0 = looking straight down at us)."""
    from PIL import Image, ImageDraw, ImageChops
    from .chars_krampus import head, FURS, TONGUE, TONGUE_D
    by = math.sin(t * 4.6) * 10 * bob
    ox, oy, orx, ory = 360, 330 + by, 330, 250
    img = d._image
    # 1. the basket walls: woven rings getting bigger towards us, upright staves
    wall = (112, 80, 44)
    rect(d, c, -900, -900, W + 900, H + 900, fill=shade(wall, .7), w=0)
    for j in range(9):
        q = (j + 1) / 9
        rr = (orx + q * q * 900, ory + q * q * 1100)
        cy_ = oy + q * q * 900
        for i in range(36):
            a0, a1 = i * math.pi / 18, (i + 1) * math.pi / 18
            col = shade(wall, .7 + .32 * ((i + j) % 2))
            P0 = (ox + math.cos(a0) * rr[0], cy_ + math.sin(a0) * rr[1])
            P1 = (ox + math.cos(a1) * rr[0], cy_ + math.sin(a1) * rr[1])
            line(d, c, [P0, P1], w=10 + 40 * q, fill=col)
    for i in range(24):
        a = i * math.pi / 12
        line(d, c, [(ox + math.cos(a) * orx, oy + math.sin(a) * ory), (ox + math.cos(a) * 1500, oy + 800 + math.sin(a) * 1600)], w=6, fill=(66, 44, 24))
    # 2. what is seen through the opening: the sky, the snow, its head
    layer = Image.new("RGB", img.size, (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for i in range(18):
        rect(ld, c, -900, -900 + i * 90, W + 900, -900 + i * 90 + 92, fill=mix((12, 14, 28), (48, 50, 76), i / 17), w=0)
    for i in range(int(70 * snow)):
        u = (t * (.18 + .1 * _h(i, 1)) + _h(i, 2)) % 1.0
        fx_ = 40 + _h(i, 3) * 640 + math.sin(t + i) * 12
        fy_ = 40 + u * 640
        circ(ld, c, fx_, fy_ + by, 2 + 4 * _h(i, 4) + 6 * u, fill=(230, 236, 250), w=0)
    lay2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
    head(ImageDraw.Draw(lay2), c, hx, hy + by, hs, t, turn=turn, eyes=eyes, blink=blink, tongue=min(1.0, tongue), steam=steam, grin=grin,
         look=look, looky=looky, furcol=FURS["dark"], seed=99)
    layer.paste(lay2, (0, 0), lay2)
    m = Image.new("L", img.size, 0)
    X0, Y0 = c.p(ox - orx, oy - ory)
    X1, Y1 = c.p(ox + orx, oy + ory)
    ImageDraw.Draw(m).ellipse([X0, Y0, X1, Y1], fill=255)
    img.paste(layer, (0, 0), m)
    ell(d, c, ox, oy, orx, ory, fill=None, w=12, outline=(70, 48, 26))
    ell(d, c, ox, oy, orx + 8, ory + 8, fill=None, w=4, outline=OUT)
    # 3. its tongue hangs down into the basket, towards us
    if tongue > 1.0:
        R = 62 * hs
        mx, my = hx, hy + by + R * .8
        L = (tongue - 1.0) * 300
        n = 12
        pts = [(mx + math.sin(u * 3 + t * 2) * 30 * u, my + L * u) for u in [i / n for i in range(n + 1)]]
        wd = [R * .17 * (1 + .9 * (i / n)) * (1 - .55 * (i / n) ** 3) for i in range(n + 1)]
        left = [(px - wd[i], py) for i, (px, py) in enumerate(pts)]
        right = [(px + wd[i], py) for i, (px, py) in enumerate(pts)]
        tip = [(pts[-1][0] + math.cos(a_) * wd[-1], pts[-1][1] + math.sin(a_) * wd[-1]) for a_ in [i * math.pi / 6 for i in range(7)]]
        poly(d, c, left + tip[::-1] + right[::-1], TONGUE, w=5)
        line(d, c, pts[:-1], w=5, fill=TONGUE_D)
        for i in range(2, n, 3):  # wet shine
            line(d, c, [(pts[i][0] - wd[i] * .55, pts[i][1] - 6), (pts[i][0] - wd[i] * .4, pts[i][1] + 14)], w=4, fill=(236, 120, 140))
    if claws > 0:  # its long hands reach back over its shoulders and in through the opening, down at us
        from .chars_krampus import _hand, _limb as _kl, FURS as _F
        for side in (-1, 1):
            u = max(0.0, min(1.0, claws * 1.3 - (.3 if side > 0 else 0)))
            if u <= 0:
                continue
            top = (ox + side * 150, oy - ory - 40)
            hp = (ox + side * (150 + 110 * u), oy - ory + 40 + 620 * u)
            _kl(d, c, [top, hp], 70 + 60 * u, _F["dark"], ow=6)
            _hand(d, c, hp[0], hp[1], 2.4 + 3.2 * u, math.pi / 2 - side * .35, _F["dark"], grip=.4 * u, side=side)
    glow(d, c, circle=(360, 1000, 650), col=(0, 0, 0), alpha=.4, blur=200)


SETS = {"basement": (basement, None, basement_top), "basket": (basket, None)}
WORLD = {"basement": kcam}
LIGHTS = {"basement": actor_light}
