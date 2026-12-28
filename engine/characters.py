"""Characters. Nico never changes design: black cap with yellow patch and the
brim to the side, messy brown hair, orange hoodie with work badge, jeans,
white sneakers with red soles. Arms are drawn after the torso so held props
are always in front of the body; the hand is drawn over the prop so it grips it.
"""
import math
from .draw import OUT, W, limb, poly, circ, ell, line, rect, rrect, arc, shade
from . import props

SKIN = (250, 250, 250)

NICO = dict(hair=(70, 46, 32), cap=(30, 30, 36), cap_rim=(140, 140, 155), patch=(255, 205, 40),
            top=(226, 98, 42), top_d=(176, 70, 30), legs=(70, 92, 140), shoe=(240, 240, 240),
            sole=(190, 55, 45), badge=True, style="nico")
LANDLORD = dict(hair=(200, 200, 205), cap=None, top=(120, 84, 56), top_d=(92, 62, 40),
                legs=(64, 64, 72), shoe=(60, 40, 30), sole=(30, 20, 15), badge=False, style="old")

POSES = {
    # (back arm end, front arm end) relative to the shoulder, before facing flip
    "idle": ((-26, 80), (26, 80)),
    "hold": ((-26, 80), (44, 22)),
    "hold_up": ((-26, 80), (40, -22)),
    "scared": ((-52, 38), (52, 38)),
    "hands_up": ((-58, -62), (58, -62)),
    "reach_up": ((-26, 80), (18, -112)),
    "push_up": ((-22, -112), (22, -112)),
    "give": ((-26, 80), (70, 6)),
    "cover": ((-14, -38), (14, -38)),
    "drive": ((26, 80), (66, -60)),
    "wheel": ((-10, 35), (10, 35)),  # seen from the front, both hands on the wheel (car_front set)  # front hand on a steering wheel (car_side set)
    "wave": ((-26, 80), (40, -96)),
    "tap": ((-26, 80), (62, 64)),  # front hand low and forward (tapping the ice with a rod)
    "mop": ((30, 70), (50, 40)),  # both hands on a mop handle in front of him
    "lantern": ((-26, 80), (64, -10)),  # holding a lantern out in front
    "hush": ((40, -42), (-36, -38)),  # both hands clamped over his mouth
    "mop_wave": ((-40, -96), (50, 40)),  # waving with one hand, the other still on the mop
    "hold2": ((38, 52), (-38, 52)),  # both hands together in front of the chest (holding the baby monitor)
    "lead": ((-58, 66), (26, 80)),  # facing sideways: the hand behind him reaching back low (holding a child's hand)
    "lap": ((22, 96), (-22, 96)),  # sitting, hands resting in his lap
    "shush": ((-26, 80), (-38, -22)),  # one hand at the mouth (a finger on his lips)
    "glass": ((-30, -66), (30, -66)),  # both palms flat on a window pane
    "bolt": ((-26, 80), (66, -18)),
    "bolt_hi": ((-26, 80), (62, -100)),
    "point_up": ((-26, 80), (52, -116)),  # hand forward at chest height (sliding a bolt)
    "bar": ((-4, 92), (4, 92)),
    "mask_hi": ((-26, -150), (26, -150)),  # both hands holding a mask up over his head (ep019)
    "ear": ((-26, 80), (16, -40)),
    "box": ((-4, 70), (4, 70)),  # both hands on the sides of a box held in front of him (ep030)  # a phone held to his ear (ep029)
    "mask_lo": ((-26, -74), (26, -74)),  # ... and pulled down over his face  # sitting on the chairlift, both hands forward on the safety bar
}


