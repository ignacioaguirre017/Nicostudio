"""Characters of ep016 'Two Divers': the copper-helmet diver (alive, limp, hanging like a puppet or an empty suit that
collapses), Nico bewitched by the little light, and the thing in the deep tank (its eye and its mouth)."""
import math
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, ease, lerp, rotated
from . import characters as ch, props

CANVAS = (176, 158, 112)
CANVAS_D = (138, 120, 82)
BRASS = (206, 142, 62)
BRASS_D = (150, 94, 40)
BRASS_L = (246, 204, 120)
GLOVE = (92, 62, 44)
BOOT = (66, 62, 66)
GLASS = (14, 24, 34)
SKIN = (250, 250, 250)
HOOD = (226, 98, 42)


def _elbow(a, b, l1, l2, side):
    """Two-bone arm: where the elbow goes (bent outwards to `side`)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    D = max(1e-3, math.hypot(dx, dy))
    if D >= (l1 + l2) * .999:
        return (a[0] + dx * l1 / (l1 + l2), a[1] + dy * l1 / (l1 + l2))
    k = (l1 * l1 - l2 * l2 + D * D) / (2 * D)
    h = math.sqrt(max(0.0, l1 * l1 - k * k))
    m = (a[0] + dx * k / D, a[1] + dy * k / D)
    n1, n2 = (m[0] - dy / D * h, m[1] + dx / D * h), (m[0] + dy / D * h, m[1] - dx / D * h)
    return max((n1, n2), key=lambda q: q[0] * side + q[1] * .25)


def _tube(d, c, pts, w, col, s):
    line(d, c, pts, w=(w + 6) * s, fill=OUT)
    line(d, c, pts, w=w * s, fill=col)


def _glove(d, c, x, y, s, ang, fist=0.0, side=1):
    """A heavy three-finger diving glove; ang = direction of the fingers (degrees, 0 right, 90 down)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    ln = lerp(30, 13, fist)
    segs = [(P(6, v), P(8 + ln * k, v * 1.25)) for v, k in ((-10, .9), (0, 1.0), (10, .9))]
    th = (P(0, side * 10), P(8 + 8 * (1 - fist), side * (24 - 6 * fist)))
    for wd, col in ((18, OUT), (12.5, GLOVE)):
        for a, b in segs + [th]:
            line(d, c, [a, b], w=wd * s, fill=col)
    circ(d, c, x, y, 15 * s, fill=GLOVE, w=0)
    for v in (-5, 5):
        line(d, c, [P(10, v), P(8 + ln * .7, v * 1.2)], w=2 * s, fill=shade(GLOVE, .6))


def _knuckles(d, c, x, y, s, z, side):
    """A fist against the glass, seen from the front (from our side of the window). z 0..1 = pressed on the glass."""
    q = s * (1.05 + .42 * z)
    for wd, col in ((6, OUT), (0, GLOVE)):
        rr = 27 * q + wd * .5 * s
        ell(d, c, x, y + 3 * q, rr, rr * .86, fill=col, w=0)
        for i in range(4):
            circ(d, c, x + (-19.5 + 13 * i) * q, y - 14 * q - (3 if i in (1, 2) else 0) * q, 9.5 * q + wd * .5 * s, fill=col, w=0)
    ell(d, c, x, y + 3 * q, 26 * q, 22 * q, fill=GLOVE, w=0)
    for i in range(3):
        line(d, c, [(x + (-13 + 13 * i) * q, y - 18 * q), (x + (-13 + 13 * i) * q, y + 4 * q)], w=2.6 * s, fill=shade(GLOVE, .55))
    line(d, c, [(x - side * 24 * q, y + 8 * q), (x + side * 2 * q, y + 11 * q)], w=14 * q, fill=OUT)
    line(d, c, [(x - side * 23 * q, y + 8 * q), (x + side * 1 * q, y + 11 * q)], w=9 * q, fill=shade(GLOVE, 1.12))


def _impact(d, c, x, y, s, u):
    """Rings running out through the glass from a blow; u 0..1 = age."""
    if 0 < u < 1:
        for k in (1.0, .62):
            circ(d, c, x, y, (34 + 74 * u * k) * s, fill=None, w=max(1.0, 5 * s * (1 - u) * k), outline=mix((225, 250, 255), (60, 130, 160), u))


