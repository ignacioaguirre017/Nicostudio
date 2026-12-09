"""Backgrounds. Each set has back() (drawn before characters) and, when
something must cover characters (a blanket, a floor lip), front().
Floor line for interiors is y = 1000; characters stand around y = 1060-1150.
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow
from . import props

WALL = (44, 52, 74)
WALL2 = (40, 47, 68)
CEIL = (30, 35, 50)
FLOOR = (64, 48, 38)
FLOOR_L = (54, 40, 32)
TRIM = (70, 78, 100)


def _floor(d, c, y0=1000, col=FLOOR):
    rect(d, c, -400, y0, W + 400, H + 400, fill=col, w=0)
    for i in range(7):
        yy = y0 + 14 + i * (18 + i * 9)
        line(d, c, [(-400, yy), (W + 400, yy)], w=2, fill=shade(col, 0.82), round_caps=False)
    rnd = random.Random(7)
    for i in range(26):
        yy = y0 + rnd.random() * 270
        xx = rnd.random() * W
        line(d, c, [(xx, yy), (xx, yy + 14)], w=2, fill=shade(col, 0.82), round_caps=False)
    line(d, c, [(-400, y0), (W + 400, y0)], w=6, fill=shade(col, 0.6), round_caps=False)


def _wall(d, c, y0=170, y1=1000, col=WALL, stripes=True):
    rect(d, c, -400, y0, W + 400, y1, fill=col, w=0)
    if stripes:
        for x in range(-400, W + 400, 44):
            rect(d, c, x, y0, x + 18, y1, fill=shade(col, 1.06), w=0)
    rect(d, c, -400, y1 - 34, W + 400, y1, fill=TRIM, w=0)  # skirting board
    line(d, c, [(-400, y1 - 34), (W + 400, y1 - 34)], w=2, fill=shade(TRIM, 0.7), round_caps=False)


def _ceiling(d, c, y1=170):
    rect(d, c, -400, -400, W + 400, y1, fill=CEIL, w=0)
    rect(d, c, -400, y1 - 12, W + 400, y1, fill=shade(TRIM, 0.9), w=0)


def night_window(d, c, x0, y0, x1, y1, t=0.0, curtains=(112, 40, 48)):
    rect(d, c, x0 - 14, y0 - 14, x1 + 14, y1 + 18, fill=(78, 86, 108), w=3)
    rect(d, c, x0, y0, x1, y1, fill=(16, 24, 46), w=3)
    rect(d, c, x0, y0 + (y1 - y0) * 0.55, x1, y1, fill=(22, 32, 58), w=0)
    mx, my = x1 - (x1 - x0) * 0.28, y0 + (y1 - y0) * 0.26
    circ(d, c, mx, my, 34, fill=(40, 52, 82), w=0)
    circ(d, c, mx, my, 24, fill=(238, 236, 214), w=0)
    circ(d, c, mx - 7, my - 4, 5, fill=(214, 212, 190), w=0)
    rnd = random.Random(3)
    for i in range(14):
        sx, sy = x0 + rnd.random() * (x1 - x0), y0 + rnd.random() * (y1 - y0) * 0.5
        tw = 0.6 + 0.4 * math.sin(t * 3 + i)
        circ(d, c, sx, sy, 1.6, fill=shade((230, 230, 255), tw), w=0)
    # bare tree branch
    br = (8, 10, 18)
    line(d, c, [(x0, y1 - 40), (x0 + 60, y1 - 90), (x0 + 110, y1 - 100)], w=7, fill=br)
    line(d, c, [(x0 + 60, y1 - 90), (x0 + 80, y1 - 150)], w=5, fill=br)
    line(d, c, [(x0 + 110, y1 - 100), (x0 + 140, y1 - 132)], w=3, fill=br)
    # frame cross
    line(d, c, [((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1)], w=8, fill=(78, 86, 108), round_caps=False)
    line(d, c, [(x0, (y0 + y1) / 2), (x1, (y0 + y1) / 2)], w=8, fill=(78, 86, 108), round_caps=False)
    rect(d, c, x0 - 26, y1 + 10, x1 + 26, y1 + 26, fill=(86, 94, 116), w=3)
    if curtains:
        sway = math.sin(t * 0.8) * 4
        for side in (0, 1):
            xa = x0 - 40 if side == 0 else x1 + 40
            xb = x0 + 16 if side == 0 else x1 - 16
            poly(d, c, [(xa, y0 - 40), (xb, y0 - 40), (xb + sway * (1 if side == 0 else -1), y1 + 60), (xa, y1 + 70)],
                 curtains, w=3)
            for k in range(3):
                xx = xa + (xb - xa) * (k + 1) / 4
                line(d, c, [(xx, y0 - 30), (xx + sway * 0.6, y1 + 60)], w=2, fill=shade(curtains, 0.75))
        rect(d, c, x0 - 60, y0 - 52, x1 + 60, y0 - 40, fill=(60, 60, 70), w=2)


# ------------------------------------------------------------------ bedroom
def bedroom(d, c, t=0.0, clock="3:33", closet_open=0.0, monitor=True, dust=0.0, walkie_on=False,
            walkie_on_desk=True, closet_hole=False, **_):
    _ceiling(d, c)
    for i, (x, y) in enumerate([(120, 60), (520, 110)]):  # ceiling cracks
        line(d, c, [(x, y), (x + 30, y + 14), (x + 44, y + 8), (x + 70, y + 26)], w=2, fill=shade(CEIL, 0.6))
    _wall(d, c)
    # closet (left)
    rect(d, c, 20, 410, 180, 966, fill=(70, 54, 44), w=3)
    if closet_open > 0:
        rect(d, c, 26, 416, 174, 966, fill=(10, 10, 14), w=0)
        if closet_hole:
            poly(d, c, [(60, 700), (130, 690), (140, 790), (70, 800)], (4, 4, 6), w=2)
            for i in range(5):
                line(d, c, [(60 + i * 18, 700 - i), (66 + i * 18, 690 + (i % 2) * 8)], w=2, fill=(80, 70, 60))
        dx = 150 * closet_open
        poly(d, c, [(26 + dx, 416), (174 + dx * 0.25, 430), (174 + dx * 0.25, 950), (26 + dx, 966)], (82, 64, 52), w=3)
    else:
        rect(d, c, 34, 424, 166, 952, fill=(82, 64, 52), w=2)
        for yy in (470, 700):
            rect(d, c, 50, yy, 150, yy + 180, fill=None, outline=shade((82, 64, 52), 0.7), w=2)
        circ(d, c, 150, 700, 7, fill=(200, 180, 110), w=2)
    # window + poster
    night_window(d, c, 250, 300, 450, 560, t)
    rect(d, c, 520, 270, 640, 430, fill=(26, 28, 36), w=3)  # poster: a spaceship game
    poly(d, c, [(580, 300), (612, 380), (548, 380)], (230, 90, 60), w=2)
    circ(d, c, 580, 405, 10, fill=(255, 205, 40), w=2)
    # desk
    rect(d, c, 214, 760, 492, 782, fill=(96, 70, 50), w=3)
    for x in (226, 470):
        rect(d, c, x, 782, x + 14, 1000, fill=(80, 58, 42), w=3)
    rect(d, c, 380, 782, 470, 880, fill=(88, 64, 46), w=3)
    rect(d, c, 380, 830, 470, 834, fill=OUT, w=0)
    # monitor with game glow
    rect(d, c, 238, 620, 372, 714, fill=(18, 18, 24), w=3)
    if monitor:
        rect(d, c, 246, 628, 364, 706, fill=(40, 80, 150), w=0)
        rect(d, c, 246, 676, 364, 706, fill=(40, 120, 70), w=0)
        circ(d, c, 300 + math.sin(t * 2) * 20, 664, 8, fill=(255, 205, 40), w=0)
    rect(d, c, 296, 714, 314, 748, fill=(30, 30, 36), w=2)
    rect(d, c, 270, 746, 340, 760, fill=(30, 30, 36), w=2)
    rrect(d, c, 252, 742, 290, 758, 6, fill=(40, 40, 46), w=2)  # controller
    rect(d, c, 440, 724, 468, 760, fill=(220, 220, 225), w=2)  # mug
    arc(d, c, 470, 740, 10, -80, 80, w=3)
    # alarm clock
    rrect(d, c, 380, 724, 434, 758, 5, fill=(20, 20, 24), w=2)
    props.fit_text(d, c, clock, 384, 728, 430, 754, color=(255, 50, 40), max_px=24)
    if walkie_on_desk:
        props.walkie(d, c, 410 - 70, 720, s=0.75, t=t, on=walkie_on)
    # bed (right)
    rect(d, c, 690, 700, 712, 1000, fill=(70, 50, 40), w=3)  # headboard
    rect(d, c, 496, 860, 712, 930, fill=(220, 220, 228), w=3)  # mattress
    rect(d, c, 496, 930, 712, 1000, fill=(70, 50, 40), w=3)
    rrect(d, c, 600, 818, 692, 866, 16, fill=(240, 240, 246), w=3)  # pillow
    # sneakers on the floor (detail)
    for i, x in enumerate((120, 160)):
        poly(d, c, [(x, 1110), (x + 34, 1110), (x + 38, 1124), (x - 2, 1124)], (240, 240, 240), w=2)
        line(d, c, [(x - 2, 1122), (x + 38, 1122)], w=3, fill=(190, 55, 45))
    _floor(d, c)
    # moonlight patch on the floor
    poly(d, c, [(250, 1004), (450, 1004), (520, 1100), (290, 1100)], mix(FLOOR, (150, 160, 190), 0.25), w=0)
    if dust > 0:
        rnd = random.Random(int(t * 3))
        for i in range(int(18 * dust)):
            x = 500 + rnd.random() * 200
            y = 170 + ((t * 120 + rnd.random() * 600) % 700)
            circ(d, c, x, y, 2, fill=(170, 160, 150), w=0)


def bed_front(d, c, t=0.0, **_):
    """Blanket over Nico when he is in bed."""
    poly(d, c, [(496, 880), (560, 846), (640, 880), (712, 872), (712, 960), (496, 960)], (70, 100, 150), w=3)
    for x in (540, 600, 660):
        line(d, c, [(x, 880), (x + 10, 950)], w=2, fill=(56, 82, 126))


# ------------------------------------------------------------------ hallway
def hallway(d, c, t=0.0, hatch=0.0, eyes_in_hatch=False, ladder=0.0, dust=0.0, **_):
    _ceiling(d, c, y1=260)
    # attic hatch in the ceiling (perspective trapezoid)
    hx0, hx1, hy0, hy1 = 240, 480, 150, 220
    poly(d, c, [(hx0 + 20, hy0), (hx1 - 20, hy0), (hx1, hy1), (hx0, hy1)], (52, 56, 70), w=3)
    if hatch > 0:
        poly(d, c, [(hx0 + 26, hy0 + 4), (hx1 - 26, hy0 + 4), (hx1 - 6, hy1 - 2), (hx0 + 6, hy1 - 2)], (2, 2, 4), w=0)
        if eyes_in_hatch:
            for ex in (330, 368):
                ell(d, c, ex, 186, 7, 4, fill=(255, 236, 170), w=0)
            for i in range(4):  # fingers on the edge
                rrect(d, c, 400 + i * 14, 210, 410 + i * 14, 236, 4, fill=(190, 190, 196), w=2)
        drop = 160 * hatch
        poly(d, c, [(hx0, hy1), (hx1, hy1), (hx1 - 10, hy1 + drop), (hx0 + 10, hy1 + drop)], (70, 74, 88), w=3)
        line(d, c, [(hx1 - 20, hy1 + drop), (hx1 - 20, hy1 + drop + 60)], w=2, fill=(200, 200, 200))
        if ladder > 0:
            ly = hy1 + drop + 600 * ladder
            for x in (300, 420):
                line(d, c, [(x, hy1 + drop - 10), (x - 20 * ladder, ly)], w=10, fill=OUT)
                line(d, c, [(x, hy1 + drop - 10), (x - 20 * ladder, ly)], w=6, fill=(140, 110, 80))
            n = int(10 * ladder)
            for i in range(n):
                yy = hy1 + drop + 20 + i * 58
                line(d, c, [(300 - 2 * i, yy), (420 - 2 * i, yy)], w=8, fill=OUT)
                line(d, c, [(300 - 2 * i, yy), (420 - 2 * i, yy)], w=4, fill=(140, 110, 80))
    else:
        line(d, c, [(hx1 - 20, hy1), (hx1 - 20, hy1 + 70)], w=2, fill=(200, 200, 200))  # pull cord
        circ(d, c, hx1 - 20, hy1 + 74, 5, fill=(200, 200, 200), w=2)
    _wall(d, c, y0=260, col=WALL2)
    # doors: bedroom (open, monitor glow) and bathroom
    rect(d, c, 20, 470, 180, 966, fill=(8, 10, 18), w=3)
    poly(d, c, [(20, 470), (60, 482), (60, 954), (20, 966)], (82, 64, 52), w=3)
    poly(d, c, [(70, 966), (180, 966), (240, 1060), (90, 1060)], mix(FLOOR, (90, 120, 200), 0.3), w=0)
    rect(d, c, 560, 470, 710, 966, fill=(82, 64, 52), w=3)
    circ(d, c, 580, 720, 7, fill=(200, 180, 110), w=2)
    # crooked picture frames
    poly(d, c, [(250, 420), (360, 410), (366, 500), (256, 510)], (120, 100, 70), w=3)
    poly(d, c, [(262, 426), (352, 418), (356, 494), (266, 502)], (60, 80, 70), w=0)
    circ(d, c, 300, 470, 14, fill=(30, 40, 30), w=0)
    rect(d, c, 400, 430, 480, 540, fill=(120, 100, 70), w=3)
    rect(d, c, 410, 440, 470, 530, fill=(90, 70, 90), w=0)
    _floor(d, c)
    poly(d, c, [(250, 1010), (470, 1010), (540, 1280), (180, 1280)], (110, 46, 50), w=3)  # runner rug
    for i in range(6):
        yy = 1030 + i * 42
        line(d, c, [(240 - i * 10, yy), (480 + i * 10, yy)], w=2, fill=(140, 70, 70))
    if dust > 0:
        rnd = random.Random(int(t * 4))
        for i in range(int(16 * dust)):
            x = 260 + rnd.random() * 200
            y = 230 + ((t * 140 + rnd.random() * 500) % 600)
            circ(d, c, x, y, 2, fill=(170, 160, 150), w=0)


# ------------------------------------------------------------------ attic
def attic(d, c, t=0.0, beam=1.0, chair=True, walkie_floor=True, walkie_on=True, hatch_closed=False, **_):
    rect(d, c, -400, -400, W + 400, H + 400, fill=(26, 22, 22), w=0)
    # slanted roof
    poly(d, c, [(-400, 760), (360, 120), (1120, 760), (1120, -400), (-400, -400)], (34, 28, 26), w=0)
    for i in range(-3, 9):
        x = i * 110
        line(d, c, [(360, 120), (x, 980)], w=12, fill=(48, 38, 32))
    for yy in (320, 520, 720):
        k = (yy - 120) / 640
        line(d, c, [(360 - 400 * k * 1.2, yy), (360 + 400 * k * 1.2, yy)], w=10, fill=(52, 40, 34))
    # round window + moonlight beam
    circ(d, c, 360, 300, 52, fill=(70, 80, 110), w=6)
    circ(d, c, 360, 300, 44, fill=(20, 28, 50), w=3)
    line(d, c, [(316, 300), (404, 300)], w=4, fill=(70, 80, 110))
    line(d, c, [(360, 256), (360, 344)], w=4, fill=(70, 80, 110))
    if beam > 0:
        poly(d, c, [(330, 330), (390, 330), (470, 980), (250, 980)], mix((26, 22, 22), (120, 130, 170), 0.18 * beam), w=0)
    # covered boxes / sheets
    poly(d, c, [(30, 980), (60, 840), (150, 820), (210, 980)], (150, 146, 140), w=3)
    poly(d, c, [(540, 980), (560, 870), (650, 850), (700, 980)], (140, 136, 130), w=3)
    rect(d, c, 600, 900, 690, 980, fill=(110, 84, 60), w=3)
    # floor
    rect(d, c, -400, 980, W + 400, H + 400, fill=(70, 54, 42), w=0)
    for i in range(8):
        x = -40 + i * 110
        line(d, c, [(360 + (x - 360) * 0.6, 980), (x, H)], w=2, fill=(56, 42, 32))
    # dust layer + no footprints
    rnd = random.Random(11)
    for i in range(60):
        circ(d, c, rnd.random() * W, 990 + rnd.random() * 280, 2.2, fill=(96, 82, 70), w=0)
    if chair:
        props.chair(d, c, 360, 1040, s=1.0)
    if walkie_floor:
        props.walkie(d, c, 300, 1050, s=0.75, t=t, on=walkie_on)
    # hatch hole in the floor (front)
    if hatch_closed:
        rect(d, c, 240, 1140, 480, 1200, fill=(84, 66, 50), w=3)
    else:
        rect(d, c, 240, 1140, 480, 1200, fill=(4, 4, 6), w=3)
    # floating dust in the beam
    if beam > 0:
        rnd = random.Random(int(t * 2))
        for i in range(24):
            x = 300 + rnd.random() * 120 + math.sin(t + i) * 10
            y = 380 + rnd.random() * 580
            circ(d, c, x, y, 1.8, fill=(190, 190, 200), w=0)


def attic_front(d, c, t=0.0, **_):
    """Floor lip in front of the hatch: hides the legs of someone climbing in."""
    rect(d, c, -400, 1200, W + 400, H + 400, fill=(70, 54, 42), w=0)
    line(d, c, [(240, 1200), (480, 1200)], w=4, fill=OUT)
    for i in range(3):
        line(d, c, [(-400, 1220 + i * 22), (W + 400, 1220 + i * 22)], w=2, fill=(56, 42, 32))


# ------------------------------------------------------------------ front door
def front_door(d, c, t=0.0, knock=0.0, feet=False, porch=True, room=False, handle=0.0, **_):
    _ceiling(d, c, y1=200)
    _wall(d, c, y0=200, col=WALL2)
    sh = math.sin(t * 60) * 3 * knock
    rect(d, c, 230, 360, 490, 1000, fill=(96, 74, 56), w=0)  # frame
    rect(d, c, 246 + sh, 376, 474 + sh, 996, fill=(110, 80, 58), w=3)
    for yy in (420, 700):
        rect(d, c, 270 + sh, yy, 450 + sh, yy + 220, fill=None, outline=shade((110, 80, 58), 0.7), w=3)
    # door handle (lever) that can turn
    import math as _m
    ang = _m.radians(-handle * 50)
    circ(d, c, 440 + sh, 700, 10, fill=(210, 190, 120), w=2)
    line(d, c, [(440 + sh, 700), (440 + sh - 34 * _m.cos(ang), 700 - 34 * _m.sin(ang))], w=9, fill=OUT)
    line(d, c, [(440 + sh, 700), (440 + sh - 34 * _m.cos(ang), 700 - 34 * _m.sin(ang))], w=5, fill=(210, 190, 120))
    if not room:
        circ(d, c, 360 + sh, 460, 6, fill=(20, 20, 26), w=2)  # peephole
        line(d, c, [(440 + sh, 600), (470, 640)], w=3, fill=(180, 180, 190))  # chain
    else:  # bedroom side of the door: poster + hoodie hook
        rect(d, c, 300 + sh, 430, 420 + sh, 590, fill=(26, 28, 36), w=3)
        poly(d, c, [(360 + sh, 460), (392 + sh, 540), (328 + sh, 540)], (230, 90, 60), w=2)
        _wall_bits(d, c, t)
        _floor(d, c)
        rect(d, c, 250, 996, 470, 1004, fill=(150, 140, 110), w=0)
        if feet:
            rect(d, c, 300, 996, 340, 1004, fill=(10, 10, 12), w=0)
            rect(d, c, 380, 996, 420, 1004, fill=(10, 10, 12), w=0)
        return
    # frosted side window
    rect(d, c, 520, 420, 600, 860, fill=(78, 86, 108), w=3)
    rect(d, c, 530, 430, 590, 850, fill=(60, 66, 90) if not porch else (110, 104, 80), w=0)
    if feet:
        ell(d, c, 562, 620, 26, 60, fill=(40, 40, 46), w=0)
    # coat rack + key bowl (details)
    line(d, c, [(130, 520), (130, 1000)], w=8, fill=(60, 44, 34))
    for side in (-1, 1):
        line(d, c, [(130, 530), (130 + side * 30, 560)], w=6, fill=(60, 44, 34))
    poly(d, c, [(100, 560), (160, 560), (176, 760), (84, 760)], (60, 70, 90), w=3)
    rect(d, c, 600, 840, 700, 856, fill=(96, 70, 50), w=3)
    ell(d, c, 650, 832, 30, 10, fill=(150, 120, 90), w=2)
    _floor(d, c)
    # light gap under the door + two feet shadows
    if porch:
        rect(d, c, 250, 996, 470, 1004, fill=(255, 220, 140), w=0)
        poly(d, c, [(250, 1004), (470, 1004), (540, 1120), (180, 1120)], mix(FLOOR, (255, 220, 140), 0.15), w=0)
        if feet:
            rect(d, c, 300, 996, 340, 1004, fill=(10, 10, 12), w=0)
            rect(d, c, 380, 996, 420, 1004, fill=(10, 10, 12), w=0)
    rect(d, c, 220, 1006, 500, 1040, fill=(110, 46, 50), w=3)  # doormat


def _wall_bits(d, c, t):
    """Bedroom-side details next to the door: light switch, backpack, sneakers."""
    rrect(d, c, 520, 640, 548, 690, 4, fill=(220, 220, 214), w=2)
    rect(d, c, 530, 652, 538, 668, fill=(180, 180, 174), w=1)
    rrect(d, c, 100, 780, 200, 960, 18, fill=(60, 90, 70), w=3)  # backpack
    rrect(d, c, 116, 840, 184, 920, 10, fill=(50, 76, 60), w=2)
    line(d, c, [(120, 790), (110, 740), (190, 740), (180, 790)], w=4)
    line(d, c, [(-400, 966), (W + 400, 966)], w=1, fill=TRIM, round_caps=False)


# ------------------------------------------------------------------ house exterior
def house_ext(d, c, t=0.0, **_):
    rect(d, c, -400, -400, W + 400, H + 400, fill=(14, 20, 38), w=0)
    circ(d, c, 560, 170, 60, fill=(30, 40, 66), w=0)
    circ(d, c, 560, 170, 42, fill=(236, 234, 212), w=0)
    rnd = random.Random(5)
    for i in range(30):
        circ(d, c, rnd.random() * W, rnd.random() * 420, 1.6, fill=(200, 200, 230), w=0)
    # dead trees
    for tx, s in ((60, 1.0), (680, 0.9)):
        line(d, c, [(tx, 1000), (tx + 10 * s, 520)], w=22 * s, fill=(8, 10, 16))
        line(d, c, [(tx + 6, 640), (tx + 90 * s, 540)], w=10 * s, fill=(8, 10, 16))
        line(d, c, [(tx + 8, 580), (tx - 60 * s, 500)], w=8 * s, fill=(8, 10, 16))
    # house
    poly(d, c, [(130, 520), (360, 330), (590, 520)], (36, 34, 44), w=4)
    rect(d, c, 150, 520, 570, 1000, fill=(66, 70, 82), w=4)
    for yy in range(540, 1000, 26):
        line(d, c, [(150, yy), (570, yy)], w=2, fill=(56, 60, 72), round_caps=False)
    for (x0, y0) in ((190, 580), (450, 580)):
        rect(d, c, x0, y0, x0 + 80, y0 + 110, fill=(10, 12, 20), w=4)
        line(d, c, [(x0 + 40, y0), (x0 + 40, y0 + 110)], w=4, fill=(90, 94, 110))
    circ(d, c, 360, 430, 30, fill=(10, 12, 20), w=4)  # attic window
    for ex in (350, 370):
        ell(d, c, ex, 430, 4, 2.5, fill=(255, 236, 170), w=0)  # something watching (detail)
    # porch
    rect(d, c, 300, 760, 420, 1000, fill=(80, 58, 42), w=4)
    circ(d, c, 400, 880, 6, fill=(210, 190, 120), w=2)
    rect(d, c, 260, 740, 460, 760, fill=(50, 44, 50), w=4)
    circ(d, c, 440, 790, 12, fill=(255, 220, 140), w=3)  # porch lamp
    # for rent sign
    line(d, c, [(560, 1000), (560, 900)], w=6, fill=(90, 70, 50))
    rect(d, c, 500, 860, 640, 920, fill=(230, 226, 210), w=3)
    props.fit_text(d, c, "FOR RENT $300", 506, 866, 634, 914, color=(170, 40, 40), max_px=18)
    rect(d, c, -400, 1000, W + 400, H + 400, fill=(22, 30, 26), w=0)
    poly(d, c, [(300, 1000), (420, 1000), (480, 1280), (240, 1280)], (60, 58, 60), w=3)  # path
    rnd = random.Random(9)
    for i in range(40):  # grass tufts
        x, y = rnd.random() * W, 1010 + rnd.random() * 260
        line(d, c, [(x, y), (x - 4, y - 14)], w=2, fill=(36, 50, 40))



# ------------------------------------------------------------------ gas station (outside)
STORE_WALL = (96, 112, 104)


def _stars(d, c, n, y1, seed=5, t=0.0):
    rnd = random.Random(seed)
    for i in range(n):
        tw = 0.6 + 0.4 * math.sin(t * 2 + i)
        circ(d, c, rnd.random() * W, rnd.random() * y1, 1.6, fill=shade((210, 210, 240), tw), w=0)


def gas_ext(d, c, t=0.0, dome=False, nico_inside=True, **_):
    rect(d, c, -400, -400, W + 400, H + 400, fill=(12, 16, 32), w=0)
    _stars(d, c, 34, 520, 4, t)
    circ(d, c, 120, 150, 46, fill=(28, 36, 62), w=0)
    circ(d, c, 120, 150, 32, fill=(236, 234, 212), w=0)
    # far hills + highway
    poly(d, c, [(-400, 900), (-100, 840), (200, 880), (520, 820), (900, 870), (1120, 850), (1120, 960), (-400, 960)],
         (14, 18, 26), w=0)
    rect(d, c, -400, 930, W + 400, 1000, fill=(26, 28, 34), w=0)
    for i in range(-4, 12):
        rect(d, c, i * 90, 962, i * 90 + 44, 968, fill=(200, 170, 60), w=0)
    # tall price sign
    line(d, c, [(90, 1000), (90, 400)], w=12, fill=(50, 50, 56))
    rect(d, c, 30, 290, 150, 410, fill=(190, 40, 40), w=4)
    props.fit_text(d, c, "GAS", 38, 298, 142, 340, color=(255, 255, 255), max_px=34)
    rect(d, c, 42, 346, 138, 400, fill=(20, 24, 30), w=2)
    props.fit_text(d, c, "2.99", 46, 350, 134, 396, color=(120, 230, 140), max_px=30)
    # store building (left)
    rect(d, c, 80, 640, 340, 1000, fill=(72, 74, 84), w=4)
    rect(d, c, 70, 620, 350, 690, fill=(180, 40, 40), w=4)
    props.fit_text(d, c, "GAS & GO 24/7", 80, 628, 340, 682, color=(255, 255, 255), max_px=30)
    rect(d, c, 100, 720, 320, 900, fill=(214, 224, 196), w=4)
    for i in range(3):  # shelves inside
        rect(d, c, 112, 740 + i * 34, 170, 752 + i * 34, fill=(150, 120, 90), w=0)
    rect(d, c, 220, 846, 320, 900, fill=(150, 60, 50), w=0)  # counter seen through the glass
    rect(d, c, 250, 820, 290, 846, fill=(40, 40, 46), w=0)  # register
    rect(d, c, 96, 900, 324, 1000, fill=(72, 74, 84), w=0)
    line(d, c, [(100, 900), (320, 900)], w=4)
    line(d, c, [(210, 720), (210, 900)], w=4, fill=(90, 94, 110))
    on = (t * 3) % 1 < 0.85
    props.fit_text(d, c, "OPEN", 250, 730, 314, 760, color=(255, 70, 80) if on else (110, 50, 60), max_px=22)
    # ground
    rect(d, c, -400, 1000, W + 400, H + 400, fill=(30, 32, 38), w=0)
    # canopy + its light pool
    poly(d, c, [(330, 1000), (760, 1000), (900, 1280), (240, 1280)], (52, 54, 58), w=0)
    for x in (390, 690):
        rect(d, c, x - 12, 560, x + 12, 1000, fill=(200, 200, 205), w=3)
    rect(d, c, 300, 500, 780, 560, fill=(236, 236, 236), w=4)
    rect(d, c, 300, 536, 780, 552, fill=(190, 40, 40), w=0)
    for x in (360, 470, 580, 690):
        rect(d, c, x - 30, 560, x + 30, 568, fill=(255, 255, 230), w=2)
    rnd = random.Random(int(t * 6))
    for i in range(6):  # moths around the lights
        mx = 360 + (i * 110) % 340 + math.sin(t * 7 + i) * 18
        circ(d, c, mx, 590 + math.cos(t * 5 + i * 2) * 14, 2, fill=(230, 230, 210), w=0)
    props.pump(d, c, 450, 1000, s=0.9, num="3")
    props.pump(d, c, 640, 1000, s=0.9, num="4")
    for x in (450, 640):  # pump islands
        rect(d, c, x - 60, 1000, x + 60, 1014, fill=(120, 120, 126), w=2)
    # parking lines
    for x in (-200, 0, 200):
        line(d, c, [(x, 1100), (x - 40, 1280)], w=4, fill=(200, 200, 200))
    props.car(d, c, 600, 1110, s=0.9, t=t, dome=dome)


# ------------------------------------------------------------------ gas station (inside, behind the counter)
def store(d, c, t=0.0, clock="2:14", rr_open=0.0, rr_light=False, rr_feet=False, rr_phone=False, key=False,
          tube_flicker=False, **_):
    _ceiling(d, c)
    for x in (140, 420):  # fluorescent tubes
        on = not tube_flicker or (t * 7) % 1 < 0.8
        rect(d, c, x, 120, x + 180, 140, fill=(240, 250, 240) if on else (120, 126, 120), w=3)
    _wall(d, c, col=STORE_WALL, stripes=False)
    for yy in range(200, 960, 60):  # wall tiles
        line(d, c, [(-400, yy), (W + 400, yy)], w=1, fill=shade(STORE_WALL, 0.9), round_caps=False)
    # security camera dome
    rect(d, c, 640, 170, 660, 190, fill=(60, 60, 66), w=2)
    ell(d, c, 650, 196, 22, 14, fill=(30, 30, 36), w=3)
    on = (t * 1.2) % 1 < 0.5
    circ(d, c, 662, 198, 3, fill=(255, 50, 40) if on else (90, 30, 30), w=0)
    # restroom door (back left)
    rect(d, c, 30, 540, 210, 1000, fill=(60, 62, 66), w=3)
    rect(d, c, 50, 500, 190, 534, fill=(230, 230, 220), w=2)
    props.fit_text(d, c, "RESTROOM", 54, 502, 186, 532, color=(40, 40, 50), max_px=20)
    dx0, dx1, dy0 = 40, 200, 552
    if rr_open > 0:
        rect(d, c, dx0, dy0, dx1, 1000, fill=(4, 4, 6), w=0)
        if rr_phone:
            px, py = 168, 770
            ell(d, c, px, py, 30, 64, fill=(14, 22, 40), w=0)
            ell(d, c, px, py, 22, 44, fill=(24, 36, 64), w=0)
            for ex in (157, 179):  # eyes catching the glow
                ell(d, c, ex, 694, 5, 3.5, fill=(230, 230, 210), w=0)
            rrect(d, c, px - 14, py - 24, px + 14, py + 24, 4, fill=(120, 175, 255), w=2)
            rect(d, c, px - 10, py - 18, px + 10, py + 2, fill=(150, 160, 150), w=0)
            circ(d, c, px, py - 6, 6, fill=(250, 250, 250), w=0)
            rect(d, c, px - 8, py - 1, px + 8, py + 2, fill=(226, 98, 42), w=0)
            circ(d, c, px - 7, py - 15, 2, fill=(255, 40, 40), w=0)
            for i in range(3):
                rect(d, c, px - 10, py + 6 + i * 5, px + 6 - i * 4, py + 8 + i * 5, fill=(240, 240, 240), w=0)
            for fy in (py - 6, py + 4, py + 14):  # pale fingers around it
                rrect(d, c, px + 10, fy - 3, px + 22, fy + 3, 3, fill=(200, 200, 204), w=1.5)
        leaf = dx0 + (dx1 - dx0) * (1 - 0.8 * rr_open)
        poly(d, c, [(dx0, dy0), (leaf, dy0 + 14 * rr_open), (leaf, 1000 - 10 * rr_open), (dx0, 1000)], (70, 96, 110), w=3)
        rect(d, c, dx1, dy0 - 12, 210, 1000, fill=(60, 62, 66), w=0)
        rect(d, c, 30, dy0 - 12, 210, dy0, fill=(60, 62, 66), w=0)
        line(d, c, [(dx1, dy0), (dx1, 1000)], w=3)
    else:
        rect(d, c, dx0, dy0, dx1, 1000, fill=(70, 96, 110), w=3)
        rect(d, c, dx0 + 20, dy0 + 30, dx1 - 20, dy0 + 200, fill=None, outline=shade((70, 96, 110), 0.75), w=2)
        circ(d, c, dx1 - 18, 790, 7, fill=(200, 200, 200), w=2)
        rect(d, c, dx1 - 26, 810, dx1 - 10, 822, fill=(180, 180, 180), w=1.5)  # lock
    # restroom key board
    rect(d, c, 236, 560, 316, 640, fill=(150, 120, 90), w=3)
    props.fit_text(d, c, "KEY", 240, 564, 312, 586, color=(30, 20, 10), max_px=16)
    line(d, c, [(276, 600), (276, 612), (284, 616)], w=3, fill=(200, 200, 200))
    if key:
        rect(d, c, 270, 612, 282, 640, fill=(220, 190, 80), w=2)
        rrect(d, c, 256, 640, 296, 720, 8, fill=(140, 90, 50), w=3)  # big wooden key paddle
    # shelves behind the counter
    rect(d, c, 340, 420, 710, 820, fill=(60, 50, 44), w=3)
    rnd = random.Random(21)
    cols = [(200, 60, 50), (60, 120, 200), (240, 200, 60), (80, 170, 90), (230, 230, 230), (150, 80, 160)]
    for r_i, yy in enumerate((440, 540, 640, 740)):
        rect(d, c, 340, yy + 74, 710, yy + 82, fill=(90, 76, 64), w=2)
        x = 352
        while x < 690:
            wdt = 18 + rnd.random() * 16
            hgt = 40 + rnd.random() * 30
            rect(d, c, x, yy + 74 - hgt, x + wdt, yy + 74, fill=rnd.choice(cols), w=2)
            x += wdt + 6
    # digital clock
    rrect(d, c, 440, 290, 610, 370, 8, fill=(18, 18, 22), w=4)
    props.fit_text(d, c, clock, 450, 298, 600, 362, color=(255, 50, 40), max_px=52)
    # posters
    rect(d, c, 236, 300, 316, 420, fill=(240, 220, 90), w=3)
    props.fit_text(d, c, "HOT DOG 2 FOR 3", 242, 310, 310, 410, color=(180, 30, 30), max_px=20)
    _floor(d, c, col=(120, 120, 116))
    if rr_light and rr_open <= 0:  # light spilling from under the restroom door
        rect(d, c, dx0 + 4, 986, dx1 - 4, 1000, fill=(255, 230, 150), w=0)
        poly(d, c, [(dx0 + 4, 1003), (dx1 - 4, 1003), (dx1 + 30, 1060), (dx0 - 20, 1060)],
             mix((120, 120, 116), (255, 230, 150), 0.35), w=0)
        if rr_feet:
            for fx0 in (78, 126):
                rect(d, c, fx0, 986, fx0 + 34, 1000, fill=(8, 8, 10), w=0)
                poly(d, c, [(fx0, 1003), (fx0 + 34, 1003), (fx0 + 44, 1060), (fx0 - 6, 1060)], (60, 60, 60), w=0)


def store_counter(d, c, t=0.0, phone_stand=True, **_):
    """Counter in front of Nico (covers him from the waist down)."""
    rect(d, c, 230, 975, 800, H + 400, fill=(150, 60, 50), w=4)
    for x in range(260, 800, 90):
        line(d, c, [(x, 990), (x, 1280)], w=2, fill=(126, 48, 40))
    rect(d, c, 220, 948, 810, 978, fill=(200, 200, 196), w=4)
    rect(d, c, 300, 1030, 440, 1110, fill=(240, 240, 230), w=3)
    props.fit_text(d, c, "WE ID UNDER 21", 306, 1036, 434, 1104, color=(180, 30, 30), max_px=22)
    # cash register
    rect(d, c, 600, 890, 720, 950, fill=(40, 40, 46), w=3)
    rect(d, c, 620, 830, 700, 884, fill=(30, 30, 36), w=3)
    rect(d, c, 628, 838, 692, 876, fill=(60, 140, 90), w=0)
    rect(d, c, 640, 884, 680, 892, fill=(50, 50, 56), w=2)
    rect(d, c, 548, 912, 584, 950, fill=(200, 220, 230), w=2)  # tip jar
    props.fit_text(d, c, "TIPS", 550, 920, 582, 940, color=(40, 40, 50), max_px=12)
    if phone_stand:
        props.phone_stand(d, c, 290, 950, s=1.0, t=t)


# ------------------------------------------------------------------ gas station (inside, front window)
def store_window(d, c, t=0.0, dome=False, **_):
    _ceiling(d, c)
    rect(d, c, 140, 120, 320, 140, fill=(240, 250, 240), w=3)
    _wall(d, c, col=STORE_WALL, stripes=False)
    # glass door (left) and big window (right): the night outside
    for (x0, y0, x1, y1) in ((60, 380, 280, 1000), (320, 380, 700, 880)):
        rect(d, c, x0, y0, x1, y1, fill=(12, 16, 32), w=0)
    # what is outside the window: canopy, light pool, pump 4 and the car
    rect(d, c, 330, 390, 690, 430, fill=(220, 220, 214), w=2)
    rect(d, c, 330, 420, 690, 428, fill=(190, 40, 40), w=0)
    poly(d, c, [(330, 700), (690, 700), (690, 870), (330, 870)], (40, 42, 48), w=0)
    poly(d, c, [(380, 700), (680, 700), (690, 870), (340, 870)], (60, 62, 66), w=0)
    line(d, c, [(470, 430), (470, 700)], w=8, fill=(200, 200, 205))
    props.pump(d, c, 400, 790, s=0.6, num="4")
    props.car(d, c, 530, 860, s=0.68, t=t, dome=dome)
    rect(d, c, 70, 700, 270, 1000, fill=(28, 30, 36), w=0)  # asphalt through the door
    # frames + push bar
    rect(d, c, 60, 380, 280, 1000, fill=None, outline=(150, 154, 160), w=10)
    rect(d, c, 320, 380, 700, 880, fill=None, outline=(150, 154, 160), w=10)
    line(d, c, [(510, 380), (510, 880)], w=8, fill=(150, 154, 160), round_caps=False)
    rect(d, c, 80, 690, 260, 708, fill=(170, 174, 180), w=3)
    rect(d, c, 150, 560, 200, 610, fill=(240, 240, 230), w=2)
    props.fit_text(d, c, "PULL", 154, 566, 196, 604, color=(40, 40, 50), max_px=14)
    # glass reflections
    for (x0, y0, x1, y1) in ((100, 520, 150, 440), (110, 560, 180, 460), (360, 640, 420, 560), (540, 820, 610, 720)):
        line(d, c, [(x0, y0), (x1, y1)], w=3, fill=(90, 100, 130))
    # snack rack under the window
    rect(d, c, 330, 890, 700, 1000, fill=(80, 70, 60), w=3)
    rnd = random.Random(8)
    for i in range(9):
        x = 342 + i * 40
        poly(d, c, [(x, 990), (x + 32, 990), (x + 30, 920 + rnd.random() * 10), (x + 2, 916)],
             rnd.choice([(230, 190, 50), (200, 60, 50), (60, 120, 200), (80, 170, 90)]), w=2)
    _floor(d, c, col=(120, 120, 116))


# ------------------------------------------------------------------ elevator (inside)
STEEL = (150, 154, 164)
LEAF = (172, 176, 186)


def _corridor(d, c, kind, t, num="5"):
    """Apartment corridor seen through the open elevator doors (x 200..520, y 340..1000)."""
    if kind == "lobby":
        rect(d, c, 200, 340, 520, 1000, fill=(214, 200, 170), w=0)
        rect(d, c, 200, 820, 520, 1000, fill=(206, 200, 190), w=0)
        for x in (240, 320, 400, 480):
            line(d, c, [(x, 820), (x - 20, 1000)], w=2, fill=(176, 170, 160))
        rect(d, c, 250, 420, 470, 470, fill=(120, 90, 50), w=3)
        props.fit_text(d, c, "LOBBY", 256, 424, 464, 466, color=(240, 220, 160), max_px=30)
        circ(d, c, 450, 650, 50, fill=(60, 110, 60), w=3)  # plant
        rect(d, c, 430, 690, 470, 760, fill=(150, 80, 50), w=3)
        return
    if kind == "black":
        rect(d, c, 200, 340, 520, 1000, fill=(2, 2, 4), w=0)
        return
    other = kind == "other"
    wall = (90, 22, 22) if other else (120, 104, 84)
    wall_d = shade(wall, 0.75)
    ceil = (40, 8, 8) if other else (86, 76, 64)
    flo = (50, 14, 14) if other else (96, 60, 50)
    vx0, vx1, vy0, vy1 = 320, 400, 560, 680
    poly(d, c, [(200, 340), (520, 340), (vx1, vy0), (vx0, vy0)], ceil, w=0)
    poly(d, c, [(200, 1000), (520, 1000), (vx1, vy1), (vx0, vy1)], flo, w=0)
    poly(d, c, [(200, 340), (vx0, vy0), (vx0, vy1), (200, 1000)], wall, w=0)
    poly(d, c, [(520, 340), (vx1, vy0), (vx1, vy1), (520, 1000)], wall_d, w=0)
    # end window
    rect(d, c, vx0, vy0, vx1, vy1, fill=wall, w=0)
    rect(d, c, vx0 + 14, vy0 + 16, vx1 - 14, vy1 - 40, fill=(200, 30, 20) if other else (16, 24, 46), w=2)
    if other:
        circ(d, c, vx0 + 40, vy0 + 40, 10, fill=(20, 4, 4), w=0)  # black sun
    # side doors along both walls
    for side in (-1, 1):
        for (u0, u1) in ((0.12, 0.42), (0.6, 0.78)):
            def wallpt(u, v):
                x = 200 + (vx0 - 200) * u if side < 0 else 520 - (520 - vx1) * u
                top = 340 + (vy0 - 340) * u
                bot = 1000 - (1000 - vy1) * u
                return (x, bot - (bot - top) * v)
            q = [wallpt(u0, 0.0), wallpt(u1, 0.0), wallpt(u1, 0.7), wallpt(u0, 0.7)]
            if other:
                poly(d, c, q, (4, 2, 2), w=2)
            else:
                poly(d, c, q, (100, 70, 50), w=2)
                hx, hy = wallpt(u1 - (u1 - u0) * 0.15, 0.35)
                circ(d, c, hx, hy, 3 * (1 - u0 * 0.6), fill=(210, 190, 120), w=0)
    # ceiling lights
    for u in (0.2, 0.6):
        y = 340 + (vy0 - 340) * u
        w2 = (1 - u) * 50
        rect(d, c, 360 - w2, y + 6, 360 + w2, y + 12, fill=(255, 60, 40) if other else (255, 240, 200), w=0)
    if not other:
        props.fit_text(d, c, num, 214, 400, 274, 470,
                       color=(230, 220, 190), max_px=60)


def elevator(d, c, t=0.0, doors=0.0, floor="1", arrow=0, outside="hall", lit=(), reflect=0.0,
             reflect_smile=False, red=False, panel_glow=None, **_):
    if isinstance(floor, float):
        floor = str(int(round(floor)))
    # ceiling with light panel
    rect(d, c, -400, -400, W + 400, 200, fill=(70, 72, 80), w=0)
    rect(d, c, 140, 90, 580, 150, fill=(255, 120, 100) if red else (250, 246, 226), w=4)
    for x in range(160, 580, 40):
        line(d, c, [(x, 92), (x, 148)], w=2, fill=(220, 210, 190) if not red else (220, 90, 80))
    rect(d, c, -400, 190, W + 400, 204, fill=(110, 112, 120), w=0)
    # back (door) wall: brushed steel
    rect(d, c, -400, 200, W + 400, 1000, fill=STEEL, w=0)
    for x in range(-400, W + 400, 22):
        line(d, c, [(x, 204), (x, 996)], w=1, fill=shade(STEEL, 0.95), round_caps=False)
    # side walls in perspective
    poly(d, c, [(-400, -400), (60, 200), (60, 1000), (-400, H + 400)], shade(STEEL, 0.8), w=3)
    poly(d, c, [(W + 400, -400), (660, 200), (660, 1000), (W + 400, H + 400)], shade(STEEL, 0.8), w=3)
    for x0, x1 in ((60, 190), (530, 660)):  # handrails
        line(d, c, [(x0, 770), (x1, 770)], w=10, fill=OUT)
        line(d, c, [(x0, 770), (x1, 770)], w=6, fill=(210, 200, 170))
    # door opening + what is outside
    rect(d, c, 186, 326, 534, 1000, fill=(110, 114, 122), w=4)
    if doors > 0.01:
        _corridor(d, c, outside, t, num=str(floor))
    gap = 160 * max(0.0, min(1.0, doors))
    for (x0, x1) in ((200, 360 - gap), (360 + gap, 520)):
        if x1 - x0 > 1:
            rect(d, c, x0, 340, x1, 1000, fill=LEAF, w=3)
            for x in range(int(x0) + 10, int(x1), 26):
                line(d, c, [(x, 344), (x, 996)], w=1, fill=shade(LEAF, 0.94), round_caps=False)
    if doors < 0.02 and reflect > 0:
        from . import characters as ch
        col = mix(LEAF, (70, 72, 84), 0.42 * reflect)
        ch.woman(d, c, 300, 990, t, s=0.95, look="smile" if reflect_smile else "hidden", alpha_col=col)
        if reflect_smile:  # the eye glints in the reflection
            ell(d, c, 300 + 10 * 0.95, 990 - 404 * 0.95, 8, 10, fill=mix(LEAF, (255, 255, 255), 0.5), w=0)
            circ(d, c, 300 + 10 * 0.95, 990 - 404 * 0.95, 2.2, fill=(30, 30, 36), w=0)
    line(d, c, [(186, 1000), (534, 1000)], w=4)
    # floor indicator
    props.floor_display(d, c, 290, 240, 430, 310, floor, arrow=arrow, red=red)
    # button panel
    props.elevator_buttons(d, c, 566, 600, 636, 900, lit=lit, pressed=panel_glow)
    # floor: rubber with diamond plate dots
    rect(d, c, -400, 1000, W + 400, H + 400, fill=(54, 54, 60), w=0)
    rect(d, c, 186, 1000, 534, 1014, fill=(180, 180, 186), w=2)
    for yy in range(1030, 1280, 34):
        for xx in range(0, 720, 34):
            line(d, c, [(xx + (yy // 34 % 2) * 17, yy), (xx + 10 + (yy // 34 % 2) * 17, yy - 6)], w=2,
                 fill=(70, 70, 78))


# ------------------------------------------------------------------ apartment lobby
def lobby(d, c, t=0.0, doors=1.0, clock="12:07", floor="1", **_):
    rect(d, c, -400, -400, W + 400, 170, fill=(150, 130, 100), w=0)
    for x in (200, 520):  # ceiling lamps
        line(d, c, [(x, 0), (x, 100)], w=3)
        poly(d, c, [(x - 40, 140), (x + 40, 140), (x + 20, 100), (x - 20, 100)], (240, 220, 160), w=3)
    _wall(d, c, col=(196, 178, 140), stripes=True)
    # elevator (left): frame, display, cab interior
    rect(d, c, 30, 540, 270, 1000, fill=(120, 110, 96), w=4)
    rect(d, c, 44, 556, 256, 1000, fill=(150, 154, 164), w=3)  # cab back wall
    for x in range(50, 256, 20):
        line(d, c, [(x, 560), (x, 996)], w=1, fill=(140, 144, 154), round_caps=False)
    rect(d, c, 44, 556, 256, 576, fill=(250, 246, 226), w=0)  # cab light
    props.floor_display(d, c, 100, 480, 200, 530, floor, arrow=0)
    rrect(d, c, 286, 740, 306, 790, 4, fill=(170, 170, 176), w=2)  # call button
    circ(d, c, 296, 765, 6, fill=(255, 200, 90), w=1.5)
    # mailboxes
    rect(d, c, 330, 560, 450, 780, fill=(150, 120, 60), w=3)
    for i in range(4):
        for j in range(3):
            rect(d, c, 338 + j * 38, 568 + i * 52, 370 + j * 38, 612 + i * 52, fill=(176, 146, 80), w=2)
    # clock + key cabinet behind the desk
    circ(d, c, 600, 400, 50, fill=(240, 236, 220), w=4)
    hh, mm = (int(v) for v in clock.split(":"))
    a_m = math.radians(mm * 6 - 90)
    a_h = math.radians((hh % 12 + mm / 60) * 30 - 90)
    line(d, c, [(600, 400), (600 + 38 * math.cos(a_m), 400 + 38 * math.sin(a_m))], w=4)
    line(d, c, [(600, 400), (600 + 24 * math.cos(a_h), 400 + 24 * math.sin(a_h))], w=6)
    rect(d, c, 640, 560, 712, 700, fill=(110, 80, 56), w=3)
    for i in range(3):
        for j in range(2):
            circ(d, c, 658 + j * 34, 590 + i * 40, 4, fill=(220, 190, 80), w=1)
    # glass entrance far right? night outside through a small window
    rect(d, c, 480, 300, 540, 470, fill=(16, 24, 46), w=4)
    # floor: marble tiles
    _floor(d, c, col=(200, 194, 182))
    rnd = random.Random(4)
    for i in range(10):
        x, y = rnd.random() * W, 1010 + rnd.random() * 260
        line(d, c, [(x, y), (x + 30, y + 8), (x + 50, y + 4)], w=1, fill=(170, 164, 152))
    # potted plant
    rect(d, c, 452, 920, 500, 1000, fill=(150, 80, 50), w=3)
    for a in (-0.9, -0.4, 0.1, 0.6, 1.1):
        line(d, c, [(476, 920), (476 + math.sin(a) * 60, 920 - math.cos(a) * 90)], w=12, fill=OUT)
        line(d, c, [(476, 920), (476 + math.sin(a) * 60, 920 - math.cos(a) * 90)], w=8, fill=(60, 120, 60))


def lobby_front(d, c, t=0.0, doors=1.0, desk=True, **_):
    gap = 106 * max(0.0, min(1.0, doors))
    for (x0, x1) in ((44, 150 - gap), (150 + gap, 256)):
        if x1 - x0 > 1:
            rect(d, c, x0, 556, x1, 1000, fill=LEAF, w=3)
    if desk:
        rect(d, c, 500, 900, 760, 1080, fill=(110, 76, 52), w=4)
        rect(d, c, 490, 884, 770, 906, fill=(140, 100, 70), w=4)
        for x in (540, 620, 700):
            rect(d, c, x - 26, 930, x + 26, 1050, fill=None, outline=(90, 62, 42), w=3)
        # lamp + logbook
        line(d, c, [(530, 884), (530, 830)], w=4)
        poly(d, c, [(506, 836), (554, 836), (544, 808), (516, 808)], (60, 110, 70), w=3)
        poly(d, c, [(690, 884), (750, 884), (744, 872), (696, 872)], (220, 220, 210), w=2)


# ------------------------------------------------------------------ Old Mill Road (night drive through cornfields)
SKY_N = (10, 14, 30)
CORN = (46, 70, 40)
PAINT = (44, 50, 66)


def _sky(d, c, t, dawn=0.0, y1=1000, seed=11, moon=(590, 190)):
    """Night sky with stars and moon; dawn 0..1 warms it into a sunrise gradient."""
    if dawn > 0:
        top, hor = mix((20, 28, 60), (120, 160, 210), dawn), mix((40, 46, 80), (250, 184, 130), dawn)
        n = 48
        for i in range(n):
            ya = -400 + (y1 + 400) * i / n
            rect(d, c, -400, ya, W + 400, ya + (y1 + 400) / n + 2, fill=mix(top, hor, (i / (n - 1)) ** 1.6), w=0)
        glow(d, c, circle=(170, y1 - 40, 160), col=(255, 226, 160), alpha=0.5 * dawn, blur=60)
        return
    rect(d, c, -400, -400, W + 400, y1, fill=SKY_N, w=0)
    rect(d, c, -400, y1 - 220, W + 400, y1, fill=mix(SKY_N, (30, 38, 66), 0.5), w=0)
    rnd = random.Random(seed)
    for i in range(46):
        tw = 0.55 + 0.45 * math.sin(t * 2.3 + i * 1.7)
        circ(d, c, -100 + rnd.random() * (W + 200), -200 + rnd.random() * (y1 - 160), 1.5 + (i % 3) * 0.4,
             fill=shade((215, 215, 245), tw), w=0)
    if moon:
        mx, my = moon
        glow(d, c, circle=(mx, my, 80), col=(120, 130, 170), alpha=0.25, blur=30)
        circ(d, c, mx, my, 34, fill=(236, 234, 212), w=0)
        circ(d, c, mx - 9, my - 6, 6, fill=(214, 212, 190), w=0)
        circ(d, c, mx + 10, my + 9, 4, fill=(214, 212, 190), w=0)


def _stalk(d, c, x, y, h, s=1.0, col=CORN, sway=0.0, ear=False):
    """One corn stalk standing at (x, y), h tall, with leaves and a tassel."""
    mid, top = (x + sway * 0.4, y - h * 0.55), (x + sway, y - h)
    line(d, c, [(x, y), mid, top], w=6 * s + 3, fill=OUT)
    line(d, c, [(x, y), mid, top], w=6 * s, fill=col)
    for fy, side in ((0.28, 1), (0.44, -1), (0.6, 1), (0.76, -1), (0.88, 1)):
        bx, by = x + sway * fy, y - h * fy
        pts = [(bx, by), (bx + side * 34 * s + sway * 0.2, by - 30 * s), (bx + side * 64 * s + sway * 0.4, by + 6 * s)]
        line(d, c, pts, w=5 * s + 3, fill=OUT)
        line(d, c, pts, w=5 * s, fill=shade(col, 1.12 if side > 0 else 0.92))
    if ear:
        ex, ey = x + sway * 0.5 - 9 * s, y - h * 0.5
        ell(d, c, ex, ey, 7 * s, 18 * s, fill=(170, 160, 80), w=2.5 * s)
        line(d, c, [(ex, ey - 18 * s), (ex - 4 * s, ey - 28 * s)], w=2 * s, fill=(150, 110, 60))
    for dx in (-9, 0, 9):
        line(d, c, [top, (top[0] + dx * s, top[1] - 22 * s + abs(dx) * 0.6 * s)], w=2.5 * s, fill=(176, 154, 86))


def _row(d, c, t, y, h, s, spacing, col, off=0.0, seed=1, rustle=0.0, rustle_x=(9999, 9999), ears=False):
    rnd = random.Random(seed)
    span = W + 2 * spacing + 200
    n = int(span / spacing) + 1
    for i in range(n):
        jx, jh = rnd.random() * spacing * 0.4, rnd.random()
        x = (i * spacing + jx + off) % span - spacing - 100
        sway = math.sin(t * 1.1 + i * 0.9) * 6 * s
        if rustle > 0 and rustle_x[0] <= x <= rustle_x[1]:
            sway += math.sin(t * 23 + i * 2.1) * 16 * s * rustle
        _stalk(d, c, x, y + jh * 8, h * (0.9 + 0.18 * jh), s, col, sway, ear=ears and i % 2 == 0)


def _ufo(d, c, x, y, t, n_on=3, k=1.0, s=1.0):
    """Three white lights in a triangle on a barely visible dark craft. n_on: how many lights are on."""
    poly(d, c, [(x - 96 * s, y + 22 * s), (x + 96 * s, y + 22 * s), (x, y - 56 * s)], (8, 10, 20), outline=(26, 30, 48), w=2)
    pulse = 0.85 + 0.15 * math.sin(t * 6)
    for i, (lx, ly) in enumerate(((x - 72 * s, y + 12 * s), (x + 72 * s, y + 12 * s), (x, y - 36 * s))):
        if i >= n_on:
            circ(d, c, lx, ly, 8 * s, fill=(30, 32, 44), w=0)
            continue
        glow(d, c, circle=(lx, ly, 46 * s), col=(230, 240, 255), alpha=0.42 * k * pulse, blur=16 * s)
        circ(d, c, lx, ly, 10 * s, fill=mix(SKY_N, (255, 255, 250), k), w=0)


def _beam(d, c, x, y, gx, gy, k=1.0, top_w=40, bot_w=170):
    glow(d, c, [(x - top_w, y), (x + top_w, y), (gx + bot_w, gy), (gx - bot_w, gy)], col=(214, 232, 255),
         alpha=0.34 * k, blur=12)
    glow(d, c, [(x - top_w * 0.4, y), (x + top_w * 0.4, y), (gx + bot_w * 0.45, gy), (gx - bot_w * 0.45, gy)],
         col=(255, 255, 255), alpha=0.22 * k, blur=8)
    glow(d, c, circle=(gx, gy, bot_w), col=(225, 238, 255), alpha=0.3 * k, blur=20)


def _road_car(d, c, x, y, s, t, headlights=1.0, driver=True, exhaust=True):
    """The sedan (props.car, facing left) with a small driver silhouette and working headlights."""
    if headlights > 0:  # light cone on the road in front of the car
        fx_, fy_ = x - 172 * s, y - 63 * s
        glow(d, c, [(fx_, fy_ - 6), (fx_ - 560, fy_ - 60), (fx_ - 560, y + 30), (fx_, fy_ + 10)],
             col=(255, 240, 190), alpha=0.28 * headlights, blur=14)
    props.car(d, c, x, y, s=s, t=t, exhaust=exhaust)
    if driver:
        hx, hy = x - 14 * s, y - 106 * s
        circ(d, c, hx, hy, 11 * s, fill=(44, 48, 62), w=0)
        poly(d, c, [(hx - 12 * s, hy - 4 * s), (hx - 9 * s, hy - 12 * s), (hx + 2 * s, hy - 15 * s),
                    (hx + 12 * s, hy - 8 * s), (hx + 12 * s, hy - 2 * s)], (6, 6, 8), w=0)
        poly(d, c, [(hx - 11 * s, hy - 7 * s), (hx - 24 * s, hy - 5 * s), (hx - 22 * s, hy - 1 * s),
                    (hx - 10 * s, hy - 3 * s)], (6, 6, 8), w=0)
    if headlights > 0:
        circ(d, c, x - 166 * s, y - 63 * s, 9 * s, fill=mix((60, 60, 64), (255, 248, 210), headlights), w=0)
        glow(d, c, circle=(x - 166 * s, y - 63 * s, 26 * s), col=(255, 246, 210), alpha=0.5 * headlights, blur=8)
        glow(d, c, circle=(x + 170 * s, y - 68 * s, 22 * s), col=(255, 40, 30), alpha=0.35 * headlights, blur=8)


def road(d, c, t=0.0, moving=0.0, car=True, car_x=360, car_s=1.25, headlights=1.0, driver=True, engine=True,
         ufo=0.0, ufo_x=360, ufo_y=300, ufo_n=3, beam=0.0, beam_x=None, sign=False, sign_x=560, dawn=0.0, **_):
    """Old Mill Road at night, side view. moving: scroll speed of the world (keep it constant inside a shot);
    the car faces left, so the world scrolls to the right. Road surface y 960..1110, car wheels on y 1080."""
    off = moving * t * 420.0
    _sky(d, c, t, dawn=dawn, y1=960, moon=None if dawn else (130, 170))
    # far tree line + farm silhouette
    hill = mix((12, 18, 26), (70, 70, 80), dawn)
    poly(d, c, [(-400, 800), (-120, 780), (60, 790), (240, 770), (420, 786), (620, 768), (1120, 790), (1120, 900), (-400, 900)],
         hill, w=0)
    bx = (500 + off * 0.15) % 1400 - 300
    rect(d, c, bx, 720, bx + 60, 800, fill=hill, w=0)  # silo
    ell(d, c, bx + 30, 720, 30, 14, fill=hill, w=0)
    poly(d, c, [(bx + 80, 800), (bx + 80, 750), (bx + 120, 724), (bx + 160, 750), (bx + 160, 800)], hill, w=0)  # barn
    if not dawn:
        rect(d, c, bx + 112, 760, bx + 126, 774, fill=(255, 210, 120), w=0)  # one lit window far away
    if ufo > 0:
        _ufo(d, c, ufo_x, ufo_y, t, n_on=int(round(ufo_n)), k=ufo)
    # power poles (behind the corn)
    for i in range(4):
        px = (i * 520 + off * 0.6) % 2080 - 300
        line(d, c, [(px, 940), (px, 520)], w=10, fill=mix((20, 18, 18), (90, 70, 60), dawn))
        line(d, c, [(px - 50, 548), (px + 50, 548)], w=7, fill=mix((20, 18, 18), (90, 70, 60), dawn))
    for wy in (552, 566):
        line(d, c, [(-400, wy + 30), (W + 400, wy + 30)], w=2, fill=mix((26, 26, 30), (80, 70, 70), dawn))
    corn = mix((30, 46, 30), (78, 110, 60), dawn)
    _row(d, c, t, 900, 190, 0.6, 34, shade(corn, 0.8), off * 0.5, seed=3)
    _row(d, c, t, 962, 250, 0.75, 46, corn, off * 0.8, seed=4)
    # fence posts on the far side of the road
    for i in range(9):
        fx_ = (i * 120 + off) % 1080 - 180
        rect(d, c, fx_ - 6, 920, fx_ + 6, 968, fill=mix((40, 32, 26), (110, 84, 60), dawn), w=2)
    line(d, c, [(-400, 934), (W + 400, 934)], w=2, fill=(60, 60, 64))
    # road
    asphalt = mix((34, 36, 42), (96, 94, 96), dawn)
    rect(d, c, -400, 962, W + 400, 1110, fill=asphalt, w=0)
    line(d, c, [(-400, 972), (W + 400, 972)], w=3, fill=(170, 170, 160), round_caps=False)
    line(d, c, [(-400, 1100), (W + 400, 1100)], w=3, fill=(170, 170, 160), round_caps=False)
    for i in range(10):
        dx = (i * 160 + off) % 1600 - 400
        rect(d, c, dx, 1032, dx + 80, 1040, fill=(210, 176, 60), w=0)
    rnd = random.Random(12)
    for i in range(14):  # cracks
        cx_ = (rnd.random() * 1600 + off) % 1600 - 400
        cy_ = 985 + rnd.random() * 100
        line(d, c, [(cx_, cy_), (cx_ + 14, cy_ + 4), (cx_ + 22, cy_ + 2)], w=2, fill=shade(asphalt, 0.7))
    # near shoulder: grass + the warning sign
    grass = mix((20, 30, 22), (90, 130, 70), dawn)
    rect(d, c, -400, 1110, W + 400, H + 400, fill=grass, w=0)
    rnd = random.Random(13)
    for i in range(60):
        gx = (rnd.random() * 1600 + off) % 1600 - 400
        gy = 1120 + rnd.random() * 170
        line(d, c, [(gx, gy), (gx - 5, gy - 16)], w=2, fill=shade(grass, 1.5))
        line(d, c, [(gx + 4, gy), (gx + 8, gy - 12)], w=2, fill=shade(grass, 1.3))
    if beam > 0:
        bxx = car_x if beam_x is None else beam_x
        _beam(d, c, ufo_x, ufo_y + 20, bxx, 1090, beam, bot_w=200)
    if car:
        _road_car(d, c, car_x, 1080, car_s, t, headlights=headlights, driver=driver, exhaust=engine)
    if sign:
        sx = sign_x + off
        line(d, c, [(sx - 70, 1200), (sx - 70, 1010)], w=10, fill=(90, 70, 50))
        line(d, c, [(sx + 70, 1200), (sx + 70, 1010)], w=10, fill=(90, 70, 50))
        poly(d, c, [(sx - 130, 1000), (sx + 126, 992), (sx + 132, 1108), (sx - 126, 1114)], (226, 220, 196), w=4)
        for k in range(3):  # wood grain
            line(d, c, [(sx - 120, 1030 + k * 30), (sx + 120, 1026 + k * 30)], w=1, fill=(196, 188, 160))
        props.fit_text(d, c, "IF THE LIGHTS FOLLOW YOU, DON'T STOP", sx - 116, 1004, sx + 116, 1104,
                       color=(170, 30, 30), max_px=30)


def road_front(d, c, t=0.0, fingers=0.0, finger_x=360, **_):
    """Long grey fingers reaching down from the light (in front of everything)."""
    if fingers <= 0:
        return
    tip = -80 + 560 * fingers
    for i, dx in enumerate((-54, -18, 18, 54)):
        x = finger_x + dx
        curl = math.sin(t * 2 + i) * 6
        pts = [(x * 0.6 + finger_x * 0.4, -120), (x + curl, tip - 220), (x + dx * 0.25 + curl, tip - 90),
               (x + dx * 0.4 + curl * 1.5, tip)]
        line(d, c, pts, w=19, fill=OUT)
        line(d, c, pts, w=13, fill=(150, 158, 172))
        for q in pts[1:3]:
            line(d, c, [(q[0] - 5, q[1]), (q[0] + 5, q[1])], w=2, fill=(110, 116, 130))


# ------------------------------------------------------------------ inside Nico's car (seen through the driver window)
CAR_WIN = [(190, 470), (600, 470), (600, 800), (90, 800)]
CAR_BODY = [(1120, 396), (184, 396), (150, 410), (10, 800), (-400, 830), (-400, 1180), (1120, 1180)]


def car_side(d, c, t=0.0, ufo=0.0, ufo_n=3, glow_k=0.0, dash=1.0, clock="1:12", **_):
    """Close-up of the driver's side: Nico sits at x=320, y=960 (pose 'drive') and is seen through the window.
    The car body is the front layer, so he is always clipped by the door and the pillars."""
    _sky(d, c, t, y1=1180, seed=21, moon=(640, 150))
    # One single corn row on the far side of the car. It is shorter than the car, so above the roof
    # there is only sky, and the window shows exactly the same stalks (same field, same height).
    _row(d, c, t, 652, 96, 0.6, 36, (28, 42, 28), 0, seed=8)
    rect(d, c, -400, 1180, W + 400, H + 400, fill=(34, 36, 42), w=0)
    outside = d._image.copy()
    line(d, c, [(-400, 1220), (W + 400, 1220)], w=3, fill=(150, 150, 140), round_caps=False)
    # interior (only the window shows it)
    rect(d, c, -100, 440, 760, 840, fill=(16, 18, 26), w=0)
    rect(d, c, -100, 440, 760, 500, fill=(30, 32, 40), w=0)  # roof liner
    far_win = [(230, 508), (590, 508), (590, 650), (170, 650)]
    from PIL import Image, ImageDraw
    m = Image.new("L", d._image.size, 0)
    ImageDraw.Draw(m).polygon([c.p(*q) for q in far_win], fill=255)
    d._image.paste(Image.blend(outside, Image.new("RGB", outside.size, (10, 14, 26)), 0.35), (0, 0), m)  # tinted glass
    line(d, c, far_win + [far_win[0]], w=3, fill=OUT)
    if ufo > 0:
        _ufo(d, c, 470, 560, t, n_on=int(round(ufo_n)), k=ufo, s=0.38)
    rect(d, c, -100, 650, 760, 840, fill=(26, 28, 36), w=0)  # far door panel
    line(d, c, [(170, 690), (590, 690)], w=3, fill=(40, 42, 52))
    # dashboard with a glowing clock
    poly(d, c, [(-100, 700), (150, 690), (186, 740), (186, 840), (-100, 840)], (22, 22, 28), w=3)
    rrect(d, c, 122, 748, 180, 780, 6, fill=(6, 10, 8), w=2)
    if dash > 0:
        props.fit_text(d, c, clock, 126, 750, 176, 778, color=mix((20, 40, 24), (110, 255, 150), dash), max_px=24)
    # rear-view mirror
    line(d, c, [(240, 500), (236, 524)], w=5, fill=(40, 40, 48))
    rrect(d, c, 184, 520, 276, 548, 8, fill=(40, 42, 50), w=3)
    rect(d, c, 192, 526, 268, 542, fill=(60, 70, 96), w=0)
    # driver seat behind Nico
    poly(d, c, [(356, 640), (440, 620), (470, 840), (360, 840)], (52, 40, 36), w=3)
    rrect(d, c, 372, 560, 446, 618, 16, fill=(58, 44, 40), w=3)
    line(d, c, [(400, 618), (400, 640)], w=6, fill=(90, 90, 96))


def car_side_front(d, c, t=0.0, grip=True, glow_k=0.0, **_):
    from PIL import Image, ImageDraw
    # steering wheel (edge-on) in front of Nico, his hand gripping the rim
    ell(d, c, 204, 766, 24, 64, fill=None, outline=OUT, w=13)
    ell(d, c, 204, 766, 24, 64, fill=None, outline=(88, 90, 102), w=7)
    line(d, c, [(204, 766), (168, 800)], w=10, fill=(30, 30, 36))
    if grip:
        circ(d, c, 210, 708, 11, fill=(250, 250, 250), w=3)
    # car body with the window cut out
    img = d._image
    layer = Image.new("RGB", img.size, PAINT)
    ld = ImageDraw.Draw(layer)
    poly(ld, c, [(-400, 1000), (1120, 1000), (1120, 1180), (-400, 1180)], shade(PAINT, 0.8), w=0)
    line(ld, c, [(-400, 902), (1120, 890)], w=3, fill=shade(PAINT, 0.65), round_caps=False)  # body crease
    line(ld, c, [(-400, 906), (1120, 894)], w=2, fill=shade(PAINT, 1.4), round_caps=False)
    line(ld, c, [(640, 800), (640, 1180)], w=4, fill=(14, 14, 18), round_caps=False)  # door seam
    line(ld, c, [(640, 470), (640, 800)], w=4, fill=(14, 14, 18), round_caps=False)
    rect(ld, c, 602, 470, 660, 806, fill=(18, 18, 22), w=0)  # B-pillar
    rect(ld, c, 660, 470, 1120, 800, fill=(14, 16, 24), w=0)  # tinted rear window
    rrect(ld, c, 500, 860, 590, 884, 10, fill=shade(PAINT, 1.25), w=3)  # handle
    rect(ld, c, 520, 866, 572, 878, fill=(16, 16, 20), w=0)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    md.polygon([c.p(*q) for q in CAR_BODY], fill=255)
    md.polygon([c.p(*q) for q in CAR_WIN], fill=0)
    img.paste(layer, (0, 0), mask)
    line(d, c, [(184, 396), (1120, 396)], w=4, fill=OUT, round_caps=False)
    line(d, c, [(184, 396), (150, 410), (10, 800), (-400, 830)], w=4, fill=OUT)
    line(d, c, CAR_WIN + [CAR_WIN[0]], w=9, fill=(10, 10, 14))
    line(d, c, [(80, 812), (620, 812)], w=8, fill=(150, 156, 168), round_caps=False)  # chrome sill
    # side mirror
    poly(d, c, [(10, 760), (96, 744), (110, 800), (20, 812)], PAINT, w=3)
    poly(d, c, [(22, 768), (90, 756), (100, 794), (30, 804)], (60, 70, 96), w=2)
    # front wheel
    circ(d, c, 30, 1250, 150, fill=(10, 10, 12), w=3)
    circ(d, c, 30, 1250, 70, fill=(90, 92, 100), w=3)
    # glass glare
    glow(d, c, [(330, 470), (380, 470), (250, 800), (200, 800)], col=(200, 215, 240), alpha=0.07)
    glow(d, c, [(400, 470), (414, 470), (284, 800), (270, 800)], col=(200, 215, 240), alpha=0.06)
    if glow_k > 0:  # white light pouring from above
        glow(d, c, [(-400, -400), (1120, -400), (1120, 900), (-400, 900)], col=(225, 235, 255), alpha=0.32 * glow_k,
             blur=0)


# ------------------------------------------------------------------ the cornfield
def cornfield(d, c, t=0.0, moving=0.0, rustle=0.0, peek=0.0, peek_x=520, clearing=False, glow_k=0.0, dawn=0.0,
              ufo=0.0, **_):
    """Deep in the corn at night. moving scrolls the rows left (Nico running right; keep constant in a shot).
    clearing=True: a perfect circle of flattened corn. Characters stand on y 1080..1200."""
    off = -moving * t * 380.0
    _sky(d, c, t, dawn=dawn, y1=800, seed=31, moon=(560, 160) if not clearing else (140, 150))
    if ufo > 0:
        _ufo(d, c, 360, 150, t, k=ufo, s=1.2)
    rect(d, c, -400, 760, W + 400, H + 400, fill=(30, 26, 22), w=0)
    if not clearing:
        _row(d, c, t, 800, 300, 0.6, 40, (26, 40, 26), off * 0.4, seed=5)
        if peek > 0:  # the copy's face between the stalks
            import engine.characters as ch
            ch._head(d, c, peek_x, 600 + (1 - peek) * 60, 58 * 0.75, 0.75, -1, -1, 0.0, "blank", "grin", ch.NICO, t)
        _row(d, c, t, 900, 470, 0.85, 72, (38, 58, 34), off * 0.7, seed=6, rustle=rustle, rustle_x=(430, 760))
        for i in range(8):  # furrows
            y = 920 + i * 26
            line(d, c, [(-400, y), (W + 400, y)], w=2, fill=(24, 20, 18), round_caps=False)
        _row(d, c, t, 1010, 640, 1.1, 150, (46, 70, 40), off, seed=7, ears=True)
    else:
        _row(d, c, t, 820, 300, 0.6, 34, (26, 40, 26), 0, seed=5)
        _row(d, c, t, 900, 440, 0.85, 56, (38, 58, 34), 0, seed=9)
        straw = mix((62, 66, 42), (150, 150, 100), glow_k)
        ell(d, c, 360, 1110, 560, 210, fill=straw, w=0)
        for r in range(6):  # the swirl pressed into the corn
            arc(d, c, 360, 1110 + r * 6, 80 + r * 80, 190 + r * 9, 350 - r * 4, w=3, fill=shade(straw, 0.75))
        rnd = random.Random(4)
        for i in range(30):  # flattened stalks
            a = rnd.random() * math.pi * 2
            rr = 60 + rnd.random() * 380
            x, y = 360 + math.cos(a) * rr, 1110 + math.sin(a) * rr * 0.36
            line(d, c, [(x, y), (x + math.sin(a) * 40, y - math.cos(a) * 14)], w=3, fill=shade(straw, 0.85))
    if glow_k > 0:
        _beam(d, c, 360, 150, 360, 1110, glow_k, top_w=70, bot_w=320)


def cornfield_front(d, c, t=0.0, clearing=False, moving=0.0, **_):
    off = -moving * t * 380.0 * 1.3
    if clearing:
        for x, a in ((40, 0.3), (130, -0.2), (600, 0.25), (690, -0.35)):
            line(d, c, [(x, 1290), (x + 120 * a, 1220), (x + 220 * a, 1200)], w=9, fill=OUT)
            line(d, c, [(x, 1290), (x + 120 * a, 1220), (x + 220 * a, 1200)], w=6, fill=(90, 96, 60))
        return
    for i in range(6):  # big corn leaves right in front of the camera
        x = (i * 190 + off) % 1140 - 210
        sway = math.sin(t * 1.4 + i) * 8
        side = 1 if i % 2 else -1
        tipx = x + side * 170 + sway
        poly(d, c, [(x - 10, 1330), (x + side * 40 + sway * 0.5, 1214), (tipx, 1190),
                    (x + side * 70 + sway * 0.5, 1236), (x + 14, 1330)], (30, 48, 28), w=3)
        line(d, c, [(x + 2, 1320), (x + side * 50 + sway * 0.5, 1222), (tipx - side * 10, 1194)], w=2,
             fill=(44, 66, 40))


# ------------------------------------------------------------------ a sunny street the next morning
def street_day(d, c, t=0.0, car=True, **_):
    """Morning on Nico's street: his house and car on the left, Mrs. Ortiz's porch on the right
    (porch floor y = 950). Ground y = 1000 onwards."""
    for i in range(40):
        ya = -400 + 1400 * i / 40
        rect(d, c, -400, ya, W + 400, ya + 1400 / 40 + 2, fill=mix((110, 170, 230), (250, 220, 180), (i / 39) ** 1.5), w=0)
    glow(d, c, circle=(600, 300, 140), col=(255, 240, 190), alpha=0.45, blur=50)
    circ(d, c, 600, 300, 46, fill=(255, 246, 210), w=0)
    for cx_, cy_ in ((140, 200), (400, 140)):  # clouds
        drift = math.sin(t * 0.1) * 10
        for dx, r in ((-40, 30), (0, 42), (44, 32)):
            circ(d, c, cx_ + dx + drift, cy_, r, fill=(250, 250, 255), w=0)
    for i in range(3):  # birds
        bx = (i * 230 + t * 40) % 900 - 100
        by = 360 + i * 40 + math.sin(t * 3 + i) * 8
        line(d, c, [(bx - 12, by - 6), (bx, by), (bx + 12, by - 6)], w=3, fill=(40, 40, 50))
    # Nico's house (left)
    poly(d, c, [(-120, 560), (150, 380), (420, 560)], (150, 70, 60), w=4)
    rect(d, c, -100, 560, 400, 1000, fill=(226, 206, 160), w=4)
    for yy in range(590, 1000, 30):
        line(d, c, [(-100, yy), (400, yy)], w=2, fill=(206, 186, 140), round_caps=False)
    rect(d, c, 20, 640, 120, 740, fill=(150, 190, 220), w=4)
    line(d, c, [(70, 640), (70, 740)], w=3, fill=(240, 240, 240))
    rect(d, c, 60, 800, 380, 1000, fill=(236, 230, 214), w=4)  # garage door
    for yy in (850, 900, 950):
        line(d, c, [(60, yy), (380, yy)], w=3, fill=(196, 190, 176), round_caps=False)
    # neighbour's house (right) with porch
    poly(d, c, [(400, 600), (600, 470), (820, 600)], (70, 80, 100), w=4)
    rect(d, c, 420, 600, 800, 950, fill=(170, 200, 210), w=4)
    rect(d, c, 640, 700, 720, 940, fill=(120, 80, 60), w=4)  # door
    circ(d, c, 706, 830, 5, fill=(220, 200, 120), w=2)
    rect(d, c, 470, 680, 580, 780, fill=(150, 190, 220), w=4)
    line(d, c, [(525, 680), (525, 780)], w=3, fill=(240, 240, 240))
    rect(d, c, 440, 950, 800, 1000, fill=(150, 120, 96), w=4)  # porch floor
    for i in range(3):
        rect(d, c, 440, 960 + i * 14, 800, 966 + i * 14, fill=(130, 102, 80), w=0)
    for px in (450, 790):
        rect(d, c, px - 8, 640, px + 8, 950, fill=(236, 236, 236), w=3)
    rect(d, c, 420, 620, 800, 640, fill=(236, 236, 236), w=3)
    rrect(d, c, 740, 900, 784, 950, 6, fill=(170, 90, 60), w=3)  # flower pot
    for k in range(3):
        circ(d, c, 750 + k * 12, 890 - (k % 2) * 8, 8, fill=(230, 90, 110), w=2)
    # ground: driveway, sidewalk, lawn
    rect(d, c, -400, 1000, W + 400, H + 400, fill=(96, 156, 82), w=0)
    poly(d, c, [(40, 1000), (400, 1000), (440, 1280), (-40, 1280)], (176, 176, 172), w=3)
    rect(d, c, -400, 1150, W + 400, 1190, fill=(206, 206, 200), w=0)
    rnd = random.Random(17)
    for i in range(40):
        gx, gy = 420 + rnd.random() * 320, 1010 + rnd.random() * 260
        if 1145 < gy < 1195:
            continue
        line(d, c, [(gx, gy), (gx - 4, gy - 12)], w=2, fill=(70, 126, 62))
    # mailbox
    line(d, c, [(680, 1250), (680, 1150)], w=8, fill=(90, 70, 50))
    rrect(d, c, 640, 1106, 720, 1150, 14, fill=(60, 70, 90), w=3)
    rect(d, c, 712, 1100, 718, 1128, fill=(220, 50, 40), w=0)
    if car:
        props.car(d, c, 220, 1110, s=0.95, t=t, exhaust=False)


# ------------------------------------------------------------------ Northgate Mall at night (ep005)
MALL_FLOOR = (150, 150, 156)
SHUTTER = (96, 100, 110)
BULBS = [(255, 70, 60), (255, 210, 60), (70, 200, 110), (80, 150, 255), (255, 140, 220)]


def _shutter(d, c, x0, y0, x1, y1, sign=None, sign_col=(200, 60, 60)):
    """A closed store: sign board on top, rolled-down metal grille."""
    rect(d, c, x0, y0, x1, y0 + 46, fill=(30, 30, 38), w=3)
    if sign:
        props.fit_text(d, c, sign, x0 + 8, y0 + 6, x1 - 8, y0 + 40, color=shade(sign_col, 0.75), max_px=28)
    rect(d, c, x0, y0 + 46, x1, y1, fill=SHUTTER, w=3)
    for yy in range(int(y0) + 56, int(y1), 14):
        line(d, c, [(x0 + 2, yy), (x1 - 2, yy)], w=2, fill=shade(SHUTTER, 0.8), round_caps=False)
    rect(d, c, (x0 + x1) / 2 - 16, y1 - 18, (x0 + x1) / 2 + 16, y1 - 8, fill=(60, 62, 70), w=2)  # padlock bar


def _tree(d, c, x, y, h, t=0.0, on=1.0, flicker=False, s=1.0):
    """Big mall Christmas tree, base at (x, y)."""
    rect(d, c, x - 16 * s, y - 40 * s, x + 16 * s, y, fill=(90, 60, 40), w=3)
    tiers = 4
    for i in range(tiers):
        ty0 = y - 40 * s - h * i / tiers * 0.95
        wdt = (h * 0.36) * (1 - i / tiers * 0.8)
        poly(d, c, [(x - wdt, ty0), (x + wdt, ty0), (x, ty0 - h * 0.42)], (26, 70, 44), w=3)
        for k in range(5):
            line(d, c, [(x - wdt * 0.8 + k * wdt * 0.4, ty0 - 6), (x - wdt * 0.6 + k * wdt * 0.3, ty0 - 30 * s)], w=2,
                 fill=(20, 54, 34))
    rnd = random.Random(17)
    blink = (not flicker) or (t * 9) % 1 < 0.55
    for i in range(34):
        u = rnd.random()
        yy = y - 50 * s - u * h * 0.95
        wdt = h * 0.34 * (1 - u * 0.85)
        xx = x + (rnd.random() * 2 - 1) * wdt * (0.9 - 0.4 * ((yy * 7) % 1))
        col = BULBS[i % len(BULBS)]
        lit = on * (0.55 + 0.45 * math.sin(t * 2.5 + i * 1.3)) if blink else 0.0
        if lit > 0.05:
            glow(d, c, circle=(xx, yy, 13 * s), col=col, alpha=0.5 * lit, blur=6 * s)
        circ(d, c, xx, yy, 4.5 * s, fill=mix((40, 40, 46), col, lit), w=1.5)
    for i in range(8):  # ornaments
        u = rnd.random()
        yy = y - 60 * s - u * h * 0.85
        xx = x + (rnd.random() * 2 - 1) * h * 0.3 * (1 - u * 0.85)
        circ(d, c, xx, yy, 8 * s, fill=[(200, 40, 50), (220, 190, 70), (70, 110, 200)][i % 3], w=2)
    sy = y - 40 * s - h * 0.95 - h * 0.08
    star = [(x + math.cos(math.pi / 2 + k * math.pi / 5) * (22 if k % 2 == 0 else 9) * s,
             sy - math.sin(math.pi / 2 + k * math.pi / 5) * (22 if k % 2 == 0 else 9) * s) for k in range(10)]
    if on > 0.1 and blink:
        glow(d, c, circle=(x, sy, 34 * s), col=(255, 230, 140), alpha=0.4 * on, blur=10)
    poly(d, c, star, mix((90, 80, 40), (255, 220, 90), on if blink else 0.2), w=2)
    for gx, gw, gc in ((-60, 46, (60, 110, 200)), (-6, 54, (200, 50, 60)), (50, 40, (230, 200, 70))):
        rect(d, c, x + gx * s, y - gw * 0.8 * s, x + (gx + gw) * s, y, fill=gc, w=3)
        line(d, c, [(x + (gx + gw / 2) * s, y - gw * 0.8 * s), (x + (gx + gw / 2) * s, y)], w=4, fill=(250, 240, 220))


def _throne(d, c, x, y):
    """Santa's red velvet chair (front view), floor at y; seat at y-170."""
    gold = (210, 170, 70)
    poly(d, c, [(x - 120, y - 160), (x - 110, y - 420), (x - 70, y - 480), (x, y - 500), (x + 70, y - 480),
                (x + 110, y - 420), (x + 120, y - 160)], gold, w=4)
    poly(d, c, [(x - 102, y - 166), (x - 94, y - 410), (x - 60, y - 460), (x, y - 478), (x + 60, y - 460),
                (x + 94, y - 410), (x + 102, y - 166)], (150, 20, 34), w=3)
    for k in (-50, 0, 50):  # tufted buttons
        for j in (300, 380):
            circ(d, c, x + k, y - j, 5, fill=(110, 12, 24), w=0)
    rect(d, c, x - 120, y - 180, x + 120, y - 150, fill=(170, 26, 40), w=3)  # seat cushion
    for side in (-1, 1):  # arms
        rrect(d, c, x + side * 150 - 26, y - 250, x + side * 150 + 26, y - 150, 10, fill=(150, 20, 34), w=3)
        rrect(d, c, x + side * 150 - 32, y - 262, x + side * 150 + 32, y - 238, 10, fill=gold, w=3)
        rect(d, c, x + side * 150 - 16, y - 150, x + side * 150 + 16, y, fill=gold, w=3)
    rect(d, c, x - 120, y - 150, x + 120, y - 120, fill=(130, 18, 30), w=3)
    for side in (-1, 1):
        rect(d, c, x + side * 100 - 12, y - 120, x + side * 100 + 12, y, fill=gold, w=3)


