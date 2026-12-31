"""'Couples Skate' (ep034): Holly Square's outdoor holiday ice rink on its last night, in one 3D world (metres, y up).

The ice: x -11 .. 11, z 0 .. 11 (rounded corners, radius 2.5), top at y = 0. Boards 1.07 m high round it (white panels, yellow
kick plate, red cap). The gate is in the near boards (z = 0) at x -8.4 .. -7.4: its leaf is hinged at x -8.4 and swings out
(towards -z), chained shut to its post with a padlock (`chain` 1 = locked, 0.5 = the open chain hanging from the post, 0 = none).
Outside: snow all round, the skate-rental hut (x -13.4 .. -10.6, z -6.4 .. -4.4) with its lit window facing the rink, four light
poles at the corners (x +-13, z -1.5 / 12.5) with the flood lamps (`rl` 0..1) and the PA horn on the near-left one, strings of
coloured bulbs between the pole tops, the town's big Christmas tree beyond the far boards (x 0, z 16.5), old brick shops round
the square.

The ice shows a reflection of everything above it (a mirrored render pasted on the ice): faint on the snow-dusted ice, strong
on the clean lanes. World actors take "refl": 0 = no reflection, 1 = real + reflection (default), 2 = ONLY in the reflection
(something that is only there in the ice).

kw: ex ey ez / tx ty tz (or pitch, yaw) / F; rl (flood lights), dust 0..1 (snow dusting on the ice), lanes = [[x0, x1, z0, z1],
...] cleared clean strips; tracks = [{"pts": [[x, z], ...] or "spiral": [cx, cz, r0, r1, turns, a0_deg, dir], "k": 0..1,
"spray": bool, "pair": metres (two blades)}, ...] = skate marks cut into the ice (or snow) up to k of their length;
gate 0..1 (open), chain, flash = [x, y, z, k, radius] (his phone light), snowfall, refl_k (reflection strength), scraper =
[x, z, yaw, k] a snow scraper lying on the ice (k 0 = none).
Set `rfeet`: first person looking straight down at his sneakers on clean dark ice (2D): glide (the ice streams past), refl
= his reflection between his feet (`rsmile`, `rlook`), grab 0..1 = an orange-sleeved hand comes up out of the ice and grips
his right ankle, frost.
Set `rlock`: his two hands at the padlock on the gate (2D close-up): key 0..1 (the key goes in), open 0..1 (the shackle
snaps open), shake, `shape` 0..1 = her blurred shape coming closer over the ice behind.
"""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, lerp, ease, arc, limb
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from .sets_snow import _flakes

RX0, RX1, RZ0, RZ1, RR = -11.0, 11.0, 0.0, 11.0, 2.5
BH = 1.07                     # board height
GX0, GX1 = -8.4, -7.4         # gate
POLES = [(-13.0, -1.5), (13.0, -1.5), (-13.0, 12.5), (13.0, 12.5)]
POLE_H = 7.5
TREE = (0.0, 16.5, 10.0, 3.6)  # x, z, height, radius
HUT = (-13.4, -10.6, -6.4, -4.4, 2.5)
SNOW = (214, 222, 240)
ICE = (120, 140, 172)
ICE_CLEAN = (92, 112, 150)
DUST = (196, 206, 226)
PANEL = (236, 238, 240)
KICK = (232, 188, 46)
CAP = (190, 42, 44)
WARM = (255, 204, 130)
BULBS = [(255, 70, 60), (90, 220, 110), (255, 200, 70), (80, 140, 255), (255, 120, 200)]


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


class MirrorProj(Proj):
    """The same camera looking at the world mirrored in the ice (y -> -y)."""

    def __init__(self, base):
        self.base = base
        self.F, self.cx, self.cy = base.F, base.cx, base.cy
        self.f, self.u, self.r = base.f, base.u, base.r
        self.pos = (base.pos[0], -base.pos[1], base.pos[2])  # for back-face culling only

    def to_cam(self, X, Y, Z):
        return self.base.to_cam(X, -Y, Z)


def rcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.6), kw.get("ez", -4.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.0), kw.get("tz", 5.5)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light(kw):
    rl = kw.get("rl", 1.0)
    amb = (.24 + .30 * rl, .24 + .32 * rl, .38 + .30 * rl)
    L = [(x * .9, POLE_H - .2, z * .85 + .8, .5 * rl, (1.0, 1.0, 1.05), 11.0) for x, z in POLES]
    L += [(0.0, 3.0, 15.2, .85, (1.25, .78, .55), 6.5),               # the tree
          (-2.5, 2.0, 14.8, .45, (1.3, .45, .45), 4.5), (2.5, 2.0, 14.8, .45, (.45, 1.2, .65), 4.5),
          (-6.0, 5.5, 5.5, .32, (1.2, .55, .7), 7.5), (6.0, 5.5, 5.5, .32, (.55, .8, 1.25), 7.5),  # the bulb strings
          (0.0, 5.5, 2.0, .22, (1.2, 1.0, .55), 7.0),
          (-12.0, 1.4, -4.2, .55, (1.2, .95, .66), 3.0)]                 # the hut window
    fl = kw.get("flash")
    if fl:
        L.append((fl[0], fl[1], fl[2], fl[3] if len(fl) > 3 else .9, (1.0, .98, .9), fl[4] if len(fl) > 4 else 2.2))
    return Lamps(amb, L)


def actor_light(kw):
    L = light(kw)
    return lambda x, y, z: L.mul(x, y, z)


# ------------------------------------------------------------------ rink outline
def outline(n=8):
    """The inside edge of the boards, counter-clockwise seen from above, starting at the near-left corner's end."""
    pts = []
    corners = [((RX1 - RR, RZ0 + RR), -90), ((RX1 - RR, RZ1 - RR), 0), ((RX0 + RR, RZ1 - RR), 90), ((RX0 + RR, RZ0 + RR), 180)]
    for (cx, cz), a0 in corners:
        for i in range(n + 1):
            a = math.radians(a0 + 90 * i / n)
            pts.append((cx + math.cos(a) * RR, cz + math.sin(a) * RR))
    return pts


OUTLINE = outline()


def board_segs():
    """Board pieces (a, b) about a metre long, going round; the gate's metre is left out."""
    segs = []
    pts = OUTLINE + [OUTLINE[0]]
    for a, b in zip(pts, pts[1:]):
        L = math.dist(a, b)
        n = max(1, int(round(L / 1.1)))
        for i in range(n):
            p = (a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n)
            q = (a[0] + (b[0] - a[0]) * (i + 1) / n, a[1] + (b[1] - a[1]) * (i + 1) / n)
            segs.append((p, q))
    out = []
    for p, q in segs:  # cut the gate out of the near straight (z = 0)
        if abs(p[1]) < 1e-6 and abs(q[1]) < 1e-6:
            lo, hi = min(p[0], q[0]), max(p[0], q[0])
            if hi <= GX0 or lo >= GX1:
                out.append((p, q))
                continue
            if lo < GX0:
                out.append(((lo, 0.0), (GX0, 0.0)))
            if hi > GX1:
                out.append(((GX1, 0.0), (hi, 0.0)))
            continue
        out.append((p, q))
    return out


SEGS = board_segs()


