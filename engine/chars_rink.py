"""'Couples Skate' (ep034): the skater and Nico's poses of the rink story.

skater: a very tall thin woman (2.3 m) in an old-fashioned ivory skating dress (high lace collar, long sleeves, a flared skirt
  to the knee with a scalloped hem), pale tights, old white lace-up skates with long blades. Grey frosted skin, dark hair in a
  tight bun, pale eyes with pin-prick pupils, frost on her lashes and her face. (x, y) = the ice under her blades; s = 1 is
  200 px per metre (like characters.person).
  kw: face 1 / -1 (profile, the way she skates) / 0 (front), rear (from behind), skate 0..1.2 (stroke size: legs push back in turn
  and come forward again; 0 = standing still), rate (strokes per second), lean (deg: the upper body leans forward), tilt (deg:
  the upper body tips sideways, + = to screen right), look -1..1, smile 0..1, open 0..1 (mouth), eyes "open" | "closed",
  hl / hr = hands at exact places (px at s=1 from the point between her blades; None = held out a little for balance),
  palm "up" | "down" | "grip" (how the hand is turned: up = offered, grip = closed round something), frost 0..1,
  glide 0..1 (one leg lifted behind her: a long glide), part "all" | "hands" (only the arms + hands: to draw them in front of
  someone she holds).
skater_top: the same from straight above (ang = the way she skates, 0 = up the screen; skate = strokes).
nico_scrape: Nico pushing the wide snow scraper (face 1 / -1 / 0), walk; extra kwargs go to characters.person.
nico_top_scrape: Nico from above pushing the scraper (ang).
nico_slide: Nico flat on his chest sliding head first (face = the way his head points), arms reaching forward.
pov_hold: first person - his two hands held in her two long grey hands (2D, screen units), k 0..1 = her hands close round his.
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated, lerp, ease
from . import characters as ch
from .chars_perchta import long_hand
from .chars_cinema import HOOD, HOOD_D, HAIR, JEANS

SKINF = (196, 204, 216)
SKINF_D = (160, 170, 186)
DRESS = (234, 230, 218)
DRESS_D = (204, 198, 184)
TIGHTS = (206, 208, 214)
BOOT = (242, 240, 234)
BLADE = (186, 192, 204)
HAIRF = (44, 38, 44)
LIPS = (138, 150, 172)


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def _ik(a, b, l1, l2, pref):
    """Joint point (knee / elbow) for a two-bone limb from a to b. pref = (px, py): the direction the joint should stick out
    to (of the two possible bends, the one more that way)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    dist = math.hypot(dx, dy)
    dist = min(dist, l1 + l2 - 1e-3)
    if dist < 1e-6:
        return a
    cos_a = (l1 * l1 + dist * dist - l2 * l2) / (2 * l1 * dist)
    base = math.atan2(dy, dx)
    best = None
    for sgn in (1, -1):
        ang = base + sgn * math.acos(max(-1.0, min(1.0, cos_a)))
        q = (a[0] + math.cos(ang) * l1, a[1] + math.sin(ang) * l1)
        mx, my = (a[0] + b[0]) / 2, (a[1] + b[1]) / 2
        sc = (q[0] - mx) * pref[0] + (q[1] - my) * pref[1]
        if best is None or sc > best[0]:
            best = (sc, q)
    return best[1]


