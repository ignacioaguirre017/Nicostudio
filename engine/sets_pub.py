"""The Grey Mare, an old village pub on Christmas Eve after closing (ep022 'Sing It Back'). One 3D world, free camera.

World (metres): floor y = 0, ceiling y = 2.9 (dark beams across it at z = 1.5, 3.5, 5.5, 7.5). Room x -4.5..4.5, z 0..9.
The bar counter runs along x -3.2..2.0 at z 6.6..7.3 (top 1.1 m); the gap at x 2.0..2.8 lets you behind it. Behind the bar:
the back-bar cabinet and bottle shelves on the back wall (z = 9) and over them, on its iron hook, the pub's old Mari Lwyd skull
(SKULL = its back, it faces -x). Left wall (x = -4.5, the street side): two frosted small-paned windows (z 1.2..2.4 and
3.2..4.4) and the front door (z 5.0..6.0) with a frosted glass panel and a letterbox. Right wall (x = 4.5): the back door
(z 2.0..2.9, old iron latch), the old photograph (z 3.6..4.4), the fireplace (z 5.2..6.4). Christmas tree at (3.85, 7.6).
Four small tables, stools, bar stools at z 6.1.

Set `pub`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lamp 0..1       the warm lamps over the bar;  fire 0..1 the embers;  xmas 0..1 the coloured lights along the beam
  street 0..1     the cold street light through the frosted glass
  skull           {"yaw", "pitch", "jaw", "eyes", "look", "blink"} the skull on its hook; "gone": 1 = the hook is empty
  fdoor 0..1      the front door opens (into the room);  bdoor 0..1 the back door;  latch 0..1 its latch lifts
  bolt 0..1       the front door's bolt is shot
  snowin 0..1     snow blowing in through an open door
  dark 0..1       extra darkness
Actors with wx / wz (wy = 0) stand in this world. An actor OUTSIDE the left wall (wx < -4.5) is only seen as a soft shadow
through the frosted glass (or directly through the front door when it is open); one outside the right wall (wx > 4.5) is seen
through the open back door.
"""
import math
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look

RX0, RX1, RZ0, RZ1, CEIL = -4.5, 4.5, 0.0, 9.0, 2.9
BAR = (-3.2, 2.0, 6.6, 7.3, 1.1)
SKULL = (-0.55, 2.42, 8.86)
WINS = [(1.2, 2.4), (3.2, 4.4)]          # left-wall windows: z ranges
WIN_Y = (0.95, 2.15)
FDOOR = (5.0, 6.0, 2.1)                   # z0, z1, height (left wall); hinge at z1
FGLASS = (1.1, 2.0)                     # its glass panel (y)
BDOOR = (2.0, 2.9, 2.05)                  # back door on the right wall; hinge at z0
PHOTO = (3.6, 4.4, 1.35, 1.95)
FIRE = (5.2, 6.4)
PLASTER = (196, 178, 146)
TABLES = ((-2.2, 2.1), (.5, 2.4), (-1.8, 3.9), (1.3, 3.9))   # small tables, a stool either side (x +- .62)
BARSTOOLS = (-2.85,)
PANEL = (96, 62, 40)
FLOORC = (120, 84, 56)
BEAM = (64, 44, 32)
WOOD = (132, 88, 52)
WOOD_L = (160, 112, 66)
BRASS = (210, 172, 80)


def pcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", 1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.3), kw.get("tz", 7.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light(kw, t=0.0):
    lamp, fire, xm, st = kw.get("lamp", 1.0), kw.get("fire", 1.0), kw.get("xmas", 1.0), kw.get("street", 1.0)
    dk = 1 - .8 * kw.get("dark", 0.0)
    fl = 1 + .08 * math.sin(t * 7.1) * math.sin(t * 3.3 + 1)
    amb = tuple((a + b * lamp) * dk for a, b in zip((.17, .17, .24), (.12, .1, .07)))
    L = [(-2.0, 2.25, 6.9, .55 * lamp, (1.1, .9, .62), 2.2), (0.0, 2.25, 6.9, .55 * lamp, (1.1, .9, .62), 2.2),
         (1.6, 2.25, 6.9, .45 * lamp, (1.1, .9, .62), 2.0),
         (4.2, .5, 5.8, .55 * fire * fl, (1.2, .6, .3), 2.4),
         (-4.3, 1.6, 2.6, .3 * st, (.6, .75, 1.1), 2.6), (-4.3, 1.4, 5.5, .2 * st, (.6, .75, 1.1), 1.6),
         (0.0, 2.6, 6.3, .08 * xm, (1.0, .7, .7), 2.0),
         (4.3, 1.2, 2.45, .9 * kw.get("bdoor", 0.0), (.7, .82, 1.15), 2.4),
         (-4.3, 1.2, 5.5, .45 * kw.get("fdoor", 0.0), (.7, .82, 1.15), 2.0)]
    return Lamps(tuple(a * dk for a in amb), [(x, y, z, k * dk, col, r) for x, y, z, k, col, r in L])


def actor_light(kw):
    from . import scene
    L = light(kw, scene.CUR.get("lt", 0.0))
    out = Lamps((.24, .28, .4), [(-6.0, 4.0, 3.0, .7 * kw.get("street", 1.0), (.75, .85, 1.1), 6.0)])
    return lambda x, y, z: (out if (x < RX0 or x > RX1) else L).mul(x, y, z)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


# ------------------------------------------------------------------ helpers
def _layer(d):
    img = d._image
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    return lay, ImageDraw.Draw(lay)


