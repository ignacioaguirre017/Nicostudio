"""Characters for 'Seat H13' (ep011): the man from the film and Nico seen from behind (full body).

reel: a very tall, thin man in a long coat and a fedora, as if from a 1930s movie. He is grey all over and,
in the colour world, still looks like projected film (grain, flicker, scratches running over him).
Where his face should be there is an old film countdown leader (rings, crosshair, a sweep and a number).
"""
import math, random
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated
from .chars_camp import hand5, _ik, _limb2
from . import props

COAT = (66, 66, 70)
COAT_D = (50, 50, 54)
PANTS = (46, 46, 50)
SKIN = (192, 192, 188)
HAT = (38, 38, 42)
BAND = (18, 18, 20)
LEADER = (228, 228, 222)

HOOD = (226, 98, 42)
HOOD_D = (176, 70, 30)
HAIR = (70, 46, 32)
JEANS = (70, 92, 140)


def leader_face(d, c, x, y, r, count=3.0, dark=0.0, squeeze=1.0):
    """The countdown leader: a pale disk, two rings, a crosshair, a sweep and a big number.
    count: 3.0 -> 0.0 (the number is ceil(count), the sweep goes once round per number)."""
    col = mix(LEADER, (24, 24, 28), dark)
    ell(d, c, x, y, r * squeeze, r, fill=col, w=3)
    if dark > 0.85:
        return
    ink = mix((20, 20, 22), col, dark)
    n = max(1, math.ceil(count - 1e-6)) if count > 0 else 1
    frac = (count - math.floor(count)) if count > 0 else 0.0
    if frac > 0:  # the sweep: a darker slice turning clockwise from 12 o'clock
        a0 = -90
        a1 = -90 + (1 - frac) * 360
        pts = [(x, y)]
        for k in range(25):
            a = math.radians(a0 + (a1 - a0) * k / 24)
            pts.append((x + math.cos(a) * r * 0.97 * squeeze, y + math.sin(a) * r * 0.97))
        poly(d, c, pts, mix(col, (120, 120, 124), 0.55), w=0)
    for rr in (0.9, 0.66):
        ell(d, c, x, y, r * rr * squeeze, r * rr, fill=None, outline=ink, w=max(1.5, r * 0.035))
    line(d, c, [(x - r * squeeze, y), (x + r * squeeze, y)], w=max(1.5, r * 0.03), fill=ink)
    line(d, c, [(x, y - r), (x, y + r)], w=max(1.5, r * 0.03), fill=ink)
    if squeeze > 0.35:
        props.fit_text(d, c, str(n), x - r * 0.5 * squeeze, y - r * 0.56, x + r * 0.5 * squeeze, y + r * 0.56, color=ink,
                       max_px=r * 1.15)


def _hat(d, c, hx, hy, r, back=False):
    # brim, crown with a pinched top, the band
    ell(d, c, hx, hy - r * 0.62, r * 1.55, r * 0.26, fill=HAT, w=3)
    poly(d, c, [(hx - r * 0.95, hy - r * 0.62), (hx - r * 0.85, hy - r * 1.55), (hx - r * 0.2, hy - r * 1.42),
                (hx, hy - r * 1.6), (hx + r * 0.2, hy - r * 1.42), (hx + r * 0.85, hy - r * 1.55),
                (hx + r * 0.95, hy - r * 0.62)], HAT, w=3)
    poly(d, c, [(hx - r * 0.95, hy - r * 0.62), (hx + r * 0.95, hy - r * 0.62), (hx + r * 0.93, hy - r * 0.86),
                (hx - r * 0.93, hy - r * 0.86)], BAND, w=2)


def _head(d, c, hx, hy, r, turn=0.0, count=3.0, dark=0.0, hat=True):
    """turn: degrees the head is turned away from the camera (0 = the face looks at us, 180 = back of the head)."""
    circ(d, c, hx, hy, r, fill=shade(SKIN, 0.8), w=3)
    phi = math.radians(turn)
    vis = math.cos(phi)  # how much the face points at us
    if vis > 0.02:
        sq = max(0.05, vis)
        fx = hx + math.sin(phi) * r * 0.18
        leader_face(d, c, fx, hy + r * 0.05, r * 0.86, count=count, dark=dark, squeeze=sq * 0.98)
    else:
        # back of the head: short grey hair, the collar line
        arc(d, c, hx, hy + r * 0.2, r * 0.8, 20, 160, w=3, fill=shade(SKIN, 0.6))
    if hat:
        _hat(d, c, hx, hy, r)


