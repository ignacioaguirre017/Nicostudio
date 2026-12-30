"""'First Foot' (ep032): Grandpa's terraced street on New Year's Eve, in one 3D world (metres, y up).

The street runs along x. Grandpa's row: front wall at z = 0, the houses face -z, their insides are z > 0. The road is
z -1.8 .. -9.2 (pavements 0.12 high on both sides), the row across the street has its front wall at z = -11 (faces +z).
Houses are HW = 4.6 m wide. Ours: house i spans x -1.3 + 4.6 i .. +4.6 (Grandpa's is i = 0): door x0+.3..x0+1.2 (2.05 high,
two frosted panes at the top, brass letterbox at y .95, peephole at 1.5), window x0+1.8..x0+4.0. Across: house j spans
x -1.6 + 4.6 j, same layout (Mrs. Reid is j = 0). A stone doorstep (0.16 high, 0.32 deep) in front of every door.

Grandpa's house inside: the hall x -1.22 .. .14, z 0 .. 5.5 (doormat, coat hooks, table with lamp, the front room's doorway at
z .9 .. 1.7 on the right wall), the front room x .14 .. 3.26, z 0 .. 4.6 (window with net curtains + heavy curtains `curtain`
0..1 = drawn shut, armchair, lamp, mantel clock). Ceiling 2.6.

kw: ex ey ez / tx ty tz (or pitch, yaw) / F; dark = {"o0": k, "s3": k, ...} house lights going out (o = across, s = our row);
open = {"o0": k} a door swinging in; slot 0..1 (Grandpa's letterbox flap pushed open), eyes 0..1 (eyes in the slot),
leg = {"k": 0..1, "path": [[x, y, z], ...], "toes": 0..1} (the long pale leg coming in through the letterbox: k = how far it
has come along the path), curtain 0..1, snowfall 0..1, gdoor 0..1 (Grandpa's front door open), lamp 0..1 (Grandpa's
lamps), frost (frosted panes blur), clock (mantel clock hours, e.g. 11.98).
Set `ffloor`: first person looking down at Nico's sneakers on the hall runner (2D): `toes` = {"k"} the long foot comes in
from the top of the frame and its toes curl round his ankle, `yank` 0..1.
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props

HW = 4.6
CEIL = 2.6
HALL = (-1.22, .14, 0.0, 5.5)
ROOM = (.14, 3.26, 0.0, 4.6)
OPP_Z = -11.0
BRICK = (150, 82, 66)
BRICK_O = (138, 100, 80)
STONE = (196, 190, 176)
SNOW = (224, 230, 244)
WARM = (255, 204, 130)
DOORS = [(150, 30, 36), (30, 60, 110), (36, 90, 60), (30, 30, 34), (110, 70, 40), (90, 30, 80)]
SKIN_LEG = (196, 200, 204)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def tcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", -6.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.4), kw.get("tz", 0.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def _dk(kw, key):
    return float(kw.get("dark", {}).get(key, 0.0))


def _ok(kw, key):
    return float(kw.get("open", {}).get(key, 0.0))


def our_x0(i):
    return -1.3 + HW * i


def opp_x0(j):
    return -1.6 + HW * j


def door_c(row, i):
    """Centre x of a door (row 's' ours, 'o' across)."""
    return (our_x0(i) if row == "s" else opp_x0(i)) + .75


def out_light(kw):
    L = [(-3.3 + 9.2 * k, 4.2, -1.5, .9, (1.25, .85, .45), 4.5) for k in range(-3, 4)]
    L += [(-1.4 + 9.2 * k, 4.2, -9.5, .9, (1.25, .85, .45), 4.5) for k in range(-3, 4)]
    for i in range(-4, 5):  # door lamps of the lit houses
        L.append((door_c("s", i), 2.3, -.3, .35 * (1 - _dk(kw, "s%d" % i)), (1.2, .95, .7), 1.6))
        L.append((door_c("o", i), 2.3, OPP_Z + .3, .35 * (1 - _dk(kw, "o%d" % i)), (1.2, .95, .7), 1.6))
    return Lamps((.34, .38, .56), L)


def in_light(kw):
    lp = kw.get("lamp", 1.0)
    return Lamps((.24 + .12 * lp, .22 + .1 * lp, .26 + .06 * lp),
                 [(-.95, 1.15, 3.4, .75 * lp, (1.2, .95, .66), 2.0), (2.9, 1.3, 3.9, .7 * lp, (1.2, .95, .66), 2.4),
                  (-.5, 2.5, 2.4, .35 * lp, (1.1, .98, .85), 3.0)])


def actor_light(kw):
    Li, Lo = in_light(kw), out_light(kw)
    return lambda x, y, z: (Li if z > 0 else Lo).mul(x, y, z)


def in_grandpa(x, y, z):
    return z > 0 and -1.3 < x < 3.3


# ------------------------------------------------------------------ outside
def _sky(P, d, c, t):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(18, 22, 44), w=0)
    for i in range(60):
        a = _h(i, 1) * 2 * math.pi
        el = .15 + _h(i, 2) * .8
        q = (P.pos[0] + math.cos(a) * 80, P.pos[1] + el * 60, P.pos[2] + math.sin(a) * 80)
        if P.depth(*q) > 1:
            circ(d, c, *P.p(*q), 1.1 + _h(i, 3), fill=(210, 214, 236), w=0)


def _ground(P, d, c, L):
    X0, X1 = P.pos[0] - 40, P.pos[0] + 40
    # road (snow with darker tyre tracks), kerbs, pavements
    _grid(P, d, c, L, (176, 182, 200), "y", 0.0, X0, X1, -9.2, -1.8, 16, 6)
    for zz in (-3.4, -4.4, -6.6, -7.6):
        P.quad(d, c, [(X0, .005, zz - .22), (X1, .005, zz - .22), (X1, .005, zz + .22), (X0, .005, zz + .22)],
               L.tone((150, 156, 176), P.pos[0], 0, zz), w=0)
    for z0, z1, ez in ((-1.8, 0.0, -1.8), (OPP_Z, -9.2, -9.2)):
        _grid(P, d, c, L, SNOW, "y", .12, X0, X1, z0, z1, 16, 2)
        P.quad(d, c, [(X0, 0, ez), (X1, 0, ez), (X1, .12, ez), (X0, .12, ez)], L.tone((150, 150, 160), P.pos[0], .06, ez), w=1)


def _window(P, d, c, L, x0, x1, y0, y1, z, nz, lit, seed, t, curtain=0.0):
    """A sash window on a facade plane z (nz = which way it faces): lit (warm, curtains, a lamp) or dark."""
    e = nz * .02
    q = [(x0, y0, z + e), (x1, y0, z + e), (x1, y1, z + e), (x0, y1, z + e)]
    dark_col = L.tone((40, 46, 70), (x0 + x1) / 2, y0, z)
    col = mix(dark_col, WARM, lit)
    P.quad(d, c, q, col, w=0)
    if lit > .05:  # curtains half drawn and the shape of a lampshade
        for side in (0, 1):
            cx = x0 if side == 0 else x1
            ww = (x1 - x0) * (.22 + .1 * _h(seed, side))
            xx = cx + ww if side == 0 else cx - ww
            P.quad(d, c, [(cx, y0, z + e * 2), (xx, y0, z + e * 2), (xx, y1, z + e * 2), (cx, y1, z + e * 2)],
                   mix(dark_col, (196, 120, 80) if seed % 2 else (150, 60, 60), lit), w=0)
        if _h(seed, 5) > .4:
            lx = x0 + (x1 - x0) * (.3 + .4 * _h(seed, 6))
            P.quad(d, c, [(lx - .18, y0 + .35, z + e * 2), (lx + .18, y0 + .35, z + e * 2), (lx + .12, y0 + .62, z + e * 2),
                          (lx - .12, y0 + .62, z + e * 2)], mix(dark_col, (255, 236, 190), lit), w=0)
    else:  # a faint reflection of the street lamps
        P.quad(d, c, [(x0 + .15, y0 + .2, z + e * 2), (x0 + .35, y0 + .2, z + e * 2), (x0 + .55, y1 - .1, z + e * 2),
                      (x0 + .35, y1 - .1, z + e * 2)], L.tone((70, 76, 104), x0, y0, z), w=0)
    if curtain > 0:  # heavy curtains drawn shut (Grandpa's window, from outside)
        mx = (x0 + x1) / 2
        for side in (-1, 1):
            cx = x0 if side < 0 else x1
            xx = lerp(cx, mx, curtain)
            P.quad(d, c, [(cx, y0, z + e * 3), (xx, y0, z + e * 3), (xx, y1, z + e * 3), (cx, y1, z + e * 3)], (170, 90, 60), w=0)
    fc = L.tone((232, 230, 222), (x0 + x1) / 2, y0, z)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)),
                 ((x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)), (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1))):
        P.seg(d, c, (a[0], a[1], z + e * 4), (b[0], b[1], z + e * 4), w=max(1.0, P.F * .05 / max(.3, P.depth(a[0], a[1], z))), fill=fc)
    # stone sill with snow
    P.box(d, c, x0 - .1, y0 - .1, z + (nz * .0), x1 + .1, y0, z + nz * .14, L.tone(STONE, x0, y0, z), w=1)
    P.quad(d, c, [(x0 - .1, y0 + .001, z), (x1 + .1, y0 + .001, z), (x1 + .1, y0 + .05, z + nz * .14), (x0 - .1, y0 + .05, z + nz * .14)],
           L.tone(SNOW, x0, y0, z), w=0)


def _door_leaf(P, d, c, L, x0, x1, z, nz, col, k, inside_col, frost_img=None, from_in=False, slot=0.0, eyes=0.0, num=None):
    """A front door (hinged at x0) swinging into the house by k (0 shut .. 1 open 80 deg). Draws the dark/warm doorway,
    then the leaf. nz = the side the street is on (-1 for our row, +1 across)."""
    y1 = 2.05
    # doorway (the hall behind)
    P.quad(d, c, [(x0, 0, z), (x1, 0, z), (x1, y1, z), (x0, y1, z)], inside_col, w=0)
    a = math.radians(80 * k)
    wdt = x1 - x0
    def D(u, y, e=0.0):
        return (x0 + math.cos(a) * u * wdt, y, z - nz * math.sin(a) * u * wdt + nz * e)
    leaf = [D(0, 0), D(1, 0), D(1, y1), D(0, y1)]
    P.quad(d, c, leaf, L.tone(col, (x0 + x1) / 2, 1.0, z), w=1.6)
    # panels, frosted panes, letterbox, knob, number
    for (u0, u1, v0, v1) in ((.12, .44, .2, .9), (.56, .88, .2, .9), (.12, .44, 1.0, 1.45), (.56, .88, 1.0, 1.45)):
        P.quad(d, c, [D(u0, v0, .01), D(u1, v0, .01), D(u1, v1, .01), D(u0, v1, .01)], L.tone(shade(col, .82), (x0 + x1) / 2, v0, z), w=1)
    panes = [[D(.12, 1.56, .012), D(.44, 1.56, .012), D(.44, 1.94, .012), D(.12, 1.94, .012)],
             [D(.56, 1.56, .012), D(.88, 1.56, .012), D(.88, 1.94, .012), D(.56, 1.94, .012)]]
    for pn in panes:
        P.quad(d, c, pn, L.tone((220, 214, 190), (x0 + x1) / 2, 1.7, z) if frost_img is None else (200, 196, 180), w=1.2)
    if frost_img is not None and k < .02:
        m = Image.new("L", d._image.size, 0)
        md = ImageDraw.Draw(m)
        for pn in panes:
            sp = P._clip(pn)
            if len(sp) >= 3:
                md.polygon([c.p(*q) for q in sp], fill=255)
        d._image.paste(frost_img, (0, 0), m)
        for pn in panes:
            P.quad(d, c, pn, None, w=1.4)
    # letterbox (brass frame; the flap opens into the house)
    ly = .95
    P.quad(d, c, [D(.3, ly - .05, .015), D(.7, ly - .05, .015), D(.7, ly + .05, .015), D(.3, ly + .05, .015)], L.tone((176, 140, 60), (x0 + x1) / 2, ly, z), w=1.2)
    if slot > 0:
        P.quad(d, c, [D(.33, ly - .03, .017), D(.67, ly - .03, .017), D(.67, ly + .03, .017), D(.33, ly + .03, .017)], (8, 8, 10), w=0)
        if eyes > 0:  # eyes looking in through the slot (pale skin, two wet dark eyes)
            P.quad(d, c, [D(.36, ly - .028, .018), D(.64, ly - .028, .018), D(.64, ly + .028, .018), D(.36, ly + .028, .018)],
                   mix((8, 8, 10), (180, 178, 170), eyes), w=0)
            for u in (.44, .56):
                ex, ey_ = P.p(*D(u, ly, .019))
                r = max(1.0, P.F * .013 / max(.2, P.depth(*D(u, ly, .019))))
                ell(d, c, ex, ey_, r * 1.3, r * eyes, fill=(240, 240, 236), w=0)
                circ(d, c, ex, ey_, r * .7 * eyes, fill=(10, 10, 12), w=0)
        if from_in:  # the flap hangs open inwards
            q = [D(.3, ly + .05, .015), D(.7, ly + .05, .015), D(.7, ly + .05 - .02 * slot, .015 + .1 * slot), D(.3, ly + .05 - .02 * slot, .015 + .1 * slot)]
            P.quad(d, c, q, L.tone((150, 118, 50), (x0 + x1) / 2, ly, z), w=1)
    else:
        P.seg(d, c, D(.32, ly, .016), D(.68, ly, .016), w=1, fill=(90, 70, 30))
    kx, ky = P.p(*D(.86, 1.05, .03))
    circ(d, c, kx, ky, max(1.2, P.F * .028 / max(.2, P.depth(*D(.86, 1.05, .03)))), fill=(196, 160, 70), w=1)
    if from_in:  # the peephole
        px, py = P.p(*D(.5, 1.5, .015))
        circ(d, c, px, py, max(1.0, P.F * .014 / max(.2, P.depth(*D(.5, 1.5, .015)))), fill=(176, 140, 60), w=1)
    elif num is not None and .5 < P.depth(*D(.5, 1.5)) < 14:
        px, py = P.p(*D(.5, 1.5, .015))
        rr = P.F * .07 / max(.3, P.depth(*D(.5, 1.5)))
        props.fit_text(d, c, str(num), px - rr, py - rr * .7, px + rr, py + rr * .7, color=(214, 180, 90), max_px=max(6, rr * 1.4))
    return leaf


def _house_ours(P, d, c, L, kw, t, i, cast_here, frost_img=None):
    x0 = our_x0(i)
    x1 = x0 + HW
    dk = _dk(kw, "s%d" % i)
    lit = 1 - dk
    door = (x0 + .3, x0 + 1.2)
    win = (x0 + 1.8, x0 + 4.0)
    z = 0.0
    if P.pos[2] > -.45 and x0 < P.pos[0] < x1:  # at the peephole / inside: only his own doorstep can be seen can be seen (through the open door)
        if i == 0:
            P.box(d, c, door[0] - .08, 0, -.32, door[1] + .08, .16, 0, L.tone(STONE, door[0], .1, -.2), w=1)
            P.quad(d, c, [(door[0] - .08, .161, -.32), (door[1] + .08, .161, -.32), (door[1] + .08, .161, 0), (door[0] - .08, .161, 0)],
                   L.tone(SNOW, door[0], .16, -.2), w=0)
            for a_ in cast_here:
                a_[3]()
        return
    _grid(P, d, c, L, BRICK, "z", z, x0, x1, 0, 5.4, 3, 4, holes=[(door[0], door[1], 0, 2.05), (win[0], win[1], .75, 2.05)],
          pat=lambda u, v: shade(BRICK, .92 + .12 * _h(int(u * 3) + 7 * i, int(v * 4))), w=0)
    P.seg(d, c, (x0, 0, z - .01), (x0, 5.4, z - .01), w=1, fill=shade(L.tone(BRICK, x0, 2, z), .7))
    # stone lintels
    for (a, b, y) in ((door[0] - .08, door[1] + .08, 2.05), (win[0] - .1, win[1] + .1, 2.05)):
        P.quad(d, c, [(a, y, z - .02), (b, y, z - .02), (b, y + .18, z - .02), (a, y + .18, z - .02)], L.tone(STONE, (a + b) / 2, y, z), w=1)
    # the doorstep with snow
    P.box(d, c, door[0] - .08, 0, -.32, door[1] + .08, .16, 0, L.tone(STONE, door[0], .1, -.2), w=1)
    P.quad(d, c, [(door[0] - .08, .161, -.32), (door[1] + .08, .161, -.32), (door[1] + .08, .161, 0), (door[0] - .08, .161, 0)],
           L.tone(SNOW, door[0], .16, -.2), w=0)
    inside = mix((10, 10, 14), (200, 150, 96), lit) if i else (220, 170, 110)
    gd = kw.get("gdoor", 0.0) if i == 0 else 0.0
    _door_leaf(P, d, c, L, door[0], door[1], z, -1, DOORS[i % len(DOORS)], gd, inside, num=2 * i + 12)
    # door lamp
    lx = (door[0] + door[1]) / 2
    q = (lx, 2.42, -.12)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .07 / P.depth(*q)
        if lit > 0:
            glow(d, c, circle=(sx, sy, r * 3), col=(255, 210, 140), alpha=.35 * lit, blur=r)
        rrect(d, c, sx - r * .6, sy - r, sx + r * .6, sy + r, r * .2, fill=mix((50, 50, 60), (255, 226, 160), lit), w=1)
    g_lit = lit if i else 1.0
    _window(P, d, c, L, win[0], win[1], .75, 2.05, z, -1, g_lit, i * 3 + 1, t, curtain=kw.get("curtain", 0.0) if i == 0 else 0.0)
    for k_, (a, b) in enumerate(((x0 + .3, x0 + 1.5), (x0 + 2.0, x0 + 4.1))):
        _grid(P, d, c, L, BRICK, "z", z, a - .01, b + .01, 2.05, 5.4, 1, 1, holes=[(a, b, 3.2, 4.35)], w=0)
        _window(P, d, c, L, a, b, 3.2, 4.35, z, -1, lit * (1 if _h(i, k_ + 9) > .45 else 0), i * 3 + 2 + k_, t)
    # eaves + roof slope with snow, chimney stack on the party wall
    P.quad(d, c, [(x0, 5.4, z - .25), (x1, 5.4, z - .25), (x1, 7.0, 2.8), (x0, 7.0, 2.8)], L.tone((206, 212, 230), x0, 6, 1), w=1)
    P.box(d, c, x0 - .35, 6.2, .6, x0 + .35, 7.9, 1.3, L.tone(BRICK, x0, 7, 1), w=1)
    P.box(d, c, x0 - .4, 7.9, .55, x0 + .4, 8.0, 1.35, L.tone(SNOW, x0, 8, 1), w=1)
    for a_ in cast_here:
        a_[3]()


def _house_opp(P, d, c, L, kw, t, j, cast_in, cast_step):
    x0 = opp_x0(j)
    x1 = x0 + HW
    dk = _dk(kw, "o%d" % j)
    lit = 1 - dk
    door = (x0 + .3, x0 + 1.2)
    win = (x0 + 1.8, x0 + 4.0)
    z = OPP_Z
    ok = _ok(kw, "o%d" % j)
    # the hall behind an open door, then whoever is in it, then the wall with its hole, then the leaf
    inside = mix((8, 8, 12), (214, 160, 100), lit)
    if ok > 0:
        _box(P, d, c, L, door[0], 0, z - 2.5, door[1], 2.05, z - .02, (10, 10, 14), w=0)
        P.quad(d, c, [(door[0], 0, z - 2.4), (door[1], 0, z - 2.4), (door[1], 2.05, z - 2.4), (door[0], 2.05, z - 2.4)], inside, w=0)
        P.quad(d, c, [(door[0], 0, z), (door[1], 0, z), (door[1], 0, z - 2.4), (door[0], 0, z - 2.4)], shade(inside, .7), w=0)
        for a_ in cast_in:
            a_[3]()
    _grid(P, d, c, L, BRICK_O, "z", z, x0, x1, 0, 5.4, 3, 4, holes=[(door[0], door[1], 0, 2.05), (win[0], win[1], .75, 2.05)],
          pat=lambda u, v: shade(BRICK_O, .92 + .12 * _h(int(u * 3) + 5 * j, int(v * 4) + 2)), w=0)
    P.seg(d, c, (x0, 0, z + .01), (x0, 5.4, z + .01), w=1, fill=shade(L.tone(BRICK_O, x0, 2, z), .7))
    for (a, b, y) in ((door[0] - .08, door[1] + .08, 2.05), (win[0] - .1, win[1] + .1, 2.05)):
        P.quad(d, c, [(a, y, z + .02), (b, y, z + .02), (b, y + .18, z + .02), (a, y + .18, z + .02)], L.tone(STONE, (a + b) / 2, y, z), w=1)
    P.box(d, c, door[0] - .08, 0, z, door[1] + .08, .16, z + .32, L.tone(STONE, door[0], .1, z + .2), w=1)
    P.quad(d, c, [(door[0] - .08, .161, z), (door[1] + .08, .161, z), (door[1] + .08, .161, z + .32), (door[0] - .08, .161, z + .32)],
           L.tone(SNOW, door[0], .16, z + .2), w=0)
    if ok <= 0:
        _door_leaf(P, d, c, L, door[0], door[1], z, 1, DOORS[(j + 3) % len(DOORS)], 0.0, inside, num=2 * j + 13)
    else:
        # the open leaf swings into the hall: draw it after the people who went in? it is at the hinge side, behind them
        a = math.radians(80 * ok)
        wdt = door[1] - door[0]
        leaf = [(door[0], 0, z), (door[0] + math.cos(a) * wdt, 0, z - math.sin(a) * wdt),
                (door[0] + math.cos(a) * wdt, 2.05, z - math.sin(a) * wdt), (door[0], 2.05, z)]
        P.quad(d, c, leaf, L.tone(DOORS[(j + 3) % len(DOORS)], door[0], 1, z - .3), w=1.4)
    lx = (door[0] + door[1]) / 2
    q = (lx, 2.42, z + .12)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .07 / P.depth(*q)
        if lit > 0:
            glow(d, c, circle=(sx, sy, r * 3), col=(255, 210, 140), alpha=.35 * lit, blur=r)
        rrect(d, c, sx - r * .6, sy - r, sx + r * .6, sy + r, r * .2, fill=mix((50, 50, 60), (255, 226, 160), lit), w=1)
    _window(P, d, c, L, win[0], win[1], .75, 2.05, z, 1, lit, j * 5 + 3, t)
    for k_, (a, b) in enumerate(((x0 + .3, x0 + 1.5), (x0 + 2.0, x0 + 4.1))):
        _grid(P, d, c, L, BRICK_O, "z", z, a - .01, b + .01, 2.05, 5.4, 1, 1, holes=[(a, b, 3.2, 4.35)], w=0)
        _window(P, d, c, L, a, b, 3.2, 4.35, z, 1, lit * (1 if _h(j, k_ + 3) > .4 else 0), j * 5 + 4 + k_, t)
    P.quad(d, c, [(x0, 5.4, z + .25), (x1, 5.4, z + .25), (x1, 7.0, z - 2.8), (x0, 7.0, z - 2.8)], L.tone((206, 212, 230), x0, 6, z), w=1)
    P.box(d, c, x0 - .35, 6.2, z - 1.3, x0 + .35, 7.9, z - .6, L.tone(BRICK_O, x0, 7, z), w=1)
    P.box(d, c, x0 - .4, 7.9, z - 1.35, x0 + .4, 8.0, z - .55, L.tone(SNOW, x0, 8, z), w=1)
    for a_ in cast_step:
        a_[3]()


def _lamppost(P, d, c, L, x, z, t):
    if P.depth(x, 2, z) < .4:
        return
    P.box(d, c, x - .06, 0, z - .06, x + .06, 4.0, z + .06, L.tone((40, 44, 52), x, 2, z), w=1)
    side = 1 if z > -5 else -1
    P.seg(d, c, (x, 4.0, z), (x, 4.2, z - side * .3), w=max(1, P.F * .05 / P.depth(x, 4, z)), fill=(40, 44, 52))
    q = (x, 4.15, z - side * .35)
    sx, sy = P.p(*q)
    r = P.F * .12 / max(.3, P.depth(*q))
    glow(d, c, circle=(sx, sy, r * 4), col=(255, 190, 110), alpha=.3, blur=r * 2)
    ell(d, c, sx, sy, r, r * .6, fill=(255, 220, 150), w=1)


def _flakes(P, d, c, L, t, kw):
    k = kw.get("snowfall", 1.0)
    if k <= 0:
        return
    cx, cy, cz = P.pos
    span = 14.0
    for i in range(int(320 * k)):
        h1, h2, h3, h4 = _h(i, 1), _h(i, 2), _h(i, 3), _h(i, 4)
        X = cx + ((h1 * span - (cx % span)) % span) - span / 2
        Z = cz + ((h2 * span - (cz % span)) % span) - span / 2
        if Z > -.05 or Z < OPP_Z + .05:
            continue
        Y = (h3 * 9.0 - t * (.45 + .3 * h4)) % 9.0
        X += math.sin(t * .7 + i) * .2
        dep = P.depth(X, Y, Z)
        if dep < .6 or dep > 30:
            continue
        sx, sy = P.p(X, Y, Z)
        if not (-20 < sx < W + 20 and -20 < sy < H + 20):
            continue
        r = min(4.0, max(.6, P.F * .016 / dep))
        circ(d, c, sx, sy, r, fill=(236, 240, 255), w=0)


def _outside(P, d, c, kw, t, cast_out, frost_img=None):
    L = out_light(kw)
    _sky(P, d, c, t)
    _ground(P, d, c, L)
    xs = range(int((P.pos[0] - 40) // HW) - 1, int((P.pos[0] + 40) // HW) + 2)
    items = []
    for j in xs:
        x0 = opp_x0(j)
        inn = [q for q in cast_out if q[2] < OPP_Z - .02 and x0 <= q[0] < x0 + HW]
        step = []
        f = lambda j=j, inn=inn: _house_opp(P, d, c, L, kw, t, j, sorted(inn, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])), step)
        f._wall = True
        items.append((P.depth(x0 + HW / 2, 2.5, OPP_Z), f))
    for i in xs:
        x0 = our_x0(i)
        f = lambda i=i: _house_ours(P, d, c, L, kw, t, i, [], frost_img)
        f._wall = True
        items.append((P.depth(x0 + HW / 2, 2.5, 0.0), f))
    for k in range(-5, 6):
        items.append((P.depth(-3.3 + 9.2 * k, 2, -1.5), lambda k=k: _lamppost(P, d, c, L, -3.3 + 9.2 * k, -1.5, t)))
        items.append((P.depth(-1.4 + 9.2 * k, 2, -9.5), lambda k=k: _lamppost(P, d, c, L, -1.4 + 9.2 * k, -9.5, t)))
    for q in cast_out:
        if q[2] >= OPP_Z - .02:
            # people on the street / doorsteps: sort a bit in front of the wall they stand against
            items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    walls = [it for it in items if getattr(it[1], "_wall", False)]
    rest = [it for it in items if not getattr(it[1], "_wall", False)]
    for _, fn in sorted(walls, key=lambda v: -v[0]):  # the two rows of houses are planes behind everything on the street
        fn()
    for _, fn in sorted(rest, key=lambda v: -v[0]):
        fn()
    _flakes(P, d, c, L, t, kw)


# ------------------------------------------------------------------ inside Grandpa's house
WALLPAPER = (110, 132, 106)
WALL_R = (196, 170, 140)
FLOORB = (120, 84, 56)
RUNNER = (140, 40, 44)


def _leg_pts(kw):
    lg = kw.get("leg")
    if not lg or lg.get("k", 0) <= 0:
        return None
    path = lg.get("path") or [[-.55, .95, -.4], [-.55, .95, .22], [-.56, .62, .42], [-.6, .06, .58], [-.66, .06, 1.25],
                               [-.58, .06, 1.9], [-.5, .06, 2.55]]
    segs = [math.dist(a, b) for a, b in zip(path, path[1:])]
    total = sum(segs)
    want = lg["k"] * total
    pts, acc = [path[0]], 0.0
    for a, b, s_ in zip(path, path[1:], segs):
        if acc + s_ >= want:
            u = (want - acc) / max(1e-6, s_)
            pts.append([a[i] + (b[i] - a[i]) * u for i in range(3)])
            return pts, lg
        pts.append(b)
        acc += s_
    return pts, lg


def _leg(P, d, c, L, kw, t):
    """The long pale leg coming through the letterbox: a thin tube along the path, a bony knee at every bend, a long foot."""
    r = _leg_pts(kw)
    if not r:
        return
    pts, lg = r
    pts = [p for p in pts]
    # clip to the inside of the door (z > 0.02): the rest is outside the house
    inner = []
    for a, b in zip(pts, pts[1:]):
        if b[2] <= .02:
            continue
        if a[2] < .02:
            u = (.02 - a[2]) / (b[2] - a[2])
            a = [a[i] + (b[i] - a[i]) * u for i in range(3)]
        inner.append((a, b))
    col = L.tone(SKIN_LEG, -.5, .5, .6)
    cloth = L.tone((30, 30, 38), -.5, .5, .6)
    # the trouser leg (black, far too long, kinked at every bend) and the bare pale ankle over the last 0.3 m
    total = sum(math.dist(a, b) for a, b in inner)
    acc = 0.0
    parts = []
    for a, b in inner:
        L_ = math.dist(a, b)
        cut = total - .3
        if acc + L_ <= cut:
            parts.append((a, b, cloth))
        elif acc >= cut:
            parts.append((a, b, col))
        else:
            u = (cut - acc) / L_
            m = [a[i] + (b[i] - a[i]) * u for i in range(3)]
            parts += [(a, m, cloth), (m, b, col)]
        acc += L_
    for a, b, cc in parts:
        wd = .13 if cc is cloth else .085
        P.seg(d, c, tuple(a), tuple(b), w=max(2, P.F * (wd + .02) / max(.2, P.depth(*a))), fill=OUT)
    for a, b, cc in parts:
        wd = .13 if cc is cloth else .085
        P.seg(d, c, tuple(a), tuple(b), w=max(1.4, P.F * wd / max(.2, P.depth(*a))), fill=cc)
    for (a, b) in inner[1:]:  # a bony bulge at every bend (more knees than a leg should have)
        if P.depth(*a) > .15 and a[2] > .25:
            sx, sy = P.p(*a)
            rr = P.F * .06 / P.depth(*a)
            cc = cloth if acc - .3 > 0 else col
            circ(d, c, sx, sy, rr, fill=shade(cloth, 1.25), w=max(1, rr * .14))
    if not inner:
        return
    tip, prev = inner[-1][1], inner[-1][0]
    if P.depth(*tip) < .15:
        return
    # the foot: long, bony, five long toes that spread and curl (toes 0..1); it follows the last piece of the leg in 3D
    dv = [tip[i] - prev[i] for i in range(3)]
    n = math.sqrt(sum(q * q for q in dv)) or 1.0
    dv = [q / n for q in dv]
    hz = math.hypot(dv[0], dv[2]) or 1.0
    sx_, sz_ = -dv[2] / hz, dv[0] / hz   # sideways (horizontal)
    toes = lg.get("toes", 0.0)
    heel = tip
    ball = [tip[i] + dv[i] * .24 for i in range(3)]
    ball[1] = max(.035, ball[1])
    sole = [(heel[0] + sx_ * .045, heel[1], heel[2] + sz_ * .045), (ball[0] + sx_ * .065, ball[1], ball[2] + sz_ * .065),
            (ball[0] - sx_ * .065, ball[1], ball[2] - sz_ * .065), (heel[0] - sx_ * .045, heel[1], heel[2] - sz_ * .045)]
    heel_pts = [(heel[0] + sx_ * .045 * math.cos(a_) - dv[0] * .05 * math.sin(a_), heel[1] + .025, heel[2] + sz_ * .045 * math.cos(a_) - dv[2] * .05 * math.sin(a_))
                for a_ in [k * math.pi / 6 for k in range(7)]]
    P.quad(d, c, heel_pts[::-1] + [(sole[1][0], sole[1][1] + .025, sole[1][2]), (sole[2][0], sole[2][1] + .025, sole[2][2])], col, w=2)
    for i in range(5):
        v = -.052 + .026 * i
        b0 = (ball[0] + sx_ * v, ball[1] + .02, ball[2] + sz_ * v)
        ln = .075 + .02 * (i in (1, 2)) - .012 * (i == 4)
        spread = v * (1.2 + 1.6 * toes)
        d1 = (dv[0] + sx_ * spread * 4, dv[1], dv[2] + sz_ * spread * 4)
        mid = (b0[0] + d1[0] * ln * .6, b0[1] + d1[1] * ln * .6 + .01, b0[2] + d1[2] * ln * .6)
        tipq = (mid[0] + d1[0] * ln * .45 * (1 - toes * .6), max(.0, mid[1] + d1[1] * ln * .45 - .05 * toes), mid[2] + d1[2] * ln * .45 * (1 - toes * .6))
        for (a, b) in ((b0, mid), (mid, tipq)):
            if P.depth(*a) > .1 and P.depth(*b) > .1:
                wt = .062 if i == 0 else .05
                P.seg(d, c, a, b, w=max(1.4, P.F * (wt + .013) / P.depth(*a)), fill=OUT)
                P.seg(d, c, a, b, w=max(1, P.F * wt / P.depth(*a)), fill=col)
        if P.depth(*tipq) > .1:
            sx, sy = P.p(*tipq)
            circ(d, c, sx, sy, max(.8, P.F * .009 / P.depth(*tipq)), fill=(140, 136, 128), w=0)


def _hall(P, d, c, kw, t, cast_in, frost_img):
    L = in_light(kw)
    x0, x1, z0, z1 = HALL
    gd = kw.get("gdoor", 0.0)
    dx0, dx1 = -1.0, -.1
    # floor boards + runner + doormat
    _grid(P, d, c, L, FLOORB, "y", 0.0, x0, x1, z0, z1, 3, 8, pat=lambda u, v: shade(FLOORB, .9 + .14 * _h(int(u * 6), 1)), w=0)
    P.quad(d, c, [(-.95, .004, .8), (-.15, .004, .8), (-.15, .004, z1), (-.95, .004, z1)], L.tone(RUNNER, -.55, 0, 2.5), w=1)
    P.quad(d, c, [(-.98, .006, .05), (-.12, .006, .05), (-.12, .006, .7), (-.98, .006, .7)], L.tone((110, 90, 60), -.55, 0, .4), w=1)
    # walls: front (with the door hole), left (party wall), right (to the front room, with its doorway), back, ceiling
    _grid(P, d, c, L, WALLPAPER, "z", 0.0, x0, x1, 0, CEIL, 2, 3, holes=[(dx0, dx1, 0, 2.05)], w=0)
    _grid(P, d, c, L, WALLPAPER, "x", x0, z0, z1, 0, CEIL, 6, 3, w=0)
    _grid(P, d, c, L, WALLPAPER, "x", x1, z0, z1, 0, CEIL, 6, 3, holes=[(.9, 1.7, 0, 2.05)], w=0)
    _grid(P, d, c, L, WALLPAPER, "z", z1, x0, x1, 0, CEIL, 2, 3, holes=[(-.9, -.1, 0, 2.0)], w=0)
    P.quad(d, c, [(-.9, 0, z1 - .01), (-.1, 0, z1 - .01), (-.1, 2.0, z1 - .01), (-.9, 2.0, z1 - .01)], (14, 12, 12), w=1)
    _grid(P, d, c, L, (214, 208, 196), "y", CEIL, x0, x1, z0, z1, 2, 4, w=0)
    # dado rail + skirting
    for xx in (x0 + .005, x1 - .005):
        P.seg(d, c, (xx, .9, z0), (xx, .9, z1), w=1.5, fill=L.tone((80, 60, 40), xx, .9, 2))
        P.quad(d, c, [(xx, 0, z0), (xx, 0, z1), (xx, .12, z1), (xx, .12, z0)], L.tone((230, 226, 214), xx, .1, 2), w=1)
    # the doorway into the front room (warm light spilling)
    P.quad(d, c, [(x1, 0, .9), (x1, 0, 1.7), (x1, 2.05, 1.7), (x1, 2.05, .9)], L.tone((230, 180, 120), x1, 1, 1.3), w=1.4)
    # coat hooks with Grandpa's other coat and an umbrella
    P.quad(d, c, [(x0 + .01, 1.65, 1.0), (x0 + .01, 1.65, 2.0), (x0 + .01, 1.75, 2.0), (x0 + .01, 1.75, 1.0)], L.tone((90, 60, 40), x0, 1.7, 1.5), w=1)
    P.quad(d, c, [(x0 + .03, 1.66, 1.2), (x0 + .03, 1.66, 1.6), (x0 + .14, .75, 1.65), (x0 + .14, .75, 1.15)], L.tone((70, 80, 70), x0, 1.2, 1.4), w=1.4)
    # side table with the lamp and an old phone, a mirror over it
    tz = 3.4
    _box(P, d, c, L, x0, 0, tz - .3, x0 + .38, .78, tz + .3, (100, 70, 46), w=1.2)
    P.box(d, c, x0 + .12, .78, tz - .06, x0 + .24, 1.05, tz + .06, L.tone((210, 190, 150), x0 + .2, .9, tz), w=1)
    q = [(x0 + .05, 1.05, tz - .16), (x0 + .33, 1.05, tz - .16), (x0 + .28, 1.3, tz - .1), (x0 + .1, 1.3, tz - .1)]
    P.quad(d, c, q, (255, 226, 160) if kw.get("lamp", 1.0) > .5 else (90, 80, 60), w=1.2)
    P.quad(d, c, [(x0 + .01, 1.35, tz - .35), (x0 + .01, 1.35, tz + .35), (x0 + .01, 2.0, tz + .35), (x0 + .01, 2.0, tz - .35)],
           L.tone((70, 80, 96), x0, 1.6, tz), w=2)
    # the door (frosted panes show the blurred street)
    _door_inside(P, d, c, L, kw, gd, frost_img)
    items = [(P.depth(q[0], q[1] + .9, q[2]), q[3]) for q in cast_in]
    items.append((P.depth(-.5, .1, 1.2), lambda: _leg(P, d, c, L, kw, t)))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def _door_inside(P, d, c, L, kw, gd, frost_img):
    """Grandpa's front door seen from the hall: hinged at x -1.0, swings into the hall (+z)."""
    dx0, dx1, y1 = -1.0, -.1, 2.05
    a = math.radians(-80 * gd)
    wdt = dx1 - dx0
    def D(u, y, e=0.0):
        return (dx0 + math.cos(a) * u * wdt, y, -math.sin(a) * u * wdt + e)
    col = shade(DOORS[0], .9)
    P.quad(d, c, [D(0, 0, .02), D(1, 0, .02), D(1, y1, .02), D(0, y1, .02)], L.tone(col, -.55, 1, .3), w=1.6)
    for (u0, u1, v0, v1) in ((.12, .44, .2, .9), (.56, .88, .2, .9), (.12, .44, 1.0, 1.45), (.56, .88, 1.0, 1.45)):
        P.quad(d, c, [D(u0, v0, .025), D(u1, v0, .025), D(u1, v1, .025), D(u0, v1, .025)], L.tone(shade(col, .82), -.55, v0, .3), w=1)
    panes = [[D(.12, 1.56, .026), D(.44, 1.56, .026), D(.44, 1.94, .026), D(.12, 1.94, .026)],
             [D(.56, 1.56, .026), D(.88, 1.56, .026), D(.88, 1.94, .026), D(.56, 1.94, .026)]]
    for pn in panes:
        P.quad(d, c, pn, (178, 170, 156), w=1.2)
    if frost_img is not None and gd < .02:
        m = Image.new("L", d._image.size, 0)
        md = ImageDraw.Draw(m)
        for pn in panes:
            sp = P._clip(pn)
            if len(sp) >= 3:
                md.polygon([c.p(*q) for q in sp], fill=255)
        d._image.paste(frost_img, (0, 0), m)
        for pn in panes:
            P.quad(d, c, pn, None, w=1.6)
    ly = .95
    slot, eyes = kw.get("slot", 0.0), kw.get("eyes", 0.0)
    P.quad(d, c, [D(.3, ly - .055, .028), D(.7, ly - .055, .028), D(.7, ly + .055, .028), D(.3, ly + .055, .028)], L.tone((176, 140, 60), -.55, ly, .3), w=1.2)
    P.quad(d, c, [D(.33, ly - .03, .03), D(.67, ly - .03, .03), D(.67, ly + .03, .03), D(.33, ly + .03, .03)], (20, 16, 12), w=0)
    if slot > 0:
        if eyes > 0:  # eyes looking in through the slot (pale skin, two wet dark eyes)
            P.quad(d, c, [D(.36, ly - .026, .031), D(.64, ly - .026, .031), D(.64, ly + .026, .031), D(.36, ly + .026, .031)],
                   mix((20, 16, 12), (176, 174, 166), eyes), w=0)
            for u, look in ((.45, 0), (.57, 0)):
                q = D(u, ly + .003, .032)
                if P.depth(*q) > .1:
                    ex, ey_ = P.p(*q)
                    r = max(1.0, P.F * .016 / P.depth(*q))
                    ell(d, c, ex, ey_, r * 1.35, r * .95 * eyes, fill=(238, 238, 232), w=max(.6, r * .12))
                    circ(d, c, ex + r * .2, ey_, r * .62 * eyes, fill=(10, 10, 12), w=0)
        # the inner flap swings up and in (hinged at its top)
        fl = [D(.3, ly + .055, .03), D(.7, ly + .055, .03), D(.7, ly + .055 - .11 * math.cos(1.25 * slot), .03 + .11 * math.sin(1.25 * slot)),
              D(.3, ly + .055 - .11 * math.cos(1.25 * slot), .03 + .11 * math.sin(1.25 * slot))]
        P.quad(d, c, fl, L.tone((190, 154, 70), -.55, ly, .3), w=1.2)
    else:
        P.quad(d, c, [D(.3, ly - .055, .032), D(.7, ly - .055, .032), D(.7, ly + .055, .032), D(.3, ly + .055, .032)], L.tone((190, 154, 70), -.55, ly, .3), w=1.2)
    for (u, y, r_) in ((.86, 1.05, .03), (.5, 1.5, .014)):  # knob, peephole
        q = D(u, y, .04)
        if P.depth(*q) > .1:
            sx, sy = P.p(*q)
            circ(d, c, sx, sy, max(1.2, P.F * r_ / P.depth(*q)), fill=(196, 160, 70), w=1)
    # the bolt and chain
    q0, q1 = D(.92, 1.25, .04), D(.92, 1.35, .04)
    P.seg(d, c, q0, q1, w=max(1, P.F * .02 / max(.2, P.depth(*q0))), fill=(150, 150, 160))


