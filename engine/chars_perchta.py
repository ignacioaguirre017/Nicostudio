"""Frau Perchta (ep028) and the props / Nico poses of the bakery story.

perchta: a very tall old woman (2.5 m) in a heavy dark shawl with a faded red border, a dirty white apron, a white
  headscarf knotted under the chin round a long grey face, a long hooked iron-grey nose, small wet black eyes.
  Under the hem: one old black boot and one big grey-yellow webbed goose foot on a thin scaly bird leg.
  (x, y) = the floor between her feet; s = 1 is 200 px per metre.
  kw: face 0 front / 1 / -1 (the way she walks), rear (seen from behind), walk 0..1 (steps), bend 0..1 (hunched under a
  ceiling: the head comes down in front of the shoulders), look -1..1 (head turned), sniff 0..1, grin 0..1, eyes 0..1
  (open), blink, hl / hr = hands (px at s=1 from the feet; None = hanging), curl_l / curl_r (fingers closed), hold
  "bowl" | "coin" | "sponge" (in the right-of-screen hand), mode "full" | "head" (head + neck only; neck goes towards
  neck_to = (dx, dy) px) | "feet" (only from the knees down), rot (degrees, the whole drawing turns round (x, y)),
  feet "goose_l" swaps which foot is the goose foot.
phand: one long grey arm coming in from a frame edge (ax, ay) to the hand (x, y), fingers pointing fang degrees, holding
  "coin" / nothing; curl.
nico_bowl: Nico (front) carrying a bowl in both hands; kwargs of characters.person (walk, face, eyes, mouth, look).
nico_sink: Nico from behind at the sink, both hands in front of him working (scrub 0..1 moves the elbows), look, shiver.
nico_sleep: Nico sitting on the flour sacks asleep / waking: sit 1, eyes "closed" | "normal" | "scared", head_drop 0..1.
"""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated
from . import characters as ch
from .chars_cinema import HOOD, HOOD_D, HAIR, JEANS

SKINP = (190, 194, 182)
SKINP_D = (150, 154, 146)
NOSE = (118, 120, 128)
SHAWL = (54, 42, 44)
SHAWL_D = (38, 30, 32)
BORDER = (132, 44, 40)
APRON = (206, 198, 176)
SCARF = (230, 224, 206)
SCARF_D = (198, 190, 170)
BOOT = (30, 26, 26)
GOOSE = (216, 156, 78)
GOOSE_D = (168, 112, 52)


def _thick(d, c, pts, w, col):
    line(d, c, pts, w=w + 5, fill=OUT)
    line(d, c, pts, w=w, fill=col)


def long_hand(d, c, x, y, s, ang=90.0, curl=0.0, col=SKINP, length=1.0, spread=1.0, hold=None):
    """A long bony hand as one solid silhouette: palm + four long jointed fingers + thumb. ang = direction the fingers
    point (degrees, 0 = right, 90 = down)."""
    a0 = math.radians(ang)
    ca, sa = math.cos(a0), math.sin(a0)
    def P(u, v):  # u along the fingers, v across
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s)
    palm = [P(-10, -9), P(0, -14), P(16, -15), P(27, -12), P(29, 0), P(27, 12), P(16, 15), P(0, 14), P(-10, 9)]
    fingers = []
    for i, v in enumerate((-10.5, -3.5, 3.5, 10.5)):
        L1 = (30 + (i in (1, 2)) * 6) * length
        L2 = (24 + (i in (1, 2)) * 4) * length
        da = math.radians((i - 1.5) * 7 * spread)
        k1 = da + math.radians(55 * curl)
        k2 = k1 + math.radians(60 * curl)
        b = P(26, v)
        p1 = (b[0] + math.cos(a0 + da) * L1 * s, b[1] + math.sin(a0 + da) * L1 * s)
        p1 = (b[0] + math.cos(a0 + da + math.radians(30 * curl)) * L1 * s, b[1] + math.sin(a0 + da + math.radians(30 * curl)) * L1 * s)
        p2 = (p1[0] + math.cos(a0 + k1 + math.radians(30 * curl)) * L2 * s, p1[1] + math.sin(a0 + k1 + math.radians(30 * curl)) * L2 * s)
        p3 = (p2[0] + math.cos(a0 + k2 + math.radians(30 * curl)) * 12 * s * length, p2[1] + math.sin(a0 + k2 + math.radians(30 * curl)) * 12 * s * length)
        fingers.append([b, p1, p2, p3])
    th0 = P(8, 11)
    tha = a0 + math.radians(32 - 25 * curl)
    th1 = (th0[0] + math.cos(tha) * 22 * s * length, th0[1] + math.sin(tha) * 22 * s * length)
    th2 = (th1[0] + math.cos(tha - .5) * 16 * s * length, th1[1] + math.sin(tha - .5) * 16 * s * length)
    # outline pass, then fill pass: one silhouette with no seams
    poly(d, c, palm, OUT, w=5 * s)
    for f in fingers + [[th0, th1, th2]]:
        line(d, c, f, w=13 * s, fill=OUT)
    poly(d, c, palm, col, w=0)
    for f in fingers + [[th0, th1, th2]]:
        line(d, c, f, w=8 * s, fill=col)
    for f in fingers:  # grey nails
        circ(d, c, f[3][0], f[3][1], 3.2 * s, fill=(130, 126, 114), w=0)
    if hold == "coin":
        q = fingers[1][3]
        cx_, cy_ = (q[0] + th2[0]) / 2, (q[1] + th2[1]) / 2
        circ(d, c, cx_, cy_, 13 * s, fill=(214, 216, 222), w=3 * s)
        circ(d, c, cx_, cy_, 8 * s, fill=None, outline=(160, 162, 170), w=1.5 * s)
        # the thumb and the first finger over the coin's edge (it is pinched, not floating)
        line(d, c, [th1, th2], w=13 * s, fill=OUT)
        line(d, c, [th1, th2], w=8 * s, fill=col)
    return fingers