def _film_look(img, layer, t, k, seed=0):
    """Make an RGBA layer look like a projected film image: grey, flickering, with scratches over it."""
    from PIL import Image, ImageOps, ImageFilter, ImageDraw
    import numpy as np
    al = layer.split()[3]
    bbox = al.getbbox()
    if not bbox:
        return
    g = ImageOps.grayscale(layer.convert("RGB"))
    step = int(t * 12)
    rnd = random.Random(step * 13 + seed)
    fl = 0.92 + 0.12 * rnd.random() * k
    g = g.point(lambda v: max(0, min(255, int((v - 128) * 1.15 * fl + 128 * fl))))
    gd = ImageDraw.Draw(g)
    x0, y0, x1, y1 = bbox
    for i in range(rnd.randint(0, 2)):  # short, faint scratches (a full-height bright line reads as a bug)
        x = rnd.uniform(x0, x1)
        ya = rnd.uniform(y0, y0 + (y1 - y0) * 0.6)
        yb = ya + (y1 - y0) * rnd.uniform(0.12, 0.35)
        gd.line([(x, ya), (x + rnd.uniform(-3, 3), yb)], fill=175 if rnd.random() < 0.6 else 40,
                width=max(1, int((x1 - x0) / 260)))
    for i in range(rnd.randint(2, 5)):
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        rr = rnd.uniform(1.5, 3.5) * max(1, (x1 - x0) / 300)
        gd.ellipse([x - rr, y - rr, x + rr, y + rr], fill=12)
    rgb = Image.merge("RGB", (g, g, g.point(lambda v: int(v * 0.96))))
    # a pale halo where the image meets the dark (light bleeding like a projection)
    halo = al.filter(ImageFilter.GaussianBlur(max(2, (x1 - x0) / 40)))
    img.paste((190, 196, 214), (0, 0), halo.point(lambda v: int(v * 0.22 * k)))
    img.paste(rgb, (0, 0), al)


