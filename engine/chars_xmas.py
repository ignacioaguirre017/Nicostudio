"""Characters for 'Santa Is in Your House' (ep023).

ash(P, d, c, L, a, t)   the thing that came down the chimney, drawn straight in the 3D world (any set can call it):
    a = {"x", "z" (torso centre on the ceiling), "ceil" (ceiling height), "yaw" (0 = its head towards +z),
         "walk" 0..1 (its limbs crawl), "ph" (crawl phase), "neck" 0..1.3 (the neck lowers the head, metres),
         "look" 0..1 + "lx ly lz" (the face turns from looking straight down to that point), "grin" 0..1, "jaw" 0..1
         (the mouth opens; the head stretches with it), "blink" 0..1, "reach" 0..1 + "rx ry rz" (both hands come off
         the ceiling towards that point), "sway" (the beard), "drip" 0..1 (a drop forms on the beard tip)}
    It is long and ash-grey, spread flat on the ceiling like a spider: elbows and knees hang down, the hands and feet
    grip the plaster. A long grey matted beard hangs from its chin.
nico_tab   Nico holding the tablet in both hands (its back to us, the screen lights his face).
pov_tablet(d, c, t, app, ...)   first person: the tablet held low in both hands, screen up, room beyond.
grab(d, c, k, t)   its long grey hands come down from the top of the frame and close on the camera.
"""
import math
from .draw import OUT, W, H, poly, circ, ell, line, arc, shade, mix, glow, rrect, rect, limb
from . import characters as ch

ASH = (158, 156, 150)
ASH_D = (112, 110, 106)
BEARD = (214, 210, 200)
BEARD_D = (160, 156, 148)


def _n(v):
    m = math.sqrt(sum(q * q for q in v)) or 1.0
    return tuple(q / m for q in v)


def _add(*vs):
    return tuple(sum(q) for q in zip(*vs))


def _mul(v, k):
    return tuple(q * k for q in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def _seg3(P, d, c, L, a, b, wm, col, out=True):
    """A thick 3D limb: width in metres, scaled by distance at each end (drawn as a tapered quad + round ends)."""
    da, db = P.depth(*a), P.depth(*b)
    if da < .07 and db < .07:
        return
    if da < .07 or db < .07:  # clip at the near plane
        k = (.07 - da) / (db - da)
        m = tuple(a[i] + (b[i] - a[i]) * k for i in range(3))
        if da < .07:
            a, da = m, .07
        else:
            b, db = m, .07
    A, B = P.p(*a), P.p(*b)
    ra, rb = P.F * wm / 2 / da, P.F * wm / 2 / db
    dx, dy = B[0] - A[0], B[1] - A[1]
    ln = math.hypot(dx, dy) or 1e-3
    nx, ny = -dy / ln, dx / ln
    colr = L.tone(col, *[(a[i] + b[i]) / 2 for i in range(3)]) if L else col
    ow = max(1.6, min(4.0, (ra + rb) * .18))
    if out:
        poly(d, c, [(A[0] + nx * (ra + ow), A[1] + ny * (ra + ow)), (B[0] + nx * (rb + ow), B[1] + ny * (rb + ow)),
                    (B[0] - nx * (rb + ow), B[1] - ny * (rb + ow)), (A[0] - nx * (ra + ow), A[1] - ny * (ra + ow))], OUT, w=0)
        circ(d, c, A[0], A[1], ra + ow, fill=OUT, w=0)
        circ(d, c, B[0], B[1], rb + ow, fill=OUT, w=0)
    poly(d, c, [(A[0] + nx * ra, A[1] + ny * ra), (B[0] + nx * rb, B[1] + ny * rb), (B[0] - nx * rb, B[1] - ny * rb),
                (A[0] - nx * ra, A[1] - ny * ra)], colr, w=0)
    circ(d, c, A[0], A[1], ra, fill=colr, w=0)
    circ(d, c, B[0], B[1], rb, fill=colr, w=0)


def _hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) < 3:
        return pts

    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, up = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(up) >= 2 and cr(up[-2], up[-1], p) <= 0:
            up.pop()
        up.append(p)
    return lo[:-1] + up[:-1]


