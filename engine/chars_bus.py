"""Characters for 'Don't Untie It' (ep024): the tired man in the cheap Santa suit, the thing that ends up wearing it,
the burlap sack, the pale thing crawling under the seats, and Nico's hands on the knot (seen from above).

santa_man(x, y, s, ...): a person() in a cheap red suit. sleep 0..1 (head nods down, eyes shut), beard 0 = the fake beard
    pulled down under his chin, 1 = worn over the mouth; thing 0..1 = the face under the hat is grey with black eyes;
    grin 0..1 (the jaw widens so the grin stays on the face); lift 0..1 (head lifted; 0 = hanging down, the hat brim hides
    the face); hush 0..1 (a long grey finger comes up to the lips); fingers 1 = long grey fingers instead of hands.
    Any person() keyword: face, pose, hands, sit_knee, sit_foot, sit_side...
sack(x, y, s, ...): the burlap sack on the floor. tied 0..1, squirm 0..1, bulge 0..1 + bx/by (where), hand 1 = the bulge is a
    small hand pressing out, face 0..1 = a small face pressing into the cloth, empty 0..1 (sinks flat), top 1 = seen from above,
    swell (breathing), man 1 = something adult-sized is inside (bigger, struggling).
crawler(x, y, s, adv, ...): a long pale thing low under the seats, reaching along the floor.
untie(d, c, k, slip, t): first person from above: Nico's hands on the knot, the man's red sleeve and hand slipping off.
"""
import math
from .draw import OUT, poly, circ, ell, line, arc, rect, rrect, shade, mix, glow, limb
from . import characters as ch

RED = (182, 36, 40)
RED_D = (136, 26, 30)
FUR = (240, 238, 232)
SKIN_M = (238, 212, 192)
GREYF = (146, 150, 144)
BURLAP = (176, 140, 92)
BURLAP_D = (132, 102, 64)
ROPE = (214, 196, 150)


