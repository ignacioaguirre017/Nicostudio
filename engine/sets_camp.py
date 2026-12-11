"""Campsite in the pines (ep008, 'Trail Cam'): the clearing with Nico's tent, the tree with the trail camera,
the inside of the tent, and Nico's phone (first person) for the photos the camera sends him.

The clearing and the tent are built in 3D (engine/proj.py, metres): the tent stands at the origin, its door
facing -Z; the trail camera is strapped to a pine 12 m (40 ft) away at (0.5, 1.0, -12.3), looking at the tent.
Every view of the clearing - the trail camera's own photos, the camera carried around, the overhead shot,
the low shot from the forest floor - uses the same layout.
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow
from .proj import Proj
from . import props
from .chars_camp import trailcam

GROUND = (40, 44, 34)
NEEDLES = (64, 56, 40)
PINE = (24, 40, 32)
PINE_L = (36, 56, 44)
TRUNK = (62, 46, 36)
SKY = (10, 13, 26)
FOG = (12, 16, 24)
TENT = (196, 118, 52)     # rust-orange rain fly
TENT_D = (156, 90, 40)
TENT_IN = (176, 104, 50)  # inside: the same fabric, lit through
FLOOR_IN = (70, 78, 92)

A, RIDGE, TZ = 1.1, 1.5, 1.3   # tent half-width, ridge height, half-length (metres)
CAM_TREE = (0.5, -12.3)
CAM_POS = (0.5, 1.0, -12.05)


def _trees():
    rnd = random.Random(8)
    out = []
    tries = 0
    while len(out) < 70 and tries < 4000:
        tries += 1
        X, Z = rnd.uniform(-22, 22), rnd.uniform(-24, 26)
        r = math.hypot(X, Z)
        if r < 5.2:
            continue
        # keep the line of sight from the trail camera to the tent (and a little around it) open
        if -12.8 < Z < 0 and abs(X - 0.5 * (1 + Z / 12.3)) < 1.6 + 0.08 * abs(Z):
            continue
        if abs(X - CAM_TREE[0]) < 1.4 and abs(Z - CAM_TREE[1]) < 1.4:
            continue
        if any(math.hypot(X - a, Z - b) < 2.0 for a, b, *_ in out):
            continue
        out.append((X, Z, rnd.uniform(9, 14), rnd.uniform(0.28, 0.42), rnd.random()))
    out.append((CAM_TREE[0], CAM_TREE[1], 13.0, 0.4, 0.5))
    # the pines right behind the tent, where it was standing in the first photo
    out += [(-2.6, 6.0, 12.0, 0.36, 0.2), (2.9, 7.4, 11.0, 0.33, 0.7), (-0.4, 9.6, 13.0, 0.4, 0.4)]
    return out


TREES = _trees()


def _ferns():
    rnd = random.Random(21)
    out = []
    while len(out) < 90:
        X, Z = rnd.uniform(-12, 12), rnd.uniform(-13, 12)
        if abs(X) < A + 0.6 and abs(Z) < TZ + 0.7:
            continue
        if abs(X - CAM_TREE[0]) < 0.6 and abs(Z - CAM_TREE[1]) < 0.6:
            continue
        out.append((X, Z, rnd.uniform(0.35, 0.75), rnd.random()))
    return out


FERNS = _ferns()


def _fern(P, d, c, X, Z, h, seed, pal, ir, t):
    dep = P.depth(X, 0.2, Z)
    if dep < 0.4:
        return
    (bx, by), sc = P.place(X, Z)
    col = _fog(pal["fern"], dep, ir)
    n = 7
    for i in range(n):
        a = math.radians(-160 + i * (140 / (n - 1)) + math.sin(t * 0.8 + seed * 9) * 3)
        ln = h * 200 * sc * (0.75 + 0.25 * math.sin(i * 1.7 + seed * 5))
        tip = (bx + math.cos(a) * ln, by + math.sin(a) * ln * 0.75)
        mid = (bx + math.cos(a) * ln * 0.55, by + math.sin(a) * ln * 0.75 - ln * 0.18)
        line(d, c, [(bx, by), mid, tip], w=max(1.0, 7 * sc), fill=col)


def _fog(col, depth, ir=False):
    if ir:  # the infrared flash only reaches so far: things fade to black with distance
        return mix(col, (6, 6, 6), max(0.0, min(0.92, (depth - 6) / 14)))
    return mix(col, FOG, max(0.0, min(0.85, (depth - 3) / 22)))


def _pal(ir):
    if ir:  # what the infrared camera sees: leaves and skin glow, the sky is black
        return dict(ground=(104, 104, 96), needles=(128, 124, 112), pine=(84, 92, 84), pine_l=(110, 118, 108),
                    trunk=(116, 108, 98), tent=(176, 176, 166), tent_d=(150, 150, 140), sky=(4, 4, 4),
                    fern=(150, 160, 140))
    return dict(ground=GROUND, needles=NEEDLES, pine=PINE, pine_l=PINE_L, trunk=TRUNK, tent=TENT, tent_d=TENT_D,
                sky=SKY, fern=(44, 66, 44))


def camp_cam(view, kw):
    if view == "trail":     # the trail camera on its tree, looking at the tent
        return Proj(CAM_POS, pitch=kw.get("pitch", 3.0), yaw=kw.get("yaw", -1.0), F=kw.get("F", 820))
    if view == "near":      # a photo taken from right beside the tent (the camera has been carried there)
        return Proj((1.75, 1.45, -2.6), pitch=13, yaw=-33, F=560)
    if view == "carry":     # the camera in its hands, walking (cam_x / cam_z / yaw animate; bob = its stride)
        bob = kw.get("bob", 0.0)
        tt = kw.get("_t", 0.0)
        return Proj((kw.get("cam_x", 3.0), kw.get("cam_y", 1.5) + math.sin(tt * 4.2) * 0.035 * bob,
                     kw.get("cam_z", -7.0)), pitch=kw.get("pitch", 8) + math.sin(tt * 2.1) * 0.8 * bob,
                    yaw=kw.get("yaw", -20) + math.sin(tt * 2.1 + 1) * 1.2 * bob, F=kw.get("F", 560))
    if view == "tree":      # normal night view of the trunk where the camera was strapped
        return Proj((kw.get("cam_x", 0.62), kw.get("cam_y", 1.2), kw.get("cam_z", -9.6)), pitch=kw.get("pitch", 4),
                    yaw=180 + kw.get("yaw", -3), F=kw.get("F", 600))
    if view == "crane":     # behind the camera's tree, craning down: the tree in front, the tent 12 m away
        return Proj((kw.get("cam_x", 2.3), kw.get("cam_y", 4.0), kw.get("cam_z", -11.2)), pitch=kw.get("pitch", 20),
                    yaw=kw.get("yaw", -14), F=kw.get("F", 560))
    if view == "ground":    # low, on the forest floor, looking up at the glowing tent
        return Proj((kw.get("cam_x", 3.1), 0.16, kw.get("cam_z", -3.2)), pitch=-3, yaw=kw.get("yaw", -42), F=520)
    if view == "top":       # straight down through the canopy (screen up = +Z)
        return Proj((kw.get("cam_x", 0.2), kw.get("cam_y", 17.0), kw.get("cam_z", -3.6)), pitch=90, yaw=0,
                    F=kw.get("F", 560))
    return Proj((0.4, 1.6, -9.0), pitch=4, yaw=-2, F=560)  # 'wide'


def _tent(P, d, c, pal, ir, glow_k=0.0, shadow=None, t=0.0):
    """A-frame tent: rust-orange fly, zipped D-shaped door facing -Z, guy lines. glow_k: lit from inside."""
    base = pal["tent"]
    if glow_k > 0 and not ir:
        base = mix(base, (255, 186, 96), 0.55 * glow_k)
    faces = [
        ([(-A, 0, -TZ), (-A, 0, TZ), (0, RIDGE, TZ), (0, RIDGE, -TZ)], (-RIDGE, A, 0), 0.82),
        ([(A, 0, -TZ), (A, 0, TZ), (0, RIDGE, TZ), (0, RIDGE, -TZ)], (RIDGE, A, 0), 0.94),
        ([(-A, 0, -TZ), (A, 0, -TZ), (0, RIDGE, -TZ)], (0, 0, -1), 1.0),
        ([(-A, 0, TZ), (A, 0, TZ), (0, RIDGE, TZ)], (0, 0, 1), 0.88),
    ]
    cx_, cy_, cz_ = P.pos
    vis = []
    for pts, n, k in faces:
        m = [sum(q[i] for q in pts) / len(pts) for i in range(3)]
        if n[0] * (cx_ - m[0]) + n[1] * (cy_ - m[1]) + n[2] * (cz_ - m[2]) > 0:
            vis.append((P.depth(*m), pts, n, k))
    # guy lines + stakes (behind the fly)
    for sx in (-1, 1):
        for sz in (-1, 1):
            P.seg(d, c, (0, RIDGE, sz * TZ), (sx * 0.6, 0, sz * (TZ + 1.0)), w=1.2, fill=(150, 150, 140))
    for dep, pts, n, k in sorted(vis, key=lambda v: -v[0]):
        P.quad(d, c, pts, _fog(shade(base, k), dep, ir), w=3)
        if n[2] == 0:  # seams and a tie-out patch on the side panels
            sx = 1 if n[0] > 0 else -1
            for zz in (-0.45, 0.45):
                P.seg(d, c, (sx * A * 0.02, RIDGE * 0.98, zz), (sx * A, 0.0, zz), w=1.4, fill=shade(base, k * 0.8))
            if shadow is not None and sx > 0 and glow_k > 0 and not ir:  # Nico's shadow thrown on the fabric by his phone
                yy = 0.72
                X, Y = P.p(A * (1 - yy / RIDGE) + 0.01, yy, shadow)
                sc = P.F / max(0.3, P.depth(A, yy, shadow)) / 200 * 0.75
                sh = shade(base, 0.5)
                glow(d, c, circle=(X, Y - 60 * sc, 34 * sc), col=sh, alpha=0.9, blur=3 * sc)          # head
                glow(d, c, [(X - 40 * sc, Y - 96 * sc), (X + 30 * sc, Y - 104 * sc), (X + 76 * sc, Y - 86 * sc),
                            (X + 74 * sc, Y - 78 * sc), (X - 36 * sc, Y - 78 * sc)], col=sh, alpha=0.9, blur=2 * sc)  # cap
                glow(d, c, [(X - 70 * sc, Y + 60 * sc), (X - 50 * sc, Y - 12 * sc), (X - 14 * sc, Y - 26 * sc),
                            (X + 14 * sc, Y - 26 * sc), (X + 50 * sc, Y - 12 * sc), (X + 70 * sc, Y + 60 * sc)],
                     col=sh, alpha=0.9, blur=3 * sc)                                                    # shoulders
                glow(d, c, [(X + 20 * sc, Y - 4 * sc), (X + 60 * sc, Y - 30 * sc), (X + 64 * sc, Y - 16 * sc),
                            (X + 26 * sc, Y + 10 * sc)], col=sh, alpha=0.9, blur=2 * sc)                # phone arm
        if n[2] < 0:  # door: zipped D shape
            dpts = [(-0.62, 0.02, -TZ - 0.004)]
            for i in range(9):
                a = math.pi * i / 8
                dpts.append((-0.62 * math.cos(a) * (1 - 0.2 * math.sin(a)), 0.18 + 1.02 * math.sin(a) ** 0.8, -TZ - 0.004))
            dpts.append((0.62, 0.02, -TZ - 0.004))
            for a_, b_ in zip(dpts, dpts[1:]):
                P.seg(d, c, a_, b_, w=1.6, fill=shade(base, 0.6))
            P.seg(d, c, (0, 0.02, -TZ - 0.005), (0, 1.2, -TZ - 0.005), w=1.4, fill=shade(base, 0.6))
            zx, zy = P.p(0.04, 0.9, -TZ - 0.006)
            circ(d, c, zx, zy, max(1.5, P.F * 0.012 / max(0.3, P.depth(0, 0.9, -TZ))), fill=(210, 210, 210), w=1)
    if glow_k > 0 and not ir:
        gx, gy = P.p(0, 0.6, 0)
        glow(d, c, circle=(gx, gy, P.F * 1.5 / max(0.5, P.depth(0, 0.6, 0))), col=(255, 180, 90), alpha=0.18 * glow_k,
             blur=30)


def _pine(P, d, c, X, Z, h, r, seed, pal, ir, t):
    dep = P.depth(X, 1.0, Z)
    if dep < 0.25:
        return
    (bx, by), sc = P.place(X, Z)
    tx, ty = P.p(X, h, Z)
    tw = r * 200 * sc
    trunk = _fog(pal["trunk"], dep, ir)
    poly(d, c, [(bx - tw, by), (bx + tw, by), (tx + tw * 0.3, ty), (tx - tw * 0.3, ty)], trunk, w=2)
    for k in range(3):  # bark lines
        line(d, c, [(bx - tw * 0.5 + k * tw * 0.5, by - 4), (tx - tw * 0.1 + k * tw * 0.1, ty)], w=1.2,
             fill=shade(trunk, 0.8))
    rnd = random.Random(int(seed * 1000))
    pine, pine_l = _fog(pal["pine"], dep, ir), _fog(pal["pine_l"], dep, ir)
    n = 6
    sway = math.sin(t * 0.6 + seed * 6) * 0.08
    for i in range(n):  # tiers of branches, widest low down (the lowest starts high: these are old pines)
        y0 = h * (0.34 + 0.11 * i)
        wd = (2.3 - 0.32 * i) * (0.8 + 0.4 * rnd.random())
        lx, ly = P.p(X - wd + sway, y0, Z)
        rx_, ry_ = P.p(X + wd + sway, y0, Z)
        cx_, cy_ = P.p(X + sway * 0.5, y0 + 1.6, Z)
        dip = 0.25 * 200 * sc
        pts = [(lx, ly), (cx_, cy_), (rx_, ry_), ((rx_ + cx_) / 2, ry_ + dip * 0.5), ((lx + cx_) / 2, ly + dip * 0.5)]
        poly(d, c, pts, pine, w=2)
        line(d, c, [(lx + (cx_ - lx) * 0.15, ly - 2), (cx_, cy_ + 3), (rx_ - (rx_ - cx_) * 0.15, ry_ - 2)], w=1.5, fill=pine_l)


def _pine_top(P, d, c, X, Z, h, seed, pal, ir, t):
    """A pine seen from straight above: a dark star of branches around the trunk tip."""
    rnd = random.Random(int(seed * 1000) + 3)
    for layer, (hh, rr, col) in enumerate(((h * 0.5, 2.4, pal["pine"]), (h * 0.75, 1.6, shade(pal["pine"], 1.12)),
                                           (h * 0.95, 0.8, pal["pine_l"]))):
        cx_, cy_ = P.p(X, hh, Z)
        dep = P.depth(X, hh, Z)
        if dep < 0.3:
            continue
        sc = P.F / dep
        pts = []
        nb = 11
        for i in range(nb * 2):
            a = math.pi * i / nb + seed * 3 + math.sin(t * 0.5 + seed * 7) * 0.02
            r = rr * (1.0 if i % 2 == 0 else 0.55) * (0.85 + 0.3 * rnd.random())
            pts.append((cx_ + math.cos(a) * r * sc, cy_ + math.sin(a) * r * sc))
        poly(d, c, pts, col, w=2)


def camp(d, c, t=0.0, view="trail", ir=False, glow_k=0.0, strap="cam", split=None, shadow=None, moon=True,
         strap_swing=0.0, **kw):
    kw["_t"] = t
    """Back layer of the clearing. ir: infrared trail-camera palette (use with the shot's 'nightvision').
    glow_k: Nico's phone light inside the tent. strap: 'cam' (camera on the tree), 'empty' (just the strap).
    split: depth in metres - trees nearer than this (and the tent, if nearer) go to the front layer, so an
    actor standing between them is layered correctly. shadow: z of Nico's shadow on the tent wall."""
    P = camp_cam(view, kw)
    pal = _pal(ir)
    if view != "top":
        rect(d, c, -400, -900, W + 400, H + 900, fill=pal["sky"], w=0)
        if moon and not ir:
            mx, my = P.p(-30, 26, 60)
            glow(d, c, circle=(mx, my, 160), col=(140, 160, 210), alpha=0.18, blur=50)
            circ(d, c, mx, my, 26, fill=(226, 228, 214), w=0)
            rnd = random.Random(3)
            for i in range(40):
                sx, sy = P.p(rnd.uniform(-60, 60), rnd.uniform(10, 40), 60)
                circ(d, c, sx, sy, 1.2, fill=(200, 210, 230), w=0)
    G = 40
    P.quad(d, c, [(-G, 0, -G), (G, 0, -G), (G, 0, G), (-G, 0, G)], _fog(pal["ground"], 24, ir), w=0)
    if view != "top":  # bands of ground getting darker with distance (the flash / moonlight falls off)
        cxp, _, czp = P.pos
        fwd = (P.f[0], P.f[2])
        nf = math.hypot(*fwd) or 1.0
        fwd = (fwd[0] / nf, fwd[1] / nf)
        side = (fwd[1], -fwd[0])
        for k in range(22, 0, -1):
            r0, r1 = k * 1.0, (k + 1) * 1.0
            q = [(cxp + fwd[0] * r0 + side[0] * a * 40, 0, czp + fwd[1] * r0 + side[1] * a * 40) for a in (-1, 1)]
            q += [(cxp + fwd[0] * r1 + side[0] * a * 40, 0, czp + fwd[1] * r1 + side[1] * a * 40) for a in (1, -1)]
            P.quad(d, c, q, _fog(shade(pal["ground"], 1.0 + 0.25 * (1 - k / 22) * (1 if ir else 0.3)), r0 + 0.5, ir), w=0)
    rnd = random.Random(5)
    for i in range(520 if view != "top" else 160):  # pine needles, twigs and cones on the ground
        X, Z = rnd.uniform(-14, 14), rnd.uniform(-14, 14)
        dep = P.depth(X, 0, Z)
        if dep < 0.3 or dep > 22:
            continue
        a = rnd.uniform(0, math.pi)
        ln = rnd.uniform(0.08, 0.3)
        P.seg(d, c, (X, 0.002, Z), (X + math.cos(a) * ln, 0.002, Z + math.sin(a) * ln), w=1.4,
              fill=_fog(pal["needles"], dep, ir))
    for X, Z, r in ((-2.4, -2.0, 0.5),):  # fire ring of stones (cold) with charred logs
        for i in range(10):
            a = 2 * math.pi * i / 10
            P.box(d, c, X + math.cos(a) * r - 0.08, 0, Z + math.sin(a) * r - 0.06, X + math.cos(a) * r + 0.08, 0.12,
                  Z + math.sin(a) * r + 0.06, _fog((96, 92, 86) if not ir else (150, 150, 144), P.depth(X, 0, Z), ir), w=1.5)
        P.box(d, c, X - 0.3, 0, Z - 0.06, X + 0.3, 0.08, Z + 0.06, _fog((30, 24, 20) if not ir else (60, 60, 56),
              P.depth(X, 0, Z), ir), w=1.2)
    # cooler and a folding camp chair by the fire
    P.box(d, c, -1.5, 0, -3.1, -1.0, 0.36, -2.75, _fog((60, 110, 160) if not ir else (160, 160, 150), P.depth(-1.2, 0, -3), ir),
          w=2)
    P.box(d, c, -1.5, 0.36, -3.1, -1.0, 0.4, -2.75, _fog((236, 236, 230), P.depth(-1.2, 0, -3), ir), w=1.5)
    items = []
    tent_dep = P.depth(0, 0.6, 0)
    for (X, Z, h, r, seed) in TREES:
        items.append((P.depth(X, 1.0, Z), "tree", (X, Z, h, r, seed)))
    items.append((tent_dep, "tent", None))
    if view != "top":
        for (X, Z, h, seed) in FERNS:
            items.append((P.depth(X, 0.2, Z), "fern", (X, Z, h, seed)))
    items.sort(key=lambda v: -v[0])
    camp._front_items = []
    for dep, kind, args in items:
        if split is not None and dep < split:
            camp._front_items.append((dep, kind, args))
            continue
        _draw_item(P, d, c, kind, args, pal, ir, t, view, glow_k, shadow, strap, strap_swing)


def _draw_item(P, d, c, kind, args, pal, ir, t, view, glow_k, shadow, strap, strap_swing):
    if kind == "tent":
        _tent(P, d, c, pal, ir, glow_k=glow_k, shadow=shadow, t=t)
        return
    if kind == "fern":
        _fern(P, d, c, *args, pal, ir, t)
        return
    X, Z, h, r, seed = args
    if view == "top":
        _pine_top(P, d, c, X, Z, h, seed, pal, ir, t)
    else:
        _pine(P, d, c, X, Z, h, r, seed, pal, ir, t)
    if (X, Z) == CAM_TREE:  # the strap (and the camera, unless it has been taken)
        dep = P.depth(X, 1.0, Z + 0.4)
        if dep > 0.3 and view != "top" and P.pos[2] > Z:  # (the strap is on the tent side of the trunk)
            (sx, sy), sc = P.place(X, Z + 0.42, Y=1.0)
            k = sc * 1.0
            band = _fog((40, 40, 36) if not ir else (60, 60, 56), dep, ir)
            rect(d, c, sx - 80 * k, sy - 10 * k, sx + 80 * k, sy + 10 * k, fill=band, w=2 * k)
            if strap == "cam":
                trailcam(d, c, sx, sy, s=k * 0.9, t=t, led=True, strap=False)
            else:  # torn loose: the band is snapped in the middle, both ends hanging down and swinging
                sw = math.sin(t * 2.2) * 6 * k * strap_swing
                for i in range(4):  # deep scratches in the bark where it was pulled off
                    x0_ = sx - 24 * k + i * 14 * k
                    line(d, c, [(x0_, sy - 70 * k), (x0_ - 6 * k, sy + 20 * k), (x0_ - 14 * k, sy + 150 * k)],
                         w=5 * k, fill=(30, 20, 16))
                    line(d, c, [(x0_ + 2 * k, sy - 68 * k), (x0_ - 4 * k, sy + 20 * k), (x0_ - 12 * k, sy + 148 * k)],
                         w=2.5 * k, fill=(196, 170, 130))
                for side in (-1, 1):
                    ex0 = sx + side * 18 * k
                    pts = [(sx + side * 80 * k, sy), (ex0 + side * 14 * k, sy + 4 * k),
                           (ex0 + side * 6 * k + sw * side * 0.5, sy + 40 * k), (ex0 + side * 16 * k + sw * side, sy + 62 * k)]
                    line(d, c, pts, w=19 * k, fill=OUT)
                    line(d, c, pts, w=14 * k, fill=band)
                    for q in range(3):  # frayed end
                        line(d, c, [(ex0 + side * 16 * k + sw * side + (q - 1) * 4 * k, sy + 60 * k),
                                    (ex0 + side * 16 * k + sw * side + (q - 1) * 6 * k, sy + 74 * k)], w=2 * k, fill=band)
                rect(d, c, sx + 50 * k, sy - 12 * k, sx + 70 * k, sy + 12 * k, fill=(150, 150, 140), w=2 * k)  # buckle
        elif view == "top" and strap == "cam":
            cx_, cy_ = P.p(X, 1.0, Z + 0.42)
            circ(d, c, cx_, cy_, 3, fill=(255, 40, 30), w=0)


def camp_front(d, c, t=0.0, view="trail", ir=False, glow_k=0.0, strap="cam", shadow=None, strap_swing=0.0, **kw):
    """Front layer: whatever was split off in front of the actors, then foreground ferns / canopy edges."""
    kw["_t"] = t
    P = camp_cam(view, kw)
    pal = _pal(ir)
    for dep, kind, args in getattr(camp, "_front_items", []):
        _draw_item(P, d, c, kind, args, pal, ir, t, view, glow_k, shadow, strap, strap_swing)
    camp._front_items = []
    if view == "ground":  # ferns and needles right in front of the lens (out of focus, dark)
        for x0, s_, flip in ((-40, 1.3, 1), (600, 1.1, -1), (220, 0.8, 1)):
            for i in range(7):
                a = math.radians(-160 + i * 22) if flip > 0 else math.radians(-20 - i * 22)
                ln = 260 * s_
                bx, by = x0, H + 40
                pts = [(bx, by), (bx + math.cos(a) * ln * 0.5, by + math.sin(a) * ln * 0.55),
                       (bx + math.cos(a) * ln, by + math.sin(a) * ln * 0.8 + 30)]
                line(d, c, pts, w=22 * s_, fill=(8, 12, 10))
    if view == "top":  # the nearest branches, right under the camera, around the frame edges
        rnd = random.Random(12)
        for i in range(9):
            side = i % 4
            sway = math.sin(t * 0.7 + i) * 6
            if side == 0:
                bx, by, a = -60, rnd.uniform(0, H), rnd.uniform(-0.4, 0.4)
            elif side == 1:
                bx, by, a = W + 60, rnd.uniform(0, H), math.pi + rnd.uniform(-0.4, 0.4)
            elif side == 2:
                bx, by, a = rnd.uniform(0, W), -60, math.pi / 2 + rnd.uniform(-0.4, 0.4)
            else:
                bx, by, a = rnd.uniform(0, W), H + 60, -math.pi / 2 + rnd.uniform(-0.4, 0.4)
            ln = rnd.uniform(200, 320)
            ex, ey = bx + math.cos(a) * ln + sway, by + math.sin(a) * ln
            line(d, c, [(bx, by), (ex, ey)], w=10, fill=(6, 10, 8))
            for k in range(14):
                u = k / 14
                px_, py_ = bx + (ex - bx) * u, by + (ey - by) * u
                for sg in (-1, 1):
                    aa = a + sg * 0.9
                    line(d, c, [(px_, py_), (px_ + math.cos(aa) * 44 * (1 - u * 0.5), py_ + math.sin(aa) * 44 * (1 - u * 0.5))],
                         w=5, fill=(8, 14, 10))


# =============================================================== inside the tent
def tent_cam(view, kw):
    if view == "back":     # from the back corner, behind Nico (the last photos are taken from here)
        return Proj((kw.get("cam_x", 0.26), kw.get("cam_y", 0.95), kw.get("cam_z", 1.16)), pitch=kw.get("pitch", 12),
                    yaw=180 + kw.get("yaw", 12), F=kw.get("F", 400))
    if view == "selfie":   # the last photo: the camera held out at arm's length in front of the two of them
        return Proj((kw.get("cam_x", 0.02), kw.get("cam_y", 0.9), kw.get("cam_z", -0.95)), pitch=kw.get("pitch", 3),
                    yaw=kw.get("yaw", 3), F=kw.get("F", 360))
    if view == "corner":   # Nico's eyes, turned round to the back corner
        return Proj((kw.get("cam_x", -0.3), kw.get("cam_y", 0.86), kw.get("cam_z", -0.2)), pitch=kw.get("pitch", 2),
                    yaw=kw.get("yaw", 34), F=kw.get("F", 520))
    return Proj((kw.get("cam_x", 0.0), kw.get("cam_y", 0.78), kw.get("cam_z", -1.22)), pitch=kw.get("pitch", 4),
                yaw=kw.get("yaw", 0), F=kw.get("F", 420))   # 'front': by the door, facing Nico and the back wall


def tent(d, c, t=0.0, view="front", glow_k=1.0, led=False, led_x=0.52, led_y=0.62, led_z=0.95, ir=False, lamp=0.0,
         corner_dark=0.0, **kw):
    """Inside Nico's tent at night (the same 2.2 x 2.6 m A-frame). glow_k = his phone's light. led: the trail
    camera's red light blinking in the dark back corner at (led_x, led_y, led_z)."""
    P = tent_cam(view, kw)
    fab = TENT_IN if not ir else (150, 150, 142)
    flo = FLOOR_IN if not ir else (110, 110, 104)
    rect(d, c, -400, -400, W + 400, H + 400, fill=(6, 6, 8), w=0)
    P.quad(d, c, [(-A, 0, -TZ), (A, 0, -TZ), (A, 0, TZ), (-A, 0, TZ)], flo, w=2)   # floor
    for zz in (-0.6, 0.0, 0.6):
        P.seg(d, c, (-A, 0.001, zz), (A, 0.001, zz), w=1, fill=shade(flo, 0.88))
    walls = [([(-A, 0, -TZ), (-A, 0, TZ), (0, RIDGE, TZ), (0, RIDGE, -TZ)], 0.86),
             ([(A, 0, -TZ), (A, 0, TZ), (0, RIDGE, TZ), (0, RIDGE, -TZ)], 0.8),
             ([(-A, 0, TZ), (A, 0, TZ), (0, RIDGE, TZ)], 0.74),
             ([(-A, 0, -TZ), (A, 0, -TZ), (0, RIDGE, -TZ)], 0.9)]
    vis = sorted(((P.depth(*[sum(q[i] for q in pts) / len(pts) for i in range(3)]), pts, k) for pts, k in walls),
                 key=lambda v: -v[0])
    for dep, pts, k in vis:
        P.quad(d, c, pts, shade(fab, k), w=2.5)
    for sx in (-1, 1):  # seams + poles
        for zz in (-0.45, 0.45):
            P.seg(d, c, (0, RIDGE, zz), (sx * A, 0, zz), w=1.4, fill=shade(fab, 0.62))
    P.seg(d, c, (0, RIDGE - 0.01, -TZ), (0, RIDGE - 0.01, TZ), w=3, fill=shade(fab, 0.5))
    # door (zipped) on the front wall: visible from the back
    dpts = [(-0.6, 0.02, -TZ + 0.004)]
    for i in range(9):
        a = math.pi * i / 8
        dpts.append((-0.6 * math.cos(a) * (1 - 0.2 * math.sin(a)), 0.18 + 1.0 * math.sin(a) ** 0.8, -TZ + 0.004))
    dpts.append((0.6, 0.02, -TZ + 0.004))
    for a_, b_ in zip(dpts, dpts[1:]):
        P.seg(d, c, a_, b_, w=2.2, fill=shade(fab, 0.55))
    # mesh pocket on the left wall with a headlamp in it; the dead lantern hanging from the ridge
    P.quad(d, c, [(-A * 0.72, 0.4, 0.2), (-A * 0.72, 0.4, 0.62), (-A * 0.56, 0.62, 0.62), (-A * 0.56, 0.62, 0.2)],
           shade(fab, 0.6), w=1.5)
    LZ = 0.45
    lx, ly = P.p(0, RIDGE - 0.32, LZ)
    if P.depth(0, RIDGE - 0.32, LZ) > 0.3 and view not in ("corner",):
        sc = P.F / P.depth(0, RIDGE - 0.32, LZ) / 200
        props.lantern(d, c, lx, ly + 34 * sc, s=sc * 0.6, t=t, on=lamp > 0.5)
        line(d, c, [(lx, ly - 10 * sc), P.p(0, RIDGE, LZ)], w=1.5, fill=(60, 60, 60))
    # backpack + boots by the door, water bottle
    P.box(d, c, -0.95, 0, -1.2, -0.55, 0.5, -0.9, (60, 80, 70) if not ir else (120, 120, 112), w=2)
    P.box(d, c, -0.9, 0.5, -1.18, -0.6, 0.58, -0.95, (50, 66, 58) if not ir else (110, 110, 104), w=1.5)
    for bx in (0.5, 0.72):
        P.box(d, c, bx, 0, -1.2, bx + 0.14, 0.14, -0.92, (80, 60, 44) if not ir else (124, 120, 112), w=1.5)
    P.box(d, c, 0.86, 0, 0.1, 0.94, 0.24, 0.18, (90, 170, 220) if not ir else (170, 170, 164), w=1.2)
    if glow_k > 0 and not ir:  # the phone lights the fabric around Nico
        gx, gy = P.p(kw.get("gx", -0.15), 0.75, kw.get("gz", -0.2))
        glow(d, c, circle=(gx, gy, P.F * 0.9 / max(0.3, P.depth(-0.15, 0.75, -0.2))), col=(170, 200, 255),
             alpha=0.16 * glow_k, blur=40)
    if led:  # the trail camera's armed light, blinking in the dark corner
        if P.depth(led_x, led_y, led_z) > 0.1:
            ex, ey = P.p(led_x, led_y, led_z)
            on = (t % 1.2) < 0.45
            if on:
                glow(d, c, circle=(ex, ey, 26), col=(255, 40, 30), alpha=0.45, blur=8)
            circ(d, c, ex, ey, 4.5, fill=(255, 50, 40) if on else (80, 16, 16), w=0)


def tent_front(d, c, t=0.0, view="front", beam=None, corner_dark=0.0, led_px=None, led_py=None, **kw):
    """Front layer: the darkness hiding the back right corner (drawn over whatever crouches there), the
    trail camera's red light blinking inside that darkness (led_px/led_py), and the flashlight beam
    (beam = [x0, y0, x1, y1, width]) as a soft cone of light."""
    if corner_dark > 0:
        P = tent_cam(view, kw)
        q = [P.p(0.0, 0.0, TZ), P.p(A, 0.0, TZ), P.p(A, 0.0, 0.35), P.p(0.42, RIDGE * 0.8, 0.35), P.p(0.0, RIDGE, TZ)]
        glow(d, c, q, col=(4, 3, 3), alpha=0.9 * corner_dark, blur=26)
        if led_px is not None and corner_dark > 0.3 and (t % 1.2) < 0.45:
            glow(d, c, circle=(led_px, led_py, 22), col=(255, 40, 30), alpha=0.55, blur=7)
            circ(d, c, led_px, led_py, 4.5, fill=(255, 60, 45), w=0)
    if beam:
        x0, y0, x1, y1 = beam[:4]
        wd = beam[4] if len(beam) > 4 else 160
        ang = math.atan2(y1 - y0, x1 - x0)
        nx, ny = -math.sin(ang), math.cos(ang)
        glow(d, c, [(x0 + nx * 10, y0 + ny * 10), (x1 + nx * wd, y1 + ny * wd), (x1 - nx * wd, y1 - ny * wd),
                    (x0 - nx * 10, y0 - ny * 10)], col=(255, 244, 210), alpha=0.3, blur=24)
        glow(d, c, circle=(x1, y1, wd * 1.2), col=(255, 244, 210), alpha=0.15, blur=40)


# =============================================================== Nico's phone, first person
PH = (128, 170, 592, 1060)        # phone body
PSCR = (146, 196, 574, 1034)      # screen
PHOTO = (160, 300, 560, 820)      # where the photo (inset) sits inside the app


def phone_pov(d, c, t=0.0, bg="tent", app="TRAILLINK", sub="CAM 01 · Pine Hollow", stamp="", count="", banner=0.0,
              banner_text="", glow_k=1.0, clock="2:19", **_):
    """Through Nico's eyes: his phone in both hands, the trail-camera app open; the photo is the shot's 'inset'
    at PHOTO. stamp: time under the photo. banner 0..1 slides a 'new photo' notification in from the top."""
    # dark tent around the phone (out of focus)
    rect(d, c, -400, -400, W + 400, H + 400, fill=(22, 16, 12), w=0)
    glow(d, c, circle=(360, 600, 560), col=(150, 90, 40), alpha=0.25, blur=120)
    poly(d, c, [(-400, 1120), (W + 400, 1060), (W + 400, H + 400), (-400, H + 400)], (34, 46, 60), w=0)  # sleeping bag
    x0, y0, x1, y1 = PH
    if glow_k > 0:
        glow(d, c, circle=(360, 600, 420), col=(160, 190, 240), alpha=0.12 * glow_k, blur=80)
    rrect(d, c, x0, y0, x1, y1, 56, fill=(26, 26, 30), w=4)
    sx0, sy0, sx1, sy1 = PSCR
    rrect(d, c, sx0, sy0, sx1, sy1, 44, fill=(14, 16, 18), w=0)
    rrect(d, c, 310, 208, 410, 232, 12, fill=(4, 4, 6), w=0)  # camera notch
    props.fit_text(d, c, clock, sx0 + 40, 210, sx0 + 120, 236, color=(230, 230, 230), max_px=22)
    for i in range(3):
        rect(d, c, sx1 - 92 + i * 10, 228 - i * 5, sx1 - 86 + i * 10, 232, fill=(230, 230, 230), w=0)
    rrect(d, c, sx1 - 54, 214, sx1 - 24, 230, 3, fill=None, outline=(230, 230, 230), w=2)
    rect(d, c, sx1 - 52, 216, sx1 - 40, 228, fill=(230, 230, 230), w=0)
    props.fit_text(d, c, app, PHOTO[0], 246, PHOTO[0] + 240, 280, color=(120, 200, 120), max_px=30, align="left")
    props.fit_text(d, c, sub, PHOTO[0] + 230, 250, PHOTO[2], 278, color=(150, 150, 156), max_px=18, bold=False)
    rect(d, c, PHOTO[0], PHOTO[1], PHOTO[2], PHOTO[3], fill=(4, 4, 4), w=0)
    if stamp:
        props.fit_text(d, c, stamp, PHOTO[0], PHOTO[3] + 16, PHOTO[2], PHOTO[3] + 56, color=(236, 236, 236), max_px=30)
    if count:
        props.fit_text(d, c, count, PHOTO[0], PHOTO[3] + 62, PHOTO[2], PHOTO[3] + 92, color=(140, 140, 150), max_px=22,
                       bold=False)
    for i in range(4):  # thumbnails strip
        rrect(d, c, PHOTO[0] + i * 104, 932, PHOTO[0] + i * 104 + 88, 1000, 8, fill=(50, 56, 52), w=0)
    if banner > 0:
        by = 196 - 120 * (1 - banner)
        rrect(d, c, sx0 + 14, by + 10, sx1 - 14, by + 104, 24, fill=(232, 232, 236), w=0)
        rrect(d, c, sx0 + 30, by + 26, sx0 + 92, by + 88, 14, fill=(60, 120, 70), w=0)
        props.fit_text(d, c, "TL", sx0 + 34, by + 34, sx0 + 88, by + 80, color=(255, 255, 255), max_px=28)
        props.fit_text(d, c, banner_text or "New photo from CAM 01", sx0 + 104, by + 26, sx1 - 30, by + 88,
                       color=(30, 30, 36), max_px=26, align="left")


def phone_pov_front(d, c, t=0.0, shake=0.0, **_):
    """Nico's hands on the phone's lower corners (the same solid hands as the baby-monitor shots),
    orange sleeves at the wrists. shake: his hands tremble."""
    from .sets_house import _pov_hand
    from .draw import Cam
    hood, hood_d = (226, 98, 42), (176, 70, 30)
    dx = math.sin(t * 40) * 3 * shake
    c2 = Cam.__new__(Cam)
    c2.__dict__.update(c.__dict__)
    c2.cx = c.cx - dx
    c2.cy = c.cy - 70  # the hands sit 70 px lower than on the (taller) monitor
    for side in (-1, 1):
        _pov_hand(d, c2, side, 0.0)
    for side in (-1, 1):
        def X(x):
            return (x if side < 0 else W - x)
        poly(d, c2, [(X(-60), H + 80), (X(260), H + 80), (X(232), 1190), (X(16), 1176)], hood, w=4)
        poly(d, c2, [(X(10), 1172), (X(238), 1186), (X(232), 1232), (X(4), 1220)], hood_d, w=3)


SETS = {
    "camp": (camp, camp_front),
    "tent": (tent, tent_front),
    "phone_pov": (phone_pov, phone_pov_front),
}
