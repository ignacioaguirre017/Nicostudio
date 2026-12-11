"""The man in dryer nine (ep009): a tall, gaunt man whose skin and clothes have been tumbled for years -
grey-blue, wrinkled like laundry, a shrunken striped T-shirt, wet black hair, pale eyes with pin-prick pupils
and a smile that stretches his whole face. Drawn from a joint skeleton so he can pour out of the drum,
fold onto the floor and unfold to his full height in one continuous movement."""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, arc, shade, mix, glow, rotated, ease

SKIN = (178, 190, 194)
SKIN_D = (146, 158, 164)
SHIRT = (214, 206, 190)
STRIPE = (120, 140, 170)
PANTS = (92, 96, 104)
HAIR = (14, 16, 20)


def man_head(d, c, hx, hy, s, ang=0.0, grin=0.0, look=0.0, eyes="wide", wet=True, press=0.0, t=0.0, pupil_dy=0.0):
    """His head (centre hx, hy). ang = rotation in degrees (180 = upside down). grin 0..1 = the smile that splits
    his face (the jaw stretches with it). press 0..1 flattens the face against glass (it widens a little)."""
    def draw(dd):
        rx = (32 + 6 * press + 8 * grin) * s
        ry = (42 + 12 * grin - 3 * press) * s
        cy = hy + 6 * grin * s
        # wet hair at the back, hanging (drawn first, behind the face)
        for k in range(-5, 6):
            x0 = hx + k * 6 * s
            ln = (40 + (k * 29 % 22)) * s
            dd_pts = [(x0, cy - ry * 0.7), (x0 + k * 2.6 * s, cy - ry * 0.2), (x0 + k * 3.4 * s + math.sin(t + k) * 1.5 * s,
                                                                                   cy - ry * 0.7 + ln)]
            if abs(k) >= 3:
                line(dd, c, dd_pts, w=6 * s, fill=HAIR)
        ell(dd, c, hx, cy, rx, ry, fill=SKIN, w=3.5 * s)
        # wrinkles, like cloth that's been through the wash too many times
        for k, (a0, a1, r) in enumerate(((200, 250, 0.8), (290, 340, 0.8), (20, 60, 0.6), (120, 160, 0.6))):
            arc(dd, c, hx, cy, r * rx, a0, a1, w=1.6 * s, fill=SKIN_D)
        line(dd, c, [(hx - 22 * s, cy - ry * 0.55), (hx + 20 * s, cy - ry * 0.6)], w=1.5 * s, fill=SKIN_D)
        # hair plastered over the top of the head
        poly(dd, c, [(hx - rx * 1.02, cy - ry * 0.15), (hx - rx * 0.8, cy - ry * 0.8), (hx - 6 * s, cy - ry * 1.04),
                     (hx + rx * 0.8, cy - ry * 0.82), (hx + rx * 1.02, cy - ry * 0.1), (hx + rx * 0.7, cy - ry * 0.5),
                     (hx + 10 * s, cy - ry * 0.62), (hx - 4 * s, cy - ry * 0.4), (hx - rx * 0.6, cy - ry * 0.5)],
             HAIR, w=2 * s)
        for k in (-0.7, -0.35, 0.5):  # strands stuck to his forehead
            line(dd, c, [(hx + k * rx, cy - ry * 0.55), (hx + k * rx * 0.9, cy - ry * 0.1)], w=3 * s, fill=HAIR)
        # eyes: wide, pale, ringed with grey, pupils like pin-pricks
        ey = cy - ry * 0.16
        for sx in (-1, 1):
            ex = hx + sx * 14 * s + look * 4 * s
            ell(dd, c, ex, ey + 2 * s, 13 * s, 12 * s, fill=(110, 120, 128), w=0)
            ell(dd, c, ex, ey, 10 * s, 9.5 * s, fill=(244, 246, 240), w=2.5 * s)
            if eyes == "wide":
                circ(dd, c, ex + look * 4 * s, ey + pupil_dy * s, 1.7 * s, fill=OUT, w=0)
            elif eyes == "shut":
                line(dd, c, [(ex - 9 * s, ey), (ex + 9 * s, ey)], w=3 * s)
        line(dd, c, [(hx + look * 3 * s, ey + 6 * s), (hx - 3 * s + look * 3 * s, ey + 18 * s),
                     (hx + 3 * s + look * 3 * s, ey + 19 * s)], w=2 * s, fill=SKIN_D)  # nose
        my = cy + ry * 0.48
        mx = hx + look * 3 * s
        if grin < 0.05:
            line(dd, c, [(mx - 10 * s, my), (mx + 10 * s, my - 1 * s)], w=2.5 * s)
            return
        mw = (12 + 22 * grin) * s
        dip = (5 + 16 * grin) * s
        top = [(mx - mw + 2 * mw * i / 14, my + math.sin(math.pi * i / 14) * dip * 0.2) for i in range(15)]
        top[0] = (top[0][0], top[0][1] - 9 * s * grin)
        top[-1] = (top[-1][0], top[-1][1] - 9 * s * grin)
        bot = [(mx - mw + 2 * mw * i / 14, my + math.sin(math.pi * i / 14) * dip) for i in range(14, -1, -1)]
        poly(dd, c, top + bot, (20, 12, 14), w=2.5 * s)
        n = int(8 + 10 * grin)
        for i in range(1, n):  # small grey teeth
            u = i / n
            tx = mx - mw + 2 * mw * u
            ty = my + math.sin(math.pi * u) * dip * 0.2
            poly(dd, c, [(tx - 2 * s, ty), (tx + 2 * s, ty), (tx, ty + 4.5 * s)], (214, 214, 204), w=0)
        for sx in (-1, 1):  # deep creases at the corners of the smile
            arc(dd, c, mx + sx * mw * 1.05, my - 6 * s * grin, 7 * s, 90 - sx * 60, 90 + sx * 60 if sx < 0 else 150,
                w=1.6 * s, fill=SKIN_D)
    if abs(ang) > 0.5:
        rotated(d, c, hx, hy, -ang, draw)
    else:
        draw(d)


