"""'Merry Christmas from the Hollises' (ep026): the Hollis family (a family out of an old Christmas photo card) and the
people who were added to their card, one every Christmas.

hollis(d, c, x, y, t, m="father"|"mother"|"girl"|"boy", s, look, look_y, walk, face (1 / -1 = walking sideways,
  0 = facing us), hl / hr = hand positions (px at s=1 from the point between the feet; hl = left of the screen),
  cam_k 0..1 = the mother lifts her old camera from her waist to her face (she always holds it), fade 0..1 (old photo
  colours), part = "all" | "arms" (only the arms: a hand on somebody's shoulder drawn in front of him), smile 0..1.)
  They never breathe, never blink, and all have the same smile.
hollis_rear(...): the same people seen from behind (arm_out = the father's arm round the empty space).
extra(d, c, x, y, t, s, kind): one of the people added to the card (scared, never smiling).
fam_face(d, c, hx, hy, s, look, look_y, smile): the Hollis smile (also painted over Nico's face in the last card).
draw_photo(d, c, x0, y0, x1, y1, t, n_extra, nico, ...): the photo on a card.
"""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow
from . import characters as ch

FSKIN = (246, 238, 224)
SEPIA = (206, 186, 150)
FAM = {
    "father": dict(s=1.1, hair=(60, 46, 38), top=(96, 100, 110), top_d=(72, 76, 86), legs=(52, 54, 62), shoe=(44, 34, 30),
                   scarf=(150, 42, 46), hairstyle="part", coat=1.0),
    "mother": dict(s=1.0, hair=(150, 72, 42), top=(170, 52, 58), top_d=(132, 38, 44), legs=(62, 52, 58), shoe=(56, 34, 32),
                   scarf=None, hairstyle="curls", coat=1.0),
    "girl": dict(s=0.8, hair=(224, 188, 100), top=(58, 122, 86), top_d=(42, 94, 66), legs=(120, 70, 90), shoe=(150, 40, 46),
                 scarf=(240, 230, 214), hairstyle="bob", coat=0.6),
    "boy": dict(s=0.74, hair=(112, 74, 46), top=(62, 94, 158), top_d=(46, 72, 124), legs=(70, 82, 120), shoe=(230, 230, 230),
                scarf=None, hairstyle="bowl", coat=0.4),
}
EXTRAS = [  # the people added to the card: hair, top, legs, hairstyle
    dict(hair=(40, 32, 28), top=(120, 140, 70), legs=(60, 70, 100), hairstyle="short"),
    dict(hair=(200, 160, 90), top=(190, 120, 60), legs=(70, 60, 60), hairstyle="long"),
    dict(hair=(90, 60, 40), top=(110, 70, 130), legs=(50, 60, 90), hairstyle="short"),
    dict(hair=(30, 26, 24), top=(200, 190, 170), legs=(80, 70, 60), hairstyle="long"),
    dict(hair=(150, 150, 156), top=(80, 100, 120), legs=(60, 60, 66), hairstyle="bald"),
    dict(hair=(120, 70, 40), top=(170, 60, 90), legs=(60, 60, 100), hairstyle="pony"),
    dict(hair=(60, 40, 30), top=(70, 130, 140), legs=(90, 80, 70), hairstyle="short"),
    dict(hair=(220, 200, 150), top=(140, 110, 80), legs=(50, 50, 60), hairstyle="long"),
]


def _fade(col, k):
    return mix(col, SEPIA, k) if k > 0 else col