def mall(d, c, t=0.0, tree=1.0, tree_flicker=False, spot=1.0, booth_flash=0.0, keys=True, strip=False,
         shops=0.0, **_):
    """Northgate Mall's main court after closing: Santa's village in the middle (chair at x=360, floor y=990),
    the Christmas tree on the left, the photo booth on the right, the janitor cart in front of the tree."""
    # ceiling + skylight
    rect(d, c, -400, -400, W + 400, 170, fill=(22, 24, 34), w=0)
    for i, x in enumerate(range(-200, 960, 160)):
        poly(d, c, [(x, 30), (x + 130, 30), (x + 120, 120), (x + 10, 120)], (18, 26, 52), w=3)
        line(d, c, [(x + 65, 30), (x + 65, 120)], w=2, fill=(40, 44, 60))
    circ(d, c, 520, 70, 16, fill=(220, 220, 200), w=0)  # moon through the skylight
    for i in range(3):  # giant hanging snowflakes
        sx, sy = 120 + i * 240, 150 + (i % 2) * 40
        line(d, c, [(sx, 0), (sx, sy - 30)], w=1.5, fill=(140, 140, 150))
        rot = t * 0.2 + i
        for k in range(3):
            a = rot + k * math.pi / 3
            line(d, c, [(sx - math.cos(a) * 30, sy - math.sin(a) * 30), (sx + math.cos(a) * 30, sy + math.sin(a) * 30)],
                 w=4, fill=(200, 210, 230))
    # upper level: shops behind a glass railing
    rect(d, c, -400, 170, W + 400, 560, fill=(48, 50, 62), w=0)
    _shutter(d, c, -60, 230, 170, 520, "TOY BARN", (230, 90, 60))
    _shutter(d, c, 230, 230, 480, 520, "SHOE CITY", (90, 160, 230))
    _shutter(d, c, 540, 230, 780, 520, "PRETZEL CO", (240, 200, 70))
    rect(d, c, -400, 520, W + 400, 580, fill=(70, 80, 100), w=0)  # glass railing
    for x in range(-400, W + 400, 60):
        line(d, c, [(x, 520), (x, 580)], w=2, fill=(110, 120, 140), round_caps=False)
    line(d, c, [(-400, 516), (W + 400, 516)], w=7, fill=(170, 174, 184), round_caps=False)
    rect(d, c, -400, 580, W + 400, 610, fill=(36, 38, 48), w=0)
    # garland along the railing
    for i in range(-3, 10):
        x0 = i * 100
        arc(d, c, x0 + 50, 520, 50, 10, 170, w=6, fill=(30, 80, 50))
        circ(d, c, x0, 524, 6, fill=(200, 40, 50), w=0)
    # lower level back wall + shops
    rect(d, c, -400, 610, W + 400, 1000, fill=(58, 60, 72), w=0)
    _shutter(d, c, -40, 660, 170, 990, None)
    _shutter(d, c, 550, 660, 760, 990, None)
    if shops > 0:  # emergency light above a store
        glow(d, c, circle=(600, 650, 40), col=(120, 255, 140), alpha=0.3 * shops, blur=10)
    rect(d, c, 572, 636, 628, 652, fill=(60, 200, 90), w=2)
    props.fit_text(d, c, "EXIT", 574, 637, 626, 651, color=(240, 255, 240), max_px=12)
    # Santa's village: backdrop arch + banner
    poly(d, c, [(170, 1000), (170, 700), (210, 650), (360, 620), (510, 650), (550, 700), (550, 1000)], (40, 70, 110), w=4)
    for i in range(16):  # painted snowflakes on the backdrop
        rnd_x, rnd_y = 190 + (i * 97) % 340, 680 + (i * 53) % 280
        line(d, c, [(rnd_x - 6, rnd_y), (rnd_x + 6, rnd_y)], w=2, fill=(170, 190, 220))
        line(d, c, [(rnd_x, rnd_y - 6), (rnd_x, rnd_y + 6)], w=2, fill=(170, 190, 220))
    for bx in (220, 500):
        line(d, c, [(bx, 516), (bx, 440)], w=3, fill=(170, 174, 184))
    rrect(d, c, 196, 400, 524, 452, 14, fill=(200, 36, 44), w=4)
    props.fit_text(d, c, "PHOTOS WITH SANTA", 206, 404, 514, 448, color=(255, 240, 200), max_px=30)
    if spot > 0:
        glow(d, c, [(330, 170), (390, 170), (520, 1000), (200, 1000)], col=(255, 240, 200), alpha=0.16 * spot, blur=16)
    _throne(d, c, 360, 990)
    # fake snow platform
    poly(d, c, [(150, 1000), (190, 968), (280, 958), (440, 960), (530, 970), (580, 1000)], (226, 232, 240), w=3)
    # Christmas tree (left)
    _tree(d, c, 90, 1000, 560, t, on=tree, flicker=tree_flicker)
    # photo booth (right)
    rect(d, c, 590, 640, 714, 1000, fill=(180, 30, 40), w=4)
    rect(d, c, 600, 700, 660, 990, fill=(110, 20, 30), w=3)  # curtain
    for x in range(606, 660, 12):
        line(d, c, [(x, 704), (x + 2, 986)], w=2, fill=(90, 14, 22))
    rrect(d, c, 586, 600, 718, 646, 8, fill=(250, 220, 90), w=4)
    props.fit_text(d, c, "PHOTO", 592, 604, 712, 642, color=(150, 30, 30), max_px=26)
    rect(d, c, 668, 860, 704, 870, fill=(20, 20, 24), w=2)  # print slot
    if strip:
        rect(d, c, 674, 868, 698, 930, fill=(246, 244, 236), w=2)
    glow(d, c, circle=(686, 760, 14), col=(255, 255, 255), alpha=0.25 + 0.75 * booth_flash, blur=6)
    circ(d, c, 686, 760, 9, fill=mix((200, 200, 190), (255, 255, 255), booth_flash), w=2)
    if booth_flash > 0:
        glow(d, c, circle=(686, 760, 420), col=(255, 255, 255), alpha=0.45 * booth_flash, blur=60)
    # floor: shiny tiles with reflections
    _floor_tiles(d, c, 1000)
    for x, col in ((90, (255, 210, 90)), (360, (200, 40, 50)), (650, (200, 40, 50))):
        glow(d, c, [(x - 30, 1004), (x + 30, 1004), (x + 22, 1160), (x - 22, 1160)], col=col, alpha=0.12, blur=10)
    # velvet rope on candy-cane posts
    for px in (150, 570):
        line(d, c, [(px, 1060), (px, 960)], w=12, fill=OUT)
        for k in range(5):
            line(d, c, [(px, 1060 - k * 20), (px, 1050 - k * 20)], w=8, fill=(240, 240, 240) if k % 2 else (210, 40, 50),
                 round_caps=False)
        arc(d, c, px + (12 if px < 360 else -12), 960, 12, 180, 360, w=8, fill=(210, 40, 50))
    pts = [(150, 975)] + [(150 + 420 * i / 10, 975 + math.sin(math.pi * i / 10) * 44) for i in range(1, 10)] + [(570, 975)]
    line(d, c, pts, w=11, fill=OUT)
    line(d, c, pts, w=7, fill=(150, 20, 34))
    props.janitor_cart(d, c, 110, 1150, s=0.9, keys=keys, t=t)
    props.wet_floor(d, c, 640, 1170, s=0.9)
    # dust in the spotlight
    if spot > 0:
        rnd = random.Random(int(t * 2))
        for i in range(14):
            x = 260 + rnd.random() * 200 + math.sin(t + i) * 8
            y = 200 + rnd.random() * 700
            circ(d, c, x, y, 1.6, fill=(230, 220, 190), w=0)