# ------------------------------------------------------------------ skeleton keyframes
# Offsets in px at s = 1 from (x, floor y). 'H' marks the hole height (replaced at run time).
def _kf_emerge(H):
    return [
        (0.00, dict(head=(0, -H - 8), ang=0, neck=(0, -H), shl=(-6, -H), shr=(6, -H), ell=(-4, -H), elr=(4, -H),
                    hl=(-2, -H), hr=(2, -H), hip=(0, -H), knl=(0, -H), knr=(0, -H), fl=(0, -H), fr=(0, -H))),
        (0.30, dict(head=(10, -H + 96), ang=170, neck=(6, -H + 44), shl=(-40, -H + 30), shr=(46, -H + 30),
                    ell=(-84, -H + 120), elr=(92, -H + 118), hl=(-104, -H + 220), hr=(112, -H + 214),
                    hip=(0, -H), knl=(0, -H), knr=(0, -H), fl=(0, -H), fr=(0, -H))),
        (0.60, dict(head=(8, -H + 236), ang=180, neck=(6, -H + 184), shl=(-44, -H + 170), shr=(50, -H + 170),
                    ell=(-118, -H + 214), elr=(124, -H + 210), hl=(-118, -6), hr=(122, -6),
                    hip=(0, -H + 18), knl=(-10, -H), knr=(10, -H), fl=(0, -H), fr=(0, -H))),
        (0.82, dict(head=(16, -90), ang=110, neck=(10, -120), shl=(-40, -118), shr=(52, -120),
                    ell=(-110, -70), elr=(120, -70), hl=(-120, -6), hr=(126, -6),
                    hip=(4, -170), knl=(-60, -H + 40), knr=(64, -H + 50), fl=(-30, -H + 10), fr=(30, -H + 10))),
        (1.00, dict(head=(4, -262), ang=0, neck=(2, -214), shl=(-46, -196), shr=(48, -196),
                    ell=(-98, -120), elr=(100, -120), hl=(-76, -14), hr=(80, -14),
                    hip=(0, -70), knl=(-82, -170), knr=(84, -170), fl=(-60, 0), fr=(62, 0))),
        (2.00, dict(head=(0, -432), ang=0, neck=(0, -384), shl=(-50, -364), shr=(50, -364),
                    ell=(-66, -250), elr=(66, -250), hl=(-70, -130), hr=(70, -130),
                    hip=(0, -214), knl=(-20, -108), knr=(20, -108), fl=(-26, 0), fr=(26, 0))),
    ]


