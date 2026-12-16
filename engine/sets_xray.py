"""St. Jude's small X-ray room and the corridor outside (ep014 'Hold Still'): one 3D world, free camera.

World (metres): the room is X -2.7..2.7, Z 0..6, ceiling 2.75. Left: the X-ray table (x -1.75..-0.85, z 1.5..3.5)
with the tube head hanging over it. Back wall (z = 6): the light box with the film. In front of it on the right the
fluoroscope: a glass panel on two posts (x 0.15..1.75, z 4.2) that shows the bones of whoever stands behind it.
Right wall (x = 2.7): the door (z 1.5..2.5) with its small window; behind it the corridor (x 2.7..4.7).

Set `xroom`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lamp 0..1   ceiling lights       hall 0..1  light in the corridor      box 0..1  light box
  film        film on the light box: {"kind": "wrist", ...} (engine/xfilm.py)
  panel 0..1  the fluoroscope screen; bodies = [{"kind": "nico" | "doc", "wx", "wz", ...}] = the skeletons it shows
  tube        {"x", "z", "y"} offsets of the tube head; door 0..1; bolt 0..1
Set `xhall`: the corridor, looking along it: off = every lamp further than this z is dead.
Set `xfilm`: a film filling the picture (kind + its parameters, see xfilm.render); slide 0..1 = it slides in.
"""
import math
from PIL import Image
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow
from .proj import Proj
from . import props, xfilm

RX, RZ, RY = 2.7, 6.0, 2.75
WALL = (148, 176, 170)
TILE = (186, 206, 200)
FLOOR = (150, 158, 160)
CEIL = (190, 196, 192)
STEEL = (168, 176, 184)
DOORC = (196, 172, 130)
DOOR = (1.5, 2.5, 2.12)
DWIN = (1.66, 2.34, 1.16, 1.86)      # the door's window: z0, z1, y0, y1
PANEL = (0.15, 1.75, 0.42, 1.98, 4.2)  # x0, x1, y0, y1, z
BOX = (-1.9, -0.7, 1.15, 1.95)


def _look(pos, tgt):
    dx, dy, dz = tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]
    return -math.degrees(math.atan2(dy, math.hypot(dx, dz))), math.degrees(math.atan2(dx, dz))


def xcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 0.4))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 6.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


class Lamps:
    """Coloured light: ambient + point lamps. mul(x, y, z) is the colour factor at a point."""

    def __init__(self, amb, lamps):
        self.amb, self.lamps = amb, lamps

    def mul(self, x, y, z):
        r, g, b = self.amb
        for lx, ly, lz, k, col, rad in self.lamps:
            if k <= 0:
                continue
            d2 = (x - lx) ** 2 + (y - ly) ** 2 + (z - lz) ** 2
            q = k / (1 + d2 / (rad * rad)) ** 1.3
            r += q * col[0]; g += q * col[1]; b += q * col[2]
        return (min(1.12, r), min(1.12, g), min(1.12, b))

    def tone(self, col, x, y, z, k=1.0):
        m = self.mul(x, y, z)
        return tuple(max(0, min(255, int(a * b * k))) for a, b in zip(col, m))


def room_light(kw):
    lamp, hall, box, pan = kw.get("lamp", 1.0), kw.get("hall", 1.0), kw.get("box", 1.0), kw.get("panel", 0.0)
    amb = tuple(a + b * lamp for a, b in zip((.19, .23, .32), (.36, .36, .29)))
    L = [(0, 2.6, 1.7, .55 * lamp, (1, 1, .95), 2.2), (0, 2.6, 4.3, .55 * lamp, (1, 1, .95), 2.2),
         (-1.3, 1.55, 5.3, .62 * box, (.75, .95, 1.1), 1.1), (2.5, 1.6, 2.0, .34 * hall * (1 - lamp), (.8, 1.0, .8), .8),
         (.95, 1.2, 3.5, .55 * pan, (.55, .85, 1.1), 1.1), (.95, 1.2, 4.9, .4 * pan, (.55, .85, 1.1), .9),
         (kw.get("glowx", 0), kw.get("glowy", 1), kw.get("glowz", 2), kw.get("glowk", 0.0), (1, .95, .8), 1.0)]
    return Lamps(amb, L)