def in_rink(x, z, m=0.0):
    if not (RX0 - m <= x <= RX1 + m and RZ0 - m <= z <= RZ1 + m):
        return False
    cx = min(max(x, RX0 + RR), RX1 - RR)
    cz = min(max(z, RZ0 + RR), RZ1 - RR)
    return math.hypot(x - cx, z - cz) <= RR + m


# ------------------------------------------------------------------ pieces
def _sky(P, d, c, t, kw):
    top, hor = (12, 14, 30), (52, 44, 62)
    rect(d, c, -900, -1500, W + 900, H + 1500, fill=(30, 30, 46), w=0)
    if abs(P.f[1]) > .9:
        return
    f = (P.f[0], 0, P.f[2])
    hy = P.p(P.pos[0] + f[0] * 900, P.pos[1], P.pos[2] + f[2] * 900)[1]
    rect(d, c, -900, -1500, W + 900, hy - 700, fill=top, w=0)
    n = 30
    for i in range(n):
        k = i / (n - 1)
        rect(d, c, -900, hy - 701 + i * 700 / n, W + 900, hy + 3, fill=mix(top, hor, k ** 1.6), w=0)
    for i in range(50):
        a = _h(i, 1) * 2 * math.pi
        el = .25 + _h(i, 2) * .7
        q = (P.pos[0] + math.cos(a) * 90, P.pos[1] + el * 60, P.pos[2] + math.sin(a) * 90)
        if P.depth(*q) > 1:
            circ(d, c, *P.p(*q), .9 + _h(i, 3), fill=(200, 204, 226), w=0)


SHOPS = []
for _side in range(4):
    for _i in range(9):
        SHOPS.append((_side, _i, 6.5 + _h(_i, _side + 3) * 4.5, [(140, 70, 56), (120, 86, 70), (150, 110, 80), (96, 70, 64)][(_i + _side) % 4]))


def _shops(P, d, c, L, kw):
    """The old brick shops round the square (drawn far first)."""
    items = []
    for side, i, h, col in SHOPS:
        w = 6.6
        if side == 0:    # behind the tree, facing -z
            x0, x1, z0, z1, nz = -29.7 + i * w, -29.7 + (i + 1) * w, 25.0, 31.0, (0, -1)
        elif side == 1:  # across, behind the camera (facing +z)
            x0, x1, z0, z1, nz = -29.7 + i * w, -29.7 + (i + 1) * w, -21.0, -15.0, (0, 1)
        elif side == 2:  # left side, facing +x
            x0, x1, z0, z1, nz = -34.0, -27.0, -15.0 + i * 4.4, -15.0 + (i + 1) * 4.4, (1, 0)
        else:
            x0, x1, z0, z1, nz = 27.0, 34.0, -15.0 + i * 4.4, -15.0 + (i + 1) * 4.4, (-1, 0)
        if side >= 2 and i > 8:
            continue
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        items.append((P.depth(mx, h / 2, mz), side, i, h, col, x0, x1, z0, z1, nz))
    for dep, side, i, h, col, x0, x1, z0, z1, nz in sorted(items, key=lambda v: -v[0]):
        if dep < .5:
            continue
        _box(P, d, c, L, x0, 0, z0, x1, h, z1, col, w=1.4)
        _box(P, d, c, L, x0 - .1, h, z0 - .1, x1 + .1, h + .25, z1 + .1, SNOW, w=1.2)
        # windows on the face that looks at the square: two floors
        fz = z0 if nz == (0, -1) else z1 if nz == (0, 1) else None
        fx = x1 if nz == (1, 0) else x0 if nz == (-1, 0) else None
        for fl in range(2):
            for j in range(3):
                lit = _h(i * 7 + j + side * 31, fl + 2) > .45
                colw = WARM if lit else (40, 44, 64)
                y0, y1 = 1.2 + fl * 2.6, 2.6 + fl * 2.6
                if y1 > h - .5:
                    continue
                if fz is not None:
                    a = x0 + .7 + j * (x1 - x0 - 1.4) / 3
                    q = [(a, y0, fz - nz[1] * .02), (a + 1.2, y0, fz - nz[1] * .02), (a + 1.2, y1, fz - nz[1] * .02), (a, y1, fz - nz[1] * .02)]
                else:
                    a = z0 + .5 + j * (z1 - z0 - 1.0) / 3
                    q = [(fx + nz[0] * .02, y0, a), (fx + nz[0] * .02, y0, a + .9), (fx + nz[0] * .02, y1, a + .9), (fx + nz[0] * .02, y1, a)]
                P.quad(d, c, q, colw if lit else L.tone(colw, q[0][0], y0, q[0][2]), w=1.2)


def _ground(P, d, c, L, kw):
    X, Z = P.pos[0], P.pos[2]
    _grid(P, d, c, L, SNOW, "y", 0.0, -34, 34, -21, 31, 17, 13, w=0)
    if abs(P.f[1]) < .9 or P.pos[1] < 30:  # finer cells round the rink so the coloured light falls off smoothly
        _grid(P, d, c, L, SNOW, "y", .001, -20, 20, -10, 27, 40, 37, w=0)


def _ice_patches():
    """The ice as patches: the middle cross in metre cells + the four quarter discs of the corners."""
    out = []
    xs = [RX0 + RR + i * (RX1 - RX0 - 2 * RR) / 8 for i in range(9)]
    zs = [RZ0 + i * (RZ1 - RZ0) / 6 for i in range(7)]
    for a, b in zip(xs, xs[1:]):
        for g, h in zip(zs, zs[1:]):
            out.append([(a, g), (b, g), (b, h), (a, h)])
    for x0, x1 in ((RX0, RX0 + RR), (RX1 - RR, RX1)):
        zz = [RZ0 + RR + i * (RZ1 - RZ0 - 2 * RR) / 3 for i in range(4)]
        for g, h in zip(zz, zz[1:]):
            out.append([(x0, g), (x1, g), (x1, h), (x0, h)])
    for (cx, cz), a0 in (((RX1 - RR, RZ0 + RR), -90), ((RX1 - RR, RZ1 - RR), 0), ((RX0 + RR, RZ1 - RR), 90), ((RX0 + RR, RZ0 + RR), 180)):
        for i in range(3):
            pts = [(cx, cz)]
            for j in range(4):
                a = math.radians(a0 + 30 * i + 10 * j)
                pts.append((cx + math.cos(a) * RR, cz + math.sin(a) * RR))
            out.append(pts)
    return out


PATCHES = _ice_patches()


def _in_lanes(x, z, lanes):
    return any(l[0] <= x <= l[1] and l[2] <= z <= l[3] for l in lanes)


def _ice(P, d, c, L, kw):
    dust = kw.get("dust", 1.0)
    base = mix(ICE, DUST, dust)
    for pts in PATCHES:
        mx = sum(q[0] for q in pts) / len(pts)
        mz = sum(q[1] for q in pts) / len(pts)
        P.quad(d, c, [(x, .002, z) for x, z in pts], L.tone(base, mx, 0, mz), w=0)
    for l in kw.get("lanes", []):
        x0, x1, z0, z1 = l
        if x1 - x0 < .02 or z1 - z0 < .02:
            continue
        n = max(1, int((x1 - x0) / 1.5))
        for i in range(n):
            a, b = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            P.quad(d, c, [(a, .003, z0), (b, .003, z0), (b, .003, z1), (a, .003, z1)], L.tone(ICE_CLEAN, (a + b) / 2, 0, (z0 + z1) / 2), w=0)
        if dust > .2:  # the little ridge of scraped snow along the lane's sides
            for zz, side in ((z0, -1), (z1, 1)):
                if _in_lanes((x0 + x1) / 2, zz + side * .05, [q for q in kw.get("lanes", []) if q is not l]):
                    continue  # another clean lane right next to it: no ridge in between
                P.seg(d, c, (x0, .01, zz), (x1, .01, zz), w=max(1.0, P.F * .05 / max(.5, P.depth((x0 + x1) / 2, 0, zz))),
                      fill=L.tone(DUST, (x0 + x1) / 2, .1, zz, k=1.05))


