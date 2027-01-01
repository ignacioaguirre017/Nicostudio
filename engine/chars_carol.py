"""'We Won't Go' (ep035): the carolers who don't breathe, Nico's breath, and Mr. Dunn up close.

Actors
  caroler   one of the five carolers. m = "lead" (tall man, top hat, long black coat, songbook) / "bonnet" (woman, red cloak,
            white bonnet) / "muff" (woman, green coat, white fur hat) / "young" (young man, flat cap, plaid scarf) / "dunn" (old
            Mr. Dunn: red plaid hunting jacket, orange knit hat, grey beard, glasses - he went missing a year ago).
            face 0 front / 1 or -1 profile (walking that way) / "rear" (seen from behind). hyaw = real 3D head turn in degrees
            (0 = towards the camera, 90 = to screen right, 180 = back of the head; defaults follow `face`), hpitch (+ = looking up).
            sing 0..1 = the mouth opens in a slow round "oo" (they never breathe out fog), walk = leg cycle, candle 0..1 flame
            (0 = a dead wick, None = no candle), book (the lead's songbook open), s, tint (set by the world light).
            mode "up": seen from straight above while looking up at the camera (faces tipped back, shoulders, hat brims).
            lean 0..1 = bends forward from the hips (leaning in close), arm = "book_up" (holds the open book up at face height).
  puff      Nico's breath: a fog cloud leaves the mouth every `period` s and drifts out / up and fades. dir = 1 right / -1 left,
            k = strength (0 = no fog), ph = phase offset.
  stream    a ribbon of breath pulled from (x, y) to (x2, y2): k 0..1 = how far it has been pulled (starts at the first point).
  dunn_face Mr. Dunn's face filling the frame (first person): inhale 0..1 (mouth stretches open, the head stretches with it),
            exhale 0..1 (a cloud of fog pours out over the lens), grab 0..1 (his hands come up and grip the frame edges), smile.
  nico_lights  Nico (as the normal `nico` actor, all its keys) with a coil of Christmas lights in his hands.
"""
import math
from .draw import OUT, poly, circ, ell, line, rect, rrect, arc, limb, shade, mix, glow, lerp, ease
from . import characters as ch

SKIN = (214, 218, 224)          # their skin: a cold, bloodless grey-white
SKIN_D = (170, 176, 188)
NSKIN = ch.SKIN

M = {
    "lead":   dict(s=1.13, coat=(40, 38, 52), coat_d=(26, 24, 36), long=1.0, legs=(36, 34, 40), shoe=(20, 18, 22),
                   scarf=(150, 30, 42), hat="top", hair=(60, 56, 60)),
    "bonnet": dict(s=0.98, coat=(150, 40, 46), coat_d=(112, 26, 34), long=1.25, legs=(50, 40, 40), shoe=(40, 28, 24),
                   scarf=None, hat="bonnet", hair=(120, 90, 60)),
    "muff":   dict(s=1.0, coat=(48, 82, 66), coat_d=(32, 60, 48), long=1.1, legs=(40, 40, 46), shoe=(30, 24, 22),
                   scarf=(236, 232, 222), hat="fur", hair=(50, 36, 30)),
    "young":  dict(s=1.03, coat=(108, 78, 56), coat_d=(80, 56, 40), long=.75, legs=(60, 56, 60), shoe=(36, 28, 24),
                   scarf=(176, 150, 70), hat="cap", hair=(90, 60, 40)),
    "dunn":   dict(s=.99, coat=(168, 38, 40), coat_d=(40, 22, 24), long=.35, legs=(66, 84, 120), shoe=(96, 66, 40),
                   scarf=None, hat="knit", hair=(196, 196, 200), beard=True, glasses=True, plaid=True),
}


def _t(col, tint):
    if tint is None:
        return col
    return tuple(max(0, min(255, int(a * b))) for a, b in zip(col, tint))


def _rot(px, py, pz, yaw, pitch):
    """A point on the head (x right, y down, z towards the camera) turned by yaw (about the vertical) and pitch."""
    a, b = math.radians(yaw), math.radians(pitch)
    x = px * math.cos(a) + pz * math.sin(a)
    z = -px * math.sin(a) + pz * math.cos(a)
    y = py * math.cos(b) - z * math.sin(b)
    z2 = py * math.sin(b) + z * math.cos(b)
    return x, y, z2


