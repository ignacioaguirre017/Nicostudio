"""Characters for ep018 'Ready or Not' (the play center after closing).

kid      the thing in the tubes: a very tall, thin, pale body with a child's face blown up too big (huge glossy black eyes,
         a wide baby-toothed smile, pink cheeks) and a crumpled paper party hat. (x, y) = its feet; it stands 2.6 m tall.
         mode "stand" | "face" (only the face, pressed to a bubble window: squash 0..1) | "hand" (one hand flat on glass)
         | "crawl" (side view on all fours inside a tube, dark) ;  cover 0..1 its hands over its eyes ; peek 0..1 the fingers
         over one eye part ; lunge 0..1 its hands come at the lens and grip the edges of the picture ; balls 0..1 balls roll
         off its head as it rises out of the pit
nico_crawl  Nico on hands and knees in a tube, seen from in front (his phone lights his face)
pov_crawl   first person in the tube: his two hands on the floor, crawling (rate), the phone in his right hand
"""
import math
from .draw import OUT, W, H, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow
from .characters import NICO, SKIN
from . import characters as ch

KID = (232, 226, 222)
KID_D = (176, 170, 172)
CHEEK = (240, 150, 160)
HAT = [(70, 170, 230), (250, 210, 70)]
HOOD, HOOD_D = NICO["top"], NICO["top_d"]
HAIR = NICO["hair"]


def _limb(d, c, pts, w, col, ow=4):
    line(d, c, pts, w=w + ow, fill=OUT)
    line(d, c, pts, w=w, fill=col)