def person(d, c, x, y, t=0.0, look=None, pose="idle", eyes="normal", mouth="flat", face=1, s=1.0,
           walk=0.0, hold=None, sweat=False, shiver=False, style=NICO, prop_kw=None, bob=True, pose2=None, arm_k=0.0,
           wave=0.0, sit_knee=None, sit_foot=None, sit_kx=24, sit_fx=26, sit_side=False, swing=0.0, swing_rate=2.6,
           swing_ph=0.0, legs=True, hands=None, part="all"):
    """x, y = point on the floor between the feet. face: 1 right, -1 left, 0 front."""
    f = face if face else 1
    if look is None:
        look = 0.0 if face == 0 else face * 0.8
    jit = math.sin(t * 55) * 2.2 * s if shiver else 0.0
    breathe = math.sin(t * 2.2) * 1.5 * s if bob else 0.0
    x0 = x + jit
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s + breathe
    neck_y = sh_y - 8 * s
    hx, hy, hr = x0, neck_y - 58 * s, 58 * s

    def sit_legs():  # sitting: thighs coming at the camera over the lap, knees, shins down to the floor
        if sit_side:  # profile: both thighs go forward (the way he faces), shins hang from the knees and can swing
            for side in (-1, 1):  # far leg first
                ph = t * swing_rate + swing_ph + (0.0 if side < 0 else math.pi)
                a = swing * 0.55 * math.sin(ph)
                hipx = x0 - f * 6 * s
                kx, ky = x0 + f * sit_kx * s + side * 3 * s, hip_y + sit_knee * s
                L = (sit_foot - sit_knee) * s
                fx_, fy_ = kx + f * math.sin(a) * L, ky + math.cos(a) * L
                col = shade(style["legs"], 0.86) if side < 0 else style["legs"]
                limb(d, c, (hipx, hip_y), (kx, ky), 24 * s, col)
                limb(d, c, (kx, ky), (fx_, fy_ - 10 * s), 20 * s, col)
                circ(d, c, kx, ky, 12 * s, fill=col, w=0)
                ca, sa = math.cos(a), math.sin(a)
                toe = [(fx_ - f * 16 * s, fy_ - 20 * s), (fx_ + f * 22 * s, fy_ - 16 * s), (fx_ + f * 34 * s, fy_ - 2 * s),
                       (fx_ + f * 30 * s, fy_ + 4 * s), (fx_ - f * 18 * s, fy_ + 4 * s)]
                cx_, cy_ = fx_, fy_
                rot = [(cx_ + (px - cx_) * ca + (py - cy_) * sa * f, cy_ - (px - cx_) * sa * f + (py - cy_) * ca) for px, py in toe]
                poly(d, c, rot, style["shoe"], w=3 * s)
                line(d, c, [rot[4], rot[3]], w=4 * s, fill=style["sole"])
            return
        for side in (-1, 1):
            hipx = x0 + side * 14 * s
            kx, ky = x0 + side * sit_kx * s, hip_y + sit_knee * s
            fx_, fy_ = x0 + side * sit_fx * s, hip_y + sit_foot * s
            if swing:  # feet swinging towards / away from the camera: the shoe rises a little and grows / shrinks
                a = swing * 0.55 * math.sin(t * swing_rate + swing_ph + (0.0 if side < 0 else math.pi))
                fy_ -= (1 - math.cos(a)) * (sit_foot - sit_knee) * s
            limb(d, c, (hipx, hip_y), (kx, ky), 24 * s, style["legs"])
            limb(d, c, (kx, ky), (fx_, fy_ - 12 * s), 20 * s, style["legs"])
            circ(d, c, kx, ky, 13 * s, fill=shade(style["legs"], 1.08), w=3 * s)  # knee
            ell(d, c, fx_ + side * 2 * s, fy_ - 8 * s, 19 * s, 12 * s, fill=style["shoe"], w=3 * s)  # shoe toe
            line(d, c, [(fx_ - 18 * s, fy_ - 1 * s), (fx_ + 20 * s, fy_ - 1 * s)], w=4 * s, fill=style["sole"])
    arms_only = part == "arms"  # only the arms (a hand that goes in front of somebody else)
    if sit_knee is None and not arms_only:
        # legs (walk cycle swings them; otherwise straight and rigid)
        sw = math.sin(t * 9.0) * 26 * s * walk
        for side, phase in ((-1, 1), (1, -1)):
            hipx = x0 + side * 13 * s
            footx = x0 + side * 22 * s + phase * sw
            lift = max(0.0, phase * math.sin(t * 9.0)) * 10 * s * walk
            limb(d, c, (hipx, hip_y), (footx, y - 14 * s - lift), 20 * s, style["legs"])
            toe = f * 8 * s
            poly(d, c, [(footx - 18 * s + toe, y - 22 * s - lift), (footx + 20 * s + toe, y - 22 * s - lift),
                        (footx + 24 * s + toe, y - lift), (footx - 20 * s + toe, y - lift)], style["shoe"], w=3 * s)
            line(d, c, [(footx - 20 * s + toe, y - 3 * s - lift), (footx + 24 * s + toe, y - 3 * s - lift)],
                 w=4 * s, fill=style["sole"])

    # hood behind the neck
    if style["style"] == "nico" and not arms_only:
        poly(d, c, [(x0 - 44 * s, sh_y - 4 * s), (x0 + 44 * s, sh_y - 4 * s), (x0 + 36 * s, sh_y + 22 * s),
                    (x0 - 36 * s, sh_y + 22 * s)], style["top_d"], w=3 * s)

    # torso
    if not arms_only:
        poly(d, c, [(x0 - 48 * s, sh_y), (x0 + 48 * s, sh_y), (x0 + 42 * s, hip_y + 6 * s), (x0 - 42 * s, hip_y + 6 * s)],
             style["top"], w=3 * s)
    if arms_only:
        pass
    elif style.get("torso"):  # a character with its own clothes (chars_farm.hale)
        style["torso"](d, c, x0, sh_y, hip_y, s)
    elif style["style"] == "nico":
        poly(d, c, [(x0 - 42 * s, hip_y - 8 * s), (x0 + 42 * s, hip_y - 8 * s), (x0 + 42 * s, hip_y + 6 * s),
                    (x0 - 42 * s, hip_y + 6 * s)], style["top_d"], w=3 * s)
        poly(d, c, [(x0 - 28 * s, hip_y - 52 * s), (x0 + 28 * s, hip_y - 52 * s), (x0 + 32 * s, hip_y - 14 * s),
                    (x0 - 32 * s, hip_y - 14 * s)], style["top_d"], w=2 * s)
        line(d, c, [(x0 - 10 * s, sh_y + 4 * s), (x0 - 13 * s, sh_y + 44 * s)], w=3 * s, fill=SKIN)
        line(d, c, [(x0 + 10 * s, sh_y + 4 * s), (x0 + 13 * s, sh_y + 44 * s)], w=3 * s, fill=SKIN)
        if style["badge"]:
            rect(d, c, x0 + 16 * s, sh_y + 30 * s, x0 + 40 * s, sh_y + 46 * s, fill=SKIN, w=2 * s)
            line(d, c, [(x0 + 20 * s, sh_y + 38 * s), (x0 + 36 * s, sh_y + 38 * s)], w=2 * s, fill=(120, 120, 130),
                 round_caps=False)
    else:  # cardigan with buttons
        line(d, c, [(x0, sh_y + 6 * s), (x0, hip_y + 4 * s)], w=3 * s, fill=OUT)
        for i in range(4):
            circ(d, c, x0 + 7 * s, sh_y + 22 * s + i * 22 * s, 3 * s, fill=(220, 200, 150), w=1.5 * s)

    # neck + head
    if not arms_only:
        limb(d, c, (x0, neck_y - 6 * s), (x0, sh_y), 8 * s, SKIN)
    if arms_only:
        pass
    elif style.get("head"):
        style["head"](d, c, hx, hy, s)
    else:
        _head(d, c, hx, hy, hr, s, f, face, look, eyes, mouth, style, t)
    if sweat:
        k = (t * 0.9) % 1.0
        poly(d, c, [(hx - f * 66 * s, hy - 14 * s + k * 26 * s), (hx - f * 74 * s, hy + 6 * s + k * 26 * s),
                    (hx - f * 58 * s, hy + 6 * s + k * 26 * s)], (150, 200, 245), w=2 * s)

    if sit_knee is not None and legs:
        sit_legs()
    # arms in front of the torso; props in the front hand
    back, front = POSES.get(pose, POSES["idle"])
    if pose2:  # smooth move from pose to pose2 (arm_k 0..1, can be animated)
        b2, f2 = POSES.get(pose2, POSES["idle"])
        back = (back[0] + (b2[0] - back[0]) * arm_k, back[1] + (b2[1] - back[1]) * arm_k)
        front = (front[0] + (f2[0] - front[0]) * arm_k, front[1] + (f2[1] - front[1]) * arm_k)
    if wave > 0:  # the raised hand waves side to side
        front = (front[0] + math.sin(t * 7.5) * 22 * wave, front[1])
    if face == -1:
        back, front = (-front[0], front[1]), (-back[0], back[1])
        hand_side = 0
    else:
        hand_side = 1
    shl, shr = (x0 - 44 * s, sh_y + 14 * s), (x0 + 44 * s, sh_y + 14 * s)
    ends = []
    for i, (shp, off) in enumerate(((shl, back), (shr, front))):
        wob = math.sin(t * 7 + i) * 3 * s if pose in ("scared", "hands_up") else 0
        end = (shp[0] + off[0] * s, shp[1] + off[1] * s + wob)
        if hands:  # explicit hand positions (screen): [left-of-screen hand, right-of-screen hand]
            end = tuple(hands[i])
        ends.append(end)
        limb(d, c, shp, end, 22 * s, style["top"])
    for i, end in enumerate(ends):
        if hold and i == hand_side:
            props.held(d, c, hold, end[0], end[1], s, f, t, **(prop_kw or {}))
        circ(d, c, end[0], end[1] + 4 * s, 11 * s, fill=SKIN, w=3 * s)
    return dict(head=(hx, hy), hands=ends)