def helmet(d, c, hx, hy, s, look=0.0, looky=0.0, rear=False, visor="dark", lamp=1.0, t=0.0, fog=0.0, wipe=0.0, open_=0.0,
           orb=(0.0, 0.0), refl=0.0, orbk=1.0):
    """The copper helmet, centre (hx, hy), radius 66 s. look / looky -1..1 turn it (the window slides round the ball).
    visor: 'dark' or 'light' (a small warm light where the face should be, at orb). fog 0..1 + wipe 0..1 = the misted
    glass being wiped clean. open_ 0..1 swings the little window open. refl 0..1: Nico with his flashlight reflected."""
    r = 66 * s
    # neck ring
    rrect(d, c, hx - 46 * s, hy + 44 * s, hx + 46 * s, hy + 72 * s, 8 * s, fill=BRASS_D, w=3.5 * s)
    rrect(d, c, hx - 14 * s, hy - 88 * s, hx + 14 * s, hy - 58 * s, 5 * s, fill=BRASS_D, w=3 * s)  # lamp housing
    circ(d, c, hx, hy, r, fill=BRASS, w=4 * s)
    # shading on the ball: a darker crescent on the lower right and a soft highlight
    img = d._image
    X, Y = c.p(hx, hy)
    R = c.s(r) - c.s(3 * s)
    if R > 6:
        x0, y0, x1, y1 = int(X - R), int(Y - R), int(X + R) + 1, int(Y + R) + 1
        bx = (max(0, x0), max(0, y0), min(img.size[0], x1), min(img.size[1], y1))
        if bx[2] > bx[0] and bx[3] > bx[1]:
            k = .25 if R > 120 else 1.0
            sz = (max(2, int((x1 - x0) * k)), max(2, int((y1 - y0) * k)))
            ball = Image.new("L", sz, 0)
            ImageDraw.Draw(ball).ellipse([0, 0, sz[0] - 1, sz[1] - 1], fill=255)
            lit = Image.new("L", sz, 0)
            ImageDraw.Draw(lit).ellipse([-sz[0] * .22, -sz[1] * .24, sz[0] * .84, sz[1] * .82], fill=255)
            lit = lit.filter(ImageFilter.GaussianBlur(sz[0] * .05))
            dark = Image.composite(Image.new("L", sz, 0), ball, lit).resize((x1 - x0, y1 - y0), Image.BILINEAR)
            m = dark.crop((bx[0] - x0, bx[1] - y0, bx[2] - x0, bx[3] - y0)).point(lambda v: int(v * .8))
            img.paste(BRASS_D, bx, m)
    arc(d, c, hx, hy, 55 * s, 196, 252, w=6 * s, fill=BRASS_L)
    circ(d, c, hx, hy - 84 * s, 13 * s, fill=mix((70, 74, 70), (255, 246, 200), max(0, min(1, lamp))), w=3 * s)
    if rear:  # from behind: the seam, the valve and the hose socket
        line(d, c, [(hx, hy - 62 * s), (hx, hy + 44 * s)], w=3 * s, fill=BRASS_D)
        circ(d, c, hx, hy + 4 * s, 20 * s, fill=BRASS_D, w=3.5 * s)
        circ(d, c, hx, hy + 4 * s, 12 * s, fill=(44, 42, 44), w=3 * s)
        return None
    # the round windows: front one at `look`, two small side ones that slide round the ball
    for sx in (-1, 1):
        a = sx * 1.12 + look * .62
        if abs(a) < 1.5:
            ox = math.sin(a) * 60 * s
            sq = max(.12, math.cos(a))
            ell(d, c, hx + ox, hy - 2 * s, 19 * s * sq + 3 * s, 21 * s, fill=BRASS_D, w=3 * s)
            ell(d, c, hx + ox, hy - 2 * s, 12 * s * sq + 1 * s, 14 * s, fill=GLASS, w=2.4 * s)
    a = look * .62
    wx, wy = hx + math.sin(a) * 50 * s, hy + (4 + looky * 24) * s
    sq = math.cos(a) * 1.0
    Rw = 37 * s
    ell(d, c, wx, wy, (Rw + 10 * s) * sq, Rw + 10 * s - abs(looky) * 6 * s, fill=BRASS_D, w=3.5 * s)
    for i in range(8):
        q = math.radians(22.5 + i * 45)
        circ(d, c, wx + math.cos(q) * (Rw + 5 * s) * sq, wy + math.sin(q) * (Rw + 5 * s - abs(looky) * 6 * s), 3.4 * s, fill=BRASS_L, w=1.4 * s)
    rx, ry = Rw * sq, Rw - abs(looky) * 5 * s
    ell(d, c, wx, wy, rx, ry, fill=GLASS, w=3 * s)
    Xw, Yw = c.p(wx, wy)
    RX, RY = c.s(rx - 1.5 * s), c.s(ry - 1.5 * s)

    def inside(fn, soft=0):
        """Draw something clipped to the window."""
        if RX < 3:
            return
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        fn(ImageDraw.Draw(lay))
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).ellipse([Xw - RX, Yw - RY, Xw + RX, Yw + RY], fill=255)
        from PIL import ImageChops
        img.paste(lay.convert("RGB"), (0, 0), ImageChops.multiply(lay.split()[3], m))
    if visor == "light":
        ox, oy = wx + orb[0] * 16 * s, wy + orb[1] * 14 * s

        def deep(dd):  # the empty back of the helmet, lit from inside by the small light
            for q, cc in ((1.25, (30, 22, 18)), (.95, (58, 38, 22)), (.66, (104, 66, 28)), (.42, (176, 116, 44))):
                ell(dd, c, ox, oy, 37 * s * q, 37 * s * q, fill=mix((14, 20, 28), cc, orbk), w=0)
            circ(dd, c, ox, oy, 8 * s, fill=mix((14, 20, 28), (255, 240, 190), orbk), w=0)
        inside(deep)
        glow(d, c, circle=(ox, oy, 17 * s), col=(255, 226, 150), alpha=.7 * orbk, blur=9 * s)
        ell(d, c, wx, wy, rx, ry, fill=None, w=3 * s)
    if refl > 0:  # only his own small reflection: Nico holding up the flashlight
        def me(dd):
            ch.nico(dd, c, wx - 4 * s, wy + 66 * s, t, s=.235 * s, face=1, pose="lantern", hold="flashlight", eyes="scared", mouth="o")
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        me(ImageDraw.Draw(lay))
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).ellipse([Xw - RX, Yw - RY, Xw + RX, Yw + RY], fill=int(255 * .42 * refl))
        from PIL import ImageChops
        img.paste(lay.convert("RGB"), (0, 0), ImageChops.multiply(lay.split()[3], m))
        glow(d, c, circle=(wx + 15 * s, wy + 8 * s, 11 * s), col=(255, 250, 214), alpha=.95 * refl, blur=6 * s)
        glow(d, c, [(wx + 15 * s, wy + 8 * s), (wx + 34 * s, wy - 22 * s), (wx + 38 * s, wy + 2 * s)], col=(255, 250, 214), alpha=.35 * refl, blur=4 * s)
        ell(d, c, wx, wy, rx, ry, fill=None, w=3 * s)
    if fog > 0 and RX > 3:  # condensation, with the part his sleeve has already wiped left clear
        m = Image.new("L", img.size, 0)
        md = ImageDraw.Draw(m)
        md.ellipse([Xw - RX, Yw - RY, Xw + RX, Yw + RY], fill=int(225 * fog))
        if wipe > 0:
            pts = [(wx + math.sin(u / 22 * math.pi * 3.6) * 22 * s, wy + (-30 + 60 * u / 22) * s) for u in range(int(22 * wipe) + 1)]
            if len(pts) > 1:
                md.line([c.p(*q) for q in pts], fill=0, width=int(c.s(27 * s)), joint="curve")
            for q in pts:
                A = c.p(*q)
                g = c.s(13.5 * s)
                md.ellipse([A[0] - g, A[1] - g, A[0] + g, A[1] + g], fill=0)
        m = m.filter(ImageFilter.GaussianBlur(c.s(1.6 * s)))
        img.paste((168, 186, 190), (0, 0), m)
        ell(d, c, wx, wy, rx, ry, fill=None, w=3 * s)
    if open_ <= .01:
        line(d, c, [(wx - rx * .5, wy - ry * .15), (wx - rx * .12, wy - ry * .62)], w=4.5 * s, fill=(150, 184, 200))
        line(d, c, [(wx - rx * .28, wy - ry * .02), (wx + rx * .06, wy - ry * .44)], w=2.5 * s, fill=(110, 144, 162))
    else:  # the little window hangs on its hinge (right side) and swings out towards us
        q = math.radians(150 * open_)
        hxx = wx + (Rw + 4 * s) * sq
        half = (Rw + 4 * s) * math.cos(q)
        ell(d, c, hxx - half, wy, abs(half) + 2 * s, (Rw + 4 * s) * (1 + .1 * math.sin(q)), fill=BRASS_D, w=3.5 * s)
        ell(d, c, hxx - half, wy, abs(half) * .74 + 1 * s, Rw * .8, fill=(70, 96, 108), w=2.6 * s)
        rrect(d, c, hxx - 5 * s, wy - 16 * s, hxx + 5 * s, wy + 16 * s, 3 * s, fill=BRASS_L, w=2.5 * s)
    return (wx, wy)