def _mask_poly(size, pts):
    m = Image.new("L", size, 0)
    if len(pts) >= 3:
        ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def _scr(P, c, pts):
    out = []
    for q in pts:
        if P.depth(*q) < .06:
            return []
        out.append(c.p(*P.p(*q)))
    return out


# ------------------------------------------------------------------ the room
def _shell(P, d, c, L, kw, t):
    def floor(u, v):  # planks running along z
        i = int((u + 10) / .22)
        j = int((v + _h(i, 2) * 1.6) / 1.6)
        return shade(FLOORC, .86 + .16 * _h(i * 7 + j, 1))
    _grid(P, d, c, L, FLOORC, "y", 0.0, RX0, RX1, RZ0, RZ1, 41, 36, pat=floor)
    _grid(P, d, c, L, (150, 132, 108), "y", CEIL, RX0, RX1, RZ0, RZ1, 30, 30)

    def wall(u, v):
        if v < 1.0:
            return shade(PANEL, .9 + .1 * (int((u + 10) / .5) % 2))
        return shade(PLASTER, .95 + .05 * _h(int(u * 3) + int(v * 3) * 31, 4))
    _grid(P, d, c, L, PLASTER, "z", RZ1, RX0, RX1, 0, CEIL, 36, 16, pat=wall)
    holes_l = [(z0, z1, WIN_Y[0], WIN_Y[1]) for z0, z1 in WINS] + [(FDOOR[0], FDOOR[1], 0.0, FDOOR[2])]
    _grid(P, d, c, L, PLASTER, "x", RX0, RZ0, RZ1, 0, CEIL, 36, 16, holes=holes_l, pat=wall)
    _grid(P, d, c, L, PLASTER, "x", RX1, RZ0, RZ1, 0, CEIL, 36, 16, holes=[(BDOOR[0], BDOOR[1], 0.0, BDOOR[2])], pat=wall)
    if P.f[2] < .2 or P.pos[2] > 1.0:
        _grid(P, d, c, L, PLASTER, "z", RZ0, RX0, RX1, 0, CEIL, 24, 10, pat=wall)
    for z in (0.0, RZ1):  # dado rail
        P.seg(d, c, (RX0, 1.0, z + (.01 if z == 0 else -.01)), (RX1, 1.0, z + (.01 if z == 0 else -.01)), w=2, fill=L.tone(shade(PANEL, 1.3), 0, 1, z))
    for x in (RX0 + .01, RX1 - .01):
        P.seg(d, c, (x, 1.0, RZ0), (x, 1.0, RZ1), w=2, fill=L.tone(shade(PANEL, 1.3), x, 1, 4))


def _outside_bg(P, d, c, pts_world, kw, t):
    """What is seen through an opening: the snowy street at night (dark blue, a lamp's glow, falling snow)."""
    sp = _scr(P, c, pts_world)
    if not sp:
        return None
    img = d._image
    lay, ld = _layer(d)
    ld.polygon(sp, fill=(26, 32, 56, 255))
    xs, ys = [q[0] for q in sp], [q[1] for q in sp]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    # snow on the ground outside (lower third), flakes falling
    ld.rectangle([x0, y0 + (y1 - y0) * .78, x1, y1], fill=(150, 162, 196, 255))
    for i in range(40):
        u = (t * (.25 + .15 * _h(i, 3)) + _h(i, 4)) % 1.0
        fx_ = x0 + _h(i, 5) * (x1 - x0) + math.sin(t + i) * 6
        fy_ = y0 + u * (y1 - y0)
        r = c.s(1.5 + 2 * _h(i, 6))
        ld.ellipse([fx_ - r, fy_ - r, fx_ + r, fy_ + r], fill=(230, 236, 250, 255))
    m = _mask_poly(img.size, sp)
    img.paste(lay, (0, 0), Image.composite(lay.split()[3], Image.new("L", img.size, 0), m))
    return sp