def lerp_(a, b, k):
    return a + (b - a) * k


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def _santa_head(d, c, hx, hy, s, kw, t):
    thing = kw.get("thing", 0.0)
    sleep = kw.get("sleep", 0.0)
    lift = kw.get("lift", 1.0)
    grin = kw.get("grin", 0.0)
    beard = kw.get("beard", 0.0)
    look = kw.get("look", 0.0)
    drop = (1 - lift) * 26 * s + sleep * 20 * s     # head hangs forward (seen front: lower)
    hy = hy + drop
    skin = mix(SKIN_M, GREYF, thing)
    # the grin widens the lower face so the mouth stays on it
    gw = 18 * s + grin * 86 * s
    stretch = 1.0 if thing > .5 else max(1.0, (gw + 22 * s) / (52 * s))
    # hair tufts at the sides (grey for the man; none for the thing)
    if thing < .5:
        for side in (-1, 1):
            poly(d, c, [(hx + side * 50 * s, hy - 18 * s), (hx + side * 66 * s, hy - 4 * s), (hx + side * 60 * s, hy + 14 * s),
                        (hx + side * 48 * s, hy + 10 * s)], (200, 200, 204), w=2 * s)
    if stretch > 1.0:
        jaw = [(hx + math.cos(math.pi * i / 20) * 56 * s * (1 + (stretch - 1) * math.sin(math.pi * i / 20) ** .5),
                hy + math.sin(math.pi * i / 20) * (58 + 22 * grin) * s) for i in range(21)]
        poly(d, c, jaw, skin, w=4 * s)
    if thing > .5:  # long and gaunt
        ell(d, c, hx, hy + 6 * s, 52 * s * (1 + .22 * grin), 66 * s, fill=skin, w=4 * s)
        for side in (-1, 1):
            glow(d, c, circle=(hx + side * 30 * s, hy + 26 * s, 20 * s), col=(70, 68, 70), alpha=.45, blur=8 * s)
        for k in range(3):  # a deeply lined forehead
            arc(d, c, hx, hy + (2 + k * 7) * s, 30 * s, 235, 305, w=1.5 * s, fill=(104, 106, 102))
    else:
        circ(d, c, hx, hy, 56 * s, fill=skin, w=4 * s)
    if stretch > 1.0:
        jaw2 = [(hx + math.cos(math.pi * i / 20) * (56 * s * (1 + (stretch - 1) * math.sin(math.pi * i / 20) ** .5) - 4 * s),
                 hy + math.sin(math.pi * i / 20) * ((58 + 22 * grin) * s - 4 * s)) for i in range(21)]
        poly(d, c, jaw2, skin, w=0)
    ey = hy + 4 * s
    # eyes
    for i, ex in enumerate((hx - 20 * s, hx + 22 * s)):
        if thing > .5:
            glow(d, c, circle=(ex, ey, 20 * s), col=(52, 54, 52), alpha=.55, blur=7 * s)
            ell(d, c, ex, ey, 8 * s, 9 * s, fill=(10, 8, 8), w=1.5 * s)
            circ(d, c, ex + look * 3 * s + 2 * s, ey - 2 * s, 1.6 * s, fill=(230, 230, 220), w=0)
            arc(d, c, ex, ey + 4 * s, 15 * s, 30, 150, w=1.6 * s, fill=(96, 98, 94))   # heavy wrinkled bags
            arc(d, c, ex, ey + 9 * s, 17 * s, 40, 140, w=1.4 * s, fill=(110, 112, 108))
        elif sleep > .5:
            arc(d, c, ex, ey - 2 * s, 12 * s, 20, 160, w=4 * s)
        else:
            ell(d, c, ex, ey, 13 * s, 15 * s, fill=(255, 255, 255), w=3.5 * s)
            circ(d, c, ex + look * 5 * s, ey + 4 * s, 5.5 * s, fill=OUT, w=0)
            line(d, c, [(ex - 14 * s, ey - 4 * s), (ex + 14 * s, ey - 4 * s)], w=4 * s)   # heavy, tired lids
            poly(d, c, [(ex - 14 * s, ey - 4 * s), (ex + 14 * s, ey - 4 * s), (ex + 12 * s, ey - 14 * s), (ex - 12 * s, ey - 14 * s)], skin, w=0)
            arc(d, c, ex, ey + 12 * s, 10 * s, 30, 150, w=2 * s, fill=shade(skin, .75))  # bags under the eyes
    # nose
    if thing > .5:
        for side in (-1, 1):
            ell(d, c, hx + side * 4 * s, hy + 24 * s, 2.5 * s, 4 * s, fill=(40, 36, 38), w=0)
    else:
        ell(d, c, hx + 1 * s, hy + 22 * s, 9 * s, 8 * s, fill=shade(skin, .9), w=2.5 * s)
    my = hy + 40 * s
    if beard < .5:  # the man: stubble, a flat tired mouth; the fake beard hangs under his chin
        for k in range(14):
            circ(d, c, hx + (_h(k, 1) - .5) * 70 * s, hy + 30 * s + _h(k, 2) * 22 * s, 1.3 * s, fill=(150, 140, 136), w=0)
        line(d, c, [(hx - 12 * s, my), (hx + 12 * s, my + 1 * s)], w=3.5 * s)
        _beard(d, c, hx, hy + 60 * s, s, .55, t)
    else:
        _beard(d, c, hx, hy + 50 * s, s, .8, t, grin=0.0, moustache=thing < .5)
        mw = min(gw, 46 * s * (1 + .22 * grin))
        if grin > .02:  # a thin crescent of a grin, far too wide, full of small teeth
            n = 10
            top = [(hx - mw + 2 * mw * i / n, my - 6 * s - 16 * grin * s * ((i - n / 2) / (n / 2)) ** 2) for i in range(n + 1)]
            bot = [(x_, y_ + (3 + 14 * grin) * s * (1 - ((i - n / 2) / (n / 2)) ** 2) + 1 * s) for i, (x_, y_) in enumerate(top)]
            poly(d, c, top + bot[::-1], (22, 10, 14), w=2.6 * s)
            for i in range(1, n):
                (xa, ya), (xb, yb) = top[i], bot[i]
                hgt = (yb - ya)
                if hgt > 3 * s:
                    poly(d, c, [(xa - 3.5 * s, ya), (xa + 3.5 * s, ya), (xa + .5 * s, ya + hgt * (.35 + .2 * _h(i, 7)))], (212, 196, 146), w=.8 * s)
                    poly(d, c, [(xb - 3.5 * s, yb), (xb + 3.5 * s, yb), (xb - .5 * s, yb - hgt * (.3 + .2 * _h(i, 8)))], (212, 196, 146), w=.8 * s)
        else:
            line(d, c, [(hx - 12 * s, my - 2 * s), (hx + 12 * s, my - 2 * s)], w=3 * s, fill=(90, 88, 92))
    # hat: red cone with a white trim, the pompom flopped over to one side
    tilt = 6 * s
    poly(d, c, [(hx - 60 * s, hy - 26 * s), (hx - 30 * s, hy - 86 * s), (hx + 20 * s, hy - 104 * s), (hx + 82 * s, hy - 70 * s),
                (hx + 96 * s, hy - 30 * s), (hx + 70 * s, hy - 48 * s), (hx + 60 * s, hy - 26 * s)], RED, w=3 * s)
    line(d, c, [(hx + 10 * s, hy - 90 * s), (hx + 70 * s, hy - 60 * s)], w=2 * s, fill=RED_D)
    circ(d, c, hx + 96 * s, hy - 26 * s, 15 * s, fill=FUR, w=3 * s)
    rrect(d, c, hx - 66 * s, hy - 40 * s + tilt * .2, hx + 66 * s, hy - 16 * s, 12 * s, fill=FUR, w=3 * s)
    if lift < .6:  # head bowed: the hat brim and its shadow hide the eyes
        a_ = min(1.0, (.6 - lift) / .35)
        glow(d, c, [(hx - 56 * s, hy - 18 * s), (hx + 56 * s, hy - 18 * s), (hx + 52 * s, hy + 22 * s), (hx - 52 * s, hy + 22 * s)],
             col=(14, 12, 16), alpha=(.72 + .25 * max(0.0, 1 - lift / .15)) * a_)
        if thing > .5 and lift > .12:
            for ex in (hx - 20 * s, hx + 22 * s):
                circ(d, c, ex + 2 * s, hy + 2 * s, 1.8 * s, fill=(230, 230, 220), w=0)


