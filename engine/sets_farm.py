"""Mr. Hale's sunflower farm (ep013): the field, the farmhouse with its porch, and the front room, in ONE 3D world.

World (metres, engine/proj.py): X across, Y up, Z along the dirt path. The path runs down the middle (X = 0) from the
barn (z = -20) through the field (z -15 .. 14.5) to the porch steps (z 16.4), the porch (floor y = 0.5, z 17 .. 19)
and the front room behind the front wall (z 19 .. 23.2, floor y = 0.5).

Set `farm`: the camera is always explicit and every value animates: ex ey ez (eye), tx ty tz (look-at point) or
pitch / yaw, F (focal length). pitch 90 = straight down, -90 = straight up.

Every sunflower is a real 3D head on a stem that faces a point of the world:
  hx hz [hy]    the point they face           h2x h2z [h2y]   the point they turn to
  turn 0..1     how far that turn has gone, spread 0..1 = how much later the last flowers start
  droop         pitch of the heads (degrees, negative = looking down), droop2 after the turn
  lean 0..1 (lx lz)  the stems bend towards that point     rx rz rk  something heavy shoving through them there
  clear [x0, z0, x1, z1, r]  no flowers along the camera's own track; near = last-resort lens distance
Light: lamps [[x, y, z, k], ...] warm lanterns, dawn 0..1 sunrise.
House: door 0..1, see_in (the room shows through the front window), glow (a lantern inside, from outside).
Actors with world coordinates (wx, wz, wy) are depth-sorted with the flowers, the posts and the furniture.
"""
import math, random
from .draw import OUT, W, H, rect, poly, circ, ell, line, shade, mix, glow, ease
from .proj import Proj
from . import props

PETAL = (250, 196, 44)
PETAL_D = (214, 148, 26)
SEED = (74, 44, 26)
SEED_D = (42, 25, 17)
STEM = (74, 112, 52)
LEAF = (64, 104, 50)
SOIL = (92, 66, 48)
PATH = (134, 102, 74)
SIDING = (186, 184, 178)
TRIM = (246, 244, 236)
ROOF = (70, 58, 60)
DOORC = (134, 52, 44)
BOARD = (150, 124, 98)
WALLP = (150, 138, 104)
WALLP_D = (126, 114, 84)
WOOD = (122, 84, 54)

PATH_W = 0.62
F0, F1 = -15.0, 14.6       # the field along z
ZP0, ZP1 = 17.0, 19.0      # porch
PY = 0.5                   # porch and room floor height
WIN = (0.95, 2.45, 1.3, 2.6)   # front window (right of the door seen from the field... x0, x1, y0, y1)
WIN2 = (-2.45, -0.95, 1.3, 2.6)
DOOR = (-0.48, 0.48, PY, 2.65)
RX, RZ, RY = 2.9, 23.2, 3.05   # room half width, back wall, ceiling


def _look(pos, tgt):
    dx, dy, dz = tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]
    return -math.degrees(math.atan2(dy, math.hypot(dx, dz))), math.degrees(math.atan2(dx, dz))