def _head(d, c, hx, hy, s, cfg, yaw, pitch, sing, t, tint, glow_k=0.0, eyes=.55, gape=0.0):
    """A round head that really turns: features are points on the sphere, drawn only on the visible side."""
    r = 58 * s
    tc = lambda col: _t(col, tint)
    skin = tc(SKIN)
    hat = cfg["hat"]
    back = math.cos(math.radians(yaw)) < 0  # the back of the head is towards us
    # hair / bonnet / hat behind the head
    if hat == "bonnet":
        sx = math.sin(math.radians(yaw))
        poly(d, c, [(hx - 74 * s + sx * 20 * s, hy + 40 * s), (hx - 80 * s, hy - 30 * s), (hx, hy - 86 * s), (hx + 80 * s, hy - 30 * s),
                    (hx + 74 * s + sx * 20 * s, hy + 40 * s), (hx + 50 * s, hy + 50 * s), (hx - 50 * s, hy + 50 * s)], tc((238, 234, 224)), w=3.5 * s)
    circ(d, c, hx, hy, r, fill=skin, w=4 * s)
    # the back of the head (hair) is the part behind the plane of the face: a crescent that grows smoothly as it turns away
    cy_ = math.cos(math.radians(yaw))
    if cy_ < .999:
        sg = 1.0 if math.sin(math.radians(yaw)) >= 0 else -1.0
        th = [math.radians(-90 + i * 7.5) for i in range(25)]
        pts = [(hx - sg * r * math.cos(a), hy + r * math.sin(a)) for a in th]
        pts += [(hx - sg * r * cy_ * math.cos(a), hy + r * math.sin(a)) for a in reversed(th)]
        poly(d, c, pts, tc(cfg["hair"]), w=0)
        circ(d, c, hx, hy, r, fill=None, w=4 * s)
    # features
    def P(px, py, pz):
        x, y, z = _rot(px * r, py * r, pz * r, yaw, pitch)
        return hx + x, hy + y, z / r
    vis = lambda z: z > .12
    if not back or math.cos(math.radians(yaw)) > -.35:
        # candle glow from below on the face
        if glow_k > 0:
            glow(d, c, circle=(hx, hy + r * .5, r * .9), col=(255, 200, 120), alpha=.16 * glow_k, blur=r * .4)
        for sx_ in (-1, 1):  # eyes: heavy lids, small dark pupils looking a little up
            ex, ey, ez = P(sx_ * .36, .12, .93)
            if not vis(ez):
                continue
            sq = max(.15, ez)
            rx, ry = 15 * s * sq, 12 * s
            ell(d, c, ex, ey, rx, ry, fill=(236, 238, 242), w=3 * s)
            circ(d, c, ex, ey - 2 * s, 5 * s * sq, fill=OUT, w=0)
            # heavy lid (half closed, never blinks)
            lid = ry * (2 * eyes)
            poly(d, c, [(ex - rx - 2 * s, ey - ry - 3 * s), (ex + rx + 2 * s, ey - ry - 3 * s), (ex + rx + 2 * s, ey - ry + lid),
                        (ex - rx - 2 * s, ey - ry + lid)], tc(SKIN_D), w=0)
            line(d, c, [(ex - rx, ey - ry + lid), (ex + rx, ey - ry + lid)], w=3 * s)
            arc(d, c, ex, ey + 10 * s, 12 * s * sq, 30, 150, w=1.6 * s, fill=tc((150, 150, 166)))  # tired shadows
            if cfg.get("glasses") and ez > .45:
                ell(d, c, ex, ey, 21 * s * sq, 21 * s, fill=None, w=3 * s)
        if cfg.get("glasses"):
            a_, b_ = P(-.16, .12, .98), P(.16, .12, .98)
            if a_[2] > .45 and b_[2] > .45:
                line(d, c, [a_[:2], b_[:2]], w=3 * s)
        nx, ny, nz = P(0, .33, 1.0)
        if vis(nz):
            arc(d, c, nx + 3 * s, ny, 7 * s, 300, 60, w=2.5 * s)
        mx, my, mz = P(0, .62, .8)
        if cfg.get("beard"):
            bx, by, bz = P(0, .7, .72)
            if vis(bz):
                sq = max(.3, bz)
                poly(d, c, [(bx - 50 * s * sq, by - 24 * s), (bx + 50 * s * sq, by - 24 * s), (bx + 38 * s * sq, by + 26 * s),
                            (bx, by + 42 * s), (bx - 38 * s * sq, by + 26 * s)], tc((214, 214, 218)), w=3 * s)
        if vis(mz):
            sq = max(.2, mz)
            o = sing * (.55 + .45 * (.5 + .5 * math.sin(t * 2.6)))  # the round "oo" opens and closes with the tune
            o = max(o, 0.0)
            if gape > .02:  # the mouth stretched open (breathing in): taller than the face should allow
                ell(d, c, mx, my + 6 * s * gape, (8 + 8 * gape) * s * sq, (6 + 26 * gape) * s, fill=(26, 12, 20), w=3 * s)
            elif o > .04:
                ell(d, c, mx, my, (5 + 5 * o) * s * sq, (3 + 12 * o) * s, fill=(34, 20, 26), w=3 * s)
            else:
                line(d, c, [(mx - 9 * s * sq, my), (mx + 9 * s * sq, my)], w=3.5 * s)
    # hat / hair on top (drawn over the head, follows the turn a little)
    sx = math.sin(math.radians(yaw)) * 8 * s
    if hat == "top":
        brim_y = hy - 38 * s
        rrect(d, c, hx - 76 * s, brim_y - 8 * s, hx + 76 * s, brim_y + 8 * s, 6 * s, fill=tc((24, 22, 28)), w=3.5 * s)
        poly(d, c, [(hx - 48 * s + sx, brim_y), (hx + 48 * s + sx, brim_y), (hx + 46 * s + sx, brim_y - 96 * s), (hx - 46 * s + sx, brim_y - 96 * s)],
             tc((28, 26, 32)), w=3.5 * s)
        rect(d, c, hx - 47 * s + sx, brim_y - 24 * s, hx + 47 * s + sx, brim_y - 12 * s, fill=tc((120, 24, 32)), w=2 * s)
    elif hat == "bonnet":
        arc(d, c, hx, hy, 64 * s, 190, 350, w=10 * s, fill=tc((226, 222, 210)))
        for j in range(9):
            a = math.radians(196 + j * 18)
            circ(d, c, hx + math.cos(a) * 70 * s, hy + math.sin(a) * 70 * s, 7 * s, fill=tc((246, 242, 234)), w=1.6 * s)
        if not back:
            poly(d, c, [(hx - 6 * s, hy + 58 * s), (hx + 6 * s, hy + 58 * s), (hx + 14 * s, hy + 90 * s), (hx - 2 * s, hy + 92 * s)], tc((150, 40, 46)), w=2 * s)
    elif hat == "fur":  # a round dark fur hat
        ell(d, c, hx + sx * .5, hy - 44 * s, 66 * s, 44 * s, fill=tc((84, 62, 52)), w=3.5 * s)
        for j in range(11):
            a = math.radians(190 + j * 16)
            circ(d, c, hx + sx * .5 + math.cos(a) * 62 * s, hy - 44 * s + math.sin(a) * 40 * s, 7 * s, fill=tc((98, 74, 62)), w=1.4 * s)
        rrect(d, c, hx - 64 * s, hy - 34 * s, hx + 64 * s, hy - 14 * s, 9 * s, fill=tc((70, 52, 44)), w=3 * s)
    elif hat == "cap":
        poly(d, c, [(hx - 60 * s, hy - 22 * s), (hx - 50 * s, hy - 58 * s), (hx + 20 * s, hy - 66 * s), (hx + 70 * s + sx, hy - 40 * s),
                    (hx + 76 * s + sx, hy - 26 * s)], tc((62, 54, 48)), w=3.5 * s)
    elif hat == "knit":
        poly(d, c, [(hx - 62 * s, hy - 16 * s), (hx - 58 * s, hy - 62 * s), (hx, hy - 80 * s), (hx + 58 * s, hy - 62 * s), (hx + 62 * s, hy - 16 * s)],
             tc((232, 112, 30)), w=3.5 * s)
        rrect(d, c, hx - 64 * s, hy - 34 * s, hx + 64 * s, hy - 12 * s, 8 * s, fill=tc((210, 96, 24)), w=3 * s)
        for j in range(9):
            line(d, c, [(hx - 56 * s + j * 14 * s, hy - 33 * s), (hx - 56 * s + j * 14 * s, hy - 13 * s)], w=1.4 * s, fill=tc((170, 74, 16)))
        circ(d, c, hx, hy - 86 * s, 14 * s, fill=tc((240, 130, 40)), w=3 * s)
    if hat not in ("top", "bonnet", "fur", "cap", "knit") or back:
        pass