def _ik(a, b, l1, l2, hint):
    """Joint between a and b for two bones l1, l2, bending towards hint (a direction)."""
    v = tuple(b[i] - a[i] for i in range(3))
    dist = math.sqrt(_dot(v, v)) or 1e-3
    dist_c = min(dist, l1 + l2 - 1e-3)
    x = (l1 * l1 - l2 * l2 + dist_c * dist_c) / (2 * dist_c)
    h = math.sqrt(max(0.0, l1 * l1 - x * x))
    u = _mul(v, 1 / dist)
    hn = _n(tuple(hint[i] - _dot(hint, u) * u[i] for i in range(3)))
    return _add(a, _mul(u, x), _mul(hn, h))


def ash(P, d, c, L, a, t):
    X, Z = a.get("x", 0.0), a.get("z", 0.0)
    ceil = a.get("ceil", 2.7)
    yaw = math.radians(a.get("yaw", 0.0))
    f = (math.sin(yaw), 0.0, math.cos(yaw))
    r = (math.cos(yaw), 0.0, -math.sin(yaw))
    walk, ph = a.get("walk", 0.0), a.get("ph", 0.0) + t * 2.2 * (1 if a.get("walk", 0.0) > 0 else 0)
    breath = math.sin(t * 1.7) * .012
    cy = ceil - .16
    C = (X, cy + breath, Z)
    chest = _add(C, _mul(f, .32))
    pelvis = _add(C, _mul(f, -.36), (0, .02, 0))
    parts = []

    def add(pt, fn):
        parts.append((P.depth(*pt), fn))
    # torso: a long, thin body flat under the plaster
    add(C, lambda: (_seg3(P, d, c, L, pelvis, chest, .36, ASH), _seg3(P, d, c, L, _add(chest, _mul(f, -.02)), _add(chest, _mul(f, .06)), .44, ASH),
                    _ribs(P, d, c, L, pelvis, chest, r)))
    # limbs: shoulder -> elbow (hanging down) -> hand flat on the ceiling
    reach = a.get("reach", 0.0)
    tgt = (a.get("rx", X), a.get("ry", 1.5), a.get("rz", Z))
    for side, root, fwd, l1, l2, spread in ((-1, chest, .55, .62, .66, .78), (1, chest, .55, .62, .66, .78),
                                            (-1, pelvis, -.45, .66, .7, .7), (1, pelvis, -.45, .66, .7, .7)):
        arm = root is chest
        sh = _add(root, _mul(r, side * (.2 if arm else .14)))
        q = ph * math.pi * 2 + (0 if (side > 0) == arm else math.pi)
        step = math.sin(q) * .22 * walk
        lift = max(0.0, math.cos(q)) * .1 * walk
        hand = _add(sh, _mul(r, side * spread), _mul(f, fwd + step))
        hand = (hand[0], ceil - .015 - lift, hand[2])
        if arm and reach > 0:  # the hands let go of the ceiling and come down at the target
            hs = _add(tgt, _mul(r, side * .2))
            hand = tuple(hand[i] + (hs[i] - hand[i]) * reach for i in range(3))
        el = _ik(sh, hand, l1, l2, (0, -1, 0) if not (arm and reach > .5) else _add((0, -.4, 0), _mul(r, side)))
        col = ASH if (side > 0) else shade(ASH, .93)

        def limbfn(sh=sh, el=el, hand=hand, col=col, arm=arm, side=side):
            _seg3(P, d, c, L, sh, el, .11 if arm else .13, col)
            _seg3(P, d, c, L, el, hand, .09 if arm else .1, col)
            _knob(P, d, c, L, el, .07 if arm else .08)
            _hand3(P, d, c, L, hand, el, side, arm, ceil)
        add(el, limbfn)
    # neck + head
    neck = a.get("neck", 0.0)
    base = _add(chest, _mul(f, .14), (0, -.06, 0))
    hc = _add(base, _mul(f, .06), (0, -.18 - neck, 0))
    lk = a.get("look", 0.0)
    down = (0.0, -1.0, 0.0)
    to = _n((a.get("lx", X) - hc[0], a.get("ly", 0.0) - hc[1], a.get("lz", Z) - hc[2]))
    fd = _n(_add(_mul(down, 1 - lk), _mul(to, lk)))
    ref = _n(_add(_mul(f, 1 - lk), _mul((0.0, 1.0, 0.0), lk)))   # face down: its crown points ahead; face to us: upright
    up = _n(tuple(ref[i] - _dot(ref, fd) * fd[i] for i in range(3)))
    rt = _cross(up, fd)
    sway = a.get("sway", 1.0)

    def neckfn():
        _seg3(P, d, c, L, base, _add(hc, _mul(up, .05)), .1, shade(ASH, .95))
    add(_add(base, _mul(_add(hc, _mul(base, -1)), .5)), neckfn)
    add(hc, lambda: _head(P, d, c, L, hc, fd, up, rt, a, t))
    # the beard hangs from the chin, always straight down
    jaw = a.get("jaw", 0.0)
    R = .17
    chin = _add(hc, _mul(up, -R * (1.0 + .55 * jaw)), _mul(fd, R * .45))
    rootl, tipl = [], []
    nb = 11
    for i in range(nb):
        u = (i - (nb - 1) / 2) / ((nb - 1) / 2)
        rp = _add(chin, _mul(rt, u * R * .85), _mul(up, abs(u) ** 1.5 * R * .45), _mul(fd, -abs(u) * R * .25))
        ln = (.34 - .14 * abs(u) ** 1.4) * (1.0 + .12 * math.sin(i * 2.3))
        sw = math.sin(t * 1.3 + i * .5) * .02 * sway
        rootl.append(rp)
        tipl.append((rp[0] + sw, rp[1] - ln, rp[2] + sw * .4))

    def beardfn():
        if not all(P.depth(*q) > .08 for q in rootl + tipl):
            return
        R_ = [P.p(*q) for q in rootl]
        T_ = [P.p(*q) for q in tipl]
        jag = []
        for i, q in enumerate(T_):  # ragged, clumped ends
            jag.append(q)
            if i < len(T_) - 1:
                m = ((q[0] + T_[i + 1][0]) / 2, (q[1] + T_[i + 1][1]) / 2)
                jag.append((m[0], m[1] - (R_[i][1] - q[1]) * .22 * (1 if i % 2 else .6)))
        mid = tuple(sum(q[i] for q in rootl) / len(rootl) for i in range(3))
        colb = L.tone(BEARD_D, *mid) if L else BEARD_D
        poly(d, c, R_ + jag[::-1], colb, w=max(2.0, P.F * .006 / max(.2, P.depth(*mid))))
        for i in range(len(R_)):  # strands
            for k_ in (0.0, .5):
                if i < len(R_) - 1 or k_ == 0:
                    j = min(len(R_) - 1, i + (1 if k_ else 0))
                    a_ = ((R_[i][0] + R_[j][0]) / 2 if k_ else R_[i][0], (R_[i][1] + R_[j][1]) / 2 if k_ else R_[i][1])
                    b_ = ((T_[i][0] + T_[j][0]) / 2 if k_ else T_[i][0], ((T_[i][1] + T_[j][1]) / 2 if k_ else T_[i][1]))
                    line(d, c, [a_, (a_[0] * .25 + b_[0] * .75, a_[1] * .25 + b_[1] * .75)], w=max(1.0, P.F * .004 / max(.2, P.depth(*mid))),
                         fill=L.tone(BEARD if (i + int(k_ * 2)) % 2 else shade(BEARD_D, .8), *mid) if L else BEARD)
    add(_add(chin, (0, -.12, 0), _mul(fd, .03)), beardfn)
    dr = a.get("drip", 0.0)
    if dr > 0:
        tip = (chin[0], chin[1] - .5, chin[2])

        def dropfn():
            if P.depth(*tip) > .1:
                sx, sy = P.p(*tip)
                rr = P.F * .012 * (.4 + .6 * dr) / P.depth(*tip)
                ell(d, c, sx, sy + rr * .4, rr, rr * 1.35, fill=(170, 176, 182), w=1.4)
                circ(d, c, sx - rr * .3, sy, rr * .3, fill=(240, 244, 248), w=0)
        add(_add(tip, (0, -.1, 0)), dropfn)
    for _, fn in sorted(parts, key=lambda q: -q[0]):
        fn()


