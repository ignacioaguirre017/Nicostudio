"""Mrs. Helga's cabin in the hills and the Yule Cat (ep021 'The Yule Cat'). One 3D world, free camera, inside or outside.

World (metres): the cabin is x -2.7..2.7, z 0..4.4 (front wall z = 4.4, the yard is z > 4.4), ceiling 2.5, roof ridge 4.1 along x.
Front wall: window A x -2.15..-1.0, door x -.45...45, window B x 1.0..2.15 (windows y .95..2.05). Doorstep y .16, mat z 4.62..5.2.
Inside: the wooden chair with the sweater under window A (x -1.55, z 3.72), iron stove on the left wall (z 1.5), little tree in the back
right corner, table (x 1.35, z 1.75) with a glass of water, armchair right wall, lamp hanging from the ceiling.
Set `cottage`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lamp 0..1, day 0..1, door 0..1 (opens inwards), sash 0..1 (window A slides up), snowfall
  lights = {"x","y","z","blink"} the two green lights far away on the hill
  mass     x of the front edge of the black fur that slides past the windows from the left (-4 = none, 4 = all covered); slide = how
           far the fur has moved, purr 0..1 = it trembles, flash = [x, y, z, k, radius] a light on it
  eye = {"open", "pupil", "look", "looky"} the eye behind window A
  cat = {"k" 1, "breath", "eyes" 0..1, "ears" (twitch), "tail"} the cat curled round the cabin;  mound 1 = it sleeps behind the cabin, snowed in
  sweater = {"on" 1 = on the chair, "k" 0..1 = dragged out of the window}, claw 0..1 = the toe with its claw in the window
  boots = [[x, z, kind], ...] (kind 0..2; on the doorstep y .16, inside 0), pprints 0..1 huge paw prints in the yard, ripple 0..1 the glass
  burst 0..1 a paw comes through the front wall (top layer), grey 0..1 dust
Set `cateye`: its eye fills the picture (pupil 0 slit .. 1 round, lid, refl).
"""
import math
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from .chars_krampus import _shag, _signed_area
from . import props

X0, X1, Z1, CEIL, RIDGE = -2.7, 2.7, 4.4, 2.5, 4.1
WA, WB = (-2.15, -1.0, .95, 2.05), (1.0, 2.15, .95, 2.05)
DOOR = (-.45, .45, 2.02)
SNOW = (228, 235, 247)
SNOW_D = (188, 200, 224)
LOG = (150, 104, 68)
LOGO = (122, 84, 58)
FLOOR = (134, 94, 62)
TRIM = (216, 196, 160)
FUR = (17, 18, 25)
FUR_L = (52, 57, 80)
GREEN = (120, 236, 90)
CLAW = (226, 216, 190)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def ycam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", .4))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 4.4)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def inside(x, y, z):
    return X0 <= x <= X1 and 0 <= z <= Z1 and y < 3.0


def in_light(kw):
    k, day = kw.get("lamp", 1.0), kw.get("day", 0.0)
    L = [(0, 2.05, 2.2, .75 * k, (1.16, .88, .56), 2.0), (2.2, .9, .6, .22 * k, (1.1, .8, .5), 1.2)]
    m = kw.get("mass", -4.0)  # the fur shuts the light out of one window after the other
    qa, qb = (max(0.0, min(1.0, .5 - (m - x) / 1.6)) for x in (-1.6, 1.6))
    L += [(-1.6, 1.5, 4.1, (.25 + .4 * day) * qa, (.7, .82, 1.1), 1.4), (1.6, 1.5, 4.1, (.25 + .4 * day) * qb, (.7, .82, 1.1), 1.4)]
    e = kw.get("eye")
    if e and e.get("open", 0) > .05:
        L.append((-1.55, 1.5, 3.9, .5 * e["open"], (.5, 1.1, .45), 1.4))
    fl = kw.get("flash")
    if fl:
        L.append((fl[0], fl[1], fl[2], fl[3], (1.0, .97, .88), fl[4] if len(fl) > 4 else 1.2))
    return Lamps((.27 + .1 * k + .3 * day, .27 + .07 * k + .3 * day, .37 + .02 * k + .26 * day), L)


def out_light(kw):
    k, day = kw.get("lamp", 1.0), kw.get("day", 0.0)
    L = [(-1.58, 1.5, 4.9, .5 * k, (1.1, .84, .5), 1.4), (1.58, 1.5, 4.9, .5 * k, (1.1, .84, .5), 1.4),
         (0, 1.6, 4.8, .5 * k * kw.get("door", 0.0), (1.1, .84, .5), 1.6)]
    fl = kw.get("flash")
    if fl:
        L.append((fl[0], fl[1], fl[2], fl[3], (1.0, .97, .88), fl[4] if len(fl) > 4 else 1.2))
    return Lamps((.43 + .37 * day, .5 + .34 * day, .7 + .2 * day), L)


def actor_light(kw):
    I, O = in_light(kw), out_light(kw)
    return lambda x, y, z: (I if inside(x, y - 1.2 + .1, z) else O).mul(x, y, z)


# ------------------------------------------------------------------ fur
def furry(d, c, pts, col, amp, step, seed=0, outline=(5, 5, 9), w=3.0):
    if _signed_area(pts) > 0:
        pts = pts[::-1]
    poly(d, c, _shag(pts, amp, seed, step), col, outline=outline, w=w)


def strands(d, c, pts_fn, n, col, ln, w, seed=0):
    """n fur strokes; pts_fn(u, v) -> (x, y, angle) for u, v in 0..1."""
    for i in range(n):
        x, y, a = pts_fn(_h(i, seed), _h(i, seed + 1))
        l_ = ln * (.6 + .8 * _h(i, seed + 2))
        a += (_h(i, seed + 3) - .5) * .5
        line(d, c, [(x, y), (x + math.cos(a) * l_ * .5, y + math.sin(a) * l_ * .5 + l_ * .06), (x + math.cos(a) * l_, y + math.sin(a) * l_)], w=w, fill=col, round_caps=False)


def cat_eye(d, c, cx, cy, R, pupil=0.0, open_=1.0, look=0.0, looky=0.0, detail=1.0, t=0.0):
    """A cat's eye: green iris with fine rays, a slit that can open into a black disc, dark lids."""
    if open_ <= .02:
        line(d, c, [(cx - R * 1.0, cy), (cx, cy + R * .12), (cx + R * 1.0, cy)], w=max(2, R * .04), fill=(40, 44, 60))
        return
    from PIL import Image, ImageDraw
    img = d._image
    X0_, Y0_ = c.p(cx - R * 1.15, cy - R * 1.15)
    X1_, Y1_ = c.p(cx + R * 1.15, cy + R * 1.15)
    iw, ih = img.size
    bx = (int(max(0, X0_)), int(max(0, Y0_)), int(min(iw, X1_)), int(min(ih, Y1_)))
    if bx[2] - bx[0] < 2 or bx[3] - bx[1] < 2:
        return
    layer = Image.new("RGB", img.size, (0, 0, 0))
    e = ImageDraw.Draw(layer)
    N = 14 if R * c.z > 60 else 6
    for i in range(N):
        q = i / (N - 1)
        circ(e, c, cx, cy, R * (1.02 - q * .92), fill=mix((36, 92, 40), (206, 240, 96), q ** .8), w=0)
    ex, ey = cx + look * R * .22, cy + looky * R * .22
    if R * c.z > 70:
        n = int(90 * detail)
        for i in range(n):
            a = i / n * 2 * math.pi + .03 * math.sin(i * 7)
            r0, r1 = R * (.2 + .2 * _h(i, 1)), R * (.62 + .36 * _h(i, 2))
            line(e, c, [(ex + math.cos(a) * r0, ey + math.sin(a) * r0), (cx + math.cos(a) * r1, cy + math.sin(a) * r1)], w=R * (.006 + .01 * _h(i, 3)),
                 fill=mix((60, 130, 50), (236, 250, 150), _h(i, 4)), round_caps=False)
    circ(e, c, cx, cy, R * 1.0, fill=None, outline=(10, 26, 14), w=R * .07)
    pw, ph = R * (.055 + .67 * pupil), R * (.8 - .06 * pupil)
    pts = []
    pw_ = 1.0 + (.0 if pupil > .6 else (.6 - pupil) * .9)
    for i in range(41):
        a = -math.pi / 2 + i / 40 * math.pi
        pts.append((ex + pw * max(0.0, math.cos(a)) ** pw_, ey + ph * math.sin(a)))
    pts += [(2 * ex - x, y) for x, y in pts[::-1]]
    poly(e, c, pts, (3, 4, 5), outline=(14, 34, 14), w=R * .02)
    circ(e, c, cx - R * .34, cy - R * .4, R * .11, fill=(244, 255, 236), w=0)
    circ(e, c, cx - R * .16, cy - R * .52, R * .045, fill=(224, 250, 220), w=0)
    # the almond opening
    m = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(m)
    up, lo = [], []
    for i in range(33):
        u = i / 32 * 2 - 1
        hh = (1 - abs(u) ** 2.3) * R * 1.0
        up.append(c.p(cx + u * R * 1.12, cy - hh * open_ + u * R * .06))
        lo.append(c.p(cx + u * R * 1.12, cy + hh * (.25 + .7 * open_) + u * R * .06))
    md.polygon(up + lo[::-1], fill=255)
    img.paste(layer.crop(bx), bx[:2], m.crop(bx))
    d.line(up, fill=(4, 4, 8), width=max(2, int(c.s(R * .07))), joint="curve")
    d.line(lo, fill=(4, 4, 8), width=max(2, int(c.s(R * .05))), joint="curve")