def _interp(kfs, k):
    if k <= kfs[0][0]:
        return dict(kfs[0][1])
    for (k0, a), (k1, b) in zip(kfs, kfs[1:]):
        if k <= k1:
            u = ease((k - k0) / (k1 - k0))
            out = {}
            for key in a:
                if key == "ang":
                    out[key] = a[key] + (b[key] - a[key]) * u
                else:
                    out[key] = (a[key][0] + (b[key][0] - a[key][0]) * u, a[key][1] + (b[key][1] - a[key][1]) * u)
            return out
    return dict(kfs[-1][1])


def _ik(a, b, l1, l2, bend):
    dx, dy = b[0] - a[0], b[1] - a[1]
    dist = math.hypot(dx, dy) or 1.0
    if dist >= l1 + l2 - 0.5:
        k = (l1 + l2 - 0.5) / dist
        b = (a[0] + dx * k, a[1] + dy * k)
        dist = l1 + l2 - 0.5
    aa = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(0.0, l1 * l1 - aa * aa))
    mx, my = a[0] + dx / dist * aa, a[1] + dy / dist * aa
    return (mx - dy / dist * h * bend, my + dx / dist * h * bend), b


def _limb(d, c, a, j, b, w, col, wb=None):
    wb = wb or w
    line(d, c, [a, j], w=w + 5, fill=OUT)
    line(d, c, [j, b], w=wb + 5, fill=OUT)
    line(d, c, [a, j], w=w, fill=col)
    line(d, c, [j, b], w=wb, fill=col)
    circ(d, c, j[0], j[1], max(w, wb) * 0.5, fill=col, w=0)


def _hand(d, c, x, y, s, ang, col=SKIN, curl=0.0, spread=1.0):
    ell(d, c, x, y, 11 * s, 11 * s, fill=col, w=2.5 * s)
    for i in range(5):
        a = math.radians(ang + (i - 2) * 16 * spread + (-34 if i == 0 else 0))
        L1, L2 = (24 if i == 0 else 34 + 6 * (i in (2, 3))) * s, (14 if i == 0 else 24) * s
        p1 = (x + math.cos(a) * L1, y + math.sin(a) * L1)
        k = a + math.radians(50 * curl)
        p2 = (p1[0] + math.cos(k) * L2, p1[1] + math.sin(k) * L2)
        line(d, c, [(x, y), p1, p2], w=7.5 * s, fill=OUT)
        line(d, c, [(x, y), p1, p2], w=4.5 * s, fill=col)


