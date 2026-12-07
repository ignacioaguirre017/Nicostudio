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


SETS = {"bedroom_door": (lambda d, c, t=0.0, **k: front_door(d, c, t, room=True, **k), None),
        "bedroom": (bedroom, None), "bedroom_bed": (bedroom, bed_front), "hallway": (hallway, None),
        "attic": (attic, attic_front), "front_door": (front_door, None), "house_ext": (house_ext, None)}