# ------------------------------------------------------------------ outside
def _sky(P, d, c, t, kw):
    day = kw.get("day", 0.0)
    top, hor = mix((10, 14, 32), (150, 172, 206), day), mix((44, 54, 84), (222, 226, 232), day)
    rect(d, c, -900, -1500, W + 900, H + 1500, fill=mix((36, 44, 66), (200, 208, 224), day), w=0)
    f = (P.f[0], 0, P.f[2])
    hy = P.p(P.pos[0] + f[0] * 900, P.pos[1], P.pos[2] + f[2] * 900)[1]
    for i in range(30):
        rect(d, c, -900, hy - 701 + i * 700 / 30, W + 900, hy + 3, fill=mix(top, hor, (i / 29) ** 1.5), w=0)
    rect(d, c, -900, -1500, W + 900, hy - 700, fill=top, w=0)
    if day < .5:
        for i in range(110):
            a, e = _h(i, 1) * 2 * math.pi, .08 + _h(i, 2) * .9
            q = (P.pos[0] + math.cos(a) * math.cos(e) * 500, P.pos[1] + math.sin(e) * 500, P.pos[2] + math.sin(a) * math.cos(e) * 500)
            if P.depth(*q) > 1:
                sx, sy = P.p(*q)
                if -20 < sx < W + 20 and sy < hy:
                    circ(d, c, sx, sy, .8 + 1.3 * _h(i, 3), fill=(190, 204, 236), w=0)


HILLS = ((58, 80, 12.0, 0), (34, 56, 5.0, 3))


def _hill_y(x, seed, h):
    return h * (.55 + .28 * math.sin(x * .045 + seed) + .17 * math.sin(x * .11 + seed * 2.3))


def _hills(P, d, c, L, kw, side):
    """Snowy hills with dark pines in front of the cabin (side 1, z > 0) and behind it (side -1)."""
    day = kw.get("day", 0.0)
    for (z, w_, h, seed) in HILLS:
        zz = z if side > 0 else 4 - z
        pts = [(x, _hill_y(x, seed + side, h), zz) for x in range(-90, 91, 4)]
        base = [(90, -2, zz), (-90, -2, zz)]
        allp = pts + base
        vis = [q for q in allp if P.depth(*q) > 1]
        if len(vis) < 8:
            continue
        col = mix(mix((56, 68, 104), (92, 108, 148), 1 if z < 40 else 0), mix((214, 222, 236), (228, 234, 244), 1 if z < 40 else 0), day)
        if kw.get("lights") and side > 0 and z > 40:  # what sits behind the hill
            _lights(P, d, c, kw["lights"], "shape")
        P.quad(d, c, allp, col, w=0)
        n = 46
        for i in range(n):  # pines
            x = -80 + 160 * (i + _h(i, seed + 7)) / n
            y = _hill_y(x, seed + side, h) - .6 - 3.5 * _h(i, 9)
            if side > 0 and abs(x - 1) < 5 and z < 40:
                continue
            hh = (6.5 if z > 40 else 5.0) * (.7 + .6 * _h(i, 8))
            if P.depth(x, y, zz - .5) < 2:
                continue
            a, b, q = P.p(x - hh * .22, y, zz - .5), P.p(x + hh * .22, y, zz - .5), P.p(x, y + hh, zz - .5)
            pc = mix((24, 34, 50), (70, 96, 92), day)
            for j in range(3):
                u0, u1 = j * .26, min(1.0, j * .26 + .5)
                wx = (1 - j * .24)
                mx, my = (a[0] + b[0]) / 2, a[1]
                poly(d, c, [(mx + (a[0] - mx) * wx, my + (q[1] - my) * u0), (q[0], my + (q[1] - my) * u1), (mx + (b[0] - mx) * wx, my + (q[1] - my) * u0)], pc, w=0)
        if kw.get("lights") and side > 0 and z > 40:
            _lights(P, d, c, kw["lights"], "eyes")


def _lights(P, d, c, lt, part):
    """The two green lights on the hill. In the dark sky behind them there is the faintest shape of two ears."""
    x, y, z = lt.get("x", 3.4), lt.get("y", 13.6), lt.get("z", 57.0)
    if P.depth(x, y, z) < 1:
        return
    sx, sy = P.p(x, y, z)
    k = P.F / P.depth(x, y, z)
    s = lt.get("shape", 1.0)
    if s > 0 and part == "shape":
        col = mix((30, 38, 66), (12, 15, 28), s)
        pts = [(-6.4, 16), (-4.6, 5), (-3.4, 1.5), (-3.2, -4.4), (-1.6, -2.7), (1.6, -2.7), (3.2, -4.4), (3.4, 1.5), (4.6, 5), (6.4, 16)]
        poly(d, c, [(sx + a * k, sy + b * k) for a, b in pts], col, w=0)
    if part == "shape":
        return
    o = 1 - lt.get("blink", 0.0)
    for sg in (-1, 1):
        ex = sx + sg * 1.45 * k
        r = .62 * k
        glow(d, c, circle=(ex, sy, r * 3.4), col=(110, 240, 110), alpha=.34 * o, blur=r * 1.8)
        if o > .06:
            ell(d, c, ex, sy, r, max(1.0, r * o), fill=(176, 255, 140), w=0)
            ell(d, c, ex, sy, r * .16 + r * .5 * (1 - s) * 0, max(.8, r * .8 * o), fill=(24, 60, 26), w=0)


def _yard(P, d, c, L, kw):
    def pat(u, v):
        return SNOW if (int(u * .9 + 40) + int(v * .9 + 40)) % 2 else shade(SNOW, .985)
    _grid(P, d, c, L, SNOW, "y", 0, -44, 44, 4.4, 40, 40, 34, pat=pat)
    if P.pos[2] > Z1:
        _grid(P, d, c, L, SNOW, "y", 0, -44, 44, -34, 4.4, 40, 28, pat=pat)
    # the shovelled path: it winds away to the trees
    for i in range(30):
        z0, z1 = 5.3 + i, 6.3 + i
        w0, w1 = .5 + .06 * math.sin(i * 1.7), .5 + .06 * math.sin(i * 1.7 + 1.7)
        b0, b1 = [2.2 * math.sin(max(0.0, z - 14) * .16) for z in (z0, z1)]
        q = [(b0 - w0, .006, z0), (b0 + w0, .006, z0), (b1 + w1, .006, z1), (b1 - w1, .006, z1)]
        if any(P.depth(*w) > .1 for w in q):
            P.quad(d, c, q, L.tone(SNOW_D, 0, 0, z0), w=0)
    k = kw.get("pprints", 0.0)
    if k > 0:  # paw prints as big as car tyres
        for i, (x, z) in enumerate(((-1.7, 7.6), (1.5, 9.4), (-1.6, 12.6), (1.7, 15.0), (-1.4, 18.6), (1.9, 21.5), (-1.0, 25.5), (2.3, 29))):
            for (dx, dz, r) in ((0, 0, .52), (-.62, -.5, .23), (-.24, -.82, .24), (.24, -.82, .24), (.62, -.5, .23)):
                g = [(x + dx + math.cos(a) * r, .01, z + dz + math.sin(a) * r) for a in [j * math.pi / 8 for j in range(16)]]
                if all(P.depth(*q) > .1 for q in g):
                    P.quad(d, c, g, L.tone(shade(SNOW_D, .72), x, 0, z), w=1.0, outline=L.tone(shade(SNOW_D, .55), x, 0, z))


def _flakes(P, d, c, L, t, kw):
    n = int(260 * kw.get("snowfall", 1.0))
    cx, cy, cz = P.pos
    span = 16.0
    for i in range(n):
        h1, h2, h3, h4 = _h(i, 1), _h(i, 2), _h(i, 3), _h(i, 4)
        X = cx + ((h1 * span - (cx % span)) % span) - span / 2
        Z = cz + ((h2 * span - (cz % span)) % span) - span / 2
        fall = (h3 * 10.0 - t * (.5 + .35 * h4)) % 10.0
        Y = fall - .3 + max(0.0, cy - 6)
        X += math.sin(t * .7 + i) * .25
        if Y < 0 or inside(X, 0, Z) and Y < RIDGE:
            continue
        dep = P.depth(X, Y, Z)
        if dep < 1.0 or dep > 26 or (P.pos[2] < Z1 and Z < Z1 + .8):
            continue
        sx, sy = P.p(X, Y, Z)
        if -10 < sx < W + 10 and -10 < sy < H + 10:
            circ(d, c, sx, sy, min(4.2, max(.7, P.F * .02 / dep)), fill=(224, 232, 248), w=0)


# ------------------------------------------------------------------ the cat round the house
def _spine():
    """Body balls (x, z, r) from the rump (front left) round the back of the cabin to the shoulders (front right)."""
    out = []
    n = 24
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(212 - 252 * u)      # degrees, 0 = +x, 90 = behind (-z)
        r = 1.75 + .75 * math.sin(math.pi * min(1.0, u * 1.05)) - .2 * u
        out.append((math.cos(a) * 5.7, 1.9 - math.sin(a) * 5.3, r, u))
    return out


def _ball(P, d, c, x, z, r, seed, breath, snow, L, phase):
    y = r * .92
    dep = P.depth(x, y, z)
    if dep < r + .3:
        return
    sx, sy = P.p(x, y, z)
    R = P.F * r / dep * (1 + .018 * breath)
    n = 22
    ring = [(sx + math.cos(a) * R, sy + math.sin(a) * R * .98) for a in [i / n * 2 * math.pi for i in range(n)]]
    return sx, sy, R, ring


def _cat_group(P, d, c, t, C, balls, kw):
    br = math.sin(t * 1.5) * C.get("breath", 1.0)
    data = []
    for (x, z, r, u) in sorted(balls, key=lambda q: -P.depth(q[0], q[2], q[1])):
        b = _ball(P, d, c, x, z, r, 0, br, 0, None, u)
        if b:
            data.append((b, u))
    for (sx, sy, R, ring), u in data:
        furry(d, c, ring, (4, 4, 8), R * .085 + 3, max(7, R * .13), seed=int(u * 50), outline=(4, 4, 8), w=5)
    for (sx, sy, R, ring), u in data:
        furry(d, c, ring, FUR, R * .07, max(7, R * .13), seed=int(u * 50), outline=FUR, w=0)
    for (sx, sy, R, ring), u in data:  # moonlight along the back, then the snow that has settled on it
        for j in range(3):
            glow(d, c, [(sx + math.cos(a) * R * (.86 - .1 * j), sy - R * .1 + math.sin(a) * R * (.8 - .1 * j)) for a in [math.pi + i / 12 * math.pi for i in range(13)]], col=FUR_L, alpha=.16, blur=R * .12)
    for (sx, sy, R, ring), u in data:
        strands(d, c, lambda a, b: (sx + (a * 2 - 1) * R * .78, sy - R * .75 + b * R * 1.4, .5 + (a - .5) * 1.4), 13, (44, 48, 68), R * .2, max(1.4, R * .014), seed=int(u * 90))


