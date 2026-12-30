"""New Year's Eve (ep032 'First Foot', ep033 'Year in Review').

footman   the tall man in black (2.3 m) who comes to every door at midnight with a lump of coal (Hogmanay 'first foot').
          rear 0 / 1 (seen from the front / from behind), yaw = head yaw in degrees (0 = his face towards us, 180 = the back
          of his head; a man seen from behind can turn his head all the way round), knock 0..1 (right fist raised to the door),
          raps = [local times] (the fist hits the door: all the men share the same list, so they knock in time), walk,
          bend 0..1 (stoops: the head comes down and forward, to fit a peephole), smile 0..1, grin 0..1 (teeth),
          coal True / False, disguise None | "grandpa" (Grandpa's face, cap, scarf and coat on the too-tall body), dim.
grandpa   Grandpa (flat cap, white moustache and glasses, tartan scarf, brown coat): Nico's person() with his own style;
          hold "coal" puts the lump of coal in his hand; talk 0..1 moves his mouth.
reid      old Mrs. Reid from across the street (cardigan, grey bun) at her door, laughing.
guest     ep033: the thin pale man who has lived in the attic: Nico's lost orange hoodie, messy black hair, a fixed smile,
          unblinking eyes. pose "photo" (holding a phone up with both hands, flash k), "screen" (holding a lit phone low in
          front of his chest: its light on his face from below), "lean" (bending towards us), smile, glow (phone light).
cover     ep033: his long pale hand comes over the lens from below (k 0..1) - the last thing Nico sees.
"""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow
from . import characters as ch
from .chars_perchta import long_hand

COAT = (24, 24, 30)
COAT_L = (40, 40, 50)
PALE = (232, 230, 222)
PALE_D = (196, 192, 182)
HAIR = (14, 14, 18)
COAL = (22, 22, 24)
G_COAT = (112, 82, 56)
G_COAT_D = (86, 62, 42)
G_CAP = (96, 92, 80)
TARTAN = (170, 40, 44)


def _lt():
    from .scene import CUR
    return CUR.get("lt", 0.0)


def coal(d, c, x, y, s):
    """A lump of coal (irregular, with grey glints)."""
    pts = [(x - 16 * s, y - 4 * s), (x - 9 * s, y - 15 * s), (x + 5 * s, y - 16 * s), (x + 16 * s, y - 7 * s),
           (x + 14 * s, y + 9 * s), (x + 2 * s, y + 14 * s), (x - 12 * s, y + 10 * s)]
    poly(d, c, pts, (58, 58, 64), outline=(140, 140, 148), w=2.5 * s)   # a grey rim so it reads against a black coat
    poly(d, c, [pts[1], pts[2], (x + 2 * s, y - 2 * s), (x - 8 * s, y)], (84, 84, 92), w=0)   # a lit facet
    poly(d, c, [pts[4], pts[5], (x + 2 * s, y - 2 * s)], (40, 40, 46), w=0)
    line(d, c, [(x - 6 * s, y - 10 * s), (x + 4 * s, y - 11 * s)], w=2.2 * s, fill=(110, 110, 120))
    line(d, c, [(x + 8 * s, y - 2 * s), (x + 11 * s, y + 5 * s)], w=1.8 * s, fill=(90, 90, 100))


