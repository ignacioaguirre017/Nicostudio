"""Characters for 'Last Chair' (ep010): the thing on the lift cable, Nico's own legs and hands seen through his
eyes, and hands gripping the safety bar.

The thing is a stretched grey copy of Nico: his messy brown hair, his face (grey, the eyes too still, the smile
far too wide when it smiles), an orange hoodie whose sleeves stop at its elbows because its arms are much too
long, jeans that stop above its grey shins, and his white sneakers with red soles. About 2.6 m tall.
"""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated
from .chars_camp import hand5, _ik

GREY = (156, 158, 166)
GREY_D = (120, 122, 132)
HOOD = (226, 98, 42)
HOOD_D = (176, 70, 30)
JEANS = (70, 92, 140)
JEANS_D = (56, 74, 116)
SHOE = (240, 240, 240)
SOLE = (190, 55, 45)
HAIR = (70, 46, 32)
SKIN = (250, 250, 250)


# ------------------------------------------------------------------ shoes
def shoe3d(P, d, c, ft, a, dep):
    """A sneaker hanging at the 3D point ft (toe pointing +Z, tipped by the swing angle a)."""
    L = 0.27
    toe = (ft[0], ft[1] + 0.02 * math.sin(a), ft[2] + L * math.cos(a) * 0.75)
    heel = (ft[0], ft[1] - 0.02, ft[2] - 0.06)
    A, B = P.p(*heel), P.p(*toe)
    wpx = max(2.0, 0.11 * P.F / dep)
    line(d, c, [A, B], w=wpx + 4, fill=OUT)
    line(d, c, [A, B], w=wpx, fill=SHOE)
    # red sole along the bottom edge
    sa, sb = P.p(heel[0], heel[1] - 0.05, heel[2]), P.p(toe[0], toe[1] - 0.05, toe[2])
    line(d, c, [sa, sb], w=max(1.5, wpx * 0.35), fill=SOLE)


def shoe2d(d, c, x, y, s, ang=0.0, flip=1, col=SHOE):
    """A sneaker in profile, sole down; (x, y) = under the ankle; ang tips it (degrees); flip = toe direction."""
    pts = [(-16, -20), (22, -16), (34, -2), (30, 4), (-18, 4), (-20, -8)]
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P_ = [(x + flip * (u * ca - v * sa) * s, y + (u * sa + v * ca) * s) for u, v in pts]
    poly(d, c, P_, col, w=3 * s)
    line(d, c, [P_[4], P_[3]], w=4 * s, fill=SOLE)
    line(d, c, [((P_[0][0] + P_[1][0]) / 2, (P_[0][1] + P_[1][1]) / 2 + 2 * s),
                ((P_[1][0] + P_[2][0]) / 2, (P_[1][1] + P_[2][1]) / 2)], w=1.6 * s, fill=(190, 190, 196))


def shoe_top(d, c, x, y, s, ang=-90.0, col=SHOE, sole=False):
    """A sneaker seen from above (first person, looking down at his own feet): the toe cap pointing `ang`."""
    a = math.radians(ang)
    ux, uy = math.cos(a), math.sin(a)
    nx, ny = -uy, ux
    pts = []
    for k in range(16):
        q = 2 * math.pi * k / 16
        along = math.cos(q) * 46 * s
        wid = math.sin(q) * (24 if math.cos(q) > 0 else 20) * s
        pts.append((x + ux * along + nx * wid, y + uy * along + ny * wid))
    if sole:
        poly(d, c, [(px_ + ux * 3 * s, py_ + uy * 3 * s + 5 * s) for px_, py_ in pts], SOLE, w=3 * s)
    poly(d, c, pts, col, w=3 * s)
    for k in range(3):  # laces
        bx, by = x - ux * (10 - k * 10) * s, y - uy * (10 - k * 10) * s
        line(d, c, [(bx - nx * 9 * s, by - ny * 9 * s), (bx + nx * 9 * s, by + ny * 9 * s)], w=2.2 * s, fill=(180, 180, 186))
    ell(d, c, x - ux * 22 * s, y - uy * 22 * s, 13 * s, 13 * s, fill=(36, 36, 44), w=2 * s)  # the opening (ankle)


