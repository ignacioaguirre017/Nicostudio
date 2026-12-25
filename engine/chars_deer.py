"""'The Fifth Reindeer' (ep027): the farm's four real reindeer, and the fifth one.

reindeer(d, c, x, y, t, s, face=1|-1 (profile, the way its head points), head 0..1 (head down to the snow), shake 0..1
  (head shaking), shiver, walk, look (eye), tint) - a real reindeer, seen from the side. (x, y) = the ground under its middle.
fifth(d, c, x, y, t, s, face=1|-1 (which way the body points), rise 0..1 (from four legs up onto its hind legs),
  walk, step (upright walking), head_turn 0..1 (0 = head in profile like a deer, 1 = the face turned straight at us),
  blink 0..1, smile 0..1 (a wide human smile with flat teeth; the head stretches with it), curl 0..1 (the antler tips bend like
  fingers), hands 0..1 (the antlers open into two huge grey hands), snow 0..1 (snow lying on its back), look_x / look_y (eyes)).
fifth_face(d, c, x, y, s, ...): the head only, face on (close-ups), with antlers / hands.
grab_hands(d, c, k, t): its two huge hands closing over the camera (first person).
"""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, lerp, ease

FUR = (126, 100, 80)
FUR_D = (98, 78, 62)
BELLY = (196, 184, 166)
MANE = (228, 220, 202)
LEG = (84, 68, 56)
HOOF = (40, 34, 30)
NOSE = (44, 34, 32)
ANT = (196, 178, 140)
GREYF = (150, 146, 140)       # the fifth: a dull grey-brown that is not quite fur
GREYF_D = (118, 114, 110)
SKINH = (176, 172, 166)       # its hands


def _rot(px, py, cx, cy, a):
    ca, sa = math.cos(a), math.sin(a)
    return (cx + (px - cx) * ca - (py - cy) * sa, cy + (px - cx) * sa + (py - cy) * ca)


def _leg(d, c, top, foot, w1, w2, col, hoof=HOOF, knee_k=.5, kdx=0.0, s=1.0):
    kx = lerp(top[0], foot[0], knee_k) + kdx
    ky = lerp(top[1], foot[1], knee_k)
    limb(d, c, top, (kx, ky), w1, col)
    limb(d, c, (kx, ky), (foot[0], foot[1] - 8 * s), w2, shade(col, .85))
    poly(d, c, [(foot[0] - 9 * s, foot[1] - 12 * s), (foot[0] + 9 * s, foot[1] - 12 * s), (foot[0] + 11 * s, foot[1]),
                (foot[0] - 11 * s, foot[1])], hoof, w=2.4 * s)


