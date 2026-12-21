"""The paper man (ep020 'Door 24'): a 2.55 m Christmas-card figure cut out of card. He is a flat sheet in the 3D world: seen
edge-on he is only a thin line. His eyes are two holes punched through the card.

texture(...) -> RGBA picture of the sheet (canvas CW x CH units, 200 units = 1 m, feet at the middle, y = 680).
sheet(d, c, P, L, S) draws him in a world: S = {x, z, y, yaw (deg, 0 = facing -z), curl (0..1.4 the page bends over towards
the way he faces), al, ar, bl, br (arm angles in degrees, 0 = hanging, 180 = straight up; b = forearm), grin, eyes (0 = holes,
1 = somebody's wet eyes behind the holes), ex, ey (where they look), edge (true = exactly edge-on to this camera: only the line)}.
flat(d, c, P, L, F) = the same sheet sliding over the floor: {x0 (the wall he comes out of), head (x of his finger tips), z, wide}.
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, Cam, poly, circ, ell, line, shade, mix, arc
from .sets_cinema import _warp_paste

CW, CH = 560, 700
OFF = 100.0   # the drawing below is made around x = 180; the canvas has 100 more units on both sides (open arms)
WID = 0.84    # he is a little narrower than drawn (long, thin)
FEET = 680.0
CARD = (240, 232, 212)
CARD_B = (206, 192, 166)
ROBE = (44, 84, 66)
ROBE_D = (28, 56, 46)
TRIM = (232, 222, 196)
FACE = (246, 226, 202)
BRASS = (206, 164, 70)
INK = (30, 26, 28)
_T = {}


def _piece(d, c, pts, fill, back=False, border=8.0, w=2.0):
    """A cut-out piece of card: a dark edge, a pale border of card, the printed part inside."""
    n = len(pts)
    loop = list(pts) + [pts[0], pts[1 % n]]
    line(d, c, loop, w=border * 2 + min(5, border * 1.6), fill=OUT)
    line(d, c, loop, w=border * 2, fill=CARD_B if back else CARD)
    poly(d, c, pts, CARD_B if back else fill, outline=mix(CARD_B, INK, .3) if back else INK, w=0 if back else w)


def _brad(d, c, x, y, r=6.5):
    circ(d, c, x, y, r, fill=BRASS, w=2)
    circ(d, c, x - r * .3, y - r * .3, r * .3, fill=(255, 236, 170), w=0)


def _rot(pts, px, py, a):
    ca, sa = math.cos(a), math.sin(a)
    return [(px + x * ca - y * sa, py + x * sa + y * ca) for x, y in pts]


def _arm(d, c, sx, sy, a, b, side, back):
    """Upper arm, forearm and long hand, pinned with brass pins. a, b: degrees away from hanging (outwards)."""
    A = -math.radians(a) * side
    B = -math.radians(b) * side
    up = _rot([(-15, -8), (15, -8), (21, 96), (-17, 96)], sx, sy, A)
    ex, ey = _rot([(0, 88)], sx, sy, A)[0]
    fore = _rot([(-15, -6), (17, -6), (24, 84), (-22, 84)], ex, ey, B)
    wx, wy = _rot([(0, 84)], ex, ey, B)[0]
    cuff = _rot([(-25, 70), (27, 70), (27, 86), (-25, 86)], ex, ey, B)
    fingers = [(-14, 0), (-17, 24), (-27, 46), (-22, 50), (-10, 32), (-13, 66), (-7, 68), (-2, 38), (1, 76), (7, 76), (8, 38),
               (15, 66), (20, 63), (17, 30), (26, 42), (30, 36), (16, 6), (14, 0)]
    if side < 0:
        fingers = [(-x, y) for x, y in fingers][::-1]
    hand = _rot(fingers, wx, wy, B)
    _piece(d, c, hand, FACE, back, border=4.0)
    _piece(d, c, up, ROBE, back)
    _piece(d, c, fore, ROBE, back)
    if not back:
        for u in (.3, .55, .8):
            q = _rot([(-14 - 4 * u, 88 * u), (4, 88 * u + 6)], ex, ey, B)
            line(d, c, q, w=2, fill=ROBE_D)
            q = _rot([(-12, 90 * u), (2, 90 * u + 6)], sx, sy, A)
            line(d, c, q, w=2, fill=ROBE_D)
        poly(d, c, cuff, TRIM, outline=INK, w=2)
    _brad(d, c, ex, ey)
    _brad(d, c, sx, sy, 7.5)
    return wx, wy


HX, HY, HR = 180.0, 262.0, 40.0
EYES = ((-16.5, -6.0), (16.5, -6.0))


def texture(res=300, al=8.0, ar=8.0, bl=4.0, br=4.0, grin=0.0, eyes=0.0, ex=0.0, ey=0.0, back=False):
    """res = pixels per metre."""
    key = (int(res), round(al, 1), round(ar, 1), round(bl, 1), round(br, 1), round(grin, 2), round(eyes, 2), round(ex, 2), round(ey, 2), back)
    if key in _T:
        return _T[key]
    if len(_T) > 10:
        _T.clear()
    SSX = 2 if res < 700 else 1
    k = res * SSX / 200.0
    img = Image.new("RGBA", (int(CW * k), int(CH * k)), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    c = Cam(cx=360 - OFF, ss=k)
    # boots
    for s in (-1, 1):
        _piece(d, c, [(180 + s * 8, 612), (180 + s * 42, 612), (180 + s * 42, 654), (180 + s * 62, 668), (180 + s * 60, 676), (180 + s * 8, 676)], (52, 40, 36), back, border=4)
    # the robe: long and narrow
    robe = [(180 - 44, 330), (180 - 26, 312), (180 + 26, 312), (180 + 44, 330), (180 + 50, 440), (180 + 72, 622), (180 - 72, 622), (180 - 50, 440)]
    _piece(d, c, robe, ROBE, back)
    if not back:
        for x0, x1 in ((-30, -46), (-12, -18), (14, 22), (32, 50)):  # engraved folds
            line(d, c, [(180 + x0, 450), (180 + (x0 + x1) / 2 + 2, 520), (180 + x1, 606)], w=2.4, fill=ROBE_D)
        for i in range(9):  # fine engraving on the shadow side
            y = 344 + i * 11
            line(d, c, [(180 + 26, y), (180 + 45, y + 8)], w=1.6, fill=ROBE_D)
            line(d, c, [(180 + 38 + i * .8, 456 + i * 15), (180 + 52 + i * 1.6, 462 + i * 15)], w=1.6, fill=ROBE_D)
        poly(d, c, [(180 - 72, 622), (180 + 72, 622), (180 + 69, 598), (180 - 69, 598)], TRIM, outline=INK, w=2)
        poly(d, c, [(180 - 9, 318), (180 + 9, 318), (180 + 12, 600), (180 - 12, 600)], TRIM, outline=INK, w=2)
        poly(d, c, [(180 - 50, 436), (180 + 50, 436), (180 + 52, 452), (180 - 52, 452)], (120, 84, 46), outline=INK, w=2)  # belt
        circ(d, c, 180, 444, 9, fill=BRASS, w=2)
        for s, dy in ((-1, 0),):  # a bundle of birch twigs printed at his belt
            for i in range(5):
                line(d, c, [(180 - 34, 452), (180 - 46 + i * 5, 520 + (i % 2) * 8)], w=2.4, fill=(150, 112, 70))
    # hood + head
    hood = [(180 - 50, 316), (180 - 57, 262), (180 - 44, 214), (180 - 14, 178), (180 + 6, 172), (180 + 30, 186), (180 + 50, 220), (180 + 57, 264), (180 + 50, 316), (180, 334)]
    _piece(d, c, hood, ROBE, back)
    if not back:
        ell(d, c, HX, HY + 4, HR + 9, HR + 13, fill=TRIM, w=2.2)
        for i in range(26):  # fur trim, engraved
            a = i / 26 * 2 * math.pi
            line(d, c, [(HX + math.cos(a) * (HR + 3), HY + 4 + math.sin(a) * (HR + 6)), (HX + math.cos(a + .08) * (HR + 8), HY + 4 + math.sin(a + .08) * (HR + 12))], w=1.6, fill=(170, 154, 122))
        ell(d, c, HX, HY + 2, HR, HR + 3, fill=FACE, w=2.2)
        for s in (-1, 1):
            circ(d, c, HX + s * 23, HY + 13, 7.5, fill=(226, 158, 138), w=0)  # printed rosy cheeks
            arc(d, c, HX + s * 16.5, HY - 19, 13, 200 if s > 0 else 205, 335 if s < 0 else 340, w=2.6, fill=INK)
            for j in range(3):
                line(d, c, [(HX + s * (27 + j * 3), HY - 2 + j * 5), (HX + s * (33 + j * 2), HY + 2 + j * 5)], w=1.2, fill=(150, 110, 96))
        line(d, c, [(HX - 1, HY - 4), (HX - 4, HY + 9), (HX + 3, HY + 10)], w=2.2, fill=INK)
        # a long thin beard, then the printed smile over it
        poly(d, c, [(HX - 22, HY + 33), (HX - 14, HY + 74), (HX - 5, HY + 112), (HX + 3, HY + 126), (HX + 8, HY + 104), (HX + 15, HY + 72), (HX + 22, HY + 33), (HX, HY + 42)], TRIM, outline=INK, w=2.2)
        for x in (-10, -2, 6):
            line(d, c, [(HX + x, HY + 46), (HX + x * .4, HY + 104)], w=1.5, fill=(160, 146, 118))
        w = 23 + 7 * grin
        dy = 9 + 6 * grin
        pts = [(HX - w + 2 * w * i / 12, HY + 20 - 4 * grin + math.sin(i / 12 * math.pi) * dy) for i in range(13)]
        if grin > .05:
            low = [(x, y + 11 * grin * math.sin(i / 12 * math.pi)) for i, (x, y) in enumerate(pts)]
            poly(d, c, pts + low[::-1], (250, 246, 232), outline=INK, w=2.4)
            for i in range(1, 12):
                line(d, c, [pts[i], low[i]], w=1.4, fill=INK)
        else:
            line(d, c, pts, w=2.8, fill=INK)
        for s in (-1, 1):
            line(d, c, [(HX + s * (w + 3), HY + 14 - 4 * grin), (HX + s * (w - 1), HY + 21 - 4 * grin)], w=2.2, fill=INK)
    _arm(d, c, 180 - 40, 342, al, bl, -1, back)
    _arm(d, c, 180 + 40, 342, ar, br, 1, back)
    # the holes: punched right through
    for (dx, dy) in EYES:
        r = 9.5
        X, Y = c.p(HX + dx, HY + dy)
        R = c.s(r)
        if not back:
            circ(d, c, HX + dx, HY + dy, r + 2.4, fill=INK, w=0)
        d.ellipse([X - R, Y - R * 1.08, X + R, Y + R * 1.08], fill=(0, 0, 0, 0))
        if eyes > 0 and not back:  # someone behind the card
            d.ellipse([X - R, Y - R * 1.08, X + R, Y + R * 1.08], fill=(8, 7, 9, 255))
            h = R * .95 * min(1.0, eyes)
            d.ellipse([X - R * .95, Y - h, X + R * .95, Y + h], fill=(232, 224, 212, 255))
            if eyes > .35:
                ix, iy = X + ex * R * .3, Y + ey * R * .3
                q = R * .5
                d.ellipse([ix - q, iy - min(q, h), ix + q, iy + min(q, h)], fill=(120, 96, 60, 255))
                q = R * .24
                d.ellipse([ix - q, iy - min(q, h), ix + q, iy + min(q, h)], fill=(6, 5, 6, 255))
                q = R * .11
                d.ellipse([ix - R * .2 - q, iy - R * .22 - q, ix - R * .2 + q, iy - R * .22 + q], fill=(255, 255, 255, 255))
    if SSX > 1:
        img = img.resize((img.size[0] // 2, img.size[1] // 2), Image.LANCZOS)
    _T[key] = img
    return img


def _tint(img, m):
    r, g, b, a = img.split()
    r, g, b = (q.point(lambda v, k=k: int(min(255, v * k))) for q, k in zip((r, g, b), m))
    return Image.merge("RGBA", (r, g, b, a))


def _paste_quad(img, sub, dst):
    """RGBA picture into a quad (TL, TR, BR, BL in image pixels), in perspective, keeping its holes."""
    import numpy as np
    w, h = sub.size
    A, B = [], []
    for (X, Y), (u, v) in zip(dst, [(0, 0), (w, 0), (w, h), (0, h)]):
        A.append([X, Y, 1, 0, 0, 0, -u * X, -u * Y]); B.append(u)
        A.append([0, 0, 0, X, Y, 1, -v * X, -v * Y]); B.append(v)
    try:
        a, b, c_, d_, e, f, g, h_ = np.linalg.solve(np.array(A, float), np.array(B, float))
    except np.linalg.LinAlgError:
        return
    xs, ys = [q[0] for q in dst], [q[1] for q in dst]
    x0, y0 = int(max(0, min(xs))), int(max(0, min(ys)))
    x1, y1 = int(min(img.size[0], max(xs) + 1)), int(min(img.size[1], max(ys) + 1))
    if x1 - x0 < 1 or y1 - y0 < 1:
        return
    den = 1 + g * x0 + h_ * y0
    if abs(den) < 1e-9:
        return
    co = [q / den for q in (a, b, c_ + a * x0 + b * y0, d_, e, f + d_ * x0 + e * y0, g, h_)]
    wp = sub.convert("RGBa").transform((x1 - x0, y1 - y0), Image.PERSPECTIVE, co, Image.BILINEAR).convert("RGBA")
    img.paste(wp, (x0, y0), wp)


def pose_kw(S):
    return {k: S[k] for k in ("al", "ar", "bl", "br", "grin", "eyes", "ex", "ey") if k in S}


def sheet(d, c, P, L, S):
    x, y, z = S.get("x", 0.0), S.get("y", 0.0), S.get("z", 2.0)
    ya = math.radians(S.get("yaw", 0.0))
    rx, rz = math.cos(ya), math.sin(ya)      # along the sheet (his left hand -> right on screen when yaw 0)
    fx, fz = math.sin(ya), -math.cos(ya)     # the way he faces
    curl = S.get("curl", 0.0)
    hw = CW / 400.0 * WID
    dep = P.depth(x, y + 1.3, z)
    if dep < .15 and curl <= 0:
        return
    k_ = S.get("k", 1.0)
    front = (P.pos[0] - x) * fx + (P.pos[2] - z) * fz >= 0
    a, b = P.p(x - rx * hw, y + 1.3, z - rz * hw), P.p(x + rx * hw, y + 1.3, z + rz * hw)
    wpx = abs(a[0] - b[0])
    m = L.mul(x, y + 1.4, z) if L else (1, 1, 1)
    Lpx = P.F * .013 / max(.2, dep)
    if S.get("edge") or wpx < Lpx * 2.4:  # edge-on: only the edge of the card
        top = P.p(x, y + 2.53, z)
        bot = P.p(x, y + .03, z)
        line(d, c, [bot, top], w=max(2.2, Lpx * 1.25), fill=(10, 10, 14), round_caps=False)
        return
    res = max(200, min(1500, int(P.F / max(.3, dep if curl <= 0 else .6) * c.z * c.ss * 1.1)))
    res = int(math.ceil(res / 100.0) * 100)
    tex = texture(res, back=not front, **pose_kw(S))
    if not front:
        pass
    _o = []

    def other():
        if not _o:
            _o.append(texture(res, back=front, **pose_kw(S)))
        return _o[0]
    n = 1 if curl <= 0 else 26
    # integrate the page: every strip leans a little more than the one under it
    H = CH / 200.0
    y_feet = FEET / 200.0
    strips = []
    h, py, pf = 0.0, 0.0, 0.0
    base = (CH - FEET) / 200.0
    if n == 1:
        q = [(x - rx * hw, y + y_feet, z - rz * hw), (x + rx * hw, y + y_feet, z + rz * hw), (x + rx * hw, y - base, z + rz * hw), (x - rx * hw, y - base, z - rz * hw)]
        strips.append((dep, q, 0, tex.size[1], 0.0))
    else:
        step = y_feet / n
        prev = (0.0, 0.0)
        for i in range(n):
            u = (i + .5) / n
            th = math.radians(100) * curl * u ** S.get("cexp", 1.25)
            nx = (prev[0] + math.cos(th) * step, prev[1] + math.sin(th) * step)
            q = [(x + sx * rx * hw + fx * q_[1], y + q_[0], z + sx * rz * hw + fz * q_[1]) for sx, q_ in ((-1, nx), (1, nx), (1, prev), (-1, prev))]
            v1 = FEET / CH * tex.size[1] * (1 - i / n)
            v0 = FEET / CH * tex.size[1] * (1 - (i + 1) / n)
            strips.append((P.depth(*[sum(w[j] for w in q) / 4 for j in range(3)]), q, v0, v1, th))
            prev = nx
        tex2 = tex
    for dp, q, v0, v1, th in sorted(strips, key=lambda s: -s[0]):
        if any(P.depth(*w) < .07 for w in q):
            continue
        if "split" in S and n > 1:  # only the part behind / in front of somebody standing at that z
            zm = (q[0][2] + q[2][2]) / 2
            if (zm > S["split"]) != bool(S.get("over")):
                continue
        side = front
        if n > 1:  # a bent page can show us both of its sides
            m_ = [sum(w[j] for w in q) / 4 for j in range(3)]
            nf, nu = math.cos(th), -math.sin(th)
            side = (P.pos[0] - m_[0]) * fx * nf + (P.pos[1] - m_[1]) * nu + (P.pos[2] - m_[2]) * fz * nf >= 0
        src = tex if side == front else other()
        part = src if n == 1 else src.crop((0, max(0, int(v0) - 1), tex.size[0], min(tex.size[1], int(v1) + 1)))
        kk = k_ * (1 - .45 * min(1.0, th / 1.6))
        part = _tint(part, tuple(w * kk for w in m))
        dst = [c.p(*P.p(*w)) for w in q]
        if side and dst[0][0] > dst[1][0]:  # facing the camera the picture must read left to right
            part = part.transpose(Image.FLIP_LEFT_RIGHT)
            dst = [dst[1], dst[0], dst[3], dst[2]]
        _paste_quad(d._image, part, dst)


def flat(d, c, P, L, F):
    """He slides over the floor on his face, finger tips first, out from under the door in the wall x = x0."""
    x0, head, z, hw = F.get("x0", -2.2), F.get("head", -2.2), F.get("z", 1.45), F.get("wide", .42)
    if head <= x0 + .01:
        return
    tex = texture(500, al=172, ar=172, bl=178, br=178)
    top = .30  # metres of empty canvas above his finger tips
    n = 10
    length = FEET / 200.0 - top
    vis = min(length, head - x0)
    y = .012
    yy = lambda s: y + .02 * max(0.0, math.sin((s * 3.0 - F.get("wave", 0.0)) * math.pi)) * F.get("ripple", 1.0)
    crop0 = (.5 - hw / (CW / 200.0 * WID)) * tex.size[0]
    tex = tex.crop((int(crop0), 0, int(tex.size[0] - crop0), tex.size[1]))
    for i in range(n):
        a, b = vis * i / n, vis * (i + 1) / n
        q = [(head - a, yy(a), z - hw), (head - a, yy(a), z + hw), (head - b, yy(b), z + hw), (head - b, yy(b), z - hw)]
        v0, v1 = (top + a) / 3.5 * tex.size[1], (top + b) / 3.5 * tex.size[1]
        if any(P.depth(*w) < .08 for w in q):
            continue
        part = tex.crop((0, int(v0), tex.size[0], int(v1) + 1))
        m = L.mul(head - (a + b) / 2, .3, z)
        part = _tint(part, tuple(w * F.get("k", 1.0) for w in m))
        _paste_quad(d._image, part, [c.p(*P.p(*w)) for w in q])


def paper_arm(d, c, x0, y0, ex, ey, x1, y1, w0, w1):
    """His arm of card coming out of a small opening towards the lens: upper arm from the pin (x0, y0) to the elbow (ex, ey), forearm
    to the wrist (x1, y1) and a big open hand; w0 / w1 = half widths at the shoulder and at the wrist."""
    wm = (w0 + w1) / 2

    def strip(ax, ay, bx, by, wa, wb):
        an = math.atan2(by - ay, bx - ax)
        nx, ny = -math.sin(an), math.cos(an)
        ux, uy = math.cos(an), math.sin(an)
        return [(ax + nx * wa - ux * wa * .5, ay + ny * wa - uy * wa * .5), (bx + nx * wb + ux * wb * .4, by + ny * wb + uy * wb * .4),
                (bx - nx * wb + ux * wb * .4, by - ny * wb + uy * wb * .4), (ax - nx * wa - ux * wa * .5, ay - ny * wa - uy * wa * .5)]
    bd = max(.6, w1 * .2)
    _piece(d, c, strip(x0, y0, ex, ey, w0, wm), ROBE, border=bd, w=1.6)
    ang = math.atan2(y1 - ey, x1 - ex)
    s = w1 / 20.0
    a = ang - math.pi / 2
    fingers = [(-14, -6), (-22, 18), (-52, 34), (-52, 46), (-22, 44), (-36, 88), (-25, 93), (-7, 48), (-4, 104), (8, 104), (11, 47),
               (34, 90), (43, 82), (24, 36), (44, 44), (48, 33), (20, 6), (14, -6)]
    hand = _rot([(fx * s, fy * s) for fx, fy in fingers], x1, y1, a)
    _piece(d, c, hand, FACE, border=max(.5, 4.0 * s), w=1.6)
    for (u, v), (p, q) in (((-14, 40), (-26, 72)), ((1, 44), (2, 86)), ((16, 42), (32, 74))):  # engraved lines on the fingers
        line(d, c, _rot([(u * s, v * s), (p * s, q * s)], x1, y1, a), w=max(.5, 1.6 * s), fill=(176, 138, 116))
    _piece(d, c, strip(ex, ey, x1, y1, wm, w1), ROBE, border=bd, w=1.6)
    cuff = _rot([(-25 * s, -20 * s), (25 * s, -20 * s), (25 * s, 4 * s), (-25 * s, 4 * s)], x1, y1, a)
    poly(d, c, cuff, TRIM, w=1.6)
    _brad(d, c, ex, ey, wm * .3)