def fam_face(d, c, hx, hy, s, look=0.0, look_y=0.0, smile=1.0, skin=FSKIN, cheeks=True):
    """Wide-open eyes with small pupils, raised brows, and the too-wide smile they all share."""
    ey = hy + 6 * s
    for ex in (hx - 21 * s, hx + 21 * s):
        ell(d, c, ex, ey, 15 * s, 18 * s, fill=(255, 255, 255), w=3.5 * s)
        circ(d, c, ex + look * 7 * s, ey + look_y * 7 * s, 4.2 * s, fill=OUT, w=0)
        arc(d, c, ex, ey - 6 * s, 20 * s, 205, 335, w=3.2 * s)  # brows raised high
    if cheeks:
        for sx in (-1, 1):
            ell(d, c, hx + sx * 36 * s, hy + 28 * s, 9 * s, 5 * s, fill=mix(skin, (230, 130, 120), .45), w=0)
    my = hy + 30 * s
    k = max(0.0, min(1.0, smile))
    wdt = (14 + 18 * k) * s
    if k < 0.15:
        line(d, c, [(hx - 10 * s, my + 4 * s), (hx + 10 * s, my + 4 * s)], w=3.5 * s)
        return
    top = [(hx - wdt, my - 2 * s * k), (hx + wdt, my - 2 * s * k)]
    bot = [(hx + wdt - 2 * wdt * i / 8, my - 2 * s * k + math.sin(math.pi * i / 8) * 17 * s * k) for i in range(9)]
    poly(d, c, top + bot[1:-1], (255, 255, 255), w=3 * s)
    line(d, c, [(hx - wdt * .86, my + 3 * s * k), (hx + wdt * .86, my + 3 * s * k)], w=1.6 * s, round_caps=False)  # teeth line
    for i in range(1, 6):
        xx = hx - wdt + 2 * wdt * i / 6
        line(d, c, [(xx, my - 1 * s), (xx, my + 3 * s * k)], w=1.2 * s, round_caps=False)
    arc(d, c, hx - wdt - 2 * s, my - 3 * s, 4 * s, 90, 250, w=2.4 * s)  # dimples at the corners
    arc(d, c, hx + wdt + 2 * s, my - 3 * s, 4 * s, -70, 90, w=2.4 * s)


def _hair_back(d, c, hx, hy, s, style, col):
    if style == "curls":
        for a in range(-160, 181, 26):
            r = math.radians(a)
            circ(d, c, hx + math.cos(r) * 60 * s, hy - 6 * s + math.sin(r) * 58 * s, 24 * s, fill=col, w=2.6 * s)
        for sx in (-1, 1):
            circ(d, c, hx + sx * 62 * s, hy + 44 * s, 22 * s, fill=col, w=2.6 * s)
    elif style == "bob":
        poly(d, c, [(hx - 66 * s, hy - 20 * s), (hx - 70 * s, hy + 44 * s), (hx - 40 * s, hy + 50 * s), (hx + 40 * s, hy + 50 * s),
                    (hx + 70 * s, hy + 44 * s), (hx + 66 * s, hy - 20 * s), (hx, hy - 66 * s)], col, w=3 * s)
    elif style == "long":
        poly(d, c, [(hx - 62 * s, hy - 24 * s), (hx - 66 * s, hy + 70 * s), (hx + 66 * s, hy + 70 * s), (hx + 62 * s, hy - 24 * s),
                    (hx, hy - 64 * s)], col, w=3 * s)
    elif style == "pony":
        ell(d, c, hx + 58 * s, hy - 30 * s, 16 * s, 30 * s, fill=col, w=2.6 * s)


def _hair_front(d, c, hx, hy, s, style, col):
    if style == "part":
        poly(d, c, [(hx - 60 * s, hy - 4 * s), (hx - 58 * s, hy - 38 * s), (hx - 20 * s, hy - 62 * s), (hx + 34 * s, hy - 58 * s),
                    (hx + 60 * s, hy - 26 * s), (hx + 60 * s, hy - 4 * s), (hx + 46 * s, hy - 30 * s), (hx - 14 * s, hy - 34 * s),
                    (hx - 50 * s, hy - 22 * s)], col, w=2.6 * s)
        line(d, c, [(hx - 20 * s, hy - 60 * s), (hx - 14 * s, hy - 36 * s)], w=2 * s, fill=shade(col, .7))
        for sx in (-1, 1):  # grey temples
            line(d, c, [(hx + sx * 58 * s, hy - 14 * s), (hx + sx * 58 * s, hy + 2 * s)], w=5 * s, fill=(170, 166, 160))
    elif style == "curls":
        for i in range(7):
            circ(d, c, hx - 48 * s + i * 16 * s, hy - 48 * s + abs(i - 3) * 5 * s, 15 * s, fill=col, w=2.4 * s)
    elif style == "bob":
        poly(d, c, [(hx - 60 * s, hy - 18 * s), (hx - 52 * s, hy - 52 * s), (hx, hy - 66 * s), (hx + 52 * s, hy - 52 * s),
                    (hx + 60 * s, hy - 18 * s)], col, w=2.6 * s)
        line(d, c, [(hx - 54 * s, hy - 18 * s), (hx + 54 * s, hy - 18 * s)], w=3 * s, fill=OUT, round_caps=False)
    elif style == "bowl":
        poly(d, c, [(hx - 62 * s, hy - 2 * s), (hx - 58 * s, hy - 44 * s), (hx, hy - 66 * s), (hx + 58 * s, hy - 44 * s),
                    (hx + 62 * s, hy - 2 * s), (hx + 40 * s, hy - 16 * s), (hx - 40 * s, hy - 16 * s)], col, w=2.6 * s)
    elif style in ("short", "long", "pony"):
        poly(d, c, [(hx - 60 * s, hy - 10 * s), (hx - 50 * s, hy - 50 * s), (hx, hy - 64 * s), (hx + 50 * s, hy - 50 * s),
                    (hx + 60 * s, hy - 10 * s), (hx + 30 * s, hy - 30 * s), (hx - 30 * s, hy - 34 * s)], col, w=2.6 * s)
    elif style == "bald":
        for sx in (-1, 1):
            ell(d, c, hx + sx * 56 * s, hy - 6 * s, 9 * s, 18 * s, fill=col, w=2 * s)