def _skate_boot(d, c, ax, ay, s, f, lift_ang=0.0):
    """A boot + blade standing under the ankle (ax, ay). f = facing (+-1), 0 = seen from the front."""
    if f == 0:
        poly(d, c, [(ax - 14 * s, ay - 4 * s), (ax + 14 * s, ay - 4 * s), (ax + 16 * s, ay + 36 * s), (ax - 16 * s, ay + 36 * s)], BOOT, w=3 * s)
        for i in range(3):
            line(d, c, [(ax - 7 * s, ay + 6 * s + i * 9 * s), (ax + 7 * s, ay + 10 * s + i * 9 * s)], w=1.6 * s, fill=(150, 150, 160))
        rect(d, c, ax - 3 * s, ay + 36 * s, ax + 3 * s, ay + 48 * s, fill=BLADE, w=2 * s)
        return
    ca, sa = math.cos(lift_ang), math.sin(lift_ang)

    def R(u, v):  # u forward (facing), v down, rotated round the ankle
        uu, vv = u * ca - v * sa * f, u * sa * f + v * ca
        return (ax + f * uu * s, ay + vv * s)
    boot = [R(-14, -6), R(12, -6), R(14, 18), R(34, 26), R(36, 38), R(-16, 38), R(-18, 20)]
    poly(d, c, boot, BOOT, w=3 * s)
    for i in range(3):
        line(d, c, [R(2, 2 + i * 8), R(10, 4 + i * 8)], w=1.6 * s, fill=(150, 150, 160))
    # blade on two stanchions, toe curled up
    line(d, c, [R(-12, 38), R(-12, 46)], w=4 * s, fill=OUT)
    line(d, c, [R(26, 38), R(26, 46)], w=4 * s, fill=OUT)
    pts = [R(-24, 48), R(30, 48), R(40, 44), R(44, 38)]
    line(d, c, pts, w=6 * s, fill=OUT)
    line(d, c, pts, w=3 * s, fill=BLADE)


def _face(d, c, hx, hy, s, f, look, smile, open_, eyes, frost, rear, t):
    rx, ry = 27 * s, 35 * s
    # bun and hair behind
    circ(d, c, hx - f * 6 * s, hy - 40 * s, 15 * s, fill=HAIRF, w=3 * s)
    ell(d, c, hx, hy - 4 * s, rx + 3 * s, ry + 2 * s, fill=HAIRF, w=3 * s)
    if rear:
        for i in range(5):  # combed back hair with frost in it
            line(d, c, [(hx - 18 * s + i * 9 * s, hy + 26 * s), (hx - 14 * s + i * 7 * s, hy - 30 * s)], w=1.6 * s, fill=(90, 84, 92))
        for i in range(10):
            circ(d, c, hx + (_h(i, 3) - .5) * 40 * s, hy + (_h(i, 4) - .5) * 56 * s, 1.6 * s, fill=(220, 228, 240), w=0)
        return
    fx = hx + f * 5 * s
    ell(d, c, fx, hy + 4 * s, rx, ry, fill=SKINF, w=3.5 * s)
    # hair over the top, parted in the middle, pulled tight
    poly(d, c, [(fx - rx - 1 * s, hy - 2 * s), (fx - rx + 4 * s, hy - 20 * s), (fx - 8 * s, hy - 32 * s), (fx + f * 2 * s, hy - 26 * s),
                (fx + 10 * s, hy - 32 * s), (fx + rx - 4 * s, hy - 20 * s), (fx + rx + 1 * s, hy - 2 * s), (fx + rx - 2 * s, hy - 26 * s),
                (fx, hy - 36 * s), (fx - rx + 2 * s, hy - 26 * s)], HAIRF, w=2 * s)
    # sunken shadows under the eyes
    ey = hy + 2 * s
    for i, ex in enumerate((fx - 11 * s + f * 3 * s, fx + 11 * s + f * 3 * s)):
        far = (f > 0 and i == 0) or (f < 0 and i == 1)
        sc = .8 if far else 1.0
        ell(d, c, ex, ey + 5 * s, 9 * s * sc, 6 * s, fill=SKINF_D, w=0)
        if eyes == "closed":
            arc(d, c, ex, ey - 2 * s, 7 * s * sc, 20, 160, w=2.4 * s)
            continue
        ell(d, c, ex, ey, 8 * s * sc, 5.5 * s, fill=(228, 234, 240), w=2.2 * s)
        px = ex + look * 3.5 * s + f * 1.5 * s
        circ(d, c, px, ey, 3.3 * s, fill=(170, 186, 204), w=0)   # pale iris
        circ(d, c, px, ey, 1.2 * s, fill=OUT, w=0)              # pin-prick pupil
        for k in range(4):  # frosted lashes
            lx = ex - 6 * s * sc + k * 4 * s * sc
            line(d, c, [(lx, ey - 5 * s), (lx - 1 * s, ey - 9 * s)], w=1.4 * s, fill=(236, 242, 252))
    # nose
    line(d, c, [(fx + f * 3 * s, ey + 4 * s), (fx + f * 6 * s, ey + 14 * s), (fx + f * 1 * s, ey + 16 * s)], w=2 * s, fill=SKINF_D)
    # mouth: thin blue lips; the smile stretches them wide and up, open shows the dark inside
    my = hy + 26 * s
    wdt = (9 + 9 * smile) * s
    up = 6 * smile * s
    if open_ > .02:
        poly(d, c, [(fx - wdt, my - up), (fx, my + 1 * s), (fx + wdt, my - up), (fx + wdt * .7, my + 4 * s + 6 * open_ * s),
                    (fx, my + 6 * s + 9 * open_ * s), (fx - wdt * .7, my + 4 * s + 6 * open_ * s)], (34, 30, 44), w=2 * s)
        for k in range(5):  # small grey teeth along the top
            tx = fx - wdt * .6 + k * wdt * .3
            line(d, c, [(tx, my - up * .3 + 1 * s), (tx, my + 3 * s)], w=2.2 * s, fill=(196, 200, 196))
    line(d, c, [(fx - wdt, my - up), (fx - wdt * .5, my), (fx, my + 1 * s), (fx + wdt * .5, my), (fx + wdt, my - up)], w=2.6 * s, fill=LIPS)
    if smile > .4:  # cracks in the frost at the corners of the smile
        for sd in (-1, 1):
            line(d, c, [(fx + sd * wdt, my - up), (fx + sd * (wdt + 6 * s), my - up - 5 * s)], w=1.4 * s, fill=SKINF_D)
    # frost speckles
    n = int(26 * frost)
    for i in range(n):
        a = _h(i, 1) * 2 * math.pi
        r = math.sqrt(_h(i, 2))
        circ(d, c, fx + math.cos(a) * r * rx * .9, hy + 4 * s + math.sin(a) * r * ry * .9, (.8 + _h(i, 3)) * s, fill=(236, 242, 252), w=0)


