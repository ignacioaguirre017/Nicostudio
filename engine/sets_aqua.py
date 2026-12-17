"""The old aquarium by the sea (ep016 'Two Divers'): one 3D world, free camera (ex ey ez / tx ty tz / F), in metres.

Set `aqua`. The viewing hall is X -4.2..4.2, Z 0..6 (floor 0, ceiling 4). Its front wall (Z = 6) has the big window of the
deep tank (x -3.0..1.3, y .55..3.5) and, on the right, the dive lock: a steel door with a porthole (x 1.95..3.15), a small
chamber behind it (Z 6.3..7.9) and a round hatch into the tank. The lever is between them (x 1.62). The tank is everything
with Z > 6.15: sand at y -0.8, rocks, weed, and then nothing but dark.
  The camera can be in the hall, in the tank looking back at the hall (tz < ez), or in the lock (`inlock`).
  divers   [{"x","y","z", "lamp", "bub", "to": [x, y, z], "sag"}] : for each diver actor (same wx / wy / wz): his hose, lamp glow, bubbles
  lockw    0..1 water level in the lock       door 0..1 (swings into the hall)     hatch 0..1 (round hatch slides up)
  lever 0..1     sign 0..1 red -> green lamp over the lock      power 0..1 hall lamps
  beast    {"x","y","z","k","s"} a huge dark shape in the water          eye {"x","y","z","R","open","look","looky","k"}
  lure     {"x","y","z","k","fx","fy","fz"} the small warm light, on a stalk that comes from (fx, fy, fz)
  lmaw     {"open","k"} inside the lock: what is waiting around the light on the other side of the hatch
  puddle 0..1 water on the hall floor    drag {"x0","x1"...} see code    fish 0..1
Set `tunnel`: the glass tunnel under the tank (axis Z, 1.5 m radius). belly {"z","k"} the thing passing overhead, hang =
how many divers hang under it (all waving), sign {"x","y","z","sway","k"} the green EXIT on its hose, jaws {"z","open","k"}.
Set `boardpov`: the writing board in Nico's hands; flip 0..1 turns it over. Set `lastlight`: the dark, the light, the teeth.
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, ease, lerp
from .proj import Proj
from . import props, chars_aqua as ca
from .sets_xray import Lamps, _look, _grid, _q, _box

HX, HZ, HY = 4.2, 6.0, 4.0
WIN = (-3.0, 1.3, .55, 3.5)
LOCK = (1.95, 3.15, 2.2)
PORT = (2.55, 1.5, .34)          # porthole of the lock door
HATCH = (2.55, 1.25, .62)        # round hatch between lock and tank (z 7.9)
LZ = 7.9
SAND = -.8
WALLC = (96, 116, 132)
TILEC = (60, 92, 110)
FLOORC = (78, 88, 102)
CEILC = (58, 66, 78)
STEEL = (136, 150, 160)
RUST = (150, 96, 62)
DEEP = (3, 9, 18)
SEA = (14, 62, 92)
SURF = (70, 168, 190)


def acam(kw):
    e = (kw.get("ex", -.6), kw.get("ey", 1.5), kw.get("ez", .4))
    pitch, yaw = _look(e, (kw.get("tx", -.6), kw.get("ty", 1.5), kw.get("tz", 6.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def water_col(elev, sun=1.0):
    """Colour of open water in a direction (elevation in degrees): bright towards the surface, black below."""
    e = max(-40.0, min(90.0, elev))
    if e < 4:
        q = mix(SEA, DEEP, ease((4 - e) / 34))
    else:
        q = mix(SEA, SURF, ease((e - 4) / 66))
    return tuple(int(v * (.16 + .84 * sun)) for v in q)


def water_back(P, d, c, sun=1.0):
    step = 12
    for y in range(-60, H + 60, step):
        yy = P.cy - (y + step / 2)
        v = [P.f[i] * P.F + P.u[i] * yy for i in range(3)]
        n = math.sqrt(sum(q * q for q in v))
        rect(d, c, -300, y, W + 300, y + step + 1, fill=water_col(math.degrees(math.asin(v[1] / n)), sun), w=0)


def fog(col, dist, sun=1.0, lam=7.0):
    return mix(col, mix(DEEP, SEA, .35 * sun), 1 - math.exp(-max(0, dist) / lam))


def sea_light(kw):
    """Light on somebody in the water: it comes from the window and the surface and dies quickly with depth."""
    sun, k = kw.get("sun", 1.0), kw.get("power", 1.0)

    def f(x, y, z):
        q = math.exp(-max(0.0, z - 6.4) / kw.get("reach", 4.2))
        lit = .10 * sun + (.30 + .62 * max(k, .35 * sun)) * q
        return (min(1.05, lit * .86), min(1.05, lit * 1.0), min(1.08, lit * 1.08))
    return f


def hall_light(kw):
    k, s = kw.get("power", 1.0), kw.get("sun", 1.0)
    L = [(-.8, 2.2, 5.2, .62 * s, (.35, .85, 1.1), 2.2), (-2.4, 3.8, 2.6, .5 * k, (1, .92, .74), 1.9), (2.6, 3.8, 3.4, .6 * k, (1, .92, .74), 1.9),
         (2.55, 2.5, 5.5, .22, (1.0, .35, .25) if kw.get("sign", 0) < .5 else (.35, 1.0, .5), .9)]
    q = kw.get("lure") or {}
    if q.get("k", 0) > 0:
        L.append((q["x"], q["y"], q["z"], .75 * q["k"], (1.1, .84, .46), 1.15))
    f = kw.get("torch") or {}
    if f.get("k", 0) > 0:
        L.append((f["x"], f["y"], f["z"], .6 * f["k"], (1, .95, .8), 1.2))
    return Lamps((.20 + .15 * k, .25 + .15 * k, .33 + .13 * k), L)


def actor_light(kw):
    h, w = hall_light(kw), sea_light(kw)
    lock = Lamps((.34, .44, .5), [])

    def f(x, y, z):
        if z > 6.1 and LOCK[0] - .1 < x < LOCK[1] + .1 and z < LZ + .02:
            q = kw.get("lure") or {}
            if q.get("k", 0) > 0 and q["z"] > 5.5:
                return Lamps((.3, .36, .42), [(q["x"], q["y"], q["z"], .8 * q["k"], (1.1, .84, .46), 1.1)]).mul(x, y, z)
            return lock.mul(x, y, z)
        return w(x, y, z) if z > 6.1 else h.mul(x, y, z)
    return f


# ------------------------------------------------------------------ things in the water
def _seabed(P, d, c, t, sun, power):
    front = P.f[2] > 0
    zs = [6.15 + i * .9 for i in range(22)]
    for a, b in zip(zs, zs[1:]) if not front else list(zip(zs, zs[1:]))[::-1]:
        for i in range(-9, 10):
            x0, x1 = i * 1.1, (i + 1) * 1.1
            dist = math.dist(P.pos, ((x0 + x1) / 2, SAND, (a + b) / 2))
            q = [(x0, SAND, a), (x1, SAND, a), (x1, SAND, b), (x0, SAND, b)]
            if all(P.depth(*p) < .1 for p in q):
                continue
            cc = fog((92, 116, 112) if (i * 7 + int(a * 3)) % 3 else (84, 108, 106), dist * 1.1, sun, 4.5)
            P.quad(d, c, q, cc, w=0)


ROCKS = [(-3.6, 8.6, 1.2, .9), (3.9, 9.6, 1.5, 1.3), (-4.8, 11.5, 2.2, 2.1), (1.2, 12.5, 1.8, .9), (5.0, 12.5, 2.4, 2.4), (-1.6, 14.5, 2.0, 1.2)]


def _rock(P, d, c, r, sun):
    x, z, w_, h = r
    dep = P.depth(x, 0, z)
    if dep < .5:
        return
    cc = fog((62, 84, 88), math.dist(P.pos, (x, 0, z)), sun, 4.2)
    pts = [(-1, 0), (-.86, .42), (-.52, .56), (-.3, .95), (.06, 1.0), (.34, .7), (.62, .62), (.9, .25), (1, 0)]
    P.quad(d, c, [(x + u * w_ * .5, SAND + v * h, z) for u, v in pts], cc, w=1.5, outline=shade(cc, .6))


def _weed(P, d, c, t, x, z, h, sun):
    if P.depth(x, 0, z) < .5:
        return
    cc = fog((38, 96, 74), math.dist(P.pos, (x, 0, z)), sun, 4.2)
    for j in range(3):
        pts = []
        for i in range(8):
            q = i / 7
            pts.append(P.p(x + (j - 1) * .12 + math.sin(t * .9 + q * 3 + j * 1.7 + x) * .16 * q, SAND + h * q * (1 - .16 * j), z))
        line(d, c, pts, w=max(1.5, P.F * .055 / P.depth(x, 0, z)), fill=cc)


def _fish(P, d, c, t, sun, k):
    for i in range(7):
        sp = (.28 + .1 * ca._hash(i)) * (1 if i % 3 else -1)
        x = -5.2 + 10.4 * ((ca._hash(i, 1) + t * sp / 10.4) % 1.0)
        y, z = .9 + 2.6 * ca._hash(i, 2), 9.5 + 3.5 * ca._hash(i, 3)
        dep = P.depth(x, y, z)
        if dep < 1 or k <= 0:
            continue
        fade = k * min(1.0, (5.2 - abs(x)) / .8)
        s = P.F * .30 / dep
        cc = mix(water_col(0, sun), fog((200, 160, 90) if i % 2 else (120, 170, 190), dep * .8, sun), max(0, fade))
        X, Y = P.p(x, y + math.sin(t * .7 + i) * .08, z)
        f = (1 if sp > 0 else -1) * (1 if P.f[2] > 0 else -1)
        w_ = math.sin(t * 7 + i * 2) * .22
        poly(d, c, [(X - f * s * .4, Y), (X - f * s * .85, Y - s * .28 + w_ * s * .4), (X - f * s * .75, Y + w_ * s * .3), (X - f * s * .85, Y + s * .28 + w_ * s * .4)], cc, w=1, outline=shade(cc, .6))
        ell(d, c, X, Y, s * .5, s * .23, fill=cc, w=1, outline=shade(cc, .6))
        circ(d, c, X + f * s * .28, Y - s * .05, s * .05, fill=shade(cc, .3), w=0)


def _snow(P, d, c, t, sun, k=1.0, n=70):
    """Marine snow: slow specks that fade in and out."""
    for i in range(n):
        u = (ca._hash(i, 5) + t * (.018 + .02 * ca._hash(i, 6))) % 1.0
        x, z = -5 + 10 * ca._hash(i, 7) + .25 * math.sin(t * .4 + i), 6.5 + 9 * ca._hash(i, 8)
        y = 4.2 - 5 * u
        dep = P.depth(x, y, z)
        if dep < .7:
            continue
        a = math.sin(math.pi * u) * k * math.exp(-dep / 9)
        X, Y = P.p(x, y, z)
        circ(d, c, X, Y, min(3.2, max(.9, P.F * .010 / dep)), fill=mix(water_col(0, sun), (170, 214, 220), a * .75), w=0)


def hose_pts(q, t, n=40):
    """The air hose: from the back of the helmet out to `to`, with a lazy sag."""
    a = (q["x"] + q.get("hx", 0.0), q["y"] + q.get("hy", 1.62), q["z"] + q.get("hz", .22))
    b = q.get("to", [q["x"], -1.5, q["z"] + 10])
    sg, st = q.get("sag", .9), q.get("stiff", 0.0)
    out = []
    for i in range(n + 1):
        u = i / n
        e = math.sin(math.pi * u)
        w_ = (1 - st) * e
        out.append((lerp(a[0], b[0], u) + w_ * .22 * math.sin(t * .8 + u * 5 + a[0]), lerp(a[1], b[1], u) - sg * w_ * (1 - .4 * u) + w_ * .08 * math.sin(t * .6 + u * 7),
                    lerp(a[2], b[2], u)))
    return out


def draw_hose(P, d, c, pts, tone, r=.032, shift=None, fade=2):
    """A ribbed rubber hose along 3D points: one continuous tube that tapers with the distance."""
    # shift = (dx, dy): the first point is moved by this much on the screen (people are flat cards), fading out along the hose
    runs, cur = [], []
    near = .14
    clipped = []
    for a, b in zip(pts, pts[1:]):  # cut exactly at the lens, so that no loose end shows inside the picture
        za, zb = P.depth(*a), P.depth(*b)
        clipped.append(a)
        if (za < near) != (zb < near):
            f = (near + .002 - za) / (zb - za)
            clipped.append(tuple(lerp(a[j], b[j], f) for j in range(3)))
    clipped.append(pts[-1]) if pts else None
    n0 = len(clipped)
    for i0, q in enumerate(clipped):
        z = P.depth(*q)
        if z < .14:
            if len(cur) > 1:
                runs.append(cur)
            cur = []
            continue
        xy = P.p(*q)
        if shift:
            f = max(0.0, 1 - i0 / (n0 - 1.0)) ** fade
            xy = (xy[0] + shift[0] * f, xy[1] + shift[1] * f)
        cur.append((xy, min(90.0, P.F * r * 2 / z), q))
    if len(cur) > 1:
        runs.append(cur)
    for run in runs:
        n = len(run)
        if n > 3:  # smooth the corners (two extra points between every pair)
            fine = []
            for i in range(n - 1):
                a_, b_, e_, g_ = run[max(0, i - 1)], run[i], run[i + 1], run[min(n - 1, i + 2)]
                for f in (0, 1 / 3, 2 / 3):
                    xy = tuple(.5 * (2 * b_[0][j] + (e_[0][j] - a_[0][j]) * f + (2 * a_[0][j] - 5 * b_[0][j] + 4 * e_[0][j] - g_[0][j]) * f * f + (3 * b_[0][j] - a_[0][j] - 3 * e_[0][j] + g_[0][j]) * f ** 3) for j in (0, 1))
                    fine.append((xy, lerp(b_[1], e_[1], f), tuple(lerp(b_[2][j], e_[2][j], f) for j in range(3))))
            fine.append(run[-1])
            run, n = fine, len(fine)
        nrm = []
        for i in range(n):
            A, B = run[max(0, i - 1)][0], run[min(n - 1, i + 1)][0]
            L = math.hypot(B[0] - A[0], B[1] - A[1]) + 1e-6
            nrm.append((-(B[1] - A[1]) / L, (B[0] - A[0]) / L))
        order = range(n - 1) if P.depth(*run[0][2]) > P.depth(*run[-1][2]) else range(n - 2, -1, -1)
        for layer in (0, 1):
            for i in order:
                (A, wa, qa), (B, wb, qb) = run[i], run[i + 1]
                if layer == 0:
                    ea, eb = wa / 2 + min(3, wa * .22), wb / 2 + min(3, wb * .22)
                    col = 255 if tone((0, 0, 0), qa) == 255 else mix((2, 4, 8), tone((0, 0, 0), qa), .5)
                else:
                    ea, eb = wa / 2, wb / 2
                    col = tone((176, 66, 44), qa)
                na, nb = nrm[i], nrm[i + 1]
                poly(d, c, [(A[0] + na[0] * ea, A[1] + na[1] * ea), (B[0] + nb[0] * eb, B[1] + nb[1] * eb), (B[0] - nb[0] * eb, B[1] - nb[1] * eb), (A[0] - na[0] * ea, A[1] - na[1] * ea)], col, w=1, outline=col)
                circ(d, c, *A, max(.5, ea * .98), fill=col, w=0)
        left = 0.0
        for i in range(n - 1):  # ribs, evenly spaced along the tube
            (A, wa, qa), (B, wb, qb) = run[i], run[i + 1]
            L = math.hypot(B[0] - A[0], B[1] - A[1])
            x = left
            while x < L and wa > 4:
                f = x / max(L, 1e-6)
                X, Y, w_ = lerp(A[0], B[0], f), lerp(A[1], B[1], f), lerp(wa, wb, f)
                nx, ny = lerp(nrm[i][0], nrm[i + 1][0], f), lerp(nrm[i][1], nrm[i + 1][1], f)
                line(d, c, [(X - nx * w_ * .46, Y - ny * w_ * .46), (X + nx * w_ * .46, Y + ny * w_ * .46)], w=max(1.2, w_ * .14), fill=tone((112, 38, 28), qa), round_caps=False)
                x += max(4.0, w_ * .7)
            left = x - L if wa > 4 else 0.0


def _card(P, q, u, v):
    """Screen point of something drawn on the diver himself (u metres to the side, v above his boots): actors are flat
    cards, so this stays glued to the drawing whatever the camera's pitch. Follows his roll."""
    (x, y), _ = P.place(q["x"], q["z"], Y=q["y"])
    k = P.F / max(.06, P.depth(q["x"], q["y"] + .9, q["z"]))
    a = math.radians(q.get("roll", 0.0))
    w = v - 1.6
    return x + (u * math.cos(a) - w * math.sin(a)) * k, y - (1.6 + w * math.cos(a) + u * math.sin(a)) * k


