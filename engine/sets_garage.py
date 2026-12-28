"""'Open Me' (ep030): the mall parking garage after closing, Nico's old car and the present nobody gave him. One 3D world.

World (metres, y up, floor y = 0, ceiling 2.7). One parking level (all four levels are built the same; `level` changes the
painted numbers and colours): the driving lane x -3.5..3.5 runs along z from the mall doors (wall z = -4) to the ramp down
(opening in the end wall z = 44, x -3.5..3.5, the ramp sinks to -2.7 by z = 52). Parking bays x -9.5..-3.5 and 3.5..9.5.
Pillars at x = +-3.8, z = 0, 8, ..., 40 with the level number painted round them. Fluorescent tubes over the lane.
Level 1 adds the exit: a barrier arm across the lane at z = 38 (`gate` 0 down .. 1 up), the empty pay booth, and the street
in the snow seen through the opening.

Set `garage`: camera ex ey ez / tx ty tz (or pitch, yaw) / F, or `incar` = {"ox", "oy", "oz", "yaw", "pitch", "F"} = a camera
fixed to Nico's car (car coords: x right, y up, z forward; driver's eyes at (-.37, 1.12, .05)).
  level 1..4     car = {"x", "z", "yaw", "lights" 0..1, "brake" 0..1, "door" 0..1 (rear left door open)}  (yaw 0 = facing +z)
  gift = {"x", "z"} on the floor or {"seat": 1} on the back seat; "lid" 0..1, "jolt" (a shake), "fingers" 0..1, "open" 0..1
         (lid off, paper torn, empty), "s" size factor, "carry": [x, y, z] held in the air
  driver = Nico's params when he sits at the wheel (pose, eyes, look, shiver, face, hands "wheel");
  thing  = the thing in the back seat (see chars_gift.giftthing: "rise", "lean", "smile", "wrap", "lunge", ...)
  flick 0..1 (one tube stutters), dark 0..1 (tubes off), cars = parked cars on/off, mirror = draw the rear-view mirror frame
Top layer: nothing. Mirror: use the shot's `inset` with "flip": true and the same set seen from `incar` = the mirror.
Full-screen sets: `gtag` (the tag on the present: `text`), `gpaper` (the wrapping paper; `faces` 0..1 = the snowflakes turn
out to be tiny smiling faces as the camera pushes in, `zoom`).
"""
import math
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, lerp
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props

CEIL = 2.7
LANE = 3.5
PILLARS_X = (-3.8, 3.8)
PILLARS_Z = (0, 8, 16, 24, 32, 40)
LEVELC = {4: (60, 120, 210), 3: (60, 170, 90), 2: (230, 190, 40), 1: (210, 60, 50)}
CONC = (150, 150, 146)
FLOORC = (112, 114, 116)
GIFT = (190, 36, 44)
RIBBON = (240, 200, 70)
CARC = (60, 120, 128)   # Nico's old teal hatchback
SEAT = (50, 52, 60)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def car_tf(kw):
    c = kw.get("car") or {}
    return c.get("x", 0.0), c.get("z", 0.0), math.radians(c.get("yaw", 0.0))


def to_world(kw, lx, ly, lz):
    cx, cz, a = car_tf(kw)
    return (cx + lx * math.cos(a) + lz * math.sin(a), ly, cz - lx * math.sin(a) + lz * math.cos(a))