def _cat_neck(P, d, c, t, C):
    """Shoulders, neck and the two forelegs that join the head to the body."""
    B = [(4.6, 5.6, 1.65, .01), (4.3, 6.5, 1.55, .02), (3.8, 7.0, 1.35, .03)]
    for x0, x1, k in ((4.7, 4.1, 0), (3.4, 2.2, 1)):
        for i in range(5):
            u = i / 4
            B.append((lerp(x0, x1, u), lerp(7.0, 9.0, u), .62 - .1 * u, .04 + .01 * i + .1 * k))
    _cat_group(P, d, c, t, C, B, {})


def _cat_head(P, d, c, t, C):
    """Its head rests on the snow in front of the cabin, right of the door, chin on the paws."""
    x, y, z = 3.3, 1.5, 8.0
    dep = P.depth(x, y, z)
    if dep < 2:
        return
    sx, sy = P.p(x, y, z)
    k = P.F / dep
    br = math.sin(t * 1.5) * .03 * C.get("breath", 1.0)
    sy -= br * k
    # paws in front of the chin
    for px in (-1.1, .8):
        qx, qy = P.p(x + px, .45, z + 1.2)
        kk = P.F / P.depth(x + px, .45, z + 1.2)
        ring = [(qx + math.cos(a) * .72 * kk, qy + math.sin(a) * .5 * kk) for a in [i / 18 * 2 * math.pi for i in range(18)]]
        furry(d, c, ring, FUR, .05 * kk, max(5, .1 * kk), seed=5, outline=(4, 4, 8), w=4)
        for j in (-1, 0, 1):
            line(d, c, [(qx + j * .22 * kk, qy + .16 * kk), (qx + j * .24 * kk, qy + .46 * kk)], w=max(1.5, .035 * kk), fill=(46, 50, 70))
    tw = C.get("ears", 0.0)
    for sg in (-1, 1):  # ears
        a = sg * (1.0)
        tip = (sx + sg * (1.18 + .1 * tw * (sg > 0)) * k, sy - (2.15 - .12 * tw * (sg > 0)) * k)
        ear = [(sx + sg * 1.42 * k, sy - .55 * k), tip, (sx + sg * .3 * k, sy - 1.22 * k)]
        furry(d, c, ear, FUR, .05 * k, max(5, .13 * k), seed=8 + sg, outline=(4, 4, 8), w=5)
        inn = [(sx + sg * 1.22 * k, sy - .85 * k), (tip[0] - sg * .06 * k, tip[1] + .3 * k), (sx + sg * .58 * k, sy - 1.22 * k)]
        poly(d, c, inn, (58, 42, 54), w=0)
    hp = [(-1.55, .1), (-1.42, -.55), (-1.0, -1.1), (-.35, -1.34), (.35, -1.34), (1.0, -1.1), (1.42, -.55), (1.55, .1), (1.3, .7), (.75, 1.12), (0, 1.28), (-.75, 1.12), (-1.3, .7)]
    furry(d, c, [(sx + a * k, sy + b * k) for a, b in hp], FUR, .07 * k, max(6, .12 * k), seed=3, outline=(4, 4, 8), w=5)
    glow(d, c, [(sx + a * k * .8, sy - .12 * k + b * k * .8) for a, b in hp if b < 0], col=FUR_L, alpha=.4, blur=.16 * k)
    strands(d, c, lambda a, b: (sx + (a * 2 - 1) * 1.1 * k, sy - 1.0 * k + b * .7 * k, -math.pi / 2 + (a - .5) * 2.2), 26, (46, 50, 70), .22 * k, max(1.3, .018 * k), seed=60)
    # eyes
    for sg in (-1, 1):
        o = C.get("eyes", 0.0)
        ex, ey = sx + sg * .66 * k, sy - .12 * k
        if o > .03:
            glow(d, c, circle=(ex, ey, .9 * k), col=(110, 240, 100), alpha=.16 * o, blur=.4 * k)
        cat_eye(d, c, ex, ey, .42 * k, pupil=C.get("pupil", .12), open_=o, detail=.6)
    # muzzle, nose, mouth, whiskers
    for sg in (-1, 1):
        ell(d, c, sx + sg * .3 * k, sy + .58 * k, .36 * k, .28 * k, fill=(30, 31, 42), w=0)
    poly(d, c, [(sx - .17 * k, sy + .28 * k), (sx + .17 * k, sy + .28 * k), (sx, sy + .46 * k)], (110, 70, 84), outline=(4, 4, 8), w=2)
    line(d, c, [(sx, sy + .46 * k), (sx, sy + .64 * k)], w=max(1.5, .03 * k), fill=(4, 4, 8))
    for sg in (-1, 1):
        line(d, c, [(sx, sy + .64 * k), (sx + sg * .2 * k, sy + .74 * k), (sx + sg * .46 * k, sy + .66 * k)], w=max(1.5, .03 * k), fill=(4, 4, 8))
        for j in range(3):
            line(d, c, [(sx + sg * .4 * k, sy + (.5 + j * .08) * k), (sx + sg * 1.5 * k, sy + (.34 + j * .2) * k), (sx + sg * 2.2 * k, sy + (.42 + j * .28) * k)], w=max(1.2, .014 * k), fill=(196, 200, 214))


def _cat_tail(P, d, c, t, C):
    """The thick tail comes round the left corner and lies along the front of the cabin."""
    pts = []
    n = 16
    for i in range(n):
        u = i / (n - 1)
        x = lerp(-5.0, 2.1, u)
        z = 5.6 + .35 * math.sin(u * 2.4) + (u ** 3) * (.5 + .25 * math.sin(t * 1.1)) * C.get("tail", 1.0)
        r = 1.12 - .32 * u ** 3
        pts.append((x, z, r, .9 + u * .1))
    _cat_group(P, d, c, t, C, pts, {})


def _mound(P, d, c, L):
    """Seen on the first evening: a long rounded 'hill' of snow close behind the cabin. It is not a hill."""
    pts = [(x, 4.9 * math.sqrt(max(0, 1 - ((x - .6) / 8.2) ** 2)) + (.7 if -4.9 < x < -4.0 or -2.9 < x < -2.1 else 0) - .1, -5.0) for x in [(-7.6 + i * .5) for i in range(33)]]
    P.quad(d, c, pts + [(8.8, -.1, -5.0), (-7.6, -.1, -5.0)], L.tone(shade(SNOW, .93), 0, 2, -5), w=1.4, outline=(84, 98, 146))
    for i in range(5):
        a = [(x - .5 + i * .4, y * (.8 - i * .13), z) for x, y, z in pts[4 + i:24 - i]]
        for q, w in zip(a, a[1:]):
            P.seg(d, c, q, w, w=1.6, fill=L.tone(shade(SNOW, .78), 0, 2, -5))


# ------------------------------------------------------------------ the cabin
def _logs(col):
    def pat(u, v):
        q = (v / .22) % 1.0
        return shade(col, 1.04 if q < .5 else .92)
    return pat


def _frame(P, d, c, L, a, b, g, h, z, nz):
    for x0, x1, y0, y1 in ((a - .08, b + .08, g - .08, g), (a - .08, b + .08, h, h + .08), (a - .08, a, g, h), (b, b + .08, g, h)):
        _q(P, d, c, L, [(x0, y0, z + nz * .015), (x1, y0, z + nz * .015), (x1, y1, z + nz * .015), (x0, y1, z + nz * .015)], TRIM, w=1.5)


def _panes(P, d, c, L, win, sash, nz):
    a, b, g, h = win
    mid = (g + h) / 2
    z = Z1 + nz * .01
    for (y0, y1) in ((mid, h), (g + sash * (mid - g) * .92, mid + sash * (h - mid) * .92)):  # upper sash fixed, the lower one slides up
        for x0, x1, q0, q1 in ((a, b, y0, y0 + .045), (a, b, y1 - .045, y1), (a, a + .04, y0, y1), (b - .04, b, y0, y1), ((a + b) / 2 - .014, (a + b) / 2 + .014, y0, y1)):
            _q(P, d, c, L, [(x0, q0, z), (x1, q0, z), (x1, q1, z), (x0, q1, z)], TRIM, w=1.2)


def _door(P, d, c, L, kw):
    a, b, h = DOOR
    ang = math.radians(100 * kw.get("door", 0.0))

    def D(x, y):  # hinge at x = b, opens into the room
        u = b - x
        return (b - u * math.cos(ang), y, Z1 - u * math.sin(ang))
    _q(P, d, c, L, [D(a, 0), D(b, 0), D(b, h), D(a, h)], (54, 92, 96), w=1.8)
    for i in (1, 2, 3):
        x = a + (b - a) * i / 4
        P.seg(d, c, D(x, .05), D(x, 1.2), w=1.6, fill=L.tone((36, 64, 68), 0, 1, Z1 - .1))
    q = D(a + .1, 1.0)
    if P.depth(*q) > .2:
        circ(d, c, *P.p(*q), P.F * .032 / P.depth(*q), fill=(206, 176, 96), w=1.4)