def _floor_tiles(d, c, y0, col=MALL_FLOOR):
    rect(d, c, -400, y0, W + 400, H + 400, fill=col, w=0)
    for i in range(8):
        yy = y0 + 10 + i * (14 + i * 8)
        line(d, c, [(-400, yy), (W + 400, yy)], w=2, fill=shade(col, 0.85), round_caps=False)
    for k in range(-8, 9):
        line(d, c, [(360 + k * 70, y0), (360 + k * 150, H + 100)], w=2, fill=shade(col, 0.85), round_caps=False)
    line(d, c, [(-400, y0), (W + 400, y0)], w=5, fill=shade(col, 0.55), round_caps=False)


def mall_doors(d, c, t=0.0, chain=True, reflect_santa=0.0, **_):
    """The mall's glass entrance from inside: chained push bars, snowy parking lot outside."""
    rect(d, c, -400, -400, W + 400, 300, fill=(26, 28, 38), w=0)
    rect(d, c, -400, 300, W + 400, 1000, fill=(58, 60, 72), w=0)
    rect(d, c, 150, 236, 570, 290, fill=(30, 30, 38), w=3)
    props.fit_text(d, c, "NORTHGATE MALL", 160, 242, 560, 284, color=(220, 60, 60), max_px=36)
    x0, x1, y0, y1 = 90, 630, 330, 1000
    # outside: night lot with snow
    rect(d, c, x0, y0, x1, y1, fill=(14, 18, 34), w=0)
    rect(d, c, x0, 760, x1, y1, fill=(190, 198, 214), w=0)  # snowy lot
    for lx in (200, 520):  # lamp posts with orange light
        line(d, c, [(lx, 760), (lx, 520)], w=6, fill=(30, 32, 40))
        rect(d, c, lx - 20, 512, lx + 20, 524, fill=(40, 40, 46), w=2)
        glow(d, c, [(lx - 14, 524), (lx + 14, 524), (lx + 90, 780), (lx - 90, 780)], col=(255, 180, 90), alpha=0.22, blur=10)
    for cx_, cc in ((300, (70, 50, 60)), (470, (50, 66, 90))):  # snowed-in cars, far away
        rect(d, c, cx_ - 64, 768, cx_ + 64, 800, fill=cc, w=3)
        poly(d, c, [(cx_ - 40, 768), (cx_ - 26, 744), (cx_ + 30, 744), (cx_ + 44, 768)], shade(cc, 0.7), w=3)
        poly(d, c, [(cx_ - 46, 770), (cx_ - 30, 738), (cx_ + 34, 738), (cx_ + 50, 770), (cx_ + 30, 760), (cx_ - 20, 762)],
             (235, 240, 248), w=2)
        for wx in (-40, 40):
            circ(d, c, cx_ + wx, 802, 11, fill=(16, 16, 18), w=2)
    rnd = random.Random(int(t * 10) % 1000)
    for i in range(60):  # falling snow
        sx = x0 + (i * 53 + t * 20) % (x1 - x0)
        sy = y0 + (i * 97 + t * 90) % (y1 - y0)
        circ(d, c, sx, sy, 2.2, fill=(230, 236, 250), w=0)
    # the dark mall behind Nico, reflected in the glass: the tree's lights...
    rnd2 = random.Random(9)
    for i in range(12):
        gx, gy = 120 + rnd2.random() * 140, 560 + rnd2.random() * 300
        glow(d, c, circle=(gx, gy, 8), col=BULBS[i % len(BULBS)], alpha=0.25 * (0.6 + 0.4 * math.sin(t * 2.5 + i)), blur=4)
    if reflect_santa > 0:  # ...and, far behind him, something red standing very still
        a = 0.3 * reflect_santa
        glow(d, c, [(486, 610), (530, 610), (540, 760), (476, 760)], col=(200, 40, 50), alpha=a, blur=3)
        glow(d, c, circle=(508, 592, 18), col=(240, 220, 210), alpha=a, blur=2)
        glow(d, c, [(492, 596), (524, 596), (516, 640), (500, 640)], col=(250, 250, 250), alpha=a, blur=2)
        glow(d, c, [(490, 578), (528, 578), (512, 548)], col=(200, 40, 50), alpha=a, blur=2)
    # reflections of the mall on the glass
    glow(d, c, [(x0, y0), (x0 + 120, y0), (x0 + 40, y1), (x0, y1)], col=(120, 130, 160), alpha=0.07)
    glow(d, c, [(400, y0), (440, y0), (360, y1), (330, y1)], col=(120, 130, 160), alpha=0.07)
    # frames
    rect(d, c, x0, y0, x1, y1, fill=None, outline=(150, 154, 164), w=14)
    line(d, c, [(360, y0), (360, y1)], w=14, fill=(150, 154, 164), round_caps=False)
    for (a, b) in ((x0, 360), (360, x1)):
        rect(d, c, a + 24, 680, b - 24, 700, fill=(190, 194, 204), w=3)  # push bars
    rect(d, c, 220, 420, 330, 500, fill=(240, 236, 226), w=2)
    props.fit_text(d, c, "HOLIDAY HOURS 10 AM - 9 PM", 226, 426, 324, 494, color=(40, 40, 50), max_px=18)
    if chain:
        for i in range(14):  # a chain looped through both bars
            cx_ = 250 + i * 17
            ell(d, c, cx_, 690 + math.sin(i * 0.9) * 6, 10, 6, fill=None, outline=(170, 170, 176), w=3)
        rrect(d, c, 340, 700, 380, 744, 6, fill=(200, 170, 70), w=3)
        arc(d, c, 360, 702, 12, 180, 360, w=5, fill=(170, 170, 176))
        circ(d, c, 360, 722, 4, fill=OUT, w=0)
    _floor_tiles(d, c, 1000)
    glow(d, c, [(x0, 1004), (x1, 1004), (x1 + 80, 1200), (x0 - 80, 1200)], col=(140, 150, 190), alpha=0.12, blur=20)