def hand(d, c, x, y, s, ang=-90.0, col=KID, spread=1.0, curl=0.0, flat=1.0, ln=1.0):
    """A long five-fingered hand: palm at (x, y), fingers along ang (degrees). flat < 1 foreshortens it."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    vx, vy = -uy, ux
    pr = 26 * s
    ell_pts = [(x + (math.cos(q) * pr * .85) * vx + (math.sin(q) * pr * flat) * ux, y + (math.cos(q) * pr * .85) * vy + (math.sin(q) * pr * flat) * uy)
               for q in [i * math.pi / 10 for i in range(20)]]
    poly(d, c, ell_pts, col, w=3 * s)
    for j in range(5):
        off = (j - 2) * .3 * spread
        if j == 0:  # the thumb, low on the side
            bx, by = x + vx * -pr * .8 - ux * pr * .1, y + vy * -pr * .8 - uy * pr * .1
            fa = a - 1.1 * spread
            L_ = 44 * s * ln
        else:
            off = (j - 2.5) * .26 * spread
            bx, by = x + vx * off * pr * 2 + ux * pr * .7 * flat, y + vy * off * pr * 2 + uy * pr * .7 * flat
            fa = a + off * .5
            L_ = (70 if j in (2, 3) else 60) * s * ln
        m = (bx + math.cos(fa) * L_ * .55 * flat, by + math.sin(fa) * L_ * .55 * flat)
        fb = fa + curl * (1 if j else -1)
        tip = (m[0] + math.cos(fb) * L_ * .45 * flat, m[1] + math.sin(fb) * L_ * .45 * flat)
        _limb(d, c, [(bx, by), m, tip], 13 * s, col, ow=4 * s)
        circ(d, c, tip[0], tip[1], 5.5 * s, fill=shade(col, .93), w=1.5 * s)


def _hat(d, c, hx, hy, r, crush=0.0, tilt=12.0):
    """The paper party hat: a striped cone with a pom-pom, bent over when it is crushed against a tube."""
    a = math.radians(-90 + tilt + 50 * crush)
    base = (hx + math.sin(math.radians(tilt)) * r * .7, hy - r * .78)
    h = r * (1.25 - .45 * crush)
    tip = (base[0] + math.cos(a) * h, base[1] + math.sin(a) * h)
    vx, vy = -math.sin(a), math.cos(a)
    bw = r * .42
    pts = [(base[0] + vx * bw, base[1] + vy * bw), tip, (base[0] - vx * bw, base[1] - vy * bw)]
    poly(d, c, pts, HAT[0], w=3)
    for k in (.3, .58):  # stripes
        p0 = (pts[0][0] + (tip[0] - pts[0][0]) * k, pts[0][1] + (tip[1] - pts[0][1]) * k)
        p1 = (pts[2][0] + (tip[0] - pts[2][0]) * k, pts[2][1] + (tip[1] - pts[2][1]) * k)
        q0 = (pts[0][0] + (tip[0] - pts[0][0]) * (k + .14), pts[0][1] + (tip[1] - pts[0][1]) * (k + .14))
        q1 = (pts[2][0] + (tip[0] - pts[2][0]) * (k + .14), pts[2][1] + (tip[1] - pts[2][1]) * (k + .14))
        poly(d, c, [p0, q0, q1, p1], HAT[1], w=0)
    poly(d, c, pts, None, w=3)
    circ(d, c, tip[0], tip[1], r * .13, fill=(240, 90, 120), w=2.5)


def face(d, c, hx, hy, r, t=0.0, squash=0.0, grin=1.0, look=0.0, looky=0.0, blink=0.0, hat=1.0, crush=0.0, tilt=0.0, open_=0.0, eye_k=1.0):
    """The face: a child's face at the wrong size. r = head radius in px. squash 0..1 = pressed flat against glass."""
    sx_, sy_ = 1 + .16 * squash, 1 - .1 * squash
    rx, ry = r * sx_, r * 1.06 * sy_
    ell(d, c, hx, hy, rx, ry, fill=KID, w=4)
    ell(d, c, hx + rx * .08, hy + ry * .12, rx * .9, ry * .86, fill=shade(KID, .985), w=0)
    if squash > 0:  # flattened where it presses on the dome: a paler disc
        ell(d, c, hx, hy + ry * .05, rx * .62 * squash + 1, ry * .58 * squash + 1, fill=shade(KID, 1.04), w=0)
    ell(d, c, hx, hy, rx, ry, fill=None, w=4)
    for sx in (-1, 1):  # pink cheeks
        glow(d, c, circle=(hx + sx * rx * .55, hy + ry * .3, r * .17), col=CHEEK, alpha=.55, blur=r * .06)
    ey = hy - ry * .05
    for sx in (-1, 1):  # huge glossy black eyes
        ex = hx + sx * rx * .36
        erx, ery = r * .2 * eye_k, r * .25 * eye_k * (1 - blink)
        if ery < 1.5:
            arc(d, c, ex, ey, erx, 200, 340, w=4)
            continue
        ell(d, c, ex, ey + ery * .12, erx * 1.18, ery * 1.12, fill=shade(KID, .86), w=0)
        ell(d, c, ex, ey, erx, ery * (1.06 if sx > 0 else 1.0), fill=(14, 12, 18), w=3)
        if open_ < .9:  # the shine goes out of its eyes when it opens its mouth
            g = 1 - open_
            circ(d, c, ex - erx * .3 + look * erx * .25, ey - ery * .38 + looky * ery * .2, erx * .26 * g, fill=(250, 250, 255), w=0)
            circ(d, c, ex + erx * .25 + look * erx * .25, ey + ery * .2, erx * .1 * g, fill=(200, 200, 220), w=0)
    circ(d, c, hx, hy + ry * .2, r * .045, fill=shade(KID, .7), w=0)
    # the smile: too wide, little square baby teeth
    my = hy + ry * .42
    w_ = rx * (.56 + .3 * grin)
    hgt = r * (.08 + .16 * grin + .22 * open_)
    up_c = r * .16 * grin  # the corners curl up towards the eyes
    top = [(hx - w_, my - up_c)] + [(hx - w_ + 2 * w_ * i / 10, my - up_c * (1 - math.sin(math.pi * i / 10)) + r * .03 * math.sin(math.pi * i / 10)) for i in range(1, 10)] + [(hx + w_, my - up_c)]
    bot = [(hx + w_ - 2 * w_ * i / 12, my - up_c * (1 - math.sin(math.pi * i / 12)) + hgt * math.sin(math.pi * i / 12) + r * .03) for i in range(1, 12)]
    poly(d, c, top + bot, (60, 20, 30), w=3.5)
    if open_ > .05:  # deeper in, the throat, and more little teeth down there
        ell(d, c, hx, my + hgt * .45, w_ * .45 * open_, hgt * .38, fill=(18, 6, 10), w=0)
        for i in range(7):
            u = (i + .5) / 7
            tx = hx - w_ * .45 + w_ * .9 * u
            ty = my + hgt * (.78 - .12 * math.sin(math.pi * u))
            poly(d, c, [(tx - r * .03, ty), (tx + r * .03, ty), (tx, ty - r * .07 * open_)], (236, 232, 220), w=1.2)
    n = 12
    for i in range(2, n - 1):
        u = i / n
        tx = hx - w_ + 2 * w_ * u
        ty = my - up_c * (1 - math.sin(math.pi * u)) + r * .03 * math.sin(math.pi * u)
        th = r * .075
        rect(d, c, tx - w_ / n * .4, ty - r * .01, tx + w_ / n * .4, ty + th, fill=(250, 248, 240), w=1.4)
    for sx in (-1, 1):  # creases at the corners
        line(d, c, [(hx + sx * w_ * 1.02, my - up_c - r * .02), (hx + sx * w_ * 1.1, my - up_c - r * .12)], w=2.5)
    if hat > 0:
        _hat(d, c, hx, hy, r, crush=crush, tilt=12 + tilt)


