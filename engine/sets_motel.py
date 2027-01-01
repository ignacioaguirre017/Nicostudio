"""'Is He Asleep?' (ep036): room 6 of the Pinecrest Motel on a snowed-in highway, the empty room 7 next door, the bathroom.

Set `motel` (one 3D world, metres, y up). Room 6: x -2.2 .. 2.2, z 0 .. 6.4 (z = 0 is the front wall with the entry door and
  the window onto the parking lot), floor 0, ceiling CEIL 2.5.
  - two beds with their headboards on the right wall (x = 2.2): Dad's BED_A (z .9 .. 2.4) and Nico's BED_B (z 3.5 .. 5.0),
    mattress top MT .55, pillows at x ~1.85; the nightstand between them with the lamp (`lamp` 0..1).
  - the connecting door to room 7 in the left wall (CD: z 3.75 .. 4.6, hinge at z 4.6, it swings into room 6): `cdoor` 0..1
    (open), `bolt` 0..1 (the deadbolt thumb turn on room 6's side), a bright gap under it, `frost` 0..1 (frost creeping out from
    under it over the carpet), `note` = {"k"} (a folded note sliding out from under it).
  - the bathroom door in the back wall (BD: x -1.95 .. -1.15, hinge at x -1.95, swings into the bathroom): `bdoor` 0..1 (0.2 = ajar).
    The bathroom (x -2.2 .. -.3, z 6.4 .. 8.6) is dark; the camera can stand in it and watch the room through the crack.
  - `knocks` = {"cd": [times], "bd": [times], "hb": [times]}: shot-local seconds of knocks (the door / the headboard jolts).
  - the TV dresser on the left wall, suitcase, Nico's sneakers, the window (curtains) onto the snowy lot.
  Sleepers are drawn by the set: `dad` = {"snore": 1} (asleep in BED_A), `nico` = {"mode": "sleep" | "sit" | "pov" | "none",
  "eyes", "look", "tight" (eyes squeezed shut), "face", "turn"}. `bfrost` 0..1 = frost over Nico's blanket.
  Room 7 (x -6.6 .. -2.2) is the mirror of room 6: freezing, its window wide open, snow blown in over the carpet (`drift`),
  its own connecting door already open. The camera can stand in it (the phone under the door: low, at the carpet).
  Outside (z < 0): the motel's row of rooms (numbers on the doors), the walkway canopy, the snowy lot, Dad's car with the
  wreath and the presents, the PINECREST sign with its red VACANCY. World actors stand in any of these places.
  kw: ex ey ez / tx ty tz (or pitch, yaw) / F, lamp, storm (snowfall strength outside), phone = {"x","y","z","k"} (a phone's light).
  `phone_pov` = {"x", "y", "s"}: the phone in Nico's hands (first person, drawn last): the shot's inset goes on its screen.
Set `mnote`: the unfolded motel note in Nico's hands (`k` unfolding, `text`).
Set `mpov`: first person from the pillow looking up at the ceiling: `robe` / `frozen` = {"k" (leaning in 0..1), "smile",
  "talk"}, `grab` 0..1 (their hands close on the lens), `frost` 0..1 (ice creeping in round the edges).
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, lerp, ease, limb
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import characters as ch
from . import props

CEIL = 2.5
RX0, RX1, RZ1 = -2.2, 2.2, 6.4
WT = .14                                  # wall between rooms 6 and 7
R7X0 = -6.6
ED = (-1.75, -.85, 2.05)                  # entry door (front wall)
FWIN = (.2, 1.9, .85, 2.0)               # front window x0, x1, y0, y1
BED_A = (.2, 2.2, .9, 2.4)
BED_B = (.2, 2.2, 3.5, 5.0)
MT = .55
NS = (1.72, 2.2, 2.62, 3.28)              # nightstand
CD = (3.75, 4.6, 2.05)                    # connecting door z0, z1 (hinge), height
BOLT = (RX0 + .035, 1.18, 3.86)
BD = (-1.95, -1.15, 2.05)                 # bathroom door x0 (hinge), x1, height
BZ1 = 8.6
BX1 = -.3
DRESS = (RX0, -1.72, .9, 2.5)
WALL = (196, 178, 146)
WALL_D = (180, 160, 128)
CARPET = (58, 74, 84)
CARPET_B = (92, 52, 56)
CEILC = (214, 210, 200)
SPREAD = (120, 40, 46)
SPREAD_D = (92, 28, 36)
WOOD = (104, 70, 44)
SNOW = (216, 224, 242)
FROST = (214, 232, 250)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def _lt():
    try:
        from .scene import CUR
        return CUR.get("lt", 0.0)
    except Exception:
        return 0.0


def _jolt(times, lt, dur=.22):
    """0..1 jolt right after each knock time (shot-local seconds)."""
    k = 0.0
    for at in times or ():
        u = lt - at
        if 0 <= u < dur:
            k = max(k, math.sin(u / dur * math.pi) * (1 - u / dur))
    return k


def mcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 4.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 540))


# ------------------------------------------------------------------ light
def light6(kw):
    lamp = kw.get("lamp", 1.0)
    amb = (.2 + .12 * lamp, .21 + .1 * lamp, .32 + .04 * lamp)
    L = [(1.95, 1.0, 2.95, .95 * lamp, (1.2, .95, .66), 2.2),
         (1.0, 1.5, .1, .28, (.55, .62, .95), 1.6),                 # the window (snow light + the sign)
         (-2.0, .2, 4.17, .5 * kw.get("cdoor", 0.0) + .12 * kw.get("frost", 0.0), (.6, .8, 1.15), 1.3)]
    ph = kw.get("phone")
    if ph and ph.get("k", 0) > 0:
        L.append((ph["x"], ph["y"], ph["z"], .8 * ph["k"], (.75, .9, 1.25), .8))
    return Lamps(amb, L)


def light7(kw):
    return Lamps((.2, .25, .4), [(-5.2, 1.5, .2, .4, (.6, .7, 1.05), 2.6),
                                 (-2.35, .3, 4.17, .35 + .5 * kw.get("cdoor", 0.0), (1.1, .9, .65), .9)])


def lightb(kw):
    return Lamps((.07, .07, .1), [(-1.55, 1.0, 6.45, .35 * (.2 + kw.get("bdoor", .2)), (1.1, .9, .65), 1.0),
                                  (-.6, .4, 7.0, .12, (.5, .9, .6), .5)])


def lighto(kw):
    return Lamps((.3, .34, .48), [(-9.0, 4.0, -14.0, .6, (1.2, .4, .4), 6.0),
                                   (1.0, 1.4, .2, .5 * kw.get("lamp", 1.0), (1.2, .95, .66), 1.6),
                                   (-1.3, 2.5, -1.2, .5, (1.1, 1.0, .85), 2.0), (-10.1, 2.5, -1.2, .5, (1.1, 1.0, .85), 2.0),
                                   (7.5, 2.5, -1.2, .5, (1.1, 1.0, .85), 2.0)])


def actor_light(kw):
    L6, L7, Lb, Lo = light6(kw), light7(kw), lightb(kw), lighto(kw)

    def f(x, y, z):
        if z < 0:
            return Lo.mul(x, y, z)
        if x < RX0 - WT / 2:
            return L7.mul(x, y, z)
        u = max(0.0, min(1.0, (z - (RZ1 - .4)) / 1.2))   # no jump in colour when crossing the bathroom doorway
        if u <= 0:
            return L6.mul(x, y, z)
        a_, b_ = L6.mul(x, y, min(z, RZ1)), Lb.mul(x, y, z)
        return tuple(lerp(p_, q_, u) for p_, q_ in zip(a_, b_))
    return f


# ------------------------------------------------------------------ helpers
def _mask_paste(d, c, P, quad, layer):
    """Paste layer through the projected quad (a hole in a wall)."""
    sp = P._clip(quad)
    if len(sp) < 3:
        return
    m = Image.new("L", d._image.size, 0)
    ImageDraw.Draw(m).polygon([c.p(*q) for q in sp], fill=255)
    d._image.paste(layer, (0, 0), m)


def _sub(d):
    layer = Image.new("RGB", d._image.size, (0, 0, 0))
    return layer, ImageDraw.Draw(layer)


def _pt(P, d, c, q, r, col, w=0):
    if P.depth(*q) > .08:
        sx, sy = P.p(*q)
        circ(d, c, sx, sy, max(.8, P.F * r / P.depth(*q)), fill=col, w=w)


def _draw_cast(P, d, c, cast, items=None, to=None):
    """Depth-sorted world actors (optionally mixed with furniture items). to = another ImageDraw to draw them on."""
    its = list(items or [])
    for x, y, z, fn in cast:
        g = (lambda fn=fn: fn._draw(to)) if (to is not None and hasattr(fn, "_draw")) else fn
        zb = getattr(fn, "_actor", {}).get("zbias", 0.0) if hasattr(fn, "_actor") else 0.0
        its.append((P.depth(x, y + .9, z) - zb, g))
    for _, fn in sorted(its, key=lambda v: -v[0]):
        fn()


# ------------------------------------------------------------------ outside
def _sky(P, d, c, t):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(26, 28, 44), w=0)


def _snowfall(P, d, c, t, kw, n=170, zmax=-.2, box=None):
    k = kw.get("storm", 1.0)
    if k <= 0:
        return
    bx0, bx1, bz0, bz1 = box or (P.pos[0] - 9, P.pos[0] + 9, P.pos[2] - 14, min(zmax, P.pos[2] + 6))
    for i in range(int(n * k)):
        x0 = bx0 + _h(i, 1) * (bx1 - bx0)
        z = bz0 + _h(i, 2) * (bz1 - bz0)
        if z > zmax:
            continue
        y = 5.0 - ((_h(i, 3) * 5 + t * (1.1 + _h(i, 4))) % 5.0)
        x = x0 + math.sin(t * 1.7 + i) * .3 + (t * 1.6 + _h(i, 5) * 9) % 3.0 - 1.5  # wind-blown sideways
        if P.depth(x, y, z) > .3:
            sx, sy = P.p(x, y, z)
            r = min(4.0, max(1.0, P.F * .022 / P.depth(x, y, z)))
            ex, ey = P.p(x + .05, y + .03, z)
            line(d, c, [(sx, sy), (sx + (ex - sx) * min(1.0, 3 * r / max(1.0, abs(ex - sx) + abs(ey - sy))), sy + (ey - sy) * min(1.0, 3 * r / max(1.0, abs(ex - sx) + abs(ey - sy))))], w=r * 1.2, fill=(210, 218, 240))
            circ(d, c, sx, sy, r, fill=(238, 242, 252), w=0)


def _car(P, d, c, L, x0, z0):
    """Dad's car, parked nose-in facing the rooms (front at z0), snow on the roof, a wreath on the grille, presents inside."""
    col = (96, 110, 130)
    _box(P, d, c, L, x0 - .9, .3, z0 - 4.4, x0 + .9, .95, z0, col, w=1.4)            # body
    _box(P, d, c, L, x0 - .8, .95, z0 - 3.4, x0 + .8, 1.45, z0 - 1.2, shade(col, .9), w=1.4)   # cabin
    _box(P, d, c, L, x0 - .82, 1.45, z0 - 3.4, x0 + .82, 1.6, z0 - 1.2, SNOW, w=1.2)   # snow on the roof
    _box(P, d, c, L, x0 - .9, .95, z0 - 4.4, x0 + .9, 1.05, z0 - 3.4, SNOW, w=1.0)     # on the trunk
    _box(P, d, c, L, x0 - .9, .95, z0 - 1.2, x0 + .9, 1.05, z0, SNOW, w=1.0)           # on the hood
    for sx in (-1, 1):  # wheels half buried
        for zz in (z0 - .8, z0 - 3.6):
            _box(P, d, c, L, x0 + sx * .9 - .12, 0, zz - .35, x0 + sx * .9 + .12, .45, zz + .35, (30, 30, 34), w=1.2)
    # windshield + the presents on the back seat
    _q(P, d, c, None, [(x0 - .72, 1.0, z0 - 1.21), (x0 + .72, 1.0, z0 - 1.21), (x0 + .68, 1.42, z0 - 1.22), (x0 - .68, 1.42, z0 - 1.22)], (40, 48, 64), w=1.2)
    for i, pc in enumerate(((200, 50, 50), (60, 130, 80), (230, 190, 70))):
        xx = x0 - .5 + i * .45
        _box(P, d, c, L, xx - .16, .95, z0 - 2.6, xx + .16, 1.2, z0 - 2.3, pc, w=1.0)
    # headlights + the wreath on the grille
    for sx in (-1, 1):
        _q(P, d, c, None, [(x0 + sx * .75 - .15, .6, z0 + .01), (x0 + sx * .75 + .15, .6, z0 + .01), (x0 + sx * .75 + .15, .75, z0 + .01), (x0 + sx * .75 - .15, .75, z0 + .01)], (210, 210, 190), w=1.0)
    q = (x0, .65, z0 + .02)
    if P.depth(*q) > .3:
        sx_, sy_ = P.p(*q)
        r = P.F * .16 / P.depth(*q)
        circ(d, c, sx_, sy_, r, fill=(40, 90, 56), w=1.2)
        circ(d, c, sx_, sy_, r * .5, fill=L.tone((96, 110, 130), x0, .6, z0), w=1.0)
        poly(d, c, [(sx_ - r * .3, sy_ + r * .8), (sx_ + r * .3, sy_ + r * .8), (sx_, sy_ + r * .55)], (200, 40, 40), w=1.0)