def _room(P, d, c, kw, t, cast_in):
    L = in_light(kw)
    x0, x1, z0, z1 = ROOM
    win = (.5, 2.7, .75, 2.05)
    _grid(P, d, c, L, FLOORB, "y", 0.0, x0, x1, z0, z1, 4, 5, pat=lambda u, v: shade(FLOORB, .9 + .14 * _h(int(u * 6), 2)), w=0)
    P.quad(d, c, [(.6, .004, 1.0), (2.7, .004, 1.0), (2.7, .004, 3.6), (.6, .004, 3.6)], L.tone((150, 60, 50), 1.6, 0, 2.3), w=1)
    _grid(P, d, c, L, WALL_R, "z", 0.0, x0, x1, 0, CEIL, 3, 3, holes=[(win[0], win[1], win[2], win[3])], w=0)
    # what can be seen of the hall through the doorway: its far wall, the inside of the front door wall, its floor
    hx0 = HALL[0]
    P.quad(d, c, [(hx0, 0, 0), (hx0, 0, 5.5), (hx0, CEIL, 5.5), (hx0, CEIL, 0)], L.tone(WALLPAPER, hx0, 1, 1.3), w=0)
    P.quad(d, c, [(hx0, 0, 0.01), (x0, 0, 0.01), (x0, CEIL, 0.01), (hx0, CEIL, 0.01)], L.tone(WALLPAPER, -.5, 1, .1), w=0)
    P.quad(d, c, [(-1.0, 0, 0.02), (-.1, 0, 0.02), (-.1, 2.05, 0.02), (-1.0, 2.05, 0.02)], L.tone(shade(DOORS[0], .9), -.55, 1, .3), w=1.4)
    P.quad(d, c, [(hx0, 0, 0), (x0, 0, 0), (x0, 0, 5.5), (hx0, 0, 5.5)], L.tone(FLOORB, -.5, 0, 1.3), w=0)
    P.quad(d, c, [(-.95, .004, .8), (-.15, .004, .8), (-.15, .004, 5.5), (-.95, .004, 5.5)], L.tone(RUNNER, -.55, 0, 2.5), w=0)
    _grid(P, d, c, L, WALL_R, "x", x0, z0, z1, 0, CEIL, 4, 3, holes=[(.9, 1.7, 0, 2.05)], w=0)
    _grid(P, d, c, L, WALL_R, "x", x1, z0, z1, 0, CEIL, 4, 3, w=0)
    _grid(P, d, c, L, WALL_R, "z", z1, x0, x1, 0, CEIL, 3, 3, w=0)
    _grid(P, d, c, L, (220, 214, 200), "y", CEIL, x0, x1, z0, z1, 3, 3, w=0)
    # the window from inside: deep reveal, frame, net curtain (sheer), heavy curtains (curtain 0..1 = drawn shut)
    for (a, b, cc) in (((win[0], win[2], 0), (win[0], win[3], 0), 0), ((win[1], win[2], 0), (win[1], win[3], 0), 0)):
        pass
    fc = L.tone((236, 234, 226), 1.6, 1.4, .05)
    for a, b in (((win[0], win[2]), (win[1], win[2])), ((win[0], win[3]), (win[1], win[3])), ((win[0], win[2]), (win[0], win[3])),
                 ((win[1], win[2]), (win[1], win[3])), ((win[0], 1.4), (win[1], 1.4)), ((1.6, win[2]), (1.6, win[3]))):
        P.seg(d, c, (a[0], a[1], .02), (b[0], b[1], .02), w=max(1.5, P.F * .045 / max(.3, P.depth(a[0], a[1], .02))), fill=fc)
    P.box(d, c, win[0] - .1, win[2] - .06, 0, win[1] + .1, win[2], .2, L.tone((236, 234, 226), 1.6, .7, .1), w=1)
    cur = kw.get("curtain", 0.0)
    part = kw.get("part", 0.0)  # Nico holds one curtain aside
    mx = (win[0] + win[1]) / 2
    for side in (-1, 1):
        cx = win[0] - .25 if side < 0 else win[1] + .25
        inner = lerp(cx + (.32 if side < 0 else -.32), mx, cur)
        if side > 0:
            inner = lerp(inner, cx - .15, part)
        pts = [(cx, win[2] - .4, .12), (inner, win[2] - .4, .12), (inner, win[3] + .25, .12), (cx, win[3] + .25, .12)]
        P.quad(d, c, pts, L.tone((150, 50, 46), inner, 1.4, .12), w=1.6)
        for k in range(1, 4):
            xx = lerp(cx, inner, k / 4)
            P.seg(d, c, (xx, win[2] - .38, .121), (xx, win[3] + .24, .121), w=1, fill=L.tone((110, 34, 32), xx, 1.4, .12))
    P.seg(d, c, (win[0] - .35, win[3] + .27, .12), (win[1] + .35, win[3] + .27, .12), w=max(1.5, P.F * .03 / max(.3, P.depth(1.6, 2.3, .12))), fill=(90, 70, 40))
    # armchair, lamp table, mantel clock on the right wall
    items = []
    def chair():
        _box(P, d, c, L, 2.35, 0, 2.6, 3.15, .45, 3.4, (70, 90, 110), w=1.2)
        _box(P, d, c, L, 3.0, .45, 2.6, 3.15, 1.1, 3.4, (60, 80, 100), w=1.2)
        _box(P, d, c, L, 2.35, .45, 2.6, 3.0, .7, 2.75, (60, 80, 100), w=1.2)
        _box(P, d, c, L, 2.35, .45, 3.25, 3.0, .7, 3.4, (60, 80, 100), w=1.2)
    items.append((P.depth(2.75, .5, 3.0), chair))
    def lamp():
        _box(P, d, c, L, 2.75, 0, 3.6, 3.15, .62, 4.1, (100, 70, 46), w=1.2)
        P.box(d, c, 2.9, .62, 3.8, 3.0, .95, 3.9, L.tone((210, 190, 150), 2.95, .8, 3.85), w=1)
        P.quad(d, c, [(2.78, .95, 3.85), (3.12, .95, 3.85), (3.05, 1.25, 3.85), (2.85, 1.25, 3.85)], (255, 226, 160), w=1.2)
    items.append((P.depth(2.95, .6, 3.85), lamp))
    def mantel():
        _box(P, d, c, L, 3.0, 0, 1.2, 3.26, 1.15, 2.3, (226, 220, 206), w=1.2)
        P.quad(d, c, [(3.0, 0, 1.45), (3.0, 0, 2.05), (3.0, .8, 2.05), (3.0, .8, 1.45)], (20, 16, 14), w=1)
        _box(P, d, c, L, 3.04, 1.15, 1.6, 3.2, 1.45, 1.9, (90, 60, 36), w=1)
        q = (3.035, 1.31, 1.75)
        if P.depth(*q) > .2:
            sx, sy = P.p(*q)
            r = P.F * .1 / P.depth(*q)
            ell(d, c, sx, sy, r * .5, r, fill=(240, 236, 220), w=1)
    items.append((P.depth(3.1, .6, 1.75), mantel))
    for q in cast_in:
        items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def terrace(d, c, t=0.0, _cast=(), **kw):
    P = tcam(kw)
    cast_in = [q for q in _cast if in_grandpa(*q[:3])]
    cast_out = [q for q in _cast if not in_grandpa(*q[:3])]
    inside = P.pos[2] > 0
    if not inside:
        _outside(P, d, c, kw, t, cast_out)
        return
    _outside(P, d, c, kw, t, cast_out)
    frost = None
    if P.pos[0] < HALL[1]:  # in the hall: the frosted panes blur what is behind them
        frost = d._image.copy().filter(ImageFilter.GaussianBlur(c.ss * kw.get("frost", 4.5)))
        lum = frost.convert("L").point(lambda v: int(255 * min(1.0, .18 + 1.3 * v / 255)))
        warm = Image.new("RGB", frost.size, (236, 214, 168))
        frost = Image.composite(warm, Image.new("RGB", frost.size, (26, 24, 26)), lum)
        _hall(P, d, c, kw, t, cast_in, frost)
    else:
        _room(P, d, c, kw, t, cast_in)


