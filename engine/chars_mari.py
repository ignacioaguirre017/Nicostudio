"""The Mari Lwyd (ep022 'Sing It Back'): the old Welsh Christmas horse - a horse skull dressed in ribbons, carried under a
white sheet from door to door. Here the sheet comes back by itself every Christmas Eve, without its head.

skull(...)      the horse skull drawn as a little 3D object (cross-sections along the snout), so it can turn smoothly:
                yaw 0 = snout towards the camera, 90 = snout to the right, -90 = to the left; pitch = snout down (deg).
                jaw 0..1 opens the lower jaw (on its hinge), eyes 0 = old green bottle-glass eyes, 1 = wet real eyes.
Actors:
  mari          the sheet on its own feet: (x, y) = floor point. head 0 = the empty neck hole / 1 = the skull on top,
                bend 0..1 (+ bend_dir: -1 left, 0 towards us, 1 right) the top folds over, walk (something steps under the
                hem), hands 0..1 + hl / hr (long grey hands come out of slits in the sheet to these points, px at s=1
                from (x, y)), grip, drop 0..1 (four long grey legs come out under the hem and it goes down on all fours),
                gallop (legs run), feet 'nico' (his sneakers hang under the hem, not touching the ground), sway.
  skull         the skull alone (on the wall hook, in hands).
  nico_skull    Nico standing, both hands round the skull in front of his chest (hands drawn over it). hold_y lifts it.
  mari_neck     first person looking up from behind the bar: the sheet bends over the counter edge, its empty neck hole
                coming down towards us (screen space). k 0..1 = how far it has come down.
  mari_top      the sheet seen from straight above (overhead camera): a white shape with the dark hole in the middle.
  pov_sheet     first person inside the sheet: white cloth all round, warm light through it, his hands lifting the skull.
  mari_lunge    the final lunge: the skull rushes at the lens, jaw wide, grey fingers grip the edges of the picture.
"""
import math
from .draw import OUT, W, H, poly, circ, ell, line, limb, rect, shade, mix, glow
from . import characters as ch

BONE = (214, 200, 168)
BONE_D = (186, 172, 142)
CLOTH = (232, 228, 216)
CLOTH_D = (192, 186, 172)
CLOTH_DD = (150, 144, 132)
GREY = (166, 166, 158)
GREY_D = (120, 120, 114)
GLASS = (70, 170, 104)
RIBBONS = [(206, 40, 48), (40, 150, 80), (240, 196, 60), (60, 96, 196), (236, 236, 236), (200, 80, 160)]
GOLD = (232, 190, 70)
FELT = (34, 30, 34)

# cross-sections of the skull: (L along the snout, half width, half height, centre height)
UP = [(0, 18, 24, 6), (10, 22, 28, 5), (22, 24, 28, 3), (34, 22, 24, 0), (48, 18, 20, -3), (62, 16, 18, -6),
      (76, 15, 16, -8), (90, 14, 14, -10), (102, 13, 12, -11), (110, 11, 10, -11)]
LOW = [(18, 11, 22, -38), (34, 11, 15, -48), (54, 10, 9, -47), (72, 9.5, 8, -46), (90, 9.5, 7, -45), (106, 9, 7, -44)]
HINGE = (18, -22)


def _fine(st, step=5.0):
    """Interpolate the sections so the outline is smooth (no scallops between them)."""
    out = []
    for a, b in zip(st, st[1:]):
        n = max(1, int((b[0] - a[0]) / step))
        for i in range(n):
            q = i / n
            out.append(tuple(a[j] + (b[j] - a[j]) * q for j in range(4)))
    out.append(st[-1])
    return out


UPF, LOWF = _fine(UP, 2.5), _fine(LOW, 3.0)
# teeth: (L, side) - cheek teeth in two rows along both sides, the front teeth in a little arc at the tip
TEETH = [(L, sd) for L in (60, 70, 80, 90) for sd in (-9, 9)] + [(100, -8), (104, -4), (106, 0), (104, 4), (100, 8)]


def _frame(yaw, pitch):
    y, p = math.radians(yaw), math.radians(pitch)
    f = (math.sin(y) * math.cos(p), -math.sin(p), math.cos(y) * math.cos(p))
    u = (math.sin(y) * math.sin(p), math.cos(p), math.cos(y) * math.sin(p))
    r = (math.cos(y), 0.0, -math.sin(y))
    return r, u, f


