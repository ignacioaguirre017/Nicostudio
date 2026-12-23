"""'Don't Untie It' (ep024): the last city bus on Christmas Eve, inside (one 3D world) and outside on the snowy street.

Set `bus` (metres, y up): x -1.25..1.25, z 0 (front, windshield) .. 11 (back window), floor 0, ceiling CEIL = 2.2.
  Driver's cab behind a partition at the front left (z 0.3..1.5). Forward-facing double seats z 2..6 (aisle x -.3..3).
  At the back two long side benches face each other across the aisle (seat .45 high, x -1.25..-.82 and .82..1.25,
  z 6.6..10.6): Nico sits on the right one, the man on the left one. Poles at x +-.55, z 6.3 / 8.9; ceiling light strips.
  The street outside streams past the windows (the bus drives towards -z): street lamps, snowy yards, houses with lights.
  camera ex ey ez / tx ty tz (or pitch, yaw) / F. lights 0..1 (the ceiling strips), flick 0..1 (they stutter),
  speed (m/s, default 9), under 0..1 (under the bridge: the outside goes black), dark 0..1,
  untie = {"k", "slip"} first person from above (top layer, chars_bus.untie).
Set `busout`: the bus seen from the street. cam ex ey ez / tx ty tz / F; bx = the bus's front x (it drives towards +x), lit 0..1.
"""
import math
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp, limb
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import chars_bus as cb

CEIL = 2.2
X0, X1, Z1 = -1.25, 1.25, 11.0
WIN_Y = (.95, 1.78)
PANELS = [(1.55 + i * 1.32, 1.55 + i * 1.32 + 1.18) for i in range(7)]   # window panes along each side (z0, z1)
WALL = (196, 202, 210)
FLOORC = (70, 74, 84)
SEAT = (54, 70, 120)
SEAT_D = (40, 52, 92)
POLE = (232, 190, 40)
BENCH_Z = (6.6, 10.6)
NICO_SEAT = (1.0, 8.4)
MAN_SEAT = (-1.0, 8.7)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def bcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", 5.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.0), kw.get("tz", 9.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 520))


def _passing(t, kw):
    """How bright the passing street lamps make the inside right now (0..1) and where the nearest one is."""
    sp = kw.get("speed", 9.0)
    gap = 18.0
    u = (t * sp) % gap
    return max(0.0, 1 - abs(u - gap / 2) / 4.0) * (1 - kw.get("under", 0.0))


def light(kw, t=0.0):
    k = kw.get("lights", 1.0)
    fl = kw.get("flick", 0.0)
    if fl > 0:
        k *= 1.0 - fl * (.5 + .5 * math.sin(t * 17) * math.sin(t * 6.1))
    k = max(0.0, k)
    pa = _passing(t, kw) * .5
    dk = 1 - kw.get("dark", 0.0)
    amb = ((.12 + .3 * k + .25 * pa) * dk, (.13 + .31 * k + .17 * pa) * dk, (.2 + .33 * k + .06 * pa) * dk)
    L = [(0, 2.1, z, .3 * k * dk, (1.0, 1.04, 1.06), 1.3) for z in (2.5, 5.0, 7.5, 10.0)]
    L.append((1.6, 1.4, 8.0, .4 * pa * dk, (1.2, .8, .45), 2.0))
    L.append((-1.6, 1.4, 4.0, .4 * pa * dk, (1.2, .8, .45), 2.0))
    return Lamps(amb, L)


def actor_light(kw):
    from .scene import CUR
    L = light(kw, CUR.get("t", 0.0))
    return lambda x, y, z: L.mul(x, y, z)