def _ribs(P, d, c, L, pelvis, chest, r):
    for k in (.35, .5, .65, .8):
        m = tuple(pelvis[i] + (chest[i] - pelvis[i]) * k for i in range(3))
        a, b = _add(m, _mul(r, -.11), (0, -.03, 0)), _add(m, _mul(r, .11), (0, -.03, 0))
        if P.depth(*a) > .1 and P.depth(*b) > .1:
            mid = P.p(*_add(m, (0, -.16, 0)))
            A, B = P.p(*a), P.p(*b)
            line(d, c, [A, ((A[0] + B[0]) / 2 * .7 + mid[0] * .3, (A[1] + B[1]) / 2 * .7 + mid[1] * .3), B], w=max(1.2, P.F * .008 / P.depth(*m)),
                 fill=L.tone(ASH_D, *m) if L else ASH_D)


def _knob(P, d, c, L, q, rm):
    if P.depth(*q) > .08:
        sx, sy = P.p(*q)
        rr = P.F * rm / 2 / P.depth(*q)
        circ(d, c, sx, sy, rr, fill=L.tone(shade(ASH, .9), *q) if L else ASH, w=max(1.4, rr * .12))


def _hand3(P, d, c, L, hand, el, side, arm, ceil):
    """Long fingers splayed on the plaster (or curled, when the hand is off the ceiling)."""
    if P.depth(*hand) < .08:
        return
    v = _n((hand[0] - el[0], 0.0, hand[2] - el[2]))
    on = hand[1] > ceil - .05
    for i in range(4 if arm else 3):
        a = math.radians((i - 1.5) * (26 if arm else 22))
        dirv = (v[0] * math.cos(a) - v[2] * math.sin(a), 0.0, v[0] * math.sin(a) + v[2] * math.cos(a))
        ln = (.17 if arm else .12) * (1.0 if i in (1, 2) else .82)
        if on:
            k1 = _add(hand, _mul(dirv, ln * .55))
            k2 = _add(hand, _mul(dirv, ln))
            k2 = (k2[0], ceil - .005, k2[2])
        else:
            k1 = _add(hand, _mul(dirv, ln * .5), (0, -.03, 0))
            k2 = _add(k1, _mul(dirv, ln * .3), (0, -.1, 0))
        _seg3(P, d, c, L, hand, k1, .026, ASH)
        _seg3(P, d, c, L, k1, k2, .022, ASH)
    _knob(P, d, c, L, hand, .075 if arm else .085)