def gcam(kw):
    ic = kw.get("incar")
    if ic:
        cx, cz, a = car_tf(kw)
        e = to_world(kw, ic.get("ox", -.37), ic.get("oy", 1.38), ic.get("oz", .05))
        return Proj(e, pitch=ic.get("pitch", 4.0), yaw=math.degrees(a) + ic.get("yaw", 0.0), F=ic.get("F", 520))
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 0.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.0), kw.get("tz", 10.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def _tubes(kw, t):
    dk = 1 - kw.get("dark", 0.0)
    out = []
    for i, z in enumerate(range(-2, 44, 4)):
        for x in (-1.6, 1.6):
            k = dk
            if kw.get("flick") and i == int(kw.get("flick_i", 6)) and x < 0:
                k *= .35 + .65 * (math.sin(t * 37) > .2) * (math.sin(t * 5.3) > -.4)
            if kw.get("off_from") is not None and z >= kw["off_from"]:
                k = 0.0
            out.append((x, z, k))
    return out


def light(kw, t=0.0):
    L = [(x, CEIL - .1, z, .42 * k, (1.0, 1.04, .98), 3.2) for x, z, k in _tubes(kw, t)]
    car = kw.get("car")
    if car and car.get("lights", 0) > 0:
        for side in (-.55, .55):
            q = to_world(kw, side, .6, 4.5)
            L.append((q[0], q[1], q[2], .7 * car["lights"], (1.1, 1.05, .9), 3.0))
        if car.get("brake", 0) > 0:
            q = to_world(kw, 0, .7, -2.6)
            L.append((q[0], q[1], q[2], .5 * car["brake"], (1.3, .3, .25), 1.6))
    if kw.get("level") == 1:
        L.append((0.0, 3.0, 45.0, .5, (.7, .8, 1.1), 4.0))
    return Lamps((.14, .15, .18), L)


def actor_light(kw):
    L = light(kw)
    return lambda x, y, z: L.mul(x, y, z)


# ------------------------------------------------------------------ the garage
def _shell(P, d, c, L, kw, t):
    lv = kw.get("level", 4)
    col = LEVELC.get(lv, LEVELC[4])

    def fl(u, v):
        return FLOORC if int(u / 2) % 2 or int(v / 2) % 2 else shade(FLOORC, .97)
    rect(d, c, -900, -1500, W + 900, H + 1500, fill=(18, 18, 22), w=0)
    _grid(P, d, c, L, FLOORC, "y", 0, -10, 10, -4, 44, 10, 24, pat=fl)
    _grid(P, d, c, L, shade(CONC, .92), "y", CEIL, -10, 10, -4, 44, 10, 24)
    # walls
    holes = [(-LANE, LANE, 0, CEIL)]
    _grid(P, d, c, L, CONC, "z", 44, -10, 10, 0, CEIL, 10, 2, holes=holes)
    _grid(P, d, c, L, CONC, "x", -10, -4, 44, 0, CEIL, 24, 2)
    _grid(P, d, c, L, CONC, "x", 10, -4, 44, 0, CEIL, 24, 2)
    _grid(P, d, c, L, CONC, "z", -4, -10, 10, 0, CEIL, 10, 2, holes=[(-1.5, 1.5, 0, 2.3)] if lv == 4 else [])
    # coloured stripe along the walls at eye height: the level's colour
    for xx in (-9.99, 9.99):
        _q(P, d, c, L, [(xx, 1.0, -4), (xx, 1.0, 44), (xx, 1.3, 44), (xx, 1.3, -4)], col, w=0)
    _q(P, d, c, L, [(-10, 1.0, 43.99), (-LANE, 1.0, 43.99), (-LANE, 1.3, 43.99), (-10, 1.3, 43.99)], col, w=0)
    _q(P, d, c, L, [(LANE, 1.0, 43.99), (10, 1.0, 43.99), (10, 1.3, 43.99), (LANE, 1.3, 43.99)], col, w=0)
    if lv == 4:  # the mall doors (glass, lit, locked)
        _q(P, d, c, None, [(-1.5, 0, -3.99), (1.5, 0, -3.99), (1.5, 2.3, -3.99), (-1.5, 2.3, -3.99)], (160, 170, 150), w=2)
        P.seg(d, c, (0, 0, -3.98), (0, 2.3, -3.98), w=2, fill=OUT)
        q = (0, 2.55, -3.98)
        if P.depth(*q) > .5:
            sp = [P.p(-1.4, 2.4, -3.98), P.p(1.4, 2.65, -3.98)]
            props.fit_text(d, c, "MALL ENTRANCE", sp[0][0], sp[1][1], sp[1][0], sp[0][1], color=(230, 230, 220), max_px=60)
    # painted bay lines + the lane arrows
    for side in (-1, 1):
        for i in range(13):
            z = -3 + i * 3.6
            a, b = (side * LANE, .004, z), (side * 9.5, .004, z)
            if P.depth(*a) > .1 or P.depth(*b) > .1:
                if P.depth(*a) > .1 and P.depth(*b) > .1:
                    P.seg(d, c, a, b, w=max(1.0, P.F * .06 / max(1, min(P.depth(*a), P.depth(*b)))), fill=L.tone((230, 226, 200), *a))
    for z in (6, 20, 34):
        pts = [(-.25, .005, z), (.25, .005, z), (.25, .005, z + 1.4), (.6, .005, z + 1.4), (0, .005, z + 2.2), (-.6, .005, z + 1.4), (-.25, .005, z + 1.4)]
        if all(P.depth(*q) > .1 for q in pts):
            P.quad(d, c, pts, L.tone((220, 220, 210), 0, 0, z + 1), w=0)
    # the ramp down beyond the end wall
    if P.pos[2] < 44:
        _q(P, d, c, None, [(-LANE, 0, 44), (LANE, 0, 44), (LANE, -2.7, 52), (-LANE, -2.7, 52)], (60, 62, 66), w=1)
        for xx in (-LANE, LANE):
            _q(P, d, c, None, [(xx, 0, 44), (xx, -2.7, 52), (xx, CEIL - 2.7, 52), (xx, CEIL, 44)], (40, 40, 44), w=1)
        _q(P, d, c, None, [(-LANE, CEIL, 44), (LANE, CEIL, 44), (LANE, 0, 52), (-LANE, 0, 52)], (30, 30, 34), w=1)
        if lv == 1:  # the street outside the exit, in the snow
            _q(P, d, c, None, [(-LANE, 0, 44.02), (LANE, 0, 44.02), (LANE, CEIL, 44.02), (-LANE, CEIL, 44.02)], (60, 70, 100), w=1)
            _q(P, d, c, None, [(-LANE, 0, 44.03), (LANE, 0, 44.03), (LANE, .7, 44.03), (-LANE, .7, 44.03)], (210, 216, 236), w=0)
            for i in range(60):
                x = -3.3 + _h(i, 1) * 6.6
                y = (_h(i, 2) * 2.7 - t * .5) % 2.7
                q = (x, y, 44.04)
                if P.depth(*q) > .5:
                    circ(d, c, *P.p(*q), max(.8, P.F * .015 / P.depth(*q)), fill=(230, 236, 250), w=0)
    # ceiling beams across
    for z in range(0, 44, 8):
        _box(P, d, c, L, -10, CEIL - .35, z - .2, 10, CEIL, z + .2, shade(CONC, .85), w=1.2)


def _pillar(P, d, c, L, x, z, lv):
    col = LEVELC.get(lv, LEVELC[4])
    _box(P, d, c, L, x - .3, 0, z - .3, x + .3, CEIL, z + .3, CONC, w=1.4)
    _box(P, d, c, L, x - .305, .9, z - .305, x + .305, 1.9, z + .305, col, w=1.2)
    # the big number on the side facing the lane (and the side facing the camera's z)
    for (nx, nz) in ((-1 if x > 0 else 1, 0), (0, -1)):
        fx, fz = x + nx * .31, z + nz * .31
        if (P.pos[0] - fx) * nx + (P.pos[2] - fz) * nz <= 0:
            continue
        q = (fx, 1.4, fz)
        if P.depth(*q) < .4:
            continue
        sx, sy = P.p(*q)
        r = P.F * .26 / P.depth(*q)
        k = abs(nx * (P.pos[0] - fx) + nz * (P.pos[2] - fz)) / max(.1, math.dist((P.pos[0], P.pos[2]), (fx, fz)))
        ell(d, c, sx, sy, r * max(.25, k), r, fill=(244, 244, 236), w=max(1.0, r * .06))
        if k > .45:
            props.fit_text(d, c, str(lv), sx - r * k * .8, sy - r * .8, sx + r * k * .8, sy + r * .85, color=OUT, max_px=r * 1.5)


def _tube(P, d, c, x, z, k):
    a, b = (x, CEIL - .37, z - .6), (x, CEIL - .37, z + .6)
    if P.depth(*a) < .2 and P.depth(*b) < .2:
        return
    if P.depth(*a) < .2 or P.depth(*b) < .2:
        return
    w_ = max(1.5, P.F * .08 / max(.5, min(P.depth(*a), P.depth(*b))))
    P.seg(d, c, a, b, w=w_ + 3, fill=(40, 40, 44))
    P.seg(d, c, a, b, w=w_, fill=mix((90, 92, 96), (250, 252, 240), k))
    if k > .05:
        mx, my = P.p(x, CEIL - .37, z)
        glow(d, c, [P.p(*a), P.p(*b)] + [P.p(x, CEIL - .2, z)], col=(240, 250, 230), alpha=0, blur=1)
        glow(d, c, circle=(mx, my, P.F * .5 / max(.5, P.depth(x, CEIL, z))), col=(230, 240, 220), alpha=.12 * k, blur=P.F * .2 / max(.5, P.depth(x, CEIL, z)))


def _parked(P, d, c, L, x, z, yaw, col):
    _carbody(P, d, c, L, {"x": x, "z": z, "yaw": yaw}, col, interior=False)


def _gate(P, d, c, L, kw):
    g = kw.get("gate", 0.0)
    _box(P, d, c, L, -3.4, 0, 37.85, -3.1, 1.1, 38.15, (200, 196, 60), w=1.2)
    a = math.radians(80 * g)
    tip = (-3.25 + math.cos(a) * 6.4, 1.0 + math.sin(a) * 6.4, 38.0)
    P.seg(d, c, (-3.25, 1.0, 38.0), tip, w=max(2, P.F * .1 / max(1, P.depth(0, 1, 38))) + 3, fill=OUT)
    for i in range(8):
        u0, u1 = i / 8, (i + 1) / 8
        p0 = (-3.25 + (tip[0] + 3.25) * u0, 1.0 + (tip[1] - 1.0) * u0, 38.0)
        p1 = (-3.25 + (tip[0] + 3.25) * u1, 1.0 + (tip[1] - 1.0) * u1, 38.0)
        P.seg(d, c, p0, p1, w=max(2, P.F * .1 / max(1, P.depth(0, 1, 38))), fill=L.tone((230, 50, 40) if i % 2 else (240, 240, 236), *p0))
    # the ticket machine
    _box(P, d, c, L, -3.0, 0, 36.6, -2.7, 1.3, 36.9, (70, 74, 84), w=1.2)
    q = (-2.69, 1.05, 36.75)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .08 / P.depth(*q)
        rect(d, c, sx - r, sy - r * .6, sx + r, sy + r * .6, fill=(120, 200, 140), w=1)


def _booth(P, d, c, L, kw):
    x0, x1, z0, z1 = -6.4, -4.2, 35.8, 38.2
    _box(P, d, c, L, x0, 0, z0, x1, 1.0, z1, (180, 176, 170), w=1.4)
    _box(P, d, c, L, x0, 2.2, z0, x1, 2.4, z1, (180, 176, 170), w=1.4)
    for (a, b) in (((x1, 1.0, z0), (x1, 2.2, z1)),):
        _q(P, d, c, None, [(x1 + .01, 1.0, z0), (x1 + .01, 1.0, z1), (x1 + .01, 2.2, z1), (x1 + .01, 2.2, z0)], (40, 44, 52), w=1.4)
    # an empty stool and a dark screen inside
    q = (x1 + .02, 1.5, 37.0)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .2 / P.depth(*q)
        rect(d, c, sx - r * .8, sy - r * .3, sx + r * .2, sy + r * .4, fill=(20, 22, 26), w=1)
    for zz in (z0, z1):
        P.seg(d, c, (x1, 1.0, zz), (x1, 2.2, zz), w=2, fill=(150, 146, 140))


# ------------------------------------------------------------------ cars
def _wheel(P, d, c, L, cen, ax, r=.33):
    pts = [(cen[0] + ax[0] * 0, cen[1] + math.sin(a) * r, cen[2] + math.cos(a) * r) for a in [i * math.pi / 10 for i in range(20)]]
    pts = [(cen[0], cen[1] + math.sin(a) * r, cen[2]) for a in []] or pts
    if all(P.depth(*q) > .1 for q in pts):
        P.quad(d, c, pts, (24, 24, 28), w=1.4)


def _carbody(P, d, c, L, car, col, interior=True, inside_fns=(), glass=True):
    """A small hatchback. car = {"x", "z", "yaw"}; local x right, z forward. Draws the shell faces that face the camera; the
    interior (seats, things inside) first so the shell and its glass are drawn over them."""
    cx, cz, a = car.get("x", 0), car.get("z", 0), math.radians(car.get("yaw", 0))
    ca, sa = math.cos(a), math.sin(a)

    def W_(lx, ly, lz):
        return (cx + lx * ca + lz * sa, ly, cz - lx * sa + lz * ca)
    lc = P.to_cam(*P.pos)
    # camera in car coords
    dx, dz = P.pos[0] - cx, P.pos[2] - cz
    cam_l = (dx * ca - dz * sa, P.pos[1], dx * sa + dz * ca)
    hw, tw = .86, .76
    # wheels (under everything, only the outer side shows)
    for (wx, wz) in ((-hw, 1.25), (hw, 1.25), (-hw, -1.25), (hw, -1.25)):
        if (cam_l[0] - wx) * wx > 0:
            q = [W_(wx * 1.01, .32 + math.sin(t_) * .32, wz + math.cos(t_) * .32) for t_ in [i * math.pi / 9 for i in range(18)]]
            if all(P.depth(*qq) > .1 for qq in q):
                P.quad(d, c, q, (24, 24, 28), w=1.4)
    if interior:
        for fn in inside_fns:
            fn()
    # lower body: a box y .3..1.0, z -1.95..1.95
    faces = []
    lo, hi, zb, zf = .3, 1.0, -1.95, 1.95
    box = {
        "L": ([(-hw, lo, zb), (-hw, lo, zf), (-hw, hi, zf), (-hw, hi, zb)], (-1, 0, 0), .8),
        "R": ([(hw, lo, zb), (hw, lo, zf), (hw, hi, zf), (hw, hi, zb)], (1, 0, 0), .8),
        "F": ([(-hw, lo, zf), (hw, lo, zf), (hw, hi, zf), (-hw, hi, zf)], (0, 0, 1), .95),
        "B": ([(-hw, lo, zb), (hw, lo, zb), (hw, hi, zb), (-hw, hi, zb)], (0, 0, -1), .95),
        "T": ([(-hw, hi, 1.0), (hw, hi, 1.0), (hw, hi, zf), (-hw, hi, zf)], (0, 1, 0), 1.1),
    }
    # cabin: trapezoid prism (glass on the sides, windscreen, rear window)
    cab_b, cab_f, top_b, top_f, ty = -1.85, 1.0, -1.55, .2, 1.82
    side = lambda sx: [(sx * hw, hi, cab_b), (sx * hw, hi, cab_f), (sx * tw, ty, top_f), (sx * tw, ty, top_b)]
    box["CL"] = (side(-1), (-1, .25, 0), .9)
    box["CR"] = (side(1), (1, .25, 0), .9)
    box["WS"] = ([(-hw, hi, cab_f), (hw, hi, cab_f), (tw, ty, top_f), (-tw, ty, top_f)], (0, .8, .6), 1.0)
    box["RW"] = ([(-hw, hi, cab_b), (hw, hi, cab_b), (tw, ty, top_b), (-tw, ty, top_b)], (0, .5, -.9), 1.0)
    box["RF"] = ([(-tw, ty, top_b), (tw, ty, top_b), (tw, ty, top_f), (-tw, ty, top_f)], (0, 1, 0), 1.12)
    vis = []
    for k_, (pts, n, sh) in box.items():
        m = [sum(q[i] for q in pts) / 4 for i in range(3)]
        v = (cam_l[0] - m[0], cam_l[1] - m[1], cam_l[2] - m[2])
        if v[0] * n[0] + v[1] * n[1] + v[2] * n[2] > 0:
            vis.append((P.depth(*W_(*m)), k_, pts, sh))
    for _, k_, pts, sh in sorted(vis, key=lambda v: -v[0]):
        wp = [W_(*q) for q in pts]
        if k_ in ("CL", "CR", "WS", "RW"):
            # body-coloured frame round the glass (a ring: the glass in the middle stays see-through)
            m = [sum(q[i] for q in pts) / 4 for i in range(3)]
            inner = [(m[0] + (q[0] - m[0]) * .86, m[1] + (q[1] - m[1]) * .8, m[2] + (q[2] - m[2]) * .9) for q in pts]
            ftone = L.tone(shade(col, sh * .9), *wp[0])
            for i in range(4):
                j = (i + 1) % 4
                ring = [wp[i], wp[j], W_(*inner[j]), W_(*inner[i])]
                if all(P.depth(*x) > .05 for x in ring):
                    P.quad(d, c, ring, ftone, w=0)
            if all(P.depth(*x) > .05 for x in wp):
                sp_ = [P.p(*x) for x in wp]
                line(d, c, sp_ + [sp_[0]], w=1.6, fill=OUT)
            if k_ in ("CL", "CR"):  # the B-pillar splits the side glass
                gl = [W_(*q) for q in inner]
                if glass:
                    _glass(P, d, c, gl, L)
                else:
                    _cut(P, d, c, gl)
                sxx = -hw if k_ == "CL" else hw
                P.seg(d, c, W_(sxx * 1.0, hi, .05), W_(sxx * tw / hw * 1.0, ty, -.05), w=max(2, P.F * .07 / max(.4, P.depth(*W_(sxx, 1.2, 0)))), fill=L.tone(shade(col, .7), *W_(sxx, 1.2, 0)))
            else:
                gl = [W_(*q) for q in inner]
                if glass:
                    _glass(P, d, c, gl, L)
                else:
                    _cut(P, d, c, gl)
        else:
            P.quad(d, c, wp, L.tone(shade(col, sh), *wp[0]), w=1.6)
            if k_ == "B":  # tail lights + plate
                for sx in (-1, 1):
                    q = [W_(sx * .62, .72, zb - .01), W_(sx * .8, .72, zb - .01), W_(sx * .8, .9, zb - .01), W_(sx * .62, .9, zb - .01)]
                    br = car.get("brake", 0)
                    P.quad(d, c, q, mix((120, 20, 20), (255, 60, 50), max(.35, br)), w=1)
                    if br > .05 or car.get("lights", 0) > 0:
                        s0 = P.p(*W_(sx * .71, .81, zb - .05))
                        glow(d, c, circle=(s0[0], s0[1], P.F * .25 / max(.5, P.depth(*W_(0, .8, zb)))), col=(255, 40, 30), alpha=.25 + .3 * br, blur=4)
                q = [W_(-.25, .45, zb - .01), W_(.25, .45, zb - .01), W_(.25, .6, zb - .01), W_(-.25, .6, zb - .01)]
                P.quad(d, c, q, (230, 230, 220), w=1)
            if k_ == "F":
                for sx in (-1, 1):
                    q = [W_(sx * .55, .72, zf + .01), W_(sx * .8, .72, zf + .01), W_(sx * .8, .86, zf + .01), W_(sx * .55, .86, zf + .01)]
                    P.quad(d, c, q, mix((150, 150, 140), (255, 250, 220), car.get("lights", 0)), w=1)
                    if car.get("lights", 0) > 0:
                        s0 = P.p(*W_(sx * .67, .79, zf + .05))
                        rr = P.F * .35 / max(.5, P.depth(*W_(0, .8, zf)))
                        glow(d, c, circle=(s0[0], s0[1], rr), col=(255, 250, 220), alpha=.28 * car["lights"], blur=rr * .4)
            if k_ in ("L", "R"):  # door seams and handles
                sx = -hw if k_ == "L" else hw
                for zz in (.05, -1.0):
                    P.seg(d, c, W_(sx * 1.002, lo + .05, zz), W_(sx * 1.002, hi, zz), w=1.4, fill=OUT)
                    P.seg(d, c, W_(sx * 1.003, .85, zz + .3), W_(sx * 1.003, .85, zz + .5), w=2.5, fill=(30, 30, 34))


def _glass(P, d, c, pts, L):
    if all(P.depth(*q) > .1 for q in pts):
        sp = [P.p(*q) for q in pts]
        glow(d, c, sp, col=(70, 90, 110), alpha=.35, blur=0)
        glow(d, c, [sp[0], (sp[0][0] * .6 + sp[1][0] * .4, sp[0][1] * .6 + sp[1][1] * .4), (sp[3][0] * .7 + sp[2][0] * .3, sp[3][1] * .7 + sp[2][1] * .3), sp[3]],
             col=(220, 230, 240), alpha=.1, blur=2)
        line(d, c, sp + [sp[0]], w=1.6, fill=OUT)


def _cut(P, d, c, pts):
    if all(P.depth(*q) > .1 for q in pts):
        line(d, c, [P.p(*q) for q in pts] + [P.p(*pts[0])], w=1.6, fill=OUT)


def _interior(P, d, c, L, kw, t, cam_inside):
    """Seats, dashboard, wheel, the present on the back seat, Nico and the thing: depth-sorted together."""
    car = kw.get("car") or {}
    Li = Lamps((.2, .21, .25), [(q[0], q[1], q[2], q[3], q[4], q[5]) for q in light(kw, t).lamps])

    def W_(lx, ly, lz):
        return to_world(kw, lx, ly, lz)

    def bx(x0, y0, z0, x1, y1, z1, col, w=1.4):
        # an axis-aligned box in car coords, drawn as world quads (faces towards the camera)
        cs = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)]
        fs = [((0, 1, 2, 3), (0, 0, -1), 1.0), ((5, 4, 7, 6), (0, 0, 1), .9), ((4, 0, 3, 7), (-1, 0, 0), .8), ((1, 5, 6, 2), (1, 0, 0), .8),
              ((3, 2, 6, 7), (0, 1, 0), 1.1), ((4, 5, 1, 0), (0, -1, 0), .6)]
        cx_, cz_, a = car_tf(kw)
        dxp, dzp = P.pos[0] - cx_, P.pos[2] - cz_
        cl = (dxp * math.cos(a) - dzp * math.sin(a), P.pos[1], dxp * math.sin(a) + dzp * math.cos(a))
        vis = []
        for idx, n, sh in fs:
            m = [sum(cs[i][j] for i in idx) / 4 for j in range(3)]
            if (cl[0] - m[0]) * n[0] + (cl[1] - m[1]) * n[1] + (cl[2] - m[2]) * n[2] > 0:
                vis.append((P.depth(*W_(*m)), [W_(*cs[i]) for i in idx], sh))
        for _, q, sh in sorted(vis, key=lambda v: -v[0]):
            if all(P.depth(*qq) > .03 for qq in q):
                P.quad(d, c, q, Li.tone(shade(col, sh), *q[0]), w=w)
    items = []
    # floor, back of the cabin
    items.append((1e3 + 1, lambda: _q(P, d, c, Li, [W_(-.8, .4, -1.9), W_(.8, .4, -1.9), W_(.8, .4, 1.4), W_(-.8, .4, 1.4)], (40, 40, 44), w=0)))
    # rear bench (seat + back)
    items.append((P.depth(*W_(0, .6, -.95)), lambda: bx(-.78, .4, -1.2, .78, .62, -.55, SEAT)))
    items.append((P.depth(*W_(0, .95, -1.28)), lambda: bx(-.78, .62, -1.35, .78, 1.4, -1.15, shade(SEAT, .95))))
    # front seats
    for sx in (-1, 1):
        x0, x1 = (sx * .12, sx * .7) if sx > 0 else (-.7, -.12)
        items.append((P.depth(*W_(sx * .4, .55, .15)), lambda x0=x0, x1=x1: bx(x0, .4, -.05, x1, .62, .5, SEAT)))
        items.append((P.depth(*W_(sx * .4, 1.0, -.12)), lambda x0=x0, x1=x1: bx(x0, .62, -.2, x1, 1.3, -.04, shade(SEAT, 1.05))))
        items.append((P.depth(*W_(sx * .4, 1.42, -.16)), lambda x0=x0, x1=x1: bx(x0 + .12 * (1 if x0 < 0 else 1), 1.32, -.2, x1 - .12, 1.5, -.08, shade(SEAT, 1.1))))
    # dashboard + steering wheel
    items.append((P.depth(*W_(0, .9, 1.15)), lambda: bx(-.84, .7, .95, .84, 1.0, 1.35, (34, 34, 38))))
    items.append((P.depth(*W_(-.37, 1.0, .72)) - .05, lambda: _wheel_ring(P, d, c, W_, Li)))
    if kw.get("mirror", True) and not cam_inside:
        pass
    g = kw.get("gift")
    if g and g.get("seat"):
        items.append((P.depth(*W_(.05, .8, -.9)), lambda: gift(P, d, c, Li, t, dict(g, wp=W_(.05, .62, -.88), yaw=math.degrees(car_tf(kw)[2]) + 8))))
    dr = kw.get("driver")
    if dr:
        items.append((P.depth(*W_(-.37, 1.0, -.05)) - .35, lambda: _driver(P, d, c, Li, t, W_, dr)))
    th = kw.get("thing")
    if th:
        from .chars_gift import giftthing
        items.append((P.depth(*W_(th.get("lx", .1), 1.0, th.get("lz", -.95))) + th.get("zbias", 0), lambda: giftthing(P, d, c, Li, t, W_, th)))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def _wheel_ring(P, d, c, W_, L):
    cen = (-.37, 1.0, .78)
    pts = []
    for i in range(24):
        a = i / 24 * 2 * math.pi
        pts.append(W_(cen[0] + math.cos(a) * .19, cen[1] + math.sin(a) * .19 * .9, cen[2] - math.sin(a) * .19 * .35))
    if all(P.depth(*q) > .05 for q in pts):
        sp = [P.p(*q) for q in pts]
        dep = P.depth(*W_(*cen))
        line(d, c, sp + [sp[0]], w=max(2, P.F * .035 / dep) + 3, fill=OUT)
        line(d, c, sp + [sp[0]], w=max(2, P.F * .035 / dep), fill=(44, 44, 50))
        P.seg(d, c, W_(*cen), W_(cen[0], cen[1] - .17, cen[2] + .06), w=max(2, P.F * .03 / dep), fill=(44, 44, 50))
        P.seg(d, c, W_(cen[0], cen[1], cen[2] + .02), W_(cen[0], .85, 1.05), w=max(2, P.F * .05 / dep), fill=(30, 30, 34))


