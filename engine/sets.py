"""Backgrounds. Each set has back() (drawn before characters) and, when
something must cover characters (a blanket, a floor lip), front().
Floor line for interiors is y = 1000; characters stand around y = 1060-1150.
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix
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

SETS = {"bedroom_door": (lambda d, c, t=0.0, **k: front_door(d, c, t, room=True, **k), None),
        "bedroom": (bedroom, None), "bedroom_bed": (bedroom, bed_front), "hallway": (hallway, None),
        "attic": (attic, attic_front), "front_door": (front_door, None), "house_ext": (house_ext, None),
        "gas_ext": (gas_ext, None), "store": (store, store_counter), "store_window": (store_window, None),
        "elevator": (elevator, None), "lobby": (lobby, lobby_front)}