# ------------------------------------------------------------------ Nico's own legs, first person
def pov_legs(d, c, t, view="pov_up", swing=0.0, rate=2.6, ph=0.0, kick=0.0, spread=0.0, gone=0.0, ankle_k=0.0,
             arm_from=(560, 700)):
    """His thighs coming out of the bottom of the frame, knees, and (pov_down) the shins hanging away towards the
    snow with the sneakers at the end. swing: the feet swinging (left / right in turn). ankle = (x, y, k): a grey
    hand closing round his right ankle (pov_down)."""
    if view == "pov_up":
        # looking up the line: knees low in the frame, the shoes only show beyond them when they swing forward
        for side in (-1, 1):
            a = swing * 0.55 * math.sin(t * rate + ph + (0.0 if side < 0 else math.pi)) + kick * 0.5 * math.sin(t * 11 + side)
            kx, ky = W / 2 + side * 120 + spread * side * 30, 1138
            fwd = max(0.0, math.sin(a)) / 0.55  # 0 hanging straight down (hidden), 1 kicked forward
            if fwd > 0.05:
                sy = ky + 40 - 150 * fwd
                limb(d, c, (kx, ky), (kx + side * 6, sy + 30), 64, shade(JEANS, 0.8))
                shoe_top(d, c, kx + side * 6, sy, 1.35 - 0.25 * fwd, ang=-90, sole=True)
        for side in (-1, 1):
            kx, ky = W / 2 + side * 120 + spread * side * 30, 1138
            poly(d, c, [(kx - 92, H + 140), (kx + 92, H + 140), (kx + 76, ky + 10), (kx + 40, ky - 40), (kx - 40, ky - 40),
                        (kx - 76, ky + 10)], JEANS, w=5)
            arc(d, c, kx, ky + 30, 60, 205, 335, w=3, fill=JEANS_D)  # knee crease
            line(d, c, [(kx - side * 70, ky + 40), (kx - side * 78, H + 100)], w=3, fill=JEANS_D)  # seam
        return
    # pov_down: looking down between the knees; the shins hang away from us towards the snow (screen centre)
    for side in (-1, 1):
        a = swing * 0.55 * math.sin(t * rate + ph + (0.0 if side < 0 else math.pi)) + kick * 0.6 * math.sin(t * 11 + side)
        kx, ky = W / 2 + side * (150 + spread * 40), 1150
        L = 250 + 90 * math.sin(a)  # swinging forward makes the shin look longer, back makes it shorter
        fx_, fy_ = kx - side * 46 + side * gone * 0, ky - L
        sc = 0.95 - 0.12 * math.sin(a)
        poly(d, c, [(kx - 70, ky + 10), (kx + 70, ky + 10), (fx_ + 34 * sc, fy_ + 50), (fx_ - 34 * sc, fy_ + 50)], JEANS, w=4)
        line(d, c, [(kx - side * 30, ky), (fx_ - side * 10, fy_ + 60)], w=2.5, fill=JEANS_D)
        shoe_top(d, c, fx_, fy_ + 14, 1.15 * sc, ang=-90 + side * 6)
        if ankle_k > 0 and side > 0:
            _ankle_grip(d, c, fx_, fy_ + 60, ankle_k, tuple(arm_from))
    for side in (-1, 1):  # thighs, nearest of all
        kx, ky = W / 2 + side * (150 + spread * 40), 1150
        poly(d, c, [(kx - 110, H + 120), (kx + 110, H + 120), (kx + 84, ky + 20), (kx + 52, ky - 26), (kx - 52, ky - 26),
                    (kx - 84, ky + 20)], JEANS, w=5)
        arc(d, c, kx, ky + 20, 62, 200, 340, w=3, fill=JEANS_D)


def _ankle_grip(d, c, x, y, k, arm_from=(560, 700)):
    """A long grey hand closing round a jeans ankle seen from above (k 0..1 closes the fingers); the forearm
    reaches up from its body below."""
    wx, wy = x + 74, y + 18
    line(d, c, [arm_from, (wx, wy)], w=34, fill=OUT)
    line(d, c, [arm_from, (wx, wy)], w=27, fill=GREY)
    hand5(d, c, wx, wy, 1.5, ang=200 - 30 * k, col=GREY, curl=0.15 + 0.85 * k, spread=0.7, length=1.25)


# ------------------------------------------------------------------ hands on the safety bar
def grip(d, c, x, y, s=1.0, side=1, col=SKIN, sleeve=HOOD, wrist=True):
    """A hand closed round a horizontal bar at (x, y), seen from the front (Nico's round cartoon hand, a bit
    bigger than his usual hand circle): the curled fingers lie over the front of the bar, the thumb comes round
    on top. One solid silhouette (drawn over the bar)."""
    from .sets_house import _silhouette
    col = tuple(col)
    r = 13 * s
    shapes = [("poly", [(x + math.cos(q) * r * 1.15, y - 3 * s + math.sin(q) * r) for q in [k * math.pi / 12 for k in range(24)]]),
              ("line", [(x - side * 10 * s, y - 11 * s), (x + side * 2 * s, y - 15 * s)], 8 * s)]   # thumb on top of the bar
    _silhouette(d, c, shapes, col, w=3 * s)
    for k in (-0.45, 0.0, 0.45):  # creases between the curled fingers
        line(d, c, [(x + k * r * 1.15, y + 1 * s), (x + k * r * 1.05, y + 8 * s)], w=1.4 * s, fill=shade(col, 0.7))