def diver(d, c, x, y, t=0.0, s=1.0, hl=None, hr=None, gl=None, gr=None, fist=0.0, look=0.0, looky=0.0, tag=None, rear=False, swim=0.0,
          roll=0.0, limp=0.0, toes=0.0, visor="dark", lamp=1.0, fog=0.0, wipe=0.0, open_=0.0, orb=None, orbk=1.0, refl=0.0, board=None, wave=0.0,
          pound=0.0, ph=0.0, drip=0.0, fall=0.0, part="all", tap=0.0, no=0.0, pour=0.0, drag=0.0, **kw):
    """The diver (2 m tall with the helmet). (x, y) = between his boots. hl / hr = hands relative to that point in units
    of s (screen left / right), gl / gr = direction of the gloves. swim 0..1 flutters the legs, limp 0..1 = somebody let
    go of him, toes 0..1 = the boots hang down (he is not standing), pound 0..1 both fists beat the glass in front of us,
    tap = number of knocks done so far (0..3, animate it linearly), no 0..1 = slowly shakes his head, pour 0..1 = black
    water runs out of the helmet of the heap, drag 0..1 = the heap trails behind its hose (narrow, arms stretched out),
    fall 0..1 = the empty suit collapses on the floor (1 = heap). board = {"text", "x", "y", "s"} held in both hands."""
    if abs(roll) > .05 and fall <= 0:
        rotated(d, c, x, y - 320 * s, roll, lambda dd: diver(dd, c, x, y, t, s, hl, hr, gl, gr, fist, look, looky, tag, rear, swim, 0, limp, toes, visor, lamp,
                                                             fog, wipe, open_, orb, orbk, refl, board, wave, pound, ph, drip, 0.0, part, tap, no))
        return
    look = look + no * .8 * math.sin(t * 3.0)
    L = lambda a, b: lerp(a, b, limp)
    P = lambda u, v: (x + u * s, y + v * s)
    breathe = math.sin(t * 1.7 + ph) * 2 * (1 - limp) * (1 - fall)
    f1 = fall ** 1.6                      # the body follows gravity
    f2 = max(0.0, fall * 1.5 - .5) ** 1.3  # the helmet comes last
    g = lambda a, b, k: (lerp(a[0], b[0], k), lerp(a[1], b[1], k))
    hip = g((0, -112), (34, -50 + 8 * drag), f1)
    sh = g((0, -236 + breathe), (-40 + 24 * drag, -66), f1)
    hd = g((look * 2 + L(0, 5), -312 + breathe + L(0, 16)), (-128 + 118 * drag, -62), ease(fall) * .35 + .65 * f2)
    # legs
    for side in (-1, 1):
        a = math.sin(t * 5.2 + (0 if side < 0 else math.pi)) * swim
        hp = (hip[0] + side * 17, hip[1])
        kn = (hip[0] + side * (22 + 5 * limp), -62 - 8 * a)
        ft = (side * (25 + 3 * limp), -12 - 22 * max(0, a) + 6 * toes)
        kn = g(kn, (side * (6 + 22 * drag) + 112 * (1 - drag), -34 if side < 0 else -16), f1)
        ft = g(ft, (side * (10 + 34 * drag) + 186 * (1 - drag), (-26 if side < 0 else -4) + 8 * drag), f1)
        wd = lerp(33, 29, f1)
        _tube(d, c, [P(*hp), P(*kn), P(*ft)], wd, CANVAS if side > 0 else shade(CANVAS, .94), s)
        line(d, c, [P(kn[0] - 10, kn[1] - 2), P(kn[0] + 10, kn[1] + 3)], w=2.4 * s, fill=CANVAS_D)
        bx, by = ft[0], ft[1] + 4
        if toes > .02 or rear:  # hanging boots: the toe caps point at the floor
            q = toes
            pts = [(bx - 21, by - 18), (bx + 21, by - 18), (bx + 22, by + 4 + 8 * q), (bx + 13, by + 10 + 22 * q), (bx - 13, by + 10 + 22 * q), (bx - 22, by + 4 + 8 * q)]
            poly(d, c, [P(*q_) for q_ in pts], BOOT, w=3.5 * s)
            if not rear:
                poly(d, c, [P(*q_) for q_ in ((bx - 19, by + 2 + 8 * q), (bx + 19, by + 2 + 8 * q), (bx + 13, by + 9 + 22 * q), (bx - 13, by + 9 + 22 * q))], BRASS_D, w=2.6 * s)
        else:
            rrect(d, c, *P(bx - 22, by - 18), *P(bx + 22, by + 8), 7 * s, fill=BOOT, w=3.5 * s)
            rrect(d, c, *P(bx - 20, by - 8), *P(bx + 20, by + 5), 6 * s, fill=BRASS_D, w=2.6 * s)
        line(d, c, [P(bx - 18, by - 15), P(bx + 18, by - 15)], w=5 * s, fill=shade(BOOT, 1.5))
    # body: a heavy canvas sack
    def body():
        tw, hw = lerp(56, 62, f1), lerp(46, 70, f1)
        ny = lerp(0, 1, f1)
        poly(d, c, [P(sh[0] - tw, sh[1] + 6), P(sh[0] + tw, sh[1] + 6 - 10 * ny), P(hip[0] + hw + 4, (sh[1] + hip[1]) / 2 + 6), P(hip[0] + hw, hip[1] + 14 + 34 * f1),
                    P(hip[0] - hw, hip[1] + 14 + 34 * f1), P(sh[0] - tw - 2 - 20 * ny, (sh[1] + hip[1]) / 2 + 6)], CANVAS, w=3.5 * s)
        if f1 < .5:
            for q in ((-30, -190, -18, -150), (28, -186, 20, -152), (-34, -140, -14, -132)):
                line(d, c, [P(q[0], q[1] + breathe), P(q[2], q[3])], w=2.6 * s, fill=CANVAS_D)
            if not rear:
                rect(d, c, *P(hip[0] - hw + 1, hip[1] - 14), *P(hip[0] + hw - 1, hip[1] + 4), fill=BOOT, w=3 * s)
                rect(d, c, *P(hip[0] - 12, hip[1] - 17), *P(hip[0] + 12, hip[1] + 7), fill=BRASS, w=3 * s)
                for sx in (-1, 1):
                    rrect(d, c, *P(hip[0] + sx * 32 - 10, hip[1] - 20), *P(hip[0] + sx * 32 + 10, hip[1] + 12), 4 * s, fill=(96, 98, 104), w=2.6 * s)
            else:
                rrect(d, c, *P(-30, -206), *P(30, -124), 10 * s, fill=(88, 96, 100), w=3.5 * s)
                line(d, c, [P(-26, -180), P(26, -180)], w=3 * s, fill=(50, 54, 58))
        else:  # folds of the heap
            for q in ((-40, -58, -10, -24), (4, -62, 34, -20), (48, -56, 80, -22)):
                line(d, c, [P(q[0], q[1]), P(q[2], q[3])], w=3 * s, fill=CANVAS_D)
    # collar plate
    def collar():
        cy = sh[1]
        if f1 > .6:
            return
        poly(d, c, [P(sh[0] - 34, cy - 16), P(sh[0] + 34, cy - 16), P(sh[0] + 58, cy + 8), P(sh[0] + 48, cy + 34), P(sh[0] + 22, cy + 48), P(sh[0] - 22, cy + 48), P(sh[0] - 48, cy + 34),
                    P(sh[0] - 58, cy + 8)], BRASS, w=3.5 * s)
        if not rear:
            for u, v in ((-46, 12), (46, 12), (-36, 32), (36, 32)):
                circ(d, c, *P(sh[0] + u, cy + v), 4 * s, fill=BRASS_L, w=2 * s)
            if tag:
                rrect(d, c, *P(sh[0] - 25, cy + 8), *P(sh[0] + 25, cy + 32), 3 * s, fill=(244, 240, 222), w=2.6 * s)
                props.fit_text(d, c, tag, *P(sh[0] - 22, cy + 9), *P(sh[0] + 22, cy + 31), color=(30, 30, 40), max_px=21 * s)
            elif tag == "":  # two empty screw holes and a paler patch where a name plate used to be
                rrect(d, c, *P(sh[0] - 25, cy + 8), *P(sh[0] + 25, cy + 32), 3 * s, fill=shade(BRASS, 1.16), w=1.6 * s, outline=BRASS_D)
                for u in (-18, 18):
                    circ(d, c, *P(sh[0] + u, cy + 20), 2.8 * s, fill=OUT, w=0)
    # arms
    drift = math.sin(t * 1.1 + ph) * 5
    dl, dr = (-66, -102 + drift * .4), (66, -102 - drift * .4)
    al, ar = hl or dl, hr or dr
    ang = [gl if gl is not None else 100, gr if gr is not None else 80]
    front = ()
    if tap > 0:  # knocks on the glass with the knuckles of his right glove
        z = abs(math.sin(math.pi * tap))
        q = min(1.0, tap * 5, max(0.0, (3.0 - tap) * 5) + .75)
        al = (lerp(al[0], -70, q), lerp(al[1], -196 - 12 * (1 - z), q))
        front = ((-1, z, q, (tap + .5) % 1.0 if .5 < tap < 3.45 else 0),)
    if wave > 0:
        ar = (lerp(ar[0], 96 + 24 * math.sin(t * 4.6 + ph), wave), lerp(ar[1], -300, wave))
        ang[1] = lerp(ang[1], -90 + 22 * math.sin(t * 4.6 + ph), wave)
    if pound > 0:
        z = abs(math.sin(t * 5.4)) ** 1.6
        al = (lerp(al[0], -70 - 4 * z, pound), lerp(al[1], -196 + 10 * (1 - z), pound))
        ar = (lerp(ar[0], 70 + 4 * z, pound), lerp(ar[1], -196 + 10 * (1 - z), pound))
        age = ((t * 5.4 / math.pi) + .5) % 1.0  # 0 = the moment of the blow
        front = ((-1, z, pound, age), (1, z, pound, age))
    if limp > 0:
        al, ar = g(al, (-56 + drift * .6, -101), limp), g(ar, (56 + drift * .6, -102), limp)
        ang = [lerp(ang[0], 94, limp), lerp(ang[1] if ang[1] > -60 else ang[1] + 360 if ang[1] < -180 else ang[1], 86, limp)]
    if f1 > 0:
        al, ar = g(al, (-170 + 84 * drag, -14 + 16 * drag), f1), g(ar, (64 + 18 * drag, 14 - 14 * drag), f1)
        ang = [lerp(ang[0], 176, f1), lerp(ang[1], 24, f1)]
    def arms():
        for side, e, an in ((-1, al, ang[0]), (1, ar, ang[1])):
            a = (sh[0] + side * 48, sh[1] + 14)
            el = _elbow(a, e, 62, 62, side)
            if f1 > 0:
                el = g(el, ((a[0] + e[0]) / 2, -24), f1)
            _tube(d, c, [P(*a), P(*el), P(*e)], 29, CANVAS, s)
            ux, uy = e[0] - el[0], e[1] - el[1]
            n = math.hypot(ux, uy) + 1e-6
            line(d, c, [P(e[0] - ux / n * 12, e[1] - uy / n * 12), P(e[0] - ux / n * 4, e[1] - uy / n * 4)], w=33 * s, fill=BOOT, round_caps=False)
            fr = [q for q in front if q[0] == side and q[2] > .35 and limp < .5]
            if fr:
                _, z_, q_, age_ = fr[0]
                _impact(d, c, *P(*e), s, age_ * 1.5 if q_ > .9 else 0)
                _knuckles(d, c, *P(*e), s, z_ * q_, side)
                continue
            _glove(d, c, *P(*e), s, an, fist=fist, side=side if an < 0 or an > 180 else -side)

    def head():
        if f2 > 0 or fall > 0:
            rotated(d, c, *P(*hd), 78 * f2, lambda dd: helmet(dd, c, *P(*hd), s, look=look, looky=looky, visor=visor, lamp=lamp, t=t, open_=open_))
        else:
            helmet(d, c, *P(*hd), s, look=look * (1 - limp), looky=lerp(looky, .9, limp), rear=rear, visor=visor, lamp=lamp, t=t, fog=fog, wipe=wipe, open_=open_,
                   orb=orb or (math.sin(t * 1.5) * .35, math.sin(t * 1.1) * .3), refl=refl, orbk=orbk)
    if rear:
        arms(); body(); collar(); head()
        return
    if pour > 0:  # black water running out of the helmet over the floor
        a = P(hd[0] + 6, hd[1] + 26)
        z = min(1.0, pour * 2.2)
        ell(d, c, a[0] - 6 * s, y + 8 * s, (20 + 120 * pour) * s, (5 + 20 * pour) * s, fill=(4, 8, 13), w=2 * s, outline=(40, 70, 84))
    def slate():
        if fall > 0 and board:  # the board slides out of his hands and lands flat beside him
            q = ease(min(1, fall * 1.15))
            bx, by = lerp(0, -205, q), lerp(-165, 6, q)
            w2, h2 = 66, lerp(44, 17, q)
            poly(d, c, [P(bx - w2, by - h2), P(bx + w2 - 10 * q, by - h2), P(bx + w2, by + h2), P(bx - w2 - 10 * q, by + h2)], (150, 108, 66), w=3.5 * s)
            poly(d, c, [P(bx - w2 + 8, by - h2 + 5), P(bx + w2 - 10 * q - 8, by - h2 + 5), P(bx + w2 - 8, by + h2 - 5), P(bx - w2 - 10 * q + 8, by + h2 - 5)], (28, 36, 40), w=2 * s)
    if fall > .62:
        slate()
    if fall > .35:  # a heap: the helmet lies on top of everything
        body(); arms(); collar(); head()
    else:
        body(); collar(); head()
    if 0 < fall <= .62:
        slate()
    if pour > 0:
        wv = [math.sin(t * 9 + i) * 2.4 for i in range(4)]
        y1 = lerp(hd[1] + 10, 8, z)
        poly(d, c, [P(hd[0] - 24, hd[1] + 4), P(hd[0] - 4, hd[1] + 1), P(hd[0] + 24, hd[1] + 6), P(hd[0] + 22, hd[1] + 22), P(hd[0] + 17 + wv[0] * .5, (hd[1] + y1) / 2 + 10), P(hd[0] + 20 + wv[0], (hd[1] + 3 * y1) / 4 + 4),
                    P(hd[0] + 34 + wv[1], y1), P(hd[0], y1 + 4), P(hd[0] - 32 + wv[2], y1 + 1), P(hd[0] - 20 + wv[3], (hd[1] + 3 * y1) / 4 + 4), P(hd[0] - 17 + wv[3] * .5, (hd[1] + y1) / 2 + 10), P(hd[0] - 22, hd[1] + 20)],
             (4, 8, 13), w=0)
        line(d, c, [P(hd[0] - 8, hd[1] + 16), P(hd[0] - 10 + wv[1], y1 - 4)], w=3 * s, fill=(70, 112, 130))
    if board and fall <= 0:
        bx, by, bs = board.get("x", 0), board.get("y", -170), board.get("s", 1.0)
        w2, h2 = 62 * bs, 44 * bs
        al, ar = (bx - w2 - 2, by + 6), (bx + w2 + 2, by + 6)
        fist = .5
        ang = [20, 160]
        rrect(d, c, *P(bx - w2, by - h2), *P(bx + w2, by + h2), 7 * s, fill=(150, 108, 66), w=3.5 * s)
        rrect(d, c, *P(bx - w2 + 7, by - h2 + 7), *P(bx + w2 - 7, by + h2 - 7), 3 * s, fill=(28, 36, 40), w=2.4 * s)
        props.fit_text(d, c, board["text"], *P(bx - w2 + 20, by - h2 + 10), *P(bx + w2 - 20, by + h2 - 10), color=(240, 244, 240), max_px=30 * bs * s)
    if fall <= .35:
        arms()
    if drip > 0 and fall < .3:  # water running off the suit
        for i in range(9):
            q = (t * 1.6 + i * .37) % 1.0
            u = -62 + i * 15.5
            y0 = -110 if abs(u) < 44 else -120
            yy = y0 + (112 + 10) * q * q
            line(d, c, [P(u, yy - 8), P(u, yy)], w=3.4 * s * drip, fill=(150, 196, 214))