def skater(d, c, x, y, t=0.0, s=1.0, face=1, rear=False, skate=0.0, rate=0.8, lean=0.0, tilt=0.0, look=0.0, smile=0.0,
           open_=0.0, eyes="open", hl=None, hr=None, palm="down", frost=1.0, glide=0.0, part="all", step_ph=0.0, curl=None, offer=0.0, crouch=0.0, arms=True, **_):
    f = face if face else 0
    fs = f if f else 1
    ph = (t * rate + step_ph) % 1.0
    hip_y = y - (246 - 5 * skate - 8 * glide - 110 * crouch) * s
    hip = (x, hip_y)
    lean_ang = lean + 10 * skate * (1 if f else 0)
    rot = -f * lean_ang + tilt * (-1)   # rotated() turns counter-clockwise for positive angles

    def R(p):  # a point of the upper body after the lean / tilt (round the hip)
        a = math.radians(rot)
        dx, dy = p[0] - hip[0], p[1] - hip[1]
        return (hip[0] + dx * math.cos(a) + dy * math.sin(a), hip[1] - dx * math.sin(a) + dy * math.cos(a))

    sh_y = hip_y - 132 * s
    shw = 32 if not f else 11
    shl, shr = R((x - shw * s, sh_y + 10 * s)), R((x + shw * s, sh_y + 10 * s))
    # ---- arms (drawn straight to their hands, after the lean); in profile the back arm goes behind the body
    def default_hand(side):
        sw = math.sin(2 * math.pi * ph + (0 if side < 0 else math.pi)) * 14 * skate
        if f:  # skating in profile: hands clasped behind the back, like an old-time skater
            return R((x - f * (24 + (4 if side == f else 0)) * s, hip_y - 30 * s))
        return R((x + side * 46 * s, hip_y + 66 * s + sw * .4 * s))
    hands = [tuple(hl) if hl is not None else None, tuple(hr) if hr is not None else None]

    def arm(idx):
        side, sh = ((-1, shl), (1, shr))[idx]
        if not arms:  # the arms are drawn by someone else (pov_hold: they hold the camera's hands)
            return
        if offer > 0 and idx == 1 and not f:  # the hand held out towards us, palm up (it comes closer: bigger, lower)
            hand0 = default_hand(side)
            hx_, hy_ = lerp(hand0[0], x + 34 * s, offer), lerp(hand0[1], hip_y - 46 * s, offer)   # raised forward to chest height
            elbow = (lerp(sh[0] + 22 * s, sh[0] + 30 * s, offer), lerp(sh[1] + 88 * s, sh[1] + 62 * s, offer))  # foreshortened forearm
            limb(d, c, sh, elbow, 13 * s, DRESS)
            limb(d, c, elbow, (hx_, hy_ - 6 * s), lerp(12, 22, offer) * s, DRESS)
            _offer_hand(d, c, hx_, hy_, s * (1 + .25 * offer), offer)
            return
        tgt = hands[idx]
        if tgt is not None:
            tgt = (x + tgt[0] * s, y + tgt[1] * s)
        else:
            tgt = default_hand(side)
        dx, dy = tgt[0] - sh[0], tgt[1] - sh[1]
        dist = math.hypot(dx, dy) or 1
        wrist = (tgt[0] - dx / dist * 22 * s, tgt[1] - dy / dist * 22 * s)
        if f and hands[idx] is None:  # hands behind the back: elbow down and back, forearm in behind the waist
            elbow = R((x - f * 30 * s, hip_y - 34 * s))
            wrist = R((x - f * 12 * s, hip_y - 20 * s))
            limb(d, c, sh, elbow, 13 * s, DRESS)
            limb(d, c, elbow, wrist, 12 * s, DRESS)
            circ(d, c, wrist[0], wrist[1], 7.5 * s, fill=DRESS, w=2.4 * s)
            return
        elbow = _ik(sh, wrist, 92 * s, 88 * s, (side, .5) if not f else (-f * 1.0, .3))
        limb(d, c, sh, elbow, 13 * s, DRESS)
        limb(d, c, elbow, wrist, 12 * s, DRESS)
        circ(d, c, wrist[0], wrist[1], 7.5 * s, fill=DRESS, w=2.4 * s)  # lace cuff
        ang = math.degrees(math.atan2(dy, dx))
        cu = curl if curl is not None else {"up": .15, "down": .25, "grip": .85}.get(palm, .25)
        long_hand(d, c, wrist[0] + dx / dist * 4 * s, wrist[1] + dy / dist * 4 * s, s * .5, ang=ang, curl=cu, col=SKINF)

    back_idx = (0 if f > 0 else 1) if f else None
    behind = [i for i in (0, 1) if f and (i == back_idx or hands[i] is None)]  # hands behind the back: both arms behind her
    if part != "hands":
        for i in behind:  # first of all, so the skirt and the dress cover them (only the elbow shows behind her back)
            arm(i)
        # ---- legs
        legs = []
        for i in range(2):
            u = (ph + i * .5) % 1.0
            back = 72 * skate * .5 * (1 - math.cos(2 * math.pi * u))
            lift = 20 * skate * max(0.0, -math.sin(2 * math.pi * u))
            if glide > 0 and i == 1:
                back, lift = lerp(back, 110, glide), lerp(lift, 70, glide)
            if f:
                foot = (x + f * (10 - back) * s, y - lift * s)
                side = (-1 if i == 0 else 1) * 5 * s
                hipp = (x + side * .4, hip_y)
            else:
                side = -1 if i == 0 else 1
                foot = (x + side * (16 + back * .75) * s, y - lift * s)
                hipp = (x + side * 13 * s, hip_y)
            ank = (foot[0], foot[1] - 48 * s)
            knee = _ik(hipp, ank, 96 * s, 100 * s, (f, -.2) if f else (side * .4, -.2))
            legs.append((hipp, knee, ank, foot, lift, i))
        order = sorted(legs, key=lambda q: q[5] if f >= 0 else -q[5])
        for hipp, knee, ank, foot, lift, i in order:
            col = shade(TIGHTS, .9) if (f and i == 0) else TIGHTS
            limb(d, c, hipp, knee, 17 * s, col)
            limb(d, c, knee, ank, 14 * s, col)
            la = math.atan2(lift, 60) * .9 if f else 0.0
            _skate_boot(d, c, ank[0], ank[1], s, f, lift_ang=la)
        # ---- skirt (flared, scalloped hem, swaying with the strokes)
        sway = math.sin(2 * math.pi * ph) * 10 * skate * s
        wl, wr = R((x - 22 * s, hip_y - 52 * s)), R((x + 22 * s, hip_y - 52 * s))
        hem_y = hip_y + 70 * s
        hl_, hr_ = (x - 72 * s + sway - f * 8 * s, hem_y), (x + 72 * s + sway - f * 8 * s, hem_y - 4 * s * f)
        pts = [wl, wr, hr_]
        n = 7
        for k in range(n + 1):
            u = k / n
            px = hr_[0] + (hl_[0] - hr_[0]) * u
            py = hr_[1] + (hl_[1] - hr_[1]) * u + math.sin(u * math.pi * n) * 5 * s
            pts.append((px, py))
        poly(d, c, pts, DRESS, w=3 * s)
        for k in range(4):  # folds
            u = (k + 1) / 5
            a = (wl[0] + (wr[0] - wl[0]) * u, wl[1] + (wr[1] - wl[1]) * u)
            b = (hl_[0] + (hr_[0] - hl_[0]) * u, hem_y - 6 * s)
            line(d, c, [a, b], w=1.8 * s, fill=DRESS_D)
        for k in range(n):  # scallop lace
            u = (k + .5) / n
            px = hr_[0] + (hl_[0] - hr_[0]) * u
            arc(d, c, px, hem_y + 1 * s, 6 * s, 0, 180, w=1.6 * s, fill=DRESS_D)

        # ---- upper body on its own layer so it can lean / tip round the hip
        def upper(dd):
            cy = sh_y
            tw, ww = (34, 23) if not f else (22, 17)
            poly(dd, c, [(x - tw * s, cy), (x + tw * s, cy), (x + ww * s, hip_y - 50 * s), (x - ww * s, hip_y - 50 * s)], DRESS, w=3 * s)
            line(dd, c, [(x, cy + 14 * s), (x, hip_y - 52 * s)], w=1.6 * s, fill=DRESS_D)
            for k in range(6):  # a row of little buttons
                circ(dd, c, x, cy + 20 * s + k * 13 * s, 2.2 * s, fill=DRESS_D, w=0)
            rect(dd, c, x - (ww + 1) * s, hip_y - 58 * s, x + (ww + 1) * s, hip_y - 48 * s, fill=(150, 150, 160), w=2 * s)  # a faded sash
            # long thin neck and the high lace collar
            limb(dd, c, (x, cy - 30 * s), (x, cy + 4 * s), 13 * s, SKINF)
            poly(dd, c, [(x - 13 * s, cy - 22 * s), (x + 13 * s, cy - 22 * s), (x + 16 * s, cy + 2 * s), (x - 16 * s, cy + 2 * s)], DRESS, w=2.4 * s)
            for k in range(4):
                arc(dd, c, x - 10 * s + k * 7 * s, cy - 22 * s, 3.5 * s, 180, 360, w=1.4 * s, fill=DRESS_D)
            _face(dd, c, x + look * 4 * s, cy - 64 * s, s, f, look, smile, open_, eyes, frost, rear, t)
        rotated(d, c, hip[0], hip[1], rot, upper)
        for i in (0, 1):
            if i not in behind:
                arm(i)
        return
    arm(0)
    arm(1)