def track_points(tr):
    if "pts" in tr:
        pts = [tuple(q) for q in tr["pts"]]
        if len(pts) >= 3:  # smooth it (Catmull-Rom)
            sm = []
            ext = [pts[0]] + pts + [pts[-1]]
            for i in range(1, len(ext) - 2):
                p0, p1, p2, p3 = ext[i - 1], ext[i], ext[i + 1], ext[i + 2]
                for j in range(8):
                    u = j / 8
                    sm.append(tuple(.5 * ((2 * p1[k]) + (-p0[k] + p2[k]) * u + (2 * p0[k] - 5 * p1[k] + 4 * p2[k] - p3[k]) * u * u +
                                          (-p0[k] + 3 * p1[k] - 3 * p2[k] + p3[k]) * u ** 3) for k in range(2)))
            sm.append(pts[-1])
            pts = sm
        return pts
    cx, cz, r0, r1, turns, a0, dr = tr["spiral"]
    n = int(60 * turns) + 2
    out = []
    for i in range(n):
        u = i / (n - 1)
        a = math.radians(a0) + dr * u * turns * 2 * math.pi
        r = r0 + (r1 - r0) * u
        out.append((cx + math.cos(a) * r, cz + math.sin(a) * r))
    return out


def _cut(pts, k):
    """The first k (0..1) of a polyline by length."""
    if k >= 1:
        return pts
    seg = [math.dist(a, b) for a, b in zip(pts, pts[1:])]
    tot = sum(seg) * max(0.0, k)
    out = [pts[0]]
    for (a, b), L in zip(zip(pts, pts[1:]), seg):
        if tot <= L:
            u = tot / max(L, 1e-9)
            out.append((a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u))
            return out
        out.append(b)
        tot -= L
    return out


def _tracks(P, d, c, L, t, kw):
    lanes = kw.get("lanes", [])
    dust = kw.get("dust", 1.0)
    for tr in kw.get("tracks", []):
        k = tr.get("k", 1.0)
        if k <= 0:
            continue
        pts = _cut(track_points(tr), k)
        if len(pts) < 2:
            continue
        pair = tr.get("pair", 0.0)
        offs = [0.0] if not pair else [-pair / 2, pair / 2]
        for off in offs:
            run = []
            for i, (a, b) in enumerate(zip(pts, pts[1:])):
                dx, dz = b[0] - a[0], b[1] - a[1]
                n = math.hypot(dx, dz) or 1
                nx, nz = -dz / n * off, dx / n * off
                A, B = (a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz)
                mx, mz = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
                hi = None
                if not in_rink(mx, mz):
                    col = L.tone((96, 106, 140), mx, 0, mz)
                elif _in_lanes(mx, mz, lanes) or dust < .3:
                    col = L.tone((236, 244, 252), mx, 0, mz, k=1.15)
                else:
                    col = L.tone((70, 84, 118), mx, 0, mz)
                    hi = L.tone((246, 250, 255), mx, 0, mz, k=1.2)   # the fresh cut catches the light
                dep = P.depth(mx, 0, mz)
                if dep < .08:
                    continue
                wpx = max(1.1, min(14, P.F * tr.get("w", .035) / dep))
                P.seg(d, c, (A[0], .004, A[1]), (B[0], .004, B[1]), w=wpx, fill=col)
                if hi is not None:
                    P.seg(d, c, (A[0], .005, A[1]), (B[0], .005, B[1]), w=max(1.0, wpx * .35), fill=hi)
        if tr.get("spray") and k < 1:  # ice shavings flying off the blade at the end of the line
            hx, hz = pts[-1]
            dep = P.depth(hx, .1, hz)
            if dep > .2:
                for i in range(10):
                    ph = (t * 2.6 + _h(i, 4)) % 1.0
                    a = _h(i, 5) * 2 * math.pi
                    q = (hx + math.cos(a) * .25 * ph, .02 + .22 * ph * (1 - ph) * 3, hz + math.sin(a) * .25 * ph)
                    r = max(.8, P.F * .018 / max(.2, P.depth(*q))) * (1 - ph)
                    circ(d, c, *P.p(*q), r, fill=(240, 246, 255), w=0)


def _board(P, d, c, L, a, b, mirror=False):
    """One piece of boards from a to b (inside edge); the inside is to the left of a->b (counter-clockwise)."""
    dx, dz = b[0] - a[0], b[1] - a[1]
    n = math.hypot(dx, dz) or 1
    ix, iz = -dz / n, dx / n             # normal pointing into the rink
    th = .12
    A2, B2 = (a[0] - ix * th, a[1] - iz * th), (b[0] - ix * th, b[1] - iz * th)
    mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
    cam_in = (P.pos[0] - mx) * ix + (P.pos[2] - mz) * iz > 0
    fa, fb = (a, b) if cam_in else (A2, B2)
    k = 1.0 if cam_in else .9
    P.quad(d, c, [(fa[0], 0, fa[1]), (fb[0], 0, fb[1]), (fb[0], .2, fb[1]), (fa[0], .2, fa[1])], L.tone(KICK, mx, .1, mz, k=k), w=1.2)
    P.quad(d, c, [(fa[0], .2, fa[1]), (fb[0], .2, fb[1]), (fb[0], BH - .06, fb[1]), (fa[0], BH - .06, fa[1])], L.tone(PANEL, mx, .6, mz, k=k), w=1.2)
    P.quad(d, c, [(fa[0], BH - .06, fa[1]), (fb[0], BH - .06, fb[1]), (fb[0], BH, fb[1]), (fa[0], BH, fa[1])], L.tone(CAP, mx, 1.0, mz, k=k), w=1.0)
    if P.pos[1] > BH or mirror:
        P.quad(d, c, [(a[0], BH, a[1]), (b[0], BH, b[1]), (B2[0], BH, B2[1]), (A2[0], BH, A2[1])], L.tone(CAP, mx, 1.07, mz, k=1.1), w=1.0)