# ------------------------------------------------------------------ the street outside, streaming past
def _outside(P, d, c, L, kw, t):
    sp = kw.get("speed", 9.0)
    under = kw.get("under", 0.0)
    off = t * sp
    night = mix((28, 34, 60), (4, 4, 6), under)
    rect(d, c, -900, -900, W + 900, H + 900, fill=night, w=0)
    if under > .95:
        return
    if under > 0:  # the bridge: its concrete side walls slide past the windows, swallowing the street
        ze = 40.0 - under * 70.0
        for side in (-1, 1):
            xw = side * 2.2
            q = [(xw, -1, ze), (xw, -1, 80), (xw, 6, 80), (xw, 6, ze)]
            if any(P.depth(*qq) > .3 for qq in q):
                P.quad(d, c, q, (48, 48, 54), w=2)
            for j in range(6):
                zl = ze + 2 + j * 6
                qq = (xw - side * .02, 3.0, zl)
                if P.depth(*qq) > .3:
                    sx, sy = P.p(*qq)
                    rr = P.F * .12 / P.depth(*qq)
                    glow(d, c, circle=(sx, sy, rr * 3), col=(255, 170, 80), alpha=.3, blur=rr)
                    ell(d, c, sx, sy, rr * 1.2, rr * .5, fill=(255, 200, 120), w=1)
    for side in (-1, 1):
        xs = side * 1.3
        # snowy verge and yards at window height below
        _q(P, d, c, None, [(xs, -.2, -40), (side * 30, -.2, -40), (side * 30, -.2, 60), (xs, -.2, 60)], mix((150, 160, 190), night, under), w=0)
        # houses: boxes far out, warm windows, coloured lights along the eaves
        gap = 11.0
        base = math.floor((off - 30) / gap)
        for j in range(base, base + 9):
            z = j * gap - off
            if not -30 < z < 45:
                continue
            hx = side * (9 + 3 * _h(j, side + 3))
            hw, hh = 3.2 + _h(j, 5) * 1.5, 4.0 + _h(j, 6) * 2
            col = mix((60, 64, 86), night, .3 + .7 * under)
            pts = [(hx, -.2, z - hw), (hx, -.2, z + hw), (hx, hh, z + hw), (hx, hh, z - hw)]
            if all(P.depth(*q) > .3 for q in pts):
                P.quad(d, c, pts, col, w=1.4)
                P.quad(d, c, [(hx, hh, z - hw - .4), (hx, hh, z + hw + .4), (hx, hh + 1.8, z)], shade(col, .8), w=1.4)
                for wi in range(2):
                    wz = z - hw * .5 + wi * hw
                    if _h(j, wi) > .3:
                        P.quad(d, c, [(hx - side * .01, 1.2, wz - .5), (hx - side * .01, 1.2, wz + .5), (hx - side * .01, 2.2, wz + .5), (hx - side * .01, 2.2, wz - .5)],
                               (255, 214, 140), w=1.0)
                for b_ in range(10):
                    q = (hx - side * .05, hh - .1, z - hw + b_ * hw * .2)
                    if P.depth(*q) > .3:
                        sx, sy = P.p(*q)
                        circ(d, c, sx, sy, max(1.2, P.F * .07 / P.depth(*q)), fill=((255, 80, 70), (255, 210, 80), (90, 220, 120), (90, 160, 255))[b_ % 4], w=0)
        # street lamps
        lg = 18.0
        base = math.floor((off - 30) / lg)
        for j in range(base, base + 6):
            z = j * lg - off + (6 if side > 0 else 0)
            if not -30 < z < 45:
                continue
            lx = side * 3.2
            a, b = (lx, -.2, z), (lx, 4.2, z)
            if P.depth(*a) > .3 and P.depth(*b) > .3:
                P.seg(d, c, a, b, w=max(1.5, P.F * .1 / P.depth(*b)), fill=(30, 30, 36))
                q = (lx - side * .8, 4.1, z)
                if P.depth(*q) > .3:
                    sx, sy = P.p(*q)
                    rr = P.F * .25 / P.depth(*q)
                    glow(d, c, circle=(sx, sy, rr * 4), col=(255, 190, 110), alpha=.35, blur=rr * 2)
                    ell(d, c, sx, sy, rr * 1.2, rr * .5, fill=(255, 220, 150), w=1.4)
    # snow falling past outside
    for i in range(90):
        z = ((_h(i, 1) * 40 - off * .8) % 40) - 10
        side = 1 if i % 2 else -1
        x = side * (1.5 + _h(i, 2) * 6)
        y = ((_h(i, 3) * 4 - t * 1.2) % 4.0)
        if P.depth(x, y, z) > .3:
            sx, sy = P.p(x, y, z)
            circ(d, c, sx, sy, max(1.0, P.F * .025 / P.depth(x, y, z)), fill=(230, 236, 252), w=0)