def _sign(P, d, c, L, t):
    x, z = -9.0, -14.0
    P.seg(d, c, (x, 0, z), (x, 3.2, z), w=max(2.0, P.F * .12 / max(1.0, P.depth(x, 2, z))), fill=(40, 40, 46))
    q = [(x - 1.6, 3.2, z), (x + 1.6, 3.2, z), (x + 1.6, 4.6, z), (x - 1.6, 4.6, z)]
    if all(P.depth(*p) > .5 for p in q):
        sp = [P.p(*p) for p in q]
        glow(d, c, circle=((sp[0][0] + sp[1][0]) / 2, (sp[0][1] + sp[2][1]) / 2, abs(sp[1][0] - sp[0][0]) * .9), col=(255, 90, 70), alpha=.22, blur=20)
        P.quad(d, c, q, (40, 60, 70), w=1.6)
        props.fit_text(d, c, "PINECREST MOTEL", sp[3][0] + 6, sp[3][1] + 4, sp[2][0] - 6, (sp[3][1] + sp[0][1]) / 2, color=(250, 240, 210), max_px=80)
        on = .75 + .25 * (math.sin(t * 9) > -.7)
        props.fit_text(d, c, "VACANCY", sp[3][0] + 14, (sp[3][1] + sp[0][1]) / 2 + 2, sp[2][0] - 14, sp[0][1] - 4,
                       color=mix((90, 30, 30), (255, 70, 60), on), max_px=80)


ROOMS = [  # (number, room x0, x1, mirrored): the connecting pair 6/7 is mirrored about x = -2.2
    (5, 2.2, 6.6, True), (6, -2.2, 2.2, False), (7, -6.6, -2.2, True), (8, -11.0, -6.6, False), (4, 6.6, 11.0, False), (9, -15.4, -11.0, True)]


def _room_front(P, d, c, L, kw, t, num, x0, x1, mir):
    """One room's front wall seen from outside: door (with its number) and window."""
    def mx(u):  # positions given for room 6 (x0 = -2.2), mirrored / shifted for the others
        return (x0 + x1) / 2 - (u - 0.0) if mir else (x0 + x1) / 2 + u
    dx = sorted((mx(ED[0]), mx(ED[1])))
    wx = sorted((mx(FWIN[0]), mx(FWIN[1])))
    # door
    _q(P, d, c, L, [(dx[0] - .06, 0, -.01), (dx[1] + .06, 0, -.01), (dx[1] + .06, ED[2] + .06, -.01), (dx[0] - .06, ED[2] + .06, -.01)], (226, 220, 206), w=1.2)
    _q(P, d, c, L, [(dx[0], 0, -.02), (dx[1], 0, -.02), (dx[1], ED[2], -.02), (dx[0], ED[2], -.02)], (70, 96, 110), w=1.4)
    q = ((dx[0] + dx[1]) / 2, 1.6, -.03)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .09 / P.depth(*q)
        rrect(d, c, sx - r, sy - r, sx + r, sy + r, r * .2, fill=(210, 190, 110), w=1.0)
        props.fit_text(d, c, str(num), sx - r, sy - r, sx + r, sy + r, color=(30, 30, 36), max_px=200)
    q = ((dx[0] + dx[1]) / 2, 1.15, -.03)
    if P.depth(*q) > .3 and num in (5, 6, 8):  # a little Christmas wreath still hanging on some doors
        sx, sy = P.p(*q)
        r = P.F * .2 / P.depth(*q)
        circ(d, c, sx, sy, r, fill=L.tone((46, 96, 60), *q), w=1.2)
        circ(d, c, sx, sy, r * .5, fill=L.tone((70, 96, 110), *q), w=1.0)
        poly(d, c, [(sx - r * .35, sy + r * .85), (sx + r * .35, sy + r * .85), (sx, sy + r * .5)], L.tone((210, 40, 40), *q), w=1.0)
    # window
    wy0, wy1 = FWIN[2], FWIN[3]
    if num == 6:
        col = (255, 196, 120) if kw.get("lamp", 1.0) > .3 else (40, 46, 66)
    elif num == 7:
        col = (14, 16, 24)
    else:
        col = (255, 200, 130) if num in (4, 9) else (30, 34, 48)
    _q(P, d, c, None, [(wx[0], wy0, -.02), (wx[1], wy0, -.02), (wx[1], wy1, -.02), (wx[0], wy1, -.02)], col, w=1.4)
    if num != 7:  # drawn curtains
        for a in (0.0, .55, 1.0):
            xx = wx[0] + (wx[1] - wx[0]) * a
            P.seg(d, c, (xx, wy0, -.025), (xx, wy1, -.025), w=1.0, fill=shade(col, .7))
    else:  # room 7: the sliding pane pushed wide open, the curtain sucked out and flapping in the storm
        half = (wx[0] + wx[1]) / 2
        _q(P, d, c, None, [(half, wy0, -.03), (wx[1], wy0, -.03), (wx[1], wy1, -.03), (half, wy1, -.03)], (34, 40, 56), w=1.2)
        fl = math.sin(t * 5.3) * .12 + math.sin(t * 8.1) * .05
        cur = [(wx[0] + .05, wy1, -.05), (half - .1, wy1, -.05), (half - .05 + fl, (wy0 + wy1) / 2, -.35 - fl),
               (half - .2 + fl * 1.5, wy0 - .05, -.5 - fl), (wx[0] + .15, wy0 + .1, -.2)]
        _q(P, d, c, L, cur, (196, 186, 150), w=1.2)
        for i in range(10):  # snow drifting in over the sill
            q = (wx[0] + _h(i, 9) * (half - wx[0]), wy0 + .02 + _h(i, 8) * .1, -.05)
            _pt(P, d, c, q, .03, SNOW)
    _box(P, d, c, L, wx[0] - .08, wy0 - .08, -.12, wx[1] + .08, wy0, 0, (200, 196, 186), w=1.0)


def _outside(P, d, c, kw, t, cast, mid=None):
    L = lighto(kw)
    _sky(P, d, c, t)
    _q(P, d, c, None, [(-80, 0, -80), (80, 0, -80), (80, 0, -.01), (-80, 0, -.01)], L.tone(SNOW, 0, 0, -8), w=0)
    # soft drifts and glints on the untouched snow of the lot
    for i in range(14):
        x, z = -16 + _h(i, 95) * 26, -3 - _h(i, 96) * 18
        q = [(x + math.cos(a) * 2.2, .005, z + math.sin(a) * .7) for a in [j * math.pi / 8 for j in range(16)]]
        if all(P.depth(*p_) > .3 for p_ in q):
            glow(d, c, [P.p(*p_) for p_ in q], col=(236, 240, 252) if i % 2 else (150, 160, 196), alpha=.18, blur=10)
    for i in range(120):
        q = (-16 + _h(i, 97) * 26, .006, -2.5 - _h(i, 98) * 16)
        if P.depth(*q) > .5 and math.sin(t * 2.5 + i * 2.1) > .5:
            _pt(P, d, c, q, .012, (250, 252, 255))
    # the highway beyond the lot, a snowbank, far pines
    _q(P, d, c, None, [(-80, .004, -30), (80, .004, -30), (80, .004, -24), (-80, .004, -24)], L.tone((150, 156, 178), 0, 0, -27), w=0)
    for i in range(22):
        x = -40 + i * 4 + _h(i, 3) * 2
        z = -36 - _h(i, 4) * 6
        hh = 5 + _h(i, 5) * 4
        if P.depth(x, hh / 2, z) > 1:
            poly(d, c, [P.p(x - hh * .28, 0, z), P.p(x + hh * .28, 0, z), P.p(x, hh, z)], L.tone((30, 50, 52), x, 2, z), w=1.2)
    # snowbanks left by the plough along the walkway, tyre ruts across the lot
    for i in range(9):
        bx = -15 + i * 3.2 + _h(i, 91)
        q = [(bx + math.cos(a) * 1.5, .0 + max(0.0, math.sin(a)) * .55, -2.3 - .25 * math.sin(a)) for a in [j * math.pi / 10 for j in range(11)]]
        if all(P.depth(*p_) > .3 for p_ in q):
            poly(d, c, [P.p(*p_) for p_ in q], L.tone((228, 234, 248), bx, .3, -2.3), w=1.0)
    for xr in (.45, 1.55):
        q = [(xr - .12, .006, -2.4), (xr + .12, .006, -2.4), (xr + .12, .006, -30), (xr - .12, .006, -30)]
        _q(P, d, c, None, q, L.tone((170, 178, 204), xr, 0, -8), w=0)
    # walkway (concrete, shovelled) under the canopy
    _q(P, d, c, None, [(-16, .01, -1.9), (12, .01, -1.9), (12, .01, -.01), (-16, .01, -.01)], L.tone((150, 150, 160), 0, 0, -1), w=0)
    if mid:  # the building's front: behind everything standing in the lot
        mid()
    items = []
    items.append((P.depth(-9, 3, -14), lambda: _sign(P, d, c, L, t)))
    items.append((P.depth(8.0, .8, -4.5), lambda: _car_snow(P, d, c, L, 8.0, -2.6)))
    for x, y, z, fn in cast:
        items.append((P.depth(x, y + .9, z), fn))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def _car_snow(P, d, c, L, x0, z0):
    """Another guest's car, buried: only a white lump."""
    _box(P, d, c, L, x0 - .95, 0, z0 - 4.4, x0 + .95, 1.0, z0, (226, 232, 246), w=1.2)
    _box(P, d, c, L, x0 - .8, 1.0, z0 - 3.4, x0 + .8, 1.55, z0 - 1.2, (230, 236, 250), w=1.2)