def _goose_foot(d, c, fx, fy, s, face, lift=0.0, fk=.45, side=1):
    """The big webbed foot standing on the floor, toes fanning out the way it points (face +-1 = screen direction;
    front views point it out to the side and a little towards us)."""
    f = face if face else side
    front = face == 0
    angs = (-8, 22, 52) if front else (-22, 2, 26)
    lens = (90, 104, 82) if front else (92, 106, 90)
    tips = []
    for a, L in zip(angs, lens):
        r = math.radians(a)
        tips.append((fx + f * math.cos(r) * L * s * (1 - .3 * fk if front else .9), fy - 6 * s + math.sin(r) * L * s * (fk if front else .55)))
    heel = (fx, fy - 8 * s)
    web = [heel]
    for i, tp in enumerate(tips):
        web.append(tp)
        if i < len(tips) - 1:
            nx = (tp[0] + tips[i + 1][0]) / 2
            ny = (tp[1] + tips[i + 1][1]) / 2
            web.append((heel[0] + (nx - heel[0]) * .78, heel[1] + (ny - heel[1]) * .78))
    poly(d, c, web, shade(GOOSE, .86), w=3 * s)
    poly(d, c, [(q[0], q[1]) for q in web], None, w=0)
    for tp in tips:  # toe ridges over the web, claws
        line(d, c, [heel, (heel[0] + (tp[0] - heel[0]) * .95, heel[1] + (tp[1] - heel[1]) * .95)], w=6 * s, fill=OUT)
        line(d, c, [heel, (heel[0] + (tp[0] - heel[0]) * .95, heel[1] + (tp[1] - heel[1]) * .95)], w=3.5 * s, fill=shade(GOOSE, 1.12))
        r = math.atan2(tp[1] - heel[1], tp[0] - heel[0])
        poly(d, c, [(tp[0] - math.sin(r) * 4 * s, tp[1] + math.cos(r) * 4 * s), (tp[0] + math.cos(r) * 11 * s, tp[1] + math.sin(r) * 11 * s),
                    (tp[0] + math.sin(r) * 4 * s, tp[1] - math.cos(r) * 4 * s)], (36, 32, 30), w=0)
    circ(d, c, heel[0], heel[1], 8 * s, fill=shade(GOOSE, 1.05), w=2.5 * s)
    glow(d, c, [(w_[0], w_[1] - 2 * s) for w_ in web[1:]] + [heel], col=(255, 240, 220), alpha=.18)  # wet sheen
    for k in range(4):  # scales up the ankle
        line(d, c, [(fx - 5 * s, fy - 22 * s - k * 9 * s), (fx + 5 * s, fy - 19 * s - k * 9 * s)], w=1.6 * s, fill=GOOSE_D)