def _candle(d, c, x, y, s, flame, t, tint):
    """A white taper through a paper drip guard, held at (x, y) = the hands. flame 0..1 (a steady flame: it never flickers)."""
    if flame is None:
        return
    tc = lambda col: _t(col, tint)
    rect(d, c, x - 5 * s, y - 52 * s, x + 5 * s, y + 18 * s, fill=tc((244, 240, 228)), w=2.4 * s)
    ell(d, c, x, y - 4 * s, 24 * s, 7 * s, fill=tc((236, 228, 206)), w=2.4 * s)
    line(d, c, [(x, y - 52 * s), (x, y - 58 * s)], w=2 * s)
    if flame > 0:
        fy = y - 66 * s
        glow(d, c, circle=(x, fy, 60 * s), col=(255, 190, 110), alpha=.28 * flame, blur=26 * s)
        poly(d, c, [(x, fy - 18 * s * flame), (x + 6 * s, fy), (x, fy + 7 * s), (x - 6 * s, fy)], (255, 214, 110), w=1.6 * s)
        poly(d, c, [(x, fy - 8 * s * flame), (x + 3 * s, fy + 1 * s), (x, fy + 5 * s), (x - 3 * s, fy + 1 * s)], (255, 250, 220), w=0)


def _book(d, c, x, y, s, tint, open_=1.0):
    tc = lambda col: _t(col, tint)
    w = 44 * s
    poly(d, c, [(x - w, y - 24 * s), (x, y - 18 * s), (x + w, y - 24 * s), (x + w, y + 26 * s), (x, y + 32 * s), (x - w, y + 26 * s)], tc((70, 30, 30)), w=3 * s)
    poly(d, c, [(x - w + 4 * s, y - 20 * s), (x, y - 14 * s), (x, y + 26 * s), (x - w + 4 * s, y + 20 * s)], tc((238, 230, 206)), w=2 * s)
    poly(d, c, [(x + w - 4 * s, y - 20 * s), (x, y - 14 * s), (x, y + 26 * s), (x + w - 4 * s, y + 20 * s)], tc((232, 224, 200)), w=2 * s)
    for j in range(4):
        for sx in (-1, 1):
            line(d, c, [(x + sx * 8 * s, y - 8 * s + j * 8 * s), (x + sx * 34 * s, y - 10 * s + j * 8 * s)], w=1.4 * s, fill=tc((120, 110, 100)))