def _beard(d, c, x, y, s, k, t, grin=0.0, moustache=True):
    """Fluffy fake beard: k 1 = worn (big, round under the mouth), .55 = pulled down round the neck."""
    w_ = 52 * s * (1 + .25 * grin)
    h_ = 74 * s * k
    pts = []
    n = 16
    for i in range(n + 1):
        a = math.pi * i / n
        r = 1.0 + (.08 if i % 2 else 0)
        pts.append((x + math.cos(a) * w_ * r, y + math.sin(a) * h_ * r))
    pts = [(x - w_, y - 12 * s * k)] + pts + [(x + w_, y - 12 * s * k)]
    poly(d, c, pts, FUR, w=3 * s)
    for i in range(5):
        xx = x + (i - 2) * w_ * .32
        arc(d, c, xx, y + h_ * .45, 12 * s, 20, 160, w=2 * s, fill=(206, 204, 198))
    if k > .8 and moustache:  # moustache
        for side in (-1, 1):
            ell(d, c, x + side * 22 * s, y + 2 * s, 26 * s, 12 * s, fill=FUR, w=2.5 * s)


def santa_man(d, c, x, y, t=0.0, s=1.0, sleep=0.0, beard=0.0, thing=0.0, grin=0.0, lift=1.0, hush=0.0, fingers=0, look=0.0, **kw):
    hk = dict(thing=thing, sleep=sleep, beard=beard, grin=grin, lift=lift, look=look)

    def head(d_, c_, hx, hy, s_):
        _santa_head(d_, c_, hx, hy, s_, hk, t)

    def torso(d_, c_, x0, sh_y, hip_y, s_):
        poly(d_, c_, [(x0 - 42 * s_, hip_y - 10 * s_), (x0 + 42 * s_, hip_y - 10 * s_), (x0 + 42 * s_, hip_y + 6 * s_), (x0 - 42 * s_, hip_y + 6 * s_)], FUR, w=2.5 * s_)
        line(d_, c_, [(x0, sh_y + 8 * s_), (x0, hip_y - 10 * s_)], w=14 * s_, fill=OUT)
        line(d_, c_, [(x0, sh_y + 8 * s_), (x0, hip_y - 10 * s_)], w=10 * s_, fill=FUR)
        by = hip_y - 34 * s_
        rect(d_, c_, x0 - 46 * s_, by - 8 * s_, x0 + 46 * s_, by + 8 * s_, fill=(24, 22, 24), w=2 * s_)
        rect(d_, c_, x0 - 11 * s_, by - 11 * s_, x0 + 11 * s_, by + 11 * s_, fill=(214, 180, 80), w=2.5 * s_)
    style = dict(hair=(200, 200, 204), cap=None, top=RED, top_d=RED_D, legs=RED, shoe=(26, 24, 26), sole=(10, 10, 12), badge=False,
                 style="santa", head=head, torso=torso)
    kw.setdefault("bob", sleep < .5)
    if hush > 0:  # its right hand comes up from its lap to its lips
        hip_y = y - 95 * s
        sh_y = hip_y - 115 * s
        hy0 = sh_y - 66 * s + (1 - lift) * 26 * s
        lap_l = (x - 44 * s + 22 * s, sh_y + 14 * s + 96 * s)
        lap_r = (x + 44 * s - 22 * s, sh_y + 14 * s + 96 * s)
        up_r = (x + 8 * s, hy0 + 96 * s)
        kw["hands"] = [lap_l, (lap_r[0] + (up_r[0] - lap_r[0]) * hush, lap_r[1] + (up_r[1] - lap_r[1]) * hush)]
    r = ch.person(d, c, x, y, t, s=s, style=style, **kw)
    # white fur cuffs over the hands, then the hands (long grey fingers for the thing)
    for i, (hx_, hy_) in enumerate(r["hands"]):
        circ(d, c, hx_, hy_ - 6 * s, 15 * s, fill=FUR, w=2.5 * s)
        if (fingers or thing > .5) and not (hush > .3 and i == 1):
            col = GREYF
            circ(d, c, hx_, hy_ + 6 * s, 12 * s, fill=col, w=2.5 * s)
            for f_ in range(3):
                a = math.radians(84 + (f_ - 1) * 9)
                p1 = (hx_ + math.cos(a) * 26 * s, hy_ + 6 * s + math.sin(a) * 26 * s)
                p2 = (p1[0] + math.cos(a + .6) * 20 * s, p1[1] + math.sin(a + .6) * 20 * s)
                line(d, c, [(hx_, hy_ + 6 * s), p1, p2], w=7.5 * s, fill=OUT)
                line(d, c, [(hx_, hy_ + 6 * s), p1, p2], w=4.5 * s, fill=col)
        elif hush > .3 and i == 1:
            circ(d, c, hx_, hy_ + 2 * s, 12 * s, fill=GREYF, w=2.5 * s)
        else:
            circ(d, c, hx_, hy_ + 6 * s, 11 * s, fill=SKIN_M, w=3 * s)
    if hush > 0:  # one long grey finger laid across its lips
        hx_, hy_ = r["hands"][1]
        hx, hy = r["head"]
        hy += (1 - lift) * 26 * s
        tip = (hx + lerp_(14, 4, hush) * s, hy + lerp_(80, 34, hush) * s)
        base = (hx_ - 2 * s, hy_ - 8 * s)
        mid = ((base[0] + tip[0]) / 2 + 1 * s, (base[1] + tip[1]) / 2)
        line(d, c, [base, mid, tip], w=11 * s, fill=OUT)
        line(d, c, [base, mid, tip], w=7 * s, fill=GREYF)
    return r


