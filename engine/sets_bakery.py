"""'Leave Her the Bowl' (ep028): old Mr. Hofer's bakery on the edge of town, the twelve nights after Christmas.

Set `bakery` (one 3D world, metres, y up). The kitchen: x -3..3, z 0..6.5, floor 0, ceiling CEIL 2.7.
  Back wall (z 6.5): the old brick bread oven (block x -2.75..-0.45, front face z 5.45, arched opening x -2.05..-1.15,
  1.4 m high, iron door hinged on its left edge: `oven` 0..1 swings it open into the room; whatever stands inside the oven
  is only seen through the opening), the sink counter (x 0.3..2.95, top .92) with the night window above it (`refl`: actors
  flagged "refl": true are drawn faintly inside that dark glass, like a reflection), `dirty` 0..1 (unwashed bowls).
  Steel worktable in the middle (x -1.1..1.1, z 2.7..3.5, top .9) with the bowl of porridge (`bowl` 1/0), `coins` n (silver
  coins on the sink counter). Left wall: bread shelves, the walk-in cooler door (z 2.7..3.7, small window; `cooler` 0..1
  open, the camera can stand inside the cooler: x < -3), flour sacks (x -2.95..-2.05, z 4.2..5.3, top .48).
  Right wall (x 3): the back door (z 3.6..4.5, window; `bdoor` 0..1). Front wall: swinging door to the shop, the clock
  (`clock` = hours as a float, e.g. 3.17), the cork board with the note.
  `lamp` 0..1 (ceiling lamps), `sink` 0..1 (little lamp over the sink), `xmas` 0..1 (string lights), `flour` 0..1 (flour
  spilt in front of the oven), `fprints` = [[x, z, kind, yaw], ...] kind goose | boot | sneaker (prints on the floor;
  `fp_k` 0..1 = how many of them are there, in order), `frost` 0..1 / `wipe` 0..1 (frost on the cooler window, seen from
  inside, a finger wipes a hole), `phone` 0..1 (phone light in the cooler).
  Outside (camera x > 3): the yard in the snow behind the bakery, the stump (STUMP) with its bowl (`sbowl` 1/0), the pines,
  `track` 0..1 = the line of prints from the back door to the stump (one boot, one goose foot), `ntrack` 0..1 = Nico's,
  `day` 0..1 (grey morning), `snow` 0..1 (falling), `porch` 0..1 (lamp over the back door).
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, W, H, rect, poly, circ, ell, line, shade, mix, glow, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from .sets_gran import _hull, _pine, _glowpt, _h, FAIRY
from . import props

CEIL = 2.7
KX0, KX1, KZ1 = -3.0, 3.0, 6.5
OV = (-2.75, -0.45, 5.45, 2.05)       # oven block x0, x1, front z, height
OPEN = (-2.05, -1.15, 0.95, 1.4)       # opening x0, x1, spring of the arch, top
SINKC = (0.3, 2.95, 5.85, .92)         # counter x0, x1, front z, top
SWIN = (0.8, 2.0, 1.2, 2.25)           # window over the sink
TABLE = (-1.1, 1.1, 2.7, 3.5, .9)
COOL = (2.7, 3.7)                      # cooler door z0, z1 (left wall)
CWIN = (2.95, 3.45, 1.25, 1.8)           # its window z0, z1, y0, y1
CBACK = -5.0
SACKS = (-2.95, -2.05, 0.7, 1.8, .48)
BDOOR = (3.6, 4.5, 2.05)
BWIN = (3.8, 4.3, 1.2, 1.8)
STUMP = (7.4, 4.05)
TILE = (150, 74, 56)
TILE_B = (136, 66, 50)
PLASTER = (222, 208, 182)
WTILE = (226, 228, 222)
SNOW = (214, 222, 240)
FLOURC = (238, 234, 222)
GOOSE = (196, 170, 120)


def bcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 4.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light_in(kw):
    lamp, sink, xm = kw.get("lamp", 1.0), kw.get("sink", 1.0), kw.get("xmas", 1.0)
    dy = kw.get("day", 0.0)
    amb = (.17 + .3 * lamp + .22 * dy, .18 + .27 * lamp + .22 * dy, .27 + .2 * lamp + .16 * dy)
    return Lamps(amb, [(-.8, 2.2, 2.0, .55 * lamp, (1.15, .95, .7), 2.4), (.9, 2.2, 4.4, .55 * lamp, (1.15, .95, .7), 2.4),
                       (1.4, 1.95, 6.1, .75 * sink, (1.2, .95, .65), 1.7), (0.0, 2.5, 6.2, .18 * xm, (1.0, .8, .7), 2.0),
                       (1.4, 1.6, 6.5, .25 * (1 - lamp), (.55, .7, 1.1), 2.2)])


def light_cool(kw):
    ph = kw.get("phone", 0.0)
    return Lamps((.16, .2, .3), [(-4.0, 2.2, 3.2, .35, (.7, .9, 1.2), 1.4), (-3.6, 1.0, 3.2, .7 * ph, (1.1, 1.1, 1.2), 1.0)])


def light_out(kw):
    day, po = kw.get("day", 0.0), kw.get("porch", 1.0)
    amb = (lerp(.38, .72, day), lerp(.42, .74, day), lerp(.6, .8, day))
    return Lamps(amb, [(3.25, 2.4, 4.05, .8 * po * (1 - day), (1.3, 1.05, .7), 3.0)])


def actor_light(kw):
    Li, Lc, Lo = light_in(kw), light_cool(kw), light_out(kw)

    def f(x, y, z):
        if abs(x - KX1) < .6:  # walking through the back door: the light changes gradually
            u = (x - (KX1 - .6)) / 1.2
            a_, b_ = Li.mul(x, y, z), Lo.mul(x, y, z)
            return tuple(p + (q - p) * u for p, q in zip(a_, b_))
        if x > KX1:
            return Lo.mul(x, y, z)
        if x < KX0:
            return Lc.mul(x, y, z)
        return Li.mul(x, y, z)
    return f


# ------------------------------------------------------------------ footprints
def _print_pts(kind, x, z, yaw, s=1.0):
    """Outline(s) of one print on the floor (lists of (x, z)). yaw: the way the foot points (degrees, 0 = +z)."""
    a = math.radians(yaw)
    ca, sa = math.cos(a), math.sin(a)

    def R(u, v):  # u across the foot, v along it (toes at +v)
        return (x + (u * ca + v * sa) * s, z + (-u * sa + v * ca) * s)
    if kind == "goose":  # a big webbed foot: three long toes, webbing between them, claws (about 30 cm)
        web = [R(0, -.05), R(-.15, .19), R(-.08, .2), R(0, .26), R(.08, .2), R(.15, .19)]
        toes = [[R(0, -.04), R(-.16, .2)], [R(0, -.04), R(0, .28)], [R(0, -.04), R(.16, .2)]]
        return {"web": web, "toes": toes, "claws": [R(-.175, .215), R(0, .3), R(.175, .215)], "heel": R(0, -.06)}
    if kind == "boot":
        sole = [R(-.05 + .045 * math.cos(q), .14 + .07 * math.sin(q)) for q in [i * math.pi / 6 for i in range(13)]]
        sole = [R(-.045, .08), R(-.05, .14), R(-.03, .2), R(0, .215), R(.03, .2), R(.05, .14), R(.045, .08), R(.04, .04), R(-.04, .04)]
        heel = [R(-.042, -.03), R(.042, -.03), R(.04, -.1), R(0, -.115), R(-.04, -.1)]
        return {"polys": [sole, heel]}
    # sneaker
    sole = [R(-.04, -.11), R(.04, -.11), R(.047, 0), R(.05, .09), R(.03, .14), R(0, .15), R(-.03, .14), R(-.05, .09), R(-.045, 0)]
    return {"polys": [sole], "lines": [[R(-.035, v), R(.035, v)] for v in (-.07, -.02, .03, .08)]}


def _draw_print(P, d, c, kind, x, z, yaw, col, y=.004, s=1.0, deep=0.0):
    pr = _print_pts(kind, x, z, yaw, s)
    if P.depth(x, y, z) < .15:
        return
    dep = P.depth(x, y, z)
    wpx = max(1.2, P.F * .035 * s / dep)
    if kind == "goose":
        web = [P.p(u, y, v) for u, v in pr["web"]]
        poly(d, c, web, shade(col, 1.12), w=0)
        for a_, b_ in pr["toes"]:
            line(d, c, [P.p(a_[0], y, a_[1]), P.p(b_[0], y, b_[1])], w=wpx * .75, fill=col)
        for u, v in pr["claws"]:
            circ(d, c, *P.p(u, y, v), max(.7, wpx * .3), fill=shade(col, .6), w=0)
        circ(d, c, *P.p(pr["heel"][0], y, pr["heel"][1]), wpx * .45, fill=col, w=0)
    else:
        for pts in pr["polys"]:
            poly(d, c, [P.p(u, y, v) for u, v in pts], col, w=0)
        for a_, b_ in pr.get("lines", []):
            line(d, c, [P.p(a_[0], y, a_[1]), P.p(b_[0], y, b_[1])], w=max(.8, wpx * .35), fill=shade(col, .82), round_caps=False)


def track_prints(a, b, n=None, stride=.62, kinds=("boot", "goose"), wob=.13, seed=1):
    """Prints walking from a to b (x, z): alternating feet left / right of the line."""
    ax, az = a
    bx, bz = b
    L = math.hypot(bx - ax, bz - az)
    n = n or max(2, int(L / stride))
    yaw = math.degrees(math.atan2(bx - ax, bz - az))
    nx, nz = (bz - az) / L, -(bx - ax) / L
    out = []
    for i in range(n):
        u = (i + .5) / n
        side = -1 if i % 2 == 0 else 1
        x = ax + (bx - ax) * u + nx * side * wob + (_h(i, seed) - .5) * .04
        z = az + (bz - az) * u + nz * side * wob + (_h(i, seed + 1) - .5) * .04
        out.append([x, z, kinds[i % len(kinds)], yaw + (_h(i, seed + 2) - .5) * 14 + side * 6])
    return out


# ------------------------------------------------------------------ outside: the yard behind the bakery
def _sky(P, d, c, kw, t):
    day = kw.get("day", 0.0)
    rect(d, c, -900, -900, W + 900, H + 900, fill=mix((48, 56, 92), (150, 158, 178), day), w=0)


def _yard_ground(P, d, c, L, kw, t):
    _q(P, d, c, None, [(KX1, 0, -40), (80, 0, -40), (80, 0, 60), (KX1, 0, 60)], L.tone(SNOW, 8, 0, 4), w=0)
    # soft drifts along the wall
    for i in range(10):
        z = -1 + i * .85
        P.seg(d, c, (KX1 + .25, .01, z), (KX1 + .25, .01, z + .7), w=max(1.0, P.F * .05 / max(.5, P.depth(KX1 + .25, 0, z))),
              fill=L.tone((232, 236, 248), KX1 + .3, 0, z))
    sh = (118, 128, 168)
    # the line of prints from the back door to the stump (one boot, one goose foot), and Nico's
    tk = kw.get("track", 0.0)
    if tk > 0:
        pr = track_prints((KX1 + .35, 4.2), (STUMP[0] - .45, STUMP[1] + .15), n=9)
        for i, (x, z, kind, yaw) in enumerate(pr):
            if i < tk * len(pr) + 1e-6:
                _draw_print(P, d, c, kind, x, z, yaw, L.tone(sh, x, 0, z), y=.006, s=1.3 if kind == "goose" else 1.05)
    tk2 = kw.get("track2", tk)
    if tk2 > 0:
        pr2 = track_prints((STUMP[0] - .4, STUMP[1] - .7), (KX1 + .35, 3.75), n=9, seed=7)
        for i, (x, z, kind, yaw) in enumerate(pr2):
            if i < tk2 * len(pr2) + 1e-6:
                _draw_print(P, d, c, kind, x, z, yaw, L.tone(sh, x, 0, z), y=.006, s=1.3 if kind == "goose" else 1.05)
    nt = kw.get("ntrack", 0.0)
    if nt > 0:
        pr = track_prints((KX1 + .35, 4.55), (STUMP[0] - .3, STUMP[1] + .75), n=8, kinds=("sneaker",), wob=.09, seed=3)
        for i, (x, z, kind, yaw) in enumerate(pr):
            if i < nt * len(pr) + 1e-6:
                _draw_print(P, d, c, kind, x, z, yaw, L.tone(sh, x, 0, z), y=.006)
    # sparkle
    for i in range(160):
        q = (KX1 + .5 + _h(i, 5) * 9, .008, -2 + _h(i, 6) * 12)
        if P.depth(*q) > .3:
            k = .5 + .5 * math.sin(t * 3 + i)
            circ(d, c, *P.p(*q), max(.7, P.F * .005 / P.depth(*q)), fill=mix(SNOW, (255, 255, 255), k), w=0)


def _stump(P, d, c, L, kw, t):
    x, z = STUMP
    r, hh = .3, .46
    ring = [(x + math.cos(a) * r, z + math.sin(a) * r) for a in [i * math.pi / 12 for i in range(24)]]
    side = _hull([P.p(u, 0, v) for u, v in ring] + [P.p(u, hh, v) for u, v in ring])
    poly(d, c, side, L.tone((96, 70, 52), x, .2, z), w=1.6)
    for j in range(6):  # bark lines
        a = math.atan2(P.pos[2] - z, P.pos[0] - x) + (j - 2.5) * .45
        P.seg(d, c, (x + math.cos(a) * r, .02, z + math.sin(a) * r), (x + math.cos(a) * r, hh - .02, z + math.sin(a) * r), w=1.0,
              fill=L.tone((70, 50, 38), x, .2, z))
    top = [P.p(u, hh, v) for u, v in ring]
    poly(d, c, top, L.tone((236, 240, 250), x, hh, z), w=1.4)
    if kw.get("sbowl", 1.0) > .5:
        _bowl3d(P, d, c, L, x, hh, z, full=kw.get("sfull", 1.0), r=.16)


def _bowl3d(P, d, c, L, x, y, z, full=1.0, r=.11, col=(236, 232, 220), steam=0.0, t=0.0):
    """A plain white bowl (rim circle, body), porridge inside when full."""
    hh = r * .75
    rim = [(x + math.cos(a) * r, y + hh, z + math.sin(a) * r) for a in [i * math.pi / 10 for i in range(20)]]
    base = [(x + math.cos(a) * r * .6, y, z + math.sin(a) * r * .6) for a in [i * math.pi / 10 for i in range(20)]]
    if any(P.depth(*q) < .1 for q in rim):
        return
    poly(d, c, _hull([P.p(*q) for q in rim + base]), L.tone(col, x, y, z), w=1.4)
    poly(d, c, [P.p(*q) for q in rim], L.tone(shade(col, .86), x, y + hh, z), w=1.2)
    if full > 0:
        inner = [(x + math.cos(a) * r * .84, y + hh * .9, z + math.sin(a) * r * .84) for a in [i * math.pi / 10 for i in range(20)]]
        poly(d, c, [P.p(*q) for q in inner], L.tone((214, 190, 140), x, y + hh, z), w=0)
        circ(d, c, *P.p(x + r * .2, y + hh * .92, z), max(1.0, P.F * r * .12 / P.depth(x, y, z)), fill=L.tone((170, 110, 60), x, y, z), w=0)


def _exterior(P, d, c, L, kw, t):
    """The bakery's back wall seen from the yard: plaster over old brick, the back door, its lamp, roof, chimney."""
    x = KX1 + .01
    hgt = 3.1
    if P.pos[0] < KX1:
        return
    def wl(u, v):
        return shade((200, 188, 166), .95 + .07 * (int((v + .05) / .22) % 2) * (_h(int(u / .45), int(v / .22)) > .6))
    _grid(P, d, c, L, (200, 188, 166), "x", x, -1.0, 7.5, 0, hgt, 14, 8, holes=[(BDOOR[0], BDOOR[1], 0, BDOOR[2])], pat=wl, w=0)
    P.seg(d, c, (x, 0, -1.0), (x, hgt, -1.0), w=1.4)
    P.seg(d, c, (x, 0, 7.5), (x, hgt, 7.5), w=1.4)
    # roof edge with snow
    _q(P, d, c, L, [(x + .35, hgt, -1.3), (x + .35, hgt, 7.8), (x - 2.0, hgt + 1.4, 7.8), (x - 2.0, hgt + 1.4, -1.3)], (80, 62, 58), w=1.4)
    _q(P, d, c, L, [(x + .4, hgt - .02, -1.3), (x + .4, hgt - .02, 7.8), (x + .1, hgt + .2, 7.8), (x + .1, hgt + .2, -1.3)], (234, 238, 250), w=1.0)
    # old chimney of the oven poking out of the roof
    _box(P, d, c, L, x - 2.6, hgt + .9, 5.8, x - 1.9, hgt + 2.4, 6.5, (150, 80, 62), w=1.4)
    _box(P, d, c, L, x - 2.65, hgt + 2.4, 5.75, x - 1.85, hgt + 2.5, 6.55, (232, 236, 248), w=1.0)
    # door: frame, closed door with window (warm light inside), knob
    z0, z1, hh = BDOOR
    _q(P, d, c, L, [(x, 0, z0 - .08), (x, 0, z1 + .08), (x, hh + .08, z1 + .08), (x, hh + .08, z0 - .08)], (110, 80, 60), w=1.4)
    bd = kw.get("bdoor", 0.0)
    if bd > .01:  # open: the warm kitchen behind (flat warm glow), the door swung inside
        _q(P, d, c, None, [(x, 0, z0), (x, 0, z1), (x, hh, z1), (x, hh, z0)], (230, 170, 110), w=1.4)
    _q(P, d, c, L, [(x + .015, 0, z0), (x + .015, 0, z1 - bd * .85), (x + .015, hh, z1 - bd * .85), (x + .015, hh, z0)] if bd < .01 else
       [(x + .015, 0, z0), (x + .015, 0, z0 + .001), (x + .015, hh, z0 + .001), (x + .015, hh, z0)], (70, 92, 84), w=1.6)
    if bd < .01:
        _q(P, d, c, None, [(x + .02, BWIN[2], BWIN[0]), (x + .02, BWIN[2], BWIN[1]), (x + .02, BWIN[3], BWIN[1]), (x + .02, BWIN[3], BWIN[0])],
           (255, 196, 120), w=1.2)
        q = (x + .03, 1.0, z0 + .1)
        if P.depth(*q) > .1:
            circ(d, c, *P.p(*q), max(1.5, P.F * .025 / P.depth(*q)), fill=(200, 170, 90), w=1.0)
    # step
    _box(P, d, c, L, x, 0, z0 - .2, x + .45, .16, z1 + .2, (150, 150, 156), w=1.2)
    _box(P, d, c, L, x, .16, z0 - .2, x + .45, .19, z1 + .2, (234, 238, 250), w=1.0)
    # lamp over the door + the security camera
    po = kw.get("porch", 1.0) * (1 - kw.get("day", 0.0))
    q = (x + .12, 2.4, (z0 + z1) / 2)
    _box(P, d, c, L, x, 2.3, q[2] - .08, x + .1, 2.5, q[2] + .08, (40, 40, 44), w=1.0)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        rr = P.F * .06 / P.depth(*q)
        ell(d, c, sx, sy, rr * .8, rr, fill=mix((100, 100, 90), (255, 226, 160), po), w=1.2)
        if po > 0:
            glow(d, c, circle=(sx, sy, rr * 8), col=(255, 214, 150), alpha=.3 * po, blur=rr * 3)
    _box(P, d, c, L, x, 2.62, 2.9, x + .22, 2.74, 3.05, (60, 60, 66), w=1.0)
    # a trash can and stacked crates against the wall
    _box(P, d, c, L, x, 0, 1.0, x + .6, .95, 1.6, (70, 84, 70), w=1.4)
    _box(P, d, c, L, x - .02, .95, .95, x + .64, 1.05, 1.65, (232, 236, 248), w=1.0)
    for i in range(3):
        _box(P, d, c, L, x, i * .3, 5.6, x + .45, i * .3 + .28, 6.15, (150, 110, 70), w=1.2)
    _box(P, d, c, L, x, .9, 5.6, x + .45, .96, 6.15, (234, 238, 250), w=1.0)