def _boot(d, c, fx, fy, s, face):
    if face == 0:
        poly(d, c, [(fx - 18 * s, fy - 34 * s), (fx + 18 * s, fy - 34 * s), (fx + 22 * s, fy - 6 * s), (fx + 26 * s, fy + 4 * s),
                    (fx - 26 * s, fy + 4 * s), (fx - 22 * s, fy - 6 * s)], BOOT, w=3 * s)
        line(d, c, [(fx - 26 * s, fy + 2 * s), (fx + 26 * s, fy + 2 * s)], w=4 * s, fill=(70, 60, 56))
        for k in range(3):  # laces
            line(d, c, [(fx - 7 * s, fy - 28 * s + k * 7 * s), (fx + 7 * s, fy - 25 * s + k * 7 * s)], w=1.5 * s, fill=(110, 100, 90))
    else:
        f = face
        poly(d, c, [(fx - f * 16 * s, fy - 36 * s), (fx + f * 14 * s, fy - 36 * s), (fx + f * 20 * s, fy - 12 * s), (fx + f * 44 * s, fy - 6 * s),
                    (fx + f * 46 * s, fy + 3 * s), (fx - f * 22 * s, fy + 3 * s), (fx - f * 20 * s, fy - 8 * s)], BOOT, w=3 * s)
        line(d, c, [(fx - f * 22 * s, fy + 1 * s), (fx + f * 46 * s, fy + 1 * s)], w=4 * s, fill=(70, 60, 56))


def _legs(d, c, x, y, s, t, walk, face, goose_l=False, hem_y=None, rate=4.2, fk=.45):
    """Two legs under the hem: stocking + boot, bird leg + goose foot. Returns nothing; drawn before the shawl."""
    hem = hem_y if hem_y is not None else y - 52 * s
    for side in (-1, 1):  # far one first doesn't matter (front view): both visible
        is_goose = (side > 0) != goose_l
        ph = t * rate + (0 if side < 0 else math.pi)
        lift = max(0.0, math.sin(ph)) * 14 * s * walk
        sw = math.cos(ph) * 16 * s * walk * (1 if face else .3)
        fx = x + side * 26 * s + (face * sw if face else 0)
        fy = y - lift
        top = (x + side * 20 * s, hem - 6 * s)
        fdir = face if face else side
        if is_goose:
            _thick(d, c, [top, (fx, fy - 18 * s)], 8 * s, shade(GOOSE, .9))
            for k in range(4):
                yy = hem + (fy - hem) * (k + 1) / 5
                xx = top[0] + (fx - top[0]) * (k + 1) / 5
                line(d, c, [(xx - 5 * s, yy), (xx + 5 * s, yy + 2 * s)], w=1.4 * s, fill=GOOSE_D)
            _goose_foot(d, c, fx, fy + 9 * s, s, face, lift, fk, side=side)
        else:
            _thick(d, c, [top, (fx, fy - 26 * s)], 16 * s, (60, 52, 56))
            _boot(d, c, fx, fy, s, fdir)