def _driver(P, d, c, L, t, W_, dr):
    """Nico at the wheel, drawn with the usual person() at his seat; the camera decides face/side from where it is."""
    from . import characters as ch
    hip = W_(-.37, .62, .12)
    if P.depth(*hip) < .1:
        return
    (x, y), k = P.place(hip[0], hip[2], Y=hip[1] - .47 * .85)
    k = P.F / (max(P.depth(hip[0], hip[1] + .5, hip[2]), .1) * 200)
    kw = dict(dr)
    tint = L.mul(hip[0], 1.1, hip[2])
    face = kw.pop("face", 0)
    a = dict(who="nico", x=x, y=y, s=k * kw.pop("s", .85), face=face, tint=tint, sit_knee=kw.pop("sit_knee", 40), sit_foot=kw.pop("sit_foot", 140), **kw)
    from .scene import draw_actor
    draw_actor(d, c, a, t, 0.0)


def gift(P, d, c, L, t, g):
    """The present: a box ~.46 x .34 x .46 m in red paper with a gold ribbon and bow. g: wp (world point of its base centre), yaw,
    s, lid 0..1 (lifted on its back edge), fingers 0..1 (grey fingertips over the rim), open 0..1 (lid off, paper torn, empty), jolt."""
    s = g.get("s", 1.0)
    bx, by, bz = g["wp"]
    jo = g.get("jolt", 0.0)
    by += abs(math.sin(t * 40)) * .02 * jo
    a = math.radians(g.get("yaw", 0.0) + math.sin(t * 33) * 4 * jo)
    hx, hz, hh = .23 * s, .23 * s, .34 * s
    ca, sa = math.cos(a), math.sin(a)

    def Wp(lx, ly, lz):
        return (bx + lx * ca + lz * sa, by + ly, bz - lx * sa + lz * ca)
    opn = g.get("open", 0.0)
    cs = [(-hx, 0, -hz), (hx, 0, -hz), (hx, hh, -hz), (-hx, hh, -hz), (-hx, 0, hz), (hx, 0, hz), (hx, hh, hz), (-hx, hh, hz)]
    fs = [((0, 1, 2, 3), (0, 0, -1), 1.0), ((5, 4, 7, 6), (0, 0, 1), .9), ((4, 0, 3, 7), (-1, 0, 0), .8), ((1, 5, 6, 2), (1, 0, 0), .8)]
    camv = P.pos
    vis = []
    for idx, n, sh in fs:
        m = [sum(cs[i][j] for i in idx) / 4 for j in range(3)]
        wm = Wp(*m)
        wn = (n[0] * ca + n[2] * sa, n[1], -n[0] * sa + n[2] * ca)
        if (camv[0] - wm[0]) * wn[0] + (camv[1] - wm[1]) * wn[1] + (camv[2] - wm[2]) * wn[2] > 0:
            vis.append((P.depth(*wm), idx, sh, m))
    # the dark inside first if it is open (seen over the rim)
    top = [Wp(*cs[i]) for i in (3, 2, 6, 7)]
    if all(P.depth(*q) > .05 for q in top):
        if opn > 0 or g.get("lid", 0) > .05:
            P.quad(d, c, top, (14, 10, 12), w=1.2)
    for _, idx, sh, m in sorted(vis, key=lambda v: -v[0]):
        q = [Wp(*cs[i]) for i in idx]
        if not all(P.depth(*qq) > .05 for qq in q):
            continue
        P.quad(d, c, q, L.tone(shade(GIFT, sh), *Wp(*m)), w=1.6)
        # little white snowflakes printed on the paper
        for j in range(6):
            u, v = .2 + .6 * _h(j + idx[0], 3), .15 + .7 * _h(j + idx[0], 4)
            p0 = [q[0][i] + (q[1][i] - q[0][i]) * u + (q[3][i] - q[0][i]) * v for i in range(3)]
            if P.depth(*p0) > .05:
                sx, sy = P.p(*p0)
                r = max(.8, P.F * .012 * s / P.depth(*p0))
                circ(d, c, sx, sy, r, fill=L.tone((240, 236, 230), *p0), w=0)
        # the ribbon down the middle of the face
        if opn < .5:
            mid = [[q[0][i] + (q[1][i] - q[0][i]) * u for i in range(3)] for u in (.44, .56)]
            midt = [[q[3][i] + (q[2][i] - q[3][i]) * u for i in range(3)] for u in (.44, .56)]
            P.quad(d, c, [mid[0], mid[1], midt[1], midt[0]], L.tone(RIBBON, *Wp(*m)), w=1.0)
        else:  # torn paper: a ragged white tear on it
            pc = [sum(qq[i] for qq in q) / 4 for i in range(3)]
            if P.depth(*pc) > .05:
                sx, sy = P.p(*pc)
                r = P.F * .09 * s / P.depth(*pc)
                poly(d, c, [(sx - r, sy - r * .2), (sx - r * .3, sy - r * .7), (sx + r * .2, sy - r * .3), (sx + r * .9, sy - r * .8), (sx + r * .6, sy + r * .5),
                            (sx - r * .1, sy + r * .2), (sx - r * .7, sy + r * .6)], L.tone((200, 190, 170), *pc), w=1.2)
    # fingers over the front rim (they come up from inside)
    fk = g.get("fingers", 0.0)
    lid = g.get("lid", 0.0)
    if fk > 0:
        from .chars_gift import rim_fingers
        rim_fingers(P, d, c, L, t, Wp, hx, hh, hz, fk)
    # the lid: on top (lid 0), lifted at the front and hinged at the back edge (lid 1 ~ 35 degrees), or off (open)
    if opn > .5:
        lp = Wp(hx + .25 * s, 0, -hz - .1 * s)
        _lid(P, d, c, L, t, lambda lx, ly, lz: (lp[0] + lx, lp[1] + ly, lp[2] + lz), hx, hz, 0.0, s, flat=True)
        return
    ang = math.radians(38 * lid)

    def Wl(lx, ly, lz):  # lid coords: hinge along the back edge (z = -hz, y = hh)
        zz = -hz + (lz + hz) * math.cos(ang)
        yy = hh + (lz + hz) * math.sin(ang) + ly
        return Wp(lx, yy, zz)
    _lid(P, d, c, L, t, Wl, hx, hz, ang, s)