def booth_bg(d, c, t=0.0, vend=1.0, **_):
    """Behind the photo booth (the east end of the court): closed arcade, a humming vending machine."""
    rect(d, c, -400, -400, W + 400, 170, fill=(22, 24, 34), w=0)
    rect(d, c, -400, 170, W + 400, 1000, fill=(30, 32, 42), w=0)
    _shutter(d, c, 420, 240, 760, 540, "GAME ZONE", (120, 200, 255))
    rect(d, c, -400, 560, W + 400, 610, fill=(60, 68, 88), w=0)
    line(d, c, [(-400, 558), (W + 400, 558)], w=6, fill=(140, 144, 156), round_caps=False)
    for i in range(-3, 10):
        arc(d, c, i * 100 + 50, 562, 50, 10, 170, w=6, fill=(30, 80, 50))
    _shutter(d, c, 640, 650, 800, 990, None)
    # vending machine glowing in the dark
    rect(d, c, 470, 700, 600, 1000, fill=(40, 60, 120), w=4)
    on = vend * (0.85 + 0.15 * (math.sin(t * 30) > 0.9))
    rect(d, c, 484, 714, 560, 900, fill=mix((30, 40, 60), (200, 230, 255), on), w=3)
    for r in range(4):
        for k in range(3):
            rect(d, c, 490 + k * 24, 724 + r * 44, 506 + k * 24, 754 + r * 44,
                 fill=[(220, 60, 60), (240, 200, 60), (60, 160, 90)][(r + k) % 3], w=1.5)
    rect(d, c, 568, 760, 592, 800, fill=(20, 24, 30), w=2)
    rect(d, c, 490, 930, 580, 960, fill=(14, 16, 22), w=2)
    glow(d, c, circle=(522, 820, 150), col=(150, 190, 255), alpha=0.16 * vend, blur=40)
    _floor_tiles(d, c, 1000)
    glow(d, c, [(470, 1004), (600, 1004), (640, 1140), (440, 1140)], col=(150, 190, 255), alpha=0.1 * vend, blur=12)