def _ball(d, c, x, y, r, col):
    circ(d, c, x, y, r, fill=col, w=max(1.2, r * .1))
    circ(d, c, x - r * .3, y - r * .35, r * .28, fill=shade(col, 1.25), w=0)


BALLS = [(230, 60, 60), (250, 200, 50), (60, 130, 230), (80, 190, 100)]


def kid(d, c, x, y, t=0.0, s=1.0, mode="stand", squash=0.0, grin=1.0, look=0.0, looky=0.0, blink=0.0, crush=0.0, cover=0.0,
        peek=0.0, lunge=0.0, balls=0.0, tilt=0.0, open_=0.0, walk=0.0, ang=-90.0, dark=0.0, hat=1.0, flip=1, wave=0.0, **kw):
    if mode == "face":
        face(d, c, x, y, 120 * s, t, squash=squash, grin=grin, look=look, looky=looky, blink=blink, crush=crush, tilt=tilt, open_=open_)
        return
    if mode == "hand":  # a hand flat on the glass, sliding side to side (waving)
        hand(d, c, x + math.sin(t * 2.6) * 30 * s * wave, y, 1.6 * s, ang=ang + math.sin(t * 2.6) * 8 * wave, spread=1.0, flat=1.0, ln=1.45)
        return
    if mode == "crawl_front":  # coming at the camera down a tube on all fours, in step with whoever it copies
        ph = t * 4.2 * walk
        hy = y - 165 * s
        ell(d, c, x, y - 80 * s, 80 * s, 46 * s, fill=KID_D, w=3 * s)
        for i, sx in enumerate((-1, 1)):
            q = ph + i * math.pi
            fw = (math.sin(q) + 1) / 2
            lift = max(0.0, math.cos(q)) * 18 * s * walk
            sh = (x + sx * 64 * s, y - 100 * s)
            el = (x + sx * 118 * s, y - 70 * s)
            hd = (x + sx * 92 * s, y - 4 * s + fw * 26 * s - lift)
            _limb(d, c, [sh, el, hd], 22 * s, KID, ow=4 * s)
            hand(d, c, hd[0], hd[1] + 6 * s, .62 * s, ang=90 - sx * 20, spread=.9, flat=.55)
        face(d, c, x, hy, 78 * s, t, grin=grin, look=look, looky=looky, blink=blink, crush=1.0, tilt=-30)
        return
    if mode == "crawl":  # in profile on all fours, too long for the tube: only its shape (it is dark in there)
        col = mix((40, 34, 44), KID, 1 - dark)
        ph = t * 5.0 * walk
        if kw.get("face", flip) < 0:  # mirrored: crawling to the left of the picture
            from .draw import Cam
            img = d._image
            from PIL import Image as _I, ImageDraw as _D
            layer = _I.new("RGBA", img.size, (0, 0, 0, 0))
            ld = _D.Draw(layer)
            X = c.p(x, y)[0]
            c2 = Cam(c.z, c.cx, c.cy, 0, 0, c.ss)
            c2.sx, c2.sy = c.sx, c.sy
            kid(ld, c2, x, y, t, s, mode="crawl", walk=walk, dark=dark, flip=1)
            layer = layer.transpose(_I.FLIP_LEFT_RIGHT)
            off = int(2 * X - img.size[0])
            img.paste(layer, (off, 0), layer)
            return
        body = [(x - 150 * s, y - 70 * s), (x + 120 * s, y - 80 * s)]
        _limb(d, c, body, 54 * s, col, ow=0)
        for i, bx in enumerate((x - 120 * s, x + 95 * s)):
            for k in (0, 1):
                q = ph + i * math.pi + k * math.pi
                fx = bx + math.sin(q) * 40 * s
                fy = y - max(0.0, math.cos(q)) * 12 * s
                _limb(d, c, [(bx, y - 70 * s), (bx + (fx - bx) * .5 + 18 * s, y - 34 * s), (fx, fy)], 15 * s, shade(col, .85 if k else 1.0), ow=0)
        circ(d, c, x + 170 * s, y - 92 * s, 52 * s, fill=col, w=0)
        cone = [(x + 140 * s, y - 128 * s), (x + 218 * s, y - 170 * s), (x + 190 * s, y - 116 * s)]
        poly(d, c, cone, mix((40, 34, 44), HAT[0], 1 - dark), w=0)
        return
    # stand: head high on a thin body; (x, y) at the feet
    hy = y - 470 * s
    shy = hy + 120 * s
    hipy = shy + 150 * s
    for sx in (-1, 1):  # legs (hidden in the balls when it rises from the pit)
        _limb(d, c, [(x + sx * 20 * s, hipy), (x + sx * 34 * s, (hipy + y) / 2), (x + sx * 24 * s, y)], 22 * s, KID_D)
    poly(d, c, [(x - 58 * s, shy), (x + 58 * s, shy), (x + 34 * s, hipy), (x - 34 * s, hipy)], KID, w=4 * s)
    for i in range(4):
        arc(d, c, x, shy + (26 + i * 22) * s, 34 * s, 200, 340, w=2.5 * s, fill=KID_D)
    _limb(d, c, [(x, hy + 90 * s), (x, shy + 4 * s)], 22 * s, KID)
    r = 84 * s
    hx = x + math.sin(math.radians(tilt)) * 20 * s
    # arms: hanging / over the eyes / at the lens
    fingers, palms = [], []
    for sx in (-1, 1):
        sh = (x + sx * 58 * s, shy + 10 * s)
        if lunge > 0:  # at the camera: the hands go past the edges of the picture and the long fingers curl back in over it
            tgt = ((-120 if sx < 0 else W + 120), 600 + sx * 60)
            hd0 = (sh[0] + sx * 40 * s, sh[1] + 250 * s)
            hd = (hd0[0] + (tgt[0] - hd0[0]) * lunge, hd0[1] + (tgt[1] - hd0[1]) * lunge)
            el = ((sh[0] + hd[0]) / 2 + sx * 30 * s * (1 - lunge), (sh[1] + hd[1]) / 2 + 60 * s * (1 - lunge))
            wd = 22 * s + (86 - 22 * s) * lunge
            _limb(d, c, [sh, el, hd], wd, KID, ow=5)
            u = max(0.0, (lunge - .5) / .5)
            if u <= 0:
                hand(d, c, hd[0], hd[1], s * (1 + 2 * lunge), ang=math.degrees(math.atan2(hd[1] - el[1], hd[0] - el[0])), spread=.9)
            if u > 0:
                palms.append((hd[0] - sx * 40 * u, hd[1] - 20))
            for j in range(4 if u > 0 else 0):  # four long fingers over the edge, pointing inwards (drawn last)
                fy = hd[1] - 130 + j * 70
                base = (hd[0] - sx * 60 * u, fy)
                L_ = (210 + 50 * (j in (1, 2)) - 70 * (j == 4)) * u
                mid = (base[0] - sx * L_ * .58, fy + (j - 2) * 10)
                tip = (base[0] - sx * L_, fy + (j - 2) * 22 + 26 * u)
                fingers.append((base, mid, tip))
            continue
        k = cover
        hd0 = (sh[0] + sx * 30 * s, sh[1] + 250 * s)
        eye = (hx + sx * r * .36, hy - r * .05)
        hd_c = (eye[0] + sx * r * .1, eye[1] + r * .5)
        hd = (hd0[0] + (hd_c[0] - hd0[0]) * k, hd0[1] + (hd_c[1] - hd0[1]) * k)
        el = (sh[0] + sx * (40 + 50 * k) * s, sh[1] + (120 - 40 * k) * s)
        _limb(d, c, [sh, el, hd], 22 * s, KID)
    face(d, c, hx, hy, r, t, grin=grin, look=look, looky=looky, blink=blink, tilt=tilt, open_=open_, crush=crush, hat=hat)
    for px_, py_ in palms:
        circ(d, c, px_, py_, 160, fill=KID, w=5)
    for base, mid, tip in fingers:
        _limb(d, c, [base, mid, tip], 40, KID, ow=6)
        circ(d, c, tip[0], tip[1], 13, fill=shade(KID, .9), w=3)
        line(d, c, [(mid[0] - 12, mid[1] - 10), (mid[0] + 12, mid[1] - 10)], w=3, fill=KID_D)
    if cover > 0 and lunge <= 0:  # the hands over its eyes; one set of fingers parts to peek
        for sx in (-1, 1):
            k = cover
            eye = (hx + sx * r * .36, hy - r * .05)
            sh = (x + sx * 58 * s, shy + 10 * s)
            hd0 = (sh[0] + sx * 30 * s, sh[1] + 250 * s)
            hd_c = (eye[0] + sx * r * .1, eye[1] + r * .5)
            hd = (hd0[0] + (hd_c[0] - hd0[0]) * k, hd0[1] + (hd_c[1] - hd0[1]) * k)
            sp = .55 + (1.1 * peek if sx > 0 else 0.0)
            hand(d, c, hd[0] - sx * 6 * s, hd[1] + 10 * s, 1.15 * s, ang=-90 + sx * 8, spread=sp, ln=.82)
    if balls > 0:  # balls that were on its head roll off to the sides
        for i, (ox, col) in enumerate(((-.5, BALLS[0]), (.1, BALLS[1]), (.55, BALLS[2]), (-.15, BALLS[3]))):
            u = min(1.0, balls * (1.2 + .3 * i))
            if u >= 1.0:  # back down among the other balls
                continue
            bx = hx + ox * r + (1 if ox >= 0 else -1) * u * r * 1.3
            by = hy - r * 1.0 + u * u * (r + 560 * s) - math.sin(u * math.pi) * r * .3  # they drop back into the pit
            _ball(d, c, bx, by, 22 * s, col)