def reindeer(d, c, x, y, t=0.0, s=1.0, face=1, head=0.0, shake=0.0, shiver=False, walk=0.0, look=0.0, ph=0.0, antlers=0.3, **kw):
    f = 1 if face >= 0 else -1
    jit = math.sin(t * 50 + ph) * 2.0 * s if shiver else 0.0
    x = x + jit
    X = lambda u: x + f * u * s       # local (u forward, v up) -> screen
    Y = lambda v: y - v * s
    sw = math.sin(t * 6.5 + ph) * walk
    # far legs (darker), body, near legs
    legs = [(98, 1), (-108, -1), (80, -1), (-92, 1)]
    for i, (lx, phs) in enumerate(legs):
        far = i < 2
        col = shade(LEG, .78) if far else LEG
        top = (X(lx), Y(150))
        fx_ = lx + phs * sw * 26
        lift = max(0.0, phs * math.sin(t * 6.5 + ph)) * 12 * walk
        foot = (X(fx_ + (-6 if far else 6)), Y(lift))
        _leg(d, c, top, foot, 22 * s, 13 * s, col, kdx=f * (6 if lx > 0 else -6) * s, s=s)
        if i == 1:
            # body after the far legs
            ell(d, c, X(0), Y(178), 150 * s, 58 * s, fill=FUR, w=3 * s)
            ell(d, c, X(4), Y(146), 118 * s, 20 * s, fill=BELLY, w=0)            # pale belly
            ell(d, c, X(96), Y(184), 44 * s, 46 * s, fill=FUR, w=0)             # shoulders
            ell(d, c, X(-142), Y(186), 22 * s, 30 * s, fill=(238, 232, 220), w=2.4 * s)  # white rump
            poly(d, c, [(X(-150), Y(206)), (X(-170), Y(200)), (X(-152), Y(190))], (238, 232, 220), w=2 * s)  # tail
    # neck + head (rotates down to the snow with head; shakes side to side)
    ang = f * math.radians(62 * head) + f * math.radians(math.sin(t * 9 + ph) * 18 * shake)
    pv = (X(110), Y(196))
    def R(u, v):
        return _rot(X(u), Y(v), pv[0], pv[1], ang)
    neck = [R(96, 170), R(140, 176), R(176, 270), R(146, 296), R(118, 270), R(104, 220)]
    poly(d, c, neck, FUR_D, w=3 * s)
    poly(d, c, [R(100, 176), R(122, 168), R(140, 230), R(124, 250), R(110, 220)], MANE, w=2.4 * s)  # pale mane under the neck
    hd = [R(142, 304), R(176, 306), R(236, 276), R(240, 262), R(218, 256), R(172, 262), R(140, 280)]
    poly(d, c, hd, FUR, w=3 * s)
    circ(d, c, *R(236, 268), 7 * s, fill=NOSE, w=0)
    ex, ey = R(170, 288)
    circ(d, c, ex, ey, 5.5 * s, fill=(20, 16, 16), w=0)
    circ(d, c, ex + f * 1.5 * s, ey - 1.5 * s, 1.6 * s, fill=(240, 240, 240), w=0)
    poly(d, c, [R(148, 300), R(128, 330), R(140, 334), R(160, 304)], FUR_D, w=2.4 * s)  # ear
    if antlers > 0:  # short winter stubs (they shed their big antlers)
        for k in (0, 1):
            a0 = R(158 + k * 6, 306)
            a1 = R(150 + k * 6 - 6 * antlers, 306 + 34 * antlers)
            a2 = R(166 + k * 6, 306 + 46 * antlers)
            line(d, c, [a0, a1, a2], w=6 * s, fill=OUT)
            line(d, c, [a0, a1, a2], w=3.5 * s, fill=ANT)


# ------------------------------------------------------------------ the fifth
def _antler_pts(side, s, hands, curl, t):
    """One antler (side -1 left / +1 right of the head top, front view) as polylines in px at s=1 from its base.
    hands 0 = a branching antler; 1 = a long grey arm ending in a hand (palm and five jointed fingers): every tine is one
    finger, the beam is the arm."""
    beam_a = [(18, 0), (62, -66), (88, -160), (80, -250)]
    beam_h = [(24, 0), (60, -70), (92, -150), (96, -188)]
    beam = [(side * lerp(a[0], b[0], hands), lerp(a[1], b[1], hands)) for a, b in zip(beam_a, beam_h)]
    # (antler base, antler angle (deg, 0 = up, + = outwards), antler length) -> (finger base, finger angle, finger length)
    pairs = [(((40, -34), 58, 66), ((118, -176), 30, 108)),    # brow tine -> little finger
             (((75, -112), 62, 80), ((108, -190), 13, 124)),   # -> ring finger
             (((84, -150), -32, 66), ((78, -190), -15, 118)),  # inner tine -> index finger
             (((84, -205), 55, 58), ((70, -146), -62, 82)),    # -> thumb
             (((80, -250), -12, 64), ((94, -196), -1, 132))]   # the beam's tip -> middle finger
    out = []
    for i, ((ba, aa, la), (bh, ah, lh)) in enumerate(pairs):
        bx, by = side * lerp(ba[0], bh[0], hands), lerp(ba[1], bh[1], hands)
        ang = math.radians(-90 + side * lerp(aa, ah, hands))
        L = lerp(la, lh, hands)
        pts = [(bx, by)]
        a = ang
        for j in range(3):  # three joints; curl bends them inwards like fingers closing
            bend = curl * (.28 + .2 * j) * (-side if i != 3 else side) + math.sin(t * 1.7 + j + i + side) * .03 * curl
            a += bend
            pts.append((pts[-1][0] + math.cos(a) * L / 3, pts[-1][1] + math.sin(a) * L / 3))
        out.append(pts)
    return beam, out


