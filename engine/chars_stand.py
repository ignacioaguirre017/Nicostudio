"""'Keep It Dancing' (ep031): the tube man (an inflatable air dancer) as a real 3D tube, plus the first-person and
top-down Nico pieces the fireworks stand needs.

The tube man is drawn by the set (sets_stand) so that it is depth-sorted with the stand, the poles and the people.
A tube man spec (dict, any value animatable in the shot):
  x, z, y          where its open bottom end is (y = .85 on top of its fan, 0 on the ground)
  yaw              the way its painted face looks (0 = +z, towards the stand from the road; 180 = towards the road)
  L                length (5.6 m);  air 0..1 = empty and creased (0) .. full and round (1);  r = full radius (.27)
  mode             "dance" (standing on its base, wiggling: `dance` 0..1, `lean` deg forwards, `side` deg sideways)
                   "bend"  (a curve from the base to a head point: `head` [x, y, z], `hdir` [x, y, z] = the way the
                            curve arrives at the head (default straight down = hanging upside down), `h1` / `h2`
                            how far the curve rises over the base / comes from above the head; `bdir` = the way it leaves
                            the base (default up), `bx`/`bz`/`by` lift the open bottom end)
                   "heap"  (a pile of nylon on the ground; `fall` 0..1 blends the standing tube down into the pile)
  arms             "droop" (hang down), "flail" (thrown about with the dance), "reach" (towards `arm_to` [x, y, z]),
                   "spread"; `arm_k` 0..1 blends droop -> that.   La = arm length (2.1)
  face             dict: look [x, y, z] (the painted pupils turn to it when `real` > 0), real 0..1, blink 0..1,
                   open 0..1 (the painted smile opens into a hole), skin "red" | "nico"
  breath 0..1      the nylon swells and sinks like breathing;  flutter 0..1 (the wind ripples it)
  col              body colour (default faded red);  fringe True (the yellow strips on top)
"""
import math
from .draw import OUT, poly, circ, ell, line, shade, mix, glow, lerp, ease
from . import characters as ch

RED = (204, 46, 44)
RED_D = (150, 30, 32)
YEL = (250, 206, 52)
ORANGE = (226, 98, 42)
SKIN = (250, 250, 250)


def _add(a, b, k=1.0):
    return (a[0] + b[0] * k, a[1] + b[1] * k, a[2] + b[2] * k)


def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _nrm(a):
    n = math.sqrt(_dot(a, a)) or 1.0
    return (a[0] / n, a[1] / n, a[2] / n)


def _bez(p0, p1, p2, p3, u):
    v = 1 - u
    return tuple(v * v * v * a + 3 * v * v * u * b + 3 * v * u * u * c_ + u * u * u * d_ for a, b, c_, d_ in zip(p0, p1, p2, p3))


def facing(tm):
    a = math.radians(tm.get("yaw", 0.0))
    return (math.sin(a), 0.0, math.cos(a))


def _dance_spine(tm, t, n):
    """Standing on its base: integrate a direction that wiggles more and more towards the top."""
    f = facing(tm)
    side = (f[2], 0.0, -f[0])
    L = tm.get("L", 5.6)
    dn = tm.get("dance", 0.0)
    lean = math.radians(tm.get("lean", 0.0))
    sd = math.radians(tm.get("side", 0.0))
    sp = tm.get("speed", 1.0)
    ph = tm.get("ph", 0.0)
    p = (tm.get("x", 0.0), tm.get("y", 0.85), tm.get("z", 0.0))
    pts = [p]
    ds = L / n
    for i in range(1, n + 1):
        s = i / n
        w = s ** 1.4
        af = lean * s + dn * w * (.55 * math.sin(t * 2.3 * sp - s * 4.0 + ph) + .35 * math.sin(t * 5.1 * sp - s * 7.0 + 1.3 + ph))
        asd = sd * s + dn * w * (.45 * math.sin(t * 1.7 * sp - s * 3.2 + 2.1 + ph) + .25 * math.sin(t * 4.3 * sp - s * 6.0 + .4 + ph))
        sway = tm.get("sway", 0.0) * s * .06 * math.sin(t * .9 + ph)
        dvec = _nrm((side[0] * math.sin(asd + sway) + f[0] * math.sin(af), math.cos(af) * math.cos(asd + sway),
                     side[2] * math.sin(asd + sway) + f[2] * math.sin(af)))
        p = _add(p, dvec, ds)
        pts.append(p)
    return pts


def _bend_spine(tm, t, n):
    b = (tm.get("x", 0.0) + tm.get("bx", 0.0), tm.get("y", 0.85) + tm.get("by", 0.0), tm.get("z", 0.0) + tm.get("bz", 0.0))
    H = tuple(tm.get("head", (b[0], b[1] + 5.0, b[2])))
    hd = _nrm(tuple(tm.get("hdir", (0.0, -1.0, 0.0))))
    bd = _nrm(tuple(tm.get("bdir", (0.0, 1.0, 0.0))))
    h1, h2 = tm.get("h1", 2.5), tm.get("h2", 1.6)
    p1 = _add(b, bd, h1)
    p2 = _add(H, hd, -h2)
    pts = [_bez(b, p1, p2, H, i / n) for i in range(n + 1)]
    dn = tm.get("dance", 0.0)
    if dn > 0:  # a ripple travelling along it (still alive while bent)
        f = facing(tm)
        side = (f[2], 0.0, -f[0])
        pts = [_add(q, side, dn * .18 * math.sin(t * 3.0 - i / n * 9) * math.sin(math.pi * i / n)) for i, q in enumerate(pts)]
    return pts