def _head(d, c, hx, hy, s, t, look=0.0, sniff=0.0, grin=0.0, eyes=1.0, blink=0.0, rear=False):
    """Headscarf + long grey face + the iron nose. (hx, hy) = centre of the face."""
    sn = math.sin(t * 9) * 2.0 * s * sniff
    hy = hy + sn
    lx = look * 13 * s
    # scarf behind the face: a big rounded hood shape with a point
    hood = [(hx - 58 * s, hy + 30 * s), (hx - 62 * s, hy - 20 * s), (hx - 44 * s, hy - 70 * s), (hx, hy - 86 * s),
            (hx + 44 * s, hy - 70 * s), (hx + 62 * s, hy - 20 * s), (hx + 58 * s, hy + 30 * s), (hx + 40 * s, hy + 82 * s),
            (hx - 40 * s, hy + 82 * s)]
    poly(d, c, hood, SCARF, w=3.5 * s)
    if rear:  # from behind: the dark shawl drawn up over the head like a hood, only a rim of the white scarf shows
        poly(d, c, [(hx + (px_ - hx) * .9, hy + (py_ - hy) * .9 - 4 * s) for px_, py_ in hood], SHAWL_D, w=3 * s)
        for k in (-1, 0, 1):
            line(d, c, [(hx + k * 34 * s, hy - 60 * s), (hx + k * 14 * s, hy + 70 * s)], w=2.2 * s, fill=shade(SHAWL_D, 1.4))
        return
    if False:
        for k in (-1, 0, 1):
            line(d, c, [(hx + k * 40 * s, hy - 62 * s), (hx + k * 10 * s, hy + 44 * s)], w=2 * s, fill=SCARF_D)
        for k in (-1, 1):  # the two knot ends hanging at the sides of the neck
            poly(d, c, [(hx + k * 30 * s, hy + 60 * s), (hx + k * 44 * s, hy + 98 * s), (hx + k * 32 * s, hy + 102 * s)], SCARF_D, w=2.5 * s)
        
        return
    # the face: long, narrow, a little crooked
    fx = hx + lx * .6
    face = [(fx - 32 * s, hy - 40 * s), (fx - 36 * s, hy), (fx - 30 * s, hy + 40 * s), (fx - 16 * s, hy + 72 * s), (fx + 2 * s, hy + 80 * s),
            (fx + 18 * s, hy + 70 * s), (fx + 30 * s, hy + 38 * s), (fx + 35 * s, hy - 2 * s), (fx + 30 * s, hy - 42 * s), (fx, hy - 52 * s)]
    poly(d, c, face, SKINP, w=3 * s)
    # grey hair wisps under the scarf's edge
    for k in range(5):
        xx = fx - 24 * s + k * 12 * s
        arc(d, c, xx, hy - 44 * s, 9 * s, 200, 340, w=2.2 * s, fill=(160, 160, 160))
    # scarf front edge over the forehead
    arc(d, c, fx, hy - 6 * s, 46 * s, 205, 335, w=9 * s, fill=SCARF)
    arc(d, c, fx, hy - 6 * s, 50 * s, 205, 335, w=2.5 * s, fill=SCARF_D)
    # wrinkles
    for k in range(3):
        line(d, c, [(fx - 14 * s, hy - 30 * s + k * 5 * s), (fx + 14 * s, hy - 31 * s + k * 5 * s)], w=1.3 * s, fill=SKINP_D)
    for sx in (-1, 1):
        line(d, c, [(fx + sx * 22 * s, hy + 18 * s), (fx + sx * 14 * s, hy + 46 * s)], w=1.5 * s, fill=SKINP_D)
    # eyes: deep sockets, small wet black eyes with a glint
    ex = fx + lx * .5
    for sx in (-1, 1):
        q = (ex + sx * 15 * s, hy - 12 * s)
        ell(d, c, q[0], q[1], 11 * s, 9 * s, fill=(120, 112, 118), w=0)
        op = max(0.0, eyes * (1 - blink))
        if op > .05:
            ell(d, c, q[0] + look * 2 * s, q[1], 9 * s, 7 * s, fill=(70, 62, 66), w=0)
            ell(d, c, q[0] + look * 2 * s, q[1], 4.2 * s, 4.6 * s * op, fill=(6, 4, 6), w=0)
        else:
            line(d, c, [(q[0] - 7 * s, q[1]), (q[0] + 7 * s, q[1])], w=2 * s)
    # mouth (under where the nose hangs)
    my = hy + 58 * s
    mx = fx + lx * .3
    if grin > .05:
        wv = (14 + 12 * grin) * s
        poly(d, c, [(mx - wv, my - 2 * s), (mx, my + 3 * s * grin), (mx + wv, my - 2 * s), (mx + wv * .6, my + 8 * s * grin), (mx - wv * .6, my + 8 * s * grin)],
             (40, 20, 24), w=2.2 * s)
        for k in range(5):  # small yellow teeth along the top
            tx_ = mx - wv * .7 + k * wv * .35
            poly(d, c, [(tx_ - 2.6 * s, my - 1 * s), (tx_ + 2.6 * s, my - 1 * s), (tx_, my + 5 * s * grin)], (220, 206, 150), w=0)
    else:
        line(d, c, [(mx - 13 * s, my + 1 * s), (mx, my + 3 * s), (mx + 13 * s, my)], w=2.4 * s)
    # the nose: long, hooked, iron-grey, pointing the way she looks
    tipx = fx + look * 34 * s
    nose = [(ex - 6 * s, hy - 8 * s), (ex + 6 * s, hy - 8 * s), (fx + 9 * s + look * 22 * s, hy + 22 * s),
            (tipx + 7 * s, hy + 44 * s), (tipx - 1 * s, hy + 56 * s + sn * .5), (tipx - 8 * s, hy + 46 * s), (fx - 6 * s + look * 18 * s, hy + 30 * s)]
    poly(d, c, nose, NOSE, w=3 * s)
    line(d, c, [(ex - 1 * s, hy - 4 * s), (fx + 2 * s + look * 20 * s, hy + 26 * s)], w=2 * s, fill=(160, 162, 170))
    if sniff > 0:
        ell(d, c, tipx - 3 * s, hy + 38 * s, 2.5 * s, 2 * s * (1 + .5 * math.sin(t * 9)), fill=(40, 40, 46), w=0)
    # knot under the chin
    for sx in (-1, 1):  # the scarf's two sides coming down past the cheeks to the knot under the chin
        poly(d, c, [(fx + sx * 36 * s, hy + 10 * s), (fx + sx * 31 * s, hy + 44 * s), (fx + sx * 10 * s, hy + 84 * s), (fx + sx * 18 * s, hy + 90 * s),
                    (fx + sx * 44 * s, hy + 46 * s), (fx + sx * 46 * s, hy + 10 * s)], SCARF, w=2.5 * s)
    for sx in (-1, 1):
        poly(d, c, [(fx + sx * 4 * s, hy + 88 * s), (fx + sx * 22 * s, hy + 112 * s), (fx + sx * 12 * s, hy + 116 * s)], SCARF_D, w=2.5 * s)
    circ(d, c, fx, hy + 86 * s, 10 * s, fill=SCARF, w=3 * s)