def _frosted(P, d, c, L, x, z0, z1, y0, y1, kw, t, sil, panes=(3, 4)):
    """A frosted small-paned window in the wall x: cold light through it, any shadows of things outside, the glazing bars."""
    st = kw.get("street", 1.0)
    pts = [(x, y0, z0), (x, y0, z1), (x, y1, z1), (x, y1, z0)]
    sp = _scr(P, c, pts)
    if not sp:
        return
    img = d._image
    lay, ld = _layer(d)
    # the glass: bright where the street lamp is behind it (top), darker towards the bottom
    base = mix((58, 66, 96), (150, 170, 214), .4 + .6 * st)
    ld.polygon(sp, fill=base + (255,))
    top = [c.p(*P.p(x, y1, z0)), c.p(*P.p(x, y1, z1)), c.p(*P.p(x, (y0 + y1) / 2, z1)), c.p(*P.p(x, (y0 + y1) / 2, z0))]
    ld.polygon(top, fill=mix(base, (196, 210, 240), .35 * st) + (255,))
    # shadows of whatever stands outside, soft through the frosting
    if sil is not None:  # the figure itself, blurred by the frosting and lit from behind by the street lamp
        bl = c.s(kw.get("frost_blur", 4.0))
        fig = sil.filter(ImageFilter.GaussianBlur(bl))
        a = fig.split()[3]
        dark = Image.new("RGBA", img.size, (26, 28, 42, 255))
        lay.paste(dark, (0, 0), a.point(lambda v: int(v * .45)))
        r_, g_, b_, _ = fig.split()
        col = Image.merge("RGBA", (r_, g_, b_, a))
        lay.paste(col, (0, 0), a.point(lambda v: int(v * .62)))
    lay = lay.filter(ImageFilter.GaussianBlur(c.s(1.2)))
    m = _mask_poly(img.size, sp)
    img.paste(lay, (0, 0), m)
    # glazing bars and frame
    nz, ny = panes
    for i in range(1, nz):
        z = z0 + (z1 - z0) * i / nz
        P.seg(d, c, (x, y0, z), (x, y1, z), w=max(1.5, P.F * .03 / max(.5, P.depth(x, (y0 + y1) / 2, z))), fill=L.tone((238, 234, 222), x, 1.5, z))
    for j in range(1, ny):
        y = y0 + (y1 - y0) * j / ny
        P.seg(d, c, (x, y, z0), (x, y, z1), w=max(1.5, P.F * .03 / max(.5, P.depth(x, y, (z0 + z1) / 2))), fill=L.tone((238, 234, 222), x, y, 2))
    _q(P, d, c, None, pts, None, w=max(2.0, P.F * .05 / max(.5, P.depth(x, (y0 + y1) / 2, (z0 + z1) / 2))), outline=L.tone((238, 234, 222), x, 1.5, z0))
    # deep sill
    sx = x + (.16 if x < 0 else -.16)
    _q(P, d, c, L, [(x, y0, z0 - .08), (x, y0, z1 + .08), (sx, y0, z1 + .08), (sx, y0, z0 - .08)], (220, 212, 196), w=1.2)
    if st > 0:
        mid = ((y0 + y1) / 2, (z0 + z1) / 2)
        glow(d, c, [P.p(x + .01 * (1 if x < 0 else -1), y1, z0), P.p(x, y1, z1), P.p(x + 1.6 * (1 if x < 0 else -1), 0, z1 + .4),
                    P.p(x + 1.6 * (1 if x < 0 else -1), 0, z0 - .4)], col=(170, 190, 240), alpha=.06 * st, blur=10) if P.depth(x, mid[0], mid[1]) > .4 else None


def _fdoor(P, d, c, L, kw, t, sil):
    z0, z1, hgt = FDOOR
    x = RX0
    op = kw.get("fdoor", 0.0)
    # the dark doorway (seen when the door swings open)
    if op > 0:
        _outside_bg(P, d, c, [(x - .01, 0, z0), (x - .01, 0, z1), (x - .01, hgt, z1), (x - .01, hgt, z0)], kw, t)
    ang = math.radians(95 * op)

    def D(zz, y, off=0.0):  # hinged at z1, swings into the room (+x)
        u = z1 - zz
        return (x + u * math.sin(ang) + off * math.cos(ang), y, z1 - u * math.cos(ang) + off * math.sin(ang))
    leaf = [D(z0, 0), D(z1, 0), D(z1, hgt), D(z0, hgt)]
    if P.pos[0] > x:
        _q(P, d, c, L, leaf, (92, 34, 30), w=1.8)
        # raised panels
        for (a, b, ya, yb) in ((z0 + .1, (z0 + z1) / 2 - .04, .15, .95), ((z0 + z1) / 2 + .04, z1 - .1, .15, .95)):
            _q(P, d, c, L, [D(a, ya, .01), D(b, ya, .01), D(b, yb, .01), D(a, yb, .01)], (110, 42, 36), w=1.2)
        if op < .04:
            _frosted(P, d, c, L, x + .015, z0 + .12, z1 - .12, FGLASS[0], FGLASS[1], kw, t, sil, panes=(2, 2))
        else:
            gp = [D(z0 + .12, FGLASS[0], .01), D(z1 - .12, FGLASS[0], .01), D(z1 - .12, FGLASS[1], .01), D(z0 + .12, FGLASS[1], .01)]
            _q(P, d, c, None, gp, (120, 136, 170), w=1.4)
        # letterbox, handle, bolt
        lb = [D(z0 + .3, .98, .015), D(z1 - .3, .98, .015), D(z1 - .3, 1.04, .015), D(z0 + .3, 1.04, .015)]
        _q(P, d, c, None, lb, L.tone(BRASS, x, 1, z0 + .5), w=1.2)
        q = D(z0 + .08, 1.0, .03)
        if P.depth(*q) > .2:
            circ(d, c, *P.p(*q), max(1.5, P.F * .025 / P.depth(*q)), fill=L.tone(BRASS, *q), w=1)
        b = kw.get("bolt", 1.0)
        by = 2.04
        bs = [D(z0 + .04, by - .035, .02), D(z0 + .24, by - .035, .02), D(z0 + .24, by + .035, .02), D(z0 + .04, by + .035, .02)]
        _q(P, d, c, None, bs, L.tone((60, 60, 64), x, by, z0), w=1)
        bx0 = z0 + .1 - .14 * b
        bb = [D(bx0, by - .018, .03), D(bx0 + .16, by - .018, .03), D(bx0 + .16, by + .018, .03), D(bx0, by + .018, .03)]
        _q(P, d, c, None, bb, L.tone(BRASS, x, by, z0, k=1.2), w=1.2)
    # frame
    _q(P, d, c, None, [(x + .005, 0, z0), (x + .005, 0, z1), (x + .005, hgt, z1), (x + .005, hgt, z0)], None, w=max(2.0, P.F * .05 / max(.5, P.depth(x, 1, z0))), outline=L.tone((70, 26, 22), x, 1.5, z0))
    if op > 0 and kw.get("snowin", op) > 0:
        _snow_in(P, d, c, x, z0, z1, hgt, 1, kw.get("snowin", op), t)


