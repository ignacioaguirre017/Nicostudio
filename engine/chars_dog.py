"""Characters for 'Biscuit' (ep012): the thing from the lost-dog poster, and Nico's own feet (first person).

biscuit: a hairless, pale, too-long thing that behaves like a dog. Front view only (it always faces the camera
or Nico). pose 0 = on all fours (elbows and knees jutting out like a spider), 1 = sitting like a good dog,
2 = standing up on two legs (2.6 m). Any value in between blends the joints, so it rises smoothly.
It wears a red collar with a round tag and a brass house key.
"""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated
from .chars_camp import hand5, _ik, _limb2
from . import props

SKIN = (216, 206, 200)
SKIN_D = (182, 170, 166)
COLLAR = (190, 36, 40)
TAG = (206, 210, 218)
BRASS = (214, 176, 70)

# joint keyframes (front view, px at s = 1, y up is negative, (0, 0) = the floor point between the feet)
KF = [
    dict(fl=(-62, 0), fr=(62, 0), kl=(-88, -150), kr=(88, -150), hip=(0, -122), sl=(-44, -100), sr=(44, -100),
         hl=(-52, 0), hr=(52, 0), head=(0, -118), tail0=(30, -150), tail1=(120, -215), body=0.0),
    dict(fl=(-52, 0), fr=(52, 0), kl=(-66, -112), kr=(66, -112), hip=(0, -40), sl=(-50, -250), sr=(50, -250),
         hl=(-22, 0), hr=(22, 0), head=(0, -302), tail0=(18, -22), tail1=(110, -8), body=1.0),
    dict(fl=(-26, 0), fr=(26, 0), kl=(-24, -130), kr=(24, -130), hip=(0, -262), sl=(-58, -452), sr=(58, -452),
         hl=(-86, -228), hr=(86, -228), head=(0, -510), tail0=(30, -262), tail1=(120, -200), body=1.0),
]


def _pose(p):
    p = max(0.0, min(2.0, p))
    i = min(1, int(p))
    k = p - i
    k = k * k * (3 - 2 * k)  # ease inside the blend too
    a, b = KF[i], KF[i + 1]
    out = {}
    for key in a:
        if isinstance(a[key], tuple):
            out[key] = (a[key][0] + (b[key][0] - a[key][0]) * k, a[key][1] + (b[key][1] - a[key][1]) * k)
        else:
            out[key] = a[key] + (b[key] - a[key]) * k
    return out