def skull(d, c, x, y, s=1.0, t=0.0, yaw=-90.0, pitch=12.0, jaw=0.0, eyes=0.0, blink=0.0, look=0.0, ribbons=1.0, ears=True,
          col=BONE, ribbon_len=1.0, sway=1.0, bells=True, front_ribbons=False, **_):
    """(x, y) = the back of the cranium (where a pole / neck goes in under it)."""
    r, u, f = _frame(yaw, pitch)

    def P(side, U, L):
        X = r[0] * side + u[0] * U + f[0] * L
        Y = r[1] * side + u[1] * U + f[1] * L
        Z = r[2] * side + u[2] * U + f[2] * L
        return (x + X * s, y - Y * s, Z)

    def rad(w, h, l=7.0):  # the section is a little ellipsoid: its outline on the screen (2x2 matrix)
        ax = [(r[0] * w, r[1] * w), (u[0] * h, u[1] * h), (f[0] * l, f[1] * l)]
        return (sum(a[0] * a[0] for a in ax) * s * s, sum(a[0] * a[1] for a in ax) * s * s, sum(a[1] * a[1] for a in ax) * s * s)

    ja = math.radians(28 * max(0.0, min(1.2, jaw)))

    def jawpt(L, U):
        dl, du = L - HINGE[0], U - HINGE[1]
        return (HINGE[0] + dl * math.cos(ja) + du * math.sin(ja), HINGE[1] - dl * math.sin(ja) + du * math.cos(ja))
    # ribbons hang from behind the ears (drawn behind the skull)
    rib_root = P(0, 22, 6)
    if ribbons > 0 and not front_ribbons:
        _ribbons(d, c, rib_root[0], rib_root[1], s, t, n=6, ln=ribbon_len, sway=sway, bells=bells)
    w_out = 3.2 * s
    # felt ears (behind the cranium)
    if ears:
        for side in (-1, 1):
            b0, b1, b2, tip = P(side * 8, 20, 2), P(side * 20, 22, 4), P(side * 15, 24, 16), P(side * 17, 56, -6)
            poly(d, c, [b0[:2], tip[:2], b2[:2], b1[:2]], FELT, w=2.5 * s)
            mid = P(side * 15, 27, 5)
            line(d, c, [mid[:2], P(side * 16, 50, -3)[:2]], w=3 * s, fill=(160, 40, 50))
    # lower jaw
    lows = []
    for L, w, h, U in LOWF:
        jl, ju = jawpt(L, U)
        lows.append((P(0, ju, jl), rad(w, h)))
    for (px, py, _), M in lows:
        _eell(d, c, px, py, M, w_out * .5, OUT)
    for (px, py, _), M in lows:
        _eell(d, c, px, py, M, -w_out * .5, shade(col, .9))
    # lower teeth (on top of the jaw, pointing up)
    for L, sd in TEETH:
        U0 = -38
        a, b = jawpt(L, U0), jawpt(L, U0 + 7)
        A, B = P(sd * .9, a[1], a[0]), P(sd * .9, b[1], b[0])
        line(d, c, [A[:2], B[:2]], w=6.5 * s, fill=OUT)
        line(d, c, [A[:2], B[:2]], w=3.8 * s, fill=(240, 232, 206))
    # the cranium and the snout
    ups = [(P(0, U, L), rad(w, h)) for L, w, h, U in UPF]
    for (px, py, _), M in ups:
        _eell(d, c, px, py, M, w_out * .5, OUT)
    for (px, py, _), M in ups:
        _eell(d, c, px, py, M, -w_out * .5, col)
    # shading along the underside of the snout + a cheek ridge
    for i in range(len(UP) - 1):
        L0, w0, h0, U0 = UP[i]
        L1, w1, h1, U1 = UP[i + 1]
        if L0 < 30:
            continue
        a, b = P(0, U0 - h0 * .6, L0), P(0, U1 - h1 * .6, L1)
        line(d, c, [a[:2], b[:2]], w=4 * s, fill=shade(col, .86))
    a, b = P(-20 * (1 if r[2] < 0 else -1), -14, 40), P(-12 * (1 if r[2] < 0 else -1), -16, 70)
    line(d, c, [a[:2], b[:2]], w=2 * s, fill=BONE_D)
    # upper teeth (along the bottom of the snout, pointing down)
    for L, sd in TEETH:
        U = -24 if L < 100 else -22
        A, B = P(sd, U + 1, L - 2), P(sd, U - 7, L - 2)
        line(d, c, [A[:2], B[:2]], w=6.5 * s, fill=OUT)
        line(d, c, [A[:2], B[:2]], w=3.8 * s, fill=(240, 232, 206))
    # eye sockets: deep and dark, the old green bottle-glass sunk in them; eyes 1 = something wet behind the glass
    for side in (-1, 1):
        n = tuple(r[i] * side * .8 + f[i] * .45 + u[i] * .15 for i in range(3))
        if n[2] < .06:
            continue
        cx_, cy_, _ = P(side * 21, 8, 32)
        R = 10.0 * s
        rx = R * max(.3, min(1.0, n[2] * 1.15))
        ell(d, c, cx_, cy_ - 1.5 * s, rx * 1.25, R * 1.2, fill=shade(col, .72), w=0)  # the brow ridge's shadow
        ell(d, c, cx_, cy_, rx, R, fill=(22, 16, 14), w=2.5 * s)
        er = R * .5
        gx, gy = cx_ + rx * .08, cy_ + 2 * s
        ell(d, c, gx, gy, rx * .5, er, fill=(34, 92, 56), w=1.5 * s)
        if eyes >= .5:  # a wet eye behind the glass: a horse's flat black pupil that moves
            px_ = gx + look * rx * .25
            ell(d, c, px_, gy, rx * .38, er * .34, fill=(6, 8, 6), w=0)
            ell(d, c, gx, gy, rx * .5, er, fill=None, w=1.2 * s, outline=(120, 200, 150))
        circ(d, c, gx - rx * .2, gy - er * .4, max(1.0, er * .22), fill=(210, 250, 220), w=0)  # glint
        if blink > 0:  # a dark wet lid slides down over the glass from inside the socket
            bh = 2.0 * R * min(1.0, blink)
            ell(d, c, cx_, cy_ - R + bh / 2, rx * .92, max(.5, bh / 2), fill=(58, 44, 40), w=0)
        ell(d, c, cx_, cy_, rx, R, fill=None, w=2.5 * s, outline=OUT)
    # stains and a crack on the old bone
    for (sd, U, L, rr) in ((6, 20, 14, 5), (-8, 14, 46, 4), (4, -6, 74, 3)):
        q = P(sd, U, L)
        if q[2] > -5:
            ell(d, c, q[0], q[1], rr * s, rr * .7 * s, fill=shade(col, .8), w=0)
    a1, a2, a3 = P(4, 24, 4), P(9, 16, 16), P(6, 10, 24)
    line(d, c, [a1[:2], a2[:2], a3[:2]], w=1.6 * s, fill=(90, 74, 60))
    # nostrils at the tip
    for side in (-1, 1):
        n_z = (r[2] * side * .5 + f[2] * .9)
        if n_z < -.25:
            continue
        q = P(side * 5, -6, 108)
        ell(d, c, q[0], q[1], 3.2 * s, 5 * s, fill=(40, 30, 26), w=0)
    if ribbons > 0 and front_ribbons:
        _ribbons(d, c, rib_root[0], rib_root[1], s, t, n=6, ln=ribbon_len, sway=sway, bells=bells)
    return dict(root=P(0, -24, 10)[:2], back=(x, y))