def _facade(P, d, c, kw, t):
    L = lighto(kw)
    hgt = 2.9
    _grid(P, d, c, L, (190, 150, 120), "z", 0, -15.4, 11.0, 0, hgt, 30, 4, pat=lambda u, v: (190, 150, 120) if int((u + 30) / .25) % 2 else (180, 140, 112))
    for num, x0, x1, mir in ROOMS:
        _room_front(P, d, c, L, kw, t, num, x0, x1, mir)
    # canopy over the walkway, its posts, lamps, snow on top
    _q(P, d, c, L, [(-16, 2.6, -2.0), (12, 2.6, -2.0), (12, 2.75, 0), (-16, 2.75, 0)], (120, 80, 60), w=1.4)
    _q(P, d, c, L, [(-16, 2.6, -2.0), (12, 2.6, -2.0), (12, 2.45, -2.0), (-16, 2.45, -2.0)], (100, 66, 50), w=1.2)
    _q(P, d, c, None, [(-16, 2.62, -2.05), (12, 2.62, -2.05), (12, 2.8, -.3), (-16, 2.8, -.3)], L.tone(SNOW, 0, 2.7, -1), w=1.0)
    for px in (-14.0, -10.1, -6.6, -2.2, 2.2, 6.6, 10.5):
        _box(P, d, c, L, px - .06, 0, -1.95, px + .06, 2.45, -1.83, (230, 226, 216), w=1.2)
    for lx in (-10.1, -1.3, 7.5):
        q = (lx, 2.42, -1.2)
        if P.depth(*q) > .3:
            sx, sy = P.p(*q)
            r = P.F * .08 / P.depth(*q)
            glow(d, c, circle=(sx, sy + r, r * 5), col=(255, 230, 170), alpha=.3, blur=r * 2)
            ell(d, c, sx, sy, r, r * .5, fill=(255, 236, 190), w=1.0)


# ------------------------------------------------------------------ room 6
def _carpet(u, v):
    i, j = int((u + 20) / .35), int((v + 20) / .35)
    return mix(CARPET, CARPET_B, .45) if (i + j) % 7 == 0 else shade(CARPET, .95 + .06 * ((i * 3 + j) % 2))


def _wallpat(u, v):
    if v < .12:
        return (92, 66, 50)
    return WALL if int((u + 20) / .22) % 2 else WALL_D


def _shell6(P, d, c, L, kw, t):
    cdo = kw.get("cdoor", 0.0)
    _grid(P, d, c, L, CARPET, "y", 0, RX0, RX1, 0, RZ1, 30, 40, pat=_carpet)
    _grid(P, d, c, L, CEILC, "y", CEIL, RX0, RX1, 0, RZ1, 12, 14)
    if P.pos[2] < RZ1:
        _grid(P, d, c, L, WALL, "z", RZ1, RX0, RX1, 0, CEIL, 18, 8, holes=[(BD[0], BD[1], 0, BD[2])], pat=_wallpat)
    _grid(P, d, c, L, WALL, "x", RX1, 0, RZ1, 0, CEIL, 22, 8, pat=_wallpat)
    if P.pos[0] > RX0:
        holes = [(CD[0], CD[1], 0, CD[2])] if cdo > .001 else [(CD[0], CD[1], 0, .022)]
        _grid(P, d, c, L, WALL, "x", RX0, 0, RZ1, 0, CEIL, 22, 8, holes=holes, pat=_wallpat)
    if P.pos[2] > 0:
        _grid(P, d, c, L, WALL, "z", 0, RX0, RX1, 0, CEIL, 18, 8, holes=[(FWIN[0], FWIN[1], FWIN[2], FWIN[3])], pat=_wallpat)
    col = (120, 100, 80)
    for a, b in (((RX0, 0, RZ1), (RX1, 0, RZ1)), ((RX0, CEIL, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, RZ1), (RX0, CEIL, RZ1)),
                 ((RX1, 0, RZ1), (RX1, CEIL, RZ1)), ((RX0, CEIL, 0), (RX0, CEIL, RZ1)), ((RX1, CEIL, 0), (RX1, CEIL, RZ1)),
                 ((RX0, CEIL, 0), (RX1, CEIL, 0)), ((RX0, 0, 0), (RX0, CEIL, 0)), ((RX1, 0, 0), (RX1, CEIL, 0))):
        P.seg(d, c, a, b, w=1.4, fill=col)
    # smoke detector + its red light on the ceiling
    q = (0.2, CEIL - .01, 3.6)
    if P.depth(*q) > .2:
        sx, sy = P.p(*q)
        r = P.F * .07 / P.depth(*q)
        ell(d, c, sx, sy, r, r * max(.25, abs(P.f[1])), fill=L.tone((236, 234, 226), *q), w=1.2)
        if (_lt() % 2.0) < .12:
            circ(d, c, sx, sy, max(1.5, r * .15), fill=(255, 40, 30), w=0)


def _entry_door(P, d, c, L, kw, t):
    a, b, hh = ED
    _q(P, d, c, L, [(a - .07, 0, .01), (b + .07, 0, .01), (b + .07, hh + .07, .01), (a - .07, hh + .07, .01)], (226, 220, 206), w=1.2)
    _q(P, d, c, L, [(a, 0, .02), (b, 0, .02), (b, hh, .02), (a, hh, .02)], (150, 112, 80), w=1.4)
    _box(P, d, c, L, b - .14, .95, .02, b - .06, 1.02, .07, (200, 190, 150), w=1.0)          # handle
    _box(P, d, c, L, b - .2, 1.5, .02, b - .02, 1.53, .04, (190, 186, 170), w=1.0)           # chain track
    P.seg(d, c, (b - .12, 1.515, .045), (b - .35, 1.4, .05), w=1.2, fill=(170, 166, 150))    # the chain, on
    # the fire escape plan on the door
    _q(P, d, c, L, [(a + .2, 1.55, .025), (a + .5, 1.55, .025), (a + .5, 1.8, .025), (a + .2, 1.8, .025)], (236, 230, 210), w=1.0)


def _window6(P, d, c, L, kw, t):
    x0, x1, y0, y1 = FWIN
    for a_, b_, g, k in ((x0 - .06, x1 + .06, y0 - .06, y0), (x0 - .06, x1 + .06, y1, y1 + .06), (x0 - .06, x0, y0, y1), (x1, x1 + .06, y0, y1),
                         ((x0 + x1) / 2 - .02, (x0 + x1) / 2 + .02, y0, y1)):
        _q(P, d, c, L, [(a_, g, .015), (b_, g, .015), (b_, k, .015), (a_, k, .015)], (200, 196, 186), w=1.0)
    # heavy curtains drawn most of the way (a gap in the middle) + the heater unit under the window
    gap = kw.get("curtain", .32)
    mid = (x0 + x1) / 2
    for side in (-1, 1):
        ea = x0 - .2 if side < 0 else x1 + .2
        eb = mid - side * gap / 2
        pts = [(ea, y1 + .22, .09), (eb, y1 + .22, .09), (eb + side * .04, y0 - .25, .09), (ea, y0 - .25, .09)]
        _q(P, d, c, L, pts, (120, 96, 60), w=1.4)
        for j in range(1, 5):
            u = ea + (eb - ea) * j / 5
            P.seg(d, c, (u, y1 + .2, .095), (u, y0 - .23, .095), w=1.0, fill=L.tone((96, 74, 44), u, 1.4, .1))
    _box(P, d, c, L, .3, 0, .02, 1.8, .55, .4, (206, 200, 186), w=1.2)
    for i in range(8):
        xx = .4 + i * .18
        P.seg(d, c, (xx, .5, .41), (xx, .5, .25), w=1.0, fill=(150, 146, 136))


def _cd_leaf(P, d, c, L, kw, t, lt):
    """Room 6's connecting door: hinge at z1, swings into room 6 (towards +x)."""
    z0, z1, hh = CD
    ang = math.radians(95 * kw.get("cdoor", 0.0))
    jolt = _jolt(((kw.get("knocks") or {}).get("cd")), lt)
    wob = .035 * jolt
    wid = z1 - z0
    dxx, dzz = math.sin(ang) * wid, -math.cos(ang) * wid

    def D(f, y, e=0.0):  # f along the leaf from hinge (0) to latch (1), e = off its face towards +x (room 6 side)
        return (RX0 + .01 + dxx * f + wob + e * math.cos(ang), y, z1 + dzz * f + e * math.sin(ang))
    frost = kw.get("frost", 0.0)
    base = mix((160, 120, 86), (206, 222, 240), min(1.0, frost * .6))
    yb = .024 if kw.get("cdoor", 0.0) < .002 else 0.0
    _q(P, d, c, L, [D(0, yb), D(1, yb), D(1, hh), D(0, hh)], base, w=1.5)
    for ya, yb2 in ((.25, .95), (1.1, 1.85)):  # panels
        _q(P, d, c, L, [D(.15, ya, .005), D(.85, ya, .005), D(.85, yb2, .005), D(.15, yb2, .005)], shade(base, .92), w=1.0)
    # deadbolt thumb turn + knob near the latch edge
    bo = kw.get("bolt", 0.0)
    q = D(.86, BOLT[1], .03)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        r = max(2.0, P.F * .03 / P.depth(*q))
        circ(d, c, sx, sy, r, fill=(196, 176, 110), w=1.2)
        a_ = math.radians(90 * bo)
        line(d, c, [(sx - math.sin(a_) * r * .85, sy - math.cos(a_) * r * .85), (sx + math.sin(a_) * r * .85, sy + math.cos(a_) * r * .85)],
             w=max(1.5, r * .4), fill=(120, 100, 60))
    q = D(.88, .98, .04)
    if P.depth(*q) > .1:  # the knob; its lever rattles with every knock
        sx_, sy_ = P.p(*q)
        r = max(1.8, P.F * .03 / P.depth(*q))
        a_ = math.radians(-25 * jolt * math.sin(lt * 60))
        lv = P.F * .09 / P.depth(*q)
        line(d, c, [(sx_, sy_), (sx_ - math.cos(a_) * lv, sy_ + math.sin(a_) * lv)], w=max(2.0, r * .7), fill=(170, 150, 90))
        circ(d, c, sx_, sy_, r, fill=(196, 176, 110), w=1.2)
    gf = kw.get("gapfeet", 0.0)
    if gf > 0 and kw.get("cdoor", 0.0) < .002:  # cold light in the gap under the door, broken by the shadows of two feet
        z0_, z1_ = CD[0] + .02, CD[1] - .02
        strip = [(RX0 + .004, .002, z0_), (RX0 + .004, .002, z1_), (RX0 + .004, .02, z1_), (RX0 + .004, .02, z0_)]
        if all(P.depth(*q_) > .06 for q_ in strip):
            P.quad(d, c, strip, mix((30, 34, 46), (150, 180, 230), gf), w=0)
            glow(d, c, [P.p(RX0 + .004, .0, z0_), P.p(RX0 + .004, .0, z1_), P.p(RX0 + .55, .0, z1_ + .25), P.p(RX0 + .55, .0, z0_ - .25)],
                 col=(150, 180, 230), alpha=.3 * gf, blur=10)
            sh_ = .012 * math.sin(lt * 1.3)   # a tiny shift of weight
            for zc in (4.02 + sh_, 4.3 - sh_):
                P.quad(d, c, [(RX0 + .003, .001, zc - .05), (RX0 + .003, .001, zc + .05), (RX0 + .003, .021, zc + .05), (RX0 + .003, .021, zc - .05)],
                       (14, 16, 22), w=0)
                # ... and their two long shadows reaching out across the carpet towards us
                glow(d, c, [P.p(RX0 + .005, .001, zc - .05), P.p(RX0 + .005, .001, zc + .05), P.p(RX0 + .5, .001, zc + .12), P.p(RX0 + .5, .001, zc - .1)],
                     col=(10, 12, 18), alpha=.75 * gf, blur=4)
    if frost > 0:  # frost climbing the bottom of the door: a soft white bloom with a ragged top edge
        hgt = .2 * min(1.0, frost * 1.2)
        pts = [D(0, yb, .006), D(1, yb, .006)] + [D(1 - i / 12, yb + hgt * (.55 + .45 * _h(i, 7)) * (1 - .6 * abs(i / 12 - .5)), .006) for i in range(13)]
        if all(P.depth(*q) > .06 for q in pts):
            glow(d, c, [P.p(*q) for q in pts], col=(236, 244, 255), alpha=.14, blur=P.F * .01)