def _snow_in(P, d, c, x, z0, z1, hgt, sgn, k, t):
    for i in range(14):
        u = (t * (.4 + .2 * _h(i, 5)) + _h(i, 6)) % 1.0
        q = (x + sgn * u * 2.0, hgt - .2 - u * 1.9 + .3 * _h(i, 8), z0 + .05 + _h(i, 7) * (z1 - z0 - .1))
        if P.depth(*q) > .3:
            circ(d, c, *P.p(*q), max(1.0, P.F * .008 / P.depth(*q)) * min(1.0, k * 2), fill=(226, 232, 245), w=0)


def _bdoor(P, d, c, L, kw, t, outside_fn):
    z0, z1, hgt = BDOOR
    x = RX1
    op = kw.get("bdoor", 0.0)
    if op > 0:
        sp = _outside_bg(P, d, c, [(x + .01, 0, z0), (x + .01, 0, z1), (x + .01, hgt, z1), (x + .01, hgt, z0)], kw, t)
        if sp and outside_fn:
            outside_fn(sp)
        glow(d, c, [P.p(x, hgt, z0), P.p(x, hgt, z1), P.p(x - 1.6, 0, z1 + .6), P.p(x - 1.4, 0, z0 - .3)], col=(200, 214, 250), alpha=.16 * op, blur=12) if P.depth(x, 1, z0) > .4 else None
    ang = math.radians(88 * op)

    def D(zz, y, off=0.0):  # hinged at z0, swings into the room (-x)
        u = zz - z0
        return (x - u * math.sin(ang) - off * math.cos(ang), y, z0 + u * math.cos(ang) - off * math.sin(ang))
    leaf = [D(z0, 0), D(z1, 0), D(z1, hgt), D(z0, hgt)]
    if P.pos[0] < x:
        _q(P, d, c, L, leaf, (84, 66, 48), w=1.8)
        for k in range(1, 5):  # vertical boards
            zz = z0 + (z1 - z0) * k / 5
            P.seg(d, c, D(zz, .02, .005), D(zz, hgt - .02, .005), w=1.4, fill=L.tone((56, 42, 30), x, 1, zz))
        for y in (.3, 1.75):  # ledges
            _q(P, d, c, L, [D(z0 + .04, y, .02), D(z1 - .04, y, .02), D(z1 - .04, y + .12, .02), D(z0 + .04, y + .12, .02)], (96, 76, 56), w=1.2)
        # the old iron latch: a bar that lifts out of its keeper (by the free edge, z1)
        la = kw.get("latch", 0.0)
        ly = 1.02
        piv = D(z1 - .32, ly, .03)
        tip_ang = math.radians(28 * la)
        tip = D(z1 - .32 + .3 * math.cos(tip_ang), ly + .3 * math.sin(tip_ang), .03)
        if P.depth(*piv) > .2 and P.depth(*tip) > .2:
            wd = max(2.0, P.F * .028 / P.depth(*piv))
            P.seg(d, c, piv, tip, w=wd + 3, fill=OUT)
            P.seg(d, c, piv, tip, w=wd, fill=L.tone((112, 112, 118), *piv, k=1.3))
            circ(d, c, *P.p(*tip), wd * .9, fill=L.tone((112, 112, 118), *tip, k=1.3), w=1.5)  # the thumb knob at its end
            plate = [D(z1 - .38, ly - .07, .025), D(z1 - .27, ly - .07, .025), D(z1 - .27, ly + .07, .025), D(z1 - .38, ly + .07, .025)]
            _q(P, d, c, None, plate, L.tone((70, 70, 76), *piv, k=1.3), w=1.4)
            P.seg(d, c, piv, tip, w=wd + 3, fill=OUT)
            P.seg(d, c, piv, tip, w=wd, fill=L.tone((112, 112, 118), *piv, k=1.3))
            circ(d, c, *P.p(*tip), wd * .9, fill=L.tone((112, 112, 118), *tip, k=1.3), w=1.5)
            circ(d, c, *P.p(*piv), wd * .8, fill=L.tone((80, 80, 86), *piv, k=1.3), w=1.5)
    _q(P, d, c, None, [(x - .005, 0, z0), (x - .005, 0, z1), (x - .005, hgt, z1), (x - .005, hgt, z0)], None, w=max(2.0, P.F * .05 / max(.5, P.depth(x, 1, z0))), outline=L.tone((60, 44, 30), x, 1.5, z0))
    if op > 0:
        _snow_in(P, d, c, x, z0, z1, hgt, -1, op, t)
    # the keeper on the frame
    q = (x - .02, 1.02, z1 - .03)
    if op < .05 and P.depth(*q) > .2:
        _q(P, d, c, None, [(x - .02, .96, z1 + .02), (x - .02, .96, z1 - .06), (x - .02, 1.1, z1 - .06), (x - .02, 1.1, z1 + .02)], L.tone((80, 80, 86), *q, k=1.3), w=1.4)