def _head(d, c, hx, hy, hr, s, f, face, look, eyes, mouth, style, t):
    hair = style["hair"]
    if style["style"] == "nico":
        # messy hair behind both sides
        poly(d, c, [(hx - 60 * s, hy - 20 * s), (hx - 76 * s, hy + 8 * s), (hx - 58 * s, hy + 6 * s),
                    (hx - 70 * s, hy + 30 * s), (hx - 48 * s, hy + 20 * s), (hx - 52 * s, hy + 40 * s),
                    (hx - 32 * s, hy + 18 * s), (hx - 30 * s, hy - 30 * s)], hair, w=3 * s)
        poly(d, c, [(hx + 60 * s, hy - 20 * s), (hx + 74 * s, hy + 4 * s), (hx + 58 * s, hy + 4 * s),
                    (hx + 66 * s, hy + 26 * s), (hx + 44 * s, hy + 16 * s), (hx + 30 * s, hy - 30 * s)], hair, w=3 * s)
    circ(d, c, hx, hy, hr, fill=SKIN, w=4 * s)
    if style["style"] == "nico":
        poly(d, c, [(hx - 58 * s, hy - 26 * s), (hx - 50 * s, hy + 4 * s), (hx - 38 * s, hy - 10 * s),
                    (hx - 30 * s, hy + 12 * s), (hx - 16 * s, hy - 8 * s), (hx - 6 * s, hy + 10 * s),
                    (hx + 6 * s, hy - 8 * s), (hx + 18 * s, hy + 8 * s), (hx + 28 * s, hy - 10 * s),
                    (hx + 42 * s, hy + 4 * s), (hx + 48 * s, hy - 14 * s), (hx + 60 * s, hy - 6 * s),
                    (hx + 58 * s, hy - 30 * s), (hx - 50 * s, hy - 38 * s)], hair, w=2 * s)
        # cap: brim on the side Nico faces
        cap = [(hx - 60 * s, hy - 24 * s), (hx - 50 * s, hy - 56 * s), (hx - 10 * s, hy - 70 * s),
               (hx + 34 * s, hy - 62 * s), (hx + 58 * s, hy - 34 * s), (hx + 58 * s, hy - 22 * s)]
        poly(d, c, cap, style["cap"], w=3 * s)
        line(d, c, cap[:5], w=2 * s, fill=style["cap_rim"])
        line(d, c, [(hx - 4 * s, hy - 68 * s), (hx + 2 * s, hy - 26 * s)], w=3 * s, fill=(70, 70, 80))
        poly(d, c, [(hx - 34 * s, hy - 50 * s), (hx - 16 * s, hy - 54 * s), (hx - 14 * s, hy - 38 * s),
                    (hx - 32 * s, hy - 34 * s)], style["patch"], w=2 * s)
        bx = 1 if f >= 0 else -1
        poly(d, c, [(hx + bx * 46 * s, hy - 30 * s), (hx + bx * 100 * s, hy - 26 * s),
                    (hx + bx * 96 * s, hy - 16 * s), (hx + bx * 50 * s, hy - 18 * s)], (70, 70, 80), w=3 * s)
        circ(d, c, hx - 8 * s, hy - 70 * s, 5 * s, fill=(70, 70, 80), w=2 * s)
        ey = hy + 14 * s
    elif style["style"] == "lady":
        # grey hair: a bun on top and soft curls over the ears
        circ(d, c, hx + 6 * s, hy - 62 * s, 24 * s, fill=hair, w=3 * s)
        for side in (-1, 1):
            ell(d, c, hx + side * 52 * s, hy - 6 * s, 16 * s, 26 * s, fill=hair, w=2.5 * s)
        arc(d, c, hx, hy + 6 * s, 60 * s, 200, 340, w=10 * s, fill=hair)
        ey = hy + 4 * s
    else:
        # grey tufts, glasses, moustache
        for side in (-1, 1):
            poly(d, c, [(hx + side * 50 * s, hy - 24 * s), (hx + side * 70 * s, hy - 10 * s),
                        (hx + side * 62 * s, hy + 6 * s), (hx + side * 72 * s, hy + 18 * s),
                        (hx + side * 52 * s, hy + 16 * s)], hair, w=2 * s)
        ey = hy + 2 * s
    # eyes
    for i, ex in enumerate((hx - 20 * s, hx + 22 * s)):
        if eyes == "closed":
            arc(d, c, ex, ey - 4 * s, 12 * s, 20, 160, w=4 * s)
            continue
        big = eyes in ("scared", "wide", "blank", "up", "afraid")
        rx, ry = (17 if big else 14) * s, (23 if big else 19) * s
        if eyes == "sleepy":
            ry *= 0.55
        ell(d, c, ex, ey, rx, ry, fill=(255, 255, 255), w=4 * s)
        if eyes == "blank":  # the copy: white, empty eyes with a pin-prick pupil that never moves
            circ(d, c, ex, ey, 2.2 * s, fill=OUT, w=0)
            continue
        pr = (4 if eyes in ("scared", "afraid") else 7) * s
        circ(d, c, ex + look * 6 * s, ey + (-10 if eyes == "up" else 2) * s, pr, fill=OUT, w=0)
        if eyes == "sleepy":
            line(d, c, [(ex - rx, ey - ry * 0.4), (ex + rx, ey - ry * 0.4)], w=4 * s)
    if eyes == "afraid":  # worried brows: raised in the middle
        line(d, c, [(hx - 38 * s, ey - 25 * s), (hx - 10 * s, ey - 33 * s)], w=4 * s)
        line(d, c, [(hx + 40 * s, ey - 25 * s), (hx + 12 * s, ey - 33 * s)], w=4 * s)
    if eyes == "scared":
        line(d, c, [(hx - 36 * s, ey - 30 * s), (hx - 10 * s, ey - 24 * s)], w=4 * s)
        line(d, c, [(hx + 38 * s, ey - 30 * s), (hx + 12 * s, ey - 24 * s)], w=4 * s)
    if style["style"] in ("old", "lady"):
        for ex in (hx - 20 * s, hx + 22 * s):
            circ(d, c, ex, ey, 21 * s, fill=None, w=3 * s)
        line(d, c, [(hx - 1 * s, ey), (hx + 3 * s, ey)], w=3 * s)
    if style["style"] == "old":
        poly(d, c, [(hx - 22 * s, hy + 30 * s), (hx + 24 * s, hy + 30 * s), (hx + 16 * s, hy + 40 * s),
                    (hx - 14 * s, hy + 40 * s)], (210, 210, 215), w=2 * s)
    my = hy + 40 * s if style["style"] != "old" else hy + 46 * s
    if mouth == "flat":
        line(d, c, [(hx - 10 * s, my), (hx + 12 * s, my)], w=4 * s)
    elif mouth == "o":
        ell(d, c, hx, my, 8 * s, 10 * s, fill=OUT, w=0)
    elif mouth == "smile":
        arc(d, c, hx, my - 10 * s, 14 * s, 25, 155, w=4 * s)
    elif mouth == "frown":
        arc(d, c, hx, my + 10 * s, 14 * s, 205, 335, w=4 * s)
    elif mouth == "wobble":
        pts = [(hx - 14 * s + i * 4 * s, my + math.sin(i * 1.7 + t * 20) * 2.5 * s) for i in range(8)]
        line(d, c, pts, w=3.5 * s)
    elif mouth == "grin":  # too wide, too happy
        poly(d, c, [(hx - 30 * s, my - 8 * s), (hx + 32 * s, my - 8 * s), (hx + 22 * s, my + 8 * s),
                    (hx, my + 13 * s), (hx - 20 * s, my + 8 * s)], (255, 255, 255), w=3.5 * s)
        line(d, c, [(hx - 26 * s, my - 2 * s), (hx + 28 * s, my - 2 * s)], w=2 * s, round_caps=False)
        for k in (-14, -2, 10, 20):
            line(d, c, [(hx + k * s, my - 8 * s), (hx + k * s, my + 6 * s)], w=1.5 * s, round_caps=False)
    elif mouth == "teeth":
        rect(d, c, hx - 16 * s, my - 7 * s, hx + 16 * s, my + 8 * s, fill=(255, 255, 255), w=3 * s)
        line(d, c, [(hx - 16 * s, my), (hx + 16 * s, my)], w=2 * s, round_caps=False)


def nico(d, c, x, y, t=0.0, **kw):
    return person(d, c, x, y, t, style=NICO, **kw)


def landlord(d, c, x, y, t=0.0, **kw):
    kw.setdefault("s", 1.08)
    return person(d, c, x, y, t, style=LANDLORD, **kw)


def nico_in_bed(d, c, x, y, t=0.0, eyes="closed", look=0.0, sit=0.0):
    """Nico lying in bed (head on the pillow at x, y). sit 0..1 raises him up."""
    s = 0.9
    hy = y - 40 * s - sit * 70
    hx = x + sit * 30
    _head(d, c, hx, hy, 58 * s, s, 1, 0, look, eyes, "flat" if eyes != "scared" else "o", NICO, t)
    return (hx, hy)


def shadow_figure(d, c, x, y, t=0.0, s=1.0, eyes=True, grin=0.0, col=(4, 5, 9), lean=0.0):
    """A dark, too-tall silhouette. Feet at (x, y)."""
    hx, hy = x + lean * 30 * s, y - 330 * s
    poly(d, c, [(x - 40 * s, y), (x + 40 * s, y), (x + 62 * s + lean * 10, y - 260 * s),
                (hx + 44 * s, hy + 40 * s), (hx - 44 * s, hy + 40 * s), (x - 62 * s + lean * 10, y - 260 * s)], col, w=0)
    ell(d, c, hx, hy, 42 * s, 52 * s, fill=col, w=0)
    for side in (-1, 1):  # long arms
        line(d, c, [(hx + side * 50 * s, hy + 70 * s), (x + side * 78 * s, y - 120 * s),
                    (x + side * 70 * s, y - 60 * s)], w=12 * s, fill=col)
    if eyes:
        for ex in (-16, 16):
            ell(d, c, hx + ex * s, hy - 6 * s, 7 * s, 4.5 * s, fill=(255, 236, 170), w=0)
    if grin > 0:
        arc(d, c, hx, hy + 6 * s, 30 * s * grin, 15, 165, w=3 * s, fill=(255, 236, 170))


