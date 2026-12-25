"""'The Fifth Reindeer' (ep027): Holly Hill Christmas tree farm on the night after Christmas, the reindeer pen and the barn.

Set `rfarm` (one 3D world, metres, y up, snow at y = 0). The pen: a wooden rail fence x -4.5..4.5, z 3..10 (string lights along
  the top rail), its gate in the front fence (x -.75..+.75 at z 3, hinged at x -.75, swings out towards -z: gate 0..1). The red barn
  behind it (x -3.5..3.5, z 10..16), big door open (x -1.3..1.3, 2.6 high), dark inside with hay, a lamp over the door. Feed
  trough on the right inside the pen (x 2.4..3.8, z 4..4.5). Lamp post at (-5.6, z 2.2). Rows of Christmas trees all round,
  the farm's gift shack (closed) at the left of the gate path. The camera is free (ex ey ez / tx ty tz or pitch yaw / F).
  kw: lamp 0..1 (barn lamp), post 0..1 (lamp post), lights 0..1 (string lights), gate 0..1, clean = [x, z, r] (a circle of
  untouched snow, where the fifth one stands), prints 0..1 (trampled snow in the pen), beam = {"x", "z", "yaw", "k"} (Nico's
  flashlight beam lying on the snow), dark 0..1.
"""
import math
from .draw import OUT, W, H, rect, poly, circ, ell, line, shade, mix, glow, lerp
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props

PEN = (-4.5, 4.5, 3.0, 10.0)
GATE = (-0.75, 0.75)
BARN = (-3.5, 3.5, 10.0, 16.0)
DOORB = (-1.3, 1.3, 2.6)
TROUGH = (-4.25, -2.95, 6.9, 7.35)
POST = (-5.6, 2.2)
SNOW = (210, 218, 238)
WOODC = (120, 92, 66)
FAIRY = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def rcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", -2.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.0), kw.get("tz", 6.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light(kw):
    dk = 1 - kw.get("dark", 0.0)
    amb = (.34 * dk + .04, .37 * dk + .04, .52 * dk + .06)
    L = [(0.0, 3.0, 9.6, 1.0 * kw.get("lamp", 1.0) * dk, (1.25, .95, .62), 3.6),
         (POST[0] + .6, 3.6, POST[1], .9 * kw.get("post", 1.0) * dk, (1.2, .95, .7), 4.2)]
    b = kw.get("beam")
    if b and b.get("k", 0) > 0:
        L.append((b["x"] + math.sin(math.radians(b.get("yaw", 0))) * 2.5, 1.0, b["z"] + math.cos(math.radians(b.get("yaw", 0))) * 2.5,
                  .9 * b["k"], (1.2, 1.15, 1.0), 1.6))
    return Lamps(amb, L)


def actor_light(kw):
    L = light(kw)
    return lambda x, y, z: L.mul(x, y, z)


def _glowpt(P, d, c, q, col, k, r=.03, halo=3.0):
    if P.depth(*q) < .2 or k <= 0:
        return
    sx, sy = P.p(*q)
    rr = max(1.2, P.F * r / P.depth(*q))
    glow(d, c, circle=(sx, sy, rr * halo), col=col, alpha=.33 * k, blur=rr)
    circ(d, c, sx, sy, rr, fill=mix((60, 60, 60), col, max(.3, k)), w=1.0)