def _eell(d, c, x, y, M, grow, col):
    """Filled ellipse given by its 2x2 shape matrix (xx, xy, yy) (screen y down is handled by the caller's sign)."""
    a, b, e = M
    tr, det = a + e, a * e - b * b
    disc = math.sqrt(max(0.0, tr * tr / 4 - det))
    l1, l2 = tr / 2 + disc, max(0.0, tr / 2 - disc)
    th = 0.5 * math.atan2(2 * b, a - e)
    R1, R2 = math.sqrt(l1) + grow, max(.5, math.sqrt(l2) + grow)
    ct, st = math.cos(th), math.sin(th)
    pts = []
    for i in range(32):
        q = i / 32 * 2 * math.pi
        u_, v_ = math.cos(q) * R1, math.sin(q) * R2
        pts.append((x + u_ * ct - v_ * st, y - (u_ * st + v_ * ct)))
    poly(d, c, pts, col, w=0)


def _ribbons(d, c, x, y, s, t, n=6, ln=1.0, sway=1.0, bells=True, spread=34.0, seed=0):
    """Ribbons hanging from (x, y), swaying gently; little bells at the ends of some of them."""
    for i in range(n):
        col = RIBBONS[(i + seed) % len(RIBBONS)]
        off = (i - (n - 1) / 2) / max(1, n - 1)
        L = (120 + 60 * ((i * 37 + seed) % 5) / 4) * ln * s
        pts = []
        for j in range(9):
            q = j / 8
            sw = math.sin(t * 1.6 + i * 1.3 + q * 2.4) * 7 * s * q * sway
            pts.append((x + off * spread * s + off * 22 * s * q + sw, y + q * L))
        line(d, c, pts, w=7 * s, fill=OUT)
        line(d, c, pts, w=4.2 * s, fill=col)
        if bells and i % 2 == 0:
            bx, by = pts[-1]
            circ(d, c, bx, by + 4 * s, 5.5 * s, fill=GOLD, w=2 * s)
            circ(d, c, bx, by + 6 * s, 1.5 * s, fill=OUT, w=0)


def _hand(d, c, x, y, s, ang, grip=0.0, col=GREY, n=4, length=1.0):
    """A long grey bony hand: palm at (x, y), fingers pointing along ang (radians), grip 0..1 curls them."""
    ca, sa = math.cos(ang), math.sin(ang)

    def P(u, v):
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    fingers = []
    for i in range(n):
        v = (i - (n - 1) / 2) * 9
        L1, L2 = (30 + 6 * (i in (1, 2))) * length, (28 + 6 * (i in (1, 2))) * length
        a1 = .25 * grip * 1.6
        k1 = (12 + L1 * math.cos(a1), v + L1 * math.sin(a1) * .0)
        a2 = a1 + 1.3 * grip
        k2 = (k1[0] + L2 * math.cos(a2), k1[1] + L2 * math.sin(a2) * .35 + v * .15)
        fingers.append([P(10, v * .8), P(*k1), P(*k2)])
    th = [P(0, -14), P(14, -30), P(30 - 8 * grip, -34 + 10 * grip)]
    for pts in fingers + [th]:
        line(d, c, pts, w=10 * s, fill=OUT)
    poly(d, c, [P(-14, -13), P(14, -16), P(16, 16), P(-14, 13)], col, w=3 * s)
    for pts in fingers + [th]:
        line(d, c, pts, w=6 * s, fill=col)
        for q in pts[1:-1]:
            circ(d, c, q[0], q[1], 3.2 * s, fill=shade(col, .86), w=0)


def _arm(d, c, a, b, s, col=GREY, w=15):
    line(d, c, [a, b], w=(w + 5) * s, fill=OUT)
    line(d, c, [a, b], w=w * s, fill=col)
    m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    circ(d, c, m[0], m[1], w * .55 * s, fill=shade(col, .9), w=0)


def _sneaker(d, c, x, y, s, f=1, ang=0.0):
    ca, sa = math.cos(ang), math.sin(ang)

    def P(u, v):
        return (x + (u * ca - v * sa) * s * f, y + (u * sa * f + v * ca) * s)
    poly(d, c, [P(-16, -20), P(20, -16), P(30, -2), P(28, 4), P(-18, 4)], (240, 240, 240), w=3 * s)
    line(d, c, [P(-18, 2), P(28, 2)], w=4 * s, fill=(190, 55, 45))