def nico_crawl(d, c, x, y, t=0.0, s=1.0, rate=1.0, look=0.0, eyes="afraid", phone=True, shiver=False, **_):
    """Nico on hands and knees coming at the camera down a tube. (x, y) = the floor under his chest."""
    jit = math.sin(t * 55) * 2 * s if shiver else 0.0
    ph = t * 4.2 * rate
    hy = y - 150 * s
    hx = x + jit
    # body behind, foreshortened
    ell(d, c, x, y - 70 * s, 70 * s, 44 * s, fill=HOOD_D, w=3 * s)
    poly(d, c, [(x - 66 * s, y - 104 * s), (x + 66 * s, y - 104 * s), (x + 58 * s, y - 50 * s), (x - 58 * s, y - 50 * s)], HOOD, w=3 * s)
    # arms: alternate reaching forward (down toward the camera)
    for i, sx in enumerate((-1, 1)):
        q = ph + i * math.pi
        fw = (math.sin(q) + 1) / 2
        lift = max(0.0, math.cos(q)) * 18 * s
        sh = (x + sx * 58 * s, y - 92 * s)
        hd = (x + sx * 64 * s, y - 2 * s + fw * 26 * s - lift)
        _limb(d, c, [sh, hd], 26 * s, HOOD, ow=4 * s)
        if phone and sx > 0:
            rrect(d, c, hd[0] - 18 * s, hd[1] - 30 * s, hd[0] + 18 * s, hd[1] + 8 * s, 5 * s, fill=(30, 30, 36), w=2.5 * s)
            glow(d, c, circle=(hd[0], hd[1] - 30 * s, 60 * s), col=(255, 250, 230), alpha=.45, blur=20 * s)
        circ(d, c, hd[0], hd[1], 13 * s, fill=SKIN, w=3 * s)
    ch._head(d, c, hx, hy, 58 * s, s, 1, 0, look, eyes, "flat", NICO, t)