def head(d, c, hx, hy, s, grin=0.0, shine=0.0, look=0.0, blink=0.0, t=0.0):
    """Bald, long head with a too-human face: small staring eyes in dark sockets, a human nose and a wide,
    tight smile that shows its teeth. grin > 0.4 opens the mouth into a huge grin and the whole head
    stretches with the dropping jaw (so the face stays in one piece)."""
    st = max(0.0, grin - 0.4) / 0.6
    ry = 44 * s * (1 + 0.42 * st)
    cy = hy + 18 * s * st
    ell(d, c, hx, cy, 37 * s, ry, fill=SKIN, w=3.5 * s)
    for sx in (-1, 1):  # temples / cheekbones
        arc(d, c, hx + sx * 20 * s, hy + 8 * s, 16 * s, 70 if sx < 0 else 20, 160 if sx < 0 else 110, w=1.8 * s, fill=SKIN_D)
    ey = hy - 8 * s
    for sx in (-1, 1):
        ex = hx + sx * 15 * s
        ell(d, c, ex, ey, 12 * s, 9.5 * s, fill=SKIN_D, w=0)  # sunken sockets
        ell(d, c, ex, ey + 1 * s, 8.5 * s, 6.5 * s * (1 - 0.92 * blink), fill=(246, 244, 236), w=2.2 * s)
        if blink < 0.5:
            pc = mix((14, 14, 16), (220, 255, 210), shine)
            circ(d, c, ex + look * 3.5 * s, ey + 1 * s, 2.8 * s + 1.2 * s * shine, fill=pc, w=0)
            if shine > 0:
                glow(d, c, circle=(ex + look * 3.5 * s, ey + 1 * s, 18 * s), col=(200, 255, 200), alpha=0.5 * shine, blur=6 * s)
        arc(d, c, ex, ey + 9 * s, 8 * s, 20, 160, w=1.6 * s, fill=SKIN_D)  # bags under the eyes
    line(d, c, [(hx, hy - 2 * s), (hx - 4 * s, hy + 12 * s), (hx + 1 * s, hy + 14 * s)], w=2.2 * s, fill=SKIN_D)  # nose
    circ(d, c, hx - 4 * s, hy + 14 * s, 1.6 * s, fill=OUT, w=0)
    circ(d, c, hx + 4 * s, hy + 14 * s, 1.6 * s, fill=OUT, w=0)
    my = hy + 26 * s + 12 * s * st
    mw = (24 + 4 * min(1.0, grin * 2)) * s
    if st <= 0.02:
        # a wide closed smile: lips pulled back over a strip of teeth, deep creases at the corners
        top = [(hx - mw + (2 * mw) * u, my - 2 * s + 5 * s * math.sin(math.pi * u) - 5 * s * (abs(u - 0.5) * 2) ** 2) for u in [i / 10 for i in range(11)]]
        bot = [(px, py + 7 * s * math.sin(math.pi * (i / 10)) + 1 * s) for i, (px, py) in enumerate(top)]
        poly(d, c, top + bot[::-1], (246, 242, 228), w=2.5 * s)
        for i in range(1, 10):
            line(d, c, [top[i], bot[i]], w=1.0 * s, fill=(150, 140, 130), round_caps=False)
        for sx in (-1, 1):
            line(d, c, [(hx + sx * (mw + 1 * s), my - 9 * s), (hx + sx * (mw + 5 * s), my + 2 * s), (hx + sx * (mw + 2 * s), my + 9 * s)],
                 w=1.8 * s, fill=SKIN_D)
    else:
        oh = 36 * s * st
        pts = [(hx - mw, my - 4 * s)]
        for k in range(9):
            a_ = math.pi * k / 8
            pts.append((hx - mw * math.cos(a_), my + math.sin(a_) * oh))
        pts.append((hx + mw, my - 4 * s))
        poly(d, c, pts, (40, 10, 14), w=3 * s)
        n = 12
        for k in range(n):
            u = (k + 0.5) / n
            x = hx - mw + 2 * mw * u
            rect(d, c, x - mw / n * 0.8, my - 3 * s, x + mw / n * 0.8, my + 5 * s, fill=(244, 240, 226), w=1.2 * s)
            yb = my + math.sin(math.pi * u) * oh
            if yb - 8 * s > my + 6 * s:
                rect(d, c, x - mw / n * 0.7, yb - 7 * s, x + mw / n * 0.7, yb, fill=(232, 228, 212), w=1.2 * s)


def collar(d, c, x, y, s, tag="BISCUIT", key=True, t=0.0, swing=0.0):
    """Collar band around the neck at (x, y) with the round tag and a key hanging in front."""
    ell(d, c, x, y, 26 * s, 9 * s, fill=None, outline=OUT, w=9 * s)
    ell(d, c, x, y, 26 * s, 9 * s, fill=None, outline=COLLAR, w=6 * s)
    a = swing * math.sin(t * 6.0) * 0.25
    ring = (x, y + 9 * s)
    circ(d, c, ring[0], ring[1], 3 * s, fill=None, outline=(170, 170, 176), w=1.6 * s)
    tx, ty = ring[0] + math.sin(a) * 14 * s, ring[1] + math.cos(a) * 14 * s
    if key:
        kx, ky = ring[0] + 8 * s + math.sin(a) * 4 * s, ring[1] + 8 * s
        line(d, c, [(kx, ky - 4 * s), (kx + 3 * s, ky + 24 * s)], w=5 * s, fill=BRASS)
        circ(d, c, kx - 1 * s, ky - 5 * s, 7 * s, fill=BRASS, w=1.5 * s)
        circ(d, c, kx - 1 * s, ky - 5 * s, 2.5 * s, fill=SKIN_D, w=0)
        for q in (17, 21):
            line(d, c, [(kx + 2.5 * s, ky + q * s), (kx + 7 * s, ky + q * s)], w=2.5 * s, fill=BRASS)
    circ(d, c, tx, ty, 9 * s, fill=TAG, w=1.8 * s)
    if s > 1.4 and tag:
        props.fit_text(d, c, tag, tx - 7.2 * s, ty - 3.5 * s, tx + 7.2 * s, ty + 3.5 * s, color=(40, 40, 46), max_px=30 * s)