def _hull(pts):
    pts = sorted(set((round(p[0], 2), round(p[1], 2)) for p in pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _xtree(P, d, c, L, x, z, hgt, snow=1.0):
    """A farm Christmas tree (a cone in layers, snow on its branches)."""
    if P.depth(x, hgt / 2, z) < .4:
        return
    for i in range(4):
        yb = hgt * (.08 + i * .22)
        rb = hgt * (.36 - i * .07)
        base = [P.p(x + math.cos(a) * rb, yb, z + math.sin(a) * rb) for a in [j * math.pi / 8 for j in range(16)]]
        poly(d, c, _hull(base + [P.p(x, yb + hgt * .36, z)]), L.tone((36, 78, 58), x, yb, z), w=1.3)
        if snow:
            top = [P.p(x + math.cos(a) * rb * .55, yb + hgt * .2, z + math.sin(a) * rb * .55) for a in [j * math.pi / 8 for j in range(16)]]
            poly(d, c, _hull(top + [P.p(x, yb + hgt * .36, z)]), L.tone((226, 232, 246), x, yb + hgt * .3, z), w=0)
    P.seg(d, c, (x, 0, z), (x, hgt * .1, z), w=max(1.5, P.F * .06 / P.depth(x, .1, z)), fill=(60, 44, 34))


# ------------------------------------------------------------------ pieces
def _ground(P, d, c, L, kw, t):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(16, 20, 42), w=0)
    for i in range(80):  # stars
        a = _h(i, 1) * 2 * math.pi
        el = .1 + _h(i, 2) * .9
        q = (P.pos[0] + math.cos(a) * 90, P.pos[1] + el * 60, P.pos[2] + math.sin(a) * 90)
        if P.depth(*q) > 1:
            circ(d, c, *P.p(*q), 1.1 + _h(i, 3), fill=(220, 224, 244), w=0)
    mq = (30.0, 32.0, 70.0)  # the moon
    if P.depth(*mq) > 1:
        sx, sy = P.p(*mq)
        r = P.F * 2.2 / P.depth(*mq)
        glow(d, c, circle=(sx, sy, r * 3), col=(220, 230, 255), alpha=.18, blur=r)
        circ(d, c, sx, sy, r, fill=(236, 240, 250), w=0)
    # snow ground in big cells (light falls off), slightly bluish far away
    def pat(u, v):
        return SNOW
    _grid(P, d, c, L, SNOW, "y", 0, -40, 40, -20, 60, 32, 32, pat=pat)
    _grid(P, d, c, L, SNOW, "y", .001, -10, 10, -4, 18, 40, 44, pat=pat)   # finer near the pen (the lamps' light falls off smoothly)
    # the path from the gate to the shack / parking, trodden grey
    _q(P, d, c, None, [(-0.7, .004, -12), (0.7, .004, -12), (0.7, .004, 3.0), (-0.7, .004, 3.0)], L.tone((170, 176, 196), 0, 0, -2), w=0)
    # trampled snow inside the pen (the real reindeer walk everywhere) - except where the fifth one stands
    pk = kw.get("prints", 1.0)
    cl = kw.get("clean")
    if pk > 0:
        x0, x1, z0, z1 = PEN
        _q(P, d, c, None, [(x0, .003, z0), (x1, .003, z0), (x1, .003, z1), (x0, .003, z1)], L.tone((176, 180, 200), 0, 0, 6), w=0)
        if cl:
            ring = [(cl[0] + math.cos(a) * cl[2], .005, cl[1] + math.sin(a) * cl[2]) for a in [i * math.pi / 14 for i in range(28)]]
            if all(P.depth(*q) > .1 for q in ring):
                P.quad(d, c, ring, L.tone(SNOW, cl[0], 0, cl[1], k=1.04), w=0)
        for i in range(220):  # hoof prints (little split ovals)
            x = x0 + .3 + _h(i, 7) * (x1 - x0 - .6)
            z = z0 + .3 + _h(i, 8) * (z1 - z0 - .6)
            if cl and math.hypot(x - cl[0], z - cl[1]) < cl[2]:
                continue
            q = (x, .006, z)
            if P.depth(*q) > .3:
                sx, sy = P.p(*q)
                r = P.F * .035 / P.depth(*q)
                sq = max(.25, abs(P.f[1]) + .3 * (1 - abs(P.f[1])))
                for dx in (-.4, .4):
                    ell(d, c, sx + dx * r, sy, r * .35, r * .5 * sq, fill=L.tone((120, 124, 146), x, 0, z), w=0)


def _barn(P, d, c, L, kw, t):
    x0, x1, z0, z1 = BARN
    hgt, ridge = 3.2, 5.6
    red, red_d = (160, 46, 40), (128, 36, 32)
    a, b, dh = DOORB
    # inside (seen through the open door): dark, hay bales, a stall
    if P.pos[2] < z0:
        _q(P, d, c, None, [(a, 0, z0 + .02), (b, 0, z0 + .02), (b, dh, z0 + .02), (a, dh, z0 + .02)], (20, 16, 14), w=0)
        Li = Lamps((.12, .1, .1), [(0.0, 2.5, z0 + .3, .5 * kw.get("lamp", 1.0), (1.2, .9, .6), 1.6)])
        _grid(P, d, c, Li, (90, 70, 50), "y", .002, a, b, z0, z0 + 4, 4, 4)
        _grid(P, d, c, Li, (70, 50, 40), "z", z0 + 4, a, b, 0, dh, 4, 3)
        for i, (bx, bz, by) in enumerate(((-.9, z0 + 2.6, 0), (.6, z0 + 3.2, 0), (.3, z0 + 3.2, .5), (-1.0, z0 + 3.3, .5))):
            _box(P, d, c, Li, bx - .35, by, bz - .25, bx + .35, by + .5, bz + .25, (200, 170, 90), w=1.2)
    # the front wall around the door
    def wp(u, v):
        return red if int((u + 10) / .35) % 2 else red_d
    _grid(P, d, c, L, red, "z", z0, x0, x1, 0, hgt, 20, 6, holes=[(a, b, 0, dh)], pat=wp)
    _q(P, d, c, L, [(x0 - .2, hgt, z0 - .01), (x1 + .2, hgt, z0 - .01), (0, ridge, z0 - .01)], red, w=1.6)
    for side, xx in ((-1, x0), (1, x1)):
        if (P.pos[0] - xx) * side > 0:
            _grid(P, d, c, L, red_d, "x", xx, z0, z1, 0, hgt, 8, 4)
    _q(P, d, c, L, [(x0 - .3, hgt - .05, z0 - .3), (0, ridge, z0 - .3), (0, ridge, z1 + .3), (x0 - .3, hgt - .05, z1 + .3)], (70, 64, 66), w=1.4)
    _q(P, d, c, L, [(x1 + .3, hgt - .05, z0 - .3), (0, ridge, z0 - .3), (0, ridge, z1 + .3), (x1 + .3, hgt - .05, z1 + .3)], (60, 56, 58), w=1.4)
    for xx in (-1, 1):  # snow on the roof
        _q(P, d, c, L, [(xx * (3.8), hgt - .02, z0 - .3), (xx * 1.2, ridge - .7, z0 - .3), (xx * 1.2, ridge - .7, z1 + .3), (xx * 3.8, hgt - .02, z1 + .3)],
           (232, 236, 248), w=0)
    # white trim: door frame + X braces on the slid-open doors
    for (u0, u1) in ((a - 1.3, a), (b, b + 1.3)):
        _q(P, d, c, L, [(u0, 0, z0 - .03), (u1, 0, z0 - .03), (u1, dh, z0 - .03), (u0, dh, z0 - .03)], red_d, w=1.4)
        for p0, p1 in (((u0, 0), (u1, dh)), ((u0, dh), (u1, 0)), ((u0, 0), (u0, dh)), ((u1, 0), (u1, dh)), ((u0, dh), (u1, dh))):
            P.seg(d, c, (p0[0], p0[1], z0 - .04), (p1[0], p1[1], z0 - .04), w=max(1.5, P.F * .05 / max(1.0, P.depth(u0, 1, z0))),
                  fill=L.tone((236, 232, 224), u0, 1, z0))
    # hay loft door + the lamp over the big door
    _q(P, d, c, L, [(-.6, 3.5, z0 - .02), (.6, 3.5, z0 - .02), (.6, 4.5, z0 - .02), (-.6, 4.5, z0 - .02)], (40, 30, 28), w=1.4)
    lk = kw.get("lamp", 1.0)
    q = (0.0, 2.95, z0 - .25)
    _box(P, d, c, L, -.05, 2.95, z0 - .3, .05, 3.0, z0, (40, 40, 44), w=1.0)
    if P.depth(*q) > .2:
        sx, sy = P.p(*q)
        rr = P.F * .14 / P.depth(*q)
        poly(d, c, [(sx - rr, sy), (sx + rr, sy), (sx + rr * .5, sy - rr * .7), (sx - rr * .5, sy - rr * .7)], (40, 44, 40), w=1.2)
        ell(d, c, sx, sy + rr * .15, rr * .45, rr * .3, fill=mix((90, 80, 60), (255, 230, 160), lk), w=1.0)
        if lk > 0:
            glow(d, c, circle=(sx, sy, rr * 6), col=(255, 210, 150), alpha=.3 * lk, blur=rr * 2)
    # a wreath on the loft door
    q = (0, 4.0, z0 - .04)
    if P.depth(*q) > .2:
        sx, sy = P.p(*q)
        rr = P.F * .3 / P.depth(*q)
        circ(d, c, sx, sy, rr, fill=None, outline=(40, 110, 60), w=max(2, rr * .4))
        circ(d, c, sx, sy + rr, rr * .25, fill=(200, 40, 40), w=1)


def _fence_items(P, d, c, L, kw, t):
    x0, x1, z0, z1 = PEN
    items = []
    lk = kw.get("lights", 1.0)
    posts = []
    n_x = 7
    for i in range(n_x):
        x = x0 + (x1 - x0) * i / (n_x - 1)
        posts += [(x, z0), (x, z1)]
    for j in range(1, 5):
        z = z0 + (z1 - z0) * j / 5
        posts += [(x0, z), (x1, z)]
    posts.append((GATE[0], z0))
    posts.append((GATE[1], z0))
    for (x, z) in set(posts):
        def fp(x=x, z=z):
            _box(P, d, c, L, x - .07, 0, z - .07, x + .07, 1.4, z + .07, WOODC, w=1.2)
            _box(P, d, c, L, x - .08, 1.4, z - .08, x + .08, 1.45, z + .08, (236, 240, 250), w=0)  # snow cap
        items.append((P.depth(x, .7, z), fp))
    # rails between neighbouring posts (each rail span its own item)
    spans = []
    xs = [x0 + (x1 - x0) * i / (n_x - 1) for i in range(n_x)]
    zs = [z0 + (z1 - z0) * j / 5 for j in range(6)]
    for a, b in zip(xs, xs[1:]):
        spans.append(((a, z1), (b, z1)))
        if b <= GATE[0] or a >= GATE[1]:
            spans.append(((a, z0), (b, z0)))
        else:
            if a < GATE[0]:
                spans.append(((a, z0), (GATE[0], z0)))
            if b > GATE[1]:
                spans.append(((GATE[1], z0), (b, z0)))
    for a, b in zip(zs, zs[1:]):
        spans.append(((x0, a), (x0, b)))
        spans.append(((x1, a), (x1, b)))
    for (pa, pb) in spans:
        def fr(pa=pa, pb=pb):
            for y in (.45, .9, 1.32):
                _rail(P, d, c, L, pa, pb, y)
            # string lights along the top rail
            n = int(math.hypot(pb[0] - pa[0], pb[1] - pa[1]) / .25)
            for k in range(n):
                u = (k + .5) / n
                q = (lerp(pa[0], pb[0], u), 1.24 - .05 * math.sin(u * math.pi), lerp(pa[1], pb[1], u))
                _glowpt(P, d, c, q, FAIRY[(k + int(pa[0] * 3 + pa[1] * 5)) % 4], lk * (.75 + .25 * math.sin(t * 2 + k)), r=.025)
        mx, mz = (pa[0] + pb[0]) / 2, (pa[1] + pb[1]) / 2
        items.append((P.depth(mx, .8, mz), fr))
    # the gate (rails on a frame), hinged at GATE[0]
    g = kw.get("gate", 0.0)
    ang = math.radians(-100 * g)

    def gate():
        L_ = GATE[1] - GATE[0]
        ex_, ez_ = GATE[0] + math.cos(ang) * L_, z0 + math.sin(ang) * L_
        for y in (.3, .75, 1.2):
            _rail(P, d, c, L, (GATE[0], z0), (ex_, ez_), y, col=(150, 116, 84))
        P.seg(d, c, (ex_, 0.15, ez_), (ex_, 1.25, ez_), w=max(2, P.F * .06 / max(.5, P.depth(ex_, .7, ez_))), fill=L.tone((150, 116, 84), ex_, .7, ez_))
        P.seg(d, c, (GATE[0], .3, z0), (ex_, 1.2, ez_), w=max(1.5, P.F * .04 / max(.5, P.depth(ex_, .7, ez_))), fill=L.tone((130, 100, 74), ex_, .7, ez_))
    gx, gz = GATE[0] + math.cos(ang) * .75, z0 + math.sin(ang) * .75
    items.append((P.depth(gx, .8, gz), gate))
    return items


def _rail(P, d, c, L, pa, pb, y, col=WOODC):
    a, b = (pa[0], y, pa[1]), (pb[0], y, pb[1])
    if P.depth(*a) < .1 and P.depth(*b) < .1:
        return
    dep = max(.3, min(max(P.depth(*a), .3), max(P.depth(*b), .3)))
    w_ = max(1.5, P.F * .07 / dep)
    P.seg(d, c, a, b, w=w_ + 2.5, fill=OUT)
    P.seg(d, c, a, b, w=w_, fill=L.tone(col, (pa[0] + pb[0]) / 2, y, (pa[1] + pb[1]) / 2))
    P.seg(d, c, (a[0], y + .04, a[2]), (b[0], y + .04, b[2]), w=max(1.0, w_ * .35), fill=L.tone((236, 240, 250), a[0], y, a[2]))  # snow on the rail


def _trough(P, d, c, L, kw):
    x0, x1, z0, z1 = TROUGH
    _box(P, d, c, L, x0, 0, z0, x1, .5, z1, (110, 84, 60), w=1.4)
    _q(P, d, c, L, [(x0 + .05, .5, z0 + .05), (x1 - .05, .5, z0 + .05), (x1 - .05, .5, z1 - .05), (x0 + .05, .5, z1 - .05)], (200, 170, 90), w=1.0)


def _shack(P, d, c, L, kw, t):
    x0, x1, z0, z1 = -8.5, -5.5, -3.5, -1.0
    _box(P, d, c, L, x0, 0, z0, x1, 2.4, z1, (150, 120, 90), w=1.4)
    _q(P, d, c, L, [(x0 - .2, 2.4, z0 - .3), (x1 + .2, 2.4, z0 - .3), (x1 + .2, 3.0, (z0 + z1) / 2), (x0 - .2, 3.0, (z0 + z1) / 2)], (230, 234, 246), w=1.2)
    q = [(x1 + .01, 1.6, z0 + .2), (x1 + .01, 1.6, z1 - .2), (x1 + .01, 2.2, z1 - .2), (x1 + .01, 2.2, z0 + .2)]
    if all(P.depth(*qq) > .3 for qq in q) and P.pos[0] > x1:
        P.quad(d, c, q, (240, 236, 220), w=1.4)
        sp = [P.p(*qq) for qq in q]
        props.fit_text(d, c, "HOLLY HILL FARM", min(s_[0] for s_ in sp) + 4, min(s_[1] for s_ in sp) + 2, max(s_[0] for s_ in sp) - 4,
                       max(s_[1] for s_ in sp) - 2, color=(160, 40, 40), max_px=40)
    for j in range(12):
        q = (x1 + .05, 2.38, z0 + (z1 - z0) * j / 11)
        _glowpt(P, d, c, q, FAIRY[j % 4], kw.get("lights", 1.0) * .8, r=.03)


def _lamppost(P, d, c, L, kw):
    x, z = POST
    P.seg(d, c, (x, 0, z), (x, 3.8, z), w=max(2, P.F * .1 / max(1.0, P.depth(x, 2, z))), fill=(36, 36, 40))
    P.seg(d, c, (x, 3.8, z), (x + .6, 3.8, z), w=max(2, P.F * .06 / max(1.0, P.depth(x, 3.8, z))), fill=(36, 36, 40))
    q = (x + .6, 3.7, z)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        rr = P.F * .16 / P.depth(*q)
        ell(d, c, sx, sy, rr * 1.2, rr * .5, fill=mix((90, 80, 60), (255, 226, 160), kw.get("post", 1.0)), w=1.2)
        glow(d, c, circle=(sx, sy, rr * 6), col=(255, 200, 140), alpha=.3 * kw.get("post", 1.0), blur=rr * 2)


def _beam(P, d, c, kw):
    b = kw.get("beam")
    if not b or b.get("k", 0) <= 0:
        return
    x, z, yw = b["x"], b["z"], math.radians(b.get("yaw", 0.0))
    fx, fz = math.sin(yw), math.cos(yw)
    rx, rz = fz, -fx
    pts = [(x + rx * .1, .01, z + rz * .1), (x - rx * .1, .01, z - rz * .1)]
    far = [(x + fx * 4 - rx * 1.0, .01, z + fz * 4 - rz * 1.0), (x + fx * 4 + rx * 1.0, .01, z + fz * 4 + rz * 1.0)]
    q = pts + far
    if all(P.depth(*qq) > .1 for qq in q):
        glow(d, c, [P.p(*qq) for qq in q], col=(255, 250, 220), alpha=.22 * b["k"], blur=12)


def rfarm(d, c, t=0.0, _cast=(), **kw):
    P = rcam(kw)
    L = light(kw)
    _ground(P, d, c, L, kw, t)
    _beam(P, d, c, kw)
    items = []
    # tree rows (the farm): behind the barn, both sides, and behind the camera's side
    for row in range(5):
        for k in range(-9, 10):
            x = k * 2.6 + (row % 2) * 1.3
            z = 19 + row * 3.0
            items.append((P.depth(x, 1, z), lambda x=x, z=z, r=row, k=k: _xtree(P, d, c, L, x, z, 2.2 + _h(k, r) * .9)))
    for side in (-1, 1):
        for row in range(3):
            for k in range(8):
                x = side * (7.5 + row * 2.8)
                z = 2 + k * 2.4 + (row % 2) * 1.2
                if side < 0 and z < 0:
                    continue
                items.append((P.depth(x, 1, z), lambda x=x, z=z, r=row, k=k, s=side: _xtree(P, d, c, L, x, z, 2.0 + _h(k + 3 * s, r) * .9)))
    items.append((P.depth(0, 2.5, BARN[2]) + .01, lambda: _barn(P, d, c, L, kw, t)))
    items.append((P.depth((TROUGH[0] + TROUGH[1]) / 2, .3, (TROUGH[2] + TROUGH[3]) / 2), lambda: _trough(P, d, c, L, kw)))
    items.append((P.depth(-7, 1.2, -2.2), lambda: _shack(P, d, c, L, kw, t)))
    items.append((P.depth(POST[0], 1.5, POST[1]), lambda: _lamppost(P, d, c, L, kw)))
    items += _fence_items(P, d, c, L, kw, t)
    for x, y, z, fn in _cast:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97:
                glow(d, c, [P.p(x + math.cos(q) * .45, .008, z + math.sin(q) * .25) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(40, 44, 70), alpha=.3, blur=P.F * .04 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    # falling snow
    for i in range(110):
        x = P.pos[0] - 7 + _h(i, 1) * 14
        z = P.pos[2] + .6 + _h(i, 2) * 12
        y = (_h(i, 3) * 6 - t * .6) % 6.0
        if P.depth(x, y, z) > .3:
            sx, sy = P.p(x, y, z)
            circ(d, c, sx, sy, max(1.0, P.F * .02 / P.depth(x, y, z)), fill=(236, 240, 255), w=0)


def rfarm_top(d, c, t=0.0, **kw):
    g = kw.get("grab")
    if g:
        from .chars_deer import grab_hands
        grab_hands(d, c, g.get("k", 0.0), t, g.get("hx", 360), g.get("hy", 560), g.get("hs", 1.0))


SETS = {"rfarm": (rfarm, None, rfarm_top)}
WORLD = {"rfarm": rcam}
LIGHTS = {"rfarm": actor_light}