def _old_camera(d, c, x, y, s, fade=0.0, lens_k=1.0, back=False):
    """An old 1980s instant camera held level (lens towards us unless back)."""
    body = _fade((40, 40, 44), fade)
    rrect(d, c, x - 40 * s, y - 26 * s, x + 40 * s, y + 24 * s, 6 * s, fill=body, w=3 * s)
    rect(d, c, x - 40 * s, y - 8 * s, x + 40 * s, y + 2 * s, fill=_fade((196, 196, 200), fade), w=2 * s)
    rrect(d, c, x - 28 * s, y - 40 * s, x + 6 * s, y - 26 * s, 3 * s, fill=_fade((210, 210, 214), fade), w=2.4 * s)  # flash bar
    if not back:
        circ(d, c, x + 12 * s, y, 16 * s, fill=_fade((24, 24, 28), fade), w=3 * s)
        circ(d, c, x + 12 * s, y, 9 * s * lens_k, fill=_fade((70, 90, 120), fade), w=2 * s)
        circ(d, c, x + 8 * s, y - 4 * s, 3 * s, fill=(220, 230, 240), w=0)
        rect(d, c, x - 34 * s, y + 12 * s, x - 18 * s, y + 18 * s, fill=_fade((200, 60, 50), fade), w=1.4 * s)
    else:
        rect(d, c, x - 12 * s, y - 20 * s, x + 6 * s, y - 10 * s, fill=(20, 20, 24), w=1.6 * s)