def _body(d, c, J, s, t, grin=0.0, look=0.0, eyes="wide", draw_hands=True, hands_only=False):
    """Draw him from joint screen positions J."""
    if hands_only:
        for side in ("l", "r"):
            h, e = J["h" + side], J["el" + side]
            line(d, c, [((h[0] + e[0]) / 2, (h[1] + e[1]) / 2), h], w=15 * s, fill=OUT)
            line(d, c, [((h[0] + e[0]) / 2, (h[1] + e[1]) / 2), h], w=10 * s, fill=SKIN)
            _hand(d, c, h[0], h[1], s, 90 + (12 if side == "l" else -12), curl=0.35 if side == "l" else -0.35, spread=0.7)
        return
    # legs (sweatpants, bare grey feet)
    for side in ("l", "r"):
        hp = (J["hip"][0] + (-14 if side == "l" else 14) * s, J["hip"][1])
        kn, ft = J["kn" + side], J["f" + side]
        if math.hypot(ft[0] - hp[0], ft[1] - hp[1]) < 4 * s:
            continue
        _limb(d, c, hp, kn, (ft[0], ft[1] - 10 * s), 22 * s, PANTS, 19 * s)
        if J.get("feet", True) and math.hypot(ft[0] - kn[0], ft[1] - kn[1]) > 30 * s:
            sd = -1 if side == "l" else 1
            poly(d, c, [(ft[0] - sd * 10 * s, ft[1] - 12 * s), (ft[0] + sd * 30 * s, ft[1] - 6 * s), (ft[0] + sd * 32 * s, ft[1]),
                        (ft[0] - sd * 12 * s, ft[1])], SKIN, w=2.5 * s)
    # torso: the shrunken striped shirt, riding up over a grey belly
    nk, hip = J["neck"], J["hip"]
    vx, vy = nk[0] - hip[0], nk[1] - hip[1]
    L = math.hypot(vx, vy) or 1.0
    nx, ny = -vy / L, vx / L
    shl, shr = J["shl"], J["shr"]
    hw = 24 * s
    hl_, hr_ = (hip[0] + nx * hw, hip[1] + ny * hw), (hip[0] - nx * hw, hip[1] - ny * hw)
    if math.hypot(hl_[0] - shl[0], hl_[1] - shl[1]) > math.hypot(hr_[0] - shl[0], hr_[1] - shl[1]):
        hl_, hr_ = hr_, hl_
    if L > 20 * s:
        poly(d, c, [shl, shr, hr_, hl_], SKIN, w=3 * s)                      # belly / waist
        k = 0.72
        sl = (shl[0] + (hl_[0] - shl[0]) * k, shl[1] + (hl_[1] - shl[1]) * k)
        sr = (shr[0] + (hr_[0] - shr[0]) * k, shr[1] + (hr_[1] - shr[1]) * k)
        poly(d, c, [shl, shr, sr, sl], SHIRT, w=3 * s)                        # shirt
        for q in range(1, 5):
            u = q / 5 * k
            a_ = (shl[0] + (hl_[0] - shl[0]) * u, shl[1] + (hl_[1] - shl[1]) * u)
            b_ = (shr[0] + (hr_[0] - shr[0]) * u, shr[1] + (hr_[1] - shr[1]) * u)
            line(d, c, [a_, b_], w=5 * s, fill=STRIPE, round_caps=False)
        for q in (0.3, 0.6):  # wrinkles
            a_ = (shl[0] + (sl[0] - shl[0]) * q + 6 * s, shl[1] + (sl[1] - shl[1]) * q)
            line(d, c, [a_, (a_[0] + 20 * s, a_[1] + 8 * s)], w=1.4 * s, fill=shade(SHIRT, 0.8))
    else:
        circ(d, c, nk[0], nk[1], 30 * s, fill=SHIRT, w=3 * s)
    # arms: grey, far too long, short shirt sleeves at the top
    for side in ("l", "r"):
        sh, el, h = J["sh" + side], J["el" + side], J["h" + side]
        if math.hypot(h[0] - sh[0], h[1] - sh[1]) < 4 * s:
            continue
        _limb(d, c, sh, el, h, 15 * s, SKIN, 13 * s)
        mid = (sh[0] + (el[0] - sh[0]) * 0.35, sh[1] + (el[1] - sh[1]) * 0.35)
        line(d, c, [sh, mid], w=30 * s, fill=OUT)
        line(d, c, [sh, mid], w=25 * s, fill=SHIRT)
        if draw_hands:
            _hand(d, c, h[0], h[1], s, math.degrees(math.atan2(h[1] - el[1], h[0] - el[0])), curl=0.2)
    # neck + head
    hd = J["head"]
    line(d, c, [nk, hd], w=19 * s, fill=OUT)
    line(d, c, [nk, hd], w=14 * s, fill=SKIN)
    man_head(d, c, hd[0], hd[1], s, ang=J.get("ang", 0.0), grin=grin, look=look, eyes=eyes, t=t)
    # drips
    for q in range(3):
        kk = (t * 1.2 + q / 3) % 1
        px_ = J["hip"][0] + (q - 1) * 20 * s
        circ(d, c, px_, J["hip"][1] + kk * 60 * s, 2.5 * s, fill=(150, 190, 220), w=0)