def _hose_shift(P, q):
    if q.get("hy", 1.62) < 1:  # a hose with nobody on it
        return None
    v = q.get("hy", 1.62)
    a, b = _card(P, q, 0, v), P.p(q["x"], q["y"] + v, q["z"])
    return (a[0] - b[0], a[1] - b[1])


def _lampglow(P, d, c, q, sun):
    k = q.get("lamp", 1.0)
    dep = P.depth(q["x"], q["y"] + .9, q["z"])
    if k <= 0 or dep < .3:
        return
    X, Y = _card(P, q, 0, 1.98)
    r = P.F / dep
    a = k * math.exp(-max(0, dep - 2) / 16)
    glow(d, c, circle=(X, Y, r * .34), col=(255, 240, 190), alpha=.20 * a, blur=r * .16)
    glow(d, c, circle=(X, Y, r * .12), col=(255, 246, 214), alpha=.6 * a, blur=r * .05)
    circ(d, c, X, Y, max(1.5, r * .035), fill=mix(water_col(0, sun), (255, 252, 230), a), w=0)


def _bubbles(P, d, c, q, t, sun):
    k = q.get("bub", 0.0)
    if k <= 0:
        return
    n = 16
    for i in range(n):  # out of the valve at the side of the helmet, in slow breaths
        ph = t / 2.6 + i / n * .42 + ca._hash(i, 3) * .05
        u = ph % 1.0
        side = 1 if i % 2 else -1
        x = q["x"] + side * (.30 + .06 * math.sin(i * 2.1)) + .09 * math.sin(t * 3 + i * 1.3) * u + (ca._hash(i, 4) - .5) * .22 * u
        y = q["y"] + 1.62 + u * 2.5
        z = q["z"] - .1
        dep = P.depth(x, y, z)
        if dep < .3:
            continue
        r = P.F / dep * (.016 + .030 * ca._hash(i, 2)) * min(1.0, u * 7) * (1 + .4 * u) * k
        fade = min(1.0, (1 - u) * 4)
        if r < .7 or fade < .04:
            continue
        X, Y = P.p(x, y, z)
        X += _card(P, dict(q, roll=0), 0, 1.62)[0] - P.p(q["x"], q["y"] + 1.62, q["z"])[0]
        cc = mix(water_col(8, sun), (208, 240, 248), fade)
        circ(d, c, X, Y, r, fill=None, w=max(1.4, r * .22), outline=cc)
        if r > 4:
            circ(d, c, X - r * .35, Y - r * .35, r * .2, fill=cc, w=0)


def _beast(P, d, c, q, sun):
    """The shape of it: a long black body with a ragged back, only a little darker than the water around it."""
    x, y, z, s, k = q["x"], q["y"], q["z"], q.get("s", 1.0), q.get("k", 1.0)
    if k <= 0:
        return
    f = q.get("f", 1)
    top = [(-7.5, .3), (-6.4, .9), (-5, 1.15), (-4.4, 1.9), (-3.4, 1.65), (-2.6, 2.5), (-1.5, 2.15), (-.5, 2.8), (.8, 2.35), (2, 2.45), (3.4, 1.9), (4.4, 1.2), (5.0, .5)]
    bot = [(5.1, -.2), (4.4, -.9), (3.3, -1.5), (1.4, -2.0), (-.6, -1.9), (-1.6, -2.7), (-2.4, -1.6), (-4.2, -1.1), (-6, -.6), (-7.5, -.1), (-9.6, 1.4), (-9.0, .1), (-9.8, -1.3)]
    def smooth(q, n=6):
        e = [q[0]] + q + [q[-1]]
        out = []
        for i in range(len(q) - 1):
            a_, b_, c_, g_ = e[i], e[i + 1], e[i + 2], e[i + 3]
            for j in range(n):
                h = j / n
                out.append(tuple(.5 * (2 * b_[m] + (c_[m] - a_[m]) * h + (2 * a_[m] - 5 * b_[m] + 4 * c_[m] - g_[m]) * h * h + (3 * b_[m] - a_[m] - 3 * c_[m] + g_[m]) * h ** 3) for m in (0, 1)))
        return out + [q[-1]]
    tp, bt = smooth(top), smooth(bot)
    pts = [(x + f * u * s, y + v * s, z) for u, v in tp + bt]
    base = water_col(0, sun)
    P.quad(d, c, pts, mix(base, (3, 6, 11), k), w=0)
    dep = max(.5, P.depth(x, y, z))
    for j in range(13):  # spines along the back, with skin between them
        i = 8 + j * 5
        if i + 4 < len(tp):
            a_, b_ = tp[i], tp[i + 4]
            P.quad(d, c, [(x + f * a_[0] * s, y + a_[1] * s - .1, z), (x + f * (a_[0] - .35) * s, y + (a_[1] + .75) * s, z), (x + f * b_[0] * s, y + b_[1] * s - .1, z)], mix(base, (5, 10, 16), k), w=0)
            P.seg(d, c, (x + f * a_[0] * s, y + a_[1] * s, z), (x + f * (a_[0] - .35) * s, y + (a_[1] + .75) * s, z), w=max(1.5, P.F * .03 / dep), fill=mix(base, (26, 60, 74), k * .8))
    for j in range(9):  # ribs and scars, barely there
        u = -4.6 + j * 1.02
        rb = [P.p(x + f * (u + .5 * math.sin(q * 2.4)) * s, y + (1.3 - 2.5 * q) * s, z) for q in [i / 8 for i in range(9)]]
        line(d, c, rb, w=max(1.5, P.F * .035 / dep), fill=mix(base, (12, 26, 36), k))
    ed = [P.p(x + f * u * s, y + v * s, z) for u, v in tp]
    line(d, c, ed, w=max(2.0, P.F * .05 / max(.5, P.depth(x, y, z))), fill=mix(base, (34, 82, 98), k * .8))