def hollis(d, c, x, y, t=0.0, m="father", s=1.0, look=0.0, look_y=0.0, walk=0.0, face=0, hl=None, hr=None, cam_k=0.0,
           fade=0.18, part="all", smile=1.0, sway=0.0, **kw):
    who = m
    cfg = FAM[who]
    s = s * cfg["s"]
    f = lambda col: _fade(col, fade)
    skin = f(FSKIN)
    x = x + math.sin(t * 0.6) * sway * 6 * s

    def head(dd, cc, hx, hy, ss):
        _hair_back(dd, cc, hx, hy, ss, cfg["hairstyle"], f(cfg["hair"]))
        circ(dd, cc, hx, hy, 58 * ss, fill=skin, w=4 * ss)
        _hair_front(dd, cc, hx, hy, ss, cfg["hairstyle"], f(cfg["hair"]))
        fam_face(dd, cc, hx + (face * 10 * ss if face else 0), hy, ss, look=look, look_y=look_y, smile=smile, skin=skin)

    def torso(dd, cc, x0, sh_y, hip_y, ss):
        ck = cfg["coat"]
        top, top_d = f(cfg["top"]), f(cfg["top_d"])
        if ck > 0.5:  # a long coat over the legs
            poly(dd, cc, [(x0 - 42 * ss, hip_y), (x0 + 42 * ss, hip_y), (x0 + 50 * ss, hip_y + 52 * ss * ck), (x0 - 50 * ss, hip_y + 52 * ss * ck)],
                 top, w=3 * ss)
            line(dd, cc, [(x0, sh_y + 30 * ss), (x0, hip_y + 52 * ss * ck)], w=2.4 * ss, fill=top_d, round_caps=False)
        for i in range(3):
            circ(dd, cc, x0 + 8 * ss, sh_y + 34 * ss + i * 26 * ss, 3.4 * ss, fill=top_d, w=1.4 * ss)
        if cfg["scarf"]:
            sc = f(cfg["scarf"])
            rrect(dd, cc, x0 - 34 * ss, sh_y - 8 * ss, x0 + 34 * ss, sh_y + 12 * ss, 8 * ss, fill=sc, w=2.6 * ss)
            poly(dd, cc, [(x0 + 10 * ss, sh_y + 6 * ss), (x0 + 26 * ss, sh_y + 6 * ss), (x0 + 30 * ss, sh_y + 62 * ss), (x0 + 14 * ss, sh_y + 62 * ss)],
                 sc, w=2.6 * ss)
    style = dict(hair=f(cfg["hair"]), cap=None, top=f(cfg["top"]), top_d=f(cfg["top_d"]), legs=f(cfg["legs"]), shoe=f(cfg["shoe"]),
                 sole=f(shade(cfg["shoe"], .6)), badge=False, style="hollis", head=head, torso=torso)
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s
    hands = None
    if who == "mother":  # both hands on the camera: at her waist (0) .. at her face (1)
        k = max(0.0, min(1.0, cam_k))
        cyy = y + (-128 + (-158) * k) * s
        hands = [(x - 34 * s, cyy + 4 * s), (x + 34 * s, cyy + 4 * s)]
    if hl or hr:
        dl = hl if hl else (-70, -112)
        dr = hr if hr else (70, -112)
        if kw.get("hands_world"):  # given by hl_at / hr_at: already in the actor's scale (without this member's size)
            dl, dr = (dl[0] / cfg["s"], dl[1] / cfg["s"]), (dr[0] / cfg["s"], dr[1] / cfg["s"])
        hands = [(x + dl[0] * s, y + dl[1] * s), (x + dr[0] * s, y + dr[1] * s)]
        if who == "mother":
            hands = [hands[0], hands[1]]
    if hands is None:
        hands = [(x - 62 * s, y - 112 * s), (x + 62 * s, y - 112 * s)]
    if part == "arms":
        r = ch.person(d, c, x, y, t, style=style, s=s, face=face if face else 1, walk=walk, bob=False, hands=hands, part="arms")
    else:
        r = ch.person(d, c, x, y, t, style=style, s=s, face=face if face else 1, walk=walk, bob=False, hands=hands)
    if who == "mother" and part != "arms":
        cx_, cy_ = (hands[0][0] + hands[1][0]) / 2, (hands[0][1] + hands[1][1]) / 2 - 4 * s
        _old_camera(d, c, cx_, cy_, s * 1.05, fade=fade)
    for hx_, hy_ in hands:  # their own (photo-coloured) hands, over whatever they hold
        circ(d, c, hx_, hy_ + 4 * s, 11 * s, fill=skin, w=3 * s)
    return r