def _antler(d, c, hx, hy, s, side, hands, curl, t):
    beam, tines = _antler_pts(side, s, hands, curl, t)
    P = lambda q: (hx + q[0] * s, hy + q[1] * s)
    col = mix(ANT, SKINH, min(1.0, hands * 1.3))
    wb = lerp(9, 18, hands) * s
    wt = lerp(6, 12, hands) * s
    pts = [P(q) for q in beam]
    line(d, c, pts, w=wb + 4 * s, fill=OUT)
    line(d, c, pts, w=wb, fill=col)
    pk = max(0.0, (hands - .25) / .75)
    pc = P((side * 94, -168))
    if pk > 0:  # the palm grows at the end of the arm
        ell(d, c, pc[0], pc[1], 34 * s * pk, 42 * s * pk, fill=col, w=3 * s)
    for tn in tines:
        q = [P(z) for z in tn]
        line(d, c, q, w=wt + 4 * s, fill=OUT)
        line(d, c, q, w=wt, fill=col)
        if hands > .5:
            for z in q[1:-1]:
                circ(d, c, z[0], z[1], wt * .52, fill=shade(col, .9), w=0)   # knuckles
    if pk > 0:
        ell(d, c, pc[0], pc[1], 31 * s * pk, 39 * s * pk, fill=col, w=0)
        line(d, c, [pts[-2], pts[-1]], w=wb, fill=col)
        arc(d, c, pc[0], pc[1] + 8 * s, 15 * s * pk, 200, 340, w=1.8 * s, fill=shade(col, .75))  # palm crease