# ------------------------------------------------------------------ the sack
def sack(d, c, x, y, t=0.0, s=1.0, tied=1.0, squirm=0.0, bulge=0.0, bx=0.2, by=-.1, hand=0, face=0.0, empty=0.0, top=0, swell=0.0, man=0, **_):
    big = 1.35 if man else 1.0
    s = s * big
    if top:
        _sack_top(d, c, x, y, t, s, tied, squirm, empty)
        return
    e = empty
    br = math.sin(t * 2.0) * 3 * s * swell * (1 - e)
    wob = (math.sin(t * 11) * 5 + math.sin(t * 17 + 1) * 3) * s * squirm * (1 - e)
    w_ = (52 + 18 * e) * s + br * .4
    h_ = (92 - 70 * e) * s + br
    # body outline: a soft lumpy blob from the floor up to the gathered neck
    pts = []
    n = 26
    for i in range(n + 1):
        a = math.pi + math.pi * i / n          # from the left floor point over the top to the right
        rx = w_ * (1 + .06 * math.sin(i * 1.9))
        ry = h_ * (1 + .05 * math.sin(i * 2.7))
        px, py = x + math.cos(a) * rx, y - 4 * s + math.sin(a) * ry * .95
        if 4 < i < n - 4:
            px += wob * math.sin(i * .7 + t * 9) * .6
        # a bulge pressing out from inside
        if bulge > 0:
            ux, uy = (px - x) / w_, (py - (y - h_ * .5)) / h_
            dd = math.hypot(ux - bx, uy - by)
            push = bulge * math.exp(-dd * dd * 9) * 18 * s
            px += (px - x) / max(1e-3, math.hypot(px - x, py - y + h_ * .5)) * push
            py += (py - y + h_ * .5) / max(1e-3, math.hypot(px - x, py - y + h_ * .5)) * push
        pts.append((px, py))
    pts = [(x - w_ * 1.05, y)] + pts + [(x + w_ * 1.05, y)]
    poly(d, c, pts, BURLAP, w=3.2 * s)
    # weave texture + folds
    for k in range(5):
        yy = y - h_ * (.2 + .15 * k)
        ww = w_ * math.sqrt(max(0.0, 1 - ((y - yy) / (h_ * .95)) ** 2)) * .9
        line(d, c, [(x - ww, yy), (x - ww * .3, yy + 3 * s), (x + ww * .4, yy - 2 * s), (x + ww, yy)], w=1.4 * s, fill=BURLAP_D)
    for k in (-1, 1):
        line(d, c, [(x + k * w_ * .3, y - h_ * .9), (x + k * w_ * .45, y - h_ * .5), (x + k * w_ * .35, y - 6 * s)], w=2 * s, fill=BURLAP_D)
    # bulge details: a small hand, a small face
    cxp, cyp = x + bx * w_, y - h_ * .5 + by * h_
    if bulge > .05 and hand:
        k = bulge
        glow(d, c, circle=(cxp, cyp, 26 * s), col=(80, 56, 32), alpha=.3 * k, blur=8 * s)
        for f_ in range(5):
            a = math.radians(-118 + f_ * 16) if f_ < 4 else math.radians(-10)
            ln = (34 if f_ < 4 else 20) * s * (1.0 if f_ in (1, 2) else .86)
            fx, fy = cxp + math.cos(a) * ln, cyp + math.sin(a) * ln
            line(d, c, [(cxp + math.cos(a) * 8 * s, cyp + math.sin(a) * 8 * s), (fx, fy)], w=6 * s * k, fill=mix(BURLAP, (214, 184, 130), k))
            glow(d, c, circle=(fx, fy + 3 * s, 4 * s), col=(80, 56, 32), alpha=.4 * k, blur=2 * s)
        ell(d, c, cxp, cyp + 6 * s, 14 * s * k, 12 * s * k, fill=mix(BURLAP, (212, 180, 126), k), w=0)
    if face > .05:  # a small face pushing into the cloth from inside: raised brow, nose and cheeks, shadowed sockets, an open mouth
        k = face
        fx, fy = x + .05 * w_, y - h_ * .6
        glow(d, c, circle=(fx, fy, 34 * s), col=(222, 194, 140), alpha=.5 * k, blur=9 * s)
        glow(d, c, circle=(fx, fy + 30 * s, 30 * s), col=(96, 70, 40), alpha=.35 * k, blur=10 * s)   # shadow under the chin
        for side in (-1, 1):
            glow(d, c, circle=(fx + side * 12 * s, fy - 4 * s, 7 * s), col=(92, 66, 38), alpha=.7 * k, blur=3 * s)
            glow(d, c, circle=(fx + side * 16 * s, fy + 10 * s, 8 * s), col=(232, 206, 154), alpha=.5 * k, blur=3 * s)
        glow(d, c, circle=(fx, fy + 4 * s, 5 * s), col=(236, 212, 162), alpha=.8 * k, blur=2 * s)
        glow(d, c, circle=(fx, fy + 16 * s, 5.5 * s), col=(70, 48, 26), alpha=.75 * k, blur=2 * s)
    # the neck: gathered cloth and the rope knot
    nx, ny = x + wob * .3, y - h_ * .95
    if e < .97:
        poly(d, c, [(nx - 18 * s, ny + 6 * s), (nx - 12 * s, ny - 22 * s * (1 - e)), (nx - 22 * s, ny - 34 * s * (1 - e)), (nx + 20 * s, ny - 34 * s * (1 - e)),
                    (nx + 12 * s, ny - 22 * s * (1 - e)), (nx + 18 * s, ny + 6 * s)], BURLAP, w=3 * s)
        for k in (-1, 0, 1):
            line(d, c, [(nx + k * 8 * s, ny - 30 * s * (1 - e)), (nx + k * 6 * s, ny)], w=1.6 * s, fill=BURLAP_D)
        if tied > .05:
            rrect(d, c, nx - 16 * s, ny - 14 * s, nx + 16 * s, ny - 4 * s, 4 * s, fill=ROPE, w=2.5 * s)
            line(d, c, [(nx + 10 * s, ny - 9 * s), (nx + 30 * s, ny + 10 * s), (nx + 26 * s, ny + 30 * s)], w=6 * s, fill=OUT)
            line(d, c, [(nx + 10 * s, ny - 9 * s), (nx + 30 * s, ny + 10 * s), (nx + 26 * s, ny + 30 * s)], w=3.5 * s, fill=ROPE)