def shadow_in_bed(d, c, x, y, t=0.0, eyes=True):
    """The shadow lying in Nico's bed: dark head on the pillow, glowing eyes. Draw before the blanket."""
    ell(d, c, x, y - 30, 44, 40, fill=(4, 5, 9), w=0)
    if eyes:
        blink = (t % 3.7) < 0.12
        for ex in (-14, 14):
            if blink:
                line(d, c, [(x + ex - 6, y - 34), (x + ex + 6, y - 34)], w=2, fill=(255, 236, 170))
            else:
                ell(d, c, x + ex, y - 34, 6, 4, fill=(255, 236, 170), w=0)


DOORMAN = dict(hair=(190, 190, 196), cap=None, top=(40, 52, 96), top_d=(30, 40, 76),
               legs=(34, 36, 46), shoe=(30, 26, 24), sole=(14, 12, 10), badge=False, style="old")


def doorman(d, c, x, y, t=0.0, **kw):
    """Night doorman in a navy uniform (old style: glasses, moustache) with a peaked cap."""
    kw.setdefault("s", 1.05)
    r = person(d, c, x, y, t, style=DOORMAN, **kw)
    s = kw["s"]
    hx, hy = r["head"]
    f = kw.get("face", 1) or 1
    # peaked cap
    poly(d, c, [(hx - 56 * s, hy - 30 * s), (hx - 50 * s, hy - 64 * s), (hx + 50 * s, hy - 64 * s),
                (hx + 56 * s, hy - 30 * s)], (30, 38, 70), w=3 * s)
    rect(d, c, hx - 56 * s, hy - 38 * s, hx + 56 * s, hy - 28 * s, fill=(210, 180, 80), w=2 * s)
    poly(d, c, [(hx - 50 * s, hy - 30 * s), (hx + 50 * s, hy - 30 * s), (hx + f * 70 * s, hy - 18 * s),
                (hx - 40 * s * f, hy - 22 * s)], (20, 24, 40), w=2 * s)
    return r


def woman(d, c, x, y, t=0.0, s=1.0, look="hidden", tilt=0.0, step=0.0, alpha_col=None):
    """The woman from floor five: tall, white dress, long black hair over the face.
    look: 'hidden' (face covered) or 'smile' (hair parted: one eye and a too-wide smile).
    alpha_col: draw as a single flat colour (used for reflections)."""
    dress = alpha_col or (222, 222, 214)
    hairc = alpha_col and shade(alpha_col, 0.6) or (8, 8, 10)
    skin = alpha_col or (222, 226, 232)
    sway = math.sin(t * 1.3) * 2 * s
    hx, hy = x + tilt * 18 * s + sway, y - 400 * s
    # bare feet + legs under the dress
    for side in (-1, 1):
        fx = x + side * 16 * s + (step * 14 * s if side > 0 else 0)
        line(d, c, [(x + side * 14 * s, y - 60 * s), (fx, y - 10 * s)], w=10 * s, fill=OUT)
        line(d, c, [(x + side * 14 * s, y - 60 * s), (fx, y - 10 * s)], w=6 * s, fill=skin)
        ell(d, c, fx + 4 * s, y - 6 * s, 12 * s, 6 * s, fill=skin, w=2.5 * s)
    # long dress
    poly(d, c, [(x - 34 * s + sway, y - 330 * s), (x + 34 * s + sway, y - 330 * s), (x + 62 * s, y - 50 * s),
                (x + 40 * s, y - 40 * s), (x + 10 * s, y - 52 * s), (x - 24 * s, y - 42 * s), (x - 60 * s, y - 50 * s)],
         dress, w=3 * s)
    for k in (-20, 4, 24):
        line(d, c, [(x + k * 0.5 * s + sway, y - 300 * s), (x + k * s, y - 60 * s)], w=2 * s,
             fill=shade(dress, 0.82))
    # thin arms hanging straight down
    for side in (-1, 1):
        a0 = (x + side * 36 * s + sway, y - 320 * s)
        a1 = (x + side * 46 * s, y - 170 * s)
        line(d, c, [a0, a1], w=11 * s, fill=OUT)
        line(d, c, [a0, a1], w=7 * s, fill=skin)
        line(d, c, [a1, (a1[0] + side * 2 * s, a1[1] + 26 * s)], w=5 * s, fill=OUT)  # long fingers
    # head
    ell(d, c, hx, hy, 44 * s, 54 * s, fill=skin, w=3 * s)
    # hair: a black curtain from the crown down past the shoulders
    if look == "hidden":
        poly(d, c, [(hx - 50 * s, hy - 30 * s), (hx - 20 * s, hy - 58 * s), (hx + 20 * s, hy - 58 * s),
                    (hx + 50 * s, hy - 30 * s), (hx + 58 * s, hy + 150 * s), (hx + 30 * s, hy + 140 * s),
                    (hx + 10 * s, hy + 156 * s), (hx - 14 * s, hy + 142 * s), (hx - 36 * s, hy + 158 * s),
                    (hx - 58 * s, hy + 146 * s)], hairc, w=2 * s)
    else:
        # parted hair: two curtains with a gap over one eye and the mouth
        poly(d, c, [(hx - 50 * s, hy - 30 * s), (hx - 20 * s, hy - 58 * s), (hx + 2 * s, hy - 56 * s),
                    (hx - 8 * s, hy - 10 * s), (hx - 16 * s, hy + 60 * s), (hx - 24 * s, hy + 146 * s),
                    (hx - 58 * s, hy + 150 * s)], hairc, w=2 * s)
        poly(d, c, [(hx + 2 * s, hy - 56 * s), (hx + 22 * s, hy - 58 * s), (hx + 50 * s, hy - 30 * s),
                    (hx + 58 * s, hy + 150 * s), (hx + 30 * s, hy + 146 * s), (hx + 34 * s, hy + 40 * s),
                    (hx + 28 * s, hy - 10 * s)], hairc, w=2 * s)
        if not alpha_col:  # one staring eye in a dark socket
            ell(d, c, hx + 10 * s, hy - 4 * s, 14 * s, 15 * s, fill=(150, 150, 166), w=0)
            ell(d, c, hx + 10 * s, hy - 4 * s, 9 * s, 11 * s, fill=(255, 255, 255), w=2.5 * s)
            circ(d, c, hx + 10 * s, hy - 4 * s, 2.2 * s, fill=OUT, w=0)
        # a too-wide grin
        mc = OUT if not alpha_col else shade(alpha_col, 0.35)
        poly(d, c, [(hx - 12 * s, hy + 22 * s), (hx + 2 * s, hy + 36 * s), (hx + 18 * s, hy + 38 * s),
                    (hx + 32 * s, hy + 26 * s), (hx + 34 * s, hy + 18 * s), (hx + 16 * s, hy + 30 * s),
                    (hx + 2 * s, hy + 28 * s)], mc, w=0)
        for k in range(4):
            tx = hx + (4 + k * 7) * s
            line(d, c, [(tx, hy + 29 * s), (tx, hy + 34 * s)], w=1.5 * s, fill=(230, 230, 230) if not alpha_col else alpha_col)


def copy(d, c, x, y, t=0.0, **kw):
    """The copy: Nico's exact double, except for the empty eyes and the grin. It never blinks or breathes."""
    kw.setdefault("eyes", "blank")
    kw.setdefault("mouth", "grin")
    kw.setdefault("bob", False)
    if kw.pop("silhouette", False):  # unlit: the same outline, filled solid black
        from PIL import ImageDraw, ImageChops
        img = d._image
        layer = img.copy()
        r = person(ImageDraw.Draw(layer), c, x, y, t, style=NICO, **kw)
        m = ImageChops.difference(layer, img).convert("L").point(lambda v: 255 if v > 0 else 0)
        img.paste((5, 6, 10), (0, 0), m)
        return r
    return person(d, c, x, y, t, style=NICO, **kw)