def dryer_man(d, c, x, y, t=0.0, s=1.0, mode="pose", k=2.0, hole_dy=266.0, grin=0.0, look=0.0, eyes="wide",
              bow=0.0, hl_x=None, hl_y=None, hr_x=None, hr_y=None, part=None, arm=0.0, arm_ang=110.0, dark=None,
              head_tilt=0.0, sway=1.0, talk=0.0):
    if talk > 0:
        grin = grin * (0.75 + 0.25 * abs(math.sin(t * 9.0)))
    """(x, y) = the floor point under dryer 9's door (mode 'pose') or under him.
    mode 'pose': k 0..1 = pouring out of the open door (hole_dy px at s=1 above the floor) and folding onto the
       floor; k 1..2 = unfolding from that crouch up to his full height (about 2.2 m).
    mode 'stand': standing tall; bow 0..1 bends him down over someone in front of him; hl_/hr_ = where his hands
       are (screen points) - part 'hands' draws only the hands and forearms (put that in top_actors so they lie
       over the person's shoulders).
    mode 'arm': only one arm sliding out of the hole (x, y = the hole centre): arm 0..1 = how far it has come,
       arm_ang = the direction it reaches (degrees, 90 = straight down).
    dark = (cx, cy, r): parts inside that circle (the open drum) are drawn in shadow."""
    from PIL import Image, ImageDraw
    if mode == "head":  # just his head and shoulders, leaning into the frame (x, y = head centre)
        sh_y = y + 70 * s
        for sd in (-1, 1):
            line(d, c, [(x + sd * 56 * s, sh_y + 20 * s), (x + sd * 80 * s, sh_y + 300 * s)], w=31 * s, fill=OUT)
            line(d, c, [(x + sd * 56 * s, sh_y + 20 * s), (x + sd * 80 * s, sh_y + 300 * s)], w=25 * s, fill=SKIN)
        poly(d, c, [(x - 58 * s, sh_y + 300 * s), (x - 70 * s, sh_y + 20 * s), (x - 40 * s, sh_y), (x + 40 * s, sh_y),
                    (x + 70 * s, sh_y + 20 * s), (x + 58 * s, sh_y + 300 * s)], SHIRT, w=3 * s)
        for q in range(1, 6):
            line(d, c, [(x - 62 * s, sh_y + q * 40 * s), (x + 62 * s, sh_y + q * 40 * s)], w=6 * s, fill=STRIPE,
                 round_caps=False)
        line(d, c, [(x, y + 20 * s), (x, sh_y + 6 * s)], w=24 * s, fill=OUT)
        line(d, c, [(x, y + 20 * s), (x, sh_y + 6 * s)], w=18 * s, fill=SKIN)
        man_head(d, c, x, y, s, ang=head_tilt, grin=grin, look=look, eyes=eyes, t=t)
        return
    if mode == "arm":
        L = 340 * s * arm
        a = math.radians(arm_ang)
        el = (x + math.cos(a - 0.5) * L * 0.5, y + math.sin(a - 0.5) * L * 0.5)
        h = (x + math.cos(a) * L, y + math.sin(a) * L)
        if L > 4:
            line(d, c, [(x, y), el, h], w=19 * s, fill=OUT)
            line(d, c, [(x, y), el, h], w=13 * s, fill=SKIN)
            for q in range(1, 4):  # creases along the arm, like a wet sleeve
                u = q / 4
                px_, py_ = x + (el[0] - x) * u * 1.6, y + (el[1] - y) * u * 1.6
                if u < 0.6:
                    line(d, c, [(px_ - 5 * s, py_), (px_ + 5 * s, py_ + 3 * s)], w=1.5 * s, fill=SKIN_D)
            _hand(d, c, h[0], h[1], s, math.degrees(math.atan2(h[1] - el[1], h[0] - el[0])), spread=1.2,
                  curl=0.3 * math.sin(t * 2.0))
        _shadow_in_hole(d, c, x, y, 0.27 * 200 * s * 0.92)
        return
    if mode == "pose":
        H = hole_dy
        J = _interp(_kf_emerge(H), k)
    else:  # stand
        J = _interp(_kf_emerge(hole_dy), 2.0)
        if bow > 0:  # bend over: head and shoulders come down and forward (towards us)
            for key in ("head", "neck", "shl", "shr", "ell", "elr", "hl", "hr"):
                px_, py_ = J[key]
                J[key] = (px_, py_ + 120 * bow * (1.0 if key in ("head", "neck") else 0.8))
    br = math.sin(t * 1.4) * 2.0 * sway
    J = {key: (v if key == "ang" else (x + v[0] * s, y + v[1] * s + (br * s if key in ("head", "neck") else 0)))
         for key, v in J.items()}
    J["ang"] = J["ang"] + head_tilt
    if mode == "stand":
        for side, hx_, hy_ in (("l", hl_x, hl_y), ("r", hr_x, hr_y)):
            if hx_ is not None:
                el, hp = _ik(J["sh" + side], (hx_, hy_), 135 * s, 135 * s, bend=1 if side == "l" else -1)
                J["el" + side], J["h" + side] = el, hp
        if part == "hands":
            _body(d, c, J, s, t, hands_only=True)
            return
    _body(d, c, J, s, t, grin=grin, look=look, eyes=eyes)
    if dark:
        _shadow_in_hole(d, c, dark[0], dark[1], dark[2])