def _foot(d, c, x, y, s, side):
    ell(d, c, x + side * 4 * s, y - 6 * s, 15 * s, 9 * s, fill=SKIN, w=2.5 * s)
    for k in range(4):
        circ(d, c, x + side * 4 * s + (k - 1.5) * 6 * s, y - 1 * s, 3.2 * s, fill=SKIN, w=1.4 * s)


def biscuit(d, c, x, y, t=0.0, s=1.0, pose=0.0, walk=0.0, wag=1.0, grin=0.0, shine=0.0, tilt=0.0, look=0.0,
            hl=None, hr=None, collar_on=True, held=0.0, tag="BISCUIT", key=True, blink=0.0, mode="body", k=0.0,
            arm_from=None, curl=0.0, hunch=0.0):
    """x, y = floor point between its feet. hl / hr = explicit hand positions (screen). held 0..1: the collar
    is off its neck and hangs between its hands. hunch (standing): bends the upper body forward and down
    (under a ceiling), towards us."""
    if mode == "pov_hand":
        _pov_hand(d, c, x, y, s, t, k=k, arm_from=arm_from, curl=curl)
        return
    if mode == "flap_arm":  # a long arm coming in through the pet flap along the floor (seen from inside)
        _flap_arm(d, c, x, y, s, t, arm_from=arm_from, curl=curl)
        return
    if mode == "collar_pov":
        _collar_pov(d, c, x, y, s, t, k=k, tag=tag, grin=grin)
        return
    J = _pose(pose)
    P = {key: (x + v[0] * s, y + v[1] * s) for key, v in J.items() if isinstance(v, tuple)}
    if hunch > 0:  # standing, folded forward under the ceiling: the top of the body comes down / towards us
        for key in ("sl", "sr", "head"):
            P[key] = (P[key][0], P[key][1] + hunch * 70 * s)
        P["head"] = (P["head"][0], P["head"][1] + hunch * 40 * s)
    # crawling: diagonal pairs lift and step; the body bobs
    if walk > 0:
        ph = t * 6.0
        for key, off in (("hl", 0.0), ("fr", 0.0), ("hr", math.pi), ("fl", math.pi)):
            lift = max(0.0, math.sin(ph + off)) * 22 * s * walk
            P[key] = (P[key][0], P[key][1] - lift)
        bob = math.sin(ph * 2) * 4 * s * walk
        for key in ("sl", "sr", "head", "hip", "tail0", "kl", "kr"):
            P[key] = (P[key][0], P[key][1] + bob)
    body = J["body"]
    # tail (behind everything): a thin hairless whip that wags
    wg = math.sin(t * 7.0) * wag
    t0, t1 = P["tail0"], P["tail1"]
    mid = ((t0[0] + t1[0]) / 2 + wg * 30 * s, (t0[1] + t1[1]) / 2)
    tip = (t1[0] + wg * 60 * s, t1[1] + abs(wg) * 8 * s)
    for (a_, b_, wd) in ((t0, mid, 13), (mid, tip, 8)):
        line(d, c, [a_, b_], w=(wd + 4) * s, fill=OUT)
    for (a_, b_, wd) in ((t0, mid, 13), (mid, tip, 8)):
        line(d, c, [a_, b_], w=wd * s, fill=SKIN_D)
    # hind legs: hip -> knee -> foot (the knees jut up and out when it is on all fours)
    for side, kk, ff in ((-1, "kl", "fl"), (1, "kr", "fr")):
        hip = (P["hip"][0] + side * 22 * s, P["hip"][1])
        _limb2(d, c, hip, P[kk], (P[ff][0], P[ff][1] - 6 * s), 22 * s, SKIN_D)
        _foot(d, c, P[ff][0], P[ff][1], s, side)
    # torso: on all fours we look along it (a short rounded mass); sitting / standing: a long thin chest
    sl, sr, hp = P["sl"], P["sr"], P["hip"]
    if body < 0.5:
        k = body * 2
        ell(d, c, (sl[0] + sr[0]) / 2, (sl[1] + hp[1]) / 2 - 6 * s, 58 * s, (40 + 50 * k) * s, fill=SKIN, w=3.5 * s)
    else:
        poly(d, c, [(sl[0] - 8 * s, sl[1] - 4 * s), (sr[0] + 8 * s, sr[1] - 4 * s), (sr[0] - 2 * s, sl[1] + (hp[1] - sl[1]) * 0.45),
                    (hp[0] + 34 * s, hp[1] - 6 * s), (hp[0] + 26 * s, hp[1] + 16 * s),
                    (hp[0] - 26 * s, hp[1] + 16 * s), (hp[0] - 34 * s, hp[1] - 6 * s), (sl[0] + 2 * s, sl[1] + (hp[1] - sl[1]) * 0.45)],
             SKIN, w=3.5 * s)
        for i in range(4):  # ribs
            yy = sl[1] + (hp[1] - sl[1]) * (0.18 + i * 0.1)
            for sx in (-1, 1):
                arc(d, c, hp[0] + sx * 14 * s, yy, 18 * s, 200 if sx < 0 else -20, 340 if sx < 0 else 120, w=1.6 * s, fill=SKIN_D)
    # arms: shoulder -> hand, elbows bending outwards (spider-like on all fours)
    hands = {"hl": hl, "hr": hr}
    for side, sk, hk in ((-1, "sl", "hl"), (1, "sr", "hr")):
        sh = P[sk]
        hand = tuple(hands[hk]) if hands[hk] is not None else P[hk]
        el, hand = _ik(sh, hand, 132 * s, 138 * s, bend=-side)  # elbows always point outwards
        _limb2(d, c, sh, el, hand, 19 * s, SKIN)
        ang = math.degrees(math.atan2(hand[1] - el[1], hand[0] - el[0]))
        if hands[hk] is None and body < 0.5:
            ang = 90 + side * 25  # on the ground: fingers spread forward like paws
        hand5(d, c, hand[0], hand[1] - (6 * s if hands[hk] is None and pose < 1.5 else 0), s * 1.1, ang=ang, col=SKIN,
              spread=1.15, curl=0.2 if hands[hk] is None else 0.5)
    # neck, collar, head (tilted like a curious dog)
    hx, hy = P["head"]
    nk = ((sl[0] + sr[0]) / 2, (sl[1] + sr[1]) / 2)
    if body >= 0.5:
        limb(d, c, (nk[0], nk[1] + 4 * s), (hx, hy + 30 * s), 18 * s, SKIN)

    def draw_head(dd):
        head(dd, c, hx, hy, s, grin=grin, shine=shine, look=look, blink=blink, t=t)
        if collar_on and held <= 0:
            collar(dd, c, hx, hy + 44 * s, s, tag=tag, key=key, t=t, swing=walk + 0.3)
    if abs(tilt) > 0.5:
        rotated(d, c, hx, hy + 40 * s, tilt, draw_head)
    else:
        draw_head(d)
    if held > 0 and hl is not None and hr is not None:  # the collar off, hanging between its hands
        a, b = tuple(hl), tuple(hr)
        sag = 60 * s * held
        pts = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + math.sin(math.pi * u) * sag) for u in [i / 12 for i in range(13)]]
        line(d, c, pts, w=9 * s, fill=OUT)
        line(d, c, pts, w=6 * s, fill=COLLAR)
        mid = pts[6]
        circ(d, c, mid[0], mid[1] + 16 * s, 11 * s, fill=TAG, w=2 * s)
        if s > 1.0:
            props.fit_text(d, c, tag, mid[0] - 9 * s, mid[1] + 12 * s, mid[0] + 9 * s, mid[1] + 20 * s, color=(40, 40, 46), max_px=30 * s)
        for p_ in (a, b):  # fingers closed over the strap
            hand5(d, c, p_[0], p_[1], s * 0.9, ang=90, col=SKIN, spread=0.6, curl=0.9, length=0.7)