def _sack_top(d, c, x, y, t, s, tied, squirm, empty):
    """Seen from straight above: a round lump, the gathered neck in the middle, the rope."""
    e = empty
    wob = math.sin(t * 13) * 4 * s * squirm
    r = (58 + 16 * e) * s
    pts = [(x + math.cos(a) * r * (1 + .07 * math.sin(a * 3 + 1) + wob * .004 * math.sin(a * 5 + t * 8)),
            y + math.sin(a) * r * (.92 + .06 * math.cos(a * 4))) for a in [i * math.pi / 18 for i in range(36)]]
    poly(d, c, pts, mix(BURLAP, shade(BURLAP, .9), e), w=3 * s)
    if e < .3:
        glow(d, c, circle=(x + 8 * s, y + 8 * s, r * .8), col=(110, 84, 50), alpha=.3, blur=r * .3)
    for k in range(10):  # folds running into the neck
        a = k * math.pi / 5 + .3
        line(d, c, [(x + math.cos(a) * r * .85, y + math.sin(a) * r * .8), (x + math.cos(a) * r * .25, y + math.sin(a) * r * .22)],
             w=1.8 * s, fill=BURLAP_D)
    ell(d, c, x, y, 16 * s * (1 - .5 * e), 14 * s * (1 - .5 * e), fill=shade(BURLAP, .85), w=2.5 * s)
    if e > .1:  # flat and empty: the mouth gapes, dark inside
        ell(d, c, x, y, 20 * s * e, 15 * s * e, fill=(30, 22, 16), w=2 * s)