def booth_front(d, c, t=0.0, flash=0.0, fingers=0.0, **_):
    """The photo booth itself, seen from its side (x 60..420): covers whatever stands behind it."""
    rect(d, c, 60, 330, 420, 1000, fill=(176, 28, 38), w=4)
    rect(d, c, 60, 330, 420, 380, fill=(250, 220, 90), w=4)
    props.fit_text(d, c, "PHOTO BOOTH", 70, 336, 410, 374, color=(150, 30, 30), max_px=34)
    rect(d, c, 110, 430, 370, 760, fill=(240, 232, 214), w=4)  # the ad on the side
    props.fit_text(d, c, "4 PHOTOS $5", 120, 440, 360, 490, color=(180, 30, 40), max_px=34)
    import engine.characters as ch
    from PIL import Image, ImageDraw
    img = d._image
    layer = img.copy()
    ld = ImageDraw.Draw(layer)
    rect(ld, c, 130, 500, 350, 740, fill=(120, 26, 36), w=0)
    ch.santa(ld, c, 240, 850, 0.0, s=0.55, eyes="normal")
    m = Image.new("L", img.size, 0)
    a, b = c.p(130, 500), c.p(350, 740)
    ImageDraw.Draw(m).rectangle([a[0], a[1], b[0], b[1]], fill=255)
    img.paste(layer, (0, 0), m)
    rect(d, c, 130, 500, 350, 740, fill=None, w=3)
    rect(d, c, 380, 820, 420, 840, fill=(20, 20, 24), w=2)  # slot
    for yy in range(800, 1000, 40):
        line(d, c, [(64, yy), (416, yy)], w=2, fill=(150, 22, 32), round_caps=False)
    if fingers > 0:  # long white-gloved fingers curling over the top edge, one after another
        for j in range(4):
            k = max(0.0, min(1.0, fingers * 4 - j))
            if k <= 0:
                continue
            fx_ = 150 + j * 26
            pts = [(fx_ - 6, 300), (fx_, 322), (fx_ + 4, 322 + 50 * k), (fx_ + 2, 330 + 70 * k)]
            line(d, c, pts, w=19, fill=OUT)
            line(d, c, pts, w=13, fill=(244, 242, 236))
    # flash lamp on the front edge
    circ(d, c, 420, 520, 12, fill=mix((210, 210, 200), (255, 255, 255), flash), w=3)
    if flash > 0:
        glow(d, c, circle=(420, 520, 600), col=(255, 255, 255), alpha=0.6 * flash, blur=80)


