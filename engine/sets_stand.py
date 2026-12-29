"""'Keep It Dancing' (ep031): Mr. Dale's fireworks stand by an empty Texas highway, the night before New Year's Eve.
One 3D world (metres, y up, ground y = 0).

  The highway runs along x: lanes z -15.5..-8.5 (yellow centre line z = -12), gravel shoulder to z = -7.
  The dirt lot x -11..11, z -7..7; dry grass field all round it (and across the highway); barbed-wire fences z = 8 / -18.
  The stand: a plywood box x -3..3, z 0..3, roof 2.5. Front wall (z = 0, facing the road) has the counter window
  CW (x -2.4..2.4, y .95..1.95) with its plywood flap propped open over it, the FIREWORKS sign on the roof edge and the
  BUY 1 GET 2 FREE banner under the counter. Back wall z = 3 has the back door BD (x 1.1..1.9). Inside: shelves of
  boxes on the back and right walls, Nico's cot on the left wall (x -2.95..-2.25, z .4..2.4, canvas .42 m), the little
  space heater, a bare bulb.
  The generator GEN stands outside behind the right back corner (x 3.9..4.6, z 3.3..3.8); an orange cord runs from it to
  the fan FAN by the road (x 5.6, z -5.0): a blower box with a round collar, the tube man's bottom end sits on it at y .85.
  Light poles at (-8, -6.4) and (8, -6.4) with strings of bulbs to the stand's front corners and along its roof edge.

Set `stand`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lights 0..1   the generator's power (bulb strings, inside bulb, heater);   heater 0..1 (its own glow, default = lights)
  flick         {"t0", "d"}: the power stutters and dies between lt t0 and t0 + d (sets lights to 0 after)
  fw            list of fireworks over the town: {"t" (shot seconds of the burst), "col" [r, g, b], "x", "y", "z", "s" size,
                "k" brightness}. Each one lights the whole place in its colour for about a second.
  tmen          list of tube men (see chars_stand); `fan` 0..1 = the blower runs (its hum ring / flutter)
  phone         [x, y, z, k] = the light of Nico's phone;  door 0..1 = the back door;  flap 0..1 open
  spill 0..1    the dark wet patch of spilled gas by the generator;  can = [x, z] gas can on the ground (or None)
  cord_pull     0..1 the generator's pull cord drawn out;   gen_run 0..1 (it shakes, smokes)
  truck         {"x", "z", "lights"}: a semi going along the highway (cab front at x; it drives towards +x)
  pickup        {"x", "z", "yaw"}: Mr. Dale's old pickup;  day 0..1 = morning light;  stars 0..1
  roof_dust     0..1 (dust falling from the ceiling boards inside)
Top layer: pov = {"x", "y", "pull", "shake"} (first-person hand on the pull cord), black 0..1.
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props, chars_stand as cs

SX0, SX1, SZ0, SZ1, SH = -3.0, 3.0, 0.0, 3.0, 2.5
CW = (-2.4, 2.4, 0.95, 1.95)
BD = (1.1, 1.9, 0.0, 2.0)
GEN = (3.9, 4.6, 3.3, 3.8, 0.55)
FAN = (5.6, -5.0)
POLES = ((-8.0, -6.4), (8.0, -6.4))
ROAD = (-15.5, -8.5)
PLY = (214, 196, 160)
WHITE = (226, 222, 210)
REDP = (196, 44, 40)
DIRT = (150, 128, 98)
GRASS = (168, 150, 104)
ASPH = (52, 52, 56)
COT = (70, 96, 70)
BOXC = ((210, 50, 44), (60, 100, 200), (240, 190, 50), (60, 160, 90), (150, 70, 170), (240, 120, 40), (40, 40, 50))


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def scam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", -10.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 1.5)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def _lt():
    from .scene import CUR
    return CUR.get("lt", 0.0)


def power(kw):
    k = kw.get("lights", 1.0)
    fl = kw.get("flick")
    if fl:
        lt = _lt()
        t0, dd = fl.get("t0", 0.0), fl.get("d", 1.0)
        if lt >= t0 + dd:
            return 0.0
        if lt >= t0:
            u = (lt - t0) / dd
            on = (math.sin(lt * 31) > -.2 + .9 * u) * (math.sin(lt * 13 + 1) > -.5 + u)
            return k * (1 - u * .5) * (.25 + .75 * on)
        return k
    return k


def bursts(kw):
    """(x, y, z, col, intensity, age, spec) for every firework of this shot that has gone off."""
    lt = _lt()
    out = []
    for f in kw.get("fw") or []:
        age = lt - f.get("t", 0.0)
        if age < -1.2 or age > 4.0:
            continue
        if age < 0:
            k = 0.0
        else:
            k = min(1.0, age / .07) * math.exp(-max(0.0, age - .07) * 1.9) * f.get("k", 1.0)
            k *= 1 + .12 * math.sin(age * 40) * math.exp(-age * 1.5)  # crackle
        out.append((f.get("x", -35.0), f.get("y", 24.0), f.get("z", -115.0), tuple(f.get("col", (255, 60, 50))), k, age, f))
    return out


def in_stand(x, y, z):
    return SX0 - .02 <= x <= SX1 + .02 and SZ0 - .02 <= z <= SZ1 + .02 and y <= SH + .2


def out_light(kw):
    day = kw.get("day", 0.0)
    pw = power(kw)
    amb = tuple(lerp(a, b, day) for a, b in zip((.2, .21, .31), (.95, .92, .9)))
    L = []
    if pw > 0:
        for (px, pz) in POLES:
            L.append((px, 3.3, pz, .55 * pw, (1.1, .9, .62), 3.6))
        L.append((0.0, 2.4, -.6, .7 * pw, (1.1, .9, .62), 3.6))
        L.append((-5.5, 2.9, -3.4, .3 * pw, (1.1, .9, .62), 3.0))
        L.append((5.5, 2.9, -3.4, .3 * pw, (1.1, .9, .62), 3.0))
        L.append((0.0, 1.5, 1.5, .35 * pw, (1.1, .9, .65), 2.2))  # the inside bulb spilling out of the window
    for (x, y, z, col, k, age, f) in bursts(kw):
        if k > 0:
            L.append((x, y, z, .62 * k, tuple(min(1.3, (q * .7 + 255 * .3) / 200) for q in col), 190.0))
    ph = kw.get("phone")
    if ph and ph[3] > 0:  # (a phone lying on the ground lights the ground with a soft pool drawn separately)
        L.append((ph[0], ph[1] + (.5 if ph[1] < .3 else 0), ph[2], ph[3] * (.45 if ph[1] < .3 else .8), (.9, 1.0, 1.15), 1.0))
    tr = kw.get("truck")
    if tr and tr.get("lights", 1.0) > 0:
        L.append((tr["x"] + 12.0, 1.0, tr.get("z", -10.5), 1.6 * tr.get("lights", 1.0), (1.15, 1.1, .95), 16.0))
    return Lamps(amb, L)


def in_light(kw, wash=True):
    pw = power(kw)
    day = kw.get("day", 0.0)
    a = .07 + .05 * day
    L = [(0.0, 2.25, 1.5, .85 * pw, (1.12, .92, .66), 2.4)]
    hk = kw.get("heater", pw)
    if hk > 0:
        L.append((-1.9, .35, 2.4, .5 * hk, (1.3, .6, .3), 1.0))
    for (x, y, z, col, k, age, f) in bursts(kw):
        if k > 0 and wash:  # only through the counter window: a coloured wash from the front
            L.append((0.0, 1.4, 1.0, .5 * k, tuple(min(1.3, (q * .7 + 255 * .3) / 200) for q in col), 1.6))
    ph = kw.get("phone")
    if ph and ph[3] > 0:
        L.append((ph[0], ph[1], ph[2], ph[3], (.9, 1.0, 1.15), .9))
    return Lamps((a, a, a * 1.3), L)


def actor_light(kw):
    Lo, Li = out_light(kw), in_light(kw)

    def f(x, y, z):
        return (Li if in_stand(x, y - 1.0, z) else Lo).mul(x, y, z)
    return f


# ------------------------------------------------------------------ outside
def _sky(P, d, c, kw, t):
    day = kw.get("day", 0.0)
    top = mix((10, 12, 26), (120, 160, 210), day)
    rect(d, c, -900, -1500, W + 900, H + 1500, fill=top, w=0)
    if abs(P.f[1]) > .985:
        return
    # a band of haze over the horizon (the town glow at night, the dawn in the morning)
    for i, (hh, a) in enumerate(((0.0, .55), (3.0, .35), (8.0, .2))):
        pts = []
        for k in range(13):
            ang = k / 12 * 2 * math.pi
            pts.append((P.pos[0] + math.sin(ang) * 300, hh, P.pos[2] + math.cos(ang) * 300))
        pass
    hz = [(P.pos[0] + 400 * math.sin(a), 0.0, P.pos[2] + 400 * math.cos(a)) for a in [i * math.pi / 18 for i in range(37)]]
    vis = [q for q in hz if P.depth(*q) > 1]
    if len(vis) >= 2:
        ys = [P.p(*q)[1] for q in vis]
        hy = sum(ys) / len(ys)
        col = mix((60, 40, 46), (250, 200, 150), day)
        glow(d, c, [(-900, hy - 260), (W + 900, hy - 260), (W + 900, hy + 40), (-900, hy + 40)], col=col, alpha=.35, blur=120)
    if kw.get("stars", 1.0) > 0 and day < .5:
        for i in range(140):
            a = _h(i, 1) * 2 * math.pi
            el = .08 + _h(i, 2) * 1.2
            q = (P.pos[0] + math.cos(a) * 400 * math.cos(el), P.pos[1] + 400 * math.sin(el), P.pos[2] + math.sin(a) * 400 * math.cos(el))
            if P.depth(*q) > 1:
                sx, sy = P.p(*q)
                circ(d, c, sx, sy, .7 + _h(i, 4) * .9, fill=(180, 186, 210), w=0)
    # the town far away: a low line of lights
    for i in range(60):
        q = (-120 + i * 3.2 + _h(i, 5) * 2, .3 + _h(i, 6) * 1.5, -190 - _h(i, 7) * 30)
        if P.depth(*q) > 2:
            sx, sy = P.p(*q)
            circ(d, c, sx, sy, .9 + _h(i, 8), fill=mix((255, 200, 130), (200, 200, 190), day), w=0)


def _fireworks(P, d, c, kw, t):
    for (x, y, z, col, k, age, f) in bursts(kw):
        dep = P.depth(x, y, z)
        if dep < 5:
            continue
        sz = f.get("s", 1.0)
        if age < 0:  # the trail going up
            u = (age + 1.2) / 1.2
            a, b = (x, y * (u - .08), z), (x, y * u, z)
            if P.depth(*a) > 5:
                pa, pb = P.p(*a), P.p(*b)
                line(d, c, [pa, pb], w=1.4, fill=(255, 220, 160))
            continue
        R = 9.0 * sz * (1 - math.exp(-age * 3.2))
        fade = math.exp(-age * 1.15)
        if fade < .03:
            continue
        cx, cy = P.p(x, y, z)
        rr = P.F * R / dep
        glow(d, c, circle=(cx, cy, rr * 1.6 + 6), col=col, alpha=.25 * fade, blur=rr * .6 + 4)
        n = 46
        for i in range(n):
            th = _h(i, 11 + int(f.get("seed", 0))) * 2 * math.pi
            ph = math.acos(2 * _h(i, 12 + int(f.get("seed", 0))) - 1)
            dx, dy, dz = math.sin(ph) * math.cos(th), math.cos(ph), math.sin(ph) * math.sin(th)
            drop = 1.2 * age * age
            p1 = (x + dx * R, y + dy * R - drop, z + dz * R)
            p0 = (x + dx * R * .72, y + dy * R * .72 - drop * .8, z + dz * R * .72)
            if P.depth(*p1) < 5:
                continue
            a, b = P.p(*p0), P.p(*p1)
            cc = mix(col, (255, 250, 230), .35 * fade)
            line(d, c, [a, b], w=max(1.0, 2.2 * fade), fill=mix((10, 12, 26), cc, min(1.0, fade * 1.4)))
        if age < .12:
            circ(d, c, cx, cy, rr * .12 + 2 + 6 * (1 - age / .12), fill=(255, 250, 230), w=0)


def _ground(P, d, c, L, kw):
    def pat(u, v):
        if ROAD[0] <= v <= ROAD[1]:
            return ASPH
        if ROAD[1] < v <= -7.0 or ROAD[0] - 1.2 <= v < ROAD[0]:
            return (118, 112, 104)
        if -11 <= u <= 11 and -7 < v <= 7:
            return shade(DIRT, .965 + .035 * math.sin(u * 2.1 + v * 1.3) * math.sin(v * 1.7 - u * .6))
        return shade(GRASS, .95 + .05 * math.sin(u * .9 + v * .4) * math.sin(v * .7 - u * .3))
    cx, cz = P.pos[0], P.pos[2]
    # near ground in finer cells, the far field coarse
    _grid(P, d, c, L, GRASS, "y", 0, -60, 60, -60, -20, 12, 4, pat=pat)
    _grid(P, d, c, L, GRASS, "y", 0, -60, 60, 20, 70, 12, 5, pat=pat)
    _grid(P, d, c, L, GRASS, "y", 0, -60, -16, -20, 20, 4, 8, pat=pat)
    _grid(P, d, c, L, GRASS, "y", 0, 16, 60, -20, 20, 4, 8, pat=pat)
    _grid(P, d, c, L, GRASS, "y", 0, -16, 16, -20, 20, 32, 40, pat=pat)
    # lane markings
    for i in range(-12, 13):
        x0 = i * 4.0
        for zz, col, wd in ((-12.06, (220, 180, 50), .1), (-11.94, (220, 180, 50), .1)):
            q = [(x0, .006, zz - wd / 2), (x0 + 4.0, .006, zz - wd / 2), (x0 + 4.0, .006, zz + wd / 2), (x0, .006, zz + wd / 2)]
            if all(P.depth(*z) > .2 for z in q):
                P.quad(d, c, q, L.tone(col, x0 + 2, 0, zz), w=0)
        for zz in (-8.75, -15.25):
            q = [(x0, .006, zz - .06), (x0 + 4.0, .006, zz - .06), (x0 + 4.0, .006, zz + .06), (x0, .006, zz + .06)]
            if all(P.depth(*z) > .2 for z in q):
                P.quad(d, c, q, L.tone((220, 220, 214), x0 + 2, 0, zz), w=0)


def _grass_tufts(P, d, c, L, kw, t):
    """Dry grass stalks in the field near the camera (gives the dark field texture in a flash)."""
    cx, cz = P.pos[0], P.pos[2]
    for i in range(900):
        x = cx - 22 + _h(i, 21) * 44
        z = cz - 22 + _h(i, 22) * 44
        x = math.floor(x / 1.7) * 1.7 + _h(int(x / 1.7) * 7 + int(z / 1.7), 3) * 1.7
        z = math.floor(z / 1.7) * 1.7 + _h(int(x / 1.7) + int(z / 1.7) * 13, 4) * 1.7
        if -11.3 < x < 11.3 and -7.3 < z < 7.3:
            continue
        if ROAD[0] - 1.3 < z < -7.0:
            continue
        dep = P.depth(x, .3, z)
        if dep < .6 or dep > 26:
            continue
        hgt = .35 + _h(i, 23) * .45
        a = P.p(x, 0, z)
        lean = .12 * math.sin(t * 1.3 + i) * kw.get("wind", 1.0)
        b = P.p(x + lean, hgt, z + .05)
        line(d, c, [a, b], w=max(1.0, P.F * .012 / dep), fill=L.tone((196, 178, 128), x, .3, z))


def _fence(P, d, c, L, z, x0=-60, x1=60):
    for i in range(int((x1 - x0) / 3) + 1):
        x = x0 + i * 3
        a, b = (x, 0, z), (x, 1.2, z)
        if P.depth(*a) > .3 and P.depth(*b) > .3:
            P.seg(d, c, a, b, w=max(1.0, P.F * .08 / P.depth(*b)), fill=L.tone((90, 74, 58), x, .6, z))
    for y in (.5, .8, 1.1):
        pts = [(x0 + k * 3, y - .04 * math.sin(k * 1.7), z) for k in range(int((x1 - x0) / 3) + 1)]
        seg = []
        for q in pts:
            if P.depth(*q) > .3:
                seg.append(P.p(*q))
            else:
                if len(seg) > 1:
                    line(d, c, seg, w=1.0, fill=L.tone((120, 120, 120), 0, y, z))
                seg = []
        if len(seg) > 1:
            line(d, c, seg, w=1.0, fill=L.tone((120, 120, 120), 0, y, z))


def _phone_poles(P, d, c, L):
    for i in range(-3, 4):
        x = i * 40.0 - 12
        z = -19.0
        a, b = (x, 0, z), (x, 9.0, z)
        if P.depth(*b) > .5:
            P.seg(d, c, a, b, w=max(1.0, P.F * .25 / P.depth(*b)), fill=L.tone((70, 56, 46), x, 4, z))
            P.seg(d, c, (x - 1.2, 8.3, z), (x + 1.2, 8.3, z), w=max(1.0, P.F * .15 / P.depth(*b)), fill=L.tone((70, 56, 46), x, 8, z))
    for dx in (-1.0, 1.0):
        pts = []
        for i in range(-3, 4):
            x0 = i * 40.0 - 12
            for k in range(8):
                u = k / 8
                pts.append((x0 + u * 40 + dx, 8.3 - 1.2 * math.sin(math.pi * u), -19.0))
        seg = [P.p(*q) for q in pts if P.depth(*q) > .5]
        if len(seg) > 1:
            line(d, c, seg, w=1.0, fill=(20, 20, 26))


def _pole(P, d, c, L, x, z, kw):
    _box(P, d, c, L, x - .08, 0, z - .08, x + .08, 3.5, z + .08, (96, 80, 62), w=1.0)


def _catenary(a, b, sag, n=14):
    return [(lerp(a[0], b[0], i / n), lerp(a[1], b[1], i / n) - sag * math.sin(math.pi * i / n), lerp(a[2], b[2], i / n)) for i in range(n + 1)]


STRINGS = [((-3.0, 2.55, -.32), (-8.0, 3.4, -6.4), .5), ((3.0, 2.55, -.32), (8.0, 3.4, -6.4), .5), ((-3.0, 2.55, -.32), (3.0, 2.55, -.32), .12)]


def _bulbs(P, d, c, L, kw, which=None):
    pw = power(kw)
    for si, (a, b, sag) in enumerate(STRINGS):
        if which is not None and si not in which:
            continue
        pts = _catenary(a, b, sag)
        sp = [P.p(*q) for q in pts if P.depth(*q) > .2]
        if len(sp) > 1:
            line(d, c, sp, w=1.2, fill=(26, 26, 30))
        for i, q in enumerate(pts[1:-1]):
            if P.depth(*q) < .3:
                continue
            sx, sy = P.p(*q)
            rr = max(1.0, P.F * .045 / P.depth(*q))
            if pw > .02:
                glow(d, c, circle=(sx, sy, rr * 4), col=(255, 210, 140), alpha=.28 * pw, blur=rr * 1.5)
            ell(d, c, sx, sy + rr * .3, rr * .8, rr, fill=mix(L.tone((120, 110, 90), *q), (255, 236, 190), pw), w=max(1.0, rr * .2))


def _fan(P, d, c, L, kw, t):
    x, z = FAN
    _box(P, d, c, L, x - .3, 0, z - .3, x + .3, .5, z + .3, (60, 90, 140), w=1.2)
    # the collar: a short cylinder
    run = kw.get("fan", power(kw))
    ring_b = [(x + .2 * math.cos(a), .5, z + .2 * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]]
    ring_t = [(x + .2 * math.cos(a), .85, z + .2 * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]]
    if all(P.depth(*q) > .1 for q in ring_b + ring_t):
        sb, st = [P.p(*q) for q in ring_b], [P.p(*q) for q in ring_t]
        xs = [q[0] for q in sb + st]
        lft, rgt = min(range(20), key=lambda i: sb[i][0]), max(range(20), key=lambda i: sb[i][0])
        poly(d, c, [sb[lft], st[lft], st[rgt], sb[rgt]], L.tone((70, 70, 78), x, .7, z), w=1.2)
        poly(d, c, sb, L.tone((70, 70, 78), x, .5, z), w=1.0)
        top_col = (18, 18, 22)
        poly(d, c, st, L.tone((90, 90, 96), x, .85, z) if P.pos[1] < .85 else top_col, w=1.2)
    # the grille on the side
    for i in range(5):
        yy = .1 + i * .07
        P.seg(d, c, (x - .2, yy, z - .305), (x + .2, yy, z - .305), w=1.0, fill=OUT)


def _generator(P, d, c, L, kw, t):
    x0, x1, z0, z1, h = GEN
    run = kw.get("gen_run", power(kw))
    jx = math.sin(t * 60) * .006 * run
    _box(P, d, c, L, x0 + jx, .12, z0, x1 + jx, h, z1, (230, 190, 40), w=1.3)  # the yellow frame / tank
    _box(P, d, c, L, x0 + .1 + jx, .12, z0 + .06, x0 + .45 + jx, .42, z1 - .06, (50, 50, 56), w=1.2)  # engine block
    _box(P, d, c, L, x0 + .1 + jx, h, z0 + .15, x0 + .3 + jx, h + .05, z0 + .3, (40, 40, 44), w=1.0)  # fuel cap
    for (wx, wz) in ((x0 + .1, z0), (x1 - .1, z0), (x0 + .1, z1), (x1 - .1, z1)):
        q = (wx, .1, wz)
        if P.depth(*q) > .1:
            sx, sy = P.p(*q)
            circ(d, c, sx, sy, max(1.0, P.F * .09 / P.depth(*q)), fill=L.tone((30, 30, 34), *q), w=1.0)
    # the recoil starter and its cord (on the side towards -x: Nico squats there)
    hx, hy, hz = cord_handle(kw)
    st = (x0 - .005, .3, (z0 + z1) / 2)
    if P.depth(*st) > .1 and P.depth(hx, hy, hz) > .1:
        P.seg(d, c, st, (hx, hy, hz), w=max(1.0, P.F * .006 / P.depth(*st)), fill=(30, 30, 30))
        if not kw.get("pov"):
            P.seg(d, c, (hx, hy, hz - .07), (hx, hy, hz + .07), w=max(1.5, P.F * .03 / P.depth(hx, hy, hz)), fill=OUT)
    if run > .5:  # exhaust haze
        q = (x1, .5, z0 + .1)
        if P.depth(*q) > .3:
            sx, sy = P.p(*q)
            for i in range(3):
                k = (t * .8 + i / 3) % 1.0
                glow(d, c, circle=(sx + k * 30, sy - k * 60, 8 + k * 26), col=(120, 120, 130), alpha=.12 * (1 - k), blur=8)


def cord_handle(kw):
    x0, x1, z0, z1, h = GEN
    k = kw.get("cord_pull", 0.0)
    return (x0 - .03 - .55 * k, .32 + .25 * k, (z0 + z1) / 2 - .1 * k)


def _spill(P, d, c, L, kw):
    k = kw.get("spill", 0.0)
    if k <= 0:
        return
    x0, x1, z0, z1, h = GEN
    cx, cz = x0 - .15, (z0 + z1) / 2 + .1
    pts = [(cx + .5 * k * math.cos(a) * (1 + .3 * math.sin(a * 3)), .004, cz + .35 * k * math.sin(a) * (1 + .2 * math.cos(a * 2))) for a in [i * math.pi / 9 for i in range(18)]]
    if all(P.depth(*q) > .1 for q in pts):
        P.quad(d, c, pts, L.tone((70, 58, 46), cx, 0, cz), w=0)


def _drag(P, d, c, L, kw):
    """A smear in the dirt where something was dragged: drag = [[x, z], ...]."""
    pts = kw.get("drag")
    if not pts:
        return
    for (a, b) in zip(pts, pts[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        ln = math.hypot(dx, dz) or 1.0
        nx, nz = -dz / ln * .22, dx / ln * .22
        q = [(a[0] - nx, .005, a[1] - nz), (b[0] - nx, .005, b[1] - nz), (b[0] + nx, .005, b[1] + nz), (a[0] + nx, .005, a[1] + nz)]
        if all(P.depth(*z) > .1 for z in q):
            P.quad(d, c, q, L.tone(shade(DIRT, .72), (a[0] + b[0]) / 2, 0, (a[1] + b[1]) / 2), w=0)
        for k in (-.12, .08):
            u = [(a[0] + nx * k / .22 * 1.0, .006, a[1] + nz * k / .22), (b[0] + nx * k / .22, .006, b[1] + nz * k / .22)]
            if all(P.depth(*z) > .1 for z in u):
                P.seg(d, c, u[0], u[1], w=max(1.0, P.F * .01 / max(.5, P.depth(*u[0]))), fill=L.tone(shade(DIRT, .6), *u[0]))


def _phone_pool(P, d, c, kw):
    ph = kw.get("phone")
    if not ph or ph[3] <= 0 or ph[1] > .3:
        return
    x, y, z, k = ph
    pts = [(x + .9 * math.cos(a), .006, z + .9 * math.sin(a)) for a in [i * math.pi / 12 for i in range(24)]]
    if all(P.depth(*q) > .1 for q in pts):
        glow(d, c, [P.p(*q) for q in pts], col=(170, 190, 230), alpha=.22 * k, blur=P.F * .25 / max(.5, P.depth(x, 0, z)))
    q0 = [(x - .04, .008, z - .08), (x + .04, .008, z - .08), (x + .04, .008, z + .08), (x - .04, .008, z + .08)]
    if all(P.depth(*q) > .1 for q in q0):
        P.quad(d, c, q0, (30, 30, 36), w=1.0)
        sx, sy = P.p(x, .01, z)
        glow(d, c, circle=(sx, sy, P.F * .12 / max(.3, P.depth(x, 0, z))), col=(230, 240, 255), alpha=.5 * k, blur=P.F * .05 / max(.3, P.depth(x, 0, z)))


def _can(P, d, c, L, kw):
    cp = kw.get("can")
    if not cp:
        return
    x, z = cp
    _box(P, d, c, L, x - .14, 0, z - .1, x + .14, .36, z + .1, (196, 40, 36), w=1.2)
    _box(P, d, c, L, x - .06, .36, z - .03, x + .06, .42, z + .03, (40, 40, 44), w=1.0)


def _cord(P, d, c, L, kw):
    pts = [(GEN[1] - .1, .02, GEN[2]), (4.4, .02, 2.0), (4.2, .02, -.6), (4.9, .02, -3.2), (FAN[0] - .1, .02, FAN[1] + .3)]
    sp = [P.p(*q) for q in pts if P.depth(*q) > .2]
    if len(sp) > 1 and all(P.depth(*q) > .2 for q in pts):
        line(d, c, sp, w=max(1.0, P.F * .02 / max(1, P.depth(*pts[1]))), fill=L.tone((230, 120, 30), 4, 0, -2))


def _truck(P, d, c, L, kw, t):
    tr = kw.get("truck")
    if not tr:
        return
    x, z = tr["x"], tr.get("z", -10.4)
    lk = tr.get("lights", 1.0)
    # trailer (behind the cab: at smaller x), cab at the front
    _box(P, d, c, L, x - 16.5, 1.1, z - 1.25, x - 3.2, 4.0, z + 1.25, (120, 122, 128), w=1.4)
    _box(P, d, c, L, x - 3.0, .6, z - 1.2, x, 3.1, z + 1.2, (40, 70, 120), w=1.4)
    _box(P, d, c, L, x - .3, .5, z - 1.25, x + .05, 1.2, z + 1.25, (80, 80, 86), w=1.2)
    for wx in (x - 1.0, x - 4.5, x - 5.8, x - 14.0, x - 15.3):
        for wz in (z - 1.26, z + 1.26):
            q = (wx, .5, wz)
            if P.depth(*q) > .3:
                sx, sy = P.p(*q)
                circ(d, c, sx, sy, max(1.0, P.F * .5 / P.depth(*q)), fill=(24, 24, 28), w=1.0)
    for wz in (z - .9, z + .9):
        q = (x + .06, .9, wz)
        if P.depth(*q) > .3 and lk > 0:
            sx, sy = P.p(*q)
            rr = max(2.0, P.F * .18 / P.depth(*q))
            to = P.pos[0] - x
            k = lk * (1.0 if to > 0 else .35)
            glow(d, c, circle=(sx, sy, rr * 6), col=(255, 250, 220), alpha=.5 * k, blur=rr * 2.5)
            circ(d, c, sx, sy, rr, fill=(255, 252, 230), w=0)


def _pickup(P, d, c, L, kw):
    pk = kw.get("pickup")
    if not pk:
        return
    x, z = pk["x"], pk["z"]
    _box(P, d, c, L, x - 2.6, .45, z - .95, x + 2.6, 1.15, z + .95, (110, 130, 150), w=1.3)
    _box(P, d, c, L, x - .6, 1.15, z - .85, x + 1.2, 1.85, z + .85, (110, 130, 150), w=1.3)
    _q(P, d, c, None, [(x + 1.22, 1.2, z - .75), (x + 1.22, 1.2, z + .75), (x + 1.22, 1.78, z + .75), (x + 1.22, 1.78, z - .75)], (140, 170, 190), w=1.0)
    for wx in (x - 1.8, x + 1.8):
        for wz in (z - .96, z + .96):
            q = (wx, .38, wz)
            if P.depth(*q) > .3:
                sx, sy = P.p(*q)
                circ(d, c, sx, sy, max(1.0, P.F * .36 / P.depth(*q)), fill=(26, 26, 30), w=1.0)


# ------------------------------------------------------------------ the stand
_TXT = {}


def _text_img(text, bg, fg, w=900, h=170, px=130):
    key = (text, bg, fg, w, h)
    if key not in _TXT:
        im = Image.new("RGB", (w, h), bg)
        dd = ImageDraw.Draw(im)
        f = props.font(px, True)
        while dd.textlength(text, font=f) > w * .92 and px > 10:
            px *= .92
            f = props.font(px, True)
        tw = dd.textlength(text, font=f)
        dd.text(((w - tw) / 2, (h - px * 1.15) / 2), text, font=f, fill=fg, stroke_width=max(2, int(px * .05)), stroke_fill=(20, 20, 24))
        dd.rectangle([0, 0, w - 1, h - 1], outline=(20, 20, 24), width=8)
        _TXT[key] = im
    return _TXT[key]


def _paste_quad(d, c, P, pts, img, L, at):
    from .sets_cinema import _warp_paste
    if any(P.depth(*q) < .15 for q in pts):
        return
    m = L.mul(*at)
    im = img.point(lambda v: v)
    r, g, b = im.split()
    im = Image.merge("RGB", tuple(ch_.point(lambda v, k=k: int(v * min(1.0, k))) for ch_, k in zip((r, g, b), m)))
    _warp_paste(d._image, im, [c.p(*P.p(*q)) for q in pts])


def _flap_pts(kw):
    k = kw.get("flap", 1.0)
    a = math.radians(lerp(0, 112, k))  # 0 = hanging down over the window
    x0, x1, y0, y1 = CW
    hy, ln = y1 + .05, 1.1
    ey, ez = hy - ln * math.cos(a), -ln * math.sin(a)
    return [(x0 - .1, hy, -.02), (x1 + .1, hy, -.02), (x1 + .1, ey, ez - .02), (x0 - .1, ey, ez - .02)]


def _stand_outside(P, d, c, L, kw, t):
    x0, x1, y0, y1 = CW
    front = P.pos[2] < SZ0
    back = P.pos[2] > SZ1
    lft = P.pos[0] < SX0
    rgt = P.pos[0] > SX1

    def wp(u, v):
        if v > 2.15:
            return REDP
        return WHITE if int(u / .61) % 2 else shade(WHITE, .96)
    if lft:
        _grid(P, d, c, L, WHITE, "x", SX0, SZ0, SZ1, 0, SH, 5, 4, pat=lambda u, v: wp(u, v))
    if rgt:
        _grid(P, d, c, L, WHITE, "x", SX1, SZ0, SZ1, 0, SH, 5, 4, pat=lambda u, v: wp(u, v))
    if back:
        holes = [(BD[0], BD[1], BD[2], BD[3])]
        _grid(P, d, c, L, WHITE, "z", SZ1, SX0, SX1, 0, SH, 8, 4, holes=holes, pat=wp)
        _backdoor(P, d, c, L, kw, outside=True)
        _box(P, d, c, L, -2.6, 0, 3.02, -1.5, .7, 3.45, (170, 130, 90), w=1.2)   # empty firework cartons stacked
        _box(P, d, c, L, -2.45, .7, 3.05, -1.7, 1.05, 3.4, (160, 120, 84), w=1.2)
        _box(P, d, c, L, -1.2, 0, 3.05, -.6, .55, 3.5, (40, 40, 46), w=1.2)       # a trash bag (black box shape)
        if kw.get("door", 0.0) < .02:
            _paste_quad(d, c, P, [(1.25, 1.75, 3.012), (1.75, 1.75, 3.012), (1.75, 1.45, 3.012), (1.25, 1.45, 3.012)],
                        _text_img("NO SMOKING", (240, 240, 236), (200, 30, 30), 500, 300, 90), L, (1.5, 1.6, 3.2))
    if front:
        _grid(P, d, c, L, WHITE, "z", SZ0, SX0, SX1, 0, SH, 8, 4, holes=[(x0, x1, y0, y1)], pat=wp)
        # counter shelf sticking out under the window
        _box(P, d, c, L, x0 - .1, y0 - .06, -.35, x1 + .1, y0, .02, PLY, w=1.3)
        # BUY 1 GET 2 FREE banner
        _paste_quad(d, c, P, [(-2.3, .82, -.012), (2.3, .82, -.012), (2.3, .2, -.012), (-2.3, .2, -.012)],
                    _text_img("BUY 1 GET 2 FREE", (200, 40, 40), (255, 214, 60), 900, 120, 90), L, (0, .5, 0))
    # roof
    if P.pos[1] > SH:
        _box(P, d, c, L, SX0 - .15, SH, SZ0 - .45, SX1 + .15, SH + .08, SZ1 + .15, (150, 150, 156), w=1.3)
    else:
        _q(P, d, c, L, [(SX0 - .15, SH, SZ0 - .45), (SX1 + .15, SH, SZ0 - .45), (SX1 + .15, SH, SZ1 + .15), (SX0 - .15, SH, SZ1 + .15)], (110, 110, 116), w=1.2)
        _box(P, d, c, L, SX0 - .15, SH, SZ0 - .45, SX1 + .15, SH + .08, SZ0 - .37, (150, 150, 156), w=1.2)
    # the sign on the roof edge
    if P.pos[2] < .5:
        _box(P, d, c, L, -2.5, SH + .08, -.3, -2.42, SH + .95, -.22, (90, 70, 50), w=1.0)
        _box(P, d, c, L, 2.42, SH + .08, -.3, 2.5, SH + .95, -.22, (90, 70, 50), w=1.0)
        _paste_quad(d, c, P, [(-2.6, SH + 1.05, -.36), (2.6, SH + 1.05, -.36), (2.6, SH + .2, -.36), (-2.6, SH + .2, -.36)],
                    _text_img("FIREWORKS", (250, 210, 60), (200, 36, 36)), L, (0, SH + .6, -.5))
    else:
        _box(P, d, c, L, -2.6, SH + .2, -.38, 2.6, SH + 1.05, -.34, (120, 100, 70), w=1.2)
    # the flap over the window, two props
    fp = _flap_pts(kw)
    if front or P.pos[1] > SH:
        for sx in (x0 + .2, x1 - .2):
            a, b = (sx, y0, -.3), (sx, fp[2][1] + .02, fp[2][2] + .1)
            if P.depth(*a) > .1 and P.depth(*b) > .1:
                P.seg(d, c, a, b, w=max(1.0, P.F * .03 / max(.3, P.depth(*a))), fill=L.tone((120, 96, 70), sx, 1.5, -.5))
    _q(P, d, c, L, fp, PLY if P.pos[1] < fp[2][1] else shade(PLY, .8), w=1.2)


def _backdoor(P, d, c, L, kw, outside=True):
    k = kw.get("door", 0.0)
    x0, x1, y0, y1 = BD
    a = math.radians(105 * k)  # hinge at x1, swings outwards (+z)
    ln = x1 - x0
    ex, ez = x1 - ln * math.cos(a), SZ1 + ln * math.sin(a)
    pts = [(x1, 0, SZ1 + .01), (ex, 0, ez + .01), (ex, y1, ez + .01), (x1, y1, SZ1 + .01)]
    if k < .02:
        _q(P, d, c, L, [(x0, 0, SZ1 + .01), (x1, 0, SZ1 + .01), (x1, y1, SZ1 + .01), (x0, y1, SZ1 + .01)], shade(PLY, .9), w=1.3)
        return
    _q(P, d, c, L, pts, shade(PLY, .9), w=1.3)


def _interior(P, d, c, kw, t, cast, cam_in):
    """Inside the stand. cast = actors inside. Drawn whole when the camera is inside; from outside only what the window
    / back door shows (the front wall is drawn over it afterwards)."""
    L = in_light(kw)
    x0, x1, y0, y1 = CW

    def fl(u, v):
        return PLY if int(u / .4) % 2 else shade(PLY, .94)
    Lf = in_light(kw, wash=False)
    _grid(P, d, c, L, PLY, "y", 0.0, SX0, SX1, SZ0, SZ1, 8, 5, pat=fl)
    _grid(P, d, c, Lf, (170, 156, 128), "y", SH - .02, SX0, SX1, SZ0, SZ1, 6, 4)
    for i in range(1, 6):  # roof joists
        zz = SZ0 + i * .5
        _box(P, d, c, Lf, SX0, SH - .14, zz - .03, SX1, SH - .02, zz + .03, (150, 130, 96), w=1.0)
    _grid(P, d, c, L, PLY, "z", SZ1 - .001, SX0, SX1, 0, SH, 8, 4, holes=[BD] if kw.get("door", 0) > .02 else [], pat=fl)
    _grid(P, d, c, L, PLY, "x", SX0 + .001, SZ0, SZ1, 0, SH, 6, 4)
    _grid(P, d, c, L, PLY, "x", SX1 - .001, SZ0, SZ1, 0, SH, 6, 4)
    if kw.get("door", 0) > .02 and cam_in:
        _backdoor(P, d, c, L, kw, outside=False)
    items = []
    items.append((P.depth(0, 1.2, 2.8), lambda: _shelves_back(P, d, c, L, kw)))
    items.append((P.depth(2.8, 1.0, 1.5), lambda: _shelves_right(P, d, c, L, kw)))
    items.append((P.depth(-2.6, .4, 1.4), lambda: _cot(P, d, c, L, kw)))
    items.append((P.depth(-1.9, .2, 2.4), lambda: _heater(P, d, c, L, kw, t)))
    items.append((P.depth(0, 2.1, 1.5), lambda: _bulb_in(P, d, c, L, kw)))
    items.append((P.depth(.8, .97, .2), lambda: _counter_in(P, d, c, L, kw)))
    for q in cast:  # people inside are always in front of the cot / shelves they sit on or stand at
        items.append((P.depth(q[0], q[1] + .9, q[2]) - .6, q[3]))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if cam_in:  # the front wall from inside with the window hole (the flashes outside don't light its inner side)
        _grid(P, d, c, Lf, PLY, "z", SZ0 + .001, SX0, SX1, 0, SH, 8, 4, holes=[(x0, x1, y0, y1)], pat=fl)
        _box(P, d, c, Lf, x0 - .05, y0 - .05, .0, x1 + .05, y0, .45, PLY, w=1.3)  # the inside counter board
        dk = kw.get("roof_dust", 0.0)
        if dk > 0:
            for i in range(120):
                u = (_h(i, 31) + t * .25 * (.5 + _h(i, 32))) % 1.0
                q = (-1.5 + _h(i, 33) * 3.0, SH - .1 - u * 2.3, .4 + _h(i, 34) * 2.2)
                if P.depth(*q) > .1:
                    sx, sy = P.p(*q)
                    circ(d, c, sx, sy, max(1.5, P.F * .014 / P.depth(*q)), fill=L.tone((220, 205, 170), *q), w=0)
    return L


def _shelves_back(P, d, c, L, kw):
    for yy in (.05, .6, 1.15, 1.7):
        _box(P, d, c, L, SX0 + .05, yy, 2.55, SX1 - .05, yy + .04, 2.98, (160, 130, 90), w=1.0)
        n = 14
        for i in range(n):
            if SX0 + .1 + i * .42 > BD[0] - .1 and SX0 + .1 + i * .42 < BD[1] + .1 and kw.get("door", 0) > .02:
                continue
            bx = SX0 + .1 + i * .42
            hh = .22 + _h(i, int(yy * 10)) * .26
            col = BOXC[int(_h(i, int(yy * 10) + 3) * 7)]
            _box(P, d, c, L, bx, yy + .04, 2.6 + _h(i, 9) * .08, bx + .36, yy + .04 + hh, 2.96, col, w=1.0)
            q0 = (bx + .04, yy + .04 + hh * .55, 2.59)
            q1 = (bx + .32, yy + .04 + hh * .55, 2.59)
            if P.depth(*q0) > .1:
                P.seg(d, c, q0, q1, w=max(1.0, P.F * .02 / P.depth(*q0)), fill=L.tone((250, 240, 200), *q0))


def _shelves_right(P, d, c, L, kw):
    for i in range(5):  # big cake boxes stacked on the floor along the right wall
        zz = .5 + i * .42
        for j in range(2 + (i % 2)):
            col = BOXC[(i * 3 + j) % 7]
            _box(P, d, c, L, 2.45, j * .32, zz, 2.95, j * .32 + .3, zz + .38, col, w=1.0)
    # a bin of rockets on sticks
    _box(P, d, c, L, 2.4, 0, 2.2, 2.85, .5, 2.5, (120, 100, 70), w=1.0)
    for i in range(10):
        x = 2.45 + _h(i, 40) * .35
        z = 2.24 + _h(i, 41) * .22
        a, b = (x, .5, z), (x + .02, 1.25 + _h(i, 42) * .2, z)
        if P.depth(*a) > .1:
            P.seg(d, c, a, b, w=max(1.0, P.F * .008 / P.depth(*a)), fill=L.tone((200, 170, 110), *a))
            P.seg(d, c, b, (b[0], b[1] + .18, b[2]), w=max(1.5, P.F * .03 / P.depth(*b)), fill=L.tone(BOXC[i % 5], *b))


def _cot(P, d, c, L, kw):
    x0, x1, z0, z1 = -2.95, -2.25, .4, 2.4
    for (lx, lz) in ((x0 + .05, z0 + .05), (x1 - .05, z0 + .05), (x0 + .05, z1 - .05), (x1 - .05, z1 - .05)):
        P.seg(d, c, (lx, 0, lz), (lx, .4, lz), w=max(1.0, P.F * .02 / max(.3, P.depth(lx, .2, lz))), fill=L.tone((90, 90, 96), lx, .2, lz))
    _box(P, d, c, L, x0, .38, z0, x1, .43, z1, COT, w=1.2)
    _box(P, d, c, L, x0 + .03, .43, z0 + .5, x1 - .03, .52, z1 - .03, (60, 80, 140), w=1.0)  # sleeping bag
    _box(P, d, c, L, x0 + .08, .43, z0 + .05, x1 - .08, .56, z0 + .42, (226, 226, 220), w=1.0)  # pillow


def _heater(P, d, c, L, kw, t):
    hk = kw.get("heater", power(kw))
    _box(P, d, c, L, -2.1, 0, 2.3, -1.7, .45, 2.55, (200, 200, 196), w=1.2)
    q = [(-2.05, .08, 2.295), (-1.75, .08, 2.295), (-1.75, .38, 2.295), (-2.05, .38, 2.295)]
    if all(P.depth(*z) > .1 for z in q):
        P.quad(d, c, q, mix((50, 40, 36), (255, 130, 50), hk), w=1.0)
        if hk > .05:
            sx, sy = P.p(-1.9, .23, 2.29)
            glow(d, c, circle=(sx, sy, P.F * .4 / max(.3, P.depth(-1.9, .23, 2.29))), col=(255, 120, 50), alpha=.25 * hk, blur=10)


def _bulb_in(P, d, c, L, kw):
    pw = power(kw)
    q0, q1 = (0, SH, 1.5), (0, 2.18, 1.5)
    if P.depth(*q1) > .1:
        P.seg(d, c, q0, q1, w=1.0, fill=OUT)
        sx, sy = P.p(*q1)
        rr = max(1.5, P.F * .05 / P.depth(*q1))
        if pw > .02:
            glow(d, c, circle=(sx, sy, rr * 6), col=(255, 210, 140), alpha=.35 * pw, blur=rr * 2)
        circ(d, c, sx, sy + rr * .5, rr, fill=mix((90, 86, 80), (255, 240, 200), pw), w=1.0)


def _counter_in(P, d, c, L, kw):
    _box(P, d, c, L, .9, CW[2], .1, 1.3, CW[2] + .14, .35, (110, 110, 120), w=1.0)  # cash box


# ------------------------------------------------------------------ the set
def stand(d, c, t=0.0, _cast=(), **kw):
    P = scam(kw)
    Lo = out_light(kw)
    cam_in = in_stand(*P.pos) and P.pos[1] < SH
    _sky(P, d, c, kw, t)
    _fireworks(P, d, c, kw, t)
    _phone_poles(P, d, c, Lo)
    _ground(P, d, c, Lo, kw)
    _fence(P, d, c, Lo, 8.0)
    _fence(P, d, c, Lo, -18.0)
    _spill(P, d, c, Lo, kw)
    _drag(P, d, c, Lo, kw)
    _phone_pool(P, d, c, kw)
    _cord(P, d, c, Lo, kw)
    _grass_tufts(P, d, c, Lo, kw, t)
    in_cast = [q for q in _cast if in_stand(q[0], q[1] + .5, q[2])]
    out_cast = [q for q in _cast if not in_stand(q[0], q[1] + .5, q[2])]
    items = []
    if not cam_in:
        def stand_fn():
            if P.pos[2] < SZ0 or (P.pos[2] > SZ1 and kw.get("door", 0) > .02):
                _interior(P, d, c, kw, t, in_cast, False)
            _stand_outside(P, d, c, Lo, kw, t)
            _bulbs(P, d, c, Lo, kw, which=[2])
        sd = P.depth(0, 1.2, 1.5)
        items.append((sd, stand_fn))
    for (px, pz) in POLES:
        items.append((P.depth(px, 1.7, pz), lambda px=px, pz=pz: _pole(P, d, c, Lo, px, pz, kw)))
    on_fan = [tm for tm in (kw.get("tmen") or []) if abs(tm.get("x", 0) - FAN[0]) < .3 and abs(tm.get("z", 0) - FAN[1]) < .3
              and tm.get("y", .85) > .7 and tm.get("mode") != "bend"]
    if not on_fan:
        items.append((P.depth(FAN[0], .4, FAN[1]), lambda: _fan(P, d, c, Lo, kw, t)))
    items.append((P.depth((GEN[0] + GEN[1]) / 2, .3, (GEN[2] + GEN[3]) / 2), lambda: _generator(P, d, c, Lo, kw, t)))
    if kw.get("can"):
        items.append((P.depth(kw["can"][0], .2, kw["can"][1]), lambda: _can(P, d, c, Lo, kw)))
    if kw.get("truck"):
        tr = kw["truck"]
        items.append((P.depth(tr["x"] - 6, 1.5, tr.get("z", -10.4)), lambda: _truck(P, d, c, Lo, kw, t)))
    if kw.get("pickup"):
        pk = kw["pickup"]
        items.append((P.depth(pk["x"], 1, pk["z"]), lambda: _pickup(P, d, c, Lo, kw)))
    for tm in kw.get("tmen") or []:
        tmr = tm
        dep = P.depth(tm.get("x", 0), 2.5, tm.get("z", 0)) + tm.get("zbias", 0.0)
        if tm.get("mode") == "bend" and tm.get("head"):
            dep = min(dep, P.depth(*tm["head"])) + tm.get("zbias", 0.0)
        if tm in on_fan:
            def fn(tm=tmr):
                _fan(P, d, c, Lo, kw, t)
                cs.draw_tube(P, d, c, Lo, tm, t)
            items.append((dep, fn))
        else:
            items.append((dep, lambda tm=tmr: cs.draw_tube(P, d, c, Lo, tm, t)))
    for q in out_cast:
        items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    if not cam_in:
        items.append((min(P.depth(-5.5, 3, -3.4), P.depth(5.5, 3, -3.4)) - 0.01, lambda: _bulbs(P, d, c, Lo, kw, which=[0, 1])))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if cam_in:
        _bulbs(P, d, c, Lo, kw, which=[0, 1])
        _interior(P, d, c, kw, t, in_cast, True)


def stand_top(d, c, t=0.0, **kw):
    pv = kw.get("pov")
    if pv:
        P = scam(kw)
        hx, hy, hz = cord_handle(kw)
        if P.depth(hx, hy, hz) > .05:
            sx, sy = P.p(hx, hy, hz)
            cs.pov_cord(d, c, sx + pv.get("dx", 0), sy + pv.get("dy", 0), s=pv.get("s", 1.0), t=t, shake=pv.get("shake", 1.0))
    b = kw.get("black", 0.0)
    if b > 0:
        glow(d, c, [(-50, -50), (W + 50, -50), (W + 50, H + 50), (-50, H + 50)], col=(0, 0, 0), alpha=b)


SETS = {"stand": (stand, None, stand_top)}
WORLD = {"stand": scam}
LIGHTS = {"stand": actor_light}