def _heap_spine(tm, t, n):
    """Lying in a pile at its base: a short stub, then folds lying on the ground in a loose zig-zag."""
    f = facing(tm)
    side = (f[2], 0.0, -f[0])
    x, y, z = tm.get("x", 0.0), tm.get("y", 0.85), tm.get("z", 0.0)
    fd = math.radians(tm.get("fall_dir", 30.0))
    dirv = (f[0] * math.cos(fd) + side[0] * math.sin(fd), 0, f[2] * math.cos(fd) + side[2] * math.sin(fd))
    pts = []
    for i in range(n + 1):
        s = i / n
        if s < .12:
            pts.append((x, y + s / .12 * .25, z))
            continue
        u = (s - .12) / .88
        reach = 1.9 * u
        wig = .5 * math.sin(u * 9.0) * (1 - .3 * u)
        hy = max(.12, (y + .25) * (1 - u) ** 2 + .1)
        pts.append((x + dirv[0] * reach + dirv[2] * wig, hy, z + dirv[2] * reach - dirv[0] * wig))
    return pts


def spine(tm, t, n=34):
    mode = tm.get("mode", "dance")
    if mode == "bend":
        pts = _bend_spine(tm, t, n)
    else:
        pts = _dance_spine(tm, t, n)
    fk = tm.get("fall", 0.0) if mode != "heap" else 1.0
    if fk > 0:
        hp = _heap_spine(tm, t, n)
        out = []
        for i, (a, b) in enumerate(zip(pts, hp)):
            s = i / n
            q = ease(min(1.0, max(0.0, fk * 1.35 - (1 - s) * .35)))  # the top goes first
            out.append(tuple(lerp(u, v, q) for u, v in zip(a, b)))
        pts = out
    return pts


def _radius(tm, s, t):
    air = tm.get("air", 1.0)
    r = tm.get("r", .27)
    fk = tm.get("fall", 0.0) if tm.get("mode") != "heap" else 1.0
    air = air * (1 - fk)
    base = lerp(.6, 1.0, air)
    br = tm.get("breath", 0.0) * .1 * math.sin(t * 2.0 + tm.get("bph", 0.0))
    fl = tm.get("flutter", 0.0) * .06 * math.sin(t * 19 + s * 23)
    crease = (1 - air) * .22 * (0.5 + 0.5 * math.sin(s * 37 + 1.1)) ** 3   # pinched where it is folded
    taper = 1.0 if s < .9 else 1.0 - (s - .9) * 1.2
    return r * (base + br + fl - crease) * taper


def tube_parts(tm, t):
    """Everything about this tube man in 3D: spine points, radii, shoulder / arm curves, the face frame."""
    n = 80 if tm.get("mode") == "bend" else 34
    pts = spine(tm, t, n)
    rad = [_radius(tm, i / n, t) for i in range(n + 1)]
    # face frame near the top: at a fixed length from the end (so a stretched tube keeps a normal head)
    seg = [math.dist(pts[i], pts[i + 1]) for i in range(n)]
    tot = sum(seg)

    def from_top(m):
        acc = 0.0
        for i in range(n - 1, 0, -1):
            acc += seg[i]
            if acc >= m:
                return i
        return 1
    rk = tm.get("r", .27) / .27
    fi = max(2, min(n - 1, from_top(tm.get("face_at", .62 * rk))))
    T = _nrm(_sub(pts[min(n, fi + 1)], pts[fi - 1]))
    f = tuple(tm["face_n"]) if tm.get("face_n") else facing(tm)
    Fw = _nrm(_sub(f, tuple(T[i] * _dot(f, T) for i in range(3))))
    if abs(_dot(f, T)) > .98:
        Fw = _nrm(_cross(T, (1, 0, 0)))
    R = _cross(T, Fw)
    # arms about 1.3 m below the top
    ai = max(2, min(n - 2, from_top(tm.get("arm_at", 1.32 * max(1.0, rk ** .8)))))
    sh = pts[ai]
    Ta = _nrm(_sub(pts[ai + 1], pts[ai - 1]))
    Ra = _nrm(_cross(Ta, Fw)) if abs(_dot(Fw, Ta)) < .98 else R
    La = tm.get("La", 2.1)
    arms = []
    mode = tm.get("arms", "droop")
    ak = tm.get("arm_k", 1.0 if mode != "droop" else 0.0)
    for sd in (-1, 1):
        root = _add(sh, Ra, sd * rad[ai] * .9)
        out = _add(root, Ra, sd * .25)
        # drooping: hanging straight down beside the body (empty), the hand end a little forward
        droop_end = _add(_add(root, (0, -La * .92, 0)), Ra, sd * .28)
        droop_end = _add(droop_end, Fw, .12)
        if mode == "flail":
            a1 = tm.get("ph", 0.0) + sd * 1.7
            up = math.sin(t * 3.1 * tm.get("speed", 1.0) + a1) * .9 + .25
            fw_ = math.sin(t * 2.2 * tm.get("speed", 1.0) + a1 * .7) * .6
            dv = _nrm(_add(_add((0, up, 0), Ra, sd * 1.0), Fw, fw_))
            end = _add(root, dv, La)
        elif mode == "reach":
            tgt = tuple(tm.get("arm_to", (0, 0, 0)))
            tgt = _add(tgt, Ra, sd * tm.get("arm_sep", .35))
            dv = _sub(tgt, root)
            dl = math.sqrt(_dot(dv, dv)) or 1.0
            end = _add(root, dv, min(1.0, La * 1.15 / dl))
        elif mode == "spread":
            end = _add(_add(root, Ra, sd * La * .95), (0, -.25, 0))
        else:
            end = droop_end
        end = tuple(lerp(a, b, ak) for a, b in zip(droop_end, end)) if mode != "droop" else droop_end
        fk = tm.get("fall", 0.0) if tm.get("mode") != "heap" else 1.0
        if fk > 0:  # collapsing: the arms flop down and lie on the ground beside the pile
            gq = ease(min(1.0, max(0.0, fk * 1.3 - .15)))
            gend = (root[0] + Ra[0] * sd * 1.3 + Fw[0] * .5, .06, root[2] + Ra[2] * sd * 1.3 + Fw[2] * .5)
            end = tuple(lerp(a, b, gq) for a, b in zip(end, gend))
            out = tuple(lerp(a, b, gq) for a, b in zip(out, (root[0] + Ra[0] * sd * .4, max(.08, root[1] * .5), root[2] + Ra[2] * sd * .4)))
        mid = _add(tuple((a + b) / 2 for a, b in zip(out, end)), (0, -.25 * (1 - ak * (mode == "flail")), 0))
        if fk > 0:
            mid = (mid[0], max(.07, mid[1]), mid[2])
        arm = [_bez(root, out, mid, end, i / 10) for i in range(11)]
        arms.append(arm)
    return dict(pts=pts, rad=rad, T=T, Fw=Fw, R=R, head=pts[fi], fi=fi, arms=arms, n=n)