# ------------------------------------------------------------------ Lake Marrow, frozen (ep006)
ICE = (20, 34, 50)
ICE_L = (54, 80, 104)
SNOW = (214, 224, 238)


def _pines(d, c, y, h, n=14, seed=3, col=(8, 12, 18), x0=-400, x1=W + 400):
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + rnd.random() * 0.6) / n
        hh = h * (0.6 + 0.6 * rnd.random())
        for k in range(3):
            ty = y - hh * k * 0.28
            wd = hh * 0.22 * (1 - k * 0.25)
            poly(d, c, [(x - wd, ty), (x + wd, ty), (x, ty - hh * 0.5)], col, w=0)


def _ice_surface(d, c, y0, y1, t, seed=4, moon_x=None):
    """Clear black ice with snow drifts, white cracks and trapped bubbles."""
    n = 30
    for i in range(n):
        ya = y0 + (y1 - y0) * i / n
        rect(d, c, -400, ya, W + 400, ya + (y1 - y0) / n + 2, fill=mix(ICE_L, ICE, (i / (n - 1)) ** 0.5), w=0)
    if moon_x is not None:  # moon reflection streak
        glow(d, c, [(moon_x - 14, y0), (moon_x + 14, y0), (moon_x + 70, y1), (moon_x - 70, y1)], col=(170, 190, 220),
             alpha=0.12, blur=16)
    rnd = random.Random(seed)
    for i in range(10):  # snow drifts
        cx_, cy_ = rnd.random() * 900 - 90, y0 + 20 + rnd.random() * (y1 - y0 - 20)
        k = (cy_ - y0) / (y1 - y0)
        wd, hd = (60 + rnd.random() * 120) * (0.4 + k), (6 + 10 * rnd.random()) * (0.4 + k)
        poly(d, c, [(cx_ - wd, cy_), (cx_ - wd * 0.5, cy_ - hd), (cx_ + wd * 0.2, cy_ - hd * 1.2), (cx_ + wd, cy_),
                    (cx_ + wd * 0.3, cy_ + hd * 0.6)], mix(SNOW, ICE_L, 0.25 * (1 - k)), w=0)
    for i in range(12):  # cracks
        x, y = rnd.random() * 900 - 90, y0 + 10 + rnd.random() * (y1 - y0)
        k = (y - y0) / (y1 - y0)
        pts = [(x, y)]
        for q in range(4):
            x += (rnd.random() - 0.3) * 90 * (0.3 + k)
            y += (rnd.random() - 0.5) * 16 * (0.3 + k)
            pts.append((x, y))
        line(d, c, pts, w=1.6 + 1.2 * k, fill=(150, 180, 210))
    for i in range(40):  # trapped bubbles
        x, y = rnd.random() * 760 - 20, y0 + 20 + rnd.random() * (y1 - y0)
        k = (y - y0) / (y1 - y0)
        circ(d, c, x, y, (1.5 + rnd.random() * 3) * (0.4 + k), fill=None, outline=(170, 200, 225), w=1.2)


