"""'We Won't Go' (ep035): Nico's house on a snowy street on the night of January 2nd, inside and out, in one 3D world.

Set `carol` (metres, y up). The house: x -4..4, z 0..7 (z = 0 is the front wall, the street is towards -z), floor 0, ceiling 2.5.
  Front wall: front door (x -2.5..-1.6) with a small window of three panes, a deadbolt `fbolt` 0..1 and the doorbell camera on the
  outside frame (DCAM); the front window (x .2..2.4) with curtains. Right wall (x = 4): two windows (SWINS). Back wall (z = 7): the
  back door (x 1.7..2.6, glass top half, deadbolt `bbolt`) and the kitchen window over the sink. Inside: living room at the front (tree
  in the left corner, couch facing the front window, coffee table, floor lamp), kitchen at the back (counter, sink, fridge, table).
  Outside: porch with two posts and a little roof, the path to the sidewalk, snowy yard, the street, houses across it (Mrs. Alvarez's
  window is lit), the lamp post with the MISSING poster of Mr. Dunn, neighbours on both sides, the side yard the carolers walk round,
  the back yard. The Christmas lights along the front eave are half taken down (`lights_k` = how far they are still up: the rest
  hangs in loops) and the ladder leans on the eave (`ladder` 0/1).
  kw: ex ey ez / tx ty tz (or pitch, yaw) / F, lamp 0..1 (living room lamp), tree 0..1, klamp 0..1 (kitchen light), porch 0..1,
  fbolt / bbolt 0..1, curtain 0..1 (front curtains drawn together), cold 0..1 (the house freezes: frost creeps over every window and the
  light turns blue), wet = [[x, z, yaw], ...] melting snowy boot prints on the floor (k `wet_k` 0..1 = how many show), snow 0..1.
  feed = {"label", "time", "zoom", "zx", "zy", "k", "badge"}: the whole picture becomes the doorbell camera's feed (wide fisheye, cold
  colours, the app's LIVE / REPLAY badge). Put the camera at DCAM for that. count = {"pts": [[x, y, z], ...], "n": k}: numbers popping
  over points (the replay count), poster = {"k"}: the missing poster slides in over the feed.
Set `cbook`: the songbook pressed against the back door's glass from outside, candle-lit, four faces behind it; kw k 0..1 (pressed),
  names = list, ink = index of the fresh name (written last).
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from .sets_gran import _house_box, _pine, _hull, _glowpt, hand_text
from . import props
from . import chars_carol as cc

RX0, RX1, RZ0, RZ1 = -4.0, 4.0, 0.0, 7.0
CEIL = 2.5
EAVE = 2.6
DOOR = (-2.5, -1.6, 2.05)
DWIN = (-2.32, -1.78, 1.55, 1.86)
FWIN = (0.2, 2.4, 0.85, 2.0)
SWINS = ((1.2, 2.4), (4.4, 5.6))
SWY = (0.9, 2.0)
BDOOR = (1.7, 2.6, 2.05)
BGLASS = (1.86, 2.44, 1.22, 1.9)
KWIN = (-1.6, -0.2, 1.1, 1.85)
TREE = (-3.2, 2.6)
COUCH = (1.3, 3.75)
DCAM = (-1.42, 1.3, -0.06)
POST = (2.6, -10.2)
SNOW = (214, 222, 240)
WALL = (222, 210, 186)
WALL_K = (206, 214, 204)
FLOOR = (150, 108, 72)
TILE = (196, 196, 188)
SIDING = (150, 164, 176)
FAIRY = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def ccam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", -6.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 0.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def inside(x, z):
    return RX0 < x < RX1 and RZ0 < z < RZ1


def light_in(kw):
    lamp, tr, kl, cold = kw.get("lamp", 1.0), kw.get("tree", 1.0), kw.get("klamp", 0.0), kw.get("cold", 0.0)
    amb = (.2 + .16 * lamp - .04 * cold, .2 + .13 * lamp, .28 + .08 * lamp + .08 * cold)
    return Lamps(amb, [(2.75, 1.5, 4.0, .75 * lamp * (1 - .4 * cold), (1.15, .92, .64), 2.8),
                       (TREE[0], 1.2, TREE[1], .45 * tr, (1.0, .8, .75), 1.7),
                       (-1.0, 2.3, 5.4, .8 * kl, (1.0, 1.0, .9), 3.0),
                       (0.0, 1.5, 3.0, .12, (.8, .9, 1.1), 5.0)])


def light_out(kw):
    po = kw.get("porch", 1.0)
    return Lamps((.42, .46, .62), [(-2.05, 2.25, -0.35, 1.05 * po, (1.25, 1.0, .7), 3.2), (POST[0], 4.2, POST[1], .7, (1.2, .9, .6), 5.0),
                                   (1.3, 1.4, -.3, .35 * kw.get("lamp", 1.0), (1.2, .95, .65), 2.2)])


def actor_light(kw):
    Li, Lo = light_in(kw), light_out(kw)
    return lambda x, y, z: (Li if inside(x, z) else Lo).mul(x, y, z)


# ------------------------------------------------------------------ outside
def _sky(P, d, c, t):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(20, 24, 48), w=0)
    for i in range(80):
        a = _h(i, 1) * 2 * math.pi
        el = .12 + _h(i, 2) * .9
        q = (P.pos[0] + math.cos(a) * 80, P.pos[1] + el * 60, P.pos[2] + math.sin(a) * 80)
        if P.depth(*q) > 1:
            circ(d, c, *P.p(*q), 1.1 + _h(i, 3), fill=(210, 216, 236), w=0)


def _lamp_post(P, d, c, L, kw):
    x, z = POST
    q = (x, 4.1, z)
    P.seg(d, c, (x, 0, z), (x, 4.15, z), w=max(2.0, P.F * .1 / max(.6, P.depth(x, 2, z))), fill=(30, 30, 36))
    P.seg(d, c, (x, 4.1, z), (x - .5, 4.2, z), w=max(2.0, P.F * .07 / max(.6, P.depth(x, 4, z))), fill=(30, 30, 36))
    if P.depth(x - .5, 4.1, z) > .5:
        sx, sy = P.p(x - .5, 4.05, z)
        rr = P.F * .22 / P.depth(x - .5, 4.05, z)
        glow(d, c, circle=(sx, sy, rr * 5), col=(255, 190, 110), alpha=.3, blur=rr * 2)
        ell(d, c, sx, sy, rr * 1.2, rr * .5, fill=(255, 222, 150), w=1.2)
    # the MISSING poster taped to the post, facing the house (+z)
    pw, ph = .34, .44
    qq = [(x - pw / 2, 1.75, z + .06), (x + pw / 2, 1.75, z + .06), (x + pw / 2, 1.75 - ph, z + .06), (x - pw / 2, 1.75 - ph, z + .06)]
    if all(P.depth(*v) > .1 for v in qq) and P.pos[2] > z:
        sp = [c.p(*P.p(*v)) for v in qq]
        wpx = max(s_[0] for s_ in sp) - min(s_[0] for s_ in sp)
        if wpx > 30:
            from .sets_cinema import _warp_paste
            _warp_paste(d._image, poster_img(int(max(60, min(520, wpx * 1.4)))), sp)
        P.quad(d, c, qq, None if wpx > 30 else L.tone((236, 232, 220), x, 1.5, z), w=1.0)


_PCACHE = {}


def poster_img(pw=300):
    key = int(pw / 20) * 20
    if key in _PCACHE:
        return _PCACHE[key]
    pw = max(60, key)
    phh = int(pw * 1.3)
    img = Image.new("RGB", (pw * 2, phh * 2), (240, 236, 222))
    d = ImageDraw.Draw(img)
    c = Cam(1.0, cx=360, cy=640, ss=1)
    S = pw * 2 / 720.0
    cs = Cam(S, cx=360, cy=640 - (1280 - phh * 2 / S) / 2, ss=1)
    props.fit_text(d, cs, "MISSING", 40, 60, 680, 200, color=(180, 24, 24), max_px=150)
    rect(d, cs, 150, 230, 570, 700, fill=(200, 200, 196), w=4)
    cc.caroler(d, cs, 360, 1060, t=0.0, m="dunn", s=1.8, sing=0.0, candle=None, eyes=.1)
    rect(d, cs, 150, 700, 570, 1400, fill=(240, 236, 222), w=0)
    rect(d, cs, 150, 230, 570, 700, fill=None, w=4)
    props.fit_text(d, cs, "HAROLD DUNN, 71", 40, 730, 680, 820, color=(20, 20, 24), max_px=64)
    props.fit_text(d, cs, "Last seen January 2, 2026", 40, 830, 680, 900, color=(40, 40, 44), max_px=40, bold=False)
    img = img.resize((pw, phh), Image.LANCZOS)
    _PCACHE[key] = img
    return img


def _ladder(P, d, c, L, kw):
    x0 = -0.2
    a, b = (x0, 0.0, -1.0), (x0, EAVE - .05, -.36)
    for sx in (-.24, .24):
        P.seg(d, c, (a[0] + sx, a[1], a[2]), (b[0] + sx, b[1], b[2]), w=max(2.0, P.F * .05 / max(.4, P.depth(x0, 1.2, -.7))), fill=L.tone((190, 190, 196), x0, 1.2, -.7))
    for i in range(1, 8):
        u = i / 8
        y = lerp(a[1], b[1], u)
        z = lerp(a[2], b[2], u)
        P.seg(d, c, (x0 - .24, y, z), (x0 + .24, y, z), w=max(1.5, P.F * .035 / max(.4, P.depth(x0, y, z))), fill=L.tone((170, 170, 176), x0, y, z))


def _posts(P, d, c, L, x):
    _box(P, d, c, L, x - .07, 0, -1.89, x + .07, 2.45, -1.75, (236, 232, 222), w=1.2)


def _eave_lights(P, d, c, t, kw):
    """The string of old big bulbs along the eave: up to x = xs it is still clipped on, the rest hangs in loops to the ladder."""
    k = kw.get("lights_k", 1.0)
    xs = lerp(4.2, -4.2, 1 - k)
    pts, y0, z0 = [], EAVE - .08, -.42
    n = 34
    for j in range(n):
        x = -4.2 + 8.4 * j / (n - 1)
        if x <= xs:
            q = (x, y0, z0)
        else:
            u = (x - xs)
            q = (x, y0 - .35 - .3 * abs(math.sin(u * 2.2)), z0 - .02)
        pts.append(q)
    for a, b in zip(pts, pts[1:]):
        if P.depth(*a) > .2 and P.depth(*b) > .2:
            P.seg(d, c, a, b, w=max(1.0, P.F * .012 / P.depth(*a)), fill=(30, 50, 34))
    for j, q in enumerate(pts):
        _glowpt(P, d, c, q, FAIRY[j % 4], .85, r=.032)


def _outside(P, d, c, kw, t, cast_out, inside_cam):
    L = light_out(kw)
    _sky(P, d, c, t)
    for i, hx in enumerate((-15, -4, 6, 17)):  # houses across the street
        _house_box(P, d, c, L, hx - 3.6, hx + 3.6, -28, -21, 3.1, (104, 110, 134) if i % 2 else (126, 112, 104), (70, 60, 66), wins=2)
    # Mrs. Alvarez's window across the street: lit, her shape in it
    q = (6.0, 1.5, -21.02)
    if P.depth(*q) > 1:
        sx, sy = P.p(*q)
        k = P.F / P.depth(*q) / 200
        ell(d, c, sx - 18 * k, sy + 10 * k, 16 * k, 26 * k, fill=(40, 30, 30), w=0)
        circ(d, c, sx - 18 * k, sy - 22 * k, 11 * k, fill=(40, 30, 30), w=0)
    # ground
    _q(P, d, c, None, [(-80, 0, -80), (80, 0, -80), (80, 0, 80), (-80, 0, 80)], L.tone(SNOW, 0, 0, -5), w=0)
    _q(P, d, c, None, [(-80, .004, -17.5), (80, .004, -17.5), (80, .004, -10.6), (-80, .004, -10.6)], L.tone((74, 78, 96), 0, 0, -14), w=0)
    for zz in (-13.0, -15.2):
        _q(P, d, c, None, [(-80, .006, zz - .22), (80, .006, zz - .22), (80, .006, zz + .22), (-80, .006, zz + .22)], L.tone((62, 66, 82), 0, 0, zz), w=0)
    _q(P, d, c, None, [(-80, .005, -10.6), (80, .005, -10.6), (80, .005, -9.4), (-80, .005, -9.4)], L.tone((168, 174, 194), 0, 0, -10), w=0)
    # the path from the porch to the sidewalk (shovelled), the porch slab
    _q(P, d, c, None, [(-2.55, .006, -9.4), (-1.55, .006, -9.4), (-1.55, .006, -1.9), (-2.55, .006, -1.9)], L.tone((150, 152, 166), -2, 0, -5), w=0)
    _q(P, d, c, None, [(-3.35, .012, -1.95), (-0.55, .012, -1.95), (-0.55, .012, 0), (-3.35, .012, 0)], L.tone((170, 166, 160), -2, 0, -1), w=1.2)
    # footprints in the snow: the carolers' line from the street to the porch, then round the side of the house
    pk = kw.get("prints", 1.0)
    if pk > 0:
        path = [(-2.05, -9.0), (-2.05, -2.2)]
        for i in range(60):
            z = -9.0 + i * .12
            if z > -2.2:
                break
            xx = -2.05 + (.13 if i % 2 else -.13)
            qq = (xx, .014, z)
            if P.depth(*qq) > .4:
                sx, sy = P.p(*qq)
                rr = P.F * .06 / P.depth(*qq)
                ell(d, c, sx, sy, rr, rr * .45, fill=L.tone((170, 178, 204), xx, 0, z), w=0)
    # snow sparkle
    for i in range(160):
        q = (-9 + _h(i, 5) * 19, .01, -1.6 - _h(i, 6) * 7.6)
        if -2.6 < q[0] < -1.5:
            continue
        if P.depth(*q) > .3:
            sx, sy = P.p(*q)
            k = .5 + .5 * math.sin(t * 3 + i)
            circ(d, c, sx, sy, max(.8, P.F * .006 / P.depth(*q)), fill=mix(SNOW, (255, 255, 255), k), w=0)
    items = []
    items.append((P.depth(-12, 1.5, 3.5), lambda: _house_box(P, d, c, L, -16.5, -8.0, -1.0, 8.0, 3.0, (150, 140, 118), (80, 66, 60), wins=3), (-9.0, 3.5)))
    items.append((P.depth(13, 1.5, 3.5), lambda: _house_box(P, d, c, L, 9.0, 17.5, -1.0, 8.0, 3.0, (126, 136, 150), (74, 62, 64), wins=3), (9.0, 3.5)))
    items.append((P.depth(POST[0], 2.0, POST[1]), lambda: _lamp_post(P, d, c, L, kw), POST))
    for x, z, hh in ((-6.0, -11.5, 5.0), (-13.5, -7.0, 6.0), (7.4, -8.0, 4.4), (-6.2, 9.5, 5.5), (6.5, 11.0, 5.0), (11.0, -11.6, 5.2)):
        items.append((P.depth(x, hh / 2, z), lambda x=x, z=z, hh=hh: _pine(P, d, c, L, x, z, hh), (x, z)))
    # side-yard fence (right) and back fence
    for i in range(30):
        z = -1.0 + i * .5
        def fn(z=z):
            _q(P, d, c, L, [(8.5, 0, z - .06), (8.5, 0, z + .06), (8.5, 1.1, z + .06), (8.5, 1.2, z), (8.5, 1.1, z - .06)], (120, 96, 76), w=1.0)
        items.append((P.depth(8.5, .6, z), fn, (8.5, z)))
    if kw.get("ladder", 1):
        items.append((P.depth(-.2, 1.2, -.7), lambda: _ladder(P, d, c, L, kw), (-.2, -.7)))
    for x in (-3.2, -.7):
        items.append((P.depth(x, 1.2, -1.82), lambda x=x: _posts(P, d, c, L, x), (x, -1.82)))
    for x, y, z, fn in cast_out:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97:
                glow(d, c, [P.p(x + math.cos(q) * .3, .012, z + math.sin(q) * .2) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(60, 66, 100), alpha=.35, blur=P.F * .03 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go, (x, z)))
    return items, L


def _win_quad(which):
    """The glass quads of every window / door light of the house, in world coords (for masks and frames)."""
    out = []
    if which in ("front", "all"):
        x0, x1, y0, y1 = FWIN
        out.append(("z", 0.0, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]))
        x0, x1, y0, y1 = DWIN
        out.append(("z", 0.0, [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]))
    if which in ("side", "all"):
        for z0, z1 in SWINS:
            out.append(("x", RX1, [(RX1, SWY[0], z0), (RX1, SWY[0], z1), (RX1, SWY[1], z1), (RX1, SWY[1], z0)]))
    if which in ("back", "all"):
        x0, x1, y0, y1 = BGLASS
        out.append(("z", RZ1, [(x0, y0, RZ1), (x1, y0, RZ1), (x1, y1, RZ1), (x0, y1, RZ1)]))
        x0, x1, y0, y1 = KWIN
        out.append(("z", RZ1, [(x0, y0, RZ1), (x1, y0, RZ1), (x1, y1, RZ1), (x0, y1, RZ1)]))
    return out


def _facade(P, d, c, kw, t, interior_layer):
    L = light_out(kw)
    px, py, pz = P.pos
    sid = lambda u, v: shade(SIDING, .94 + .07 * (int(v / .2) % 2))
    # walls that face the camera (outside faces), with holes for the glass
    if pz < 0:
        _grid(P, d, c, L, SIDING, "z", 0, RX0, RX1, 0, EAVE, 16, 10,
              holes=[(FWIN[0], FWIN[1], FWIN[2], FWIN[3]), (DOOR[0], DOOR[1], 0, DOOR[2])], pat=sid, w=0)
    if px > RX1:
        _grid(P, d, c, L, SIDING, "x", RX1, 0, RZ1, 0, EAVE, 12, 10, holes=[(z0, z1, SWY[0], SWY[1]) for z0, z1 in SWINS], pat=sid, w=0)
    if px < RX0:
        _grid(P, d, c, L, SIDING, "x", RX0, 0, RZ1, 0, EAVE, 12, 10, pat=sid, w=0)
    if pz > RZ1:
        _grid(P, d, c, L, SIDING, "z", RZ1, RX0, RX1, 0, EAVE, 16, 10, holes=[(BDOOR[0], BDOOR[1], 0, BDOOR[2]), (KWIN[0], KWIN[1], KWIN[2], KWIN[3])], pat=sid, w=0)
    # the lit rooms through the glass
    if interior_layer is not None:
        m = Image.new("L", d._image.size, 0)
        md = ImageDraw.Draw(m)
        for axis, pos, q in _win_quad("all"):
            facing = (pz < pos) if (axis == "z" and pos == 0.0) else (pz > pos) if axis == "z" else (px > pos)
            if facing and all(P.depth(*v) > .06 for v in q):
                md.polygon([c.p(*P.p(*v)) for v in q], fill=255)
        d._image.paste(interior_layer, (0, 0), m)
        d = ImageDraw.Draw(d._image)
    # glass sheen + frames
    _frames(P, d, c, L, kw, outside=True)
    if pz < 0:
        _front_door_out(P, d, c, L, kw, t)
    if pz > RZ1:
        a, b, hh = BDOOR
        _q(P, d, c, L, [(a, 0, RZ1 + .02), (b, 0, RZ1 + .02), (b, hh, RZ1 + .02), (a, hh, RZ1 + .02)], (226, 226, 220), w=1.6)
        x0, x1, y0, y1 = BGLASS
        P.quad(d, c, [(x0, y0, RZ1 + .025), (x1, y0, RZ1 + .025), (x1, y1, RZ1 + .025), (x0, y1, RZ1 + .025)], None, w=1.2)
    # roof: gable along x, ridge over z = 3.5
    ridge = EAVE + 1.7
    for zz, zr in ((-.45, 3.5), (RZ1 + .45, 3.5)):
        _q(P, d, c, L, [(RX0 - .3, EAVE - .1, zz), (RX1 + .3, EAVE - .1, zz), (RX1 + .3, ridge, zr), (RX0 - .3, ridge, zr)], (84, 72, 76), w=1.4)
    _q(P, d, c, L, [(RX0 - .3, EAVE - .05, -.5), (RX1 + .3, EAVE - .05, -.5), (RX1 + .3, EAVE + .25, -.12), (RX0 - .3, EAVE + .25, -.12)], (232, 236, 248), w=1.0)
    _q(P, d, c, L, [(RX0 - .3, ridge - .45, 2.7), (RX1 + .3, ridge - .45, 2.7), (RX1 + .3, ridge, 3.5), (RX0 - .3, ridge, 3.5)], (232, 236, 248), w=1.0)
    for sx in (RX0, RX1):  # gable ends
        if (px - sx) * (1 if sx > 0 else -1) > 0:
            _q(P, d, c, L, [(sx, EAVE, -.0), (sx, EAVE, RZ1), (sx, ridge - .05, 3.5)], shade(SIDING, .9), w=1.4)
    # porch roof
    _q(P, d, c, L, [(-3.35, 2.45, -1.95), (-0.55, 2.45, -1.95), (-0.55, 2.62, 0), (-3.35, 2.62, 0)], (80, 70, 74), w=1.4)
    _q(P, d, c, L, [(-3.35, 2.45, -1.95), (-0.55, 2.45, -1.95), (-0.55, 2.52, -1.95), (-3.35, 2.52, -1.95)], (232, 236, 248), w=1.0)
    _eave_lights(P, d, c, t, kw)
    # porch light beside the door
    po = kw.get("porch", 1.0)
    q = (-2.75, 1.85, -.08)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        rr = P.F * .06 / P.depth(*q)
        _box(P, d, c, L, -2.82, 1.74, -.12, -2.68, 1.96, -.02, (40, 40, 44), w=1.2)
        ell(d, c, sx, sy, rr * .6, rr * .9, fill=mix((90, 90, 80), (255, 230, 170), po), w=1.2)
        if po > 0:
            glow(d, c, circle=(sx, sy, rr * 7), col=(255, 220, 160), alpha=.3 * po, blur=rr * 3)


def _frames(P, d, c, L, kw, outside=False):
    """Window frames, muntins, sills and the glass sheen (+ frost when the house is freezing)."""
    cold = kw.get("cold", 0.0)
    off = -.015 if outside else .015
    for axis, pos, q in _win_quad("all"):
        if axis == "z":
            sgn = -1 if pos == 0.0 else 1
            zf = pos + (sgn * .015 if outside else -sgn * .015)
            x0, x1 = q[0][0], q[1][0]
            y0, y1 = q[0][1], q[2][1]
            if outside and (P.pos[2] - pos) * sgn < 0 or (not outside and (P.pos[2] - pos) * sgn > 0):
                continue
            if (x1 - x0) < .7:  # the small door lights: no frame of their own
                _frost(P, d, c, [(x0, y0, zf), (x1, y0, zf), (x1, y1, zf), (x0, y1, zf)], cold, zf)
                continue
            bars = [(x0 - .07, x1 + .07, y0 - .07, y0), (x0 - .07, x1 + .07, y1, y1 + .07), (x0 - .07, x0, y0, y1), (x1, x1 + .07, y0, y1),
                    ((x0 + x1) / 2 - .025, (x0 + x1) / 2 + .025, y0, y1), (x0, x1, (y0 + y1) / 2 - .02, (y0 + y1) / 2 + .02)]
            if all(P.depth(*v) > .05 for v in q):
                glow(d, c, [P.p(v[0], v[1], zf) for v in q], col=(170, 190, 220), alpha=.06)
            _frost(P, d, c, [(x0, y0, zf), (x1, y0, zf), (x1, y1, zf), (x0, y1, zf)], cold, zf)
            for a_, b_, g, k in bars:
                _q(P, d, c, L, [(a_, g, zf), (b_, g, zf), (b_, k, zf), (a_, k, zf)], (240, 238, 230), w=1.1)
            if outside and pos == 0.0:
                _box(P, d, c, L, x0 - .1, y0 - .1, -.14, x1 + .1, y0 - .04, 0, (236, 240, 250), w=1.0)
        else:
            if outside and P.pos[0] < pos or (not outside and P.pos[0] > pos):
                continue
            xf = pos + (.015 if outside else -.015)
            z0, z1 = q[0][2], q[1][2]
            y0, y1 = q[0][1], q[2][1]
            if all(P.depth(*v) > .05 for v in q):
                glow(d, c, [P.p(xf, v[1], v[2]) for v in q], col=(170, 190, 220), alpha=.06)
            _frost(P, d, c, [(xf, y0, z0), (xf, y0, z1), (xf, y1, z1), (xf, y1, z0)], cold, xf)
            for a_, b_, g, k in ((z0 - .07, z1 + .07, y0 - .07, y0), (z0 - .07, z1 + .07, y1, y1 + .07), (z0 - .07, z0, y0, y1), (z1, z1 + .07, y0, y1),
                                 ((z0 + z1) / 2 - .025, (z0 + z1) / 2 + .025, y0, y1), (z0, z1, (y0 + y1) / 2 - .02, (y0 + y1) / 2 + .02)):
                _q(P, d, c, L, [(xf, g, a_), (xf, g, b_), (xf, k, b_), (xf, k, a_)], (240, 238, 230), w=1.1)


def _frost(P, d, c, q, k, _pos):
    """Frost growing in from the edges of a pane (k 0..1): a white rim with feathery crystals."""
    if k <= 0.01 or not all(P.depth(*v) > .06 for v in q):
        return
    sp = [P.p(*v) for v in q]
    cx = sum(s_[0] for s_ in sp) / 4
    cy = sum(s_[1] for s_ in sp) / 4
    inner = [(cx + (s_[0] - cx) * (1 - .55 * k), cy + (s_[1] - cy) * (1 - .55 * k)) for s_ in sp]
    img = d._image
    m = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(m)
    md.polygon([c.p(*s_) for s_ in sp], fill=int(200 * min(1.0, k * 1.4)))
    md.polygon([c.p(*s_) for s_ in inner], fill=0)
    m = m.filter(ImageFilter.GaussianBlur(c.s(8)))
    img.paste((228, 236, 248), (0, 0), m)
    for j in range(int(18 * k)):  # crystals reaching in from the rim
        e = j % 4
        u = _h(j, 11)
        a, b = sp[e], sp[(e + 1) % 4]
        bx, by = lerp(a[0], b[0], u), lerp(a[1], b[1], u)
        ln = (.25 + .5 * _h(j, 12)) * k
        ex, ey = lerp(bx, cx, ln * .8), lerp(by, cy, ln * .8)
        line(d, c, [(bx, by), (ex, ey)], w=1.4, fill=(240, 246, 255))
        for f_ in (.4, .7):
            mx, my = lerp(bx, ex, f_), lerp(by, ey, f_)
            dx, dy = (ex - bx) * .18, (ey - by) * .18
            line(d, c, [(mx, my), (mx - dy + dx, my + dx + dy)], w=1.0, fill=(236, 242, 252))
            line(d, c, [(mx, my), (mx + dy + dx, my - dx + dy)], w=1.0, fill=(236, 242, 252))


def _frame4(P, d, c, L, a, b, hh, z, col, w=1.4, axis="z"):
    """A door frame as four strips round the opening (never a filled rectangle over the glass)."""
    for q in ([(a - .08, 0, z), (a, 0, z), (a, hh + .08, z), (a - .08, hh + .08, z)], [(b, 0, z), (b + .08, 0, z), (b + .08, hh + .08, z), (b, hh + .08, z)],
              [(a - .08, hh, z), (b + .08, hh, z), (b + .08, hh + .08, z), (a - .08, hh + .08, z)]):
        _q(P, d, c, L, q, col, w=w)


def _front_door_out(P, d, c, L, kw, t):
    a, b, hh = DOOR
    _frame4(P, d, c, L, a, b, hh, -.01, (236, 232, 222))
    x0, x1, y0, y1 = DWIN
    # the door leaf with its window hole
    for q in ([(a, 0, -.02), (b, 0, -.02), (b, y0, -.02), (a, y0, -.02)], [(a, y1, -.02), (b, y1, -.02), (b, hh, -.02), (a, hh, -.02)],
              [(a, y0, -.02), (x0, y0, -.02), (x0, y1, -.02), (a, y1, -.02)], [(x1, y0, -.02), (b, y0, -.02), (b, y1, -.02), (x1, y1, -.02)]):
        _q(P, d, c, L, q, (130, 40, 40), w=0)
    P.quad(d, c, [(a, 0, -.02), (b, 0, -.02), (b, hh, -.02), (a, hh, -.02)], None, w=1.6)
    for i in (1, 2):
        xx = x0 + (x1 - x0) * i / 3
        P.seg(d, c, (xx, y0, -.022), (xx, y1, -.022), w=1.6, fill=(236, 232, 222))
    P.quad(d, c, [(x0, y0, -.021), (x1, y0, -.021), (x1, y1, -.021), (x0, y1, -.021)], None, w=1.4)
    for y0_, y1_ in ((.2, .85), (.98, 1.42)):
        _q(P, d, c, L, [(a + .1, y0_, -.025), (b - .1, y0_, -.025), (b - .1, y1_, -.025), (a + .1, y1_, -.025)], (116, 34, 36), w=1.0)
    for q, r in (((-1.72, 1.0, -.03), .028), ((-1.72, 1.18, -.03), .022)):
        if P.depth(*q) > .1:
            circ(d, c, *P.p(*q), max(1.5, P.F * r / P.depth(*q)), fill=(206, 176, 90), w=1.0)
    # wreath
    q = (-2.05, 1.25, -.05)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        r = P.F * .17 / P.depth(*q)
        circ(d, c, sx, sy, r, fill=(40, 90, 56), w=1.4)
        circ(d, c, sx, sy, r * .5, fill=(130, 40, 40), w=1.2)
        for j in range(8):
            a_ = j * math.pi / 4
            circ(d, c, sx + math.cos(a_) * r * .75, sy + math.sin(a_) * r * .75, r * .12, fill=(200, 40, 40), w=0)
        poly(d, c, [(sx, sy + r * .8), (sx - r * .35, sy + r * 1.5), (sx + r * .35, sy + r * 1.5)], (200, 40, 40), w=1.0)
    # doorbell camera on the frame
    _box(P, d, c, L, DCAM[0] - .03, 1.18, -.05, DCAM[0] + .03, 1.38, -.01, (30, 30, 34), w=1.0)
    q = (DCAM[0], DCAM[1], -.052)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        r = max(1.5, P.F * .018 / P.depth(*q))
        circ(d, c, sx, sy, r, fill=(12, 12, 16), w=1.0)
        circ(d, c, sx, sy + r * 3.2, r * .8, fill=(80, 200, 255), w=0)


# ------------------------------------------------------------------ inside
def _shell(P, d, c, L, kw, t):
    def fl(u, v):
        if v > 5.6:
            return shade(TILE, .95 + .08 * ((int((u + 9) / .4) + int(v / .4)) % 2))
        return shade(FLOOR, .9 + .14 * _h(int((u + 9) / .16), 2))

    def wl(u, v):
        return WALL if v < .02 or True else WALL
    _grid(P, d, c, L, FLOOR, "y", 0, RX0, RX1, RZ0, RZ1, 22, 22, pat=fl)
    _grid(P, d, c, L, (226, 220, 208), "y", CEIL, RX0, RX1, RZ0, RZ1, 18, 18)
    px, pz = P.pos[0], P.pos[2]
    hz = [(FWIN[0], FWIN[1], FWIN[2], FWIN[3]), (DOOR[0], DOOR[1], 0, DOOR[2])]
    _grid(P, d, c, L, WALL, "z", 0, RX0, RX1, 0, CEIL, 24, 8, holes=hz)
    _grid(P, d, c, L, WALL_K, "z", RZ1, RX0, RX1, 0, CEIL, 24, 8, holes=[(BDOOR[0], BDOOR[1], 0, BDOOR[2]), (KWIN[0], KWIN[1], KWIN[2], KWIN[3])])
    _grid(P, d, c, L, WALL, "x", RX1, RZ0, RZ1, 0, CEIL, 22, 8, holes=[(z0, z1, SWY[0], SWY[1]) for z0, z1 in SWINS])
    _grid(P, d, c, L, WALL, "x", RX0, RZ0, RZ1, 0, CEIL, 22, 8)
    col = (120, 96, 74)
    for a, b in (((RX0, 0, RZ1), (RX1, 0, RZ1)), ((RX0, 0, 0), (RX0, 0, RZ1)), ((RX1, 0, 0), (RX1, 0, RZ1)), ((RX0, 0, 0), (RX1, 0, 0)),
                 ((RX0, CEIL, RZ1), (RX1, CEIL, RZ1)), ((RX0, CEIL, 0), (RX0, CEIL, RZ1)), ((RX1, CEIL, 0), (RX1, CEIL, RZ1)), ((RX0, CEIL, 0), (RX1, CEIL, 0)),
                 ((RX0, 0, 0), (RX0, CEIL, 0)), ((RX1, 0, 0), (RX1, CEIL, 0)), ((RX0, 0, RZ1), (RX0, CEIL, RZ1)), ((RX1, 0, RZ1), (RX1, CEIL, RZ1))):
        P.seg(d, c, a, b, w=1.6, fill=col)
    # baseboards
    for a, b in (((RX0 + .004, .08, .004), (RX0 + .004, .08, RZ1 - .004)), ((RX1 - .004, .08, .004), (RX1 - .004, .08, RZ1 - .004)),
                 ((RX0, .08, RZ1 - .004), (BDOOR[0], .08, RZ1 - .004)), ((RX0, .08, .004), (DOOR[0], .08, .004)), ((DOOR[1], .08, .004), (RX1, .08, .004))):
        P.seg(d, c, a, b, w=2.0, fill=L.tone((236, 232, 222), *a))
    # rug
    ring = [(COUCH[0] + math.cos(a) * 1.5, .006, 2.7 + math.sin(a) * .95) for a in [i * math.pi / 16 for i in range(32)]]
    if any(P.depth(*q) > .1 for q in ring):  # P.quad clips it at the lens, so it never vanishes
        for k_, col_ in ((1.0, (120, 60, 60)), (.78, (170, 140, 100)), (.55, (110, 60, 60))):
            P.quad(d, c, [(COUCH[0] + (x - COUCH[0]) * k_, .006 + .001 * k_, 2.7 + (z - 2.7) * k_) for x, _, z in ring], L.tone(col_, COUCH[0], 0, 2.7), w=1.0)
    # family photos on the left wall
    for i, (z, y) in enumerate(((3.6, 1.6), (4.3, 1.75), (4.95, 1.55))):
        _q(P, d, c, L, [(RX0 + .01, y - .22, z - .17), (RX0 + .01, y - .22, z + .17), (RX0 + .01, y + .22, z + .17), (RX0 + .01, y + .22, z - .17)], (90, 64, 44), w=1.2)
        _q(P, d, c, L, [(RX0 + .015, y - .17, z - .12), (RX0 + .015, y - .17, z + .12), (RX0 + .015, y + .17, z + .12), (RX0 + .015, y + .17, z - .12)],
           ((170, 190, 210), (210, 190, 160), (180, 200, 170))[i], w=1.0)


def _front_door_in(P, d, c, L, kw, t):
    a, b, hh = DOOR
    _frame4(P, d, c, L, a, b, hh, .01, (240, 236, 226))
    x0, x1, y0, y1 = DWIN
    for q in ([(a, 0, .02), (b, 0, .02), (b, y0, .02), (a, y0, .02)], [(a, y1, .02), (b, y1, .02), (b, hh, .02), (a, hh, .02)],
              [(a, y0, .02), (x0, y0, .02), (x0, y1, .02), (a, y1, .02)], [(x1, y0, .02), (b, y0, .02), (b, y1, .02), (x1, y1, .02)]):
        _q(P, d, c, L, q, (236, 232, 222), w=0)
    gk = kw.get("dglow", 0.0)
    if gk > 0:  # candle light coming through the little panes (they are on the porch)
        qq = [(x0, y0, .021), (x1, y0, .021), (x1, y1, .021), (x0, y1, .021)]
        if all(P.depth(*v) > .06 for v in qq):
            sp = [P.p(*v) for v in qq]
            poly(d, c, sp, mix((40, 44, 70), (255, 196, 120), .55 * gk), w=0)
            glow(d, c, sp, col=(255, 200, 130), alpha=.5 * gk, blur=10)
    P.quad(d, c, [(a, 0, .02), (b, 0, .02), (b, hh, .02), (a, hh, .02)], None, w=1.6)
    for i in (1, 2):
        xx = x0 + (x1 - x0) * i / 3
        P.seg(d, c, (xx, y0, .022), (xx, y1, .022), w=1.6, fill=(236, 232, 222))
    P.quad(d, c, [(x0, y0, .021), (x1, y0, .021), (x1, y1, .021), (x0, y1, .021)], None, w=1.4)
    for y0_, y1_ in ((.2, .85), (.98, 1.42)):
        _q(P, d, c, L, [(a + .1, y0_, .025), (b - .1, y0_, .025), (b - .1, y1_, .025), (a + .1, y1_, .025)], (226, 222, 212), w=1.0)
    q = (-2.38, 1.0, .035)
    if P.depth(*q) > .1:
        circ(d, c, *P.p(*q), max(1.5, P.F * .028 / P.depth(*q)), fill=(206, 176, 90), w=1.2)
    _bolt(P, d, c, (-2.38, 1.2, .035), kw.get("fbolt", 0.0))
    # coat hooks + a coat, mat
    _box(P, d, c, L, -3.6, 1.7, .01, -2.9, 1.76, .06, (90, 64, 44), w=1.0)
    _q(P, d, c, L, [(-3.5, 1.72, .07), (-3.1, 1.72, .07), (-3.02, .95, .1), (-3.56, .95, .1)], (70, 90, 130), w=1.4)
    _q(P, d, c, L, [(-2.6, .008, .05), (-1.5, .008, .05), (-1.5, .008, .6), (-2.6, .008, .6)], (100, 80, 64), w=1.0)


def _bolt(P, d, c, q, k):
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        r = max(2.0, P.F * .03 / P.depth(*q))
        circ(d, c, sx, sy, r, fill=(206, 176, 90), w=1.2)
        a_ = math.radians(90 * k)
        line(d, c, [(sx - math.sin(a_) * r * .8, sy - math.cos(a_) * r * .8), (sx + math.sin(a_) * r * .8, sy + math.cos(a_) * r * .8)], w=max(1.5, r * .35))


def _back_door_in(P, d, c, L, kw, t):
    a, b, hh = BDOOR
    z = RZ1 - .02
    _frame4(P, d, c, L, a, b, hh, RZ1 - .01, (240, 236, 226))
    x0, x1, y0, y1 = BGLASS
    for q in ([(a, 0, z), (b, 0, z), (b, y0, z), (a, y0, z)], [(a, y1, z), (b, y1, z), (b, hh, z), (a, hh, z)],
              [(a, y0, z), (x0, y0, z), (x0, y1, z), (a, y1, z)], [(x1, y0, z), (b, y0, z), (b, y1, z), (x1, y1, z)]):
        _q(P, d, c, L, q, (230, 230, 224), w=0)
    P.quad(d, c, [(a, 0, z), (b, 0, z), (b, hh, z), (a, hh, z)], None, w=1.6)
    P.quad(d, c, [(x0, y0, z - .001), (x1, y0, z - .001), (x1, y1, z - .001), (x0, y1, z - .001)], None, w=1.4)
    P.seg(d, c, ((x0 + x1) / 2, y0, z - .002), ((x0 + x1) / 2, y1, z - .002), w=1.6, fill=(230, 230, 224))
    P.seg(d, c, (x0, (y0 + y1) / 2, z - .002), (x1, (y0 + y1) / 2, z - .002), w=1.6, fill=(230, 230, 224))
    _frost(P, d, c, [(x0, y0, z - .003), (x1, y0, z - .003), (x1, y1, z - .003), (x0, y1, z - .003)], kw.get("cold", 0.0), z)
    q = (a + .12, .92, z - .01)
    if P.depth(*q) > .1:
        circ(d, c, *P.p(*q), max(1.5, P.F * .028 / P.depth(*q)), fill=(206, 176, 90), w=1.2)
    _bolt(P, d, c, (a + .12, 1.08, z - .01), kw.get("bbolt", 0.0))
    gk = kw.get("bglow", 0.0)
    if gk > 0:  # their candles come up to the glass: warm light from below
        qq = [(x0, y0, z - .004), (x1, y0, z - .004), (x1, y1, z - .004), (x0, y1, z - .004)]
        if all(P.depth(*v) > .06 for v in qq):
            sp = [P.p(*v) for v in qq]
            glow(d, c, [sp[0], sp[1], ((sp[1][0] + sp[2][0]) / 2, (sp[1][1] + sp[2][1]) / 2), ((sp[0][0] + sp[3][0]) / 2, (sp[0][1] + sp[3][1]) / 2)],
                 col=(255, 190, 110), alpha=.45 * gk, blur=14)


def _curtains(P, d, c, L, kw):
    x0, x1, y0, y1 = FWIN
    k = kw.get("curtain", 0.0)
    wdt = .45 + .65 * k
    for side in (-1, 1):
        a_ = x0 - .1 if side < 0 else x1 + .1 - wdt
        b_ = a_ + wdt
        q = [(a_, y1 + .15, .06), (b_, y1 + .15, .06), (b_, y0 - .15, .06), (a_, y0 - .15, .06)]
        _q(P, d, c, L, q, (150, 60, 56), w=1.2)
        for j in range(1, 5):
            u = a_ + wdt * j / 5
            P.seg(d, c, (u, y1 + .14, .061), (u, y0 - .14, .061), w=1.2, fill=L.tone((120, 44, 44), u, 1.4, .06))
    P.seg(d, c, (x0 - .2, y1 + .17, .05), (x1 + .2, y1 + .17, .05), w=2.2, fill=L.tone((90, 70, 50), 1, 2, 0))


def _tree(P, d, c, L, kw, t):
    x, z = TREE
    on = kw.get("tree", 1.0)
    _box(P, d, c, L, x - .22, 0, z - .22, x + .22, .2, z + .22, (150, 40, 40), w=1.2)
    if P.depth(x, 1.0, z) < .3:
        return
    for i in range(5):
        yb = .28 + i * .34
        rb = .7 - i * .12
        base = [P.p(x + math.cos(a) * rb, yb, z + math.sin(a) * rb) for a in [j * math.pi / 12 for j in range(24)]]
        poly(d, c, _hull(base + [P.p(x, yb + .55, z)]), L.tone(shade((44, 96, 62), .86 + .05 * i), x, yb + .2, z), w=1.6)
        for j in range(7):
            a = math.atan2(P.pos[2] - z, P.pos[0] - x) + (j - 3) * .42 + i * .35
            q = (x + math.cos(a) * rb * .85, yb + .1, z + math.sin(a) * rb * .85)
            _glowpt(P, d, c, q, FAIRY[(i + j) % 4], on * (.7 + .3 * math.sin(t * 1.4 + i + j * 2)), r=.03)
    q = (x, 2.2, z)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .075 / P.depth(*q)
        poly(d, c, [(sx + math.cos(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45),
                     sy + math.sin(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45)) for j in range(10)], (255, 214, 90), w=1.4)
    # presents already opened: an empty box and crumpled paper under it
    _box(P, d, c, L, x + .3, 0, z - .55, x + .62, .22, z - .25, (60, 110, 170), w=1.2)


def _couch(P, d, c, L, kw):
    x, z = COUCH
    base, cush = (86, 96, 120), (104, 116, 142)
    _box(P, d, c, L, x - 1.05, 0, z - .45, x + 1.05, .42, z + .4, base, w=1.4)
    _box(P, d, c, L, x - .9, .42, z - .42, x + .9, .52, z + .25, cush, w=1.2)
    _box(P, d, c, L, x - 1.05, .42, z + .22, x + 1.05, .95, z + .42, base, w=1.4)
    for sx in (-1, 1):
        _box(P, d, c, L, x + sx * 1.05 - (.16 if sx > 0 else 0), .42, z - .45, x + sx * 1.05 + (.16 if sx < 0 else 0), .68, z + .4, cush, w=1.4)


def _table(P, d, c, L, kw):
    x, z = COUCH[0], 2.75
    _box(P, d, c, L, x - .55, .34, z - .3, x + .55, .4, z + .3, (110, 78, 52), w=1.2)
    for sx in (-1, 1):
        for sz in (-1, 1):
            _box(P, d, c, L, x + sx * .5 - .03, 0, z + sz * .25 - .03, x + sx * .5 + .03, .34, z + sz * .25 + .03, (90, 62, 42), w=1.0)
    _box(P, d, c, L, x + .1, .4, z - .1, x + .22, .52, z + .02, (240, 240, 236), w=1.0)   # a mug


def _floor_lamp(P, d, c, L, kw):
    x, z = 2.75, 4.0
    on = kw.get("lamp", 1.0)
    P.seg(d, c, (x, 0, z), (x, 1.45, z), w=max(1.5, P.F * .025 / max(.4, P.depth(x, .8, z))), fill=(40, 40, 44))
    _q(P, d, c, None, [(x - .22, 1.42, z - .1), (x + .22, 1.42, z - .1), (x + .16, 1.72, z - .07), (x - .16, 1.72, z - .07)],
       mix((150, 130, 100), (255, 226, 170), on), w=1.4)
    if on > 0 and P.depth(x, 1.55, z) > .2:
        sx, sy = P.p(x, 1.55, z)
        glow(d, c, circle=(sx, sy, P.F * .6 / P.depth(x, 1.55, z)), col=(255, 210, 150), alpha=.16 * on, blur=20)


def _kitchen(P, d, c, L, kw):
    items = []
    def counter():
        _box(P, d, c, L, -3.15, 0, RZ1 - .65, 1.45, .88, RZ1 - .02, (120, 92, 70), w=1.4)
        _box(P, d, c, L, -3.17, .88, RZ1 - .68, 1.47, .93, RZ1 - .02, (200, 196, 186), w=1.2)
        for i in range(6):
            x0 = -3.08 + i * .76
            _q(P, d, c, L, [(x0, .1, RZ1 - .655), (x0 + .7, .1, RZ1 - .655), (x0 + .7, .8, RZ1 - .655), (x0, .8, RZ1 - .655)], (132, 102, 78), w=1.0)
        _q(P, d, c, None, [(-1.3, .931, RZ1 - .55), (-.5, .931, RZ1 - .55), (-.5, .931, RZ1 - .12), (-1.3, .931, RZ1 - .12)], L.tone((150, 154, 160), -.9, .9, 6.6), w=1.2)
    items.append((1000.0, counter))  # against the back wall: everything else in the room is in front of it
    def fridge():
        _box(P, d, c, L, RX0 + .05, 0, RZ1 - 1.45, RX0 + .8, 1.85, RZ1 - .72, (226, 228, 230), w=1.4)
        P.seg(d, c, (RX0 + .801, 1.25, RZ1 - 1.35), (RX0 + .801, 1.25, RZ1 - .82), w=1.2, fill=(120, 120, 124))
    items.append((999.0, fridge))
    tx, tz = -1.2, 4.9
    def table():
        _box(P, d, c, L, tx - .55, .72, tz - .4, tx + .55, .77, tz + .4, (150, 110, 74), w=1.2)
        for sx in (-1, 1):
            for sz in (-1, 1):
                _box(P, d, c, L, tx + sx * .48 - .03, 0, tz + sz * .33 - .03, tx + sx * .48 + .03, .72, tz + sz * .33 + .03, (120, 86, 58), w=1.0)
    items.append((P.depth(tx, .5, tz), table))
    for sz in (-1, 1):
        cz = tz + sz * .62
        def chair(cz=cz, sz=sz):
            _box(P, d, c, L, tx - .22, .42, cz - .2, tx + .22, .46, cz + .2, (130, 94, 62), w=1.0)
            _box(P, d, c, L, tx - .22, .46, cz + sz * .18 - .02, tx + .22, .95, cz + sz * .18 + .02, (130, 94, 62), w=1.0)
            for sx in (-1, 1):
                for sz2 in (-1, 1):
                    P.seg(d, c, (tx + sx * .19, 0, cz + sz2 * .17), (tx + sx * .19, .42, cz + sz2 * .17), w=1.6, fill=L.tone((100, 72, 48), tx, .2, cz))
        items.append((P.depth(tx, .5, cz), chair))
    return items


def _wet(P, d, c, kw):
    """Melting snowy boot prints on the floor (the one who got in): slush in the heel and toe, a wet sheen round them."""
    prints = kw.get("wet") or []
    n = len(prints)
    kk = kw.get("wet_k", 1.0)
    for i, (x, z, yaw) in enumerate(prints):
        if i >= n * kk:
            break
        a = math.radians(yaw)
        for part, (off, rx, rz) in enumerate(((.1, .075, .1), (-.11, .07, .065))):
            cx_, cz_ = x + math.sin(a) * off, z + math.cos(a) * off
            ring = [(cx_ + math.cos(q) * rx * math.cos(a) + math.sin(q) * rz * math.sin(a), .009, cz_ - math.cos(q) * rx * math.sin(a) + math.sin(q) * rz * math.cos(a))
                    for q in [j * math.pi / 8 for j in range(16)]]
            if all(P.depth(*v) > .1 for v in ring):
                sp = [P.p(*v) for v in ring]
                glow(d, c, sp, col=(30, 22, 20), alpha=.55)
                inner = [(sum(s_[0] for s_ in sp) / 16 + (s_[0] - sum(s_[0] for s_ in sp) / 16) * .6,
                          sum(s_[1] for s_ in sp) / 16 + (s_[1] - sum(s_[1] for s_ in sp) / 16) * .6) for s_ in sp]
                poly(d, c, inner, (150, 160, 178), w=0)


def _room_items(P, d, c, L, kw, t, cast_in):
    items = []
    items.append((P.depth(TREE[0], 1.0, TREE[1]), lambda: _tree(P, d, c, L, kw, t)))
    items.append((P.depth(COUCH[0], .5, COUCH[1]), lambda: _couch(P, d, c, L, kw)))
    items.append((P.depth(COUCH[0], .3, 2.75), lambda: _table(P, d, c, L, kw)))
    items.append((P.depth(2.75, .8, 4.0), lambda: _floor_lamp(P, d, c, L, kw)))
    items += _kitchen(P, d, c, L, kw)
    for x, y, z, fn in cast_in:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97:
                glow(d, c, [P.p(x + math.cos(q) * .28, .008, z + math.sin(q) * .18) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(30, 20, 18), alpha=.3, blur=P.F * .03 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    return items


def _interior(P, d, c, kw, t, cast_in, from_outside=False):
    L = light_in(kw)
    if from_outside:
        cast_in = [(x, y, z, (lambda fn=fn: fn._draw(d)) if hasattr(fn, "_draw") else fn) for x, y, z, fn in cast_in]
    _shell(P, d, c, L, kw, t)
    _wet(P, d, c, kw)
    if not from_outside:
        _front_door_in(P, d, c, L, kw, t)
        _back_door_in(P, d, c, L, kw, t)
        _frames(P, d, c, L, kw)
    items = _room_items(P, d, c, L, kw, t, cast_in)
    if not from_outside:
        items.append((P.depth(1.3, 1.4, .06) - .01, lambda: _curtains(P, d, c, L, kw)))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if from_outside:
        _curtains(P, d, c, L, kw)


def _snowfall(P, d, c, t, kw):
    k = kw.get("snow", 1.0)
    if k <= 0:
        return
    for i in range(int(170 * k)):
        x = P.pos[0] - 9 + _h(i, 1) * 18
        z = P.pos[2] - 9 + _h(i, 2) * 18
        if inside(x, z):
            continue
        y = (_h(i, 3) * 7 - t * .6) % 7.0
        x += math.sin(t * .7 + i) * .15
        if P.depth(x, y, z) > .25:
            sx, sy = P.p(x, y, z)
            circ(d, c, sx, sy, max(.9, min(7.0, P.F * .02 / P.depth(x, y, z))), fill=(236, 240, 255), w=0)


def carol(d, c, t=0.0, _cast=(), **kw):
    P = ccam(kw)
    cast_in = [q for q in _cast if inside(q[0], q[2])]
    cast_out = [q for q in _cast if not inside(q[0], q[2])]
    cam_in = inside(P.pos[0], P.pos[2])
    if cam_in:
        items, L = _outside(P, d, c, kw, t, cast_out, True)
        for it in sorted(items, key=lambda v: -v[0]):
            it[1]()
        _eave_lights(P, d, c, t, kw)
        _snowfall(P, d, c, t, kw)
        _interior(P, d, c, kw, t, cast_in)
    else:
        layer = Image.new("RGB", d._image.size, (0, 0, 0))
        ld = ImageDraw.Draw(layer)
        _interior(P, ld, c, kw, t, cast_in, from_outside=True)
        items, L = _outside(P, d, c, kw, t, cast_out, False)
        # what stands on the camera's side of the house's outer walls is drawn after them, the rest before
        px, pz = P.pos[0], P.pos[2]
        def near_(x, z):
            return (pz < RZ0 and z < RZ0) or (px > RX1 and x > RX1) or (px < RX0 and x < RX0) or (pz > RZ1 and z > RZ1)
        far = [it for it in items if not near_(*it[2])]
        near = [it for it in items if near_(*it[2])]
        for it in sorted(far, key=lambda v: -v[0]):
            it[1]()
        _facade(P, d, c, kw, t, layer)
        for it in sorted(near, key=lambda v: -v[0]):
            it[1]()
        _snowfall(P, d, c, t, kw)
    fd = kw.get("feed")
    if fd:
        _feed(d, c, t, fd, kw)
    cnt = kw.get("count")
    if cnt:
        _count(P, d, c, cnt)


def _house_depth(P):
    """Depth of the nearest outer wall of the house facing the camera (things nearer than it are drawn after it)."""
    px, pz = P.pos[0], P.pos[2]
    if pz < 0:
        cx = max(RX0, min(RX1, px))
        return P.depth(cx, 1.2, 0.0)
    if px > RX1:
        cz = max(RZ0, min(RZ1, pz))
        return P.depth(RX1, 1.2, cz)
    if px < RX0:
        cz = max(RZ0, min(RZ1, pz))
        return P.depth(RX0, 1.2, cz)
    return P.depth(max(RX0, min(RX1, px)), 1.2, RZ1)


def _count(P, d, c, cnt):
    n = cnt.get("n", 0.0)
    for i, q in enumerate(cnt.get("pts", [])):
        k = max(0.0, min(1.0, n - i))
        if k <= 0 or P.depth(*q) < .2:
            continue
        sx, sy = P.p(*q)
        r = 30 * (.6 + .4 * ease(k))
        circ(d, c, sx, sy, r, fill=(255, 214, 60), w=3)
        props.fit_text(d, c, str(i + 1), sx - r, sy - r * .8, sx + r, sy + r * .8, color=(20, 20, 26), max_px=int(r * 1.3))


def _feed(d, c, t, fd, kw):
    """The doorbell camera's picture: wide fisheye, cold washed-out colours, noise, the app's badge + clock."""
    import numpy as np
    from . import fx
    img = d._image
    w, h = img.size
    z = fd.get("zoom", 1.0)
    if z > 1.001:  # digital zoom on one spot of the feed (pixels get soft)
        zx, zy = fd.get("zx", 360) * w / W, fd.get("zy", 640) * h / H
        cw, ch_ = w / z, h / z
        x0 = max(0, min(w - cw, zx - cw / 2))
        y0 = max(0, min(h - ch_, zy - ch_ / 2))
        soft = 1.0 + .6 * min(1.0, (z - 1.0) / .6)  # the digital zoom gets softer as it goes (continuously: no jump)
        img2 = img.transform((int(w / soft), int(h / soft)), Image.EXTENT, (x0, y0, x0 + cw, y0 + ch_), Image.BILINEAR).resize((w, h), Image.BILINEAR)
    else:
        img2 = img
    a = np.asarray(img2).astype(np.float32) / 255.0
    g = a.mean(axis=2, keepdims=True)
    a = a * .45 + g * .55
    a = a * np.array([.92, 1.0, 1.08]) * 1.05
    rnd = np.random.default_rng(abs(int(t * 15)))
    a += np.kron(rnd.normal(0, .035, (h // 4, w // 4, 1)), np.ones((4, 4, 1))).astype(np.float32)[:h, :w]
    a = np.clip(a, 0, 1)
    fe = fd.get("fish", .22)
    sx, sy, valid = fx._fisheye_map((w, h), fe)
    a = a[sy, sx] * valid[..., None]
    out = Image.fromarray((a * 255).astype(np.uint8))
    out = fx.vignette(out, .5)
    dd = ImageDraw.Draw(out)
    cc_ = Cam(1.0, ss=w / W)
    badge = fd.get("badge", "LIVE")
    bcol = (230, 40, 40) if badge == "LIVE" else (60, 120, 230)
    rrect(dd, cc_, 40, 60, 40 + 24 * len(badge) + 44, 104, 12, fill=bcol, w=0)
    if badge == "LIVE" and (t % 1.0) < .6:
        circ(dd, cc_, 60, 82, 7, fill=(255, 255, 255), w=0)
    props.fit_text(dd, cc_, badge, 74, 64, 40 + 24 * len(badge) + 38, 100, color=(255, 255, 255), max_px=30)
    props.fit_text(dd, cc_, fd.get("label", "Front Door"), 40, 1170, 420, 1220, color=(236, 240, 244), max_px=34, align="left")
    props.fit_text(dd, cc_, fd.get("time", "9:42 PM"), 440, 1170, 680, 1220, color=(236, 240, 244), max_px=34, align="right")
    if badge != "LIVE":  # the replay's scrub bar
        u = fd.get("scrub", .5)
        rect(dd, cc_, 40, 1130, 680, 1138, fill=(120, 120, 130), w=0)
        rect(dd, cc_, 40, 1130, 40 + 640 * u, 1138, fill=(60, 140, 240), w=0)
        circ(dd, cc_, 40 + 640 * u, 1134, 12, fill=(255, 255, 255), w=0)
    pk = fd.get("poster", 0.0)
    if pk > 0:  # the missing poster (the one on the lamp post) slides in beside his face
        pim = poster_img(340)
        k = ease(pk)
        px = int((-380 + (30 + 380) * k) * w / W)
        py = int(300 * h / H)
        pim2 = pim.resize((int(pim.size[0] * w / W), int(pim.size[1] * w / W)))
        out.paste(pim2, (px, py))
        ImageDraw.Draw(out).rectangle([px, py, px + pim2.size[0], py + pim2.size[1]], outline=(12, 13, 18), width=4)
    img.paste(out)


# ------------------------------------------------------------------ the songbook against the glass
def cbook(d, c, t=0.0, k=1.0, names=(), ink=-1, **kw):
    rect(d, c, -400, -400, W + 400, H + 400, fill=(16, 18, 30), w=0)
    # the faces outside, behind the glass (soft, lit from below by the candles)
    img = d._image
    lay = Image.new("RGB", img.size, (16, 18, 30))
    ld = ImageDraw.Draw(lay)
    for i, (m, x, hy) in enumerate((("bonnet", 96, 420), ("muff", 630, 380), ("young", 110, 1090), ("lead", 360, 170))):
        S = 1.55
        cc.caroler(ld, c, x, hy + 279 * S * cc.M[m]["s"], t=t, m=m, s=S, sing=.8, candle=1.0 if m != "lead" else None, book=0)
    lay = lay.filter(ImageFilter.GaussianBlur(c.s(6)))
    img.paste(lay)
    d = ImageDraw.Draw(img)
    # the door frame round the glass
    for q in ((-60, -60, 40, 1340), (680, -60, 780, 1340), (-60, -60, 780, 90), (-60, 1190, 780, 1340)):
        rect(d, c, *q, fill=(226, 224, 216), w=4)
    rect(d, c, 354, 90, 366, 1190, fill=(226, 224, 216), w=3)
    # the open book pressed flat to the glass (grows a little as it touches)
    kk = ease(k)
    S = 1.0  # fixed size (the names must never re-wrap): it comes up against the glass from below instead
    bx, by = 360, 640 + 90 * (1 - kk)
    bw, bh = 300 * S, 380 * S
    glow(d, c, circle=(bx, by + 200, 340), col=(255, 190, 110), alpha=.25, blur=80)
    poly(d, c, [(bx - bw - 14, by - bh - 10), (bx, by - bh + 6), (bx + bw + 14, by - bh - 10), (bx + bw + 14, by + bh + 10), (bx, by + bh + 20),
                (bx - bw - 14, by + bh + 10)], (70, 30, 30), w=5)
    poly(d, c, [(bx - bw, by - bh), (bx - 4, by - bh + 12), (bx - 4, by + bh + 8), (bx - bw, by + bh)], (238, 230, 204), w=3)
    poly(d, c, [(bx + bw, by - bh), (bx + 4, by - bh + 12), (bx + 4, by + bh + 8), (bx + bw, by + bh)], (232, 222, 198), w=3)
    # left page: the printed carol (only lines, words blurred), right page: the names in old handwriting
    for j in range(14):
        y = by - bh + 50 + j * 48 * S
        line(d, c, [(bx - bw + 40, y), (bx - 40, y + 4)], w=3, fill=(150, 140, 126))
    props.fit_text(d, c, "Members", bx + 40, by - bh + 24, bx + bw - 40, by - bh + 80, color=(90, 40, 40), max_px=38)
    n = len(names)
    for j, nm in enumerate(names):
        y0 = by - bh + 96 + j * (bh * 2 - 150) / max(1, n)
        y1 = y0 + (bh * 2 - 150) / max(1, n)
        fresh = j == ink
        col = (20, 20, 90) if fresh else (80, 64, 50)
        box = [c.p(bx + 34, y0)[0], c.p(bx + 34, y0)[1], c.p(bx + bw - 30, y1)[0], c.p(bx + bw - 30, y1)[1]]
        hand_text(d._image, nm, box, color=col, px=int(c.s(27)), shear=.2, rot=0)
        if not fresh:
            P0, P1 = c.p(bx + 40, (y0 + y1) / 2 + 14), c.p(bx + bw - 40, (y0 + y1) / 2 + 14)
    # candle light + glass sheen over everything
    glow(d, c, [(-40, -40), (240, -40), (40, 1320), (-40, 1320)], col=(200, 220, 255), alpha=.05)


SETS = {"carol": (carol, None), "cbook": (cbook, None)}
WORLD = {"carol": ccam}
LIGHTS = {"carol": actor_light}