# ------------------------------------------------------------------ drawing
def _strip(P, d, c, pts3, rads, cols, ow=1.0, minr=0.6):
    """A tube through 3D points: outline pass, fill pass, highlight pass. cols = list of colours per segment."""
    sp, sr, ok = [], [], []
    for q, r in zip(pts3, rads):
        dep = P.depth(*q)
        ok.append(dep > .12)
        sp.append(P.p(*q) if dep > .12 else None)
        sr.append(max(minr, P.F * r / max(dep, .12)) if dep > .12 else 0)
    segs = [(i, i + 1) for i in range(len(pts3) - 1) if ok[i] and ok[i + 1]]
    if not segs:
        return sp, sr
    for i, j in segs:  # outline
        w = sr[i] + sr[j] + 2 * max(1.0, ow * (sr[i] + sr[j]) * .05 + .8)
        line(d, c, [sp[i], sp[j]], w=w, fill=OUT)
    for i, j in segs:  # body
        line(d, c, [sp[i], sp[j]], w=sr[i] + sr[j], fill=cols[i])
    return sp, sr


class _Dim:
    """Wraps a Lamps so that its ambient part is weaker (amb_k): out in the dark field the tube man is nearly black until a
    firework lights it."""

    def __init__(self, L, k):
        self.L, self.k = L, k

    def mul(self, x, y, z):
        m = self.L.mul(x, y, z)
        a = self.L.amb
        return tuple(max(0.0, q - (1 - self.k) * aa) for q, aa in zip(m, a))

    def tone(self, col, x, y, z, k=1.0):
        m = self.mul(x, y, z)
        return tuple(max(0, min(255, int(a * b * k))) for a, b in zip(col, m))


def _deep(v, p):
    """Resolve animated values at any depth (the face dict inside a tube man spec)."""
    from .scene import val
    if isinstance(v, dict):
        if "ab" in v or "keys" in v:
            return val(v, p)
        return {k: _deep(x, p) for k, x in v.items()}
    if isinstance(v, list):
        if len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
            return v
        return [_deep(x, p) for x in v]
    return v