def nicoh(d, c, x, y, t=0.0, s=1.0, hl=None, hr=None, **kw):
    """Nico with his hands at exact places: hl / hr relative to the floor point between his feet, in units of s."""
    br = math.sin(t * 2.2) * 1.5 * s
    kw["hands"] = [(x + hl[0] * s, y + hl[1] * s) if hl else (x - 70 * s, y - 116 * s + br), (x + hr[0] * s, y + hr[1] * s) if hr else (x + 70 * s, y - 116 * s + br)]
    return ch.nico(d, c, x, y, t, s=s, **kw)


def wipe_hand(d, c, x, y, t=0.0, s=1.0, wipe=0.0, off=0.0, **kw):
    """Nico's arm reaching in from below to wipe the helmet glass of the diver standing at the same spot (same x, y, s).
    wipe = the same value as the diver's; off 0..1 takes the arm out of the picture again."""
    hx, hy = x, y - 312 * s
    u = 22 * wipe
    px = hx + math.sin(u / 22 * math.pi * 3.6) * 22 * s
    py = hy + 4 * s + (-30 + 60 * u / 22) * s
    px, py = lerp(px, hx - 150 * s, off), lerp(py, hy + 330 * s, off)
    sx, sy = hx - 215 * s, hy + 330 * s
    ux, uy = px - sx, py - sy
    n = math.hypot(ux, uy) + 1e-6
    ux, uy = ux / n, uy / n
    sx, sy = sx - ux * 260 * s, sy - uy * 260 * s
    wr = (px - ux * 34 * s, py - uy * 34 * s)
    line(d, c, [(sx, sy), wr], w=62 * s, fill=OUT)
    line(d, c, [(sx, sy), wr], w=56 * s, fill=HOOD)
    line(d, c, [(wr[0] - uy * 27 * s, wr[1] + ux * 27 * s), (wr[0] + uy * 27 * s, wr[1] - ux * 27 * s)], w=17 * s, fill=OUT)
    line(d, c, [(wr[0] - uy * 26 * s, wr[1] + ux * 26 * s), (wr[0] + uy * 26 * s, wr[1] - ux * 26 * s)], w=11 * s, fill=(176, 70, 30))
    Q = lambda a, b: (px + ux * a * s - uy * b * s, py + uy * a * s + ux * b * s)
    fing = [(Q(-2, b * .8), Q(ln, b * 1.12)) for b, ln in ((-13, 20), (-4.5, 26), (4.5, 25), (13, 18))] + [(Q(-14, 14), Q(-2, 29))]
    for wd, col in ((13.5, OUT), (9, SKIN)):
        for a, b in fing:
            line(d, c, [a, b], w=wd * s, fill=col)
    circ(d, c, *Q(-12, 0), 20 * s, fill=SKIN, w=3 * s)
    for a, b in fing:
        line(d, c, [a, b], w=8.6 * s, fill=SKIN)