def perchta(d, c, x, y, t=0.0, s=1.0, face=0, rear=False, walk=0.0, bend=0.0, look=0.0, sniff=0.0, grin=0.0, eyes=1.0,
            blink=0.0, hl=None, hr=None, curl_l=0.0, curl_r=0.0, hold=None, mode="full", neck_to=(0, -400), rot=0.0,
            goose_l=False, lean=0.0, foot_k=.45, arms_over=None, **_):
    if abs(rot) > .01:
        kw = dict(s=s, face=face, rear=rear, walk=walk, bend=bend, look=look, sniff=sniff, grin=grin, eyes=eyes, blink=blink, hl=hl, hr=hr,
                  curl_l=curl_l, curl_r=curl_r, hold=hold, mode=mode, neck_to=neck_to, goose_l=goose_l, lean=lean, foot_k=foot_k, arms_over=arms_over)
        rotated(d, c, x, y, rot, lambda dd: perchta(dd, c, x, y, t, rot=0.0, **kw))
        return
    rate = 4.2
    s = s * 1.1  # 2.75 m: she has to stoop under the bakery's 2.7 m ceiling
    bob = abs(math.sin(t * rate)) * 5 * s * walk
    if mode == "head":
        hx, hy = x, y
        nx, ny = x + neck_to[0] * s, y + neck_to[1] * s
        mx, my = hx + (nx - hx) * .55, hy + (ny - hy) * .55
        _thick(d, c, [(mx, my), (nx, ny)], 190 * s, SHAWL)          # her hunched shoulders, bent over from behind
        _thick(d, c, [(hx, hy + 40 * s), (mx, my)], 26 * s, SKINP)  # the long neck
        _thick(d, c, [(mx, my), (mx + (nx - mx) * .2, my + (ny - my) * .2)], 150 * s, shade(SHAWL, 1.1))
        _head(d, c, hx, hy, s, t, look, sniff, grin, eyes, blink)
        return
    hem_y = y - 52 * s
    sh_y = y - 400 * s + bob + min(bend, 1.0) * 30 * s + max(0.0, bend - 1.0) * 120 * s
    sway = math.sin(t * rate) * 7 * s * walk
    lean_x = lean * 60 * s
    _legs(d, c, x, y, s, t, walk, face, goose_l, hem_y, fk=foot_k)
    if mode == "feet":
        # the hem edge with its fringe above the feet
        poly(d, c, [(x - 110 * s + sway, hem_y), (x + 110 * s + sway, hem_y), (x + 104 * s, hem_y - 260 * s), (x - 104 * s, hem_y - 260 * s)], SHAWL, w=3 * s)
        _hem(d, c, x + sway, hem_y, 110 * s, s)
        return
    # shawl: from the hunched shoulders down to the hem, flaring; a faded red border along the hem
    shx = x + lean_x
    hump = bend * 60 * s
    body = [(shx - 76 * s, sh_y + 10 * s), (shx - 40 * s, sh_y - 16 * s - hump), (shx + 40 * s, sh_y - 16 * s - hump), (shx + 76 * s, sh_y + 10 * s),
            (shx + 92 * s, sh_y + 120 * s), (x + 110 * s + sway, hem_y), (x - 110 * s + sway, hem_y), (shx - 92 * s, sh_y + 120 * s)]
    poly(d, c, body, SHAWL, w=3.5 * s)
    for k in (-1, 1):  # folds
        line(d, c, [(shx + k * 50 * s, sh_y + 60 * s), (x + k * 70 * s + sway, hem_y - 6 * s)], w=2.5 * s, fill=SHAWL_D)
        line(d, c, [(shx + k * 20 * s, sh_y + 140 * s), (x + k * 32 * s + sway, hem_y - 6 * s)], w=2 * s, fill=SHAWL_D)
    _hem(d, c, x + sway, hem_y, 110 * s, s)
    if not rear:
        # the apron in the opening of the shawl
        poly(d, c, [(shx - 34 * s, sh_y + 70 * s), (shx + 34 * s, sh_y + 70 * s), (x + 46 * s + sway * .6, hem_y - 14 * s), (x - 46 * s + sway * .6, hem_y - 14 * s)],
             APRON, w=3 * s)
        for k in range(3):
            line(d, c, [(x - 30 * s + k * 30 * s, hem_y - 60 * s), (x - 24 * s + k * 30 * s, hem_y - 40 * s)], w=2 * s, fill=(170, 150, 120))
        # the shawl's red border running down both front edges
        for k in (-1, 1):
            line(d, c, [(shx + k * 38 * s, sh_y + 4 * s), (shx + k * 36 * s, sh_y + 70 * s), (x + k * 48 * s + sway * .6, hem_y - 14 * s)], w=7 * s, fill=BORDER)
    # head: comes down in front of the shoulders when she is bent
    hx = shx + look * 6 * s
    hy = sh_y - 70 * s + bend * 110 * s
    if rear:
        hy = sh_y - 60 * s + bend * 50 * s
    # arms (out of the shawl's opening) + hands
    sho = [(shx - 78 * s, sh_y + 30 * s), (shx + 78 * s, sh_y + 30 * s)]
    hands = [hl if hl is not None else (-90, -100), hr if hr is not None else (90, -100)]
    curls = [curl_l, curl_r]
    arms_front = []
    for i, (sp, hpt) in enumerate(zip(sho, hands)):
        hp = (x + hpt[0] * s, y + hpt[1] * s)
        if hl is None and i == 0:
            hp = (hp[0] + sway * .3, hp[1] + math.sin(t * rate + 1) * 4 * s * walk)
        if hr is None and i == 1:
            hp = (hp[0] + sway * .3, hp[1] - math.sin(t * rate + 1) * 4 * s * walk)
        arms_front.append((sp, hp, curls[i], i))
    def draw_arm(sp, hp, cu, i, raised=False):
        side = -1 if i == 0 else 1
        from .chars_camp import _ik
        ja, hp2 = _ik(sp, hp, 118 * s, 118 * s, bend=1)
        jb, _ = _ik(sp, hp, 118 * s, 118 * s, bend=-1)
        j = ja if (ja[1] - jb[1]) + .35 * side * (ja[0] - jb[0]) > 0 else jb  # the lower, outer elbow
        _thick(d, c, [sp, j, hp2], 13 * s, SKINP)
        if raised:  # it comes out of the shawl's front edge: a dark wool cuff round the upper arm
            _thick(d, c, [sp, (sp[0] + (j[0] - sp[0]) * .3, sp[1] + (j[1] - sp[1]) * .3)], 26 * s, SHAWL)
        ang = math.degrees(math.atan2(hp2[1] - j[1], hp2[0] - j[0]))
        h_ = hold if i == 1 else None
        if h_ == "bowl":
            bx, by = hp2[0] - side * 10 * s, hp2[1] + 8 * s
            poly(d, c, [(bx - 36 * s, by - 18 * s), (bx + 36 * s, by - 18 * s), (bx + 26 * s, by + 10 * s), (bx - 26 * s, by + 10 * s)], (236, 232, 220), w=3 * s)
            ell(d, c, bx, by - 18 * s, 36 * s, 8 * s, fill=(214, 190, 140), w=2.5 * s)
            long_hand(d, c, hp2[0], hp2[1], s * .95, ang=ang, curl=.75)
        else:
            long_hand(d, c, hp2[0], hp2[1], s * .95, ang=ang, curl=cu, hold="coin" if h_ == "coin" else None)
    over = [i for i, ch_ in enumerate("lr") if ch_ in (arms_over or "")]
    for sp, hp, cu, i in arms_front:
        if rear and (hl if i == 0 else hr) is None:
            continue  # hanging in front of her: hidden by the shawl
        if i in over:
            continue
        draw_arm(sp, hp, cu, i)
    # the shawl draped over the shoulders: a short cape that covers where the arms come out
    cape = [(shx - 80 * s, sh_y + 14 * s), (shx - 42 * s, sh_y - 16 * s - hump), (shx + 42 * s, sh_y - 16 * s - hump), (shx + 80 * s, sh_y + 14 * s),
            (shx + 88 * s, sh_y + 70 * s), (shx + 30 * s, sh_y + 92 * s), (shx - 30 * s, sh_y + 92 * s), (shx - 88 * s, sh_y + 70 * s)]
    if rear:
        cape = cape[:5] + [(shx, sh_y + 100 * s)] + cape[7:]
    poly(d, c, cape, shade(SHAWL, 1.08), w=3.5 * s)
    line(d, c, cape[4:] + [cape[0]] if not rear else cape[4:], w=6 * s, fill=BORDER)
    for i in range(10):
        u = i / 9
        q = (shx - 88 * s + 176 * s * u, sh_y + 70 * s + (22 if not rear else 30) * s * math.sin(u * math.pi) + 2 * s)
        line(d, c, [q, (q[0], q[1] + 8 * s)], w=2 * s, fill=SHAWL_D)
    if rear:
        _head(d, c, hx, hy, s, t, rear=True)
    if not rear:
        _thick(d, c, [(hx, hy + 30 * s), (shx, sh_y + 8 * s)], 26 * s, SKINP)
        _head(d, c, hx, hy, s, t, look, sniff, grin, eyes, blink)
    for sp, hp, cu, i in arms_front:  # arms raised in front of her face / chest: out from under the cape's front edge
        if i in over:
            side = -1 if i == 0 else 1
            draw_arm((shx + side * 74 * s, sh_y + 46 * s), hp, cu, i, raised=True)


