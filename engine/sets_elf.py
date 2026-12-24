"""'Who Moves the Elf?' (ep025): the Parkers' kitchen, its pantry and the hall to the front door, in one 3D world; Nico's phone in
his hands; Nico's bedroom with the wardrobe.

World (metres, y up, floor 0, ceiling CEIL = 2.6). Kitchen x -2.6..2.6, z 0..5.0.
  Left wall x = -2.6: the doorway to the hall (z 0.7..1.8, 2.15 high) and the pantry door (z 3.0..3.85, 2.05 high, hinge at z 3.85,
  it swings into the kitchen). Pantry behind it: x -3.8..-2.6, z 2.9..4.3 (shelves, dark). Hall: x -6.0..-2.6, z 0.6..2.0, the front door
  in its far wall x = -6.0 (z 0.85..1.75) with a thumb-turn deadbolt.
  Back wall z = 5.0: counter x -2.6..0.5 (top .92, front z 4.38) with the sink under the window (x -1.5..-0.2, y 1.15..2.0), the back
  door x 0.7..1.6 (glass in its top half), the fridge x 1.75..2.6 (z 4.3..5.0, 1.85 high) with the note and Lily's drawings.
  Island x -0.7..0.9, z 2.0..2.9, top .92. Cat bowls at (-1.5, 2.3). Wall camera high in the front-right corner CAMP (white, blue LED).
Set `pkit`: camera ex ey ez / tx ty tz (or pitch, yaw) / F.
  lamp 0..1 (pendants over the island + under-cabinet lights), tree 0..1 (the little tree on the counter and the garland), hall 0..1
  (hall lamp), pantry 0..1 (door open; 0.04 = a crack), bdoor 0..1 back door, fdoor 0..1 front door, bolt 0..1 front deadbolt (1 = locked),
  flour 0..1 (flour on the island), angel 0..1 (the snow-angel shape pressed into it), night 1 = every light off (midnight),
  flash = [x, y, z, k] a phone light in the world, led 0..1 the camera's blue light, clock "11:59" (oven clock text).
  Actors with wx / wz stand in this world; wy = height (island / counter top .92).
Set `pphone`: Nico's phone in both hands (first person). mode "call" (Lily on the beach), "app" (HomeCam: the shot's inset shows the
  feed at SCR, scrub 0..1 = the timeline, time = the clock text, live 1 = LIVE badge), "msg" (a photo message from an unknown
  number: the inset shows the photo at SCR), "lock" (dark screen with a banner). bg = {...} pkit keywords for the blurred room behind.
  shake 0..1. batt 0..1 (one percent warning banner).
Set `ebed`: Nico's bedroom from 'Door 24' (sets_paper.pbed) without the calendar, plus the tall wardrobe in the front-left corner
  (WARD, top 2.0) and the doll on the desk (desk_doll = {"cap": 1, ...}).
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props

CEIL = 2.6
KX0, KX1, KZ1 = -2.6, 2.6, 5.0
WALLC = (200, 188, 164)
TILE = (226, 224, 214)
FLOORC = (150, 120, 88)
CEILC = (222, 216, 204)
CAB = (92, 112, 120)           # blue-grey cabinets
CAB_D = (70, 86, 94)
TOP = (214, 210, 200)          # counter tops
WOOD = (120, 84, 56)
HALLW = (172, 150, 128)
HDOOR = (0.7, 1.8, 2.15)       # hall doorway z0, z1, height (left wall)
PDOOR = (3.0, 3.85, 2.05)      # pantry door z0, z1 (hinge), height
PX0, PZ0, PZ1 = -3.8, 2.9, 4.3 # pantry box
HX0, HZ0, HZ1 = -6.0, 0.6, 2.0 # hall box
FDOOR = (0.85, 1.75, 2.1)      # front door z0, z1, height (wall x = HX0)
BDOOR = (0.7, 1.6, 2.05)       # back door x0, x1, height (back wall)
ISL = (-0.7, 0.9, 2.0, 2.9, .92)
BLOCK = (150, 108, 72)      # the island's butcher-block top
FRIDGE = (1.75, 2.6, 4.3, 5.0, 1.85)
WINB = (-1.5, -0.2, 1.15, 2.0)
CAMP = (2.48, 2.4, 0.12)
BOWL = (-1.5, 2.3)
FAIRY = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def kcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", .5))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.0), kw.get("tz", 4.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light(kw):
    night = kw.get("night", 0.0)
    lamp = kw.get("lamp", 1.0) * (1 - night)
    tr = kw.get("tree", 1.0) * (1 - night)
    hall = kw.get("hall", 0.6) * (1 - night)
    L = [(-.2, 1.95, 2.45, .5 * lamp, (1.12, .92, .66), 1.8), (.55, 1.95, 2.45, .45 * lamp, (1.12, .92, .66), 1.8),
         (-1.2, 1.3, 4.6, .35 * lamp, (1.05, .95, .8), 1.4), (-2.2, 1.2, 4.7, .3 * tr, (1.1, .75, .7), 1.0),
         (-4.4, 2.1, 1.3, .55 * hall, (1.12, .9, .62), 1.6), (-.8, 1.6, 5.2, .22, (.55, .7, 1.15), 1.6),
         (1.15, 1.6, 5.2, .16, (.55, .7, 1.15), 1.3)]
    fl = kw.get("flash")
    if fl:
        L.append((fl[0], fl[1], fl[2], fl[3], (1.05, 1.02, .95), fl[4] if len(fl) > 4 else 1.6))
    amb = (.2 + .14 * lamp, .21 + .12 * lamp, .3 + .06 * lamp)
    if night:
        amb = tuple(a * (1 - .55 * night) for a in amb)
    return Lamps(amb, L)


def actor_light(kw):
    L = light(kw)
    return lambda x, y, z: L.mul(x, y, z)


def _shadow(P, d, c, x, z, y=0.0, r=.32, a=.3):
    dep = P.depth(x, y, z)
    if dep > .4 and abs(P.f[1]) < .97:
        glow(d, c, [P.p(x + math.cos(q) * r, y + .004, z + math.sin(q) * r * .65) for q in [i * math.pi / 8 for i in range(16)]],
             col=(16, 10, 14), alpha=a, blur=P.F * .03 / dep)


def _corners(P, d, c, x0, x1, y1, z0, z1, col=(60, 50, 46)):
    for a, b in (((x0, 0, z0), (x0, 0, z1)), ((x1, 0, z0), (x1, 0, z1)), ((x0, 0, z1), (x1, 0, z1)), ((x0, y1, z1), (x1, y1, z1)),
                 ((x0, y1, z0), (x0, y1, z1)), ((x1, y1, z0), (x1, y1, z1)), ((x0, 0, z1), (x0, y1, z1)), ((x1, 0, z1), (x1, y1, z1)),
                 ((x0, 0, z0), (x1, 0, z0)), ((x0, y1, z0), (x1, y1, z0)), ((x0, 0, z0), (x0, y1, z0)), ((x1, 0, z0), (x1, y1, z0))):
        P.seg(d, c, a, b, w=1.5, fill=col)


def _glowpt(P, d, c, q, col, k, r=.02, halo=3.2):
    dep = P.depth(*q)
    if dep < .15:
        return
    sx, sy = P.p(*q)
    rr = max(1.2, P.F * r / dep)
    if k > .05:
        glow(d, c, circle=(sx, sy, rr * halo), col=col, alpha=.3 * k, blur=rr * 1.5)
    circ(d, c, sx, sy, rr, fill=mix(shade(col, .4), mix(col, (255, 255, 255), .3), k), w=max(.8, rr * .25))


# ------------------------------------------------------------------ rooms
def _hall(P, d, c, L, kw, t):
    def wl(u, v):
        return (222, 214, 196) if v < .12 else shade(HALLW, .97 + .04 * (int((u + 20) / .25) % 2))

    def fl(u, v):
        return shade((116, 82, 56), .9 + .14 * _h(int((v + 9) / .14), 3))
    z0, z1, h = FDOOR
    _grid(P, d, c, L, (116, 82, 56), "y", 0, HX0, KX0, HZ0, HZ1, 14, 6, pat=fl)
    _grid(P, d, c, L, CEILC, "y", CEIL, HX0, KX0, HZ0, HZ1, 10, 4)
    _grid(P, d, c, L, HALLW, "z", HZ0, HX0, KX0, 0, CEIL, 14, 8, pat=wl)
    _grid(P, d, c, L, HALLW, "z", HZ1, HX0, KX0, 0, CEIL, 14, 8, pat=wl)
    _grid(P, d, c, L, HALLW, "x", HX0, HZ0, HZ1, 0, CEIL, 6, 8, holes=[(z0, z1, 0, h)], pat=wl)
    _grid(P, d, c, L, HALLW, "x", KX0, HZ0, HZ1, 0, CEIL, 6, 8, holes=[(HDOOR[0], HDOOR[1], 0, HDOOR[2])], pat=wl)
    _corners(P, d, c, HX0, KX0, CEIL, HZ0, HZ1)
    # runner rug
    _q(P, d, c, L, [(HX0 + .4, .006, 1.0), (KX0 - .3, .006, 1.0), (KX0 - .3, .006, 1.6), (HX0 + .4, .006, 1.6)], (120, 50, 50), w=1.2)
    # the front door
    _fdoor(P, d, c, L, kw, t)
    # coats on hooks on the right-hand wall (z = HZ0), photos on the other
    for i, (xx, col) in enumerate(((-5.3, (60, 70, 96)), (-5.0, (150, 60, 50)), (-4.7, (90, 90, 80)))):
        _q(P, d, c, L, [(xx - .16, 1.0, HZ0 + .02), (xx + .16, 1.0, HZ0 + .02), (xx + .12, 1.75, HZ0 + .02), (xx - .12, 1.75, HZ0 + .02)], col, w=1.4)
        _box(P, d, c, L, xx - .02, 1.74, HZ0, xx + .02, 1.8, HZ0 + .08, (60, 60, 64), w=1)
    for i, xx in enumerate((-5.2, -4.4, -3.6)):
        _q(P, d, c, L, [(xx - .22, 1.3, HZ1 - .012), (xx + .22, 1.3, HZ1 - .012), (xx + .22, 1.72, HZ1 - .012), (xx - .22, 1.72, HZ1 - .012)], (70, 50, 36), w=1.4)
        _q(P, d, c, L, [(xx - .17, 1.35, HZ1 - .016), (xx + .17, 1.35, HZ1 - .016), (xx + .17, 1.67, HZ1 - .016), (xx - .17, 1.67, HZ1 - .016)],
           ((150, 176, 196), (196, 170, 130), (170, 190, 150))[i], w=1)
    # console table with the lamp
    _box(P, d, c, L, -4.6, .78, HZ1 - .36, -3.7, .82, HZ1 - .02, WOOD, w=1.4)
    for xx in (-4.55, -3.75):
        _box(P, d, c, L, xx - .02, 0, HZ1 - .32, xx + .02, .78, HZ1 - .28, WOOD, w=1)
    q = (-4.15, .82, HZ1 - .2)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        k = P.F / P.depth(*q) / 200
        on = kw.get("hall", 0.6) * (1 - kw.get("night", 0.0))
        line(d, c, [(sx, sy), (sx, sy - 60 * k)], w=4 * k, fill=(50, 46, 44))
        poly(d, c, [(sx - 16 * k, sy - 104 * k), (sx + 16 * k, sy - 104 * k), (sx + 28 * k, sy - 60 * k), (sx - 28 * k, sy - 60 * k)],
             mix((150, 130, 100), (255, 226, 170), on), w=1.6)
        if on > .1:
            glow(d, c, circle=(sx, sy - 80 * k, 120 * k), col=(255, 210, 140), alpha=.22 * on, blur=40 * k)


def _fdoor(P, d, c, L, kw, t):
    z0, z1, h = FDOOR
    x = HX0
    op = kw.get("fdoor", 0.0)
    # outside: night snow
    _q(P, d, c, None, [(x - .03, 0, z0), (x - .03, 0, z1), (x - .03, h, z1), (x - .03, h, z0)], (30, 40, 70), w=0)
    if op > 0:
        _q(P, d, c, None, [(x - .03, 0, z0), (x - .03, 0, z1), (x - .03, .25, z1), (x - .03, .3, z0)], (170, 182, 214), w=0)
    for a, b, g, k in ((z0 - .1, z0, 0, h + .1), (z1, z1 + .1, 0, h + .1), (z0, z1, h, h + .1)):
        _box(P, d, c, L, x, g, a, x + .04, k, b, (226, 220, 206), w=1.4)
    a = math.radians(80 * op)   # hinge at z0, swings into the hall
    def D(zz, y):
        u = zz - z0
        return (x + .02 + math.sin(a) * u, y, z0 + math.cos(a) * u)
    _q(P, d, c, L, [D(z0, 0), D(z1, 0), D(z1, h), D(z0, h)], (120, 40, 44), w=1.8)
    for g, k_ in ((.15, .95), ):
        _q(P, d, c, L, [D(z0 + .12, g), D(z1 - .12, g), D(z1 - .12, k_), D(z0 + .12, k_)], (104, 34, 38), w=1.2)
    _q(P, d, c, None, [D(z0 + .15, 1.25), D(z1 - .15, 1.25), D(z1 - .15, 1.9), D(z0 + .15, 1.9)], (44, 56, 96), w=1.4)
    # knob + deadbolt thumb-turn
    for y_, r_ in ((1.0, .03), (1.22, .028)):
        q = D(z1 - .1, y_)
        q = (q[0] + .03, q[1], q[2])
        if P.depth(*q) > .15:
            circ(d, c, *P.p(*q), P.F * r_ / P.depth(*q), fill=L.tone((206, 176, 96), *q), w=1.4)
    bo = kw.get("bolt", 1.0)
    q = D(z1 - .1, 1.22)
    q = (q[0] + .045, q[1], q[2])
    if P.depth(*q) > .15:
        sx, sy = P.p(*q)
        rr = P.F * .026 / P.depth(*q)
        ang = math.radians(90 * bo)
        line(d, c, [(sx - math.cos(ang) * rr, sy - math.sin(ang) * rr), (sx + math.cos(ang) * rr, sy + math.sin(ang) * rr)], w=max(1.5, rr * .5), fill=(90, 70, 30))
    # a wreath on the door
    q = D((z0 + z1) / 2, 1.55)
    q = (q[0] + .04, q[1], q[2])
    if P.depth(*q) > .2 and op < .3:
        sx, sy = P.p(*q)
        rr = P.F * .16 / P.depth(*q)
        circ(d, c, sx, sy + rr * .15, rr, fill=None, outline=L.tone((40, 90, 56), *q), w=max(2, rr * .35))
        circ(d, c, sx, sy + rr * .9, rr * .22, fill=L.tone((190, 40, 44), *q), w=1.2)


def _pantry(P, d, c, L, kw, t):
    """The inside of the pantry: dark shelves of cans and boxes."""
    fl = kw.get("flash")
    L = Lamps((.09, .09, .13), [(KX0 + .5, 1.6, 3.4, .25 * kw.get("lamp", 1.0) * (1 - kw.get("night", 0.0)) * min(1.0, kw.get("pantry", 0.0) * 3), (1.1, .9, .7), 1.0)] +
              ([(fl[0], fl[1], fl[2], fl[3], (1.05, 1.02, .95), 1.4)] if fl else []))
    def wl(u, v):
        return shade((150, 136, 116), .95 + .05 * (int(v / .3) % 2))
    _grid(P, d, c, L, (120, 100, 80), "y", 0, PX0, KX0, PZ0, PZ1, 4, 4)
    _grid(P, d, c, L, (170, 160, 146), "y", CEIL, PX0, KX0, PZ0, PZ1, 3, 3)
    _grid(P, d, c, L, (150, 136, 116), "x", PX0, PZ0, PZ1, 0, CEIL, 5, 8, pat=wl)
    _grid(P, d, c, L, (150, 136, 116), "z", PZ0, PX0, KX0, 0, CEIL, 4, 8, pat=wl)
    _grid(P, d, c, L, (150, 136, 116), "z", PZ1, PX0, KX0, 0, CEIL, 4, 8, pat=wl)
    for y in (.45, .9, 1.35, 1.8):
        _box(P, d, c, L, PX0, y - .03, PZ0 + .02, PX0 + .42, y, PZ1 - .02, (150, 120, 84), w=1.2)
        for j in range(7):
            zz = PZ0 + .1 + j * .18
            hh = .14 + .12 * _h(j, int(y * 10))
            col = ((176, 60, 50), (210, 180, 90), (80, 120, 150), (200, 200, 190), (110, 140, 90))[(j + int(y * 3)) % 5]
            _box(P, d, c, L, PX0 + .05, y, zz, PX0 + .3, y + hh, zz + .13, col, w=1)
    # a mattress of old blankets on the floor, a water bottle and wrappers: somebody lives in here
    if kw.get("nest", 1.0) > 0:
        _box(P, d, c, L, -3.6, 0, 3.1, -2.75, .12, 4.15, (96, 86, 110), w=1.4)
        _box(P, d, c, L, -3.55, .12, 3.6, -3.05, .2, 4.1, (150, 70, 60), w=1.2)
        for i in range(5):
            q = (-3.1 + .2 * _h(i, 3), .13, 3.2 + .3 * _h(i, 4))
            if P.depth(*q) > .2:
                sx, sy = P.p(*q)
                k = P.F / P.depth(*q) / 200
                poly(d, c, [(sx - 7 * k, sy - 3 * k), (sx + 8 * k, sy - 4 * k), (sx + 6 * k, sy + 3 * k), (sx - 8 * k, sy + 3 * k)], L.tone((200, 60, 60), *q), w=1)


def _pdoor(P, d, c, L, kw):
    z0, z1, h = PDOOR
    x = KX0
    op = kw.get("pantry", 0.0)
    a = math.radians(100 * op)   # hinge at z1, swings into the kitchen

    def D(zz, y):
        u = z1 - zz
        return (x + .02 + math.sin(a) * u, y, z1 - math.cos(a) * u)
    _q(P, d, c, L, [D(z0, 0), D(z1, 0), D(z1, h), D(z0, h)], (226, 220, 206), w=1.8)
    for g, k_ in ((.15, .95), (1.1, 1.9)):
        _q(P, d, c, L, [D(z0 + .1, g), D(z1 - .1, g), D(z1 - .1, k_), D(z0 + .1, k_)], (212, 206, 192), w=1.1)
    q = D(z0 + .08, 1.0)
    q = (q[0] + .03 * math.cos(a), q[1], q[2])
    if P.depth(*q) > .15:
        circ(d, c, *P.p(*q), P.F * .028 / P.depth(*q), fill=L.tone((190, 170, 110), *q), w=1.4)
    # a little paper sign on it: PANTRY
    if kw.get("sign", 1):
        pts = [D(z0 + .28, 1.62), D(z1 - .28, 1.62), D(z1 - .28, 1.78), D(z0 + .28, 1.78)]
        pts = [(p[0] + .004, p[1], p[2]) for p in pts]
        _q(P, d, c, L, pts, (240, 236, 220), w=1)


def _hole_frame(P, d, c, L, x, z0, z1, h):
    for a_, b_, g, k in ((z0 - .08, z0, 0, h + .08), (z1, z1 + .08, 0, h + .08), (z0, z1, h, h + .08)):
        _box(P, d, c, L, x - .02, g, a_, x + .03, k, b_, (230, 224, 210), w=1.3)


def _kshell(P, d, c, L, kw, t):
    def fl(u, v):
        return shade(FLOORC, .94 + .07 * ((int((u + 9) / .4) + int((v + 9) / .4)) % 2))

    def wl(u, v):
        return shade(WALLC, .985 + .03 * _h(int((u + 9) * 7), int(v * 7)))

    def cl(u, v):
        return shade(CEILC, .985 + .03 * _h(int((u + 9) * 9), int(v * 9)))

    def bw(u, v):  # tiled splash-back above the counter
        if .92 < v < 1.5 and u < .5:
            return shade(TILE, .96 + .05 * ((int((u + 9) / .15) + int(v / .075)) % 2))
        return wl(u, v)
    _grid(P, d, c, L, FLOORC, "y", 0, KX0, KX1, 0, KZ1, 26, 26, pat=fl)
    _grid(P, d, c, L, CEILC, "y", CEIL, KX0, KX1, 0, KZ1, 40, 40, pat=cl)
    bx0, bx1, bh = BDOOR
    _grid(P, d, c, L, WALLC, "z", KZ1, KX0, KX1, 0, CEIL, 34, 16, holes=[(WINB[0], WINB[1], WINB[2], WINB[3]), (bx0, bx1, 0, bh)], pat=bw)
    _grid(P, d, c, L, WALLC, "x", KX1, 0, KZ1, 0, CEIL, 30, 16, pat=wl)
    _grid(P, d, c, L, WALLC, "x", KX0, 0, KZ1, 0, CEIL, 30, 16,
          holes=[(HDOOR[0], HDOOR[1], 0, HDOOR[2]), (PDOOR[0], PDOOR[1], 0, PDOOR[2])], pat=wl)
    _grid(P, d, c, L, WALLC, "z", 0, KX0, KX1, 0, CEIL, 30, 16, pat=wl)
    _corners(P, d, c, KX0, KX1, CEIL, 0, KZ1)
    _hole_frame(P, d, c, L, KX0, *HDOOR)
    _hole_frame(P, d, c, L, KX0, *PDOOR)
    # window over the sink: night, snow
    x0, x1, y0, y1 = WINB
    _q(P, d, c, None, [(x0, y0, KZ1 + .02), (x1, y0, KZ1 + .02), (x1, y1, KZ1 + .02), (x0, y1, KZ1 + .02)], (30, 42, 80), w=0)
    if P.pos[2] < KZ1:
        _q(P, d, c, None, [(x0, y0, KZ1 + .015), (x1, y0, KZ1 + .015), (x1, y0 + .22, KZ1 + .015), (x0, y0 + .3, KZ1 + .015)], (140, 156, 196), w=0)
        for i in range(10):
            u = (t * (.08 + .05 * _h(i, 1)) + _h(i, 2)) % 1.0
            q = (x0 + _h(i, 3) * (x1 - x0), y1 - u * (y1 - y0), KZ1 + .012)
            if P.depth(*q) > .2:
                circ(d, c, *P.p(*q), max(1.0, P.F * .008 / P.depth(*q)), fill=(230, 236, 252), w=0)
    for a_, b_, g, k in ((x0 - .06, x1 + .06, y0 - .06, y0), (x0 - .06, x1 + .06, y1, y1 + .06), (x0 - .06, x0, y0, y1), (x1, x1 + .06, y0, y1),
                         ((x0 + x1) / 2 - .015, (x0 + x1) / 2 + .015, y0, y1)):
        _q(P, d, c, L, [(a_, g, KZ1 - .01), (b_, g, KZ1 - .01), (b_, k, KZ1 - .01), (a_, k, KZ1 - .01)], (236, 232, 222), w=1.3)
    # the clock on the right wall
    q = (KX1 - .01, 1.95, 2.4)
    if P.depth(*q) > .3 and P.pos[0] < KX1 - .1:
        ring = [(KX1 - .012, 1.95 + math.sin(a) * .16, 2.4 + math.cos(a) * .16) for a in [i * math.pi / 12 for i in range(24)]]
        P.quad(d, c, ring, L.tone((240, 236, 226), *q), w=1.6)
        for ang, ln in ((math.radians(-60), .1), (math.radians(-2), .13)):  # almost twelve
            P.seg(d, c, (KX1 - .015, 1.95, 2.4), (KX1 - .015, 1.95 + math.cos(ang) * ln, 2.4 - math.sin(ang) * ln), w=2, fill=OUT)
    # kids' drawings on the right wall by the fridge
    for i, (zz, yy, col) in enumerate(((3.3, 1.4, (250, 246, 230)), (3.7, 1.55, (246, 244, 236)))):
        pts = [(KX1 - .012, yy, zz), (KX1 - .012, yy, zz + .28), (KX1 - .012, yy + .36, zz + .28), (KX1 - .012, yy + .36, zz)]
        _q(P, d, c, L, pts, col, w=1.2)
        P.seg(d, c, (KX1 - .014, yy + .08, zz + .06), (KX1 - .014, yy + .24, zz + .2), w=2, fill=L.tone((60, 140, 80), KX1, yy, zz))
        P.seg(d, c, (KX1 - .014, yy + .12, zz + .2), (KX1 - .014, yy + .3, zz + .08), w=2, fill=L.tone((200, 60, 60), KX1, yy, zz))
    # a wall calendar on the right wall and the Parkers' family photo on the front wall, near the camera's corner
    pts = [(KX1 - .012, 1.25, .55), (KX1 - .012, 1.25, 1.0), (KX1 - .012, 1.85, 1.0), (KX1 - .012, 1.85, .55)]
    _q(P, d, c, L, pts, (246, 244, 238), w=1.3)
    _q(P, d, c, L, [(KX1 - .014, 1.68, .57), (KX1 - .014, 1.68, .98), (KX1 - .014, 1.83, .98), (KX1 - .014, 1.83, .57)], (190, 50, 50), w=0)
    for i in range(1, 5):
        P.seg(d, c, (KX1 - .015, 1.27, .55 + i * .09), (KX1 - .015, 1.66, .55 + i * .09), w=1, fill=L.tone((180, 180, 186), KX1, 1.4, .8))
    for i in range(1, 4):
        P.seg(d, c, (KX1 - .015, 1.27 + i * .1, .56), (KX1 - .015, 1.27 + i * .1, .99), w=1, fill=L.tone((180, 180, 186), KX1, 1.4, .8))
    _q(P, d, c, L, [(1.3, 1.35, .012), (2.0, 1.35, .012), (2.0, 1.85, .012), (1.3, 1.85, .012)], (70, 50, 36), w=1.4)
    _q(P, d, c, L, [(1.36, 1.41, .016), (1.94, 1.41, .016), (1.94, 1.79, .016), (1.36, 1.79, .016)], (150, 186, 210), w=1)
    for j, (xx, hh, col) in enumerate(((1.5, .26, (60, 70, 120)), (1.62, .24, (170, 60, 70)), (1.73, .16, (230, 200, 80)), (1.82, .14, (90, 150, 90)))):
        q = (xx, 1.45 + hh, .018)
        if P.depth(*q) > .2:
            k_ = P.F / P.depth(*q)
            sx, sy = P.p(*q)
            circ(d, c, sx, sy, .03 * k_, fill=L.tone((236, 224, 210), *q), w=1)
            P.quad(d, c, [(xx - .035, 1.43, .018), (xx + .035, 1.43, .018), (xx + .035, 1.43 + hh - .03, .018), (xx - .035, 1.43 + hh - .03, .018)], L.tone(col, *q), w=1)
    # garland over the hall doorway
    z0, z1, h = HDOOR
    if P.pos[0] > KX0:
        prev = None
        for i in range(21):
            u = i / 20
            q = (KX0 + .05, h + .12 - .14 * math.sin(u * math.pi), z0 - .05 + u * (z1 - z0 + .1))
            if prev and P.depth(*q) > .2 and P.depth(*prev) > .2:
                P.seg(d, c, prev, q, w=max(3, P.F * .05 / P.depth(*q)), fill=L.tone((44, 92, 60), *q))
            prev = q
        for i in range(2, 20, 3):
            u = i / 20
            _glowpt(P, d, c, (KX0 + .08, h + .08 - .14 * math.sin(u * math.pi), z0 - .05 + u * (z1 - z0 + .1)), FAIRY[i % 4], kw.get("tree", 1.0) * (1 - kw.get("night", 0)), r=.014)


def _counters(P, d, c, L, kw, t):
    lamp = kw.get("lamp", 1.0) * (1 - kw.get("night", 0.0))
    zf = KZ1 - .62
    # base cabinets
    _box(P, d, c, L, KX0, 0, zf + .04, .5, .86, KZ1, CAB, w=1.6)
    for i in range(6):
        xx = KX0 + .05 + i * .52
        _q(P, d, c, L, [(xx, .1, zf + .035), (xx + .46, .1, zf + .035), (xx + .46, .8, zf + .035), (xx, .8, zf + .035)], shade(CAB, 1.06), w=1.2)
        if P.depth(xx + .4, .7, zf) > .2:
            P.seg(d, c, (xx + .38, .62, zf + .03), (xx + .38, .74, zf + .03), w=2.2, fill=(200, 200, 206))
    _box(P, d, c, L, KX0, .86, zf, .52, .92, KZ1, TOP, w=1.6)
    # sink
    _q(P, d, c, L, [(-1.25, .922, zf + .1), (-.45, .922, zf + .1), (-.45, .922, zf + .5), (-1.25, .922, zf + .5)], (150, 156, 164), w=1.4)
    P.seg(d, c, (-.85, .92, KZ1 - .08), (-.85, 1.22, KZ1 - .08), w=max(2, P.F * .025 / max(.3, P.depth(-.85, 1.1, KZ1))), fill=(170, 176, 186))
    P.seg(d, c, (-.85, 1.22, KZ1 - .08), (-.85, 1.18, KZ1 - .3), w=max(2, P.F * .025 / max(.3, P.depth(-.85, 1.1, KZ1))), fill=(170, 176, 186))
    # upper cabinets
    for x0, x1 in ((KX0, -1.65), (-.05, .5)):
        _box(P, d, c, L, x0, 1.5, KZ1 - .34, x1, 2.25, KZ1, CAB, w=1.6)
        # under-cabinet light
        if lamp > .05:
            g = [(x0 + .05, .925, zf + .05), (x1 - .05, .925, zf + .05), (x1 - .05, .925, KZ1 - .05), (x0 + .05, .925, KZ1 - .05)]
            if all(P.depth(*q) > .1 for q in g):
                glow(d, c, [P.p(*q) for q in g], col=(255, 230, 180), alpha=.18 * lamp, blur=6)
    # oven with its clock
    _q(P, d, c, L, [(-.05, .1, zf + .03), (.5, .1, zf + .03), (.5, .8, zf + .03), (-.05, .8, zf + .03)], (50, 52, 58), w=1.4)
    q = (.22, .72, zf + .02)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        k = P.F / P.depth(*q) / 200
        rect(d, c, sx - 16 * k, sy - 6 * k, sx + 16 * k, sy + 6 * k, fill=(10, 14, 12), w=0)
        props.fit_text(d, c, kw.get("clock", "11:58"), sx - 15 * k, sy - 6 * k, sx + 15 * k, sy + 6 * k, color=(80, 230, 120), max_px=max(4, 12 * k))
    # a little Christmas tree on the counter
    tx, tz = -2.25, KZ1 - .3
    on = kw.get("tree", 1.0) * (1 - kw.get("night", 0.0))
    for i in range(3):
        yb = .92 + .06 + i * .14
        rb = .18 - i * .045
        base = [P.p(tx + math.cos(a) * rb, yb, tz + math.sin(a) * rb) for a in [j * math.pi / 8 for j in range(16)]]
        tip = P.p(tx, yb + .24, tz)
        if P.depth(tx, yb, tz) > .2:
            from .chars_xmas import _hull
            poly(d, c, _hull(base + [tip]), L.tone((40, 96, 60), tx, yb, tz), w=1.4)
            for j in range(4):
                a = math.atan2(P.pos[2] - tz, P.pos[0] - tx) + (j - 1.5) * .5
                _glowpt(P, d, c, (tx + math.cos(a) * rb * .8, yb + .05, tz + math.sin(a) * rb * .8), FAIRY[(i + j) % 4], on * (.6 + .4 * math.sin(t * 2 + i + j)), r=.01)
    _box(P, d, c, L, tx - .05, .92, tz - .05, tx + .05, .98, tz + .05, (150, 40, 40), w=1)


def _fridge(P, d, c, L, kw):
    x0, x1, z0, z1, h = FRIDGE
    _box(P, d, c, L, x0, 0, z0, x1, h, z1, (226, 228, 230), w=1.8)
    P.seg(d, c, (x0 + .02, 1.15, z0 - .004), (x1 - .02, 1.15, z0 - .004), w=1.6, fill=(170, 172, 176))
    for y0_, y1_ in ((.5, .9), (1.3, 1.6)):
        P.seg(d, c, (x0 + .08, y0_, z0 - .02), (x0 + .08, y1_, z0 - .02), w=max(2, P.F * .022 / max(.3, P.depth(x0, 1, z0))), fill=(190, 192, 196))
    # the note (yellow) and two drawings on the door
    for pts, col in (([(x0 + .3, 1.32, z0 - .006), (x0 + .62, 1.32, z0 - .006), (x0 + .62, 1.58, z0 - .006), (x0 + .3, 1.58, z0 - .006)], (246, 236, 180)),
                     ([(x0 + .2, .6, z0 - .006), (x0 + .5, .6, z0 - .006), (x0 + .5, .95, z0 - .006), (x0 + .2, .95, z0 - .006)], (250, 250, 246)),
                     ([(x0 + .5, .75, z0 - .007), (x0 + .76, .75, z0 - .007), (x0 + .76, 1.05, z0 - .007), (x0 + .5, 1.05, z0 - .007)], (236, 244, 250))):
        _q(P, d, c, L, pts, col, w=1.1)
    for i in range(4):  # scribbled lines on the note
        y = 1.52 - i * .05
        P.seg(d, c, (x0 + .33, y, z0 - .008), (x0 + .58 - .06 * (i % 2), y, z0 - .008), w=1.3, fill=L.tone((60, 60, 80), x0, y, z0))
    # a crayon drawing: a family of stick people, and a tall green one at the end
    for j, (xx, hh, col) in enumerate(((.26, .12, (60, 60, 200)), (.33, .1, (200, 60, 60)), (.4, .07, (60, 160, 60)), (.46, .2, (40, 120, 60)))):
        P.seg(d, c, (x0 + xx, .65, z0 - .008), (x0 + xx, .65 + hh, z0 - .008), w=1.6, fill=L.tone(col, x0, .7, z0))
        q = (x0 + xx, .67 + hh, z0 - .008)
        if P.depth(*q) > .2:
            circ(d, c, *P.p(*q), max(1.0, P.F * .015 / P.depth(*q)), fill=None, outline=L.tone(col, *q), w=1.2)


def _island(P, d, c, L, kw, t):
    x0, x1, z0, z1, y = ISL
    _box(P, d, c, L, x0 + .05, 0, z0 + .05, x1 - .05, y - .05, z1 - .05, CAB, w=1.6)
    for i in range(3):
        xx = x0 + .1 + i * .5
        _q(P, d, c, L, [(xx, .1, z0 + .045), (xx + .4, .1, z0 + .045), (xx + .4, .8, z0 + .045), (xx, .8, z0 + .045)], shade(CAB, 1.06), w=1.2)
    _box(P, d, c, L, x0, y - .05, z0, x1, y, z1, BLOCK, w=1.6)
    for i in range(1, 8):
        P.seg(d, c, (x0 + i * (x1 - x0) / 8, y + .001, z0), (x0 + i * (x1 - x0) / 8, y + .001, z1), w=1, fill=L.tone(shade(BLOCK, .85), x0, y, z0))
    fl = kw.get("flour", 0.0)
    if fl > 0:  # spilled flour, and the angel shape pressed into it
        cxp, czp = .1, 2.45
        ring = [(cxp + math.cos(a) * (.34 + .05 * _h(i, 2)) * fl, y + .003, czp + math.sin(a) * (.3 + .05 * _h(i, 5)) * fl) for i, a in
                enumerate([j * math.pi / 14 for j in range(28)])]
        P.quad(d, c, ring, L.tone((244, 242, 236), cxp, y, czp), w=0)
        for i in range(60):
            a = _h(i, 7) * math.pi * 2
            rr = (.32 + .08 * _h(i, 8)) * fl
            q = (cxp + math.cos(a) * rr * 1.1, y + .003, czp + math.sin(a) * rr)
            if P.depth(*q) > .1:
                circ(d, c, *P.p(*q), max(.8, P.F * .006 / P.depth(*q)), fill=L.tone((240, 238, 230), *q), w=0)
        an = kw.get("angel", 0.0)
        if an > 0:
            ang = [(cxp - .2, czp - .1), (cxp - .08, czp - .05), (cxp - .06, czp - .2), (cxp + .06, czp - .2), (cxp + .08, czp - .05), (cxp + .2, czp - .1),
                   (cxp + .1, czp + .04), (cxp + .14, czp + .2), (cxp, czp + .12), (cxp - .14, czp + .2), (cxp - .1, czp + .04)]
            P.quad(d, c, [(a_, y + .004, b_) for a_, b_ in ang], L.tone((214, 210, 200), cxp, y, czp, k=an), w=0)
    # a fruit bowl
    q = (.65, y, 2.7)
    if P.depth(*q) > .2:
        ring = [(.65 + math.cos(a) * .12, y + .06, 2.7 + math.sin(a) * .12) for a in [j * math.pi / 10 for j in range(20)]]
        P.quad(d, c, ring, L.tone((180, 120, 80), *q), w=1.2)
        for j in range(3):
            qq = (.6 + .05 * j, y + .1, 2.7 - .02 * j)
            if P.depth(*qq) > .2:
                circ(d, c, *P.p(*qq), P.F * .035 / P.depth(*qq), fill=L.tone(((220, 120, 40), (200, 40, 40), (220, 180, 60))[j], *qq), w=1.2)


def _pendants(P, d, c, L, kw):
    on = kw.get("lamp", 1.0) * (1 - kw.get("night", 0.0))
    for x in (-.2, .55):
        top, bot = (x, CEIL, 2.45), (x, 1.95, 2.45)
        P.seg(d, c, top, bot, w=1.6, fill=(30, 30, 34))
        dep = P.depth(*bot)
        if dep > .25:
            sx, sy = P.p(*bot)
            k = P.F / dep
            poly(d, c, [(sx - .05 * k, sy), (sx + .05 * k, sy), (sx + .15 * k, sy + .14 * k), (sx - .15 * k, sy + .14 * k)], mix((60, 70, 74), (255, 226, 170), on * .7), w=1.6)
            if on > .1:
                glow(d, c, circle=(sx, sy + .14 * k, .45 * k), col=(255, 210, 140), alpha=.2 * on, blur=.2 * k)


BOWLS = ((0.0, (190, 50, 60), (120, 80, 50)), (.32, (60, 110, 170), (150, 176, 210)))


def _bowls(P, d, c, L, kw, only=None):
    bx, bz = BOWL
    for i, (dx, col, fill) in enumerate(BOWLS):
        if only is not None and i != only:
            continue
        x = bx + dx
        rim = [(x + math.cos(a) * .11, .06, bz + math.sin(a) * .11) for a in [j * math.pi / 12 for j in range(24)]]
        base = [(x + math.cos(a) * .085, 0, bz + math.sin(a) * .085) for a in [j * math.pi / 12 for j in range(24)]]
        if all(P.depth(*q) > .05 for q in rim + base):
            from .chars_xmas import _hull
            poly(d, c, _hull([P.p(*q) for q in rim + base]), L.tone(col, x, .03, bz), w=1.6)
            P.quad(d, c, rim, L.tone(shade(col, 1.15), x, .06, bz), w=1.2)
            inner = [(x + math.cos(a) * .085, .045, bz + math.sin(a) * .085) for a in [j * math.pi / 12 for j in range(24)]]
            P.quad(d, c, inner, L.tone(fill, x, .05, bz), w=0)
    # the place mat under them
    pts = [(bx - .2, .002, bz - .18), (bx + .52, .002, bz - .18), (bx + .52, .002, bz + .18), (bx - .2, .002, bz + .18)]
    return pts


def _wallcam(P, d, c, L, kw, t):
    x, y, z = CAMP
    _box(P, d, c, L, x - .04, y + .06, z - .04, x + .1, y + .12, z + .04, (230, 230, 232), w=1.2)
    q = (x - .02, y, z + .04)
    dep = P.depth(*q)
    if dep > .1:
        sx, sy = P.p(*q)
        k = P.F / dep
        ell(d, c, sx, sy, .085 * k, .075 * k, fill=L.tone((236, 236, 238), *q), w=1.6)
        circ(d, c, sx - .01 * k, sy + .008 * k, .042 * k, fill=(20, 22, 30), w=1.2)
        circ(d, c, sx - .01 * k, sy + .008 * k, .026 * k, fill=(40, 46, 70), w=0)
        circ(d, c, sx - .022 * k, sy - .004 * k, .009 * k, fill=(170, 190, 240), w=0)
        led = kw.get("led", 1.0)
        if led > 0:
            lq = (sx + .04 * k, sy - .035 * k)
            glow(d, c, circle=(lq[0], lq[1], .03 * k), col=(80, 140, 255), alpha=.6 * led, blur=.01 * k)
            circ(d, c, lq[0], lq[1], .008 * k, fill=(150, 200, 255), w=0)


def _room_of(x, z):
    if x < KX0 - .05:
        return "pan" if z > PZ0 - .05 else "hall"
    return "kit"


def pkit(d, c, t=0.0, _cast=(), **kw):
    P = kcam(kw)
    L = light(kw)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(12, 12, 16), w=0)
    here = _room_of(P.pos[0], P.pos[2])
    cast = {"kit": [], "hall": [], "pan": []}
    for x, y, z, fn in _cast:
        cast[_room_of(x, z)].append((x, y, z, fn))

    def run(items):
        for _, fn in sorted(items, key=lambda v: -v[0]):
            fn()

    def actors_of(room):
        out = []
        for x, y, z, fn in cast[room]:
            def go(x=x, y=y, z=z, fn=fn):
                if y < .05:
                    _shadow(P, d, c, x, z)
                fn()
            out.append((P.depth(x, y + (.9 if y < .01 else .04), z), go))
        return out

    def draw_hall():
        _hall(P, d, c, L, kw, t)
        run(actors_of("hall"))

    def draw_pan():
        _pantry(P, d, c, L, kw, t)
        run(actors_of("pan"))

    def draw_kit(other_first=True):
        _kshell(P, d, c, L, kw, t)
        _counters(P, d, c, L, kw, t)
        items = [(P.depth(0.1, .5, 2.45), lambda: _island(P, d, c, L, kw, t)),
                 (P.depth(2.17, .9, 4.3), lambda: _fridge(P, d, c, L, kw)),
                 (P.depth(.2, 2.2, 2.45), lambda: _pendants(P, d, c, L, kw)),
                 (P.depth(BOWL[0], .03, BOWL[1]), lambda: _bowls(P, d, c, L, kw, 0)),
                 (P.depth(BOWL[0] + .32, .03, BOWL[1]), lambda: _bowls(P, d, c, L, kw, 1)),
                 (P.depth(*CAMP), lambda: _wallcam(P, d, c, L, kw, t)),
                 (P.depth(KX0 + .4, 1.0, 3.6), lambda: _pdoor(P, d, c, L, kw)),
                 (P.depth(1.15, 1.0, KZ1), lambda: _bdoor(P, d, c, L, kw, t))]
        run(items + actors_of("kit"))

    if here == "kit":
        draw_hall()
        if kw.get("pantry", 0.0) > .005:
            draw_pan()
        draw_kit()
    elif here == "hall":
        draw_kit()
        _wall_mask(P, d, c, L, kw, "hall")
        run(actors_of("hall"))
    else:
        draw_kit()
        _wall_mask(P, d, c, L, kw, "pan")
        run(actors_of("pan"))


def _wall_mask(P, d, c, L, kw, room):
    """The camera is in the hall / pantry: the kitchen (already drawn) is seen only through the opening; draw this room round it."""
    if room == "hall":
        _hall(P, d, c, L, kw, 0.0)
    else:
        _pantry(P, d, c, L, kw, 0.0)
        # the kitchen-side wall of the pantry with the door hole, seen from inside
        Ld = Lamps((.12, .12, .17), [(KX0 + .6, 1.4, 2.9, .5 * kw.get("lamp", 1.0) * (1 - kw.get("night", 0.0)), (1.1, .9, .7), .7)])
        _grid(P, d, c, Ld, (150, 136, 116), "x", KX0 - .01, PZ0, PZ1, 0, CEIL, 4, 8, holes=[(PDOOR[0], PDOOR[1], 0, PDOOR[2])])
        _pdoor(P, d, c, Ld, dict(kw, sign=0))


def _bdoor(P, d, c, L, kw, t):
    x0, x1, h = BDOOR
    op = kw.get("bdoor", 0.0)
    z = KZ1
    # outside: the snowy back yard
    _q(P, d, c, None, [(x0, 0, z + .04), (x1, 0, z + .04), (x1, h, z + .04), (x0, h, z + .04)], (32, 44, 82), w=0)
    if op > 0:
        _q(P, d, c, None, [(x0, 0, z + .03), (x1, 0, z + .03), (x1, .5, z + .03), (x0, .62, z + .03)], (176, 188, 220), w=0)
        for i in range(14):
            u = (t * (.1 + .05 * _h(i, 1)) + _h(i, 2)) % 1.0
            q = (x0 + _h(i, 3) * (x1 - x0), h - u * h, z + .025)
            if P.depth(*q) > .2:
                circ(d, c, *P.p(*q), max(1.0, P.F * .009 / P.depth(*q)), fill=(232, 238, 252), w=0)
    for a_, b_, g, k in ((x0 - .08, x0, 0, h + .08), (x1, x1 + .08, 0, h + .08), (x0, x1, h, h + .08)):
        _box(P, d, c, L, a_, g, z - .03, b_, k, z + .02, (230, 224, 210), w=1.3)
    a = math.radians(95 * op)   # hinge at x1, swings into the kitchen

    def D(xx, y):
        u = x1 - xx
        return (x1 - math.cos(a) * u, y, z - .02 - math.sin(a) * u)
    _q(P, d, c, L, [D(x0, 0), D(x1, 0), D(x1, h), D(x0, h)], (224, 218, 204), w=1.8)
    _q(P, d, c, None, [D(x0 + .12, 1.15), D(x1 - .12, 1.15), D(x1 - .12, 1.9), D(x0 + .12, 1.9)], (40, 54, 96) if op < .5 else (50, 62, 100), w=1.4)
    P.seg(d, c, D((x0 + x1) / 2, 1.15), D((x0 + x1) / 2, 1.9), w=1.4, fill=(220, 216, 204))
    q = D(x0 + .08, 1.0)
    if P.depth(*q) > .15:
        circ(d, c, *P.p(q[0], q[1], q[2] - .03), P.F * .028 / P.depth(*q), fill=L.tone((190, 170, 110), *q), w=1.4)
    # chain lock
    if op < .05:
        q1, q2 = D(x0 + .06, 1.4), (x0 - .06, 1.36, z - .03)
        P.seg(d, c, (q1[0], q1[1], q1[2] - .03), q2, w=2, fill=(170, 170, 176))


# ------------------------------------------------------------------ the phone, first person
PH = (128, 170, 592, 1060)
PSCR = (146, 196, 574, 1034)
SCR = (160, 300, 560, 760)      # where the feed / photo sits


def _bg(d, c, kw, t):
    """The room behind the phone, out of focus."""
    bg = kw.get("bg")
    if not bg:
        rect(d, c, -400, -400, W + 400, H + 400, fill=(28, 26, 30), w=0)
        return
    small = Image.new("RGB", (W // 2, H // 2), (0, 0, 0))
    sd = ImageDraw.Draw(small)
    pkit(sd, Cam(ss=.5), t, **bg)
    small = small.filter(ImageFilter.GaussianBlur(9)).resize((int(W * c.ss), int(H * c.ss)), Image.BILINEAR)
    from PIL import ImageEnhance
    small = ImageEnhance.Brightness(small).enhance(kw.get("bg_dim", .7))
    d._image.paste(small, (0, 0))


def pphone(d, c, t=0.0, mode="app", scrub=0.0, time="11:00:00 PM", live=0.0, label="Kitchen", batt=0.0, shake=0.0, ring=0.0, **kw):
    _bg(d, c, kw, t)
    x0, y0, x1, y1 = PH
    glow(d, c, circle=(360, 600, 420), col=(160, 190, 240), alpha=.12, blur=80)
    rrect(d, c, x0, y0, x1, y1, 56, fill=(26, 26, 30), w=4)
    sx0, sy0, sx1, sy1 = PSCR
    rrect(d, c, sx0, sy0, sx1, sy1, 44, fill=(14, 16, 18), w=0)
    rrect(d, c, 310, 208, 410, 232, 12, fill=(4, 4, 6), w=0)
    clk = kw.get("clock", "11:58")
    props.fit_text(d, c, clk, sx0 + 40, 210, sx0 + 120, 236, color=(230, 230, 230), max_px=22)
    for i in range(3):
        rect(d, c, sx1 - 92 + i * 10, 228 - i * 5, sx1 - 86 + i * 10, 232, fill=(230, 230, 230), w=0)
    bc = (240, 70, 60) if batt > 0 or kw.get("low") else (230, 230, 230)
    rrect(d, c, sx1 - 54, 214, sx1 - 24, 230, 3, fill=None, outline=bc, w=2)
    rect(d, c, sx1 - 52, 216, sx1 - 52 + (2 if batt > 0 or kw.get("low") else 12), 228, fill=bc, w=0)
    if mode == "call":
        _call(d, c, t, kw)
    elif mode == "app":
        props.fit_text(d, c, "HomeCam", SCR[0], 246, SCR[0] + 200, 280, color=(110, 170, 255), max_px=30, align="left")
        props.fit_text(d, c, label, SCR[0] + 200, 250, SCR[2], 278, color=(160, 160, 166), max_px=20, bold=False, align="right")
        rect(d, c, SCR[0], SCR[1], SCR[2], SCR[3], fill=(4, 4, 4), w=0)
        props.fit_text(d, c, time, SCR[0], SCR[3] + 8, SCR[2], SCR[3] + 58, color=(236, 236, 240), max_px=40)
        ty = SCR[3] + 84
        rrect(d, c, SCR[0], ty - 5, SCR[2], ty + 5, 5, fill=(60, 64, 72), w=0)
        rrect(d, c, SCR[0], ty - 5, SCR[0] + (SCR[2] - SCR[0]) * scrub, ty + 5, 5, fill=(110, 170, 255), w=0)
        circ(d, c, SCR[0] + (SCR[2] - SCR[0]) * scrub, ty, 14, fill=(240, 240, 244), w=2)
        for i, lab in enumerate(("10 PM", "12 AM", "2 AM", "4 AM")):
            props.fit_text(d, c, lab, SCR[0] - 20 + i * 133, ty + 18, SCR[0] + 60 + i * 133, ty + 42, color=(140, 140, 150), max_px=18, bold=False)
        if live > 0:
            rrect(d, c, SCR[2] - 90, SCR[1] + 14, SCR[2] - 14, SCR[1] + 46, 8, fill=(220, 40, 40), w=0)
            props.fit_text(d, c, "LIVE", SCR[2] - 88, SCR[1] + 16, SCR[2] - 16, SCR[1] + 44, color=(255, 255, 255), max_px=22)
        mk = kw.get("motion", 0.0)
        if mk > 0:
            for j in range(3):
                rect(d, c, SCR[0] + 40 + j * 40, ty - 22, SCR[0] + 64 + j * 40, ty - 10, fill=(255, 190, 60), w=0)
    elif mode == "msg":
        props.fit_text(d, c, "Unknown", sx0 + 60, 250, sx1 - 60, 286, color=(236, 236, 240), max_px=30)
        props.fit_text(d, c, kw.get("msgtime", "12:41 AM"), sx0 + 60, 288, sx1 - 60, 310, color=(150, 150, 156), max_px=18, bold=False)
        rrect(d, c, SCR[0] - 8, 334, SCR[2] + 8, 860, 24, fill=(52, 54, 60), w=0)
        rrect(d, c, SCR[0] + 10, 360, SCR[0] + 250, 420, 18, fill=(52, 54, 60), w=0)
    elif mode == "torch":  # the flashlight screen: a big lit button
        props.fit_text(d, c, "Flashlight", sx0 + 40, 300, sx1 - 40, 350, color=(220, 220, 226), max_px=34)
        circ(d, c, 360, 640, 120, fill=(250, 250, 244), w=0)
        glow(d, c, circle=(360, 640, 170), col=(255, 255, 240), alpha=.25, blur=30)
        rrect(d, c, 338, 580, 382, 690, 10, fill=(40, 40, 46), w=0)
        poly(d, c, [(326, 560), (394, 560), (382, 590), (338, 590)], (40, 40, 46), w=0)
    if batt > 0:
        by = 196 - 120 * (1 - min(1.0, batt))
        rrect(d, c, sx0 + 14, by + 10, sx1 - 14, by + 104, 24, fill=(232, 232, 236), w=0)
        props.fit_text(d, c, "1% battery remaining", sx0 + 34, by + 26, sx1 - 30, by + 88, color=(200, 30, 30), max_px=30)


def _call(d, c, t, kw):
    """A video call: Lily on a sunny beach, the tiny picture of Nico's own face in the corner."""
    x0, y0, x1, y1 = PSCR[0], 196, PSCR[2], 1034
    from .draw import Cam as _C
    img = d._image
    layer = Image.new("RGB", img.size, (0, 0, 0))
    ld = ImageDraw.Draw(layer)
    rect(ld, c, x0, y0, x1, y1, fill=(140, 200, 245), w=0)
    rect(ld, c, x0, 560, x1, 660, fill=(40, 130, 190), w=0)
    for i in range(6):
        line(ld, c, [(x0 + 30 + i * 70, 600 + 10 * (i % 2)), (x0 + 70 + i * 70, 600 + 10 * (i % 2))], w=3, fill=(220, 240, 255))
    rect(ld, c, x0, 660, x1, y1, fill=(238, 214, 160), w=0)
    circ(ld, c, x1 - 70, 290, 46, fill=(255, 236, 140), w=0)
    # a palm leaning in from the right
    line(ld, c, [(x1 + 20, 700), (x1 - 40, 420), (x1 - 70, 360)], w=22, fill=(120, 90, 60))
    for a in (-2.6, -2.0, -1.3, -.6, .1):
        line(ld, c, [(x1 - 70, 360), (x1 - 70 + math.cos(a) * 120, 360 + math.sin(a) * 60 + 50)], w=16, fill=(50, 140, 70))
    from .chars_elf import lily
    lily(ld, c, 330, 720, t, s=1.25)
    m = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(m)
    a, b = c.p(x0, y0), c.p(x1, y1)
    md.rounded_rectangle([a[0], a[1], b[0], b[1]], radius=c.s(44), fill=255)
    img.paste(layer, (0, 0), m)
    # call UI
    d2 = ImageDraw.Draw(img)
    rrect(d2, c, x0 + 20, 240, x0 + 250, 290, 20, fill=(0, 0, 0), w=0)
    props.fit_text(d2, c, "Parkers  0:42", x0 + 30, 244, x0 + 240, 286, color=(255, 255, 255), max_px=26)
    rrect(d2, c, x1 - 130, 300, x1 - 24, 440, 16, fill=(70, 60, 56), w=3)
    _selfie(d2, c, x1 - 77, 386)
    for i, col in enumerate(((220, 50, 50), (80, 80, 86))):
        circ(d2, c, 300 + i * 120, 980, 30, fill=col, w=0)