def nico_spell(d, c, x, y, t=0.0, s=1.0, k=1.0, orbx=0.0, orby=0.0, smile=None, **kw):
    """Nico under the spell of the light: his pupils grow and the little light swims in them. orbx / orby -1..1."""
    kw.setdefault("eyes", "wide")
    if smile is not None:
        kw["mouth"] = "none"
    r = ch.nico(d, c, x, y, t, s=s, look=0, **kw)
    hx, hy = r["head"]
    if smile is not None:  # a small open mouth that closes into a calm smile
        my = hy + 40 * s
        us = [i / 8 - 1 for i in range(17)]
        w_, gap = (8 + 12 * smile) * s, 17 * (1 - smile) ** 1.5 * s
        mid = [(hx + 1 * s + u * w_, my + (.5 - u * u) * 10 * smile * s) for u in us]
        up = [(q[0], q[1] - gap * .5 * math.sqrt(max(0, 1 - u * u))) for q, u in zip(mid, us)]
        lo = [(q[0], q[1] + gap * .5 * math.sqrt(max(0, 1 - u * u))) for q, u in zip(mid, us)]
        if gap > 1.5 * s:
            poly(d, c, up + lo[::-1], OUT, w=0)
        line(d, c, mid, w=4.2 * s)
    ey = hy + 14 * s
    for ex in (hx - 20 * s, hx + 22 * s):
        ell(d, c, ex, ey, 17 * s, 23 * s, fill=(255, 255, 255), w=4 * s)
        pr = (5 + 8.5 * k) * s
        px, py = ex + orbx * 5 * s * (1 - .4 * k), ey + (1 + orby * 5) * s
        circ(d, c, px, py, pr, fill=OUT, w=0)
        if k > .05:
            circ(d, c, px - orbx * 3 * s, py - (3 - orby * 3) * s, 4.2 * s * k, fill=(255, 206, 110), w=0)
            circ(d, c, px - orbx * 3 * s, py - (3 - orby * 3) * s, 2.3 * s * k, fill=(255, 246, 214), w=0)
    return r


