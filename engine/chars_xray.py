"""Characters of ep014 'Hold Still': Nico with his bandaged wrist, the kind nurse with the empty wheelchair, and
Doctor Moss, who is much bigger than his coat."""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, ease, rotated
from . import characters as ch

SKIN = (250, 250, 250)
COAT = (238, 242, 244)
COAT_D = (196, 206, 214)
SHIRT = (110, 140, 170)
TIE = (120, 36, 44)
PANTS = (54, 58, 70)
SHOE = (34, 32, 36)
MASK = (150, 206, 214)
MASK_D = (112, 170, 182)
HAIRD = (30, 28, 34)
TEAL = (92, 168, 170)
TEAL_D = (66, 134, 140)
AUBURN = (150, 66, 40)
BAND = (244, 240, 226)
BAND_D = (204, 196, 174)


def _bandage(d, c, a, b, s, u0=.42, u1=.93):
    """An elastic bandage round the lower half of an arm that goes from a (shoulder) to b (hand)."""
    P = lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u)
    line(d, c, [P(u0), P(u1)], w=31 * s, fill=OUT, round_caps=False)
    line(d, c, [P(u0 + .02), P(u1 - .02)], w=26 * s, fill=BAND, round_caps=False)
    L = math.hypot(b[0] - a[0], b[1] - a[1]) + 1e-6
    nx, ny = -(b[1] - a[1]) / L, (b[0] - a[0]) / L
    for i in range(4):
        u = u0 + .08 + (u1 - u0 - .1) * i / 3.4
        p, q = P(u), P(u + .07)
        line(d, c, [(p[0] + nx * 12 * s, p[1] + ny * 12 * s), (q[0] - nx * 12 * s, q[1] - ny * 12 * s)], w=2 * s, fill=BAND_D, round_caps=False)


def nicox(d, c, x, y, t=0.0, s=1.0, hl=None, hr=None, rear=False, grab=0.0, **kw):
    """Nico with the bandage on his left wrist (screen right when he faces us). hl / hr: his hands relative to the
    floor point between his feet, in units of s (they override the pose)."""
    if rear:
        from .chars_cinema import nico_rear
        nico_rear(d, c, x, y, t, s=s, **{k: v for k, v in kw.items() if k in ("walk", "look", "shiver", "run")})
        wk = kw.get("walk", 0.0)
        rate = 11.0 if kw.get("run") else 9.0
        jit = math.sin(t * 55) * 2.2 * s if kw.get("shiver") else 0.0
        sh_y = y - 95 * s - abs(math.sin(t * rate)) * 4 * s * wk - 115 * s
        sw = math.sin(t * rate) * 20 * s * wk
        a, b = (x + jit - 44 * s, sh_y + 14 * s), (x + jit - 54 * s - sw * .2, sh_y + 92 * s + sw * .3)
        _bandage(d, c, a, b, s)
        circ(d, c, b[0], b[1] + 4 * s, 11 * s, fill=SKIN, w=3 * s)
        return
    if hl or hr:
        br = math.sin(t * 2.2) * 1.5 * s
        kw["hands"] = [(x + hl[0] * s, y + hl[1] * s + br) if hl else (x - 70 * s, y - 116 * s + br), (x + hr[0] * s, y + hr[1] * s + br) if hr else (x + 70 * s, y - 116 * s + br)]
    r = ch.nico(d, c, x, y, t, s=s, **kw)
    h = r["hands"][1]
    hx, hy = r["head"]
    sh = (hx + 44 * s, hy + 58 * s + 8 * s + 14 * s)
    _bandage(d, c, sh, h, s)
    circ(d, c, h[0], h[1] + 4 * s, 11 * s, fill=SKIN, w=3 * s)
    if r["hands"][0][1] < h[1] + 40 * s and math.hypot(r["hands"][0][0] - h[0], r["hands"][0][1] - h[1]) < 46 * s:  # the good hand stays on top when it holds the hurt one
        g = r["hands"][0]
        circ(d, c, g[0], g[1] + 4 * s, 11 * s, fill=SKIN, w=3 * s)
    return r