def _lure(P, d, c, q, t, wob=1.0):
    """The small warm light on its thin living stalk."""
    k = q.get("k", 0.0)
    if k <= 0:
        return
    p = (q["x"], q["y"], q["z"])
    dep = P.depth(*p)
    if dep < .12:
        return
    if "fx" in q:
        a = (q["fx"], q["fy"], q["fz"])
        n = 18
        pts = []
        for i in range(n + 1):
            u = i / n
            e = math.sin(math.pi * u)
            pts.append((lerp(a[0], p[0], u) + wob * e * .05 * math.sin(t * 1.4 + u * 4), lerp(a[1], p[1], u) + e * q.get("arch", .16), lerp(a[2], p[2], u)))
        seg = [(P.p(*z), P.depth(*z)) for z in pts if P.depth(*z) > .12]
        for wd, col in ((.030, OUT), (.017, (150, 112, 92))):
            for (A, da), (B, db) in zip(seg, seg[1:]):
                line(d, c, [A, B], w=max(1.5, P.F * wd / ((da + db) / 2)), fill=col)
    X, Y = P.p(*p)
    r = P.F / dep
    pu = 1 + .06 * math.sin(t * 2.3)
    glow(d, c, circle=(X, Y, r * .34 * pu), col=(255, 196, 96), alpha=.22 * k, blur=r * .16)
    glow(d, c, circle=(X, Y, r * .15 * pu), col=(255, 216, 130), alpha=.5 * k, blur=r * .06)
    circ(d, c, X, Y, r * .052, fill=(255, 214, 120), w=max(1.2, r * .006), outline=(190, 120, 50))
    circ(d, c, X, Y, r * .032, fill=(255, 248, 220), w=0)


# ------------------------------------------------------------------ the building
def _annulus(P, d, c, L, rectc, circ_, pt, col, n=32, k=1.0):
    """A wall panel (u0, u1, v0, v1) with a round hole (cu, cv, r): drawn as n quads round the hole."""
    u0, u1, v0, v1 = rectc
    cu, cv, r = circ_

    def edge(a):
        ca_, sa = math.cos(a), math.sin(a)
        ks = [((u1 - cu) / ca_ if ca_ > 1e-9 else (u0 - cu) / ca_ if ca_ < -1e-9 else 1e9), ((v1 - cv) / sa if sa > 1e-9 else (v0 - cv) / sa if sa < -1e-9 else 1e9)]
        q = min(ks)
        return cu + ca_ * q, cv + sa * q
    cor = [math.atan2(v - cv, u - cu) for u in (u0, u1) for v in (v0, v1)]
    an = sorted({-math.pi + 2 * math.pi * i / n for i in range(n)} | set(cor))
    an.append(an[0] + 2 * math.pi)
    for a, b in zip(an, an[1:]):
        q = [pt(cu + math.cos(a) * r, cv + math.sin(a) * r), pt(*edge(a)), pt(*edge(b)), pt(cu + math.cos(b) * r, cv + math.sin(b) * r)]
        m = [sum(z[i] for z in q) / 4 for i in range(3)]
        cc = L.tone(col, *m, k=k) if L else col
        P.quad(d, c, q, cc, w=1, outline=cc)


def _ring(P, d, c, L, circ_, pt, w_, col, bolts=0, n=40):
    cu, cv, r = circ_
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        q = [pt(cu + math.cos(a) * r, cv + math.sin(a) * r), pt(cu + math.cos(a) * (r + w_), cv + math.sin(a) * (r + w_)), pt(cu + math.cos(b) * (r + w_), cv + math.sin(b) * (r + w_)), pt(cu + math.cos(b) * r, cv + math.sin(b) * r)]
        cc = L.tone(col, *q[0]) if L else col
        P.quad(d, c, q, cc, w=1, outline=cc)
    for rr in (r, r + w_):
        pts = [pt(cu + math.cos(2 * math.pi * i / n) * rr, cv + math.sin(2 * math.pi * i / n) * rr) for i in range(n)]
        P.quad(d, c, pts, None, w=2.4)
    for i in range(bolts):
        a = 2 * math.pi * (i + .5) / bolts
        q = pt(cu + math.cos(a) * (r + w_ / 2), cv + math.sin(a) * (r + w_ / 2))
        if P.depth(*q) > .2:
            circ(d, c, *P.p(*q), P.F * w_ * .2 / P.depth(*q), fill=L.tone((206, 214, 218), *q) if L else (206, 214, 218), w=1.4)


def _circle(P, pt, cu, cv, r, n=40):
    return [pt(cu + math.cos(2 * math.pi * i / n) * r, cv + math.sin(2 * math.pi * i / n) * r) for i in range(n)]


def _front_wall(P, d, c, t, L, kw):
    """The hall's side of the wall: window frame, lock, lever."""
    x0, x1, y0, y1 = WIN
    _grid(P, d, c, L, WALLC, "z", HZ, -HX, HX, 0, HY, 24, 14, holes=[(x0, x1, y0, y1), (LOCK[0], LOCK[1], 0, LOCK[2])], pat=lambda u, v: TILEC if v < .5 else WALLC)
    f = .13
    for a, b, g, h in ((x0 - f, x0, y0 - f, y1 + f), (x1, x1 + f, y0 - f, y1 + f), (x0, x1, y1, y1 + f), (x0, x1, y0 - f, y0)):
        _q(P, d, c, L, [(a, g, HZ - .05), (b, g, HZ - .05), (b, h, HZ - .05), (a, h, HZ - .05)], STEEL, w=2)
    for i in range(11):
        for yy in (y0 - f / 2, y1 + f / 2):
            q = (x0 + (x1 - x0) * i / 10, yy, HZ - .06)
            if P.depth(*q) > .3:
                circ(d, c, *P.p(*q), P.F * .022 / P.depth(*q), fill=L.tone((190, 200, 206), *q), w=1.2)
    for i in range(7):
        for xx in (x0 - f / 2, x1 + f / 2):
            q = (xx, y0 + (y1 - y0) * i / 6, HZ - .06)
            if P.depth(*q) > .3:
                circ(d, c, *P.p(*q), P.F * .022 / P.depth(*q), fill=L.tone((190, 200, 206), *q), w=1.2)
    # lock casing, its lamp and the sign
    a, b, h = LOCK
    for p0, p1, g0, g1 in ((a - .13, a, 0, h + .13), (b, b + .13, 0, h + .13), (a, b, h, h + .13)):
        _q(P, d, c, L, [(p0, g0, HZ - .04), (p1, g0, HZ - .04), (p1, g1, HZ - .04), (p0, g1, HZ - .04)], (212, 168, 60), w=2)
    q = (2.55, 2.52, HZ - .08)
    if P.depth(*q) > .3:
        r = P.F / P.depth(*q)
        g = kw.get("sign", 0.0)
        cc = mix((236, 60, 44), (90, 236, 120), g)
        X, Y = P.p(*q)
        rrect(d, c, X - .17 * r, Y - .09 * r, X + .17 * r, Y + .09 * r, .04 * r, fill=(44, 50, 58), w=2)
        circ(d, c, X, Y, .058 * r, fill=cc, w=1.6)
        glow(d, c, circle=(X, Y, .13 * r), col=cc, alpha=.5, blur=.06 * r)
        S = [(1.98, 2.98, HZ - .03), (3.12, 2.98, HZ - .03), (3.12, 2.72, HZ - .03), (1.98, 2.72, HZ - .03)]
        if all(P.depth(*z) > .2 for z in S):  # painted on a plate, so it follows the perspective of the wall
            from .sets_cinema import _warp_paste
            if "sign" not in _TEX:
                im = Image.new("RGB", (570, 130), (226, 226, 214))
                props.fit_text(ImageDraw.Draw(im), Cam(1.0, 360, 640, ss=1), "DIVE LOCK", 20, 8, 550, 122, color=(30, 36, 46), max_px=92)
                _TEX["sign"] = im
            m = L.mul(*q)
            im = Image.merge("RGB", [ch.point(lambda v, k=k: int(min(255, v * k))) for ch, k in zip(_TEX["sign"].split(), m)])
            _warp_paste(d._image, im, [c.p(*P.p(*z)) for z in S])
            poly(d, c, [P.p(*z) for z in S], None, w=2)
    # the lever
    q = (1.64, 1.2, HZ - .05)
    if P.depth(*q) > .3:
        _box(P, d, c, L, 1.53, .95, HZ - .1, 1.75, 1.5, HZ, (70, 78, 88), w=2)
        _q(P, d, c, L, [(1.625, 1.02, HZ - .105), (1.655, 1.02, HZ - .105), (1.655, 1.43, HZ - .105), (1.625, 1.43, HZ - .105)], (20, 24, 30), w=1)
        e = lever_end(kw.get("lever", 0.0))
        r = P.F / P.depth(*q)
        P.seg(d, c, (1.64, 1.225, HZ - .1), e, w=.062 * r, fill=OUT)
        P.seg(d, c, (1.64, 1.225, HZ - .1), e, w=.04 * r, fill=L.tone((190, 198, 204), *e))
        circ(d, c, *P.p(*e), .052 * r * 1.05, fill=L.tone((222, 50, 40), *e, k=1.1), w=2)


_TEX = {}


def lever_end(k):
    """Where the red ball of the lever is (world) for lever = k (0 up, 1 down)."""
    a = math.radians(52 - 104 * k)
    return (1.64, 1.225 + .26 * math.sin(a), HZ - .1 - .26 * math.cos(a))