def _legs(d, c, x, y, hip_y, s, cfg, f, walk, t, tint, rear=False):
    tc = lambda col: _t(col, tint)
    leg, shoe = tc(cfg["legs"]), tc(cfg["shoe"])
    if f in (1, -1):  # profile walk: legs swing forward and back
        for side in (-1, 1):
            ph = math.sin(t * 6.0 + (0 if side < 0 else math.pi))
            a = ph * .42 * walk
            fx_ = x + math.sin(a) * 95 * s
            lift = max(0.0, math.cos(t * 6.0 + (0 if side < 0 else math.pi))) * 10 * s * walk
            fy_ = y - lift
            col = shade(leg, .82) if side < 0 else leg
            limb(d, c, (x, hip_y), (fx_, fy_ - 14 * s), 20 * s, col)
            poly(d, c, [(fx_ - 14 * s * f, fy_ - 22 * s), (fx_ + 22 * s * f, fy_ - 20 * s), (fx_ + 26 * s * f, fy_), (fx_ - 16 * s * f, fy_)],
                 shade(shoe, .85) if side < 0 else shoe, w=3 * s)
        return
    for side, ph in ((-1, 1), (1, -1)):  # front / rear: steps up and down in place of swinging
        lift = max(0.0, ph * math.sin(t * 6.0)) * 14 * s * walk
        fy = y - lift
        limb(d, c, (x + side * 14 * s, hip_y), (x + side * 20 * s, fy - 14 * s), 20 * s, leg)
        poly(d, c, [(x + side * 20 * s - 20 * s, fy - 22 * s), (x + side * 20 * s + 20 * s, fy - 22 * s), (x + side * 20 * s + 24 * s, fy),
                    (x + side * 20 * s - 24 * s, fy)], shoe, w=3 * s)


def _plaid(d, c, pts_box, s, tint):
    x0, y0, x1, y1 = pts_box
    for i in range(int((x1 - x0) / (14 * s)) + 1):
        xx = x0 + i * 14 * s
        if i % 2 == 0:
            rect(d, c, xx, y0, min(x1, xx + 6 * s), y1, fill=_t((40, 22, 24), tint), w=0)
    for j in range(int((y1 - y0) / (14 * s)) + 1):
        yy = y0 + j * 14 * s
        if j % 2 == 0:
            rect(d, c, x0, yy, x1, min(y1, yy + 6 * s), fill=_t((60, 24, 28), tint), w=0)


def caroler(d, c, x, y, t=0.0, m="lead", s=1.0, face=0, hyaw=None, hpitch=0.0, sing=1.0, walk=0.0, candle=1.0, book=None,
            tint=None, mode="stand", lean=0.0, arm=None, sway=0.0, eyes=.55, gape=0.0, **kw):
    cfg = M[m]
    s = s * cfg["s"]
    tc = lambda col: _t(col, tint)
    if m == "lead" and book is None:
        book = 1.0
    if mode == "up":
        return _from_above(d, c, x, y, t, m, s, cfg, sing, candle, book, tint)
    x = x + math.sin(t * .5 + len(m)) * sway * 4 * s
    rear = face == "rear"
    f = face if face in (1, -1) else 0
    if hyaw is None:
        hyaw = 180.0 if rear else (70.0 * f)
    hip_y = y - 95 * s
    sh_y = hip_y - 118 * s
    lean_dx = lean * 60 * s * (f if f else 1)
    lean_dy = lean * 30 * s
    _legs(d, c, x, y, hip_y, s, cfg, f, walk, t, tint, rear)
    coat, coat_d = tc(cfg["coat"]), tc(cfg["coat_d"])
    hem = hip_y + 60 * s * cfg["long"]
    sxw = 30 if f else 48  # shoulder half-width (narrow in profile)
    hw = 34 if f else 52   # hem half-width
    shx = x + lean_dx
    shy = sh_y + lean_dy
    body = [(shx - sxw * s, shy), (shx + sxw * s, shy), (x + hw * s + (8 * s * f), hem), (x - hw * s + (8 * s * f), hem)]
    poly(d, c, body, coat, w=3.5 * s)
    if cfg.get("plaid"):
        from PIL import Image, ImageDraw
        img = d._image
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
        ld = ImageDraw.Draw(lay)
        xs = [q[0] for q in body]; ys = [q[1] for q in body]
        _plaid(ld, c, (min(xs), min(ys), max(xs), max(ys)), s, tint)
        m_ = Image.new("L", img.size, 0)
        ImageDraw.Draw(m_).polygon([c.p(*q) for q in body], fill=255)
        from PIL import ImageChops
        a = ImageChops.multiply(lay.split()[3], m_)
        img.paste(lay.convert("RGB"), (0, 0), a)
        poly(d, c, body, None, w=3.5 * s)
    if not rear and not cfg.get("plaid"):
        line(d, c, [(shx + (4 * s if not f else 10 * s * f), shy + 20 * s), (x + (4 * s if not f else 12 * s * f), hem)], w=2.4 * s,
             fill=coat_d, round_caps=False)
        for i in range(4):
            circ(d, c, shx + lerp(0, x - shx, i / 4) + (12 * s if not f else 16 * s * f), shy + 34 * s + i * 30 * s, 3.5 * s, fill=coat_d, w=1.4 * s)
    # head
    hx, hy = shx + (14 * s * f if f else 0), shy - 10 * s - 56 * s
    limb(d, c, (hx, hy + 40 * s), (shx, shy), 10 * s, tc(SKIN))
    if cfg["scarf"]:
        sc = tc(cfg["scarf"])
        rrect(d, c, shx - (sxw - 4) * s, shy - 12 * s, shx + (sxw - 4) * s, shy + 10 * s, 8 * s, fill=sc, w=2.8 * s)
        if not rear:
            poly(d, c, [(shx + 8 * s, shy + 4 * s), (shx + 24 * s, shy + 4 * s), (shx + 28 * s, shy + 70 * s), (shx + 12 * s, shy + 70 * s)], sc, w=2.8 * s)
    gk = (candle or 0) if not rear else 0.0
    _head(d, c, hx, hy, s, cfg, hyaw, hpitch, sing, t, tint, glow_k=gk, eyes=eyes, gape=gape)
    # arms + what they hold: hands together at the chest (a candle) or the songbook held open
    if arm == "book_up":
        hands = [(shx - 40 * s, shy - 10 * s), (shx + 40 * s, shy - 10 * s)]
    elif rear:
        hands = [(shx - 40 * s, shy + 70 * s), (shx + 40 * s, shy + 70 * s)]
    elif f:
        hands = [(shx + 44 * s * f, shy + 62 * s), (shx + 52 * s * f, shy + 66 * s)]
    else:
        hands = [(shx - 16 * s, shy + 74 * s), (shx + 16 * s, shy + 74 * s)]
    if not rear:
        if book and m == "lead" or arm == "book_up":
            bx, by = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2 - 10 * s
        cx_, cy_ = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2
    shl, shr = (shx - (sxw - 2) * s, shy + 12 * s), (shx + (sxw - 2) * s, shy + 12 * s)
    if f:  # profile: the far arm first, the near arm after
        shl = shr = (shx + 4 * s * f, shy + 14 * s)
    if rear:  # seen from behind: the candle is hidden by the body, only its glow shows round the sides
        if candle:
            glow(d, c, circle=(shx, shy + 40 * s, 80 * s), col=(255, 190, 110), alpha=.22 * candle, blur=30 * s)
        limb(d, c, shl, hands[0], 20 * s, shade(coat, .9))
        limb(d, c, shr, hands[1], 20 * s, shade(coat, .9))
        return dict(head=(hx, hy), hands=hands)
    limb(d, c, shl, hands[0], 20 * s, shade(coat, .88))
    if (book and m == "lead") or arm == "book_up":
        _book(d, c, bx, by, s, tint)
    elif candle is not None:
        _candle(d, c, cx_, cy_, s, candle, t, tint)
    limb(d, c, shr, hands[1], 20 * s, coat)
    for hxx, hyy in hands:  # gloved / bare hands gripping it (over the candle stem / the book edges)
        circ(d, c, hxx, hyy, 11 * s, fill=tc(SKIN) if m in ("dunn", "young") else tc((40, 36, 40)), w=3 * s)
    return dict(head=(hx, hy), hands=hands)


