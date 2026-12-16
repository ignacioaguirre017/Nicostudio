"""Route 40 at night (ep015 'Exact Change'): the lonely toll booth, the gate and the car that gets longer. One 3D world.

World (metres): the road runs along Z, cars drive towards +Z in the lane round X = 0. The booth stands on its island at
X -3.0..-1.5, Z -0.95..0.95 (floor y = 0.18) and serves the driver's side (the side that faces -X).

Set `toll` (camera ex ey ez / tx ty tz or pitch, yaw / F):
  car = {"z": where the driver sits, "n": passengers behind him, "kinds": [...], "dome": 0..1 light inside, "head": 0..1
         headlights, "turn": 0..1 all the heads turn from the road to `look`, "smile", "body": 1 = what they grow from shows,
         "back": 0..1 the rear door swings open, "door_n"}
  look = [x, y, z] the point the heads look at     gate 0..1 (1 = up)    sign 0..1    inside 0..1 booth light
  crawl = {"path": [[x, y, z], ...], "adv": metres, "heads": [...], "grow", "from_car": 1 (comes out of the back door), ...}
  slide 0..1 = the service window is pushed open     roof 0 = no roof (top view: the skylight always shows the inside)
Actors with wx / wz stand in the same world (Nico in the booth: wy = 0.18).
Set `tollwall`: the photographs of the workers before him (frontal, 2D).
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc
from .proj import Proj
from . import props
from .sets_xray import Lamps, _grid, _q, _box, _look
from .chars_toll import thead, look_yaw, crawler_items, toll_head, SKIN

BX0, BX1, BZ, BY, BH = -3.0, -1.5, .95, .18, 2.5
SILL, TOP = 1.12, 2.12
ROAD = (74, 78, 88)
GRASS = (52, 66, 58)
CARC = (122, 40, 44)
WOODP = (150, 104, 62)
TRIM = (196, 200, 206)
BOOTHC = (226, 222, 206)
BOOTH_D = (70, 120, 120)
CW = .92
ROOF, BELT = 1.86, 1.04


def tcam(kw):
    e = (kw.get("ex", 3.0), kw.get("ey", 1.5), kw.get("ez", 7.0))
    pitch, yaw = _look(e, (kw.get("tx", -1.0), kw.get("ty", 1.2), kw.get("tz", 0.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def lights(kw, car_in=False):
    k = kw.get("inside", 1.0)
    L = [(-2.25, 2.3, 0, .95 * k, (1.1, .95, .66), 1.15), (-1.0, 2.4, 0, .34 * k, (1.1, .92, .6), 1.5), (-3.8, 4.4, 2.6, .62 * kw.get("lamp", 1.0), (1.0, .86, .6), 2.6)]
    car = kw.get("car")
    if car:
        h = car.get("head", 1.0)
        z = car.get("z", 0.0) + 3.6
        for x in (-.6, .6):
            L.append((x, .5, z, .62 * h, (1.0, .97, .85), 1.5))
        L.append((0, .5, z + 2.6, .4 * h, (1.0, .97, .85), 2.2))
        L.append((0, .5, rear_z(car) - .7, .30, (1.1, .22, .16), .9))
        if car.get("dome", 0) > 0:
            L.append((-1.5, 1.4, car.get("z", 0) - 1.0, .3 * car["dome"], (1.0, .95, .75), 1.1))
    for q in kw.get("glows", []):
        L.append((q[0], q[1], q[2], q[3], (1.0, .95, .85), q[4] if len(q) > 4 else 1.2))
    return Lamps((.21, .25, .37), L)


def actor_light(kw):
    L = lights(kw)
    return lambda x, y, z: L.mul(x, y, z)


def rear_z(car):
    return car.get("z", 0.0) - car.get("n", 0) * 1.0 - 1.25


def tinted(d, rgb, fn):
    """Draw fn(layer) multiplied by a light colour."""
    from PIL import Image, ImageDraw
    if min(rgb) > .985:
        fn(d)
        return
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(layer))
    bb = layer.getbbox()
    if bb:
        p = layer.crop(bb)
        r, g, b, a = p.split()
        r, g, b = (q.point(lambda v, k=k: int(v * min(1.0, k))) for q, k in zip((r, g, b), rgb))
        img.paste(Image.merge("RGB", (r, g, b)), bb[:2], a)


# ------------------------------------------------------------------ the night outside
def _pines():
    rnd = random.Random(40)
    out = []
    for i in range(90):
        sx = rnd.choice((-1, 1))
        out.append((sx * rnd.uniform(9, 26), rnd.uniform(-46, 52), rnd.uniform(5, 9.5), rnd.random()))
    return out


PINES = _pines()


def _outside(P, d, c, t, L, kw):
    flat = abs(P.f[1]) > .9
    top, hor = (9, 12, 28), (40, 48, 74)
    if flat:
        rect(d, c, -900, -900, W + 900, H + 900, fill=L.tone(GRASS, 12, 0, 12), w=0)
    else:
        hy = P.p(P.pos[0] + P.f[0] * 900, P.pos[1], P.pos[2] + P.f[2] * 900)[1]
        rect(d, c, -900, -2500, W + 900, H + 1500, fill=top, w=0)
        for i in range(30):
            k = i / 29
            rect(d, c, -900, hy - 560 + i * 560 / 30, W + 900, hy + 4, fill=mix(top, hor, k ** 1.8), w=0)
        rnd = random.Random(4)
        for i in range(220):
            a, e = rnd.uniform(0, 6.283), rnd.uniform(.05, 1.3)
            q = (P.pos[0] + math.sin(a) * math.cos(e) * 500, P.pos[1] + math.sin(e) * 500, P.pos[2] + math.cos(a) * math.cos(e) * 500)
            if P.depth(*q) > 5:
                x, y = P.p(*q)
                if -40 < x < W + 40 and -40 < y < H:
                    circ(d, c, x, y, .9 + (i % 5 == 0) * .8, fill=mix(top, (214, 222, 255), .5 + .25 * math.sin(t + i)), w=0)
        rect(d, c, -900, hy, W + 900, H + 1800, fill=mix(hor, (20, 28, 36), .75), w=0)
    fog = lambda col, dep: mix(col, (34, 42, 64), min(.85, max(0, (dep - 9) / 34)))

    def cells(x0, x1, nx, z0, z1, nz, col):
        for i in range(nx):
            for j in range(nz):
                a, b = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                g, h = z0 + (z1 - z0) * j / nz, z0 + (z1 - z0) * (j + 1) / nz
                q = [(a, 0, g), (b, 0, g), (b, 0, h), (a, 0, h)]
                if all(P.depth(*z) < .08 for z in q):
                    continue
                m = ((a + b) / 2, 0, (g + h) / 2)
                P.quad(d, c, q, fog(L.tone(col(m[0], m[2]) if callable(col) else col, *m), abs(P.depth(*m))), w=0)
    # grass, then the road: finer cells near the booth
    for x0, x1, nx in ((-40, -9, 3), (-9, -4.2, 5), (5.4, 10, 4), (10, 40, 3)):
        cells(x0, x1, nx, -44, -10, 10, GRASS)
        cells(x0, x1, nx, -10, 12, 22, GRASS)
        cells(x0, x1, nx, 12, 56, 12, GRASS)
    cells(-4.2, 5.4, 10, -44, -10, 14, ROAD)
    cells(-4.2, 5.4, 22, -10, 12, 48, ROAD)
    cells(-4.2, 5.4, 10, 12, 56, 16, ROAD)
    for x in (-4.0, 5.2):  # edge lines
        for j in range(50):
            z = -44 + j * 2
            if P.depth(x, 0, z) > .1 or P.depth(x, 0, z + 2) > .1:
                P.quad(d, c, [(x - .06, .002, z), (x + .06, .002, z), (x + .06, .002, z + 2), (x - .06, .002, z + 2)], fog(L.tone((214, 214, 206), x, 0, z + 1), abs(P.depth(x, 0, z + 1))), w=0)
    for j in range(-12, 15):  # dashes
        z = j * 4.0
        if P.depth(2.4, 0, z) > .1 and P.depth(2.4, 0, z + 2) > .1:
            P.quad(d, c, [(2.34, .002, z), (2.46, .002, z), (2.46, .002, z + 1.9), (2.34, .002, z + 1.9)], fog(L.tone((226, 190, 80), 2.4, 0, z + 1), abs(P.depth(2.4, 0, z + 1))), w=0)
    if flat:
        return
    for x, z, h, r in sorted(PINES, key=lambda q: -P.depth(q[0], 1, q[1])):
        dep = P.depth(x, 1, z)
        if dep < 2.5:
            continue
        col = fog((16, 24, 34), dep * .8)
        P.quad(d, c, [(x - .16 * P.r[0], 0, z - .16 * P.r[2]), (x + .16 * P.r[0], 0, z + .16 * P.r[2]), (x + .1 * P.r[0], 1.2, z + .1 * P.r[2]), (x - .1 * P.r[0], 1.2, z - .1 * P.r[2])], col, w=0)
        for k in range(4):
            y0, y1, w_ = h * (.14 + k * .19), h * (.46 + k * .18), h * (.24 - k * .045)
            P.quad(d, c, [(x - w_ * P.r[0], y0, z - w_ * P.r[2]), (x + w_ * P.r[0], y0, z + w_ * P.r[2]), (x, y1, z)], col, w=0)


def _lamp_post(P, d, c, L):
    x, z = -3.8, 3.2
    if P.depth(x, 2, z) < .3:
        return
    P.seg(d, c, (x, 0, z), (x, 4.6, z), w=P.F * .10 / P.depth(x, 2, z), fill=OUT)
    P.seg(d, c, (x, 0, z), (x, 4.6, z), w=P.F * .07 / P.depth(x, 2, z), fill=L.tone((120, 126, 134), x, 2, z))
    P.seg(d, c, (x, 4.55, z), (x + .9, 4.75, z - .4), w=P.F * .08 / P.depth(x, 4, z), fill=OUT)
    q = P.p(x + .9, 4.68, z - .4)
    r = P.F / P.depth(x + .9, 4.7, z - .4)
    glow(d, c, circle=(*q, .9 * r), col=(255, 214, 140), alpha=.30, blur=.4 * r)
    ell(d, c, *q, .24 * r, .11 * r, fill=(255, 240, 190), w=2)


def _gate(P, d, c, L, kw):
    """The barrier arm across the lane (gate 0 = down, 1 = up)."""
    z = 3.5
    if P.depth(-1.3, .8, z) < .3:
        return
    a = math.radians(82 * kw.get("gate", 0.0))
    _box(P, d, c, L, -1.5, 0, z - .16, -1.18, 1.05, z + .16, (214, 174, 60), w=2)
    n = 9
    LN = 3.4
    for i in range(n):
        u0, u1 = i / n * LN, (i + 1) / n * LN
        q = [(-1.2 + u0 * math.cos(a), .9 + u0 * math.sin(a) - .05, z - .18), (-1.2 + u1 * math.cos(a), .9 + u1 * math.sin(a) - .05, z - .18),
             (-1.2 + u1 * math.cos(a), .9 + u1 * math.sin(a) + .06, z - .18), (-1.2 + u0 * math.cos(a), .9 + u0 * math.sin(a) + .06, z - .18)]
        _q(P, d, c, L, q, (200, 46, 44) if i % 2 else (240, 240, 236), w=1.4)


# ------------------------------------------------------------------ the booth
def _wall(P, d, c, L, axis, pos, u0, u1, holes, kw, inside, col=None):
    cc = (lambda u, v: BOOTH_D if v < .92 else BOOTHC) if not inside else (lambda u, v: (150, 130, 100) if v < .92 else (196, 180, 140))
    LL = L
    _grid(P, d, c, LL, BOOTHC, axis, pos, u0, u1, BY, BH, 5, 6, holes=holes, pat=cc)


def booth_items(P, d, c, t, L, kw):
    """[(depth, draw)]: island, the four walls (each one seen from inside or outside), counter, roof."""
    out = []
    x, y, z = P.pos
    sl = kw.get("slide", 0.0)
    flat = abs(P.f[1]) > .9
    inside = BX0 < x < BX1 and -BZ < z < BZ and y < BH
    L_in = L
    L_out = Lamps(L.amb, [q for q in L.lamps if not (q[0] == -2.25 and q[1] == 2.3)])  # the inside lamp does not light the outer faces

    def frame(axis, pos, w0, w1, e):
        pt = (lambda u, v: (pos + e, v, u)) if axis == "x" else (lambda u, v: (u, v, pos + e))
        for a, b, g, h in ((w0 - .05, w0, SILL - .05, TOP + .05), (w1, w1 + .05, SILL - .05, TOP + .05), (w0, w1, TOP, TOP + .05), (w0, w1, SILL - .05, SILL)):
            _q(P, d, c, L, [pt(a, g), pt(b, g), pt(b, h), pt(a, h)], (90, 96, 104), w=1.6)

    def glassy(axis, pos, w0, w1):
        pt = (lambda u, v: (pos, v, u)) if axis == "x" else (lambda u, v: (u, v, pos))
        for a in (.12, .55):
            xa = w0 + (w1 - w0) * a
            ww = (w1 - w0) * .14
            g = [pt(xa + ww * .9, TOP - .04), pt(xa + ww * 1.9, TOP - .04), pt(xa + ww, SILL + .04), pt(xa, SILL + .04)]
            if all(P.depth(*q) > .12 for q in g):
                glow(d, c, [P.p(*q) for q in g], col=(210, 226, 255), alpha=.08, blur=3)

    def zwall(zz, sg):
        seen_in = (z < zz) if sg > 0 else (z > zz)
        def go():
            _wall(P, d, c, L_in if seen_in else L_out, "z", zz, BX0, BX1, [(BX0 + .2, BX1 - .2, SILL, TOP)], kw, seen_in)
            frame("z", zz, BX0 + .2, BX1 - .2, -.012 * sg if seen_in else .012 * sg)
            glassy("z", zz, BX0 + .2, BX1 - .2)
            _q(P, d, c, None, [(BX0, BY, zz), (BX1, BY, zz), (BX1, BH, zz), (BX0, BH, zz)], None, w=2.4)
        return go

    def front():  # the service window, towards the car
        seen_in = x < BX1
        _wall(P, d, c, L_in if seen_in else L_out, "x", BX1, -BZ, BZ, [(-.75, .75, SILL, TOP)], kw, seen_in)
        e = -.012 if seen_in else .012
        frame("x", BX1, -.75, .75, e)
        s0 = -.75 + 1.1 * 0  # a sliding pane: closed it fills the hole, open it is pushed to the left half
        a, b = -.75 + sl * .86, .75
        if sl < .99:
            ra = [(BX1 + e * 2, SILL, a), (BX1 + e * 2, SILL, b), (BX1 + e * 2, TOP, b), (BX1 + e * 2, TOP, a)]
            if all(P.depth(*q) > .1 for q in ra):
                glow(d, c, [P.p(*q) for q in ra], col=(170, 200, 230), alpha=.07)
            _q(P, d, c, L, [(BX1 + e * 2, SILL, a), (BX1 + e * 2, SILL, a + .05), (BX1 + e * 2, TOP, a + .05), (BX1 + e * 2, TOP, a)], (120, 128, 138), w=1.6)
            glassy("x", BX1, a, b)
        _q(P, d, c, None, [(BX1, BY, -BZ), (BX1, BY, BZ), (BX1, BH, BZ), (BX1, BH, -BZ)], None, w=2.4)
        if not seen_in:  # the little shelf for the money
            _box(P, d, c, L, BX1, SILL - .08, -.4, BX1 + .22, SILL - .03, .4, (150, 156, 164), w=1.6)

    def rear():
        seen_in = x > BX0
        _wall(P, d, c, L_in if seen_in else L_out, "x", BX0, -BZ, BZ, [], kw, seen_in)
        if seen_in:
            for i in range(1, 12):  # boards
                zq = -BZ + i * 2 * BZ / 12
                P.seg(d, c, (BX0 + .01, .94, zq), (BX0 + .01, BH, zq), w=1.2, fill=L.tone((150, 134, 100), BX0, 1.6, zq))
            _q(P, d, c, L, [(BX0 + .015, 1.98, -.8), (BX0 + .015, 1.98, .8), (BX0 + .015, 2.13, .8), (BX0 + .015, 2.13, -.8)], (60, 96, 98), w=1.6)
            if P.f[0] < -.8:
                a_, b_ = P.p(BX0 + .02, 2.12, -.77), P.p(BX0 + .02, 1.99, .77)
                props.fit_text(d, c, "NIGHT SHIFT - BOOTH 4", a_[0], a_[1], b_[0], b_[1], color=L.tone((240, 236, 214), BX0, 2, 0), max_px=abs(b_[1] - a_[1]) * .8)
            for i, zz in enumerate((-.52, 0, .52)):  # the three photographs
                zq = zz
                _q(P, d, c, L, [(BX0 + .02, 1.42, zq - .17), (BX0 + .02, 1.42, zq + .17), (BX0 + .02, 1.86, zq + .17), (BX0 + .02, 1.86, zq - .17)], (60, 50, 44), w=1.6)
                _q(P, d, c, L, [(BX0 + .03, 1.5, zq - .13), (BX0 + .03, 1.5, zq + .13), (BX0 + .03, 1.82, zq + .13), (BX0 + .03, 1.82, zq - .13)], (150, 184, 200) if i < 2 else (30, 30, 36), w=1)
                if i < 2 and P.depth(BX0, 1.64, zq) > .4:
                    X_, Y_ = P.p(BX0 + .04, 1.64, zq)
                    k_ = P.F / P.depth(BX0, 1.64, zq)
                    poly(d, c, [(X_ - .05 * k_, Y_ + .07 * k_), (X_ + .05 * k_, Y_ + .07 * k_), (X_ + .105 * k_, Y_ + .138 * k_), (X_ - .105 * k_, Y_ + .138 * k_)], (240, 130, 36), w=1)
                    thead(d, c, X_, Y_ - .02 * k_, k_ * .0015, kind=("red", "bald")[i], t=0)
        _q(P, d, c, None, [(BX0, BY, -BZ), (BX0, BY, BZ), (BX0, BH, BZ), (BX0, BH, -BZ)], None, w=2.4)

    def floor():
        _box(P, d, c, L, BX0 - .4, 0, -1.9, BX1 + .22, BY, 1.9, (150, 150, 148), w=2)
        for zz in (-1.9, 1.9):  # yellow ends of the island
            _box(P, d, c, L, BX0 - .4, 0, zz - .1, BX1 + .22, BY + .02, zz + .1, (226, 186, 60), w=1.5)
        if not flat:
            boards()

    def boards():
        _grid(P, d, c, L_in, (130, 112, 92), "y", BY + .002, BX0, BX1, -BZ, BZ, 8, 10)

    def counter():
        _box(P, d, c, L, BX1 - .42, 1.0, -.9, BX1 - .02, 1.06, .9, (176, 140, 98), w=2)
        _box(P, d, c, L, BX1 - .38, BY, -.88, BX1 - .32, 1.0, .88, (120, 92, 66), w=1.6)
        _box(P, d, c, L, BX1 - .36, 1.06, .42, BX1 - .06, 1.26, .78, (72, 78, 88), w=1.8)  # cash box
        q = P.p(BX1 - .37, 1.16, .6)
        if P.depth(BX1 - .37, 1.16, .6) > .2:
            circ(d, c, *q, P.F * .022 / P.depth(BX1 - .37, 1.16, .6), fill=(230, 190, 80), w=1.2)

    def ceiling():
        if y < BH:
            _grid(P, d, c, L_in, (150, 140, 116), "y", BH, BX0, BX1, -BZ, BZ, 5, 6)
            q = (-2.25, BH - .02, 0)
            if P.depth(*q) > .2:
                sx, sy = P.p(*q)
                r = P.F * .16 / P.depth(*q)
                ell(d, c, sx, sy, r, r * .5, fill=(255, 238, 180), w=2)
                glow(d, c, circle=(sx, sy, r * 3), col=(255, 220, 150), alpha=.22 * kw.get("inside", 1), blur=r)

    def roof():
        x0, x1, z0, z1 = BX0 - .12 if flat else BX0 - .22, BX1 + (.06 if flat else .3), -BZ - .22, BZ + .22
        LR = L_out
        if y > BH:
            sky = (BX0 + .16, BX1 - .12, -BZ + .14, BZ - .14)
            _grid(P, d, c, LR, (120, 70, 60), "y", BH + .16, x0, x1, z0, z1, 6, 8, holes=[sky])
            _q(P, d, c, None, [(x0, BH + .16, z0), (x1, BH + .16, z0), (x1, BH + .16, z1), (x0, BH + .16, z1)], None, w=2.6)
            _q(P, d, c, None, [(sky[0], BH + .16, sky[2]), (sky[1], BH + .16, sky[2]), (sky[1], BH + .16, sky[3]), (sky[0], BH + .16, sky[3])], None, w=6, outline=(96, 104, 112))
            P.seg(d, c, ((sky[0] + sky[1]) / 2, BH + .16, sky[2]), ((sky[0] + sky[1]) / 2, BH + .16, sky[3]), w=3.5, fill=(96, 104, 112))
            glow(d, c, [P.p(*q) for q in ((sky[0], BH + .16, sky[2]), (sky[1], BH + .16, sky[2]), (sky[1], BH + .16, sky[3]), (sky[0], BH + .16, sky[3]))], col=(255, 226, 160), alpha=.10)
        for (a, b) in (((x0, z0), (x1, z0)), ((x0, z1), (x1, z1)), ((x0, z0), (x0, z1)), ((x1, z0), (x1, z1))):
            _q(P, d, c, LR, [(a[0], BH, a[1]), (b[0], BH, b[1]), (b[0], BH + .16, b[1]), (a[0], BH + .16, a[1])], (130, 76, 64), w=2)

    def sign():
        if flat:
            return
        zz = BZ + .24 if z > 0 else -BZ - .24
        pts = [(-2.9, BH + .18, zz), (-1.6, BH + .18, zz), (-1.6, BH + .66, zz), (-2.9, BH + .66, zz)]
        if any(P.depth(*q) < .2 for q in pts):
            return
        k = kw.get("sign", 1.0)
        P.quad(d, c, pts, mix((46, 40, 36), (255, 226, 140), k), w=2.5)
        A, B = P.p(-2.82, BH + .62, zz), P.p(-1.68, BH + .22, zz)
        if abs(P.f[2]) > .45:
            props.fit_text(d, c, "TOLL", min(A[0], B[0]), A[1], max(A[0], B[0]), B[1], color=(110, 30, 26), max_px=abs(B[1] - A[1]) * .9)
        glow(d, c, [P.p(*q) for q in pts], col=(255, 220, 140), alpha=.2 * k, blur=P.F * .12 / P.depth(*pts[0]))
    if inside:
        def shell():
            floor()
            ceiling()
            ws = sorted([(P.depth(-2.25, 1.6, BZ), zwall(BZ, 1)), (P.depth(-2.25, 1.6, -BZ), zwall(-BZ, -1)), (P.depth(BX1, 1.6, 0), front), (P.depth(BX0, 1.6, 0), rear)], key=lambda q: -q[0])
            for _, f in ws:
                f()
        return [(2.6, shell), (P.depth(BX1 - .2, 1.0, 0) if P.depth(BX1 - .2, 1.0, 0) > 0 else -9, counter)]
    far = [(zwall(BZ, 1), z < BZ), (zwall(-BZ, -1), z > -BZ), (front, x < BX1), (rear, x > BX0)]
    back = [f for f, is_far in far if is_far]
    near = [f for f, is_far in far if not is_far]
    ctr = P.depth(-2.25, 1.3, 0)
    if flat:
        return [(ctr + 60, floor), (ctr + 9, boards), (ctr + 8, lambda: [f() for f in (front, rear, zwall(BZ, 1), zwall(-BZ, -1))]), (ctr + 7, counter), (P.pos[1] - BH - .3, roof)]

    def behind():
        floor(); ceiling()
        for f in back:
            f()
        if x > BX1:
            pass
        counter()

    def before():
        for f in near:
            f()
        roof(); sign()
    return [(ctr + .9, behind), (ctr - .9, before)]


# ------------------------------------------------------------------ the car
def draw_car(P, d, c, t, L, kw, car):
    zd, n = car.get("z", 0.0), int(math.ceil(car.get("n", 0)))
    n_ = car.get("n", 0)
    zr = zd - n_ * 1.0 - 1.25              # the back of the car
    zw, zf, zn = zd + .55, zd + 1.15, zd + 2.45   # top of the windscreen, its foot, the nose
    x, y, z = P.pos
    flat = abs(P.f[1]) > .9
    dome = car.get("dome", 0.0)
    kinds = car.get("kinds", ["red", "bald", "blank"])
    near = -1 if x < 0 else 1
    li = Lamps(tuple(v * (1 - .45 * dome) for v in (.52, .54, .62)), [(0, 1.8, zd - .5 - i, .30 * dome, (1.08, 1.0, .78), .8) for i in range(n + 2)] + [(-1.6, 1.8, 0, .55, (1.1, .95, .66), 1.0)])
    T = lambda col, *q, k=1.0: L.tone(col, *q, k=k)
    Q = lambda pts, col, w=2.0: _q(P, d, c, L, pts, col, w=w)
    wins = [(zd - i - .42, zd - i + .42 if i else zd + .40, BELT, 1.70) for i in range(n + 1) if zd - i - .42 > zr + .18]
    # soft shadow under it
    if not flat:
        sh = [(-1.05, .004, zr - .1), (1.05, .004, zr - .1), (1.05, .004, zn + .1), (-1.05, .004, zn + .1)]
        sp = P._clip(sh)
        if len(sp) > 2:
            glow(d, c, sp, col=(4, 6, 12), alpha=.55, blur=6)

    def wheels(side):
        for zz in (zd + 1.75, zr + .75):
            xx = side * (CW + .01)
            pts = [(xx, .34 + math.sin(a) * .34, zz + math.cos(a) * .34) for a in [i * math.pi / 12 for i in range(24)]]
            if min(P.depth(*q) for q in pts) < .15:
                continue
            P.quad(d, c, pts, (20, 20, 26), w=2.5)
            P.quad(d, c, [(xx + side * .01, .34 + (q[1] - .34) * .58, zz + (q[2] - zz) * .58) for q in pts], T((150, 156, 164), xx, .4, zz), w=1.6)
            rr = car.get("z", 0) / .34
            for i in range(4):
                a = rr + i * math.pi / 2
                P.seg(d, c, (xx + side * .015, .34, zz), (xx + side * .015, .34 + math.sin(a) * .18, zz + math.cos(a) * .18), w=2, fill=(70, 74, 82))

    def side(s, cut):
        xx = s * CW
        LL = L
        _grid(P, d, c, LL, CARC, "x", xx, zr, zf, .30, BELT, max(4, int((zf - zr) / .35)), 3, pat=lambda u, v: WOODP if .50 < v < .88 and zr + .2 < u < zd + .55 else CARC)
        _grid(P, d, c, LL, CARC, "x", xx, zr, zw, BELT, ROOF, max(4, int((zw - zr) / .35)), 3, holes=wins if cut else [])
        Q([(xx, BELT, zw), (xx, BELT, zf), (xx, ROOF, zw)], CARC, w=0)
        Q([(xx, .30, zf), (xx, .30, zn), (xx, .92, zn), (xx, BELT, zf)], CARC, w=0)
        for a, b in (((zr, .30), (zn, .30)), ((zr, .50), (zd + .55, .50)), ((zr, .88), (zd + .55, .88)), ((zr, BELT), (zf, BELT)), ((zr, ROOF), (zw, ROOF)), ((zw, ROOF), (zf, BELT)), ((zf, BELT), (zn, .92)), ((zn, .92), (zn, .30)), ((zr, .30), (zr, ROOF))):
            P.seg(d, c, (xx, a[1], a[0]), (xx, b[1], b[0]), w=2.4)
        for i in range(n + 1):  # door lines and handles
            zz = zd - i - .48
            if zz > zr + .1:
                P.seg(d, c, (xx, .34, zz), (xx, BELT, zz), w=2)
                P.seg(d, c, (xx + s * .01, .96, zz + .12), (xx + s * .01, .96, zz + .30), w=max(2, P.F * .03 / max(.4, P.depth(xx, 1, zz))), fill=T(TRIM, xx, 1, zz))
        for w0, w1, g0, g1 in wins:
            pts = [(xx, g0, w0), (xx, g0, w1), (xx, g1, w1), (xx, g1, w0)]
            if not cut:
                _q(P, d, c, None, pts, (16, 20, 30), w=2)
                continue
            if all(P.depth(*q) > .12 for q in pts):
                sp = [P.p(*q) for q in pts]
                glow(d, c, sp, col=(30, 40, 60), alpha=.10 * (1 - dome))
                g = [(xx, g1, w1 - .16), (xx, g1, w1 - .36), (xx, g0, w0 + .2), (xx, g0, w0 + .38)]
                glow(d, c, [P.p(*q) for q in g], col=(210, 226, 255), alpha=.10, blur=2)
            _q(P, d, c, None, pts, None, w=3, outline=T(TRIM, xx, 1.4, (w0 + w1) / 2))

    def vest(zz, li):  # a torn piece of work vest round the root of a neck
        w = P.F * .20 / max(.3, P.depth(-.02, 1.1, zz))
        A = P.p(-.02, 1.16, zz)
        poly(d, c, [(A[0] - w * 1.0, A[1] + w * .9), (A[0] - w * .8, A[1] - w * .1), (A[0] - w * .3, A[1] - w * .35), (A[0] + w * .3, A[1] - w * .35), (A[0] + w * .8, A[1] - w * .1), (A[0] + w * 1.05, A[1] + w * .8),
                    (A[0] + w * .5, A[1] + w * .55), (A[0] + w * .1, A[1] + w * .95), (A[0] - w * .4, A[1] + w * .6)], li.tone((240, 130, 36), -.1, 1.2, zz), w=2.5)
        for q in (-.5, .5):
            line(d, c, [(A[0] + q * w, A[1] - w * .2), (A[0] + q * 1.15 * w, A[1] + w * .62)], w=w * .2, fill=li.tone((236, 240, 160), -.1, 1.2, zz), round_caps=False)

    def riders():
        """What sits (or grows) in it, the far side first."""
        _grid(P, d, c, li, (70, 46, 40), "x", -near * (CW - .04), zr + .05, zf, .40, ROOF - .04, max(4, int((zf - zr) / .4)), 4)
        for w0, w1, g0, g1 in wins:  # the windows on the other side: night
            _q(P, d, c, None, [(-near * (CW - .05), g0 + .06, w0 + .04), (-near * (CW - .05), g0 + .06, w1 - .04), (-near * (CW - .05), g1 - .02, w1 - .04), (-near * (CW - .05), g1 - .02, w0 + .04)], (14, 18, 30), w=2)
        _q(P, d, c, li, [(-CW, ROOF - .05, zr), (CW, ROOF - .05, zr), (CW, ROOF - .05, zw), (-CW, ROOF - .05, zw)], (110, 92, 76), w=0)
        _q(P, d, c, li, [(-CW, .42, zr), (CW, .42, zr), (CW, .42, zf), (-CW, .42, zf)], (44, 34, 34), w=0)
        if abs(x) < CW:  # seen through the windscreen: the other side wall and the dashboard as well
            _grid(P, d, c, li, (70, 46, 40), "x", near * (CW - .04), zr + .05, zf, .40, ROOF - .04, max(4, int((zf - zr) / .4)), 4)
            _q(P, d, c, li, [(-CW, .42, zr + .02), (CW, .42, zr + .02), (CW, ROOF - .05, zr + .02), (-CW, ROOF - .05, zr + .02)], (56, 38, 36), w=2)
            for w0, w1, g0, g1 in wins:
                _q(P, d, c, None, [(near * (CW - .05), g0 + .06, w0 + .04), (near * (CW - .05), g0 + .06, w1 - .04), (near * (CW - .05), g1 - .02, w1 - .04), (near * (CW - .05), g1 - .02, w0 + .04)], (14, 18, 30), w=2)
        if car.get("empty"):
            return
        tgt = kw.get("look", [-2.2, 1.55, 0])
        tk = car.get("turn", 0.0)
        heads = []
        for i in range(n + 1):
            kd = "driver" if i == 0 else kinds[(i - 1) % len(kinds)]
            lag = car.get("lag", .0) * i
            heads.append((zd - i, kd, max(0.0, min(1.0, tk * (1 + car.get("lag", 0) * n) - lag))))
        pts = []
        if car.get("body", 0) > 0 or dome > .2:  # the one long body under all the necks
            m = int((zd - zr) / .1)
            for i in range(m + 1):
                zz = zr + .25 + (zd + .1 - zr - .25) * i / m
                pts.append((-.02 + .05 * math.sin(zz * 2.3), 1.02 + .03 * math.sin(zz * 3 + t * 1.6), zz))
            order = list(range(m))
            order.sort(key=lambda i: -P.depth(*pts[i]))
            for i in order:
                a, b = pts[i], pts[i + 1]
                if min(P.depth(*a), P.depth(*b)) < .2:
                    continue
                w = P.F * .40 / P.depth(*a)
                line(d, c, [P.p(*a), P.p(*b)], w=w + 8, fill=OUT, round_caps=False)
                line(d, c, [P.p(*a), P.p(*b)], w=w, fill=li.tone(SKIN, *a))
            for i in range(0, m, 4):
                a = pts[i]
                if P.depth(*a) > .2:
                    A, B = P.p(a[0], a[1] + .17, a[2]), P.p(a[0], a[1] - .17, a[2])
                    M = P.p(a[0], a[1], a[2] + .05)
                    line(d, c, [A, M, B], w=max(1.4, P.F * .012 / P.depth(*a)), fill=li.tone(SKIN, *a, k=.72))
            for i in range(2, m, 5):  # its small arms, folded along the side, fingers over the sill
                a = pts[i]
                if P.depth(*a) < .3:
                    continue
                sg = near
                e, h = (sg * .46, .86, a[2] + .10), (sg * .74, 1.08 + .012 * math.sin(t * 3 + i), a[2] + .04 * math.sin(t * 1.1 + i))
                w = P.F * .07 / P.depth(*e)
                pp = [P.p(*a), P.p(*e), P.p(*h)]
                line(d, c, pp, w=w + 5, fill=OUT)
                line(d, c, pp, w=w, fill=li.tone(SKIN, *e))
                for q in range(4):
                    f0 = (sg * .74, 1.08, h[2] + (q - 1.5) * .035)
                    f1 = (sg * .88, 1.08 - .02, h[2] + (q - 1.5) * .05)
                    line(d, c, [P.p(*f0), P.p(*f1)], w=w * .42 + 4, fill=OUT)
                    line(d, c, [P.p(*f0), P.p(*f1)], w=w * .42, fill=li.tone(SKIN, *f0))
        for zz, kd, k in sorted(heads, key=lambda q: -P.depth(0, 1.4, q[0])):
            hx = -.16 if near < 0 else .1
            bend = car.get("crane", 0.0) * k
            pk = 1.15 * car.get("peek", 0.0) * (0 if kd == "driver" else 1 if round(zd - zz) % 2 else -1)
            h = (hx - .48 * bend + .50 * pk, 1.43 + .012 * math.sin(t * 1.9 + zz) - .03 * bend, zz + .06 - .20 * bend)
            if P.depth(*h) < .3:
                continue
            A, B = P.p(-.02 + .34 * pk, 1.08, zz), P.p(*h)
            s_ = P.F / (P.depth(*h) * 200) * .80
            if dome > .2:
                w = P.F * .13 / P.depth(*h)
                M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2 + 2)
                line(d, c, [A, M, B], w=w + 6, fill=OUT)
                line(d, c, [A, M, B], w=w, fill=li.tone(SKIN, *h))
                if kd != "driver":
                    vest(zz, li)
            else:  # in the dark: only shoulders, the orange of a work vest
                cc = (46, 48, 60) if kd == "driver" else (240, 130, 36)
                sx = P.F / P.depth(0, 1.1, zz)
                poly(d, c, [(B[0] - .10 * sx, B[1] + .2 * sx), (B[0] + .10 * sx, B[1] + .2 * sx), (B[0] + .27 * sx, B[1] + .36 * sx), (B[0] + .30 * sx, B[1] + .9 * sx), (B[0] - .30 * sx, B[1] + .9 * sx), (B[0] - .27 * sx, B[1] + .36 * sx)], li.tone(cc, *h), w=2.5)
                if kd != "driver":
                    for q in (-.15, .15):
                        line(d, c, [(B[0] + q * sx, B[1] + .29 * sx), (B[0] + q * 1.1 * sx, B[1] + .9 * sx)], w=.05 * sx, fill=li.tone((236, 240, 160), *h), round_caps=False)
            y0 = look_yaw(P, h, (h[0], 0, h[2] + 5))
            y1 = look_yaw(P, h, tgt)
            dy = (y1 - y0 + 180) % 360 - 180
            k2 = k * k * (3 - 2 * k)
            yaw = y0 + dy * k2
            tinted(d, tuple(max(.16, q) for q in li.mul(*h)), lambda dd, kd=kd, B=B, s_=s_, yaw=yaw: thead(dd, c, B[0], B[1], s_, yaw=yaw, kind=kd, smile=car.get("smile", .75), t=t, pitch=.15 * k2))

    def dash():
        _box(P, d, c, li, -CW + .05, .80, zf - .34, CW - .05, 1.10, zf - .06, (58, 42, 40), w=2)
        q = P.p(.08, 1.09, zf - .36)  # the wheel
        r = P.F / P.depth(.08, 1.09, zf - .36)
        ell(d, c, q[0], q[1], .19 * r, .13 * r, fill=None, w=.045 * r)

    def roof():
        _grid(P, d, c, L, CARC, "y", ROOF, -CW, CW, zr, zw, 4, max(4, int((zw - zr) / .4)))
        _q(P, d, c, None, [(-CW, ROOF, zr), (CW, ROOF, zr), (CW, ROOF, zw), (-CW, ROOF, zw)], None, w=2.4)
        for xx in (-.62, .62) if P.pos[1] > 2.3 else ():  # roof rack
            P.seg(d, c, (xx, ROOF + .06, zr + .2), (xx, ROOF + .06, zw - .2), w=max(1.5, P.F * .03 / max(.5, abs(P.depth(xx, ROOF, zd - 1)))), fill=T(TRIM, xx, ROOF, zd))
        if flat and car.get("back", 0) > 0:  # the open back door from above
            a = math.radians(112 * car["back"])
            ux, uz = -math.cos(a), -math.sin(a)
            q0, q1 = (.74, zr - .02), (.74 + ux * 1.48, zr - .02 + uz * 1.48)
            P.quad(d, c, [(q0[0] - uz * .05, 1.74, q0[1] + ux * .05), (q1[0] - uz * .05, 1.74, q1[1] + ux * .05), (q1[0] + uz * .05, 1.74, q1[1] - ux * .05), (q0[0] + uz * .05, 1.74, q0[1] - ux * .05)], T(CARC, 1, 1.7, zr, k=1.2), w=2)
        if flat:  # seams between the sections: one for every passenger
            for i in range(n + 1):
                P.seg(d, c, (-CW, ROOF + .001, zd - i - .48), (CW, ROOF + .001, zd - i - .48), w=2, fill=shade(CARC, .45))

    def bonnet():
        _grid(P, d, c, L, CARC, "y", .95, -CW, CW, zf - .05, zn, 4, 4)
        _q(P, d, c, None, [(-CW, .95, zf - .05), (CW, .95, zf - .05), (CW, .95, zn), (-CW, .95, zn)], None, w=2.2)
        P.seg(d, c, (0, .955, zf), (0, .955, zn), w=2, fill=shade(CARC, .5))

    def screen():
        q = [(-CW, BELT - .06, zf), (CW, BELT - .06, zf), (CW, ROOF, zw), (-CW, ROOF, zw)]
        if flat or P.depth(0, 1.4, zf) < .2:
            P.quad(d, c, q, (26, 32, 46), w=2.4)
            return
        glow(d, c, P._clip(q), col=(20, 28, 44), alpha=.16)
        P.quad(d, c, q, None, w=5, outline=T(TRIM, 0, 1.4, zf))
        P.quad(d, c, q, None, w=1.5)
        for a in (-.5, .25):
            g = [(a, BELT, zf - .02), (a + .18, BELT, zf - .02), (a + .42, ROOF - .05, zw + .05), (a + .24, ROOF - .05, zw + .05)]
            glow(d, c, P._clip(g), col=(220, 232, 255), alpha=.10, blur=2)

    def nose():
        Q([(-CW, .30, zn), (CW, .30, zn), (CW, .95, zn), (-CW, .95, zn)], CARC, w=2.4)
        Q([(-.45, .46, zn + .01), (.45, .46, zn + .01), (.45, .80, zn + .01), (-.45, .80, zn + .01)], (44, 46, 54), w=2)
        for i in range(9):
            xx = -.4 + i * .1
            P.seg(d, c, (xx, .48, zn + .015), (xx, .78, zn + .015), w=2, fill=T(TRIM, xx, .6, zn))
        _box(P, d, c, L, -CW - .03, .24, zn, CW + .03, .38, zn + .1, TRIM, w=2)
        h = car.get("head", 1.0)
        for xx in (-.68, .68):
            if P.depth(xx, .64, zn) > .3:
                q, r = P.p(xx, .64, zn + .02), P.F / P.depth(xx, .64, zn)
                circ(d, c, *q, .155 * r, fill=T(TRIM, xx, .6, zn), w=2)
                circ(d, c, *q, .12 * r, fill=mix((120, 120, 110), (255, 250, 220), h), w=1.5)
                if h > 0:
                    glow(d, c, circle=(*q, .62 * r), col=(255, 244, 206), alpha=.42 * h, blur=.24 * r)

    def tail():
        bk = car.get("back", 0.0)
        x0, x1, y0, y1 = -.74, .74, .42, 1.74
        if bk <= 0:
            Q([(-CW, .30, zr), (CW, .30, zr), (CW, ROOF, zr), (-CW, ROOF, zr)], CARC, w=2.4)
        else:  # the opening: dark inside, a frame of bodywork around it
            for a, b, g, h in ((-CW, x0, .30, ROOF), (x1, CW, .30, ROOF), (x0, x1, .30, y0), (x0, x1, y1, ROOF)):
                Q([(a, g, zr), (b, g, zr), (b, h, zr), (a, h, zr)], CARC, w=0)
            _q(P, d, c, None, [(-CW, .30, zr), (CW, .30, zr), (CW, ROOF, zr), (-CW, ROOF, zr)], None, w=2.4)
            _q(P, d, c, None, [(x0, y0, zr), (x1, y0, zr), (x1, y1, zr), (x0, y1, zr)], (12, 9, 12), w=3)
            g = [P.p(*q) for q in ((x0, y0, zr), (x1, y0, zr), (x1, y1, zr), (x0, y1, zr))]
            glow(d, c, g, col=(120, 40, 30), alpha=.10 * dome, blur=0)
        a = math.radians(112 * bk)  # hinged on the right side (x1)
        D = lambda u, v, e=0.0: (x1 - (x1 - u) * math.cos(a), v, zr - .015 - (x1 - u) * math.sin(a) - e)

        def leaf():
            Q([D(x0, y0), D(x1, y0), D(x1, y1), D(x0, y1)], WOODP if bk < .6 else shade(CARC, .7), w=2.4)
            Q([D(x0 + .12, BELT + .06, .01), D(x1 - .12, BELT + .06, .01), D(x1 - .12, y1 - .1, .01), D(x0 + .12, y1 - .1, .01)], (18, 22, 32), w=2)
        leaf()
        for sx in (-1, 1):
            xx = sx * .83
            Q([(xx - .06, .56, zr - .01), (xx + .06, .56, zr - .01), (xx + .06, .98, zr - .01), (xx - .06, .98, zr - .01)], (40, 12, 12), w=1.8)
            q = [(xx - .05, .58, zr - .015), (xx + .05, .58, zr - .015), (xx + .05, .96, zr - .015), (xx - .05, .96, zr - .015)]
            P.quad(d, c, q, (236, 50, 40), w=1)
            if P.depth(xx, .8, zr) > .3:
                glow(d, c, circle=(*P.p(xx, .77, zr), .42 * P.F / P.depth(xx, .8, zr)), col=(255, 50, 36), alpha=.28, blur=.18 * P.F / P.depth(xx, .8, zr))
        _box(P, d, c, L, -CW - .03, .24, zr - .1, CW + .03, .38, zr, TRIM, w=2)
        Q([(-.2, .42 - .02, zr - .105), (.2, .42 - .02, zr - .105), (.2, .30 - .02, zr - .105), (-.2, .30 - .02, zr - .105)], (236, 236, 220), w=1.2)
    if abs(x) > CW or z < zr:
        wheels(-near)
    if not flat:
        side(-near, False)
        riders()
    if z < zr:  # behind it
        side(near, True) if abs(x) > CW else None
        roof() if y > ROOF else None
        wheels(near)
        tail()
        return
    tail_first = z > zr
    if z > zn:
        roof() if y > ROOF else None
        if abs(x) < CW + .6:
            dash()
        screen()
        side(near, True) if abs(x) > CW else None
        bonnet()
        if abs(x) > CW:
            wheels(near)
        nose()
    else:
        bonnet() if y > .95 else None
        if y > BELT:
            screen()
        roof() if y > ROOF else None
        if not flat:
            side(near, True)
            wheels(near)


# ------------------------------------------------------------------ everything
def toll(d, c, t=0.0, _cast=(), **kw):
    P = tcam(kw)
    L = lights(kw)
    flat = abs(P.f[1]) > .9
    _outside(P, d, c, t, L, kw)
    x, y, z = P.pos
    inside = BX0 < x < BX1 and -BZ < z < BZ and y < BH
    items = booth_items(P, d, c, t, L, kw)

    def ground(X, Y, Z, fn):
        def go():
            if not flat and P.depth(X, Y, Z) > .5 and Y < .5:
                glow(d, c, P._clip([(X + math.cos(a) * .34, Y + .004, Z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]]), col=(6, 8, 14), alpha=.4, blur=P.F * .03 / P.depth(X, Y, Z))
            fn()
        return go
    for X, Y, Z, fn in _cast:
        inb = BX0 < X < BX1 and -BZ < Z < BZ
        dp = P.depth(X, Y + .9, Z)
        if flat:
            dp = P.depth(-2.25, 1.3, 0) + 2 if inb else P.pos[1] - 1
        elif inb and not inside:
            dp = P.depth(-2.25, 1.3, 0) + (0 if P.depth(X, 1, Z) < P.depth(BX1 - .2, 1, 0) else .5)
        items.append((dp, ground(X, Y, Z, fn)))
    if not flat:
        items.append((P.depth(-3.8, 2, 3.2), lambda: _lamp_post(P, d, c, L)))
    items.append((P.depth(.4, 0 if flat else .9, 3.5) + (60 if inside else 30 if x > 1.5 and kw.get("gate", 0) > .5 else 0), lambda: _gate(P, d, c, L, kw)))
    car = kw.get("car")
    cr = kw.get("crawl")
    hide = None
    if car:
        zr = rear_z(car)
        if flat:
            dp = P.pos[1] - ROOF - .1
        elif inside:
            dp = 40.0
        elif z < zr:
            dp = P.depth(0, 1, zr) + .3
        elif x > 0 and z < 6:
            dp = min(P.depth(-1.2, 1, 0), P.depth(0, 1, car["z"])) if z < 3 else P.depth(0, 1, car["z"] + 1.5)
        elif z >= 6:
            dp = P.depth(0, 1, car["z"] + 1.5)
        else:
            dp = P.depth(0, 1, car["z"])
        items.append((dp, lambda: draw_car(P, d, c, t, L, kw, car)))
        if cr and cr.get("from_car"):
            gap = 0.0 if flat else max(0.0, min(1.0, (car.get("back", 0.0) - .45) / .35))  # nothing shows until the door is out of the way
            kw["_zr"] = zr
            hide = lambda X, Y, Z: 1.0 if Z < zr or abs(X) > CW - .03 else gap * max(0.0, 1 - (Z - zr) / .75)
    if cr:
        cr = dict(cr)
        cr.pop("from_car", None)
        its = crawler_items(P, d, c, L, t, [tuple(q) for q in cr.pop("path")], cr.pop("adv"), hide=hide, car_z=kw.get("_zr"), tgt=cr.pop("tgt", kw.get("look")), top=flat, tinted=tinted, **cr)
        if inside:  # everything outside the walls is further away than the booth's own shell
            its = [(q + 3.0, f) for q, f in its]
        if flat:  # on the road, outside the walls: the booth is drawn over it
            its = [(q + 30.0, f) for q, f in its]
        elif hide:  # in front of the car it comes out of
            lim = P.depth(0, 1, rear_z(car)) + .29
            its = [(min(q, lim), f) for q, f in its]
        items += its
    for q in kw.get("peer", []):  # heads on long necks at the service window: outside, or already through the opening
        X, Y, Z = q["wx"], q["wy"], q["wz"]
        if P.depth(X, Y, Z) < .12:
            continue
        N_ = (q.get("nx", X + 1.0), q.get("ny", Y + 1.6), q.get("nz", Z))
        M_ = None
        xo = BX1 + .12
        if X < xo and N_[0] > xo:  # the neck comes in through the opening (never through the wall over it)
            u = (xo - X) / (N_[0] - X)
            M_ = (xo, max(SILL + .12, min(TOP - .22, Y + (N_[1] - Y) * u)), Z + (N_[2] - Z) * u)
        rgb = tuple(min(1.05, v * 1.1 + .12) for v in L.mul(X, Y, Z))

        def neck(p0, p1, rgb=rgb):
            def go(dd):
                pts = [tuple(p0[m] + (p1[m] - p0[m]) * i / 10 for m in range(3)) for i in range(11)]
                wd = [P.F * .13 / max(.2, P.depth(*v)) for v in pts]
                sp = [P.p(*v) for v in pts]
                for ex_, cc in ((8, OUT), (0, SKIN)):
                    for i in range(10):
                        line(dd, c, [sp[i], sp[i + 1]], w=(wd[i] + wd[i + 1]) / 2 + ex_, fill=cc)
                for i in range(1, 10):  # rings of loose skin
                    a, w = sp[i], wd[i]
                    line(dd, c, [(a[0] - w * .42, a[1] - w * .08), (a[0], a[1] + w * .08), (a[0] + w * .42, a[1] - w * .08)], w=max(1.4, w * .05), fill=(196, 198, 204))
            return lambda: tinted(d, rgb, go)

        def head(q=q, X=X, Y=Y, Z=Z, rgb=rgb):
            hx, hy = P.p(X, Y, Z)
            k = P.F / (P.depth(X, Y, Z) * 200)
            tinted(d, rgb, lambda dd: toll_head(dd, c, hx, hy, t, k * q.get("s", .9), kind=q.get("kind", "blank"), yaw=q.get("yaw", 0.0), smile=q.get("smile", .85), grow=q.get("grow", 0.0),
                                                open_=q.get("open_", 0.0), rot=q.get("rot", 0.0), look=q.get("look", 0.0), pitch=q.get("pitch", 0.0), blink=q.get("blink", 0.0)))
        dp = P.depth(X, Y, Z)
        if M_ is None:
            base = 3.2 + dp * .1 if inside else dp - .2
            items += [(base + .01, neck(N_, (X, Y, Z))), (base, head)]
        else:
            items += [(3.3, neck(N_, M_)), (min(2.5, dp + .02), neck(M_, (X, Y, Z))), (min(2.5, dp), head)]
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


# ------------------------------------------------------------------ the photographs (2D)
def tollwall(d, c, t=0.0, lamp=1.0, fog=0.0, **_):
    """Three frames on the back wall of the booth: the workers before him, and an empty one with his name."""
    rect(d, c, -900, -900, W + 2200, H + 900, fill=(176, 158, 120), w=0)
    for i in range(-6, 24):  # boards
        x = i * 96
        rect(d, c, x, -900, x + 96, H + 900, fill=shade((176, 158, 120), .97 + .04 * ((i * 7) % 3 - 1)), w=0)
        line(d, c, [(x, -900), (x, H + 900)], w=3, fill=(128, 112, 82), round_caps=False)
    rect(d, c, 30, 250, 1690, 372, fill=(60, 96, 98), w=5)
    props.fit_text(d, c, "NIGHT SHIFT  -  BOOTH 4", 60, 262, 1660, 360, color=(240, 236, 214), max_px=74)
    for i, (kind, nm, yr) in enumerate((("red", "RUTH", "2009"), ("bald", "WALT", "2017"), (None, "NICO", "TONIGHT"))):
        x0 = 70 + i * 560
        x1, y0, y1 = x0 + 460, 470, 1130
        poly(d, c, [(x0 + 14, y0 + 18), (x1 + 14, y0 + 18), (x1 + 14, y1 + 18), (x0 + 14, y1 + 18)], (120, 104, 76), w=0)
        rect(d, c, x0, y0, x1, y1, fill=(74, 54, 42), w=6)
        rect(d, c, x0 + 30, y0 + 30, x1 - 30, y1 - 130, fill=(150, 184, 200) if kind else (28, 28, 34), w=5)
        cx_ = (x0 + x1) / 2
        if kind:
            from PIL import Image, ImageDraw
            img = d._image
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            dd = ImageDraw.Draw(layer)
            cy = y0 + 268
            poly(dd, c, [(cx_ - 44, cy + 110), (cx_ + 44, cy + 110), (cx_ + 130, cy + 150), (cx_ + 160, y1), (cx_ - 160, y1), (cx_ - 130, cy + 150)], (240, 130, 36), w=5)
            for sg in (-1, 1):
                line(dd, c, [(cx_ + sg * 70, cy + 134), (cx_ + sg * 82, y1)], w=24, fill=(236, 240, 160), round_caps=False)
            limb_ = [(cx_, cy + 70), (cx_, cy + 128)]
            line(dd, c, limb_, w=56, fill=OUT); line(dd, c, limb_, w=46, fill=SKIN)
            thead(dd, c, cx_, cy, 1.95, yaw=0, kind=kind, smile=.75, t=0)
            a, b = c.p(x0 + 33, y0 + 33), c.p(x1 - 33, y1 - 133)
            box = [int(max(0, a[0])), int(max(0, a[1])), int(min(img.size[0], b[0])), int(min(img.size[1], b[1]))]
            if box[2] > box[0] and box[3] > box[1]:
                part = layer.crop(box)
                img.paste(part, box[:2], part)
        else:  # the empty frame: only the glass, and somebody's reflection that is not there yet
            glow(d, c, [(x0 + 60, y1 - 140), (x0 + 170, y0 + 40), (x0 + 240, y0 + 40), (x0 + 130, y1 - 140)], col=(200, 214, 240), alpha=.12, blur=4)
            glow(d, c, [(x0 + 190, y1 - 140), (x0 + 300, y0 + 40), (x0 + 326, y0 + 40), (x0 + 216, y1 - 140)], col=(200, 214, 240), alpha=.10, blur=4)
        rrect(d, c, x0 + 60, y1 - 112, x1 - 60, y1 - 22, 10, fill=(214, 178, 88), w=4)
        props.fit_text(d, c, nm, x0 + 80, y1 - 108, x1 - 80, y1 - 56, color=(50, 34, 22), max_px=50)
        props.fit_text(d, c, yr, x0 + 80, y1 - 58, x1 - 80, y1 - 26, color=(90, 62, 36), max_px=28)
        for px in (x0 + 12, x1 - 12):
            circ(d, c, px, y0 + 12, 6, fill=(170, 170, 176), w=2)
    glow(d, c, circle=(860, -200, 900), col=(255, 226, 160), alpha=.16 * lamp, blur=260)


SETS = {"toll": (toll, None), "tollwall": (tollwall, None)}
WORLD = {"toll": tcam}
LIGHTS = {"toll": actor_light}