ORTIZ = dict(hair=(200, 200, 206), cap=None, top=(128, 76, 138), top_d=(100, 58, 110),
             legs=(60, 62, 84), shoe=(120, 70, 60), sole=(60, 40, 30), badge=False, style="lady")


def ortiz(d, c, x, y, t=0.0, **kw):
    """Mrs. Ortiz, the neighbour: grey bun, glasses, purple cardigan."""
    kw.setdefault("s", 0.98)
    return person(d, c, x, y, t, style=ORTIZ, **kw)


# ------------------------------------------------------------------ the mall Santa (ep005)
RED = (196, 32, 40)
RED_D = (150, 22, 30)
FUR = (244, 242, 236)
SANTA_SKIN = (246, 214, 198)


def santa(d, c, x, y, t=0.0, s=1.0, sit=1.0, tall=0.0, look=0.0, smile=0.0, eyes="glint", lean=0.0,
          arms="rest", tilt=0.0, breathe=False, hand_to=None):
    """The thing in the Santa suit. (x, y) = floor point between the boots.
    sit 1 = sitting in the chair (seat at y-170), 0 = standing. tall 0..1 stretches it far past human size
    (long legs, thin hanging suit, long arms and fingers). look -1..1 turns the face. smile 0..1 opens a grin
    that keeps going past the beard and the ears. lean 0..1 bends the upper body forward (to the right).
    eyes: 'normal', 'glint' (pin-prick eyes catching the light), 'void' (all black)."""
    bob = math.sin(t * 2.2) * 1.5 * s if breathe else 0.0
    leg = (60 + 110 * (1 - sit)) * (1 + 1.7 * tall) * s
    hip_y = y - 60 * s - leg if sit < 0.5 else y - 170 * s
    body_h = 170 * (1 + 0.8 * tall) * s
    lx, ly = lean * 150 * s, lean * 70 * s
    sh_x, sh_y = x + lx, hip_y - body_h + ly + bob
    thin = 1 - 0.38 * tall
    # boots + legs
    for side in (-1, 1):
        bx = x + side * 40 * s
        if sit >= 0.5:
            kx, ky = x + side * 48 * s, y - 150 * s
            limb(d, c, (kx, ky), (bx, y - 58 * s), 34 * s, RED)
            ell(d, c, x + side * 46 * s, y - 166 * s, 42 * s, 28 * s, fill=RED, w=3 * s)  # thigh (foreshortened)
        else:
            limb(d, c, (x + side * 26 * s, hip_y + 10 * s), (bx, y - 58 * s), 30 * s * thin + 4, RED)
        rect(d, c, bx - 26 * s, y - 70 * s, bx + 26 * s, y - 50 * s, fill=FUR, w=3 * s)
        poly(d, c, [(bx - 24 * s, y - 52 * s), (bx + 22 * s, y - 52 * s), (bx + 30 * s + side * 6 * s, y - 14 * s),
                    (bx + 32 * s + side * 6 * s, y), (bx - 28 * s, y), (bx - 26 * s, y - 18 * s)], (22, 20, 22), w=3 * s)
        line(d, c, [(bx - 20 * s, y - 36 * s), (bx + 4 * s, y - 40 * s)], w=2 * s, fill=(70, 70, 76))  # shine
    # torso: a polygon from the hips to the (possibly leaning) shoulders
    bw = 96 * thin * s
    mid_x, mid_y = (x + sh_x) / 2, (hip_y + sh_y) / 2
    pts = [(x - 70 * s * thin, hip_y + 12 * s), (mid_x - bw, mid_y + 30 * s), (sh_x - 84 * s * thin, sh_y + 20 * s),
           (sh_x - 60 * s * thin, sh_y), (sh_x + 60 * s * thin, sh_y), (sh_x + 84 * s * thin, sh_y + 20 * s),
           (mid_x + bw, mid_y + 30 * s), (x + 70 * s * thin, hip_y + 12 * s)]
    poly(d, c, pts, RED, w=3 * s)
    if tall > 0.2:  # the suit hangs in folds on something too thin for it
        for k in (-0.5, 0.0, 0.5):
            line(d, c, [(sh_x + k * 60 * s, sh_y + 30 * s), (mid_x + k * 80 * s, mid_y), (x + k * 50 * s, hip_y)],
                 w=2 * s, fill=RED_D)
    # white fur strip + belt
    line(d, c, [(sh_x, sh_y + 6 * s), (mid_x, mid_y), (x, hip_y + 10 * s)], w=26 * s, fill=OUT)
    line(d, c, [(sh_x, sh_y + 6 * s), (mid_x, mid_y), (x, hip_y + 10 * s)], w=20 * s, fill=FUR)
    by = hip_y - (hip_y - sh_y) * 0.28
    bxm = x + (sh_x - x) * 0.28
    poly(d, c, [(bxm - bw * 0.98, by - 10 * s), (bxm + bw * 0.98, by - 10 * s), (bxm + bw * 0.96, by + 12 * s),
                (bxm - bw * 0.96, by + 12 * s)], (24, 22, 24), w=2 * s)
    rect(d, c, bxm - 16 * s, by - 14 * s, bxm + 16 * s, by + 16 * s, fill=(226, 190, 80), w=3 * s)
    rect(d, c, bxm - 7 * s, by - 5 * s, bxm + 7 * s, by + 7 * s, fill=(24, 22, 24), w=0)
    # head
    neck = 30 * tall * s
    hx, hy = sh_x + tilt * 40 * s + look * 4 * s, sh_y - 62 * s - neck
    if neck > 2:
        limb(d, c, (sh_x, sh_y), (hx, hy + 40 * s), 18 * s, SANTA_SKIN)
    fx_ = hx + look * 18 * s
    # the grin stretches the whole lower face: cheeks and jaw widen so the mouth always stays ON the face
    mw_g = (18 + smile * 120) * s if smile > 0 else 0.0
    stretch = max(1.0, (mw_g + 26 * s) / (58 * s))
    if stretch > 1.0:
        jaw = [(fx_ + math.cos(math.pi * i / 20) * 58 * s * (1 + (stretch - 1) * math.sin(math.pi * i / 20) ** 0.5),
                hy + 4 * s + math.sin(math.pi * i / 20) * (62 + 26 * smile) * s) for i in range(21)]
        poly(d, c, jaw, SANTA_SKIN, w=4 * s)
    circ(d, c, hx, hy, 58 * s, fill=SANTA_SKIN, w=4 * s)
    if stretch > 1.0:  # repaint the jaw over the lower circle edge so there is no seam
        poly(d, c, jaw[2:-2], SANTA_SKIN, w=0)
    # beard (scalloped cloud) over the chin and chest, widening with the stretched jaw
    bpts = []
    for i in range(15):
        a = math.pi * (0.05 + 0.9 * i / 14)
        r = (62 + (10 if i % 2 else 0)) * s
        bpts.append((fx_ + math.cos(a) * r * 1.05 * stretch, hy + 6 * s + math.sin(a) * r * 1.5))
    poly(d, c, [(fx_ + 58 * s * stretch, hy - 2 * s)] + bpts + [(fx_ - 58 * s * stretch, hy - 2 * s)], FUR, w=3 * s)
    for k in (-30, 0, 30):
        line(d, c, [(fx_ + k * s, hy + 40 * s), (fx_ + k * 1.2 * s, hy + 80 * s)], w=2 * s, fill=(206, 204, 198))
    # cheeks, nose, eyes, brows
    for side in (-1, 1):
        circ(d, c, fx_ + side * 34 * s, hy + 10 * s, 11 * s, fill=(240, 160, 150), w=0)
    ey = hy - 6 * s
    for side in (-1, 1):
        ex = fx_ + side * 22 * s
        if eyes == "void":
            ell(d, c, ex, ey, 12 * s, 15 * s, fill=(4, 4, 6), w=3 * s)
            circ(d, c, ex + look * 3 * s, ey + 2 * s, 2 * s, fill=(255, 250, 230), w=0)
        elif eyes == "glint":
            ell(d, c, ex, ey, 9 * s, 6 * s, fill=(30, 26, 26), w=2 * s)
            circ(d, c, ex + look * 3 * s, ey, 3 * s, fill=(255, 236, 170), w=0)
        else:
            ell(d, c, ex, ey, 8 * s, 10 * s, fill=OUT, w=0)
            circ(d, c, ex + 3 * s, ey - 3 * s, 2.5 * s, fill=(255, 255, 255), w=0)
        poly(d, c, [(ex - 18 * s, ey - 16 * s), (ex + 18 * s, ey - 20 * s), (ex + 16 * s, ey - 10 * s),
                    (ex - 16 * s, ey - 8 * s)], FUR, w=2 * s)
    circ(d, c, fx_, hy + 10 * s, 11 * s, fill=(236, 150, 140), w=3 * s)
    # moustache
    for side in (-1, 1):
        poly(d, c, [(fx_, hy + 20 * s), (fx_ + side * 22 * s, hy + 16 * s), (fx_ + side * 40 * s, hy + 26 * s),
                    (fx_ + side * 24 * s, hy + 34 * s), (fx_ + side * 4 * s, hy + 30 * s)], FUR, w=2.5 * s)
    if smile > 0:  # the grin: a dark crescent that keeps opening, splitting the stretched face from side to side
        mw = mw_g
        my = hy + 40 * s
        dip = (10 + smile * 30) * s
        my = hy + (40 + 6 * smile) * s
        mouth = [(fx_ - mw, my - smile * 22 * s)]
        for i in range(1, 12):
            u = i / 12
            mouth.append((fx_ - mw + 2 * mw * u, my + math.sin(math.pi * u) * dip))
        mouth.append((fx_ + mw, my - smile * 22 * s))
        for i in range(11, 0, -1):
            u = i / 12
            mouth.append((fx_ - mw + 2 * mw * u, my + math.sin(math.pi * u) * dip * 0.25 - 4 * s))
        poly(d, c, mouth, (10, 4, 6), w=3 * s)
        n = int(6 + smile * 16)
        for i in range(1, n):
            u = i / n
            tx = fx_ - mw + 2 * mw * u
            ty = my + math.sin(math.pi * u) * dip * 0.25 - 4 * s
            poly(d, c, [(tx - 4 * s, ty), (tx + 4 * s, ty), (tx, ty + 9 * s)], (236, 232, 220), w=1 * s)
    # hat: flops to the side, white brim, pom-pom
    flop = 1 if tilt >= 0 else -1
    sway = math.sin(t * 1.3) * 4 * s
    poly(d, c, [(hx - 60 * s, hy - 34 * s), (hx - 30 * s, hy - 92 * s), (hx + 30 * s, hy - 104 * s),
                (hx + flop * 86 * s + sway, hy - 70 * s), (hx + flop * 96 * s + sway, hy - 40 * s),
                (hx + 60 * s, hy - 40 * s)], RED, w=3 * s)
    rrect(d, c, hx - 66 * s, hy - 50 * s, hx + 66 * s, hy - 26 * s, 12 * s, fill=FUR, w=3 * s)
    circ(d, c, hx + flop * 98 * s + sway, hy - 36 * s, 16 * s, fill=FUR, w=3 * s)
    # arms
    for side in (-1, 1):
        shp = (sh_x + side * 82 * s * thin, sh_y + 22 * s)
        reach = 150 * (1 + 1.4 * tall) * s
        if arms == "rest" and sit >= 0.5:
            end = (x + side * 128 * s, hip_y - 46 * s)
        elif arms == "reach" and side == 1 and hand_to:
            end = (hand_to[0], hand_to[1])
        else:  # hanging straight down, far too long
            end = (shp[0] + side * 18 * s + lean * 40 * s, shp[1] + reach)
        if arms == "reach" and side == 1 and hand_to:  # long arm with a high elbow
            elb = ((shp[0] + end[0]) / 2 + 20 * s, min(shp[1], end[1]) - 60 * s)
            limb(d, c, shp, elb, 28 * s * (1 - 0.3 * tall), RED)
            limb(d, c, elb, end, 28 * s * (1 - 0.3 * tall), RED)
        else:
            limb(d, c, shp, end, 28 * s * (1 - 0.3 * tall), RED)
        circ(d, c, end[0], end[1], 17 * s, fill=FUR, w=3 * s)
        if tall > 0.3:  # long white-gloved fingers
            for k in (-1, 0, 1, 2):
                fx2 = end[0] + k * 7 * s
                line(d, c, [(fx2, end[1] + 10 * s), (fx2 + k * 3 * s, end[1] + 60 * s * tall),
                            (fx2 + k * 3 * s + 4 * s, end[1] + 76 * s * tall)], w=9 * s, fill=OUT)
                line(d, c, [(fx2, end[1] + 10 * s), (fx2 + k * 3 * s, end[1] + 60 * s * tall),
                            (fx2 + k * 3 * s + 4 * s, end[1] + 76 * s * tall)], w=5.5 * s, fill=FUR)
        else:
            circ(d, c, end[0], end[1] + 12 * s, 14 * s, fill=FUR, w=3 * s)
    return dict(head=(hx, hy))