def _lid(P, d, c, L, t, Wl, hx, hz, ang, s, flat=False):
    e = .02 * s
    th = .06 * s
    cs = [(-hx - e, 0, -hz - e), (hx + e, 0, -hz - e), (hx + e, 0, hz + e), (-hx - e, 0, hz + e)]
    top = [Wl(x, th, z) for x, _, z in cs]
    if not all(P.depth(*q) > .05 for q in top):
        return
    # rim sides facing the camera
    for i in range(4):
        a, b = cs[i], cs[(i + 1) % 4]
        q = [Wl(a[0], 0, a[2]), Wl(b[0], 0, b[2]), Wl(b[0], th, b[2]), Wl(a[0], th, a[2])]
        m = [sum(v[j] for v in q) / 4 for j in range(3)]
        mi = Wl((a[0] + b[0]) / 2, th / 2, (a[2] + b[2]) / 2)
        ctr = Wl(0, th / 2, 0)
        out = (mi[0] - ctr[0], mi[1] - ctr[1], mi[2] - ctr[2])
        if (P.pos[0] - mi[0]) * out[0] + (P.pos[1] - mi[1]) * out[1] + (P.pos[2] - mi[2]) * out[2] > 0:
            P.quad(d, c, q, L.tone(shade(GIFT, .85), *m), w=1.4)
    up = Wl(0, th + .1, 0)
    ctr = Wl(0, th, 0)
    facing_up = (P.pos[0] - ctr[0]) * (up[0] - ctr[0]) + (P.pos[1] - ctr[1]) * (up[1] - ctr[1]) + (P.pos[2] - ctr[2]) * (up[2] - ctr[2]) > 0
    if facing_up:
        P.quad(d, c, top, L.tone(shade(GIFT, 1.1), *ctr), w=1.6)
        for (a0, a1, b0, b1) in ((-.12 * hx, .12 * hx, -hz - e, hz + e), (-hx - e, hx + e, -.12 * hz, .12 * hz)):
            q = [Wl(a0, th + .002, b0), Wl(a1, th + .002, b0), Wl(a1, th + .002, b1), Wl(a0, th + .002, b1)]
            P.quad(d, c, q, L.tone(RIBBON, *ctr), w=1.0)
    # the bow
    if not flat or True:
        bc = Wl(0, th + .04 * s, 0)
        if P.depth(*bc) > .05:
            sx, sy = P.p(*bc)
            r = P.F * .07 * s / P.depth(*bc)
            col = L.tone(RIBBON, *bc)
            for sgn in (-1, 1):
                poly(d, c, [(sx, sy), (sx + sgn * r * 1.3, sy - r * .9), (sx + sgn * r * 1.5, sy + r * .1), (sx + sgn * r * .3, sy + r * .2)], col, w=1.4)
                poly(d, c, [(sx, sy), (sx + sgn * r * .5, sy + r * 1.2), (sx + sgn * r * .9, sy + r * 1.1)], shade(col, .9), w=1.2)
            circ(d, c, sx, sy, r * .3, fill=col, w=1.2)