def _head(P, d, c, L, hc, fd, up, rt, a, t):
    jaw, grin = a.get("jaw", 0.0), a.get("grin", 0.0)
    R = .17
    st = 1.0 + .55 * jaw     # the head stretches downwards with the mouth
    cam = P.pos

    def surf(u, v, w):  # a point on the (stretched) head; u along rt, v along up, w along fd (unit sphere coords)
        vv = v * (st if v < 0 else 1.0)
        return _add(hc, _mul(rt, u * R * .84), _mul(up, vv * R * 1.18), _mul(fd, w * R * .95))
    pts = []
    for i in range(14):
        th = math.pi * i / 13
        for j in range(18):
            ph = 2 * math.pi * j / 18
            q = surf(math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph))
            if P.depth(*q) > .07:
                pts.append(P.p(*q))
    if len(pts) < 3:
        return
    hull = _hull(pts)
    col = L.tone(ASH, *hc) if L else ASH
    poly(d, c, hull, col, w=max(2.0, P.F * .01 / max(.2, P.depth(*hc))))

    def vis(u, v, w):
        q = surf(u, v, w)
        nrm = _n(_add(_mul(rt, u), _mul(up, v), _mul(fd, w)))
        tocam = _n(tuple(cam[i] - q[i] for i in range(3)))
        return q, _dot(nrm, tocam) > .08
    sc = P.F / max(.12, P.depth(*hc))
    # shading: the sides and the hollow cheeks fall away into shadow, a cold highlight on the brow
    for u, v, rr, cl, al in ((-.62, -.1, .55, (40, 38, 40), .35), (.62, -.1, .55, (40, 38, 40), .3), (-.32, -.3, .22, (60, 56, 58), .45),
                             (.32, -.3, .22, (60, 56, 58), .45), (0, .55, .35, (236, 236, 230), .18)):
        q, ok = vis(u, v, math.sqrt(max(.05, 1 - u * u - v * v)))
        if ok:
            sx, sy = P.p(*q)
            glow(d, c, circle=(sx, sy, sc * R * rr), col=cl, alpha=al, blur=sc * R * rr * .5)
    # ash smudges and a few lines of age
    for u, v in ((-.5, .5), (.45, .62), (.1, .85)):
        q, ok = vis(u, v, math.sqrt(max(0, 1 - u * u - v * v)))
        if ok:
            sx, sy = P.p(*q)
            ell(d, c, sx, sy, sc * .03, sc * .022, fill=L.tone(ASH_D, *q) if L else ASH_D, w=0)
    # a filthy, ragged old Santa hat pulled onto its crown
    hb = [surf(math.cos(a) * .9, .45, math.sin(a) * .9) for a in [i * math.pi / 9 for i in range(18)]]
    tip = _add(hc, _mul(up, R * 2.3), _mul(rt, R * 1.1), _mul(fd, -R * .3))
    if all(P.depth(*q) > .07 for q in hb + [tip]):
        hp = _hull([P.p(*q) for q in hb] + [P.p(*tip)])
        poly(d, c, hp, L.tone((150, 34, 38), *hc) if L else (150, 34, 38), w=max(2.0, sc * .008))
        rim = [P.p(*q) for q in hb] + [P.p(*hb[0])]
        line(d, c, rim, w=max(3.0, sc * .045), fill=OUT)
        line(d, c, rim, w=max(2.0, sc * .035), fill=L.tone((196, 188, 170), *hc) if L else (196, 188, 170))
        tx_, ty_ = P.p(*tip)
        circ(d, c, tx_, ty_, max(2.0, sc * .03), fill=L.tone((190, 182, 166), *tip) if L else (190, 182, 166), w=max(1.4, sc * .006))
    # eyes: deep dark sockets with a pin of light
    bl = a.get("blink", 0.0)
    for s_ in (-1, 1):
        u, v = s_ * .36, .2
        q, ok = vis(u, v, math.sqrt(1 - u * u - v * v))
        if ok:
            sx, sy = P.p(*q)
            rx, ry = sc * .046, sc * .038 * (1 - .9 * bl)
            ell(d, c, sx, sy - sc * .006, rx * 1.45, sc * .062, fill=shade(col, .62), w=0)
            arc(d, c, sx, sy + sc * .03, sc * .07, 215, 325, w=max(1.4, sc * .008), fill=shade(col, .45))
            ell(d, c, sx, sy, rx, max(.8, ry), fill=(14, 12, 14), w=max(1.2, sc * .006))
            if bl < .5:
                circ(d, c, sx + rx * .15, sy - ry * .1, max(1.0, sc * .007), fill=(236, 236, 226), w=0)
    # nose: two slits
    q, ok = vis(0, -.05, 1.0)
    if ok:
        sx, sy = P.p(*q)
        for s_ in (-1, 1):
            ell(d, c, sx + s_ * sc * .012, sy, sc * .006, sc * .012, fill=(40, 36, 36), w=0)
    # mouth: a thin line that pulls into a wide grin, then opens (teeth top and bottom)
    wid = .42 + .42 * grin
    top, bot = [], []
    _, mouth_ok = vis(0.0, -.42, .9)
    n = 12
    for i in range(n + 1):
        u = -wid + 2 * wid * i / n
        curve = (1 - (u / max(wid, 1e-3)) ** 2)
        v0 = -.42 + .12 * grin * (u / max(wid, 1e-3)) ** 2
        vt = v0 - .02 * curve * grin
        vb = v0 - (.03 + .5 * jaw) * curve - .02
        qa, _ = vis(u, vt, math.sqrt(max(.05, 1 - u * u - vt * vt * .6)))
        qb, _ = vis(u, vb, math.sqrt(max(.05, 1 - u * u - (vb * .7) ** 2)))
        if mouth_ok and P.depth(*qa) > .05 and P.depth(*qb) > .05:
            top.append(P.p(*qa))
            bot.append(P.p(*qb))
    if len(top) > 2:
        mouth = top + bot[::-1]
        poly(d, c, mouth, (24, 14, 18), w=max(1.4, sc * .007))
        if grin > .2 or jaw > .05:
            for i in range(1, len(top) - 1):
                tx, ty = top[i]
                bx, by = bot[i]
                h = (by - ty)
                tw = sc * .018
                poly(d, c, [(tx - tw, ty), (tx + tw, ty), (tx, ty + min(h * .45, sc * .05))], (232, 228, 214), w=1.0)
                poly(d, c, [(bx - tw, by), (bx + tw, by), (bx, by - min(h * .45, sc * .05))], (232, 228, 214), w=1.0)


