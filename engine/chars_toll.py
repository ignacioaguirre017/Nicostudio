"""The thing in the long car (ep015 'Exact Change'): heads that are drawn as little globes (they can look any way),
and the one endless body they all grow from, which crawls along any path of the world. Sets: engine/sets_toll.py."""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, ease

SKIN = (246, 246, 244)
SKIN_D = (206, 208, 212)
RED = (190, 66, 34)
HAIR_N = (70, 46, 32)
GLOVE = (40, 36, 40)
VEST = (240, 130, 36)
STRIPE = (236, 240, 160)


def thead(d, c, hx, hy, s, yaw=0.0, kind="blank", smile=.8, eyes=1.0, look=0.0, grow=1.0, pitch=0.0, t=0.0, open_=0.0, blink=0.0):
    """A head of radius 58 * s. yaw in degrees: 0 looks at the camera, -90 = to the left of the screen, 180 = away.
    kind: driver, red, bald, blank, nico. For nico, grow 0..1: his face, hair and cap come up out of the blank skin."""
    R = 58 * s
    ya = math.radians(yaw)

    def S(a, v):  # a point of the face: a = degrees round the head from the nose, v = height (-1..1, down positive)
        q = math.radians(a) + ya
        rr = math.sqrt(max(0.0, 1 - min(1, v * v * .8)))
        return hx + math.sin(q) * R * rr, hy + v * R + pitch * R * .3 * math.cos(q), math.cos(q)
    back = math.cos(ya) < -.15
    # hair behind the head
    if kind == "red":
        for i in range(15):
            a = math.pi * (.86 + 1.28 * i / 14)
            r = R * (1.10 + .06 * math.sin(i * 2.4))
            circ(d, c, hx + math.cos(a) * r, hy + math.sin(a) * r * 1.02 + R * .1, R * .34, fill=RED, w=3 * s)
        for sx in (-1, 1):
            for k in range(3):
                circ(d, c, hx + sx * R * (1.02 + .05 * (k % 2)), hy + R * (.25 + .34 * k), R * .28, fill=shade(RED, .9), w=3 * s)
    g = ease(min(1, max(0, grow))) if kind == "nico" else 0.0
    if kind == "nico" and g > 0:
        for sx in (-1, 1):
            k = g
            poly(d, c, [(hx + sx * R * .75, hy - R * .4), (hx + sx * R * (.9 + .4 * k), hy + R * .12 * k), (hx + sx * R * 1.0, hy + R * .1), (hx + sx * R * (.95 + .25 * k), hy + R * .5 * k),
                        (hx + sx * R * .8, hy + R * .33), (hx + sx * R * .55, hy - R * .3)], mix(SKIN, HAIR_N, g), w=3 * s)
    ell(d, c, hx, hy + R * .34 * open_, R * (1 + .05 * open_), R * (1 + .40 * open_), fill=SKIN, w=4 * s)  # the jaw drops with the mouth
    if kind in ("driver", "bald"):  # ears: on the side of the head, a fold inside so that they never look like an eye
        for sg in (-1, 1):
            X, Y, z = S(sg * 96, .08)
            if z > -.45:
                f_ = -1 if math.sin(math.radians(sg * 96) + ya) < 0 else 1
                if z > .3:
                    poly(d, c, [(X - 6 * s, Y - 14 * s), (X + 5 * s, Y - 15 * s), (X + 8 * s, Y - 4 * s), (X + 3 * s, Y + 8 * s), (X - 2 * s, Y + 15 * s), (X - 7 * s, Y + 6 * s)], SKIN_D, w=2.6 * s)
                    line(d, c, [(X - 1 * s, Y - 8 * s), (X + 2 * s, Y - 1 * s), (X - 2 * s, Y + 6 * s)], w=2 * s, fill=(140, 140, 146))
                else:
                    ell(d, c, X, Y, R * .15, R * .24, fill=SKIN, w=3 * s)
    if kind == "bald" and not back:
        for k in (-1, 0, 1):
            X, Y, z = S(k * 22, -.82)
            if z > .1:
                arc(d, c, X, Y, 15 * s, 200, 320, w=2 * s, fill=(150, 150, 156))
    # face
    e_k = eyes if kind != "nico" else eyes * ease(min(1, max(0, grow * 2.2 - .5)))
    if kind == "blank":
        e_k = 0.0
    if kind == "blank" or (kind == "nico" and g < .55):  # shallow dents where a face should be
        for a in (-22, 22):
            X, Y, z = S(a, .16)
            if z > .15:
                ell(d, c, X, Y, 13 * s * z, 11 * s, fill=mix(SKIN_D, SKIN, g), w=0)
        X, Y, z = S(0, .6)
        if z > .15:
            ell(d, c, X, Y, 15 * s * z, 4 * s, fill=mix(SKIN_D, SKIN, g), w=0)
    if e_k > .02:
        for a in (-22, 23):
            X, Y, z = S(a, .18)
            if z > .12:
                op = (1 - blink)
                rx, ry = 15 * s * (.35 + .65 * z) * min(1, e_k * 1.3), 21 * s * e_k * max(.06, op)
                ell(d, c, X, Y, rx, ry, fill=(255, 255, 255), w=3.6 * s)
                if op > .3:
                    circ(d, c, X + look * 6 * s, Y + 2 * s, 3.4 * s * e_k, fill=OUT, w=0)
        if kind == "driver":
            for a in (-22, 23):
                X, Y, z = S(a, -.26)
                if z > .2:
                    line(d, c, [(X - 13 * s * z, Y), (X + 13 * s * z, Y)], w=4 * s)
    sm = smile if kind not in ("blank",) else 0.0
    if kind == "nico":
        sm *= ease(min(1, max(0, grow * 2.0 - .95)))
    if sm > .03:  # the same smile on every head
        half = 12 + 36 * sm
        n = 12
        top, bot = [], []
        for i in range(n + 1):
            u = 2 * i / n - 1
            X, Y, z = S(u * half, .62 - .22 * sm * u * u)
            if z > .16:
                dp = (3 + 13 * sm + 30 * open_) * s * (1 - u * u) ** .6
                top.append((X, Y - dp * .25)); bot.append((X, Y + dp))
        if len(top) > 3:
            poly(d, c, top + bot[::-1], mix((252, 252, 246), (20, 6, 8), min(1, open_ * 1.5)), w=3.4 * s)
            for i in range(1, len(top) - 1):
                ln = .5 if open_ > .1 else 1
                line(d, c, [top[i], (top[i][0] + (bot[i][0] - top[i][0]) * ln, top[i][1] + (bot[i][1] - top[i][1]) * ln * (.45 if open_ > .1 else 1))], w=1.6 * s, round_caps=False, fill=OUT if open_ < .1 else (240, 240, 232))
    if kind in ("bald",):
        X, Y, z = S(0, .46)
        if z > .1:
            poly(d, c, [(X, Y - 5 * s), (X + 24 * s * z, Y - 7 * s), (X + 32 * s * z, Y + 7 * s), (X, Y + 4 * s), (X - 32 * s * z, Y + 7 * s), (X - 24 * s * z, Y - 7 * s)], (120, 100, 84), w=2.6 * s)
    # hair and hats in front
    if kind == "red" and not back:
        for a in (-60, -36, -12, 12, 36, 60):
            X, Y, z = S(a, -.72)
            if z > 0:
                circ(d, c, X, Y, R * .25 * (.6 + .4 * z), fill=RED, w=3 * s)
    elif kind == "red":
        for i in range(24, -1, -1):  # curls all over the back of her head
            q_ = (i / 24) ** .5
            circ(d, c, hx + R * .92 * math.cos(i * 2.4) * q_, hy + R * .9 * math.sin(i * 2.4) * q_, R * .30, fill=shade(RED, 1.0 - .14 * (i % 2)), w=2.5 * s)
    if kind == "driver":  # a chauffeur's cap
        poly(d, c, [(hx - R * 1.0, hy - R * .42), (hx - R * 1.12, hy - R * 1.0), (hx - R * .4, hy - R * 1.28), (hx + R * .4, hy - R * 1.28), (hx + R * 1.12, hy - R * 1.0), (hx + R * 1.0, hy - R * .42)], (34, 36, 46), w=3.5 * s)
        poly(d, c, [(hx - R * 1.0, hy - R * .66), (hx + R * 1.0, hy - R * .66), (hx + R * 1.0, hy - R * .42), (hx - R * 1.0, hy - R * .42)], (70, 28, 32), w=2.5 * s)
        pts = []
        for a in range(-70, 71, 20):
            X, Y, z = S(a, -.40)
            if z > -.1:
                pts.append((X + math.sin(math.radians(a) + ya) * R * .16, Y + .1 * R * z))
        if len(pts) > 2:
            poly(d, c, pts + [(q[0], q[1] - R * .12) for q in pts[::-1]], (16, 16, 22), w=2.5 * s)
    if kind == "nico" and g > .04:
        H = mix(SKIN, HAIR_N, g)
        fr = [(-58, -26), (-50, 4), (-38, -10), (-30, 12), (-16, -8), (-6, 10), (6, -8), (18, 8), (28, -10), (42, 4), (48, -14), (60, -6), (58, -30), (-50, -38)]
        poly(d, c, [(hx + a * s, hy + (-36 + (b + 36) * g) * s) for a, b in fr], H, w=(2 + 1 * s) * min(1, g * 2))
        kc = ease(min(1, max(0, grow * 1.6 - .6)))
        if kc > .02:
            up = lambda b: -22 + (b + 22) * kc
            cap = [(-60, -24), (-50, -56), (-10, -70), (34, -62), (58, -34), (58, -22)]
            cc = mix(SKIN, (30, 30, 36), kc)
            poly(d, c, [(hx + a * s * (1.0), hy + up(b) * s) for a, b in cap], cc, w=3 * s)
            line(d, c, [(hx + a * s, hy + up(b) * s) for a, b in cap[:5]], w=2 * s, fill=mix(SKIN, (140, 140, 155), kc))
            poly(d, c, [(hx + a * s, hy + up(b) * s) for a, b in ((-34, -50), (-16, -54), (-14, -38), (-32, -34))], mix(SKIN, (255, 205, 40), kc), w=2 * s)
            poly(d, c, [(hx + (46 + (a - 46) * kc) * s, hy + up(b) * s) for a, b in ((46, -30), (100, -26), (96, -16), (50, -18))], mix(SKIN, (70, 70, 80), kc), w=3 * s)


