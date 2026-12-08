"""Characters. Nico never changes design: black cap with yellow patch and the
brim to the side, messy brown hair, orange hoodie with work badge, jeans,
white sneakers with red soles. Arms are drawn after the torso so held props
are always in front of the body; the hand is drawn over the prop so it grips it.
"""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade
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
    "drive": ((26, 80), (66, -60)),  # front hand on a steering wheel (car_side set)
    "wave": ((-26, 80), (40, -96)),
}


def person(d, c, x, y, t=0.0, look=None, pose="idle", eyes="normal", mouth="flat", face=1, s=1.0,
           walk=0.0, hold=None, sweat=False, shiver=False, style=NICO, prop_kw=None, bob=True):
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
    if style["style"] == "nico":
        poly(d, c, [(x0 - 44 * s, sh_y - 4 * s), (x0 + 44 * s, sh_y - 4 * s), (x0 + 36 * s, sh_y + 22 * s),
                    (x0 - 36 * s, sh_y + 22 * s)], style["top_d"], w=3 * s)

    # torso
    poly(d, c, [(x0 - 48 * s, sh_y), (x0 + 48 * s, sh_y), (x0 + 42 * s, hip_y + 6 * s), (x0 - 42 * s, hip_y + 6 * s)],
         style["top"], w=3 * s)
    if style["style"] == "nico":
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
    limb(d, c, (x0, neck_y - 6 * s), (x0, sh_y), 8 * s, SKIN)
    _head(d, c, hx, hy, hr, s, f, face, look, eyes, mouth, style, t)
    if sweat:
        k = (t * 0.9) % 1.0
        poly(d, c, [(hx - f * 66 * s, hy - 14 * s + k * 26 * s), (hx - f * 74 * s, hy + 6 * s + k * 26 * s),
                    (hx - f * 58 * s, hy + 6 * s + k * 26 * s)], (150, 200, 245), w=2 * s)

    # arms in front of the torso; props in the front hand
    back, front = POSES.get(pose, POSES["idle"])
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
        big = eyes in ("scared", "wide", "blank", "up")
        rx, ry = (17 if big else 14) * s, (23 if big else 19) * s
        if eyes == "sleepy":
            ry *= 0.55
        ell(d, c, ex, ey, rx, ry, fill=(255, 255, 255), w=4 * s)
        if eyes == "blank":  # the copy: white, empty eyes with a pin-prick pupil that never moves
            circ(d, c, ex, ey, 2.2 * s, fill=OUT, w=0)
            continue
        pr = (4 if eyes == "scared" else 7) * s
        circ(d, c, ex + look * 6 * s, ey + (-10 if eyes == "up" else 2) * s, pr, fill=OUT, w=0)
        if eyes == "sleepy":
            line(d, c, [(ex - rx, ey - ry * 0.4), (ex + rx, ey - ry * 0.4)], w=4 * s)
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