def fifth_face(d, c, hx, hy, s, t=0.0, blink=0.0, smile=0.0, look_x=0.0, look_y=0.0, curl=0.0, hands=0.0, snow=0.0, ant=True,
               dim=0.0):
    """The head face on: a long deer face, but both eyes on the front like a person's. (hx, hy) = the middle of the eyes."""
    st = 1.0 + .32 * smile        # the head stretches down with the smile
    fur = mix(GREYF, (60, 58, 60), dim)
    if ant:
        for side in (-1, 1):
            _antler(d, c, hx + side * 26 * s, hy - 52 * s, s, side, hands, curl, t)
    for side in (-1, 1):  # ears out to the sides
        poly(d, c, [(hx + side * 40 * s, hy - 30 * s), (hx + side * 96 * s, hy - 54 * s), (hx + side * 100 * s, hy - 40 * s),
                    (hx + side * 46 * s, hy - 12 * s)], shade(fur, .9), w=3 * s)
        poly(d, c, [(hx + side * 50 * s, hy - 28 * s), (hx + side * 88 * s, hy - 46 * s), (hx + side * 52 * s, hy - 20 * s)],
             (190, 160, 150), w=0)
    face = [(hx - 52 * s, hy - 50 * s), (hx + 52 * s, hy - 50 * s), (hx + 58 * s, hy + 4 * s), (hx + 40 * s, hy + 80 * s * st),
            (hx + 30 * s, hy + 128 * s * st), (hx - 30 * s, hy + 128 * s * st), (hx - 40 * s, hy + 80 * s * st), (hx - 58 * s, hy + 4 * s)]
    poly(d, c, face, fur, w=3.5 * s)
    poly(d, c, [(hx - 18 * s, hy - 46 * s), (hx + 18 * s, hy - 46 * s), (hx + 14 * s, hy + 90 * s * st), (hx - 14 * s, hy + 90 * s * st)],
         shade(fur, 1.1), w=0)  # the paler stripe down the nose
    if snow > 0:
        poly(d, c, [(hx - 46 * s, hy - 50 * s), (hx + 46 * s, hy - 50 * s), (hx + 30 * s, hy - 40 * s), (hx - 30 * s, hy - 40 * s)],
             mix(fur, (240, 244, 252), snow), w=0)
    # the eyes: on the front, white with a dark iris, human lids
    for side in (-1, 1):
        ex, ey = hx + side * 24 * s, hy
        ell(d, c, ex, ey, 15 * s, 11 * s, fill=(246, 244, 236), w=3 * s)
        circ(d, c, ex + look_x * 6 * s, ey + look_y * 4 * s, 7 * s, fill=(60, 44, 30), w=0)
        circ(d, c, ex + look_x * 6 * s, ey + look_y * 4 * s, 3.6 * s, fill=OUT, w=0)
        circ(d, c, ex + look_x * 6 * s - 2 * s, ey + look_y * 4 * s - 2.5 * s, 1.6 * s, fill=(255, 255, 255), w=0)
        if blink > 0:  # the lid comes down over the eye
            lid = ey - 12 * s + 24 * s * blink
            poly(d, c, [(ex - 17 * s, ey - 13 * s), (ex + 17 * s, ey - 13 * s), (ex + 17 * s, lid), (ex - 17 * s, lid)], fur, w=0)
            line(d, c, [(ex - 15 * s, lid), (ex + 15 * s, lid)], w=3 * s)
        arc(d, c, ex, ey - 2 * s, 18 * s, 205, 335, w=2.6 * s)
    # muzzle + nose
    my = hy + 112 * s * st
    ell(d, c, hx, my, 30 * s, 18 * s, fill=NOSE, w=3 * s)
    for side in (-1, 1):
        ell(d, c, hx + side * 11 * s, my + 2 * s, 5 * s, 7 * s, fill=(16, 12, 12), w=0)
    # mouth: a thin line under the nose, or a wide human smile with flat teeth
    mo = my + 22 * s
    if smile <= 0.02:
        line(d, c, [(hx - 14 * s, mo), (hx + 14 * s, mo)], w=3 * s)
    else:
        k = smile
        wdt = (16 + 36 * k) * s
        hh = 22 * s * k
        top = [(hx - wdt, mo - 4 * s * k), (hx + wdt, mo - 4 * s * k)]
        bot = [(hx + wdt - 2 * wdt * i / 10, mo - 4 * s * k + math.sin(math.pi * i / 10) * hh * 1.4) for i in range(11)]
        poly(d, c, top + bot[1:-1], (248, 246, 236), w=3.2 * s)
        line(d, c, [(hx - wdt * .9, mo + hh * .35), (hx + wdt * .9, mo + hh * .35)], w=1.8 * s, round_caps=False)
        for i in range(1, 8):
            xx = hx - wdt + 2 * wdt * i / 8
            line(d, c, [(xx, mo - 3 * s * k), (xx, mo + hh * .7)], w=1.4 * s, round_caps=False)
        for side in (-1, 1):  # the cheeks pull up with it
            arc(d, c, hx + side * (wdt + 2 * s), mo - 8 * s, 7 * s, 90 if side < 0 else -60, 240 if side < 0 else 90, w=2.4 * s)