def _hull(pts):
    pts = sorted(set((round(p[0], 2), round(p[1], 2)) for p in pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _tall_head(d, c, hx, hy, s, yaw=0.0, smile=1.0, grin=0.0, disguise=None):
    """A head that really turns: points on an egg-shaped head (longitude phi, 0 = the middle of his face; latitude lam)
    are projected for the yaw, so the face slides round the side and the slicked hair takes its place."""
    rx, ry = 29 * s, 40 * s
    A = math.radians(yaw)

    def P(phi, lam):
        return (hx + rx * math.cos(lam) * math.sin(phi + A), hy - ry * math.sin(lam)), math.cos(lam) * math.cos(phi + A)
    grand = disguise == "grandpa"
    hair_col = (226, 226, 230) if grand else HAIR
    # ears first (behind the outline when they are on the far side)
    for sx in (-1, 1):
        q, dep = P(sx * math.pi / 2, -.05)
        if dep > -.25:
            ell(d, c, q[0], q[1] + 2 * s, 6 * s * max(.35, 1 - abs(dep)), 11 * s, fill=PALE_D, w=2 * s)
    ell(d, c, hx, hy, rx, ry, fill=PALE, w=3 * s)
    # hair: the back and sides (|phi| > 72 deg) and the top (lam > .5); Grandpa: white fringe round the back only
    groups = ([(-math.pi, -math.radians(74)), (math.radians(74), math.pi)])
    lams = [-.8, -.6, -.3, 0, .3, .6, .9, 1.2, 1.45] if not grand else [-.3, 0, .25]
    for g0, g1 in groups:
        pts = []
        for i in range(25):
            phi = g0 + (g1 - g0) * i / 24
            for lam in lams:
                if abs(phi) < 2.0 and lam < -.15:   # slicked hair stops above the ears at the sides (no long hair)
                    continue
                q, dep = P(phi, lam)
                if dep > -.02:
                    pts.append(q)
        hull = _hull(pts) if len(pts) > 2 else []
        if len(hull) > 2:
            poly(d, c, hull, hair_col, w=2.4 * s)
    if not grand:  # the top of the head (slicked back)
        pts = []
        for i in range(48):
            phi = -math.pi + 2 * math.pi * i / 48
            for lam in (.55, .8, 1.1, 1.4, 1.57):
                q, dep = P(phi, lam)
                if dep > -.02:
                    pts.append(q)
        hull = _hull(pts) if len(pts) > 2 else []
        if len(hull) > 2:
            poly(d, c, hull, hair_col, w=2.4 * s)
    if not grand:  # comb lines in the slick hair
        for k in (-.5, -.15, .2, .55):
            seg = []
            for j in range(7):
                q, dep = P(math.pi + k + j * 0 + (j - 3) * .0, .2 + j * .18)
                if dep > .05:
                    seg.append(q)
            if len(seg) > 1:
                line(d, c, seg, w=1.1 * s, fill=(54, 54, 62))
        q0, d0 = P(-.25, 1.05)
        q1, d1 = P(-.25, .62)
        if d0 > .1 and d1 > .1:  # the hard parting
            line(d, c, [q0, q1], w=1.4 * s, fill=(70, 70, 80))
    # the face
    for sx in (-1, 1):
        q, dep = P(sx * .36, .12)
        if dep > .12:
            sq = min(1.0, dep * 1.3)
            if grand:
                circ(d, c, q[0], q[1], 12.5 * s * sq, fill=None, outline=(40, 34, 30), w=2.4 * s)
            ell(d, c, q[0], q[1], 6.2 * s * sq, 6 * s, fill=(10, 10, 12), w=0)
            circ(d, c, q[0] - 2 * s * sq, q[1] - 2 * s, 1.5 * s, fill=(255, 255, 255), w=0)
    nb, db = P(0, .05)
    nt, dt = P(0, -.18)
    if db > .1:
        side = math.sin(A)
        line(d, c, [nb, (nt[0] + side * 7 * s, nt[1]), (nt[0], nt[1] + 3 * s)], w=2.6 * s, fill=PALE_D)
    mw = .5 + .42 * smile
    top, bot, vis = [], [], []
    for i in range(25):
        u = -1 + 2 * i / 24
        q, dep = P(u * mw, -.42 + .12 * smile * u * u)
        top.append(q)
        vis.append(dep > .06)
        qb, _ = P(u * mw, -.42 + .12 * smile * u * u - .2 * grin * math.sqrt(max(0.0, 1 - u * u)))
        bot.append(qb)
    tv = [q for q, v in zip(top, vis) if v]
    bv = [q for q, v in zip(bot, vis) if v]
    if grand and len(tv) > 1:  # Grandpa's white moustache over the smile
        mq = [P(u * .42, -.26)[0] for u in (-1, -.5, 0, .5, 1) if P(u * .42, -.26)[1] > .06]
        if len(mq) > 1:
            line(d, c, mq, w=8 * s, fill=OUT)
            line(d, c, mq, w=5.4 * s, fill=(232, 232, 234))
    if len(tv) > 1:
        if grin > .05:
            poly(d, c, tv + bv[::-1], (238, 236, 226), w=2 * s)
            line(d, c, [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(tv, bv)], w=1.2 * s, fill=OUT)
            for a_, b_ in list(zip(tv, bv))[1::2]:
                line(d, c, [a_, b_], w=.9 * s, fill=(150, 148, 140))
        else:
            line(d, c, tv, w=2.6 * s, fill=OUT)
    if grand:  # Grandpa's flat cap on top
        cp = []
        for i in range(32):
            phi = -math.pi + 2 * math.pi * i / 32
            for lam in (.38, .8, 1.3):
                q, dep = P(phi, lam)
                if dep > -.05:
                    cp.append(q)
        pk, dk = P(0, .42)
        if dk > -.3:
            pf = (pk[0] + math.sin(A) * 10 * s, pk[1] + 4 * s)
            cp += [pf, (pf[0] - 12 * s, pf[1] - 2 * s), (pf[0] + 12 * s, pf[1] - 2 * s)]
        hull = _hull([(x - 0, y - 6 * s) for x, y in cp])
        if len(hull) > 2:
            poly(d, c, hull, G_CAP, w=2.4 * s)


def footman(d, c, x, y, t=0.0, s=1.0, rear=0, yaw=None, knock=0.0, raps=(), walk=0.0, bend=0.0, smile=1.0, grin=0.0,
            coal_=True, disguise=None, sway=1.0, step_dir=1, **_):
    """The tall man in black. (x, y) = between his feet. ~460 px tall at s = 1 (2.3 m)."""
    if yaw is None:
        yaw = 180.0 if rear else 0.0
    coat = G_COAT if disguise == "grandpa" else COAT
    coat_l = G_COAT_D if disguise == "grandpa" else COAT_L
    sw = math.sin(t * .7) * 1.6 * s * sway
    hip_y = y - 210 * s
    sh_y = y - 372 * s
    # legs: thin black trousers, polished shoes; a walk cycle that lifts the feet
    ph = t * 7.0
    for sx, phase in ((-1, 1), (1, -1)):
        fx = x + sx * 15 * s + phase * math.sin(ph) * 30 * s * walk
        lift = max(0.0, phase * math.sin(ph)) * 12 * s * walk
        limb(d, c, (x + sx * 13 * s, hip_y + 60 * s), (fx, y - 12 * s - lift), 17 * s, (20, 20, 24))
        ell(d, c, fx + (0 if rear else 0), y - 7 * s - lift, 20 * s, 9 * s, fill=(10, 10, 12), w=2.4 * s)
    # the long coat (knee length), narrow shoulders
    bx = bend * 18 * s
    sh_y += bend * 60 * s  # he stoops: shoulders and head come down
    poly(d, c, [(x - 50 * s + sw, sh_y), (x + 50 * s + sw, sh_y), (x + 60 * s, y - 104 * s), (x - 60 * s, y - 104 * s)], coat, w=3 * s)
    if rear:
        line(d, c, [(x + sw * .5, sh_y + 30 * s), (x, y - 104 * s)], w=2 * s, fill=OUT)  # back seam + vent
        poly(d, c, [(x - 34 * s + sw, sh_y - 6 * s), (x + 34 * s + sw, sh_y - 6 * s), (x + 30 * s + sw, sh_y + 16 * s),
                    (x - 30 * s + sw, sh_y + 16 * s)], coat_l, w=2.5 * s)  # turned-up collar
    else:
        poly(d, c, [(x - 16 * s + sw, sh_y + 2 * s), (x + 16 * s + sw, sh_y + 2 * s), (x + 2 * s, sh_y + 86 * s), (x - 2 * s, sh_y + 86 * s)],
             (236, 236, 236) if disguise != "grandpa" else (200, 196, 186), w=2 * s)  # shirt
        if disguise != "grandpa":
            poly(d, c, [(x - 4 * s + sw, sh_y + 8 * s), (x + 4 * s + sw, sh_y + 8 * s), (x + 3 * s, sh_y + 74 * s), (x, sh_y + 82 * s),
                        (x - 3 * s, sh_y + 74 * s)], (14, 14, 16), w=1.2 * s)  # thin black tie
        for sx in (-1, 1):  # lapels
            poly(d, c, [(x + sx * 16 * s + sw, sh_y + 2 * s), (x + sx * 34 * s + sw, sh_y + 4 * s), (x + sx * 4 * s, sh_y + 92 * s)],
                 coat_l, w=2.2 * s)
        for i in range(3):
            circ(d, c, x - 12 * s, sh_y + 116 * s + i * 40 * s, 3.4 * s, fill=(60, 60, 66), w=1.2 * s)
        if disguise == "grandpa":  # Grandpa's tartan scarf
            poly(d, c, [(x - 34 * s + sw, sh_y - 8 * s), (x + 34 * s + sw, sh_y - 8 * s), (x + 30 * s + sw, sh_y + 10 * s),
                        (x - 30 * s + sw, sh_y + 10 * s)], TARTAN, w=2.2 * s)
            poly(d, c, [(x + 6 * s + sw, sh_y + 6 * s), (x + 22 * s + sw, sh_y + 6 * s), (x + 26 * s, sh_y + 96 * s), (x + 8 * s, sh_y + 96 * s)],
                 TARTAN, w=2.2 * s)
            for k in range(4):
                line(d, c, [(x + 10 * s, sh_y + 20 * s + k * 20 * s), (x + 24 * s, sh_y + 20 * s + k * 20 * s)], w=1.4 * s, fill=(40, 60, 40))
    # neck + head (the stoop brings the head down and forward)
    hx = x + sw + bx * .3
    hy = sh_y - 52 * s + bend * 60 * s
    limb(d, c, (x + sw, sh_y + 4 * s), (hx, hy + 30 * s), 15 * s, PALE)
    # arms (the knocking arm is his right: screen-right from behind, screen-left from the front)
    lt = _lt()
    rap = 0.0
    for r in raps or ():
        q = lt - r
        if -0.12 < q < 0.16:
            rap = max(rap, math.exp(-((q / 0.07) ** 2)))
    for sx in (-1, 1):
        shp = (x + sx * 46 * s + sw, sh_y + 14 * s)
        hang = (x + sx * 60 * s, y - 172 * s + math.sin(t * .8 + sx) * 2 * s)
        knock_arm = (sx == 1) if rear else (sx == -1)
        coal_arm = not knock_arm
        if knock_arm and knock > 0:
            up = (x + sx * 44 * s, sh_y - 34 * s - rap * 7 * s) if rear else (x + sx * 30 * s, sh_y - 40 * s - rap * 7 * s)
            hand = (hang[0] + (up[0] - hang[0]) * knock, hang[1] + (up[1] - hang[1]) * knock)
        elif coal_arm and coal_ and not rear:
            hand = (x + sx * 40 * s, sh_y + 120 * s)  # coal held in front of the chest
        else:
            hand = hang
        from .chars_house import _arm
        _arm(d, c, shp, hand, math.dist(shp, hand) * 1.05 + 4 * s, 19 * s, coat, bend=-sx)
        if rear and knock_arm and knock > .5:
            circ(d, c, hand[0], hand[1], 10 * s, fill=PALE, w=2.5 * s)  # the back of his fist
        elif coal_arm and coal_ and not rear:
            long_hand(d, c, hand[0] - 4 * s, hand[1] + 16 * s, s * .6, ang=-98, curl=.55, col=PALE)
            coal(d, c, hand[0] + 2 * s, hand[1] - 34 * s, s * 1.3)   # the lump held up in his fingertips
            th = [(hand[0] - 16 * s, hand[1] + 4 * s), (hand[0] - 14 * s, hand[1] - 22 * s), (hand[0] - 6 * s, hand[1] - 34 * s)]
            line(d, c, th, w=9 * s, fill=OUT)
            line(d, c, th, w=5.5 * s, fill=PALE)   # his thumb pressing it from the front
        else:
            long_hand(d, c, hand[0], hand[1], s * .62, ang=90 - sx * 4, curl=.35, col=PALE)
    _tall_head(d, c, hx, hy, s, yaw=yaw, smile=smile, grin=grin, disguise=disguise)


GRANDPA = dict(hair=(226, 226, 230), cap=None, top=G_COAT, top_d=G_COAT_D, legs=(70, 66, 62), shoe=(56, 40, 30),
               sole=(30, 22, 16), badge=False, style="old")


def grandpa(d, c, x, y, t=0.0, s=1.0, talk=0.0, **kw):
    hold = kw.pop("hold", None)
    kw.setdefault("mouth", "smile")
    if talk > 0 and math.sin(t * 13) > 0:
        kw["mouth"] = "o"
    r = ch.person(d, c, x, y, t, s=s, style=GRANDPA, **kw)
    hx, hy = r["head"]
    face = kw.get("face", 1) or 1
    # tartan scarf at the neck
    sy = hy + 66 * s
    poly(d, c, [(hx - 40 * s, sy - 6 * s), (hx + 40 * s, sy - 6 * s), (hx + 36 * s, sy + 12 * s), (hx - 36 * s, sy + 12 * s)], TARTAN, w=2.5 * s)
    for k in (-20, 0, 20):
        line(d, c, [(hx + k * s, sy - 5 * s), (hx + k * s, sy + 11 * s)], w=1.5 * s, fill=(40, 60, 40))
    # flat cap, peak towards where he looks
    f = face if face else 1
    poly(d, c, [(hx - 62 * s, hy - 22 * s), (hx - 54 * s, hy - 54 * s), (hx + 4 * s, hy - 70 * s), (hx + 52 * s, hy - 56 * s),
                (hx + 62 * s, hy - 24 * s)], G_CAP, w=3 * s)
    poly(d, c, [(hx + f * 30 * s, hy - 30 * s), (hx + f * 84 * s, hy - 24 * s), (hx + f * 80 * s, hy - 14 * s), (hx + f * 26 * s, hy - 18 * s)],
         shade(G_CAP, .8), w=2.5 * s)
    if hold == "coal":
        hd = r["hands"][1 if face != -1 else 0]
        coal(d, c, hd[0], hd[1] - 4 * s, s * 1.1)
        circ(d, c, hd[0], hd[1] + 6 * s, 10 * s, fill=ch.SKIN, w=2.5 * s)
    return r


REID = dict(hair=(204, 204, 210), cap=None, top=(92, 126, 150), top_d=(70, 100, 120), legs=(60, 62, 84), shoe=(110, 70, 60),
            sole=(60, 40, 30), badge=False, style="lady")


def reid(d, c, x, y, t=0.0, s=1.0, **kw):
    kw.setdefault("mouth", "smile")
    return ch.person(d, c, x, y, t, s=s, style=REID, **kw)


# ------------------------------------------------------------------ ep033: the guest in the attic
HOOD = (206, 112, 70)   # Nico's old hoodie, faded and dirty
HOOD_D = (160, 84, 50)
GSK = (226, 224, 216)
GSK_D = (190, 186, 176)


def guest_head(d, c, hx, hy, s, smile=1.0, look=0.0, glow_k=0.0, tilt=0.0):
    rx, ry = 34 * s, (44 + 6 * smile) * s

    def draw(dd):
        # messy black hair behind
        poly(dd, c, [(hx - rx * 1.1, hy + 4 * s), (hx - rx * 1.2, hy - ry * .5), (hx - rx * .7, hy - ry * 1.15), (hx, hy - ry * 1.28),
                     (hx + rx * .8, hy - ry * 1.12), (hx + rx * 1.2, hy - ry * .45), (hx + rx * 1.1, hy + 6 * s)], HAIR, w=2.5 * s)
        ell(dd, c, hx, hy, rx, ry, fill=GSK, w=3 * s)
        # fringe hanging over the forehead in thin strands
        fr = [(hx - rx * 1.02, hy - ry * .1), (hx - rx * .95, hy - ry * .72), (hx - rx * .4, hy - ry * 1.04), (hx + rx * .4, hy - ry * 1.04),
              (hx + rx * .95, hy - ry * .7), (hx + rx * 1.02, hy - ry * .1)]
        for i in range(7):  # ragged ends of the fringe hanging over the forehead
            q = rx * (.85 - i * .28)
            fr.append((hx + q, hy - ry * (.5 + .12 * (i % 2))))
            fr.append((hx + q - rx * .14, hy - ry * (.32 + .1 * ((i + 1) % 2))))
        poly(dd, c, fr, HAIR, w=2.2 * s)
        ey = hy - ry * .05
        for sx in (-1, 1):  # dark rings, wide unblinking eyes
            ex = hx + sx * 15 * s + look * 4 * s
            ell(dd, c, ex, ey + 2 * s, 12 * s, 12 * s, fill=GSK_D, w=0)
            ell(dd, c, ex, ey, 9 * s, 9.5 * s, fill=(250, 250, 246), w=2.2 * s)
            circ(dd, c, ex + look * 3 * s, ey + 1 * s, 3.2 * s, fill=OUT, w=0)
            if glow_k > 0:
                circ(dd, c, ex + look * 3 * s - 1.4 * s, ey - .6 * s, 1.3 * s, fill=(255, 255, 255), w=0)
        line(dd, c, [(hx + 1 * s, ey + 10 * s), (hx + 5 * s, ey + 22 * s), (hx, ey + 25 * s)], w=2.4 * s, fill=GSK_D)
        my = hy + ry * .5
        mw = (14 + 22 * smile) * s
        mh = 10 * smile * s
        top = [(hx + mw * q, my - 6 * s * smile * q * q) for q in [i / 10 - 1 for i in range(21)]]
        bot = [(px, py + mh * math.sqrt(max(0.0, 1 - ((px - hx) / mw) ** 2))) for px, py in top]
        if smile > .1:
            poly(dd, c, top + bot[::-1], (240, 238, 230), w=2.2 * s)
            line(dd, c, [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(top, bot)], w=1.2 * s, fill=OUT)
            for i in range(1, 20, 2):
                line(dd, c, [top[i], bot[i]], w=.9 * s, fill=(160, 156, 146))
        else:
            line(dd, c, top, w=2.6 * s)
    if abs(tilt) < .5:
        draw(d)
    else:
        from .draw import rotated
        rotated(d, c, hx, hy, tilt, draw)


def phone_back(d, c, x, y, s, flash=0.0, lit_front=False):
    """A phone seen from behind (camera + flash at the top corner)."""
    rrect(d, c, x - 22 * s, y - 42 * s, x + 22 * s, y + 42 * s, 7 * s, fill=(30, 32, 38), w=2.6 * s)
    rrect(d, c, x - 17 * s, y - 37 * s, x - 1 * s, y - 19 * s, 4 * s, fill=(16, 16, 20), w=1.4 * s)
    circ(d, c, x - 9 * s, y - 28 * s, 4 * s, fill=(60, 70, 90), w=1 * s)
    circ(d, c, x + 6 * s, y - 33 * s, 2.6 * s, fill=(255, 250, 230) if flash > 0 else (120, 120, 110), w=.8 * s)
    if flash > 0:
        glow(d, c, circle=(x + 6 * s, y - 33 * s, 60 * s), col=(255, 255, 255), alpha=.8 * flash, blur=20 * s)


def guest(d, c, x, y, t=0.0, s=1.0, pose="screen", smile=1.0, look=0.0, flash=0.0, glow_k=1.0, lean=0.0, walk=0.0,
          tilt=0.0, free_r=0, reach_r=0.0, **_):
    """(x, y) between his feet; 2.05 m tall (410 px at s = 1). Very thin: the hoodie hangs off him."""
    hip_y = y - 190 * s
    sh_y = y - 336 * s
    ph = t * 6.5
    for sx, phase in ((-1, 1), (1, -1)):
        fx = x + sx * 13 * s + phase * math.sin(ph) * 24 * s * walk
        lift = max(0.0, phase * math.sin(ph)) * 10 * s * walk
        limb(d, c, (x + sx * 11 * s, hip_y), (fx, y - 12 * s - lift), 16 * s, (48, 50, 58))
        ell(d, c, fx, y - 6 * s - lift, 15 * s, 8 * s, fill=GSK, w=2.2 * s)  # bare feet
    lx = lean * 26 * s
    poly(d, c, [(x - 44 * s + lx, sh_y), (x + 44 * s + lx, sh_y), (x + 40 * s, hip_y + 10 * s), (x - 40 * s, hip_y + 10 * s)], HOOD, w=3 * s)
    poly(d, c, [(x - 40 * s, hip_y - 6 * s), (x + 40 * s, hip_y - 6 * s), (x + 40 * s, hip_y + 10 * s), (x - 40 * s, hip_y + 10 * s)], HOOD_D, w=2.5 * s)
    poly(d, c, [(x - 26 * s + lx * .5, hip_y - 52 * s), (x + 26 * s + lx * .5, hip_y - 52 * s), (x + 30 * s, hip_y - 14 * s),
                (x - 30 * s, hip_y - 14 * s)], HOOD_D, w=2 * s)  # pocket
    rect(d, c, x + 14 * s + lx, sh_y + 30 * s, x + 36 * s + lx, sh_y + 44 * s, fill=(226, 222, 210), w=2 * s)  # Nico's badge
    for (sx_, sy_, r_) in ((-20, 60, 9), (12, 112, 7), (-6, 150, 11)):  # old stains
        ell(d, c, x + sx_ * s + lx * .6, sh_y + sy_ * s, r_ * s, r_ * .7 * s, fill=(150, 90, 60), w=0)
    poly(d, c, [(x - 40 * s + lx, sh_y - 4 * s), (x + 40 * s + lx, sh_y - 4 * s), (x + 32 * s + lx, sh_y + 20 * s), (x - 32 * s + lx, sh_y + 20 * s)],
         HOOD_D, w=2.5 * s)  # hood down behind the neck
    hx, hy = x + lx * 1.6, sh_y - 58 * s + lean * 30 * s
    limb(d, c, (x + lx, sh_y + 4 * s), (hx, hy + 30 * s), 13 * s, GSK)
    from .chars_house import _arm
    shl, shr = (x - 40 * s + lx, sh_y + 14 * s), (x + 40 * s + lx, sh_y + 14 * s)
    if pose == "photo":  # both hands hold the phone up in front of his face, its back to us
        px, py = hx + 4 * s, hy + 110 * s   # the phone held up at his chest, his face above it, watching
        guest_head(d, c, hx, hy, s, smile=smile, look=look, glow_k=glow_k, tilt=tilt)
        for shp, hd, b in ((shl, (px - 20 * s, py + 30 * s), 1), (shr, (px + 20 * s, py + 30 * s), -1)):
            _arm(d, c, shp, hd, math.dist(shp, hd) * 1.06 + 6 * s, 18 * s, HOOD, bend=b)
        phone_back(d, c, px, py, s * 1.05, flash=flash)
        for sx in (-1, 1):
            long_hand(d, c, px + sx * 24 * s, py + 30 * s, s * .5, ang=-90 - sx * 25, curl=.75, col=GSK)
    else:  # "screen": holds the lit phone low at his chest, its glow on his face from below
        px, py = x + 6 * s + lx, sh_y + 82 * s
        rh = (px + 18 * s + reach_r * 140 * s, py + 22 * s + reach_r * 520 * s)  # his right hand leaves the phone, reaching for us
        for shp, hd, b in ((shl, (px - 18 * s, py + 22 * s), 1), (shr, rh, -1)):
            if free_r and b < 0:
                continue
            _arm(d, c, shp, hd, max(math.dist(shp, hd) * 1.04, math.dist(shp, (px + 18 * s, py + 22 * s)) * 1.08 + 8 * s), 18 * s, HOOD, bend=b)
        rrect(d, c, px - 20 * s, py - 38 * s, px + 20 * s, py + 38 * s, 6 * s, fill=(26, 28, 34), w=2.4 * s)
        rrect(d, c, px - 17 * s, py - 35 * s, px + 17 * s, py + 35 * s, 5 * s, fill=(20, 22, 26), w=0)
        guest_head(d, c, hx, hy, s, smile=smile, look=look, glow_k=glow_k, tilt=tilt)
        if glow_k > 0:
            glow(d, c, circle=(hx, hy + 20 * s, 70 * s), col=(170, 200, 255), alpha=.18 * glow_k, blur=24 * s)
        for sx in (-1, 1):
            if free_r and sx > 0:
                continue
            if sx > 0:
                long_hand(d, c, rh[0] + 2 * s, rh[1] + 4 * s, s * .5, ang=-90 - 30 + 150 * reach_r, curl=.8 * (1 - reach_r), col=GSK)
            else:
                long_hand(d, c, px + sx * 20 * s, py + 26 * s, s * .5, ang=-90 - sx * 30, curl=.8, col=GSK)


def cover(d, c, x, y, t=0.0, k=0.0, s=1.0, **_):
    """His long pale hand rises from the bottom of the frame and closes over the lens (Nico's eyes)."""
    if k <= 0:
        return
    e = min(1.0, k)
    hx = 400 + 160 * (1 - e)   # from the bottom right, where his arm went
    hy = H + 260 - (H * .62 + 260) * e
    sc = (4.6 + 3.2 * e) * s
    from .chars_house import _arm
    limb(d, c, (hx + 260, H + 500), (hx + 30, hy + 120 * sc / 4.6), 150 * sc / 4.6, HOOD)
    long_hand(d, c, hx, hy, sc, ang=-96, curl=.15 * (1 - e), col=GSK, spread=1.4 - .4 * e)
    if e > .55:  # the palm blots out the light
        from PIL import Image
        a = (e - .55) / .45
        glow(d, c, [(-50, -50), (W + 50, -50), (W + 50, H + 50), (-50, H + 50)], col=(0, 0, 0), alpha=min(1.0, a * a * 1.05))
    if k >= .985:  # his palm over the lens: nothing but black
        rect(d, c, -100, -100, W + 100, H + 100, fill=(0, 0, 0), w=0)


ACTORS = {"footman": footman, "grandpa": grandpa, "reid": reid, "guest": guest, "cover": cover}


def _pov_phone(d, c, x, y, t=0.0, **kw):
    from .sets_recap import pov_phone
    pov_phone(d, c, x, y, t, **kw)


ACTORS["pov_recap"] = _pov_phone
