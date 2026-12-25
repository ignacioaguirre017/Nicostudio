"""'Merry Christmas from the Hollises' (ep026): Grandma's old house on Holly Lane, the night after Christmas.

Set `gran` (one 3D world, metres, y up). The living room: x -2.8..2.8, z 0..5 (z = 0 is the front wall, the street is towards
  -z), floor 0, ceiling CEIL 2.5. Front wall: the front door (x -1.95..-1.05, with peephole, deadbolt and mail slot) and the
  window with lace curtains (x 0.3..2.1, y .85..2.05). Back wall: fireplace + mantel with Christmas cards. Left wall: the
  closet (x -3.5..-2.8, z 2.9..3.8, shelf with the HOLLIS shoebox). Tree in the back-left corner, armchair, table lamp, rug.
  Outside: porch, shovelled path, snowy yard (no footprints), picket fence at z -9, street, houses across it, and next door
  (x < -4.5) the empty lot with the lone chimney of the house that is not there any more.
  The camera can be anywhere: in the room (the yard shows through the window), in the closet (closet 1 door 0..1), in the
  yard looking at the house (the lit room shows through the window), at the peephole (shot 'peephole').
  kw: ex ey ez / tx ty tz (or pitch, yaw) / F, lamp 0..1, tree 0..1, porch 0..1 (porch light), closet 0..1 (door open),
  mail = {"k"} (a card pushed through the slot that falls on the floor; its face is the card spec "card"),
  card = {...} the card face (see card_img), bolt 0..1 (deadbolt turned), flap 0..1.
Set `hcard`: one card filling the frame, lying on the floor / doormat / in the shoebox lid. kw card = {...}, surface
  "floor" | "mat" | "lid", light "night" | "morning", back = text (the back of the card, Grandma's handwriting), lid = text,
  rot (degrees), y (centre).
Set `hcards`: overhead, the cards from the shoebox laid out on the rug by year (the camera pans along them).
"""
import math, os
from PIL import Image, ImageDraw, ImageFont
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, arc, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import chars_gran as cg
from . import props

CEIL = 2.5
RX0, RX1, RZ1 = -2.8, 2.8, 5.0
DOOR = (-1.95, -1.05, 2.05)
WIN = (0.3, 2.1, .85, 2.05)
CLO = (-3.5, 2.9, 3.8)            # closet back x, z0, z1
TREEP = (-2.05, 4.3)
CHAIR = (2.0, 3.3)
HBOX = (-3.08, -2.84, 3.06, 3.36)   # the HOLLIS shoebox on the closet shelf (x0, x1, z0, z1)
WALL_A = (196, 160, 150)
WALL_B = (214, 186, 172)
WAINS = (150, 108, 84)
FLOORC = (128, 90, 60)
CEILC = (214, 206, 192)
SNOW = (214, 222, 240)
FAIRY = ((255, 90, 70), (255, 200, 80), (90, 200, 120), (90, 150, 255))
FONT_HAND = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def gcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 1.0))
    pitch, yaw = _look(e, (kw.get("tx", 0.0), kw.get("ty", 1.2), kw.get("tz", 4.0)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 560))


def light_in(kw):
    lamp, tr = kw.get("lamp", 1.0), kw.get("tree", 1.0)
    amb = (.2 + .22 * lamp, .2 + .17 * lamp, .28 + .1 * lamp)
    return Lamps(amb, [(2.35, 1.2, 4.35, .75 * lamp, (1.15, .9, .62), 2.4), (TREEP[0], 1.2, TREEP[1], .32 * tr, (1.0, .85, .7), 1.6),
                       (0.0, 1.5, 2.5, .2 * lamp, (1.0, .92, .8), 3.5),
                       (1.2, 1.4, -0.2, .7 * kw.get("porch", 0.0), (1.1, .95, .7), 2.0)])


def light_out(kw):
    po = kw.get("porch", 0.0)
    return Lamps((.42, .46, .62), [(-0.65, 2.1, -0.25, 1.0 * po, (1.25, 1.0, .7), 3.4), (4.0, 4.0, -9.8, .5, (1.2, .9, .6), 4.0),
                                   (1.2, 1.4, 0.3, .3 * kw.get("lamp", 1.0), (1.2, .95, .65), 2.4)])


def actor_light(kw):
    Li, Lo = light_in(kw), light_out(kw)
    return lambda x, y, z: (Li if z > 0 and x > RX0 - .8 else Lo).mul(x, y, z)


def _glowpt(P, d, c, q, col, k, r=.03, halo=3.2):
    if P.depth(*q) < .15 or k <= 0:
        return
    sx, sy = P.p(*q)
    rr = max(1.4, P.F * r / P.depth(*q))
    glow(d, c, circle=(sx, sy, rr * halo), col=col, alpha=.35 * k, blur=rr * 1.2)
    circ(d, c, sx, sy, rr, fill=mix((60, 60, 60), col, max(.3, k)), w=1.0)