def _door_pt(kw):
    a, b, h = LOCK
    an = math.radians(100 * kw.get("door", 0.0))

    def D(x, y, e=0.0):  # hinge on the right side (x = b), it swings into the hall
        u = b - x
        return (b - u * math.cos(an) - e * math.sin(an), y, HZ - .02 - u * math.sin(an) + e * math.cos(an) * -1)
    return D


def _lock_door(P, d, c, t, L, kw):
    a, b, h = LOCK
    D = _door_pt(kw)
    pu, pv, pr = PORT
    _annulus(P, d, c, L, (a, b, 0, h), PORT, lambda u, v: D(u, v), STEEL)
    P.quad(d, c, [D(a, 0), D(b, 0), D(b, h), D(a, h)], None, w=2.6)
    inner = P.depth(*D(pu, pv, .1)) < P.depth(*D(pu, pv, 0))
    e = .02 if inner else -.02
    for g0, g1 in ((.12, .86),):
        _q(P, d, c, L, [D(a + .12, g0, e), D(b - .12, g0, e), D(b - .12, g1, e), D(a + .12, g1, e)], shade(STEEL, .88), w=1.8)
    glass = [P.p(*q) for q in _circle(P, lambda u, v: D(u, v), *PORT)]
    glow(d, c, glass, col=(120, 190, 210), alpha=.10)
    g = [P.p(*D(pu + u, pv + v)) for u, v in ((-.2, .06), (-.02, .26), (.05, .24), (-.17, -.02))]
    glow(d, c, g, col=(220, 246, 255), alpha=.22)
    _ring(P, d, c, L, PORT, lambda u, v: D(u, v, e), .075, (176, 186, 192), bolts=10)
    # wheel
    q = D(pu, .52, e * 3)
    if P.depth(*q) > .2:
        r = .2
        for i in range(3):
            an = kw.get("wheel", 0.0) + i * math.pi / 3
            P.seg(d, c, D(pu - math.cos(an) * r, .52 - math.sin(an) * r, e * 3), D(pu + math.cos(an) * r, .52 + math.sin(an) * r, e * 3), w=P.F * .03 / P.depth(*q), fill=L.tone((196, 60, 48), *q))
        P.quad(d, c, _circle(P, lambda u, v: D(u, v, e * 3), pu, .52, r), None, w=P.F * .05 / P.depth(*q), outline=OUT)
        P.quad(d, c, _circle(P, lambda u, v: D(u, v, e * 3), pu, .52, r - .008), None, w=P.F * .028 / P.depth(*q), outline=L.tone((206, 66, 52), *q))


def _hatch_wall(P, d, c, t, L, kw, sun):
    """The far wall of the lock with the round hatch into the tank."""
    a, b, h = LOCK
    op = kw.get("hatch", 0.0)
    k = kw.get("lmaw") or {}
    cu, cv, r = HATCH
    pt = lambda u, v: (u, v, LZ)
    img = d._image
    ring = [P.p(*q) for q in _circle(P, pt, *HATCH)]
    if op > 0:  # the tank behind: dark water, the light, the mouth round it
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).polygon([c.p(*q) for q in ring], fill=255)
        keep = img.copy()
        poly(d, c, [(p[0], p[1]) for p in ring], (4, 12, 20), w=0)
        (X, Y), rr = P.p(cu, cv, LZ + .9), P.F / P.depth(cu, cv, LZ + .9)
        q = kw.get("lure") or {}
        lx, ly = P.p(q["x"], q["y"], q["z"]) if q.get("k", 0) > 0 else (X, Y)
        if k.get("k", 0) > 0:
            ca.maw(d, c, X, Y, .86 * rr * k.get("s", 1.0), .84 * rr * k.get("s", 1.0), k.get("open", 1.0), lx=lx, ly=ly, lr=.95 * rr, k=k["k"], t=t, teeth=8, amb=.05)
        if q.get("k", 0) > 0 and q["z"] > LZ:
            _lure(P, d, c, q, t)
        if op < 1:  # the plate slides up out of the way
            lift = 2 * r * 1.04 * op
            poly(d, c, [P.p(*z) for z in _circle(P, pt, cu, cv + lift, r * 1.02)], L.tone((104, 118, 126), cu, cv, LZ), w=2.5)
            for s_ in (-.3, 0, .3):
                P.seg(d, c, (cu - .42, cv + lift + s_, LZ), (cu + .42, cv + lift + s_, LZ), w=3, fill=L.tone((74, 86, 94), cu, cv, LZ))
        img.paste(keep, (0, 0), m.point(lambda v: 255 - v))
    else:
        poly(d, c, ring, L.tone((104, 118, 126), cu, cv, LZ), w=2.5)
        for s_ in (-.3, 0, .3):
            P.seg(d, c, (cu - .42, cv + s_, LZ), (cu + .42, cv + s_, LZ), w=3, fill=L.tone((74, 86, 94), cu, cv, LZ))
    _annulus(P, d, c, L, (a, b, 0, h + .1), HATCH, pt, shade(STEEL, .72))
    _ring(P, d, c, L, HATCH, pt, .08, (150, 160, 166), bolts=12)


def _lock_chamber(P, d, c, t, kw, sun):
    """The small steel room between the door and the hatch, seen from the hall through the door or its porthole."""
    a, b, h = LOCK
    q = kw.get("lure") or {}
    lamps = [(2.55, 2.1, 7.1, .55, (.8, .95, 1.0), 1.1)]
    if q.get("k", 0) > 0 and q["z"] > 5.5:
        lamps.append((q["x"], q["y"], min(q["z"], LZ + .3), .9 * q["k"], (1.1, .84, .46), .9))
    L = Lamps((.13, .18, .22), lamps)
    g = kw.get("gush", 0.0)
    rib = lambda col: (lambda u, v: shade(col, .84) if int((u - 6.3) / .2) % 2 else col)
    _hatch_wall(P, d, c, t, L, kw, sun)
    _grid(P, d, c, L, (92, 104, 112), "y", 0.0, a, b, HZ, LZ, 4, 6)
    _grid(P, d, c, L, (92, 104, 112), "y", h + .1, a, b, HZ, LZ, 4, 6)
    for xx in (a, b):
        _grid(P, d, c, L, STEEL, "x", xx, HZ, LZ, 0, h + .1, 8, 7, pat=rib(shade(STEEL, .8)))
    for e0, e1 in (((a, 0, LZ), (a, h + .1, LZ)), ((b, 0, LZ), (b, h + .1, LZ)), ((a, 0, LZ), (b, 0, LZ)), ((a, 0, HZ), (a, 0, LZ)), ((b, 0, HZ), (b, 0, LZ)), ((a, h + .1, LZ), (b, h + .1, LZ))):
        P.seg(d, c, e0, e1, w=2, fill=(16, 24, 30))
    if g > 0:  # the sea pushing in under the hatch and running over the floor
        cu, cv, r = HATCH
        y0 = cv - r * .86
        for k_, w_, col in ((1.0, .50, (28, 78, 98)), (.8, .34, (46, 108, 130)), (.6, .12, (104, 164, 182))):
            pts = []
            for i in range(9):
                u = i / 8
                pts.append((u, LZ - .03 - .55 * u * g, y0 * (1 - u * u)))
            lf = [P.p(cu - w_ * g * (1 + .35 * u) + .02 * math.sin(t * 9 + u * 6 + w_ * 9), max(.02, y), z) for u, z, y in pts]
            rt = [P.p(cu + w_ * g * (1 + .35 * u) + .02 * math.sin(t * 8 + u * 5 + w_ * 5), max(.02, y), z) for u, z, y in pts]
            poly(d, c, lf + rt[::-1], col, w=1, outline=col)
        fl = [P.p(cu + math.cos(a_) * .56 * (1 + .06 * math.sin(t * 7 + a_ * 3)), .012, LZ - .62 + math.sin(a_) * .24 * g) for a_ in [i * math.pi / 10 for i in range(20)]]
        poly(d, c, fl, (64, 128, 146), w=1, outline=(170, 216, 226))


def _lock_water(P, d, c, t, kw):
    """Water standing in the lock, seen through the porthole: a blue veil up to its level, with a moving surface."""
    lv = kw.get("lockw", 0.0)
    if lv <= .005:
        return
    a, b, h = LOCK
    y = lv * (h + .1)
    n = 12
    z = HZ + .3
    top = [P.p(a + (b - a) * i / n, min(h + .1, y + .025 * math.sin(t * 5 + i * .9) * min(1, (1 - lv) * 12)), z) for i in range(n + 1)]
    glow(d, c, top + [P.p(b, 0, z), P.p(a, 0, z)], col=(26, 92, 120), alpha=.55)
    if lv < .98:
        line(d, c, top, w=max(2.0, P.F * .02 / P.depth(2.5, y, z)), fill=(170, 222, 234))