def _from_above(d, c, x, y, t, m, s, cfg, sing, candle, book, tint):
    """Straight down on a caroler who looks straight up: shoulders, the face tipped back, the candle at the chest.
    (x, y) = the point under the head."""
    tc = lambda col: _t(col, tint)
    coat = tc(cfg["coat"])
    ell(d, c, x, y + 46 * s, 74 * s, 52 * s, fill=coat, w=3.5 * s)   # shoulders
    if cfg["scarf"]:
        ell(d, c, x, y + 20 * s, 44 * s, 26 * s, fill=tc(cfg["scarf"]), w=3 * s)
    # what they hold, in front of the chest (towards +y on screen = towards the house)
    cx_, cy_ = x, y + 92 * s
    for sx in (-1, 1):
        limb(d, c, (x + sx * 50 * s, y + 50 * s), (cx_ + sx * 14 * s, cy_), 20 * s, shade(coat, .9))
    if book:
        _book(d, c, cx_, cy_ + 8 * s, s, tint)
    elif candle is not None:
        glow(d, c, circle=(cx_, cy_, 70 * s), col=(255, 190, 110), alpha=.3 * (candle or 0), blur=30 * s)
        ell(d, c, cx_, cy_, 24 * s, 24 * s, fill=tc((236, 228, 206)), w=2.4 * s)
        circ(d, c, cx_, cy_, 6 * s, fill=tc((244, 240, 228)), w=2 * s)
        if candle:
            poly(d, c, [(cx_, cy_ - 14 * s), (cx_ + 7 * s, cy_), (cx_, cy_ + 7 * s), (cx_ - 7 * s, cy_)], (255, 222, 120), w=1.6 * s)
    for sx in (-1, 1):
        circ(d, c, cx_ + sx * 14 * s, cy_, 11 * s, fill=tc(SKIN) if m in ("dunn", "young") else tc((40, 36, 40)), w=3 * s)
    # the head, face up (the top hat / bonnet brim is a ring behind it)
    if cfg["hat"] == "top":
        ell(d, c, x, y - 18 * s, 80 * s, 70 * s, fill=tc((24, 22, 28)), w=3.5 * s)
    elif cfg["hat"] == "bonnet":
        ell(d, c, x, y - 12 * s, 78 * s, 72 * s, fill=tc((238, 234, 224)), w=3.5 * s)
    elif cfg["hat"] == "fur":
        ell(d, c, x, y - 16 * s, 70 * s, 64 * s, fill=tc((84, 62, 52)), w=3.5 * s)
    elif cfg["hat"] == "knit":
        ell(d, c, x, y - 16 * s, 66 * s, 62 * s, fill=tc((232, 112, 30)), w=3.5 * s)
    elif cfg["hat"] == "cap":
        ell(d, c, x, y - 14 * s, 64 * s, 60 * s, fill=tc((62, 54, 48)), w=3.5 * s)
    _head(d, c, x, y, s, dict(cfg, hat=None), 0.0, 0.0, sing, t, tint, glow_k=(candle or 0), eyes=.35)


# ------------------------------------------------------------------ breath
def _cloud(d, c, x, y, r, a, col=(236, 240, 248)):
    if a <= 0.01 or r <= 0.5:
        return
    for i, (dx, dy, k) in enumerate(((0, 0, 1.0), (-.55, .15, .7), (.55, .1, .75), (.15, -.45, .65))):
        glow(d, c, circle=(x + dx * r, y + dy * r, r * k), col=col, alpha=a * (.55 if i else .7), blur=r * .35)