# ------------------------------------------------------------------ the set
def garage(d, c, t=0.0, _cast=(), **kw):
    P = gcam(kw)
    L = light(kw, t)
    lv = kw.get("level", 4)
    _shell(P, d, c, L, kw, t)
    items = []
    for x in PILLARS_X:
        for z in PILLARS_Z:
            items.append((P.depth(x, 1.3, z), lambda x=x, z=z: _pillar(P, d, c, L, x, z, lv)))
    for x, z, k in _tubes(kw, t):
        items.append((P.depth(x, CEIL - .4, z) + .01, lambda x=x, z=z, k=k: _tube(P, d, c, x, z, k)))
    if kw.get("cars", True):
        rng = [(-6.5, 5.4, 90, (150, 150, 156)), (6.5, 30.6, -90, (110, 30, 36)), (-6.5, 37.8, 90, (96, 104, 132))]
        if lv != 4:
            rng += [(6.5, 9.0, -90, (200, 200, 196)), (-6.5, 16.2, 90, (90, 90, 40))]
        for (x, z, yw, col) in rng:
            if math.dist((x, z), (kw.get("car", {}).get("x", 99), kw.get("car", {}).get("z", 99))) < 2.5:
                continue
            items.append((P.depth(x, 1, z), lambda x=x, z=z, yw=yw, col=col: _parked(P, d, c, L, x, z, yw, col)))
    if lv == 1:
        items.append((P.depth(0, 1, 38), lambda: _gate(P, d, c, L, kw)))
        items.append((P.depth(-5.3, 1.2, 37), lambda: _booth(P, d, c, L, kw)))
    g = kw.get("gift")
    if g and not g.get("seat"):
        wp = g.get("carry") or (g.get("x", 0.0), 0.0, g.get("z", 24.0))
        items.append((P.depth(wp[0], wp[1] + .2, wp[2]), lambda: gift(P, d, c, L, t, dict(g, wp=tuple(wp)))))
    car = kw.get("car")
    ic = kw.get("incar")
    if ic and not (abs(ic.get("ox", -.37)) < .84 and .35 < ic.get("oy", 1.12) < 1.8 and -1.9 < ic.get("oz", .05) < 1.1):
        ic = None  # a camera fixed to the car but outside it (in front of the bonnet): draw the car normally
    if car and not ic:
        cen = to_world(kw, 0, .9, 0)
        items.append((P.depth(*cen), lambda: _carbody(P, d, c, L, car, CARC, inside_fns=[lambda: _interior(P, d, c, L, kw, t, False)])))
    for x, y, z, fn in _cast:
        items.append((P.depth(x, y + .9, z), fn))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if car and ic:
        _cabin_from_inside(P, d, c, L, kw, t)