def draw_tube(P, d, c, L, tm, t):
    """Draw one tube man (spec tm) with the light L (sets_xray.Lamps)."""
    from .scene import CUR
    tm = _deep(tm, CUR.get("p", 0.0))
    if tm.get("amb_k", 1.0) < 1.0:
        L = _Dim(L, tm["amb_k"])
    parts = tube_parts(tm, t)
    pts, rad, n = parts["pts"], parts["rad"], parts["n"]
    skin = (tm.get("face") or {}).get("skin", "red")
    base_col = tuple(tm.get("col", ORANGE if skin == "nico" else RED))
    cols = [L.tone(base_col, *q) for q in pts]
    hi = [L.tone(mix(base_col, (255, 236, 220), .35), *q) for q in pts]
    # arms behind / in front of the body (by depth at the shoulder)
    sh_dep = P.depth(*parts["arms"][0][0])
    arm_cols = []
    for arm in parts["arms"]:
        arm_cols.append([L.tone(shade(base_col, .92), *q) for q in arm])
    ar = [tm.get("ar", .11) * lerp(.7, 1.0, tm.get("air", 1.0)) * (1 - .15 * i / 10) for i in range(11)]
    behind = [i for i, arm in enumerate(parts["arms"]) if P.depth(*arm[5]) > sh_dep]
    front = [i for i in range(2) if i not in behind]
    for i in behind:
        _arm(P, d, c, L, parts["arms"][i], ar, arm_cols[i], t, tm)
    sp, sr = _strip(P, d, c, pts, rad, cols)
    # a soft highlight down one side + creases when it is empty
    segs = [(i, i + 1) for i in range(n) if sp[i] is not None and sp[i + 1] is not None]
    for i, j in segs:
        if i < 2:
            continue
        dx, dy = sp[j][0] - sp[i][0], sp[j][1] - sp[i][1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln, dx / ln
        if nx > 0:
            nx, ny = -nx, -ny
        o = (sr[i] + sr[j]) * .22
        line(d, c, [(sp[i][0] + nx * o, sp[i][1] + ny * o), (sp[j][0] + nx * o, sp[j][1] + ny * o)], w=(sr[i] + sr[j]) * .22, fill=hi[i])
    air = tm.get("air", 1.0) * (1 - (tm.get("fall", 0.0) if tm.get("mode") != "heap" else 1.0))
    if air < .9:
        for i in range(3, n - 4, 3):
            if sp[i] is None or sp[i + 1] is None:
                continue
            dx, dy = sp[i + 1][0] - sp[i][0], sp[i + 1][1] - sp[i][1]
            ln = math.hypot(dx, dy) or 1.0
            nx, ny = -dy / ln, dx / ln
            r = sr[i] * .85
            k = (1 - air) * (.6 + .4 * math.sin(i * 2.3))
            line(d, c, [(sp[i][0] - nx * r, sp[i][1] - ny * r), (sp[i][0] + dx * .3, sp[i][1] + dy * .3), (sp[i][0] + nx * r, sp[i][1] + ny * r)],
                 w=max(1.0, sr[i] * .09 * k + .6), fill=shade(cols[i], .62))
    # the open bottom end (only seen when it is off its fan and lifted)
    if tm.get("open_end"):
        _open_end(P, d, c, L, pts, rad, base_col)
    # top: rounded end + fringe or the cap
    top, tr = pts[-1], rad[-1]
    if sp[-1] is not None:
        circ(d, c, sp[-1][0], sp[-1][1], sr[-1] + 1.2, fill=cols[-1], w=max(1.0, sr[-1] * .1))
        if skin == "nico":
            _cap(P, d, c, L, parts, tm)
        elif tm.get("fringe", True):
            _fringe(P, d, c, L, parts, tm, t)
    _face(P, d, c, L, parts, tm, t)
    for i in front:
        _arm(P, d, c, L, parts["arms"][i], ar, arm_cols[i], t, tm)
    return parts


def _arm(P, d, c, L, arm, ar, cols, t, tm):
    _strip(P, d, c, arm, ar, cols)
    # the open end of the arm sleeve: a little dark ring when it flaps towards us
    e = arm[-1]
    if P.depth(*e) > .15:
        sx, sy = P.p(*e)
        rr = P.F * ar[-1] / P.depth(*e)
        circ(d, c, sx, sy, rr * .55, fill=shade(cols[-1], .45), w=0)


def _open_end(P, d, c, L, pts, rad, col):
    b, b1 = pts[0], pts[1]
    T = _nrm(_sub(b1, b))
    U = _nrm(_cross(T, (0, 1, 0))) if abs(T[1]) < .95 else (1, 0, 0)
    V = _cross(T, U)
    r = rad[0] * 1.05
    ring = [_add(_add(b, U, r * math.cos(a)), V, r * math.sin(a)) for a in [i * math.pi / 10 for i in range(20)]]
    if all(P.depth(*q) > .1 for q in ring):
        sp = [P.p(*q) for q in ring]
        # we see into it only from the side the opening faces
        cam = _sub(P.pos, b)
        if _dot(cam, T) < 0:
            poly(d, c, sp, fill=(16, 8, 10), outline=OUT, w=max(1.0, P.F * .01 / max(.2, P.depth(*b))))
        else:
            poly(d, c, sp, fill=L.tone(shade(col, .8), *b), outline=OUT, w=max(1.0, P.F * .01 / max(.2, P.depth(*b))))


def _fringe(P, d, c, L, parts, tm, t):
    pts = parts["pts"]
    top = pts[-1]
    T = _nrm(_sub(pts[-1], pts[-3]))
    R, Fw = parts["R"], parts["Fw"]
    r = parts["rad"][-1]
    for i in range(9):
        a = (i - 4) / 4.0
        flap = math.sin(t * 9 + i * 1.7) * .12 * (tm.get("dance", 0.0) + tm.get("flutter", 0.0) * .6)
        root = _add(_add(top, R, a * r * .8), T, -r * .1)
        dv = _nrm(_add(_add(T, R, a * .9 + flap), Fw, -.25))
        if tm.get("air", 1.0) < .5 and tm.get("mode") != "bend":  # empty: the strips hang down
            dv = _nrm(_add(dv, (0, -1.2, 0)))
        tip = _add(root, dv, .32)
        if P.depth(*root) > .12 and P.depth(*tip) > .12:
            a2, b2 = P.p(*root), P.p(*tip)
            w = max(1.0, P.F * .028 / max(.15, P.depth(*root)))
            line(d, c, [a2, b2], w=w + 2, fill=OUT)
            line(d, c, [a2, b2], w=w, fill=L.tone(YEL, *root))


def _cap(P, d, c, L, parts, tm):
    """Ending B: the orange one wears Nico's black cap, brim to the side, yellow patch."""
    pts, rad = parts["pts"], parts["rad"]
    top = pts[-1]
    T = _nrm(_sub(pts[-1], pts[-4]))
    R, Fw = parts["R"], parts["Fw"]
    r = rad[-1] * 1.08
    ring = []
    for i in range(13):
        a = math.pi * i / 12
        ring.append(_add(_add(_add(top, T, -r * .55), R, math.cos(a) * r), T, math.sin(a) * r * .95))
    pp = [P.p(*q) for q in ring if P.depth(*q) > .12]
    if len(pp) < 6:
        return
    w = max(1.0, P.F * .012 / max(.2, P.depth(*top)))
    # the dome (seen as a half disc) - shaded to the front
    fwd = [_add(q, Fw, r * .25) for q in ring]
    poly(d, c, [P.p(*q) for q in fwd], fill=L.tone((32, 32, 38), *top), w=w)
    # brim sticking out to the side
    b0 = _add(_add(top, T, -r * .5), R, r * .7)
    br = [b0, _add(b0, R, r * 1.1), _add(_add(b0, R, r * 1.0), T, -r * .2), _add(b0, T, -r * .18)]
    br = [_add(q, Fw, r * .3) for q in br]
    if all(P.depth(*q) > .12 for q in br):
        poly(d, c, [P.p(*q) for q in br], fill=L.tone((70, 70, 80), *top), w=w)
    # yellow patch
    pc = _add(_add(_add(top, T, -r * .1), R, -r * .45), Fw, r * .45)
    pt = [_add(_add(pc, R, a * r * .16), T, b * r * .14) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    if all(P.depth(*q) > .12 for q in pt) and _dot(_sub(P.pos, top), Fw) > 0:
        poly(d, c, [P.p(*q) for q in pt], fill=L.tone((255, 205, 40), *top), w=w * .7)


def _face(P, d, c, L, parts, tm, t):
    fs = tm.get("face") or {}
    pts, rad = parts["pts"], parts["rad"]
    fi = parts["fi"]
    T, Fw, R = parts["T"], parts["Fw"], parts["R"]
    C = pts[fi]
    r = rad[fi]
    tocam = _nrm(_sub(P.pos, C))
    vis = _dot(tocam, Fw)
    if vis < .05:
        return
    S = r / .27 * 1.45   # the face scales with the tube's width (it covers most of it, like a real air dancer)
    surf = _add(C, Fw, r * .98)
    skin = fs.get("skin", "red")
    w = max(1.0, P.F * .016 * S / max(.2, P.depth(*surf)))

    def F(u, v, out=0.0):  # a point on the face: u to the face's right, v up the tube, out = off the surface
        bend = (u * S) ** 2 / max(r, 1e-3) * .45 / S  # the face wraps round the tube
        return _add(_add(_add(surf, R, u * S), T, v * S), Fw, out - bend * S)

    def ellpts(u0, v0, a, b, n=14):
        return [F(u0 + a * math.cos(2 * math.pi * i / n), v0 + b * math.sin(2 * math.pi * i / n)) for i in range(n)]

    def ok(q):
        return all(P.depth(*x) > .1 for x in q)
    real = fs.get("real", 0.0)
    blink = fs.get("blink", 0.0)
    look = fs.get("look")
    opn = fs.get("open", 0.0)
    ex, ey = .095, .07
    er = (.075, .095) if skin != "nico" else (.06, .075)
    # eyes
    for sd in (-1, 1):
        q = ellpts(sd * ex, ey, er[0], er[1])
        if not ok(q):
            continue
        poly(d, c, [P.p(*x) for x in q], fill=L.tone((248, 246, 236), *C), w=w)
        # pupil: painted (fixed, a little cross-eyed) or real (turns to `look`)
        pu, pv = -sd * .012, -.01
        if real > 0 and look:
            v = _sub(tuple(look), C)
            lu, lv = _dot(v, R), _dot(v, T)
            ln = math.sqrt(_dot(v, v)) + 1e-6  # straight at it = pupils in the middle
            pu = lerp(pu, max(-.04, min(.04, lu / ln * .08)), real)
            pv = lerp(pv, max(-.05, min(.05, lv / ln * .09)), real)
        prr = .036 if skin != "nico" else .028
        pp = ellpts(sd * ex + pu, ey + pv, prr, prr * 1.1, 10)
        if ok(pp):
            poly(d, c, [P.p(*x) for x in pp], fill=OUT, w=0)
            if real > .3:  # wet, real: a sharp glint
                g = P.p(*F(sd * ex + pu + .012, ey + pv + .016, .002))
                circ(d, c, g[0], g[1], max(1.0, P.F * .009 * S / max(.2, P.depth(*C))), fill=(255, 255, 255), w=0)
            else:
                g = P.p(*F(sd * ex + pu + .012, ey + pv + .02, .002))
                circ(d, c, g[0], g[1], max(1.0, P.F * .006 * S / max(.2, P.depth(*C))), fill=(230, 230, 230), w=0)
        if blink > 0:  # a lid of nylon comes down over the eye
            lid = [F(sd * ex + er[0] * 1.15 * math.cos(math.pi * i / 10), ey + er[1] * 1.15 * math.sin(math.pi * i / 10)) for i in range(11)]
            yb = ey + er[1] * 1.15 - 2 * er[1] * 1.15 * blink
            lid += [F(sd * ex - er[0] * 1.15, yb), F(sd * ex + er[0] * 1.15, yb)]
            lid = lid[:11] + [F(sd * ex - er[0] * 1.15, yb), F(sd * ex + er[0] * 1.15, yb)][::-1]
            if ok(lid):
                poly(d, c, [P.p(*x) for x in lid], fill=L.tone(tuple(tm.get("col", RED if skin != "nico" else ORANGE)), *C), w=w * .8)
        # painted brows (Nico's real eyes under them: raised in the middle, begging)
        if skin == "nico" and real > .5:
            br = [F(sd * (ex + .05), ey + .085), F(sd * (ex - .05), ey + .115)]
            if ok(br):
                line(d, c, [P.p(*x) for x in br], w=w * 1.5, fill=OUT)
        if skin != "nico":
            br = [F(sd * ex + .07 * math.cos(math.pi * i / 6) * sd * -1, ey + .135 + .025 * math.sin(math.pi * i / 6)) for i in range(7)]
            if ok(br):
                line(d, c, [P.p(*x) for x in br], w=w * 1.6, fill=OUT)
    # mouth: a wide painted smile (or Nico's small one), opening into a hole
    if skin == "nico":
        mw, md = .07, .03
    else:
        mw, md = .15, .085
    mw *= 1 + .3 * opn
    md = md + opn * .17
    top_v = -.055 + opn * .02
    up = [F(-mw + 2 * mw * i / 12, top_v + .012 * math.sin(math.pi * i / 12)) for i in range(13)]
    lo = [F(mw - 2 * mw * i / 12, top_v - md * math.sin(math.pi * i / 12) ** (0.8 if opn < .5 else .5)) for i in range(13)]
    q = up + lo
    if skin == "nico" and opn > 0:  # Nico's own mouth: a dark round O, screaming without a sound
        q = ellpts(0.0, -.07 - .03 * opn, .03 + .035 * opn, .02 + .06 * opn, 16)
    if ok(q):
        inside = mix((110, 16, 26), (14, 6, 8), min(1.0, opn * 1.5))
        poly(d, c, [P.p(*x) for x in q], fill=L.tone(inside, *C) if opn < .5 else inside, w=w)
        if skin != "nico" and opn < .9:  # the painted top teeth
            tw = [F(-mw * .82 + 2 * mw * .82 * i / 10, top_v - .004 + .01 * math.sin(math.pi * i / 10)) for i in range(11)]
            tb = [F(mw * .82 - 2 * mw * .82 * i / 10, top_v - .03 * (1 - opn) - .004 * math.sin(math.pi * i / 10)) for i in range(11)]
            if ok(tw + tb):
                poly(d, c, [P.p(*x) for x in tw + tb], fill=L.tone((246, 244, 236), *C), w=w * .6)


# ------------------------------------------------------------------ Nico pieces
HOOD = (226, 98, 42)
HOOD_D = (176, 70, 30)
HAIR = (70, 46, 32)
JEANS = (70, 92, 140)


def nico_squat(d, c, x, y, t=0.0, s=1.0, look=0.0, eyes="afraid", mouth="flat", shiver=True, hands=None, face=0, **_):
    """Nico squatting on his heels at the generator, facing us, both hands forward on it. (x, y) = the ground under him.
    hands = [[dx, dy], [dx, dy]] offsets (px at s = 1) of the two hands from the hips."""
    from .chars_farm import _folded_legs
    hl, hr = (hands or [[-46, -40], [46, -40]])
    jit = math.sin(t * 55) * 2.0 * s if shiver else 0.0
    hip = (x + jit, y - 40 * s)
    r = ch.person(d, c, x, y + 55 * s, t, style=ch.NICO, s=s, face=face, pose="idle", eyes=eyes, mouth=mouth, look=look, shiver=shiver,
                  sit_knee=0, sit_foot=0, legs=False, hands=[(hip[0] + hl[0] * s, hip[1] + hl[1] * s), (hip[0] + hr[0] * s, hip[1] + hr[1] * s)])
    _folded_legs(d, c, x, y, s, JEANS, (240, 240, 240), (190, 55, 45))
    # the arms again over the knees, so the hands are in front of them
    ch.person(d, c, x, y + 55 * s, t, style=ch.NICO, s=s, face=face, pose="idle", look=look, shiver=shiver, part="arms",
              sit_knee=0, sit_foot=0, legs=False, hands=[(hip[0] + hl[0] * s, hip[1] + hl[1] * s), (hip[0] + hr[0] * s, hip[1] + hr[1] * s)])
    return r


def nico_top_pour(d, c, x, y, t=0.0, s=1.0, ang=0.0, can_u=0.0, can_v=60.0, tilt=1.0, shake=1.0, **_):
    """Nico from straight above, squatting, both arms forward holding the red gas can over the generator's tank.
    can_u, can_v = offset of the can's middle in his own frame (v forward). tilt 0..1 = how far it is tipped."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    jx = math.sin(t * 47) * 2.4 * s * shake
    jy = math.cos(t * 39) * 1.6 * s * shake

    def P(u, v):
        return (x + u * ca + v * sa, y - v * ca + u * sa)
    # knees poking out in front of the shoulders (squatting)
    for side in (-1, 1):
        circ(d, c, *P(side * 26 * s, 26 * s), 16 * s, fill=JEANS, w=2.5 * s)
        a, b = P(side * 22 * s, 36 * s), P(side * 22 * s, 52 * s)
        line(d, c, [a, b], w=17 * s, fill=OUT)
        line(d, c, [a, b], w=12 * s, fill=(240, 240, 240))
    # the gas can (red jerry can from above, tipped forward: spout pointing down into the tank)
    cu, cv = can_u, can_v
    cx_, cy_ = cu * s + jx, cv * s + jy
    L_ = 46 * s
    corners = [(cx_ - 22 * s, cy_ - L_ / 2), (cx_ + 22 * s, cy_ - L_ / 2), (cx_ + 22 * s, cy_ + L_ / 2 - 8 * s * tilt), (cx_ - 22 * s, cy_ + L_ / 2 - 8 * s * tilt)]
    poly(d, c, [P(*q) for q in corners], (196, 40, 36), w=2.5 * s)
    line(d, c, [P(cx_ - 14 * s, cy_ - 10 * s), P(cx_ + 14 * s, cy_ - 10 * s)], w=7 * s, fill=OUT)  # handle
    line(d, c, [P(cx_ - 14 * s, cy_ - 10 * s), P(cx_ + 14 * s, cy_ - 10 * s)], w=4 * s, fill=(150, 26, 24))
    sp0, sp1 = P(cx_ + 10 * s, cy_ + L_ / 2 - 8 * s * tilt), P(cx_ + 12 * s, cy_ + L_ / 2 + 14 * s)
    line(d, c, [sp0, sp1], w=8 * s, fill=OUT)
    line(d, c, [sp0, sp1], w=5 * s, fill=(60, 60, 64))
    # arms from the shoulders to the can: one hand on the handle, one under the back
    for side, hp in ((-1, (cx_ - 12 * s, cy_ - 12 * s)), (1, (cx_ + 14 * s, cy_ - 8 * s))):
        a0, a1 = P(side * 44 * s, 0), P(*hp)
        line(d, c, [a0, a1], w=19 * s, fill=OUT)
        line(d, c, [a0, a1], w=14 * s, fill=HOOD)
    for hp in ((cx_ - 12 * s, cy_ - 12 * s), (cx_ + 14 * s, cy_ - 8 * s)):
        circ(d, c, *P(*hp), 8 * s, fill=SKIN, w=2 * s)
    # shoulders, hood, head with the cap
    poly(d, c, [P(-48 * s, -4 * s), P(-42 * s, 16 * s), P(42 * s, 16 * s), P(48 * s, -4 * s), P(36 * s, -20 * s), P(-36 * s, -20 * s)], HOOD, w=3 * s)
    hx, hy = P(0, -16 * s)
    ell(d, c, hx, hy, 24 * s, 12 * s, fill=HOOD_D, w=2.5 * s)
    cx2, cy2 = P(0, 4 * s)
    circ(d, c, cx2, cy2, 30 * s, fill=HAIR, w=3 * s)
    circ(d, c, cx2, cy2, 24 * s, fill=(30, 30, 36), w=2.5 * s)
    bx, by = P(26 * s, 16 * s)
    ell(d, c, bx, by, 14 * s, 9 * s, fill=(70, 70, 80), w=2.5 * s)
    px_, py_ = P(-8 * s, 12 * s)
    poly(d, c, [P(-14 * s, 7 * s), P(-2 * s, 7 * s), P(-2 * s, 17 * s), P(-14 * s, 17 * s)], (255, 205, 40), w=1.5 * s)
    circ(d, c, cx2, cy2, 4 * s, fill=(70, 70, 80), w=1.5 * s)


def pov_cord(d, c, hx, hy, s=1.0, t=0.0, shake=1.0, sleeve_from=(760, 1500)):
    """First person: Nico's right hand gripping the T-handle of the pull cord at (hx, hy) (screen), his orange sleeve
    coming in from the bottom right corner. The handle bar runs left-right under the fingers, the thumb wraps over."""
    jx = math.sin(t * 43) * 2.5 * shake
    jy = math.cos(t * 37) * 2.0 * shake
    hx, hy = hx + jx, hy + jy
    sx, sy = sleeve_from
    wr = (hx + 70 * s, hy + 92 * s)
    line(d, c, [(sx, sy), wr], w=150 * s, fill=OUT)
    line(d, c, [(sx, sy), wr], w=140 * s, fill=HOOD)
    line(d, c, [(sx - 40, sy - 10), (wr[0] - 20 * s, wr[1] + 10 * s)], w=6 * s, fill=HOOD_D)
    # cuff
    cf0, cf1 = (wr[0] - 52 * s, wr[1] + 30 * s), (wr[0] + 52 * s, wr[1] - 30 * s)
    line(d, c, [cf0, cf1], w=40 * s, fill=OUT)
    line(d, c, [cf0, cf1], w=32 * s, fill=HOOD_D)
    # the T-handle (black bar) under the fist
    line(d, c, [(hx - 86 * s, hy + 6 * s), (hx + 86 * s, hy - 6 * s)], w=30 * s, fill=OUT)
    line(d, c, [(hx - 82 * s, hy + 6 * s), (hx + 82 * s, hy - 6 * s)], w=22 * s, fill=(46, 46, 52))
    # the fist: back of the hand (one shape), four curled fingers over the bar, the thumb across their tips
    poly(d, c, [(hx - 56 * s, hy - 40 * s), (hx + 44 * s, hy - 52 * s), (hx + 76 * s, hy - 8 * s), (hx + 92 * s, hy + 54 * s),
                (hx + 40 * s, hy + 92 * s), (hx - 20 * s, hy + 70 * s), (hx - 60 * s, hy + 26 * s)], SKIN, w=5 * s)
    for i in range(4):
        fx_ = hx - 46 * s + i * 27 * s
        a, b = (fx_ + 3 * s, hy - 32 * s - i * 3 * s), (fx_ - 2 * s, hy + 24 * s - i * 3 * s)
        line(d, c, [a, b], w=34 * s, fill=OUT)
        line(d, c, [a, b], w=25 * s, fill=SKIN)
    t0, t1 = (hx + 66 * s, hy + 26 * s), (hx - 26 * s, hy + 40 * s)
    line(d, c, [t0, t1], w=32 * s, fill=OUT)
    line(d, c, [t0, t1], w=23 * s, fill=SKIN)
    for i in range(3):  # knuckle creases
        kx = hx - 33 * s + i * 27 * s
        line(d, c, [(kx, hy - 26 * s - i * 3 * s), (kx + 2 * s, hy - 16 * s - i * 3 * s)], w=2.5 * s, fill=(200, 196, 190))


def nico_wave2(d, c, x, y, t=0.0, s=1.0, k=1.0, eyes="afraid", mouth="o", face=0, look=0.0, walk=0.0, **kw):
    """Nico waving both arms over his head at the truck (k 0..1 raises them)."""
    a = math.sin(t * 8.0)
    shl, shr = (-44, 0), (44, 0)
    # hand positions relative to the shoulders (px at s = 1)
    lx, ly = lerp(-26, -70 + a * 18, k), lerp(80, -96 - abs(a) * 10, k)
    rx, ry = lerp(26, 70 - a * 18, k), lerp(80, -96 - abs(a) * 10, k)
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s
    hands = [(x + (shl[0] + lx) * s, sh_y + 14 * s + ly * s), (x + (shr[0] + rx) * s, sh_y + 14 * s + ry * s)]
    return ch.person(d, c, x, y, t, style=ch.NICO, s=s, face=face, pose="idle", eyes=eyes, mouth=mouth, look=look, walk=walk,
                     hands=hands, **kw)


def dale(d, c, x, y, t=0.0, s=1.0, **kw):
    """Mr. Dale: the old owner (grey hair, glasses, moustache, brown work jacket) with a feed-store cap."""
    from .draw import rect
    kw.setdefault("face", 0)
    r = ch.person(d, c, x, y, t, style=ch.LANDLORD, s=s * 1.04, **kw)
    hx, hy = r["head"]
    ss = s * 1.04
    f = kw.get("face", 0) or 1
    poly(d, c, [(hx - 58 * ss, hy - 30 * ss), (hx - 50 * ss, hy - 62 * ss), (hx + 50 * ss, hy - 62 * ss), (hx + 58 * ss, hy - 30 * ss)], (40, 70, 60), w=3 * ss)
    poly(d, c, [(hx - 30 * ss, hy - 60 * ss), (hx + 30 * ss, hy - 60 * ss), (hx + 26 * ss, hy - 40 * ss), (hx - 26 * ss, hy - 40 * ss)], (236, 230, 210), w=2 * ss)
    if kw.get("face", 0) == 0:
        poly(d, c, [(hx - 58 * ss, hy - 32 * ss), (hx + 58 * ss, hy - 32 * ss), (hx + 50 * ss, hy - 18 * ss), (hx - 50 * ss, hy - 18 * ss)], (30, 54, 46), w=3 * ss)
    else:
        poly(d, c, [(hx + f * 40 * ss, hy - 32 * ss), (hx + f * 96 * ss, hy - 26 * ss), (hx + f * 92 * ss, hy - 16 * ss), (hx + f * 44 * ss, hy - 18 * ss)], (30, 54, 46), w=3 * ss)
    return r


def nico_gascan(d, c, x, y, t=0.0, s=1.0, **kw):
    """Nico walking / standing with the red gas can hanging from his hand (face 1 / -1 = sideways, 0 = towards us)."""
    r = ch.person(d, c, x, y, t, style=ch.NICO, s=s, pose=kw.pop("pose", "idle"), **kw)
    hands = r["hands"]
    f = kw.get("face", 1)
    hx, hy = hands[1] if f != -1 else hands[0]
    jit = 0
    # the can hangs from the fist by its handle
    w, h = 46 * s, 54 * s
    top = hy + 10 * s
    poly(d, c, [(hx - w / 2, top), (hx + w / 2, top), (hx + w / 2, top + h), (hx - w / 2, top + h)], (196, 40, 36), w=3 * s)
    line(d, c, [(hx - w / 2 + 6 * s, top + 12 * s), (hx + w / 2 - 6 * s, top + h - 10 * s)], w=3 * s, fill=(150, 26, 24))
    line(d, c, [(hx + w / 2 - 6 * s, top + 12 * s), (hx - w / 2 + 6 * s, top + h - 10 * s)], w=3 * s, fill=(150, 26, 24))
    sp = (hx + (w / 2 - 6 * s) * (1 if f >= 0 else -1), top)
    line(d, c, [sp, (sp[0] + 12 * s * (1 if f >= 0 else -1), sp[1] - 16 * s)], w=8 * s, fill=OUT)
    line(d, c, [sp, (sp[0] + 12 * s * (1 if f >= 0 else -1), sp[1] - 16 * s)], w=5 * s, fill=(60, 60, 64))
    circ(d, c, hx, hy + 4 * s, 11 * s, fill=SKIN, w=3 * s)  # the fist over the handle
    return r


ACTORS = {"nico_squat": nico_squat, "nico_top_pour": nico_top_pour, "nico_wave2": nico_wave2, "dale": dale, "nico_gascan": nico_gascan}