def _outer(P, d, c, L, kw):
    """The cabin from outside: log walls, roof with snow, chimney, doorstep."""
    ex, ez, ey = P.pos[0], P.pos[2], P.pos[1]
    if ex < X0:
        _grid(P, d, c, L, LOGO, "x", X0, 0, Z1, 0, CEIL + .1, 10, 12, pat=_logs(LOGO))
    if ex > X1:
        _grid(P, d, c, L, LOGO, "x", X1, 0, Z1, 0, CEIL + .1, 10, 12, pat=_logs(LOGO))
    for x in (X0, X1):
        if (x < 0) == (ex < x) or (x > 0) and ex > x:
            _q(P, d, c, L, [(x, CEIL + .1, 0), (x, CEIL + .1, Z1), (x, RIDGE, Z1 / 2)], shade(LOGO, .86), w=1.6)
    if ez > Z1:
        holes = [(*WA[:2], *WA[2:]), (*WB[:2], *WB[2:]), (DOOR[0], DOOR[1], 0, DOOR[2])]
        _grid(P, d, c, L, LOGO, "z", Z1, X0, X1, 0, CEIL + .1, 27, 12, holes=holes, pat=_logs(LOGO))
        for x in (X0, X1):
            P.seg(d, c, (x, 0, Z1), (x, CEIL, Z1), w=2.4, fill=(40, 28, 24))
        for win, s in ((WA, kw.get("sash", 0.0)), (WB, 0.0)):
            _frame(P, d, c, L, *win, Z1, 1)
            _panes(P, d, c, L, win, s, 1)
            _box(P, d, c, L, win[0] - .12, win[2] - .08, Z1, win[1] + .12, win[2] - .01, Z1 + .15, SNOW, w=1.3)
        a, b, h = DOOR
        for x0, x1, y0, y1 in ((a - .1, a, 0, h + .1), (b, b + .1, 0, h + .1), (a, b, h, h + .1)):
            _q(P, d, c, L, [(x0, y0, Z1 + .015), (x1, y0, Z1 + .015), (x1, y1, Z1 + .015), (x0, y1, Z1 + .015)], TRIM, w=1.5)
    # roof
    zs = sorted([(-.35, 0), (Z1 + .45, 1)], key=lambda q: -abs(q[0] - ez))
    chim = (1.3, 1.0)
    def rises(y1, z1, y0, z0):  # is (y1, z1) seen above the edge (y0, z0) from here?
        return (y1 - ey) / max(.1, abs(ez - z1)) > (y0 - ey) / max(.1, abs(ez - z0))
    for i, (ze, sg) in enumerate(zs):
        if i == 1 and rises(4.9, chim[1], CEIL, ze):
            zf = chim[1] + (.25 if ez > chim[1] else -.25)
            hid = ey + (CEIL - ey) / max(.1, abs(ez - ze)) * abs(ez - zf)
            if ez > Z1 / 2:
                hid = max(hid, ey + (RIDGE + .1 - ey) / max(.1, abs(ez - Z1 / 2)) * abs(ez - zf))
            _box(P, d, c, L, chim[0] - .25, min(4.7, max(2.9, hid)), chim[1] - .25, chim[0] + .25, 4.75, chim[1] + .25, (120, 104, 100), w=1.6)
            _box(P, d, c, L, chim[0] - .3, 4.75, chim[1] - .3, chim[0] + .3, 4.9, chim[1] + .3, SNOW, w=1.4)
        yb = CEIL - .02
        if (i == 0 and ey > RIDGE) or (i == 1 and rises(RIDGE + .1, Z1 / 2, yb, ze)):
            n = 8
            for j in range(n):
                xa, xb = X0 - .35 + (X1 - X0 + .7) * j / n, X0 - .35 + (X1 - X0 + .7) * (j + 1) / n
                _q(P, d, c, L, [(xa, yb, ze), (xb, yb, ze), (xb, RIDGE + .1, Z1 / 2), (xa, RIDGE + .1, Z1 / 2)], SNOW, w=0)
            P.quad(d, c, [(X0 - .35, yb, ze), (X1 + .35, yb, ze), (X1 + .35, RIDGE + .1, Z1 / 2), (X0 - .35, RIDGE + .1, Z1 / 2)], None, w=2)
        if i == 1 and ey < yb:  # the underside of the eave
            _q(P, d, c, L, [(X0 - .35, yb, ze), (X1 + .35, yb, ze), (X1 + .35, yb, ze - (.45 if sg else -.35)), (X0 - .35, yb, ze - (.45 if sg else -.35))], (84, 58, 44), w=1.6)
        if (sg == 1) == (ez > ze):
            pts = [(X0 - .35, yb - .02, ze)]
            nn = 22
            low = [(X0 - .35 + (X1 - X0 + .7) * j / nn, yb - .07 - .05 * abs(math.sin(j * 1.9)), ze + (.01 if sg else -.01)) for j in range(nn + 1)]
            _q(P, d, c, L, [(X0 - .35, yb + .06, ze), (X1 + .35, yb + .06, ze)] + low[::-1], SNOW, w=1.6)


def _step(P, d, c, L, kw):
    _box(P, d, c, L, -.95, 0, Z1, .95, .16, 5.35, (146, 130, 116), w=1.6)
    _q(P, d, c, L, [(-.92, .162, 4.45), (.92, .162, 4.45), (.92, .162, 5.32), (-.92, .162, 5.32)], shade(SNOW, .96), w=0)
    _q(P, d, c, L, [(-.46, .17, 4.62), (.46, .17, 4.62), (.46, .17, 5.2), (-.46, .17, 5.2)], (122, 94, 62), w=1.6)
    _q(P, d, c, L, [(-.4, .172, 4.68), (.4, .172, 4.68), (.4, .172, 5.14), (-.4, .172, 5.14)], (144, 112, 74), w=1.2)


def boot(d, c, x, y, s, kind=0, tone=(1, 1, 1), snow=True):
    """One old boot seen from the side, toe to the right (kind 0 brown laced, 1 black rubber, 2 grey felt with fur)."""
    def T(col):
        return tuple(int(min(255, a * b)) for a, b in zip(col, tone))
    col = ((132, 84, 48), (54, 58, 70), (126, 122, 116))[kind]
    f = 1
    X = lambda u: x + f * u * s
    body = [(X(-17), y - 70 * s), (X(13), y - 72 * s), (X(14), y - 34 * s), (X(26), y - 28 * s), (X(43), y - 20 * s), (X(47), y - 9 * s), (X(45), y - 5 * s), (X(-20), y - 5 * s), (X(-21), y - 30 * s)]
    poly(d, c, body, T(col), w=3 * s)
    poly(d, c, [(X(-21), y - 6 * s), (X(48), y - 7 * s), (X(48), y), (X(-10), y), (X(-10), y - 1 * s), (X(-22), y)], T((40, 32, 30)), w=2.4 * s)
    ell(d, c, X(-2), y - 71 * s, 15 * s, 5 * s, fill=T((24, 18, 18)), w=2.4 * s)
    if kind == 0:
        for j in range(4):
            line(d, c, [(X(6), y - (62 - j * 9) * s), (X(15), y - (58 - j * 9) * s)], w=2.4 * s, fill=T((226, 206, 160)))
        line(d, c, [(X(14), y - 34 * s), (X(27), y - 14 * s), (X(26), y - 6 * s)], w=1.8 * s, fill=T(shade(col, .6)))
    elif kind == 1:
        line(d, c, [(X(-18), y - 60 * s), (X(13), y - 61 * s)], w=4 * s, fill=T((170, 60, 50)))
        line(d, c, [(X(-14), y - 50 * s), (X(-14), y - 20 * s)], w=2.4 * s, fill=T((120, 126, 142)))
    else:
        poly(d, c, _shag([(X(-20), y - 74 * s), (X(16), y - 76 * s), (X(17), y - 60 * s), (X(-20), y - 58 * s)], 4 * s, 2, 7 * s), T((226, 216, 200)), w=2 * s)
        line(d, c, [(X(-19), y - 34 * s), (X(14), y - 36 * s)], w=4 * s, fill=T((84, 66, 52)))
    if snow:
        ell(d, c, X(34), y - 25 * s, 9 * s, 3.4 * s, fill=T((236, 242, 252)), w=0)


def _boots(P, d, c, L, kw, items):
    for i, b in enumerate(kw.get("boots") or []):
        x, z, kind = b[0], b[1], int(b[2])
        y = .172 if z > Z1 else 0.0
        if P.depth(x, y, z) < .2:
            continue

        def go(x=x, z=z, y=y, kind=kind):
            (sx, sy), k = P.place(x, z, Y=y)
            glow(d, c, [P.p(x + math.cos(a) * .22 + .04, y + .003, z + math.sin(a) * .1) for a in [j * math.pi / 8 for j in range(16)]], col=(20, 16, 24), alpha=.4, blur=max(1, 5 * k))
            boot(d, c, sx, sy, k * 1.0, kind, L.mul(x, .3, z), snow=z > Z1)
        items.append((P.depth(x, y + .2, z), go))