# ------------------------------------------------------------------ the thing
def mimic_head(d, c, hx, hy, s, grin=0.0, look=0.0, blink=0.0, col=GREY, eyes="still", hair_k=1.0, talk=0.0, t=0.0, nose=True):
    """Nico's head, copied wrong: grey, no cap, his hair, his eyes with tiny pupils that never move.
    grin 0..1 opens a smile far too wide: the jaw drops and the whole head stretches with it."""
    jaw = 30 * grin * s
    # messy hair behind both sides (as on Nico)
    for sx in (-1, 1) if hair_k > 0.5 else ():
        poly(d, c, [(hx + sx * 60 * s, hy - 20 * s), (hx + sx * 76 * s, hy + 8 * s), (hx + sx * 58 * s, hy + 6 * s),
                    (hx + sx * 70 * s, hy + 30 * s), (hx + sx * 48 * s, hy + 20 * s), (hx + sx * 30 * s, hy - 30 * s)],
             HAIR, w=3 * s)
    # head: the round top of Nico's head, the lower face pulled long by the smile
    pts = []
    for k in range(29):
        a = math.pi * k / 28  # top half: from the right side over the top to the left
        pts.append((hx + math.cos(a) * 58 * s, hy - math.sin(a) * 60 * s))
    for k in range(1, 28):
        a = math.pi + math.pi * k / 28  # bottom half: stretched by the jaw
        pts.append((hx + math.cos(a) * (58 - 6 * grin) * s, hy - math.sin(a) * (58 * s + jaw)))
    poly(d, c, pts, col, w=4 * s)
    # hair over the top (no cap): the same jagged fringe Nico has under his cap, plus the crown
    if hair_k > 0.5:
      poly(d, c, [(hx - 58 * s, hy - 20 * s), (hx - 50 * s, hy + 4 * s), (hx - 38 * s, hy - 10 * s), (hx - 30 * s, hy + 12 * s),
                (hx - 16 * s, hy - 8 * s), (hx - 6 * s, hy + 10 * s), (hx + 6 * s, hy - 8 * s), (hx + 18 * s, hy + 8 * s),
                (hx + 28 * s, hy - 10 * s), (hx + 42 * s, hy + 4 * s), (hx + 48 * s, hy - 14 * s), (hx + 60 * s, hy - 6 * s),
                (hx + 56 * s, hy - 34 * s), (hx + 40 * s, hy - 52 * s), (hx + 14 * s, hy - 62 * s), (hx - 16 * s, hy - 62 * s),
                (hx - 42 * s, hy - 52 * s)], HAIR, w=2.5 * s)
      for k in range(5):  # a few strands
        x0 = hx - 34 * s + k * 16 * s
        line(d, c, [(x0, hy - 50 * s), (x0 + 6 * s, hy - 26 * s)], w=1.6 * s, fill=shade(HAIR, 0.7))
    else:  # thin, wet-looking hair plastered back over a grey scalp
      for k in range(9):
        x0 = hx - 44 * s + k * 11 * s
        line(d, c, [(x0, hy - 54 * s + abs(k - 4) * 3 * s), (x0 + 2 * s, hy - 18 * s)], w=2.4 * s, fill=shade(HAIR, 0.8))
    if nose:  # two slits of a nose (makes an upside-down face read as a face)
      for sx in (-1, 1):
        line(d, c, [(hx + sx * 4 * s, hy + 26 * s), (hx + sx * 6 * s, hy + 30 * s)], w=2.4 * s, fill=shade(col, 0.6))
    # eyes: Nico's big eyes, but the pupils are pin-pricks and grey shadow sits under them
    ey = hy + 14 * s
    for ex in (hx - 20 * s, hx + 22 * s):
        ell(d, c, ex, ey + 6 * s, 22 * s, 28 * s, fill=shade(col, 0.82), w=0)
        if blink > 0.5:
            arc(d, c, ex, ey - 4 * s, 13 * s, 20, 160, w=4 * s)
            continue
        ell(d, c, ex, ey, 17 * s, 23 * s, fill=(244, 244, 236), w=4 * s)
        circ(d, c, ex + look * 7 * s, ey + 1 * s, 3.2 * s, fill=OUT, w=0)
    # mouth
    my = hy + 40 * s + jaw * 0.55
    if talk > 0:  # speaking: the jaw works open and shut (someone else's voice coming out)
        o = talk * (0.5 + 0.5 * math.sin(t * 17)) * (0.6 + 0.4 * math.sin(t * 5.3))
        ell(d, c, hx, my + 2 * s, (12 + 10 * grin) * s, (3 + 14 * o) * s, fill=(20, 10, 12), w=3 * s)
        return
    if grin < 0.05:
        line(d, c, [(hx - 10 * s, my), (hx + 12 * s, my)], w=4 * s)
        return
    mw = (14 + 34 * grin) * s
    mh = (4 + 34 * grin) * s
    top = [(hx - mw + 2 * mw * i / 16, my - 4 * s * grin - math.sin(math.pi * i / 16) * 3 * s) for i in range(17)]
    top[0] = (top[0][0] - 4 * s * grin, top[0][1] - 10 * s * grin)
    top[-1] = (top[-1][0] + 4 * s * grin, top[-1][1] - 10 * s * grin)
    bot = [(hx - mw + 2 * mw * i / 16, my + math.sin(math.pi * i / 16) * mh) for i in range(16, -1, -1)]
    poly(d, c, top + bot, (20, 10, 12), w=3 * s)
    n = int(8 + 12 * grin)
    for i in range(1, n):  # small, even, human teeth top and bottom
        u = i / n
        tx = hx - mw + 2 * mw * u
        ty = my - 4 * s * grin - math.sin(math.pi * u) * 3 * s
        poly(d, c, [(tx - 2.6 * s, ty), (tx + 2.6 * s, ty), (tx, ty + 6 * s)], (238, 236, 226), w=0)
        by = my + math.sin(math.pi * u) * mh
        poly(d, c, [(tx - 2.4 * s, by), (tx + 2.4 * s, by), (tx, by - 5 * s)], (226, 224, 214), w=0)