def cap_lost(d, c, x, y, t=0.0, s=1.0, ang=0.0, **kw):
    """Nico's cap on its own. (x, y) = its centre."""
    def go(dd):
        hx, hy = x, y + 46 * s
        ell(dd, c, hx, hy - 24 * s, 59 * s, 10 * s, fill=(14, 14, 18), w=3 * s)
        cap = [(hx - 60 * s, hy - 24 * s), (hx - 50 * s, hy - 56 * s), (hx - 10 * s, hy - 70 * s), (hx + 34 * s, hy - 62 * s), (hx + 58 * s, hy - 34 * s), (hx + 58 * s, hy - 22 * s)]
        poly(dd, c, cap, (30, 30, 36), w=3 * s)
        line(dd, c, cap[:5], w=2 * s, fill=(140, 140, 155))
        line(dd, c, [(hx - 4 * s, hy - 68 * s), (hx + 2 * s, hy - 26 * s)], w=3 * s, fill=(70, 70, 80))
        poly(dd, c, [(hx - 34 * s, hy - 50 * s), (hx - 16 * s, hy - 54 * s), (hx - 14 * s, hy - 38 * s), (hx - 32 * s, hy - 34 * s)], (255, 205, 40), w=2 * s)
        poly(dd, c, [(hx + 46 * s, hy - 30 * s), (hx + 100 * s, hy - 26 * s), (hx + 96 * s, hy - 16 * s), (hx + 50 * s, hy - 18 * s)], (70, 70, 80), w=3 * s)
        circ(dd, c, hx - 8 * s, hy - 70 * s, 5 * s, fill=(70, 70, 80), w=2 * s)
    rotated(d, c, x, y, ang, go)