def fifth(d, c, x, y, t=0.0, s=1.0, face=1, rise=0.0, walk=0.0, step=0.0, head_turn=1.0, blink=0.0, smile=0.0, curl=0.0, hands=0.0,
          snow=0.0, look_x=0.0, look_y=0.0, shake=0.0, ph=0.0, dim=0.0, legs_k=1.18, ant=True, **kw):
    """The fifth reindeer, seen from the side (its head turned to us). rise lifts it onto its hind legs."""
    f = 1 if face >= 0 else -1
    fur = mix(GREYF, (60, 58, 60), dim)
    fur_d = mix(GREYF_D, (50, 48, 50), dim)
    legc = mix((92, 86, 82), (44, 42, 44), dim)
    r = ease(max(0.0, min(1.0, rise)))
    LH = 150 * legs_k                 # leg length (taller than a real one)
    # pivot: the hind hips; the body turns up around them
    hip = (x - f * 100 * s, y - LH * s)
    a = -f * r * math.radians(80)
    def B(u, v):  # a point of the body (u forward from the middle, v up from the ground) after rising
        px, py = x + f * u * s, y - v * s
        return _rot(px, py, hip[0], hip[1], a)
    sw = math.sin(t * 6.0 + ph) * walk
    upw = math.sin(t * 5.0 + ph) * step       # upright steps
    # hind legs (stay on the ground): far one first
    for i, phs in enumerate((1, -1)):
        far = i == 0
        col = shade(legc, .8) if far else legc
        top = B(-100 + (6 if far else -6), LH)
        fx_ = x - f * (100 + (6 if far else -6)) * s + f * phs * (sw * 26 + upw * 30) * s
        lift = max(0.0, phs * math.sin(t * 6.0 + ph)) * 12 * walk + max(0.0, phs * math.sin(t * 5.0 + ph)) * 16 * step
        _leg(d, c, top, (fx_, y - lift * s), 22 * s, 12 * s, col, knee_k=.45, kdx=-f * 10 * s, s=s)
    # far front leg
    def front_leg(far):
        col = shade(legc, .8) if far else legc
        top = B(92 + (6 if far else -6), LH)
        if r < .02:
            fx_ = x + f * (92 + (6 if far else -6)) * s + f * (1 if far else -1) * sw * 26 * s
            lift = max(0.0, (1 if far else -1) * math.sin(t * 6.0 + ph)) * 12 * walk
            foot = (fx_, y - lift * s)
        else:  # lifted off the ground it hangs down from the chest like an arm, hoof dangling
            down = (top[0] + f * 20 * s * (1 - r), top[1] + LH * s * (1 - .25 * r))
            fx0 = x + f * (92 + (6 if far else -6)) * s
            foot = (lerp(fx0, down[0], min(1.0, r * 1.6)), lerp(y, down[1], min(1.0, r * 1.6)))
            foot = (foot[0] + math.sin(t * 2.2 + (1 if far else 0)) * 4 * s * r, foot[1])
        _leg(d, c, top, foot, 20 * s, 11 * s, col, knee_k=.5, kdx=f * 8 * s * (1 - r) - f * 14 * s * r, s=s)
    front_leg(True)
    # body: long, thin, ribs showing
    body = []
    for i in range(28):  # a long thin body with the spine showing (hunched over the shoulders)
        th = i / 28 * 2 * math.pi
        u = 148 * math.cos(th)
        v = LH + 38 + 34 * math.sin(th) + (10 * max(0.0, math.sin(th)) * max(0.0, math.cos(th)) if True else 0)
        body.append(B(u, v))
    poly(d, c, body, fur, w=3 * s)
    for i in range(6):  # spine bumps
        u = -110 + i * 40
        circ(d, c, *B(u, LH + 66 + 2 * math.sin(i)), 4 * s, fill=fur_d, w=0)
    for i in range(5):  # ribs
        u = -20 + i * 22
        line(d, c, [B(u, LH + 62), B(u - 8, LH + 18)], w=2.2 * s, fill=fur_d)
    poly(d, c, [B(-150, LH + 26), B(-160, LH + 52), B(-128, LH + 60), B(-120, LH + 24)], mix((230, 226, 216), fur, .3), w=2.4 * s)  # rump
    if snow > 0:  # snow that settled on its back and never melted
        poly(d, c, [B(-128, LH + 56), B(-60, LH + 69), B(0, LH + 72), B(70, LH + 72), B(124, LH + 58), B(110, LH + 52), B(0, LH + 62), B(-120, LH + 48)],
             mix(fur, (242, 246, 252), snow), w=0)
    front_leg(False)
    # neck up to the head: it always points up (when it stands up the neck stays upright on top of the body)
    nb = B(124, LH + 56)
    vx, vy = f * (34 - 26 * r) * s, -100 * s
    nt = (nb[0] + vx, nb[1] + vy)
    nx_, ny_ = -vy / 100 / s, vx / 100 / s  # unit-ish normal
    wn0, wn1 = 30 * s, 20 * s
    nk = [(nb[0] - nx_ * wn0 * f, nb[1] - ny_ * wn0 * f), (nb[0] + nx_ * wn0 * f, nb[1] + ny_ * wn0 * f),
          (nt[0] + nx_ * wn1 * f, nt[1] + ny_ * wn1 * f), (nt[0] - nx_ * wn1 * f, nt[1] - ny_ * wn1 * f)]
    poly(d, c, nk, fur_d, w=3 * s)
    poly(d, c, [(nb[0] + f * 12 * s, nb[1]), (nb[0] + f * 26 * s, nb[1] - 6 * s), (nt[0] + f * 14 * s, nt[1] + 30 * s),
                (nt[0] + f * 4 * s, nt[1] + 34 * s)], mix(MANE, fur, .45), w=2.2 * s)
    hx, hy = nt[0] + f * 6 * s, nt[1] - 8 * s
    kw.get("_out", {}).update(head=(hx, hy))
    sh = math.sin(t * 9 + ph) * 8 * s * shake
    hs = s * .78
    if head_turn >= .5:
        fifth_face(d, c, hx + sh, hy - 20 * hs, hs, t=t, blink=blink, smile=smile, look_x=look_x, look_y=look_y, curl=curl, hands=hands,
                   snow=snow, dim=dim, ant=ant)
    else:  # still in profile, like a deer (its antlers too big for it)
        u = 1 - head_turn * 2
        R = lambda uu, vv: (hx + sh + f * uu * hs * u, hy - vv * hs)
        poly(d, c, [R(-30, 24), R(10, 30), R(96, 0), R(100, -16), R(70, -22), R(10, -14), R(-30, 4)], fur, w=3 * hs)
        circ(d, c, *R(94, -8), 7 * hs, fill=NOSE, w=0)
        ex, ey = R(18, 10)
        ell(d, c, ex, ey, 9 * hs, 7 * hs, fill=(246, 244, 236), w=2.4 * hs)
        circ(d, c, ex + f * 3 * hs, ey, 4 * hs, fill=OUT, w=0)
        for side in (-1, 1):
            _antler(d, c, hx + sh - f * 6 * hs + side * 8 * hs, hy - 26 * hs, hs, side, hands, curl, t)