def room_actor_light(kw):
    L = room_light(kw)
    hall = Lamps((.2, .24, .24), [(3.6, 2.4, 2.0, .9 * kw.get("hall", 1.0), (.9, 1.05, .9), 2.0)])
    return lambda x, y, z: (hall if x > RX else L).mul(x, y, z)


# ------------------------------------------------------------------ helpers
def _grid(P, d, c, L, col, axis, pos, u0, u1, v0, v1, nu, nv, holes=(), pat=None, w=0):
    """A wall / floor in cells so that the light falls off along it. axis 'x' (u = z, v = y), 'z' (u = x, v = y),
    'y' (u = x, v = z). holes = (u0, u1, v0, v1) left open."""
    us = sorted({u0, u1, *[u0 + (u1 - u0) * i / nu for i in range(nu + 1)], *[h for q in holes for h in q[:2]]})
    vs = sorted({v0, v1, *[v0 + (v1 - v0) * i / nv for i in range(nv + 1)], *[h for q in holes for h in q[2:]]})

    def pt(u, v):
        return (pos, v, u) if axis == "x" else (u, v, pos) if axis == "z" else (u, pos, v)
    for a, b in zip(us, us[1:]):
        for g, h in zip(vs, vs[1:]):
            mu, mv = (a + b) / 2, (g + h) / 2
            if any(q[0] < mu < q[1] and q[2] < mv < q[3] for q in holes):
                continue
            cc = pat(mu, mv) if pat else col
            q = [pt(a, g), pt(b, g), pt(b, h), pt(a, h)]
            if all(P.depth(*z) < .06 for z in q):
                continue
            P.quad(d, c, q, L.tone(cc, *pt(mu, mv)), w=w)


def _q(P, d, c, L, pts, col, w=1.6, k=1.0, outline=OUT):
    n = len(pts)
    m = [sum(q[i] for q in pts) / n for i in range(3)]
    P.quad(d, c, pts, L.tone(col, *m, k=k) if L else col, w=w, outline=outline)