# ------------------------------------------------------------------ the thing in the tank
HIDE = (46, 60, 62)
TOOTH = (226, 226, 198)


def _hash(i, k=0):
    v = math.sin(i * 127.1 + k * 311.7) * 43758.5453
    return v - math.floor(v)


def eye(d, c, cx, cy, R, open_=1.0, look=0.0, looky=0.0, pupil=1.0, k=1.0, t=0.0):
    """One enormous eye: wrinkled lids that part over a pale yellow ball. R = half its width."""
    img = d._image
    sk = lambda q: tuple(int(v * q * k) for v in HIDE)
    # hide around the eye, in folds that follow the lids
    ell(d, c, cx, cy, R * 4, R * 3, fill=mix((5, 9, 14), sk(1.0), .12), w=0)
    for i, q in enumerate((2.1, 1.75, 1.45, 1.2)):
        ell(d, c, cx, cy, R * q, R * q * .78, fill=mix((5, 9, 14), sk(1.0), (.3, .5, .75, 1.0)[i]), w=0)
    for i in range(16):  # warts
        a = i * 2.4
        rr = R * (1.26 + .5 * _hash(i))
        circ(d, c, cx + math.cos(a) * rr, cy + math.sin(a) * rr * .74, R * (.025 + .03 * _hash(i, 2)), fill=sk(.75), w=0)
    n = 28
    hh = R * .62 * open_
    up = [(cx - R + 2 * R * i / n, cy - hh * math.sin(math.pi * i / n) ** .75) for i in range(n + 1)]
    lo = [(cx - R + 2 * R * i / n, cy + hh * .82 * math.sin(math.pi * i / n) ** .85) for i in range(n, -1, -1)]
    for j in range(1, 5):  # wrinkles
        e = j * .115 * R
        line(d, c, [(p[0] * (1 + 0) + (p[0] - cx) * .06 * j, p[1] - e * (.35 + .65 * math.sin(math.pi * i / n))) for i, p in enumerate(up)], w=R * .016, fill=sk(.55))
        line(d, c, [(p[0] + (p[0] - cx) * .06 * j, p[1] + e * (.35 + .65 * math.sin(math.pi * (n - i) / n))) for i, p in enumerate(lo)], w=R * .016, fill=sk(.55))
    if open_ > .02:
        lay = Image.new("RGB", img.size, (0, 0, 0))
        dd = ImageDraw.Draw(lay)
        col = lambda q: tuple(int(v * k) for v in q)
        for q, cc in ((1.2, (112, 108, 62)), (1.0, (164, 160, 92)), (.85, (204, 200, 128)), (.7, (226, 222, 154))):
            circ(dd, c, cx, cy, R * q, fill=col(cc), w=0)
        for i in range(11):  # veins
            a = i * .571 + .2
            p0 = (cx + math.cos(a) * R * .98, cy + math.sin(a) * R * .62)
            p1 = (cx + math.cos(a + .1) * R * .74, cy + math.sin(a + .16) * R * .46)
            p2 = (cx + math.cos(a - .05) * R * .58, cy + math.sin(a) * R * .38)
            line(dd, c, [p0, p1, p2], w=R * .011, fill=col((168, 84, 58)))
        ix, iy = cx + look * R * .34, cy + looky * R * .2
        circ(dd, c, ix, iy, R * .46, fill=col((86, 58, 22)), w=0)
        circ(dd, c, ix, iy, R * .43, fill=col((198, 128, 36)), w=0)
        for i in range(30):
            a = i * math.pi / 15
            line(dd, c, [(ix + math.cos(a) * R * .17, iy + math.sin(a) * R * .17), (ix + math.cos(a) * R * .41, iy + math.sin(a) * R * .41)], w=R * .012, fill=col((146, 84, 24)))
        ell(dd, c, ix, iy, R * .2 * pupil, R * .31, fill=(4, 5, 8), w=0)
        ell(dd, c, ix - R * .16, iy - R * .18, R * .065, R * .05, fill=col((255, 255, 240)), w=0)
        m = Image.new("L", img.size, 0)
        ImageDraw.Draw(m).polygon([c.p(*q) for q in up + lo], fill=255)
        img.paste(lay, (0, 0), m)
        glow(d, c, up + [(q[0], q[1] + R * .12) for q in reversed(up)], col=(0, 0, 0), alpha=.45, blur=R * .03)
    line(d, c, up, w=R * .05, fill=sk(.35))
    line(d, c, list(lo), w=R * .035, fill=sk(.35))
    if open_ <= .02:
        line(d, c, up, w=R * .03, fill=(3, 5, 8))