def _cd_frame(P, d, c, L, kw, t):
    z0, z1, hh = CD
    for pts in ([(RX0 + .012, 0, z0 - .07), (RX0 + .012, 0, z0), (RX0 + .012, hh, z0), (RX0 + .012, hh, z0 - .07)],
                [(RX0 + .012, 0, z1), (RX0 + .012, 0, z1 + .07), (RX0 + .012, hh + .07, z1 + .07), (RX0 + .012, hh + .07, z1)],
                [(RX0 + .012, hh, z0 - .07), (RX0 + .012, hh, z1 + .07), (RX0 + .012, hh + .07, z1 + .07), (RX0 + .012, hh + .07, z0 - .07)]):
        _q(P, d, c, L, pts, (226, 220, 206), w=1.2)
    if kw.get("cdoor", 0.0) > .001 and P.pos[0] > RX0:  # the reveal of the wall's thickness inside the opening
        for zz, sg in ((z0, 1), (z1, -1)):
            if (P.pos[2] - zz) * sg > 0:
                _q(P, d, c, L, [(RX0, 0, zz), (RX0 - WT, 0, zz), (RX0 - WT, hh, zz), (RX0, hh, zz)], (190, 180, 160), w=1.2)
        _q(P, d, c, L, [(RX0, hh, z0), (RX0 - WT, hh, z0), (RX0 - WT, hh, z1), (RX0, hh, z1)], (170, 160, 140), w=1.2)


def _frost_r(a, R):
    """Reach of the frost in direction a (0 = straight out from the door into the room): smooth lobes, no jagged spikes."""
    return R * (.78 + .12 * math.sin(a * 3.1 + 1.0) + .08 * math.sin(a * 7.3 + 2.0)) * (.72 + .28 * math.cos(a))


def _floor_frost(P, d, c, L, kw, t):
    k = kw.get("frost", 0.0)
    if k <= 0:
        return
    cz = (CD[0] + CD[1]) / 2
    R = 2.6 * k

    def at(a, r):
        return (RX0 + .01 + math.cos(a) * r, .004, cz + math.sin(a) * (r * .95 + .42))
    pts = [(RX0 + .01, .004, CD[0] - .05)] + [at(-math.pi / 2 + math.pi * i / 48, _frost_r(-math.pi / 2 + math.pi * i / 48, R)) for i in range(49)] + [(RX0 + .01, .004, CD[1] + .05)]
    sp = P._clip(pts)
    if len(sp) >= 3:
        glow(d, c, sp, col=FROST, alpha=.14, blur=P.F * .006)
    # ice crystals: little six-pointed stars lying on the carpet, thicker near the door and along the creeping edge
    for i in range(int(300 * min(1.0, k + .2))):
        a = -1.5 + 3.0 * _h(i, 11)
        u = _h(i, 12)
        u = 1 - (1 - u) ** 2 if i % 3 else .85 + .15 * u     # a third of them crowd the edge
        r = _frost_r(a, R) * u
        q = at(a, r)
        dep = P.depth(*q)
        if dep < .08:
            continue
        sz = .018 + .022 * _h(i, 14)
        sz = min(sz, 8.0 * dep / P.F)          # never bigger than ~8 px, even right under the lens
        sx, sy = P.p(*q)
        px = P.F * sz / dep
        if px < .8:
            continue
        col = mix(L.tone((236, 244, 255), *q), (236, 244, 255), .45 if i % 4 else .2)
        ww = max(.8, min(2.0, px * .18))
        for j in range(3):
            an = j * math.pi / 3 + _h(i, 15) * 3
            dx, dz = math.cos(an) * sz, math.sin(an) * sz
            a1, b1 = P.p(q[0] - dx, .005, q[2] - dz), P.p(q[0] + dx, .005, q[2] + dz)
            line(d, c, [a1, b1], w=ww, fill=col, round_caps=False)
        if i % 9 == 0:  # a glint now and then
            tw = max(0.0, math.sin(t * 3 + i * 1.3))
            if tw > .6:
                circ(d, c, sx, sy, min(3.0, px * .35) * tw, fill=(255, 255, 255), w=0)
    # feathers along the creeping edge: crisp branching lines pointing the way the frost grows
    for i in range(70):
        a = -1.45 + 2.9 * i / 69 + (_h(i, 31) - .5) * .02
        r = _frost_r(a, R)
        base_ = at(a, r * .82)
        tip = at(a + (_h(i, 32) - .5) * .12, r * (1.0 + .05 * _h(i, 33)))
        if P.depth(*base_) < .08 or P.depth(*tip) < .08:
            continue
        A, B = P.p(*base_), P.p(*tip)
        ln = math.hypot(B[0] - A[0], B[1] - A[1])
        if ln > 45:
            A = (B[0] + (A[0] - B[0]) * 45 / ln, B[1] + (A[1] - B[1]) * 45 / ln)
        col = mix(L.tone((240, 246, 255), *tip), (240, 246, 255), .5)
        ww = max(.9, min(2.2, P.F * .006 / P.depth(*tip)))
        line(d, c, [A, B], w=ww, fill=col)
        for j in (1, 2, 3):
            m = (A[0] + (B[0] - A[0]) * j / 4, A[1] + (B[1] - A[1]) * j / 4)
            L_ = math.hypot(B[0] - A[0], B[1] - A[1]) * .22 * (1 - j / 5)
            ang = math.atan2(B[1] - A[1], B[0] - A[0])
            for sg in (-1, 1):
                line(d, c, [m, (m[0] + math.cos(ang + sg * .7) * L_, m[1] + math.sin(ang + sg * .7) * L_)], w=ww * .8, fill=col)


def _note(P, d, c, L, kw, t):
    n = kw.get("note")
    if not n:
        return
    k = n.get("k", 0.0)
    if k <= 0:
        return
    cz = 4.05
    xo = RX0 - .12 + .52 * ease(min(1.0, k))
    rot = math.radians(14 * ease(min(1.0, k)))
    w_, l_ = .11, .15

    def pt(u, v):
        return (xo + u * math.cos(rot) - v * math.sin(rot), .006, cz + u * math.sin(rot) + v * math.cos(rot))
    q = [pt(-l_ / 2, -w_ / 2), pt(l_ / 2, -w_ / 2), pt(l_ / 2, w_ / 2), pt(-l_ / 2, w_ / 2)]
    qq = []  # clip at the door's face (still under the door = hidden)
    for i in range(4):
        A, B = q[i], q[(i + 1) % 4]
        if A[0] >= RX0 + .012:
            qq.append(A)
        if (A[0] - RX0 - .012) * (B[0] - RX0 - .012) < 0:
            s_ = (RX0 + .012 - A[0]) / (B[0] - A[0])
            qq.append(tuple(A[j] + (B[j] - A[j]) * s_ for j in range(3)))
    if len(qq) >= 3:
        P.quad(d, c, qq, mix(L.tone((244, 240, 228), xo, .3, cz), (236, 236, 230), .45), w=1.0)
        if len(qq) == 4:
            P.seg(d, c, pt(0, -w_ / 2), pt(0, w_ / 2), w=1.0, fill=(190, 186, 170))


def _slidephone(P, d, c, L, kw, t):
    """Nico's phone, face up and recording, pushed flat over the carpet and under the connecting door by his hand; his
    orange sleeve goes off towards the camera's right."""
    sp = kw.get("slidephone")
    if not sp:
        return
    k = ease(max(0.0, min(1.0, sp.get("k", 0.0))))
    cz = sp.get("z", 4.2)
    xb = -1.78 - .32 * k                      # the phone's back end (where his fingers hold it); it stops with its top 5 cm under the door
    L_, W_ = .15, .075
    front = xb - L_
    pts = [(front, .012, cz - W_ / 2), (xb, .012, cz - W_ / 2), (xb, .012, cz + W_ / 2), (front, .012, cz + W_ / 2)]
    clip = []
    for i in range(4):
        A, B = pts[i], pts[(i + 1) % 4]
        if A[0] >= RX0 + .012:
            clip.append(A)
        if (A[0] - RX0 - .012) * (B[0] - RX0 - .012) < 0:
            s_ = (RX0 + .012 - A[0]) / (B[0] - A[0])
            clip.append(tuple(A[j] + (B[j] - A[j]) * s_ for j in range(3)))
    if len(clip) >= 3:
        P.quad(d, c, clip, (24, 26, 32), w=1.2)
        inner = [(max(RX0 + .014, front + .01), .0125, cz - W_ / 2 + .008), (xb - .01, .0125, cz - W_ / 2 + .008),
                 (xb - .01, .0125, cz + W_ / 2 - .008), (max(RX0 + .014, front + .01), .0125, cz + W_ / 2 - .008)]
        if inner[1][0] > inner[0][0]:
            P.quad(d, c, inner, (120, 160, 210), w=0)
            sc = [P.p(*q) for q in inner]
            glow(d, c, sc, col=(170, 210, 255), alpha=.4, blur=6)
        # the red recording dot
        _pt(P, d, c, (xb - .03, .013, cz), .006, (255, 50, 40))
    # first person: he lies flat on the carpet, cheek almost on it; his own right arm comes from the bottom-right corner of
    # the picture (his shoulder, just under the lens), the elbow bending as the hand pushes the phone forward
    hand = (xb + .035, .03, cz)
    if P.depth(*hand) < .08:
        return
    top = mix(L.tone(ch.NICO["top"], *hand), ch.NICO["top"], .45)
    topd = mix(L.tone(ch.NICO["top_d"], *hand), ch.NICO["top_d"], .45)
    skin = mix(L.tone(ch.SKIN, *hand), ch.SKIN, .8)  # Nico's white hands, like in every other shot
    a = P.p(*hand)
    shs = (W + 60, H + 160)
    wr = P.p(xb + .07, .035, cz)
    rr = min(70.0, P.F * .045 / P.depth(*hand))
    dist = math.hypot(wr[0] - shs[0], wr[1] - shs[1])
    from .chars_motel import _ik, _taper
    el = _ik(shs, wr, dist * .56, dist * .56, 1)
    _taper(d, c, shs, el, 300, 5.0 * rr, top, ow=6)
    _taper(d, c, el, wr, 5.0 * rr, 2.3 * rr, top, ow=5)
    line(d, c, [(el[0] + 20, el[1] + 40), (el[0] + 90, el[1] + 120)], w=4, fill=topd)
    _taper(d, c, (wr[0] + (el[0] - wr[0]) * .1, wr[1] + (el[1] - wr[1]) * .1), wr, 2.5 * rr, 2.4 * rr, topd, ow=4)
    fwd = P.p(xb - .05, .02, cz)
    ux, uy = fwd[0] - a[0], fwd[1] - a[1]
    n = math.hypot(ux, uy) or 1.0
    ux, uy = ux / n, uy / n
    r = min(110.0, P.F * .07 / P.depth(*hand))  # the hand in proportion to the sleeve
    fing = [((a[0] + (-uy) * r * (j - 1.5) * .42, a[1] + ux * r * (j - 1.5) * .42),
             (a[0] + ux * r * (.95 - .12 * abs(j - 1.5)) + (-uy) * r * (j - 1.5) * .45, a[1] + uy * r * (.95 - .12 * abs(j - 1.5)) + ux * r * (j - 1.5) * .45)) for j in range(4)]
    ell(d, c, a[0], a[1], r * .95, r * .72, fill=OUT, w=0)
    for p0, p1 in fing:
        line(d, c, [p0, p1], w=r * .5, fill=OUT)
    ell(d, c, a[0], a[1], r * .95 - 3, r * .72 - 3, fill=skin, w=0)
    for p0, p1 in fing:
        line(d, c, [p0, p1], w=r * .5 - 5, fill=skin)
    t0 = (a[0] + uy * r * .6, a[1] - ux * r * .6)
    t1 = (t0[0] + ux * r * .7, t0[1] + uy * r * .7)
    line(d, c, [t0, t1], w=r * .5, fill=OUT)
    line(d, c, [t0, t1], w=r * .5 - 5, fill=skin)