def look_yaw(P, h, tgt):
    """Screen yaw of a head at h (world) that looks at the point tgt."""
    fx, fz = tgt[0] - h[0], tgt[2] - h[2]
    cx, cz = P.pos[0] - h[0], P.pos[2] - h[2]
    a = math.atan2(fx, fz) - math.atan2(cx, cz)
    a = (a + math.pi) % (2 * math.pi) - math.pi
    return -math.degrees(a)


def path_at(path, L):
    """Point and direction at length L along a 3D polyline (before its start / after its end: straight on)."""
    if L <= 0:
        a, b = path[0], path[1]
        n = math.dist(a, b)
        u = [(b[i] - a[i]) / n for i in range(3)]
        return [a[i] + u[i] * L for i in range(3)], u
    for a, b in zip(path, path[1:]):
        n = math.dist(a, b)
        if L <= n:
            u = [(b[i] - a[i]) / n for i in range(3)]
            return [a[i] + u[i] * L for i in range(3)], u
        L -= n
    u = [(path[-1][i] - path[-2][i]) / math.dist(path[-1], path[-2]) for i in range(3)]
    return [path[-1][i] + u[i] * L for i in range(3)], u


def crawler_items(P, d, c, L, t, path, adv, heads=("blank", "bald", "red", "driver"), step=1.25, tail=1.0, r=.17, tgt=None, crawl=1.0, hide=None, grow=0.0, neck=.5,
                  top=False, smile=.85, ground=0.0, rise=None, tinted=None, legs=True, spread=.50, car_z=None):
    """The thing on a path: [(depth, draw)] pieces for the painter's list. adv = how far its first head has come. hide(x, y, z)
    -> how visible it is there (0 = in the dark of the car, 1 = outside). tgt = the point every head looks at. rise = {i: extra height of head i}."""
    out = []
    total = step * (len(heads) - 1) + tail
    n = int(total / .11)
    pts = []
    for i in range(n + 1):
        q, u = path_at(path, adv - total * i / n)
        ph = adv * 3.2 - i * .32
        q = [q[0], q[1] + .035 * math.sin(t * 5 + i * .5) * crawl, q[2]]
        pts.append((q, u))

    def col(q, k=1.0):
        return L.tone(SKIN, q[0], q[1] + .3, q[2], k=k)

    def wpx(q, w):
        return P.F * w / max(.15, P.depth(*q))
    for i in range(n):
        a, b = pts[i][0], pts[i + 1][0]
        fd = hide(*b) if hide else 1.0  # 1 outside, down to 0 in the dark of the car
        if P.depth(*a) < .25 or P.depth(*b) < .25 or fd < .03:
            continue
        rad = r * (1.0 + .10 * math.sin(i * .9)) * (1 - .75 * max(0, (i - n + 7) / 7))

        def seg(a=a, b=b, rad=rad, i=i, fd=fd):
            A, B = P.p(*a), P.p(*b)
            w = wpx(a, rad * 2)
            o = max(3.0, w * .07)
            line(d, c, [A, B], w=w + 2 * o, fill=OUT, round_caps=(i in (0, n - 1)))
            line(d, c, [A, B], w=w, fill=col(a, fd))
            if i % 3 == 0:  # creases
                mx, my = (A[0] + B[0]) / 2, (A[1] + B[1]) / 2
                dx, dy = B[0] - A[0], B[1] - A[1]
                q = math.hypot(dx, dy)
                if q > w * .12:
                    nx, ny = -dy / q, dx / q
                    line(d, c, [(mx + nx * w * .42, my + ny * w * .42), (mx - dx / q * w * .07, my - dy / q * w * .07), (mx - nx * w * .42, my - ny * w * .42)], w=max(1.2, w * .03), fill=col(a, .74 * fd))
        out.append((P.depth(*[(a[k] + b[k]) / 2 for k in range(3)]), seg))
    if legs:
        m = int(total / .42)
        for i in range(m + 1):  # arms instead of legs: pairs of them, hands flat on the ground
            s0 = adv - .18 - i * .42
            q, u = path_at(path, s0)
            fd = hide(*q) if hide else 1.0
            if fd < .03:
                continue
            fo = 1.0 if car_z is None or abs(q[0]) > .95 else ease(max(0.0, min(1.0, (car_z + .25 - q[2]) / .85)))  # folded against the body in the car, they unfold to the road
            sp_ = .24 + (spread - .24) * fo
            for sg in (-1, 1):
                sx, sz = u[2] * sg, -u[0] * sg
                nn = math.hypot(sx, sz) or 1.0
                sx, sz = sx / nn, sz / nn
                ph = s0 * 0 + t * 6.0 * 1.0 + i * 1.1 + (math.pi if sg > 0 else 0)
                st = .20 * math.sin(ph) * crawl
                lf = .14 * max(0, math.cos(ph)) * crawl
                sh = (q[0] + sx * r * .7, q[1], q[2] + sz * r * .7)
                ft = (q[0] + sx * sp_ + u[0] * st * fo, (ground + .03 + lf) * fo + (q[1] - .16) * (1 - fo), q[2] + sz * sp_ + u[2] * st * fo)
                el = ((sh[0] + ft[0]) / 2 + sx * .16, (sh[1] + ft[1]) / 2 + .20, (sh[2] + ft[2]) / 2 + sz * .16)
                if min(P.depth(*z) for z in (sh, ft, el)) < .25:
                    continue

                def arm(sh=sh, ft=ft, el=el, u=u, sx=sx, sz=sz, fd=fd):
                    A, E, F_ = P.p(*sh), P.p(*el), P.p(*ft)
                    w = wpx(el, .075)
                    o = max(2.2, w * .16)
                    for q0 in range(4):  # fingers
                        an = (q0 - 1.5) * .35
                        tip = (ft[0] + (u[0] * math.cos(an) + sx * math.sin(an)) * .16, ft[1] - .02, ft[2] + (u[2] * math.cos(an) + sz * math.sin(an)) * .16)
                        if P.depth(*tip) > .2:
                            line(d, c, [F_, P.p(*tip)], w=w * .5 + 2 * o, fill=OUT)
                            line(d, c, [F_, P.p(*tip)], w=w * .5, fill=col(ft, .95 * fd))
                    line(d, c, [A, E, F_], w=w + 2 * o, fill=OUT)
                    line(d, c, [A, E, F_], w=w, fill=col(el, fd))
                out.append((P.depth(*el), arm))
    for j, kind in enumerate(heads):
        q, u = path_at(path, adv - j * step)
        fd = hide(*q) if hide else 1.0
        if fd < .03:
            continue
        nk = neck + (rise or {}).get(str(j), (rise or {}).get(j, 0.0))
        sw = math.sin(t * 1.7 + j * 1.9) * .05
        h = (q[0] + sw + u[0] * .16, q[1] + nk, q[2] + u[2] * .16 + .04 * math.cos(t * 1.3 + j))
        if P.depth(*h) < .3:
            continue

        def head(q=q, h=h, kind=kind, j=j, u=u, fd=fd):
            A, B = P.p(*q), P.p(*h)
            k = P.F / (P.depth(*h) * 200)
            w = wpx(q, .12)
            o = max(2.4, w * .12)
            M = ((A[0] + B[0]) / 2 + 6 * k * math.sin(t * 2 + j), (A[1] + B[1]) / 2)
            line(d, c, [A, M, B], w=w + 2 * o, fill=OUT)
            line(d, c, [A, M, B], w=w, fill=col(q, fd))
            # what is left of the work vest, round the bottom of the neck
            if kind != "driver" and not top:
                v = wpx(q, .16)
                poly(d, c, [(A[0] - v * 1.25, A[1] - v * .35), (A[0] - v * .5, A[1] - v * 1.15), (A[0] + v * .5, A[1] - v * 1.15), (A[0] + v * 1.25, A[1] - v * .35), (A[0] + v * .9, A[1] + v * .7), (A[0], A[1] + v * .25), (A[0] - v * .9, A[1] + v * .7)],
                     L.tone(VEST, *q, k=fd), w=o * .9)
                line(d, c, [(A[0] - v * .95, A[1] + v * .1), (A[0], A[1] - v * .3), (A[0] + v * .95, A[1] + v * .1)], w=v * .24, fill=L.tone(STRIPE, *q, k=fd), round_caps=False)
            yaw = look_yaw(P, h, tgt) if tgt else look_yaw(P, h, (h[0] + u[0], 0, h[2] + u[2]))
            if top:
                yaw = 12 * math.sin(t + j)
            fn = lambda dd: thead(dd, c, B[0], B[1], k * (.92 if top else .86), yaw=yaw, kind="nico" if (kind == "blank" and grow > 0) else kind, grow=grow, smile=smile, t=t)
            (tinted or (lambda dd, rgb, f: f(dd)))(d, tuple(v * fd for v in L.mul(*h)), fn)
        out.append((P.depth(*h) - .12, head))
    return out