# ------------------------------------------------------------------ the thing under the seats
def crawler(d, c, x, y, t=0.0, s=1.0, adv=0.0, look=0.0, dim=.6, **_):
    """Low on the floor: a long pale arm sliding forward along the floor, the head pressed low behind it, two pinpoint eyes."""
    col = mix((170, 170, 164), (40, 40, 46), dim)
    col_d = shade(col, .8)
    # x, y = the head's floor point; the arm reaches to the left (towards -x on screen) by adv
    hx, hy = x, y - 22 * s
    reach = (60 + 240 * adv) * s
    sh = (hx - 24 * s, hy + 6 * s)
    el = (hx - reach * .55, hy - 18 * s + math.sin(t * 3) * 3 * s)
    hand = (hx - reach, y - 6 * s)
    limb(d, c, (hx + 10 * s, hy + 4 * s), (hx + 160 * s, y - 6 * s), 34 * s, col_d)   # the body stretched out behind
    for k in range(4):
        arc(d, c, hx + (50 + k * 26) * s, hy + 4 * s, 14 * s, 200, 340, w=2 * s, fill=shade(col_d, .75))   # spine knobs
    limb(d, c, sh, el, 18 * s, col)
    limb(d, c, el, hand, 15 * s, col)
    for f_ in range(4):
        a = math.radians(180 + (f_ - 1.5) * 9)
        tip = (hand[0] + math.cos(a) * 44 * s, hand[1] + math.sin(a) * 8 * s + (f_ - 1.5) * 4 * s)
        line(d, c, [hand, tip], w=7 * s, fill=OUT)
        line(d, c, [hand, tip], w=4.5 * s, fill=col)
    ell(d, c, hx, hy, 30 * s, 22 * s, fill=col, w=3 * s)
    for side in (-1, 1):
        ell(d, c, hx - 8 * s + side * 10 * s, hy - 3 * s, 4 * s, 3 * s, fill=(10, 10, 12), w=0)
        circ(d, c, hx - 7 * s + side * 10 * s, hy - 4 * s, 1.2 * s, fill=(240, 240, 230), w=0)
    ell(d, c, hx - 6 * s, hy + 12 * s, 7 * s, 5 * s, fill=(20, 12, 14), w=1.5 * s)   # a small open mouth