def _hall_shell(P, d, c, t, L, kw, back=False):
    def floor(u, v):
        return FLOORC if (math.floor(u / .7) + math.floor(v / .7)) % 2 else shade(FLOORC, .9)
    _grid(P, d, c, L, CEILC, "y", HY, -HX, HX, 0, HZ, 18, 14)
    _grid(P, d, c, L, FLOORC, "y", 0, -HX, HX, 0, HZ, 24, 18, pat=floor)
    for xx in (-HX, HX):
        _grid(P, d, c, L, WALLC, "x", xx, 0, HZ, 0, HY, 14, 12, pat=lambda u, v: TILEC if v < .5 else shade(WALLC, .92))
    if back:
        _grid(P, d, c, L, WALLC, "z", 0, -HX, HX, 0, HY, 18, 12, pat=lambda u, v: TILEC if v < .5 else WALLC)
        _q(P, d, c, L, [(-.6 - .9, 0, .02), (-.6 + .9, 0, .02), (-.6 + .9, 2.3, .02), (-.6 - .9, 2.3, .02)], (34, 42, 54), w=2)
    for e0, e1 in (((-HX, 0, 0), (-HX, 0, HZ)), ((HX, 0, 0), (HX, 0, HZ)), ((-HX, HY, 0), (-HX, HY, HZ)), ((HX, HY, 0), (HX, HY, HZ)), ((-HX, 0, HZ), (-HX, HY, HZ)), ((HX, 0, HZ), (HX, HY, HZ))):
        P.seg(d, c, e0, e1, w=2, fill=(18, 26, 36))
    k = kw.get("power", 1.0)
    for x, z in ((-2.4, 2.6), (2.6, 3.4)):
        _q(P, d, c, None, [(x - .4, HY - .01, z - .14), (x + .4, HY - .01, z - .14), (x + .4, HY - .01, z + .14), (x - .4, HY - .01, z + .14)], mix((40, 44, 52), (255, 240, 206), k), w=2)
    # the light of the water dancing on the floor
    s = kw.get("sun", 1.0)
    for i in range(9):
        x, z = -3.2 + (i % 3) * 1.9 + .25 * math.sin(t * .5 + i), 2.4 + (i // 3) * 1.15 + .2 * math.sin(t * .4 + i * 2)
        pts = [(x + math.cos(a) * (.42 + .12 * math.sin(3 * a + t * .9 + i)), .004, z + math.sin(a) * (.22 + .07 * math.sin(2 * a + t * .7 + i))) for a in [j * math.pi / 7 for j in range(14)]]
        if all(P.depth(*q) > .3 for q in pts):
            glow(d, c, [P.p(*q) for q in pts], col=(90, 200, 226), alpha=.10 * s, blur=min(16, P.F * .05 / P.depth(x, 0, z)))


def _bench(P, d, c, L):
    _box(P, d, c, L, -3.95, 0, 4.4, -3.6, .42, 4.55, (70, 76, 84), w=2)
    _box(P, d, c, L, -3.95, 0, 2.6, -3.6, .42, 2.75, (70, 76, 84), w=2)
    _box(P, d, c, L, -4.0, .42, 2.4, -3.55, .5, 4.8, (150, 112, 74), w=2)


def _hoist(P, d, c, L, hose=None):
    """The steel arm with a pulley over the dive lock (it lifts the divers in and out); hose() is drawn between its plates."""
    _box(P, d, c, L, 2.42, 3.16, 5.86, 2.68, 3.62, 6.0, (120, 92, 44), w=2)
    _box(P, d, c, L, 2.51, 3.50, 4.95, 2.59, 3.60, 5.9, (176, 138, 60), w=2)
    q = (2.55, 3.40, 5.02)
    if P.depth(*q) < .25:
        return
    r = P.F / P.depth(*q)
    side = min(1.0, abs(P.pos[0] - q[0]) / max(.3, abs(P.pos[2] - q[2])) + .34)  # a wheel seen almost edge-on from the front
    if hose:
        hose()
    ell(d, c, *P.p(*q), .115 * r * side, .115 * r, fill=L.tone((96, 104, 112), *q), w=2)
    ell(d, c, *P.p(*q), .05 * r * side, .05 * r, fill=L.tone((176, 138, 60), *q), w=1.6)


def _puddle(P, d, c, t, kw):
    ink = kw.get("ink", 0.0)  # what ran out of the helmet, washed away by the flood
    if ink > 0.01 and kw.get("puddle", 0) <= 0:
        ink = 0
    k = kw.get("puddle", 0.0)
    if k <= 0:
        return
    cx, cz = kw.get("pudx", 2.5), kw.get("pudz", 5.0)
    pts = [(cx + math.cos(a) * k * (.95 + .13 * math.sin(3 * a + 1) + .07 * math.sin(5 * a)), .006, cz + math.sin(a) * k * (.8 + .1 * math.sin(2 * a + 2))) for a in [j * math.pi / 18 for j in range(36)]]
    P.quad(d, c, pts, (22, 46, 62), w=1.5, outline=(60, 110, 130))
    pts = [(cx - .2 * k + math.cos(a) * k * .42, .007, cz + .2 * k + math.sin(a) * k * .12) for a in [j * math.pi / 12 for j in range(24)]]
    if all(P.depth(*q) > .3 for q in pts):
        glow(d, c, [P.p(*q) for q in pts], col=(150, 214, 230), alpha=.26, blur=5)
    if ink > .01:
        pts = [(1.74 + math.cos(a) * .70, .008, 4.86 + math.sin(a) * .20) for a in [j * math.pi / 16 for j in range(32)]]
        if all(P.depth(*q) > .2 for q in pts):
            glow(d, c, [P.p(*q) for q in pts], col=(4, 8, 13), alpha=.96 * ink, blur=1.2)


def _shadow(P, d, c, X, Y, Z, r=.34, a=.45):
    if abs(P.f[1]) < .95 and P.depth(X, 0, Z) > .4:
        pts = [(X + math.cos(q) * r, .004, Z + math.sin(q) * r * .6) for q in [i * math.pi / 8 for i in range(16)]]
        if all(P.depth(*z) > .2 for z in pts):
            glow(d, c, [P.p(*z) for z in pts], col=(4, 8, 14), alpha=a, blur=P.F * .03 / P.depth(X, 0, Z))


def _water_world(P, d, c, t, kw, cast, sun):
    """Everything in the tank, back to front."""
    power = kw.get("power", 1.0)
    water_back(P, d, c, sun)
    if P.f[2] > 0 or kw.get("rays"):
        for i in range(5):  # shafts of light from the surface
            x = -4.5 + i * 2.0 + .3 * math.sin(t * .3 + i)
            q = [(x, 5.5, 12), (x + .7, 5.5, 12), (x + 1.6, .2, 12), (x - .1, .2, 12)]
            if all(P.depth(*z) > .5 for z in q):
                glow(d, c, [P.p(*z) for z in q], col=(130, 214, 226), alpha=.07 * sun, blur=20)
    b = kw.get("beast")
    if b and b["z"] > 10:
        _beast(P, d, c, b, sun)
    _seabed(P, d, c, t, sun, power)
    items = [(P.depth(r[0], 0, r[1]), lambda r=r: _rock(P, d, c, r, sun)) for r in ROCKS]
    items += [(P.depth(x, 0, z), lambda x=x, z=z, h=h: _weed(P, d, c, t, x, z, h, sun)) for x, z, h in (((-3.1, 9.4, 1.7), (3.2, 8.8, 1.3), (-4.0, 10.6, 2.4), (4.4, 11.0, 2.2), (.3, 13.2, 1.5)) if kw.get("weed", 1) else ())]
    e = kw.get("eye")
    if e and e.get("k", 1) > 0:
        def ey():
            (X, Y), r = P.p(e["x"], e["y"], e["z"]), P.F / P.depth(e["x"], e["y"], e["z"])
            ca.eye(d, c, X, Y, e["R"] * r, e.get("open", 1.0), e.get("look", 0.0), e.get("looky", 0.0), e.get("pupil", 1.0), e.get("k", 1.0), t)
        items.append((P.depth(e["x"], e["y"], e["z"]), ey))
    items.append((P.depth(0, 1, 11), lambda: _fish(P, d, c, t, sun, kw.get("fish", 1.0))))
    dv = kw.get("divers", [])
    tone = lambda col, m: tuple(int(a * q) for a, q in zip(fog(col, math.dist(P.pos, m) * .55, sun, 6.0), (1, 1, 1)))
    for q in dv:
        items.append((P.depth(q["x"], 1, q["z"]) + (.03 if P.f[2] > 0 else -.03), lambda q=q: draw_hose(P, d, c, hose_pts(q, t), tone, shift=_hose_shift(P, q))))
        items.append((P.depth(q["x"], 1, q["z"]) - .04, lambda q=q: (_lampglow(P, d, c, q, sun), _bubbles(P, d, c, q, t, sun))))
    items += [(P.depth(q[0], 1, q[2]), q[3]) for q in cast]
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    _snow(P, d, c, t, sun)
    if b and b["z"] <= 10:
        _beast(P, d, c, b, sun)


def aqua(d, c, t=0.0, _cast=(), **kw):
    P = acam(kw)
    sun = kw.get("sun", 1.0)
    L = hall_light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(6, 10, 16), w=0)
    inlock = lambda q: LOCK[0] - .1 < q[0] < LOCK[1] + .1 and 6.02 < q[2] < LZ
    tank = [q for q in _cast if q[2] > 6.1 and not inlock(q)]
    lock = [q for q in _cast if inlock(q)]
    hall = [q for q in _cast if q[2] <= 6.1]
    by = lambda lst: sorted(lst, key=lambda q: -P.depth(q[0], q[1] + .9, q[2]))
    lure = kw.get("lure") or {}
    if P.pos[2] > 6.15 and not kw.get("inlock"):  # ---- in the tank, looking back at the hall
        if P.f[2] < -.2:
            water_back(P, d, c, sun)
            _hall_shell(P, d, c, t, L, kw, back=True)
            _bench(P, d, c, L)
            for q in by(hall):
                _shadow(P, d, c, *q[:3])
                q[3]()
            Z = 6.15
            x0, x1, y0, y1 = WIN
            glass = [P.p(x0, y1, Z), P.p(x1, y1, Z), P.p(x1, y0, Z), P.p(x0, y0, Z)]
            glow(d, c, glass, col=(30, 110, 140), alpha=.26)
            us = [-16, -9, -6, x0, x1, 4, 7, 10, 16]
            wt = lambda p: fog(mix((60, 84, 92), (30, 50, 58), max(0, min(1, (1.8 - p[1]) / 3))), math.dist(P.pos, p) * .9, sun, 6)
            for i in range(-8, 9):
                for j in range(-1, 14):
                    q0 = (i * 1.25 - .6, SAND + (j + 1) * 1.1)
                    cells = [(max(q0[0], a), min(q0[0] + 1.25, b), max(q0[1], g), min(q0[1] + 1.1, h)) for a, b, g, h in ((-20, x0, -5, 20), (x1, 20, -5, 20), (x0, x1, -5, y0), (x0, x1, y1, 20))]
                    for a, b, g, h in cells:
                        if b - a > .01 and h - g > .01:
                            P.quad(d, c, [(a, g, Z), (b, g, Z), (b, h, Z), (a, h, Z)], wt(((a + b) / 2, (g + h) / 2, Z)), w=1, outline=shade(wt(((a + b) / 2, (g + h) / 2, Z)), .9))
            f = .12
            for a, b, g, h in ((x0 - f, x0, y0 - f, y1 + f), (x1, x1 + f, y0 - f, y1 + f), (x0, x1, y1, y1 + f), (x0, x1, y0 - f, y0)):
                P.quad(d, c, [(a, g, Z + .01), (b, g, Z + .01), (b, h, Z + .01), (a, h, Z + .01)], fog((110, 130, 138), math.dist(P.pos, (0, 2, Z)) * .7, sun), w=2)
            glow(d, c, [P.p(x0 - .4, y1 + .4, Z), P.p(x1 + .4, y1 + .4, Z), P.p(x1 + .4, y0 - .4, Z), P.p(x0 - .4, y0 - .4, Z)], col=(120, 210, 226), alpha=.10, blur=min(40, P.F * .5 / P.depth(-.8, 2, Z)))
            pt = lambda u, v: (u, v, Z + .02)
            P.quad(d, c, _circle(P, pt, HATCH[0], HATCH[1], HATCH[2] + .12), fog((120, 136, 140), math.dist(P.pos, (2.5, 1.2, Z)) * .8, sun), w=2)
            P.quad(d, c, _circle(P, pt, *HATCH), fog((70, 84, 90), math.dist(P.pos, (2.5, 1.2, Z)) * .8, sun), w=2)
            _seabed(P, d, c, t, sun, kw.get("power", 1.0))
            b = kw.get("beast")
            its = [(P.depth(r[0], 0, r[1]), lambda r=r: _rock(P, d, c, r, sun)) for r in ROCKS if r[1] < P.pos[2] - 1.5 and kw.get("rocks", 1)]
            tone = lambda col, m: fog(col, math.dist(P.pos, m) * .5, sun, 6.0)
            for q in kw.get("divers", []):
                its.append((P.depth(q["x"], 1, q["z"]) - .03, lambda q=q: draw_hose(P, d, c, hose_pts(q, t), tone, shift=_hose_shift(P, q))))
                its.append((P.depth(q["x"], 1, q["z"]) + .03, lambda q=q: (_lampglow(P, d, c, q, sun), _bubbles(P, d, c, q, t, sun))))
            its += [(P.depth(q[0], 1, q[2]), q[3]) for q in tank]
            if b:
                def bst():
                    _beast(P, d, c, b, sun)
                its.append((P.depth(b["x"], b["y"], b["z"]), bst))
            for _, fn in sorted(its, key=lambda v: -v[0]):
                fn()
            _snow(P, d, c, t, sun)
        else:
            _water_world(P, d, c, t, kw, tank, sun)
        return
    if not kw.get("inlock"):
        _water_world(P, d, c, t, kw, tank, sun)
        # glass: a cold tint and two long reflections
        x0, x1, y0, y1 = WIN
        for a, w_ in ((-2.5, .5), (-1.7, .16), (.2, .3)):
            g = [(a, y0, 6.1), (a + w_, y0, 6.1), (a + w_ + 1.0, y1, 6.1), (a + 1.0, y1, 6.1)]
            if all(P.depth(*q) > .2 for q in g):
                glow(d, c, [P.p(*q) for q in g], col=(190, 236, 246), alpha=.045)
    if kw.get("inlock") and P.f[2] < 0:  # ---- in the lock, looking out through the porthole at the hall
        _hall_shell(P, d, c, t, L, kw, back=True)
        for q in by(hall):
            _shadow(P, d, c, *q[:3])
            q[3]()
        Lk = Lamps((.30, .39, .44), [(2.55, 1.9, 7.0, .75, (.8, .95, 1.0), 1.1)])
        _lock_door(P, d, c, t, Lk, kw)
        a, b, h = LOCK
        _grid(P, d, c, Lk, STEEL, "z", HZ + .02, a - .5, b + .5, 0, 3, 8, 8, holes=[(a, b, 0, h)])
        _grid(P, d, c, Lk, (92, 104, 112), "y", 0.0, a, b, HZ, LZ, 4, 6)
        _grid(P, d, c, Lk, (92, 104, 112), "y", h + .1, a, b, HZ, LZ, 4, 6)
        for xx in (a, b):
            _grid(P, d, c, Lk, STEEL, "x", xx, HZ, LZ, 0, h + .1, 8, 7, pat=lambda u, v: shade(STEEL, .67) if int((u - 6.3) / .2) % 2 else shade(STEEL, .8))
        for q in by(lock):
            q[3]()
        _snow(P, d, c, t, sun, 0)
        return
    # the lock, whoever is in it, then the wall in front
    _lock_chamber(P, d, c, t, kw, sun)
    tone_l = lambda col, m: shade(col, .75)
    hs = kw.get("lockhose")
    if hs and not hs.get("front"):
        draw_hose(P, d, c, [tuple(q) for q in _bez(hs["p"], 22, t, hs.get("wob", 0))], tone_l)
    if hs and hs.get("front"):
        hp = [tuple(q) for q in _bez(hs["p"], 40, t, hs.get("wob", 0))]
        draw_hose(P, d, c, [q for q in hp if q[2] > 5.9], lambda col, m: shade(col, .62 if m[2] < 6.6 else .42))
    for q in by(lock):
        q[3]()
    if lure.get("k", 0) > 0 and 6.05 < lure["z"] <= LZ:
        _lure(P, d, c, lure, t)
    _lock_water(P, d, c, t, kw)
    if kw.get("inlock"):
        return
    op = kw.get("door", 0.0)
    _front_wall(P, d, c, t, L, kw)
    if op <= .01:
        _lock_door(P, d, c, t, L, kw)
    _hall_shell(P, d, c, t, L, kw)
    _puddle(P, d, c, t, kw)
    its = [(P.depth(-3.8, .9, 3.6), lambda: _bench(P, d, c, L))] if kw.get("bench", 1) else []
    if op > .01:
        dm = _door_pt(kw)(LOCK[0] + .3, 1.0)
        its.append((P.depth(*dm), lambda: _lock_door(P, d, c, t, L, kw)))
    if hs and hs.get("hoist"):  # the hose hangs from the pulley: drawn with the arm
        its.append((P.depth(2.55, 3.4, 5.1) + .02, lambda: _hoist(P, d, c, L, lambda: draw_hose(P, d, c, [q for q in hp if q[2] <= 6.0], lambda col, m: L.tone(col, *m, k=1.1)))))
    else:
        its.append((P.depth(2.55, 3.4, 5.4), lambda: _hoist(P, d, c, L)))
    if hs and hs.get("front") and not hs.get("hoist"):
        its.append((hs.get("depth", P.depth(*hs["p"][0])) + .05, lambda: draw_hose(P, d, c, [q for q in hp if q[2] <= 6.0], lambda col, m: L.tone(col, *m, k=1.1))))
    if lure.get("k", 0) > 0 and lure["z"] <= 6.05:
        its.append((P.depth(lure["x"], lure["y"], lure["z"]), lambda: _lure(P, d, c, lure, t)))

    def grounded(q):
        def go():
            if kw.get("shadows", 1):
                _shadow(P, d, c, q[0], q[1], q[2], a=.5 if q[1] < .03 else .62)
            q[3]()
        return go
    its += [(P.depth(q[0], q[1] + .9, q[2]), grounded(q)) for q in hall]
    if kw.get("beam"):
        its.append((P.depth(kw["beam"]["x"], 1, kw["beam"]["z"]) + .02, lambda: _beam(P, d, c, kw["beam"])))
    for _, fn in sorted(its, key=lambda v: -v[0]):
        fn()