# ------------------------------------------------------------------ the bus
def _shell(P, d, c, L, kw, t):
    holes = [(a, b, WIN_Y[0], WIN_Y[1]) for a, b in PANELS]
    _grid(P, d, c, L, FLOORC, "y", 0, X0, X1, 0, Z1, 6, 22, pat=lambda u, v: shade(FLOORC, .94 + .1 * (int(v / .5) % 2)))
    # aisle strip with grip lines
    for z in [i * .35 for i in range(32)]:
        P.seg(d, c, (-.3, .003, z), (.3, .003, z), w=1.2, fill=L.tone((56, 60, 70), 0, 0, z))
    _grid(P, d, c, L, (176, 180, 188), "y", CEIL, X0, X1, 0, Z1, 4, 22)
    for side, x in ((-1, X0), (1, X1)):
        _grid(P, d, c, L, WALL, "x", x, 0, Z1, 0, CEIL, 30, 8, holes=holes,
              pat=lambda u, v: (150, 156, 168) if v < .5 else WALL if v < 1.9 else (168, 170, 176))
        for a, b in PANELS:  # dark rubber window frames
            for q0, q1 in (((x, WIN_Y[0], a), (x, WIN_Y[0], b)), ((x, WIN_Y[1], a), (x, WIN_Y[1], b)), ((x, WIN_Y[0], a), (x, WIN_Y[1], a)), ((x, WIN_Y[0], b), (x, WIN_Y[1], b))):
                P.seg(d, c, q0, q1, w=max(2.0, P.F * .025 / max(.5, P.depth(*q0))), fill=(34, 36, 40))
        # ad strip over the windows
        for i, (a, b) in enumerate(PANELS):
            q = [(x - side * .01, 1.88, a + .05), (x - side * .01, 1.88, b - .05), (x - side * .01, 2.12, b - .05), (x - side * .01, 2.12, a + .05)]
            _q(P, d, c, L, q, ((190, 60, 60), (60, 120, 170), (230, 200, 90), (80, 150, 100))[(i + (side > 0)) % 4], w=1.2)
    # back wall with the rear window
    _grid(P, d, c, L, WALL, "z", Z1, X0, X1, 0, CEIL, 8, 8, holes=[(-.95, .95, WIN_Y[0], WIN_Y[1])])
    for q0, q1 in (((-.95, WIN_Y[0], Z1), (.95, WIN_Y[0], Z1)), ((-.95, WIN_Y[1], Z1), (.95, WIN_Y[1], Z1)), ((-.95, WIN_Y[0], Z1), (-.95, WIN_Y[1], Z1)), ((.95, WIN_Y[0], Z1), (.95, WIN_Y[1], Z1))):
        P.seg(d, c, q0, q1, w=max(2.0, P.F * .025 / max(.5, P.depth(*q0))), fill=(34, 36, 40))
    # front: windshield (the road ahead), dashboard
    _grid(P, d, c, L, WALL, "z", 0, X0, X1, 0, CEIL, 8, 8, holes=[(-1.15, 1.15, .95, 2.05)])
    # light strips
    lk = kw.get("lights", 1.0)
    fl = kw.get("flick", 0.0)
    if fl > 0:
        lk *= 1.0 - fl * (.5 + .5 * math.sin(t * 17) * math.sin(t * 6.1))
    for x in (-.55, .55):
        for z0 in (1.2, 3.8, 6.4, 9.0):
            q = [(x - .06, CEIL - .01, z0), (x + .06, CEIL - .01, z0), (x + .06, CEIL - .01, z0 + 2.0), (x - .06, CEIL - .01, z0 + 2.0)]
            _q(P, d, c, None, q, mix((70, 74, 84), (214, 220, 228), max(0.0, lk)), w=1.2)
            if lk > .1 and all(P.depth(*qq) > .2 for qq in q):
                glow(d, c, [P.p(*qq) for qq in q], col=(240, 246, 255), alpha=.12 * lk, blur=6)