# ------------------------------------------------------------------ first person from above: untying the knot
def untie(d, c, k, slip, t, cx_=360, cy_=640, s=1.0):
    """Nico's hands come in from the bottom of the frame and work the knot loose; the man's gloved hand in its red sleeve
    rests on the rope (from the top left) and slips off as slip goes 0..1."""
    # the man's hand: red sleeve with a white cuff from the top-left, a white glove resting on the rope
    gx0, gy0 = cx_ - 150 * s, cy_ - 120 * s
    gx = gx0 - 230 * s * slip
    gy = gy0 - 170 * s * slip
    kx, ky = cx_, cy_
    line(d, c, [(gx0 - 40 * s, gy0 - 20 * s), (kx - 30 * s, ky - 20 * s + 20 * k * s), (kx, ky)], w=14 * s, fill=OUT)
    line(d, c, [(gx0 - 40 * s, gy0 - 20 * s), (kx - 30 * s, ky - 20 * s + 20 * k * s), (kx, ky)], w=9 * s, fill=ROPE)
    limb(d, c, (cx_ - 520 * s, cy_ - 520 * s), (gx - 40 * s, gy - 40 * s), 70 * s, RED)
    circ(d, c, gx - 38 * s, gy - 38 * s, 40 * s, fill=FUR, w=3 * s)
    ell(d, c, gx, gy, 46 * s, 36 * s, fill=(236, 234, 228), w=3 * s)
    for f_ in range(4):
        a = math.radians(30 + f_ * 16)
        p1 = (gx + math.cos(a) * 40 * s, gy + math.sin(a) * 40 * s)
        line(d, c, [(gx, gy), p1], w=20 * s, fill=OUT)
        line(d, c, [(gx, gy), p1], w=15 * s, fill=(236, 234, 228))
    # loops of the knot opening
    for i in range(3):
        a = i * 2.1 + k * 1.5
        rr = (14 + 26 * k) * s
        ell(d, c, kx + math.cos(a) * rr * .6, ky + math.sin(a) * rr * .5, rr * .7, rr * .45, fill=None, outline=OUT, w=9 * s)
        ell(d, c, kx + math.cos(a) * rr * .6, ky + math.sin(a) * rr * .5, rr * .7, rr * .45, fill=None, outline=ROPE, w=5 * s)
    # Nico's hands: orange sleeves from the bottom edge, fingers pinching the loops
    for side in (-1, 1):
        hx = kx + side * (52 - 12 * math.sin(t * 6 + side) * (1 - k)) * s
        hy = ky + 46 * s
        wx_, wy_ = hx + side * 26 * s, hy + 64 * s
        bx_, by_ = kx + side * 230 * s, cy_ + 560 * s
        ang = math.atan2(by_ - wy_, bx_ - wx_)
        nx, ny = -math.sin(ang), math.cos(ang)
        poly(d, c, [(wx_ + nx * 40 * s, wy_ + ny * 40 * s), (bx_ + nx * 110 * s, by_ + ny * 110 * s), (bx_ - nx * 110 * s, by_ - ny * 110 * s),
                    (wx_ - nx * 40 * s, wy_ - ny * 40 * s)], (226, 98, 42), w=4 * s)
        poly(d, c, [(wx_ + nx * 42 * s, wy_ + ny * 42 * s), (wx_ + nx * 46 * s + math.cos(ang) * 30 * s, wy_ + ny * 46 * s + math.sin(ang) * 30 * s),
                    (wx_ - nx * 46 * s + math.cos(ang) * 30 * s, wy_ - ny * 46 * s + math.sin(ang) * 30 * s), (wx_ - nx * 42 * s, wy_ - ny * 42 * s)], (176, 70, 30), w=3 * s)
        ell(d, c, hx, hy + 10 * s, 36 * s, 44 * s, fill=ch.SKIN, w=3 * s)
        for f_ in range(3):
            fx = hx - side * (6 + f_ * 12) * s
            line(d, c, [(fx, hy - 10 * s), (fx - side * 6 * s, hy - 48 * s + f_ * 6 * s)], w=19 * s, fill=OUT)
            line(d, c, [(fx, hy - 10 * s), (fx - side * 6 * s, hy - 48 * s + f_ * 6 * s)], w=14 * s, fill=ch.SKIN)
        line(d, c, [(hx - side * 30 * s, hy + 6 * s), (hx - side * 44 * s, hy - 24 * s)], w=18 * s, fill=OUT)
        line(d, c, [(hx - side * 30 * s, hy + 6 * s), (hx - side * 44 * s, hy - 24 * s)], w=13 * s, fill=ch.SKIN)


ACTORS = {"santa_man": santa_man, "sack": sack, "crawler": crawler}