def _beam(P, d, c, b):
    """A flashlight beam from a hand (x, y, z) to a spot on the window (tx, ty)."""
    a, q = (b["x"], b["y"], b["z"]), (b["tx"], b["ty"], 6.0)
    if P.depth(*a) < .3 or P.depth(*q) < .3:
        return
    A, B = P.p(*a), P.p(*q)
    r = P.F / P.depth(*q) * .62
    ux, uy = B[0] - A[0], B[1] - A[1]
    n = math.hypot(ux, uy) + 1e-6
    glow(d, c, [(A[0] - uy / n * 5, A[1] + ux / n * 5), (B[0] - uy / n * r * .9, B[1] + ux / n * r * .9), (B[0] + uy / n * r * .9, B[1] - ux / n * r * .9), (A[0] + uy / n * 5, A[1] - ux / n * 5)], col=(255, 246, 206), alpha=.16, blur=9)
    glow(d, c, circle=(*B, r), col=(255, 246, 206), alpha=.20, blur=r * .3)


def _bez(p, n, t, wob=0.0):
    """A smooth curve through 3-5 control points (Catmull-Rom)."""
    q = [p[0]] + list(p) + [p[-1]]
    out = []
    m = len(p) - 1
    for i in range(n + 1):
        u = i / n * m
        k = min(m - 1, int(u))
        f = u - k
        a, b, e, g = q[k], q[k + 1], q[k + 2], q[k + 3]
        pt = [.5 * (2 * b[j] + (e[j] - a[j]) * f + (2 * a[j] - 5 * b[j] + 4 * e[j] - g[j]) * f * f + (3 * b[j] - a[j] - 3 * e[j] + g[j]) * f ** 3) for j in range(3)]
        if wob:
            pt[0] += wob * math.sin(t * 5 + u * 4) * math.sin(math.pi * i / n)
        out.append(pt)
    return out


# ------------------------------------------------------------------ the glass tunnel
TR, TW = 1.5, 1.0   # radius of the arch, height where it starts


def _arch(z, r=TR, n=16):
    return [(-r, 0, z)] + [(-math.cos(math.pi * i / n) * r, TW + math.sin(math.pi * i / n) * r, z) for i in range(n + 1)] + [(r, 0, z)]


def tunnel_light(kw):
    s = kw.get("sign") or {}
    L = [(s.get("x", 0), s.get("y", 2), s.get("z", 14) - .3, .9 * s.get("k", 0.0), (.35, 1.1, .55), 1.5)]
    g = kw.get("glow", 1.0)
    return Lamps((.20 * g + .05, .30 * g + .06, .40 * g + .08), L)


def tunnel_actor(kw):
    L = tunnel_light(kw)

    L0 = tunnel_light(dict(kw, glow=0.0))
    off = kw.get("off")
    dead = kw.get("dead")

    def f(x, y, z):
        m = L.mul(x, y, z)
        if off is not None or dead is not None:
            q = max(0.0, min(1.0, (z - dead) / 1.4 + .5)) if dead is not None else max(0.0, min(1.0, (off - z) / 1.4 + .5))
            m = tuple(a * q + b * (1 - q) for a, b in zip(m, L0.mul(x, y, z)))
        return tuple(min(1.1, v * 1.5 + .06) for v in m)
    return f