# ------------------------------------------------------------------ inside
def _shell(P, d, c, L, kw, from_out=False):
    def fl(u, v):
        return shade(FLOOR, .88 + .18 * _h(int((u + 9) / .24), 2))
    _grid(P, d, c, L, FLOOR, "y", 0, X0, X1, 0, Z1, 22, 18, pat=fl)
    _grid(P, d, c, L, (120, 86, 60), "y", CEIL, X0, X1, 0, Z1, 22, 18, pat=lambda u, v: shade((126, 90, 62), .9 if int((u + 9) / .3) % 2 else 1))
    for zz in (1.1, 2.2, 3.3):
        _box(P, d, c, L, X0, CEIL - .16, zz - .08, X1, CEIL, zz + .08, (92, 62, 44), w=1.4)
    _grid(P, d, c, L, LOG, "x", X0, 0, Z1, 0, CEIL, 18, 23, pat=_logs(LOG))
    _grid(P, d, c, L, LOG, "x", X1, 0, Z1, 0, CEIL, 18, 23, pat=_logs(LOG))
    _grid(P, d, c, L, LOG, "z", 0, X0, X1, 0, CEIL, 22, 23, pat=_logs(LOG))
    if not from_out:
        holes = [WA, WB]
        if kw.get("door", 0.0) > 0:
            holes.append((DOOR[0], DOOR[1], 0, DOOR[2]))
        _grid(P, d, c, L, LOG, "z", Z1, X0, X1, 0, CEIL, 27, 23, holes=holes, pat=_logs(LOG))
        for win, s in ((WA, kw.get("sash", 0.0)), (WB, 0.0)):
            _panes(P, d, c, L, win, s, -1)
            _frame(P, d, c, L, *win, Z1, -1)
            _box(P, d, c, L, win[0] - .14, win[2] - .06, Z1 - .13, win[1] + .14, win[2], Z1, TRIM, w=1.5)
        a, b, h = DOOR
        for x0, x1, y0, y1 in ((a - .1, a, 0, h + .1), (b, b + .1, 0, h + .1), (a, b, h, h + .1)):
            _q(P, d, c, L, [(x0, y0, Z1 - .015), (x1, y0, Z1 - .015), (x1, y1, Z1 - .015), (x0, y1, Z1 - .015)], TRIM, w=1.5)
    for a, b in (((X0, 0, 0), (X0, CEIL, 0)), ((X1, 0, 0), (X1, CEIL, 0)), ((X0, 0, Z1), (X0, CEIL, Z1)), ((X1, 0, Z1), (X1, CEIL, Z1)), ((X0, 0, 0), (X0, 0, Z1)), ((X1, 0, 0), (X1, 0, Z1)), ((X0, 0, 0), (X1, 0, 0)), ((X0, 0, Z1), (DOOR[0], 0, Z1)), ((DOOR[1], 0, Z1), (X1, 0, Z1))):
        P.seg(d, c, a, b, w=1.8, fill=(52, 34, 28))
    # woven rug
    for j in range(6):
        z0, z1 = 1.5 + j * .3, 1.8 + j * .3
        _q(P, d, c, L, [(-.95, .008, z0), (.75, .008, z0), (.75, .008, z1), (-.95, .008, z1)], ((150, 54, 48), (222, 206, 172), (60, 84, 104))[j % 3], w=0)
    P.seg(d, c, (-.95, .01, 1.5), (-.95, .01, 3.3), w=1.6, fill=(60, 34, 30)); P.seg(d, c, (.75, .01, 1.5), (.75, .01, 3.3), w=1.6, fill=(60, 34, 30))


def sweater(d, c, x, y, s, tone=(1, 1, 1), bunch=0.0, swing=0.0):
    """A hand-knitted wool sweater hanging from (x, y) = the middle of its collar. bunch 0..1 = squeezed together."""
    def T(col):
        return tuple(int(min(255, a * b)) for a, b in zip(col, tone))
    wool, dk, red = T((232, 222, 198)), T((52, 84, 104)), T((170, 52, 48))
    q = 1 - .55 * bunch
    hh = 1 - .45 * bunch
    X = lambda u, v: x + (u * q + swing * v * .3) * s
    Y = lambda v: y + v * hh * s
    for sg in (-1, 1):  # sleeves
        poly(d, c, [(X(sg * 40, 8), Y(8)), (X(sg * 66, 26), Y(26)), (X(sg * 76, 112), Y(112)), (X(sg * 52, 116), Y(116)), (X(sg * 42, 52), Y(52))], wool, w=3 * s)
        poly(d, c, [(X(sg * 74, 98), Y(98)), (X(sg * 76, 112), Y(112)), (X(sg * 52, 116), Y(116)), (X(sg * 51, 101), Y(101))], dk, w=2 * s)
    poly(d, c, [(X(-22, -4), Y(-4)), (X(22, -4), Y(-4)), (X(48, 12), Y(12)), (X(46, 122), Y(122)), (X(-46, 122), Y(122)), (X(-48, 12), Y(12))], wool, w=3 * s)
    ell(d, c, x, Y(-3), 21 * q * s, 7 * s, fill=T((90, 74, 66)), w=3 * s)
    for r, col in ((24, dk), (36, red), (47, dk)):  # the patterned yoke
        n = 9
        for i in range(n):
            a = math.pi * (.08 + .84 * i / (n - 1))
            px, py = math.cos(a) * (r + 6) * .95, 2 + math.sin(a) * r * .92
            z = 4.2
            if abs(px) < 47:
                poly(d, c, [(X(px, py - z), Y(py - z)), (X(px + z, py), Y(py)), (X(px, py + z), Y(py + z)), (X(px - z, py), Y(py))], col, w=0)
    for v in (108, 114):
        line(d, c, [(X(-45, v), Y(v)), (X(45, v), Y(v))], w=2.4 * s, fill=dk if v == 108 else red)
    for i in range(7):  # ribs of the knitting
        u = -36 + i * 12
        line(d, c, [(X(u, 62), Y(62)), (X(u, 104), Y(104))], w=1.4 * s, fill=T((204, 192, 166)))


CHX, CHZ = -1.55, 3.72


def _chair(P, d, c, L, kw):
    w_, x, z = .22, CHX, CHZ
    col = (138, 92, 58)
    bz = z + .2
    parts = []
    for xx in (x - w_, x + w_):
        parts.append((P.depth(xx, .5, bz), lambda xx=xx: _box(P, d, c, L, xx - .022, 0, bz - .022, xx + .022, 1.02, bz + .022, col, w=1.5)))
        parts.append((P.depth(xx, .2, z - .2), lambda xx=xx: _box(P, d, c, L, xx - .022, 0, z - .222, xx + .022, .44, z - .178, col, w=1.5)))
    parts.append((P.depth(x, .46, z) - .1, lambda: _box(P, d, c, L, x - .25, .43, z - .24, x + .25, .47, z + .22, shade(col, 1.12), w=1.6)))
    parts.append((P.depth(x, .9, bz) - (.02 if P.pos[2] < bz else .02), lambda: [_box(P, d, c, L, x - w_, y0, bz - .012, x + w_, y0 + .1, bz + .012, shade(col, 1.06), w=1.4) for y0 in (.62, .78, .92)]))
    for _, fn in sorted(parts, key=lambda q: -q[0]):
        fn()
    sw = kw.get("sweater")
    if sw and sw.get("k", 0.0) <= 0 and sw.get("on", 1):
        (sx, sy), k = P.place(x, bz - (.03 if P.pos[2] < bz else -.03), Y=1.05)
        sweater(d, c, sx, sy, k * .92, L.mul(x, .9, bz))
        if sw.get("note"):  # her note pinned to it
            m = L.mul(x, .9, bz)
            poly(d, c, [(sx - 20 * k, sy + 52 * k), (sx + 18 * k, sy + 49 * k), (sx + 21 * k, sy + 82 * k), (sx - 18 * k, sy + 85 * k)], tuple(int(min(255, a * b)) for a, b in zip((250, 240, 200), m)), w=2 * k)
            for j in range(3):
                line(d, c, [(sx - 13 * k, sy + (60 + j * 7) * k), (sx + 13 * k, sy + (58 + j * 7) * k)], w=1.6 * k, fill=(80, 70, 80))


def _stove(P, d, c, L, kw):
    x0, x1, z0, z1 = X0 + .1, X0 + .78, 1.15, 1.85
    iron = (74, 76, 86)
    for xx in (x0 + .06, x1 - .06):
        for zz in (z0 + .06, z1 - .06):
            _box(P, d, c, L, xx - .03, 0, zz - .03, xx + .03, .16, zz + .03, iron, w=1.2)
    _box(P, d, c, L, x0, .16, z0, x1, .92, z1, iron, w=1.8)
    _box(P, d, c, L, x0 - .04, .92, z0 - .04, x1 + .04, .98, z1 + .04, shade(iron, 1.15), w=1.6)
    zm = (z0 + z1) / 2
    if P.pos[0] > x1:
        x = x1 + .006
        _q(P, d, c, L, [(x, .32, z0 + .1), (x, .32, z1 - .1), (x, .74, z1 - .1), (x, .74, z0 + .1)], shade(iron, 1.25), w=1.8)
        _q(P, d, c, None, [(x + .004, .4, z0 + .17), (x + .004, .4, z1 - .17), (x + .004, .66, z1 - .17), (x + .004, .66, z0 + .17)], (10, 10, 13), w=1.6)
        for j in range(4):  # cold bars, grey ash behind them
            zz = z0 + .22 + j * .087
            P.seg(d, c, (x + .008, .4, zz), (x + .008, .66, zz), w=max(2, P.F * .014 / max(.4, P.depth(x, .5, zz))), fill=L.tone(shade(iron, 1.4), x, .5, zz))
        g = [(x + .006, .4, z0 + .18), (x + .006, .4, z1 - .18), (x + .006, .455, z1 - .26), (x + .006, .47, zm), (x + .006, .45, z0 + .26)]
        _q(P, d, c, L, g, (150, 148, 150), w=0)
        q = (x + .02, .55, z1 - .13)
        if P.depth(*q) > .2:
            circ(d, c, *P.p(*q), P.F * .022 / P.depth(*q), fill=(196, 170, 110), w=1.3)
    xp, zp = X0 + .3, zm
    _box(P, d, c, L, xp - .07, .98, zp - .07, xp + .07, CEIL, zp + .07, iron, w=1.6)


TX, TZ = 1.35, 1.75