def pov_crawl(d, c, x=360, y=1280, t=0.0, s=1.0, rate=1.0, k=1.0, phone=True, shake=0.0, **_):
    """First person, crawling: his sleeves come in from the bottom corners, the hands land on the floor of the tube one
    after the other; the right one holds the phone with its light on."""
    ph = t * 4.2 * rate
    for i, sx in enumerate((-1, 1)):
        q = ph + i * math.pi
        fw = (math.sin(q) + 1) / 2
        lift = max(0.0, math.cos(q)) * 40 * s
        base = (x + sx * 330 * s, y + 60 * s)
        hd = (x + sx * (150 - 20 * fw) * s, y - (300 + 140 * fw) * s - lift + math.sin(t * 40) * shake * 6)
        _limb(d, c, [base, hd], 110 * s, HOOD, ow=6)
        line(d, c, [(hd[0] - sx * 50 * s, hd[1] + 40 * s), (hd[0] + sx * 40 * s, hd[1] + 50 * s)], w=6 * s, fill=HOOD_D)
        if phone and sx > 0:
            rrect(d, c, hd[0] - 40 * s, hd[1] - 120 * s, hd[0] + 40 * s, hd[1] + 10 * s, 12 * s, fill=(30, 30, 36), w=4 * s)
            circ(d, c, hd[0] + 18 * s, hd[1] - 98 * s, 9 * s, fill=(255, 250, 230), w=2)
            # fingers wrapped round the phone, the thumb on its side
            for j in range(4):
                fy = hd[1] - 70 * s + j * 22 * s
                _limb(d, c, [(hd[0] + 36 * s, fy), (hd[0] + 52 * s, fy + 6 * s)], 16 * s, SKIN, ow=4)
            poly(d, c, [(hd[0] - 52 * s, hd[1] - 20 * s), (hd[0] + 50 * s, hd[1] - 20 * s), (hd[0] + 44 * s, hd[1] + 40 * s), (hd[0] - 46 * s, hd[1] + 40 * s)], SKIN, w=4)
            _limb(d, c, [(hd[0] - 44 * s, hd[1] - 10 * s), (hd[0] - 54 * s, hd[1] - 70 * s)], 18 * s, SKIN, ow=4)
        else:  # flat hand on the floor, fingers forward
            poly(d, c, [(hd[0] - 54 * s, hd[1] + 30 * s), (hd[0] + 54 * s, hd[1] + 30 * s), (hd[0] + 50 * s, hd[1] - 30 * s), (hd[0] - 48 * s, hd[1] - 30 * s)], SKIN, w=4)
            for j in range(4):
                fx = hd[0] - 36 * s + j * 24 * s
                _limb(d, c, [(fx, hd[1] - 26 * s), (fx + (j - 1.5) * 4 * s, hd[1] - 78 * s)], 18 * s, SKIN, ow=4)
            _limb(d, c, [(hd[0] - sx * 50 * s, hd[1] + 10 * s), (hd[0] - sx * 86 * s, hd[1] - 22 * s)], 18 * s, SKIN, ow=4)