def farm_cam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 0.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.5), kw.get("tz", 18.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


# ------------------------------------------------------------------ the flowers
def _flowers():
    rnd = random.Random(13)
    out = []
    for side in (-1, 1):
        for i in range(12):
            z = F0 + rnd.uniform(0, 0.5)
            while z < F1:
                x = side * (PATH_W + 0.28 + i * 0.74 + rnd.uniform(-0.1, 0.1))
                out.append(dict(x=x, z=z + rnd.uniform(-0.1, 0.1), h=rnd.uniform(1.72, 2.2), r=rnd.uniform(0.205, 0.25),
                                a=rnd.uniform(0, 6.28), d=rnd.random(), j=rnd.uniform(-7, 7), n=rnd.randint(0, 999)))
                z += 0.76
    return out


FLOWERS = _flowers()


def _seg_d(x, z, q):
    ax, az, bx, bz = q[:4]
    ll = (bx - ax) ** 2 + (bz - az) ** 2 + 1e-9
    u = max(0.0, min(1.0, ((x - ax) * (bx - ax) + (z - az) * (bz - az)) / ll))
    return math.hypot(x - ax - (bx - ax) * u, z - az - (bz - az) * u)


class Light:
    def __init__(self, kw):
        self.lamps = [q for q in kw.get("lamps", []) if q[3] > 0]
        self.dawn = kw.get("dawn", 0.0)
        self.t = kw.get("_t", 0.0)
        self.moon = kw.get("moonk", 1.0)
        self.fogk = kw.get("fog", 1.0)

    def warm(self, x, y, z):
        w = 0.0
        for lx, ly, lz, k in self.lamps:
            d2 = (x - lx) ** 2 + (y - ly) ** 2 * 0.6 + (z - lz) ** 2
            w += k / (1.0 + d2 / 2.4) ** 1.35
        fl = 0.96 + 0.04 * math.sin(self.t * 9.0) * math.sin(self.t * 5.1)
        return min(1.0, w * fl)

    def horizon(self):
        return mix((34, 50, 88), (206, 146, 122), self.dawn)

    def tone(self, col, w, dep=0.0):
        n = tuple(min(255, int(a * b * 0.92 * self.moon + e)) for a, b, e in zip(col, (0.72, 0.70, 0.86), (6, 11, 26)))
        if self.dawn > 0:
            n = mix(n, tuple(min(255, int(a * b)) for a, b in zip(col, (0.86, 0.78, 0.78))), self.dawn)
        wm = tuple(min(255, int(a * b)) for a, b in zip(col, (1.08, 0.93, 0.74)))
        out = mix(n, wm, w)
        f = min(0.9, max(0.0, (dep - 5.0) / 26.0)) * self.fogk
        return mix(out, self.horizon(), f * (1 - 0.6 * w))


def aim(f, kw, hx, hz, hy=None, droop=-8.0):
    yaw = math.degrees(math.atan2(hx - f["x"], hz - f["z"])) + f["j"]
    if hy is not None:
        dist = math.hypot(hx - f["x"], hz - f["z"])
        droop = math.degrees(math.atan2(hy - f["h"], max(0.25, dist)))
    return yaw, droop


def flower_pose(f, kw, t):
    """Head centre (x, y, z), facing normal, base of the neck."""
    y0, p0 = aim(f, kw, kw.get("hx", 0.0), kw.get("hz", -60.0), kw.get("hy"), kw.get("droop", -8.0))
    turn = kw.get("turn", 0.0)
    k = 0.0
    if turn > 0:
        sp = kw.get("spread", 0.45)
        if kw.get("wave") == "near":   # the turn runs outwards from a point
            dly = min(1.0, math.hypot(f["x"] - kw.get("ox", 0.0), f["z"] - kw.get("oz", 0.0)) / kw.get("wave_r", 7.0)) * 0.8 + 0.2 * f["d"]
        else:
            dly = f["d"]
        k = ease(max(0.0, min(1.0, (turn * (1 + sp) - dly * sp))))
        y1, p1 = aim(f, kw, kw.get("h2x", 0.0), kw.get("h2z", 60.0), kw.get("h2y"), kw.get("droop2", kw.get("droop", -8.0)))
        dy = (y1 - y0 + 180) % 360 - 180
        if abs(abs(dy) - 180) < 14:
            dy = math.copysign(abs(dy), f["x"] * kw.get("flip", 1))
        y0 += dy * k
        p0 += (p1 - p0) * k
    sway = math.sin(t * 0.8 + f["a"]) * 0.018 + math.sin(t * 1.7 + f["a"] * 2) * 0.006
    hx, hz = f["x"] + sway, f["z"] + sway * 0.5
    h = f["h"]
    lean = kw.get("lean", 0.0)
    if lean > 0:
        lx, lz = kw.get("lx", 0.0), kw.get("lz", 0.0)
        dx, dz = lx - f["x"], lz - f["z"]
        dist = math.hypot(dx, dz) + 1e-6
        lr = kw.get("lean_r", 3.0)
        if dist < lr:
            stop = kw.get("lean_stop", 0.55) * (0.75 + 0.6 * f["d"])
            m = max(0.0, min(1.1, dist - stop)) * lean * (1 - (dist / lr) ** 3)
            hx += dx / dist * m
            hz += dz / dist * m
            h -= 0.28 * m * m
    rk = kw.get("rk", 0.0)
    if rk > 0:  # something heavy pushing through
        dx, dz = f["x"] - kw.get("rx", 0.0), f["z"] - kw.get("rz", 0.0)
        dist = math.hypot(dx, dz) + 1e-6
        rr = kw.get("rr", 1.7)
        if dist < rr:
            q = (1 - dist / rr) ** 0.8 * rk
            hx += dx / dist * 0.75 * q + math.sin(t * 23 + f["a"]) * 0.05 * q
            hz += dz / dist * 0.75 * q + math.cos(t * 19 + f["a"]) * 0.05 * q
            h -= 0.45 * q
            p0 -= 18 * q
        if "r0x" in kw:  # the swath it has already trampled: those stalks stay flattened away from its track
            ax, az, bx_, bz_ = kw["r0x"], kw["r0z"], kw.get("rx", 0.0), kw.get("rz", 0.0)
            ll = (bx_ - ax) ** 2 + (bz_ - az) ** 2 + 1e-6
            u = max(0.0, min(1.0, ((f["x"] - ax) * (bx_ - ax) + (f["z"] - az) * (bz_ - az)) / ll))
            cx_, cz_ = ax + (bx_ - ax) * u, az + (bz_ - az) * u
            dd = math.hypot(f["x"] - cx_, f["z"] - cz_)
            passed = min(1.0, max(0.0, (1 - u) * math.sqrt(ll) / 0.9))
            q = ease(max(0.0, 1 - dd / 1.0) * 1.6) * passed if dd < 1.0 else 0.0
            if q > 0:
                sg = 1 if (f["x"] - cx_) >= 0 else -1
                hx += sg * 0.8 * q
                hz += 0.5 * q
                h -= (h - 0.45) * 0.85 * q
                p0 -= 40 * q
    ya, pi_ = math.radians(y0), math.radians(p0)
    n = (math.sin(ya) * math.cos(pi_), math.sin(pi_), math.cos(ya) * math.cos(pi_))
    return (hx, h, hz), n, (f["x"], f["z"])


def _basis(n):
    ux, uz = n[2], -n[0]
    L = math.hypot(ux, uz)
    if L < 1e-4:
        u = (1.0, 0.0, 0.0)
    else:
        u = (ux / L, 0.0, uz / L)
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    return u, v


def draw_flower(P, d, c, f, pose, L, stem=True, outline=True):
    (hx, hy, hz), n, (bx, bz) = pose
    dep = P.depth(hx, hy, hz)
    if dep < 0.2:
        return
    u, v = _basis(n)
    R = f["r"]
    px = P.F * R / dep * c.z          # head radius on the 720 px frame
    w = L.warm(hx, hy, hz)
    ow = max(0.0, min(3.2, px * 0.075)) if outline else 0
    oc = mix(OUT, L.horizon(), min(.75, max(0.0, (dep - 4.5) / 12.0)) * L.fogk)  # far outlines fade into the haze
    lod = 0 if px < 7 else 1 if px < 24 else 2

    def q(a, r, f_=0.0):
        ca, sa = math.cos(a) * r, math.sin(a) * r
        return P.p(hx + u[0] * ca + v[0] * sa + n[0] * f_, hy + u[1] * ca + v[1] * sa + n[1] * f_,
                   hz + u[2] * ca + v[2] * sa + n[2] * f_)
    neck = (hx - n[0] * R * 0.6, hy - n[1] * R * 0.6 - R * 0.2, hz - n[2] * R * 0.6)
    nape = (hx - n[0] * R * 0.1, hy - n[1] * R * 0.1, hz - n[2] * R * 0.1)  # the neck curves into the back of the head

    def draw_stem():
        pts3 = []
        for i in range(7):
            k = i / 6
            b = k * k
            pts3.append((bx + (neck[0] - bx) * b, neck[1] * k, bz + (neck[2] - bz) * b))
        hook = [tuple(pts3[-1][m] * (1 - k) ** 2 + 2 * (neck[m] + (0, R * .22, 0)[m] - (n[m] * R * .12)) * k * (1 - k) + nape[m] * k * k for m in range(3)) for k in (.33, .66, 1.0)]
        pts = [P.p(*q_) for q_ in pts3 + hook if P.depth(*q_) > 0.12]
        if len(pts) < 2:
            return
        sw = max(1.0, P.F * 0.036 / dep)
        sc = L.tone(STEM, L.warm(bx, hy * 0.6, bz), dep)
        if lod == 2:
            line(d, c, pts, w=sw + 3.2, fill=oc, round_caps=False)
        line(d, c, pts, w=sw, fill=sc, round_caps=False)
        rnd = random.Random(f["n"])
        for i, kh in enumerate((0.34, 0.52, 0.68, 0.82)):  # leaves
            a = f["a"] + i * 2.3
            i0 = kh * 6
            j = int(i0)
            A = tuple(pts3[j][m] + (pts3[j + 1][m] - pts3[j][m]) * (i0 - j) for m in range(3))
            ll = rnd.uniform(0.28, 0.4) * (1.1 - 0.4 * kh)
            dx, dz = math.cos(a), math.sin(a)
            M = (A[0] + dx * ll * 0.5, A[1] + 0.05, A[2] + dz * ll * 0.5)
            T = (A[0] + dx * ll, A[1] - 0.10, A[2] + dz * ll)
            sx, sz = -dz * ll * 0.34, dx * ll * 0.34
            tri = [A, (M[0] + sx, M[1], M[2] + sz), T, (M[0] - sx, M[1], M[2] - sz)]
            if all(P.depth(*q_) > 0.15 for q_ in tri):
                lc = L.tone(shade(LEAF, 0.85 + 0.12 * i), L.warm(*A), dep)
                poly(d, c, [P.p(*q_) for q_ in tri], lc, outline=oc, w=1.6 if lod == 2 else 0)
                if lod == 2:
                    line(d, c, [P.p(*A), P.p(*T)], w=1.0, fill=shade(lc, 0.75), round_caps=False)
    to_cam = (P.pos[0] - hx, P.pos[1] - hy, P.pos[2] - hz)
    facing = (n[0] * to_cam[0] + n[1] * to_cam[1] + n[2] * to_cam[2]) / (math.sqrt(sum(a * a for a in to_cam)) + 1e-6)
    pc, pd = L.tone(PETAL, w, dep), L.tone(PETAL_D, w, dep)
    N = 10 if lod == 0 else 13 if lod == 1 else 16
    off = f["a"]

    def petals(col, col2, r1, ph):
        if lod == 2:
            for i in range(N):
                a = off + (i + ph) * 2 * math.pi / N
                da = math.pi / N
                rr = r1 * (0.94 + 0.1 * math.sin(i * 5.1 + f["n"]))
                poly(d, c, [q(a - da * 0.7, R * 0.5), q(a - da * 0.95, R * 0.76, R * 0.06), q(a, rr, R * 0.22),
                            q(a + da * 0.95, R * 0.76, R * 0.06), q(a + da * 0.7, R * 0.5)], col if i % 2 else col2, outline=oc, w=ow * 0.7)
        else:
            pts = []
            for i in range(N):
                a = off + (i + ph) * 2 * math.pi / N
                pts += [q(a - math.pi / N, R * 0.62), q(a, r1, R * 0.2)]
            poly(d, c, pts, col, outline=shade(col, 0.45), w=ow)
    disc = [2 * math.pi * i / 18 for i in range(18 if lod else 10)]
    if lod == 0:
        disc = [2 * math.pi * i / 10 for i in range(10)]
    if facing > 0.02:        # its face
        if stem:
            draw_stem()
        if lod == 2:
            petals(pd, shade(pd, 0.9), R * 1.0, 0.5)
        petals(pc, shade(pc, 0.93), R * (1.0 if lod < 2 else 0.95), 0.0)
        poly(d, c, [q(a, R * 0.55, R * 0.05) for a in disc], L.tone(SEED, w, dep), outline=oc, w=ow)
        if lod:
            poly(d, c, [q(a, R * 0.33, R * 0.09) for a in disc], L.tone(SEED_D, w, dep), w=0)
        if lod == 2 and px > 34:
            sc = L.tone((128, 84, 44), w, dep)
            for i in range(9, 64):
                rr = R * 0.53 * math.sqrt(i / 64)
                X, Y = q(i * 2.39996 + off, rr, R * 0.08)
                circ(d, c, X, Y, max(0.8, px * 0.022), fill=sc, w=0)
    else:                    # its back: petals seen from behind, the green cup, the stem in front
        if lod == 2:
            petals(shade(pc, 0.72), shade(pc, 0.66), R * 1.0, 0.5)
        petals(shade(pc, 0.8), shade(pc, 0.74), R * 0.97, 0.0)
        gc = L.tone((88, 124, 60), w, dep)
        if lod:
            M = 9
            pts = []
            for i in range(M):
                a = off + i * 2 * math.pi / M
                pts += [q(a - math.pi / M, R * 0.44, -R * 0.12), q(a, R * 0.72, -R * 0.02)]
            poly(d, c, pts, gc, w=ow * 0.8)
        poly(d, c, [q(a, R * 0.36, -R * 0.2) for a in disc], shade(gc, 0.86), w=ow * 0.6)
        if stem:
            draw_stem()


# ------------------------------------------------------------------ sky and ground
def _sky(P, d, c, t, L, kw):
    pitch = -math.degrees(math.asin(max(-1, min(1, P.f[1]))))
    top = mix((8, 12, 30), (62, 82, 128), L.dawn)
    hor = L.horizon()
    if abs(pitch) > 50:
        rect(d, c, -900, -900, W + 900, H + 900, fill=shade(top, 1.15), w=0)
    else:
        f = (P.f[0], 0, P.f[2])
        hy = P.p(P.pos[0] + f[0] * 900, P.pos[1], P.pos[2] + f[2] * 900)[1]
        rect(d, c, -900, -1500, W + 900, H + 1500, fill=hor, w=0)  # nothing behind the world is ever black
        rect(d, c, -900, -1500, W + 900, hy - 620, fill=top, w=0)
        n = 34
        for i in range(n):
            k = i / (n - 1)
            rect(d, c, -900, hy - 621 + i * 620 / n, W + 900, hy + 2, fill=mix(top, hor, k ** 1.7), w=0)
    if L.dawn < 0.5:
        rnd = random.Random(4)
        for i in range(260):
            a, e = rnd.uniform(0, 2 * math.pi), rnd.uniform(0.04, 1.5)
            q = (P.pos[0] + math.sin(a) * math.cos(e) * 500, P.pos[1] + math.sin(e) * 500, P.pos[2] + math.cos(a) * math.cos(e) * 500)
            if P.depth(*q) > 5:
                x, y = P.p(*q)
                if -60 < x < W + 60 and -80 < y < H + 60:
                    tw = 0.75 + 0.25 * math.sin(t * 1.5 + i)
                    circ(d, c, x, y, 0.9 + (i % 4 == 0) * 0.8, fill=mix(top, (210, 220, 255), 0.75 * tw), w=0)
    # the moon (behind the barn side) / the sun (on the barn side at dawn)
    ma, me = math.radians(kw.get("moon_a", 200)), math.radians(kw.get("moon_e", 24))
    q = (P.pos[0] + math.sin(ma) * math.cos(me) * 500, P.pos[1] + math.sin(me) * 500, P.pos[2] + math.cos(ma) * math.cos(me) * 500)
    if P.depth(*q) > 5:
        x, y = P.p(*q)
        r = P.F * 0.055
        col = mix((232, 232, 214), (255, 236, 170), L.dawn)
        glow(d, c, circle=(x, y, r * 4), col=mix((150, 170, 220), (255, 190, 100), L.dawn), alpha=0.3 + 0.2 * L.dawn, blur=r * 1.8)
        circ(d, c, x, y, r, fill=col, w=0)
        if L.dawn < 0.5:
            for ax, ay, ar in ((-0.3, -0.2, 0.2), (0.25, 0.3, 0.26), (0.3, -0.35, 0.13)):
                circ(d, c, x + ax * r, y + ay * r, ar * r, fill=(206, 206, 190), w=0)


def _ground(P, d, c, t, L):
    G = 300
    far = mix(L.tone(SOIL, 0.0, 14), L.horizon(), 0.25)
    P.quad(d, c, [(-G, 0, -G), (G, 0, -G), (G, 0, G), (-G, 0, G)], far, w=0)
    # distant tree line
    for zz, sgn in ((-70, 1), (70, 1)):
        for i in range(26):
            x = -78 + i * 6.2
            h = 5 + (i * 37 % 5)
            tri = [(x - 4.4, 0, zz), (x + 4.4, 0, zz), (x + 1.2, h, zz), (x - 1.0, h, zz)]
            if all(P.depth(*q) > 1 for q in tri):
                P.quad(d, c, tri, mix(L.horizon(), (14, 22, 36), 0.6 - 0.25 * L.dawn), w=0)
    flat = abs(P.f[1]) > .9
    xs = [-9.6, -6.4, -4.2, -2.8, -1.8, -1.2, -PATH_W, -0.2, 0.2, PATH_W, 1.2, 1.8, 2.8, 4.2, 6.4, 9.6]
    z = -24.0
    while z < 17.0:  # soil and path in strips so the lantern light falls off along them
        dz = abs(z - P.pos[2])
        z1 = min(17.0, z + (0.3 if dz < 6 else 0.6 if dz < 12 else 1.5))
        zm = (z + z1) / 2
        dep = P.pos[1] if flat else abs(P.depth(0, 0, zm))
        if not flat and P.depth(0, 0, z) < -1 and P.depth(0, 0, z1) < -1:
            z = z1
            continue
        lit = any(abs(zm - q[2]) < 6 for q in L.lamps)
        cells = list(zip(xs, xs[1:])) if lit else [(-9.6, -PATH_W), (-PATH_W, PATH_W), (PATH_W, 9.6)]
        for x0, x1 in cells:
            xm = (x0 + x1) / 2
            col = PATH if abs(xm) < PATH_W else SOIL
            P.quad(d, c, [(x0, 0.001, z), (x1, 0.001, z), (x1, 0.001, z1), (x0, 0.001, z1)], L.tone(col, L.warm(xm, 0, zm) * 0.85, dep), w=0)
        z = z1
    rnd = random.Random(8)
    for i in range(150):  # clods and dry petals on the path
        x, z = rnd.uniform(-PATH_W, PATH_W), rnd.uniform(-15, 16)
        dep = P.depth(x, 0, z)
        if 0.5 < dep < 12:
            a = P.p(x, 0.002, z)
            r = P.F * rnd.uniform(0.008, 0.022) / dep
            if i % 5 == 0:
                ell(d, c, a[0], a[1], r * 2.2, r * 0.9, fill=L.tone(PETAL_D, L.warm(x, 0, z), dep), w=0)
            else:
                ell(d, c, a[0], a[1], r, r * 0.6, fill=L.tone(shade(PATH, 0.72), L.warm(x, 0, z), dep), w=0)


# ------------------------------------------------------------------ barn, house, porch
def _barn(P, d, c, L):
    if P.depth(0, 1, -20) < 1 or P.pos[2] < -20:
        return
    col = (120, 46, 40)
    dep = P.depth(0, 1, -20)

    def Q(pts, cc, w=2):
        P.quad(d, c, pts, L.tone(cc, 0, dep), w=w)
    z = -20
    Q([(-3.4, 0, z), (3.4, 0, z), (3.4, 3.4, z), (0, 5.8, z), (-3.4, 3.4, z)], col)
    Q([(-3.8, 3.2, z + .02), (0, 5.9, z + .02), (3.8, 3.2, z + .02), (3.8, 3.5, z + .02), (0, 6.25, z + .02), (-3.8, 3.5, z + .02)], ROOF)
    Q([(-1.1, 0, z + .02), (1.1, 0, z + .02), (1.1, 2.5, z + .02), (-1.1, 2.5, z + .02)], shade(col, 0.55))
    for a, b in (((-1.1, 0), (1.1, 2.5)), ((1.1, 0), (-1.1, 2.5))):
        P.seg(d, c, (a[0], a[1], z + .04), (b[0], b[1], z + .04), w=2.5, fill=L.tone(TRIM, 0, dep))


def _hole_wall(P, d, c, z, x0, x1, y0, y1, holes, colf, w=0):
    """A wall at z with rectangular holes (x0, x1, y0, y1), cut into vertical strips."""
    xs = sorted({x0, x1, *[h[0] for h in holes], *[h[1] for h in holes]})
    for a, b in zip(xs, xs[1:]):
        m = (a + b) / 2
        hs = sorted([h for h in holes if h[0] <= m <= h[1]], key=lambda h: h[2])
        y = y0
        for h in hs:
            if h[2] > y:
                P.quad(d, c, [(a, y, z), (b, y, z), (b, h[2], z), (a, h[2], z)], colf(m, (y + h[2]) / 2), w=w)
            y = h[3]
        if y < y1:
            P.quad(d, c, [(a, y, z), (b, y, z), (b, y1, z), (a, y1, z)], colf(m, (y + y1) / 2), w=w)


def _window_frame(P, d, c, win, z, L, dep, inside=False, sheen=True):
    x0, x1, y0, y1 = win
    col = L.tone(TRIM, L.warm((x0 + x1) / 2, 1.9, z) * 0.9, dep)
    e = 0.02 if inside else -0.02
    th = 0.09
    for a, b, g, h in ((x0 - th, x0, y0 - th, y1 + th), (x1, x1 + th, y0 - th, y1 + th), (x0, x1, y1, y1 + th), (x0 - 0.05, x1 + 0.05, y0 - th, y0)):
        P.quad(d, c, [(a, g, z + e), (b, g, z + e), (b, h, z + e), (a, h, z + e)], col, w=1.6)
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2 + 0.08
    P.quad(d, c, [(xm - .022, y0, z + e), (xm + .022, y0, z + e), (xm + .022, y1, z + e), (xm - .022, y1, z + e)], col, w=1.4)
    P.quad(d, c, [(x0, ym - .022, z + e), (x1, ym - .022, z + e), (x1, ym + .022, z + e), (x0, ym + .022, z + e)], col, w=1.4)
    if sheen:
        for a in (0.12, 0.62):
            xa = x0 + (x1 - x0) * a
            g = [(xa, y1 - .04, z), (xa + .22, y1 - .04, z), (xa + .04, y0 + .04, z), (xa - .14, y0 + .04, z)]
            if all(P.depth(*q) > 0.1 for q in g):
                glow(d, c, [P.p(*q) for q in g], col=(200, 220, 255), alpha=0.07, blur=3)


def _house_body(P, d, c, t, L, kw):
    z = ZP1
    dep = P.depth(0, 2, z)
    if dep < 0.3:
        return
    see = kw.get("see_in", 0)
    holes = [WIN, WIN2, DOOR] if see or kw.get("door", 0) > 0 else []

    def sid(x, y):
        return L.tone(SIDING, L.warm(x, y, z), dep)
    _hole_wall(P, d, c, z, -4.2, 4.2, 0, 5.4, holes, sid)
    for i in range(1, 27):  # clapboards
        y = i * 0.2
        segs = [(-4.2, 4.2)]
        for h in holes:
            if h[2] < y < h[3]:
                segs = [s for a, b in segs for s in ((a, min(b, h[0])), (max(a, h[1]), b)) if s[1] - s[0] > 0.01]
        for a, b in segs:
            P.seg(d, c, (a, y, z - .005), (b, y, z - .005), w=1.0, fill=shade(sid((a + b) / 2, y), 0.84))
    roofc = L.tone(ROOF, 0, dep)
    P.quad(d, c, [(-4.2, 5.3, z), (4.2, 5.3, z), (0, 8.2, z)], sid(0, 6), w=2)
    P.quad(d, c, [(-4.8, 5.0, z - .1), (0, 8.35, z - .1), (4.8, 5.0, z - .1), (4.8, 5.35, z - .1), (0, 8.8, z - .1), (-4.8, 5.35, z - .1)], roofc, w=2)
    for i in range(1, 14):  # clapboards of the gable
        y = 5.35 + i * .2
        xw = 4.2 * (8.2 - y) / 2.9
        if xw > .15:
            P.seg(d, c, (-xw, y, z - .005), (xw, y, z - .005), w=1.0, fill=shade(sid(0, y), .84))
    dark = L.tone((26, 30, 44), 0, 0)
    P.quad(d, c, [(math.cos(a) * .42, 6.35 + math.sin(a) * .42, z - .012) for a in [i * math.pi / 9 for i in range(18)]], dark, w=3, outline=L.tone(TRIM, 0, dep))
    for x0, x1 in ((-2.3, -1.2), (1.2, 2.3)):  # upstairs windows
        P.quad(d, c, [(x0, 3.75, z - .01), (x1, 3.75, z - .01), (x1, 4.85, z - .01), (x0, 4.85, z - .01)], dark, w=0)
        _window_frame(P, d, c, (x0, x1, 3.75, 4.85), z - .01, L, dep, sheen=False)
    g = kw.get("glow", 0.0)
    for win in (WIN, WIN2):
        if not holes:
            P.quad(d, c, [(win[0], win[2], z - .01), (win[1], win[2], z - .01), (win[1], win[3], z - .01), (win[0], win[3], z - .01)],
                   mix(dark, (210, 150, 70), g), w=0)
        _window_frame(P, d, c, win, z - .01, L, dep)
    _door(P, d, c, L, kw, dep, inside=False)


def _door(P, d, c, L, kw, dep, inside):
    x0, x1, y0, y1 = DOOR
    z = ZP1 + (0.02 if inside else -0.02)
    op = kw.get("door", 0.0)
    a = math.radians(88 * op)  # swings into the room, hinge on the left (x0)
    hz = ZP1 + 0.03
    tip = (x0 + (x1 - x0) * math.cos(a), hz + (x1 - x0) * math.sin(a))
    w = L.warm(0, 1.6, z)
    col = L.tone(DOORC, w, dep)

    def D(u, y, e=0.0):
        k = (u - x0) / (x1 - x0)
        return (x0 + (tip[0] - x0) * k, y, (hz + (tip[1] - hz) * k if op > 0 else z) + e)
    def trim():
        th = .09
        tc = L.tone(TRIM, w * .9, dep)
        z2 = z + (0.004 if inside else -0.004)
        for a_, b_, g, h in ((x0 - th, x0, y0, y1 + th), (x1, x1 + th, y0, y1 + th), (x0, x1, y1, y1 + th)):
            P.quad(d, c, [(a_, g, z2), (b_, g, z2), (b_, h, z2), (a_, h, z2)], tc, w=1.6)
    if inside and op > .02:  # it opens into the room: the leaf is in front of its casing
        trim()
    P.quad(d, c, [D(x0, y0), D(x1, y0), D(x1, y1), D(x0, y1)], col, w=2)
    e = 0.012 if inside else -0.012
    for yy0, yy1 in ((y0 + .18, y0 + .95), (y0 + 1.1, y1 - .18)):
        for u0, u1 in ((x0 + .12, -0.06), (0.06, x1 - .12)):
            P.quad(d, c, [D(u0, yy0, e), D(u1, yy0, e), D(u1, yy1, e), D(u0, yy1, e)], shade(col, 0.86), w=1.4)
    kx = x1 - .08
    q = D(kx, y0 + .92, e * 3)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        circ(d, c, sx, sy, P.F * .035 / P.depth(*q), fill=L.tone((206, 172, 84), w, dep), w=1.5)
    if inside:  # three bolts; bolt 0..3 = how many are slid shut
        n = kw.get("bolt", 3.0)
        for i, yy in enumerate((y0 + 1.12, y0 + 1.3, y0 + 1.48)):
            k = max(0.0, min(1.0, n - i))
            for u0, u1, cc in ((x1 - .26, x1 - .02, (92, 92, 100)),):
                P.quad(d, c, [D(u0, yy - .035, e * 2), D(u1, yy - .035, e * 2), D(u1, yy + .035, e * 2), D(u0, yy + .035, e * 2)], L.tone(cc, w), w=1.2)
    if not inside and kw.get("note", 0):
        n0, n1, m0, m1 = -.21, .21, 1.58, 2.12
        zz = z - .02
        pts = [(n0, m0, zz), (n1, m0 + .012, zz), (n1 - .008, m1, zz), (n0 + .012, m1 - .01, zz)]
        P.quad(d, c, [(a_ + .012, b_ - .015, zz + .004) for a_, b_, _ in pts], shade(col, .55), w=0)
        P.quad(d, c, pts, L.tone((246, 236, 196), w, dep), w=2.2)
        A, B = P.p(n0, m1, zz), P.p(n1, m0, zz)
        k = P.F / max(.1, P.depth(0, 1.8, zz))
        if k * .4 * c.z > 18:
            ink = L.tone((36, 34, 44), w * .5, 0)
            red = L.tone((190, 36, 30), w, 0)  # one fixed row per line: the text never re-wraps while the camera moves
            rows = [("THE FLOWERS", 2.085, 2.03, ink), ("ALWAYS FACE HER.", 2.025, 1.97, ink), ("IF YOU CAN SEE", 1.945, 1.89, ink),
                    ("THEIR FACES,", 1.885, 1.83, ink), ("SHE IS", 1.80, 1.745, red), ("BEHIND YOU.", 1.74, 1.685, red), ("- Hale", 1.655, 1.605, ink)]
            for tx, a_, b_, cc in rows:
                q0, q1 = P.p(n0 + .03, a_, zz), P.p(n1 - .03, b_, zz)
                props.fit_text(d, c, tx, q0[0], q0[1], q1[0], q1[1], color=cc, max_px=.0375 * k)
        q = P.p(0, m1 - .03, zz)
        circ(d, c, q[0], q[1], .014 * k, fill=(90, 90, 98), w=1.2)
    if not (inside and op > .02):
        trim()
    if inside and op < .02:  # the bolt rods slide over the frame into their catches
        for i, yy in enumerate((y0 + 1.12, y0 + 1.3, y0 + 1.48)):
            k = max(0.0, min(1.0, kw.get("bolt", 3.0) - i))
            P.quad(d, c, [(x1 + .045, yy - .04, z + .012), (x1 + .08, yy - .04, z + .012), (x1 + .08, yy + .04, z + .012), (x1 + .045, yy + .04, z + .012)],
                   L.tone((92, 92, 100), w), w=1.2)
            s0 = x1 - .24 + .085 * k
            P.quad(d, c, [(s0, yy - .014, z + .03), (s0 + .22, yy - .014, z + .03), (s0 + .22, yy + .014, z + .03), (s0, yy + .014, z + .03)],
                   L.tone((206, 206, 214), w), w=1.2)


def _porch_floor(P, d, c, L, kw):
    zc = (ZP0 + ZP1) / 2
    dep = abs(P.depth(0, PY, zc))
    n = 10
    for i in range(n):
        x0 = -3.4 + i * 0.68
        col = L.tone(shade(BOARD, 0.94 + 0.06 * (i % 2)), L.warm(x0 + .34, PY, zc), dep)
        P.quad(d, c, [(x0, PY, ZP0), (x0 + .68, PY, ZP0), (x0 + .68, PY, ZP1), (x0, PY, ZP1)], col, w=1.0)
    if P.pos[2] < ZP0:
        for i in range(n):
            x0 = -3.4 + i * 0.68
            col = L.tone(shade(BOARD, 0.7), L.warm(x0 + .34, .25, ZP0), dep)
            P.quad(d, c, [(x0, 0, ZP0), (x0 + .68, 0, ZP0), (x0 + .68, PY, ZP0), (x0, PY, ZP0)], col, w=1.0)
        col = L.tone(shade(BOARD, 0.9), L.warm(0, .3, ZP0 - .3), dep)
        P.box(d, c, -0.85, 0, ZP0 - .34, .85, .33, ZP0, col, w=1.5)
        P.box(d, c, -0.85, 0, ZP0 - .68, .85, .17, ZP0 - .34, col, w=1.5)


def _porch_front(P, d, c, L, kw):
    """Posts, railing and the porch roof: in front of whoever stands on the porch, seen from the field."""
    z = ZP0 + .06
    dep = abs(P.depth(0, 1.5, z))

    def T(x, y):
        return L.tone(TRIM, L.warm(x, y, z) * .9, dep)
    for s in (-1, 1):
        for yy in (PY + .12, PY + .8):
            a, b = sorted((s * 1.0, s * 3.3))
            P.quad(d, c, [(a, yy - .03, z), (b, yy - .03, z), (b, yy + .03, z), (a, yy + .03, z)], T(s * 2, yy), w=1.2)
        for i in range(11):
            x = s * (1.12 + i * .2)
            P.quad(d, c, [(x - .018, PY + .12, z), (x + .018, PY + .12, z), (x + .018, PY + .8, z), (x - .018, PY + .8, z)], T(x, 1), w=.8)
        for x in (s * 1.0, s * 3.3):
            P.box(d, c, x - .065, PY, z - .065, x + .065, 3.05, z + .065, T(x, 1.8), w=1.5)
    if P.pos[1] < 3.0:
        P.quad(d, c, [(-3.6, 3.06, ZP0 - .15), (3.6, 3.06, ZP0 - .15), (3.6, 3.06, ZP1), (-3.6, 3.06, ZP1)], L.tone(shade(BOARD, .6), 0, dep), w=1)
    P.quad(d, c, [(-3.65, 3.05, ZP0 - .15), (3.65, 3.05, ZP0 - .15), (3.65, 3.28, ZP0 - .15), (-3.65, 3.28, ZP0 - .15)], T(0, 3.1), w=1.8)
    P.quad(d, c, [(-3.7, 3.28, ZP0 - .18), (3.7, 3.28, ZP0 - .18), (3.4, 3.95, ZP1 - .02), (-3.4, 3.95, ZP1 - .02)], L.tone(ROOF, 0, dep), w=2)


# ------------------------------------------------------------------ the front room
def _planks(P, d, c, L):
    n = 15
    for i in range(n):
        x0 = -RX + i * 2 * RX / n
        x1 = x0 + 2 * RX / n
        col = shade(WOOD, 0.95 + 0.07 * ((i * 5) % 3 - 1))
        for j in range(12):
            za, zb = ZP1 + j * .35, ZP1 + (j + 1) * .35
            P.quad(d, c, [(x0, PY, za), (x1, PY, za), (x1, PY, zb), (x0, PY, zb)], L.tone(col, L.warm((x0 + x1) / 2, PY, (za + zb) / 2)), w=0)
        P.seg(d, c, (x0, PY + .001, ZP1), (x0, PY + .001, RZ), w=1, fill=shade(L.tone(WOOD, L.warm(x0, PY, 21)), .68))
        zj = ZP1 + .6 + ((i * 7) % 5) * .7
        P.seg(d, c, (x0, PY + .001, zj), (x1, PY + .001, zj), w=1, fill=shade(L.tone(WOOD, L.warm(x0, PY, 21)), .68))


def _room_back(P, d, c, t, L, kw):
    """Floor, ceiling, side and back walls (everything behind the furniture)."""
    def tn(col, x, y, z):
        return L.tone(col, L.warm(x, y, z), 0)
    _planks(P, d, c, L)
    P.quad(d, c, [(-RX, RY, ZP1), (RX, RY, ZP1), (RX, RY, RZ), (-RX, RY, RZ)], tn((112, 106, 92), 0, RY, 21), w=0)
    for s in (-1, 1):
        for j in range(12):
            za, zb = ZP1 + j * .35, ZP1 + (j + 1) * .35
            P.quad(d, c, [(s * RX, PY, za), (s * RX, PY, zb), (s * RX, RY, zb), (s * RX, RY, za)], tn(WALLP_D, s * RX, 1.8, (za + zb) / 2), w=0)
        P.seg(d, c, (s * RX, PY, RZ), (s * RX, RY, RZ), w=2)
    if P.f[2] > 0:
        for i in range(16):
            x0 = -RX + i * 2 * RX / 16
            x1 = x0 + 2 * RX / 16
            P.quad(d, c, [(x0, PY, RZ), (x1, PY, RZ), (x1, RY, RZ), (x0, RY, RZ)], tn(WALLP, (x0 + x1) / 2, 1.8, RZ), w=0)
            for q in (.5,):  # faded striped wallpaper
                xx = x0 + (x1 - x0) * q
                P.quad(d, c, [(xx - .05, PY, RZ - .005), (xx + .05, PY, RZ - .005), (xx + .05, RY, RZ - .005), (xx - .05, RY, RZ - .005)],
                       tn(shade(WALLP, .92), xx, 1.8, RZ), w=0)
        P.seg(d, c, (-RX, PY, RZ), (RX, PY, RZ), w=2)
        P.seg(d, c, (-RX, RY, RZ), (RX, RY, RZ), w=2)
        P.quad(d, c, [(-RX, PY, RZ - .01), (RX, PY, RZ - .01), (RX, PY + .16, RZ - .01), (-RX, PY + .16, RZ - .01)], tn(shade(WOOD, .8), 0, .6, RZ), w=1.5)
        # a dark doorway to the kitchen, two framed pictures, a wall clock stopped at midnight
        P.quad(d, c, [(-2.5, PY, RZ - .02), (-1.55, PY, RZ - .02), (-1.55, 2.6, RZ - .02), (-2.5, 2.6, RZ - .02)], (9, 9, 14), w=3, outline=tn(shade(WOOD, 1.1), -2, 1.6, RZ))
        for x, y, w_, h_ in ((-0.75, 2.0, .34, .26), (1.75, 2.05, .3, .38)):
            P.quad(d, c, [(x - w_, y - h_, RZ - .02), (x + w_, y - h_, RZ - .02), (x + w_, y + h_, RZ - .02), (x - w_, y + h_, RZ - .02)], tn(shade(WOOD, 1.2), x, y, RZ), w=2)
            P.quad(d, c, [(x - w_ + .06, y - h_ + .06, RZ - .025), (x + w_ - .06, y - h_ + .06, RZ - .025), (x + w_ - .06, y + h_ - .06, RZ - .025),
                          (x - w_ + .06, y + h_ - .06, RZ - .025)], tn((176, 190, 170), x, y, RZ), w=1.5)
            sx, sy = P.p(x, y - .02, RZ - .03)
            r = P.F / max(.3, P.depth(x, y, RZ))
            line(d, c, [(sx, sy), (sx, sy + .16 * r)], w=.03 * r, fill=tn(STEM, x, y, RZ))
            for i in range(9):
                a = i * 2 * math.pi / 9
                circ(d, c, sx + math.cos(a) * .085 * r, sy + math.sin(a) * .085 * r, .042 * r, fill=tn(PETAL, x, y, RZ), w=0)
            circ(d, c, sx, sy, .062 * r, fill=tn(SEED, x, y, RZ), w=0)


def _dresser(P, d, c, L):
    col = L.tone(shade(WOOD, .9), L.warm(1.9, 1, 22.9), 0)
    P.box(d, c, 1.1, PY, RZ - .5, 2.5, PY + .95, RZ - .02, col, w=2)
    for i in range(3):
        y = PY + .12 + i * .28
        P.quad(d, c, [(1.18, y, RZ - .505), (2.42, y, RZ - .505), (2.42, y + .23, RZ - .505), (1.18, y + .23, RZ - .505)], shade(col, 1.12), w=1.3)
        for x in (1.5, 2.1):
            q = P.p(x, y + .12, RZ - .51)
            circ(d, c, q[0], q[1], P.F * .022 / max(.2, P.depth(x, y, RZ - .5)), fill=L.tone((200, 170, 90), .4), w=1)


def _front_wall_inside(P, d, c, t, L, kw):
    z = ZP1 + .02

    def wl(x, y):
        return L.tone(WALLP, L.warm(x, y, z), 0)
    holes = [WIN, WIN2] + ([DOOR] if kw.get("door", 0) > 0 else [])
    for x0, x1 in ((-RX, -2.45), (-2.45, -.95), (-.95, -.48), (-.48, .48), (.48, .95), (.95, 2.45), (2.45, RX)):
        _hole_wall(P, d, c, z, x0, x1, PY, RY, [h for h in holes if h[0] >= x0 - 1e-6 and h[1] <= x1 + 1e-6], wl)
    P.seg(d, c, (-RX, RY, z), (RX, RY, z), w=2)
    for a, b in ((-RX, -.57), (.57, RX)):
        P.quad(d, c, [(a, PY, z + .01), (b, PY, z + .01), (b, PY + .16, z + .01), (a, PY + .16, z + .01)], L.tone(shade(WOOD, .8), L.warm((a + b) / 2, PY, z)), w=1.5)
    for win in (WIN, WIN2):
        _window_frame(P, d, c, win, z, L, 0, inside=True)
        cc = L.tone((128, 60, 50), L.warm((win[0] + win[1]) / 2, 2, z), 0)  # curtains tied at the sides
        for s, x in ((-1, win[0] - .12), (1, win[1] + .12)):
            P.quad(d, c, [(x - .1, win[2] - .25, z + .05), (x + .1, win[2] - .25, z + .05), (x + .13 - s * .04, win[3] + .18, z + .05),
                          (x - .13 - s * .04, win[3] + .18, z + .05)], cc, w=2)
            P.seg(d, c, (x, win[2] - .2, z + .055), (x - s * .02, win[3] + .12, z + .055), w=1.2, fill=shade(cc, .75))
        P.seg(d, c, (win[0] - .3, win[3] + .19, z + .07), (win[1] + .3, win[3] + .19, z + .07), w=4, fill=L.tone((90, 70, 50), .3))
    if kw.get("hook"):  # Hale's lantern hanging on its hook between the door and the window
        hx_, hy_ = P.p(.72, 2.3, z + .1)
        k = P.F / max(.2, P.depth(.72, 2.2, z + .1)) / 200
        line(d, c, [(hx_ - 14 * k, hy_ - 4 * k), (hx_, hy_ + 4 * k)], w=5 * k)
        props.lantern(d, c, hx_, hy_ + 86 * k, s=.95 * k, t=t, on=True)
    sm = kw.get("smear", 0.0)
    if sm > 0:  # the muddy streaks his hand left on the pane
        for i, (x, w_, l_) in enumerate(((1.215, .022, .34), (1.265, .024, .42), (1.318, .024, .38), (1.365, .02, .3), (1.29, .06, .12))):
            y1 = 1.86 - .012 * (i % 2)
            y0 = y1 - l_ * sm
            q = [(x - w_, y1, z), (x + w_, y1 - .01, z), (x + w_ * .7, (y0 + y1) / 2, z), (x + w_ * .5, y0, z), (x - w_ * .6, y0 + .02, z), (x - w_ * .9, (y0 + y1) / 2, z)]
            glow(d, c, [P.p(*k) for k in q], col=(104, 76, 54), alpha=.4, blur=P.F * .006)
    _door(P, d, c, L, kw, 0, inside=True)


# ------------------------------------------------------------------ everything together
def farm(d, c, t=0.0, _cast=(), **kw):
    kw["_t"] = t
    P = farm_cam(kw)
    L = Light(kw)
    inside = P.pos[2] > ZP1
    into = P.f[2] > 0

    def grounded(X, Y, Z, fn):  # a soft contact shadow under everybody
        def go():
            if abs(P.f[1]) < .9 and kw.get("shadows", 1) and P.depth(X, Y, Z) > .4:
                glow(d, c, [P.p(X + math.cos(a) * .34, Y + .004, Z + math.sin(a) * .2) for a in [i * math.pi / 8 for i in range(16)]
                            if P.depth(X + math.cos(a) * .34, Y, Z + math.sin(a) * .2) > .2],
                     col=(6, 8, 14), alpha=.42, blur=P.F * .03 / P.depth(X, Y, Z))
            fn()
        return (X, Y, Z, go)
    cast = [grounded(*q) for q in _cast]  # [(X, Y, Z, fn)]
    if not inside and abs(P.f[1]) < .9:  # a lantern inside the house does not light the outside of its walls
        L = Light(dict(kw, lamps=[q for q in kw.get("lamps", []) if q[2] < ZP1]))
    _sky(P, d, c, t, L, kw)
    _ground(P, d, c, t, L)
    if inside and into:  # looking into the room: nothing of the outside shows
        _room_back(P, d, c, t, L, kw)
        items = [(P.depth(1.8, 1, RZ - .25), lambda: _dresser(P, d, c, L))]
        items += [(P.depth(q[0], q[1] + .9, q[2]), q[3]) for q in cast]
        for _, fn in sorted(items, key=lambda v: -v[0]):
            fn()
        return
    if not into:
        _barn(P, d, c, L)
    out_cast = [q for q in cast if q[2] < ZP1]
    in_cast = [q for q in cast if q[2] >= ZP1]
    if not inside and into and abs(P.f[1]) < 0.9:
        if kw.get("see_in") or kw.get("door", 0) > 0:
            L2 = Light(dict(kw, fog=0))
            _room_back(P, d, c, t, L2, kw)
            for q in sorted(in_cast, key=lambda q: -P.depth(q[0], q[1], q[2])):
                q[3]()
        if kw.get("house", 1):
            _house_body(P, d, c, t, L, kw)
    if P.depth(0, PY, ZP0) > 0.3 or P.depth(0, PY, ZP1) > 0.3 or abs(P.f[1]) > .9:
        _porch_floor(P, d, c, L, kw)
    items = []
    near = kw.get("near", 0.55)
    maxd = kw.get("far", 26.0)
    skip = kw.get("skip", [])      # [[x, z, r], ...]: trampled spots (nothing grows there)
    clear = kw.get("clear")        # [x0, z0, x1, z1, r]: nothing grows along the camera's own track (no pops)
    extra = [dict(x=q[0], z=q[1], h=q[2], r=q[3], a=1.0 + i, d=q[4] if len(q) > 4 else .5, j=0.0, n=700 + i, keep=True) for i, q in enumerate(kw.get("extra", []))]
    for f in FLOWERS + extra:  # extra [[x, z, height, radius, delay]]: a flower placed by hand for this shot
        if f.get("keep"):
            pass
        elif clear and _seg_d(f["x"], f["z"], clear) < clear[4]:
            continue
        if not f.get("keep") and any(math.hypot(f["x"] - s[0], f["z"] - s[1]) < s[2] for s in skip):
            continue
        dep = P.depth(f["x"], f["h"], f["z"])
        if dep < near or dep > maxd:
            b = P.depth(f["x"], 0, f["z"])
            if abs(P.f[1]) < .9 or b < near:
                continue
        x, y = P.p(f["x"], f["h"], f["z"])
        m = 1.6 * P.F / max(dep, .3)
        X, Y = c.p(x, y)
        if abs(P.f[1]) < .9:
            if not (-m * c.z * c.ss < X < (W + m * c.z) * c.ss):
                continue
        elif P.f[1] > 0 and math.hypot(f["x"] - P.pos[0], f["z"] - P.pos[2]) > kw.get("up_r", 4.2):
            continue
        elif P.f[1] < 0 and not (-m < X / c.ss < W + m and -m < Y / c.ss < H + m):
            continue
        pose = flower_pose(f, kw, t)
        items.append((P.depth(*pose[0]) if abs(P.f[1]) > .9 else dep, lambda f=f, pose=pose: draw_flower(P, d, c, f, pose, L)))
    for X, Y, Z, fn in out_cast:
        items.append((P.depth(X, Y + (1.2 if abs(P.f[1]) > .9 else 0), Z) if abs(P.f[1]) > .9 else P.depth(X, 1.9, Z), fn))
    if P.depth(0, 1.5, ZP0) > .3 and abs(P.f[1]) < .9 or inside:
        items.append((P.depth(0, 1.5, ZP0 + .06), lambda: _porch_front(P, d, c, L, kw)))
    if kw.get("debris"):
        items.append((P.depth(kw.get("rx", 0), 1.8, kw.get("rz", 0)), lambda: _debris(P, d, c, t, L, kw)))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if inside:
        L2 = Light(dict(kw, fog=0))
        _inside_shell(P, d, c, L2)
        _front_wall_inside(P, d, c, t, L2, kw)
        for q in sorted(in_cast, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
            q[3]()


def _debris(P, d, c, t, L, kw):
    """Leaves and petals thrown into the air where it is breaking through."""
    rx, rz = kw.get("rx", 0.0), kw.get("rz", 0.0)
    for i in range(26):
        per = 0.55 + (i * 37 % 10) * 0.05
        u = ((t + i * 0.211) % per) / per
        a = i * 2.4
        x, z = rx + math.cos(a) * (0.25 + 1.1 * u), rz + math.sin(a) * (0.2 + 0.6 * u) - 0.4 * u
        y = 1.3 + 2.4 * u * (1.35 - u) + (i % 5) * 0.12
        dep = P.depth(x, y, z)
        if dep < 0.8:
            continue
        X, Y = P.p(x, y, z)
        r = P.F * (0.05 + 0.02 * (i % 3)) / dep * min(1.0, 5 * (1 - u), 6 * u)
        b = a + t * 7 * (1 if i % 2 else -1)
        ca, sa = math.cos(b) * r, math.sin(b) * r
        poly(d, c, [(X - ca, Y - sa), (X - sa * .4, Y + ca * .4), (X + ca, Y + sa), (X + sa * .4, Y - ca * .4)],
             L.tone(PETAL if i % 3 else LEAF, L.warm(x, y, z) + .12, dep), w=1.4)


def _inside_shell(P, d, c, L):
    """Floor, ceiling and side walls seen when looking at the front wall from inside."""
    _planks(P, d, c, L)
    P.quad(d, c, [(-RX, RY, ZP1), (RX, RY, ZP1), (RX, RY, RZ), (-RX, RY, RZ)], L.tone((112, 106, 92), L.warm(0, RY, 21)), w=0)
    for s in (-1, 1):
        for j in range(12):
            za, zb = ZP1 + j * .35, ZP1 + (j + 1) * .35
            P.quad(d, c, [(s * RX, PY, za), (s * RX, PY, zb), (s * RX, RY, zb), (s * RX, RY, za)], L.tone(WALLP_D, L.warm(s * RX, 1.8, (za + zb) / 2)), w=0)
        P.seg(d, c, (s * RX, PY, ZP1), (s * RX, RY, ZP1), w=2)


SETS = {"farm": (farm, None)}
WORLD = {"farm": farm_cam}