def _dresser(P, d, c, L, kw, t):
    x0, x1, z0, z1 = DRESS
    _box(P, d, c, L, x0, 0, z0, x1, .78, z1, WOOD, w=1.4)
    for i in range(3):
        y = .12 + i * .22
        P.seg(d, c, (x1 + .002, y + .18, z0 + .05), (x1 + .002, y + .18, z1 - .05), w=1.0, fill=L.tone(shade(WOOD, .7), x1, y, (z0 + z1) / 2))
    # the old TV on it, dark screen
    _box(P, d, c, L, x0 + .05, .78, 1.2, x0 + .42, 1.2, 2.2, (40, 40, 46), w=1.4)
    _q(P, d, c, None, [(x0 + .425, .84, 1.27), (x0 + .425, .84, 2.13), (x0 + .425, 1.15, 2.13), (x0 + .425, 1.15, 1.27)], (20, 24, 30), w=1.0)
    # an ice bucket + the room key on its big plastic tag
    _box(P, d, c, L, x0 + .1, .78, 2.27, x0 + .3, .95, 2.45, (190, 190, 196), w=1.0)


def _suitcase(P, d, c, L, kw, t):
    _box(P, d, c, L, -.7, 0, .35, .1, .28, .9, (50, 60, 90), w=1.4)
    _box(P, d, c, L, -.55, .28, .55, -.05, .31, .7, (40, 40, 46), w=1.0)


def _sneakers(P, d, c, L, kw, t):
    for i, zz in enumerate((5.25, 5.45)):
        x0 = -.05 + i * .05
        _box(P, d, c, L, x0, 0, zz - .06, x0 + .28, .09, zz + .06, (240, 240, 240), w=1.0)
        _box(P, d, c, L, x0, 0, zz - .065, x0 + .28, .02, zz + .065, (190, 55, 45), w=1.0)


def _nightstand(P, d, c, L, kw, t):
    x0, x1, z0, z1 = NS
    _box(P, d, c, L, x0, 0, z0, x1, .6, z1, WOOD, w=1.4)
    P.seg(d, c, (x0 - .002, .42, z0 + .04), (x0 - .002, .42, z1 - .04), w=1.0, fill=L.tone(shade(WOOD, .6), x0, .4, 2.9))
    # the beige phone
    _box(P, d, c, L, x0 + .05, .6, 3.0, x0 + .25, .68, 3.22, (214, 204, 180), w=1.0)
    _box(P, d, c, L, x0 + .04, .68, 3.02, x0 + .12, .72, 3.2, (214, 204, 180), w=1.0)
    # lamp
    lamp = kw.get("lamp", 1.0)
    cx, cz = 1.98, 2.86
    _box(P, d, c, L, cx - .05, .6, cz - .05, cx + .05, .95, cz + .05, (180, 170, 140), w=1.0)
    shade_c = mix((150, 140, 110), (255, 228, 170), lamp)
    pts_b = [(cx - .2, .9, cz - .2), (cx + .2, .9, cz - .2), (cx + .2, .9, cz + .2), (cx - .2, .9, cz + .2)]
    pts_t = [(cx - .13, 1.2, cz - .13), (cx + .13, 1.2, cz - .13), (cx + .13, 1.2, cz + .13), (cx - .13, 1.2, cz + .13)]
    fr = []
    for i in range(4):
        q = [pts_b[i], pts_b[(i + 1) % 4], pts_t[(i + 1) % 4], pts_t[i]]
        m = [sum(v[j] for v in q) / 4 for j in range(3)]
        n = (m[0] - cx, 0, m[2] - cz)
        tc = (P.pos[0] - m[0], 0, P.pos[2] - m[2])
        if n[0] * tc[0] + n[2] * tc[2] > 0:
            fr.append(q)
    for q in fr:
        _q(P, d, c, None, q, shade_c, w=1.2)
    if lamp > 0 and P.depth(cx, 1.05, cz) > .2:
        sx, sy = P.p(cx, 1.05, cz)
        glow(d, c, circle=(sx, sy, P.F * .6 / P.depth(cx, 1.05, cz)), col=(255, 210, 150), alpha=.16 * lamp, blur=24)


def _art(P, d, c, L, kw, t):
    for zc in (1.65, 4.25):
        q = [(RX1 - .01, 1.25, zc - .45), (RX1 - .01, 1.25, zc + .45), (RX1 - .01, 1.8, zc + .45), (RX1 - .01, 1.8, zc - .45)]
        _q(P, d, c, L, q, (150, 120, 70), w=1.4)
        q2 = [(RX1 - .015, 1.3, zc - .4), (RX1 - .015, 1.3, zc + .4), (RX1 - .015, 1.75, zc + .4), (RX1 - .015, 1.75, zc - .4)]
        _q(P, d, c, L, q2, (120, 150, 170), w=1.0)
        _q(P, d, c, L, [(RX1 - .02, 1.3, zc - .4), (RX1 - .02, 1.3, zc + .4), (RX1 - .02, 1.5, zc + .1), (RX1 - .02, 1.42, zc - .2)], (70, 110, 80), w=0)


def _bed_frame(P, d, c, L, bed):
    x0, x1, z0, z1 = bed
    _box(P, d, c, L, x0, 0, z0, x1, .32, z1, (70, 56, 50), w=1.4)
    _box(P, d, c, L, x0 + .01, .32, z0 + .01, x1 - .01, MT, z1 - .01, (232, 230, 224), w=1.2)
    _box(P, d, c, L, x1 - .06, 0, z0 - .04, x1, 1.15, z1 + .04, WOOD, w=1.4)   # headboard on the wall
    for sg in (0, 1):  # two pillows
        za, zb = (z0 + .08, (z0 + z1) / 2 - .03) if sg == 0 else ((z0 + z1) / 2 + .03, z1 - .08)
        P.box(d, c, x1 - .55, MT, za, x1 - .1, MT + .14, zb, L.tone((240, 240, 244), x1 - .3, .65, (za + zb) / 2), w=1.2)


def _spread(P, d, c, L, bed, prof, col=SPREAD, frost=0.0):
    """The bedspread over a body: prof = [(x, top y)] along the body's ridge from the pillow end to the foot. Across the bed
    the spread falls from that ridge (a rounded body shape in the middle) to the mattress edges and hangs down the sides.
    frost 0..1: white ice crystals spread over it from the foot end (the connecting door's side) towards the pillow."""
    x0, x1, z0, z1 = bed
    za, zb = z0 - .03, z1 + .03
    zc = (z0 + z1) / 2
    base = MT + .05
    NZ = 8

    def zs(j):
        return za + (zb - za) * j / NZ

    def yat(x, z):
        r = min(1.0, abs(z - zc) / .42)
        bump = .5 + .5 * math.cos(math.pi * r)
        return base + (_prof_y(prof, x) - base) * bump
    # the sides hanging down
    for zz, sg in ((za, -1), (zb, 1)):
        if (P.pos[2] - zz) * sg > 0:
            pts = [(x, base, zz) for x, _ in prof] + [(prof[-1][0], .3, zz), (prof[0][0], .3, zz)]
            P.quad(d, c, pts, L.tone(shade(col, .78), (x0 + x1) / 2, .45, zz), w=1.4)
    quads = []
    for (xa, _), (xb, _) in zip(prof, prof[1:]):
        for j in range(NZ):
            z_0, z_1 = zs(j), zs(j + 1)
            q = [(xa, yat(xa, z_0), z_0), (xb, yat(xb, z_0), z_0), (xb, yat(xb, z_1), z_1), (xa, yat(xa, z_1), z_1)]
            slope = (yat((xa + xb) / 2, z_1) - yat((xa + xb) / 2, z_0)) / max(1e-6, z_1 - z_0)
            k = 1.0 - .35 * max(-1.0, min(1.0, slope * (1 if P.pos[2] > zc else -1))) * .5
            quads.append((P.depth((xa + xb) / 2, .6, (z_0 + z_1) / 2), q, L.tone(shade(col, k), (xa + xb) / 2, .6, (z_0 + z_1) / 2)))
    for _, q, cc in sorted(quads, key=lambda v: -v[0]):
        P.quad(d, c, q, cc, w=0)
    # outline along the ridge silhouette + edges, and a stripe pattern
    for zz in (za, zb):
        P.seg(d, c, (prof[0][0], base, zz), (prof[-1][0], base, zz), w=1.3)
    for f in (.2, .8):
        zz = za + (zb - za) * f
        pts = [(x, yat(x, zz) + .004, zz) for x, _ in prof]
        for A, B in zip(pts, pts[1:]):
            P.seg(d, c, A, B, w=1.0, fill=L.tone((170, 120, 70), A[0], .6, zz))
    xf = prof[-1][0]
    if P.pos[0] < xf:
        P.quad(d, c, [(xf, base, za), (xf, base, zb), (xf - .01, .3, zb), (xf - .01, .3, za)], L.tone(SPREAD_D, xf, .4, zc), w=1.4)
    if frost > 0:  # crystals: a front that advances from the foot towards the pillow, dense behind it, sparse at its edge
        front = x0 + (x1 - x0) * min(1.0, frost)
        for i in range(500):
            x = x0 + _h(i, 21) * (x1 - x0 - .35)
            if x > front:
                continue
            z = za + _h(i, 22) * (zb - za)
            behind = (front - x) / max(.05, x1 - x0)
            if _h(i, 24) > .25 + 3 * behind:
                continue
            y = yat(x, z) + .006
            q = (x, y, z)
            dep = P.depth(*q)
            if dep < .1:
                continue
            sz = min(.02 + .02 * _h(i, 23), 7.0 * dep / P.F)
            colx = mix(L.tone((236, 244, 255), *q), (236, 244, 255), .4)
            for j in range(3):
                an = j * math.pi / 3 + _h(i, 25) * 3
                dx, dz = math.cos(an) * sz, math.sin(an) * sz
                line(d, c, [P.p(x - dx, y, z - dz), P.p(x + dx, y, z + dz)], w=max(.8, min(1.8, P.F * sz / dep * .2)), fill=colx, round_caps=False)