# ------------------------------------------------------------------ the nurse
def _nurse_head(d, c, hx, hy, s, smile=.6, look=0.0, looky=0.0, eyes="open", talk=0.0, t=0.0, tilt=0.0):
    def go(dd):
        for sx in (-1, 1):  # hair down both sides of the face
            poly(dd, c, [(hx + sx * 20 * s, hy - 60 * s), (hx + sx * 60 * s, hy - 40 * s), (hx + sx * 74 * s, hy + 4 * s), (hx + sx * 70 * s, hy + 46 * s),
                         (hx + sx * 50 * s, hy + 58 * s), (hx + sx * 44 * s, hy + 10 * s)], AUBURN, w=3 * s)
        circ(dd, c, hx, hy, 58 * s, fill=SKIN, w=4 * s)
        poly(dd, c, [(hx - 59 * s, hy + 2 * s), (hx - 56 * s, hy - 34 * s), (hx - 26 * s, hy - 60 * s), (hx + 20 * s, hy - 62 * s), (hx + 56 * s, hy - 34 * s),
                     (hx + 59 * s, hy + 2 * s), (hx + 40 * s, hy - 26 * s), (hx + 4 * s, hy - 36 * s), (hx - 14 * s, hy - 26 * s), (hx - 40 * s, hy - 18 * s)], AUBURN, w=3 * s)
        # folded cap with a small blue heart
        poly(dd, c, [(hx - 40 * s, hy - 50 * s), (hx - 50 * s, hy - 88 * s), (hx, hy - 78 * s), (hx + 50 * s, hy - 88 * s), (hx + 40 * s, hy - 50 * s), (hx, hy - 60 * s)], (250, 252, 252), w=3.5 * s)
        for q in (-1, 1):
            circ(dd, c, hx + q * 4 * s, hy - 71 * s, 4.6 * s, fill=(70, 120, 200), w=0)
        poly(dd, c, [(hx - 8.4 * s, hy - 69 * s), (hx + 8.4 * s, hy - 69 * s), (hx, hy - 61 * s)], (70, 120, 200), w=0)
        for sx in (-1, 1):  # friendly eyes that open a little too wide
            ex, ey = hx + (sx * 22 + look * 5) * s, hy - 2 * s + looky * 4 * s
            if eyes == "closed":
                arc(dd, c, ex, ey - 4 * s, 12 * s, 20, 160, w=4 * s)
                continue
            big = eyes == "wide"
            ell(dd, c, ex, ey, (17 if big else 13) * s, (22 if big else 16) * s, fill=(255, 255, 255), w=3.5 * s)
            circ(dd, c, ex + look * 5 * s, ey + (1 + looky * 6) * s, (4 if big else 8) * s, fill=OUT, w=0)
            if not big:
                circ(dd, c, ex + look * 5 * s + 3 * s, ey - 2 * s + looky * 6 * s, 2.6 * s, fill=(255, 255, 255), w=0)
            line(dd, c, [(ex + sx * 12 * s, ey - 13 * s), (ex + sx * 20 * s, ey - 19 * s)], w=3 * s)
            circ(dd, c, hx + sx * 38 * s, hy + 20 * s, 9 * s, fill=(250, 206, 200), w=0)
            line(dd, c, [(ex - 11 * s, ey - 27 * s), (ex + 11 * s, ey - 28 * s)], w=3 * s, fill=shade(AUBURN, .7))
        mw = (14 + 34 * smile) * s
        my, up = hy + 30 * s, 16 * smile * s
        op = (4 + 13 * smile + 7 * talk) * s
        n = 12
        top = [(hx - mw + 2 * mw * i / n, my - up * (2 * i / n - 1) ** 2) for i in range(n + 1)]
        bot = [(hx - mw + 2 * mw * i / n, my - up * (2 * i / n - 1) ** 2 + op * (1 - (2 * i / n - 1) ** 2)) for i in range(n, -1, -1)]
        poly(dd, c, top + bot, (255, 255, 252), w=3 * s)
        line(dd, c, top, w=4.5 * s, fill=(190, 44, 54))
        line(dd, c, bot, w=4.5 * s, fill=(190, 44, 54))
        if smile > .7:
            for i in range(1, n):
                line(dd, c, [(top[i][0], top[i][1] + 2 * s), (bot[n - i][0], bot[n - i][1] - 2 * s)], w=1.5 * s, round_caps=False)
    if abs(tilt) > .01:
        rotated(d, c, hx, hy + 56 * s, tilt, go)
    else:
        go(d)