# ------------------------------------------------------------------ Nico with the tablet
TAB_BACK = (52, 56, 66)


def nico_tab(d, c, x, y, t=0.0, s=1.0, face=0, glow_k=1.0, lift=0.0, **kw):
    """Nico holding the tablet in both hands in front of his chest (we see its back; the screen lights his face).
    lift 0..1 raises it towards his face. Any person() keyword works (walk, eyes, mouth, sit_knee...)."""
    f = face if face else 1
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s
    ty = sh_y + (62 - 40 * lift) * s
    tx = x + (f * 18 * s if face else 0)
    hands = [(tx - 46 * s, ty + 6 * s), (tx + 46 * s, ty + 6 * s)]
    kw.pop("hold", None)
    kw.setdefault("pose", "hold2")
    r = ch.person(d, c, x, y, t, face=face, s=s, hands=hands, style=ch.NICO, **kw)
    if glow_k > 0:  # the screen light on his face
        hx, hy = r["head"]
        glow(d, c, circle=(hx, hy + 20 * s, 64 * s), col=(170, 200, 255), alpha=.18 * glow_k, blur=18 * s)
    w_, h_ = 54 * s, 38 * s
    rrect(d, c, tx - w_, ty - h_, tx + w_, ty + h_, 8 * s, fill=TAB_BACK, w=3 * s)
    circ(d, c, tx, ty - h_ + 9 * s, 3 * s, fill=(30, 32, 38), w=0)
    if glow_k > 0:
        glow(d, c, [(tx - w_, ty - h_), (tx + w_, ty - h_), (tx + w_ * 1.3, ty - h_ - 30 * s), (tx - w_ * 1.3, ty - h_ - 30 * s)],
             col=(150, 190, 255), alpha=.12 * glow_k, blur=10 * s)
    for sx in (-1, 1):  # hands on the tablet's sides: fingers behind, thumb over the front edge
        hx, hy = tx + sx * (w_ + 2 * s), ty + 6 * s
        ell(d, c, hx, hy, 12 * s, 15 * s, fill=ch.SKIN, w=3 * s)
        line(d, c, [(hx - sx * 2 * s, hy - 10 * s), (hx - sx * 14 * s, hy - 16 * s)], w=9 * s, fill=OUT)
        line(d, c, [(hx - sx * 2 * s, hy - 10 * s), (hx - sx * 14 * s, hy - 16 * s)], w=5.5 * s, fill=ch.SKIN)