def puff(d, c, x, y, t=0.0, s=1.0, dir=1, k=1.0, period=3.0, ph=0.0, rise=1.0, vx=None, vy=None, **kw):
    """Breath fog: each exhale leaves the mouth at (x, y), drifts `dir`-wards and up, grows and fades."""
    if k <= 0:
        return
    for n in range(2):  # the current exhale and the fading previous one
        u = ((t + ph) / period) % 1.0 + n
        if u > 1.6:
            continue
        if u < .08:
            continue
        g = (u - .08) / 1.5
        r = (14 + 60 * g) * s
        if vx is not None:  # drift along a given screen direction (away from the camera: up the frame)
            e_ = ease(min(1.0, g * 1.3))
            xx, yy = x + vx * 130 * e_ * s, y + vy * 130 * e_ * s
        else:
            xx = x + dir * (18 + 120 * ease(min(1.0, g * 1.3))) * s
            yy = y - (4 + 40 * g * rise) * s
        a = .85 * k * max(0.0, 1 - g) ** 1.2 * min(1.0, (u - .08) / .06)
        _cloud(d, c, xx, yy, r, a)


def stream(d, c, x, y, t=0.0, s=1.0, x2=0.0, y2=0.0, k=1.0, width=1.0, bend=-40.0, **kw):
    """A ribbon of breath being pulled out of one mouth (x, y) into another (x2, y2): k 0..1 = how far it reaches."""
    if k <= 0:
        return
    n = 26
    for i in range(n):
        u = i / (n - 1)
        if u > k:
            break
        flow = (u * 3 - t * 1.6) % 1.0  # lumps travel along it towards the far mouth
        px = lerp(x, x2, u)
        py = lerp(y, y2, u) + math.sin(u * math.pi) * bend * s + math.sin(u * 9 + t * 5) * 5 * s
        r = (10 + 16 * math.sin(u * math.pi) + 8 * flow) * s * width
        a = .42 * (1 - .4 * u) * min(1.0, (k - u) / .08 + .2)
        _cloud(d, c, px, py, r, a)