@lru_cache(maxsize=2)
def _photo_img(kind=0):
    """The old photograph: men in caps at a door, the Mari Lwyd between them (sepia)."""
    from . import characters as ch, chars_mari as cm
    w, h = 420, 320
    img = Image.new("RGB", (w * 2, h * 2), (170, 150, 120))
    d = ImageDraw.Draw(img)
    c = Cam(1.0, cx=W / 2, cy=H / 2, ss=2)  # logical (x, y) -> pixel (2x, 2y)

    def X(x, y):
        return (x, y)
    rect(d, c, 0, 0, w, h * .72, fill=(150, 132, 104), w=0)
    rect(d, c, 0, h * .72, w, h, fill=(120, 104, 82), w=0)
    rect(d, c, 150, 30, 270, h * .72, fill=(80, 66, 50), w=4)  # a doorway
    for i, (px, sc) in enumerate(((70, .5), (350, .5), (118, .47))):
        ch.person(d, c, px, h * .93, 0.0, style=ch.LANDLORD, s=sc, face=1 if px < 200 else -1, eyes="normal", bob=False)
        rect(d, c, px - 26 * sc / .5, h * .93 - 400 * sc, px + 26 * sc / .5, h * .93 - 382 * sc, fill=(40, 34, 30), w=2)  # flat caps
    cm.mari(d, c, 235, h * .95, 0.0, s=.56, head=1, yaw=-70, sway=0.0)
    img = img.convert("L").convert("RGB")
    img = Image.blend(img, Image.new("RGB", img.size, (150, 110, 60)), .32)
    img = img.filter(ImageFilter.GaussianBlur(1.2))
    return img


def _photo(P, d, c, L):
    z0, z1, y0, y1 = PHOTO
    x = RX1 - .02
    fr = [(x, y1 + .06, z0 - .06), (x, y1 + .06, z1 + .06), (x, y0 - .06, z1 + .06), (x, y0 - .06, z0 - .06)]
    if any(P.depth(*q) < .1 for q in fr) or P.pos[0] > x:
        return
    _q(P, d, c, L, fr, (54, 36, 24), w=1.6)
    from .sets_xray import warp_film
    pts = [(x - .005, y1, z0), (x - .005, y1, z1), (x - .005, y0, z1), (x - .005, y0, z0)]
    sub = _photo_img()
    from PIL import ImageEnhance
    m = L.mul(x, 1.6, (z0 + z1) / 2)
    sub = ImageEnhance.Brightness(sub).enhance(min(1.1, (m[0] + m[1] + m[2]) / 3 * 1.1))
    warp_film(d, c, P, pts, sub)
    # a little brass plate
    _q(P, d, c, L, [(x - .01, y0 - .03, (z0 + z1) / 2 - .12), (x - .01, y0 - .03, (z0 + z1) / 2 + .12), (x - .01, y0 - .07, (z0 + z1) / 2 + .12), (x - .01, y0 - .07, (z0 + z1) / 2 - .12)], BRASS, w=1)


def _fireplace(P, d, c, L, kw, t):
    z0, z1 = FIRE
    x = RX1
    if P.pos[0] > x - .5:
        return
    _box(P, d, c, L, x - .35, 0, z0 - .15, x, 1.25, z1 + .15, (150, 140, 128), w=1.4)  # stone surround
    _box(P, d, c, L, x - .45, 1.25, z0 - .25, x, 1.34, z1 + .25, (90, 60, 40), w=1.4)  # mantel
    mouth = [(x - .36, .05, z0 + .12), (x - .36, .05, z1 - .12), (x - .36, .85, z1 - .12), (x - .36, .85, z0 + .12)]
    _q(P, d, c, None, mouth, (20, 12, 10), w=1.6)
    fk = kw.get("fire", 1.0)
    if fk > 0:
        for i in range(9):  # embers
            q = (x - .3, .1 + .06 * _h(i, 2), z0 + .3 + (z1 - z0 - .6) * _h(i, 3))
            if P.depth(*q) > .3:
                r = P.F * (.03 + .02 * _h(i, 4)) / P.depth(*q)
                fl = .6 + .4 * math.sin(t * (3 + _h(i, 5) * 4) + i)
                circ(d, c, *P.p(*q), r, fill=mix((120, 30, 10), (255, 150, 50), fl * fk), w=0)
        q = (x - .3, .25, (z0 + z1) / 2)
        if P.depth(*q) > .3:
            glow(d, c, circle=(*P.p(*q), P.F * .5 / P.depth(*q)), col=(255, 120, 40), alpha=.22 * fk, blur=P.F * .15 / P.depth(*q))
    # stockings on the mantel
    for i, col in enumerate(((190, 30, 40), (40, 130, 70))):
        z = z0 + .35 + i * .5
        q = (x - .42, 1.25, z)
        if P.depth(*q) > .3:
            k = P.F / P.depth(*q) / 200
            sx, sy = P.p(*q)
            poly(d, c, [(sx - 7 * k, sy), (sx + 7 * k, sy), (sx + 7 * k, sy + 34 * k), (sx - 8 * k, sy + 40 * k), (sx - 16 * k, sy + 34 * k), (sx - 7 * k, sy + 28 * k)], col, w=max(1, 2 * k))
            rect(d, c, sx - 8 * k, sy - 2 * k, sx + 8 * k, sy + 6 * k, fill=(236, 236, 236), w=max(1, 2 * k))