# ------------------------------------------------------------------ first person
TAB = (100, 600, 620, 1080)    # the tablet's body in POV shots (same lower corners as the baby monitor's, so the same hands hold it)
TABS = (132, 628, 588, 1036)   # its screen


def pov_tablet(d, c, t, app, shake=0.0, y_off=0.0, tilt=0.0, dark=0.0, drop=0.0, drop_xy=(420, 900)):
    """The tablet held low in both hands (screen towards us). app = the tracker's state (sets_xmas.draw_app).
    The hands are the baby monitor's (sets_house._pov_hand): palms round the lower corners, thumbs on the face."""
    from .draw import Cam
    from .sets_house import _pov_hand
    jx = math.sin(t * 31) * 6 * shake + math.sin(t * 13) * 3 * shake
    jy = math.cos(t * 27) * 5 * shake + y_off
    cc = Cam(zoom=c.z, cx=c.cx - jx / max(c.z, 1e-3), cy=c.cy - jy / max(c.z, 1e-3), ss=c.ss)
    cc.sx, cc.sy = c.sx, c.sy
    x0, y0, x1, y1 = TAB
    rrect(d, cc, x0, y0, x1, y1, 34, fill=(34, 36, 42), w=4)
    rrect(d, cc, x0 + 8, y0 + 8, x1 - 8, y1 - 8, 28, fill=None, outline=(58, 60, 68), w=2)
    sx0, sy0, sx1, sy1 = TABS
    rect(d, cc, sx0 - 3, sy0 - 3, sx1 + 3, sy1 + 3, fill=(6, 8, 12), w=2)
    _app_in_rect(d, cc, app, t, sx0, sy0, sx1, sy1)
    if drop > 0:  # a cold grey drop lands on the glass and splashes
        dx, dy = drop_xy
        k = min(1.0, drop)
        ell(d, cc, dx, dy, 18 + 30 * k, 14 + 20 * k, fill=(120, 126, 132), w=3)
        ell(d, cc, dx - 9, dy - 6, 8 + 8 * k, 5 + 4 * k, fill=(236, 240, 244), w=0)
        for i in range(6):
            a = i * 1.05 + 0.4
            rr = 40 + 40 * k
            circ(d, cc, dx + math.cos(a) * rr, dy + math.sin(a) * rr * .7, 3 + 5 * k, fill=(120, 126, 132), w=1.5)
    glow(d, cc, [(sx0 + 30, sy0), (sx0 + 150, sy0), (sx0 + 70, sy1), (sx0 - 10, sy1)], col=(255, 255, 255), alpha=.05)
    if dark > 0:
        glow(d, cc, [(sx0, sy0), (sx1, sy0), (sx1, sy1), (sx0, sy1)], col=(0, 0, 0), alpha=dark)
    glow(d, cc, circle=(360, 1180, 300), col=(150, 190, 255), alpha=.08)   # the screen light on his hands
    for side in (-1, 1):
        _pov_hand(d, cc, side, 0.0)
    hood, hood_d = (226, 98, 42), (176, 70, 30)
    for side in (-1, 1):
        def X(x, side=side):
            return x if side < 0 else W - x
        poly(d, cc, [(X(-60), H + 80), (X(260), H + 80), (X(232), 1190), (X(16), 1176)], hood, w=4)
        poly(d, cc, [(X(10), 1172), (X(238), 1186), (X(232), 1232), (X(4), 1220)], hood_d, w=3)