def _cab(P, d, c, L, kw, t):
    # partition behind the driver (lower solid, upper glass), driver's dark shape and cap
    _box(P, d, c, L, -1.25, 0, 1.45, -.35, 1.05, 1.5, (150, 156, 168), w=1.4)
    q = [(-1.25, 1.05, 1.47), (-.35, 1.05, 1.47), (-.35, 1.95, 1.47), (-1.25, 1.95, 1.47)]
    if all(P.depth(*qq) > .2 for qq in q):
        glow(d, c, [P.p(*qq) for qq in q], col=(160, 190, 210), alpha=.18, blur=2)
        for a, b in ((q[0], q[1]), (q[1], q[2]), (q[2], q[3]), (q[3], q[0])):
            P.seg(d, c, a, b, w=2, fill=(60, 64, 72))
    hd = (-.8, 1.45, .8)
    if P.depth(*hd) > .3:
        sx, sy = P.p(*hd)
        k = P.F / P.depth(*hd) / 200
        ell(d, c, sx, sy + 70 * k, 70 * k, 60 * k, fill=L.tone((40, 50, 80), *hd), w=2)
        circ(d, c, sx, sy, 34 * k, fill=L.tone((60, 44, 36), *hd), w=2)
        poly(d, c, [(sx - 36 * k, sy - 14 * k), (sx + 36 * k, sy - 14 * k), (sx + 30 * k, sy - 40 * k), (sx - 30 * k, sy - 40 * k)], (30, 34, 54), w=2)
    _box(P, d, c, L, -1.2, .7, .05, 1.2, 1.0, .5, (50, 52, 58), w=1.4)   # dashboard
    # destination: a glowing fare box by the door
    _box(P, d, c, L, .5, 0, 1.0, .75, 1.1, 1.25, (90, 94, 104), w=1.4)


def _seats(P, d, c, L, kw):
    items = []
    for i in range(5):
        z = 2.1 + i * .82
        for xa, xb in ((-1.2, -.35), (.35, 1.2)):
            def fn(z=z, xa=xa, xb=xb):
                _box(P, d, c, L, xa + .1, 0, z + .1, xb - .1, .4, z + .5, (60, 62, 70), w=1.2)
                _box(P, d, c, L, xa, .4, z, xb, .5, z + .55, SEAT, w=1.4)
                _box(P, d, c, L, xa, .5, z + .5, xb, 1.15, z + .62, SEAT_D, w=1.4)
                _box(P, d, c, L, xa, 1.15, z + .5, xb, 1.2, z + .62, (180, 184, 190), w=1.2)
            items.append((P.depth((xa + xb) / 2, .6, z + .3), fn))
    # the two long benches at the back, open underneath (a dark gap between their steel legs)
    for side in (-1, 1):
        xa, xb = (X0, -.82) if side < 0 else (.82, X1)
        z0, z1 = BENCH_Z

        def fn(side=side, xa=xa, xb=xb, z0=z0, z1=z1):
            xe = xb if side < 0 else xa        # the seat's front edge (aisle side)
            for zz in (z0 + .15, (z0 + z1) / 2, z1 - .15):
                _box(P, d, c, L, xe - .03 if side < 0 else xe, 0, zz - .03, xe if side < 0 else xe + .03, .38, zz + .03, (120, 124, 132), w=1.0)
            _q(P, d, c, None, [(xa, .004, z0), (xb, .004, z0), (xb, .004, z1), (xa, .004, z1)], (18, 18, 24), w=0)
            _box(P, d, c, L, xa, .36, z0, xb, .46, z1, SEAT, w=1.4)
            xw = X0 if side < 0 else X1
            _box(P, d, c, L, xw if side < 0 else xw - .1, .46, z0, xw + .1 if side < 0 else xw, .9, z1, SEAT_D, w=1.4)
        items.append((P.depth((xa + xb) / 2, .45, (z0 + z1) / 2) + (0.0 if P.pos[2] < z0 or P.pos[2] > z1 else .6), fn))
    return items