def _prof_y(prof, x):
    for (xa, ya), (xb, yb) in zip(prof, prof[1:]):
        if xb <= x <= xa:
            return lerp(yb, ya, (x - xb) / max(1e-6, xa - xb))
    return prof[-1][1]


def _head_layer(P, d, c, L, x, y, z, fn, scale=.85):
    if P.depth(x, y, z) < .12:
        return
    sx, sy = P.p(x, y, z)
    s = P.F / (P.depth(x, y, z) * 200.0) * scale
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn(ImageDraw.Draw(layer), sx, sy, s)
    # lying down: turn the face so the top of the head points at the headboard (+x) the way it looks from this camera
    ux, uy = P.p(x + .2, y, z)
    vx, vy = ux - sx, uy - sy
    n = math.hypot(vx, vy)
    if n > 25 * s and P.depth(x + .2, y, z) > .1:
        ang = math.degrees(math.atan2(vx, -vy))      # 0 = already pointing up the screen
        X, Y = c.p(sx, sy)
        layer = layer.rotate(-ang, center=(X, Y), resample=Image.BICUBIC)
    tint = L.mul(x, y + .1, z)
    r, g, b, a = layer.split()
    r, g, b = (q.point(lambda v, k=k: int(v * min(1.0, k))) for q, k in zip((r, g, b), tint))
    img.paste(Image.merge("RGB", (r, g, b)), (0, 0), a)


def dad_head(d, c, hx, hy, s, t, snore=1.0):
    """Dad asleep: short brown hair going grey, stubble, mouth open (snoring)."""
    circ(d, c, hx, hy, 58 * s, fill=ch.SKIN, w=4 * s)
    poly(d, c, [(hx - 56 * s, hy - 10 * s), (hx - 50 * s, hy - 44 * s), (hx - 10 * s, hy - 60 * s), (hx + 34 * s, hy - 54 * s),
                (hx + 56 * s, hy - 18 * s), (hx + 44 * s, hy - 30 * s), (hx, hy - 40 * s), (hx - 40 * s, hy - 26 * s)], (96, 80, 66), w=3 * s)
    for ex in (hx - 20 * s, hx + 22 * s):
        line(d, c, [(ex - 11 * s, hy + 8 * s), (ex + 11 * s, hy + 8 * s)], w=4 * s)
    for i in range(14):
        a = math.pi * (.2 + .6 * _h(i, 31))
        circ(d, c, hx + math.cos(a) * 44 * s, hy + math.sin(a) * 44 * s, 1.6 * s, fill=(120, 110, 104), w=0)
    o = .5 + .5 * math.sin(t * 2.4)
    ell(d, c, hx + 2 * s, hy + 36 * s, 8 * s, (4 + 7 * o * snore) * s, fill=OUT, w=0)


def _sleepers(P, d, c, L, kw, t, bed, who):
    x0, x1, z0, z1 = bed
    if who == "dad":
        sl = kw.get("dad", {"snore": 1})
        if sl is None:
            return []
        hx, hz = x1 - .33, (z0 + z1) / 2 + .02
        prof = [(x1 - .5, .62), (x1 - .62, .8), (x1 - .95, .84), (x1 - 1.3, .8), (x1 - 1.55, .74), (x0 + .2, .7), (x0 + .02, .62)]

        def go():
            _head_layer(P, d, c, L, hx, MT + .2, hz, lambda dd, sx, sy, s: dad_head(dd, c, sx, sy, s, t, sl.get("snore", 1.0)))
            _spread(P, d, c, L, bed, prof)
        return go
    sl = kw.get("nico", {"mode": "sleep"})
    mode = sl.get("mode", "sleep")
    hx, hz = x1 - .33, (z0 + z1) / 2
    fr = kw.get("bfrost", 0.0)

    def go():
        if mode == "sleep":
            eyes = sl.get("eyes", "closed")
            tight = sl.get("tight", 0.0)
            up = sl.get("up", 0.0)  # blanket pulled up to his chin

            settle = sl.get("settle", 0.0)   # 1 = he has just dropped onto the bed: lower down it, the spread not yet up

            def head(dd, sx, sy, s):
                ch._head(dd, c, sx, sy, 58 * s, s, 1, 0, sl.get("look", 0.0), eyes if not (tight > 0 and eyes == "closed") else "normal",
                         sl.get("mouth", "flat"), ch.NICO, t)
                if tight > 0 and eyes == "closed":  # squeezed shut: > < with a crease at each outer corner
                    ey = sy + 14 * s
                    for ex, sg in ((sx - 20 * s, -1), (sx + 22 * s, 1)):
                        ell(dd, c, ex, ey, 18 * s, 24 * s, fill=ch.SKIN, w=0)
                        line(dd, c, [(ex + sg * 12 * s, ey - 7 * s), (ex - sg * 10 * s, ey), (ex + sg * 12 * s, ey + 6 * s)], w=4 * s)
                        line(dd, c, [(ex + sg * 16 * s, ey - 2 * s), (ex + sg * 22 * s, ey + 2 * s)], w=2.2 * s)
                    line(dd, c, [(sx - 30 * s, ey - 26 * s), (sx - 10 * s, ey - 32 * s)], w=3.5 * s)   # worried brows
                    line(dd, c, [(sx + 32 * s, ey - 26 * s), (sx + 12 * s, ey - 32 * s)], w=3.5 * s)
            hxx = hx - .32 * settle
            bounce = .05 * math.sin(max(0.0, 1 - settle) * math.pi * 3) * settle
            _head_layer(P, d, c, L, hxx, MT + .2 + bounce, hz, head)
            up = up * (1 - settle)
            top = .78 + .04 * up
            prof = [(x1 - .5 - .1 * up - .32 * settle, .62), (x1 - .62 - .05 * up - .3 * settle, top), (x1 - 1.0, top + .01), (x1 - 1.35, top - .05), (x0 + .45, top - .08), (x0 + .02, .62)]
            _spread(P, d, c, L, bed, prof, frost=fr)
        elif mode in ("sit", "pov"):
            if mode == "sit":
                _sitter(P, d, c, L, sl, t, bed)
            if mode == "pov":  # his own knees drawn up under the spread
                prof = [(x1 - .85, .62), (x1 - 1.0, .72), (x1 - 1.2, .8), (x1 - 1.42, .88), (x1 - 1.62, .8), (x1 - 1.8, .68), (x0 + .02, .6)]
            else:
                prof = [(x1 - .85, .62), (x1 - 1.0, .74), (x1 - 1.35, .72), (x0 + .45, .66), (x0 + .02, .6)]
            _spread(P, d, c, L, bed, prof, frost=fr)
        else:
            prof = [(x1 - .9, .6), (x1 - 1.05, .7), (x1 - 1.4, .64), (x0 + .45, .6), (x0 + .02, .58)]
            _spread(P, d, c, L, bed, prof, frost=fr)
    return go


def _sitter(P, d, c, L, sl, t, bed):
    """Nico sitting up in bed against the headboard (his legs under the spread), facing the room (towards -x)."""
    x0, x1, z0, z1 = bed
    hx, hz = x1 - .42, (z0 + z1) / 2
    if P.depth(hx, 1.0, hz) < .2:
        return
    (sx, sy), _ = P.place(hx, hz, Y=MT)
    s = P.F / (P.depth(hx, 1.1, hz) * 200.0)
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ch.person(ld, c, sx, sy + 95 * s, t, s=s, face=sl.get("face", -1), pose=sl.get("pose", "lap"), eyes=sl.get("eyes", "normal"),
              look=sl.get("look"), sit_knee=40, sit_foot=60, legs=False, shiver=sl.get("shiver", False), mouth=sl.get("mouth", "flat"),
              hold=sl.get("hold"), prop_kw=sl.get("prop_kw"))
    tint = L.mul(hx, 1.0, hz)
    r, g, b, a = layer.split()
    r, g, b = (q.point(lambda v, k=k: int(v * min(1.0, k))) for q, k in zip((r, g, b), tint))
    img.paste(Image.merge("RGB", (r, g, b)), (0, 0), a)


def _beds(P, d, c, L, kw, t, lt):
    its = []
    jolt = _jolt(((kw.get("knocks") or {}).get("hb")), lt)
    for bed, who in ((BED_A, "dad"), (BED_B, "nico")):
        fn_s = _sleepers(P, d, c, L, kw, t, bed, who)

        def go(bed=bed, fn_s=fn_s, who=who):
            _bed_frame(P, d, c, L, bed if who == "dad" else (bed[0] - .025 * jolt, bed[1] - .025 * jolt, bed[2], bed[3]))
            if fn_s:
                fn_s()
        its.append((P.depth((bed[0] + bed[1]) / 2, .4, (bed[2] + bed[3]) / 2), go))
    return its


def _bath_door(P, d, c, L, kw, t, lt):
    x0, x1, hh = BD
    ang = math.radians(100 * kw.get("bdoor", .2))
    wid = x1 - x0
    jolt = _jolt(((kw.get("knocks") or {}).get("bd")), lt)
    ang += .03 * jolt

    def D(f, y):
        return (x0 + math.cos(ang) * wid * f, y, RZ1 + .01 + math.sin(ang) * wid * f)
    inside = P.pos[2] > RZ1
    if inside:
        _q(P, d, c, None, [D(0, 0), D(1, 0), D(1, hh), D(0, hh)], (44, 38, 34), w=1.5)
    else:  # swung into the dark bathroom: the further open, the less of the room's light reaches it
        m = [sum(v) / 4 for v in zip(D(0, 0), D(1, 0), D(1, hh), D(0, hh))]
        col = mix(L.tone((150, 112, 80), *m), lightb(kw).tone((150, 112, 80), *m), min(1.0, kw.get("bdoor", .2) * 1.8))
        _q(P, d, c, None, [D(0, 0), D(1, 0), D(1, hh), D(0, hh)], col, w=1.5)
    q = D(.9, .98)
    if P.depth(*q) > .1 and not inside:
        circ(d, c, *P.p(q[0], q[1], q[2] - .02), max(1.8, P.F * .028 / P.depth(*q)), fill=(196, 176, 110), w=1.2)


def _bath_frame(P, d, c, L, kw, t):
    x0, x1, hh = BD
    zf = RZ1 - .012 if P.pos[2] < RZ1 else RZ1 + .012
    LL = L if P.pos[2] < RZ1 else None
    colf = (226, 220, 206) if P.pos[2] < RZ1 else (40, 36, 34)
    for pts in ([(x0 - .07, 0, zf), (x0, 0, zf), (x0, hh, zf), (x0 - .07, hh, zf)], [(x1, 0, zf), (x1 + .07, 0, zf), (x1 + .07, hh + .07, zf), (x1, hh + .07, zf)],
                [(x0 - .07, hh, zf), (x1 + .07, hh, zf), (x1 + .07, hh + .07, zf), (x0 - .07, hh + .07, zf)]):
        _q(P, d, c, LL, pts, colf, w=1.2)