def _selfie(d, c, x, y):
    """Nico's own face in the corner of the call."""
    from . import characters as ch
    s = .42
    ch._head(d, c, x, y, 58 * s, s, 1, 0, 0.0, "normal", "smile", ch.NICO, 0.0)


def phone_front(d, c, t=0.0, shake=0.0, **kw):
    from .sets_camp import phone_pov_front
    phone_pov_front(d, c, t, shake=shake)


# ------------------------------------------------------------------ Nico's bedroom with the wardrobe
WARD = (-2.12, -1.2, .04, .66, 2.0)    # x0, x1, z0, z1, top


def ebed(d, c, t=0.0, _cast=(), **kw):
    from . import sets_paper as sp
    P = sp._cam(kw)
    L = sp.bed_light(kw)
    cast = list(_cast)
    x0, x1, z0, z1, h = WARD

    def ward():
        _box(P, d, c, L, x0, 0, z0, x1, h, z1, (98, 66, 46), w=1.8)
        for a_, b_ in ((x0 + .04, (x0 + x1) / 2 - .01), ((x0 + x1) / 2 + .01, x1 - .04)):
            _q(P, d, c, L, [(a_, .1, z1 + .004), (b_, .1, z1 + .004), (b_, h - .08, z1 + .004), (a_, h - .08, z1 + .004)], (112, 76, 52), w=1.3)
        for xx in ((x0 + x1) / 2 - .05, (x0 + x1) / 2 + .05):
            q = (xx, 1.05, z1 + .02)
            if P.depth(*q) > .2:
                circ(d, c, *P.p(*q), P.F * .018 / P.depth(*q), fill=(200, 170, 90), w=1)
    ward._noshadow = True
    cast.append(((x0 + x1) / 2, 0.0, -3.0, ward))
    dd = kw.get("desk_doll")
    if dd:
        from .chars_elf import doll_fn

        def dfn():
            (sx, sy), k = P.place(dd.get("x", -1.05), dd.get("z", 4.2), Y=.77)
            doll_fn(d, c, sx, sy, t, s=k * dd.get("s", 1.0), pose="sit", cap=dd.get("cap", 1.0), look=dd.get("look", 1.0), arms="edge",
                    tilt=dd.get("tilt", 0.0))
        dfn._noshadow = True
        cast.append((dd.get("x", -1.05), .77, dd.get("z", 4.2), dfn))
    sp.pbed(d, c, t, _cast=cast, **dict(kw, cal=None))


SETS = {"pkit": (pkit, None), "pphone": (pphone, phone_front), "ebed": (ebed, None)}
WORLD = {"pkit": kcam}
LIGHTS = {"pkit": actor_light}


def _ebed_cam(kw):
    from . import sets_paper as sp
    return sp._cam(kw)


def _ebed_light(kw):
    from . import sets_paper as sp
    L = sp.bed_light(kw)
    return lambda x, y, z: L.mul(x, y, z)


WORLD["ebed"] = _ebed_cam
LIGHTS["ebed"] = _ebed_light