def tunnel(d, c, t=0.0, _cast=(), **kw):
    P = acam(kw)
    sun = kw.get("sun", .5)
    L = tunnel_light(kw)
    water_back(P, d, c, sun)
    end = kw.get("end", 16.0)
    off = kw.get("off")
    gl = kw.get("glow", 1.0)

    def gz(z):  # how bright the tunnel is at this depth (off = every lamp further than this is dead)
        if kw.get("dead") is not None:  # they die behind him: everything nearer than this z is dark
            return max(0.0, min(1.0, (z - kw["dead"]) / 1.4 + .5)) * gl
        return gl if off is None else max(0.0, min(1.0, (off - z) / 1.4 + .5)) * gl
    Ld = tunnel_light(dict(kw, glow=0.0))
    Ll = tunnel_light(dict(kw, glow=1.0))

    def tone(col, x, y, z, k=1.0):
        return mix(Ld.tone(col, x, y, z, k=k), Ll.tone(col, x, y, z, k=k), gz(z))
    b = kw.get("belly") or {}
    fwd = P.f[2] > 0
    if b.get("k", 0) > 0:  # ---- the thing passing over the glass, with everybody it has caught
        z0, y = b["z"], b.get("y", 5.2)
        cells = 26
        ln = b.get("len", 24.0)
        prof = lambda u: 3.0 * math.sin(math.pi * min(1, max(0, u)) ** .62) ** .6 + .02
        base = water_col(60, sun)
        rows = []
        for i in range(cells):
            u0, u1 = i / cells, (i + 1) / cells
            rows.append((z0 + u0 * ln, z0 + u1 * ln, prof(u0), prof(u1), i))
        for za, zb, wa, wb, i in sorted(rows, key=lambda r: -abs((r[0] + r[1]) / 2 - P.pos[2])):
            for j in range(8):
                v0, v1 = -1 + j / 4, -1 + (j + 1) / 4
                sg = lambda v: .5 * v * v  # the belly is round
                mid = abs((v0 + v1) / 2)
                cc = mix((30, 46, 54), (10, 16, 24), mid)
                if i % 2:
                    cc = shade(cc, .86)
                cc = mix(cc, mix(DEEP, base, .4), min(.55, abs(za - P.pos[2]) / 34) * .8)
                P.quad(d, c, [(wa * v0, y + sg(v0) * wa * .4, za), (wa * v1, y + sg(v1) * wa * .4, za), (wb * v1, y + sg(v1) * wb * .4, zb), (wb * v0, y + sg(v0) * wb * .4, zb)], cc, w=1, outline=cc)
        for j in range(int(ln / 1.15)):  # ribs under the skin: curved, with a lit edge
            u = (j + .5) * 1.15 / ln
            w_, z_ = prof(u), z0 + u * ln
            if w_ < .3:
                continue
            for dz, col, th in ((0, (9, 14, 20), .10), (.11, (52, 74, 80), .035)):
                arc_ = [(w_ * v, y + .5 * v * v * w_ * .4 - .02, z_ + dz + .75 * v * v) for v in [(k / 8 - 1) * .86 for k in range(17)]]
                for p0, p1 in zip(arc_, arc_[1:]):
                    if P.depth(*p0) > .3 and P.depth(*p1) > .3:
                        P.seg(d, c, p0, p1, w=min(16, P.F * th / P.depth(*p0)), fill=col)
        for j in range(34):  # pale blotches and scars
            u, v = .06 + .88 * ca._hash(j, 11), -.75 + 1.5 * ca._hash(j, 12)
            w_, z_ = prof(u), z0 + u * ln
            r_ = .10 + .22 * ca._hash(j, 13)
            pts = [(w_ * v + math.cos(q) * r_, y + .2 * v * v * w_ - .03, z_ + math.sin(q) * r_ * (1.2 + ca._hash(j, 14))) for q in [k * math.pi / 5 for k in range(10)]]
            if all(P.depth(*q) > .3 for q in pts):
                P.quad(d, c, pts, (58, 76, 78) if j % 3 else (12, 18, 24), w=0)
        for k, (uf, sz) in enumerate(((.80, 1.0), (.55, 1.25), (.28, .9))):  # three pairs of ragged fins, beating slowly
            beat = math.sin(t * 1.5 - k * .9) * .55
            w_, z_ = prof(uf), z0 + uf * ln
            for sx in (-1, 1):
                tip = [(0.0, 0.0), (1.1, 1.0), (2.2, 1.15), (3.1, .5), (2.5, .15), (2.75, -.45), (2.0, -.4), (2.05, -1.0), (1.2, -.75), (.9, -1.2), (0.0, -1.5)]
                pts = [(sx * (w_ * .86 + a_ * sz), y + .25 + beat * a_ * .3, z_ + b_ * sz) for a_, b_ in tip]
                P.quad(d, c, pts, (20, 32, 40), w=2)
                for a_, b_ in tip[2:9:2]:
                    P.seg(d, c, (sx * w_ * .86, y + .25, z_ - .5), (sx * (w_ * .86 + a_ * sz * .94), y + .25 + beat * a_ * .29, z_ + b_ * sz), w=2.4, fill=(48, 70, 78))
        hang = []
        for i in range(int(b.get("hang", 0))):
            u = .10 + .84 * (i + .5) / max(1, b["hang"])
            x = (-1) ** i * (.45 + 1.5 * ca._hash(i, 1)) * (1 if i % 3 else .5)
            z = z0 + u * ln
            yy = 2.95 + .5 * ca._hash(i, 2)
            hang.append((x, yy, z, i))
        for x, yy, z, i in sorted(hang, key=lambda q: -P.depth(q[0], q[1], q[2])):
            dep = P.depth(x, yy + .9, z)
            if dep < .6:
                continue
            (X0, Y0), _ = P.place(x, z, Y=yy)  # his hose, straight up from the crown of the helmet into the belly
            k0 = P.F / dep
            hp = [(X0 + .07 * k0 * math.sin(t * .8 + i + q * 2.6) * math.sin(math.pi * q * .5), Y0 - (1.93 + 1.75 * q) * k0) for q in [j / 14 for j in range(15)]]
            far = min(.8, math.dist(P.pos, (x, yy, z)) / 22)
            for wd, c0 in ((.105, (8, 10, 14)), (.072, (176, 66, 44))):
                for j, (p0, p1) in enumerate(zip(hp, hp[1:])):
                    line(d, c, [p0, p1], w=max(1.2, wd * k0), fill=mix(mix(c0, (14, 22, 30), far), (14, 22, 30), max(0.0, (j - 6) / 8)))
            if k0 * .07 > 5:
                for j in range(26):
                    u = j / 26 * 8
                    p0, p1 = hp[int(u)], hp[int(u) + 1]
                    xx, yy_ = lerp(p0[0], p1[0], u % 1), lerp(p0[1], p1[1], u % 1)
                    line(d, c, [(xx - .032 * k0, yy_), (xx + .032 * k0, yy_)], w=max(1.2, .012 * k0), fill=mix((112, 38, 28), (14, 22, 30), max(far, u / 9)), round_caps=False)
            (X, Y), k = P.place(x, z, Y=yy)
            k = P.F / (dep * 200)
            lay = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
            ca.diver(ImageDraw.Draw(lay), c, X, Y, t, k, wave=b.get("wave", 1.0), ph=0.0, toes=1, lamp=0, swim=.25, tag="" if i % 4 else "SAM" if i == 0 else "", roll=0)
            bb = lay.getbbox()
            if bb:
                part = lay.crop(bb)
                r, g, b_, al = part.split()
                q = math.exp(-math.dist(P.pos, (x, yy, z)) / 8)
                fc = mix(DEEP, SEA, .35)
                r, g, b_ = [ch.point(lambda v, a=a, f=f: int(v * a * (.25 + .6 * q) + f * (1 - q))) for ch, a, f in zip((r, g, b_), (.8, .98, 1.05), fc)]
                d._image.paste(Image.merge("RGB", (r, g, b_)), bb[:2], al)
    _snow(P, d, c, t, sun, .7, 40) if kw.get("snow", 1) else None
    # ---- glass, ribs, floor
    zs = [z for z in [i * 1.6 for i in range(-1, 16)] if z <= end]
    if not fwd:
        zs = zs[::-1]
    else:
        zs = zs[::-1]
    jaws = kw.get("jaws") or {}

    def floor_():
        z = end
        k = .4
        while z > -1.6:
            for i in range(6):
                x0, x1 = -TR + i * .5, -TR + (i + 1) * .5
                q = [(x0, 0, z - k), (x1, 0, z - k), (x1, 0, z), (x0, 0, z)]
                if not all(P.depth(*p) < .1 for p in q):
                    P.quad(d, c, q, tone((60, 70, 84) if i in (0, 5) else (74, 84, 100) if int(z / k) % 2 else (70, 80, 95), (x0 + x1) / 2, 0, z - k / 2, k=1.25), w=0)
            z -= k
        for sx in (-1, 1):  # little floor lights
            for i in range(20):
                z = i * .8
                if z < end and P.depth(sx * 1.36, 0, z) > .4:
                    q = P.p(sx * 1.36, .01, z)
                    r = P.F * .035 / P.depth(sx * 1.36, 0, z)
                    g = gz(z)
                    circ(d, c, *q, r, fill=mix((24, 40, 50), (170, 236, 250), g), w=0)
                    if g > .2:
                        glow(d, c, circle=(*q, r * 2.2), col=(120, 220, 250), alpha=.35 * g, blur=r)
    # panes: a faint sheen
    for a, b2 in zip(sorted(zs), sorted(zs)[1:]):
        for i in (4, 11):
            A, B = _arch(a), _arch(b2)
            q = [A[i], A[i + 1], B[i + 1], B[i]]
            if all(P.depth(*p) > .2 for p in q):
                glow(d, c, [P.p(*p) for p in q], col=(170, 226, 240), alpha=.07)
    if jaws.get("k", 0) > 0 and fwd:
        _tunnel_jaws(P, d, c, t, jaws, kw)
    floor_()
    for z in zs:
        if P.depth(0, 1, z) < .25 and P.depth(0, 2.5, z) < .25:
            continue
        pts = _arch(z)
        for a, b2 in zip(pts, pts[1:]):
            m = tuple((a[i] + b2[i]) / 2 for i in range(3))
            dep = max(.2, P.depth(*m))
            P.seg(d, c, a, b2, w=min(60, P.F * .085 / dep) + 3, fill=OUT)
        for a, b2 in zip(pts, pts[1:]):
            m = tuple((a[i] + b2[i]) / 2 for i in range(3))
            dep = max(.2, P.depth(*m))
            P.seg(d, c, a, b2, w=min(60, P.F * .085 / dep), fill=tone((128, 146, 156), *m, k=1.5))
    rx = kw.get("realexit")
    if rx:
        z = rx
        wl = [(-TR, 0, z)] + _arch(z)[1:-1] + [(TR, 0, z)]
        P.quad(d, c, wl, (44, 60, 72), w=2)
        P.quad(d, c, [(-.62, 0, z + .02), (.62, 0, z + .02), (.62, 1.86, z + .02), (-.62, 1.86, z + .02)], (30, 36, 44), w=2)
        P.quad(d, c, [(-.54, 0, z + .04), (.54, 0, z + .04), (.54, 1.78, z + .04), (-.54, 1.78, z + .04)], (206, 220, 222), w=2)
        P.seg(d, c, (-.4, .95, z + .06), (.4, .95, z + .06), w=max(3, P.F * .05 / max(.5, P.depth(0, 1, z))), fill=(196, 60, 48))
        exit_sign(P, d, c, t, dict(x=0, y=2.12, z=z + .06, k=1, size=1.5))
    s = kw.get("sign") or {}
    its = [(P.depth(q[0], q[1] + .9, q[2]), lambda q=q: (_shadow(P, d, c, *q[:3]), q[3]())) for q in _cast]
    if s.get("k", 0) > 0:
        its.append((P.depth(s["x"], s["y"], s["z"]), lambda: exit_sign(P, d, c, t, s)))
    s2 = kw.get("sign2")
    if s2:
        its.append((P.depth(s2["x"], s2["y"], s2["z"]), lambda: exit_sign(P, d, c, t, s2)))
    for _, fn in sorted(its, key=lambda v: -v[0]):
        fn()
    if jaws.get("k", 0) > 0 and not fwd:
        _tunnel_jaws(P, d, c, t, jaws, kw)
        if s.get("front"):
            exit_sign(P, d, c, t, s)