KID_STYLES = [dict(hair=(240, 200, 90), top=(80, 150, 220)), dict(hair=(40, 30, 26), top=(240, 120, 170)),
              dict(hair=(150, 80, 40), top=(110, 190, 110)), dict(hair=(20, 20, 24), top=(250, 200, 70))]


def kid(d, c, x, y, t=0.0, s=1.0, style=0, cry=True, face=0):
    """A small child (for the photo booth pictures). (x, y) = feet."""
    st = KID_STYLES[style % len(KID_STYLES)]
    for side in (-1, 1):
        limb(d, c, (x + side * 10 * s, y - 70 * s), (x + side * 14 * s, y - 8 * s), 14 * s, (60, 70, 110))
        ell(d, c, x + side * 16 * s, y - 4 * s, 14 * s, 7 * s, fill=(240, 240, 240), w=2 * s)
    poly(d, c, [(x - 34 * s, y - 150 * s), (x + 34 * s, y - 150 * s), (x + 30 * s, y - 64 * s), (x - 30 * s, y - 64 * s)],
         st["top"], w=3 * s)
    for side in (-1, 1):
        limb(d, c, (x + side * 30 * s, y - 140 * s), (x + side * 46 * s, y - 92 * s), 14 * s, st["top"])
        circ(d, c, x + side * 46 * s, y - 88 * s, 8 * s, fill=SKIN, w=2 * s)
    hx, hy = x, y - 196 * s
    circ(d, c, hx, hy, 46 * s, fill=SKIN, w=3 * s)
    poly(d, c, [(hx - 48 * s, hy - 6 * s), (hx - 40 * s, hy - 38 * s), (hx, hy - 50 * s), (hx + 40 * s, hy - 38 * s),
                (hx + 48 * s, hy - 6 * s), (hx + 26 * s, hy - 26 * s), (hx - 26 * s, hy - 26 * s)], st["hair"], w=2.5 * s)
    for side in (-1, 1):
        ex = hx + side * 16 * s
        if cry:
            arc(d, c, ex, hy + 6 * s, 9 * s, 200, 340, w=3 * s)
            line(d, c, [(ex, hy + 8 * s), (ex - side * 2 * s, hy + 30 * s)], w=4 * s, fill=(120, 180, 240))
        else:
            circ(d, c, ex, hy, 5 * s, fill=OUT, w=0)
    if cry:
        ell(d, c, hx, hy + 26 * s, 10 * s, 8 * s, fill=OUT, w=0)
    else:
        arc(d, c, hx, hy + 14 * s, 10 * s, 25, 155, w=3 * s)


# ------------------------------------------------------------------ the thing under the ice (ep006)
PALE = (196, 212, 220)
PALE_D = (150, 170, 182)
PARKA = (38, 56, 58)