def _hem(d, c, x, hy, hw, s):
    poly(d, c, [(x - hw, hy), (x + hw, hy), (x + hw * .985, hy - 16 * s), (x - hw * .985, hy - 16 * s)], BORDER, w=2.5 * s)
    for i in range(18):
        u = x - hw + (2 * hw) * (i + .5) / 18
        line(d, c, [(u, hy), (u + 1.5 * s, hy + 8 * s)], w=2.2 * s, fill=SHAWL_D)


def phand(d, c, x, y, t=0.0, s=1.0, ax=0.0, ay=0.0, fang=None, curl=0.0, coin=0.0, coin_r=16.0, coin_flat=.45, **_):
    """A long grey arm from (ax, ay) (a frame edge); (x, y) = the point under her fingertips. coin 1 = a silver coin
    lies there under the fingertips (pressed down / being set down)."""
    ang = fang if fang is not None else math.degrees(math.atan2(y - ay, x - ax))
    a0 = math.radians(ang)
    L = 200 * s * (1 - .22 * curl)
    hx, hy = x - math.cos(a0) * L, y - math.sin(a0) * L
    if coin > .5:
        ell(d, c, x, y, coin_r, coin_r * coin_flat, fill=(214, 216, 222), w=2.5)
    _thick(d, c, [(ax, ay), (hx, hy)], 24 * s, SKINP)
    long_hand(d, c, hx, hy, s * 1.6, ang=ang, curl=curl)