def _shadow_in_hole(d, c, cx, cy, r):
    """Whatever is still inside the drum sits in its shadow: darken the inside of the door opening."""
    from PIL import Image, ImageDraw, ImageFilter
    img = d._image
    X, Y = c.p(cx, cy)
    R = c.s(r)
    m = Image.new("L", img.size, 0)
    ImageDraw.Draw(m).ellipse([X - R, Y - R, X + R, Y + R], fill=120)
    img.paste((8, 8, 10), (0, 0), m)


def window_face(d, c, x, y, s, t=0.0, ang=0.0, grin=0.6, look=0.0, press=1.0, hand=0.0, hand_dx=60, hand_dy=-30):
    """His face behind the glass of a dryer door (drawn inside the clipped window): head at (x, y), rotated by
    ang as the drum turns; hand 0..1 = his palm pressed flat on the glass beside it."""
    man_head(d, c, x, y, s, ang=ang, grin=grin, look=look, press=press, t=t)
    if hand > 0:
        hx, hy = x + hand_dx * s, y + hand_dy * s
        ell(d, c, hx, hy, 22 * s * hand, 24 * s * hand, fill=SKIN, w=2.5 * s)
        for i in range(5):
            a = math.radians(-150 + i * 30 if i else 160)
            L = (30 if i else 22) * s * hand
            line(d, c, [(hx, hy), (hx + math.cos(a) * L, hy + math.sin(a) * L)], w=11 * s * hand, fill=OUT)
            line(d, c, [(hx, hy), (hx + math.cos(a) * L, hy + math.sin(a) * L)], w=7.5 * s * hand, fill=SKIN)