def _box(P, d, c, L, x0, y0, z0, x1, y1, z1, col, w=1.6):
    P.box(d, c, x0, y0, z0, x1, y1, z1, L.tone(col, (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), w=w)


def warp_film(d, c, P, pts, sub):
    """Paste a picture into a quad of the world (TL, TR, BR, BL)."""
    from .sets_cinema import _warp_paste
    if any(P.depth(*q) < .1 for q in pts):
        return
    _warp_paste(d._image, sub, [c.p(*P.p(*q)) for q in pts])


_FILM = {}


def _film_img(spec, t):
    """A film rendered once at a small size (films do not move) or live."""
    spec = dict(spec)
    kind = spec.pop("kind", "wrist")
    key = (kind, repr(sorted(spec.items())))
    if key not in _FILM:
        if len(_FILM) > 24:
            _FILM.clear()
        _FILM[key] = xfilm.render(Cam(ss=.75), (540, 960), kind, 0.0, **spec)
    return _FILM[key]


# ------------------------------------------------------------------ the room
def _shell(P, d, c, t, L, kw):
    def floor(u, v):
        return FLOOR if (math.floor(u / .45) + math.floor(v / .45)) % 2 else shade(FLOOR, .93)
    _grid(P, d, c, L, FLOOR, "y", 0, -RX, RX, 0, RZ, 24, 28, pat=floor)
    _grid(P, d, c, L, CEIL, "y", RY, -RX, RX, 0, RZ, 18, 22)
    for zz in (1.7, 4.3):  # ceiling lamps
        lm = kw.get("lamp", 1.0)
        P.quad(d, c, [(-.7, RY - .01, zz - .16), (.7, RY - .01, zz - .16), (.7, RY - .01, zz + .16), (-.7, RY - .01, zz + .16)], mix((46, 54, 62), (250, 255, 246), lm), w=2)

    def wl(u, v):
        return TILE if v < 1.12 else WALL
    _grid(P, d, c, L, WALL, "z", RZ, -RX, RX, 0, RY, 24, 14, pat=wl)
    _grid(P, d, c, L, WALL, "z", 0, -RX, RX, 0, RY, 20, 12, pat=wl)
    _grid(P, d, c, L, shade(WALL, .92), "x", -RX, 0, RZ, 0, RY, 26, 13, pat=wl)
    _grid(P, d, c, L, shade(WALL, .92), "x", RX, 0, RZ, 0, RY, 26, 13, holes=[(DOOR[0], DOOR[1], 0, DOOR[2])], pat=wl)
    for a, b in (((-RX, 1.12, RZ), (RX, 1.12, RZ)), ((-RX, 1.12, 0), (-RX, 1.12, RZ)), ((RX, 1.12, 0), (RX, 1.12, DOOR[0])), ((RX, 1.12, DOOR[1]), (RX, 1.12, RZ)), ((-RX, 1.12, 0), (RX, 1.12, 0)),
                 ((-RX, 0, RZ), (-RX, RY, RZ)), ((RX, 0, RZ), (RX, RY, RZ)), ((-RX, 0, 0), (-RX, RY, 0)), ((RX, 0, 0), (RX, RY, 0)),
                 ((-RX, RY, RZ), (RX, RY, RZ)), ((-RX, RY, 0), (-RX, RY, RZ)), ((RX, RY, 0), (RX, RY, RZ)), ((-RX, 0, RZ), (RX, 0, RZ)), ((-RX, 0, 0), (-RX, 0, RZ)), ((RX, 0, 0), (RX, 0, DOOR[0])), ((RX, 0, DOOR[1]), (RX, 0, RZ))):
        P.seg(d, c, a, b, w=1.8, fill=(34, 44, 50))
    _box(P, d, c, L, RX - .03, 1.12, 2.63, RX, 1.3, 2.75, (236, 238, 232), w=1.6)  # light switch
    up = 1 if kw.get('lamp', 1.0) > .5 else -1
    P.seg(d, c, (RX - .035, 1.21, 2.69), (RX - .05, 1.21 + .04 * up, 2.69), w=4, fill=(70, 76, 80))
    _door(P, d, c, t, L, kw)
    # the light box on the back wall
    x0, x1, y0, y1 = BOX
    z = RZ - .06
    _box(P, d, c, L, x0 - .06, y0 - .06, z, x1 + .06, y1 + .06, RZ, (120, 128, 136), w=2)
    k = kw.get("box", 1.0)
    P.quad(d, c, [(x0, y0, z - .004), (x1, y0, z - .004), (x1, y1, z - .004), (x0, y1, z - .004)], mix((60, 70, 78), (226, 244, 250), k), w=1.5)
    if kw.get("film"):
        w_ = (y1 - y0) * 720 / 1280 * 1.06
        fx = x0 + .12
        sub = _film_img(kw["film"], t)
        if k < 1:
            sub = Image.blend(Image.new("RGB", sub.size, (8, 12, 18)), sub, max(0, k))
        warp_film(d, c, P, [(fx, y1 - .02, z - .01), (fx + w_, y1 - .02, z - .01), (fx + w_, y0 + .02, z - .01), (fx, y0 + .02, z - .01)], sub)
    if k > 0 and P.depth(-1.3, 1.5, z) > .5:
        g = [P.p(*q) for q in ((x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z))]
        glow(d, c, g, col=(170, 220, 245), alpha=.14 * k, blur=P.F * .25 / P.depth(-1.3, 1.5, z))
    # a counter with drawers under the box, a wall clock, a warning sign
    _box(P, d, c, L, -2.2, 0, 5.45, -.4, .88, RZ, (124, 146, 150), w=2)
    _box(P, d, c, L, -2.24, .88, 5.42, -.36, .93, RZ, (214, 218, 216), w=2)
    for i in range(3):
        _q(P, d, c, L, [(-2.14 + i * .58, .1, 5.445), (-1.62 + i * .58, .1, 5.445), (-1.62 + i * .58, .8, 5.445), (-2.14 + i * .58, .8, 5.445)], (138, 160, 164), w=1.5)
        P.seg(d, c, (-1.96 + i * .58, .7, 5.44), (-1.8 + i * .58, .7, 5.44), w=2.4, fill=(60, 70, 76))


def _door(P, d, c, t, L, kw):
    z0, z1, h = DOOR
    op = kw.get("door", 0.0)
    a = math.radians(84 * op)

    def D(zz, y, e=0.0):  # hinge at z1, opens into the corridor
        u = z1 - zz
        return (RX + .02 + u * math.sin(a) + e, y, z1 - u * math.cos(a))
    cc = DOORC
    w0, w1, g0, g1 = DWIN
    lap = .03 if op < .02 else 0.0  # the closed leaf laps over its frame: no slit
    for q in ([(z0 - lap, 0), (w0, 0), (w0, h), (z0 - lap, h)], [(w1, 0), (z1 + lap, 0), (z1 + lap, h), (w1, h)], [(w0, 0), (w1, 0), (w1, g0), (w0, g0)], [(w0, g1), (w1, g1), (w1, h), (w0, h)]):
        _q(P, d, c, L, [D(*p) for p in q], cc, w=0)
    _q(P, d, c, None, [D(z0, 0), D(z1, 0), D(z1, h), D(z0, h)], None, w=2.4)
    _q(P, d, c, L, [D(z0 + .06, .06, -.01), D(z1 - .06, .06, -.01), D(z1 - .06, .34, -.01), D(z0 + .06, .34, -.01)], STEEL, w=1.5)  # kick plate
    fr = [(w0 - .04, g0 - .04, w0, g1 + .04), (w1, g0 - .04, w1 + .04, g1 + .04), (w0, g1, w1, g1 + .04), (w0, g0 - .04, w1, g0)]
    for p0, q0, p1, q1 in fr:
        _q(P, d, c, L, [D(p0, q0, -.012), D(p1, q0, -.012), D(p1, q1, -.012), D(p0, q1, -.012)], shade(STEEL, .8), w=1.6)
    for k in range(1, 6):  # wire in the safety glass
        zz = w0 + (w1 - w0) * k / 6
        P.seg(d, c, D(zz, g0), D(zz, g1), w=.8, fill=(96, 112, 112))
    for k in range(1, 8):
        yy = g0 + (g1 - g0) * k / 8
        P.seg(d, c, D(w0, yy), D(w1, yy), w=.8, fill=(96, 112, 112))
    # lever handle + the bolt above it
    q = D(z0 + .1, 1.02, -.04)
    if P.depth(*q) > .15:
        r = P.F / P.depth(*q)
        sx, sy = P.p(*q)
        circ(d, c, sx, sy, .035 * r, fill=L.tone(STEEL, *q), w=1.6)
        hd = kw.get("handle", 0.0) * (.5 + .5 * math.sin(t * 13) if kw.get("rattle") else 1)
        e = D(z0 + .25, 1.02 - .07 * hd, -.05)
        P.seg(d, c, q, e, w=.042 * r, fill=OUT)
        P.seg(d, c, q, e, w=.028 * r, fill=L.tone(STEEL, *q, k=1.15))
        b = kw.get("bolt", 0.0)
        y_ = 1.2
        for za, zb, col in ((z0 + .05, z0 + .22, (96, 104, 112)),):
            _q(P, d, c, L, [D(za, y_ - .035, -.02), D(zb, y_ - .035, -.02), D(zb, y_ + .035, -.02), D(za, y_ + .035, -.02)], col, w=1.5)
        s0 = z0 + .09 - .12 * b
        _q(P, d, c, L, [D(s0, y_ - .014, -.04), D(s0 + .12, y_ - .014, -.04), D(s0 + .12, y_ + .014, -.04), D(s0, y_ + .014, -.04)], (220, 224, 230), w=1.4)
    # casing
    for za, zb, ya, yb in ((z0 - .09, z0, 0, h + .09), (z1, z1 + .09, 0, h + .09), (z0, z1, h, h + .09)):
        _q(P, d, c, L, [(RX - .01, ya, za), (RX - .01, ya, zb), (RX - .01, yb, zb), (RX - .01, yb, za)], (214, 218, 212), w=1.8)


def _hall_behind_door(P, d, c, kw):
    """The bit of corridor that shows through the door's window (and through the open door)."""
    k = kw.get("hall", 1.0)
    z0, z1 = -2.0, 6.5
    X = 4.7
    f = lambda col, q=1.0: tuple(int(v * (.16 + .84 * k) * q) for v in col)
    P.quad(d, c, [(X, 0, z0), (X, 0, z1), (X, 2.75, z1), (X, 2.75, z0)], f((150, 186, 160)), w=0)
    P.quad(d, c, [(X, 0, z0), (X, 0, z1), (X, 1.0, z1), (X, 1.0, z0)], f((120, 156, 136)), w=0)
    P.seg(d, c, (X, 1.0, z0), (X, 1.0, z1), w=2, fill=f((70, 90, 80)))
    P.quad(d, c, [(RX, 0, z0), (X, 0, z0), (X, 0, z1), (RX, 0, z1)], f((140, 150, 146)), w=0)
    P.quad(d, c, [(RX, 2.75, z0), (X, 2.75, z0), (X, 2.75, z1), (RX, 2.75, z1)], f((190, 200, 190)), w=0)


def _table(P, d, c, L, kw):
    """The X-ray table with its film tray at the near end (that is where he laid his arm)."""
    x0, x1, z0, z1 = -1.75, -.85, 1.5, 3.5
    _box(P, d, c, L, -1.5, 0, 2.1, -1.1, .62, 2.9, (118, 128, 136), w=2)
    _box(P, d, c, L, x0, .62, z0, x1, .72, z1, STEEL, w=2)
    _box(P, d, c, L, x0 + .04, .72, z0 + .04, x1 - .04, .78, z1 - .04, (64, 84, 104), w=2)
    if kw.get("plate", 1):
        _box(P, d, c, L, -1.68, .78, 1.6, -1.3, .81, 2.04, (42, 46, 54), w=1.8)


def _tube(P, d, c, L, kw):
    """The X-ray tube head on its ceiling arm, with the square of light it throws down."""
    q = kw.get("tube") or {}
    x, z, y = -1.5 + q.get("x", 0.0), 1.82 + q.get("z", 0.0), 1.62 + q.get("y", 0.0)
    _box(P, d, c, L, x - .07, y + .3, z - .07, x + .07, RY, z + .07, (186, 192, 198), w=1.8)
    _box(P, d, c, L, x - .30, y + .06, z - .13, x + .30, y + .32, z + .13, (226, 230, 232), w=2)
    _box(P, d, c, L, x - .13, y - .1, z - .12, x + .13, y + .06, z + .12, (70, 78, 88), w=1.8)
    k = q.get("beam", 0.0)
    if k > 0:
        pts = [P.p(x - .06, y - .1, z), P.p(x + .06, y - .1, z), P.p(x + .24, .82, z), P.p(x - .24, .82, z)]
        glow(d, c, pts, col=(255, 246, 200), alpha=.28 * k, blur=6)


def _panel_back(P, d, c, L, kw):
    x0, x1, y0, y1, z = PANEL
    _box(P, d, c, L, x0 - .12, 0, z - .3, x1 + .12, .1, z + .3, (110, 118, 126), w=2)


def _panel(P, d, c, t, L, kw):
    """The fluoroscope's glass. Off: a smoked pane. On: the picture of what stands behind it, bone for bone in place."""
    x0, x1, y0, y1, z = PANEL
    for xa in (x0 - .1, x1 + .02):
        _box(P, d, c, L, xa, .1, z - .05, xa + .08, 2.12, z + .05, (190, 196, 202), w=1.8)
    quad = [(x0, y1, z), (x1, y1, z), (x1, y0, z), (x0, y0, z)]
    if any(P.depth(*q) < .12 for q in quad) and P.pos[2] > z:
        return
    on = kw.get("panel", 0.0)
    sp = [P.p(*q) for q in quad]
    if on <= .01:
        glow(d, c, sp, col=(16, 24, 34), alpha=.5)
    else:
        img = d._image
        bodies = []
        for b in kw.get("bodies", []):
            b = dict(b)
            if b["wz"] < z:  # he has stepped out in front of the glass
                continue
            (bx, by), k = P.place(b.pop("wx"), b.pop("wz"))
            s = k * b.pop("ws", 1.0)
            for key in ("hands",):
                if b.get(key):
                    b[key] = [(bx + q[0] * s, by + q[1] * s) for q in b[key]]
            if b.get("arm"):
                b["arm"] = (bx + b["arm"][0] * s, by + b["arm"][1] * s, b["arm"][2])
            bodies.append(dict(b, x=bx, y=by, s=s))
        pic = xfilm.render(c, img.size, "bodies", t, live=True, bodies=bodies)
        base = Image.new("RGB", img.size, (10, 16, 24))
        pic = Image.blend(base, pic, min(1.0, on))
        m = Image.new("L", img.size, 0)
        from PIL import ImageDraw
        ImageDraw.Draw(m).polygon([c.p(*q) for q in sp], fill=255)
        img.paste(pic, (0, 0), m)
        glow(d, c, sp, col=(150, 210, 240), alpha=.05 * on, blur=14)
    fr = .05
    for a, b, g, h in ((x0 - fr, x0, y0 - fr, y1 + fr), (x1, x1 + fr, y0 - fr, y1 + fr), (x0, x1, y1, y1 + fr), (x0, x1, y0 - fr, y0)):
        _q(P, d, c, L, [(a, g, z - .01), (b, g, z - .01), (b, h, z - .01), (a, h, z - .01)], (204, 210, 214), w=1.8)
    q = P.p(x1 + .025, y0 + .1, z - .015)
    circ(d, c, *q, P.F * .016 / P.depth(x1, y0, z), fill=(90, 255, 140) if on > .02 else (120, 50, 50), w=1.2)


def xroom(d, c, t=0.0, _cast=(), **kw):
    P = xcam(kw)
    L = room_light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 14, 18), w=0)
    inside, hall = [q for q in _cast if q[0] <= RX], [q for q in _cast if q[0] > RX]
    if P.f[0] > -.3:
        _hall_behind_door(P, d, c, kw)
        for q in sorted(hall, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
            q[3]()
    _shell(P, d, c, t, L, kw)
    items = [(P.depth(-1.3, .9, 2.5), lambda: _table(P, d, c, L, kw)), (P.depth(PANEL[0] * .5 + PANEL[1] * .5, .9, PANEL[4]) , lambda: (_panel_back(P, d, c, L, kw), _panel(P, d, c, t, L, kw)))]
    if abs(P.f[1]) < .9:
        items.append((P.depth(-1.5, .9, 1.82) - .02, lambda: _tube(P, d, c, L, kw)))

    def grounded(X, Y, Z, fn):
        def go():
            if abs(P.f[1]) < .9 and P.depth(X, Y, Z) > .4 and kw.get("shadows", 1):
                glow(d, c, [P.p(X + math.cos(a) * .34, Y + .004, Z + math.sin(a) * .2) for a in [i * math.pi / 8 for i in range(16)] if P.depth(X + math.cos(a) * .34, Y, Z + math.sin(a) * .2) > .2],
                     col=(6, 10, 14), alpha=.4, blur=P.F * .03 / P.depth(X, Y, Z))
            fn()
        return go
    items += [(P.depth(q[0], .9, q[2]), grounded(*q)) for q in inside]
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


# ------------------------------------------------------------------ the corridor
def hall_light(kw):
    off = kw.get("off", 99.0)
    soft = kw.get("soft", 1.2)
    lamps = []
    for i in range(9):
        z = 1.5 + i * 3.0
        k = max(0.0, min(1.0, (off - z) / soft + .5))
        lamps.append((0, 2.6, z, .85 * k, (.92, 1.05, .9), 1.55))
    return Lamps((.07, .09, .13), lamps)


def hall_actor_light(kw):
    L = hall_light(kw)
    return lambda x, y, z: L.mul(x, y, z)


def xhall(d, c, t=0.0, _cast=(), **kw):
    P = xcam(kw)
    L = hall_light(kw)
    off = kw.get("off", 99.0)
    X, Z1, Y1 = 1.25, 27.0, 2.75
    rect(d, c, -900, -900, W + 900, H + 900, fill=(5, 7, 12), w=0)

    def fl(u, v):
        return (150, 160, 158) if (math.floor(u / .5) + math.floor(v / .5)) % 2 else (138, 148, 146)
    _grid(P, d, c, L, FLOOR, "y", 0, -X, X, 0, Z1, 5, 108, pat=fl)
    _grid(P, d, c, L, CEIL, "y", Y1, -X, X, 0, Z1, 5, 81)
    for sx in (-1, 1):
        _grid(P, d, c, L, WALL, "x", sx * X, 0, Z1, 0, Y1, 100, 8, pat=lambda u, v: (112, 150, 136) if v < 1.0 else (164, 192, 176))
        P.seg(d, c, (sx * X, 1.0, 0), (sx * X, 1.0, Z1), w=2, fill=(40, 56, 54))
        P.seg(d, c, (sx * X, 0, 0), (sx * X, 0, Z1), w=2, fill=(24, 34, 36))
        P.seg(d, c, (sx * X, Y1, 0), (sx * X, Y1, Z1), w=2, fill=(24, 34, 36))
        for i in range(8):  # doors along the corridor
            z = 2.2 + i * 3.2 + (0 if sx < 0 else 1.5)
            xx = sx * (X - .012)
            _q(P, d, c, L, [(xx, 0, z), (xx, 0, z + 1.0), (xx, 2.1, z + 1.0), (xx, 2.1, z)], DOORC, w=2)
            _q(P, d, c, None, [(xx, 1.4, z + .35), (xx, 1.4, z + .65), (xx, 1.85, z + .65), (xx, 1.85, z + .35)], (14, 18, 24), w=1.6)
    _q(P, d, c, L, [(-X, 0, Z1), (X, 0, Z1), (X, Y1, Z1), (-X, Y1, Z1)], (120, 140, 130), w=2)
    for i in range(9):
        z = 1.5 + i * 3.0
        k = max(0.0, min(1.0, (off - z) / kw.get("soft", 1.2) + .5))
        P.quad(d, c, [(-.5, Y1 - .01, z - .15), (.5, Y1 - .01, z - .15), (.5, Y1 - .01, z + .15), (-.5, Y1 - .01, z + .15)], mix((30, 36, 42), (248, 255, 244), k), w=1.8)
        if k > 0 and P.depth(0, 0, z) > 3.2:  # its reflection on the polished floor
            glow(d, c, [P.p(*q) for q in ((-.45, .002, z - .35), (.45, .002, z - .35), (.45, .002, z + .35), (-.45, .002, z + .35))], col=(236, 250, 240), alpha=.2 * k, blur=P.F * .06 / P.depth(0, 0, z))
    for q in sorted(_cast, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
        x, y, z, fn = q
        dep = P.depth(x, y, z)
        if dep > .5:
            glow(d, c, [P.p(x + math.cos(a) * .4, y + .004, z + math.sin(a) * .25) for a in [i * math.pi / 8 for i in range(16)]], col=(4, 8, 10), alpha=.4, blur=P.F * .03 / dep)
        fn()


# ------------------------------------------------------------------ a film filling the picture
def film_full(d, c, t=0.0, kind="wrist", slide=1.0, box=1.0, live=False, **kw):
    """The film on the glass of the light box: white glass around it, a steel clip along the top."""
    img = d._image
    k = max(0.0, min(1.0, box))
    rect(d, c, -900, -900, W + 900, H + 900, fill=mix((14, 20, 28), (206, 230, 240), k), w=0)
    dy = -1500 * (1 - slide)
    c2 = Cam(c.z, c.cx, c.cy - dy, 0, 0, c.ss)
    c2.sx, c2.sy = c.sx, c.sy
    pic = xfilm.render(c2, img.size, kind, t, live=live, **kw)
    if k < 1:
        pic = Image.blend(Image.new("RGB", pic.size, (4, 7, 12)), pic, k)
    from PIL import ImageDraw
    m = Image.new("L", img.size, 0)
    a, b = c2.p(-46, -70), c2.p(766, 1900)
    ImageDraw.Draw(m).rounded_rectangle([a[0], a[1], b[0], b[1]], radius=c.s(26), fill=255)
    img.paste(pic, (0, 0), m)
    if kw.get("tag"):
        props.fit_text(d, c2, kw["tag"], 30, 1180, 330, 1226, color=(206, 230, 242), max_px=30, align="left")
        props.fit_text(d, c2, kw.get("tag2", ""), 30, 1222, 330, 1260, color=(150, 184, 204), max_px=24, align="left")


SETS = {"xroom": (xroom, None), "xhall": (xhall, None), "xfilm": (film_full, None)}
WORLD = {"xroom": xcam, "xhall": xcam}
LIGHTS = {"xroom": room_actor_light, "xhall": hall_actor_light}