def nico_bowl(d, c, x, y, t=0.0, s=1.0, bowl=True, **kw):
    """Nico carrying a bowl of porridge in both hands in front of his chest."""
    kw.setdefault("pose", "hold2")
    r = ch.person(d, c, x, y, t, style=ch.NICO, s=s, **kw)
    if bowl:
        (lx, ly), (rx, ry) = r["hands"]
        bx, by = (lx + rx) / 2, (ly + ry) / 2 - 6 * s
        poly(d, c, [(bx - 44 * s, by - 20 * s), (bx + 44 * s, by - 20 * s), (bx + 32 * s, by + 14 * s), (bx - 32 * s, by + 14 * s)], (236, 232, 220), w=3 * s)
        ell(d, c, bx, by - 20 * s, 44 * s, 10 * s, fill=(214, 190, 140), w=2.5 * s)
        circ(d, c, bx + 10 * s, by - 21 * s, 4 * s, fill=(170, 110, 60), w=0)
        for hx_, hy_ in ((lx, ly), (rx, ry)):  # the hands drawn over the bowl's sides: they hold it
            circ(d, c, hx_, hy_ + 4 * s, 11 * s, fill=ch.SKIN, w=3 * s)


def nico_sink(d, c, x, y, t=0.0, s=1.0, scrub=1.0, look=0.0, shiver=False, stop=0.0, **_):
    """Nico from behind, standing at the sink, both forearms forward into the basin (hidden in front of him).
    scrub 0..1: the elbows move in little circles; stop 0..1 freezes them."""
    jit = math.sin(t * 55) * 2.0 * s if shiver else 0.0
    x0 = x + jit
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s
    neck_y = sh_y - 8 * s
    hx, hy = x0 + look * 8 * s, neck_y - 58 * s
    for side in (-1, 1):
        fx_ = x0 + side * 22 * s
        limb(d, c, (x0 + side * 13 * s, hip_y), (fx_, y - 14 * s), 20 * s, JEANS)
        rrect(d, c, fx_ - 17 * s, y - 20 * s, fx_ + 17 * s, y + 1 * s, 6 * s, fill=(240, 240, 240), w=3 * s)
        line(d, c, [(fx_ - 15 * s, y - 1 * s), (fx_ + 15 * s, y - 1 * s)], w=4 * s, fill=(190, 55, 45))
    # elbows out to the sides, forearms going forward (hidden by his body)
    k = scrub * (1 - stop)
    for side, ph in ((-1, 0.0), (1, 2.2)):
        ex_ = x0 + side * (62 + 6 * math.sin(t * 9 + ph) * k) * s
        ey_ = sh_y + (70 + 5 * math.cos(t * 9 + ph) * k) * s
        limb(d, c, (x0 + side * 44 * s, sh_y + 14 * s), (ex_, ey_), 22 * s, HOOD)
        limb(d, c, (ex_, ey_), (x0 + side * 30 * s, ey_ + 6 * s), 22 * s, HOOD)
    poly(d, c, [(x0 - 48 * s, sh_y), (x0 + 48 * s, sh_y), (x0 + 42 * s, hip_y + 6 * s), (x0 - 42 * s, hip_y + 6 * s)], HOOD, w=3 * s)
    poly(d, c, [(x0 - 42 * s, hip_y - 8 * s), (x0 + 42 * s, hip_y - 8 * s), (x0 + 42 * s, hip_y + 6 * s), (x0 - 42 * s, hip_y + 6 * s)], HOOD_D, w=3 * s)
    poly(d, c, [(x0 - 40 * s, sh_y - 6 * s), (x0 + 40 * s, sh_y - 6 * s), (x0 + 30 * s, sh_y + 40 * s), (x0, sh_y + 52 * s), (x0 - 30 * s, sh_y + 40 * s)],
         HOOD_D, w=3 * s)
    for sx in (-1, 1):
        ell(d, c, hx + sx * 56 * s, hy + 8 * s, 9 * s, 15 * s, fill=(250, 250, 250), w=3 * s)
    limb(d, c, (hx, hy + 30 * s), (hx, neck_y + 4 * s), 22 * s, (250, 250, 250))
    circ(d, c, hx, hy, 58 * s, fill=HAIR, w=4 * s)
    ell(d, c, hx, hy + 30 * s, 44 * s, 26 * s, fill=HAIR, w=0)
    for i in range(5):
        bx = hx - 30 * s + i * 15 * s
        arc(d, c, bx, hy + 40 * s, 9 * s, 20, 160, w=2.2 * s, fill=shade(HAIR, 0.7))
    cap = [(hx - 60 * s, hy - 4 * s), (hx - 50 * s, hy - 38 * s), (hx - 14 * s, hy - 60 * s), (hx + 22 * s, hy - 58 * s),
           (hx + 54 * s, hy - 34 * s), (hx + 61 * s, hy - 3 * s)]
    poly(d, c, cap + [(hx, hy + 4 * s)], (30, 30, 36), w=4 * s)
    line(d, c, cap, w=2.5 * s, fill=(140, 140, 155))
    rrect(d, c, hx - 16 * s, hy - 22 * s, hx + 16 * s, hy - 6 * s, 6 * s, fill=HAIR, w=3 * s)
    line(d, c, [(hx - 16 * s, hy - 14 * s), (hx + 16 * s, hy - 14 * s)], w=2.5 * s, fill=(50, 50, 58))
    poly(d, c, [(hx + 52 * s, hy - 26 * s), (hx + 96 * s, hy - 22 * s), (hx + 92 * s, hy - 12 * s), (hx + 54 * s, hy - 14 * s)], (70, 70, 80), w=3 * s)