def mari(d, c, x, y, t=0.0, s=1.0, head=0.0, yaw=-60.0, pitch=14.0, jaw=0.0, eyes=0.0, blink=0.0, look=0.0, bend=0.0,
         bend_dir=0.0, walk=0.0, hands=0.0, hl=None, hr=None, grip=0.0, drop=0.0, gallop=0.0, feet=None, sway=1.0,
         tall=1.0, hold_skull=0.0, face=1, glow_k=0.0, ribbons=1.0, **_):
    """(x, y) = floor point under the middle of the hem."""
    step = math.sin(t * 6.0) if walk > 0 else 0.0
    bob = -abs(step) * 4 * s * walk
    dropk = max(0.0, min(1.0, drop))
    lift = 74 * s if feet == "nico" else 150 * s * dropk
    top_y = -455 * tall
    y0 = y + bob
    # four long grey legs unfold under the hem (drop): the sheet rises on them like a horse's body
    if dropk > 0:
        for i, (sx, fz) in enumerate(((-1, .62), (1, .62), (-1, 1.0), (1, 1.0))):  # back pair first (further away)
            ph = t * 10.0 + (0 if i in (0, 3) else math.pi) + (.6 if fz < .8 else 0)
            g = gallop
            lift_ = max(0.0, math.sin(ph)) * 38 * s * g
            hipx, hipy = x + sx * 44 * s * fz, y0 - (90 + 150 * dropk) * s * (1 if fz > .8 else .9)
            fx_ = x + sx * 52 * s * fz + math.cos(ph) * 10 * s * g * sx
            fy_ = y - (0 if fz > .8 else 26 * s) - lift_
            kx = (hipx + fx_) / 2 + sx * 18 * s
            ky = (hipy + fy_) / 2 - 10 * s - lift_ * .6
            col = GREY if fz > .8 else GREY_D
            _arm(d, c, (hipx, hipy), (kx, ky), s * (.75 + .25 * fz), col, 13)
            _arm(d, c, (kx, ky), (fx_, fy_ - 4 * s), s * (.75 + .25 * fz), col, 11)
            for k in (-1, 0, 1):  # long splayed toes
                line(d, c, [(fx_, fy_ - 4 * s), (fx_ + (k * 9 + sx * 4) * s * fz, fy_ + 3 * s)], w=7 * s * fz, fill=OUT)
                line(d, c, [(fx_, fy_ - 4 * s), (fx_ + (k * 9 + sx * 4) * s * fz, fy_ + 3 * s)], w=4 * s * fz, fill=col)
    # dangling sneakers under the hem (Nico inside it)
    if feet == "nico":
        for side in (-1, 1):
            a = math.sin(t * 2.0 + side) * .12
            kx, ky = x + side * 18 * s, y0 - lift + 6 * s
            fy_ = y0 - 44 * s - math.sin(t * 2.0 + side) * 3 * s
            line(d, c, [(kx, ky - 30 * s), (kx + math.sin(a) * 6 * s, fy_ - 12 * s)], w=24 * s, fill=OUT)
            line(d, c, [(kx, ky - 30 * s), (kx + math.sin(a) * 6 * s, fy_ - 12 * s)], w=19 * s, fill=(70, 92, 140))
            _sneaker(d, c, kx + math.sin(a) * 6 * s, fy_, s * .95, f=side, ang=.35 + a)
    # the sheet: neck, shoulders, a bell of cloth down to the hem
    bx = {-1: -1.0, 0: 0.0, 1: 1.0}.get(int(round(bend_dir)), 0.0)

    def bendp(px, py):  # py negative = up (px at s=1 relative to the floor point)
        hgt = -py
        if hgt <= 200 or bend <= 0:
            return (x + px * s, y0 + py * s)
        q = (hgt - 200) / 255.0
        q = q * q
        dx = bend * bx * q * 190
        dy = bend * q * (150 if bx else 210)
        return (x + (px + dx) * s, y0 + (py + dy) * s)
    hem_y = -lift / s
    pts_l, pts_r = [], []
    H_ = -top_y + hem_y  # height of the cloth (px), profile as fractions of it
    prof = [(top_y, 22), (top_y + .07 * H_, 56), (top_y + .16 * H_, 80), (top_y + .26 * H_, 90), (top_y + .5 * H_, 102), (top_y + .76 * H_, 114), (hem_y - 6, 126)]
    for py, wd in prof:
        sw = math.sin(t * 1.4 + py * .01) * 3 * sway * (1 + py / 455.0)
        pts_l.append(bendp(-wd + sw, py))
        pts_r.append(bendp(wd + sw, py))
    hem = []
    for i in range(17):
        q = i / 16
        hx_ = -126 + 252 * q
        bump = 0.0
        if walk > 0:  # something steps under the hem: the left half and right half lift in turn
            bump = (max(0.0, step) * (q < .5) + max(0.0, -step) * (q >= .5)) * 16 * walk * math.sin(math.pi * ((q * 2) % 1.0))
        wave = math.sin(q * 9 + t * 1.3) * 3
        hem.append((x + (hx_ + math.sin(t * 1.4) * 3 * sway) * s, y0 + (hem_y + wave - bump) * s))
    body = pts_l + hem[::-1][1:-1] + pts_r[::-1]
    poly(d, c, [pts_l[0]] + pts_l[1:] + [hem[0]] + hem[1:-1] + [hem[-1]] + pts_r[::-1], CLOTH, w=3.4 * s)
    # shadow side + folds
    sh = [bendp(30, top_y + .12 * H_), bendp(78, top_y + .16 * H_), bendp(98, top_y + .5 * H_), bendp(112, top_y + .76 * H_), (hem[-2][0], hem[-2][1]),
          (hem[12][0], hem[12][1]), bendp(58, top_y + .7 * H_), bendp(40, top_y + .4 * H_)]
    poly(d, c, sh, CLOTH_D, w=0)
    for fx_, k in ((-70, .8), (-28, 1.0), (14, .9), (62, .8)):
        a = bendp(fx_ * .3, top_y + .15 * H_)
        m = bendp(fx_ * .75 + math.sin(t * 1.1 + fx_) * 3, top_y + .5 * H_)
        b = bendp(fx_ + math.sin(t * 1.3 + fx_) * 4, hem_y - 14)
        line(d, c, [a, m, b], w=2.6 * s * k, fill=CLOTH_DD)
    poly(d, c, [pts_l[0]] + pts_l[1:] + [hem[0]] + hem[1:-1] + [hem[-1]] + pts_r[::-1], None, w=3.4 * s)
    # grey arms out of two slits in the front of the sheet
    root_l, root_r = bendp(-46, top_y + .3 * H_), bendp(46, top_y + .3 * H_)
    if hands > 0:
        for root, tgt, side in ((root_l, hl, -1), (root_r, hr, 1)):
            if tgt is None:
                continue
            T = (x + tgt[0] * s, y + tgt[1] * s)
            k = max(0.0, min(1.0, hands))
            e = (root[0] + (T[0] - root[0]) * k, root[1] + (T[1] - root[1]) * k)
            el = ((root[0] + e[0]) / 2 + side * 10 * s, (root[1] + e[1]) / 2 + 14 * s)
            _arm(d, c, root, el, s * .95)
            _arm(d, c, el, e, s * .9)
            ang = math.atan2(e[1] - el[1], e[0] - el[0])
            _hand(d, c, e[0], e[1], s * .78, ang, grip=grip)
            # the slit's edges lie over the root of the arm
            line(d, c, [(root[0] - 14 * s, root[1] - 14 * s), (root[0] + 2 * s, root[1] + 16 * s)], w=7 * s, fill=OUT)
            line(d, c, [(root[0] - 14 * s, root[1] - 14 * s), (root[0] + 2 * s, root[1] + 16 * s)], w=4 * s, fill=CLOTH_D)
    # the neck: an empty dark hole, or the skull with its ribbons
    nk = bendp(0, top_y)
    tilt_open = bend * (1.0 if bx == 0 else .35)
    if head < .5:
        rx, ry = 22 * s, (6 + 18 * tilt_open) * s
        ell(d, c, nk[0], nk[1], rx + 3 * s, ry + 3 * s, fill=CLOTH_D, w=3 * s)
        ell(d, c, nk[0], nk[1] + 1 * s, rx, ry, fill=(14, 10, 12), w=2 * s)
        if glow_k > 0:
            glow(d, c, circle=(nk[0], nk[1], rx * .7), col=(90, 60, 40), alpha=.3 * glow_k, blur=4 * s)
        for i in range(7):  # the gathered cloth round it
            a = i / 7 * 2 * math.pi
            q = (nk[0] + math.cos(a) * (rx + 3 * s), nk[1] + math.sin(a) * (ry + 3 * s))
            line(d, c, [q, (q[0] + math.cos(a) * 10 * s, q[1] + math.sin(a) * 10 * s + 6 * s)], w=2 * s, fill=CLOTH_DD)
        if ribbons > 0:
            _ribbons(d, c, nk[0], nk[1] + ry, s, t, n=6, ln=.62, sway=sway, spread=62)
    else:
        if ribbons > 0:  # behind the skull, over the sheet
            _ribbons(d, c, nk[0], nk[1] + 2 * s, s, t, n=6, ln=.62, sway=sway, spread=66)
        ell(d, c, nk[0], nk[1] + 4 * s, 26 * s, 10 * s, fill=CLOTH_D, w=3 * s)  # the gathered collar under it
        hx = nk[0] - math.sin(math.radians(yaw)) * 14 * s
        skull(d, c, hx, nk[1] - 26 * s, s * 1.05, t, yaw=yaw, pitch=pitch + 25 * dropk, jaw=jaw, eyes=eyes, blink=blink, look=look,
              ribbons=ribbons, ribbon_len=.55, sway=sway)
    return dict(neck=nk)