def _tree(P, d, c, L, kw, t):
    x, z = 3.85, 7.6
    for i, (y0, y1, r) in enumerate(((.25, 1.05, .55), (.8, 1.55, .42), (1.3, 2.05, .28))):
        pts = [(x - r, y0, z), (x + r, y0, z), (x, y1, z)]
        # a cone seen as a triangle facing the camera
        a = math.atan2(P.pos[0] - x, P.pos[2] - z)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(x - r * ca, y0, z + r * sa), (x + r * ca, y0, z - r * sa), (x, y1, z)]
        _q(P, d, c, L, pts, shade((40, 110, 60), .9 + .1 * i), w=1.6)
        for j in range(5):
            u = (j + .5) / 5
            q = (x + (u - .5) * 2 * r * .8 * ca, y0 + .08 + .05 * (j % 2), z - (u - .5) * 2 * r * .8 * sa)
            if P.depth(*q) > .3:
                col = [(230, 50, 50), (250, 210, 70), (80, 140, 250), (240, 120, 200)][(i + j) % 4]
                on = .5 + .5 * math.sin(t * 2 + i * 2 + j) * kw.get("xmas", 1.0)
                circ(d, c, *P.p(*q), max(1.2, P.F * .022 / P.depth(*q)), fill=mix(shade(col, .4), col, on), w=0)
    _box(P, d, c, L, x - .15, 0, z - .15, x + .15, .27, z + .15, (120, 40, 36), w=1.2)


def _table(P, d, c, L, x, z):
    y = .74
    P.seg(d, c, (x, 0, z), (x, y, z), w=max(1.5, P.F * .06 / max(.5, P.depth(x, .4, z))), fill=L.tone((40, 28, 20), x, .4, z))
    _box(P, d, c, L, x - .3, 0, z - .24, x + .3, .03, z + .24, (40, 28, 20), w=1.0)
    _box(P, d, c, L, x - .36, y, z - .36, x + .36, y + .05, z + .36, WOOD, w=1.4)


def _stool(P, d, c, L, x, z, y=.46, r=.18):
    for (dx, dz) in ((-1, -1), (1, -1), (-1, 1), (1, 1)):
        P.seg(d, c, (x + dx * r * .6, 0, z + dz * r * .6), (x + dx * r * .45, y, z + dz * r * .45), w=max(1.2, P.F * .025 / max(.5, P.depth(x, .3, z))), fill=L.tone((60, 40, 26), x, .3, z))
    if y > .6:
        for (dx, dz) in ((-1, -1), (1, -1)):
            pass
    _box(P, d, c, L, x - r, y, z - r, x + r, y + .05, z + r, (88, 58, 36), w=1.2)


def _bar(P, d, c, L, kw, t):
    x0, x1, z0, z1, top = BAR
    # front panelling (facing the room, z0) and the top
    _box(P, d, c, L, x0, 0, z0 + .05, x1, top - .04, z1, (86, 54, 34), w=1.4)
    for i in range(8):  # panels
        a = x0 + (x1 - x0) * i / 8 + .08
        b = x0 + (x1 - x0) * (i + 1) / 8 - .08
        if P.pos[2] < z0:
            _q(P, d, c, L, [(a, .15, z0 + .04), (b, .15, z0 + .04), (b, top - .2, z0 + .04), (a, top - .2, z0 + .04)], (100, 64, 40), w=1.0)
    _box(P, d, c, L, x0 - .06, top - .04, z0 - .05, x1 + .06, top + .04, z1 + .05, WOOD_L, w=1.4)
    # beer taps on the counter
    for i, x in enumerate((-1.4, -1.1, -.8)):
        q0, q1 = (x, top + .04, z0 + .35), (x, top + .42, z0 + .35)
        P.seg(d, c, q0, q1, w=max(1.5, P.F * .035 / max(.4, P.depth(*q1))), fill=L.tone(BRASS, *q1))
        if P.depth(*q1) > .3:
            k = P.F / P.depth(*q1) / 200
            sx, sy = P.p(*q1)
            rrect(d, c, sx - 7 * k, sy - 26 * k, sx + 7 * k, sy, 3 * k, fill=[(170, 40, 40), (40, 40, 44), (220, 190, 80)][i], w=max(1, 2 * k))


def _backbar(P, d, c, L, kw, t):
    x0, x1 = -3.4, 2.0
    _box(P, d, c, L, x0, 0, 8.45, x1, .95, 9.0, (80, 50, 32), w=1.4)
    _box(P, d, c, L, x0 - .02, .95, 8.4, x1 + .02, 1.0, 9.0, WOOD_L, w=1.2)
    for y in (1.4, 1.82):
        _box(P, d, c, L, x0, y, 8.7, x1, y + .04, 9.0, WOOD, w=1.2)
    for row, y in enumerate((1.0, 1.44, 1.86)):
        for i in range(22):
            x = x0 + .12 + i * .24 + .05 * _h(i, row)
            hgt = .22 + .1 * _h(i, row + 5)
            col = [(60, 110, 60), (130, 70, 30), (190, 190, 200), (80, 40, 30), (40, 80, 40), (160, 120, 50)][int(_h(i, row + 9) * 6)]
            q0, q1 = (x, y + .01, 8.85), (x, y + hgt, 8.85)
            if P.depth(*q1) > .3:
                wd = max(2.0, P.F * .07 / P.depth(*q1))
                P.seg(d, c, q0, (x, y + hgt * .7, 8.85), w=wd + 2, fill=OUT)
                P.seg(d, c, q0, (x, y + hgt * .7, 8.85), w=wd, fill=L.tone(col, *q1))
                P.seg(d, c, (x, y + hgt * .7, 8.85), q1, w=wd * .45, fill=L.tone(col, *q1))


