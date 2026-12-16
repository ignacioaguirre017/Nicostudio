"""X-ray pictures (ep014 'Hold Still'): everything is drawn as DENSITY (tissue faint, bone bright, two bones on top of
each other brighter still) and then mapped to the cold blue-white of a real film. No outlines, soft edges.

render(c, size, kind, t, **kw) -> RGB image. c = the Cam used for the logical coordinates (720 x 1280).
Kinds:
  wrist    Nico's broken wrist, and the other hand wrapped round it. n (0..11): how many of its fingers are lit up
           one after another; grip 0..1 closes them
  bodies   skeletons standing behind the fluoroscope panel: bodies = [dict(kind, x, y, s, hands, ...)] (screen coords)
  folded   the doctor alone, filling the film
  last     the last film of the night: the huge rib cage with a small curled skeleton inside; small_turn, grip, big
           (the huge skull comes down into the picture), jaw, look
"""
import math
from PIL import Image, ImageDraw, ImageFilter, ImageChops

TISSUE, BONE, MARROW = 46, 178, 112


def _lut():
    keys = [(0, (5, 9, 18)), (46, (20, 40, 66)), (112, (78, 124, 160)), (178, (164, 204, 226)), (255, (240, 251, 255))]
    out = ([], [], [])
    for v in range(256):
        for (a, ca), (b, cb) in zip(keys, keys[1:]):
            if a <= v <= b:
                k = (v - a) / (b - a)
                for i in range(3):
                    out[i].append(int(ca[i] + (cb[i] - ca[i]) * k))
                break
    return out


LUT = _lut()


def _ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