def nico_skull(d, c, x, y, t=0.0, s=1.0, hold_y=0.0, yaw=-20.0, pitch=10.0, jaw=0.0, skeyes=0.0, sklook=0.0, out=0.0, **kw):
    """Nico holding the skull with both hands in front of his chest (out 0..1 = arms stretched out to give it)."""
    hy = y - (168 + hold_y + 30 * out) * s
    hxl, hxr = x - (36 + 6 * out) * s, x + (36 + 6 * out) * s
    face = kw.pop("face", 0)
    ch.person(d, c, x, y, t, style=ch.NICO, s=s, face=face, hands=[(hxl, hy), (hxr, hy)], **kw)
    sk = .8 * (1 + .1 * out)
    skull(d, c, x + 14 * s * sk + 18 * out * s, hy - 24 * s * sk, s * sk, t, yaw=yaw, pitch=pitch, jaw=jaw, eyes=skeyes, look=sklook,
          ribbon_len=.55, front_ribbons=False)
    ch.person(d, c, x, y, t, style=ch.NICO, s=s, face=face, hands=[(hxl, hy), (hxr, hy)], part="arms", **kw)


def mari_neck(d, c, x=360, y=-40, t=0.0, s=1.0, k=1.0, glow_k=0.0, edge_y=None, swing=0.0, sheet=1.0, **_):
    """First person, looking up past the counter's edge: the sheet rises beyond it and folds over towards us, its empty
    neck hole coming down at the lens (k 0..1)."""
    k = max(0.0, min(1.0, k))
    if sheet <= 0:  # only the counter's edge (it has gone)
        if edge_y is not None:
            poly(d, c, [(-100, edge_y), (W + 100, edge_y - 40), (W + 100, H + 100), (-100, H + 100)], (70, 46, 30), w=6)
            poly(d, c, [(-100, edge_y), (W + 100, edge_y - 40), (W + 100, edge_y - 4), (-100, edge_y + 36)], (150, 104, 62), w=5)
        return
    sw = math.sin(t * 1.3) * 8
    ey = edge_y if edge_y is not None else H + 40
    cx = x + math.sin(t * 1.1) * 60 * swing
    sc = .45 + .75 * k
    cy = y + 160 + 380 * k
    # the column of cloth rising from behind the counter, getting wider towards us at the top
    top_w = 240 + 160 * k
    body = [(cx - 150 - sw, ey + 40), (cx + 150 - sw, ey + 40), (cx + top_w + sw, cy + 20), (cx + top_w * .9, -300), (cx - top_w * .9, -300),
            (cx - top_w + sw, cy + 20)]
    poly(d, c, body, CLOTH, w=6)
    poly(d, c, [(cx + 30, ey + 40), (cx + 150 - sw, ey + 40), (cx + top_w + sw, cy + 20), (cx + top_w * .9, -300), (cx + 60, -300)], CLOTH_D, w=0)
    for fx_ in (-.8, -.4, 0, .4, .8):
        line(d, c, [(cx + fx_ * 140, ey + 30), (cx + fx_ * top_w * .9 + sw * .5, cy + 60), (cx + fx_ * top_w * .8, -280)], w=4, fill=CLOTH_DD)
    poly(d, c, body, None, w=6)
    # the neck hole facing us: dark, with the cloth gathered round it
    rx, ry = 150 * sc, 118 * sc * (.3 + .7 * k)  # the top of the sheet folds over: the hole turns to face us
    for i in range(5):  # soft gathered folds round the rim
        a0 = math.pi * (1.1 + .2 * i)
        line(d, c, [(cx + math.cos(a0) * (rx + 18 * sc), cy + math.sin(a0) * (ry + 18 * sc)),
                    (cx + math.cos(a0 + .25) * (rx + 34 * sc), cy + math.sin(a0 + .25) * (ry + 30 * sc))], w=5, fill=CLOTH_DD)
    ell(d, c, cx, cy, rx + 12 * sc, ry + 12 * sc, fill=CLOTH_D, w=6)
    ell(d, c, cx, cy + 4 * sc, rx, ry, fill=(10, 8, 10), w=5)
    if glow_k > 0:
        glow(d, c, circle=(cx, cy + 10, rx * .55), col=(70, 40, 30), alpha=.35 * glow_k, blur=30)
    # ribbons hanging off the rim towards us
    for i in range(7):
        a = math.pi * (.15 + .7 * i / 6)
        bx, by = cx + math.cos(a) * (rx + 8 * sc), cy + 4 * sc + math.sin(a) * (ry + 8 * sc)
        col = RIBBONS[i % len(RIBBONS)]
        pts = [(bx + math.sin(t * 1.5 + i + q * 2) * 12 * q * sc, by + q * (220 + 40 * (i % 3)) * sc) for q in [j / 6 for j in range(7)]]
        line(d, c, pts, w=22 * sc, fill=OUT)
        line(d, c, pts, w=15 * sc, fill=col)
        if i % 2 == 0:
            circ(d, c, pts[-1][0], pts[-1][1] + 10 * sc, 14 * sc, fill=GOLD, w=4)
    if edge_y is not None:  # the counter's edge in front of it (we look up past it)
        poly(d, c, [(-100, edge_y), (W + 100, edge_y - 40), (W + 100, H + 100), (-100, H + 100)], (70, 46, 30), w=6)
        poly(d, c, [(-100, edge_y), (W + 100, edge_y - 40), (W + 100, edge_y - 4), (-100, edge_y + 36)], (150, 104, 62), w=5)