def _table(P, d, c, L, kw, t):
    w_, dz, y = .42, .34, .72
    for xx in (TX - w_ + .05, TX + w_ - .05):
        for zz in (TZ + dz - .05, TZ - dz + .05):
            _box(P, d, c, L, xx - .025, 0, zz - .025, xx + .025, y, zz + .025, (120, 80, 52), w=1.4)
    _box(P, d, c, L, TX - w_, y, TZ - dz, TX + w_, y + .045, TZ + dz, (164, 112, 72), w=1.8)
    # the glass of water: rings run over it when the house hums
    gx, gz, r = TX - .08, TZ - .05, .042
    y0, y1, yw = y + .046, y + .186, y + .13
    if P.depth(gx, y0, gz) > .2 and P.pos[1] > y:
        def ring(rr, yy, n=22):
            return [P.p(gx + math.cos(a) * rr, yy, gz + math.sin(a) * rr) for a in [i / n * 2 * math.pi for i in range(n)]]
        k = P.F / P.depth(gx, y1, gz)
        j = math.sin(t * 70) * .0016 * kw.get("ripple", 0.0) * k
        lo, hi, wa = ring(r * .82, y0), ring(r, y1), ring(r * .94, yw)
        lx = lambda q: (min(p[0] for p in q) + j, max(p[0] for p in q) + j)
        ym = lambda q: sum(p[1] for p in q) / len(q)
        glow(d, c, ring(r * 1.5, y0 - .001), col=(30, 16, 10), alpha=.35, blur=3)
        poly(d, c, [(lx(lo)[0], ym(lo)), (lx(wa)[0], ym(wa)), (lx(wa)[1], ym(wa)), (lx(lo)[1], ym(lo))], (120, 150, 172), w=0)
        poly(d, c, [(p[0] + j, p[1]) for p in lo], (104, 134, 158), w=1.5, outline=(200, 214, 226))
        poly(d, c, [(p[0] + j, p[1]) for p in wa], (176, 204, 222), w=1.5, outline=(230, 240, 248))
        rk = kw.get("ripple", 0.0)
        if rk > 0:
            for m in range(4):
                u = (t * 1.6 + m / 4) % 1.0
                g = ring(r * .94 * (1 - u * .94) + .001, yw)
                poly(d, c, [(p[0] + j, p[1] - math.sin(u * 9) * .001 * k) for p in g], None, outline=mix((176, 204, 222), (60, 92, 124) if m % 2 else (255, 255, 255), rk * (1 - abs(u - .5))), w=max(1.4, .0026 * k))
        poly(d, c, [(p[0] + j, p[1]) for p in hi], None, w=max(1.6, .003 * k), outline=(236, 244, 250))
        for q in (0, 1):
            line(d, c, [(lx(lo)[q], ym(lo)), (lx(hi)[q], ym(hi))], w=max(1.6, .003 * k), fill=(226, 236, 244))
        line(d, c, [(lx(hi)[0] + .02 * k, ym(hi) + .02 * k), (lx(lo)[0] + .018 * k, ym(lo) - .02 * k)], w=max(1.4, .004 * k), fill=(250, 252, 255))


def _armchair(P, d, c, L, kw):
    x0, x1, z0, z1 = 1.75, X1 - .08, 2.5, 3.4
    col = (96, 60, 84)
    fs = [(P.depth(x1 - .1, .6, 2.95), lambda: _box(P, d, c, L, x1 - .22, .1, z0, x1, 1.15, z1, col, w=1.8)),
          (P.depth((x0 + x1) / 2, .3, 2.95), lambda: _box(P, d, c, L, x0, .1, z0 + .14, x1 - .2, .5, z1 - .14, shade(col, 1.2), w=1.8)),
          (P.depth((x0 + x1) / 2, .4, z0 + .07), lambda: _box(P, d, c, L, x0, .1, z0, x1 - .1, .7, z0 + .15, shade(col, 1.08), w=1.8)),
          (P.depth((x0 + x1) / 2, .4, z1 - .07), lambda: _box(P, d, c, L, x0, .1, z1 - .15, x1 - .1, .7, z1, shade(col, 1.08), w=1.8))]
    for _, f in sorted(fs, key=lambda q: -q[0]):
        f()


def _tree(P, d, c, L, kw, t):
    x, z = 2.15, .62
    if P.depth(x, .9, z) < .4:
        return
    (sx, sy), k = P.place(x, z)
    rect(d, c, sx - 24 * k, sy - 40 * k, sx + 24 * k, sy, fill=L.tone((150, 60, 50), x, .2, z), w=2)
    for j in range(4):
        w_, y0 = 88 - j * 19, 40 + j * 58
        poly(d, c, [(sx - w_ * k, sy - y0 * k), (sx, sy - (y0 + 104) * k), (sx + w_ * k, sy - y0 * k)], L.tone((40, 92, 62), x, 1, z), w=2)
        for i in range(4 - j if j < 3 else 1):
            q = (i + .5) / (4 - j if j < 3 else 1) * 2 - 1
            bx, by = sx + q * w_ * .8 * k, sy - (y0 + 8) * k
            col = ((255, 196, 80), (250, 90, 70), (120, 190, 255))[(i + j) % 3]
            glow(d, c, circle=(bx, by, 14 * k), col=col, alpha=.3, blur=6 * k)
            circ(d, c, bx, by, 5.5 * k, fill=col, w=1.4)
    pts = [(sx + math.cos(-math.pi / 2 + j * math.pi / 5) * (15 if j % 2 == 0 else 6) * k, sy - 322 * k + math.sin(-math.pi / 2 + j * math.pi / 5) * (15 if j % 2 == 0 else 6) * k) for j in range(10)]
    poly(d, c, pts, (255, 220, 110), w=1.6)


def _lamp(P, d, c, L, kw, t):
    q = (0, 2.05, 2.2)
    if P.depth(*q) < .5 or kw.get("nolamp"):
        return
    k = P.F / P.depth(*q) / 200
    sx, sy = P.p(*q)
    sw = math.sin(t * 1.2) * 3 * k * kw.get("ripple", 0.0)
    line(d, c, [P.p(0, CEIL, 2.2), (sx + sw, sy - 20 * k)], w=2.4, fill=(30, 26, 26))
    on = kw.get("lamp", 1.0)
    poly(d, c, [(sx + sw - 12 * k, sy - 24 * k), (sx + sw + 12 * k, sy - 24 * k), (sx + sw + 34 * k, sy + 6 * k), (sx + sw - 34 * k, sy + 6 * k)], mix((90, 60, 44), (236, 160, 84), on), w=2)
    if on > .1:
        ell(d, c, sx + sw, sy + 7 * k, 14 * k, 6 * k, fill=(255, 240, 200), w=0)
        glow(d, c, circle=(sx + sw, sy + 10 * k, 120 * k), col=(255, 206, 130), alpha=.2 * on * max(0.0, min(1.0, (P.depth(*q) - .6) / 1.2)), blur=50 * k)


def _fur_wall(P, d, c, L, t, kw):
    """The black flank right outside the front wall. mass = x of its front edge; everything left of it is fur."""
    m = kw.get("mass", -4.0)
    if m <= -3.99:
        return
    z = Z1 + .28
    pr = kw.get("purr", 1.0)
    tr = math.sin(t * 75) * .004 * pr + math.sin(t * 1.5) * .02
    x0 = -3.6
    pts = [(x0, -.1), (x0, 2.9)]
    n = 26
    edge = [(m + .22 * math.sin(i * .5) - .55 * (i / n) ** 2, 2.9 - 3.0 * i / n) for i in range(n + 1)]
    lum = L.mul((x0 + min(m, 3.6)) / 2, 1.4, z)
    base = tuple(int(a * (.7 + .5 * lum[1])) for a in FUR)
    sp = [P.p(min(3.8, x), y, z) for x, y in pts + edge]
    furry(d, c, sp, base, P.F * .05 / max(.4, P.depth(0, 1.4, z)), 16, seed=3, outline=(4, 4, 8), w=3)
    sl = kw.get("slide", 0.0)
    fl = kw.get("flash")
    k = P.F / max(.3, P.depth(-1.55, 1.5, z))
    dx, dy = .06, .066
    rows = int(2.2 / dy)
    for r in range(rows):  # rows of overlapping tufts, from the bottom up: they travel with the body and rise and fall as it breathes
        y = .75 + r * dy + tr
        if y > 2.35:
            break
        for (wx0, wx1) in ((WA[0] - .15, WA[1] + .2), (WB[0] - .15, WB[1] + .2)):
            i0, i1 = int(math.floor((wx0 - sl) / dx)), int(math.ceil((wx1 - sl) / dx))
            for i in range(i0, i1 + 1):
                h1, h2, h3 = _h(i * 57 + r, 1), _h(i * 57 + r, 2), _h(i * 57 + r, 3)
                x = i * dx + sl + (.5 * dx if r % 2 else 0) + (h1 - .5) * .03
                if x > m - .12 - .45 * ((2.9 - y) / 2.9) ** 2:
                    continue
                ln = .15 + .09 * h2
                an = math.radians(-62 + 22 * math.sin(x * 1.1 + y) + (h3 - .5) * 26)
                tip = P.p(x - math.cos(an) * ln, y + math.sin(an) * ln + .01 * math.sin(t * 1.5 + x), z - .01)
                l_, r_ = P.p(x - .042, y, z - .01), P.p(x + .042, y + .012, z - .01)
                col = mix(FUR, FUR_L, .1 + .5 * h3)
                if fl:
                    q = max(0.0, 1 - ((x - fl[0]) ** 2 + (y - fl[1]) ** 2) / (.5 * .5))
                    col = mix(col, mix((70, 72, 92), (150, 152, 172), h3), q ** .7 * fl[3])
                poly(d, c, [l_, r_, tip], col, outline=shade(col, .45), w=max(1.0, .004 * k))


def _win_eye(P, d, c, t, kw):
    e = kw.get("eye")
    if not e:
        return
    q = (-1.575, 1.5, Z1 + .2)
    if P.depth(*q) < .1:
        return
    k = P.F / P.depth(*q)
    sx, sy = P.p(*q)
    o = e.get("open", 1.0)
    if o > .05:
        glow(d, c, circle=(sx, sy, .8 * k), col=(100, 220, 90), alpha=.25 * o, blur=.3 * k)
    cat_eye(d, c, sx, sy, .58 * k, pupil=e.get("pupil", 0.0), open_=o, look=e.get("look", 0.0), looky=e.get("looky", 0.0), t=t)


GAP = (-1.5, 1.12, Z1)