def _offer_hand(d, c, x, y, s, k):
    """A long grey hand held out palm up, seen from above and in front: the palm, four long fingers coming at us, the thumb."""
    col = SKINF
    fingers = []
    for i in range(4):
        bx = x - 15 * s + i * 10 * s
        L1 = (26 + 5 * (i in (1, 2))) * s
        tip = (bx + (i - 1.5) * 5 * s, y + 18 * s + L1)
        fingers.append([(bx, y + 10 * s), (bx + (i - 1.5) * 3 * s, y + 10 * s + L1 * .6), tip])
    thumb = [(x + 18 * s, y + 4 * s), (x + 30 * s, y + 14 * s), (x + 34 * s, y + 26 * s)]
    ell(d, c, x, y + 4 * s, 22 * s, 15 * s, fill=OUT, w=0)
    for fg in fingers + [thumb]:
        line(d, c, fg, w=12 * s, fill=OUT)
    ell(d, c, x, y + 4 * s, 19 * s, 12 * s, fill=col, w=0)
    for fg in fingers + [thumb]:
        line(d, c, fg, w=7.5 * s, fill=col)
    for fg in fingers:
        circ(d, c, fg[-1][0], fg[-1][1] - 1 * s, 2.6 * s, fill=(150, 158, 172), w=0)
    arc(d, c, x - 2 * s, y + 2 * s, 9 * s, 200, 340, w=1.4 * s, fill=SKINF_D)   # the lines of the palm