class Plate:
    """Accumulates the density of several bodies."""

    def __init__(self, c, size):
        self.c, self.size = c, size
        self.total = Image.new("L", size, 0)
        self.glow = Image.new("L", size, 0)

    def body(self):
        return Body(self)

    def add(self, b, k=1.0):
        blur = max(0.6, self.c.s(1.3))
        tis = b.tis.resize((max(2, self.size[0] // 4), max(2, self.size[1] // 4))).filter(ImageFilter.GaussianBlur(max(0.6, self.c.s(5) / 4)))
        lay = ImageChops.add(tis.resize(self.size, Image.BILINEAR), b.bone.filter(ImageFilter.GaussianBlur(blur)))
        if k < 1:
            lay = lay.point(lambda v: int(v * k))
        self.total = ImageChops.add(self.total, lay)
        if b.lit:
            self.glow = ImageChops.lighter(self.glow, b.hot)

    def image(self, t=0.0, live=False):
        sm = (max(2, self.size[0] // 4), max(2, self.size[1] // 4))
        halo = self.total.point(lambda v: max(0, v - 120)).resize(sm).filter(ImageFilter.GaussianBlur(max(1.0, self.c.s(16) / 4))).resize(self.size, Image.BILINEAR)
        v = ImageChops.add(self.total, halo.point(lambda q: int(q * .5)))
        rgb = Image.merge("RGB", [v.point(l) for l in LUT])
        if self.glow.getbbox():
            g = self.glow.resize(sm).filter(ImageFilter.GaussianBlur(max(1.0, self.c.s(9) / 4))).resize(self.size, Image.BILINEAR)
            rgb.paste((255, 96, 70), (0, 0), g.point(lambda q: int(q * .55)))
            rgb.paste((255, 226, 200), (0, 0), self.glow.filter(ImageFilter.GaussianBlur(max(.5, self.c.s(1)))).point(lambda q: int(q * .6)))
        if live:  # a fluoroscope screen: faint scan bars, the picture breathes a little
            d = ImageDraw.Draw(rgb, "RGBA")
            h = self.size[1]
            y = (t * 0.22 % 1.0) * h * 1.3 - h * .15
            d.rectangle([0, y, self.size[0], y + h * .07], fill=(150, 210, 240, 16))
        return rgb


class Body:
    def __init__(self, plate):
        self.c = plate.c
        self.bone = Image.new("L", plate.size, 0)
        self.tis = Image.new("L", plate.size, 0)
        self.hot = Image.new("L", plate.size, 0)
        self.b, self.s, self.h = ImageDraw.Draw(self.bone), ImageDraw.Draw(self.tis), ImageDraw.Draw(self.hot)
        self.lit = False

    # -- primitives (logical coordinates)
    def pts(self, q):
        return [self.c.p(*p) for p in q]

    def fill(self, q, v, d=None):
        (d or self.b).polygon(self.pts(q), fill=int(v))

    def soft(self, q, v=TISSUE):
        self.s.polygon(self.pts(q), fill=int(v))

    def softline(self, q, w, v=TISSUE):
        self.s.line(self.pts(q), fill=int(v), width=max(1, int(self.c.s(w))), joint="curve")
        for p in q:
            X, Y = self.c.p(*p)
            r = self.c.s(w) / 2
            self.s.ellipse([X - r, Y - r, X + r, Y + r], fill=int(v))

    def stroke(self, q, w, v=BONE):
        self.b.line(self.pts(q), fill=int(v), width=max(1, int(self.c.s(w))), joint="curve")
        for p in (q[0], q[-1]):
            X, Y = self.c.p(*p)
            r = self.c.s(w) / 2
            self.b.ellipse([X - r, Y - r, X + r, Y + r], fill=int(v))

    def long(self, a, b, w, v=BONE, hot=0.0, gap=0.0, knob=1.45):
        """A long bone with flared ends and a darker marrow canal."""
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / L, dy / L
        a = (a[0] + ux * gap, a[1] + uy * gap)
        L = max(1e-3, L - 2 * gap)
        prof = [(0, .8), (.03, knob), (.1, knob * .92), (.22, .9), (.5, .78), (.78, .9), (.9, knob * .92), (.97, knob), (1, .8)]

        def shape(k):
            up = [(a[0] + ux * L * u - uy * w * .5 * r * k, a[1] + uy * L * u + ux * w * .5 * r * k) for u, r in prof]
            dn = [(a[0] + ux * L * u + uy * w * .5 * r * k, a[1] + uy * L * u - ux * w * .5 * r * k) for u, r in reversed(prof)]
            return up + dn
        self.fill(shape(1), v)
        inner = [(a[0] + ux * L * u + s * -uy * w * .2, a[1] + uy * L * u + s * ux * w * .2) for s, us in ((1, (.16, .5, .84)), (-1, (.84, .5, .16))) for u in us]
        self.fill(inner, v * MARROW / BONE)
        if hot > 0:
            self.lit = True
            self.fill(shape(1), 255 * hot, self.h)

    def chain(self, q, w, v=BONE, hot=0.0, gap=1.5, taper=.8):
        for i in range(len(q) - 1):
            self.long(q[i], q[i + 1], w * taper ** i, v=v, hot=hot, gap=gap)

    def dots(self, q, r, v=BONE):
        for x, y in q:
            X, Y = self.c.p(x, y)
            R = self.c.s(r)
            self.b.ellipse([X - R, Y - R, X + R, Y + R], fill=int(v))
            self.b.ellipse([X - R * .55, Y - R * .55, X + R * .55, Y + R * .55], fill=int(v * .8))


def _xf(x, y, s, ang, flip=1):
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return lambda u, v: (x + (u * flip * ca - v * sa) * s, y + (u * flip * sa + v * ca) * s)


def _oval(T, cx, cy, rx, ry, n=28, a0=0.0, a1=360.0):
    return [T(cx + math.cos(math.radians(a0 + (a1 - a0) * i / n)) * rx, cy + math.sin(math.radians(a0 + (a1 - a0) * i / n)) * ry) for i in range(n + 1)]


def skull(B, x, y, s, ang=0.0, yaw=0.0, jaw=0.0, v=1.0, pin=0.0, long_=1.0):
    """A skull about 100 units across at s=1. yaw -1..1 turns it. pin: points of light deep in the sockets."""
    T = _xf(x, y, s, ang)
    o = yaw * 13
    # jaw first (behind the upper teeth)
    j = 34 + jaw * 30
    jw = [(-34 + o, 14), (-30 + o, 30 + j * .5), (-17 + o * 1.3, 28 + j), (17 + o * 1.3, 28 + j), (30 + o, 30 + j * .5), (34 + o, 14), (24 + o, 18),
          (20 + o, 26 + j * .5), (10 + o * 1.3, 16 + j), (-10 + o * 1.3, 16 + j), (-20 + o, 26 + j * .5), (-24 + o, 18)]
    B.fill([T(*q) for q in jw], BONE * .86 * v)
    for i in range(7):
        tx = -13 + i * 4.4 + o * 1.3
        B.fill([T(tx - 1.8, 15 + j), T(tx + 1.8, 15 + j), T(tx + 1.6, 8 + j), T(tx - 1.6, 8 + j)], 225 * v)
    B.fill(_oval(T, 0, -12 * long_, 47, 45 * long_), BONE * v)                       # the bright rim of the cranium
    B.fill(_oval(T, 0, -11 * long_, 41.5, 39.5 * long_), BONE * .63 * v)
    B.fill([T(-36 + o, 4), T(36 + o, 4), T(31 + o, 24), T(19 + o, 39), T(-19 + o, 39), T(-31 + o, 24)], BONE * .8 * v)
    for sx in (-1, 1):
        B.fill(_oval(T, sx * 18 + o, 3, 13.5, 14.5), BONE * v)
        B.fill(_oval(T, sx * 18 + o, 3, 11, 12), 20 * v)
        if pin > 0:
            X, Y = T(sx * 18 + o + yaw * 3, 4)
            B.lit = True
            R = B.c.s(2.9 * s)
            X, Y = B.c.p(X, Y)
            B.h.ellipse([X - R, Y - R, X + R, Y + R], fill=int(255 * pin))
            B.b.ellipse([X - R, Y - R, X + R, Y + R], fill=int(255 * pin))
    B.fill([T(o * 1.25, 12), T(-6 + o * 1.25, 26), T(6 + o * 1.25, 26)], 24 * v)
    for i in range(8):
        tx = -15 + i * 4.3 + o * 1.3
        B.fill([T(tx - 1.9, 31), T(tx + 1.9, 31), T(tx + 1.7, 40), T(tx - 1.7, 40)], 232 * v)
        B.fill([T(tx + 2.0, 32), T(tx + 2.5, 32), T(tx + 2.5, 40), T(tx + 2.0, 40)], 60 * v)


def spine(B, q, w, n=14, v=1.0):
    """Vertebrae along a polyline (smoothed)."""
    P = _smooth(q, n)
    for i, (x, y) in enumerate(P[:-1]):
        nx, ny = P[i + 1]
        dx, dy = nx - x, ny - y
        L = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / L, dy / L
        h = L * .40
        mx, my = (x + nx) / 2, (y + ny) / 2
        B.fill([(mx - ux * h - uy * w * k, my - uy * h + ux * w * k) for k in (-.5, .5)] + [(mx + ux * h - uy * w * k, my + uy * h + ux * w * k) for k in (.5, -.5)], BONE * v)
        B.fill([(mx - ux * h * .5 - uy * w * k, my - uy * h * .5 + ux * w * k) for k in (-.32, .32)] + [(mx + ux * h * .5 - uy * w * k, my + uy * h * .5 + ux * w * k) for k in (.32, -.32)], BONE * .72 * v)
        for sg in (-1, 1):  # little side spurs
            B.stroke([(mx - uy * w * .5 * sg, my + ux * w * .5 * sg), (mx - uy * w * .85 * sg + ux * h * .3, my + ux * w * .85 * sg + uy * h * .3)], w * .16, BONE * .8 * v)


def _smooth(q, n):
    """n + 1 points evenly spaced along a Catmull-Rom curve through q."""
    dense = []
    for i in range(len(q) - 1):
        p0, p1, p2, p3 = q[max(0, i - 1)], q[i], q[i + 1], q[min(len(q) - 1, i + 2)]
        for j in range(12):
            u = j / 12
            dense.append(tuple(.5 * (2 * p1[m] + (p2[m] - p0[m]) * u + (2 * p0[m] - 5 * p1[m] + 4 * p2[m] - p3[m]) * u * u + (3 * p1[m] - p0[m] - 3 * p2[m] + p3[m]) * u ** 3) for m in (0, 1)))
    dense.append(tuple(q[-1][:2]))
    ac = [0.0]
    for a, b in zip(dense, dense[1:]):
        ac.append(ac[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    out, j = [], 0
    for i in range(n + 1):
        L = ac[-1] * i / n
        while j < len(ac) - 2 and ac[j + 1] < L:
            j += 1
        k = (L - ac[j]) / max(1e-6, ac[j + 1] - ac[j])
        out.append((dense[j][0] + (dense[j + 1][0] - dense[j][0]) * k, dense[j][1] + (dense[j + 1][1] - dense[j][1]) * k))
    return out


def ribs(B, x, y, w, h, n=8, v=1.0, th=6.0, sq=1.0):
    """Front view of a rib cage: x = the spine, y = the top. Each rib leaves the spine, goes out and down and comes
    back to the breastbone."""
    for i in range(n):
        u = i / (n - 1)
        yy = y + h * u * .82
        ww = w * (.52 + .48 * math.sin(min(1.0, .25 + u * .95) * math.pi * .62)) * sq
        for sx in (-1, 1):
            back = [(x + sx * ww * math.sin(a) , yy - h * .05 * math.cos(a) + h * .10 * a / 1.57) for a in [j * 1.57 / 7 for j in range(8)]]
            B.stroke(back, th * .8, BONE * .62 * v)
            if u < .9:
                front = [(x + sx * (ww - (ww - w * .1) * k), yy + h * (.10 + .13 * math.sin(k * 1.9))) for k in [j / 7 for j in range(8)]]
                B.stroke(front, th, BONE * .86 * v)
    B.fill([(x - w * .08, y + h * .06), (x + w * .08, y + h * .06), (x + w * .06, y + h * .74), (x, y + h * .84), (x - w * .06, y + h * .74)], BONE * .5 * v)


def hand(B, wx, wy, ang, s, n=5, spread=62.0, curl=0.0, v=1.0, lens=None, joints=3, hot=None, w=7.0):
    """An open hand: carpals at the wrist, then n rays. ang = where the fingers point (degrees, 0 = right, 90 = down)."""
    car = [(wx + math.cos(math.radians(ang + a)) * r * s, wy + math.sin(math.radians(ang + a)) * r * s) for a, r in ((-60, 9), (0, 8), (60, 9), (-28, 20), (28, 20), (0, 24))]
    B.dots(car, 6.2 * s, BONE * .9 * v)
    for i in range(n):
        k = i / (n - 1) if n > 1 else .5
        a = ang - spread / 2 + spread * k
        thumb = (n == 5 and i == 0)
        if thumb:
            a -= 16
        ln = (lens[i] if lens else (26, 34, 36, 34, 29)[i % 5]) * s
        p = (wx + math.cos(math.radians(a)) * 22 * s, wy + math.sin(math.radians(a)) * 22 * s)
        q = [p]
        for j in range(joints + (0 if thumb else 1)):
            l_ = ln * (1.0 if j == 0 else .72 * .84 ** (j - 1))
            q.append((q[-1][0] + math.cos(math.radians(a)) * l_, q[-1][1] + math.sin(math.radians(a)) * l_))
            a += curl * (1 if j else .3)
        B.chain(q, w * s, v=BONE * v, hot=(hot[i] if hot else 0.0), gap=1.2 * s, taper=.86)
        B.softline(q, 15 * s, TISSUE * .8)


# ------------------------------------------------------------------ the pictures
def person_bones(B, x, y, s, hands=None, t=0.0, broken=True, look=0.0, jaw=0.0, v=1.0, pin=0.0, breathe=True):
    """The skeleton inside characters.person() (same joints): x, y = the floor between the feet."""
    br = math.sin(t * 2.2) * 1.5 * s if breathe else 0
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s + br
    hx, hy = x, sh_y - 66 * s
    B.soft([(x - 48 * s, sh_y), (x + 48 * s, sh_y), (x + 42 * s, hip_y + 6 * s), (x - 42 * s, hip_y + 6 * s)])
    B.soft([(hx + math.cos(a) * 58 * s, hy + math.sin(a) * 58 * s) for a in [i * math.pi / 14 for i in range(28)]])
    skull(B, hx, hy + 4 * s, s * .98, yaw=look, jaw=jaw, v=v, pin=pin)
    spine(B, [(x, sh_y - 12 * s), (x, sh_y + 40 * s), (x, hip_y - 4 * s)], 13 * s, n=10, v=v * .8)
    ribs(B, x, sh_y + 6 * s, 38 * s, 74 * s, n=7, v=v * .85, th=4.2 * s)
    for sx in (-1, 1):  # collar bones, pelvis, legs
        B.stroke([(x + sx * 5 * s, sh_y + 7 * s), (x + sx * 24 * s, sh_y + 2 * s), (x + sx * 43 * s, sh_y + 9 * s)], 5 * s, BONE * .9 * v)
        B.fill([(x + sx * 3 * s, hip_y - 12 * s), (x + sx * 30 * s, hip_y - 24 * s), (x + sx * 35 * s, hip_y - 8 * s), (x + sx * 20 * s, hip_y + 6 * s), (x + sx * 6 * s, hip_y + 8 * s)], BONE * .62 * v)
        h_, f_ = (x + sx * 15 * s, hip_y + 2 * s), (x + sx * 22 * s, y - 14 * s)
        kn = ((h_[0] + f_[0]) / 2, (h_[1] + f_[1]) / 2)
        B.long(h_, kn, 10 * s, v=BONE * v, gap=1 * s)
        B.long(kn, f_, 8.5 * s, v=BONE * v, gap=1 * s)
        B.softline([h_, f_], 21 * s)
        B.stroke([(f_[0] - 12 * s, y - 8 * s), (f_[0] + 18 * s, y - 6 * s)], 7 * s, BONE * .8 * v)
    for i, sx in enumerate((-1, 1)):
        shp = (x + sx * 44 * s, sh_y + 14 * s)
        e = hands[i] if hands else (x + sx * 70 * s, shp[1] + 80 * s)
        dx, dy = e[0] - shp[0], e[1] - shp[1]
        L = math.hypot(dx, dy) + 1e-6
        ux, uy = dx / L, dy / L
        w_ = (e[0] - ux * 8 * s, e[1] - uy * 8 * s)
        el = ((shp[0] + w_[0]) / 2, (shp[1] + w_[1]) / 2)
        B.softline([shp, e], 22 * s)
        B.long(shp, el, 9 * s, v=BONE * v, gap=1 * s)
        for q in (-1, 1):
            o = (-uy * 3.6 * s * q, ux * 3.6 * s * q)
            a_, b_ = (el[0] + o[0], el[1] + o[1]), (w_[0] + o[0], w_[1] + o[1])
            if broken and sx > 0:  # the break, close to the wrist
                m = (a_[0] + (b_[0] - a_[0]) * .62, a_[1] + (b_[1] - a_[1]) * .62)
                B.long(a_, m, 5 * s, v=BONE * v, knob=1.1)
                B.long((m[0] + uy * 3.5 * s + ux * 2 * s, m[1] - ux * 3.5 * s + uy * 2 * s), b_, 5 * s, v=BONE * v, knob=1.1)
            else:
                B.long(a_, b_, 5 * s, v=BONE * v)
        hand(B, w_[0] + ux * 3 * s, w_[1] + uy * 3 * s, math.degrees(math.atan2(uy, ux)), s * .34, spread=70, v=v, w=9)


def folded(B, x, y, s, t=0.0, turn=0.0, arm=None, v=1.0, pin=0.0, coat=True, squirm=1.0, sk_ang=None):
    """The doctor from inside: the outline of a man in a coat, and packed into it a skeleton more than twice his size.
    x, y = floor between his shoes, same proportions as characters.person(). turn 0..1: the skull in his belly turns
    from its side to face us. arm = (x, y) of his visible hand (it rests there, eleven fingers)."""
    q = lambda a, b: (x + a * s, y + b * s)
    sq = lambda i, k=1.0: math.sin(t * 1.3 + i * 1.7) * 2.2 * squirm * k
    # outline: head, coat, legs, arms
    B.soft([q(math.cos(a) * 58, -276 + math.sin(a) * 58) for a in [i * math.pi / 14 for i in range(28)]], TISSUE)
    B.soft([q(-50, -210), q(50, -210), q(58, -52), q(-58, -52)], TISSUE * 1.15)
    for sx in (-1, 1):
        B.softline([q(sx * 14, -80), q(sx * 22, -10)], 24 * s)
    # the spine: up one side, over, and down the other
    spine(B, [q(30 + sq(0), -28), q(44, -110), q(34, -186 + sq(1)), q(0, -204), q(-34, -186), q(-46 + sq(2), -120), q(-30, -62)], 12 * s, n=26, v=v * .95)
    ribs(B, *q(-6, -196), 46 * s, 66 * s, n=6, v=v * .55, th=4 * s)
    # thighs and shins folded three times: knees up beside the skull
    for sx, dly in ((-1, 0), (1, 2)):
        k1 = q(sx * 40 + sq(3 + dly), -196 + sq(4 + dly))
        B.long(q(sx * 18, -60), k1, 11 * s, v=BONE * v * .95, gap=s)
        B.long(k1, q(sx * 33, -70), 9.5 * s, v=BONE * v * .95, gap=s)
        B.long(q(sx * 30, -74), q(sx * 25, -10), 8 * s, v=BONE * v * .9, gap=s)
        B.long(q(sx * 12, -92), q(sx * 17, -8), 7 * s, v=BONE * v * .8, gap=s)
        B.dots([k1], 9 * s, BONE * v)
        # the endless forearms, crossed over the belly
        B.long(q(-sx * 42, -176), q(sx * 44, -90 + sq(5 + dly)), 7.5 * s, v=BONE * v * .8, gap=s)
    # the skull, down in the belly
    a = 84 * (1 - _ease(turn)) if sk_ang is None else sk_ang
    skull(B, *q(2, -132), s * .92, ang=a + sq(6) * 1.2, yaw=.0, jaw=.10 + .5 * _ease(turn * 1.6 - .6), v=1.18 * v, pin=pin)
    # where a head should be: a hand, curled up like the fist inside a puppet
    cx, cy = q(0, -236)
    B.long(q(0, -212), (cx, cy), 10 * s, v=BONE * v, gap=0)
    for i in range(11):
        a0 = -172 + i * 16.4
        p0 = (cx + math.cos(math.radians(a0)) * 10 * s, cy + math.sin(math.radians(a0)) * 10 * s)
        pts = [p0]
        for j, (ln, da) in enumerate(((30, 0), (22, 62), (15, 70))):
            a0 += da * (1 if i > 5 else -1) * (.92 + .08 * math.sin(t * 2 + i))
            pts.append((pts[-1][0] + math.cos(math.radians(a0)) * ln * s, pts[-1][1] + math.sin(math.radians(a0)) * ln * s))
        B.chain(pts, 6.4 * s, v=BONE * v * .95, gap=.8 * s)
    # his arms
    for i, sx in enumerate((-1, 1)):
        shp = q(sx * 44, -196)
        e = arm if (arm and i == arm[2]) else (*q(sx * 70, -116), i)
        B.softline([shp, e[:2]], 24 * s)
        el = ((shp[0] + e[0]) / 2, (shp[1] + e[1]) / 2)
        B.long(shp, el, 9 * s, v=BONE * v, gap=s)
        B.long(el, e[:2], 8 * s, v=BONE * v, gap=s)
        an = math.degrees(math.atan2(e[1] - shp[1], e[0] - shp[0]))
        hand(B, e[0], e[1], an, s * .5, n=11, spread=150, curl=10, v=v, lens=[30] * 11, joints=3, w=5.5)


def wrist(B1, B2, t=0.0, grip=1.0, n=0.0):
    """B1: Nico's forearm (from the bottom of the film) with the break. B2: the hand that holds it, from the right."""
    # soft tissue + bones of his arm, fingers spread at the top
    B1.soft([(262, 1700), (458, 1700), (440, 860), (430, 640), (452, 520), (268, 520), (290, 640), (280, 860)])
    for sx, w in ((-1, 34), (1, 30)):
        xa, xb = 360 + sx * 40, 360 + sx * 27
        B1.long((xa, 1700), (360 + sx * 33, 722), w, knob=1.12)
        # the break: the lower end has snapped and slipped sideways
        off = 17
        B1.long((360 + sx * 31 + off, 698), (xb + off * .3, 606), w * 1.04, knob=1.3)
        for k in range(3):
            a_ = (360 + sx * (20 + k * 11) + k * 3, 712 - (k % 2) * 12)
            B1.fill([a_, (a_[0] + 9, a_[1] - 8), (a_[0] + 6, a_[1] + 7)], BONE)
    B1.dots([(318, 578), (352, 570), (388, 574), (414, 590), (326, 545), (360, 536), (394, 543)], 17, BONE * .92)
    for i, (a0, l0) in enumerate(((-150, 118), (-112, 150), (-93, 158), (-74, 150), (-56, 130))):
        p = (364 + (i - 2) * 23, 530 + abs(i - 2) * 7 + (26 if i == 0 else 0))
        q, a = [p], math.radians(a0)
        for j in range(3 if i == 0 else 4):
            l_ = l0 * (1 if j == 0 else (.62, .42, .32)[j - 1])
            q.append((q[-1][0] + math.cos(a) * l_, q[-1][1] + math.sin(a) * l_))
        B1.softline(q, 50, TISSUE * .9)
        B1.chain(q, 25, gap=4, taper=.86)
    # the other hand: a palm on the right, eleven fingers wrapped round the arm, one above the other
    B2.softline([(1000, 1180), (640, 1040)], 120, TISSUE)
    for o in (-20, 22):
        B2.long((1010, 1190 + o), (668, 1042 + o * .8), 30, knob=1.25)
    B2.dots([(648, 994), (640, 1028), (644, 1062), (612, 1010), (608, 1046)], 17)
    for i in range(11):
        k = i / 10
        yy = 826 + i * 38
        hot = max(0.0, min(1.0, n - i))
        wob = math.sin(t * .9 + i * 1.3) * 2.5
        knk = (548 + 22 * abs(k - .5) * 2, 900 + (yy - 900) * .8 + 18)
        reach = 1 - .55 * (1 - grip)
        P = lambda a, b: (knk[0] + (a - knk[0]) * reach, b + wob)
        q = [(614, 1028 + (i - 5) * 5), knk, P(452, yy - 14), P(352, yy - 20), P(262, yy - 6), P(214 + 8 * math.sin(i * 2.1), yy + 26)]
        B2.softline(q[1:], 26, TISSUE * .6)
        B2.chain(q, 13.5, hot=hot, gap=3, taper=.93)


def last(B1, B2, t=0.0, small_turn=0.0, grip=0.0, big=0.0, jaw=0.0, look=0.0):
    """B1: the huge skeleton. B2: the small one curled up inside its ribs (the wrist is broken in the same place)."""
    br = math.sin(t * 1.4) * 4
    B1.soft([(-60, 250), (780, 250), (860, 1500), (-140, 1500)], 30)
    spine(B1, [(360, 262), (358, 500), (364, 900), (360, 1500)], 74, n=15, v=.36)
    for i in range(8):  # ribs: wide cage bars all around him
        yy = 330 + i * 122
        ww = 268 + 64 * math.sin(min(1, .2 + i * .13) * 2.0)
        for sx in (-1, 1):
            B1.stroke([(360 + sx * (30 + (ww - 30) * math.sin(a)), yy - 46 * math.cos(a) + 30 * a + br) for a in [j * 1.75 / 9 for j in range(10)]], 23, BONE * .55)
            if i < 7:
                B1.stroke([(360 + sx * (ww + 4 - (ww - 190) * k ** 1.3), yy + 50 + 64 * math.sin(k * 1.7) + br) for k in [j / 7 for j in range(8)]], 27, BONE * .8)
    for sx in (-1, 1):
        B1.stroke([(360 + sx * 40, 300), (360 + sx * 190, 262), (360 + sx * 420, 300)], 34, BONE * .85)
    # (nothing of the big one shows through the small skull: both faces have to read)
    B1.b.ellipse([*B1.c.p(350 - 13 - 74, 862 - 218 - 92), *B1.c.p(350 - 13 + 74, 862 - 218 + 100)], fill=0)
    # the small skeleton, knees to his chest
    c_ = (350, 862 + br * .6)
    P = lambda a, b: (c_[0] + a * 1.6, c_[1] + b * 1.6)
    spine(B2, [P(22, -92), P(66, -84), P(104, -20), P(88, 80), P(28, 130)], 25, n=15, v=.95)
    for k in range(6):
        B2.stroke([P(80 + 8 * k ** .5, -70 + k * 22), P(34, -60 + k * 22), P(8, -40 + k * 21)], 8, BONE * .7)
    for o, vv in ((16, .75), (0, 1.0)):
        hipp, knee, foot = P(40 + o, 128), P(-76 + o, 22 + o * .6), P(-34 + o, 158)
        B2.long(hipp, knee, 32, v=BONE * vv)
        B2.long(knee, foot, 26, v=BONE * vv)
        B2.stroke([foot, (foot[0] - 58, foot[1] + 14)], 18, BONE * vv)
    g = _ease(grip)
    a_, b_, h_ = P(64, -56), P(34, 66), P(-40, 74)  # the other arm, round his knees
    B2.long(a_, b_, 17, v=BONE * .75); B2.long(b_, h_, 14, v=BONE * .75)
    hand(B2, h_[0], h_[1], 168, .95, spread=52, curl=16, v=.75, w=9)
    # his broken arm: shoulder, elbow, hand that closes round one of the bars
    sh, el = P(52, -66), P(-26 - 22 * g, 34 - 40 * g)
    w_ = (P(-58, -18)[0] + (150 - P(-58, -18)[0]) * g, P(-58, -18)[1] + (790 - P(-58, -18)[1]) * g)
    B2.long(sh, el, 20)
    dx, dy = w_[0] - el[0], w_[1] - el[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    m = (el[0] + dx * .58, el[1] + dy * .58)
    B2.long(el, m, 17, knob=1.1)
    B2.long((m[0] - uy * 9 + ux * 5, m[1] + ux * 9 + uy * 5), w_, 17, knob=1.2)
    hand(B2, w_[0], w_[1], math.degrees(math.atan2(uy, ux)), 1.25, spread=64, curl=8 + 34 * g, w=9)
    skull(B2, *P(-8, -136), 1.62, ang=-24 * (1 - _ease(small_turn)), yaw=-.8 * (1 - _ease(small_turn)), jaw=.15 + .5 * g, v=1.12)
    # its long neck goes up out of the picture from between the shoulders; the skull comes down on it and looks in at us
    k = _ease(big)
    y = -330 + 560 * k
    x = 360 + math.sin(big * 2.6) * 30
    spine(B1, [(360, 262), (452 + 34 * k, 120), (500 + 44 * k, -60 + 20 * k), (470, -230 + 150 * k), (x + 20, y - 112)], 60, n=13, v=.62 + .2 * k)
    if big > 0:
        skull(B1, x, y, 3.0, ang=14 * math.sin(big * 3.1), yaw=look, jaw=jaw, v=1.15, pin=k)


def render(c, size, kind, t=0.0, live=False, **kw):
    pl = Plate(c, size)
    if kind == "wrist":
        a, b = pl.body(), pl.body()
        wrist(a, b, t, grip=kw.get("grip", 1.0), n=kw.get("n", 0.0))
        pl.add(a); pl.add(b)
    elif kind == "bodies":
        for q in kw.get("bodies", []):
            q = dict(q)
            b = pl.body()
            kk = q.pop("kind", "nico")
            (folded if kk == "doc" else person_bones)(b, t=t, **q)
            pl.add(b)
    elif kind == "folded":
        b = pl.body()
        folded(b, kw.get("x", 360), kw.get("y", 1180), kw.get("s", 3.1), t=t, turn=kw.get("turn", 0.0), pin=kw.get("pin", 0.0))
        pl.add(b)
    elif kind == "last":
        a, b = pl.body(), pl.body()
        last(a, b, t, **{k: v for k, v in kw.items() if k in ("small_turn", "grip", "big", "jaw", "look")})
        pl.add(a); pl.add(b)
    return pl.image(t, live)