def _app_in_rect(d, c, app, t, x0, y0, x1, y1):
    """Draw the app into a screen-space rectangle by remapping its 720-wide layout."""
    from .sets_xmas import draw_app
    from .draw import Cam
    k = (x1 - x0) / 720.0
    # a camera whose logical (0..720, 0..h) lands on the rectangle (through the parent camera c)
    X0, Y0 = c.p(x0, y0)
    sub = Cam(zoom=1.0, ss=c.ss * k * c.z)
    sub.cx = W / 2 - X0 / (c.ss * k * c.z)
    sub.cy = H / 2 - Y0 / (c.ss * k * c.z)
    draw_app(d, sub, t, app, 720, (y1 - y0) / k)


def grab(d, c, k, t):
    """Its long grey hands come in from both sides of the frame and grip the camera's edges."""
    if k <= 0:
        return
    from .chars_house import _grip_hand
    col = (132, 130, 126)
    for sx in (-1, 1):
        e = min(1.0, k * 1.15)
        hx = 360 + sx * (620 - 220 * e)
        hy = 1110 - 60 * e
        sh = (360 + sx * 760, 520)
        limb(d, c, sh, (hx + sx * 30, hy - 10), 110, col)
        _grip_hand(d, c, hx, hy, 4.4, sx, col, g=min(1.0, k * 1.4))