def _bathroom(P, d, c, kw, t, cast):
    Lb = lightb(kw)
    _grid(P, d, c, Lb, (200, 204, 206), "y", 0, RX0, BX1, RZ1, BZ1, 6, 8, pat=lambda u, v: (200, 204, 206) if (int((u + 9) / .3) + int((v + 9) / .3)) % 2 else (176, 180, 184))
    _grid(P, d, c, Lb, (214, 214, 206), "y", CEIL, RX0, BX1, RZ1, BZ1, 3, 3)
    _grid(P, d, c, Lb, (210, 214, 210), "z", BZ1, RX0, BX1, 0, CEIL, 6, 6)
    _grid(P, d, c, Lb, (210, 214, 210), "x", RX0, RZ1, BZ1, 0, CEIL, 6, 6)
    _grid(P, d, c, Lb, (210, 214, 210), "x", BX1, RZ1, BZ1, 0, CEIL, 6, 6)
    if P.pos[2] > RZ1:
        _grid(P, d, c, Lb, (40, 36, 34), "z", RZ1 + .005, RX0, BX1, 0, CEIL, 6, 6, holes=[(BD[0], BD[1], 0, BD[2])])
    its = [(P.depth(-1.25, .3, 8.25), lambda: _box(P, d, c, Lb, RX0, 0, 7.9, BX1, .55, BZ1, (226, 228, 230), w=1.2)),   # tub
           (P.depth(-.55, .4, 7.0), lambda: _box(P, d, c, Lb, -.8, 0, 6.75, BX1, .85, 7.3, (220, 222, 224), w=1.2))]     # sink
    # the shower curtain over the tub, pulled shut
    its.append((P.depth(-1.25, 1.2, 7.88), lambda: _q(P, d, c, Lb, [(RX0, .5, 7.88), (BX1, .5, 7.88), (BX1, 2.05, 7.88), (RX0, 2.05, 7.88)], (200, 214, 214), w=1.2)))
    _draw_cast(P, d, c, cast, its)
    # the little green night light
    _pt(P, d, c, (-.32, .4, 7.0), .02, (140, 255, 160))


# ------------------------------------------------------------------ room 7 (mirror of room 6: x -> -4.4 - x)
def _m(x):
    return -4.4 - x


def _room7(P, d, c, kw, t, cast):
    L = light7(kw)
    sil = (20, 24, 34)
    frost = lambda cc: mix(cc, (200, 216, 236), .45)
    _grid(P, d, c, L, frost(CARPET), "y", 0, R7X0, RX0 - WT, 0, RZ1, 28, 36, pat=lambda u, v: frost(_carpet(u, v)))
    _grid(P, d, c, L, frost(CEILC), "y", CEIL, R7X0, RX0 - WT, 0, RZ1, 8, 10)
    _grid(P, d, c, L, frost(WALL), "z", RZ1, R7X0, RX0 - WT, 0, CEIL, 12, 6, pat=lambda u, v: frost(_wallpat(u, v)))
    _grid(P, d, c, L, frost(WALL), "x", R7X0, 0, RZ1, 0, CEIL, 14, 6, pat=lambda u, v: frost(_wallpat(u, v)))
    if P.pos[0] < RX0 - WT:
        _grid(P, d, c, L, frost(WALL), "x", RX0 - WT, 0, RZ1, 0, CEIL, 14, 6, holes=[(CD[0], CD[1], 0, CD[2])], pat=lambda u, v: frost(_wallpat(u, v)))
    wx0, wx1 = sorted((_m(FWIN[0]), _m(FWIN[1])))
    if P.pos[2] > 0:
        _grid(P, d, c, L, frost(WALL), "z", 0, R7X0, RX0 - WT, 0, CEIL, 12, 6, holes=[(wx0, wx1, FWIN[2], FWIN[3])], pat=lambda u, v: frost(_wallpat(u, v)))
        # outside through the open window: the storm
        q = [(wx0, FWIN[2], 0), (wx1, FWIN[2], 0), (wx1, FWIN[3], 0), (wx0, FWIN[3], 0)]
        if all(P.depth(*p) > .06 for p in q):
            sp = [P.p(*p) for p in q]
            poly(d, c, sp, (52, 58, 80), w=0)
            glow(d, c, sp, col=(255, 90, 70), alpha=.08)
            _snowfall(P, d, c, t, kw, n=90, box=(wx0 - 3, wx1 + 3, -6, -.1))
        half = (wx0 + wx1) / 2
        _q(P, d, c, L, [(wx0, FWIN[2], .01), (half, FWIN[2], .01), (half, FWIN[3], .01), (wx0, FWIN[3], .01)], (60, 66, 86), w=1.2)  # the pane slid aside
        fl = math.sin(t * 5.3) * .12
        _q(P, d, c, L, [(wx1 + .2, FWIN[3] + .2, .08), (wx1 - .1, FWIN[3] + .2, .08), (wx1 - .2 + fl, FWIN[2], .3 + fl), (wx1 + .2, FWIN[2] - .3, .12)], frost((120, 96, 60)), w=1.2)
    # snow blown in over the carpet from the window, a drift along the wall
    dr = kw.get("drift", 1.0)
    for i in range(34):
        x = wx0 + _h(i, 41) * (wx1 - wx0 + 1.2) - .6
        z = .05 + (_h(i, 42) ** 1.7) * 3.6 * dr
        r = .18 + .25 * _h(i, 43) * (1 - z / 4)
        q = [(x + math.cos(a) * r, .012 + .02 * (1 - z / 4), z + math.sin(a) * r * .7) for a in [j * math.pi / 6 for j in range(12)]]
        if all(P.depth(*p) > .05 for p in q):
            poly(d, c, [P.p(*p) for p in q], L.tone(SNOW, x, .05, z), w=0)
    # the two beds (mirrored), stripped and frosted
    its = []
    for bed in (BED_A, BED_B):
        bx0, bx1 = sorted((_m(bed[0]), _m(bed[1])))
        def go(bx0=bx0, bx1=bx1, bed=bed):
            _box(P, d, c, L, bx0, 0, bed[2], bx1, .32, bed[3], (60, 50, 48), w=1.4)
            _box(P, d, c, L, bx0 + .01, .32, bed[2] + .01, bx1 - .01, MT, bed[3] - .01, frost((200, 198, 190)), w=1.2)
            _box(P, d, c, L, bx0, 0, bed[2] - .04, bx0 + .06, 1.15, bed[3] + .04, frost(WOOD), w=1.4)
        its.append((P.depth((bx0 + bx1) / 2, .4, (bed[2] + bed[3]) / 2), go))
    dx0, dx1 = sorted((_m(DRESS[0]), _m(DRESS[1])))
    its.append((P.depth((dx0 + dx1) / 2, .4, 1.7), lambda: _box(P, d, c, L, dx0, 0, DRESS[2], dx1, .78, DRESS[3], frost(WOOD), w=1.4)))
    # room 7's own connecting door, open against its wall (swung into room 7)
    def door7():
        z0, z1, hh = CD
        ang = math.radians(92)
        wid = z1 - z0
        dxx, dzz = -math.sin(ang) * wid, -math.cos(ang) * wid
        q = [(RX0 - WT - .01, 0, z1), (RX0 - WT - .01 + dxx, 0, z1 + dzz), (RX0 - WT - .01 + dxx, hh, z1 + dzz), (RX0 - WT - .01, hh, z1)]
        _q(P, d, c, L, q, frost((160, 120, 86)), w=1.4)
    its.append((P.depth(RX0 - WT - .4, 1.0, CD[1]), door7))
    # the gap under room 6's door: a thin line of warm light
    if P.pos[0] < RX0 - WT and kw.get("cdoor", 0.0) < .002:
        q = [(RX0 - WT - .005, 0, CD[0]), (RX0 - WT - .005, 0, CD[1]), (RX0 - WT - .005, .025, CD[1]), (RX0 - WT - .005, .025, CD[0])]
        its.append((P.depth(RX0 - WT, .01, 4.17) + 50, lambda: _q(P, d, c, None, q, (255, 214, 150), w=0)))
        # the door leaf itself seen from room 7 (closed, inside the opening)
        q2 = [(RX0 - WT / 2, .025, CD[0]), (RX0 - WT / 2, .025, CD[1]), (RX0 - WT / 2, CD[2], CD[1]), (RX0 - WT / 2, CD[2], CD[0])]
        its.append((P.depth(RX0 - WT / 2, 1.0, 4.17) + 49, lambda: _q(P, d, c, L, q2, frost((150, 112, 80)), w=1.4)))
    _draw_cast(P, d, c, cast, its)


# ------------------------------------------------------------------ the set
def motel(d, c, t=0.0, _cast=(), **kw):
    P = mcam(kw)
    lt = _lt()
    L = light6(kw)
    cast_o = [q for q in _cast if q[2] < 0]
    cast_7 = [q for q in _cast if q[2] >= 0 and q[0] < RX0 - .02]
    cast_b = [q for q in _cast if q[2] > RZ1 + .02 and q[0] >= RX0 - .02]
    cast_6 = [q for q in _cast if 0 <= q[2] <= RZ1 + .02 and q[0] >= RX0 - .02]
    ex, ey, ez = P.pos
    base = (4, 4, 8)
    if ez >= 0 and ex < RX0 - WT:
        base = light7(kw).tone(mix(CARPET, (200, 216, 236), .45), ex, 0, ez)
    elif 0 <= ez <= RZ1:
        base = L.tone(CARPET, ex, 0, ez)
    rect(d, c, -900, -900, W + 900, H + 900, fill=base, w=0)   # a very low camera: the carpet right under the lens
    if ez < 0:  # outside
        _outside(P, d, c, kw, t, cast_o, mid=lambda: _facade(P, d, c, kw, t))
        _snowfall(P, d, c, t, kw)
    elif ex < RX0 - WT:  # in room 7
        _room7(P, d, c, kw, t, cast_7)
        if kw.get("cdoor", 0.0) > .002:
            layer, ld = _sub(d)
            _room6(P, ld, c, L, kw, t, lt, cast_6, through=True)
            z0, z1, hh = CD
            _mask_paste(d, c, P, [(RX0 - WT, 0, z0), (RX0 - WT, 0, z1), (RX0 - WT, hh, z1), (RX0 - WT, hh, z0)], layer)
    elif ez > RZ1:  # in the bathroom, looking out through the crack
        layer, ld = _sub(d)
        _room6(P, ld, c, L, kw, t, lt, [(x, y, z, (lambda fn=fn: fn._draw(ld)) if hasattr(fn, "_draw") else fn) for x, y, z, fn in cast_6], through=True)
        x0, x1, hh = BD
        _bathroom(P, d, c, kw, t, cast_b)
        _mask_paste(d, c, P, [(x0, 0, RZ1), (x1, 0, RZ1), (x1, hh, RZ1), (x0, hh, RZ1)], layer)
        _bath_frame(P, d, c, L, kw, t)
        _bath_door(P, d, c, lightb(kw), kw, t, lt)
    else:
        _room6(P, d, c, L, kw, t, lt, cast_6, cast_7=cast_7, cast_b=cast_b)
    pp = kw.get("phone_pov")
    if pp:
        phone_body(d, c, pp.get("x", 360), pp.get("y", 700), pp.get("s", 1.0), t)