def hollis_rear(d, c, x, y, t=0.0, m="father", s=1.0, arm_out=0.0, arm_dir=1, fade=0.18, walk=0.0, cam_k=0.0, hand_to=None, hr=None, **kw):
    """Seen from behind, standing still: legs, coat, the back of the head. arm_out 0..1: the far arm lifted round
    the empty space beside him (towards +screen x)."""
    who = m
    cfg = FAM[who]
    if hr is not None and hand_to is None:
        hand_to = (hr[0] / cfg["s"], hr[1] / cfg["s"]) if kw.get("hands_world") else hr
    s = s * cfg["s"]
    f = lambda col: _fade(col, fade)
    hip_y = y - 95 * s
    sh_y = hip_y - 115 * s
    for sx, ph in ((-1, 1), (1, -1)):  # walking away from us: the feet step up and down (heel lifts)
        lift = max(0.0, ph * math.sin(t * 9.0)) * 14 * s * walk
        fy = y - lift
        limb(d, c, (x + sx * 13 * s, hip_y), (x + sx * 20 * s, fy - 14 * s), 20 * s, f(cfg["legs"]))
        poly(d, c, [(x + sx * 20 * s - 20 * s, fy - 22 * s), (x + sx * 20 * s + 18 * s, fy - 22 * s), (x + sx * 20 * s + 20 * s, fy),
                    (x + sx * 20 * s - 22 * s, fy)], f(cfg["shoe"]), w=3 * s)
    ck = cfg["coat"]
    top, top_d = f(cfg["top"]), f(cfg["top_d"])
    poly(d, c, [(x - 48 * s, sh_y), (x + 48 * s, sh_y), (x + 42 * s + 8 * s * (ck > .5), hip_y + 6 * s + 52 * s * ck * (ck > .5)),
                (x - 42 * s - 8 * s * (ck > .5), hip_y + 6 * s + 52 * s * ck * (ck > .5))], top, w=3 * s)
    line(d, c, [(x, sh_y + 10 * s), (x, hip_y + 52 * s * ck * (ck > .5))], w=2.2 * s, fill=top_d, round_caps=False)
    skin = f(FSKIN)
    hx, hy = x, sh_y - 8 * s - 58 * s
    if cfg["scarf"]:
        rrect(d, c, x - 34 * s, sh_y - 10 * s, x + 34 * s, sh_y + 10 * s, 8 * s, fill=f(cfg["scarf"]), w=2.6 * s)
    else:
        limb(d, c, (x, hy + 40 * s), (x, sh_y), 8 * s, skin)
    # arms (behind view: near side = same screen side)
    dr = 1 if arm_dir >= 0 else -1
    sl, sr = (x - dr * 44 * s, sh_y + 14 * s), (x + dr * 44 * s, sh_y + 14 * s)
    hx_, hy_ = x, sh_y - 8 * s - 58 * s
    sw = math.sin(t * 9.0) * 10 * s * walk
    if cam_k > 0:  # both hands lift the camera up in front of her face (hidden by her head; its ends stick out)
        k = cam_k
        ly = sh_y + 96 * s - (96 + 60) * s * k
        hands = [(x - (60 - 22 * k) * s, ly + 18 * s * k), (x + (60 - 22 * k) * s, ly + 18 * s * k)]
        if k > .55:
            _old_camera(d, c, hx_, hy_ + 26 * s, s * 1.1, fade=fade, back=True)
        for sh_, hd in zip((sl, sr) if dr > 0 else (sr, sl), hands):
            limb(d, c, sh_, hd, 22 * s, top)
            circ(d, c, hd[0], hd[1] + 4 * s, 11 * s, fill=skin, w=3 * s)
    else:
        el = (x - dr * 60 * s, sh_y + 100 * s + sw)
        limb(d, c, sl, el, 22 * s, top)
        circ(d, c, el[0], el[1] + 4 * s, 11 * s, fill=skin, w=3 * s)
        a = arm_out
        er = (x + dr * (62 * s + 66 * s * a), sh_y + 100 * s - 96 * s * a - sw * (1 - a))
        if hand_to:
            er = (x + hand_to[0] * s, y + hand_to[1] * s)
        limb(d, c, sr, er, 22 * s, top)
        circ(d, c, er[0], er[1] + 4 * s, 11 * s, fill=skin, w=3 * s)
    # back of the head: all hair
    st = cfg["hairstyle"]
    col = f(cfg["hair"])
    for sx in (-1, 1):
        ell(d, c, hx + sx * 58 * s, hy + 8 * s, 10 * s, 16 * s, fill=skin, w=2.6 * s)
    if st == "curls":
        _hair_back(d, c, hx, hy, s, st, col)
        circ(d, c, hx, hy, 60 * s, fill=col, w=3 * s)
        for i in range(9):
            a2 = i / 9 * 2 * math.pi
            circ(d, c, hx + math.cos(a2) * 34 * s, hy + math.sin(a2) * 34 * s, 16 * s, fill=col, w=2 * s)
    else:
        circ(d, c, hx, hy, 60 * s, fill=col, w=3 * s)
        if st in ("bob", "long"):
            poly(d, c, [(hx - 64 * s, hy), (hx - 68 * s, hy + 46 * s), (hx + 68 * s, hy + 46 * s), (hx + 64 * s, hy)], col, w=3 * s)
        if st == "part":
            ell(d, c, hx, hy + 44 * s, 40 * s, 12 * s, fill=skin, w=2.4 * s)  # the nape under short hair