def _hole(d, c, x, y, rx, ry, t=0.0, ripple=0.0, front=False):
    if not front:
        ell(d, c, x, y + 3, rx + 14, ry + 7, fill=(170, 190, 210), w=0)  # slush ring
        ell(d, c, x, y, rx, ry, fill=(4, 8, 14), w=3)
        for i in range(3):
            if ripple > 0:
                k = (t * 0.9 + i / 3) % 1
                ell(d, c, x, y, rx * k, ry * k, fill=None, outline=mix((4, 8, 14), (90, 120, 150), ripple * (1 - k)), w=2)
    else:  # the front lip of the hole, drawn over anything climbing out of it
        arc(d, c, x, y, rx, 0, 180, w=4, fill=OUT)
        X, Y = c.p(x, y)
        d.arc([X - c.s(rx + 7), Y - c.s(ry + 7), X + c.s(rx + 7), Y + c.s(ry + 7)], 0, 180,
              fill=(170, 190, 210), width=max(1, int(c.s(8))))


def _breath(d, c, x, y, t, f=1):
    """Breath fog drifting from a mouth at (x, y) every couple of seconds."""
    from .draw import glow as _g
    k = (t * 0.45) % 1.0
    if k < 0.6:
        u = k / 0.6
        _g(d, c, circle=(x + f * (10 + 50 * u), y - 20 * u, 12 + 26 * u), col=(220, 230, 245),
           alpha=0.35 * (1 - u), blur=8)


def lake(d, c, t=0.0, view="ice", lantern=True, ripple=0.0, under_hand=0.0, hand_x=330, under_shape=0.0,
         shape_x=360, knock=0.0, knock_x=330, bucket=True, footprints=False, breath=None, **_):
    """Lake Marrow at night. view 'ice': out on the ice by Nico's fishing hole (hole at 470, 1090; Nico stands
    around x 330, y 1120). view 'shore': from the snowy shore, the hole + lantern small far out at (300, 880)."""
    hz = 700 if view == "ice" else 640
    from .draw import glow as _g
    _sky(d, c, t, y1=hz, seed=41, moon=(560, 170))
    # far shore: pines, a cabin with one lit window and chimney smoke
    _pines(d, c, hz, 150, n=18, seed=5)
    rect(d, c, 600, hz - 64, 690, hz, fill=(10, 12, 18), w=0)
    poly(d, c, [(590, hz - 64), (645, hz - 100), (700, hz - 64)], (10, 12, 18), w=0)
    rect(d, c, 620, hz - 46, 640, hz - 30, fill=(255, 200, 110), w=0)
    _g(d, c, circle=(630, hz - 38, 22), col=(255, 190, 100), alpha=0.3, blur=8)
    for i in range(4):
        k = (t * 0.25 + i / 4) % 1
        circ(d, c, 676 + k * 30, hz - 110 - k * 120, 8 + k * 16, fill=mix((40, 46, 60), (14, 20, 36), k), w=0)
    if view == "ice":
        _ice_surface(d, c, hz, H + 400, t, seed=4, moon_x=560)
        if under_shape > 0:  # something big and pale, drifting under the ice
            _g(d, c, circle=(shape_x, 900, 90), col=(170, 190, 200), alpha=0.18 * under_shape, blur=30)
            _g(d, c, [(shape_x - 30, 900), (shape_x + 30, 900), (shape_x + 16, 1060), (shape_x - 16, 1060)],
               col=(170, 190, 200), alpha=0.14 * under_shape, blur=18)
        if under_hand > 0:  # a pale hand pressed flat under the ice, right next to his boots
            hx, hy = hand_x, 1200
            col = mix(ICE, (196, 212, 220), 0.6 * under_hand)
            _g(d, c, [(hx - 20, hy + 10), (hx + 20, hy + 10), (hx + 40, hy + 90), (hx - 10, hy + 90)], col=col,
               alpha=0.8, blur=6)  # the arm fading into the dark
            ell(d, c, hx, hy, 30, 16, fill=col, w=0)
            for j in range(4):  # long fingers, spread flat
                a = math.radians(-150 + j * 28)
                line(d, c, [(hx + math.cos(a) * 20, hy + math.sin(a) * 10),
                            (hx + math.cos(a) * 86, hy + math.sin(a) * 40)], w=8, fill=col)
            line(d, c, [(hx + 26, hy + 2), (hx + 64, hy - 6)], w=8, fill=col)
            _g(d, c, [(-400, 1150), (1120, 1150), (1120, 1260), (-400, 1260)], col=ICE_L, alpha=0.16, blur=0)
        # pop-up shanty (left) with a heater glow inside
        poly(d, c, [(10, 1010), (40, 800), (120, 760), (200, 800), (230, 1010)], (170, 40, 40), w=4)
        poly(d, c, [(90, 1010), (100, 880), (150, 880), (160, 1010)], (30, 14, 14), w=3)
        _g(d, c, circle=(125, 980, 40), col=(255, 140, 60), alpha=0.35, blur=12)
        for x in (40, 200):
            line(d, c, [(x, 806), (x - 10, 1010)], w=2, fill=(120, 26, 26))
        # gear: auger, bucket, tackle box
        line(d, c, [(560, 1180), (700, 1140)], w=10, fill=OUT)
        line(d, c, [(560, 1180), (700, 1140)], w=6, fill=(160, 160, 170))
        for q in range(5):
            qx = 600 + q * 18
            line(d, c, [(qx, 1170 - q * 5), (qx + 8, 1160 - q * 5)], w=3, fill=(120, 120, 130))
        rect(d, c, 690, 1124, 712, 1150, fill=(200, 60, 40), w=3)
        if bucket:
            poly(d, c, [(220, 1130), (290, 1130), (284, 1200), (226, 1200)], (230, 230, 220), w=3)
            ell(d, c, 255, 1130, 35, 9, fill=(200, 200, 190), w=3)
        _hole(d, c, 470, 1090, 40, 13, t, ripple)
        if knock > 0:  # snow dust jumping off the ice where it knocks
            for q in range(6):
                a = q * 1.05
                r = 10 + 30 * knock
                circ(d, c, knock_x + math.cos(a) * r, 1160 + math.sin(a) * r * 0.3 - 20 * knock, 3,
                     fill=mix(ICE, SNOW, 1 - knock * 0.4), w=0)
        if lantern:
            _g(d, c, circle=(540, 1090, 160), col=(255, 200, 120), alpha=0.16, blur=40)
            props.lantern(d, c, 540, 1100, s=0.9, t=t)
        if breath:
            _breath(d, c, breath[0], breath[1], t, breath[2] if len(breath) > 2 else 1)
    else:
        _ice_surface(d, c, hz, 1060, t, seed=9, moon_x=560)
        _hole(d, c, 300, 880, 18, 5, t, ripple)
        if lantern:
            _g(d, c, circle=(326, 876, 70), col=(255, 200, 120), alpha=0.18, blur=20)
            props.lantern(d, c, 326, 884, s=0.36, t=t)
        if footprints:  # his running footprints from the hole to the shore
            for i in range(9):
                u = i / 8
                fx_ = 300 + (470 - 300) * u + (8 if i % 2 else -8)
                fy_ = 892 + (1050 - 892) * u
                ell(d, c, fx_, fy_, 4 + 6 * u, 2 + 3 * u, fill=(150, 170, 190), w=0)
        # the snowy shore in front
        poly(d, c, [(-400, 1060), (-100, 1040), (200, 1056), (420, 1036), (700, 1050), (1120, 1040), (1120, H + 400),
                    (-400, H + 400)], SNOW, w=3)
        rnd = random.Random(12)
        for i in range(20):  # dry reeds poking out of the snow
            x = rnd.random() * 760 - 20
            y = 1060 + rnd.random() * 40
            line(d, c, [(x, y), (x + rnd.random() * 10 - 5, y - 30 - rnd.random() * 40)], w=2, fill=(110, 96, 70))
        for i in range(8):  # snow texture
            x, y = rnd.random() * 760 - 20, 1110 + rnd.random() * 150
            line(d, c, [(x, y), (x + 40, y - 3)], w=2, fill=shade(SNOW, 0.88))
        # old wooden sign stuck in the snow
        line(d, c, [(90, 1180), (90, 1010)], w=10, fill=(70, 54, 40))
        poly(d, c, [(-10, 960), (196, 954), (200, 1030), (-6, 1036)], (150, 120, 84), w=4)
        props.fit_text(d, c, "NO FISHING AFTER DARK", 4, 962, 190, 1028, color=(120, 30, 30), max_px=26)
        rect(d, c, -10, 948, 200, 958, fill=SNOW, w=0)
        if breath:
            _breath(d, c, breath[0], breath[1], t, breath[2] if len(breath) > 2 else 1)