def nico_sleep(d, c, x, y, t=0.0, s=1.0, eyes="closed", head_drop=1.0, face=0, mouth="flat", **kw):
    """Nico sitting on the flour sacks (y = the floor under him; seat .48 m), hands in his lap, dozing."""
    look = kw.pop("look", None)
    ch.person(d, c, x, y - 96 * s * .0, t, style=ch.NICO, s=s, face=face, pose="lap", eyes=eyes, mouth=mouth, look=look,
              sit_knee=34, sit_foot=96, bob=True, **kw)


ACTORS = {"perchta": perchta, "phand": phand, "nico_bowl": nico_bowl, "nico_sink": nico_sink, "nico_sleep": nico_sleep}


def pgrab(d, c, x=360, y=640, t=0.0, s=1.0, k=1.0, grin=1.0, look=0.0, **_):
    """She lunges at the lens: her face fills the frame (k 0..1 coming closer), both long hands curl over the frame's side edges."""
    sc = s * (1.4 + 1.8 * k)
    perchta(d, c, x, y + 30 * sc, t, s=sc / 1.1, mode="head", neck_to=(0, 260), grin=grin, look=look, sniff=.3)
    e = min(1.0, max(0.0, (k - .3) / .7))
    if e <= 0:
        return
    for sx in (-1, 1):  # from the bottom corners, the hands close on the frame's sides, fingers curling in
        hx = 360 + sx * (470 - 140 * e)
        hy = 1000 - 120 * e
        _thick(d, c, [(360 + sx * 560, 1500), (hx + sx * 20, hy + 40)], 64, SKINP)
        long_hand(d, c, hx, hy, 2.3, ang=-90 - sx * 55, curl=.3 + .4 * e, col=SKINP)


ACTORS["pgrab"] = pgrab