def _skull(P, d, c, L, kw, t):
    from .chars_mari import skull
    sk = kw.get("skull", {}) or {}
    x, y, z = SKULL
    # the iron hook / bracket (always there)
    P.seg(d, c, (x - .1, y + .12, 8.98), (x + .02, y + .12, z - .02), w=max(2.0, P.F * .025 / max(.4, P.depth(x, y, z))), fill=L.tone((40, 38, 40), x, y, z))
    P.seg(d, c, (x + .02, y + .12, z - .02), (x + .02, y + .02, z - .02), w=max(2.0, P.F * .025 / max(.4, P.depth(x, y, z))), fill=L.tone((40, 38, 40), x, y, z))
    if sk.get("gone", 0) >= .5:
        # the paler patch of wall where it hung for decades
        ell(d, c, *P.p(x - .2, y - .05, 8.985), P.F * .28 / max(.4, P.depth(x, y, z)), P.F * .16 / max(.4, P.depth(x, y, z)), fill=L.tone(shade(PLASTER, 1.12), x, y, 8.98), w=0)
        return
    dep = P.depth(x, y, z)
    if dep < .3:
        return
    sx, sy = P.p(x, y, z)
    s = P.F / (dep * 200.0) * 1.12
    # its facing in the world (-x = to the left, yaw_w degrees turns it towards the room)
    yw = math.radians(sk.get("yaw", 0.0))
    fwd = (-math.cos(yw), 0.0, -math.sin(yw))
    a = sum(fwd[i] * P.r[i] for i in range(3))
    b = -sum(fwd[i] * P.f[i] for i in range(3))
    yaw = math.degrees(math.atan2(a, b))
    m = L.mul(x, y, z - .3)
    col = tuple(int(v * min(1.1, k + .1)) for v, k in zip((228, 218, 192), m))
    from . import scene
    skull(d, c, sx, sy, s, t, yaw=yaw, pitch=sk.get("pitch", 14.0), jaw=sk.get("jaw", 0.0), eyes=sk.get("eyes", 0.0),
          blink=sk.get("blink", 0.0), look=sk.get("look", 0.0), col=col, ribbon_len=.8, sway=.4)


def _beam(P, d, c, L, z):
    _box(P, d, c, L, RX0, CEIL - .2, z - .12, RX1, CEIL, z + .12, BEAM, w=1.2)


def _xmas(P, d, c, L, kw, t):
    """Christmas lights sagging along the beam over the bar front."""
    xm = kw.get("xmas", 1.0)
    z = 6.35
    pts = []
    for i in range(29):
        u = i / 28
        x = RX0 + .3 + (RX1 - RX0 - .6) * u
        y = CEIL - .22 - .16 * abs(math.sin(u * math.pi * 4))
        pts.append((x, y, z))
    for a, b in zip(pts, pts[1:]):
        P.seg(d, c, a, b, w=1.2, fill=(30, 40, 30))
    for i, q in enumerate(pts[1:-1:2]):
        if P.depth(*q) < .3:
            continue
        col = [(240, 60, 60), (250, 210, 70), (70, 160, 250), (100, 220, 120)][i % 4]
        on = (.55 + .45 * math.sin(t * 1.5 + i * 1.7)) * xm
        r = max(1.5, P.F * .028 / P.depth(*q))
        circ(d, c, *P.p(*q), r, fill=mix(shade(col, .35), col, on), w=1)
        if on > .3:
            glow(d, c, circle=(*P.p(*q), r * 3.5), col=col, alpha=.18 * on, blur=r * 1.5)


def _lamp(P, d, c, L, kw, x):
    q = (x, 2.28, 6.9)
    P.seg(d, c, (x, CEIL - .2, 6.9), (x, 2.38, 6.9), w=1.4, fill=(30, 30, 30))
    if P.depth(*q) > .3:
        k = P.F / P.depth(*q) / 200
        sx, sy = P.p(*q)
        poly(d, c, [(sx - 9 * k, sy - 20 * k), (sx + 9 * k, sy - 20 * k), (sx + 26 * k, sy + 6 * k), (sx - 26 * k, sy + 6 * k)], L.tone((40, 70, 50), *q), w=max(1, 2 * k))
        lk = kw.get("lamp", 1.0)
        if lk > .05:
            ell(d, c, sx, sy + 6 * k, 18 * k, 4 * k, fill=mix((90, 80, 60), (255, 230, 160), lk), w=0)
            glow(d, c, circle=(sx, sy + 10 * k, 60 * k), col=(255, 210, 140), alpha=.16 * lk, blur=20 * k)


def _ceiling_items(P, d, c, L, kw, t):
    # the beams and the string of lights run the whole width of the room high up, above everybody's head: they are drawn
    # first (one point cannot sort them); the hanging lamps are sorted with everything else
    big = 1e6
    out = [(big + 2, lambda z=z: _beam(P, d, c, L, z)) for z in sorted((1.5, 3.5, 5.5, 7.5), key=lambda z: -P.depth(0, CEIL, z))]
    out.append((big + 1, lambda: _xmas(P, d, c, L, kw, t)))
    out += [(P.depth(x, 2.3, 6.9), lambda x=x: _lamp(P, d, c, L, kw, x)) for x in (-2.0, 0.0, 1.6)]
    return out