# ------------------------------------------------------------------ first person: his sneakers on the runner
def ffloor(d, c, t=0.0, toes=None, yank=0.0, shake=0.0, **kw):
    rect(d, c, -200, -200, W + 200, H + 200, fill=(96, 66, 44), w=0)
    for i in range(-2, 9):  # floor boards running away from us
        x = i * 110 - 40
        line(d, c, [(x, -200), (x + (x - 360) * .25, H + 200)], w=2, fill=(70, 48, 32))
    poly(d, c, [(150, -200), (590, -200), (660, H + 200), (80, H + 200)], (128, 36, 40), w=3)
    poly(d, c, [(176, -200), (564, -200), (628, H + 200), (112, H + 200)], None, outline=(170, 120, 60), w=2)
    jy = -yank * 273
    from .chars_dog import pov_feet
    k = (toes or {}).get("k", 0.0)
    pale, cloth = (226, 222, 212), (30, 30, 38)
    e = min(1.0, k / .55)                      # the leg comes down the runner from the door
    g = max(0.0, min(1.0, (k - .55) / .45))    # then the toes reach round his ankle
    heel = (430, lerp(-260, 600, ease(e)) + jy)
    ball = (440, heel[1] + 220)
    if k > 0:
        knees = [(330, -260 + jy), (390, heel[1] - 520), (460, heel[1] - 260)]
        pts = [q for q in knees if q[1] < heel[1] - 150] + [(heel[0] + 10, heel[1] - 150)]
        line(d, c, pts, w=86, fill=OUT)
        line(d, c, pts, w=76, fill=cloth)
        for q in pts[1:-1]:
            circ(d, c, q[0], q[1], 50, fill=(44, 44, 54), w=4)
        line(d, c, [(heel[0] + 10, heel[1] - 160), (heel[0] + 2, heel[1] + 10)], w=58, fill=OUT)
        line(d, c, [(heel[0] + 10, heel[1] - 160), (heel[0] + 2, heel[1] + 10)], w=50, fill=pale)
        # the long bare foot flat on the runner (heel, arch, wide ball)
        poly(d, c, [(heel[0] - 42, heel[1] - 10), (heel[0] + 42, heel[1] - 10), (ball[0] + 74, ball[1] - 30), (ball[0] + 70, ball[1] + 16),
                    (ball[0] - 74, ball[1] + 16), (ball[0] - 72, ball[1] - 40)], pale, w=4)
        ell(d, c, heel[0], heel[1], 46, 34, fill=pale, w=4)
        poly(d, c, [(heel[0] - 38, heel[1] - 4), (heel[0] + 38, heel[1] - 4), (ball[0] + 66, ball[1] - 30), (ball[0] - 66, ball[1] - 36)], pale, w=0)
        for i in range(3):  # tendons under the skin
            line(d, c, [(heel[0] - 12 + i * 12, heel[1] + 40), (ball[0] - 30 + i * 30, ball[1] - 20)], w=3, fill=shade(pale, .9))
    def _toes(part):
        ank = (451, 1150 - yank * 273)
        for i in range(5):  # toes: long, jointed, nails; they spread round his right sneaker and curl in behind his ankle
            a0 = (ball[0] - 60 + i * 30, ball[1] + 6)
            side = -1 if i < 2 else 1
            wdt = 44 if i == 0 else 34   # the big toe is the thickest: it reads as a foot, not a hand
            straight = (a0[0] + (i - 2) * 8, a0[1] + 46 + 8 * (i in (1, 2)))
            reach = (lerp(straight[0], ank[0] + side * (84 + 10 * abs(i - 2)), g), lerp(straight[1], ank[1] - 70 + abs(i - 2) * 16, g))
            curl = (lerp(reach[0], ank[0] + side * (36 - 6 * abs(i - 2)), g), lerp(reach[1] + 16, ank[1] + 6 + i * 6, g))
            pts = [reach, curl] if part == "back" else [a0, reach]
            if part == "back" and g < .5:
                pts = [a0, reach, curl]
            line(d, c, pts, w=wdt + 9, fill=OUT)
            line(d, c, pts, w=wdt, fill=pale)
            circ(d, c, reach[0], reach[1], wdt * .55, fill=pale, w=0)
            if part == "back":
                ell(d, c, curl[0], curl[1], wdt * .3, wdt * .24, fill=(186, 178, 164), w=0)   # toenail
    if k > 0:
        _toes("back")
    pov_feet(d, c, 360, 1060, t, s=1.3, shiver=True, step=yank * 7)
    if k > 0 and g >= .5:
        _toes("front")


SETS = {"terrace": (terrace, None), "ffloor": (ffloor, None)}
WORLD = {"terrace": tcam}
LIGHTS = {"terrace": actor_light}