def reel(d, c, x, y, t=0.0, s=1.0, mode="stand", walk=0.0, count=3.0, dark=0.0, turn=0.0, film=1.0, reach=0.0,
         hl=None, hr=None, part="all", hat=True, lean=0.0, head_dy=0.0, look=0.0, seed=0, arms_out=0.0, sink=0.0,
         legs=True):
    """mode: stand (walk > 0 walks towards us / away), sit (from the front), sit_back (head and shoulders
    from behind, above a seat back; turn animates the head turning round to face us), head (just the head:
    x, y = head centre). part: all / body / hands (hands only, for top_actors when they rest on someone)."""
    if film > 0 and part != "hands_raw":
        from PIL import Image, ImageDraw
        img = d._image
        layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
        reel(ImageDraw.Draw(layer), c, x, y, t, s=s, mode=mode, walk=walk, count=count, dark=dark, turn=turn, film=0.0,
             reach=reach, hl=hl, hr=hr, part=part, hat=hat, lean=lean, head_dy=head_dy, look=look, seed=seed,
             arms_out=arms_out, sink=sink, legs=legs)
        _film_look(img, layer, t, film, seed)
        return
    r = 40 * s
    if mode == "head":
        _head(d, c, x, y, r, turn=turn, count=count, dark=dark, hat=hat)
        return
    if part in ("hands", "hands_raw"):
        for hp, sx in ((hl, -1), (hr, 1)):
            if hp:
                _drape_hand(d, c, hp[0], hp[1], s, sx)
        return
    if mode == "sit_back":
        # seen from behind above a seat back: coat shoulders, collar, the back of the head and the hat
        sh_y = y - 0 * s
        poly(d, c, [(x - 62 * s, sh_y + 10 * s), (x - 46 * s, sh_y - 22 * s), (x + 46 * s, sh_y - 22 * s),
                    (x + 62 * s, sh_y + 10 * s), (x + 70 * s, sh_y + 160 * s), (x - 70 * s, sh_y + 160 * s)], COAT, w=3 * s)
        poly(d, c, [(x - 22 * s, sh_y - 26 * s), (x + 22 * s, sh_y - 26 * s), (x + 30 * s, sh_y - 4 * s),
                    (x - 30 * s, sh_y - 4 * s)], COAT_D, w=2.5 * s)
        limb(d, c, (x, sh_y - 30 * s), (x, sh_y - 50 * s), 16 * s, shade(SKIN, 0.8))
        _head(d, c, x + look * 4 * s, sh_y - 76 * s + head_dy, r, turn=turn, count=count, dark=dark, hat=hat)
        return
    tw = t * 6.5
    hip_y = y - 232 * s + sink * 112 * s
    sh_y = y - 392 * s + sink * 112 * s
    if mode == "sit":
        hip_y = y - 120 * s
        sh_y = hip_y - 160 * s
    lx = x + lean * 30 * s
    # legs
    if mode == "sit" and not legs:  # (hidden behind the row in front anyway: don't let them peek between seats)
        pass
    elif mode == "sit":
        for side in (-1, 1):
            kx, ky = x + side * 26 * s, hip_y + 40 * s
            fx_, fy_ = x + side * 30 * s, y
            limb(d, c, (x + side * 16 * s, hip_y), (kx, ky), 20 * s, PANTS)
            limb(d, c, (kx, ky), (fx_, fy_ - 10 * s), 17 * s, PANTS)
            ell(d, c, fx_, fy_ - 6 * s, 18 * s, 9 * s, fill=(22, 22, 24), w=2 * s)
    else:
        for side, ph in ((-1, 0.0), (1, math.pi)):
            sw = math.sin(tw + ph) * walk
            lift = max(0.0, -math.cos(tw + ph)) * walk * 14 * s
            hp = (x + side * 18 * s, hip_y)
            ft = (x + side * 24 * s + sw * 10 * s, y - lift)
            kn, ft = _ik(hp, ft, 120 * s, 118 * s, bend=1 if side < 0 else -1)
            _limb2(d, c, hp, kn, (ft[0], ft[1] - 8 * s), 17 * s, PANTS, knob=False)
            ell(d, c, ft[0], ft[1] - 6 * s, 20 * s, 9 * s, fill=(22, 22, 24), w=2 * s)
    # long coat (flares below the waist) - in the sit pose it drapes over the thighs
    hem = (y - 112 * s + sink * 60 * s) if mode != "sit" else (hip_y + 30 * s)
    sway = math.sin(tw) * 6 * s * walk
    poly(d, c, [(lx - 54 * s, sh_y), (lx + 54 * s, sh_y), (x + 48 * s, hip_y), (x + 62 * s + sway, hem),
                (x - 62 * s + sway, hem), (x - 48 * s, hip_y)], COAT, w=3 * s)
    line(d, c, [(lx, sh_y + 10 * s), (x + sway * 0.5, hem)], w=2.5 * s, fill=COAT_D)
    for i in range(3):
        circ(d, c, lx + 8 * s, sh_y + 40 * s + i * 40 * s, 4 * s, fill=(30, 30, 32), w=1.5 * s)
    poly(d, c, [(lx - 30 * s, sh_y - 4 * s), (lx, sh_y + 46 * s), (lx + 30 * s, sh_y - 4 * s)], COAT_D, w=2.5 * s)  # lapels
    # neck + head
    limb(d, c, (lx, sh_y - 4 * s), (lx, sh_y - 30 * s), 15 * s, shade(SKIN, 0.85))
    hx, hy = lx + look * 6 * s, sh_y - 64 * s + head_dy
    _head(d, c, hx, hy, r, turn=turn, count=count, dark=dark, hat=hat)
    # arms: hang (walk swings them), reach (rise forward towards us) or go to given hand positions
    for side, hp in ((-1, hl), (1, hr)):
        shp = (lx + side * 50 * s, sh_y + 14 * s)
        if hp is None:
            sw = math.sin(tw + (math.pi if side < 0 else 0)) * walk * 14 * s
            hang = (shp[0] + side * (8 + 60 * arms_out) * s + sw, shp[1] + 214 * s - 40 * arms_out * s)
            if mode == "sit":  # seated: the hands rest on the thighs
                hang = (x + side * 30 * s, hip_y + 18 * s)
            up = (shp[0] + side * 34 * s, shp[1] + 60 * s)
            hand = (hang[0] + (up[0] - hang[0]) * reach, hang[1] + (up[1] - hang[1]) * reach)
        else:
            hand = hp
        el, hand = _ik(shp, hand, 112 * s, 118 * s, bend=-side)
        _limb2(d, c, shp, el, hand, 16 * s, COAT, knob=False)
        ang = math.degrees(math.atan2(hand[1] - el[1], hand[0] - el[0]))
        if hp is None:
            hand5(d, c, hand[0], hand[1] + 4 * s, s * 0.95, ang=ang * (1 - reach) + (90 - side * 20) * reach, col=SKIN,
                  spread=0.8, curl=0.25)
        elif part == "all":  # reaching for something: the long fingers carry on along the forearm, half curled
            hand5(d, c, hand[0], hand[1], s * 1.35, ang=ang, col=SKIN, spread=1.0, curl=0.35)
        # part == "body": the hand is drawn separately on top (part "hands": resting over someone's shoulder)