def _poles(P, d, c, L, kw):
    out = []
    for x, z in ((-.55, 6.3), (.55, 6.3), (-.55, 1.9), (.55, 1.9)):
        def fn(x=x, z=z):
            dep = max(.3, P.depth(x, 1.1, z))
            w_ = max(2.0, P.F * .04 / dep)
            P.seg(d, c, (x, 0, z), (x, CEIL, z), w=w_ + 2.5, fill=OUT)
            P.seg(d, c, (x, 0, z), (x, CEIL, z), w=w_, fill=L.tone(POLE, x, 1.1, z))
        out.append((P.depth(x, 1.1, z), fn))
    for x in (-.6, .6):
        def fn2(x=x):
            P.seg(d, c, (x, 2.0, .8), (x, 2.0, 10.6), w=max(2.0, 4), fill=L.tone(POLE, x, 2, 6))
            for z in [1.5 + i * .9 for i in range(10)]:  # hanging straps
                a, b = (x, 2.0, z), (x, 1.8, z)
                if P.depth(*a) > .3 and P.depth(*b) > .3:
                    P.seg(d, c, a, b, w=max(1.5, P.F * .012 / P.depth(*b)), fill=(40, 40, 46))
                    sx, sy = P.p(*b)
                    rr = P.F * .04 / P.depth(*b)
                    ell(d, c, sx, sy + rr, rr * .8, rr, fill=None, outline=(40, 40, 46), w=max(1.4, rr * .25))
        out.append((P.depth(x, 2.0, 6.0) + 50, fn2))
    return out