def _drowned_head(d, c, hx, hy, s, look=0.0, smile=1.0, eyes="wide", hair_up=False, upside=False, t=0.0):
    """Pale head with wet black hair. upside=True draws it upside down (mouth above the eyes)."""
    sg = -1 if upside else 1
    ell(d, c, hx, hy, 44 * s, 56 * s, fill=PALE, w=3.5 * s)
    # wet hair: strands hanging from the crown (or floating upward under water)
    hc = (10, 12, 16)
    for k in range(-4, 5):
        x0 = hx + k * 10 * s
        y0 = hy - sg * 44 * s
        if hair_up:
            pts = [(x0, y0), (x0 + math.sin(t * 1.5 + k) * 8 * s + k * 3 * s, y0 - sg * 60 * s),
                   (x0 + math.sin(t * 1.2 + k * 2) * 14 * s + k * 5 * s, y0 - sg * 120 * s)]
        else:
            ln = (70 + (k * 37 % 40)) * s
            pts = [(x0, y0), (x0 + k * 4 * s, y0 + ln * 0.5), (x0 + k * 5 * s, y0 + ln)]
            if abs(k) < 2 and not upside:
                continue  # parting in the middle so the face shows
        line(d, c, pts, w=7 * s, fill=hc)
    ell(d, c, hx, hy - sg * 34 * s, 40 * s, 20 * s, fill=hc, w=0)
    ex_y = hy + sg * (-4) * s
    for side in (-1, 1):
        ex = hx + side * 17 * s + look * 6 * s
        ell(d, c, ex, ex_y, 12 * s, 14 * s, fill=(70, 86, 96), w=0)
        ell(d, c, ex, ex_y, 9 * s, 11 * s, fill=(252, 252, 250), w=2.5 * s)
        circ(d, c, ex + look * 3 * s, ex_y, 2 * s, fill=OUT, w=0)
    if smile > 0:
        my = hy + sg * 28 * s
        mw = (14 + 24 * smile) * s
        pts = [(hx - mw, my - sg * 6 * s * smile)] + [
            (hx - mw + 2 * mw * i / 10, my + sg * math.sin(math.pi * i / 10) * 9 * s * smile) for i in range(1, 10)] + [
            (hx + mw, my - sg * 6 * s * smile)]
        line(d, c, pts, w=4 * s, fill=(20, 24, 30))


def drowned(d, c, x, y, t=0.0, s=1.0, mode="stand", k=1.0, look=0.0, tilt=0.0, smile=1.0, hole_r=26, face=1,
            reach=0.0, swim=0.0, walk=0.0):
    """The thing under the ice: far too tall and thin, pale, soaked, in an old fisherman's parka.
    mode 'stand': feet at (x, y). tilt 0..1 bends the head over sideways (1 = lying on its shoulder).
    mode 'under': floating upright under the ice, arms up, palms flat on the ice at y (the underside), hair floating.
    mode 'emerge': (x, y) = centre of the fishing hole; k 0..1 = how far the head has risen out on its long neck,
       its long fingers gripping the rim. Everything below the rim is hidden.
    mode 'crawl': on all fours, moving towards face (1 right / -1 left), head upside down. (x, y) = ground under it."""
    if mode == "emerge":
        from PIL import Image, ImageDraw
        img = d._image
        layer = img.copy()
        ld = ImageDraw.Draw(layer)
        neck_top = y + 70 * s - 450 * s * k
        sway = math.sin(t * 1.7) * 10 * s * k
        hx = x + sway + tilt * 40 * s
        pts = [(x, y + 40 * s), (x + sway * 0.4, y - 120 * s * k), (hx, neck_top + 40 * s)]
        line(ld, c, pts, w=22 * s, fill=OUT)
        line(ld, c, pts, w=16 * s, fill=PALE)
        for q in range(3):  # ridges of the stretched neck
            yy = y - (60 + q * 90) * s * k
            line(ld, c, [(x + sway * 0.3 - 6 * s, yy), (x + sway * 0.3 + 6 * s, yy + 3 * s)], w=2 * s, fill=PALE_D)
        _drowned_head(ld, c, hx, neck_top, s, look=look, smile=smile, t=t)
        mask = Image.new("L", img.size, 0)
        X0, Y0 = c.p(-400, -400)
        X1, Y1 = c.p(W + 400, y)
        ImageDraw.Draw(mask).rectangle([X0, Y0, X1, Y1], fill=255)
        img.paste(layer, (0, 0), mask)
        # long fingers hooked over the rim of the hole
        for side in (-1, 1):
            for j in range(4):
                bx = x + side * (hole_r * 0.4 + j * 7) * s
                pts = [(bx, y + 6 * s), (bx + side * 10 * s, y - 10 * s), (bx + side * (26 + j * 4) * s, y - 4 * s),
                       (bx + side * (40 + j * 6) * s, y + 4 * s)]
                line(d, c, pts, w=8 * s, fill=OUT)
                line(d, c, pts, w=5 * s, fill=PALE)
        return
    if mode == "crawl":
        f = face
        gait = t * 8.0
        H_ = (x - f * 100 * s, y - 190 * s)
        S_ = (x + f * 70 * s, y - 160 * s)
        def leg(root, out, ph, col, off):
            rx, ry = root[0] + off[0], root[1] + off[1]
            swing = math.sin(ph) * 34 * s
            lift = max(0.0, math.cos(ph)) * 22 * s
            foot = (rx + f * out * 120 * s + f * swing, y + off[1] * 0.3 - lift)
            joint = (rx + f * out * 70 * s + f * swing * 0.5, ry - 150 * s)  # bends UP, high above the body
            line(d, c, [(rx, ry), joint, foot], w=17 * s, fill=OUT)
            line(d, c, [(rx, ry), joint, foot], w=11 * s, fill=col)
            for q in range(3):  # long fingers / toes splayed on the ice
                line(d, c, [foot, (foot[0] + (q - 1) * 14 * s + f * 10 * s, foot[1] + 4 * s)], w=4 * s, fill=OUT)
        off = (-f * 16 * s, -8 * s)
        leg(S_, 1, gait + math.pi, PALE_D, off)
        leg(H_, -1, gait, PALE_D, off)
        # torso in the torn parka, rear higher than the shoulders
        poly(d, c, [(H_[0] - f * 20 * s, H_[1] - 30 * s), (S_[0] + f * 20 * s, S_[1] - 34 * s),
                    (S_[0] + f * 26 * s, S_[1] + 22 * s), (S_[0] - f * 30 * s, S_[1] + 34 * s), (x, y - 128 * s),
                    (H_[0] + f * 10 * s, H_[1] + 40 * s), (H_[0] - f * 26 * s, H_[1] + 20 * s)], PARKA, w=3 * s)
        for q in range(3):
            qx = H_[0] + f * (30 + q * 50) * s
            line(d, c, [(qx, H_[1] - 22 * s + q * 8 * s), (qx + f * 6 * s, H_[1] + 30 * s + q * 6 * s)], w=2 * s,
                 fill=(24, 36, 38))
        leg(S_, 1, gait, PALE, (0, 0))
        leg(H_, -1, gait + math.pi, PALE, (0, 0))
        # neck folding down and the head hanging upside down under the shoulders, looking forward
        hx, hy = S_[0] + f * 56 * s, y - 86 * s
        line(d, c, [S_, (hx, hy - 50 * s)], w=17 * s, fill=OUT)
        line(d, c, [S_, (hx, hy - 50 * s)], w=11 * s, fill=PALE)
        _drowned_head(d, c, hx, hy, s, look=0.0, smile=smile, upside=True, t=t)
        for q in range(3):  # drips
            kk = (t * 1.3 + q / 3) % 1
            circ(d, c, H_[0] + f * (q * 70) * s, H_[1] + 40 * s + kk * (y - H_[1] - 40 * s), 3 * s,
                 fill=(170, 200, 230), w=0)
        return
    # 'stand' and 'under'
    under = mode == "under"
    leg = 230 * s
    hip_y = y - leg if not under else y + 470 * s
    sh_y = hip_y - 210 * s
    if not under:
        for side in (-1, 1):  # long bare legs and feet (stiff, jerky stride when it walks)
            ph = t * 5.0 + (0 if side < 0 else math.pi)
            stride = math.sin(ph) * 40 * s * walk
            lift = max(0.0, math.cos(ph)) * 18 * s * walk
            fx3, fy3 = x + side * 22 * s + face * stride, y - 8 * s - lift
            knee = ((x + side * 16 * s + fx3) / 2 + face * 10 * s * walk, (hip_y + fy3) / 2)
            line(d, c, [(x + side * 16 * s, hip_y), knee, (fx3, fy3)], w=19 * s, fill=OUT)
            line(d, c, [(x + side * 16 * s, hip_y), knee, (fx3, fy3)], w=13 * s, fill=(34, 40, 44))
            ell(d, c, fx3 + side * 8 * s, fy3 + 2 * s, 24 * s, 8 * s, fill=PALE, w=3 * s)
    else:
        sw = math.sin(t * 1.1) * 14 * s
        for side in (-1, 1):  # legs trailing down into the dark (kicking hard when it swims)
            kick = math.sin(t * 9 + side * 1.6) * 34 * s * swim
            foot = (x + side * 24 * s + sw + kick, hip_y + 220 * s - abs(kick) * 0.3)
            knee = (x + side * 22 * s + kick * 0.4, hip_y + 110 * s)
            line(d, c, [(x + side * 16 * s, hip_y), knee, foot], w=19 * s, fill=OUT)
            line(d, c, [(x + side * 16 * s, hip_y), knee, foot], w=13 * s, fill=(34, 40, 44))
    # torn parka
    poly(d, c, [(x - 44 * s, sh_y), (x + 44 * s, sh_y), (x + 50 * s, hip_y + 30 * s), (x + 30 * s, hip_y + 18 * s),
                (x + 12 * s, hip_y + 40 * s), (x - 10 * s, hip_y + 22 * s), (x - 30 * s, hip_y + 44 * s),
                (x - 52 * s, hip_y + 26 * s)], PARKA, w=3 * s)
    line(d, c, [(x, sh_y + 10 * s), (x + 4 * s, hip_y + 20 * s)], w=3 * s, fill=(20, 30, 32))
    for q in range(3):
        line(d, c, [(x - 30 * s + q * 24 * s, sh_y + 60 * s), (x - 26 * s + q * 24 * s, sh_y + 90 * s)], w=2 * s,
             fill=(60, 80, 80))
    # head on a slightly too long neck
    hx = x + tilt * 70 * s
    hy = sh_y - 80 * s + tilt * 50 * s
    line(d, c, [(x, sh_y + 4 * s), (hx, hy + 40 * s)], w=18 * s, fill=OUT)
    line(d, c, [(x, sh_y + 4 * s), (hx, hy + 40 * s)], w=12 * s, fill=PALE)
    _drowned_head(d, c, hx, hy, s, look=look, smile=smile, hair_up=under, t=t)
    # arms: hanging far below the knees, or raised to the ice
    for side in (-1, 1):
        shp = (x + side * 42 * s, sh_y + 12 * s)
        if under:  # palms on the ice; when swimming they pull hand over hand along the underside
            ph = t * 4.5 + (0 if side < 0 else math.pi)
            pull = math.sin(ph) * 46 * s * swim
            end = (x + side * 70 * s + face * pull, y + 8 * s + max(0.0, math.cos(ph)) * 22 * s * swim)
            elb = (x + side * 90 * s + face * pull * 0.5, (shp[1] + end[1]) / 2)
        else:
            rk = reach if side == face else 0.0
            end = (shp[0] + side * 26 * s + face * rk * 260 * s, shp[1] + 360 * s - rk * 300 * s)
            elb = ((shp[0] + end[0]) / 2 + side * 12 * s, (shp[1] + end[1]) / 2)
        line(d, c, [shp, elb, end], w=17 * s, fill=OUT)
        line(d, c, [shp, elb, end], w=11 * s, fill=PALE)
        # long fingers
        for j in range(4):
            if under:  # spread flat against the underside of the ice
                fx2 = end[0] + (j - 1.5) * 12 * s
                pts = [end, (fx2 + (j - 1.5) * 6 * s, end[1] - 4 * s)]
            else:
                fx2 = end[0] + (j - 1.5) * 6 * s
                pts = [end, (fx2, end[1] + 46 * s), (fx2 + side * 4 * s, end[1] + 62 * s)]
            line(d, c, pts, w=7 * s, fill=OUT)
            line(d, c, pts, w=4 * s, fill=PALE)
    if not under:  # dripping water
        for q in range(4):
            kk = (t * 1.1 + q / 4) % 1
            dx = (-50 + q * 33) * s
            circ(d, c, x + dx, hip_y + 40 * s + kk * (y - hip_y - 40 * s), 3 * s, fill=(170, 200, 230), w=0)