def _pov_hand(d, c, x, y, s, t, k=0.0, arm_from=None, curl=0.0):
    """Its own arm, seen from its eyes, reaching forward along the floor: wide where it leaves the bottom of
    the frame (close to us), narrowing to the wrist, the long fingers splayed on the tiles and creeping."""
    ax, ay = arm_from or (x + 90 * s, H + 160)
    dx, dy = x - ax, y - ay
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    w0, w1 = 120 * s, 34 * s
    arm = [(ax + nx * w0, ay + ny * w0), (x + nx * w1, y + 26 * s + ny * w1), (x - nx * w1, y + 26 * s - ny * w1),
           (ax - nx * w0, ay - ny * w0)]
    poly(d, c, arm, SKIN, w=4 * s)
    line(d, c, [((ax + x) / 2 + nx * 30 * s, (ay + y) / 2 + ny * 30 * s), (x + nx * 10 * s, y + 40 * s)], w=2 * s, fill=SKIN_D)
    ell(d, c, x, y, 44 * s, 26 * s, fill=SKIN, w=3 * s)
    for i in range(5):
        a_ = math.radians(-90 + (i - 2) * 24 + (-40 if i == 0 else 0))
        L1 = (54 if i else 38) * s
        L2 = (44 if i else 28) * s
        wig = math.sin(t * 7 + i * 1.3) * 0.3 * curl
        p1 = (x + math.cos(a_) * L1, y + math.sin(a_) * L1 * 0.5)
        b_ = a_ + wig
        p2 = (p1[0] + math.cos(b_) * L2, p1[1] + math.sin(b_) * L2 * 0.42 + 4 * s)
        line(d, c, [(x, y), p1, p2], w=18 * s, fill=OUT)
        line(d, c, [(x, y), p1, p2], w=12 * s, fill=SKIN)
        ell(d, c, p2[0], p2[1], 6 * s, 4 * s, fill=(238, 230, 222), w=1.4 * s)  # long nails