def _grip5(d, c, x, y, s, ang, n=5, ln=34, gap=11, w=11):
    """A hand closed over something at (x, y): the back of the hand and n fingers lying across it."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda u, v: (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    h = (n - 1) * gap / 2
    for wd, cc in ((w + 5, OUT), (w, SKIN)):
        for i in range(n):
            v = -h + i * gap
            line(d, c, [P(-6, v * .9), P(ln * (1 - .12 * abs(i - (n - 1) / 2)), v)], w=wd * s, fill=cc)
    poly(d, c, [P(-30, -h * .7), P(-8, -h - 6), P(4, -h), P(4, h), P(-8, h + 6), P(-30, h * .7)], SKIN, w=0)
    line(d, c, [P(4, -h - 4), P(-8, -h - 7), P(-30, -h * .75), P(-30, h * .75), P(-8, h + 7), P(4, h + 4)], w=3 * s)


def nurse(d, c, x, y, t=0.0, s=1.0, smile=.6, look=0.0, looky=0.0, eyes="open", talk=False, tilt=0.0, hl=None, hr=None, grip=None, chair=0.0, fingers=0.0,
          sill=None, creep=0.0, **kw):
    """The nurse. hl / hr: hands relative to her feet (units of s). grip: angle of her hands closed on something.
    chair: she pushes the empty wheelchair (drawn in front of her). fingers 0..11 + sill: fingertips that come up over
    the edge of the window in front of her (sill = height above her feet in units of s)."""
    tk = (.5 + .5 * math.sin(t * 15)) if talk else 0.0

    def head(dd, cc, hx, hy, ss):
        _nurse_head(dd, cc, hx, hy, ss, smile=smile, look=look, looky=looky, eyes=eyes, talk=tk, t=t, tilt=tilt)

    def torso(dd, cc, x0, sh_y, hip_y, ss):
        poly(dd, cc, [(x0 - 18 * ss, sh_y), (x0 + 18 * ss, sh_y), (x0, sh_y + 30 * ss)], SKIN, w=3 * ss)
        rect(dd, cc, x0 + 12 * ss, sh_y + 42 * ss, x0 + 36 * ss, sh_y + 66 * ss, fill=TEAL_D, w=2 * ss)
        rect(dd, cc, x0 - 36 * ss, sh_y + 36 * ss, x0 - 12 * ss, sh_y + 46 * ss, fill=(250, 250, 250), w=2 * ss)
        line(dd, cc, [(x0 - 43 * ss, hip_y - 14 * ss), (x0 + 43 * ss, hip_y - 14 * ss)], w=3 * ss, fill=TEAL_D)
    style = dict(hair=AUBURN, cap=None, top=TEAL, top_d=TEAL_D, legs=TEAL_D, shoe=(246, 246, 246), sole=(180, 190, 196), badge=False, style="nurse", head=head, torso=torso)
    if hl or hr:
        kw["hands"] = [(x + hl[0] * s, y + hl[1] * s) if hl else (x - 70 * s, y - 116 * s), (x + hr[0] * s, y + hr[1] * s) if hr else (x + 70 * s, y - 116 * s)]
    elif chair > 0:
        kw["hands"] = [(x - 46 * s, y - 128 * s), (x + 46 * s, y - 128 * s)]
    r = ch.person(d, c, x, y, t, style=style, s=s, look=look, **kw)
    if grip is not None:
        for i, h in enumerate(r["hands"]):
            if (hl, hr)[i]:
                if creep > 0 and i == 1:  # more fingers come out from under that hand: eleven in all
                    for q in range(6):
                        sg = -1 if q < 3 else 1
                        kk = ease(min(1.0, max(0.0, creep * 1.8 - .16 * q)))
                        a0 = math.radians(grip)
                        ox, oy = -math.sin(a0) * sg, math.cos(a0) * sg
                        r0 = (16 + (q % 3) * 1.0) * s
                        ln_ = (34 - 5 * (q % 3)) * s * kk
                        b0 = (h[0] + ox * r0 * .6 + math.cos(a0) * (-12 + 13 * (q % 3)) * s, h[1] + oy * r0 * .6 + math.sin(a0) * (-12 + 13 * (q % 3)) * s)
                        m0 = (b0[0] + ox * ln_ * .7, b0[1] + oy * ln_ * .7 - 5 * s * kk)
                        e0 = (b0[0] + ox * ln_ * 1.25, b0[1] + oy * ln_ * 1.25 + 4 * s * kk)
                        for wd, cc in ((11.5, OUT), (7.5, SKIN)):
                            line(d, c, [b0, m0, e0], w=wd * s, fill=cc)
                _grip5(d, c, h[0], h[1], s * .95, grip, ln=24, gap=9.5, w=9)
    if fingers > 0 and sill is not None:
        for i in range(11):
            k = ease(min(1.0, max(0.0, fingers - i)))
            if k <= 0:
                continue
            fx = x + (-58 + i * 11.6) * s
            yb = y - (sill - 30) * s
            yt = y - (sill - 14 + (34 + 5 * math.sin(i * 2.3)) * k) * s
            bend = math.sin(i * 1.9) * 2.5 * s
            for wd, cc in ((12.2, OUT), (8.2, SKIN)):
                line(d, c, [(fx, yb), (fx + bend * .4, (yb + yt) / 2), (fx + bend, yt)], w=wd * s, fill=cc)
            line(d, c, [(fx + bend - 2 * s, yt + 1 * s), (fx + bend + 2 * s, yt + 1 * s)], w=3.2 * s, fill=(226, 196, 196))
    return r


def wheelchair(d, c, x, y, t=0.0, s=1.0, roll=0.0, strap=True, **_):
    """The empty wheelchair from the front."""
    wob = math.sin(t * 5.2) * 1.2 * s * roll
    F = (70, 76, 86)
    for sx in (-1, 1):  # big wheels, seen almost edge-on
        ell(d, c, x + sx * 62 * s + wob, y - 62 * s, 10 * s, 62 * s, fill=(30, 32, 38), w=3 * s)
        ell(d, c, x + sx * 61 * s + wob, y - 62 * s, 4.5 * s, 50 * s, fill=(150, 156, 164), w=1.5 * s)
        for k in range(5):  # spokes turning
            a = t * 4.0 * roll + k * 2 * math.pi / 5
            yy = y - 62 * s + math.cos(a) * 48 * s
            line(d, c, [(x + sx * 61 * s + wob - 4 * s, yy), (x + sx * 61 * s + wob + 4 * s, yy)], w=2 * s, fill=(70, 76, 84), round_caps=False)
        line(d, c, [(x + sx * 48 * s, y - 178 * s), (x + sx * 48 * s, y - 70 * s)], w=8 * s, fill=OUT)
        line(d, c, [(x + sx * 48 * s, y - 178 * s), (x + sx * 48 * s, y - 70 * s)], w=4.5 * s, fill=(170, 176, 184))
    rrect(d, c, x - 46 * s, y - 172 * s, x + 46 * s, y - 92 * s, 6 * s, fill=F, w=3 * s)  # back rest
    poly(d, c, [(x - 46 * s, y - 94 * s), (x + 46 * s, y - 94 * s), (x + 52 * s, y - 72 * s), (x - 52 * s, y - 72 * s)], shade(F, .8), w=3 * s)  # seat
    for sx in (-1, 1):  # arm rests, front legs, foot plates, small wheels
        rrect(d, c, x + sx * 54 * s - 8 * s, y - 116 * s, x + sx * 54 * s + 8 * s, y - 104 * s, 4 * s, fill=(40, 42, 50), w=2.5 * s)
        line(d, c, [(x + sx * 40 * s, y - 72 * s), (x + sx * 30 * s, y - 16 * s)], w=7 * s, fill=OUT)
        line(d, c, [(x + sx * 40 * s, y - 72 * s), (x + sx * 30 * s, y - 16 * s)], w=4 * s, fill=(170, 176, 184))
        rrect(d, c, x + sx * 20 * s - 15 * s, y - 20 * s, x + sx * 20 * s + 15 * s, y - 11 * s, 3 * s, fill=(60, 64, 72), w=2.5 * s)
        circ(d, c, x + sx * 44 * s, y - 10 * s, 10 * s, fill=(40, 42, 48), w=2.5 * s)
    if strap:  # open straps hanging from the arm rests
        for sx in (-1, 1):
            sw = math.sin(t * 2.4 + sx) * 3 * s
            line(d, c, [(x + sx * 46 * s, y - 108 * s), (x + sx * 30 * s + sw, y - 86 * s), (x + sx * 26 * s + sw, y - 56 * s)], w=8 * s, fill=OUT)
            line(d, c, [(x + sx * 46 * s, y - 108 * s), (x + sx * 30 * s + sw, y - 86 * s), (x + sx * 26 * s + sw, y - 56 * s)], w=5 * s, fill=(176, 132, 84))


# ------------------------------------------------------------------ Doctor Moss
def _doc_head(d, c, hx, hy, s, look=0.0, looky=0.0, glare=1.0, grin=0.0, mask=1.0, tilt=0.0, t=0.0, talk=0.0):
    """Slicked black hair, round glasses, a paper mask. grin 0..1: a smile that comes out on both sides of the mask.
    mask 1 = on, 0 = hanging under his chin."""
    def go(dd):
        wide = 1 + .16 * grin
        for sx in (-1, 1):
            ell(dd, c, hx + sx * 57 * s * (1 + .08 * grin), hy + 4 * s, 9 * s, 14 * s, fill=SKIN, w=3 * s)
        ell(dd, c, hx, hy + 2 * s * grin, 58 * s * (1 + .08 * grin), 58 * s + 5 * s * grin, fill=SKIN, w=4 * s)
        poly(dd, c, [(hx - 59 * s, hy - 4 * s), (hx - 61 * s, hy - 34 * s), (hx - 38 * s, hy - 64 * s), (hx + 6 * s, hy - 72 * s), (hx + 44 * s, hy - 60 * s),
                     (hx + 62 * s, hy - 32 * s), (hx + 59 * s, hy - 4 * s), (hx + 50 * s, hy - 24 * s), (hx + 30 * s, hy - 38 * s), (hx - 20 * s, hy - 42 * s), (hx - 48 * s, hy - 26 * s)], HAIRD, w=3 * s)
        for k in range(3):
            line(dd, c, [(hx - (40 - k * 8) * s, hy - (40 + k * 7) * s), (hx + (4 + k * 10) * s, hy - (56 + k * 5) * s), (hx + (44 + k) * s, hy - (40 + k * 5) * s)], w=1.8 * s, fill=(84, 84, 100))
        # the smile
        my = hy + 34 * s
        if grin > 0 or mask < .95:
            mw = (16 + 44 * grin) * s * wide
            up, op, n = 30 * grin * s, (4 + 20 * grin + 6 * talk) * s, 16
            top = [(hx - mw + 2 * mw * i / n, my - up * (2 * i / n - 1) ** 2) for i in range(n + 1)]
            bot = [(hx - mw + 2 * mw * i / n, my - up * (2 * i / n - 1) ** 2 + op * (1 - (2 * i / n - 1) ** 4)) for i in range(n, -1, -1)]
            poly(dd, c, top + bot, (252, 252, 246), w=3.5 * s)
            for i in range(1, n):
                line(dd, c, [top[i], bot[n - i]], w=1.6 * s, round_caps=False)
        dy = (1 - mask) * 40 * s
        for sx in (-1, 1):
            line(dd, c, [(hx + sx * 55 * s, hy + 2 * s), (hx + sx * 38 * s, hy + 20 * s + dy)], w=2.6 * s, fill=(220, 236, 238))
            line(dd, c, [(hx + sx * 56 * s, hy + 12 * s), (hx + sx * 34 * s, hy + 46 * s + dy * .6)], w=2.6 * s, fill=(220, 236, 238))
        mk = [(-38, 12), (0, 7), (38, 12), (41, 32), (28, 54), (0, 61), (-28, 54), (-41, 32)]
        poly(dd, c, [(hx + a * s, hy + b * s + dy * (1 - .25 * (b > 40))) for a, b in mk], MASK, w=3.2 * s)
        for b in (24, 34, 44):
            line(dd, c, [(hx - 36 * s, hy + b * s + dy * .9), (hx, hy + (b + 3) * s + dy * .9), (hx + 36 * s, hy + b * s + dy * .9)], w=1.8 * s, fill=MASK_D)
        for sx in (-1, 1):  # glasses: white discs of reflected light
            ex, ey = hx + (sx * 24 + look * 4) * s, hy - 10 * s + looky * 3 * s
            circ(dd, c, ex, ey, 20 * s, fill=mix((255, 255, 255), (214, 240, 250), glare), w=4 * s)
            if glare < .95:
                circ(dd, c, ex + look * 7 * s, ey + looky * 7 * s, 4.6 * s * (1 - glare), fill=OUT, w=0)
            if glare > .05:
                poly(dd, c, [(ex - 13 * s, ey + 6 * s), (ex + 3 * s, ey - 15 * s), (ex + 11 * s, ey - 11 * s), (ex - 6 * s, ey + 13 * s)], mix((214, 240, 250), (255, 255, 255), glare), w=0)
        line(dd, c, [(hx + (look * 4 - 5) * s, hy - 11 * s), (hx + (look * 4 + 5) * s, hy - 11 * s)], w=4 * s)
        for sx in (-1, 1):
            line(dd, c, [(hx + (sx * 44 + look * 4) * s, hy - 12 * s), (hx + sx * 56 * s, hy - 8 * s)], w=3 * s)
            line(dd, c, [(hx + (sx * 12 + look * 4) * s, hy - 33 * s), (hx + (sx * 38 + look * 4) * s, hy - 36 * s)], w=4 * s, fill=HAIRD)
    if abs(tilt) > .01:
        rotated(d, c, hx, hy, tilt, go)
    else:
        go(d)


def _coat(dd, cc, x0, sh_y, hip_y, ss):
    poly(dd, cc, [(x0 - 16 * ss, sh_y), (x0 + 16 * ss, sh_y), (x0, sh_y + 60 * ss)], SHIRT, w=2.5 * ss)
    poly(dd, cc, [(x0 - 5 * ss, sh_y + 3 * ss), (x0 + 5 * ss, sh_y + 3 * ss), (x0 + 7 * ss, sh_y + 44 * ss), (x0, sh_y + 56 * ss), (x0 - 7 * ss, sh_y + 44 * ss)], TIE, w=2 * ss)
    # the coat goes on down to the knees
    poly(dd, cc, [(x0 - 43 * ss, hip_y - 6 * ss), (x0 + 43 * ss, hip_y - 6 * ss), (x0 + 50 * ss, hip_y + 44 * ss), (x0 + 3 * ss, hip_y + 46 * ss), (x0 - 50 * ss, hip_y + 44 * ss)], COAT, w=3 * ss)
    line(dd, cc, [(x0 - 41 * ss, hip_y - 6 * ss), (x0 + 41 * ss, hip_y - 6 * ss)], w=4 * ss, fill=COAT, round_caps=False)
    line(dd, cc, [(x0, sh_y + 60 * ss), (x0 + 2 * ss, hip_y + 46 * ss)], w=2.5 * ss)
    for sx in (-1, 1):
        poly(dd, cc, [(x0 + sx * 16 * ss, sh_y), (x0 + sx * 31 * ss, sh_y + 5 * ss), (x0 + sx * 24 * ss, sh_y + 40 * ss), (x0, sh_y + 62 * ss)], shade(COAT, .95), w=2.2 * ss)
        rect(dd, cc, x0 + (14 if sx > 0 else -36) * ss, hip_y - 4 * ss, x0 + (36 if sx > 0 else -14) * ss, hip_y + 20 * ss, fill=shade(COAT, .95), w=2 * ss)


def doctor(d, c, x, y, t=0.0, s=1.1, look=0.0, looky=0.0, glare=1.0, grin=0.0, mask=1.0, tilt=0.0, talk=False, hl=None, hr=None, part="all", hand11=False, **kw):
    def head(dd, cc, hx, hy, ss):
        _doc_head(dd, cc, hx, hy, ss, look=look, looky=looky, glare=glare, grin=grin, mask=mask, tilt=tilt, t=t, talk=(.5 + .5 * math.sin(t * 14)) if talk else 0.0)
    style = dict(hair=HAIRD, cap=None, top=COAT, top_d=COAT_D, legs=PANTS, shoe=SHOE, sole=(16, 16, 18), badge=False, style="doc", head=head, torso=_coat)
    if hl or hr:
        kw["hands"] = [(x + hl[0] * s, y + hl[1] * s) if hl else (x - 70 * s, y - 116 * s), (x + hr[0] * s, y + hr[1] * s) if hr else (x + 70 * s, y - 116 * s)]
    return ch.person(d, c, x, y, t, style=style, s=s, look=look, part=part, **kw)


def _fan(d, c, x, y, s, ang, n=11, ln=70, spread=150, curl=0.0, t=0.0, w=9.0):
    """A hand with eleven long fingers."""
    ell(d, c, x, y, 19 * s, 18 * s, fill=OUT, w=0)
    for wd, cc in ((w + 5, OUT), (w, SKIN)):
        for i in range(n):
            a = ang - spread / 2 + spread * i / (n - 1) + 4 * math.sin(t * 2.1 + i * 1.4)
            L = ln * (.8 + .2 * math.sin(math.pi * i / (n - 1)))
            p = [(x + math.cos(math.radians(a)) * 8 * s, y + math.sin(math.radians(a)) * 8 * s)]
            sg = 1 if i > (n - 1) / 2 else -1
            for q in (.5, .32, .24):
                p.append((p[-1][0] + math.cos(math.radians(a)) * L * q * s, p[-1][1] + math.sin(math.radians(a)) * L * q * s))
                a += curl * sg + (1 if i % 2 else -1) * 3
            line(d, c, p, w=wd * s, fill=cc)
    ell(d, c, x, y, 16 * s, 15 * s, fill=SKIN, w=0)
    if c.s(w * s) > 26:  # close to the lens: creases over the joints and pale nails
        for i in range(n):
            a = ang - spread / 2 + spread * i / (n - 1) + 4 * math.sin(t * 2.1 + i * 1.4)
            L = ln * (.8 + .2 * math.sin(math.pi * i / (n - 1)))
            r = (8 + L * .5) * s
            px, py = x + math.cos(math.radians(a)) * r, y + math.sin(math.radians(a)) * r
            nx, ny = -math.sin(math.radians(a)), math.cos(math.radians(a))
            for o in (-.03, .03):
                ox, oy = math.cos(math.radians(a)) * L * o * s, math.sin(math.radians(a)) * L * o * s
                line(d, c, [(px + ox + nx * w * .28 * s, py + oy + ny * w * .28 * s), (px + ox - nx * w * .28 * s, py + oy - ny * w * .28 * s)], w=w * .09 * s, fill=(176, 180, 190))


def unfolded(d, c, x, y, t=0.0, s=1.0, k=1.0, reach=0.0, grin=1.0, look=0.0, top=520.0, walk=0.0, mask=.0, sway=1.0, press=0.0, **_):
    """The doctor when he stands up to his real height. k 0..1 opens him joint by joint (legs, back, neck, arms); his
    head stops at the ceiling (top, in units of s above the floor) and bends along it. reach 0..1: both hands come at us."""
    u = lambda a, b: ease(max(0.0, min(1.0, (k - a) / (b - a))))
    kl, kt, kn, ka = u(0, .42), u(.28, .62), u(.5, .85), u(.45, 1.0)
    sw = math.sin(t * 1.5) * 5 * s * sway
    leg, tor = 95 + 175 * kl, 115 + 62 * kt
    hip = (x + sw * .4, y - leg * s)
    sh = (x + sw, hip[1] - tor * s)
    # legs: the trousers are far too short now; the knees swing out while he rises
    out = math.sin(math.pi * min(1, kl)) * 46 + 12 * kl
    for sx in (-1, 1):
        st = math.sin(t * 4.2 + (0 if sx < 0 else math.pi)) * walk
        hp, ft = (hip[0] + sx * 15 * s, hip[1]), (x + sx * (22 + 14 * kl) * s + st * 18 * s, y - 14 * s - max(0, st) * 22 * s)
        kn_ = ((hp[0] + ft[0]) / 2 + sx * out * s, (hp[1] + ft[1]) / 2 - 6 * s)
        wth = 20 - 4 * kl
        limb(d, c, kn_, ft, (wth - 3 * kl) * s, mix(PANTS, SKIN, 1.0 if kl > .25 else 0.0) if kl > .25 else PANTS)
        limb(d, c, hp, kn_, wth * s, PANTS)
        if kl > .25:  # the torn cuff under the knee
            cu = (kn_[0] + (ft[0] - kn_[0]) * .22, kn_[1] + (ft[1] - kn_[1]) * .22)
            limb(d, c, kn_, cu, (wth + 3) * s, PANTS)
        poly(d, c, [(ft[0] - 20 * s, ft[1] - 8 * s), (ft[0] + 20 * s, ft[1] - 8 * s), (ft[0] + 27 * s, ft[1] + 14 * s), (ft[0] - 27 * s, ft[1] + 14 * s)], SHOE, w=3 * s)
    # coat: stretched over a back that is much too long
    poly(d, c, [(sh[0] - 48 * s, sh[1]), (sh[0] + 48 * s, sh[1]), (hip[0] + 42 * s, hip[1] + 6 * s), (hip[0] - 42 * s, hip[1] + 6 * s)], COAT, w=3 * s)
    _coat(d, c, sh[0], sh[1], hip[1], s)
    for i in range(4):
        yy = sh[1] + (70 + i * 26 * (1 + .5 * kt)) * s
        if yy < hip[1] - 12 * s:
            for sx in (-1, 1):  # ribs pushing through the cloth
                line(d, c, [(sh[0] + sx * 38 * s, yy - 6 * s), (sh[0] + sx * 14 * s, yy + 2 * s)], w=2.4 * s, fill=mix(COAT, COAT_D, kt))
    if press > 0:  # his real head, down in the belly, pushes its face against the cloth from inside
        bx, by = (sh[0] + hip[0]) / 2 + 3 * s * math.sin(t * 2.3), sh[1] + (hip[1] - sh[1]) * .60
        q = ease(min(1.0, press))
        r = 40 * s * (.75 + .25 * q)
        ell(d, c, bx, by, r * 1.06, r * 1.12, fill=mix(COAT, (255, 255, 255), .5 * q), w=3 * s * q + .5)
        sh_ = mix(COAT, (96, 108, 128), q)
        for sx in (-1, 1):
            ell(d, c, bx + sx * 15 * s, by - 8 * s, 10.5 * s, 12.5 * s, fill=sh_, w=0)
            line(d, c, [(bx + sx * r * .98, by + r * .5), (bx + sx * r * 1.5, by + r * 1.0)], w=2.4 * s, fill=sh_)
            line(d, c, [(bx + sx * r * .9, by - r * .7), (bx + sx * r * 1.35, by - r * 1.2)], w=2.4 * s, fill=sh_)
        poly(d, c, [(bx, by + 5 * s), (bx - 4 * s, by + 12 * s), (bx + 4 * s, by + 12 * s)], sh_, w=0)
        o = (4 + 9 * q * (.6 + .4 * math.sin(t * 3.1))) * s
        ell(d, c, bx, by + 23 * s, 17 * s, o, fill=sh_, w=0)
        for i in range(5):
            line(d, c, [(bx + (-12 + i * 6) * s, by + 23 * s - o * .9), (bx + (-12 + i * 6) * s, by + 23 * s - o * .3)], w=3 * s, fill=mix(COAT, (255, 255, 255), .5), round_caps=False)
    # neck: up to the ceiling and along it, the head hangs from it
    straight = (sh[0], sh[1] - 66 * s)
    want = (sh[0] + 96 * s * kn, sh[1] - (66 + 52 * kn) * s)
    cy = y - (top - 64) * s
    head = (straight[0] + (want[0] - straight[0]) * kn, max(cy, straight[1] + (want[1] - straight[1]) * kn))
    if kn > .02:
        pk = (sh[0] + 34 * s * kn, min(sh[1] - 40 * s, head[1] - 30 * s * kn + 20 * s))
        pts = []
        for i in range(9):
            q = i / 8
            pts.append(tuple(sh[m] * (1 - q) ** 2 + 2 * pk[m] * q * (1 - q) + head[m] * q * q for m in (0, 1)))
        line(d, c, pts, w=25 * s, fill=OUT)
        line(d, c, pts, w=19 * s, fill=SKIN)
        for i in range(1, 7):
            p_ = pts[i]
            line(d, c, [(p_[0] - 7 * s, p_[1]), (p_[0] + 7 * s, p_[1] + 2 * s)], w=2 * s, fill=(196, 200, 206))
    else:
        limb(d, c, (sh[0], sh[1] - 14 * s), sh, 8 * s, SKIN)
    # arms: sleeves to the first elbow, then skin, then another elbow. The head hangs in front of the right upper arm
    joints = []
    r2 = reach * reach
    for sx in (-1, 1):
        a = (sh[0] + sx * 44 * s, sh[1] + 14 * s)
        rest = (a[0] + sx * (26 + 34 * ka) * s, a[1] + (80 + 190 * ka) * s)
        tgt = (x + sx * (150 - 20 * reach) * s, y - (330 - 14 * math.sin(t * 1.3 + sx)) * s)
        h = (rest[0] + (tgt[0] - rest[0]) * reach, rest[1] + (tgt[1] - rest[1]) * reach)
        e1 = (a[0] + sx * (14 + 62 * ka) * s, a[1] + (36 + 16 * ka - 30 * reach) * s)
        e2 = ((e1[0] + h[0]) / 2 + sx * (34 * ka + 40 * reach) * s, (e1[1] + h[1]) / 2 + (10 + 70 * reach) * s)
        joints.append((sx, a, e1, e2, h))
    for sx, a, e1, e2, h in joints:
        if ka > .05:
            limb(d, c, e1, e2, 13 * s, SKIN)
            limb(d, c, a, e1, 22 * s, COAT)
        else:
            limb(d, c, a, h, 22 * s, COAT)
            circ(d, c, h[0], h[1] + 4 * s, 11 * s, fill=SKIN, w=3 * s)
    _doc_head(d, c, head[0], head[1], s, look=look, looky=.6 * kn, glare=1.0, grin=grin, mask=mask, tilt=-38 * kn + math.sin(t * 1.1) * 3 * kn, t=t)
    if ka > .05:
        for sx, a, e1, e2, h in joints:
            hs = 1 + 3.4 * r2
            limb(d, c, e2, h, 13 * s * (1 + 4.4 * r2), SKIN)
            if r2 < .12:
                circ(d, c, *e2, 10 * s, fill=SKIN, w=3 * s)
            _fan(d, c, h[0], h[1], s * hs * (.5 + .5 * ka), 90 + (90 * sx) * r2, ln=6 + 78 * ka, spread=40 + 160 * ka, curl=8 * ka, t=t)


def hold_arm(d, c, x, y, t=0.0, s=1.0, press=0.0, **_):
    """Foreground seen from the film plate: Nico's bandaged arm lies across the bottom of the picture and her two
    hands (a nurse with part "arms" on top) hold it down. (x, y) = his wrist."""
    poly(d, c, [(x - 900 * s, y + 74 * s), (x + 900 * s, y + 44 * s), (x + 900 * s, y + 900 * s), (x - 900 * s, y + 900 * s)], (58, 78, 98), w=5 * s)  # the table
    line(d, c, [(x - 900 * s, y + 112 * s), (x + 900 * s, y + 82 * s)], w=4 * s, fill=(84, 106, 128))
    poly(d, c, [(x - 330 * s, y + 70 * s), (x + 300 * s, y + 58 * s), (x + 360 * s, y + 190 * s), (x - 390 * s, y + 210 * s)], (36, 40, 50), w=5 * s)  # the film plate
    a, b = (x - 560 * s, y + 96 * s), (x + 40 * s, y)
    line(d, c, [a, b], w=150 * s, fill=OUT)
    line(d, c, [a, b], w=138 * s, fill=(226, 98, 42))
    for k in (.2, .38):
        q = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
        line(d, c, [(q[0] - 8 * s, q[1] - 60 * s), (q[0] + 16 * s, q[1] + 60 * s)], w=5 * s, fill=(176, 70, 30), round_caps=False)
    q = (x - 250 * s, y + 46 * s)
    line(d, c, [q, (x + 120 * s, y - 13 * s)], w=134 * s, fill=OUT, round_caps=False)
    line(d, c, [(q[0] + 5 * s, q[1]), (x + 116 * s, y - 13 * s)], w=123 * s, fill=BAND, round_caps=False)
    for i in range(6):
        xx = x - 226 * s + i * 60 * s
        yy = y + 42 * s - i * 9.6 * s
        line(d, c, [(xx - 6 * s, yy - 58 * s), (xx + 34 * s, yy + 54 * s)], w=4 * s, fill=BAND_D, round_caps=False)
    # his open hand
    hx, hy = x + 190 * s, y - 24 * s
    for i, (aa, ln) in enumerate(((-62, 74), (-24, 104), (-8, 114), (8, 108), (24, 90))):
        e = (hx + math.cos(math.radians(aa - 8)) * ln * s, hy + math.sin(math.radians(aa - 8)) * ln * s)
        line(d, c, [(hx, hy + (i - 2) * 14 * s), e], w=35 * s, fill=OUT)
        line(d, c, [(hx, hy + (i - 2) * 14 * s), e], w=26 * s, fill=SKIN)
    ell(d, c, hx - 14 * s, hy, 66 * s, 54 * s, fill=SKIN, w=5 * s)
    for i, (aa, ln) in enumerate(((-62, 74), (-24, 104), (-8, 114), (8, 108), (24, 90))):
        e = (hx + math.cos(math.radians(aa - 8)) * ln * .5 * s, hy + math.sin(math.radians(aa - 8)) * ln * .5 * s)
        line(d, c, [(hx, hy + (i - 2) * 14 * s), e], w=26 * s, fill=SKIN)


ACTORS = {"nicox": nicox, "nurse": nurse, "wheelchair": wheelchair, "doctor": doctor, "unfolded": unfolded, "hold_arm": hold_arm}