def _outside(P, d, c, kw, t, cast, inside=False):
    L = light_out(kw)
    _sky(P, d, c, kw, t)
    _yard_ground(P, d, c, L, kw, t)
    items = []
    items.append((P.depth(KX1, 1.5, 3.2) + .5, lambda: _exterior(P, d, c, L, kw, t)))
    items.append((P.depth(STUMP[0], .3, STUMP[1]), lambda: _stump(P, d, c, L, kw, t)))
    pines = [(11.0, -2.0, 6.0), (12.2, 1.4, 7.0), (11.4, 4.6, 6.4), (12.6, 7.8, 7.2), (11.0, 10.4, 5.8), (14.0, -.2, 7.5),
             (14.6, 3.2, 8.0), (14.2, 6.4, 7.6), (15.5, 9.4, 8.2), (17.0, 1.6, 8.5), (17.2, 5.0, 8.0), (13.0, 12.6, 6.6),
             (10.6, 14.0, 6.0), (11.6, -5.0, 6.2), (16.4, -3.0, 8.0)]
    for x, z, hh in pines:
        items.append((P.depth(x, hh / 2, z), lambda x=x, z=z, hh=hh: _pine(P, d, c, L, x, z, hh)))
    for x, y, z, fn in cast:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97:
                glow(d, c, [P.p(x + math.cos(q) * .3, .01, z + math.sin(q) * .2) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(90, 100, 140), alpha=.35, blur=P.F * .03 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    _snowfall(P, d, c, kw, t, outside=True, n=60 if inside else 160)


def _snowfall(P, d, c, kw, t, outside=True, n=160):
    k = kw.get("snow", 1.0)
    if k <= 0:
        return
    for i in range(int(n * k)):
        x = P.pos[0] - 7 + _h(i, 1) * 14
        z = P.pos[2] - 7 + _h(i, 2) * 14
        if outside and x < KX1 + .05:
            continue
        y = (_h(i, 3) * 7 - t * (.6 + .3 * _h(i, 4)) + 30) % 7.0
        x += math.sin(t * 1.3 + i) * .15 + t * .25 * k
        q = (x, y, z)
        if P.depth(*q) > .3:
            circ(d, c, *P.p(*q), max(.9, P.F * .02 / P.depth(*q)), fill=(236, 240, 255), w=0)


# ------------------------------------------------------------------ inside: the kitchen
def _shell(P, d, c, L, kw, t, in_cool):
    def fl(u, v):
        return TILE if (int(math.floor(u / .3)) + int(math.floor(v / .3))) % 2 else TILE_B

    def wl(u, v):
        if v < 1.4:
            return shade(WTILE, .97 + .05 * ((int((u + 20) / .15) + int(v / .15)) % 2))
        return PLASTER
    _grid(P, d, c, L, TILE, "y", 0, KX0, KX1, 0, KZ1, 20, 22, pat=fl, w=0)
    _grid(P, d, c, L, (200, 190, 170), "y", CEIL, KX0, KX1, 0, KZ1, 30, 32)
    _grid(P, d, c, L, PLASTER, "z", KZ1, KX0, KX1, 0, CEIL, 30, 14, holes=[(SWIN[0], SWIN[1], SWIN[2], SWIN[3])], pat=wl)
    if P.pos[0] < KX1:
        _grid(P, d, c, L, PLASTER, "x", KX1, 0, KZ1, 0, CEIL, 26, 14, holes=[(BDOOR[0], BDOOR[1], 0, BDOOR[2])], pat=wl)
    if P.pos[0] > KX0:
        _grid(P, d, c, L, PLASTER, "x", KX0, 0, KZ1, 0, CEIL, 26, 14, holes=[(COOL[0], COOL[1], 0, 2.05)], pat=wl)
    if P.pos[2] > 0:
        _grid(P, d, c, L, PLASTER, "z", 0, KX0, KX1, 0, CEIL, 30, 14, holes=[(-.45, .45, 0, 2.1)], pat=wl)
    col = (90, 70, 60)
    for a, b in (((KX0, 0, KZ1), (KX1, 0, KZ1)), ((KX0, CEIL, KZ1), (KX1, CEIL, KZ1)), ((KX0, 0, KZ1), (KX0, CEIL, KZ1)),
                 ((KX1, 0, KZ1), (KX1, CEIL, KZ1)), ((KX0, 0, 0), (KX0, 0, KZ1)), ((KX1, 0, 0), (KX1, 0, KZ1)),
                 ((KX0, CEIL, 0), (KX0, CEIL, KZ1)), ((KX1, CEIL, 0), (KX1, CEIL, KZ1)), ((KX0, 0, 0), (KX1, 0, 0)),
                 ((KX0, CEIL, 0), (KX1, CEIL, 0)), ((KX0, 0, 0), (KX0, CEIL, 0)), ((KX1, 0, 0), (KX1, CEIL, 0))):
        P.seg(d, c, a, b, w=1.6, fill=col)
    # the tile edge line
    for a, b in (((KX0, 1.4, KZ1 - .004), (OV[0], 1.4, KZ1 - .004)), ((OV[1], 1.4, KZ1 - .004), (SWIN[0], 1.4, KZ1 - .004)),
                 ((SWIN[1], 1.4, KZ1 - .004), (KX1, 1.4, KZ1 - .004)), ((KX1 - .004, 1.4, 0), (KX1 - .004, 1.4, BDOOR[0] - .1)),
                 ((KX1 - .004, 1.4, BDOOR[1] + .1), (KX1 - .004, 1.4, KZ1)), ((KX0 + .004, 1.4, 0), (KX0 + .004, 1.4, COOL[0] - .1)),
                 ((KX0 + .004, 1.4, COOL[1] + .1), (KX0 + .004, 1.4, KZ1))):
        P.seg(d, c, a, b, w=2.0, fill=L.tone((150, 150, 146), *a))
    # flour spilt in front of the oven: soft white patches
    fk = kw.get("flour", 0.0)
    if fk > 0:
        for (fx, fz, rx, rz) in ((-1.45, 5.05, .7, .3),):
            ring = [(fx + math.cos(a) * rx * (1 + .12 * math.sin(a * 3 + fx)), .003, fz + math.sin(a) * rz) for a in [i * math.pi / 12 for i in range(24)]]
            if all(P.depth(*q) > .08 for q in ring):
                glow(d, c, [P.p(*q) for q in ring], col=L.tone(FLOURC, fx, 0, fz), alpha=.72 * fk, blur=1.0)
    cf = kw.get("cap_floor")
    if cf:  # Nico's cap, left lying on the floor
        cx_, cz_ = cf["x"], cf["z"]
        if P.depth(cx_, .05, cz_) > .1:
            ring = [P.p(cx_ + math.cos(a) * .1, .02, cz_ + math.sin(a) * .1) for a in [i * math.pi / 10 for i in range(20)]]
            top = [P.p(cx_ + math.cos(a) * .085, .09, cz_ + math.sin(a) * .085) for a in [i * math.pi / 10 for i in range(20)]]
            poly(d, c, [P.p(cx_ + .03 + math.cos(a) * .08, .012, cz_ - .1 + math.sin(a) * .05) for a in [i * math.pi / 10 for i in range(20)]], (30, 30, 36), w=1.6)
            poly(d, c, _hull(ring + top), (30, 30, 36), w=1.8)
            sx_, sy_ = P.p(cx_, .07, cz_ - .07)
            rr = P.F * .025 / P.depth(cx_, .05, cz_)
            poly(d, c, [(sx_ - rr, sy_ - rr), (sx_ + rr, sy_ - rr), (sx_ + rr, sy_ + rr), (sx_ - rr, sy_ + rr)], (255, 205, 40), w=1.2)
    fp = kw.get("fprints") or []
    n = len(fp)
    kk = kw.get("fp_k", 1.0)
    for i, pr in enumerate(fp):
        if i >= kk * n + 1e-6:
            break
        x, z, kind, yaw = pr[:4]
        on_flour = fk > 0 and (((x + 1.45) / .7) ** 2 + ((z - 5.05) / .3) ** 2 < 1.0)
        colp = L.tone(TILE_B, x, 0, z) if on_flour else L.tone(FLOURC, x, 0, z, k=.95)
        _draw_print(P, d, c, kind, x, z, yaw, colp, y=.005)


def _oven(P, d, c, L, kw, t, inside_cast):
    x0, x1, zf, hh = OV
    def bk(u, v):
        return shade((162, 84, 62), .9 + .14 * _h(int((u + 9) / .23) + (int(v / .08) % 2) * 7, int(v / .08)))
    _grid(P, d, c, L, (162, 84, 62), "z", zf, x0, x1, 0, hh, 20, 26, holes=[(OPEN[0], OPEN[1], 0, OPEN[3])], pat=bk, w=0)
    # the arch: fill brick over the square hole except the arched opening
    ox0, ox1, ys, yt = OPEN
    cxo, r = (ox0 + ox1) / 2, (ox1 - ox0) / 2
    arch = [(cxo + math.cos(a) * r, ys + math.sin(a) * r, zf) for a in [math.pi * i / 16 for i in range(17)]]
    for i in range(16):
        a, b = arch[i], arch[i + 1]
        _q(P, d, c, L, [a, b, (b[0], yt + .001, zf), (a[0], yt + .001, zf)], (150, 78, 58), w=0)
    for side in (-1, 1):  # sides of the block
        xx = x0 if side < 0 else x1
        if (P.pos[0] - xx) * side > 0:
            _grid(P, d, c, L, (140, 72, 54), "x", xx, zf, KZ1, 0, hh, 4, 12, pat=bk)
    if P.pos[1] > hh:
        _q(P, d, c, L, [(x0, hh, zf), (x1, hh, zf), (x1, hh, KZ1), (x0, hh, KZ1)], (130, 70, 54), w=1.4)
    # mortar lines (horizontal courses)
    for i in range(1, 26):
        y = i * .08
        if y > hh:
            break
        segs = [(x0, x1)] if y > yt else [(x0, ox0), (ox1, x1)]
        if ys < y <= yt:
            dx = math.sqrt(max(0.0, r * r - (y - ys) ** 2))
            segs = [(x0, cxo - dx), (cxo + dx, x1)]
        for a_, b_ in segs:
            P.seg(d, c, (a_, y, zf - .002), (b_, y, zf - .002), w=1.0, fill=L.tone((112, 60, 46), (a_ + b_) / 2, y, zf))
    # the outline of the block + an iron rim round the opening
    for a, b in (((x0, 0, zf), (x0, hh, zf)), ((x1, 0, zf), (x1, hh, zf)), ((x0, hh, zf), (x1, hh, zf))):
        P.seg(d, c, a, b, w=1.6)
    rim = [(ox0, 0, zf - .004), (ox0, ys, zf - .004)] + [(cxo + math.cos(a) * r, ys + math.sin(a) * r, zf - .004)
                                                          for a in [math.pi * (16 - i) / 16 for i in range(17)]] + [(ox1, 0, zf - .004)]
    # the flue up to the ceiling
    fx0, fx1 = -2.25, -0.95  # the flue: only its front and sides (it stands on the oven, its bottom is never seen)
    for side, xx in ((-1, fx0), (1, fx1)):
        if (P.pos[0] - xx) * side > 0:
            _q(P, d, c, L, [(xx, hh, zf), (xx, hh, KZ1), (xx, CEIL, KZ1), (xx, CEIL, zf)], (140, 72, 54), w=1.4)
    _grid(P, d, c, L, (150, 80, 62), "z", zf - .001, fx0, fx1, hh, CEIL, 6, 4, pat=bk, w=0)
    _q(P, d, c, None, [(fx0, hh, zf - .002), (fx1, hh, zf - .002), (fx1, CEIL, zf - .002), (fx0, CEIL, zf - .002)], None, w=1.4)
    # the opening: darkness inside (a little soot-black brick), and whoever is in there
    op = [(ox0, 0, zf), (ox0, ys, zf)] + [(cxo + math.cos(a) * r, ys + math.sin(a) * r, zf) for a in [math.pi * (16 - i) / 16 for i in range(17)]] + [(ox1, 0, zf)]
    ok = kw.get("oven", 0.0)
    if all(P.depth(*q) > .06 for q in op):
        sp = [P.p(*q) for q in op]
        poly(d, c, sp, (14, 10, 10), w=0)
        wk = kw.get("workers", 0.0)
        if wk > 0:
            _workers(P, d, c, kw, t, wk, sp)
        if ok > 0 and inside_cast:
            img = d._image
            layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
            ld = ImageDraw.Draw(layer)
            for _, fn in sorted(inside_cast, key=lambda v: -v[0]):
                if hasattr(fn, "_draw"):
                    fn._draw(ld)
            m = Image.new("L", img.size, 0)
            ImageDraw.Draw(m).polygon([c.p(*q) for q in sp], fill=255)
            from PIL import ImageChops
            al = ImageChops.multiply(layer.split()[3], m)
            dark = layer.convert("RGB")
            img.paste(dark, (0, 0), al)
        line(d, c, [P.p(*q) for q in rim], w=max(2.0, P.F * .025 / max(.5, P.depth(cxo, .7, zf))), fill=(36, 34, 36))
    # soot licking up over the arch, a crack, cobwebs in the top corner: nobody has fired it in years
    soot = [(cxo - r * 1.05, ys + .25, zf - .006), (cxo - r * .4, yt + .45, zf - .006), (cxo + r * .2, yt + .62, zf - .006),
            (cxo + r * .8, yt + .4, zf - .006), (cxo + r * 1.05, ys + .25, zf - .006), (cxo, yt + .05, zf - .006)]
    if all(P.depth(*q) > .08 for q in soot):
        glow(d, c, [P.p(*q) for q in soot], col=(30, 22, 20), alpha=.55, blur=max(1.0, P.F * .04 / max(.5, P.depth(cxo, yt, zf))))
    crack = [(-.9, 1.95, zf - .006), (-.8, 1.7, zf - .006), (-.86, 1.5, zf - .006), (-.74, 1.25, zf - .006)]
    if all(P.depth(*q) > .08 for q in crack):
        line(d, c, [P.p(*q) for q in crack], w=max(1.0, P.F * .006 / max(.5, P.depth(-.8, 1.6, zf))), fill=(60, 34, 28))
    for k_ in range(4):
        q0, q1 = (x0 + .02, hh - .02, zf - .006), (x0 + .02 + .3 * math.cos(k_ * .45), hh - .02 - .3 * math.sin(k_ * .45), zf - .006)
        if P.depth(*q0) > .08:
            line(d, c, [P.p(*q0), P.p(*q1)], w=1.0, fill=(200, 200, 200))
    for j_ in range(1, 3):
        rr_ = .12 * j_
        pts_ = [(x0 + .02 + rr_ * math.cos(a), hh - .02 - rr_ * math.sin(a), zf - .006) for a in [i * .45 / 3 for i in range(5)]]
        if all(P.depth(*q) > .08 for q in pts_):
            line(d, c, [P.p(*q) for q in pts_], w=1.0, fill=(190, 190, 190))
    # flour dust puffing out of the vent hole in the door, in time with a slow breath
    pf = kw.get("puff", 0.0)
    if pf > 0 and kw.get("oven", 0.0) < .02:
        ph = (t / 2.2) % 1.0
        q = (cxo, 1.12, zf - .03 - .25 * ph)
        if P.depth(*q) > .1:
            sx, sy = P.p(*q)
            rr = P.F * (.04 + .14 * ph) / P.depth(*q)
            glow(d, c, circle=(sx, sy - rr * .3, rr), col=(236, 232, 222), alpha=pf * .55 * math.sin(math.pi * ph), blur=rr * .5)
    _q(P, d, c, L, [(-2.55, 1.6, zf - .01), (-2.15, 1.6, zf - .01), (-2.15, 1.8, zf - .01), (-2.55, 1.8, zf - .01)], (60, 58, 60), w=1.0)


def _workers(P, d, c, kw, t, k, sp):
    """The old bakery workers she kept, in the dark of the oven: pale, different faces under old caps and kerchiefs,
    white staring eyes with pin-point pupils, mouths hanging open, coming forward into the light (k 0..1)."""
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    # x, y, z, hat, face width, face height, skin
    faces = [(-1.9, .66, 6.05, "chef", .8, 1.05, (190, 186, 176)), (-1.36, .74, 6.1, "flat", .74, .96, (176, 170, 160)),
             (-1.64, 1.06, 6.25, "scarf", .7, 1.0, (200, 194, 186)), (-1.22, .44, 5.9, "none", .82, .9, (170, 168, 162)),
             (-1.98, .36, 5.86, "flat", .72, 1.08, (184, 178, 168)), (-1.75, .5, 5.95, "chef", .76, .98, (196, 190, 180)),
             (-1.5, .46, 5.72, "nico", .82, .82, (236, 232, 226))]
    for x, y, z, hat, fw, fh, skin in sorted(faces, key=lambda f: -f[2]):
        zz = z - .25 * k
        q = (x, y, zz)
        if P.depth(*q) < .1:
            continue
        sx, sy = P.p(*q)
        r = P.F * .12 / P.depth(*q)
        lk = min(1.0, k * 1.15)
        col = mix((14, 10, 10), skin, lk)
        dk = mix((14, 10, 10), (40, 30, 30), lk)
        ell(ld, c, sx, sy, r * fw, r * fh, fill=col, w=0)
        for ex_ in (-1, 1):  # sunken eye sockets, white eyes, tiny pupils
            ell(ld, c, sx + ex_ * r * .3, sy - r * .12, r * .2, r * .17, fill=mix((14, 10, 10), (110, 100, 96), lk), w=0)
            ell(ld, c, sx + ex_ * r * .3, sy - r * .12, r * .13, r * .1, fill=mix((14, 10, 10), (240, 240, 232), lk), w=0)
            circ(ld, c, sx + ex_ * r * .3, sy - r * .12, max(1.0, r * .03), fill=(10, 8, 8), w=0)
        ell(ld, c, sx, sy + r * .48, r * .14, r * .2, fill=dk, w=0)  # the mouth hanging open
        hc = mix((14, 10, 10), (214, 208, 196), lk)
        if hat == "chef":
            ell(ld, c, sx, sy - r * fh * .98, r * fw * 1.05, r * .5, fill=hc, w=0)
        elif hat == "flat":
            ell(ld, c, sx + r * .15, sy - r * fh * .82, r * fw * 1.1, r * .3, fill=mix((14, 10, 10), (70, 62, 60), lk), w=0)
        elif hat == "nico":  # his black cap with the yellow patch, his brown hair
            ell(ld, c, sx, sy - r * .62, r * .9, r * .32, fill=mix((14, 10, 10), (70, 46, 32), lk), w=0)
            ell(ld, c, sx, sy - r * .8, r * .82, r * .38, fill=mix((14, 10, 10), (30, 30, 36), lk), w=0)
            ell(ld, c, sx + r * .7, sy - r * .62, r * .45, r * .1, fill=mix((14, 10, 10), (40, 40, 46), lk), w=0)
            ell(ld, c, sx - r * .1, sy - r * .86, r * .14, r * .1, fill=mix((14, 10, 10), (255, 205, 40), lk), w=0)
        elif hat == "scarf":
            ell(ld, c, sx, sy - r * .55, r * fw * 1.2, r * .65, fill=mix((14, 10, 10), (150, 60, 56), lk), w=0)
            ell(ld, c, sx, sy, r * fw * .92, r * .75, fill=col, w=0)
            for ex_ in (-1, 1):
                ell(ld, c, sx + ex_ * r * .3, sy - r * .12, r * .13, r * .1, fill=mix((14, 10, 10), (240, 240, 232), lk), w=0)
                circ(ld, c, sx + ex_ * r * .3, sy - r * .12, max(1.0, r * .03), fill=(10, 8, 8), w=0)
            ell(ld, c, sx, sy + r * .48, r * .14, r * .2, fill=dk, w=0)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon([c.p(*q) for q in sp], fill=255)
    from PIL import ImageChops
    img.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(layer.split()[3], m))


def _oven_door(P, d, c, L, kw, t):
    ok = kw.get("oven", 0.0)
    ox0, ox1, ys, yt = OPEN
    wd = ox1 - ox0
    r = wd / 2
    a = math.radians(140 * ok)
    zf = OV[2] - .012
    def W_(u, y):  # u 0..wd across the door from the hinge
        return (ox0 + math.cos(a) * u, y, zf - math.sin(a) * u)
    outline = [(0, 0), (0, ys)] + [(r + math.cos(q) * r, ys + math.sin(q) * r) for q in [math.pi * (16 - i) / 16 for i in range(17)]][::-1][::-1] + [(wd, 0)]
    outline = [(0, 0), (0, ys)] + [(r - math.cos(q) * r, ys + math.sin(q) * r) for q in [math.pi * i / 16 for i in range(17)]] + [(wd, 0)]
    pts = [W_(u, y) for u, y in outline]
    if any(P.depth(*q) < .06 for q in pts):
        return
    facing = P.to_cam(*W_(r, .7))
    _q(P, d, c, L, pts, (44, 42, 46) if ok < .5 else (36, 34, 36), w=1.8)
    # iron bands, rivets, the handle and a small round vent
    for y in (.25, .75):
        _q(P, d, c, L, [W_(.02, y - .04), W_(wd - .02, y - .04), W_(wd - .02, y + .04), W_(.02, y + .04)], (64, 62, 66), w=1.0)
        for u in (.08, .3, .6, .82):
            q = W_(u, y)
            circ(d, c, *P.p(*q), max(1.0, P.F * .012 / P.depth(*q)), fill=L.tone((110, 108, 110), *q), w=0)
    q = W_(wd - .1, .62)
    if P.depth(*q) > .1:
        P.seg(d, c, W_(wd - .1, .52), W_(wd - .1, .72), w=max(2.0, P.F * .03 / P.depth(*q)), fill=L.tone((120, 116, 110), *q))
    q = W_(r, 1.12)
    if P.depth(*q) > .1:
        circ(d, c, *P.p(*q), max(1.5, P.F * .05 / P.depth(*q)), fill=(10, 8, 8), w=1.2)
        if kw.get("vent_eye", 0.0) > 0:  # an eye looking out of the vent
            k = kw["vent_eye"]
            sx, sy = P.p(*q)
            rr = P.F * .05 / P.depth(*q)
            ell(d, c, sx, sy, rr * .8, rr * .55 * k, fill=(230, 226, 210), w=0)
            circ(d, c, sx, sy, rr * .35 * k, fill=(8, 8, 8), w=0)


def _sink(P, d, c, L, kw, t):
    x0, x1, zf, top = SINKC
    _box(P, d, c, L, x0, 0, zf, x1, top - .04, KZ1, (120, 130, 124), w=1.4)
    for i in range(4):  # cupboard doors
        u0 = x0 + .05 + i * (x1 - x0 - .1) / 4
        u1 = u0 + (x1 - x0 - .1) / 4 - .04
        _q(P, d, c, L, [(u0, .1, zf - .003), (u1, .1, zf - .003), (u1, top - .12, zf - .003), (u0, top - .12, zf - .003)], (132, 142, 136), w=1.0)
    _box(P, d, c, L, x0 - .02, top - .04, zf - .03, x1, top, KZ1, (188, 190, 192), w=1.4)
    # basin
    b = (1.0, 1.8, 5.97, 6.38)
    _q(P, d, c, L, [(b[0], top + .001, b[2]), (b[1], top + .001, b[2]), (b[1], top + .001, b[3]), (b[0], top + .001, b[3])], (110, 114, 118), w=1.2)
    if P.pos[1] > top:
        _q(P, d, c, L, [(b[0] + .03, top + .002, b[2] + .03), (b[1] - .03, top + .002, b[2] + .03), (b[1] - .03, top + .002, b[2] + .25),
                        (b[0] + .03, top + .002, b[2] + .25)], (84, 88, 92), w=0)
    # tap
    P.seg(d, c, (1.4, top, 6.43), (1.4, top + .3, 6.43), w=max(2.0, P.F * .025 / max(.4, P.depth(1.4, 1.1, 6.43))), fill=L.tone((190, 190, 196), 1.4, 1.1, 6.43))
    P.seg(d, c, (1.4, top + .3, 6.43), (1.4, top + .28, 6.25), w=max(2.0, P.F * .022 / max(.4, P.depth(1.4, 1.2, 6.3))), fill=L.tone((190, 190, 196), 1.4, 1.1, 6.3))
    # dirty / clean bowls: a stack left of the sink and a few in the basin
    dk = kw.get("dirty", 1.0)
    for i in range(4):
        y = top + i * .07
        _bowl3d(P, d, c, L, .62, y, 6.18, full=0, r=.15 - i * .008, col=mix((236, 232, 220), (196, 170, 130), dk * (.6 if i % 2 else 1)))
    if dk > 0:
        for (x, z, r_) in ((1.25, 6.12, .13), (1.55, 6.2, .14)):
            _bowl3d(P, d, c, L, x, top + .005, z, full=0, r=r_, col=mix((236, 232, 220), (190, 160, 120), dk))
    # drying rack with clean bowls on the right
    cl = kw.get("clean", 0.0)
    for i in range(int(round(6 * cl))):
        x = 2.05 + (i % 3) * .26
        z = 6.15 + (i // 3) * .15
        _bowl3d(P, d, c, L, x, top + .01, z, full=0, r=.1)
    # silver coins on the counter
    for i in range(int(kw.get("coins", 0))):
        x = 1.9 + (_h(i, 3) - .5) * .25
        z = 5.98 + _h(i, 4) * .12
        y = top + .002 + (i // 6) * .004
        q = (x, y, z)
        if P.depth(*q) > .1:
            sx, sy = P.p(*q)
            rr = max(1.4, P.F * .04 / P.depth(*q))
            ell(d, c, sx, sy, rr, rr * .5, fill=(214, 216, 222), w=2.5)
    # the little lamp over the sink
    sk = kw.get("sink", 1.0)
    _box(P, d, c, L, 1.2, 2.38, 6.3, 1.6, 2.44, 6.5, (60, 60, 64), w=1.0)
    q = (1.4, 2.36, 6.4)
    if sk > 0 and P.depth(*q) > .1:
        sx, sy = P.p(*q)
        glow(d, c, circle=(sx, sy, P.F * .35 / P.depth(*q)), col=(255, 210, 150), alpha=.22 * sk, blur=P.F * .1 / P.depth(*q))


def _window(P, d, c, L, kw, t, refl_cast):
    """The night window over the sink: black glass with the blizzard outside, and faint reflections of the room."""
    x0, x1, y0, y1 = SWIN
    pts = [(x0, y0, KZ1), (x1, y0, KZ1), (x1, y1, KZ1), (x0, y1, KZ1)]
    if any(P.depth(*q) < .06 for q in pts):
        return
    sp = [P.p(*q) for q in pts]
    day = kw.get("day", 0.0)
    poly(d, c, sp, mix((14, 18, 34), (150, 160, 180), day), w=0)
    bl = kw.get("blizzard", 0.0)
    for i in range(int((46 + 220 * bl) * kw.get("win_snow", 1.0))):  # snow blowing past outside (a blizzard: dense, fast, sideways)
        sp_ = 1 + 4 * bl
        u = (_h(i, 1) + t * (.18 + .1 * _h(i, 2)) * sp_) % 1.0
        v = (_h(i, 3) - t * (.3 + .2 * _h(i, 4)) * (1 + 1.5 * bl)) % 1.0
        q = (x0 + (x1 - x0) * u, y0 + (y1 - y0) * v, KZ1 + .02)
        pq = P.p(*q)
        rr = max(.8, P.F * .008 / P.depth(*q))
        if bl > .2:
            line(d, c, [pq, (pq[0] - rr * 6 * bl, pq[1] - rr * 3 * bl)], w=rr * 1.3, fill=(214, 220, 236))
        else:
            circ(d, c, *pq, rr, fill=(200, 206, 226), w=0)
    if bl > 0:
        glow(d, c, sp, col=(170, 178, 200), alpha=.25 * bl, blur=4)
        for e_ in range(4):  # snow packed into the corners of the panes
            a_, b_ = sp[e_], sp[(e_ + 1) % 4]
            if e_ == 0:
                glow(d, c, [a_, b_, (b_[0], b_[1] - (b_[1] - sp[2][1]) * .18), (a_[0], a_[1] - (a_[1] - sp[3][1]) * .25)], col=(236, 240, 250), alpha=.8 * bl, blur=5)
    if refl_cast:
        img = d._image
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        for _, fn in sorted(refl_cast, key=lambda v: -v[0]):
            if hasattr(fn, "_draw"):
                fn._draw(ld)
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).polygon([c.p(*q) for q in sp], fill=255)
        from PIL import ImageChops
        al = ImageChops.multiply(layer.split()[3], m).point(lambda v: int(v * kw.get("refl_k", .55)))
        img.paste(layer.convert("RGB"), (0, 0), al)
    glow(d, c, [sp[0], sp[1], (sp[1][0], sp[1][1] - (sp[1][1] - sp[2][1]) * .4), (sp[0][0], sp[0][1] - (sp[0][1] - sp[3][1]) * .7)],
         col=(180, 200, 240), alpha=.05)
    # frame + cross bars + a string of lights across the top
    for a_, b_, g, k in ((x0 - .06, x1 + .06, y0 - .06, y0), (x0 - .06, x1 + .06, y1, y1 + .06), (x0 - .06, x0, y0, y1), (x1, x1 + .06, y0, y1),
                         ((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1), (x0, x1, (y0 + y1) / 2 - .02, (y0 + y1) / 2 + .02)):
        _q(P, d, c, L, [(a_, g, KZ1 - .01), (b_, g, KZ1 - .01), (b_, k, KZ1 - .01), (a_, k, KZ1 - .01)], (226, 222, 210), w=1.2)
    _box(P, d, c, L, x0 - .1, y0 - .08, KZ1 - .1, x1 + .1, y0 - .05, KZ1, (226, 222, 210), w=1.0)


def _table(P, d, c, L, kw, t):
    x0, x1, z0, z1, top = TABLE
    steel = (176, 182, 188)
    for x, z in ((x0 + .05, z0 + .05), (x1 - .05, z0 + .05), (x0 + .05, z1 - .05), (x1 - .05, z1 - .05)):
        _box(P, d, c, L, x - .025, 0, z - .025, x + .025, top - .04, z + .025, shade(steel, .8), w=1.0)
    _box(P, d, c, L, x0 + .03, .2, z0 + .03, x1 - .03, .23, z1 - .03, shade(steel, .9), w=1.2)
    for i, x in enumerate((-.7, .45)):  # two stacks of flour sacks on the shelf below
        _box(P, d, c, L, x - .22, .23, z0 + .12, x + .22, .5, z1 - .12, (206, 190, 156), w=1.2)
    _box(P, d, c, L, x0, top - .04, z0, x1, top, z1, steel, w=1.4)
    # on top: a wooden board with a little dough, a rolling pin, the bowl of porridge
    _box(P, d, c, L, -.85, top, z0 + .15, -.15, top + .025, z1 - .15, (190, 150, 100), w=1.0)
    _box(P, d, c, L, -.7, top + .025, 2.95, -.3, top + .06, 3.0, (210, 180, 130), w=1.0)
    if kw.get("bowl", 1.0) > .5:
        _bowl3d(P, d, c, L, .7, top, 3.1, full=1.0, r=.12)


def _sacks(P, d, c, L, kw, t):
    x0, x1, z0, z1, top = SACKS
    for i, (a, b) in enumerate(((z0, z0 + .55), (z0 + .5, z1))):
        _box(P, d, c, L, x0, 0, a, x1, top - .1, b, (206, 190, 156), w=1.4)
        _q(P, d, c, L, [(x0, top - .1, a), (x1, top - .1, a), (x1 - .06, top, (a + b) / 2), (x0 + .06, top, (a + b) / 2)], (216, 200, 166), w=1.2)
        _q(P, d, c, L, [(x0, top - .1, b), (x1, top - .1, b), (x1 - .06, top, (a + b) / 2), (x0 + .06, top, (a + b) / 2)], (196, 180, 146), w=1.2)
        q = (x1 + .002, .22, (a + b) / 2)
        if P.pos[0] > x1 and P.depth(*q) > .1:
            _q(P, d, c, L, [(x1 + .003, .12, a + .12), (x1 + .003, .12, b - .12), (x1 + .003, .3, b - .12), (x1 + .003, .3, a + .12)], (170, 60, 50), w=0)


def _shelves(P, d, c, L, kw, t):
    x0, x1 = KX0, KX0 + .42
    z0, z1 = 3.8, 4.55
    for z in (z0, z1):
        _box(P, d, c, L, x0, 0, z - .03, x1, 2.1, z + .03, (110, 80, 56), w=1.2)
    for y in (.4, .9, 1.4, 1.9):
        _box(P, d, c, L, x0, y - .03, z0, x1, y, z1, (130, 96, 66), w=1.2)
        for j in range(5):  # loaves and Christmas stollen
            z = z0 + .25 + j * .38
            col = (200, 140, 80) if (j + int(y * 3)) % 3 else (236, 226, 206)
            _box(P, d, c, L, x0 + .08, y, z - .14, x1 - .06, y + .13, z + .14, col, w=1.0)


def _cooler_door(P, d, c, L, kw, t, from_inside):
    z0, z1 = COOL
    hh = 2.05
    a = math.radians(100 * kw.get("cooler", 0.0))
    wd = z1 - z0
    x = KX0 + .012 if not from_inside else KX0 - .012
    def W_(u, y):  # hinge at z1, u 0..wd towards z0
        return (KX0 + .012 + math.sin(a) * u, y, z1 - math.cos(a) * u)
    # frame
    if not from_inside:
        _q(P, d, c, L, [(KX0 + .006, 0, z0 - .07), (KX0 + .006, 0, z1 + .07), (KX0 + .006, hh + .07, z1 + .07), (KX0 + .006, hh + .07, z0 - .07)],
           (150, 156, 160), w=1.4)
        if kw.get("cooler", 0.0) > .01:
            Lc = light_cool(kw)
            _q(P, d, c, None, [(KX0 + .008, 0, z0), (KX0 + .008, 0, z1), (KX0 + .008, hh, z1), (KX0 + .008, hh, z0)], Lc.tone((34, 42, 58), -3.5, 1, 3.2), w=1.2)
    w0, w1, y0, y1 = CWIN
    u0, u1 = z1 - w1, z1 - w0
    col = (176, 184, 190)
    pieces = [((0, 0), (wd, y0)), ((0, y1), (wd, hh)), ((0, y0), (u0, y1)), ((u1, y0), (wd, y1))]
    for (ua, ya), (ub, yb) in pieces:
        q = [W_(ua, ya), W_(ub, ya), W_(ub, yb), W_(ua, yb)]
        if all(P.depth(*z) > .06 for z in q):
            P.quad(d, c, q, L.tone(col, *W_((ua + ub) / 2, (ya + yb) / 2)), w=0)
    q = [W_(0, 0), W_(wd, 0), W_(wd, hh), W_(0, hh)]
    if all(P.depth(*z) > .06 for z in q):
        P.quad(d, c, q, None, w=1.6)
        P.quad(d, c, [W_(u0, y0), W_(u1, y0), W_(u1, y1), W_(u0, y1)], None, w=1.4)
        if not from_inside:  # the glass from the kitchen: dark blue, a little frosted
            glow(d, c, [P.p(*W_(u0, y0)), P.p(*W_(u1, y0)), P.p(*W_(u1, y1)), P.p(*W_(u0, y1))], col=(70, 90, 120), alpha=.85)
        hq = W_(wd - .1, 1.05)
        P.seg(d, c, W_(wd - .1, .9), W_(wd - .1, 1.2), w=max(2.0, P.F * .04 / max(.4, P.depth(*hq))), fill=L.tone((80, 80, 86), *hq))


def _cooler_through(P, d, c, kw, t, coolc):
    """Whoever is inside the cooler, seen from the kitchen through its open door (clipped to the doorway)."""
    if not coolc or kw.get("cooler", 0.0) <= .005:
        return
    z0, z1 = COOL
    pts = [(KX0, 0, z0), (KX0, 0, z1), (KX0, 2.05, z1), (KX0, 2.05, z0)]
    if any(P.depth(*q) < .06 for q in pts):
        return
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for x, y, z, fn in sorted(coolc, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
        if hasattr(fn, "_draw"):
            fn._draw(ld)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).polygon([c.p(*P.p(*q)) for q in pts], fill=255)
    from PIL import ImageChops
    img.paste(layer.convert("RGB"), (0, 0), ImageChops.multiply(layer.split()[3], m))


def _front(P, d, c, L, kw, t):
    """Front wall: swinging door to the shop, the clock, the cork board with the note."""
    zf = .01
    _q(P, d, c, L, [(-.45, 0, zf), (.45, 0, zf), (.45, 2.1, zf), (-.45, 2.1, zf)], (150, 110, 76), w=1.6)
    q = (0, 1.5, zf + .005)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        rr = P.F * .16 / P.depth(*q)
        circ(d, c, sx, sy, rr, fill=(60, 50, 40), w=1.4)
        glow(d, c, circle=(sx, sy, rr * .9), col=(255, 200, 130), alpha=.25 * kw.get("lamp", 1.0))
    # wreath on the door
    q = (0, 1.1, zf + .01)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        rr = P.F * .13 / P.depth(*q)
        circ(d, c, sx, sy, rr, fill=None, outline=(40, 100, 60), w=max(2, rr * .5))
        circ(d, c, sx, sy + rr * .9, rr * .2, fill=(200, 40, 40), w=1.0)
    # cork board + note
    _q(P, d, c, L, [(-2.3, 1.2, zf), (-1.2, 1.2, zf), (-1.2, 1.85, zf), (-2.3, 1.85, zf)], (170, 130, 90), w=1.4)
    _q(P, d, c, L, [(-1.95, 1.3, zf + .003), (-1.5, 1.32, zf + .003), (-1.5, 1.72, zf + .003), (-1.95, 1.7, zf + .003)], (246, 236, 196), w=1.0)
    for i in range(4):
        y = 1.62 - i * .08
        P.seg(d, c, (-1.9, y, zf + .005), (-1.55, y, zf + .005), w=1.0, fill=L.tone((90, 90, 110), -1.7, y, 0))
    _q(P, d, c, L, [(-2.2, 1.4, zf + .003), (-2.0, 1.4, zf + .003), (-2.0, 1.65, zf + .003), (-2.2, 1.65, zf + .003)], (220, 120, 110), w=1.0)


def _yard_layer(P, d, c, kw, t, out_cast):
    """The yard drawn from the kitchen camera on a separate picture (pasted through the back door's openings)."""
    img = d._image
    layer = Image.new("RGB", img.size, (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    oc = [(x, y, z, (lambda fn=fn: fn._draw(ld)) if hasattr(fn, "_draw") else fn) for x, y, z, fn in out_cast]
    _outside(P, ld, c, dict(kw, snow=kw.get("snow", 1.0)), t, oc, inside=True)
    return layer


def _paste_through(d, c, P, layer, pts3):
    if layer is None or any(P.depth(*q) < .06 for q in pts3):
        return
    m = Image.new("L", d._image.size, 0)
    ImageDraw.Draw(m).polygon([c.p(*P.p(*q)) for q in pts3], fill=255)
    d._image.paste(layer, (0, 0), m)


def _clock(P, d, c, L, kw, t):
    """The kitchen clock on the left wall, above the flour sacks: a real disc in the wall's plane."""
    xw, yc, zc, r = KX0 + .012, 2.25, 1.95, .17
    if P.pos[0] < xw or P.depth(xw, yc, zc) < .1:
        return
    def W_(a, rr):  # angle from 12 o'clock, clockwise as seen from the room (+x looking at -x: +z is to the left... )
        return (xw, yc + math.cos(a) * rr, zc + math.sin(a) * rr)
    ring = [W_(i * math.pi / 16, r) for i in range(32)]
    poly(d, c, [P.p(*q) for q in [W_(i * math.pi / 16, r + .025) for i in range(32)]], L.tone((60, 50, 44), xw, yc, zc), w=1.4)
    poly(d, c, [P.p(*q) for q in ring], L.tone((236, 232, 220), xw, yc, zc), w=1.2)
    for i in range(12):
        a = i * math.pi / 6
        P.seg(d, c, W_(a, r * .78), W_(a, r * .92), w=max(1.0, P.F * .012 / P.depth(xw, yc, zc)), fill=(30, 30, 34))
    hrs = kw.get("clock", 3.17)
    am, ah = (hrs % 1) * 2 * math.pi, (hrs % 12) / 12 * 2 * math.pi
    c0 = (xw + .002, yc, zc)
    P.seg(d, c, c0, W_(ah, r * .5), w=max(1.5, P.F * .02 / P.depth(*c0)), fill=(24, 24, 28))
    P.seg(d, c, c0, W_(am, r * .8), w=max(1.2, P.F * .013 / P.depth(*c0)), fill=(24, 24, 28))
    circ(d, c, *P.p(*c0), max(1.0, P.F * .012 / P.depth(*c0)), fill=(24, 24, 28), w=0)


def _back_door(P, d, c, L, kw, t, yard=None):
    z0, z1, hh = BDOOR
    a = math.radians(95 * kw.get("bdoor", 0.0))
    def W_(u, y):
        return (KX1 - .012 - math.sin(a) * u, y, z1 - math.cos(a) * u)
    _q(P, d, c, L, [(KX1 - .006, 0, z0 - .07), (KX1 - .006, 0, z1 + .07), (KX1 - .006, hh + .07, z1 + .07), (KX1 - .006, hh + .07, z0 - .07)],
       (120, 90, 66), w=1.4)
    wd = z1 - z0
    if kw.get("bdoor", 0.0) > .005:  # the open doorway: the yard behind it
        _paste_through(d, c, P, yard, [(KX1, 0, z0), (KX1, 0, z1), (KX1, hh, z1), (KX1, hh, z0)])
    q = [W_(0, 0), W_(wd, 0), W_(wd, hh), W_(0, hh)]
    if all(P.depth(*z) > .06 for z in q):
        P.quad(d, c, q, L.tone((80, 104, 94), *W_(wd / 2, 1)), w=1.6)
        u0, u1 = z1 - BWIN[1], z1 - BWIN[0]
        wq = [W_(u0, BWIN[2]), W_(u1, BWIN[2]), W_(u1, BWIN[3]), W_(u0, BWIN[3])]
        P.quad(d, c, wq, (18, 22, 40), w=1.2)
        if yard is not None:
            _paste_through(d, c, P, yard, wq)
            P.quad(d, c, wq, None, w=1.2)
        for i in range(10):
            uu = u0 + (u1 - u0) * _h(i, 8)
            vv = BWIN[2] + (BWIN[3] - BWIN[2]) * ((_h(i, 9) - t * .35) % 1.0)
            circ(d, c, *P.p(*W_(uu, vv)), max(.8, P.F * .008 / max(.4, P.depth(*W_(uu, vv)))), fill=(200, 206, 226), w=0)
        kq = W_(wd - .1, 1.0)
        circ(d, c, *P.p(*kq), max(1.5, P.F * .025 / max(.3, P.depth(*kq))), fill=(200, 170, 90), w=1.0)
    # hook with an apron next to the door
    _q(P, d, c, L, [(KX1 - .02, 1.75, 2.9), (KX1 - .02, 1.75, 3.3), (KX1 - .04, .95, 3.35), (KX1 - .04, .95, 2.85)], (236, 232, 222), w=1.2)


def _lamps(P, d, c, L, kw, t, which=((-.8, 2.0), (.9, 4.4))):
    lk = kw.get("lamp", 1.0)
    for (x, z) in which:
        P.seg(d, c, (x, CEIL, z), (x, 2.56, z), w=1.0)
        top, bot = 2.56, 2.42
        ring = [(x + math.cos(a) * .22, bot, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]]
        if all(P.depth(*q) > .08 for q in ring):
            poly(d, c, _hull([P.p(*q) for q in ring] + [P.p(x - .05, top, z), P.p(x + .05, top, z)]), L.tone((50, 70, 64), x, 2.2, z), w=1.4)
            if lk > 0:
                poly(d, c, [P.p(*q) for q in ring], (255, 236, 190), w=1.0)
                sx, sy = P.p(x, bot, z)
                glow(d, c, circle=(sx, sy, P.F * .5 / P.depth(x, bot, z)), col=(255, 214, 150), alpha=.16 * lk, blur=20)


def _xmas(P, d, c, L, kw, t, part="both"):
    on = kw.get("xmas", 1.0)
    n = 34 if part in ("both", "back") else 0
    for j in range(n):  # along the top of the back wall, sagging between nails
        u = j / (n - 1)
        x = KX0 + .1 + (KX1 - KX0 - .2) * u
        y = 2.52 - .09 * abs(math.sin(u * math.pi * 6))
        if -2.95 < x < -.2:  # the string goes round behind the chimney
            continue
        q = (x, y, KZ1 - .03)
        _glowpt(P, d, c, q, FAIRY[j % 4], on * (.6 + .4 * math.sin(t * 1.5 + j)), r=.022)
    for j in range(24 if part in ("both", "right") else 0):
        u = j / 23
        z = .2 + (KZ1 - .4) * u
        y = 2.52 - .09 * abs(math.sin(u * math.pi * 5))
        _glowpt(P, d, c, (KX1 - .03, y, z), FAIRY[(j + 1) % 4], on * (.6 + .4 * math.sin(t * 1.5 + j * 2)), r=.022)


def _cooler_inside(P, d, c, kw, t):
    """The walk-in cooler around the camera (x < -3): steel walls, shelves of butter and milk, frost; the kitchen shows
    through the door's small window (and the open door)."""
    Lc = light_cool(kw)
    z0, z1 = COOL[0] - .2, COOL[1] + .2
    for axis, pos, u0, u1, v0, v1, col in (("x", CBACK, z0, z1, 0, 2.3, (150, 160, 170)), ("z", z0, CBACK, KX0, 0, 2.3, (140, 150, 160)),
                                           ("z", z1, CBACK, KX0, 0, 2.3, (140, 150, 160)), ("y", 0, CBACK, KX0, z0, z1, (110, 118, 126)),
                                           ("y", 2.3, CBACK, KX0, z0, z1, (130, 138, 146))):
        _grid(P, d, c, Lc, col, axis, pos, u0, u1, v0, v1, 4, 4)
    for zz, side in ((z0 + .02, 1), (z1 - .02, -1)):
        for y in (.5, 1.0, 1.5):
            _box(P, d, c, Lc, CBACK + .1, y - .03, min(zz, zz + side * .45), KX0 - .2, y, max(zz, zz + side * .45), (180, 186, 192), w=1.0)
            for j in range(4):
                x = CBACK + .25 + j * .4
                _box(P, d, c, Lc, x - .12, y, min(zz, zz + side * .35) + .03, x + .12, y + .14, max(zz, zz + side * .35) - .03,
                     (236, 220, 150) if (j + int(y * 2)) % 2 else (230, 234, 240), w=1.0)
    # the front wall seen from inside: steel with the door (closed or open)
    co = kw.get("cooler", 0.0)
    _grid(P, d, c, Lc, (120, 128, 136), "x", KX0 - .01, z0, z1, 0, 2.3, 4, 4, holes=[(COOL[0], COOL[1], 0, 2.05)])
    _cooler_door(P, d, c, Lc, kw, t, True)
    w0, w1, y0, y1 = CWIN
    fr = kw.get("frost", 0.0)
    pts = [(KX0 - .015, y0, w0), (KX0 - .015, y0, w1), (KX0 - .015, y1, w1), (KX0 - .015, y1, w0)]
    if fr > 0 and co < .01 and all(P.depth(*q) > .06 for q in pts):
        sp = [P.p(*q) for q in pts]
        glow(d, c, sp, col=(220, 230, 244), alpha=min(.95, .78 * fr + .14 * fr * fr), blur=2)
        cxw, cyw = (sp[0][0] + sp[1][0] + sp[2][0] + sp[3][0]) / 4, (sp[0][1] + sp[1][1] + sp[2][1] + sp[3][1]) / 4
        for e_ in range(4):  # crystals growing in from the frame
            a_, b_ = sp[e_], sp[(e_ + 1) % 4]
            inner = [(a_[0] + (cxw - a_[0]) * .22, a_[1] + (cyw - a_[1]) * .22), (b_[0] + (cxw - b_[0]) * .22, b_[1] + (cyw - b_[1]) * .22)]
            glow(d, c, [a_, b_, inner[1], inner[0]], col=(240, 246, 252), alpha=.5 * fr, blur=6)
        wp = kw.get("wipe", 0.0)
        if wp > 0:  # a cleared stripe where a finger wiped it (from the kitchen side)
            cx_ = (sp[0][0] + sp[1][0]) / 2
            cy_ = (sp[0][1] + sp[2][1]) / 2
            ww = abs(sp[1][0] - sp[0][0]) * .36 * wp   # a round hole melted by her breath, growing from the middle
            hh_ = ww * .85
            cy_ = cy_ + abs(sp[0][1] - sp[2][1]) * .04
            img = d._image
            # restore the kitchen picture inside the wiped stripe: drawn by the caller as `under`
            under = kw.get("_under")
            if under is not None:
                m = Image.new("L", img.size, 0)
                ImageDraw.Draw(m).ellipse([c.p(cx_ - ww, cy_ - hh_)[0], c.p(cx_ - ww, cy_ - hh_)[1], c.p(cx_ + ww, cy_ + hh_)[0], c.p(cx_ + ww, cy_ + hh_)[1]], fill=255)
                from PIL import ImageFilter
                m = m.filter(ImageFilter.GaussianBlur(c.s(16)))
                from PIL import ImageEnhance
                img.paste(ImageEnhance.Brightness(under).enhance(1.35), (0, 0), m)
        for i in range(0):  # (no dots: they read as snow)
            u, v = _h(i, 11), _h(i, 12)
            q = (KX0 - .016, y0 + (y1 - y0) * v, w0 + (w1 - w0) * u)
            if P.depth(*q) > .06:
                circ(d, c, *P.p(*q), 1.3, fill=(245, 250, 255), w=0)
    if kw.get("phone", 0.0) > 0:
        glow(d, c, circle=(360, 1000, 500), col=(200, 210, 255), alpha=.12 * kw["phone"], blur=80)
    br = kw.get("breath", 0.0)
    if br > 0:  # his own breath in the cold, rising from the bottom of the frame every 1.3 s
        for j in range(3):
            ph = ((t / 1.3) + j / 3.0) % 1.0
            a = br * math.sin(math.pi * ph) * .5
            glow(d, c, circle=(360 + 40 * math.sin(j * 2 + t), 1240 - 420 * ph, 80 + 160 * ph), col=(230, 236, 246), alpha=a, blur=40 + 30 * ph)


def _kitchen(P, d, c, kw, t, cast):
    L = light_in(kw)
    in_cool = P.pos[0] < KX0
    inside_oven = [q for q in cast if q[2] > OV[2] + .01 and OV[0] < q[0] < OV[1] and not getattr(q[3], "_actor", {}).get("refl")]
    refl = [q for q in cast if getattr(q[3], "_actor", {}).get("refl")]
    outc = [q for q in cast if q[0] > KX1 and q not in refl]
    coolc = [q for q in cast if q[0] < KX0 and q not in refl]
    room = [q for q in cast if q not in inside_oven and q not in refl and q not in outc and q not in coolc]
    yard = None
    if P.pos[0] < KX1 and P.depth(KX1, 1.0, 4.05) > .2:
        sx_, sy_ = P.p(KX1, 1.0, 4.05)
        if -300 < sx_ < W + 300:
            yard = _yard_layer(P, d, c, kw, t, outc)
    _shell(P, d, c, L, kw, t, in_cool)
    items = []
    items.append((P.depth(-1.6, .9, OV[2] + .3), lambda: _oven(P, d, c, L, kw, t, [(P.depth(x, y + .9, z), fn) for x, y, z, fn in inside_oven])))
    ok = kw.get("oven", 0.0)
    a = math.radians(140 * ok)
    items.append((P.depth(OPEN[0] + math.cos(a) * .45, .7, OV[2] - .012 - math.sin(a) * .45) - (.02 if ok < .05 else 0), lambda: _oven_door(P, d, c, L, kw, t)))
    items.append((P.depth(1.6, .5, SINKC[2] + .3), lambda: _sink(P, d, c, L, kw, t)))
    items.append((P.depth(1.4, 1.65, KZ1) + .05, lambda: _window(P, d, c, L, kw, t, [(P.depth(x, y + .9, z), fn) for x, y, z, fn in refl])))
    items.append((P.depth(0, .6, 3.1), lambda: _table(P, d, c, L, kw, t)))
    items.append((P.depth(-2.5, .3, 1.25), lambda: _sacks(P, d, c, L, kw, t)))
    items.append((P.depth(-2.8, 1.0, 4.18), lambda: _shelves(P, d, c, L, kw, t)))
    if not in_cool:
        items.append((P.depth(KX0, 1.0, 3.2) + .3, lambda: _cooler_through(P, d, c, kw, t, coolc)))
        items.append((P.depth(KX0, 1.0, 3.2) - (0.0 if kw.get("cooler", 0) > .01 else -.01), lambda: _cooler_door(P, d, c, L, kw, t, False)))
    if P.pos[0] < KX1:
        items.append((P.depth(KX1, 1.0, 4.05) + .01, lambda: _back_door(P, d, c, L, kw, t, yard)))
    if P.pos[2] > 0:
        items.append((P.depth(0, 1.0, 0) + .01, lambda: _front(P, d, c, L, kw, t)))
    items.append((P.depth(KX0, 2.2, 1.95) + .01, lambda: _clock(P, d, c, L, kw, t)))
    items.append((P.depth(0.0, 2.5, KZ1) + .02, lambda: _xmas(P, d, c, L, kw, t, "back")))
    items.append((P.depth(KX1, 2.5, 3.2) + .02, lambda: _xmas(P, d, c, L, kw, t, "right")))
    for lx, lz in ((-.8, 2.0), (.9, 4.4)):
        items.append((P.depth(lx, 2.25, lz), lambda lx=lx, lz=lz: _lamps(P, d, c, L, kw, t, [(lx, lz)])))
    for x, y, z, fn in room:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97 and not getattr(fn, "_actor", {}).get("noshadow"):
                glow(d, c, [P.p(x + math.cos(q) * .3, .006, z + math.sin(q) * .2) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(30, 18, 14), alpha=.3, blur=P.F * .03 / dep)
            fn()
        fd = getattr(fn, "_actor", {}).get("zbias", 0.0)
        items.append((P.depth(x, y + .9, z) + fd, go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def bakery(d, c, t=0.0, _cast=(), **kw):
    P = bcam(kw)
    if P.pos[0] > KX1:  # outside in the yard
        _outside(P, d, c, kw, t, [q for q in _cast if q[0] > KX1])
        return
    if P.pos[0] < KX0:  # in the walk-in cooler: the kitchen first (seen through the window), then the cooler round us
        rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 10, 14), w=0)
        _kitchen(P, d, c, kw, t, [q for q in _cast if q[0] >= KX0])
        under = d._image.copy()
        kw2 = dict(kw, _under=under)
        _cooler_inside(P, d, c, kw2, t)
        for x, y, z, fn in [q for q in _cast if q[0] < KX0]:
            fn()
        return
    rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 10, 14), w=0)
    _kitchen(P, d, c, kw, t, _cast)


SETS = {"bakery": (bakery, None)}
WORLD = {"bakery": bcam}
LIGHTS = {"bakery": actor_light}


# ------------------------------------------------------------------ the article on Nico's phone, the coins
def bphone(d, c, t=0.0, title="Frau Perchta", lines=(), hl=-1, hl_k=1.0, pic=1.0, scroll=0.0, **kw):
    """Nico's phone filling the frame (held in the dark kitchen): an old folklore article with a woodcut of her.
    hl = index of the line being highlighted (a yellow marker sweeps over it, hl_k 0..1); scroll moves the page up (px)."""
    from . import chars_perchta as cp
    rect(d, c, -900, -900, W + 900, H + 900, fill=(26, 22, 26), w=0)
    glow(d, c, circle=(360, 640, 520), col=(70, 60, 70), alpha=.5, blur=120)
    x0, x1, y0, y1 = 70, 650, 90, 1250
    from .draw import rrect
    rrect(d, c, x0 - 22, y0 - 40, x1 + 22, y1 + 60, 56, fill=(16, 16, 20), w=5)
    rect(d, c, x0, y0, x1, y1, fill=(244, 240, 232), w=0)
    outer = d
    page = Image.new("RGB", d._image.size, (244, 240, 232))
    d = ImageDraw.Draw(page)
    ys = y0 - scroll
    rect(d, c, x0, ys, x1, ys + 90, fill=(60, 44, 40), w=0)
    props.fit_text(d, c, "Winter Folklore of the Alps", x0 + 20, ys + 14, x1 - 20, ys + 76, color=(240, 226, 200), max_px=34)
    props.fit_text(d, c, title, x0 + 20, ys + 110, x1 - 20, ys + 190, color=(120, 30, 26), max_px=64)
    if pic > 0:  # the old woodcut: her on a sepia plate
        rect(d, c, x0 + 60, ys + 210, x1 - 60, ys + 560, fill=(226, 212, 180), w=3)
        cp.perchta(d, c, 360, ys + 548, t=0.0, s=.5, look=.5, grin=.4, hl=(-110, -280), hr=(90, -150))
        for i in range(30):  # engraving hatch
            yy = ys + 220 + i * 11
            line(d, c, [(x0 + 66, yy), (x0 + 120, yy - 20)], w=1.0, fill=(150, 130, 100), round_caps=False)
            line(d, c, [(x1 - 120, yy), (x1 - 66, yy - 20)], w=1.0, fill=(150, 130, 100), round_caps=False)
        glow(d, c, [(x0 + 60, ys + 210), (x1 - 60, ys + 210), (x1 - 60, ys + 560), (x0 + 60, ys + 560)], col=(170, 130, 80), alpha=.25)
    yy = ys + 600
    for i, ln in enumerate(lines):
        h = 112
        if i == hl:
            k = max(0.0, min(1.0, hl_k))
            rect(d, c, x0 + 26, yy + 8, x0 + 26 + (x1 - x0 - 52) * k, yy + h - 8, fill=(255, 226, 90), w=0)
        props.fit_text(d, c, ln, x0 + 34, yy + 10, x1 - 34, yy + h - 10, color=(30, 26, 30), max_px=36, align="left")
        yy += h
    m = Image.new("L", page.size, 0)
    ImageDraw.Draw(m).rectangle([c.p(x0, y0)[0], c.p(x0, y0)[1], c.p(x1, y1)[0], c.p(x1, y1)[1]], fill=255)
    outer._image.paste(page, (0, 0), m)  # the page only shows inside the screen
    d = outer
    glow(d, c, [(x0, y0), (x1, y0), (x1, y0 + 300), (x0, y0 + 300)], col=(255, 255, 255), alpha=.05)


def bcoins(d, c, t=0.0, n=9, years=(1893, 1921, 1938, 1956, 1972, 1989, 2003, 2015, 2026), light=0.0, **kw):
    """Close on the steel counter by the sink: the silver coins she left, old dates stamped on them."""
    rect(d, c, -900, -900, W + 900, H + 900, fill=mix((150, 156, 164), (196, 200, 206), light), w=0)
    for i in range(-10, 30):
        line(d, c, [(-900, i * 70), (W + 900, i * 70 + 30)], w=1.2, fill=mix((140, 146, 154), (186, 190, 198), light), round_caps=False)
    pos = [(250, 560), (470, 520), (360, 720), (200, 820), (540, 760), (420, 930), (230, 1060), (560, 1010), (380, 400)]
    for i in range(min(n, len(pos))):
        x, y = pos[i]
        r = 92
        ell(d, c, x + 8, y + 12, r, r * .96, fill=(90, 94, 100), w=0)
        circ(d, c, x, y, r, fill=mix((176, 178, 186), (214, 216, 222), .5 + .5 * _h(i, 3)), w=4)
        circ(d, c, x, y, r * .82, fill=None, outline=(150, 152, 160), w=2)
        # a worn face in profile (a woman with a long nose) and the year
        for k_ in range(24):  # beaded rim
            a_ = k_ * math.pi / 12
            circ(d, c, x + math.cos(a_) * r * .9, y + math.sin(a_) * r * .9, 3, fill=(150, 152, 160), w=0)
        for a_ in (-35, 0, 35):  # the stamped goose foot
            ra = math.radians(a_ - 90)
            line(d, c, [(x, y + 10), (x + math.cos(ra) * 46, y + 10 + math.sin(ra) * 46)], w=7, fill=(140, 142, 150))
        poly(d, c, [(x, y + 10), (x - 27, y - 28), (x, y - 36), (x + 27, y - 28)], (168, 170, 178), w=0)
        circ(d, c, x, y + 12, 7, fill=(140, 142, 150), w=0)
        props.fit_text(d, c, str(years[i % len(years)]), x - 60, y + 30, x + 60, y + 70, color=(90, 92, 100), max_px=30)
    glow(d, c, [(-900, -900), (W + 900, -900), (W + 900, 300), (-900, 300)], col=(255, 230, 190), alpha=.12 * light)


SETS["bphone"] = (bphone, None)
SETS["bcoins"] = (bcoins, None)


def sink_pov(d, c, t=0.0, k=0.0, scrub=1.0, stop=0.0, light=0.0, release=0.0, **kw):
    """Nico's eyes looking down into the sink: a white bowl in grey soapy water, his orange sleeves and hands with the
    sponge. k 0..1: her long grey hands come in over his shoulders (from the bottom corners) and close over his hands;
    after that they scrub together."""
    from . import chars_perchta as cp
    from .characters import SKIN
    from .chars_cinema import HOOD, HOOD_D
    rect(d, c, -900, -900, W + 900, H + 900, fill=mix((120, 126, 134), (170, 174, 180), light), w=0)
    from .draw import rrect
    rrect(d, c, 30, 120, 690, 1180, 60, fill=mix((92, 98, 106), (140, 146, 154), light), w=5)        # basin
    rrect(d, c, 70, 170, 650, 1130, 50, fill=mix((120, 128, 136), (170, 176, 182), light), w=0)     # soapy water
    for i in range(40):  # foam
        x = 90 + _h(i, 1) * 540
        y = 190 + _h(i, 2) * 900
        circ(d, c, x, y, 8 + 16 * _h(i, 3), fill=mix((200, 204, 210), (236, 238, 242), light), w=1.2)
    m = (1 - stop)
    ph = t * 6.0
    ox, oy = math.sin(ph) * 30 * scrub * m, math.cos(ph) * 18 * scrub * m
    # the bowl
    ell(d, c, 360 + ox * .3, 600 + oy * .3, 230, 200, fill=(236, 232, 220), w=5)
    ell(d, c, 360 + ox * .3, 600 + oy * .3, 180, 152, fill=(222, 214, 196), w=3)
    poly(d, c, [(300 + ox * .3, 560), (380 + ox * .3, 540), (420 + ox * .3, 600), (340 + ox * .3, 640)], (196, 168, 120), w=0)  # crust left
    # his arms from the bottom edge, both hands on the sponge in the bowl
    rel = ease(min(1.0, max(0.0, release)))
    hl = (290 + ox - 40 * rel, 690 + oy + 250 * rel)
    hr = (430 + ox + 40 * rel, 700 + oy + 250 * rel)
    for (sx, sy), (hx, hy) in (((150, 1400), hl), ((570, 1400), hr)):
        line(d, c, [(sx, sy), (hx, hy + 40)], w=150, fill=OUT)
        line(d, c, [(sx, sy), (hx, hy + 40)], w=140, fill=HOOD)
        line(d, c, [(sx + (hx - sx) * .82, sy + (hy + 40 - sy) * .82 - 10), (hx, hy + 40)], w=150, fill=OUT)
        line(d, c, [(sx + (hx - sx) * .82, sy + (hy + 40 - sy) * .82 - 10), (hx, hy + 40)], w=140, fill=HOOD_D)  # cuff
    sox, soy = ox * (1 - rel), oy * (1 - rel)
    rrect(d, c, 300 + sox, 600 + soy, 440 + sox, 680 + soy, 18, fill=(230, 200, 70), w=4)  # sponge
    for hx, hy in (hl, hr):
        circ(d, c, hx, hy, 62, fill=(246, 214, 210), w=5)
        for j_ in range(3):  # red, raw knuckles
            circ(d, c, hx - 26 + j_ * 26, hy - 36, 10, fill=(226, 130, 126), w=0)
    # her hands over his
    if k > 0:
        e = ease(min(1.0, k))
        for side, (hx, hy) in ((-1, hl), (1, hr)):
            sx, sy = 360 + side * 520, 1500
            tx_, ty_ = hx + side * 6, hy + 150
            px_, py_ = sx + (tx_ - sx) * e, sy + (ty_ - sy) * e
            cp._thick(d, c, [(sx, sy), (px_, py_)], 80, cp.SKINP)
            cp.long_hand(d, c, px_, py_, 2.9, ang=-90 + side * 6, curl=.35 + .3 * e, col=cp.SKINP, length=.82)

SETS["sink_pov"] = (sink_pov, None)