def maw(d, c, cx, cy, w, h, open_=1.0, lx=None, ly=None, lr=400.0, lcol=(1.0, .86, .6), k=1.0, t=0.0, skin=1.7, throat=(6, 5, 9), teeth=9, amb=.06, tooth=1.0, hole=False):
    """The mouth, seen from the front: long needle teeth round a black throat. (w, h) = half size of the open mouth.
    Lit only by a light at (lx, ly) that reaches lr. skin = how far the hide goes on around it (0 = none).
    hole: leave the throat transparent (we are inside, looking out)."""
    lx, ly = cx if lx is None else lx, cy if ly is None else ly

    def lit(x, y, col, q=1.0):
        v = min(1.15, (amb + 1.0 / (1 + ((x - lx) ** 2 + (y - ly) ** 2) / (lr * lr)) ** 1.5) * k * q)
        return tuple(max(0, min(255, int(a * b * v))) for a, b in zip(col, lcol))
    n = 36
    hu, hd = h * open_, h * .92 * open_
    u_ = [-1 + 2 * i / n for i in range(n + 1)]
    arch = lambda u: max(0.0, 1 - abs(u) ** 2.4) ** .62
    up = [(cx + u * w, cy - hu * arch(u)) for u in u_]
    lo = [(cx + u * w, cy + hd * arch(u)) for u in u_]
    if skin > 0:
        for sx in (-1, 1):  # the corners of the jaws
            q = [(cx + sx * w * .9, cy - h * .05), (cx + sx * w * 1.9, cy - h * .5), (cx + sx * w * 1.9, cy + h * .5), (cx + sx * w * .9, cy + h * .05)]
            cc = lit(cx + sx * w * 1.2, cy, HIDE, 1.1)
            poly(d, c, q, cc, w=0)
        for side, lip in ((-1, up), (1, lo)):  # hide above and below the mouth, in rings
            N = 7
            prev = lip
            for j in range(1, N + 1):
                e = (skin - .0) * h * .16 * j
                cur = [(p[0] + (p[0] - cx) * .085 * j * skin, cy + side * (abs(p[1] - cy) + e * (.5 + .5 * arch(u) ** .5))) for p, u in zip(lip, u_)]
                for i in range(0, n, 3):
                    a, b = i, min(n, i + 3)
                    q = prev[a:b + 1] + cur[a:b + 1][::-1]
                    mx, my = sum(z[0] for z in q) / len(q), sum(z[1] for z in q) / len(q)
                    cc = lit(mx, my, HIDE, 1.5 if j == 1 else 1.1 - .04 * ((i // 3 + j) % 2))
                    poly(d, c, q, cc, w=2, outline=cc)  # same-colour outline: no hairline gaps between the cells
                prev = cur
            for j in range(1, N):  # folds
                e = skin * h * .16 * j
                pts = [(p[0] + (p[0] - cx) * .085 * j * skin, cy + side * (abs(p[1] - cy) + e * (.5 + .5 * arch(u) ** .5))) for p, u in zip(lip, u_)]
                for i in range(0, n, 4):
                    q = pts[i:i + 5]
                    line(d, c, q, w=max(1.5, h * .012), fill=lit(q[2][0], q[2][1], HIDE, .55) if len(q) > 2 else (0, 0, 0))
    if not hole and open_ > .01:
        poly(d, c, up + lo[::-1], throat, w=0)
        for j, q in enumerate((.82, .64, .46)):  # ridges going down the throat
            a = [(cx + (p[0] - cx) * q, cy + (p[1] - cy) * q) for p in up]
            b = [(cx + (p[0] - cx) * q, cy + (p[1] - cy) * q) for p in lo]
            ring = a + b[::-1]
            line(d, c, ring + ring[:1], w=h * .03 * q, fill=lit(cx, cy - hu * q, (120, 44, 52), .34 - .08 * j))
    real, lay = d, None
    if open_ < .98:
        lay = d._image.copy()
        d = ImageDraw.Draw(lay)
    # teeth: upper and lower rows interlock when it closes
    for row, m, back in ((1, teeth - 1, 1), (0, teeth, 1), (1, teeth - 1, 0), (0, teeth, 0)):
        for i in range(m):
            u = -0.86 + 1.72 * (i + (.5 if (row == 1) != bool(back) else 0)) / (teeth - 1)
            if abs(u) > .95:
                continue
            side = -1 if row == 0 else 1
            by = cy + side * (hu if row == 0 else hd) * arch(u)
            bx = cx + u * w
            ln = h * (.5 + .52 * _hash(i, row)) * (.5 + .5 * arch(u)) * tooth * (.62 if back else 1)
            bw = w * .052 * (.8 + .5 * _hash(i, row + 5))
            bend = (_hash(i, row + 9) - .5) * .16 * w - u * .07 * w
            tip = (bx + bend, by - side * ln)
            mid = (bx + bend * .35, by - side * ln * .55)
            cc = lit(*mid, TOOTH, .42 if back else 1.12)
            poly(d, c, [(bx - bw, by + side * h * .02), (mid[0] - bw * .62, mid[1]), tip, (mid[0] + bw * .62, mid[1]), (bx + bw, by + side * h * .02)], cc, w=max(2.0, h * .012))
            line(d, c, [(bx - bw * .35, by - side * ln * .1), (mid[0] - bw * .12, mid[1])], w=max(1.5, bw * .22), fill=mix(cc, (255, 255, 255), .35))
    if lay is not None:
        m = Image.new('L', lay.size, 0)
        ImageDraw.Draw(m).polygon([c.p(*q) for q in up + lo[::-1]], fill=255)
        real._image.paste(lay, (0, 0), m)
        d = real
    # gums
    for lip in (up, lo):
        for i in range(0, n, 2):
            q = lip[i:i + 3]
            line(d, c, q, w=h * .085, fill=OUT)
        for i in range(0, n, 2):
            q = lip[i:i + 3]
            line(d, c, q, w=h * .06, fill=lit(q[1][0], q[1][1], (146, 70, 78), 1.0))


ACTORS = {"diver": diver, "nico_spell": nico_spell, "nicoh": nicoh, "wipe_hand": wipe_hand, "cap_lost": cap_lost}