def _room6(P, d, c, L, kw, t, lt, cast, through=False, cast_7=(), cast_b=()):
    ex, ey, ez = P.pos
    to = d if through else None
    # what shows through the holes: outside (window), room 7 (open connecting door / the gap under it), bathroom (the crack)
    fw = [(FWIN[0], FWIN[2], 0), (FWIN[1], FWIN[2], 0), (FWIN[1], FWIN[3], 0), (FWIN[0], FWIN[3], 0)]
    if ez > 0 and any(P.depth(*q) > .06 for q in fw):
        layer, ld = _sub(d)
        _outside(P, ld, c, kw, t, [])
        _facade_far(P, ld, c, kw, t)
        _snowfall(P, ld, c, t, kw, box=(FWIN[0] - 6, FWIN[1] + 6, -14, -.2))
        _mask_paste(d, c, P, fw, layer)
    z0, z1, hh = CD
    if ex > RX0:
        top = hh if kw.get("cdoor", 0.0) > .001 else .022
        hole = [(RX0, 0, z0), (RX0, 0, z1), (RX0, top, z1), (RX0, top, z0)]
        if any(P.depth(*q) > .06 for q in hole):
            layer, ld = _sub(d)
            c7 = [(x, y, z, (lambda fn=fn: fn._draw(ld)) if hasattr(fn, "_draw") else fn) for x, y, z, fn in cast_7]
            _room7(P, ld, c, kw, t, c7)
            _mask_paste(d, c, P, hole, layer)
    bx0, bx1, bh = BD
    if ez < RZ1:
        hole = [(bx0, 0, RZ1), (bx1, 0, RZ1), (bx1, bh, RZ1), (bx0, bh, RZ1)]
        if any(P.depth(*q) > .06 for q in hole):
            layer, ld = _sub(d)
            cb = [(x, y, z, (lambda fn=fn: fn._draw(ld)) if hasattr(fn, "_draw") else fn) for x, y, z, fn in cast_b]
            _bathroom(P, ld, c, kw, t, cb)
            _mask_paste(d, c, P, hole, layer)
    _shell6(P, d, c, L, kw, t)
    if ez > 0:
        _window6(P, d, c, L, kw, t)
        _entry_door(P, d, c, L, kw, t)
    _art(P, d, c, L, kw, t)
    if ez < RZ1:
        _bath_frame(P, d, c, L, kw, t)
    if ex > RX0:
        _cd_frame(P, d, c, L, kw, t)
    _floor_frost(P, d, c, L, kw, t)
    _note(P, d, c, L, kw, t)
    _slidephone(P, d, c, L, kw, t)
    its = _beds(P, d, c, L, kw, t, lt)
    its.append((P.depth(-1.96, .5, 1.7), lambda: _dresser(P, d, c, L, kw, t)))
    its.append((P.depth(1.96, .4, 2.95), lambda: _nightstand(P, d, c, L, kw, t)))
    its.append((P.depth(-.3, .2, .62), lambda: _suitcase(P, d, c, L, kw, t)))
    if ez < RZ1:
        bang = math.radians(100 * kw.get("bdoor", .2))
        its.append((P.depth(bx0 + math.cos(bang) * .4, 1.0, RZ1 + math.sin(bang) * .4) - (0 if ez < RZ1 else 0), lambda: _bath_door(P, d, c, L, kw, t, lt)))
    if ex > RX0:
        cang = math.radians(95 * kw.get("cdoor", 0.0))
        its.append((P.depth(RX0 + math.sin(cang) * .42, 1.0, z1 - math.cos(cang) * .42) + (0 if kw.get("cdoor", 0.0) > .02 else 30),
                    lambda: _cd_leaf(P, d, c, L, kw, t, lt)))
    c6 = [(x, y, z, (lambda fn=fn: fn._draw(d)) if (to is not None and hasattr(fn, "_draw")) else fn) for x, y, z, fn in cast]
    _draw_cast(P, d, c, c6, its)


def _facade_far(P, d, c, kw, t):
    """From inside room 6 only the canopy posts and the lot show through the window (the facade itself is behind us)."""
    L = lighto(kw)
    _q(P, d, c, L, [(-16, 2.6, -2.0), (12, 2.6, -2.0), (12, 2.45, -2.0), (-16, 2.45, -2.0)], (100, 66, 50), w=1.2)
    for px in (-2.2, 2.2, 6.6):
        _box(P, d, c, L, px - .06, 0, -1.95, px + .06, 2.45, -1.83, (230, 226, 216), w=1.2)


def phone_body(d, c, x, y, s, t):
    """The phone held up in front of Nico (first person): its dark frame; the shot's inset fills the screen; his hands are
    drawn over it by the actor `pov_hands`. Screen rect = (x-118s, y-236s, x+118s, y+236s)."""
    rrect(d, c, x - 132 * s, y - 256 * s, x + 132 * s, y + 256 * s, 30 * s, fill=(24, 26, 32), w=5 * s)
    rrect(d, c, x - 120 * s, y - 240 * s, x + 120 * s, y + 240 * s, 18 * s, fill=(8, 8, 12), w=0)


# ------------------------------------------------------------------ the note in his hands
def _scrawl(img, text, box, px):
    """Shaky handwriting: every letter drawn on its own with its own tilt, size and height, in a thin uneven pen, the line
    sloping down, a few letters retraced."""
    from PIL import ImageFont
    import random
    rnd = random.Random(36)
    f_path = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"  # installed on the render runner (fonts-dejavu-core)
    x0, y0, x1, y1 = box
    words = text.split()
    lines, cur = [], ""
    for w_ in words:
        if len((cur + " " + w_).strip()) > 9 and cur:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    lh = (y1 - y0) / max(1, len(lines))
    for li, ln in enumerate(lines):
        x = x0 + (x1 - x0) * .06 + rnd.uniform(0, px * .3)
        ybase = y0 + lh * (li + .55)
        for ci, ch_ in enumerate(ln):
            if ch_ == " ":
                x += px * .45
                continue
            sz = int(px * rnd.uniform(.82, 1.12))
            fnt = ImageFont.truetype(f_path, sz)
            tile = Image.new("L", (sz * 2, sz * 2), 0)
            td = ImageDraw.Draw(tile)
            for dx_, dy_ in ((0, 0), (rnd.uniform(-1.5, 1.5), rnd.uniform(-1.5, 1.5))):   # pen went over it twice
                td.text((sz * .5 + dx_, sz * .3 + dy_), ch_, font=fnt, fill=255)
            tile = tile.rotate(rnd.uniform(-16, 16), resample=Image.BICUBIC)
            yy = ybase + ci * px * .035 + rnd.uniform(-px * .1, px * .1) - sz
            img.paste(Image.new("RGB", tile.size, (36, 34, 56)), (int(x - sz * .5), int(yy)), tile)
            x += fnt.getlength(ch_) * rnd.uniform(.92, 1.15)


def mnote(d, c, t=0.0, k=1.0, text="is he asleep?", shake=1.0, **kw):
    from .sets_gran import hand_text
    # background: the dim carpet, out of focus
    rect(d, c, -900, -900, W + 900, H + 900, fill=(34, 42, 50), w=0)
    for i in range(40):
        x, y = _h(i, 1) * 720, _h(i, 2) * 1280
        glow(d, c, circle=(x, y, 60 + 60 * _h(i, 3)), col=(70, 40, 46) if i % 3 == 0 else (50, 62, 72), alpha=.35, blur=30)
    jx = math.sin(t * 23) * 2.5 * shake
    jy = math.cos(t * 19) * 2 * shake
    cx, cy = 360 + jx, 620 + jy
    w_, h_ = 540, 470 * (.55 + .45 * ease(k))
    rot = -3
    img = d._image
    ss = c.ss
    pw, ph = int(w_ * ss), int(h_ * ss)
    paper = Image.new("RGB", (pw, ph), (244, 240, 226))
    pd = ImageDraw.Draw(paper)
    for j in range(1, 9):  # ruled lines + the fold across the middle
        yy = int(ph * (.2 + j * .09))
        pd.line([(0, yy), (pw, yy)], fill=(196, 210, 226), width=max(1, int(1.5 * ss)))
    pd.line([(0, ph // 2), (pw, ph // 2)], fill=(210, 204, 186), width=int(2 * ss))
    hand_text(paper, "PINECREST MOTEL", (int(pw * .1), int(ph * .03), int(pw * .9), int(ph * .16)), color=(60, 110, 90), px=int(32 * ss), shear=0.0)
    if k > .6:
        _scrawl(paper, text, (int(pw * .06), int(ph * .28), int(pw * .94), int(ph * .84)), int(74 * ss))
    paper = paper.rotate(rot, expand=True, resample=Image.BICUBIC, fillcolor=(0, 0, 0))
    m = Image.new("L", (pw, ph), 255).rotate(rot, expand=True, resample=Image.BICUBIC)
    X, Y = c.p(cx, cy)
    img.paste(paper, (int(X - paper.size[0] / 2), int(Y - paper.size[1] / 2)), m)
    X0, Y0 = c.p(cx - w_ / 2, cy - h_ / 2)
    from .chars_motel import holding_hand
    for sg in (-1, 1):
        holding_hand(d, c, (cx - w_ / 2, cy - h_ / 2, cx + w_ / 2, cy + h_ / 2), sg, 1.0, cy + h_ / 2 - 90)


# ------------------------------------------------------------------ first person: looking up from the pillow
def mpov(d, c, t=0.0, robe=None, frozen=None, frost=0.0, grab=0.0, **kw):
    from . import chars_motel as cm
    # the ceiling: popcorn texture, the smoke detector, the dark corner; a slice of pillow at the bottom corners
    rect(d, c, -900, -900, W + 900, H + 900, fill=(150, 146, 136), w=0)
    for i in range(260):
        x, y = _h(i, 51) * 760 - 20, _h(i, 52) * 1300 - 10
        circ(d, c, x, y, 1.5 + 2.5 * _h(i, 53), fill=(132, 128, 120) if i % 2 else (160, 156, 146), w=0)
    glow(d, c, [(-100, -100), (820, -100), (820, 200), (-100, 380)], col=(60, 62, 70), alpha=.5, blur=60)
    ell(d, c, 360, 250, 56, 56, fill=(226, 224, 216), w=3)
    circ(d, c, 360, 250, 20, fill=(200, 198, 190), w=2)
    if (_lt() % 2.0) < .12:
        circ(d, c, 384, 236, 6, fill=(255, 40, 30), w=0)
    if robe:
        cm.robe_face_pov(d, c, t, grab=grab, **robe)
    if frozen:
        cm.frozen_face_pov(d, c, t, grab=max(0.0, grab * 1.3 - .3), **frozen)


def mpov_top(d, c, t=0.0, grab=0.0, frost=0.0, robe=None, frozen=None, lids=None, **kw):
    """Frost over the lens, then his own eyelids: lids = how open his eyes are (0 shut .. 1 wide); they are soft dark
    curved shapes from the top and bottom with a blurred lash line, not a black bar."""
    from . import chars_motel as cm
    if frost > 0:
        cm.lens_frost(d, c, frost, t)
    if lids is not None and lids < .999:
        k = max(0.0, min(1.0, lids))
        img = d._image
        ss = c.ss
        m = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(m)
        gap = k * 760                      # half-height of the open slit, logical px
        cy = 640
        for sg in (-1, 1):
            edge = cy + sg * gap
            pts = []
            for i in range(41):
                x = -60 + i * (W + 120) / 40
                bulge = (1 - ((x - 360) / 420) ** 2) * 70 * min(1.0, k * 3)
                pts.append((x, edge + sg * bulge))
            far = -400 if sg < 0 else H + 400
            poly_pts = pts + [(W + 60, far), (-60, far)]
            md.polygon([c.p(*q) for q in poly_pts], fill=255)
        m = m.filter(ImageFilter.GaussianBlur(14 * ss))
        img.paste((16, 10, 10), (0, 0), m)


SETS = {"motel": (motel, None), "mnote": (mnote, None), "mpov": (mpov, None, mpov_top)}
WORLD = {"motel": mcam}
LIGHTS = {"motel": actor_light}