def _head(d, c, hx, hy, s, rot=0.0, **kw):
    """The head, turned round its own centre by rot degrees (180 = upside down). Upside down, its hair falls
    the other way: long strands hang from the crown towards the ground."""
    k = max(0.0, (abs(rot) - 100) / 80.0)
    if k > 0:  # hair hanging down from the crown (drawn first: behind the head)
        ca, sa = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        cx_, cy_ = hx - (-60 * s) * sa * -1 * 0 + 0, hy
        tt = kw.get("t", 0.0)
        for i in range(13):
            u = (i - 6) / 6.0
            # crown point (top of the head before turning), turned with the head
            ox, oy = u * 50 * s, -56 * s + abs(u) * 18 * s
            rx, ry = hx + ox * ca + oy * sa, hy - ox * sa + oy * ca
            ln = (34 + 30 * (1 - abs(u)) + 10 * math.sin(i * 2.3)) * s * k
            sw = math.sin(tt * 1.3 + i) * 3 * s
            pts = [(rx, ry), (rx + sw * 0.5, ry + ln * 0.55), (rx + sw, ry + ln)]
            line(d, c, pts, w=5.5 * s, fill=OUT)
            line(d, c, pts, w=3 * s, fill=HAIR)
        kw = dict(kw)
        kw["hair_k"] = 1.0 - 0.75 * k
    if abs(rot) > 0.5:
        rotated(d, c, hx, hy, rot, lambda ld: mimic_head(ld, c, hx, hy, s, **kw))
    else:
        mimic_head(d, c, hx, hy, s, **kw)


def _hook(d, c, x, y, s, col=GREY, open_=0.0):
    """A long hand hooked over a cable at (x, y): palm under the cable, four fingers coming up over it and
    curling down the far side (open_ 0..1 lifts them off)."""
    ell(d, c, x, y + 14 * s, 11 * s, 13 * s, fill=col, w=2.5 * s)
    for i in range(4):
        fx = x - 12 * s + i * 8 * s
        lift = open_ * 26 * s
        pts = [(fx, y + 8 * s), (fx + 2 * s, y - 6 * s - lift), (fx + 8 * s, y - 9 * s - lift), (fx + 10 * s, y + 1 * s - lift * 0.6)]
        line(d, c, pts, w=6.5 * s, fill=OUT)
        line(d, c, pts, w=3.8 * s, fill=col)


def _wrap(d, c, sx, sy, s, col, curl):
    """Long fingers wrapped round something upright (a pole, a shin) at sx: palm on the right side, fingers across
    the front, tips curling back; thumb hooked round underneath."""
    ell(d, c, sx + 20 * s, sy, 13 * s, 18 * s, fill=col, w=2.5 * s)         # palm against the pole
    for i in range(4):
        fy = sy - 12 * s + i * 9 * s
        k = curl
        pts = [(sx + 14 * s, fy), (sx - 2 * s, fy + 1 * s), (sx - 14 * s * (0.4 + 0.6 * k), fy + 3 * s),
               (sx - 10 * s * k, fy + 9 * s * k)]
        line(d, c, pts, w=6.5 * s, fill=OUT)
        line(d, c, pts, w=3.8 * s, fill=col)
    # thumb hooked round the other way
    line(d, c, [(sx + 18 * s, sy + 14 * s), (sx + 4 * s, sy + 22 * s), (sx - 4 * s, sy + 18 * s)], w=7 * s, fill=OUT)
    line(d, c, [(sx + 18 * s, sy + 14 * s), (sx + 4 * s, sy + 22 * s), (sx - 4 * s, sy + 18 * s)], w=4.2 * s, fill=col)


def _arm(d, c, sh, hand, s, bend=1, upper=118, fore=150, hand_ang=None, curl=0.0, spread=1.0, hand_s=1.0):
    """Hoodie sleeve to the elbow (it stops there: the arm is too long), then a long grey forearm and hand."""
    el, hp = _ik(sh, hand, upper * s, fore * s, bend=bend)
    line(d, c, [sh, el], w=26 * s, fill=OUT)
    line(d, c, [sh, el], w=21 * s, fill=HOOD)
    line(d, c, [el, hp], w=17 * s, fill=OUT)
    line(d, c, [el, hp], w=12 * s, fill=GREY)
    ell(d, c, el[0], el[1], 14 * s, 14 * s, fill=HOOD_D, w=3 * s)   # the cuff, pushed up at the elbow
    ang = hand_ang if hand_ang is not None else math.degrees(math.atan2(hp[1] - el[1], hp[0] - el[0]))
    if hand_s > 0:
        hand5(d, c, hp[0], hp[1], s * hand_s, ang=ang, col=GREY, curl=curl, spread=spread)
    return el, hp


def _leg(d, c, hip, foot, s, bend=1, thigh=128, shin=150, toe=1, show_shoe=True, shoe_ang=0.0):
    """Jeans thigh, jeans that stop half way down the shin, grey shin, sneaker."""
    kn, ft = _ik(hip, foot, thigh * s, shin * s, bend=bend)
    mid = (kn[0] + (ft[0] - kn[0]) * 0.5, kn[1] + (ft[1] - kn[1]) * 0.5)
    line(d, c, [hip, kn, ft], w=26 * s, fill=OUT)
    line(d, c, [kn, ft], w=13 * s, fill=OUT)
    line(d, c, [hip, kn], w=21 * s, fill=JEANS)
    line(d, c, [mid, ft], w=12 * s, fill=OUT)
    line(d, c, [mid, ft], w=8 * s, fill=GREY)
    line(d, c, [kn, mid], w=21 * s, fill=OUT)
    line(d, c, [kn, mid], w=17 * s, fill=JEANS)
    circ(d, c, kn[0], kn[1], 10 * s, fill=JEANS, w=0)
    if show_shoe:
        shoe2d(d, c, ft[0], ft[1], s * 1.05, ang=shoe_ang, flip=toe)
    return kn, ft