def _drape_hand(d, c, x, y, s, side):
    """A long grey hand resting over a shoulder: palm on top, fingers hanging down the front, thumb tucked."""
    ell(d, c, x, y, 17 * s, 13 * s, fill=SKIN, w=3 * s)
    for i in range(4):
        bx = x + (-12 + i * 8) * s * (-side)
        k1 = (bx + side * 2 * s, y + 30 * s + (i in (1, 2)) * 6 * s)
        k2 = (k1[0] - side * 3 * s, k1[1] + 24 * s)
        line(d, c, [(bx, y + 2 * s), k1, k2], w=10 * s, fill=OUT)
        line(d, c, [(bx, y + 2 * s), k1, k2], w=6.5 * s, fill=SKIN)
    th = [(x + side * 14 * s, y + 4 * s), (x + side * 24 * s, y + 18 * s), (x + side * 20 * s, y + 30 * s)]
    line(d, c, th, w=10 * s, fill=OUT)
    line(d, c, th, w=6.5 * s, fill=SKIN)
    ell(d, c, x, y - 2 * s, 15 * s, 10 * s, fill=SKIN, w=0)


def nico_rear(d, c, x, y, t=0.0, s=1.0, walk=0.0, run=False, beam=0.0, beam_ang=0.0, look=0.0, arm=0.0, shiver=False, lantern=0):
    """Nico from behind, full body (same proportions as characters.person): hood, the back of the cap,
    a flashlight held forward in his right hand (beam > 0 draws the light going away from us)."""
    jit = math.sin(t * 55) * 2.2 * s if shiver else 0.0
    x0 = x + jit
    rate = 11.0 if run else 9.0
    bob = abs(math.sin(t * rate)) * 4 * s * walk
    hip_y = y - 95 * s - bob
    sh_y = hip_y - 115 * s
    neck_y = sh_y - 8 * s
    hx, hy = x0 + look * 8 * s, neck_y - 58 * s
    # legs: from behind the heel and the red sole show when the foot lifts
    for side, ph in ((-1, 0.0), (1, math.pi)):
        sw = math.sin(t * rate + ph) * walk
        lift = max(0.0, math.sin(t * rate + ph)) * 16 * s * walk
        fx_ = x0 + side * 22 * s
        fy_ = y - lift - max(0.0, -sw) * 0 * s
        limb(d, c, (x0 + side * 13 * s, hip_y), (fx_, fy_ - 14 * s), 20 * s, JEANS)
        rrect(d, c, fx_ - 17 * s, fy_ - 20 * s, fx_ + 17 * s, fy_ + 1 * s, 6 * s, fill=(240, 240, 240), w=3 * s)
        line(d, c, [(fx_ - 15 * s, fy_ - 1 * s), (fx_ + 15 * s, fy_ - 1 * s)], w=(4 + 4 * min(1.0, lift / (6 * s + 1e-6))) * s,
             fill=(190, 55, 45))
    # torso (hoodie back), hood lying on the shoulders
    poly(d, c, [(x0 - 48 * s, sh_y), (x0 + 48 * s, sh_y), (x0 + 42 * s, hip_y + 6 * s), (x0 - 42 * s, hip_y + 6 * s)],
         HOOD, w=3 * s)
    poly(d, c, [(x0 - 42 * s, hip_y - 8 * s), (x0 + 42 * s, hip_y - 8 * s), (x0 + 42 * s, hip_y + 6 * s),
                (x0 - 42 * s, hip_y + 6 * s)], HOOD_D, w=3 * s)
    poly(d, c, [(x0 - 40 * s, sh_y - 6 * s), (x0 + 40 * s, sh_y - 6 * s), (x0 + 30 * s, sh_y + 40 * s),
                (x0, sh_y + 52 * s), (x0 - 30 * s, sh_y + 40 * s)], HOOD_D, w=3 * s)
    # arms: left swings, right holds the flashlight forward (mostly hidden in front of him)
    swing = math.sin(t * rate) * 20 * s * walk
    limb(d, c, (x0 - 44 * s, sh_y + 14 * s), (x0 - 54 * s - swing * 0.2, sh_y + 92 * s + swing * 0.3), 22 * s, HOOD)
    circ(d, c, x0 - 54 * s - swing * 0.2, sh_y + 96 * s + swing * 0.3, 11 * s, fill=(250, 250, 250), w=3 * s)
    ex, ey = x0 + 50 * s, sh_y + 62 * s - arm * 40 * s
    if lantern:  # carried out at his side (ep013)
        from .props import lantern as _lan
        ex, ey = x0 + 84 * s, sh_y + 52 * s + math.sin(t * rate) * 4 * s * walk
        _lan(d, c, ex, ey + 88 * s, s=0.9 * s, t=t, on=True)
    limb(d, c, (x0 + 44 * s, sh_y + 14 * s), (ex, ey), 22 * s, HOOD)
    if lantern:
        circ(d, c, ex, ey + 4 * s, 11 * s, fill=(250, 250, 250), w=3 * s)
    # head from behind: hair, ears, cap turned with the brim to the side
    for sx in (-1, 1):
        ell(d, c, hx + sx * 56 * s, hy + 8 * s, 9 * s, 15 * s, fill=(250, 250, 250), w=3 * s)
    limb(d, c, (hx, hy + 30 * s), (hx, neck_y + 4 * s), 22 * s, (250, 250, 250))  # back of the neck
    circ(d, c, hx, hy, 58 * s, fill=HAIR, w=4 * s)
    ell(d, c, hx, hy + 30 * s, 44 * s, 26 * s, fill=HAIR, w=0)  # messy hair down to the nape (no gaps)
    for i in range(5):
        bx = hx - 30 * s + i * 15 * s
        arc(d, c, bx, hy + 40 * s, 9 * s, 20, 160, w=2.2 * s, fill=shade(HAIR, 0.7))
    cap = [(hx - 60 * s, hy - 4 * s), (hx - 50 * s, hy - 38 * s), (hx - 14 * s, hy - 60 * s), (hx + 22 * s, hy - 58 * s),
           (hx + 54 * s, hy - 34 * s), (hx + 61 * s, hy - 3 * s)]
    poly(d, c, cap + [(hx, hy + 4 * s)], (30, 30, 36), w=4 * s)
    line(d, c, cap, w=2.5 * s, fill=(140, 140, 155))
    rrect(d, c, hx - 16 * s, hy - 22 * s, hx + 16 * s, hy - 6 * s, 6 * s, fill=HAIR, w=3 * s)
    line(d, c, [(hx - 16 * s, hy - 14 * s), (hx + 16 * s, hy - 14 * s)], w=2.5 * s, fill=(50, 50, 58))
    poly(d, c, [(hx + 52 * s, hy - 26 * s), (hx + 96 * s, hy - 22 * s), (hx + 92 * s, hy - 12 * s),
                (hx + 54 * s, hy - 14 * s)], (70, 70, 80), w=3 * s)  # brim sticking out to the side
    if beam > 0:  # the flashlight beam going ahead of him (away from us), drawn last as light in the air
        a = math.radians(beam_ang)
        L = 900 * s
        tip = (ex + math.sin(a) * L * 0.3, ey - math.cos(a) * L * 0.25)
        glow(d, c, [(ex, ey - 20 * s), (tip[0] - 160 * s, tip[1] - 30 * s), (tip[0] + 160 * s, tip[1] + 30 * s)],
             col=(255, 244, 200), alpha=0.3 * beam, blur=24 * s)