def nico_peek(d, c, x, y, t=0.0, s=1.0, hand_k=0.0, hand_side=1, eyes="afraid", look=0.0, mouth="flat", shiver=True, **_):
    """Nico's head and shoulders at a round window, one hand coming up and pressing flat on the glass.
    (x, y) = the centre of his face."""
    jit = math.sin(t * 55) * 1.6 * s if shiver else 0.0
    hx, hy = x + jit, y
    poly(d, c, [(hx - 110 * s, hy + 150 * s), (hx - 60 * s, hy + 74 * s), (hx + 60 * s, hy + 74 * s), (hx + 110 * s, hy + 150 * s),
                (hx + 130 * s, hy + 260 * s), (hx - 130 * s, hy + 260 * s)], HOOD, w=3 * s)
    line(d, c, [(hx, hy + 50 * s), (hx, hy + 76 * s)], w=18 * s, fill=SKIN)
    ch._head(d, c, hx, hy, 58 * s, s, 1, 0, look, eyes, mouth, NICO, t)
    if hand_k > 0:
        sx = hand_side
        base = (hx + sx * 110 * s, hy + 260 * s)
        pos = (hx + sx * (110 - 10 * hand_k) * s, hy + (260 - 250 * hand_k) * s)
        _limb(d, c, [base, (pos[0], pos[1] + 40 * s)], 40 * s, HOOD, ow=4 * s)
        # the palm pressed flat on the glass, fingers spread
        poly(d, c, [(pos[0] - 34 * s, pos[1] + 30 * s), (pos[0] + 34 * s, pos[1] + 30 * s), (pos[0] + 30 * s, pos[1] - 26 * s), (pos[0] - 30 * s, pos[1] - 26 * s)], SKIN, w=3 * s)
        for j in range(4):
            fx = pos[0] - 24 * s + j * 16 * s
            _limb(d, c, [(fx, pos[1] - 22 * s), (fx + (j - 1.5) * 5 * s, pos[1] - 66 * s)], 13 * s, SKIN, ow=3 * s)
        _limb(d, c, [(pos[0] - sx * 32 * s, pos[1] + 10 * s), (pos[0] - sx * 60 * s, pos[1] - 20 * s)], 13 * s, SKIN, ow=3 * s)