def toll_head(d, c, x, y, t=0.0, s=1.0, kind="nico", yaw=0.0, smile=.85, grow=1.0, look=0.0, pitch=0.0, open_=0.0, neck_to=None, vest=True, blink=0.0, rot=0.0, **_):
    """One of its heads close up, on its long neck. (x, y) = the middle of the head; neck_to = (x, y) where the neck
    leaves the picture."""
    if neck_to:
        bx, by = neck_to
        pts = []
        for i in range(13):
            u = i / 12
            pts.append((x + (bx - x) * u + math.sin(u * math.pi) * 40 * s * (1 if bx >= x else -1), y + (by - y) * u))
        line(d, c, pts, w=48 * s, fill=OUT)
        line(d, c, pts, w=40 * s, fill=SKIN)
        for i in range(2, 12):
            q = pts[i]
            line(d, c, [(q[0] - 15 * s, q[1] - 3 * s), (q[0], q[1] + 2 * s), (q[0] + 15 * s, q[1] - 3 * s)], w=2.4 * s, fill=SKIN_D)
    if abs(rot) > .01:
        from .draw import rotated
        rotated(d, c, x, y, rot, lambda dd: thead(dd, c, x, y, s, yaw=yaw, kind=kind, smile=smile, grow=grow, look=look, pitch=pitch, t=t, open_=open_, blink=blink))
    else:
        thead(d, c, x, y, s, yaw=yaw, kind=kind, smile=smile, grow=grow, look=look, pitch=pitch, t=t, open_=open_, blink=blink)