def _cabin_from_inside(P, d, c, L, kw, t):
    """Camera inside the car: the interior, then the pillars / roof / door panels round the windows."""
    def W_(lx, ly, lz):
        return to_world(kw, lx, ly, lz)
    Li = Lamps((.18, .19, .22), light(kw, t).lamps)
    hw, tw, hi, ty = .86, .76, 1.0, 1.82
    dark = (34, 36, 42)

    def q(pts, col, w=1.4):
        wp = [W_(*p) for p in pts]
        if all(P.depth(*x) > .02 for x in wp):
            P.quad(d, c, wp, Li.tone(col, *wp[0]), w=w)
        else:
            P.quad(d, c, wp, Li.tone(col, *wp[0]), w=w)
    # roof lining
    q([(-tw, ty, -1.55), (tw, ty, -1.55), (tw, ty, .2), (-tw, ty, .2)], (120, 118, 112), 1.2)
    # A pillars, B pillars, C pillars
    for sx in (-1, 1):
        q([(sx * hw, hi, 1.0), (sx * (hw - .08), hi, 1.0), (sx * (tw - .08), ty, .2), (sx * tw, ty, .2)], dark)
        q([(sx * hw, hi, .1), (sx * hw, hi, -.05), (sx * tw, ty, -.1), (sx * tw, ty, .05)], dark)
        q([(sx * hw, hi, -1.6), (sx * hw, hi, -1.85), (sx * tw, ty, -1.55), (sx * tw, ty, -1.3)], dark)
        # door panels below the windows
        q([(sx * hw, .4, 1.0), (sx * hw, .4, -1.85), (sx * hw, hi, -1.85), (sx * hw, hi, 1.0)], (60, 62, 70), 1.4)
    _interior(P, d, c, L, kw, t, True)
    # rear-view mirror on its stem (not when the camera is the mirror itself)
    if kw.get("mirror", True) and math.dist(P.pos, W_(0, 1.62, .55)) > .45:
        m = W_(0, 1.62, .55)
        if P.depth(*m) > .05:
            P.seg(d, c, W_(0, 1.82, .4), m, w=max(2, P.F * .02 / P.depth(*m)), fill=(30, 30, 34))
            a = [W_(-.14, 1.57, .56), W_(.14, 1.57, .56), W_(.14, 1.67, .55), W_(-.14, 1.67, .55)]
            if all(P.depth(*x) > .05 for x in a):
                P.quad(d, c, a, (30, 30, 34), w=1.6)
                inner = [W_(-.125, 1.58, .555), W_(.125, 1.58, .555), W_(.125, 1.66, .548), W_(-.125, 1.66, .548)]
                P.quad(d, c, inner, (60, 70, 84), w=0)