def _toe(P, d, c, L, u, part, hook=0.0):
    """Its long black toe with one claw, reaching in through the open window from the right. u = how far in (0..1); below 0 it is
    still / again outside. part "out" is drawn before the wall (the window clips it), part "in" over the room."""
    gx, gy, gz = GAP
    inside_ = u > 0
    if part == "in" and not inside_:
        return
    v = min(0.0, u)
    # the leg lies outside along the wall, turns in at the window
    root = (gx + 2.4, gy + .55, gz + .5 - v)
    bend = (gx + .85 - .5 * v, gy + .34, gz + .2 - v)
    tip = (lerp(gx + .2, CHX + .06, max(0, u)) - .5 * v, lerp(gy + .16, 1.22, max(0, u)), lerp(gz + .03, CHZ + .24, max(0, u)) - v)
    if min(P.depth(*q) for q in (root, bend, tip)) < .1:
        return
    m = L.mul(*tip)
    col = tuple(int(min(255, q * (.9 + .8 * w))) for q, w in zip((26, 27, 37), m))
    A, B, T = P.p(*root), P.p(*bend), P.p(*tip)
    kA, kB, kT = (P.F / P.depth(*q) for q in (root, bend, tip))

    def tube(p, q, rp, rq, seed):  # draws on d (which "in" swaps for a layer)
        an = math.atan2(q[1] - p[1], q[0] - p[0])
        nx, ny = -math.sin(an), math.cos(an)
        n = 7
        left = [(lerp(p[0], q[0], i / n) + nx * lerp(rp, rq, i / n), lerp(p[1], q[1], i / n) + ny * lerp(rp, rq, i / n)) for i in range(n + 1)]
        cap = [(q[0] + math.cos(an + math.pi / 2 - j * math.pi / 6) * rq, q[1] + math.sin(an + math.pi / 2 - j * math.pi / 6) * rq) for j in range(1, 6)]
        cap0 = [(p[0] + math.cos(an - math.pi / 2 - j * math.pi / 6) * rp, p[1] + math.sin(an - math.pi / 2 - j * math.pi / 6) * rp) for j in range(1, 6)]
        right = [(lerp(p[0], q[0], i / n) - nx * lerp(rp, rq, i / n), lerp(p[1], q[1], i / n) - ny * lerp(rp, rq, i / n)) for i in range(n, -1, -1)]
        furry(d, c, left + cap + right + cap0, col, rq * .22, max(5, rq * .36), seed=seed, outline=(4, 4, 8), w=2.6)
        for i in range(16):
            uu, vv = _h(i, seed), _h(i, seed + 1) * 1.5 - .75
            r = lerp(rp, rq, uu)
            px, py = lerp(p[0], q[0], uu) + nx * vv * r, lerp(p[1], q[1], uu) + ny * vv * r
            line(d, c, [(px, py), (px + math.cos(an + vv * .3) * rq * .7, py + math.sin(an + vv * .3) * rq * .7)], w=max(1.3, rq * .07), fill=shade(col, 1.9), round_caps=False)
    if part == "out":
        tube(A, B, .3 * kA, .17 * kB, 21)
        if inside_:
            return
    k = kT
    # the claw first (it grows out from under the fur)
    n, L_ = 12, .36 * k
    an0 = math.radians(158 - 8 * hook)
    up, lo = [], []
    x_, y_ = T[0] - .04 * k, T[1] + .0 * k
    for i in range(n + 1):
        w_ = i / n
        an = an0 - w_ * math.radians(92)
        wd = .045 * k * (1 - w_) ** .8
        up.append((x_ + math.sin(an) * wd, y_ - math.cos(an) * wd)); lo.append((x_ - math.sin(an) * wd, y_ + math.cos(an) * wd))
        x_ += math.cos(an) * L_ / n; y_ += math.sin(an) * L_ / n
    poly(d, c, up + lo[::-1], tuple(int(min(255, q * (w_ * .6 + .45))) for q, w_ in zip(CLAW, m)), w=3)
    line(d, c, lo[1:-3], w=max(1.2, .008 * k), fill=(255, 250, 232))
    if part == "in":  # beyond the window frame it is outside: the wall hides it
        from PIL import Image, ImageDraw
        img, dd = d._image, d
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        d = ImageDraw.Draw(lay)
        tube(B, T, .165 * kB, .105 * kT, 22)
        X = int(max(0, c.p(*P.p(WA[1], tip[1] + .1, Z1))[0]))
        if X > 0:
            pt = lay.crop((0, 0, X, img.size[1]))
            img.paste(pt, (0, 0), pt)
        return
    tube(B, T, .165 * kB, .105 * kT, 22)


def _dragged(P, d, c, L, k):
    """Where the sweater is while the claw pulls it out: (x, y, z, bunch)."""
    u = min(1.0, k / .6)
    if u < 1:
        e = u * u * (3 - 2 * u)
        return lerp(CHX, GAP[0], e), lerp(1.05, 1.42, e), lerp(CHZ + .17, Z1 - .02, e), .42 * e
    v = (k - .6) / .4
    return GAP[0] + .9 * v * v, 1.42 + .12 * v, Z1 + .02 + .45 * v, .42


def cottage(d, c, t=0.0, _cast=(), **kw):
    P = ycam(kw)
    Li, Lo = in_light(kw), out_light(kw)
    ins = P.pos[2] < Z1 and inside(*P.pos)
    _sky(P, d, c, t, kw)
    if P.f[2] > -.3:
        _hills(P, d, c, Lo, kw, 1)
    if P.f[2] < .3:
        _hills(P, d, c, Lo, kw, -1)
    _yard(P, d, c, Lo, kw)
    C = kw.get("cat")
    sw = kw.get("sweater")
    out_items = []
    if not ins:
        if kw.get("mound"):
            _mound(P, d, c, Lo)
        balls = _spine() if C else []
        behind = [b for b in balls if P.depth(b[0], 1.5, b[1]) > P.depth(0, 1.5, 2.2)]
        front = [b for b in balls if b not in behind]
        if C:
            _cat_group(P, d, c, t, C, behind, kw)
        # inside of the cabin seen through its openings
        if P.pos[2] > Z1:
            _shell(P, d, c, Li, kw, from_out=True)
            its = [(P.depth(X0 + .4, .5, 1.5), lambda: _stove(P, d, c, Li, kw)), (P.depth(CHX, .5, CHZ), lambda: _chair(P, d, c, Li, kw)),
                   (P.depth(2.15, 1, .62), lambda: _tree(P, d, c, Li, kw, t)), (P.depth(TX, .5, TZ), lambda: _table(P, d, c, Li, kw, t)),
                   (P.depth(0, 2, 2.2), lambda: _lamp(P, d, c, Li, kw, t)), (P.depth(2.2, .5, 2.95), lambda: _armchair(P, d, c, Li, kw))]
            its += [(P.depth(x, y + .9, z), fn) for x, y, z, fn in _cast if inside(x, y, z)]
            if kw.get("door", 0) > .02:
                its.append((P.depth(.45, 1, Z1 - .5), lambda: _door(P, d, c, Li, kw)))
            for _, fn in sorted(its, key=lambda q: -q[0]):
                fn()
        _outer(P, d, c, Lo, kw)
        if P.pos[2] > Z1:
            if kw.get("door", 0) <= .02:
                _door(P, d, c, Lo, kw)
            _step(P, d, c, Lo, kw)
            for win in (WA, WB):  # warm light falls on the snow
                if kw.get("lamp", 1) > .2 and not kw.get("day") and not C:
                    g = [(win[0], .01, Z1 + .3), (win[1], .01, Z1 + .3), (win[1] + .5, .01, Z1 + 2.6), (win[0] - .5, .01, Z1 + 2.6)]
                    if all(P.depth(*q) > .2 for q in g):
                        glow(d, c, [P.p(*q) for q in g], col=(255, 200, 120), alpha=.2, blur=P.F * .2 / P.depth(0, 0, Z1 + 1))
        items = []
        _boots(P, d, c, Lo, kw, items)
        for x, y, z, fn in _cast:
            if not inside(x, y, z):
                def go(x=x, y=y, z=z, fn=fn):
                    dep = P.depth(x, y, z)
                    if dep > .5:
                        glow(d, c, [P.p(x + math.cos(a) * .34, y + .004, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]], col=(60, 74, 112), alpha=.4, blur=P.F * .03 / dep)
                    fn()
                items.append((P.depth(x, y + .9, z), go))
        for _, fn in sorted(items, key=lambda q: -q[0]):
            fn()
        if C:
            _cat_group(P, d, c, t, C, front, kw)
            _cat_tail(P, d, c, t, C)
            _cat_neck(P, d, c, t, C)
            _cat_head(P, d, c, t, C)
        _flakes(P, d, c, Lo, t, kw)
        return
    # ---- camera inside
    if kw.get("mass", -4) < 3 and P.f[2] > -.2:
        if kw.get("door", 0) > 0:
            _step(P, d, c, Lo, kw)
            its = []
            _boots(P, d, c, Lo, dict(kw, boots=[b for b in kw.get("boots", []) if b[1] > Z1]), its)
            for _, fn in sorted(its, key=lambda q: -q[0]):
                fn()
        _flakes(P, d, c, Lo, t, kw)
    if P.f[2] > -.2:
        _fur_wall(P, d, c, Lo, t, kw)
        _win_eye(P, d, c, t, kw)
        if sw and sw.get("k", 0) >= .6 and sw["k"] < 1:
            x, y, z, b = _dragged(P, d, c, Li, sw["k"])
            (sx, sy), k = P.place(x, z, Y=y)
            sweater(d, c, sx, sy, k * .92, Li.mul(x, y, z), bunch=b)
        if kw.get("claw", -1) > -1 and "claw" in kw:
            _toe(P, d, c, Li, kw["claw"], "out", hook=1.0 if sw and sw.get("k", 0) > 0 else 0.0)
    _shell(P, d, c, Li, kw)
    if P.f[2] > -.2:
        for win in (WA, WB):  # faint reflection in the glass
            if kw.get("mass", -4) > 0 and P.depth(win[0], 1.5, Z1) > .5:
                glow(d, c, [P.p(win[0] + .1, win[3], Z1), P.p(win[0] + .4, win[3], Z1), P.p(win[0] + .15, win[2], Z1), P.p(win[0] + .02, win[2], Z1)], col=(255, 220, 170), alpha=.05, blur=3)
    items = [(P.depth(X0 + .4, .5, 1.5), lambda: _stove(P, d, c, Li, kw)), (P.depth(CHX, .5, CHZ), lambda: _chair(P, d, c, Li, kw)),
             (P.depth(2.15, 1, .62), lambda: _tree(P, d, c, Li, kw, t)), (P.depth(TX, .5, TZ), lambda: _table(P, d, c, Li, kw, t)),
             (P.depth(0, 2, 2.2), lambda: _lamp(P, d, c, Li, kw, t)), (P.depth(2.2, .5, 2.95), lambda: _armchair(P, d, c, Li, kw)),
             (P.depth(0, 1, Z1 - .02 - .45 * kw.get("door", 0)), lambda: _door(P, d, c, Li, kw))]
    if kw.get("burst", 0.0) > 0:
        items.append((P.depth(0, 1, Z1 - .02) - .03, lambda: _hole(P, d, c, kw["burst"])))
    cl = kw.get("claw", 0.0)
    if cl > 0:
        def clfn():
            sk = sw.get("k", 0) if sw else 0
            if sw and 0 < sk < .6:
                x, y, z, b = _dragged(P, d, c, Li, sk)
                (sx, sy), k = P.place(x, z, Y=y)
                sweater(d, c, sx, sy, k * .92, Li.mul(x, y, z), bunch=b, swing=.25 * math.sin(t * 9))
            _toe(P, d, c, Li, cl, "in", hook=1.0 if sk > 0 else 0.0)
        items.append((P.depth(CHX, .9, CHZ + .2) - .3, clfn))
    ib = []
    _boots(P, d, c, Li, dict(kw, boots=[b for b in kw.get("boots") or [] if b[1] < Z1]), ib)
    items += ib
    for x, y, z, fn in _cast:
        def go(x=x, y=y, z=z, fn=fn):
            dep = P.depth(x, y, z)
            if dep > .5 and z < Z1:
                glow(d, c, [P.p(x + math.cos(a) * .34, y + .012, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]], col=(24, 14, 14), alpha=.4, blur=P.F * .03 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda q: -q[0]):
        fn()