def skater_top(d, c, x, y, t=0.0, s=1.0, ang=0.0, skate=0.0, rate=0.8, arms=0.0, hr_xy=None, **_):
    """From straight above. (x, y) = under her; ang = the way she faces (0 = up the screen)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):
        return (x + u * ca + v * sa, y - v * ca + u * sa)
    ph = (t * rate) % 1.0
    for i, side in enumerate((-1, 1)):  # the blades sticking out under the skirt
        u = (ph + i * .5) % 1.0
        back = 60 * skate * .5 * (1 - math.cos(2 * math.pi * u))
        a, b = P(side * (10 + back * .3) * s, (24 - back) * s), P(side * (12 + back * .3) * s, (-30 - back) * s)
        line(d, c, [a, b], w=8 * s, fill=OUT)
        line(d, c, [a, b], w=5 * s, fill=BOOT)
    circ(d, c, *P(0, 0), 44 * s, fill=DRESS, w=3 * s)                # the skirt
    for k in range(8):
        a = k * math.pi / 4
        line(d, c, [P(math.cos(a) * 18 * s, math.sin(a) * 18 * s), P(math.cos(a) * 42 * s, math.sin(a) * 42 * s)], w=1.6 * s, fill=DRESS_D)
    for side in (-1, 1):  # arms out for balance (or one to a hand)
        sh = P(side * 30 * s, 0)
        if side > 0 and hr_xy is not None:
            hd = tuple(hr_xy)
        else:
            hd = P(side * (58 + 20 * arms) * s, (14 - 30 * arms) * s)
        line(d, c, [sh, hd], w=15 * s, fill=OUT)
        line(d, c, [sh, hd], w=10 * s, fill=DRESS)
        circ(d, c, hd[0], hd[1], 7 * s, fill=SKINF, w=2 * s)
    ell(d, c, *P(0, 0), 34 * s, 22 * s, fill=DRESS_D, w=3 * s)         # shoulders
    circ(d, c, *P(0, 2 * s), 19 * s, fill=HAIRF, w=3 * s)              # head from above
    circ(d, c, *P(0, -8 * s), 10 * s, fill=HAIRF, w=2.4 * s)           # the bun
    line(d, c, [P(0, 18 * s), P(0, 4 * s)], w=1.5 * s, fill=(90, 84, 92))


SCR_BLADE = (40, 70, 150)
SCR_POLE = (160, 120, 70)


def nico_scrape(d, c, x, y, t=0.0, s=1.0, face=1, walk=0.0, push=1.0, **kw):
    """Nico pushing the wide snow scraper. (x, y) = between his feet."""
    f = face
    kw.pop("hold", None)
    if f == 0:   # coming at us: the blade across in front of his feet, the pole up to both hands at his chest
        bx, by = x, y + 26 * s
        top = (x + 4 * s, y - 196 * s)
        hands = [(x - 6 * s, y - 182 * s), (x + 8 * s, y - 136 * s)]
        r = ch.nico(d, c, x, y, t, s=s, face=0, walk=walk, hands=hands, **kw)
        poly(d, c, [(bx - 86 * s, by - 26 * s), (bx + 86 * s, by - 26 * s), (bx + 90 * s, by), (bx - 90 * s, by)], SCR_BLADE, w=3 * s)
        line(d, c, [(bx, by - 26 * s), top], w=10 * s, fill=OUT)
        line(d, c, [(bx, by - 26 * s), top], w=5.5 * s, fill=SCR_POLE)
        for hx, hy in hands:
            circ(d, c, hx, hy + 4 * s, 11 * s, fill=ch.SKIN, w=3 * s)
        return r
    blade = (x + f * 100 * s, y)
    top = (x - f * 6 * s, y - 196 * s)

    def on_pole(u):
        return (blade[0] + (top[0] - blade[0]) * u, blade[1] - 20 * s + (top[1] - blade[1] + 20 * s) * u)
    front, back = on_pole(.5), on_pole(.82)
    hands = [back, front] if f > 0 else [front, back]
    r = ch.nico(d, c, x, y, t, s=s, face=f, walk=walk, hands=hands, **kw)
    # the blade: a long rubber-edged plate seen a little from the side
    poly(d, c, [(blade[0] - 18 * s, y - 26 * s), (blade[0] + 18 * s, y - 30 * s), (blade[0] + 24 * s, y + 2 * s), (blade[0] - 22 * s, y + 4 * s)], SCR_BLADE, w=3 * s)
    line(d, c, [(blade[0] - 22 * s, y + 3 * s), (blade[0] + 24 * s, y + 1 * s)], w=4 * s, fill=(30, 30, 34))
    line(d, c, [(blade[0], y - 26 * s), top], w=10 * s, fill=OUT)
    line(d, c, [(blade[0], y - 26 * s), top], w=5.5 * s, fill=SCR_POLE)
    for hx, hy in (front, back):
        circ(d, c, hx, hy + 4 * s, 11 * s, fill=ch.SKIN, w=3 * s)
    if push > 0 and walk > 0:  # a little wave of snow in front of the blade
        for i in range(5):
            ell(d, c, blade[0] + f * (20 + i * 3) * s, y - 4 * s - i * 2 * s, 9 * s, 5 * s, fill=(236, 240, 250), w=1.2 * s)
    return r


def nico_top_scrape(d, c, x, y, t=0.0, s=1.0, ang=0.0, walk=0.0, **_):
    """Nico from straight above pushing the scraper (ang = the way he walks, 0 = up the screen)."""
    from .chars_house import nico_top
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):
        return (x + u * ca + v * sa, y - v * ca + u * sa)
    a, b = P(-46 * s, 92 * s), P(46 * s, 92 * s)
    line(d, c, [a, b], w=16 * s, fill=OUT)
    line(d, c, [a, b], w=11 * s, fill=SCR_BLADE)
    line(d, c, [P(0, 90 * s), P(0, 18 * s)], w=8 * s, fill=OUT)
    line(d, c, [P(0, 90 * s), P(0, 18 * s)], w=4 * s, fill=SCR_POLE)
    for side, v in ((-1, 44), (1, 30)):  # forearms to the pole (under the shoulders)
        line(d, c, [P(side * 40 * s, 0), P(side * 3 * s, v * s)], w=19 * s, fill=OUT)
        line(d, c, [P(side * 40 * s, 0), P(side * 3 * s, v * s)], w=14 * s, fill=HOOD)
        circ(d, c, *P(side * 3 * s, v * s), 7 * s, fill=ch.SKIN, w=2 * s)
    nico_top(d, c, x, y, t, s=s, walk=walk, ang=ang, hold="free")


def nico_slide(d, c, x, y, t=0.0, s=1.0, face=1, eyes="scared", mouth="o", **_):
    """Flat on his chest on the ice, head first (face = the way his head points). (x, y) = the ice under his middle."""
    f = 1 if face >= 0 else -1

    def draw(dd):
        ch.nico(dd, c, x, y + 140 * s, t, s=s, face=f, pose="push_up", eyes=eyes, mouth=mouth, bob=False)
    # the standing drawing turned flat: feet behind, head and reaching hands ahead
    rotated(d, c, x, y - 40 * s, -90 * f, draw)


def pov_hold(d, c, x=360, y=1100, t=0.0, k=1.0, s=1.0, shake=0.0, sh=None, dim=.7, col=None, hcol=None, **_):
    """First person: his two hands reaching forward from the bottom of the frame, her long grey hands closing round them."""
    jx = math.sin(t * 47) * 3 * shake
    for side in (-1, 1):
        hx, hy = x + side * 120 * s + jx, y - 120 * s
        limb(d, c, (x + side * 250 * s, H + 260), (hx + side * 10 * s, hy + 50 * s), 120 * s, HOOD)
        poly(d, c, [(hx - 46 * s, hy + 50 * s), (hx + 46 * s, hy + 50 * s), (hx + 40 * s, hy - 40 * s), (hx + 12 * s, hy - 66 * s), (hx - 34 * s, hy - 50 * s)], ch.SKIN, w=5 * s)
        for i in range(3):
            line(d, c, [(hx - 20 * s + i * 18 * s, hy - 40 * s), (hx - 22 * s + i * 18 * s, hy - 70 * s)], w=26 * s, fill=OUT)
            line(d, c, [(hx - 20 * s + i * 18 * s, hy - 40 * s), (hx - 22 * s + i * 18 * s, hy - 70 * s)], w=17 * s, fill=ch.SKIN)
    for i, side in enumerate((-1, 1)):  # her long arms come down from her shoulders and her hands close over his
        e = ease(min(1.0, k / .7))
        shp = tuple(sh[i]) if sh else (x + side * 60 * s, -400)
        rest = (shp[0] + side * 40 * s, shp[1] + 330 * s)          # hanging by her side
        grip = (x + side * 120 * s + jx, y - 250 * s)               # over his hands
        hx, hy = lerp(rest[0], grip[0], e), lerp(rest[1], grip[1], e)
        L = math.hypot(hx - shp[0], hy - shp[1]) or 1
        el = ((shp[0] + hx) / 2 + side * 60 * s * (1 - e * .6), (shp[1] + hy) / 2)
        sc = tuple(col) if col else shade(DRESS, dim)
        limb(d, c, shp, el, 30 * s, sc)
        limb(d, c, el, (hx, hy - 30 * s), 27 * s, sc)
        long_hand(d, c, hx, hy - 30 * s, s * 1.5, ang=math.degrees(math.atan2(hy - el[1], hx - el[0])), curl=.2 + .55 * max(0.0, (k - .7) / .3),
                  col=tuple(hcol) if hcol else shade(SKINF, dim + .1))


ACTORS = {"skater": skater, "skater_top": skater_top, "nico_scrape": nico_scrape, "nico_top_scrape": nico_top_scrape,
          "nico_slide": nico_slide, "pov_hold": pov_hold}