def garage_front(d, c, t=0.0, **kw):
    """The rear-view mirror's frame over an inset (the mirror shot): mframe = [x0, y0, x1, y1] on screen."""
    mf = kw.get("mframe")
    if mf:
        x0, y0, x1, y1 = mf
        rrect(d, c, x0 - 14, y0 - 14, x1 + 14, y1 + 14, 26, fill=None, outline=(26, 26, 30), w=28)
        rrect(d, c, x0 - 26, y0 - 26, x1 + 26, y1 + 26, 34, fill=None, outline=OUT, w=4)
        rrect(d, c, x0, y0, x1, y1, 16, fill=None, outline=OUT, w=4)
        glow(d, c, [(x0 + 20, y0 + 10), (x0 + 120, y0 + 10), (x0 + 60, y1 - 10), (x0 + 10, y1 - 10)], col=(255, 255, 255), alpha=.06, blur=4)


# ------------------------------------------------------------------ full-screen inserts
def gtag(d, c, t=0.0, text="OPEN ME BEFORE YOU GET HOME", light_k=1.0, **kw):
    """The present's top, close: red paper, gold ribbon, and the little white tag tied to the bow."""
    rect(d, c, -200, -200, W + 200, H + 200, fill=shade(GIFT, .9), w=0)
    for i in range(40):
        x, y = _h(i, 1) * W, _h(i, 2) * H
        _flake(d, c, x, y, 16 + 8 * _h(i, 3), (236, 230, 226))
    rect(d, c, 300, -200, 420, H + 200, fill=RIBBON, w=4)
    rect(d, c, -200, 420, W + 200, 540, fill=RIBBON, w=4)
    for sgn in (-1, 1):
        poly(d, c, [(360, 480), (360 + sgn * 230, 330), (360 + sgn * 270, 520), (360 + sgn * 60, 520)], shade(RIBBON, 1.05), w=5)
    circ(d, c, 360, 480, 56, fill=RIBBON, w=5)
    # the string and the tag
    line(d, c, [(380, 510), (410, 640), (430, 720)], w=4, fill=(240, 236, 220))
    tag = [(250, 720), (590, 690), (620, 990), (290, 1030)]
    poly(d, c, [(x + 10, y + 14) for x, y in tag], (60, 14, 18), w=0)
    poly(d, c, tag, (246, 242, 228), w=5)
    circ(d, c, 430, 735, 12, fill=(200, 190, 170), w=3)
    props.fit_text(d, c, text, 300, 770, 590, 990, color=(40, 30, 34), max_px=54, bold=False)