# ------------------------------------------------------------------ Mr. Dunn up close (the last shot)
def dunn_face(d, c, x=360, y=620, t=0.0, s=1.0, inhale=0.0, exhale=0.0, grab=0.0, smile=0.0, tilt=0.0, lensfrost=0.0, **kw):
    """Mr. Dunn's face right in front of the lens. inhale = the tall dark "O" of the breath he took; smile = it turns into a smile
    far too wide for his face (the whole head stretches sideways and down with it); exhale = the stolen breath pours out of it
    as fog round the bottom of the frame (his eyes stay visible above it); grab = both hands come up and grip the lens edges."""
    cfg = M["dunn"]
    S = s * 3.4
    r = 58 * S
    sw = 1.0 + .16 * smile              # the head widens with the smile ...
    st = 1.0 + .3 * inhale + .18 * smile  # ... and stretches down with the open mouth
    hx, hy = x, y
    skin, skin_d = (204, 212, 222), (160, 170, 186)
    # neck, then the plaid shoulders (wider than the frame) with the collar round the neck
    sh_y = hy + r * st * .82 + 40 * s
    limb(d, c, (hx, hy + r * st * .6), (hx, sh_y + 40 * s), r * .8, skin_d)
    sp = [(hx - 330 * s, sh_y + 20 * s), (hx + 330 * s, sh_y + 20 * s), (hx + 900 * s, sh_y + 260 * s), (hx + 900 * s, 1500), (hx - 900 * s, 1500), (hx - 900 * s, sh_y + 260 * s)]
    poly(d, c, sp, cfg["coat"], w=5)
    from PIL import Image as _I, ImageDraw as _D, ImageChops as _C
    img = d._image
    lay = _I.new("L", img.size, 0)
    ld = _D.Draw(lay)
    for i in range(30):
        xx = hx - 900 * s + i * 68 * s
        ld.rectangle([*c.p(xx, sh_y), *c.p(xx + 24 * s, 1500)], fill=255)
    for j in range(14):
        yy = sh_y + j * 68 * s
        ld.rectangle([*c.p(hx - 900 * s, yy), *c.p(hx + 900 * s, yy + 24 * s)], fill=255)
    m_ = _I.new("L", img.size, 0)
    _D.Draw(m_).polygon([c.p(*q) for q in sp], fill=255)
    img.paste((58, 20, 24), (0, 0), _C.multiply(lay, m_))
    poly(d, c, sp, None, w=5)
    for sx in (-1, 1):  # the collar flaps
        poly(d, c, [(hx, sh_y + 110 * s), (hx + sx * 150 * s, sh_y + 10 * s), (hx + sx * 250 * s, sh_y + 40 * s), (hx + sx * 60 * s, sh_y + 170 * s)], shade(cfg["coat"], .85), w=5)
    ell(d, c, hx, hy, r * sw, r * st, fill=skin, w=6)
    # frost in the grey beard, the beard hangs from the jaw
    poly(d, c, [(hx - r * .86 * sw, hy + r * .2), (hx + r * .86 * sw, hy + r * .2), (hx + r * .72 * sw, hy + r * st * .82), (hx, hy + r * st * 1.1),
                (hx - r * .72 * sw, hy + r * st * .82)], (220, 224, 232), w=5)
    for j in range(14):
        a = j / 13.0
        bx = hx + (a - .5) * r * 1.4 * sw
        line(d, c, [(bx, hy + r * .3), (bx + (a - .5) * 20 * s, hy + r * st * (.78 + .25 * (1 - abs(a - .5) * 2)))], w=2, fill=(170, 178, 192))
    # knit hat
    poly(d, c, [(hx - r * 1.08 * sw, hy - r * .3), (hx - r * 1.0 * sw, hy - r * 1.05), (hx, hy - r * 1.34), (hx + r * 1.0 * sw, hy - r * 1.05),
                (hx + r * 1.08 * sw, hy - r * .3)], (214, 100, 28), w=5)
    rrect(d, c, hx - r * 1.1 * sw, hy - r * .58, hx + r * 1.1 * sw, hy - r * .22, 14, fill=(190, 86, 22), w=5)
    for j in range(15):
        xx = hx - r * .98 * sw + j * r * .14 * sw
        line(d, c, [(xx, hy - r * .56), (xx, hy - r * .24)], w=2.2, fill=(150, 64, 14))
    # eyes: no lids any more, wide and wet, tiny pupils fixed on us; frost creeping over the glasses
    for sx in (-1, 1):
        ex, ey = hx + sx * r * .4 * sw, hy - r * .02
        ell(d, c, ex, ey, r * .22, r * .19, fill=(244, 244, 246), w=5)
        arc(d, c, ex, ey, r * .2, 200, 340, w=3, fill=(200, 120, 130))
        circ(d, c, ex - sx * 3, ey, r * .04, fill=OUT, w=0)
        circ(d, c, ex, ey, r * .31, fill=None, w=6)
        arc(d, c, ex, ey, r * .27, 110, 250, w=5, fill=(236, 242, 252))
    line(d, c, [(hx - r * .1 * sw, hy - r * .02), (hx + r * .1 * sw, hy - r * .02)], w=5)
    arc(d, c, hx + 8, hy + r * .26, r * .11, 300, 60, w=4)
    # mouth: the tall "O" of the inhale, then a thin smile that runs almost ear to ear with a row of small grey teeth
    my = hy + r * (.56 + .16 * inhale) * st
    if inhale > .05:
        ell(d, c, hx, my, r * (.14 + .06 * inhale), r * (.08 + .34 * inhale), fill=(26, 12, 20), w=5)
    if smile > .02:
        mw = r * (.2 + .72 * smile) * sw
        lift = r * .3 * smile
        h_ = r * (.05 + .12 * smile)
        top = [(hx - mw, my - lift), (hx - mw * .5, my - h_ * .3), (hx, my - h_ * .2), (hx + mw * .5, my - h_ * .3), (hx + mw, my - lift)]
        bot = [(hx + mw, my - lift), (hx + mw * .55, my + h_), (hx, my + h_ * 1.25), (hx - mw * .55, my + h_), (hx - mw, my - lift)]
        poly(d, c, top + bot[1:-1], (26, 12, 20), w=5)
        n = 12
        for j in range(n):  # a row of ordinary, slightly yellowed teeth, far too many showing
            u0, u1 = j / n, (j + 1) / n
            xa, xb = hx - mw * .82 + u0 * mw * 1.64, hx - mw * .82 + u1 * mw * 1.64
            um = (u0 + u1) / 2
            ty = my - h_ * .2 - lift * (abs(um - .5) * 2) ** 2 * .9
            poly(d, c, [(xa, ty), (xb, ty), (xb, ty + h_ * .5), (xa, ty + h_ * .5)], (222, 216, 194), w=1.6)

    # the stolen breath pours out of the smile and rolls down and out over the bottom of the frame
    if exhale > 0:
        for i in range(10):
            u = min(1.0, exhale * 1.25 - i * .05)
            if u <= 0:
                continue
            side = (i - 4.5) / 4.5
            rr = (50 + 190 * u) * s
            px = hx + side * (40 + 330 * u) * s
            py = my + (90 + 300 * u) * s * (1 - .2 * abs(side))
            _cloud(d, c, px, py, rr, .42 * min(1.0, u * 2.2))
    _lens_frost(d, c, lensfrost)
    # his hands come up at both sides of the lens and grip it: palms towards us, long fingers up the edges, thumbs in
    if grab > 0:
        k = ease(grab)
        for sx in (-1, 1):
            gx = lerp(360 + sx * 520, 360 + sx * 285, k)
            gy = lerp(1560, 1040, k)
            limb(d, c, (gx + sx * 50, 1560), (gx + sx * 10, gy + 80 * s), 100 * s, cfg["coat"])
            fingers = []
            for j in range(4):
                bx_ = gx + sx * (-42 + j * 30) * s
                L_ = (175 - abs(j - 1.6) * 26) * s
                top = (bx_ + sx * 22 * s, gy - 60 * s - L_)
                fingers.append(((bx_, gy - 50 * s), top))
            for (b_, tp) in fingers:
                line(d, c, [b_, tp], w=30 * s + 6, fill=OUT)
            ell(d, c, gx, gy, 88 * s, 100 * s, fill=skin, w=5)
            for (b_, tp) in fingers:
                line(d, c, [b_, tp], w=30 * s, fill=skin)
                for kk in (.42, .72):
                    kx, ky = lerp(b_[0], tp[0], kk), lerp(b_[1], tp[1], kk)
                    line(d, c, [(kx - 11 * s, ky), (kx + 11 * s, ky)], w=2.2, fill=skin_d)
                ell(d, c, tp[0], tp[1] + 6 * s, 9 * s, 11 * s, fill=(236, 240, 246), w=1.6)
            arc(d, c, gx, gy + 10 * s, 50 * s, 200, 340, w=2.4, fill=skin_d)
            tx, ty = gx - sx * 110 * s, gy - 60 * s   # thumb
            line(d, c, [(gx - sx * 40 * s, gy), (tx, ty)], w=36 * s + 6, fill=OUT)
            line(d, c, [(gx - sx * 40 * s, gy), (tx, ty)], w=36 * s, fill=skin)
            ell(d, c, tx - sx * 2 * s, ty, 12 * s, 10 * s, fill=(236, 240, 246), w=1.6)