def mari_top(d, c, x, y, t=0.0, s=1.0, ang=0.0, hole=1.0, sway=1.0, walk=0.0, **_):
    """The sheet from straight above: an oval of cloth (shoulders), the hem flaring out under it, the hole in the middle."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    st = math.sin(t * 6.0) * walk
    hem = [P(math.cos(a) * (128 + 6 * math.sin(a * 7 + t)) , math.sin(a) * (112 + 6 * math.sin(a * 5 + t)) + st * 6) for a in [i / 24 * 2 * math.pi for i in range(24)]]
    poly(d, c, hem, CLOTH_D, w=3 * s)
    sh = [P(math.cos(a) * 82, math.sin(a) * 60) for a in [i / 20 * 2 * math.pi for i in range(20)]]
    poly(d, c, sh, CLOTH, w=3 * s)
    for i in range(10):
        a = i / 10 * 2 * math.pi
        line(d, c, [P(math.cos(a) * 34, math.sin(a) * 28), P(math.cos(a) * 120, math.sin(a) * 104)], w=2.2 * s, fill=CLOTH_DD)
    # ribbons lying over the shoulders
    for i in range(6):
        a = -math.pi * .9 + i * .35
        pts = [P(math.cos(a) * (26 + 70 * q) + math.sin(t + i) * 3 * q, math.sin(a) * (22 + 60 * q) + 40 * q) for q in [j / 5 for j in range(6)]]
        line(d, c, pts, w=8 * s, fill=OUT)
        line(d, c, pts, w=5 * s, fill=RIBBONS[i % len(RIBBONS)])
    if hole > 0:
        ell(d, c, *P(0, 0), 26 * s, 22 * s, fill=CLOTH_D, w=3 * s)
        ell(d, c, *P(0, 0), 20 * s * hole, 16 * s * hole, fill=(10, 8, 10), w=2 * s)


def pov_sheet(d, c, x=360, y=1280, t=0.0, s=1.0, k=0.0, warm=1.0, skull_y=None, **_):
    """First person inside the sheet: white cloth all round, light glowing through it, his hands lifting the skull up to
    the neck hole (k 0..1 = how high)."""
    rect(d, c, -900, -900, W + 900, H + 900, fill=mix((210, 200, 180), (236, 226, 206), warm), w=0)
    glow(d, c, circle=(250, 520, 420), col=(255, 236, 200), alpha=.5 * warm, blur=120)
    sw = math.sin(t * 1.2) * 10
    for i in range(11):  # folds running up to the neck hole
        bx = -200 + i * 112
        line(d, c, [(bx + sw * .5, H + 100), ((bx + 360) / 2 + sw, 600), (360 + (bx - 360) * .12, 160)], w=10, fill=(196, 186, 166))
        line(d, c, [(bx + 30 + sw * .5, H + 100), ((bx + 390) / 2 + sw, 600), (360 + (bx - 330) * .12, 160)], w=4, fill=(246, 240, 226))
    # the neck hole above: dark night, a few snowflakes
    ell(d, c, 360, 150, 130, 70, fill=(44, 30, 22), w=8)  # the pub's dark ceiling and a beam through the hole
    poly(d, c, [(250, 112), (470, 128), (470, 152), (250, 136)], (24, 16, 12), w=0)
    ell(d, c, 360, 150, 146, 84, fill=None, w=14, outline=(200, 190, 170))
    # his arms from the bottom of the picture, hands round the skull
    k = max(0.0, min(1.0, k))
    sy = skull_y if skull_y is not None else 900 - 640 * k
    sk = 3.2 - 1.2 * k
    for side in (-1, 1):
        sx0, sy0 = 360 + side * 300, H + 160
        hx, hy = 360 + side * 92 * sk / 2.6, sy + 30
        line(d, c, [(sx0, sy0), (hx, hy + 40)], w=58 * sk / 2.6 + 7, fill=OUT)
        line(d, c, [(sx0, sy0), (hx, hy + 40)], w=58 * sk / 2.6, fill=(226, 98, 42))
    skull(d, c, 330, sy - 10, sk, t, yaw=150.0, pitch=-25 + 15 * k, ribbon_len=.6, ears=True)
    for side in (-1, 1):
        hx, hy = 360 + side * 92 * sk / 2.6, sy + 30
        circ(d, c, hx, hy, 30 * sk / 2.6, fill=ch.SKIN, w=5)
        for j in range(3):
            line(d, c, [(hx - side * 6, hy - 18 + j * 14), (hx - side * 40 * sk / 2.6, hy - 22 + j * 14)], w=16 * sk / 2.6 + 4, fill=OUT)
            line(d, c, [(hx - side * 6, hy - 18 + j * 14), (hx - side * 40 * sk / 2.6, hy - 22 + j * 14)], w=16 * sk / 2.6 - 2, fill=ch.SKIN)


def mari_lunge(d, c, x=360, y=640, t=0.0, s=1.0, k=0.0, grab=0.0, jaw=1.0, eyes=1.0, **_):
    """The final lunge: the sheet fills the bottom of the picture, the skull on its neck rushes at the lens (k 0..1) with the
    jaw wide open, and two long grey arms come out of the sheet and grip the edges of the picture (grab 0..1)."""
    k = max(0.0, min(1.0, k))
    g = max(0.0, min(1.0, grab))
    sc = 2.0 + 4.0 * k * k
    sx, sy = x - 40 * sc * .25, y - 30 * sc + 40
    # the sheet: a wall of cloth from below, its collar under the skull
    sw = math.sin(t * 2.0) * 10
    top = sy + 18 * sc
    body = [(sx - 40 * sc - 60, top), (sx + 40 * sc + 60, top), (W + 200, H + 200), (-200, H + 200)]
    poly(d, c, body, CLOTH, w=6)
    poly(d, c, [(sx + 10 * sc, top), (sx + 40 * sc + 60, top), (W + 200, H + 200), (sx + 200, H + 200)], CLOTH_D, w=0)
    for fx_ in (-1.5, -.7, 0, .7, 1.5):
        line(d, c, [(sx + fx_ * 20 * sc, top + 10), (sx + fx_ * 160 + sw, H + 100)], w=5, fill=CLOTH_DD)
    poly(d, c, body, None, w=6)
    _ribbons(d, c, sx, top + 4, sc * .9, t, n=6, ln=.7, spread=70)
    # the arms out of the sheet's sides to the frame edges
    for side in (-1, 1):
        if g <= 0:
            continue
        root = (sx + side * (40 * sc + 30), top + 120)
        ex = 360 + side * (360 + 60 - 80 * g)
        ey = 470 + 60 * side
        e = (root[0] + (ex - root[0]) * g, root[1] + (ey - root[1]) * g)
        el = ((root[0] + e[0]) / 2 + side * 60, (root[1] + e[1]) / 2 + 40)
        _arm(d, c, root, el, 3.0)
        _arm(d, c, el, e, 2.8)
        line(d, c, [(root[0] - 30, root[1] - 30), (root[0] + 10, root[1] + 40)], w=14, fill=OUT)  # the slit
        line(d, c, [(root[0] - 30, root[1] - 30), (root[0] + 10, root[1] + 40)], w=8, fill=CLOTH_D)
        _hand(d, c, e[0], e[1], 3.6, math.pi if side > 0 else 0.0, grip=.25 + .55 * g)
    ell(d, c, sx, top + 4, 30 * sc, 10 * sc, fill=CLOTH_D, w=5)
    skull(d, c, sx, sy, sc, t, yaw=18.0, pitch=24 - 10 * k, jaw=jaw, eyes=eyes, ribbons=0, ears=True)


def pov_skull(d, c, x=360, y=1180, t=0.0, s=1.0, jaw=0.0, eyes=0.0, shake=1.0, **_):
    """First person: his own arms come up from the bottom of the picture, hands round the skull held against his chest."""
    jx = math.sin(t * 40) * 2.5 * shake
    sk = 2.3
    hx_l, hx_r, hy = x - 150 + jx, x + 140 + jx, y - 40
    for side, hx in ((-1, hx_l), (1, hx_r)):
        root = (x + side * 330, H + 120)
        line(d, c, [root, (hx, hy + 30)], w=92, fill=OUT)
        line(d, c, [root, (hx, hy + 30)], w=84, fill=(226, 98, 42))
        line(d, c, [((root[0] + hx) / 2 - 30, (root[1] + hy) / 2), ((root[0] + hx) / 2 + 30, (root[1] + hy) / 2 + 10)], w=5, fill=(176, 70, 30))
    skull(d, c, x + 120 + jx, y - 110, sk, t, yaw=-75.0, pitch=8.0, jaw=jaw, eyes=eyes, ribbon_len=.45, sway=.4)
    for side, hx in ((-1, hx_l), (1, hx_r)):  # fingers wrapped round it
        circ(d, c, hx, hy, 34, fill=ch.SKIN, w=5)
        for j in range(3):
            line(d, c, [(hx - side * 6, hy - 22 + j * 16), (hx - side * 44, hy - 26 + j * 16)], w=19, fill=OUT)
            line(d, c, [(hx - side * 6, hy - 22 + j * 16), (hx - side * 44, hy - 26 + j * 16)], w=13, fill=ch.SKIN)
        line(d, c, [(hx + side * 6, hy - 26), (hx - side * 20, hy - 46)], w=17, fill=OUT)  # thumb
        line(d, c, [(hx + side * 6, hy - 26), (hx - side * 20, hy - 46)], w=11, fill=ch.SKIN)


def mari_hang(d, c, x, y, t=0.0, s=1.0, **kw):
    """The sheet hanging upside down from a beam like a bat: (x, y) = where its hem rests on the beam; the empty neck hole
    hangs at the bottom, the ribbons dangle from it."""
    kw = dict(kw)
    kw["ribbons"] = 0.0
    kw["head"] = 0.0

    class _Mirror:  # the same camera, upside down about the beam (so nothing is lost off the top of the picture)
        def __init__(self, c, y0):
            self.c, self.y0, self.z, self.ss = c, y0, c.z, c.ss

        def p(self, px, py):
            return self.c.p(px, 2 * self.y0 - py)

        def s(self, v):
            return self.c.s(v)
    mari(d, _Mirror(c, y), x, y, t, s=s, **kw)
    # the neck hole is now at the bottom: ribbons hang from it
    top_y = -455 * kw.get("tall", 1.0)
    ny = y - top_y * s
    _ribbons(d, c, x, ny + 6 * s, s, t, n=6, ln=.75, sway=kw.get("sway", 1.0), spread=60)


def nico_crouch_skull(d, c, x, y, t=0.0, s=1.0, look=0.0, eyes="scared", mouth="flat", shiver=True, clamp=0.0, jaw=0.0, yaw=35.0,
                      pitch=8.0, skeyes=0.0, **_):
    """Nico crouched on the floor behind the bar, knees up, hugging the skull against his chest. clamp 0..1 = his hands
    close over its snout (holding the jaw shut). (x, y) = the floor under him."""
    from .chars_farm import _folded_legs, JEANS
    jit = math.sin(t * 55) * 2.0 * s if shiver else 0.0
    sk = .78
    bx, by = x - 24 * s + jit, y - 118 * s          # back of the cranium (the snout points to the right)
    hl0, hr0 = (x - 40 * s + jit, y - 100 * s), (x + 34 * s + jit, y - 92 * s)
    hl1, hr1 = (x - 8 * s + jit, y - 76 * s), (x + 42 * s + jit, y - 110 * s)   # under the jaw / over the snout
    k = max(0.0, min(1.0, clamp))
    hl = (hl0[0] + (hl1[0] - hl0[0]) * k, hl0[1] + (hl1[1] - hl0[1]) * k)
    hr = (hr0[0] + (hr1[0] - hr0[0]) * k, hr0[1] + (hr1[1] - hr0[1]) * k)
    kw = dict(style=ch.NICO, s=s, face=0, pose="idle", eyes=eyes, mouth=mouth, look=look, shiver=shiver,
              sit_knee=0, sit_foot=0, legs=False, hands=[hl, hr])
    ch.person(d, c, x, y + 78 * s, t, **kw)
    _folded_legs(d, c, x, y, s, JEANS, (240, 240, 240), (190, 55, 45))
    skull(d, c, bx, by, s * sk, t, yaw=yaw, pitch=pitch, jaw=jaw, eyes=skeyes, ribbon_len=.5, sway=.5)
    ch.person(d, c, x, y + 78 * s, t, part="arms", **kw)


def nico_top_skull(d, c, x, y, t=0.0, s=1.0, ang=0.0, shiver=True, **_):
    """Nico crouched, seen from straight above: the cap, the hood round his shoulders, his knees, the skull in his arms."""
    jit = math.sin(t * 55) * 1.6 * s if shiver else 0.0
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):  # v = forwards (the way he faces, up the screen at ang 0)
        return (x + jit + (u * ca + v * sa) * s, y - (v * ca - u * sa) * s)
    for side in (-1, 1):  # knees and sneakers in front
        circ(d, c, *P(side * 22, 60), 20 * s, fill=(70, 92, 140), w=3 * s)
        ell(d, c, *P(side * 26, 92), 14 * s, 18 * s, fill=(240, 240, 240), w=3 * s)
    ell(d, c, *P(0, 0), 62 * s, 40 * s, fill=(226, 98, 42), w=3 * s)  # shoulders
    ell(d, c, *P(0, -6), 34 * s, 26 * s, fill=(176, 70, 30), w=3 * s)  # hood
    skull(d, c, *P(-4, 34), s * .62, t, yaw=0.0, pitch=-70.0, ribbon_len=.35, ears=False, sway=.2)
    for side in (-1, 1):  # forearms round it
        line(d, c, [P(side * 50, 6), P(side * 22, 40)], w=26 * s, fill=OUT)
        line(d, c, [P(side * 50, 6), P(side * 22, 40)], w=20 * s, fill=(226, 98, 42))
        circ(d, c, *P(side * 18, 44), 10 * s, fill=ch.SKIN, w=3 * s)
    circ(d, c, *P(0, -2), 31 * s, fill=(30, 30, 36), w=3 * s)  # cap from above
    poly(d, c, [P(-24, 18), P(24, 18), P(18, 42), P(-18, 42)], (30, 30, 36), w=3 * s)  # brim
    rect(d, c, *P(-8, -12), *P(8, 4), fill=(255, 205, 40), w=2 * s)


def sheet_fall(d, c, x=360, y=0, t=0.0, s=1.0, k=0.0, **_):
    """First person looking up: the sheet drops onto the lens (k 0..1), its inside and the neck hole seen from below."""
    k = max(0.0, min(1.0, k))
    hem = -260 + k * (H + 560)
    sw = math.sin(t * 2.0) * 20
    pts = [(-200, -400), (W + 200, -400)]
    for i in range(13):
        q = 1 - i / 12
        pts.append((-200 + (W + 400) * q, hem + math.sin(q * 11 + t * 3) * 34 + sw * (q - .5)))
    poly(d, c, pts, (222, 214, 196), w=6)
    for i in range(9):
        bx = -100 + i * 115
        line(d, c, [(360 + (bx - 360) * .2, hem - 900), (bx + sw, hem - 20)], w=6, fill=(186, 176, 158))
    hy = min(hem - 700, 150)
    if hy > -260:
        ell(d, c, 360 + sw * .3, hy, 150, 110, fill=(196, 186, 166), w=6)
        ell(d, c, 360 + sw * .3, hy, 118, 84, fill=(14, 10, 12), w=5)
        _ribbons(d, c, 360 + sw * .3, hy + 70, 3.0, t, n=6, ln=.9, spread=60)
    glow(d, c, circle=(360, hem - 300, 500), col=(255, 240, 210), alpha=.25, blur=100)


def skull_actor(d, c, x, y, t=0.0, s=1.0, **kw):
    return skull(d, c, x, y, s, t, **kw)


ACTORS = {"mari": mari, "skull": skull_actor, "nico_skull": nico_skull, "mari_neck": mari_neck, "mari_top": mari_top,
          "pov_sheet": pov_sheet, "mari_lunge": mari_lunge, "mari_hang": mari_hang, "nico_crouch_skull": nico_crouch_skull,
          "nico_top_skull": nico_top_skull, "sheet_fall": sheet_fall, "pov_skull": pov_skull}
