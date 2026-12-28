"""'Open Me' (ep030): the thing that came in the present. Long, thin and grey, folded up small enough for a box; a red ribbon is
still tied round its neck in a bow. Drawn in Nico's car (car coordinates through W_, see sets_garage)."""
import math
from .draw import OUT, limb, poly, circ, ell, line, arc, shade, mix, glow
from .chars_court import _long_hand
from .chars_house import _arm

SK = (170, 172, 168)
SK_D = (138, 140, 136)
RED = (196, 32, 40)


def _face(d, c, hx, hy, s, smile=0.0, eyes=1.0, blink=0.0, look=0.0, tilt=0.0):
    """Its head: smooth, hairless, small wet black eyes, a smile that keeps widening (the head stretches with it)."""
    rx = 36 * s
    ry = (44 + 26 * smile) * s
    cy = hy + 12 * smile * s
    ell(d, c, hx, cy, rx, ry, fill=SK, w=3.5 * s)
    # sunken cheeks
    for sx in (-1, 1):
        arc(d, c, hx + sx * 26 * s, cy + 6 * s, 16 * s, 60 if sx > 0 else 100, 120 if sx > 0 else 160, w=2 * s, fill=SK_D)
    ey = cy - ry * .2
    for sx in (-1, 1):  # deep dark sockets
        ell(d, c, hx + sx * 14 * s, ey, 12 * s, 13 * s, fill=SK_D, w=0)
    line(d, c, [(hx - 2 * s, cy + ry * .08), (hx - 4 * s, cy + ry * .18)], w=2 * s, fill=SK_D)
    line(d, c, [(hx + 3 * s, cy + ry * .08), (hx + 5 * s, cy + ry * .18)], w=2 * s, fill=SK_D)
    for sx in (-1, 1):
        ex = hx + sx * 14 * s + look * 6 * s
        ell(d, c, ex, ey, 7 * s, 9 * s * (1 - blink) + .5, fill=(14, 12, 14), w=2 * s)
        if blink < .7:
            circ(d, c, ex - 3 * s, ey - 4 * s, 2.6 * s, fill=(255, 255, 255), w=0)
    # mouth: a thin line, then a smile wider than the face should allow, full of small flat teeth
    my = cy + ry * .38
    if smile < .05:
        line(d, c, [(hx - 14 * s, my), (hx + 14 * s, my)], w=3.5 * s)
        return
    mw, mh = (13 + 28 * smile) * s, (4 + 24 * smile) * s
    n = 18
    xs = [-1 + 2 * i / n for i in range(n + 1)]
    top = [(hx + mw * u, my - smile * 12 * s * u * u) for u in xs]
    bot = [(hx + mw * u, my - smile * 12 * s * u * u + mh * math.sqrt(max(0.0, 1 - u * u))) for u in xs]
    poly(d, c, top + bot[::-1], (30, 16, 20), w=0)
    nt = 10
    for i in range(nt):
        u0, u1 = -.92 + 1.84 * i / nt, -.92 + 1.84 * (i + 1) / nt
        um = (u0 + u1) / 2
        ty = my - smile * 12 * s * um * um
        th = mh * .3 * math.sqrt(max(0.0, 1 - um * um))
        poly(d, c, [(hx + mw * u0 + .5 * s, ty), (hx + mw * u1 - .5 * s, ty), (hx + mw * u1 - .8 * s, ty + th), (hx + mw * u0 + .8 * s, ty + th)],
             (236, 232, 214), w=1.0 * s)
    line(d, c, top + bot[::-1] + [top[0]], w=3 * s, fill=OUT)