def _extra_head(kind, look, scared, nico_style=False):
    e = EXTRAS[kind % len(EXTRAS)]

    def head(d, c, hx, hy, s):
        _hair_back(d, c, hx, hy, s, e["hairstyle"], _fade(e["hair"], .25))
        circ(d, c, hx, hy, 58 * s, fill=_fade((250, 250, 250), .2), w=4 * s)
        _hair_front(d, c, hx, hy, s, e["hairstyle"], _fade(e["hair"], .25))
        ey = hy + 8 * s
        for ex in (hx - 20 * s, hx + 22 * s):
            ell(d, c, ex, ey, 16 * s, 21 * s, fill=(255, 255, 255), w=3.5 * s)
            circ(d, c, ex + look * 6 * s, ey + 2 * s, 4 * s, fill=OUT, w=0)
        line(d, c, [(hx - 36 * s, ey - 26 * s), (hx - 10 * s, ey - 33 * s)], w=3.5 * s)  # worried brows
        line(d, c, [(hx + 38 * s, ey - 26 * s), (hx + 12 * s, ey - 33 * s)], w=3.5 * s)
        arc(d, c, hx, hy + 46 * s, 12 * s, 205, 335, w=3.5 * s)  # frown
    return head


def extra(d, c, x, y, t=0.0, s=1.0, kind=0, look=0.0):
    e = EXTRAS[kind % len(EXTRAS)]
    st = dict(hair=e["hair"], cap=None, top=_fade(e["top"], .25), top_d=shade(_fade(e["top"], .25), .8), legs=_fade(e["legs"], .25),
              shoe=(60, 56, 56), sole=(40, 36, 36), badge=False, style="extra", head=_extra_head(kind, look, True))
    return ch.person(d, c, x, y, t, style=st, s=s, face=1, bob=False)


def nico_in_photo(d, c, x, y, t, s, mode="scared", look=0.0, look_y=0.0, smile=1.0):
    """Nico standing in the card: scared (the first card) or with their smile painted on his face (the last one)."""
    if mode == "scared":
        return ch.nico(d, c, x, y, t, s=s, face=0, eyes="afraid", mouth="frown", look=look, bob=False)
    r = ch.nico(d, c, x, y, t, s=s, face=0, eyes="afraid", mouth="flat", look=look, bob=False)
    hx, hy = r["head"]
    ell(d, c, hx, hy + 40 * s, 16 * s, 7 * s, fill=(250, 250, 250), w=0)  # the flat mouth is covered by the smile
    my = hy + 34 * s
    wdt = 30 * s * smile
    if smile > .05:
        top = [(hx - wdt, my), (hx + wdt, my)]
        bot = [(hx + wdt - 2 * wdt * i / 8, my + math.sin(math.pi * i / 8) * 16 * s * smile) for i in range(9)]
        poly(d, c, top + bot[1:-1], (255, 255, 255), w=3 * s)
        line(d, c, [(hx - wdt * .86, my + 4 * s), (hx + wdt * .86, my + 4 * s)], w=1.6 * s, round_caps=False)
        for i in range(1, 6):
            xx = hx - wdt + 2 * wdt * i / 6
            line(d, c, [(xx, my), (xx, my + 4 * s)], w=1.2 * s, round_caps=False)
    return r


def _house_backdrop(d, c, x0, y0, x1, y1, t, fade):
    """The Hollis house behind them in the photo: white two-storey house, wreath, lights, snow, dusk."""
    w, h = x1 - x0, y1 - y0
    f = lambda col: _fade(col, fade)
    rect(d, c, x0, y0, x1, y1, fill=f((70, 84, 120)), w=0)
    for i in range(12):
        yy = y0 + i * h * .045
        rect(d, c, x0, yy, x1, yy + h * .05, fill=f(mix((60, 74, 116), (150, 130, 150), i / 12)), w=0)
    gy = y0 + h * .7
    # house
    hx0, hx1 = x0 + w * .12, x0 + w * .88
    rect(d, c, hx0, y0 + h * .3, hx1, gy, fill=f((226, 226, 220)), w=2)
    poly(d, c, [(hx0 - w * .05, y0 + h * .31), (hx1 + w * .05, y0 + h * .31), (x0 + w * .5, y0 + h * .08)], f((120, 70, 60)), w=2)
    poly(d, c, [(hx0 - w * .05, y0 + h * .31), (hx1 + w * .05, y0 + h * .31), (hx1 + w * .03, y0 + h * .27),
                (x0 + w * .5, y0 + h * .06), (hx0 - w * .03, y0 + h * .27)], f((240, 242, 248)), w=0)  # snow on the roof
    for i, wx in enumerate((.22, .4, .6, .78)):
        rect(d, c, x0 + w * (wx - .06), y0 + h * .36, x0 + w * (wx + .06), y0 + h * .46, fill=f((255, 220, 150)), w=1.6)
    rect(d, c, x0 + w * .44, y0 + h * .52, x0 + w * .56, gy, fill=f((110, 40, 40)), w=1.6)  # door
    circ(d, c, x0 + w * .5, y0 + h * .55, w * .035, fill=None, outline=f((40, 110, 60)), w=max(1.5, w * .014))  # wreath
    for i in range(18):  # lights along the eave
        xx = hx0 + (hx1 - hx0) * i / 17
        circ(d, c, xx, y0 + h * .315, max(1.2, w * .008), fill=((255, 90, 70), (255, 210, 80), (90, 210, 120), (100, 160, 255))[i % 4], w=0)
    # snow ground
    rect(d, c, x0, gy, x1, y1, fill=f((228, 232, 240)), w=0)
    for i in range(30):  # falling snow
        sx = x0 + ((i * 37.7) % 1.0 + (i * .137) % 1.0) % 1.0 * w
        sy = y0 + ((i * 53.3) % 1.0) * h * .7
        circ(d, c, sx, sy, max(1.0, w * .005), fill=(250, 250, 255), w=0)