def big_paw(d, c, x, y, s, claws=1.0, t=0.0, root=None):
    """The underside of its paw coming at the lens: fur, dark pads, five hooked claws."""
    if root:
        dx, dy = x - root[0], y - root[1]
        ln = math.hypot(dx, dy) + 1e-6
        nx, ny = (-dy / ln, dx / ln) if ln > 5 else (1.0, 0.0)
        arm = [(x - nx * 175 * s, y - ny * 175 * s), (x + nx * 175 * s, y + ny * 175 * s), (root[0] + nx * 60, root[1] + ny * 60), (root[0] - nx * 60, root[1] - ny * 60)]
        furry(d, c, arm, FUR, 20 * s, 34 * s, seed=2, outline=(3, 3, 6), w=6)
    toes = [(-205, 60, 82), (-92, 172, 92), (52, 190, 94), (178, 96, 84)]
    for i, (tx, ty, r) in enumerate(toes):  # claws behind the toes, curving out towards us
        if claws <= 0:
            continue
        bx, by = x + tx * s, y + (ty + 30) * s
        a = math.atan2(ty + 60, tx) if tx else math.pi / 2
        a = lerp(math.pi / 2, a, .55)
        n, L_ = 10, 250 * s * claws
        up, lo, px, py = [], [], bx, by
        for j in range(n + 1):
            v = j / n
            an = a + (.5 if tx < 0 else -.5) * v
            wd = 27 * s * (1 - v) ** .75
            up.append((px - math.sin(an) * wd, py + math.cos(an) * wd)); lo.append((px + math.sin(an) * wd, py - math.cos(an) * wd))
            px += math.cos(an) * L_ / n; py += math.sin(an) * L_ / n
        poly(d, c, up + lo[::-1], CLAW, w=6)
        line(d, c, lo[1:-3], w=5 * s, fill=(255, 250, 236))
    ring = [(x + math.cos(a) * 235 * s, y + math.sin(a) * 175 * s) for a in [i / 26 * 2 * math.pi for i in range(26)]]
    furry(d, c, ring, FUR, 18 * s, 30 * s, seed=7, outline=(3, 3, 6), w=6)
    for i, (tx, ty, r) in enumerate(toes):
        g = [(x + tx * s + math.cos(a) * r * s, y + ty * s + math.sin(a) * r * 1.05 * s) for a in [q / 20 * 2 * math.pi for q in range(20)]]
        furry(d, c, g, (22, 23, 32), 12 * s, 24 * s, seed=11 + i, outline=(3, 3, 6), w=5)
        ell(d, c, x + tx * s, y + (ty + 8) * s, 46 * s, 54 * s, fill=(60, 44, 54), w=5)
        ell(d, c, x + (tx - 12) * s, y + (ty - 14) * s, 15 * s, 18 * s, fill=(82, 64, 76), w=0)
    pad = [(-120, 20), (-96, -62), (-30, -98), (30, -98), (96, -62), (120, 20), (74, 58), (28, 40), (0, 54), (-28, 40), (-74, 58)]
    poly(d, c, [(x + a * s, y + (b - 12) * s) for a, b in pad], (60, 44, 54), w=6)
    ell(d, c, x - 36 * s, y - 62 * s, 34 * s, 17 * s, fill=(82, 64, 76), w=0)


def _hole(P, d, c, b):
    sx, sy = P.p(-.9, 1.5, Z1)
    # the hole it makes in the wall
    R = 90 + 420 * min(1.0, b * 2.2)
    hole = [(sx + math.cos(a) * R * (.8 + .5 * _h(i, 3)), sy + math.sin(a) * R * (.8 + .5 * _h(i, 4))) for i, a in enumerate([j / 22 * 2 * math.pi for j in range(22)])]
    top, bot, lf, rt = P.p(0, CEIL, Z1)[1] + 3, P.p(0, 0, Z1)[1] - 5, P.p(X0, 1, Z1)[0] + 6, P.p(X1, 1, Z1)[0] - 6
    hole = [(min(rt - 14 * _h(i, 7), max(lf + 14 * _h(i, 8), x)), min(bot - 10 * _h(i, 5), max(top + 10 * _h(i, 6), y))) for i, (x, y) in enumerate(hole)]  # only the wall breaks
    poly(d, c, hole, (8, 9, 14), outline=(226, 176, 120), w=8)


def cottage_top(d, c, t=0.0, **kw):
    b = kw.get("burst", 0.0)
    if b <= 0:
        return
    P = ycam(kw)
    q = (-.9, 1.5, Z1)
    sx, sy = P.p(*q)
    u = b
    for i in range(34):  # planks and glass fly at us
        a = _h(i, 11) * 2 * math.pi
        dist = (120 + 900 * _h(i, 12)) * (u ** .7) * 1.2
        x, y = sx + math.cos(a) * dist, sy + math.sin(a) * dist + 260 * u * u
        an, ln = _h(i, 13) * 6 + t * (3 + 5 * _h(i, 14)), (24 + 70 * _h(i, 15)) * (.6 + 1.2 * u)
        wd = ln * (.18 if i % 3 else .6)
        ca, sa = math.cos(an), math.sin(an)
        poly(d, c, [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in ((-ln, -wd), (ln, -wd * .7), (ln * .9, wd), (-ln * .92, wd * .8))],
             ((170, 118, 76), (196, 216, 232), (140, 96, 62))[i % 3], w=4)
    e = min(1.0, b)
    s = lerp(.24, 1.75, e ** 1.35)
    big_paw(d, c, lerp(sx, 372, e), lerp(sy, 500, e), s, root=(sx, sy), claws=min(1.0, .45 + b), t=t)


# ------------------------------------------------------------------ the eye, close
def cateye(d, c, t=0.0, pupil=0.0, lid=0.0, refl=1.0, tr=0.0, look=0.0, **kw):
    j = math.sin(t * 75) * 1.5 * tr
    rect(d, c, -900, -900, W + 900, H + 900, fill=(9, 9, 14), w=0)
    cx, cy, R = 360 + j, 640, 372
    for i in range(420):  # fur round the eye, combed away from it
        a = _h(i, 1) * 2 * math.pi
        r = 360 + 520 * _h(i, 2)
        x, y = cx + math.cos(a) * r * .95, cy + math.sin(a) * r * 1.0
        ln = 60 + 50 * _h(i, 3)
        a2 = a + (_h(i, 4) - .5) * .5
        line(d, c, [(x, y), (x + math.cos(a2) * ln, y + math.sin(a2) * ln)], w=3 + 4 * _h(i, 5), fill=mix((16, 17, 24), (58, 62, 86), _h(i, 6)), round_caps=False)
    cat_eye(d, c, cx, cy, R, pupil=pupil, open_=1 - lid, look=look, detail=2.0)
    if refl > 0 and lid < .3:  # Nico and the lit window, tiny, mirrored in it
        from PIL import Image, ImageDraw
        from . import characters as ch
        img = d._image
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        edge = lambda u, v: (360 + j + u * 78 * (1 + .14 * (1 - v * v)), 631 + v * 114 * (1 + .1 * (1 - u * u)))  # bulged by the round eye
        rim = [edge(-1 + i / 5, -1) for i in range(11)] + [edge(1, -1 + i / 5) for i in range(11)] + [edge(1 - i / 5, 1) for i in range(11)] + [edge(-1, 1 - i / 5) for i in range(11)]
        poly(ld, c, rim, (240, 206, 130, 255), outline=(60, 50, 30, 255), w=4)
        line(ld, c, [edge(0, -.98), edge(0, .98)], w=5, fill=(90, 70, 44, 255), round_caps=False)
        line(ld, c, [edge(-.98, -.05), edge(.98, -.05)], w=5, fill=(90, 70, 44, 255), round_caps=False)
        shd = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ch.nico(ImageDraw.Draw(shd), c, 360 + j, 742, t, s=.5, face=0, pose="scared", eyes="scared", mouth="o", shiver=True)
        r_, g_, b_, a_ = shd.split()  # he is a dim shape against the lamp light
        dim = Image.merge("RGBA", (r_.point(lambda v: int(v * .5)), g_.point(lambda v: int(v * .5)), b_.point(lambda v: int(v * .42)), a_))
        lay.paste(dim, (0, 0), dim)
        al = lay.split()[3].point(lambda v: int(v * .55 * refl))
        lay.putalpha(al)
        img.paste(lay, (0, 0), lay)


SETS = {"cottage": (cottage, None, cottage_top), "cateye": (cateye, None)}
WORLD = {"cottage": ycam}
LIGHTS = {"cottage": actor_light}