def _gate(P, d, c, L, kw):
    g = kw.get("gate", 0.0)
    ang = math.radians(100 * g)
    hx, hz = GX0, 0.0
    tip = (hx + math.cos(ang) * (GX1 - GX0), hz - math.sin(ang) * (GX1 - GX0))
    # the leaf as a thin slab from the hinge to its tip
    for y0, y1, col in ((0, .2, KICK), (.2, BH - .06, PANEL), (BH - .06, BH, CAP)):
        P.quad(d, c, [(hx, y0, hz), (tip[0], y0, tip[1]), (tip[0], y1, tip[1]), (hx, y1, hz)], L.tone(col, (hx + tip[0]) / 2, (y0 + y1) / 2, -.2), w=1.2)
    # the posts either side (steel)
    for x in (GX0, GX1):
        _box(P, d, c, L, x - .05, 0, -.14, x + .05, BH + .05, .02, (130, 136, 150), w=1.2)
    ch = kw.get("chain", 1.0)
    if ch <= 0:
        return
    z = -.17 if P.pos[2] < 0 else .06   # on whichever side we see it from (it is wrapped round the leaf's end and the post)
    if ch >= .99 and g < .02:   # chained shut: loops round the leaf's end and the post, padlock hanging
        pts = [(GX1 - .16, .66, z), (GX1 - .03, .76, z), (GX1 + .1, .68, z), (GX1 + .04, .54, z), (GX1 - .14, .52, z)]
        lk = (GX1 - .04, .36, z)
    else:                       # open: the chain hangs from the post
        pts = [(GX1 + .07, .7, z), (GX1 + .08, .54, z), (GX1 + .07, .38, z), (GX1 + .05, .24, z)]
        lk = (GX1 + .05, .12, z)
    dep = P.depth(*pts[0])
    if dep < .1:
        return
    wpx = max(1.2, P.F * .028 / dep)
    for a, b in zip(pts, pts[1:]):
        for i in range(3):
            u0, u1 = i / 3, (i + 1) / 3
            p0 = tuple(a[j] + (b[j] - a[j]) * u0 for j in range(3))
            p1 = tuple(a[j] + (b[j] - a[j]) * u1 for j in range(3))
            s0, s1 = P.p(*p0), P.p(*p1)
            rx_, ry_ = abs(s1[0] - s0[0]) / 2 + wpx * 1.2, abs(s1[1] - s0[1]) / 2 + wpx * 1.2
            ell(d, c, (s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2, rx_, ry_, fill=None, outline=OUT, w=wpx * 1.4)
            ell(d, c, (s0[0] + s1[0]) / 2, (s0[1] + s1[1]) / 2, rx_, ry_, fill=None, outline=L.tone((196, 200, 212), *p0, k=1.25), w=wpx * .8)
    sx, sy = P.p(*lk)
    r = P.F * .06 / max(.1, P.depth(*lk))
    arc(d, c, sx, sy - r * .9, r * .55, 180, 360, w=max(1.0, r * .24), fill=L.tone((196, 200, 210), *lk, k=1.25))
    rrect(d, c, sx - r * .75, sy - r * .9, sx + r * .75, sy + r * .55, r * .2, fill=L.tone((214, 170, 70), *lk, k=1.3), w=max(1.0, r * .12))


def _pole(P, d, c, L, x, z, kw, pa=False):
    rl = kw.get("rl", 1.0)
    _box(P, d, c, L, x - .09, 0, z - .09, x + .09, POLE_H, z + .09, (54, 58, 68), w=1.2)
    # the flood head, aimed at the middle of the ice
    tx, tz = (x * .55, 5.5 + (z - 5.5) * .55)
    hy = POLE_H + .1
    _box(P, d, c, L, x - .35, hy - .25, z - .35, x + .35, hy + .15, z + .35, (50, 54, 62), w=1.2)
    q = (x + (tx - x) * .06, hy - .2, z + (tz - z) * .06)
    dep = P.depth(*q)
    if dep > .5:
        sx, sy = P.p(*q)
        r = P.F * .3 / dep
        if rl > .02:
            glow(d, c, circle=(sx, sy, r * 4.5), col=(240, 244, 255), alpha=.28 * rl, blur=r * 2)
        ell(d, c, sx, sy, r, r * .7, fill=mix((70, 74, 86), (250, 252, 255), rl), w=1.2)
    if pa:  # the PA horn speaker: a grey cone pointing at the ice, its round dark mouth
        b = (x + .18, 6.05, z + .14)
        ax, ay, az = .62, -.2, .78
        n = math.sqrt(ax * ax + ay * ay + az * az)
        ax, ay, az = ax / n, ay / n, az / n
        m = (b[0] + ax * .75, b[1] + ay * .75, b[2] + az * .75)
        # two vectors across the axis
        ux, uy, uz = az, 0.0, -ax
        un = math.sqrt(ux * ux + uz * uz) or 1
        ux, uz = ux / un, uz / un
        vx, vy, vz = ay * uz - az * uy, az * ux - ax * uz, ax * uy - ay * ux
        ring = [(m[0] + (ux * math.cos(a) + vx * math.sin(a)) * .34, m[1] + (uy * math.cos(a) + vy * math.sin(a)) * .34,
                 m[2] + (uz * math.cos(a) + vz * math.sin(a)) * .34) for a in [i * math.pi / 12 for i in range(24)]]
        if P.depth(*b) > .3 and all(P.depth(*q) > .3 for q in ring):
            col = mix(L.tone((176, 180, 188), *m, k=1.1), (150, 156, 168), .5)
            sb = P.p(*b)
            sr = [P.p(*q) for q in ring]
            # the cone: the base point joined to the ring's outline (its convex hull)
            pts = sr + [sb]
            cx_ = sum(q[0] for q in pts) / len(pts); cy_ = sum(q[1] for q in pts) / len(pts)
            hull = sorted(pts, key=lambda q: math.atan2(q[1] - cy_, q[0] - cx_))
            from .chars_nye import _hull
            poly(d, c, _hull(pts), col, w=1.6)
            facing = (P.pos[0] - m[0]) * ax + (P.pos[1] - m[1]) * ay + (P.pos[2] - m[2]) * az > 0
            poly(d, c, sr, L.tone((40, 40, 48), *m) if facing else col, w=1.6)
            if facing:
                inner = [P.p(m[0] - ax * .05 + (q[0] - m[0]) * .55, m[1] - ay * .05 + (q[1] - m[1]) * .55, m[2] - az * .05 + (q[2] - m[2]) * .55) for q in ring]
                poly(d, c, inner, (22, 22, 28), w=0)
                for kk in (.75, .9):  # ridges inside the bell
                    rr = [P.p(m[0] - ax * .02 + (q[0] - m[0]) * kk, m[1] - ay * .02 + (q[1] - m[1]) * kk, m[2] - az * .02 + (q[2] - m[2]) * kk) for q in ring]
                    line(d, c, rr + rr[:1], w=1.4, fill=(70, 72, 82))
            P.seg(d, c, (x + .09, 6.1, z + .05), b, w=max(1.0, P.F * .05 / P.depth(*b)), fill=(54, 58, 68))


def _strings(P, d, c, L, t, kw, mirror=False):
    """Strings of big coloured bulbs between the pole tops, sagging."""
    pairs = [(POLES[0], POLES[1]), (POLES[2], POLES[3]), (POLES[0], POLES[3]), (POLES[1], POLES[2]), (POLES[0], POLES[2]), (POLES[1], POLES[3])]
    for si, ((x0, z0), (x1, z1)) in enumerate(pairs):
        L_ = math.hypot(x1 - x0, z1 - z0)
        n = int(L_ / .9)
        pts = []
        for i in range(n + 1):
            u = i / n
            pts.append((x0 + (x1 - x0) * u, POLE_H - .6 - 1.4 * math.sin(math.pi * u), z0 + (z1 - z0) * u))
        for a, b in zip(pts, pts[1:]):
            if P.depth(*a) > .2 and P.depth(*b) > .2:
                P.seg(d, c, a, b, w=1.0, fill=(30, 32, 40))
        for i, q in enumerate(pts[1:-1]):
            dep = P.depth(q[0], q[1] - .08, q[2])
            if dep < .4:
                continue
            col = BULBS[(i + si) % len(BULBS)]
            sx, sy = P.p(q[0], q[1] - .08, q[2])
            r = max(1.2, P.F * .05 / dep)
            if dep < 14:
                glow(d, c, circle=(sx, sy, r * 3), col=col, alpha=.25, blur=r)
            circ(d, c, sx, sy, r, fill=mix(col, (255, 255, 255), .35), w=0)


TREE_LIGHTS = [(_h(i, 11), _h(i, 12)) for i in range(150)]


def _tree(P, d, c, L, t, kw, mirror=False):
    x, z, h, R = TREE
    dep = P.depth(x, h * .4, z)
    if dep < .5:
        return
    if abs(P.f[1]) > .9:  # from straight above: rings of branches getting smaller towards the top, the star in the middle
        for i in range(6):
            y0 = h * (.08 + i * .14)
            r = R * (1 - i / 6 * .82)
            cx_, cy_ = P.p(x, y0, z)
            rr = P.F * r / max(.5, P.depth(x, y0, z))
            circ(d, c, cx_, cy_, rr, fill=L.tone((34 + i * 4, 84 + i * 4, 56), x, y0, z), w=1.6)
        for i, (a, b) in enumerate(TREE_LIGHTS):
            yy = h * (.08 + b * .82)
            rr = R * (1 - (yy - h * .08) / (h * .86)) * .92
            q = (x + math.cos(a * 6.283) * rr, yy, z + math.sin(a * 6.283) * rr)
            qx, qy = P.p(*q)
            circ(d, c, qx, qy, max(1.0, P.F * .07 / max(.5, P.depth(*q))), fill=BULBS[i % len(BULBS)], w=0)
        return
    vx, vz = P.pos[0] - x, P.pos[2] - z
    n = math.hypot(vx, vz) or 1
    vx, vz = vx / n, vz / n
    px, pz = -vz, vx
    sx, sy = P.p(x, h * .45, z)
    glow(d, c, circle=(sx, sy, P.F * h * .55 / dep), col=(255, 190, 120), alpha=.14, blur=P.F * 1.5 / dep)
    _box(P, d, c, L, x - .3, 0, z - .3, x + .3, 1.2, z + .3, (70, 52, 40), w=1.2)
    tiers = 6
    for i in range(tiers):
        y0 = h * (.08 + i * .14)
        r = R * (1 - i / tiers * .82)
        tip = (x, y0 + h * .28, z)
        bl = (x - px * r, y0, z - pz * r)
        br = (x + px * r, y0, z + pz * r)
        fr = (x + vx * r, y0 - .15, z + vz * r)
        col = L.tone((34, 84, 56), x, y0 + .6, z, k=1.0)
        poly(d, c, [P.p(*bl), P.p(*tip), P.p(*br), P.p(*fr)], col, w=1.6)
        for j in range(5):  # snow on the branch tips
            u = (j + .5) / 5
            q = (bl[0] + (br[0] - bl[0]) * u + vx * r * .35 * math.sin(math.pi * u), y0 - .05, bl[2] + (br[2] - bl[2]) * u + vz * r * .35 * math.sin(math.pi * u))
            if P.depth(*q) > .3:
                qx, qy = P.p(*q)
                ell(d, c, qx, qy, P.F * .28 / P.depth(*q), P.F * .07 / P.depth(*q), fill=L.tone(SNOW, *q), w=0)
    for i, (a, b) in enumerate(TREE_LIGHTS):  # bulbs on the cone, only the side facing us
        yy = h * (.08 + b * .82)
        rr = R * (1 - (yy - h * .08) / (h * .86)) * .92
        ang = a * 2 * math.pi
        ox, oz = math.cos(ang), math.sin(ang)
        if ox * vx + oz * vz < .15:
            continue
        q = (x + ox * rr, yy, z + oz * rr)
        dq = P.depth(*q)
        if dq < .5:
            continue
        qx, qy = P.p(*q)
        col = BULBS[i % len(BULBS)]
        tw = .75 + .25 * math.sin(t * 1.7 + i)
        rad = max(1.0, P.F * .07 / dq)
        glow(d, c, circle=(qx, qy, rad * 2.6), col=col, alpha=.3 * tw, blur=rad)
        circ(d, c, qx, qy, rad, fill=mix(col, (255, 255, 255), .3 * tw), w=0)
    q = (x, h * .08 + h * .86 + .25, z)   # the star
    if P.depth(*q) > .5:
        qx, qy = P.p(*q)
        r = P.F * .45 / P.depth(*q)
        glow(d, c, circle=(qx, qy, r * 2.5), col=(255, 220, 120), alpha=.35, blur=r)
        pts = []
        for i in range(10):
            a = -math.pi / 2 + i * math.pi / 5
            rr = r if i % 2 == 0 else r * .45
            pts.append((qx + math.cos(a) * rr, qy + math.sin(a) * rr * (-1 if mirror else 1)))
        poly(d, c, pts, (255, 220, 90), w=1.4)


def _hut(P, d, c, L, kw):
    x0, x1, z0, z1, h = HUT
    _box(P, d, c, L, x0, 0, z0, x1, h, z1, (150, 52, 46), w=1.4)
    # pitched roof with snow
    rid = h + .7
    for zz0, zz1 in ((z0 - .2, (z0 + z1) / 2), ((z0 + z1) / 2, z1 + .2)):
        pass
    P.quad(d, c, [(x0 - .2, h, z0 - .2), (x1 + .2, h, z0 - .2), (x1 + .2, rid, (z0 + z1) / 2), (x0 - .2, rid, (z0 + z1) / 2)], L.tone(SNOW, (x0 + x1) / 2, h, z0), w=1.2)
    P.quad(d, c, [(x0 - .2, h, z1 + .2), (x1 + .2, h, z1 + .2), (x1 + .2, rid, (z0 + z1) / 2), (x0 - .2, rid, (z0 + z1) / 2)], L.tone(SNOW, (x0 + x1) / 2, h, z1, k=1.05), w=1.2)
    for xx in (x0 - .2, x1 + .2):
        P.quad(d, c, [(xx, h, z0 - .2), (xx, rid, (z0 + z1) / 2), (xx, h, z1 + .2)], L.tone((130, 44, 40), xx, h, z1), w=1.2)
    # the lit service window facing the rink (+z), with its counter and the sign above
    wz = z1 + .02
    if P.pos[2] > z1:
        P.quad(d, c, [(x0 + .5, 1.0, wz), (x1 - .5, 1.0, wz), (x1 - .5, 1.9, wz), (x0 + .5, 1.9, wz)], (255, 214, 150), w=1.4)
        for j in range(4):  # skates hanging inside
            sx_ = x0 + .8 + j * .4
            P.seg(d, c, (sx_, 1.85, wz + .01), (sx_, 1.55, wz + .01), w=1.0, fill=(120, 100, 80))
            P.quad(d, c, [(sx_ - .08, 1.55, wz + .01), (sx_ + .1, 1.55, wz + .01), (sx_ + .1, 1.42, wz + .01), (sx_ - .08, 1.42, wz + .01)], (240, 238, 230), w=1.0)
        _box(P, d, c, L, x0 + .4, .95, z1, x1 - .4, 1.02, z1 + .3, (110, 80, 56), w=1.2)
        P.quad(d, c, [(x0 + .3, 2.05, wz), (x1 - .3, 2.05, wz), (x1 - .3, 2.4, wz), (x0 + .3, 2.4, wz)], L.tone((30, 60, 40), (x0 + x1) / 2, 2.2, wz, k=1.3), w=1.2)
        for j in range(5):  # the painted letters (SKATES) as little white blocks: readable as a sign at this size
            a = x0 + .55 + j * .4
            P.quad(d, c, [(a, 2.13, wz + .01), (a + .25, 2.13, wz + .01), (a + .25, 2.32, wz + .01), (a, 2.32, wz + .01)], L.tone((236, 232, 214), a, 2.2, wz, k=1.3), w=0)


def _bench(P, d, c, L, x, z):
    _box(P, d, c, L, x - 1.0, .4, z - .2, x + 1.0, .46, z + .2, (110, 76, 50), w=1.2)
    for xx in (x - .85, x + .85):
        _box(P, d, c, L, xx - .05, 0, z - .18, xx + .05, .4, z + .18, (50, 50, 56), w=1.0)
    _box(P, d, c, L, x - 1.02, .46, z - .22, x + 1.02, .52, z + .22, SNOW, w=1.0)


def _scraper(P, d, c, L, kw):
    sc = kw.get("scraper")
    if not sc or sc[3] <= 0:
        return
    x, z, yaw = sc[0], sc[1], math.radians(sc[2])
    ca, sa = math.cos(yaw), math.sin(yaw)
    def W_(u, v, y):
        return (x + u * ca - v * sa, y, z + u * sa + v * ca)
    P.quad(d, c, [W_(-.45, 0, .02), W_(.45, 0, .02), W_(.45, 0, .2), W_(-.45, 0, .2)], L.tone((40, 70, 150), x, .1, z), w=1.2)
    P.seg(d, c, W_(0, .02, .1), W_(0, 1.5, .03), w=max(1.0, P.F * .03 / max(.3, P.depth(x, .1, z))), fill=L.tone((160, 120, 70), x, .1, z))


def _shadow(P, d, c, x, y, z):
    dep = P.depth(x, y, z)
    if dep > .5:
        glow(d, c, [P.p(x + math.cos(a) * .34, y + .004, z + math.sin(a) * .22) for a in [i * math.pi / 8 for i in range(16)]],
             col=(40, 50, 80), alpha=.3, blur=P.F * .03 / dep)


def _items(P, d, c, L, t, kw, _cast, mirror=False):
    """Everything standing on the ground, depth-sorted (far first)."""
    items = []
    for a, b in SEGS:
        mx, mz = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        items.append((P.depth(mx, .5, mz), (lambda a=a, b=b: _board(P, d, c, L, a, b, mirror))))
    items.append((P.depth((GX0 + GX1) / 2, .5, -.05), lambda: _gate(P, d, c, L, kw)))
    for i, (x, z) in enumerate(POLES):
        items.append((P.depth(x, 2.0, z), (lambda x=x, z=z, i=i: _pole(P, d, c, L, x, z, kw, pa=(i == 0)))))
    items.append((P.depth(-12.0, 1.2, -5.4), lambda: _hut(P, d, c, L, kw)))
    items.append((P.depth(-1.5, .4, -1.8), lambda: _bench(P, d, c, L, -1.5, -1.8)))
    items.append((P.depth(TREE[0], 2.5, TREE[1]), lambda: _tree(P, d, c, L, t, kw, mirror)))
    if kw.get("scraper"):
        sc = kw["scraper"]
        items.append((P.depth(sc[0], .1, sc[1]) + .3, lambda: _scraper(P, d, c, L, kw)))
    for q in _cast:
        x, y, z, fn = q
        mode = fn._actor.get("refl", 1) if hasattr(fn, "_actor") else 1
        if "sink" in fn._actor:  # sinking into / rising out of the ice: kept apart from the actor's own drawing kwargs
            fn._sink = fn._actor.pop("sink")
        sink = getattr(fn, "_sink", None)
        if mirror and mode == 0 or not mirror and mode in (2, 3):
            continue
        if mirror:
            if sink is not None and sink > 0 and mode != 3:
                continue
            def go(fn=fn, mode=mode, sink=sink):
                _mirror_actor(d, c, fn, under=(mode == 3), sink=(1.0 if sink is None else sink) if mode == 3 else 1.0)
        else:
            def go(x=x, y=y, z=z, fn=fn, sink=sink):
                if sink is not None and sink > 0:
                    _sunk_actor(d, c, fn, sink)
                    return
                if abs(P.f[1]) < .95:
                    _shadow(P, d, c, x, y, z)
                fn()
        items.append((P.depth(x, y + .9, z) - fn._actor.get("zbias", 0.0), go))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()


def _sunk_actor(d, c, fn, k):
    """The actor pushed down into the ice by k (0..1) of its height: only the part still above the ice shows."""
    if k >= .995:
        return
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    a = fn._actor
    fn._draw(ImageDraw.Draw(layer))
    bb = layer.getbbox()
    if not bb:
        return
    fy = int(c.p(a.get("x", 360), a.get("y", 1100))[1])
    hgt = fy - bb[1]
    dy = int(hgt * k)
    part = layer.crop((bb[0], bb[1], bb[2], max(bb[1] + 1, fy - dy)))
    if part.size[1] > 1 and fy - dy > bb[1]:
        img.paste(part, (bb[0], bb[1] + dy), part)


def _mirror_actor(d, c, fn, under=False, sink=1.0):
    """Draw a world actor upside down about its feet (its reflection in the ice). under: not flipped but somebody trapped
    under the ice right below that spot, upright, the top of its head against the ice (sink < 1: still going down, feet first:
    only the part already through shows)."""
    img = d._image
    a = fn._actor
    fy = c.p(a.get("x", 360), a.get("y", 1100))[1]
    if under:  # cold blue, dim, a little blurred, pressed up under the surface
        y0, sc = a.get("y", 1100), a.get("s", 1.0)
        a["y"] = y0 + 404 * sc * sink      # move the drawing down so its top is at the ice (or still above it while sinking)
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        fn._draw(ImageDraw.Draw(layer))
        a["y"] = y0
        fy_i = int(max(0, min(img.size[1] - 1, fy)))
        part = layer.crop((0, fy_i, img.size[0], img.size[1]))
        if not part.getbbox():
            return
        r, g, b, al = part.split()
        part = Image.merge("RGBA", (r.point(lambda v: int(v * .42 + 10)), g.point(lambda v: int(v * .5 + 16)), b.point(lambda v: int(v * .7 + 40)),
                                    al.point(lambda v: int(v * .8))))
        part = part.filter(ImageFilter.GaussianBlur(c.ss * .9))
        img.paste(part, (0, fy_i + int(c.ss * 2)), part)
        return
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    fn._draw(ImageDraw.Draw(layer))
    bb = layer.getbbox()
    if not bb:
        return
    part = layer.crop(bb).transpose(Image.FLIP_TOP_BOTTOM)
    y0 = int(2 * fy - bb[3])
    img.paste(part, (bb[0], y0), part)


def _ice_mask(P, c, size, kw, strong):
    m = Image.new("L", size, 0)
    md = ImageDraw.Draw(m)
    dust = kw.get("dust", 1.0)
    base_a = int(255 * min(1.0, (.12 + .5 * (1 - dust)) * strong))
    sp = P._clip([(x, 0, z) for x, z in OUTLINE])
    if len(sp) >= 3:
        md.polygon([c.p(*q) for q in sp], fill=base_a)
    for l in kw.get("lanes", []):
        x0, x1, z0, z1 = l
        if x1 - x0 < .02 or z1 - z0 < .02:
            continue
        sp = P._clip([(x0, 0, z0), (x1, 0, z0), (x1, 0, z1), (x0, 0, z1)])
        if len(sp) >= 3:
            md.polygon([c.p(*q) for q in sp], fill=int(255 * min(1.0, .58 * strong)))
    return m


def _reflection(P, d, c, t, kw, _cast):
    strong = kw.get("refl_k", 1.0)
    if strong <= 0 or P.pos[1] <= 0 or abs(P.f[1]) > .97:
        return
    img = d._image
    M = MirrorProj(P)
    L = light(kw)
    R = Image.new("RGB", img.size, (16, 18, 34))
    dr = ImageDraw.Draw(R)
    _shops(M, dr, c, L, kw) if abs(P.f[1]) < .9 else None
    _items(M, dr, c, L, t, kw, _cast, mirror=True)
    _strings(M, dr, c, L, t, kw, mirror=True)
    R = R.filter(ImageFilter.GaussianBlur(c.ss * .9))
    mask = _ice_mask(P, c, img.size, kw, strong)
    img.paste(R, (0, 0), mask)


def rink(d, c, t=0.0, _cast=(), **kw):
    P = rcam(kw)
    L = light(kw)
    _sky(P, d, c, t, kw)
    if abs(P.f[1]) < .9:
        _shops(P, d, c, L, kw)
    _ground(P, d, c, L, kw)
    _ice(P, d, c, L, kw)
    _reflection(P, d, c, t, kw, _cast)
    _tracks(P, d, c, L, t, kw)
    _items(P, d, c, L, t, kw, _cast)
    _strings(P, d, c, L, t, kw)
    _flakes(P, d, c, L, t, dict(kw, snowfall=kw.get("snowfall", .5)))


# ------------------------------------------------------------------ first person: looking down at his sneakers on the ice
def rfeet(d, c, t=0.0, glide=0.0, refl=1.0, rsmile=0.0, rlook=0.0, grab=0.0, frost=0.0, rl=0.0, shake=0.0, rin=1.0, **kw):
    from .chars_dog import pov_feet
    from . import characters as ch
    rect(d, c, -300, -300, W + 300, H + 300, fill=(40, 46, 74), w=0)
    off = (t * glide * 520) % 260
    # colored bulb reflections streaking on the glassy ice (they stream down past us while he glides)
    for i in range(14):
        col = BULBS[i % len(BULBS)]
        x = 40 + _h(i, 1) * 640
        y = (_h(i, 2) * 1560 + off * (1 + _h(i, 3))) % 1560 - 140
        glow(d, c, [(x - 10, y - 30 - 50 * glide), (x + 10, y - 30 - 50 * glide), (x + 12, y + 30), (x - 12, y + 30)], col=col, alpha=.35, blur=10)
        circ(d, c, x, y, 5, fill=mix(col, (255, 255, 255), .5), w=0)
    for i in range(26):  # scratches in the ice
        y = (_h(i, 6) * 1500 + off * 1.5) % 1500 - 110
        x = _h(i, 7) * 720
        line(d, c, [(x, y), (x + 60 + 80 * _h(i, 8), y + 20 * _h(i, 9) - 10)], w=1.4, fill=(150, 168, 200))
    if refl > 0:  # his reflection: feet meeting his, legs going away, his face looking up at us, small and far below
        layer = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        ch.nico(ld, c, 360, 1080, t, s=1.05, face=0, eyes="normal" if rsmile < .5 else "blank",
                mouth="grin" if rsmile > .5 else "flat", look=rlook)
        bb = layer.getbbox()
        if bb:
            part = layer.crop(bb)
            fy0 = c.p(0, 1080)[1]
            sc = lerp(.25, 1.0, rin)    # rin < 1: it is still further off, coming in under the ice
            nh = max(2, int(part.size[1] * 1.05 * sc))  # its feet meet his, its body goes away from us up the frame
            part = part.resize((max(2, int(part.size[0] * 1.2 * sc)), nh), Image.BILINEAR)
            dark = Image.new("RGBA", part.size, (40, 50, 90, 0))
            r, g, b, a = part.split()
            part = Image.merge("RGBA", (r.point(lambda v: int(v * .62)), g.point(lambda v: int(v * .66)), b.point(lambda v: int(v * .86)),
                                        a.point(lambda v: int(v * .82 * refl))))
            part = part.filter(ImageFilter.GaussianBlur(c.ss * .8))
            X = int(c.p(360, 0)[0] - part.size[0] / 2)
            d._image.paste(part, (X, int(fy0 - nh - c.s(40) - (1 - rin) * c.s(380))), part)
    if grab > 0:  # its own arm, under the ice, reaches down to his ankle and breaks through: frost cracks spread from there
        e = min(1.0, grab / .5)
        ax, ay = 548, 1190
        sh_ = (425, 818)                 # the reflection's right shoulder (under the ice)
        tip = (lerp(sh_[0] + 40, ax, e), lerp(sh_[1] + 60, ay, e))
        layer = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(layer)
        limb(ld, c, sh_, tip, 30, (130, 70, 60))
        d._image.paste(layer, (0, 0), layer.split()[3].point(lambda v: int(v * .7)))
        for i in range(9):  # cracks in the ice round the hole
            a_ = i * 2 * math.pi / 9 + .3
            L1 = (40 + 50 * _h(i, 30)) * e
            p1 = (ax + math.cos(a_) * L1, ay + math.sin(a_) * L1 * .5)
            p2 = (p1[0] + math.cos(a_ + .5) * L1 * .5, p1[1] + math.sin(a_ + .5) * L1 * .25)
            line(d, c, [(ax, ay), p1, p2], w=3, fill=(214, 226, 246))
    shake_x = math.sin(t * 50) * 3 * shake
    pov_feet(d, c, 360 + shake_x, 1060, t, s=1.3, shiver=shake > 0)
    if grab > 0:  # his own orange sleeve rises out of the ice, and the hand closes round his ankle (the jeans just below the sneaker)
        e = min(1.0, grab / .5)
        g = max(0.0, min(1.0, (grab - .5) / .35))
        ax, ay = 548, 1190                      # where the arm comes through the ice
        wx_, wy_ = lerp(ax, 548, e), lerp(ay, 1176, e)   # the wrist
        poly(d, c, [(ax - 30, ay + 10), (ax + 30, ay + 10), (wx_ + 22, wy_ + 4), (wx_ - 10, wy_ - 22)], (226, 98, 42), w=4)
        ell(d, c, ax, ay + 8, 31, 12, fill=(140, 60, 28), w=3)
        # palm against the outside of the leg, then four fingers wrapping over the front of the jeans
        px, py = lerp(wx_, 518, g), wy_
        hand_col = (238, 240, 246)
        poly(d, c, [(wx_ + 6, wy_ - 26), (px - 8, py - 40), (px - 14, py + 34), (wx_ + 6, wy_ + 22)], hand_col, w=4)
        for i in range(4):
            y0 = py - 30 + i * 20
            reach = lerp(18, 96, g)
            p1 = (px - reach * .6, y0 - 6 * g)
            p2 = (px - reach, y0 + 3)
            line(d, c, [(px - 4, y0), p1, p2], w=24, fill=OUT)
            line(d, c, [(px - 4, y0), p1, p2], w=16, fill=hand_col)
        line(d, c, [(px - 2, py + 30), (px - 30 - 20 * g, py + 50)], w=24, fill=OUT)   # thumb under the leg
        line(d, c, [(px - 2, py + 30), (px - 30 - 20 * g, py + 50)], w=16, fill=hand_col)
    if frost > 0:
        for i in range(int(60 * frost)):
            x, y = _h(i, 20) * 720, _h(i, 21) * 1280
            if (x - 360) ** 2 / 360 ** 2 + (y - 640) ** 2 / 640 ** 2 < .55:
                continue
            line(d, c, [(x, y), (x + 30 * (_h(i, 22) - .5), y + 30 * (_h(i, 23) - .5))], w=2, fill=(230, 240, 255))


# ------------------------------------------------------------------ close-up: his hands at the padlock
def rlock(d, c, t=0.0, key=0.0, open=0.0, shake=1.0, shape=0.0, **kw):
    # behind: the dark ice and the tree's coloured blur
    rect(d, c, -300, -300, W + 300, H + 300, fill=(26, 26, 44), w=0)
    for i in range(12):
        col = BULBS[i % len(BULBS)]
        glow(d, c, circle=(60 + _h(i, 1) * 600, 120 + _h(i, 2) * 380, 40 + 30 * _h(i, 3)), col=col, alpha=.22, blur=20)
    if shape > 0:  # her tall shape coming closer over the ice behind the gate: out of focus, but a woman in a dress with a bun
        s_ = .45 + .75 * shape
        cx, base = 470 - 60 * shape, 760 + 160 * shape
        lay = Image.new("RGBA", d._image.size, (0, 0, 0, 0))
        from .chars_rink import skater
        skater(ImageDraw.Draw(lay), c, cx, base, t, s=s_ * 1.2, face=0, smile=.8)
        lay = lay.filter(ImageFilter.GaussianBlur(c.ss * 3))
        d._image.paste(lay, (0, 0), lay.split()[3].point(lambda v: int(v * .85)))
    # the gate boards (white, red cap) across the lower half
    rect(d, c, -300, 760, W + 300, 1600, fill=(226, 228, 232), w=4)
    rect(d, c, -300, 744, W + 300, 776, fill=(180, 40, 42), w=4)
    line(d, c, [(380, 776), (380, 1600)], w=8, fill=(150, 152, 160))  # the gap between the leaf and the post
    jx = math.sin(t * 47) * 4 * shake
    jy = math.cos(t * 39) * 3 * shake
    # the chain round the post and the padlock
    pts = [(250, 930), (330, 900), (420, 890), (500, 905), (560, 940)]
    for a, b in zip(pts, pts[1:]):
        for i in range(3):
            u = (i + .5) / 3
            x, y = a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
            ell(d, c, x, y, 22, 13, fill=None, outline=(150, 156, 170), w=7)
            ell(d, c, x, y, 22, 13, fill=None, outline=OUT, w=2)
    lx, ly = 400 + jx * .5, 1010 + jy * .5
    sh = 26 * ease(open)
    arc(d, c, lx, ly - 52 - sh, 44, 180, 360, w=16, fill=OUT)
    arc(d, c, lx, ly - 52 - sh, 44, 180, 360, w=10, fill=(176, 180, 190))
    line(d, c, [(lx - 44, ly - 52 - sh), (lx - 44, ly - 30)], w=16, fill=OUT)
    line(d, c, [(lx - 44, ly - 52 - sh), (lx - 44, ly - 30)], w=10, fill=(176, 180, 190))
    line(d, c, [(lx + 44, ly - 52 - sh), (lx + 44, ly - 46 - sh * 0)], w=16, fill=OUT)
    line(d, c, [(lx + 44, ly - 52 - sh), (lx + 44, ly - 40)], w=10, fill=(176, 180, 190))
    rrect(d, c, lx - 66, ly - 46, lx + 66, ly + 74, 16, fill=(200, 156, 62), w=5)
    rrect(d, c, lx - 52, ly - 34, lx + 52, ly + 62, 12, fill=None, outline=(226, 186, 90), w=3)
    ell(d, c, lx, ly + 28, 10, 16, fill=OUT, w=0)
    # left hand holding the lock from below (palm, fingers wrapped round its bottom, thumb on its face)
    hx, hy = lx - 70 + jx, ly + 70 + jy
    limb(d, c, (hx - 170, hy + 340), (hx - 10, hy + 40), 92, (226, 98, 42))
    poly(d, c, [(hx - 60, hy - 30), (hx + 70, hy - 20), (hx + 120, hy + 6), (hx + 110, hy + 50), (hx - 40, hy + 70), (hx - 76, hy + 20)], (250, 250, 250), w=5)
    for i in range(3):
        line(d, c, [(hx + 10 + i * 34, hy - 8), (hx + 22 + i * 34, hy - 40)], w=5, fill=(200, 200, 206))
    line(d, c, [(hx - 30, hy - 10), (hx + 10, hy - 70)], w=34, fill=OUT)
    line(d, c, [(hx - 30, hy - 10), (hx + 10, hy - 70)], w=24, fill=(250, 250, 250))
    # right hand with the key, coming in from the right: a fist pinching the key's bow between thumb and finger
    kk = ease(key)
    kx, ky = lerp(lx + 160, lx + 6, kk) + jx * 1.6, lerp(ly - 10, ly + 20, kk) + jy * 1.6
    rrect(d, c, kx - 4, ky - 6, kx + 70, ky + 6, 3, fill=(200, 200, 210), w=3)
    for i in range(3):
        rect(d, c, kx + 8 + i * 14, ky + 4, kx + 16 + i * 14, ky + 14, fill=(200, 200, 210), w=2)
    circ(d, c, kx + 92, ky, 24, fill=(200, 200, 210), w=4)
    limb(d, c, (kx + 340, ky + 330), (kx + 150, ky + 50), 92, (226, 98, 42))
    # the fist: one rounded shape, curled fingers below the bow, knuckle lines
    poly(d, c, [(kx + 96, ky - 34), (kx + 150, ky - 44), (kx + 196, ky - 16), (kx + 198, ky + 40), (kx + 160, ky + 70), (kx + 108, ky + 62), (kx + 92, ky + 30)],
         (250, 250, 250), w=5)
    for i in range(3):
        arc(d, c, kx + 112 + i * 26, ky + 50, 14, 200, 340, w=3, fill=(190, 190, 196))
    # thumb lying along the top of the bow, its tip on the key
    line(d, c, [(kx + 150, ky - 30), (kx + 112, ky - 24), (kx + 84, ky - 10)], w=30, fill=OUT)
    line(d, c, [(kx + 150, ky - 30), (kx + 112, ky - 24), (kx + 84, ky - 10)], w=21, fill=(250, 250, 250))


SETS = {"rink": (rink, None), "rfeet": (rfeet, None), "rlock": (rlock, None)}
WORLD = {"rink": rcam}
LIGHTS = {"rink": actor_light}