def pov_press(d, c, x, y, t=0.0, s=1.0, k=1.0, side=1, col=SKIN, sleeve=None, **_):
    """First person: his own hand comes up from the bottom of the picture and presses flat on the glass in front of him
    (we see the back of the hand, fingers spread). (x, y) = where the palm ends up; k 0..1 = how far it has come up."""
    sleeve = sleeve or HOOD
    y0 = H + 260 * s
    hy = y0 + (y - y0) * k
    hx = x + side * 40 * s * (1 - k)
    base = (x + side * 120 * s, H + 300 * s)
    _limb(d, c, [base, (hx + side * 10 * s, hy + 110 * s)], 120 * s, sleeve, ow=6)
    line(d, c, [(hx - 50 * s, hy + 120 * s), (hx + 60 * s, hy + 110 * s)], w=6 * s, fill=HOOD_D)
    poly(d, c, [(hx - 58 * s, hy + 70 * s), (hx + 58 * s, hy + 70 * s), (hx + 52 * s, hy - 40 * s), (hx - 50 * s, hy - 40 * s)], col, w=4 * s)
    for j in range(4):
        fx = hx - 40 * s + j * 27 * s
        _limb(d, c, [(fx, hy - 36 * s), (fx + (j - 1.5) * 9 * s, hy - (100 + 12 * (j in (1, 2))) * s)], 22 * s, col, ow=4 * s)
        circ(d, c, fx + (j - 1.5) * 9 * s, hy - (100 + 12 * (j in (1, 2))) * s + 4 * s, 5 * s, fill=shade(col, .92), w=0)
    _limb(d, c, [(hx - side * 54 * s, hy + 30 * s), (hx - side * 100 * s, hy - 20 * s)], 22 * s, col, ow=4 * s)
    for j in range(3):  # knuckle lines
        line(d, c, [(hx - 30 * s + j * 27 * s, hy - 30 * s), (hx - 22 * s + j * 27 * s, hy - 26 * s)], w=2.5 * s, fill=shade(col, .8))


ACTORS = {"funkid": kid, "nico_peek": nico_peek, "pov_press": pov_press, "nico_crawl": nico_crawl, "pov_crawl": pov_crawl}