def giftthing(P, d, c, L, t, W_, th):
    """th: lx, lz (where it sits on the back seat), rise 0..1, lean 0..1, smile, eyes, blink, look, wrap 0..1 (its arms come round
    the driver's seat), lunge 0..1 (its face comes at the camera), tint."""
    rise, lean, lunge = th.get("rise", 1.0), th.get("lean", 0.0), th.get("lunge", 0.0)
    lx, lz = th.get("lx", .1), th.get("lz", -.95)
    br = math.sin(t * 1.4) * .008
    # the head's place in the car: low behind the seat -> sitting up tall (its head against the roof) -> forward between the seats
    hy = 1.1 + .55 * rise - .14 * lean + br
    hz = lz + .78 * lean
    hx = lx - .14 * lean
    head = (hx, hy, hz)
    sh = (lx, hy - .3 + .1 * lean, lz + .3 * lean)
    if lunge > 0:
        to = th.get("lunge_to", [-.1, 1.15, .5])
        e = lunge * lunge * (3 - 2 * lunge)
        head = tuple(head[i] + (to[i] - head[i]) * e for i in range(3))
    Wh = W_(*head)
    if P.depth(*Wh) < .06:
        return
    s = P.F / (max(P.depth(*Wh), .06) * 200)
    hxs, hys = P.p(*Wh)
    tint = th.get("tint") or L.mul(*Wh)
    sk = tuple(int(min(255, a * b * 1.15)) for a, b in zip(SK, tint))
    sh_s = P.p(*W_(*sh))
    ss = P.F / (max(P.depth(*W_(*sh)), .06) * 200)
    # a long thin body folded on the seat (mostly hidden behind the front seats)
    hipw = W_(lx, .7, lz - .05)
    if P.depth(*hipw) > .06:
        hp = P.p(*hipw)
        limb(d, c, hp, sh_s, 62 * ss, sk)
    # shoulders and the long neck (folded, too long)
    for sx in (-1, 1):
        sp = P.p(*W_(sh[0] + sx * .2, sh[1] - .02, sh[2]))
        limb(d, c, sh_s, sp, 40 * ss, sk)
    limb(d, c, sh_s, (hxs, hys + 40 * s), 30 * min(s, ss * 1.6), sk)
    # the red ribbon round its neck, tied in a bow
    nk = (sh_s[0] * .45 + hxs * .55, sh_s[1] * .45 + (hys + 40 * s) * .55)
    rw = 30 * min(s, ss * 1.6)
    ell(d, c, nk[0], nk[1], rw * .62, rw * .3, fill=tuple(int(a * b) for a, b in zip(RED, tint)), w=2.5 * s)
    bx, by = nk[0] + rw * .55, nk[1] + rw * .1
    col = tuple(min(255, int(a * b * 1.1)) for a, b in zip(RED, tint))
    for sg in (-1, 1):
        poly(d, c, [(bx, by), (bx + sg * rw * .9, by - rw * .55), (bx + sg * rw * 1.0, by + rw * .35)], col, w=2 * s)
        line(d, c, [(bx, by), (bx + sg * rw * .4, by + rw * 1.1)], w=max(2, rw * .22), fill=col)
    circ(d, c, bx, by, rw * .2, fill=col, w=1.5 * s)
    # its arms round the driver's seat: hands on Nico's shoulders / chest
    wrap = th.get("wrap", 0.0)
    if wrap > 0:
        for sx, tgt in ((-1, th.get("hl_to", [-.62, .98, .16])), (1, th.get("hr_to", [-.12, .98, .16]))):
            s0 = W_(sh[0] + sx * .2, sh[1], sh[2])
            rest = W_(sh[0] + sx * .3, sh[1] - .3, sh[2] + .05)
            tw = W_(*tgt)
            hand = tuple(rest[i] + (tw[i] - rest[i]) * wrap for i in range(3))
            if P.depth(*hand) < .06 or P.depth(*s0) < .06:
                continue
            a, b = P.p(*s0), P.p(*hand)
            hs = P.F / (max(P.depth(*hand), .06) * 200)
            _arm(d, c, a, b, math.dist(a, b) * 1.12, 20 * hs, sk, bend=-sx)
            ang = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
            _long_hand(d, c, b[0], b[1], hs * 1.1, ang + 30 * sx, col=sk, curl=.5)
    _face(d, c, hxs, hys, s, smile=th.get("smile", 0.0), eyes=1.0, blink=th.get("blink", 0.0), look=th.get("look", 0.0))
    # the face is wet and a little shiny under the garage lights
    glow(d, c, circle=(hxs - 16 * s, hys - 30 * s, 14 * s), col=(255, 255, 255), alpha=.18, blur=6 * s)


def rim_fingers(P, d, c, L, t, Wp, hx, hh, hz, k):
    """Long grey fingertips curling up over the box's rim from inside (k 0..1), on the side that faces the camera."""
    cands = [(-1, Wp(0, hh, -hz)), (1, Wp(0, hh, hz))]
    sg = min(cands, key=lambda v: P.depth(*v[1]))[0]
    for i in range(4):
        x = -hx * .55 + i * hx * .36
        base = Wp(x, hh - .05, sg * (hz - .03))
        knuck = Wp(x, hh + .035 * k, sg * (hz - .005))
        tip = Wp(x, hh + .02 * k - .05 * k * k, sg * (hz + .03 * k))
        pts = [base, knuck, tip]
        if not all(P.depth(*q) > .05 for q in pts):
            continue
        sp = [P.p(*q) for q in pts]
        w_ = max(2.0, P.F * .018 / P.depth(*knuck))
        tone = L.tone(SK, *knuck)
        line(d, c, sp, w=w_ + 3, fill=OUT)
        line(d, c, sp, w=w_, fill=tone)
        circ(d, c, sp[2][0], sp[2][1], w_ * .5, fill=shade(tone, .9), w=0)