def bus(d, c, t=0.0, _cast=(), **kw):
    P = bcam(kw)
    L = light(kw, t)
    _outside(P, d, c, L, kw, t)
    # window glass tint + the reflection of the lit bus when it is dark outside
    _shell(P, d, c, L, kw, t)
    items = _seats(P, d, c, L, kw) + _poles(P, d, c, L, kw)
    items.append((P.depth(-.8, 1.0, 1.0), lambda: _cab(P, d, c, L, kw, t)))
    for x, y, z, fn in _cast:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97:
                glow(d, c, [P.p(x + math.cos(q) * .3, .004, z + math.sin(q) * .2) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(16, 14, 20), alpha=.3, blur=P.F * .03 / dep)
            fn()
        # people sitting on the benches are drawn just after their bench (in front of it)
        dep = P.depth(x, y + .9, z)
        under = getattr(fn, "_actor", {}).get("who") == "crawler"
        if under:  # it lies in the shadow under the bench: the seat and the man's legs are in front of it
            dep = P.depth((-1.03 if x < 0 else 1.03), .45, (BENCH_Z[0] + BENCH_Z[1]) / 2) + (0.0 if P.pos[2] < BENCH_Z[0] or P.pos[2] > BENCH_Z[1] else .6) + .01
        elif abs(x) > .7 and BENCH_Z[0] < z < BENCH_Z[1]:
            bd = P.depth((-1.03 if x < 0 else 1.03), .45, (BENCH_Z[0] + BENCH_Z[1]) / 2) + (0.0 if P.pos[2] < BENCH_Z[0] or P.pos[2] > BENCH_Z[1] else .6)
            dep = min(dep, bd - .01)
        items.append((dep, go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def bus_top(d, c, t=0.0, **kw):
    u = kw.get("untie")
    if u:
        cb.untie(d, c, u.get("k", 0.0), u.get("slip", 0.0), t)
    dk = kw.get("black", 0.0)
    if dk > 0:
        glow(d, c, [(-400, -400), (W + 400, -400), (W + 400, H + 400), (-400, H + 400)], col=(0, 0, 0), alpha=dk)


# ------------------------------------------------------------------ from the street
def ocam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", -8.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.5), kw.get("tz", 0.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 520))


def busout(d, c, t=0.0, bx=0.0, lit=1.0, **kw):
    """The street at night in the snow, the bus driving along it (towards +x). Bus body from x bx-12 .. bx, z -1.25..1.25."""
    P = ocam(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(18, 22, 44), w=0)
    L = Lamps((.36, .38, .5), [(lx, 4.5, -3.5, .7, (1.2, .85, .5), 5.0) for lx in (-14, 4, 22)])
    # far houses with lights
    for j in range(-6, 7):
        hx = j * 9.0
        hw, hh = 3.4, 4.5 + _h(j, 2) * 2
        z = 14 + _h(j, 3) * 3
        P.quad(d, c, [(hx - hw, 0, z), (hx + hw, 0, z), (hx + hw, hh, z), (hx - hw, hh, z)], (46, 52, 76), w=1.4)
        P.quad(d, c, [(hx - hw - .4, hh, z), (hx + hw + .4, hh, z), (hx, hh + 2, z)], (36, 40, 60), w=1.4)
        for wi in (-1, 1):
            if _h(j, wi + 5) > .35:
                P.quad(d, c, [(hx + wi * 1.6 - .5, 1.3, z - .01), (hx + wi * 1.6 + .5, 1.3, z - .01), (hx + wi * 1.6 + .5, 2.3, z - .01), (hx + wi * 1.6 - .5, 2.3, z - .01)], (255, 210, 130), w=1)
        for b_ in range(12):
            q = (hx - hw + b_ * hw / 5.5, hh - .1, z - .05)
            if P.depth(*q) > .5:
                circ(d, c, *P.p(*q), max(1.4, P.F * .06 / P.depth(*q)), fill=((255, 80, 70), (255, 210, 80), (90, 220, 120), (90, 160, 255))[b_ % 4], w=0)
    # snowy yards, sidewalk, road with tyre tracks
    P.quad(d, c, [(-80, 0, 4), (80, 0, 4), (80, 0, 30), (-80, 0, 30)], (150, 160, 192), w=0)
    P.quad(d, c, [(-80, .01, 2.6), (80, .01, 2.6), (80, .01, 4), (-80, .01, 4)], (170, 178, 200), w=0)
    P.quad(d, c, [(-80, 0, -4.5), (80, 0, -4.5), (80, 0, 2.6), (-80, 0, 2.6)], (84, 90, 108), w=0)
    for zz in (-1.0, 1.0):
        P.quad(d, c, [(-80, .005, zz - .25), (80, .005, zz - .25), (80, .005, zz + .25), (-80, .005, zz + .25)], (64, 70, 88), w=0)
    P.quad(d, c, [(-80, 0, -12), (80, 0, -12), (80, 0, -4.5), (-80, 0, -4.5)], (150, 160, 192), w=0)
    # lamp posts
    for lx in (-14, 4, 22):
        P.seg(d, c, (lx, 0, 3.2), (lx, 4.6, 3.2), w=max(2, P.F * .15 / max(1, P.depth(lx, 2, 3.2))), fill=(30, 30, 36))
        q = (lx, 4.5, 2.4)
        if P.depth(*q) > .5:
            sx, sy = P.p(*q)
            rr = P.F * .3 / P.depth(*q)
            glow(d, c, circle=(sx, sy, rr * 5), col=(255, 190, 110), alpha=.35, blur=rr * 2)
            ell(d, c, sx, sy, rr * 1.4, rr * .6, fill=(255, 220, 150), w=1.4)
    _bus_body(P, d, c, L, bx, lit, t)
    # falling snow
    for i in range(160):
        x = (_h(i, 1) * 40 - 20 + P.pos[0])
        z = -7 + _h(i, 2) * 14
        y = (_h(i, 3) * 8 - t * 1.1) % 8.0
        if P.depth(x, y, z) > .5:
            sx, sy = P.p(x, y, z)
            circ(d, c, sx, sy, max(1.0, P.F * .03 / P.depth(x, y, z)), fill=(236, 240, 255), w=0)


def _bus_body(P, d, c, L, bx, lit, t):
    x0, x1, z0, z1, y0, y1 = bx - 12.0, bx, -1.25, 1.25, .35, 3.1
    body = (226, 230, 236)
    _box(P, d, c, L, x0, y0, z0, x1, y1, z1, body, w=2)
    # blue band, windows (lit, two figures in the back), door, destination sign
    zf = z0 - .01
    P.quad(d, c, [(x0, .55, zf), (x1, .55, zf), (x1, .95, zf), (x0, .95, zf)], (40, 90, 170), w=0)
    for i in range(7):
        a = x0 + .9 + i * 1.45
        b = a + 1.25
        if b > x1 - 1.0:
            break
        q = [(a, 1.3, zf), (b, 1.3, zf), (b, 2.3, zf), (a, 2.3, zf)]
        P.quad(d, c, q, mix((30, 34, 50), (250, 236, 190), lit), w=2)
        if i in (0, 1):  # silhouettes on the back benches
            m = ((a + b) / 2, 1.55, zf)
            if P.depth(*m) > .5:
                sx, sy = P.p(*m)
                k = P.F / P.depth(*m) / 200
                col = (60, 50, 50)
                circ(d, c, sx, sy - 20 * k, 18 * k, fill=col, w=0)
                ell(d, c, sx, sy + 20 * k, 24 * k, 26 * k, fill=col, w=0)
                if i == 0:
                    poly(d, c, [(sx - 18 * k, sy - 30 * k), (sx + 18 * k, sy - 30 * k), (sx + 26 * k, sy - 52 * k)], (170, 40, 40), w=0)
    # windshield + headlights
    P.quad(d, c, [(x1 + .01, 1.3, z0 + .1), (x1 + .01, 1.3, z1 - .1), (x1 + .01, 2.6, z1 - .1), (x1 + .01, 2.6, z0 + .1)], (40, 50, 70), w=2)
    for zz in (z0 + .3, z1 - .3):
        q = (x1 + .02, .7, zz)
        if P.depth(*q) > .5:
            sx, sy = P.p(*q)
            rr = P.F * .14 / P.depth(*q)
            glow(d, c, circle=(sx, sy, rr * 4), col=(255, 246, 210), alpha=.4, blur=rr * 2)
            circ(d, c, sx, sy, rr, fill=(255, 250, 220), w=1.5)
    q = [(x1 - 3.2, 2.5, zf), (x1 - .4, 2.5, zf), (x1 - .4, 2.95, zf), (x1 - 3.2, 2.95, zf)]
    P.quad(d, c, q, (20, 20, 24), w=2)
    if all(P.depth(*qq) > .5 for qq in q):
        from . import props
        sp = [P.p(*qq) for qq in q]
        props.fit_text(d, c, "42  NIGHT", sp[0][0] + 6, min(sp[2][1], sp[3][1]) + 4, sp[1][0] - 6, max(sp[0][1], sp[1][1]) - 4, color=(255, 170, 40), max_px=40)
    # wheels
    for wx in (x0 + 2.2, x1 - 2.4):
        q = (wx, .5, zf - .02)
        if P.depth(*q) > .5:
            sx, sy = P.p(*q)
            rr = P.F * .5 / P.depth(*q)
            circ(d, c, sx, sy, rr, fill=(24, 24, 28), w=2)
            circ(d, c, sx, sy, rr * .45, fill=(140, 144, 150), w=2)
            a = -t * 6
            for k in range(5):
                line(d, c, [(sx, sy), (sx + math.cos(a + k * 1.26) * rr * .42, sy + math.sin(a + k * 1.26) * rr * .42)], w=2, fill=(80, 84, 90))
    # snow on the roof
    P.quad(d, c, [(x0, y1 + .01, z0), (x1, y1 + .01, z0), (x1, y1 + .01, z1), (x0, y1 + .01, z1)], (236, 240, 250), w=1.4)


SETS = {"bus": (bus, None, bus_top), "busout": (busout, None)}
WORLD = {"bus": bcam}
LIGHTS = {"bus": actor_light}