def _torso(d, c, sh, hip, s, lean=0.0):
    """Nico's orange hoodie on a body much too long for it (it rides up: a band of grey belly shows)."""
    sx, sy = sh
    hx, hy = hip
    poly(d, c, [(sx - 44 * s, sy), (sx + 44 * s, sy), (hx + 26 * s, hy), (hx - 26 * s, hy)], GREY, w=3 * s)  # belly
    hem = (sy + (hy - sy) * 0.72)
    hemx = sx + (hx - sx) * 0.72
    poly(d, c, [(sx - 48 * s, sy - 4 * s), (sx + 48 * s, sy - 4 * s), (hemx + 34 * s, hem), (hemx - 34 * s, hem)], HOOD, w=3 * s)
    poly(d, c, [(hemx - 34 * s, hem - 12 * s), (hemx + 34 * s, hem - 12 * s), (hemx + 34 * s, hem), (hemx - 34 * s, hem)],
         HOOD_D, w=2.5 * s)
    poly(d, c, [(sx - 42 * s, sy - 8 * s), (sx + 42 * s, sy - 8 * s), (sx + 34 * s, sy + 16 * s), (sx - 34 * s, sy + 16 * s)],
         HOOD_D, w=2.5 * s)  # hood bunched behind the neck
    for k in (-10, 10):  # drawstrings
        line(d, c, [(sx + k * s, sy + 4 * s), (sx + k * 1.3 * s, sy + 44 * s)], w=3 * s, fill=SKIN)


def _bust(d, c, x, y, s, nx, ny, fore, body, col, full=False):
    """Neck and shoulders under a close-up head (along the neck direction nx, ny): a long grey neck, the
    hoodie's rounded shoulders with the hood bunched round the neck, drawstrings, falling into shadow."""
    px_, py_ = -ny, nx

    def P(a, b):  # a along the neck (away from the head), b across
        return (x + nx * a * s + px_ * b * s, y + ny * a * s + py_ * b * s)
    w = 150 * (0.55 + 0.45 * fore) * body
    L = 900 if not full else 116 + 300
    sh_a = 116
    if full:  # the rest of the long body below the hoodie: grey belly, then the jeans legs
        limb(d, c, P(L - 20, 0), P(L + 90, 0), w * 1.3 * s, col)
        for b in (-1, 1):
            line(d, c, [P(L + 80, b * w * 0.4), P(L + 700, b * w * 0.5)], w=w * 0.75 * s + 5, fill=OUT)
            line(d, c, [P(L + 80, b * w * 0.4), P(L + 700, b * w * 0.5)], w=w * 0.75 * s, fill=JEANS)
    right = []
    for k in range(13):  # from the side of the neck, down the slope of the shoulder, round the top of the arm
        q = k / 12
        a_ = sh_a - 4 + 30 * q + 34 * max(0.0, q - 0.6) / 0.4
        b_ = 0.26 * w + (0.98 * w - 0.26 * w) * (1 - (1 - q) ** 2.2)
        right.append((a_, b_))
    right.append((L, w * 1.02))
    pts = [P(a_, -b_) for a_, b_ in right] + [P(a_, b_) for a_, b_ in reversed(right)]
    limb(d, c, P(40, 0), P(sh_a + 10, 0), 30 * s, col)                       # neck
    poly(d, c, pts, HOOD, w=3 * s)
    for side in (-1, 1):  # sleeve seams / arm creases
        line(d, c, [P(sh_a + 70, side * w * 0.78), P(sh_a + 260, side * w * 0.8)], w=2.5 * s, fill=HOOD_D)
    poly(d, c, [P(sh_a - 14, -w * 0.3), P(sh_a - 14, w * 0.3), P(sh_a + 26, w * 0.46), P(sh_a + 46, 0), P(sh_a + 26, -w * 0.46)],
         HOOD_D, w=3 * s)                                                             # hood bunched round the neck
    for b in (-12, 12):
        line(d, c, [P(sh_a + 40, b), P(sh_a + 120, b * 1.3)], w=3.5 * s, fill=SKIN)  # drawstrings
    return [P(sh_a + 30, -w * 0.9), P(sh_a + 30, w * 0.9)]