def exit_sign(P, d, c, t, s):
    """A green EXIT sign hanging from an air hose that goes up and back into the dark."""
    x, y, z = s["x"] + s.get("sway", 0.0) * math.sin(t * 1.7) * .16, s["y"], s["z"]
    dep = P.depth(x, y, z)
    if dep < .3:
        return
    r = P.F / dep * s.get("size", 1.0)
    k = s["k"]
    X, Y = P.p(x, y, z)
    hk = s.get("hose", 0.0)
    if hk > 0:
        top = (s["x"], y + s.get("up", 1.5), z + s.get("back", 1.4))
        pts = [(lerp(x, top[0], u), lerp(y + .13, top[1], u ** .8), lerp(z, top[2], u ** 1.6)) for u in [i / 14 for i in range(15)]]
        draw_hose(P, d, c, pts, lambda col, m: mix((4, 8, 10), tuple(int(a * q) for a, q in zip(col, (.8, 1.0, .7))), hk * max(.1, 1 - math.dist(m, (x, y, z)) / 1.9)))
    an = math.sin(t * 1.7 + .5) * 5 * s.get("sway", 0.0)
    from .draw import rotated

    def go(dd):
        rrect(dd, c, X - .27 * r, Y - .13 * r, X + .27 * r, Y + .13 * r, .03 * r, fill=mix((10, 40, 24), (30, 190, 96), k), w=3)
        rrect(dd, c, X - .245 * r, Y - .105 * r, X + .245 * r, Y + .105 * r, .02 * r, fill=mix((8, 30, 18), (22, 150, 76), k), w=0)
        props.fit_text(dd, c, "EXIT", X - .22 * r, Y - .1 * r, X + .22 * r, Y + .1 * r, color=mix((40, 70, 50), (236, 255, 240), k), max_px=.19 * r)
    glow(d, c, circle=(X, Y, .62 * r), col=(50, 230, 120), alpha=.16 * k, blur=.26 * r)
    if abs(an) > .05:
        rotated(d, c, X, Y - .13 * r, an, go)
    else:
        go(d)


def _tunnel_jaws(P, d, c, t, j, kw):
    z, y = j["z"], j.get("y", 1.2)
    (X, Y), r = P.p(0, y, z), P.F / max(.3, P.depth(0, y, z))
    s = kw.get("sign") or {}
    lx, ly = P.p(s["x"], s["y"], s["z"]) if s.get("k", 0) > 0 and P.depth(s["x"], s["y"], s["z"]) > .2 else (X, Y)
    k = min(1.0, j["k"])
    keep = d._image.copy() if k < .999 else None
    ca.maw(d, c, X, Y, j.get("w", 1.72) * r, j.get("h", 1.6) * r, j.get("open", 1.0), lx=lx, ly=ly, lr=j.get("lr", 1.5) * r, lcol=(.62, 1.05, .7), k=max(.35, j["k"]), t=t, teeth=j.get("teeth", 9), amb=j.get("amb", .05),
           skin=j.get("skin", 2.6), tooth=j.get("tooth", 1.0), hole=bool(j.get("hole")))
    if keep is not None:
        d._image.paste(Image.blend(keep, d._image, k), (0, 0))


# ------------------------------------------------------------------ flat close-ups
def board_pov(d, c, t=0.0, flip=0.0, a="OPEN THE DOOR", b="", water=1.0, **kw):
    """Looking down at the writing board in Nico's hands, over the wet floor; flip 0..1 turns it over."""
    rect(d, c, -300, -300, W + 300, H + 300, fill=(44, 58, 72), w=0)
    for i in range(-1, 6):
        for j in range(-1, 9):
            x, y = i * 170 - 60, j * 170 - 40
            rect(d, c, x, y, x + 166, y + 166, fill=(48, 64, 80) if (i + j) % 2 else (43, 58, 73), w=0)
    for x, y, rx, ry in ((150, 1010, 330, 190), (600, 320, 260, 150)):
        pts = [(x + math.cos(q) * rx * (1 + .08 * math.sin(3 * q + x)), y + math.sin(q) * ry * (1 + .1 * math.sin(2 * q))) for q in [k * math.pi / 20 for k in range(40)]]
        poly(d, c, pts, (20, 38, 52), w=2, outline=(64, 104, 122))
        glow(d, c, [(x - rx * .5, y - ry * .3), (x + rx * .1, y - ry * .45), (x + rx * .2, y - ry * .3), (x - rx * .4, y - ry * .12)], col=(160, 220, 236), alpha=.25, blur=9)
    cs = math.cos(math.pi * flip)
    sq = max(.035, abs(cs))
    cx, cy = 360 + math.sin(t * 1.1) * 4, 660 + math.sin(t * .9) * 5
    hw, hh = 268 * sq, 196
    glow(d, c, [(cx - hw - 8, cy - hh + 34), (cx + hw + 26, cy - hh + 34), (cx + hw + 26, cy + hh + 40), (cx - hw - 8, cy + hh + 40)], col=(0, 4, 10), alpha=.5, blur=18)
    for sx in (-1, 1):  # his hands: sleeve, palm behind the board, drawn before the board
        ex = cx + sx * (hw + 8)
        shx, shy = 360 + sx * 330, 1420
        line(d, c, [(shx, shy), (ex + sx * 26, cy + 118)], w=146, fill=OUT)
        line(d, c, [(shx, shy), (ex + sx * 26, cy + 118)], w=136, fill=(168, 76, 42))
        ux, uy = ex + sx * 26 - shx, cy + 118 - shy
        n = math.hypot(ux, uy)
        ux, uy = ux / n, uy / n
        a0 = (ex + sx * 26 + ux * 30, cy + 118 + uy * 30)
        line(d, c, [(a0[0] - uy * 66, a0[1] + ux * 66), (a0[0] + uy * 66, a0[1] - ux * 66)], w=34, fill=OUT)
        line(d, c, [(a0[0] - uy * 64, a0[1] + ux * 64), (a0[0] + uy * 64, a0[1] - ux * 64)], w=24, fill=(126, 54, 32))
        hx, hy = ex + sx * 6, cy + 40
        ell(d, c, hx, hy, 58, 74, fill=(196, 214, 228), w=6)
    rrect(d, c, cx - hw, cy - hh, cx + hw, cy + hh, 26 * sq + 2, fill=(122, 92, 64), w=6)
    if sq > .12:
        rrect(d, c, cx - hw + 26 * sq, cy - hh + 26, cx + hw - 26 * sq, cy + hh - 26, 12 * sq, fill=(27, 35, 39), w=4)
        txt = a if cs > 0 else b
        lay = Image.new("RGBA", (c.ss and int(620 * c.ss * c.z), int(420 * c.ss * c.z)), (0, 0, 0, 0))
        c2 = Cam(c.z, 360, 640, 0, 0, c.ss)
        ld = ImageDraw.Draw(lay)
        ox, oy = c2.p(50, 430)
        k = c.ss * c.z
        c3 = Cam(1.0, 0, 0, 0, 0, k)
        c3.p = lambda x, y: (x * k, y * k)
        props.fit_text(ld, c3, txt, *((190, 70, 430, 350) if cs > 0 else (92, 76, 528, 344)), color=(238, 244, 238), max_px=84 if cs > 0 else 66)
        w_ = max(2, int(lay.size[0] * sq))
        lay = lay.resize((w_, lay.size[1]), Image.BILINEAR)
        X, Y = c.p(cx, cy)
        d._image.paste(lay, (int(X - w_ / 2), int(Y - lay.size[1] / 2)), lay)
    for sx in (-1, 1):  # thumbs on top of the board
        ex = cx + sx * (hw + 8)
        hx, hy = ex + sx * 16, cy + 40
        A, B = (hx + sx * 2, hy + 16), (hx - sx * 64, hy - 20)
        line(d, c, [A, B], w=47, fill=OUT)
        line(d, c, [(A[0] + sx * 12, A[1] + 6), B], w=35, fill=(196, 214, 228))
        arc_ = (B[0] - sx * 2, B[1] - 2)
        line(d, c, [(arc_[0] - 8, arc_[1] - 9), (arc_[0] + 8, arc_[1] - 6)], w=3, fill=(140, 160, 178))


def lastlight(d, c, t=0.0, k=1.0, s=1.0, x=360.0, y=640.0, maw=0.0, open_=1.0, mk=1.0, ms=1.0, **kw):
    """Nothing but the dark and the little light in front of YOU. maw 0..1 = how much of what is behind it can be seen."""
    rect(d, c, -900, -900, W + 900, H + 900, fill=(2, 4, 8), w=0)
    x += math.sin(t * 1.15) * 46 * s ** .3 * kw.get("sway", 1.0)
    y += math.sin(t * 1.9) * 16 * kw.get("sway", 1.0)
    if maw > 0:
        ca.maw(d, c, 360, 650, 350 * ms, 430 * ms, open_, lx=x, ly=y, lr=330 * ms, k=maw, t=t, teeth=9, amb=.03, skin=2.2, tooth=1.05)
    top = (360 + 40 * math.sin(t * .7), -80)
    pts = [(lerp(top[0], x, u) + 60 * math.sin(math.pi * u) * math.sin(t * .9), lerp(top[1], y, u ** 1.2)) for u in [i / 20 for i in range(21)]]
    for a, b in zip(pts, pts[1:]):
        q = max(0.0, min(1.0, (b[1] - (y - 420 * s)) / (420 * s)))
        line(d, c, [a, b], w=9 * s, fill=mix((2, 4, 8), (134, 92, 64), q * k * .8))
    for r, a in ((260, .16), (120, .32), (60, .6)):
        glow(d, c, circle=(x, y, r * s), col=(255, 200, 104), alpha=a * k, blur=r * s * .45)
    circ(d, c, x, y, 25 * s, fill=mix((2, 4, 8), (255, 214, 124), k), w=0)
    circ(d, c, x, y, 16 * s, fill=mix((2, 4, 8), (255, 250, 226), k), w=0)


SETS = {"aqua": (aqua, None), "tunnel": (tunnel, None), "boardpov": (board_pov, None), "lastlight": (lastlight, None)}
WORLD = {"aqua": acam, "tunnel": acam}
LIGHTS = {"aqua": actor_light, "tunnel": tunnel_actor}