def glove(d, c, x, y, t=0.0, s=1.0, coin=1.0, ax=420.0, ay=600.0, aw=44.0, **_):
    """The driver's gloved hand, palm up, held out to us: the sleeve comes from his window at (ax, ay), aw wide there."""
    wx, wy = x + 70 * s, y - 46 * s
    dx, dy = wx - ax, wy - ay
    L = math.hypot(dx, dy) + 1e-6
    nx, ny = -dy / L, dx / L
    w1 = 54 * s
    cx_, cy_ = wx - dx / L * 34 * s, wy - dy / L * 34 * s
    poly(d, c, [(ax + nx * aw / 2, ay + ny * aw / 2), (ax - nx * aw / 2, ay - ny * aw / 2), (cx_ - nx * w1, cy_ - ny * w1), (cx_ + nx * w1, cy_ + ny * w1)], (62, 64, 78), w=5 * s)
    circ(d, c, ax, ay, aw / 2 + 2.5, fill=OUT, w=0)  # the shoulder
    circ(d, c, ax, ay, aw / 2 - 2.5, fill=(62, 64, 78), w=0)
    line(d, c, [(ax, ay), (ax + dx * .12, ay + dy * .12)], w=aw - 5, fill=(62, 64, 78), round_caps=False)
    line(d, c, [(cx_, cy_), (wx, wy)], w=86 * s, fill=OUT)
    line(d, c, [(cx_, cy_), (wx, wy)], w=76 * s, fill=SKIN)
    for wd, cc in ((46, OUT), (36, GLOVE)):  # thumb, behind the palm
        line(d, c, [(x - 40 * s, y - 34 * s), (x - 84 * s, y - 62 * s), (x - 112 * s, y - 50 * s)], w=wd * s, fill=cc)
    for i, (a, ln) in enumerate(((214, 150), (232, 170), (250, 168), (268, 142))):
        e = (x + math.cos(math.radians(a)) * ln * s, y + 6 * s - math.sin(math.radians(a)) * ln * .78 * s)
        b = (x + (i - 1.5) * 24 * s, y + 14 * s)
        for wd, cc in ((46, OUT), (36, GLOVE)):
            line(d, c, [b, ((b[0] + e[0]) / 2, (b[1] + e[1]) / 2 + 4 * s), e], w=wd * s, fill=cc)
    ell(d, c, x + 8 * s, y, 88 * s, 62 * s, fill=GLOVE, w=5 * s)
    ell(d, c, x + 6 * s, y + 2 * s, 64 * s, 42 * s, fill=shade(GLOVE, 1.35), w=0)
    if coin > 0:
        for dx, dy, r in ((-24, 0, 25), (28, -10, 25), (6, 18, 25)):
            ell(d, c, x + dx * s, y + dy * s + 4 * s, r * s, r * .62 * s, fill=(120, 90, 40), w=3 * s)
            ell(d, c, x + dx * s, y + dy * s, r * s, r * .62 * s, fill=(206, 168, 84), w=3 * s)
            ell(d, c, x + dx * s, y + dy * s, r * .62 * s, r * .36 * s, fill=(176, 138, 62), w=2 * s)


ACTORS = {"toll_head": toll_head, "glove": glove}