def _hull(pts):
    pts = sorted(set((round(p[0], 2), round(p[1], 2)) for p in pts))
    if len(pts) < 3:
        return pts
    def cr(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cr(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cr(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


# ------------------------------------------------------------------ the card (a picture used everywhere)
_CARD = {}


def hand_text(img, text, box, color=(30, 40, 110), px=40, shear=.22, rot=0.0, spacing=1.25):
    """Handwritten-looking text (serif, slanted) wrapped into box (pixel coords) of img."""
    x0, y0, x1, y1 = [int(v) for v in box]
    bw, bh = max(4, x1 - x0), max(4, y1 - y0)
    try:
        fnt_path = FONT_HAND if os.path.exists(FONT_HAND) else props.FONT_REG
    except Exception:
        fnt_path = props.FONT_REG
    size = px
    while True:
        f = ImageFont.truetype(fnt_path, max(6, int(size)))
        lay = Image.new("L", (bw, bh))
        dd = ImageDraw.Draw(lay)
        lines, cur = [], ""
        for para in text.split("\n"):
            cur = ""
            for wd in para.split():
                tr = (cur + " " + wd).strip()
                if dd.textlength(tr, font=f) <= bw * .92 or not cur:
                    cur = tr
                else:
                    lines.append(cur)
                    cur = wd
            lines.append(cur)
        if (len(lines) * size * spacing <= bh and all(dd.textlength(l, font=f) <= bw * .96 for l in lines)) or size < 8:
            break
        size *= .9
    y = (bh - len(lines) * size * spacing) / 2
    for ln in lines:
        dd.text(((bw - dd.textlength(ln, font=f)) / 2, y), ln, font=f, fill=255)
        y += size * spacing
    lay = lay.transform(lay.size, Image.AFFINE, (1, shear, -shear * bh / 2, 0, 1, 0), resample=Image.BICUBIC)
    if rot:
        lay = lay.rotate(rot, resample=Image.BICUBIC)
    img.paste(Image.new("RGB", lay.size, color), (x0, y0), lay)


def card_img(spec, pw=520, t=0.0):
    """The card as an RGB picture pw pixels wide (portrait 520 x 760 logical): white border, the photo, the greeting.
    spec: year, extra (number of added people), nico None | "scared" | "smile", nico_look, nico_look_y, fam_look,
    fam_look_y, cam_k, back (text: the back of the card instead), arm, age (yellowing 0..1)."""
    key = (pw, tuple(sorted((k, v if not isinstance(v, list) else tuple(v)) for k, v in spec.items())))
    if key in _CARD:
        return _CARD[key]
    if len(_CARD) > 60:
        _CARD.clear()
    z = pw / 520.0
    ph = int(round(760 * z))
    img = Image.new("RGB", (pw, ph), (0, 0, 0))
    d = ImageDraw.Draw(img)
    c = Cam(zoom=z, cx=360 / z, cy=640 / z, ss=1)
    age = spec.get("age", .3)
    paper = mix((250, 248, 240), (232, 220, 190), age)
    rect(d, c, 0, 0, 520, 760, fill=paper, w=0)
    if spec.get("back"):
        for i in range(9):
            line(d, c, [(40, 150 + i * 62), (480, 150 + i * 62)], w=1.2, fill=mix(paper, (180, 170, 150), .5), round_caps=False)
        props.fit_text(d, c, "HOLLIS  \u00b7  HOLLY LANE", 60, 40, 460, 90, color=mix(paper, (120, 110, 100), .7), max_px=24, bold=False)
        hand_text(img, spec["back"], (50 * z, 130 * z, 470 * z, 640 * z), color=(36, 46, 120), px=int(54 * z))
        return img
    cg.draw_photo(d, c, 30, 30, 490, 560, t=t, n_extra=spec.get("extra", 0), nico=spec.get("nico"),
                  nico_look=spec.get("nico_look", 0.0), nico_look_y=spec.get("nico_look_y", 0.0), fam_look=spec.get("fam_look", 0.0),
                  fam_look_y=spec.get("fam_look_y", 0.0), cam_k=spec.get("cam_k", 0.0), arm=spec.get("arm", 1.0),
                  fade=spec.get("fade", .3), extra_look=spec.get("extra_look", 0.0))
    rect(d, c, 30, 30, 490, 560, fill=None, outline=mix(paper, (120, 100, 80), .5), w=2)
    hand_text(img, "Merry Christmas", (40 * z, 575 * z, 480 * z, 650 * z), color=(160, 36, 40), px=int(54 * z), shear=.18)
    hand_text(img, "from the Hollises", (40 * z, 645 * z, 480 * z, 705 * z), color=(40, 100, 60), px=int(40 * z), shear=.18)
    props.fit_text(d, c, str(spec.get("year", 1987)), 380, 712, 500, 750, color=mix(paper, (110, 100, 90), .8), max_px=24, bold=False)
    for i in range(6):  # holly in the corner
        a = i * 1.05
        ell(d, c, 60 + math.cos(a) * 14, 712 + math.sin(a) * 10, 12, 6, fill=(50, 120, 70), w=1.4)
    for dx, dy in ((0, 0), (8, 6), (-6, 7)):
        circ(d, c, 60 + dx, 712 + dy, 5, fill=(200, 40, 40), w=1.2)
    _CARD[key] = img
    return img


def paste_card(d, c, spec, cx, cy, wdt, rot=0.0, t=0.0, shadow=.35):
    """Draw the card centred at (cx, cy) logical, wdt logical wide, rotated rot degrees (screen plane, through camera c)."""
    from .sets_cinema import _warp_paste
    hgt = wdt * 760 / 520
    a = math.radians(rot)
    ca, sa = math.cos(a), math.sin(a)
    def P(u, v):
        return (cx + u * ca - v * sa, cy + u * sa + v * ca)
    corners = [P(-wdt / 2, -hgt / 2), P(wdt / 2, -hgt / 2), P(wdt / 2, hgt / 2), P(-wdt / 2, hgt / 2)]
    if shadow > 0:
        glow(d, c, [(x + 10, y + 14) for x, y in corners], col=(0, 0, 0), alpha=shadow, blur=10)
    pw = int(max(80, min(1100, c.s(wdt) * 1.1)))
    img = card_img(spec, pw, t)
    _warp_paste(d._image, img, [c.p(*q) for q in corners])
    poly(d, c, corners, None, w=1.4)


# ------------------------------------------------------------------ outside
def _sky(P, d, c, t):
    rect(d, c, -900, -900, W + 900, H + 900, fill=(22, 26, 52), w=0)
    for i in range(70):
        a = _h(i, 1) * 2 * math.pi
        el = .12 + _h(i, 2) * .9
        q = (P.pos[0] + math.cos(a) * 80, P.pos[1] + el * 60, P.pos[2] + math.sin(a) * 80)
        if P.depth(*q) > 1:
            circ(d, c, *P.p(*q), 1.2 + _h(i, 3), fill=(220, 224, 240), w=0)


def _house_box(P, d, c, L, x0, x1, z0, z1, hgt, col, roofc, lights=True, wins=2, face=1):
    """A neighbour's house (simple box + gable roof), its front facing -z at z0."""
    _box(P, d, c, L, x0, 0, z0, x1, hgt, z1, col, w=1.4)
    mx = (x0 + x1) / 2
    ridge = hgt + (x1 - x0) * .35
    for zz in (z0, z1):
        _q(P, d, c, L, [(x0 - .2, hgt, zz), (x1 + .2, hgt, zz), (mx, ridge, zz)], shade(col, .95), w=1.4)
    _q(P, d, c, L, [(x0 - .2, hgt, z0 - .2), (mx, ridge, z0 - .2), (mx, ridge, z1 + .2), (x0 - .2, hgt, z1 + .2)], roofc, w=1.4)
    _q(P, d, c, L, [(x1 + .2, hgt, z0 - .2), (mx, ridge, z0 - .2), (mx, ridge, z1 + .2), (x1 + .2, hgt, z1 + .2)], shade(roofc, .9), w=1.4)
    for i in range(wins):
        wx = x0 + (x1 - x0) * (i + .5) / wins
        q = [(wx - .5, 1.0, z0 - .01), (wx + .5, 1.0, z0 - .01), (wx + .5, 2.0, z0 - .01), (wx - .5, 2.0, z0 - .01)]
        _q(P, d, c, None, q, (255, 210, 140) if _h(int(wx * 3), 4) > .3 else (40, 44, 60), w=1.2)
    if lights:
        for j in range(16):
            q = (x0 + (x1 - x0) * j / 15, hgt - .05, z0 - .22)
            if P.depth(*q) > .5:
                circ(d, c, *P.p(*q), max(1.3, P.F * .05 / P.depth(*q)), fill=FAIRY[j % 4], w=0)


def _pine(P, d, c, L, x, z, hgt):
    dep = P.depth(x, hgt / 2, z)
    if dep < .5:
        return
    for i in range(4):
        yb = hgt * (.15 + i * .2)
        rb = hgt * (.32 - i * .06)
        base = [P.p(x + math.cos(a) * rb, yb, z + math.sin(a) * rb) for a in [j * math.pi / 8 for j in range(16)]]
        poly(d, c, _hull(base + [P.p(x, yb + hgt * .32, z)]), L.tone((34, 70, 56), x, yb, z), w=1.4)
        poly(d, c, _hull([P.p(x + math.cos(a) * rb * .6, yb + hgt * .2, z + math.sin(a) * rb * .6) for a in [j * math.pi / 8 for j in range(16)]]
                         + [P.p(x, yb + hgt * .32, z)]), L.tone((230, 236, 248), x, yb, z), w=0)


def _chimney(P, d, c, L, kw):
    """The lone chimney of the burned house next door, and its old foundation stones in the snow."""
    x, z = -8.6, -4.2
    _box(P, d, c, L, x - .45, 0, z - .35, x + .45, 4.6, z + .35, (168, 92, 72), w=1.6)
    for i in range(14):
        yy = .3 + i * .32
        P.seg(d, c, (x - .45, yy, z - .351), (x + .45, yy, z - .351), w=1.0, fill=L.tone((90, 50, 40), x, yy, z))
    _box(P, d, c, L, x - .5, 4.6, z - .4, x + .5, 4.75, z + .4, (230, 236, 248), w=1.2)
    for sx in (-1, 1):  # the old fireplace opening, black with soot
        xf = x + sx * .452
        if (P.pos[0] - xf) * sx > 0:
            _q(P, d, c, None, [(xf, 0, z - .22), (xf, 0, z + .22), (xf, .62, z + .22), (xf, .7, z), (xf, .62, z - .22)], (16, 12, 12), w=1.2)
    for i, (a_, b_) in enumerate((((-9.6, -2.6), (-7.4, -3.4)), ((-10.4, -5.6), (-8.9, -6.4)), ((-7.4, -5.2), (-6.2, -4.4)))):
        P.seg(d, c, (a_[0], .06, a_[1]), (b_[0], .1, b_[1]), w=max(2.0, P.F * .12 / max(1.0, P.depth(a_[0], 0, a_[1]))), fill=(30, 26, 26))
    for i in range(9):  # foundation stones peeking out of the snow
        sx = -11.5 + i * .9
        for zz in (-1.4, -7.4):
            _box(P, d, c, L, sx, 0, zz - .15, sx + .7, .12, zz + .15, (150, 150, 156), w=1.0)


def _fence(P, d, c, L):
    items = []
    for i in range(36):
        x = -9.0 + i * .5
        if -2.0 < x < -1.0:
            continue
        def fn(x=x):
            _q(P, d, c, L, [(x - .06, 0, -9.0), (x + .06, 0, -9.0), (x + .06, .9, -9.0), (x, 1.0, -9.0), (x - .06, .9, -9.0)], (236, 236, 232), w=1.2)
        items.append((P.depth(x, .5, -9.0), fn))
    def rail():
        for y in (.35, .75):
            for a, b in ((-9.2, -2.0), (-1.0, 8.6)):
                if P.depth(a, y, -9.02) > .3 or P.depth(b, y, -9.02) > .3:
                    P.seg(d, c, (a, y, -9.02), (b, y, -9.02), w=max(1.5, P.F * .05 / max(1.0, P.depth((a + b) / 2, y, -9.02))), fill=L.tone((214, 214, 210), 0, y, -9))
    items.append((P.depth(0, .5, -9.0) + 1.0, rail))
    return items


def _outside(P, d, c, kw, t, cast_out, inside_cam):
    L = light_out(kw)
    _sky(P, d, c, t)
    # far houses across the street
    for i, hx in enumerate((-16, -7, 2, 11, 20)):
        _house_box(P, d, c, L, hx - 3.4, hx + 3.4, -26, -20, 3.2, (96, 104, 128) if i % 2 else (120, 110, 104), (70, 60, 66))
    # ground: snow everywhere, street, sidewalk, the shovelled path
    _q(P, d, c, None, [(-60, 0, -60), (60, 0, -60), (60, 0, 0.2), (-60, 0, 0.2)], L.tone(SNOW, 0, 0, -6), w=0)
    _q(P, d, c, None, [(-60, .004, -17.5), (60, .004, -17.5), (60, .004, -10.6), (-60, .004, -10.6)], L.tone((78, 82, 98), 0, 0, -14), w=0)
    for zz in (-13.0, -15.2):
        _q(P, d, c, None, [(-60, .006, zz - .25), (60, .006, zz - .25), (60, .006, zz + .25), (-60, .006, zz + .25)], L.tone((64, 68, 84), 0, 0, zz), w=0)
    _q(P, d, c, None, [(-60, .005, -10.6), (60, .005, -10.6), (60, .005, -9.3), (-60, .005, -9.3)], L.tone((170, 176, 196), 0, 0, -10), w=0)
    _q(P, d, c, None, [(-1.95, .006, -9.3), (-1.05, .006, -9.3), (-1.05, .006, -1.4), (-1.95, .006, -1.4)], L.tone((150, 152, 166), -1.5, 0, -4), w=0)
    for zz in [-1.4 - i * .45 for i in range(18)]:  # the path's shovel edges: little banks of snow
        for xx in (-1.98, -1.02):
            P.seg(d, c, (xx, .01, zz), (xx, .01, zz - .4), w=max(1.0, P.F * .02 / max(.5, P.depth(xx, 0, zz))), fill=L.tone((236, 240, 250), xx, 0, zz))
    # snow sparkle (perfectly smooth: no prints anywhere)
    for i in range(140):
        q = (-8 + _h(i, 5) * 17, .008, -1.6 - _h(i, 6) * 7.2)
        if P.depth(*q) > .3:
            sx, sy = P.p(*q)
            k = .5 + .5 * math.sin(t * 3 + i)
            circ(d, c, sx, sy, max(.8, P.F * .006 / P.depth(*q)), fill=mix(SNOW, (255, 255, 255), k), w=0)
    # street lamp across, light pool
    q = (4.0, 4.1, -9.9)
    P.seg(d, c, (4.0, 0, -9.9), (4.0, 4.2, -9.9), w=max(2.0, P.F * .1 / max(1.0, P.depth(*q))), fill=(30, 30, 36))
    if P.depth(*q) > .5:
        sx, sy = P.p(*q)
        rr = P.F * .22 / P.depth(*q)
        glow(d, c, circle=(sx, sy, rr * 5), col=(255, 190, 110), alpha=.3, blur=rr * 2)
        ell(d, c, sx, sy, rr * 1.3, rr * .55, fill=(255, 222, 150), w=1.2)
    items = []
    # neighbour on the right, the empty lot + chimney on the left
    items.append((P.depth(9.5, 1.5, -2.0), lambda: _house_box(P, d, c, L, 6.2, 12.8, -5.0, 2.0, 3.0, (150, 140, 118), (80, 66, 60), wins=3)))
    items.append((P.depth(-8.6, 2.0, -4.2), lambda: _chimney(P, d, c, L, kw)))
    for x, z, hh in ((-5.2, -10.5, 5.0), (-13.5, -6.0, 6.0), (5.2, -8.0, 4.4), (-12.0, 1.5, 5.5), (14.5, -9.0, 5.0)):
        items.append((P.depth(x, hh / 2, z), lambda x=x, z=z, hh=hh: _pine(P, d, c, L, x, z, hh)))
    items += _fence(P, d, c, L)
    if not inside_cam:
        items.append((P.depth(0, 1.5, 0) + 500.0, lambda: None))
    for x, y, z, fn in cast_out:
        items.append((P.depth(x, y + .9, z), fn))
    return items, L


def _facade(P, d, c, kw, t, interior_layer):
    """Grandma's house from outside: siding with the window hole, the door, roof, porch, porch light."""
    L = light_out(kw)
    x0, x1 = -3.2, 3.2
    hgt = 2.9
    def wl(u, v):
        return shade((206, 196, 170), .95 + .06 * (int(v / .18) % 2))
    _grid(P, d, c, L, (206, 196, 170), "z", 0, x0, x1, 0, hgt, 16, 12, holes=[(WIN[0], WIN[1], WIN[2], WIN[3])], pat=wl, w=0)
    for zz, xx in ((0, x0), (0, x1)):
        pass
    for side, xx in ((-1, x0), (1, x1)):  # side walls (seen at an angle)
        if (P.pos[0] - xx) * side > 0:
            _grid(P, d, c, L, (180, 170, 148), "x", xx, 0, 6.0, 0, hgt, 6, 6)
    # roof (gable along x)
    ridge = hgt + 1.8
    _q(P, d, c, L, [(x0 - .3, hgt - .1, -.4), (x1 + .3, hgt - .1, -.4), (x1 + .3, ridge, 3.0), (x0 - .3, ridge, 3.0)], (86, 70, 70), w=1.4)
    _q(P, d, c, L, [(x0 - .3, hgt - .05, -.45), (x1 + .3, hgt - .05, -.45), (x1 + .3, hgt + .25, -.1), (x0 - .3, hgt + .25, -.1)], (232, 236, 248), w=1.0)
    _q(P, d, c, L, [(x0 - .3, ridge - .5, 2.2), (x1 + .3, ridge - .5, 2.2), (x1 + .3, ridge, 3.0), (x0 - .3, ridge, 3.0)], (232, 236, 248), w=1.0)
    for j in range(22):  # old big bulbs along the eave
        q = (x0 + (x1 - x0) * j / 21, hgt - .12, -.42)
        _glowpt(P, d, c, q, FAIRY[j % 4], .8, r=.035)
    # door (closed), its frame, knob, deadbolt, mail slot, peephole
    a, b, hh = DOOR
    _q(P, d, c, L, [(a - .08, 0, -.01), (b + .08, 0, -.01), (b + .08, hh + .08, -.01), (a - .08, hh + .08, -.01)], (226, 222, 210), w=1.4)
    _q(P, d, c, L, [(a, 0, -.02), (b, 0, -.02), (b, hh, -.02), (a, hh, -.02)], (60, 82, 66), w=1.6)
    for y0_, y1_ in ((.2, .9), (1.1, 1.85)):
        _q(P, d, c, L, [(a + .1, y0_, -.025), (b - .1, y0_, -.025), (b - .1, y1_, -.025), (a + .1, y1_, -.025)], (54, 74, 60), w=1.0)
    _q(P, d, c, L, [(-1.65, .93, -.03), (-1.35, .93, -.03), (-1.35, .98, -.03), (-1.65, .98, -.03)], (190, 160, 80), w=1.0)
    for q, r in (((-1.15, 1.0, -.03), .025), ((-1.15, 1.2, -.03), .02), ((-1.5, 1.55, -.03), .012)):
        if P.depth(*q) > .1:
            circ(d, c, *P.p(*q), max(1.5, P.F * r / P.depth(*q)), fill=(200, 170, 90), w=1.0)
    # porch deck + steps + light
    _box(P, d, c, L, -2.6, -.02, -1.5, 0.1, .02, 0, (110, 90, 74), w=1.2)
    po = kw.get("porch", 0.0)
    q = (-.65, 2.1, -.08)
    _box(P, d, c, L, -.72, 1.98, -.12, -.58, 2.22, -.02, (40, 40, 44), w=1.2)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        rr = P.F * .06 / P.depth(*q)
        ell(d, c, sx, sy + rr * .2, rr * .7, rr, fill=mix((90, 90, 80), (255, 230, 170), po), w=1.2)
        if po > 0:
            glow(d, c, circle=(sx, sy, rr * 7), col=(255, 220, 160), alpha=.35 * po, blur=rr * 3)
    # the room through the window
    if interior_layer is not None:
        pts = [P.p(WIN[0], WIN[2], 0), P.p(WIN[1], WIN[2], 0), P.p(WIN[1], WIN[3], 0), P.p(WIN[0], WIN[3], 0)]
        m = Image.new("L", d._image.size, 0)
        ImageDraw.Draw(m).polygon([c.p(*q) for q in pts], fill=255)
        d._image.paste(interior_layer, (0, 0), m)
    _window_frame(P, d, c, L, kw, t, outside=True)


def _window_frame(P, d, c, L, kw, t, outside=False):
    x0, x1, y0, y1 = WIN
    zf = -.015 if outside else .015
    pts = [(x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)]
    if all(P.depth(*q) > .05 for q in pts):  # the glass: a faint sheen
        glow(d, c, [P.p(*q) for q in pts], col=(170, 190, 220), alpha=.07)
    for a_, b_, g, k in ((x0 - .07, x1 + .07, y0 - .07, y0), (x0 - .07, x1 + .07, y1, y1 + .07), (x0 - .07, x0, y0, y1), (x1, x1 + .07, y0, y1),
                         (.73, .77, y0, y1), (1.63, 1.67, y0, y1), (x0, .75, (y0 + y1) / 2 - .02, (y0 + y1) / 2 + .02),
                         (1.65, x1, (y0 + y1) / 2 - .02, (y0 + y1) / 2 + .02)):
        _q(P, d, c, L, [(a_, g, zf), (b_, g, zf), (b_, k, zf), (a_, k, zf)], (236, 232, 220), w=1.2)
    if outside:  # snow on the outer sill
        _box(P, d, c, L, x0 - .1, y0 - .1, -.14, x1 + .1, y0 - .04, 0, (236, 240, 250), w=1.0)


def _lace(P, d, c, L, kw, t):
    """Lace curtains tied back at both sides, a valance on top: translucent white with a little pattern."""
    x0, x1, y0, y1 = WIN
    for a_, b_ in ((x0 - .05, x0 + .38), (x1 - .38, x1 + .05)):
        mid = (a_ + b_) / 2
        pts = [(a_, y1 + .08, .05), (b_, y1 + .08, .05), (mid + (b_ - mid) * .35, y0 + .5, .05), (b_, y0 - .05, .05), (a_, y0 - .05, .05)]
        if all(P.depth(*q) > .05 for q in pts):
            sp = [P.p(*q) for q in pts]
            glow(d, c, sp, col=(246, 242, 232), alpha=.62)
            for j in range(5):
                u = a_ + (b_ - a_) * (j + .5) / 5
                line(d, c, [P.p(u, y1 + .06, .05), P.p(mid + (u - mid) * .35, y0 + .5, .05), P.p(u, y0 - .04, .05)], w=1.0,
                     fill=(214, 210, 200))
            tie = P.p(mid + (b_ - mid) * .3, y0 + .5, .05)
            circ(d, c, tie[0], tie[1], max(2, P.F * .015 / P.depth(mid, y0 + .5, .05)), fill=(200, 60, 60), w=1.0)
    pts = [(x0 - .05, y1 + .1, .05), (x1 + .05, y1 + .1, .05), (x1 + .05, y1 - .14, .05), (x0 - .05, y1 - .14, .05)]
    if all(P.depth(*q) > .05 for q in pts):
        glow(d, c, [P.p(*q) for q in pts], col=(248, 244, 234), alpha=.7)
        for j in range(16):
            u = x0 + (x1 - x0) * j / 15
            q = (u, y1 - .14, .05)
            circ(d, c, *P.p(*q), max(1.2, P.F * .012 / P.depth(*q)), fill=(230, 226, 214), w=0)


# ------------------------------------------------------------------ inside
def _shell(P, d, c, L, kw, t):
    def fl(u, v):
        return shade(FLOORC, .9 + .14 * _h(int((u + 9) / .14), 2))

    def wl(u, v):
        if v < .9:
            return shade(WAINS, .96 + .06 * (int((u + 20) / .12) % 2))
        return WALL_A if int((u + 20) / .16) % 2 else WALL_B
    clo = kw.get("closet", 0.0)
    _grid(P, d, c, L, FLOORC, "y", 0, RX0, RX1, 0, RZ1, 20, 18, pat=fl)
    _grid(P, d, c, L, CEILC, "y", CEIL, RX0, RX1, 0, RZ1, 24, 24)
    _grid(P, d, c, L, WALL_A, "z", RZ1, RX0, RX1, 0, CEIL, 30, 10, pat=wl)
    _grid(P, d, c, L, WALL_A, "x", RX1, 0, RZ1, 0, CEIL, 26, 10, pat=wl)
    if P.pos[0] > RX0:
        _grid(P, d, c, L, WALL_A, "x", RX0, 0, RZ1, 0, CEIL, 26, 10, holes=[(CLO[1], CLO[2], 0, DOOR[2])] if clo > 0 else (), pat=wl)
    _grid(P, d, c, L, WALL_A, "z", 0, RX0, RX1, 0, CEIL, 30, 10, holes=[(WIN[0], WIN[1], WIN[2], WIN[3])], pat=wl)
    col = (70, 50, 44)
    for a, b in (((RX0, 0, RZ1), (RX1, 0, RZ1)), ((RX0, CEIL, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, RZ1), (RX0, CEIL, RZ1)),
                 ((RX1, 0, RZ1), (RX1, CEIL, RZ1)), ((RX0, 0, 0), (RX0, 0, RZ1)), ((RX1, 0, 0), (RX1, 0, RZ1)),
                 ((RX0, CEIL, 0), (RX0, CEIL, RZ1)), ((RX1, CEIL, 0), (RX1, CEIL, RZ1)), ((RX0, 0, 0), (RX1, 0, 0)),
                 ((RX0, CEIL, 0), (RX1, CEIL, 0)), ((RX0, 0, 0), (RX0, CEIL, 0)), ((RX1, 0, 0), (RX1, CEIL, 0))):
        P.seg(d, c, a, b, w=1.6, fill=col)
    for a, b in (((RX0 + .004, .9, 0), (RX0 + .004, .9, CLO[1])), ((RX0 + .004, .9, CLO[2]), (RX0 + .004, .9, RZ1)),
                 ((RX1 - .004, .9, 0), (RX1 - .004, .9, RZ1)), ((RX0, .9, RZ1 - .004), (RX1, .9, RZ1 - .004)),
                 ((RX0, .9, .004), (DOOR[0] - .08, .9, .004)), ((DOOR[1] + .08, .9, .004), (RX1, .9, .004))):
        P.seg(d, c, a, b, w=2.5, fill=L.tone((120, 84, 64), *a))
    # rug
    ring = [(0 + math.cos(a) * 1.4, .006, 2.6 + math.sin(a) * 1.0) for a in [i * math.pi / 16 for i in range(32)]]
    if all(P.depth(*q) > .1 for q in ring):
        for k_, col_ in ((1.0, (110, 60, 64)), (.8, (150, 110, 80)), (.6, (96, 120, 110)), (.4, (150, 80, 70))):
            P.quad(d, c, [(x * k_, .006 + .001 * k_, 2.6 + (z - 2.6) * k_) for x, _, z in ring], L.tone(col_, 0, 0, 2.6), w=1.0)


def _front_door(P, d, c, L, kw, t):
    a, b, hh = DOOR
    _q(P, d, c, L, [(a - .08, 0, .01), (b + .08, 0, .01), (b + .08, hh + .08, .01), (a - .08, hh + .08, .01)], (226, 216, 198), w=1.4)
    _q(P, d, c, L, [(a, 0, .02), (b, 0, .02), (b, hh, .02), (a, hh, .02)], (120, 84, 60), w=1.6)
    for y0_, y1_ in ((.2, .82), (1.1, 1.85)):
        _q(P, d, c, L, [(a + .1, y0_, .025), (b - .1, y0_, .025), (b - .1, y1_, .025), (a + .1, y1_, .025)], (104, 72, 52), w=1.0)
    fl = kw.get("flap", 0.0)
    _q(P, d, c, L, [(-1.67, .9, .03), (-1.33, .9, .03), (-1.33, 1.0, .03), (-1.67, 1.0, .03)], (196, 166, 86), w=1.2)
    _q(P, d, c, None, [(-1.63, .93, .032), (-1.37, .93, .032), (-1.37, .97, .032), (-1.63, .97, .032)], (20, 16, 14), w=0)
    if fl > 0:  # the inside flap pushed up by the card
        _q(P, d, c, L, [(-1.64, .97, .032), (-1.36, .97, .032), (-1.36, .97 - .045 * math.cos(fl * 1.2), .032 + .05 * math.sin(fl * 1.2)),
                        (-1.64, .97 - .045 * math.cos(fl * 1.2), .032 + .05 * math.sin(fl * 1.2))], (210, 180, 96), w=1.0)
    else:
        _q(P, d, c, L, [(-1.64, .925, .034), (-1.36, .925, .034), (-1.36, .975, .034), (-1.64, .975, .034)], (210, 180, 96), w=1.0)
    for q, r in (((-1.15, 1.0, .035), .028),):
        if P.depth(*q) > .1:
            circ(d, c, *P.p(*q), max(1.5, P.F * r / P.depth(*q)), fill=(206, 176, 90), w=1.2)
    bo = kw.get("bolt", 0.0)  # deadbolt thumb turn
    q = (-1.15, 1.22, .035)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        r = max(2.0, P.F * .03 / P.depth(*q))
        circ(d, c, sx, sy, r, fill=(206, 176, 90), w=1.2)
        a_ = math.radians(90 * bo)
        line(d, c, [(sx - math.sin(a_) * r * .8, sy - math.cos(a_) * r * .8), (sx + math.sin(a_) * r * .8, sy + math.cos(a_) * r * .8)], w=max(1.5, r * .35))
    q = (-1.5, 1.55, .03)
    if P.depth(*q) > .1:
        sx, sy = P.p(*q)
        r = max(1.5, P.F * .014 / P.depth(*q))
        circ(d, c, sx, sy, r, fill=(200, 170, 90), w=1.0)
        circ(d, c, sx, sy, r * .45, fill=(40, 40, 50), w=0)
    # coat hooks with Grandma's coat beside the door
    _box(P, d, c, L, -2.6, 1.7, .01, -2.1, 1.76, .06, (90, 64, 44), w=1.0)
    _q(P, d, c, L, [(-2.5, 1.72, .07), (-2.2, 1.72, .07), (-2.12, 1.0, .1), (-2.58, 1.0, .1)], (120, 120, 150), w=1.4)


def _closet(P, d, c, L, kw, t):
    """The closet door in the left wall (hinged at z1, swings into the room) and, when open, the closet behind it."""
    clo = kw.get("closet", 0.0)
    z0, z1, hh = CLO[1], CLO[2], DOOR[2]
    items = []
    if clo > 0:
        def inner():
            Lc = Lamps((.16, .15, .16), [(RX0 + .2, 1.4, (z0 + z1) / 2, .25 + .55 * clo, (1.1, .95, .75), 1.0)])
            xb = CLO[0]
            _grid(P, d, c, Lc, (110, 96, 84), "x", xb, z0, z1, 0, hh, 3, 4)
            _grid(P, d, c, Lc, (100, 88, 76), "z", z0, xb, RX0, 0, hh, 3, 4)
            _grid(P, d, c, Lc, (100, 88, 76), "z", z1, xb, RX0, 0, hh, 3, 4)
            _grid(P, d, c, Lc, (80, 70, 62), "y", 0, xb, RX0, z0, z1, 3, 3)
            _grid(P, d, c, Lc, (90, 80, 70), "y", hh, xb, RX0, z0, z1, 3, 3)
            _box(P, d, c, Lc, xb, 1.55, z0, RX0 - .02, 1.59, z1, (130, 100, 74), w=1.2)   # shelf
            # boxes on the shelf: the shoebox with HOLLIS written on it
            _box(P, d, c, Lc, xb + .05, 1.59, z0 + .55, xb + .4, 1.8, z0 + .86, (150, 120, 90), w=1.2)
            bx0, bx1, bz0, bz1 = HBOX
            _box(P, d, c, Lc, bx0, 1.59, bz0, bx1, 1.74, bz1, (200, 190, 170), w=1.2)
            q = [(bx0 - .002, 1.71, bz0 + .03), (bx0 - .002, 1.71, bz1 - .03), (bx0 - .002, 1.62, bz1 - .03), (bx0 - .002, 1.62, bz0 + .03)]
            if all(P.depth(*qq) > .05 for qq in q) and P.pos[0] < bx0:
                sp = [c.p(*P.p(*qq)) for qq in q]
                x0_, x1_ = min(s_[0] for s_ in sp), max(s_[0] for s_ in sp)
                y0_, y1_ = min(s_[1] for s_ in sp), max(s_[1] for s_ in sp)
                if x1_ - x0_ > 12:
                    hand_text(d._image, "HOLLIS", (x0_, y0_, x1_, y1_), color=(40, 36, 60), px=int((y1_ - y0_) * .7), shear=.15)
        inner._inner = P.pos[0] < RX0
        items.append((P.depth(RX0 - .4, 1.0, (z0 + z1) / 2) + 100, inner))
    ang = math.radians(100 * clo)

    def door():
        # hinge at (RX0, z0); closed it lies in the wall plane from z0 to z1; open it swings into the room
        dx, dz = math.sin(ang) * (z1 - z0), math.cos(ang) * (z1 - z0)
        q = [(RX0 + .01, 0, z0), (RX0 + .01 + dx, 0, z0 + dz), (RX0 + .01 + dx, hh, z0 + dz), (RX0 + .01, hh, z0)]
        if P.pos[0] < RX0:  # seen from inside the dark closet: its back is in shadow until it swings into the light
            _q(P, d, c, None, q, mix((44, 40, 38), L.tone((226, 214, 196), RX0 + .5, 1.0, z0 + .4), min(1.0, clo * 2.5)), w=1.6)
        else:
            _q(P, d, c, L, q, (226, 214, 196), w=1.6)
        kx, kz = RX0 + .01 + dx * .9, z0 + dz * .9
        if P.depth(kx, 1.0, kz) > .1:
            circ(d, c, *P.p(kx + .02, 1.0, kz), max(1.5, P.F * .02 / P.depth(kx, 1.0, kz)), fill=(200, 170, 90), w=1.0)
    dep = P.depth(RX0 + math.sin(ang) * .45, 1.0, z0 + math.cos(ang) * .45)
    items.append((dep if clo > 0 else P.depth(RX0, 1.0, (z0 + z1) / 2) + 50, door))
    return items


def _fireplace(P, d, c, L, kw, t):
    zb = RZ1
    _box(P, d, c, L, -.8, 0, zb - .28, .8, 1.12, zb, (150, 84, 66), w=1.4)
    _q(P, d, c, None, [(-.42, 0, zb - .285), (.42, 0, zb - .285), (.42, .7, zb - .285), (-.42, .7, zb - .285)], (24, 18, 16), w=1.4)
    for i in range(5):
        yy = .15 + i * .2
        P.seg(d, c, (-.8, yy, zb - .282), (-.42, yy, zb - .282), w=1.0, fill=L.tone((110, 60, 46), 0, yy, zb))
        P.seg(d, c, (.42, yy, zb - .282), (.8, yy, zb - .282), w=1.0, fill=L.tone((110, 60, 46), 0, yy, zb))
    _box(P, d, c, L, -.95, 1.12, zb - .34, .95, 1.2, zb, (110, 76, 52), w=1.4)   # mantel shelf
    for i in range(7):  # Christmas cards standing on the mantel
        x = -.8 + i * .26
        col = ((240, 236, 226), (200, 60, 60), (60, 120, 80), (240, 236, 226), (90, 110, 170), (240, 230, 200), (200, 60, 60))[i]
        _q(P, d, c, L, [(x, 1.2, zb - .2), (x + .13, 1.2, zb - .2), (x + .13, 1.38, zb - .16), (x, 1.38, zb - .16)], col, w=1.0)
    # the clock and an old framed photo above
    _q(P, d, c, L, [(-.5, 1.55, zb - .01), (.5, 1.55, zb - .01), (.5, 2.2, zb - .01), (-.5, 2.2, zb - .01)], (96, 66, 44), w=1.4)
    _q(P, d, c, L, [(-.43, 1.62, zb - .015), (.43, 1.62, zb - .015), (.43, 2.13, zb - .015), (-.43, 2.13, zb - .015)], (190, 176, 150), w=1.0)
    for j in range(3):  # a faded family in the photo (Grandma's own)
        q = (-.2 + j * .2, 1.8, zb - .02)
        if P.depth(*q) > .2:
            sx, sy = P.p(*q)
            k = P.F / P.depth(*q) / 200
            circ(d, c, sx, sy - 10 * k, 7 * k, fill=(150, 130, 110), w=0)
            ell(d, c, sx, sy + 12 * k, 9 * k, 13 * k, fill=(130, 110, 100), w=0)


def _tree(P, d, c, L, kw, t):
    x, z = TREEP
    on = kw.get("tree", 1.0)
    _box(P, d, c, L, x - .2, 0, z - .2, x + .2, .16, z + .2, (150, 40, 40), w=1.2)
    if P.depth(x, 1.0, z) < .3:
        return
    for i in range(5):
        yb = .25 + i * .32
        rb = .62 - i * .11
        base = [P.p(x + math.cos(a) * rb, yb, z + math.sin(a) * rb) for a in [j * math.pi / 12 for j in range(24)]]
        poly(d, c, _hull(base + [P.p(x, yb + .5, z)]), L.tone(shade((44, 96, 62), .86 + .05 * i), x, yb + .2, z), w=1.6)
        for j in range(6):  # tinsel + big old bulbs
            a = math.atan2(P.pos[2] - z, P.pos[0] - x) + (j - 2.5) * .45 + i * .35
            q = (x + math.cos(a) * rb * .85, yb + .1, z + math.sin(a) * rb * .85)
            _glowpt(P, d, c, q, FAIRY[(i + j) % 4], on * (.7 + .3 * math.sin(t * 1.4 + i + j * 2)), r=.03)
    q = (x, 2.05, z)
    if P.depth(*q) > .3:
        sx, sy = P.p(*q)
        r = P.F * .07 / P.depth(*q)
        poly(d, c, [(sx + math.cos(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45),
                     sy + math.sin(-math.pi / 2 + j * math.pi / 5) * r * (1 if j % 2 == 0 else .45)) for j in range(10)], (255, 214, 90), w=1.4)


def _chair(P, d, c, L, kw):
    x, z = CHAIR
    rose, rose_d = (176, 110, 116), (140, 84, 92)
    _box(P, d, c, L, x - .42, 0, z - .4, x + .42, .42, z + .38, rose_d, w=1.4)        # base
    _box(P, d, c, L, x - .36, .42, z - .36, x + .36, .5, z + .3, rose, w=1.4)         # cushion
    _box(P, d, c, L, x - .42, .42, z + .26, x + .42, 1.05, z + .42, rose_d, w=1.4)    # back
    for sx in (-1, 1):
        _box(P, d, c, L, x + sx * .42 - (.14 if sx > 0 else 0), .42, z - .4, x + sx * .42 + (.14 if sx < 0 else 0), .66, z + .38, rose, w=1.4)
    # doily on the back
    _q(P, d, c, L, [(x - .2, 1.0, z + .255), (x + .2, 1.0, z + .255), (x + .2, .82, z + .255), (x - .2, .82, z + .255)], (240, 236, 226), w=1.0)


def _side_table(P, d, c, L, kw):
    x, z = 2.35, 4.35
    _box(P, d, c, L, x - .25, 0, z - .25, x + .25, .62, z + .25, (100, 70, 48), w=1.4)
    _box(P, d, c, L, x - .06, .62, z - .06, x + .06, .95, z + .06, (200, 190, 160), w=1.2)
    on = kw.get("lamp", 1.0)
    pts = [(x - .14, .95, z), (x + .14, .95, z), (x + .2, 1.25, z), (x - .2, 1.25, z)]
    shade_c = mix((150, 130, 100), (255, 226, 170), on)
    _q(P, d, c, None, [(x - .22, .95, z - .1), (x + .22, .95, z - .1), (x + .16, 1.25, z - .07), (x - .16, 1.25, z - .07)], shade_c, w=1.4)
    if on > 0 and P.depth(x, 1.1, z) > .2:
        sx, sy = P.p(x, 1.1, z)
        glow(d, c, circle=(sx, sy, P.F * .5 / P.depth(x, 1.1, z)), col=(255, 210, 150), alpha=.18 * on, blur=20)


def _mail_card(P, d, c, kw, t):
    """A card pushed in through the slot (flat, face up), tipping off the slot's edge and dropping onto the floor."""
    m = kw.get("mail")
    if not m:
        return
    k = m.get("k", 0.0)
    cw, ch_ = .13, .19            # card width (x) and length (along z when flat)
    push = min(1.0, k / .35)      # 0..1 pushed through
    zc = -.1 + push * (.02 + ch_ * .5 + .02 + .1)
    yc = .95
    tip = 0.0
    if k > .35:
        u = min(1.0, (k - .35) / .25)
        yc = .95 - .945 * u * u
        zc += .18 * u
        tip = math.sin(u * math.pi) * 30
    spin = m.get("spin", 12) * min(1.0, max(0.0, (k - .35) / .3))
    xc = -1.5 + m.get("dx", 0.0) * min(1.0, max(0.0, (k - .35) / .3))
    a = math.radians(spin)
    ta = math.radians(tip)
    def pt(u, v):  # u across the card, v along it (v + = towards the room / the top of the photo away from the door)
        lx, lz = u * math.cos(a) - v * math.sin(a), u * math.sin(a) + v * math.cos(a)
        return (xc + lx, yc + v * math.sin(ta) * -1, zc + lz * math.cos(ta))
    # the card's top edge faces the room (the photo reads from the room side)
    q = [pt(cw / 2, ch_ / 2), pt(-cw / 2, ch_ / 2), pt(-cw / 2, -ch_ / 2), pt(cw / 2, -ch_ / 2)]
    # parts still outside the door (z < .02) are hidden: clip the card at the door's inner face
    qq = []
    for i in range(4):
        A, B = q[i], q[(i + 1) % 4]
        if A[2] >= .035:
            qq.append(A)
        if (A[2] - .035) * (B[2] - .035) < 0:
            s_ = (.035 - A[2]) / (B[2] - A[2])
            qq.append(tuple(A[j] + (B[j] - A[j]) * s_ for j in range(3)))
    if len(qq) < 3 or any(P.depth(*z) < .05 for z in qq):
        return
    if len(qq) == 4 and abs(qq[0][2] - q[0][2]) < 1e-6 and k > .3:
        from .sets_cinema import _warp_paste
        img = card_img(kw.get("card", {}), 360, t)
        # TL, TR, BR, BL of the picture = far-left, far-right, near-right, near-left as seen from the room
        _warp_paste(d._image, img, [c.p(*P.p(*qq[i])) for i in (3, 2, 1, 0)])
        P.quad(d, c, qq, None, w=1.2)
    else:
        P.quad(d, c, qq, (246, 242, 232), w=1.2)


def _room_items(P, d, c, L, kw, t, cast_in):
    items = []
    items.append((P.depth(0, .6, RZ1 - .15), lambda: _fireplace(P, d, c, L, kw, t)))
    items.append((P.depth(TREEP[0], 1.0, TREEP[1]), lambda: _tree(P, d, c, L, kw, t)))
    items.append((P.depth(CHAIR[0], .5, CHAIR[1]), lambda: _chair(P, d, c, L, kw)))
    items.append((P.depth(2.35, .5, 4.35), lambda: _side_table(P, d, c, L, kw)))
    items += _closet(P, d, c, L, kw, t)
    for x, y, z, fn in cast_in:
        def go(x=x, z=z, fn=fn):
            dep = P.depth(x, 0, z)
            if dep > .4 and abs(P.f[1]) < .97:
                glow(d, c, [P.p(x + math.cos(q) * .28, .008, z + math.sin(q) * .18) for q in [i * math.pi / 8 for i in range(16)]],
                     col=(30, 20, 18), alpha=.3, blur=P.F * .03 / dep)
            fn()
        items.append((P.depth(x, y + .9, z), go))
    return items


def _interior(P, d, c, kw, t, cast_in, from_outside=False):
    L = light_in(kw)
    if from_outside:  # the people inside are drawn onto the room's layer
        cast_in = [(x, y, z, (lambda fn=fn: fn._draw(d)) if hasattr(fn, "_draw") else fn) for x, y, z, fn in cast_in]
    _shell(P, d, c, L, kw, t)
    if not from_outside:
        _front_door(P, d, c, L, kw, t)
        _window_frame(P, d, c, L, kw, t)
        _lace(P, d, c, L, kw, t)
    in_closet = P.pos[0] < RX0
    items = _room_items(P, d, c, L, kw, t, cast_in)
    inner = [it for it in items if getattr(it[1], "_inner", False)]
    items = [it for it in items if not getattr(it[1], "_inner", False)]
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if in_closet:  # the closet's front wall seen from inside it, then the closet around the camera
        clo = kw.get("closet", 0.0)
        _grid(P, d, c, L, (70, 62, 56), "x", RX0, 0, RZ1, 0, CEIL, 26, 10, holes=[(CLO[1], CLO[2], 0, DOOR[2])] if clo > 0.002 else ())
        for _, fn in inner:
            fn()
    if not from_outside:
        _mail_card(P, d, c, kw, t)
    else:
        _lace(P, d, c, L, kw, t)


def gran(d, c, t=0.0, _cast=(), **kw):
    P = gcam(kw)
    cast_in = [q for q in _cast if q[2] > 0]
    cast_out = [q for q in _cast if q[2] <= 0]
    inside = P.pos[2] > 0.0
    if inside:
        if P.pos[0] < RX0:  # in the closet: only darkness behind the room
            rect(d, c, -900, -900, W + 900, H + 900, fill=(10, 9, 10), w=0)
        else:
            items, L = _outside(P, d, c, kw, t, cast_out, True)
            for _, fn in sorted(items, key=lambda v: -v[0]):
                fn()
        _interior(P, d, c, kw, t, cast_in)
    else:
        layer = Image.new("RGB", d._image.size, (0, 0, 0))
        ld = ImageDraw.Draw(layer)
        _interior(P, ld, c, kw, t, cast_in, from_outside=True)
        items, L = _outside(P, d, c, kw, t, cast_out, False)
        far = [it for it in items if it[0] > P.depth(0, 1.5, 0) + 0.5]
        near = [it for it in items if it[0] <= P.depth(0, 1.5, 0) + 0.5]
        for _, fn in sorted(far, key=lambda v: -v[0]):
            fn()
        _facade(P, d, c, kw, t, layer)
        for _, fn in sorted(near, key=lambda v: -v[0]):
            fn()
    # falling snow (outside only, in front of everything outside; seen through the glass from inside)
    if not inside:
        for i in range(120):
            x = P.pos[0] - 8 + _h(i, 1) * 16
            z = P.pos[2] - .5 - _h(i, 2) * 12
            if z > -.1:
                continue
            y = (_h(i, 3) * 6 - t * .7) % 6.0
            if P.depth(x, y, z) > .3:
                sx, sy = P.p(x, y, z)
                circ(d, c, sx, sy, max(1.0, P.F * .022 / P.depth(x, y, z)), fill=(236, 240, 255), w=0)


# ------------------------------------------------------------------ the card, full screen
def _surface(d, c, kind, light):
    if kind == "mat":
        rect(d, c, -400, -400, W + 400, H + 400, fill=(150, 112, 70), w=0)
        for i in range(-20, 80):
            y = i * 18
            line(d, c, [(-400, y), (W + 400, y + 6)], w=2, fill=(126, 92, 56), round_caps=False)
        for i in range(-30, 60):
            x = i * 22
            line(d, c, [(x, -400), (x + 8, H + 400)], w=1.4, fill=(170, 130, 84), round_caps=False)
        rrect(d, c, -40, -40, W + 40, H + 40, 30, fill=None, outline=(96, 70, 44), w=26)
    elif kind == "lid":
        rect(d, c, -400, -400, W + 400, H + 400, fill=(196, 170, 132), w=0)
        for i in range(-10, 60):
            line(d, c, [(-400, i * 30), (W + 400, i * 30 + 4)], w=1.2, fill=(184, 158, 120), round_caps=False)
        rect(d, c, 30, 60, 690, 1220, fill=None, outline=(150, 124, 92), w=6)
    else:  # old floorboards
        rect(d, c, -400, -400, W + 400, H + 400, fill=FLOORC, w=0)
        for i in range(-6, 20):
            x = i * 96
            rect(d, c, x, -400, x + 96, H + 400, fill=shade(FLOORC, .9 + .14 * _h(i, 3)), w=2)
            for j in range(4):
                y = _h(i, j + 5) * H
                line(d, c, [(x + 10, y), (x + 86, y + 3)], w=1.2, fill=shade(FLOORC, .75), round_caps=False)


def hcard(d, c, t=0.0, card=None, surface="floor", light="night", back=None, lid=None, rot=-4.0, y=640, x=360, wdt=520, **kw):
    from .scene import CUR, val
    _surface(d, c, surface, light)
    if lid:
        hand_text(d._image, lid, (c.p(80, 200)[0], c.p(80, 200)[1], c.p(640, 1080)[0], c.p(640, 1080)[1]), color=(30, 30, 60),
                  px=int(c.s(76)), shear=.2, rot=2)
    if card is not None:
        spec = {k: (val(v, CUR.get("p", 0.0)) if isinstance(v, (dict, list)) else v) for k, v in card.items()}
        if back:
            spec["back"] = back
        paste_card(d, c, spec, x, y, wdt, rot=rot, t=t)
    if light == "morning":  # low winter sun through the door's glass: warm slanting stripes
        for i in range(3):
            glow(d, c, [(-200 + i * 260, -200), (-60 + i * 260, -200), (300 + i * 260, H + 200), (160 + i * 260, H + 200)],
                 col=(255, 230, 170), alpha=.16, blur=40)
    else:
        glow(d, c, [(-400, -400), (W + 400, -400), (W + 400, H + 400), (-400, H + 400)], col=(20, 24, 50), alpha=.2)


YEARS = [1987, 1988, 1989, 1990, 1993, 1997, 2002, 2008, 2014, 2019, 2023, 2025]


def hcards(d, c, t=0.0, **kw):
    """Overhead: the shoebox at the top, the cards laid out by year down the rug (two columns)."""
    rect(d, c, -500, -500, W + 500, 3200, fill=(110, 60, 64), w=0)
    for k_, col_ in ((1.0, (110, 60, 64)), (.85, (150, 110, 80)), (.7, (96, 120, 110)), (.55, (150, 80, 70)), (.4, (120, 90, 70))):
        ell(d, c, 360, 1400, 700 * k_, 1700 * k_, fill=col_, w=2)
    # the shoebox (open) and its lid
    rect(d, c, 90, 40, 420, 300, fill=(150, 120, 90), w=4)
    rect(d, c, 110, 60, 400, 280, fill=(96, 74, 54), w=3)
    for i in range(5):
        rect(d, c, 130 + i * 4, 80 + i * 6, 380 - i * 4, 240 + i * 4, fill=(236, 230, 214), w=2)
    rect(d, c, 450, 30, 690, 310, fill=(170, 140, 104), w=4)
    hand_text(d._image, "HOLLIS", (c.p(470, 120)[0], c.p(470, 120)[1], c.p(670, 220)[0], c.p(670, 220)[1]), color=(40, 36, 60),
              px=int(c.s(60)), shear=.15)
    for i, yr in enumerate(YEARS):
        col, row = i % 2, i // 2
        cx_ = 190 + col * 340 + (_h(i, 2) - .5) * 20
        cy_ = 560 + row * 450 + (_h(i, 3) - .5) * 20
        paste_card(d, c, {"year": yr, "extra": yr - 1987, "age": .6 - .5 * (yr - 1987) / 38}, cx_, cy_, 290, rot=(_h(i, 4) - .5) * 10, t=0.0, shadow=.3)
    glow(d, c, [(-500, -500), (W + 500, -500), (W + 500, 3200), (-500, 3200)], col=(20, 24, 50), alpha=.15)


def peephole(img, k=1.0):
    """Looking out through a door viewer: strong fisheye inside a small round hole, black brass rim around it."""
    import numpy as np
    from .fx import _fisheye_map, vignette
    w, h = img.size
    a = np.asarray(img).astype(np.float32)
    sx, sy, valid = _fisheye_map((w, h), 0.5 * k)
    a = a[sy, sx] * valid[..., None]
    out = Image.fromarray(a.astype(np.uint8))
    m = Image.new("L", (w, h), 0)
    R = w * .46
    cx, cy = w / 2, h * .47
    ImageDraw.Draw(m).ellipse([cx - R, cy - R, cx + R, cy + R], fill=255)
    from PIL import ImageFilter
    m = m.filter(ImageFilter.GaussianBlur(w / 90))
    res = Image.composite(out, Image.new("RGB", (w, h), (6, 6, 8)), m)
    dd = ImageDraw.Draw(res)
    dd.ellipse([cx - R * 1.02, cy - R * 1.02, cx + R * 1.02, cy + R * 1.02], outline=(70, 56, 30), width=int(w / 60))
    return vignette(res, .5)


SETS = {"gran": (gran, None), "hcard": (hcard, None), "hcards": (hcards, None)}
WORLD = {"gran": gcam}
LIGHTS = {"gran": actor_light}