# ------------------------------------------------------------------ the set
def pub(d, c, t=0.0, _cast=(), **kw):
    P = pcam(kw)
    L = light(kw, t)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 9, 10), w=0)
    _shell(P, d, c, L, kw, t)
    inside, out_l, out_r = [], [], []
    for q in _cast:
        (out_l if q[0] < RX0 - .02 else out_r if q[0] > RX1 + .02 else inside).append(q)
    # things outside the street wall: drawn on a layer -> their shadows on the frosted glass
    sil = None
    if out_l:
        sil, sd = _layer(d)
        for x, y, z, fn in sorted(out_l, key=lambda v: -P.depth(v[0], v[1] + .9, v[2])):
            _draw_into(d, sil, fn)
    for z0, z1 in WINS:
        _frosted(P, d, c, L, RX0 + .01, z0, z1, WIN_Y[0], WIN_Y[1], kw, t, sil)
    if out_l and kw.get("fdoor", 0.0) > 0:  # seen directly through the open front door
        z0, z1, hgt = FDOOR
        sp = _scr(P, c, [(RX0, 0, z0), (RX0, 0, z1), (RX0, hgt, z1), (RX0, hgt, z0)])
        _outside_bg(P, d, c, [(RX0 - .01, 0, z0), (RX0 - .01, 0, z1), (RX0 - .01, hgt, z1), (RX0 - .01, hgt, z0)], kw, t)
        if sp:
            m = _mask_poly(d._image.size, sp)
            d._image.paste(sil, (0, 0), Image.composite(sil.split()[3], Image.new("L", d._image.size, 0), m))
    items = []
    items.append((P.depth(RX0, 1.0, 5.5), lambda: _fdoor(P, d, c, L, kw, t, sil)))

    def outside_r(sp):
        if not out_r:
            return
        lay, ld = _layer(d)
        for x, y, z, fn in sorted(out_r, key=lambda v: -P.depth(v[0], v[1] + .9, v[2])):
            _draw_into(d, lay, fn)
        m = _mask_poly(d._image.size, sp)
        d._image.paste(lay, (0, 0), Image.composite(lay.split()[3], Image.new("L", d._image.size, 0), m))
    items.append((P.depth(RX1, 1.0, 2.45), lambda: _bdoor(P, d, c, L, kw, t, outside_r)))
    items.append((P.depth(RX1, 1.6, 4.0), lambda: _photo(P, d, c, L)))
    items.append((P.depth(RX1 - .2, .6, 5.8), lambda: _fireplace(P, d, c, L, kw, t)))
    items.append((P.depth(0, 1.0, 8.9), lambda: _backbar(P, d, c, L, kw, t)))
    items.append((P.depth(0, 1.0, 8.88), lambda: _skull(P, d, c, L, kw, t)))
    items.append((P.depth(3.85, 1.0, 7.6), lambda: _tree(P, d, c, L, kw, t)))
    x0, x1, z0, z1, top = BAR
    items.append((P.depth(min(max(P.pos[0], x0), x1), .6, (z0 + z1) / 2), lambda: _bar(P, d, c, L, kw, t)))
    for (tx, tz) in TABLES:
        items.append((P.depth(tx, .4, tz), lambda tx=tx, tz=tz: _table(P, d, c, L, tx, tz)))
        for dx in (-.62, .62):
            items.append((P.depth(tx + dx, .3, tz), lambda tx=tx, tz=tz, dx=dx: _stool(P, d, c, L, tx + dx, tz)))
    for bx in BARSTOOLS:
        items.append((P.depth(bx, .4, 6.05), lambda bx=bx: _stool(P, d, c, L, bx, 6.05, y=.74, r=.17)))
    bar_dep = P.depth(min(max(P.pos[0], x0), x1), .6, (z0 + z1) / 2)
    for x, y, z, fn in inside:
        dep = P.depth(x, min(y + .9, 1.2), z)  # sort by where it is in the room, not how high (a sheet hanging from a beam)
        # the counter is long: one point cannot sort it. Somebody on the camera's side of it is always in front of it,
        # somebody on the far side always behind it.
        act = getattr(fn, "_actor", {}) or {}
        if act.get("over_bar") or (y >= top - .02 and z0 - .15 <= z <= z1 + .15):  # above the counter top (an arm reaching over it, a skull held over it)
            dep = min(dep, bar_dep - .01)
        else:
            if P.pos[2] < z0 and z < z0:
                dep = min(dep, bar_dep - .01)
            elif P.pos[2] < z0 and z > z1:
                dep = max(dep, bar_dep + .01)
            elif P.pos[2] > z1 and z > z1:
                dep = min(dep, bar_dep - .01)
            elif P.pos[2] > z1 and z < z0:
                dep = max(dep, bar_dep + .01)

        def go(x=x, y=y, z=z, fn=fn):
            if y < -.01 and getattr(fn, "_draw", None):  # somebody sunk below the floor (ducking out of sight): nothing shows under it
                img = d._image
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
                fn._draw(ImageDraw.Draw(lay))
                Y = int(max(0, min(img.size[1], c.p(*P.p(x, 0.0, z))[1])))
                if Y > 0:
                    part = lay.crop((0, 0, img.size[0], Y))
                    img.paste(part, (0, 0), part)
                return
            dep = P.depth(x, y, z)
            if dep > .5 and abs(P.f[1]) < .95 and y < .05:
                glow(d, c, [P.p(x + math.cos(a) * .34, y + .004, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]],
                     col=(20, 14, 10), alpha=.3, blur=P.F * .03 / dep)
            fn()
        items.append((dep, go))
    items += _ceiling_items(P, d, c, L, kw, t)
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def _draw_into(d, lay, fn):
    """Draw a world actor onto another image (a layer): scene gives every cast function its own `_draw(draw)`."""
    dd = getattr(fn, "_draw", None)
    if dd is not None:
        dd(ImageDraw.Draw(lay))


SETS = {"pub": (pub, None)}
WORLD = {"pub": pcam}
LIGHTS = {"pub": actor_light}