def drowned_face(d, c, x, y, s=1.0, t=0.0, k=1.0, smile=1.0):
    """Its face pressed up against the underside of the ice, seen from above: hair spread out around it in the water."""
    if k <= 0:
        return
    hc = (10, 12, 16)
    for i in range(22):  # hair floating out in every direction
        a = 2 * math.pi * i / 22 + 0.2 * math.sin(i * 3.1)
        r0, r1 = 50 * s, (120 + (i * 29 % 50)) * s
        pts = []
        for q in range(6):
            u = q / 5
            r = r0 + (r1 - r0) * u
            wob = math.sin(t * 1.3 + i + u * 4) * 10 * s * u
            pts.append((x + math.cos(a) * r - math.sin(a) * wob, y + math.sin(a) * r * 1.1 + math.cos(a) * wob))
        line(d, c, pts, w=(7 - 3 * (i % 2)) * s, fill=hc)
    from .draw import glow as _g
    _g(d, c, circle=(x, y, 92 * s), col=hc, alpha=0.75, blur=14 * s)  # the mass of hair around the head
    ell(d, c, x, y, 48 * s, 60 * s, fill=hc, w=0)
    ell(d, c, x, y + 4 * s, 42 * s, 54 * s, fill=PALE, w=3 * s)
    for side in (-1, 1):  # sunken eyes, wide open, tiny pupils looking straight up at him
        ex, ey = x + side * 17 * s, y - 2 * s
        ell(d, c, ex, ey, 16 * s, 17 * s, fill=(96, 110, 124), w=0)
        ell(d, c, ex, ey, 12 * s, 13.5 * s, fill=(252, 252, 250), w=2 * s)
        circ(d, c, ex + side * 1.5 * s, ey + 1 * s, 1.6 * s, fill=OUT, w=0)
        line(d, c, [(ex - 12 * s, ey + 16 * s), (ex + 8 * s, ey + 20 * s)], w=1.5 * s, fill=PALE_D)
    line(d, c, [(x, y + 6 * s), (x - 3 * s, y + 20 * s), (x + 3 * s, y + 22 * s)], w=2 * s, fill=PALE_D)
    for side in (-1, 1):
        circ(d, c, x + side * 4 * s, y + 22 * s, 2 * s, fill=(60, 70, 80), w=0)
    if smile > 0:  # a wide, thin-lipped grin: a dark crescent, corners pulled up into the cheeks
        mw = (18 + 20 * smile) * s
        my = y + 32 * s
        top = [(x - mw + 2 * mw * i / 12, my + math.sin(math.pi * i / 12) * 6 * s * smile) for i in range(13)]
        bot = [(x - mw + 2 * mw * i / 12, my + math.sin(math.pi * i / 12) * 18 * s * smile) for i in range(12, -1, -1)]
        top[0] = (top[0][0], top[0][1] - 10 * s * smile)
        top[-1] = (top[-1][0], top[-1][1] - 10 * s * smile)
        poly(d, c, top + bot, (16, 18, 24), w=2.5 * s)
        for i in range(2, 11):
            tx, ty = top[i]
            poly(d, c, [(tx - 2.5 * s, ty), (tx + 2.5 * s, ty), (tx, ty + 5 * s)], (210, 214, 210), w=0)