def grab_hands(d, c, k=1.0, t=0.0, hx=360.0, hy=560.0, hs=1.0, s=3.0):
    """Its two long grey arms (what were its antlers) rise from the top of its head and come down at the camera: the huge
    hands grip the left and right edges of the frame. (hx, hy, hs) = its face in the scene (moved by the camera zoom);
    the hands' final place is fixed on the screen (the lens)."""
    from .chars_house import _grip_hand
    from .draw import Cam
    e = ease(max(0.0, min(1.0, k)))
    sc_ = Cam(1.0, ss=c.ss)
    def scr(x, y):  # a point of the zoomed scene -> plain screen coordinates
        X, Y = c.p(x, y)
        return (X / c.ss, Y / c.ss)
    z = c.z
    for side in (-1, 1):
        base = scr(hx + side * 26 * hs, hy - 52 * hs)
        up = scr(hx + side * 94 * hs, hy - 168 * hs)          # where the hand was, above its head
        edge = (360 + side * 305, 900)                         # gripping the edge of the frame, right at the lens
        hand = (lerp(up[0], edge[0], e), lerp(up[1], edge[1], e) - math.sin(e * math.pi) * 160)
        sc = lerp(1.25 * hs * z, s, e)
        j1 = (lerp(lerp(base[0], up[0], .5), 360 + side * 190, e), lerp(lerp(base[1], up[1], .5), base[1] - 230, e))
        j2 = (lerp(up[0] - side * 10, 360 + side * 400, e), lerp(up[1] + 20, 430, e))
        w0, w1 = lerp(14 * hs * z, 22, e), lerp(12 * hs * z, 28, e)
        for a_, b_, wa in ((base, j1, w0), (j1, j2, w0), (j2, hand, w1)):
            line(d, sc_, [a_, b_], w=wa + 5, fill=OUT)
            line(d, sc_, [a_, b_], w=wa, fill=SKINH)
        for j in (j1, j2):
            circ(d, sc_, j[0], j[1], w1 * .7, fill=shade(SKINH, .92), w=2)
        _grip_hand(d, sc_, hand[0], hand[1], sc, side, SKINH, g=e)


ACTORS = {"reindeer": reindeer, "fifth": fifth}