def _flake(d, c, x, y, r, col, face=0.0):
    """A little printed snowflake; face 0..1 = it is really a tiny pale face with black eyes and a smile far too wide."""
    if face < .99:
        for k in range(3):
            a = k * math.pi / 3
            line(d, c, [(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], w=max(1, r * .18 * (1 - face)), fill=col)
    if face > 0:
        k = face
        ell(d, c, x, y, r * .62 * k, r * .78 * k, fill=mix(col, (214, 210, 204), k), w=max(1, r * .07) if k > .5 else 0)
        if k > .35:
            q = (k - .35) / .65
            for sx in (-1, 1):
                ell(d, c, x + sx * r * .22, y - r * .2, r * .12 * q + .4, r * .16 * q + .4, fill=(16, 12, 14), w=0)
            mw, mh = r * .42 * q, r * .2 * q
            pts = [(x + mw * math.cos(a), y + r * .18 + mh * math.sin(a)) for a in [math.pi * i / 10 for i in range(11)]]
            poly(d, c, [(x - mw, y + r * .18)] + pts, (30, 14, 18), w=0)
            for i in range(5):
                tx_ = x - mw * .8 + i * mw * .4
                rect(d, c, tx_ - mw * .08, y + r * .18, tx_ + mw * .08, y + r * .18 + mh * .35, fill=(240, 236, 224), w=0)


def gpaper(d, c, t=0.0, zoom=1.0, faces=0.0, ox=0.0, oy=0.0, **kw):
    """The wrapping paper filling the picture; the camera pushes in (zoom) and the snowflakes become faces."""
    rect(d, c, -200, -200, W + 200, H + 200, fill=GIFT, w=0)
    step = 120 * zoom
    r0 = 34 * zoom
    nx, ny = int(W / step) + 4, int(H / step) + 4
    cx, cy = W / 2 + ox, H / 2 + oy
    for i in range(-nx // 2 - 1, nx // 2 + 2):
        for j in range(-ny // 2 - 1, ny // 2 + 2):
            x = cx + i * step + (j % 2) * step / 2
            y = cy + j * step * .87
            if -r0 * 2 < x < W + r0 * 2 and -r0 * 2 < y < H + r0 * 2:
                _flake(d, c, x, y, r0, (240, 232, 226), face=faces)
    # the paper's light and a fold
    glow(d, c, [(-100, 0), (W + 100, 0), (W + 100, 300), (-100, 500)], col=(255, 220, 220), alpha=.06, blur=40)


SETS = {"garage": (garage, garage_front), "gtag": (gtag, None), "gpaper": (gpaper, None)}
WORLD = {"garage": gcam}
LIGHTS = {"garage": actor_light}