def draw_photo(d, c, x0, y0, x1, y1, t=0.0, n_extra=0, nico=None, nico_look=0.0, nico_look_y=0.0, fam_look=0.0, fam_look_y=0.0,
               cam_k=0.0, fade=0.3, smile_nico=1.0, extra_look=0.0, arm=1.0):
    """The photo: the family in a row in front of their house, the gap (or Nico) in the middle, the extra people around."""
    w, h = x1 - x0, y1 - y0
    _house_backdrop(d, c, x0, y0, x1, y1, t, fade)
    gy = y0 + h * .93
    k = h / 1280.0 * 1.55   # sprite scale: a 1.7 m person is about 0.4 of the photo height
    # the extra people: the first ones at the ends of the front row, then rows further back (smaller, higher)
    slots = []
    front = [-.47, .47, -.6, .6]
    rows = [8, 10, 12, 14, 16]
    i = 0
    while i < n_extra:
        if i < 4:
            slots.append((0, x0 + w * (.5 + front[i]), gy, k, i))
            i += 1
            continue
        j = i - 4
        r = 0
        while j >= rows[r]:
            j -= rows[r]
            r += 1
        n = rows[r]
        sc = k * (.9 - .1 * r)
        yy = gy - h * (.06 + .055 * r)
        xx = x0 + w * (.5 + (j - (n - 1) / 2) / (n - 1) * (.86 + .04 * r) + (.02 if r % 2 else -.02))
        slots.append((-(r + 1), xx, yy, sc, i))
        i += 1
    for _, ex, ey, sc, i in sorted(slots, key=lambda q: (q[0], q[2])):
        extra(d, c, ex, ey, t, s=sc, kind=i, look=extra_look)
    order = [("boy", -.36), ("father", -.19), ("mother", .19), ("girl", .36)]
    gapx = x0 + w * .5 + w * .005
    sF = k * FAM["father"]["s"]
    fx0 = x0 + w * (.5 - .19)
    tgt = (gapx - 40 * k * .96, gy - 198 * k * .96)        # Nico's near shoulder (or the air where it would be)
    hr_full = ((tgt[0] - fx0) / sF, (tgt[1] - gy) / sF)
    hr = (lerp_(62, hr_full[0], arm), lerp_(-112, hr_full[1], arm))
    for who, dx in order:
        hollis(d, c, x0 + w * (.5 + dx), gy, t, m=who, s=k, look=fam_look, look_y=fam_look_y, hr=hr if who == "father" else None,
               cam_k=cam_k if who == "mother" else 0, fade=fade)
    if nico:
        nico_in_photo(d, c, gapx, gy + h * .01, t, k * .96, mode=nico, look=nico_look, look_y=nico_look_y, smile=smile_nico)
        if arm > 0:  # the father's hand on Nico's shoulder, in front of him
            hollis(d, c, fx0, gy, t, m="father", s=k, hr=hr, part="arms", fade=fade)
    # photo grain / fading
    glow(d, c, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col=(255, 236, 200), alpha=.08)


def lerp_(a, b, k):
    return a + (b - a) * k


ACTORS = {"hollis": hollis, "hollis_rear": hollis_rear, "extra": extra}