def _flap_arm(d, c, x, y, s, t, arm_from=None, curl=0.0):
    ax, ay = arm_from
    dx, dy = x - ax, y - ay
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    w0, w1 = 21 * s, 15 * s
    poly(d, c, [(ax + nx * w0, ay + ny * w0), (x + nx * w1, y + ny * w1), (x - nx * w1, y - ny * w1), (ax - nx * w0, ay - ny * w0)],
         SKIN, w=3 * s)
    ang = math.degrees(math.atan2(dy, dx))
    wig = math.sin(t * 6.0) * 0.35 * curl
    hand5(d, c, x, y, s * 1.15, ang=ang + 8 * math.sin(t * 3.0) * curl, col=SKIN, spread=1.35, curl=0.15 + wig, length=1.1)


def _collar_pov(d, c, x, y, s, t, k=0.0, tag="NICO", grin=1.0):
    """The end: its face above, the open collar held out in both hands coming at us and closing round the
    camera (k 0..1). The hands grip the strap at the frame edges and pull it in."""
    hs0 = s * (1.0 + 1.3 * k)
    sp = 220 + 520 * max(0.0, k - 0.55) / 0.45  # past k = 0.55 the hands go wide: wrapping round us
    hyc = y - 300 * hs0 * 0.62
    hsz = 3.2 * hs0
    # its neck and bony shoulders under the face; the arms go from the shoulders to the hands on the strap
    sw_ = 150 * hsz / 3.2
    shy = hyc + 160 * hsz / 3.2
    poly(d, c, [(x - 22 * hsz, hyc + 30 * hsz), (x + 22 * hsz, hyc + 30 * hsz), (x + sw_ * 1.6, shy + 40 * hsz),
                (x + sw_ * 1.7, H + 400), (x - sw_ * 1.7, H + 400), (x - sw_ * 1.6, shy + 40 * hsz)], SKIN_D, w=4 * hsz / 3.2)
    head(d, c, x, hyc, hsz, grin=grin, shine=0.0, t=t)  # its face, right over us
    ARM_SH = ((x - sw_ * 1.45, shy + 50 * hsz), (x + sw_ * 1.45, shy + 50 * hsz))
    yy = y + 120 * k
    hs = s * (1.0 + 1.3 * k)
    a, b = (x - sp * hs / s * 0.55 - 120, yy), (x + sp * hs / s * 0.55 + 120, yy)
    sag = 120 * hs * (1 - 0.4 * k)
    pts = [(a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u + math.sin(math.pi * u) * sag) for u in [i / 16 for i in range(17)]]
    line(d, c, pts, w=30 * hs, fill=OUT)
    line(d, c, pts, w=22 * hs, fill=COLLAR)
    for i in range(1, 16, 3):  # stitches
        p_ = pts[i]
        circ(d, c, p_[0], p_[1], 2.2 * hs, fill=(240, 200, 190), w=0)
    mid = pts[8]
    circ(d, c, mid[0], mid[1] + 18 * hs, 10 * hs, fill=None, outline=(170, 170, 176), w=3 * hs)
    tx, ty = mid[0] + math.sin(t * 4) * 6 * hs, mid[1] + 62 * hs
    circ(d, c, tx, ty, 40 * hs, fill=TAG, w=4 * hs)
    circ(d, c, tx - 12 * hs, ty - 14 * hs, 8 * hs, fill=(240, 244, 250), w=0)
    props.fit_text(d, c, tag, tx - 30 * hs, ty - 14 * hs, tx + 30 * hs, ty + 14 * hs, color=(30, 30, 36), max_px=60 * hs)
    for p_, side in ((a, -1), (b, 1)):  # the hands closed round the strap ends, arms coming from its shoulders
        arm = ARM_SH[0] if side < 0 else ARM_SH[1]
        line(d, c, [arm, p_], w=60 * hs, fill=OUT)
        line(d, c, [arm, p_], w=50 * hs, fill=SKIN)
        ell(d, c, p_[0], p_[1], 34 * hs, 40 * hs, fill=SKIN, w=3 * hs)
        for f in range(4):
            fx_ = p_[0] - side * (6 + f * 12) * hs * 0.5
            line(d, c, [(fx_ - side * 24 * hs, p_[1] - 30 * hs + f * 16 * hs), (fx_ + side * 22 * hs, p_[1] - 26 * hs + f * 16 * hs)],
                 w=18 * hs, fill=OUT)
            line(d, c, [(fx_ - side * 24 * hs, p_[1] - 30 * hs + f * 16 * hs), (fx_ + side * 22 * hs, p_[1] - 26 * hs + f * 16 * hs)],
                 w=12 * hs, fill=SKIN)