def lake_front(d, c, t=0.0, view="ice", hole_front=False, **_):
    if view == "ice" and hole_front:
        _hole(d, c, 470, 1090, 40, 13, t, front=True)
    elif view == "shore" and hole_front:
        _hole(d, c, 300, 880, 18, 5, t, front=True)


def lake_under(d, c, t=0.0, lantern=True, others=0.0, hole_x=430, lure=True, rise=1.0, **_):
    """Cross-section of the frozen lake: night above, the ice slab (top y=540, underside y=600),
    black water below. Nico stands on the ice at y=540; things under the ice press up against y=600."""
    from .draw import glow as _g
    _sky(d, c, t, y1=540, seed=43, moon=(600, 130))
    _pines(d, c, 470, 120, n=16, seed=6)
    rect(d, c, -400, 470, W + 400, 540, fill=mix(ICE_L, ICE, 0.3), w=0)
    # water
    n = 30
    for i in range(n):
        ya = 600 + (H + 400 - 600) * i / n
        rect(d, c, -400, ya, W + 400, ya + (H + 400 - 600) / n + 2, fill=mix((18, 44, 56), (2, 4, 8), (i / (n - 1)) ** 0.7), w=0)
    if lantern:  # lantern light pouring down through the clear ice
        _g(d, c, [(hole_x + 60, 600), (hole_x + 130, 600), (hole_x + 260, 1280), (hole_x - 120, 1280)],
           col=(200, 220, 180), alpha=0.12, blur=30)
    # lake bottom: weeds and stones
    poly(d, c, [(-400, 1240), (100, 1220), (400, 1236), (1120, 1216), (1120, H + 400), (-400, H + 400)], (10, 14, 14), w=0)
    for i in range(14):
        x = i * 60 - 20
        sway = math.sin(t * 0.9 + i) * 12
        line(d, c, [(x, 1240), (x + sway * 0.5, 1180), (x + sway, 1120 - (i % 3) * 30)], w=4, fill=(20, 40, 30))
    if others > 0:  # more of them, far off in the dark water
        for i, (ox, oy) in enumerate(((90, 860), (620, 900), (250, 1050), (520, 1110))):
            a = others * (0.5 + 0.5 * math.sin(t * 0.7 + i))
            col = mix((8, 18, 24), (150, 170, 180), 0.32 * a)
            oy = oy + (1 - rise) * 260 - rise * (oy - 700) * 0.6  # rising towards the ice
            ell(d, c, ox + math.sin(t * 0.5 + i) * 10, oy, 14, 18, fill=col, w=0)
            rect(d, c, ox - 10 + math.sin(t * 0.5 + i) * 10, oy + 16, ox + 10 + math.sin(t * 0.5 + i) * 10, oy + 120,
                 fill=col, w=0)
            for side in (-1, 1):
                line(d, c, [(ox + side * 10, oy + 24), (ox + side * 18, oy - 40)], w=5, fill=col)
    # other fishing lines hanging down from old holes (nobody at the top)
    for lx, ll in ((120, 380), (640, 300)):
        line(d, c, [(lx, 600), (lx, 600 + ll)], w=1.2, fill=(120, 140, 150), round_caps=False)
        poly(d, c, [(lx - 4, 600 + ll), (lx + 4, 600 + ll), (lx, 612 + ll)], (200, 60, 40), w=1)
    rnd = random.Random(int(t * 1.5))
    for i in range(30):  # particles in the water
        x = (i * 137 + t * 6) % 760 - 20
        y = 620 + (i * 211 + t * 10) % 600
        circ(d, c, x, y, 1.4, fill=(70, 100, 110), w=0)


def lake_under_front(d, c, t=0.0, hole_x=430, lure=True, **_):
    """The ice slab, drawn over the hands pressed under it (they show through, tinted)."""
    from .draw import glow as _g
    _g(d, c, [(-400, 540), (W + 400, 540), (W + 400, 600), (-400, 600)], col=(150, 190, 220), alpha=0.42, blur=0)
    line(d, c, [(-400, 540), (W + 400, 540)], w=4, fill=(200, 220, 240), round_caps=False)
    line(d, c, [(-400, 600), (W + 400, 600)], w=2, fill=(110, 150, 180), round_caps=False)
    rect(d, c, -400, 530, W + 400, 540, fill=SNOW, w=0)  # thin snow on top
    rnd = random.Random(14)
    for i in range(30):
        circ(d, c, rnd.random() * 760 - 20, 548 + rnd.random() * 46, 1.5 + rnd.random() * 2.5, fill=None,
             outline=(210, 230, 245), w=1)
    for i in range(7):
        x = rnd.random() * 760
        pts = [(x, 541)]
        for q in range(3):
            pts.append((pts[-1][0] + (rnd.random() - 0.5) * 40, 541 + (q + 1) * 19))
        line(d, c, pts, w=1.5, fill=(220, 236, 250))
    # the fishing hole cut through the slab
    rect(d, c, hole_x - 22, 530, hole_x + 22, 601, fill=(6, 12, 20), w=2)
    if lure:
        line(d, c, [(hole_x, 470), (hole_x, 820)], w=1.2, fill=(220, 220, 230), round_caps=False)
        poly(d, c, [(hole_x - 5, 820), (hole_x + 5, 820), (hole_x, 836)], (230, 200, 60), w=1)


def ice_down(d, c, t=0.0, hand=0.0, hand_x=250, hand_y=760, hand_s=1.0, face=0.0, face_x=380, face_y=640, face_s=1.6,
             boots=True, smile=1.0, light_x=360, light_y=720, hand2=0.0, hand2_x=520, hand2_y=520, **_):
    """Looking straight down through the clear ice, lit by the lantern. Under the ice: hands and/or a face.
    Everything under the ice is drawn on its own layer, softened and tinted, so it reads as *beneath* the glassy ice."""
    import engine.characters as ch
    from .draw import glow as _g
    from PIL import ImageDraw, ImageFilter
    rect(d, c, -400, -400, W + 400, H + 400, fill=(8, 16, 26), w=0)
    _g(d, c, circle=(light_x, light_y, 420), col=(60, 100, 120), alpha=0.6, blur=120)
    _g(d, c, circle=(light_x, light_y, 200), col=(150, 170, 150), alpha=0.25, blur=80)
    img = d._image
    from PIL import Image as _Im
    from .draw import ease as _ease
    def _rise(k_):
        """0..1 -> (scale, depth fog, blur): far below = small, dark and blurry; 1 = pressed flat on the ice."""
        e = _ease(k_)
        squash = 1.0 + 0.06 * math.sin(min(1.0, max(0.0, (k_ - 0.85) / 0.15)) * math.pi)  # it presses, then settles
        return (0.42 + 0.58 * e) * squash, (1 - e) * 0.85, 1.6 + (1 - e) * 10
    parts = []
    for k_, hx_, hy_, hs_, mir in ((hand, hand_x, hand_y, hand_s, 1), (hand2, hand2_x, hand2_y, hand_s * 0.9, -1)):
        if k_ > 0:
            parts.append((k_, lambda dd, sc, hx_=hx_, hy_=hy_, hs_=hs_, mir=mir, k_=k_:
                           _under_hand(dd, c, hx_, hy_ + (1 - sc) * 160, hs_ * sc, 1.0, mir)))
    if face > 0:
        parts.append((face, lambda dd, sc: ch.drowned_face(dd, c, face_x, face_y + (1 - sc) * 120, s=face_s * sc, t=t,
                                                           smile=smile, k=1.0)))
    for k_, fn in parts:
        sc, fog, blur = _rise(k_)
        layer = img.copy()
        fn(ImageDraw.Draw(layer), sc)
        layer = layer.filter(ImageFilter.GaussianBlur(c.s(blur)))
        if fog > 0:
            layer = _Im.blend(layer, img, fog)  # still deep: mostly lost in the dark water
        img.paste(layer)
    d = ImageDraw.Draw(img)
    # the ice itself: tint, bubbles, cracks, frost
    _g(d, c, [(-400, -400), (W + 400, -400), (W + 400, H + 400), (-400, H + 400)], col=(120, 170, 200), alpha=0.14)
    rnd = random.Random(21)
    for i in range(7):  # soft frost patches
        x, y = rnd.random() * 800 - 40, rnd.random() * 1300
        _g(d, c, circle=(x, y, 40 + rnd.random() * 60), col=(200, 214, 230), alpha=0.35, blur=18)
    for i in range(70):
        r = 1.5 + rnd.random() ** 2 * 7
        circ(d, c, rnd.random() * 760 - 20, rnd.random() * 1300, r, fill=None, outline=(190, 220, 240), w=1.2)
    for i in range(6):
        x, y = rnd.random() * 760, rnd.random() * 1300
        pts = [(x, y)]
        a = rnd.random() * 6.28
        for q in range(6):
            a += (rnd.random() - 0.5) * 1.2
            x += math.cos(a) * 50
            y += math.sin(a) * 50
            pts.append((x, y))
        line(d, c, pts, w=2.2, fill=(200, 226, 246))
        line(d, c, [pts[2], (pts[2][0] + 30, pts[2][1] - 24)], w=1.5, fill=(200, 226, 246))
    if boots:  # Nico's sneakers from above (toes up the frame), jeans going out of the bottom
        for side in (-1, 1):
            bx, by = 360 + side * 78, 1160
            ell(d, c, bx + side * 4, by + 150, 60, 70, fill=(70, 92, 140), w=4)  # jeans (closest to the camera)
            rrect(d, c, bx - 40, by - 96, bx + 40, by + 70, 40, fill=(240, 240, 240), outline=(190, 55, 45), w=5)
            rrect(d, c, bx - 28, by - 20, bx + 28, by + 60, 14, fill=(226, 226, 226), w=2)
            for q in range(4):
                line(d, c, [(bx - 16, by - 10 + q * 16), (bx + 16, by - 10 + q * 16)], w=2.5, fill=(150, 150, 160))
            ell(d, c, bx + side * 4, by + 110, 54, 40, fill=(70, 92, 140), w=4)


def _under_hand(d, c, x, y, s, k, mir=1):
    """A long pale hand pressed flat against the underside of the ice (seen from above), arm trailing away."""
    import engine.characters as ch
    from .draw import glow as _g
    col = mix((20, 40, 52), ch.PALE, k)
    edge = mix((20, 40, 52), (60, 80, 96), k)
    _g(d, c, [(x - 40 * s, y + 40 * s), (x + 40 * s, y + 40 * s), (x + 10 * s + mir * 60 * s, y + 520 * s),
              (x - 70 * s + mir * 60 * s, y + 520 * s)], col=col, alpha=0.9, blur=14 * s)
    poly(d, c, [(x - 56 * s, y + 40 * s), (x - 62 * s, y - 20 * s), (x - 40 * s, y - 60 * s), (x + 40 * s, y - 64 * s),
                (x + 60 * s, y - 20 * s), (x + 50 * s, y + 46 * s), (x, y + 70 * s)], col, outline=edge, w=3 * s)
    for j, (dx, ln, ang) in enumerate(((-36, 170, -0.22), (-12, 210, -0.06), (14, 214, 0.08), (38, 176, 0.24))):
        bx, by = x + dx * s * mir, y - 58 * s
        a = ang * mir
        j1 = (bx + math.sin(a) * ln * 0.45 * s, by - math.cos(a) * ln * 0.45 * s)
        j2 = (bx + math.sin(a * 1.4) * ln * s, by - math.cos(a * 1.4) * ln * s)
        line(d, c, [(bx, by), j1, j2], w=30 * s, fill=edge)
        line(d, c, [(bx, by), j1, j2], w=24 * s, fill=col)
        line(d, c, [(j1[0] - 6 * s, j1[1]), (j1[0] + 6 * s, j1[1])], w=2 * s, fill=edge)  # knuckle crease
        ell(d, c, j2[0], j2[1] + 8 * s, 6 * s, 9 * s, fill=mix(col, (60, 70, 80), 0.5), w=0)  # dark nail
    th = [(x - mir * 54 * s, y + 10 * s), (x - mir * 110 * s, y - 40 * s), (x - mir * 140 * s, y - 70 * s)]
    line(d, c, th, w=30 * s, fill=edge)
    line(d, c, th, w=24 * s, fill=col)



SETS = {"bedroom_door": (lambda d, c, t=0.0, **k: front_door(d, c, t, room=True, **k), None),
        "bedroom": (bedroom, None), "bedroom_bed": (bedroom, bed_front), "hallway": (hallway, None),
        "attic": (attic, attic_front), "front_door": (front_door, None), "house_ext": (house_ext, None),
        "gas_ext": (gas_ext, None), "store": (store, store_counter), "store_window": (store_window, None),
        "elevator": (elevator, None), "lobby": (lobby, lobby_front),
        "road": (road, road_front), "car_side": (car_side, car_side_front), "cornfield": (cornfield, cornfield_front),
        "street_day": (street_day, None),
        "mall": (mall, None), "mall_doors": (mall_doors, None), "booth": (booth_bg, booth_front),
        "lake": (lake, lake_front), "lake_under": (lake_under, lake_under_front), "ice_down": (ice_down, None)}