def _lens_frost(d, c, k):
    """Frost growing over the lens from every edge (Nico freezing): a white rim that closes in, feathered crystals."""
    if k <= 0:
        return
    from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
    img = d._image
    m = _I.new("L", img.size, 0)
    md = _D.Draw(m)
    md.rectangle([0, 0, img.size[0], img.size[1]], fill=int(235 * min(1.0, k * 1.5)))
    rx, ry = 380 * (1 - .62 * k), 640 * (1 - .58 * k)
    md.ellipse([*c.p(360 - rx, 620 - ry), *c.p(360 + rx, 620 + ry)], fill=0)
    m = m.filter(_F.GaussianBlur(c.s(30)))
    img.paste((226, 236, 250), (0, 0), m)
    import math as _m
    for j in range(int(60 * k)):
        a = j * 2.399
        r0 = 700
        r1 = r0 - (200 + 260 * ((j * 37 % 11) / 11)) * k
        x0_, y0_ = 360 + _m.cos(a) * r0 * .6, 620 + _m.sin(a) * r0
        x1_, y1_ = 360 + _m.cos(a) * r1 * .6, 620 + _m.sin(a) * r1
        line(d, c, [(x0_, y0_), (x1_, y1_)], w=2.0, fill=(244, 248, 255))
        for f_ in (.5, .75):
            mx, my = lerp(x0_, x1_, f_), lerp(y0_, y1_, f_)
            dx, dy = (x1_ - x0_) * .15, (y1_ - y0_) * .15
            line(d, c, [(mx, my), (mx - dy + dx, my + dx + dy)], w=1.4, fill=(240, 246, 255))
            line(d, c, [(mx, my), (mx + dy + dx, my - dx + dy)], w=1.4, fill=(240, 246, 255))


def _coil(d, c, x, y, s, t):
    """A coil of old Christmas lights held in the hands: green wire loops with coloured bulbs."""
    cols = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))
    for j in range(3):
        rx, ry = (44 - j * 6) * s, (26 - j * 3) * s
        cy = y + (10 + j * 6) * s
        pts = [(x + math.cos(a) * rx, cy + math.sin(a) * ry) for a in [i * math.pi / 12 for i in range(25)]]
        line(d, c, pts, w=3 * s, fill=(30, 60, 36))
        for i in range(6):
            a = i * math.pi / 3 + j
            bx, by = x + math.cos(a) * rx, cy + math.sin(a) * ry
            ell(d, c, bx, by, 4 * s, 6 * s, fill=cols[(i + j) % 4], w=1.4 * s)
    # a strand hanging from the coil down past the hand
    line(d, c, [(x + 30 * s, y + 30 * s), (x + 36 * s, y + 70 * s), (x + 26 * s, y + 110 * s)], w=3 * s, fill=(30, 60, 36))
    for i, q in enumerate(((x + 36 * s, y + 66 * s), (x + 28 * s, y + 104 * s))):
        ell(d, c, q[0], q[1], 4 * s, 6 * s, fill=cols[i], w=1.4 * s)


def nico_lights(d, c, x, y, t=0.0, **kw):
    """Nico holding a coil of Christmas lights in both hands in front of him (hands drawn over the wire)."""
    s = kw.get("s", 1.0)
    kw = dict(kw)
    kw.setdefault("pose", "box")
    r = ch.nico(d, c, x, y, t, **kw)
    (ax, ay), (bx, by) = r["hands"]
    _coil(d, c, (ax + bx) / 2, (ay + by) / 2 - 6 * s, s, t)
    for hx_, hy_ in r["hands"]:
        circ(d, c, hx_, hy_ + 4 * s, 11 * s, fill=NSKIN, w=3 * s)
    return r


def nico_c(d, c, x, y, t=0.0, hl=None, hr=None, **kw):
    """The normal Nico, but hands can be placed (hl / hr offsets from his feet in his scale, e.g. from hr_at / hl_at)."""
    s = kw.get("s", 1.0)
    if hl is not None or hr is not None:
        f = kw.get("face", 1) or 1
        back, front = ch.POSES.get(kw.get("pose", "idle"), ch.POSES["idle"])
        sh_y = y - 210 * s + 14 * s
        dl = (x - 44 * s + (back[0] if f > 0 else -front[0]) * s, sh_y + (back[1] if f > 0 else front[1]) * s)
        dr = (x + 44 * s + (front[0] if f > 0 else -back[0]) * s, sh_y + (front[1] if f > 0 else back[1]) * s)
        L = (x + hl[0] * s, y + hl[1] * s) if hl is not None else dl
        R = (x + hr[0] * s, y + hr[1] * s) if hr is not None else dr
        kw["hands"] = [L, R]
    return ch.nico(d, c, x, y, t, **kw)


ACTORS = {"nico_c": nico_c, "caroler": caroler, "puff": puff, "stream": stream, "dunn_face": dunn_face, "nico_lights": nico_lights}