def pov_feet(d, c, x, y, t=0.0, s=1.0, shiver=False, step=0.0):
    """Nico's own legs and sneakers seen from his eyes, at the bottom of the frame (x, y = between the toes)."""
    jit = math.sin(t * 50) * 2.0 * s if shiver else 0.0
    for side in (-1, 1):
        fx = x + side * 70 * s + jit
        fy = y - (step * 30 * s if side > 0 else 0)
        poly(d, c, [(fx - 58 * s, H + 300), (fx + 58 * s, H + 300), (fx + 44 * s, fy - 30 * s), (fx - 44 * s, fy - 30 * s)],
             (70, 92, 140), w=4 * s)
        ell(d, c, fx, fy, 50 * s, 66 * s, fill=(240, 240, 240), w=4 * s)
        ell(d, c, fx, fy + 44 * s, 46 * s, 24 * s, fill=(240, 240, 240), w=0)
        arc(d, c, fx, fy + 36 * s, 46 * s, 20, 160, w=6 * s, fill=(190, 55, 45))  # red sole showing at the toe
        for k in range(3):
            line(d, c, [(fx - 18 * s, fy - 16 * s + k * 14 * s), (fx + 18 * s, fy - 10 * s + k * 14 * s)], w=3 * s, fill=(170, 170, 176))
        rrect(d, c, fx - 30 * s, fy - 52 * s, fx + 30 * s, fy - 30 * s, 8 * s, fill=(226, 226, 226), w=3 * s)