def mimic(d, c, x, y, t=0.0, s=1.0, mode="stand", rot=0.0, grin=0.0, look=0.0, blink=0.0, walk=0.0, face=0,
          crouch=0.0, arms="hang", hl=None, hr=None, ph=0.0, dir=1, cab=0.0, swing=0.0, rate=2.6, neck=None,
          body=1.0, fore=1.0, hands=None, part=None, dim=0.0, sw_ph=0.0, legs=True, sx=None, sy=None, curl=0.4,
          kick=0.0, head_dx=0.0, head_dy=0.0, talk=0.0, hand_ang=None, sleeve=True, hl_x=None, hl_y=None, hr_x=None, hr_y=None):
    """modes:
    'stand'  (x, y) = the snow / floor point under it. walk = leg cycle; crouch 0..1 folds it down to Nico's height;
             arms 'hang' / 'wide' (out for balance, like Nico wading) / 'up' (hands raised like his) or hl / hr targets.
    'hang'   (x, y) = point on the cable at ph = 0; moving hand over hand along the cable (dir, cab = the cable's
             screen angle in degrees, + = rising to the right): ph counts hand moves (one hand per unit).
             The body hangs under the hands, legs dangling, the head rolled back (rot ~180) to watch.
    'sit'    (x, y) = its hip on the seat (front view, like Nico's sit); hl / hr = where its hands hold the bar.
    'face'   (x, y) = head centre, a close-up; neck = screen angle (deg) the neck leaves the head towards
             (default straight down; with rot 180 it goes up), body 0..1 how much hoodie shoulder shows,
             fore = how much the body shrinks away (perspective); hands = [[x, y, ang, curl], ...] its hands
             (arms come from the shoulders).
    'arm'    a single long arm from (x, y) (its shoulder) to the hand at (sx, sy): fingers wrap with curl.
    rot: the head turned round its centre (180 = upside down). grin 0..1, blink 0..1, look -1..1."""
    if hl_x is not None:
        hl = (hl_x, hl_y)
    if hr_x is not None:
        hr = (hr_x, hr_y)
    col = mix(GREY, (20, 22, 30), dim)
    hk = dict(grin=grin, look=look, blink=blink, col=col, talk=talk, t=t)
    if mode == "wraphand":  # just the fingers wrapped round a shin / pole at (x, y) (drawn over it)
        _wrap(d, c, x, y, s, col, curl)
        return
    if mode == "arm":
        ang = math.degrees(math.atan2(sy - y, sx - x)) if hand_ang is None else hand_ang
        if part == "hand":  # only the hand (drawn over whatever it holds)
            hand5(d, c, sx, sy, s, ang=ang, col=col, curl=curl, spread=0.8)
            return
        if part == "wrap":  # long fingers wrapped round a vertical pole at sx (palm on the far side, tips curling back)
            el = ((x + sx) / 2 + 30 * s * dir, (y + sy) / 2 - 20 * s)
            line(d, c, [(x, y), el], w=26 * s, fill=OUT)
            line(d, c, [(x, y), el], w=21 * s, fill=HOOD)
            line(d, c, [el, (sx + 22 * s, sy - 10 * s)], w=17 * s, fill=OUT)
            line(d, c, [el, (sx + 22 * s, sy - 10 * s)], w=12 * s, fill=col)
            ell(d, c, el[0], el[1], 14 * s, 14 * s, fill=HOOD_D, w=3 * s)
            _wrap(d, c, sx, sy, s, col, curl)
            return
        el = ((x + sx) / 2 + 30 * s * dir, (y + sy) / 2 - 20 * s)
        line(d, c, [(x, y), el], w=26 * s if sleeve else 17 * s, fill=OUT)
        line(d, c, [(x, y), el], w=21 * s if sleeve else 12 * s, fill=HOOD if sleeve else col)
        line(d, c, [el, (sx, sy)], w=17 * s, fill=OUT)
        line(d, c, [el, (sx, sy)], w=12 * s, fill=col)
        if sleeve:
            ell(d, c, el[0], el[1], 14 * s, 14 * s, fill=HOOD_D, w=3 * s)
        else:
            circ(d, c, el[0], el[1], 7 * s, fill=col, w=0)
        hand5(d, c, sx, sy, s, ang=ang, col=col, curl=curl, spread=0.8)
        return
    if mode == "face":
        n_ang = math.radians((neck if neck is not None else (90 + rot)))
        if body > 0:
            nx, ny = math.cos(n_ang), math.sin(n_ang)
            shs = _bust(d, c, x, y, s, nx, ny, fore, body, col, full=(part == "full"))
        else:
            shs = [(x - 120 * s, y + 200 * s), (x + 120 * s, y + 200 * s)]
        _head(d, c, x, y, s, rot=rot, **hk)
        shs = sorted(shs)
        for i, hnd in enumerate(hands or []):
            hx_, hy_, ang = hnd[0], hnd[1], hnd[2]
            cu = hnd[3] if len(hnd) > 3 else curl
            sh = (shs[0] if hx_ < x else shs[1]) if len(hnd) < 6 else (hnd[4], hnd[5])
            el = ((sh[0] + hx_) / 2 + (30 if i % 2 else -30) * s, (sh[1] + hy_) / 2)
            line(d, c, [sh, el, (hx_, hy_)], w=20 * s, fill=OUT)
            line(d, c, [sh, el], w=15 * s, fill=HOOD)
            line(d, c, [el, (hx_, hy_)], w=15 * s, fill=col)
            ell(d, c, el[0], el[1], 12 * s, 12 * s, fill=HOOD_D, w=2.5 * s)
            hand5(d, c, hx_, hy_, s * 1.6, ang=ang, col=col, curl=cu, spread=0.85)
        return
    if mode == "hang":
        a = math.radians(-cab)
        ux, uy = math.cos(a) * dir, math.sin(a) * dir     # along the cable, the way it travels
        R = 92 * s                                       # one hand move
        n = math.floor(ph)
        u = ph - n
        body_al = ph * R
        hands_al = []
        for hand_i in range(2):
            moving = (n + hand_i) % 2 == 0
            if moving:  # this hand lets go behind and swings forward to grab ahead
                al = (n - 0.5) * R + 2 * R * _ease(u)
                drop = math.sin(math.pi * _ease(u)) * 46 * s
            else:
                al = (n + 0.5) * R
                drop = 0.0
            hands_al.append((al, drop))
        grips = [(x + ux * al, y + uy * al + dp) for al, dp in hands_al]
        # the body is carried along under the hands in surges, swings like a pendulum, the legs trail behind
        body_al = (hands_al[0][0] + hands_al[1][0]) / 2
        swingk = math.sin(math.pi * _ease(u))
        bx, by = x + ux * body_al, y + uy * body_al
        sh = (bx - dir * 14 * s * swingk, by + 150 * s)
        hip = (sh[0] - dir * 26 * s * swingk, sh[1] + 200 * s)
        for side in (-1, 1):
            trail = -dir * (30 + 20 * swingk) * s
            _leg(d, c, (hip[0] + side * 12 * s, hip[1]), (hip[0] + side * 14 * s + trail, hip[1] + 262 * s), s,
                 bend=dir, toe=dir)
        shp = (sh[0], sh[1] + 10 * s)
        far = 0 if (n % 2 == 0) else 1   # the arm that is swinging forward goes behind the body
        order = [far, 1 - far]
        el0, _ = _arm(d, c, shp, (grips[order[0]][0], grips[order[0]][1] + 14 * s), s, bend=-dir, hand_s=0)
        _hook(d, c, grips[order[0]][0], grips[order[0]][1], s, col, open_=min(1.0, hands_al[order[0]][1] / (20 * s)))
        _torso(d, c, sh, hip, s)
        _head(d, c, sh[0] + (dir * 62 + head_dx) * s, sh[1] - 40 * s + head_dy * s, s * 0.95, rot=rot, **hk)
        _arm(d, c, shp, (grips[order[1]][0], grips[order[1]][1] + 14 * s), s, bend=-dir, hand_s=0)
        _hook(d, c, grips[order[1]][0], grips[order[1]][1], s, col, open_=min(1.0, hands_al[order[1]][1] / (20 * s)))
        return
    if mode == "bat":
        # hanging upside down by its knees hooked over an edge at (x, y): thighs, the hoodie fallen towards
        # its shoulders (grey belly showing), the head at the bottom, long arms dangling past it.
        # hl / hr (or hl_x ...) = a hand reaching for something; otherwise the arms hang.
        sway = math.sin(t * 1.1) * 3 * s
        K = (x, y)
        H = (x + sway * 0.3, y + 128 * s)
        S = (x + sway, H[1] + 196 * s)
        hd = (S[0] + sway * 0.3 + head_dx * s, S[1] + 104 * s + head_dy * s)
        for side in (-1, 1):  # thighs, knees hooked over the edge
            line(d, c, [(K[0] + side * 15 * s, K[1]), (H[0] + side * 13 * s, H[1])], w=27 * s, fill=OUT)
            line(d, c, [(K[0] + side * 15 * s, K[1]), (H[0] + side * 13 * s, H[1])], w=22 * s, fill=JEANS)
        for side in (-1, 1):  # calves bent back over the edge (the feet are hooked on the seat behind it)
            cx_ = K[0] + side * 17 * s
            line(d, c, [(K[0] + side * 15 * s, K[1]), (cx_, K[1] - 30 * s)], w=24 * s, fill=OUT)
            line(d, c, [(K[0] + side * 15 * s, K[1]), (cx_, K[1] - 30 * s)], w=19 * s, fill=JEANS)
        for side in (-1, 1):
            circ(d, c, K[0] + side * 15 * s, K[1], 13 * s, fill=shade(JEANS, 1.06), w=3 * s)
        # arms first when they hang behind the head
        tg = []
        for side, t_ in ((-1, hl), (1, hr)):
            shp = (S[0] + side * 42 * s, S[1] - 6 * s)
            if t_ is None:
                hang = math.sin(t * 1.3 + side) * 6 * s
                t_ = (S[0] + side * 58 * s + hang, S[1] + 250 * s)
            tg.append((side, shp, tuple(t_)))
        wraps = []
        for side, shp, t_ in tg:  # arms behind the head (it hangs between them)
            reach = (hl if side < 0 else hr) is not None
            if reach and part == "wrap":  # the hand closes round a shin: wrist beside it, fingers across the front
                _arm(d, c, shp, (t_[0] + 20 * s, t_[1] + 4 * s), s, bend=side, upper=118, fore=150, hand_s=0)
                wraps.append(t_)
                continue
            folded = reach and t_[1] < shp[1]  # hand up by its thighs: elbows tucked in against the body
            _arm(d, c, shp, t_, s, bend=(-side if folded else side) if reach else -side, upper=118, fore=150,
                 hand_ang=None if reach else 90, curl=curl if reach else 0.25, spread=0.85)
        _torso(d, c, S, H, s)
        limb(d, c, (S[0], S[1] + 4 * s), (hd[0], hd[1] - 40 * s), 13 * s, col)
        _head(d, c, hd[0], hd[1], s, rot=rot, **hk)
        return
    if mode == "sit":
        hip = (x, y)
        sh = (x, y - 200 * s)
        if legs:
            for side in (-1, 1):
                a = swing * 0.55 * math.sin(t * rate + sw_ph + (0.0 if side < 0 else math.pi))
                kn = (x + side * 30 * s, y + 46 * s)
                L = 200 * s
                ft = (kn[0] + side * 4 * s, kn[1] + L - (1 - math.cos(a)) * L)
                line(d, c, [(x + side * 16 * s, y), kn], w=28 * s, fill=OUT)
                line(d, c, [(x + side * 16 * s, y), kn], w=23 * s, fill=JEANS)
                mid = (kn[0], kn[1] + L * 0.42)
                line(d, c, [mid, ft], w=12 * s, fill=OUT)
                line(d, c, [mid, ft], w=8 * s, fill=col)
                line(d, c, [kn, mid], w=22 * s, fill=OUT)
                line(d, c, [kn, mid], w=18 * s, fill=JEANS)
                circ(d, c, kn[0], kn[1], 14 * s, fill=shade(JEANS, 1.08), w=3 * s)
                ell(d, c, ft[0] + side * 2 * s, ft[1] - 8 * s, 20 * s, 13 * s, fill=SHOE, w=3 * s)
                line(d, c, [(ft[0] - 18 * s, ft[1] - 1 * s), (ft[0] + 20 * s, ft[1] - 1 * s)], w=4 * s, fill=SOLE)
        _torso(d, c, sh, (x, y + 4 * s), s)
        limb(d, c, (sh[0], sh[1] - 64 * s), (sh[0], sh[1]), 12 * s, col)  # long neck
        head = (sh[0] + head_dx * s, sh[1] - 112 * s + head_dy * s)
        _head(d, c, head[0], head[1], s, rot=rot, **hk)
        for side, tgt in ((-1, hl), (1, hr)):
            shp = (sh[0] + side * 42 * s, sh[1] + 12 * s)
            tgt = tgt or (x + side * 40 * s, y + 10 * s)
            _arm(d, c, shp, tuple(tgt), s, bend=-side, upper=82, fore=96, hand_s=0)
            circ(d, c, tgt[0], tgt[1], 9 * s, fill=col, w=0)
        return
    # ---- stand / wade / crouch
    f = face if face else 1
    tall = 1.0 - 0.5 * crouch
    leg = 270 * s
    phs = t * 4.0
    hip = (x, y - leg * tall + abs(math.sin(phs)) * 6 * s * walk)
    sh = (x, hip[1] - 196 * s * (1 - 0.15 * crouch))
    if legs:
        for side, phase in ((-1, 0.0), (1, math.pi)):
            swg = math.sin(phs + phase) * 44 * s * walk
            lift_ = max(0.0, math.cos(phs + phase)) * 16 * s * walk
            foot = (x + side * 26 * s + (f * swg if face else 0), y - lift_)
            _leg(d, c, (hip[0] + side * 14 * s, hip[1]), foot, s, bend=(1 if face == 0 else -f) * (1 if crouch < 0.5 else 1),
                 toe=f if face else side)
    _torso(d, c, sh, hip, s)
    head = (sh[0] + head_dx * s, sh[1] - 108 * s + head_dy * s)
    limb(d, c, (head[0], head[1] + 50 * s), (sh[0], sh[1]), 12 * s, col)
    tg = {"hang": ((-60, 250), (60, 250)), "wide": ((-125, 175), (125, 175)), "up": ((-110, -150), (110, -150))}.get(arms)
    for i, side in enumerate((-1, 1)):
        target = (hl if side < 0 else hr)
        if target is None:
            sw_ = math.sin(phs + (0 if side < 0 else math.pi)) * 30 * s * walk
            target = (sh[0] + tg[i][0] * s + sw_, sh[1] + tg[i][1] * s)
        shp = (sh[0] + side * 44 * s, sh[1] + 10 * s)
        up_ = arms == "up" or target[1] < shp[1]
        _arm(d, c, shp, tuple(target), s, bend=side if up_ else -side,
             hand_ang=(-90 if arms == "up" else None), curl=0.1, spread=1.1 if arms == "up" else 1.0)
    _head(d, c, head[0], head[1], s, rot=rot, **hk)


def _ease(u):
    u = max(0.0, min(1.0, u))
    return u * u * (3 - 2 * u)


def breath(d, c, x, y, t=0.0, s=1.0, rate=0.9, hold=0.0, ph=0.0, dir=-1, k=1.0, dx=None, dy=-20.0):
    """Breath steaming in the cold: a puff every 1/rate seconds drifting up and to the side (dir) and fading.
    hold 0..1 stops it (holding his breath)."""
    if k <= 0:
        return
    per = 1.0 / rate
    for n_ in range(2):
        u = ((t + ph) % per) / per + n_
        if u > 1.6:
            continue
        a = max(0.0, 1 - u / 1.6) * min(1.0, u / 0.18) * (1 - hold) * k
        if a <= 0.02:
            continue
        r = (10 + 34 * u) * s
        ddx = dir * 46 if dx is None else dx
        glow(d, c, circle=(x + ddx * u * s, y + dy * u * s, r), col=(236, 240, 252), alpha=0.42 * a, blur=8 * s)
