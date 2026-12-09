"""More camera angles for driving scenes (Dec 2026 camera test):

  car_front  - outside, in front of the car: Nico seen through the windshield, road behind him.
  car_rear   - from the back seat: back of Nico's head, the road ahead lit by the headlights,
               the rear-view mirror (it can show his eyes... or something else).
  pov_drive  - through Nico's eyes: his hands on the wheel, the windshield, and to the left
               (pan the camera with cx down to about -380) the driver's window.

All three share one perspective road (_road_ahead) so the world agrees between angles:
horizon, corn height and road width are the same everywhere.
"""
import math, random
from PIL import Image, ImageDraw
from .draw import W, H, OUT, rect, rrect, poly, circ, ell, line, glow, shade, mix, limb
from . import props
from .sets import _sky, _stalk, _row, _ufo, SKY_N, CORN, PAINT
from . import characters as ch

SKIN = (250, 250, 250)
HOOD_TOP = (226, 98, 42)
HOOD_D = (176, 70, 30)


# ------------------------------------------------------------------ the road, in perspective
def _road_ahead(d, c, t, hy=560, vx=360, moving=1.0, headlights=1.0, ufo=0.0, ufo_n=3, ufo_x=None, ufo_y=None,
                tail=False, seed=5, x_span=(-800, 1520)):
    """Night road seen straight down its length. moving > 0: driving forward (things come towards us),
    < 0: things move away (we look backwards). The road is 360/z wide at depth z, corn stands 520/z tall."""
    _sky(d, c, t, y1=hy + 4, seed=41, moon=(600, 170))
    if ufo > 0:
        _ufo(d, c, ufo_x if ufo_x is not None else vx + 40, ufo_y if ufo_y is not None else hy - 210, t,
             n_on=int(round(ufo_n)), k=ufo, s=0.62)
    # far tree line and dark field
    poly(d, c, [(x_span[0], hy - 18), (vx - 260, hy - 30), (vx - 80, hy - 22), (vx + 120, hy - 34), (vx + 340, hy - 20),
                (x_span[1], hy - 26), (x_span[1], hy + 6), (x_span[0], hy + 6)], (10, 14, 20), w=0)
    rect(d, c, x_span[0], hy, x_span[1], H + 400, fill=(16, 20, 18), w=0)

    def Y(z):
        return hy + 600.0 / z

    zmin, zmax = 0.62, 14.0
    # asphalt
    poly(d, c, [(vx - 6, hy), (vx + 6, hy), (vx + 360 / zmin, Y(zmin)), (vx - 360 / zmin, Y(zmin))], (34, 35, 40), w=0)
    for side in (-1, 1):  # white edge lines
        line(d, c, [(vx + side * 4, hy), (vx + side * 345 / zmin, Y(zmin))], w=3, fill=(120, 120, 116),
             round_caps=False)
    # dashed centre line flowing with the motion
    phase = (t * moving * 1.6) % 1.0
    for i in range(16):
        z0 = zmax * (0.78 ** (i + phase))
        z1 = z0 * 0.86
        if z1 < zmin * 0.6:
            continue
        lit = min(1.0, 2.2 / z0) * headlights
        col = mix((70, 66, 40), (250, 214, 90), lit)
        w0, w1 = 9 / z0, 9 / z1
        poly(d, c, [(vx - w0, Y(z0)), (vx + w0, Y(z0)), (vx + w1, Y(z1)), (vx - w1, Y(z1))], col, w=0)
    # headlight pool on the asphalt
    if headlights > 0:
        glow(d, c, [(vx - 30, Y(5.0)), (vx + 30, Y(5.0)), (vx + 420, Y(0.9)), (vx - 420, Y(0.9))], col=(255, 236, 180),
             alpha=0.24 * headlights, blur=30)
    if tail:
        glow(d, c, [(vx - 200, Y(1.6)), (vx + 200, Y(1.6)), (vx + 520, Y(0.7)), (vx - 520, Y(0.7))], col=(200, 30, 24),
             alpha=0.18, blur=40)
    # corn walls: stalks at fixed spots along the road, drawn far -> near. Each stalk travels smoothly
    # in depth; it is born far away (fading in out of the dark) and leaves the picture well outside the
    # frame, so nothing ever pops in or jumps, whichever way the car is going.
    rnd = random.Random(seed)
    z_near, z_far = 0.32, 16.0
    span = z_far - z_near
    items = []
    for side in (-1, 1):
        for i in range(70):
            base = i * span / 70 + rnd.random() * 0.12
            off = 400 + rnd.random() * 60
            z = z_near + (base - t * moving * 0.9) % span
            items.append((z, side, off, rnd.random()))
    for z, side, off, r in sorted(items, reverse=True):
        x = vx + side * off / z
        if z > zmax or x < x_span[0] - 600 or x > x_span[1] + 600:
            continue
        fade = min(1.0, (zmax - z) / 3.0)  # far stalks melt out of the darkness
        lit = min(1.0, (1.8 / z) ** 1.2) * headlights
        col = mix((16, 22, 20), mix((22, 34, 24), (120, 150, 80), lit * 0.8), fade)
        s = 1.25 / z
        sway = math.sin(t * 0.8 + r * 9) * 4 * min(s, 1.5)  # slow, gentle breeze
        _stalk(d, c, x, Y(z) + 4 / z, (520 + 80 * r) / z, s, col, sway)
    return Y


# ------------------------------------------------------------------ helpers
def _cutout(d, c, draw_fn, holes, keep=None):
    """Draw draw_fn(layer_draw) onto a layer and paste it everywhere except inside the hole polygons."""
    img = d._image
    layer = img.copy()
    ld = ImageDraw.Draw(layer)
    draw_fn(ld)
    mask = Image.new("L", img.size, 0)
    md = ImageDraw.Draw(mask)
    if keep:
        md.polygon([c.p(*q) for q in keep], fill=255)
    else:
        md.rectangle([0, 0, img.size[0], img.size[1]], fill=255)
    for hpoly in holes:
        md.polygon([c.p(*q) for q in hpoly], fill=0)
    img.paste(layer, (0, 0), mask)


def _freshener(d, c, x, y, t, s=1.0):
    """Little pine-tree air freshener hanging from the mirror, swinging with the car."""
    a = math.sin(t * 2.1) * 0.18
    bx, by = x + math.sin(a) * 46 * s, y + math.cos(a) * 46 * s
    line(d, c, [(x, y), (bx, by)], w=1.5 * s, fill=(200, 200, 190))
    pts = [(0, 0), (12, 14), (6, 14), (16, 28), (8, 28), (18, 44), (-18, 44), (-8, 28), (-16, 28), (-6, 14), (-12, 14)]
    ca, sa = math.cos(a), math.sin(a)
    poly(d, c, [(bx + (px * ca - py * sa) * s, by + (px * sa + py * ca) * s) for px, py in pts], (60, 150, 80), w=2 * s)


def _mirror(d, c, x0, y0, x1, y1, show="eyes", t=0.0):
    """Rear-view mirror. show: 'eyes' (Nico's eyes), 'scared', 'closed', 'copy' (the double's blank eyes and
    grin, seen in the back seat), 'empty'."""
    line(d, c, [((x0 + x1) / 2, y0 - 40), ((x0 + x1) / 2, y0)], w=6, fill=(30, 30, 36))
    rrect(d, c, x0 - 6, y0 - 6, x1 + 6, y1 + 6, 12, fill=(28, 28, 34), w=3)
    rrect(d, c, x0, y0, x1, y1, 8, fill=(20, 24, 36), w=0)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hgt = y1 - y0
    if show in ("eyes", "scared", "closed"):
        rect(d, c, x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill=(200, 200, 204), w=0)  # his face fills the mirror
        rect(d, c, x0 + 2, y0 + 2, x1 - 2, y0 + hgt * 0.22, fill=(70, 46, 32), w=0)  # hair
        for ex in (cx - 34, cx + 34):
            if show == "closed":
                line(d, c, [(ex - 14, cy + 4), (ex, cy + 9), (ex + 14, cy + 4)], w=4)
                continue
            big = show == "scared"
            ell(d, c, ex, cy + 4, 16 if big else 13, 14 if big else 11, fill=(255, 255, 255), w=3.5)
            circ(d, c, ex + math.sin(t * 0.7) * 2, cy + 5, 3 if big else 5, fill=OUT, w=0)
            if big:
                line(d, c, [(ex - 18, cy - 14), (ex + 14, cy - 10 if ex < cx else cy - 18)], w=3.5)
    elif show == "copy":
        # the back seat, and someone sitting in it
        rect(d, c, x0 + 2, y0 + 2, x1 - 2, y1 - 2, fill=(26, 24, 30), w=0)
        circ(d, c, cx + 10, cy + 10, hgt * 0.62, fill=(236, 236, 236), w=2)
        poly(d, c, [(cx - hgt * 0.62 + 10, cy - 8), (cx + 10, cy - hgt * 0.78), (cx + hgt * 0.62 + 10, cy - 8)],
             (30, 30, 36), w=2)
        for ex in (cx - 6, cx + 26):
            ell(d, c, ex, cy + 6, 8, 10, fill=(255, 255, 255), w=2)
            circ(d, c, ex, cy + 6, 1.5, fill=OUT, w=0)
        line(d, c, [(cx - 14, cy + 22), (cx + 36, cy + 22)], w=2.5)
    glow(d, c, [(x0 + 10, y0 + 2), (x0 + 40, y0 + 2), (x0 + 22, y1 - 2), (x0 - 4, y1 - 2)], col=(230, 235, 255),
         alpha=0.10)


def _dash_gauges(d, c, cx, cy, s, dash, clock):
    for k, gx in enumerate((cx - 70 * s, cx + 70 * s)):
        circ(d, c, gx, cy, 46 * s, fill=(10, 12, 12), w=3 * s)
        if dash > 0:
            glow(d, c, circle=(gx, cy, 50 * s), col=(80, 255, 160), alpha=0.18 * dash, blur=8)
            for i in range(9):
                a = math.radians(210 - i * 30)
                line(d, c, [(gx + math.cos(a) * 36 * s, cy - math.sin(a) * 36 * s),
                            (gx + math.cos(a) * 42 * s, cy - math.sin(a) * 42 * s)], w=2 * s,
                     fill=mix((20, 40, 30), (120, 255, 170), dash))
            a = math.radians(150 - (60 if k == 0 else 20) * dash)
            line(d, c, [(gx, cy), (gx + math.cos(a) * 34 * s, cy - math.sin(a) * 34 * s)], w=3 * s,
                 fill=mix((40, 20, 20), (255, 90, 60), dash))
    rrect(d, c, cx - 46 * s, cy + 56 * s, cx + 46 * s, cy + 90 * s, 6, fill=(6, 10, 8), w=2)
    if dash > 0:
        props.fit_text(d, c, clock, cx - 42 * s, cy + 58 * s, cx + 42 * s, cy + 88 * s,
                       color=mix((20, 40, 24), (110, 255, 150), dash), max_px=int(26 * s))


# ------------------------------------------------------------------ car_front: Nico through the windshield
WS_FRONT = [(118, 470), (602, 470), (676, 900), (44, 900)]
WHEEL_F = (470, 902, 82)  # steering wheel for Nico at x=470, y=1060, s=1.3, pose 'wheel'


def car_front(d, c, t=0.0, moving=1.0, dash=1.0, headlights=1.0, ufo=0.0, ufo_n=3, **_):
    """In front of the car, looking at the windshield. Nico (actor 'nico', x=470, y=1060, s=1.3, face=0,
    pose='wheel') drives on the right side of the picture; the road behind the car runs away to the horizon."""
    _road_ahead(d, c, t, hy=380, moving=-moving, headlights=0.0, ufo=ufo, ufo_n=ufo_n, ufo_x=200, ufo_y=200,
                tail=True)
    # cabin seen through the glass
    rect(d, c, 30, 470, 690, 960, fill=(18, 20, 28), w=0)
    poly(d, c, [(40, 640), (680, 640), (690, 960), (30, 960)], (24, 26, 34), w=0)  # rear window band
    rect(d, c, 120, 520, 600, 640, fill=(22, 30, 54), w=0)  # rear window shows the road behind
    # empty passenger seat (left in the picture)
    rrect(d, c, 170, 600, 300, 690, 22, fill=(58, 44, 40), w=3)
    poly(d, c, [(150, 700), (320, 700), (330, 960), (140, 960)], (52, 40, 36), w=3)
    # driver seat behind Nico
    rrect(d, c, 410, 600, 530, 680, 22, fill=(58, 44, 40), w=3)
    poly(d, c, [(380, 690), (560, 690), (575, 960), (365, 960)], (52, 40, 36), w=3)
    # mirror + freshener at the top of the windshield
    _mirror(d, c, 300, 500, 420, 534, show="empty", t=t)
    _freshener(d, c, 360, 538, t, s=0.9)


def car_front_front(d, c, t=0.0, dash=1.0, headlights=1.0, grip=True, glow_k=0.0, rain=0.0, **_):
    wx, wy, wr = WHEEL_F
    # dashboard edge in front of Nico's lap
    poly(d, c, [(30, 930), (690, 930), (690, 990), (30, 990)], (20, 20, 26), w=3)
    # steering wheel (seen from the front) and his grip on it
    ell(d, c, wx, wy, wr, wr * 0.92, fill=None, outline=OUT, w=16)
    ell(d, c, wx, wy, wr, wr * 0.92, fill=None, outline=(70, 72, 84), w=9)
    line(d, c, [(wx - wr, wy), (wx + wr, wy)], w=10, fill=(40, 40, 48))
    circ(d, c, wx, wy, 18, fill=(40, 40, 48), w=3)
    if grip:
        for sx in (-1, 1):
            circ(d, c, wx + sx * 70, wy - 40, 14, fill=SKIN, w=3.5)
    if dash > 0:  # green dashboard light from below on his face
        glow(d, c, [(380, 640), (560, 640), (600, 930), (340, 930)], col=(90, 255, 170), alpha=0.07 * dash, blur=30)

    def body(ld):
        dark = shade(PAINT, 0.8)
        # cabin: roof curving down into the pillars, then the wide body and the hood
        poly(ld, c, [(-200, 960), (10, 960), (30, 470), (90, 400), (360, 384), (630, 400), (690, 470), (710, 960),
                     (920, 960), (920, H + 200), (-200, H + 200)], dark, w=0)
        poly(ld, c, [(96, 412), (360, 398), (624, 412), (664, 462), (56, 462)], shade(PAINT, 1.2), w=0)  # roof
        line(ld, c, [(30, 470), (90, 400), (360, 384), (630, 400), (690, 470)], w=4, fill=OUT)
        poly(ld, c, [(-200, 960), (920, 960), (920, H + 200), (-200, H + 200)], PAINT, w=0)  # hood
        line(ld, c, [(-200, 962), (920, 962)], w=4, fill=OUT, round_caps=False)
        line(ld, c, [(60, 1000), (360, 1046), (660, 1000)], w=3, fill=shade(PAINT, 0.7))  # hood crease
        for sx in (-1, 1):  # side mirrors
            poly(ld, c, [(360 + sx * 330, 850), (360 + sx * 400, 836), (360 + sx * 410, 900), (360 + sx * 336, 910)],
                 dark, w=3)
        for sx in (-1, 1):  # headlights pointing at the camera
            hx = 360 + sx * 300
            rrect(ld, c, hx - 70, 1150, hx + 70, 1210, 16, fill=mix((70, 70, 74), (255, 250, 225), headlights), w=4)
        rect(ld, c, 250, 1140, 470, 1220, fill=(20, 20, 24), w=3)  # grille
        for gy in range(1152, 1216, 14):
            line(ld, c, [(256, gy), (464, gy)], w=2, fill=(50, 50, 58), round_caps=False)
    keep = [(-200, 960), (10, 960), (30, 470), (90, 400), (360, 384), (630, 400), (690, 470), (710, 960), (920, 960),
            (920, H + 200), (-200, H + 200)]
    _cutout(d, c, body, [WS_FRONT], keep=keep)
    line(d, c, WS_FRONT + [WS_FRONT[0]], w=8, fill=(10, 10, 14))
    # wipers resting on the glass
    line(d, c, [(120, 892), (330, 872)], w=6, fill=(14, 14, 18))
    line(d, c, [(390, 892), (610, 872)], w=6, fill=(14, 14, 18))
    # glass glare + headlight bloom
    glow(d, c, [(180, 474), (240, 474), (150, 896), (90, 896)], col=(210, 220, 245), alpha=0.07)
    glow(d, c, [(540, 474), (560, 474), (520, 896), (500, 896)], col=(210, 220, 245), alpha=0.05)
    if headlights > 0:
        for sx in (-1, 1):
            glow(d, c, circle=(360 + sx * 300, 1180, 110), col=(255, 248, 220), alpha=0.28 * headlights, blur=40)
    if glow_k > 0:
        glow(d, c, [(-400, -400), (1120, -400), (1120, 1700), (-400, 1700)], col=(225, 235, 255), alpha=0.32 * glow_k)


# ------------------------------------------------------------------ car_rear: from the back seat
WS_REAR = [(70, 330), (650, 330), (720, 760), (0, 760)]


def car_rear(d, c, t=0.0, moving=1.0, headlights=1.0, dash=1.0, clock="1:12", ufo=0.0, ufo_n=3, ufo_x=None,
             mirror="eyes", nico_look=0.0, shiver=False, copy_window=0.0, **_):
    """Back seat view. The windshield shows the road ahead; Nico's head (from behind) on the left;
    mirror at the top. copy_window 0..1: the double's face slides into the driver window (far left)."""
    _road_ahead(d, c, t, hy=560, moving=moving, headlights=headlights, ufo=ufo, ufo_n=ufo_n,
                ufo_x=ufo_x if ufo_x is not None else 430, ufo_y=380)
    if copy_window > 0:  # outside the driver's window (left edge)
        ch.copy(d, c, -70 + (1 - copy_window) * -200, 900, t, s=1.2, face=1, pose="reach_up")

    def interior(ld):
        rect(ld, c, -200, -200, 920, 340, fill=(26, 27, 34), w=0)  # roof liner
        for i in range(5):
            line(ld, c, [(-200, 80 + i * 50), (920, 80 + i * 50)], w=1, fill=(32, 33, 40), round_caps=False)
        poly(ld, c, [(-200, 200), (90, 330), (-60, 760), (-200, 760)], (20, 21, 26), w=0)  # left pillar + door
        poly(ld, c, [(920, 200), (630, 330), (780, 760), (920, 760)], (20, 21, 26), w=0)
        poly(ld, c, [(-200, 740), (920, 740), (920, H + 200), (-200, H + 200)], (18, 18, 22), w=0)  # dashboard
        line(ld, c, [(-200, 760), (920, 760)], w=4, fill=(40, 40, 48), round_caps=False)
    _cutout(d, c, interior, [WS_REAR, [(-260, 380), (36, 352), (8, 748), (-260, 748)]])
    line(d, c, WS_REAR + [WS_REAR[0]], w=6, fill=(8, 8, 10))
    glow(d, c, [(200, 334), (260, 334), (160, 756), (100, 756)], col=(210, 220, 245), alpha=0.05)
    # gauges in front of the driver, glowing
    rrect(d, c, 70, 760, 330, 860, 30, fill=(24, 24, 30), w=3)  # instrument hood
    _dash_gauges(d, c, 200, 800, 0.75, dash, clock)
    if dash > 0:
        glow(d, c, circle=(230, 820, 160), col=(80, 255, 160), alpha=0.05 * dash, blur=40)
    # steering wheel: only its top arc peeks out on both sides of Nico's head; radio on the right
    ell(d, c, 230, 1035, 180, 58, fill=None, outline=OUT, w=14)
    ell(d, c, 230, 1035, 180, 58, fill=None, outline=(56, 58, 68), w=8)
    rrect(d, c, 440, 800, 600, 860, 8, fill=(14, 14, 18), w=3)
    for i in range(5):
        circ(d, c, 470 + i * 30, 830, 6, fill=(40, 40, 46), w=1.5)
    # passenger seat with headrest (right)
    rrect(d, c, 470, 880, 640, 1000, 30, fill=(58, 44, 40), w=4)
    line(d, c, [(520, 1000), (520, 1040)], w=8, fill=(90, 90, 96))
    line(d, c, [(590, 1000), (590, 1040)], w=8, fill=(90, 90, 96))
    poly(d, c, [(440, 1030), (680, 1030), (700, H + 40), (420, H + 40)], (52, 40, 36), w=4)
    # mirror + freshener
    _mirror(d, c, 300, 370, 440, 420, show=mirror, t=t)
    _freshener(d, c, 372, 424, t)
    # Nico from behind (driver seat, left)
    jit = math.sin(t * 55) * 2.5 if shiver else 0.0
    hx, hy = 230 + jit + nico_look * 10, 930
    limb(d, c, (hx, 990), (hx, 1050), 24, SKIN)  # neck
    poly(d, c, [(hx - 200, 1110), (hx - 120, 1060), (hx + 120, 1060), (hx + 200, 1110), (hx + 230, H + 60),
                (hx - 230, H + 60)], HOOD_TOP, w=4)  # shoulders in the hoodie
    poly(d, c, [(hx - 96, 1040), (hx - 60, 1026), (hx + 60, 1026), (hx + 96, 1040), (hx + 108, 1120),
                (hx + 60, 1150), (hx - 60, 1150), (hx - 108, 1120)], HOOD_D, w=4)  # hood lying on his back
    line(d, c, [(hx - 70, 1060), (hx, 1084), (hx + 70, 1060)], w=3, fill=shade(HOOD_D, 0.8))
    # seat back (no headrest in this old car) hiding his lower back
    poly(d, c, [(hx - 190, 1170), (hx + 190, 1170), (hx + 220, H + 60), (hx - 220, H + 60)], (52, 40, 36), w=4)
    line(d, c, [(hx - 150, 1200), (hx + 150, 1200)], w=3, fill=(64, 50, 46))
    # head from behind: hair, ears, cap with the strap hole
    for sx in (-1, 1):
        ell(d, c, hx + sx * 78, hy + 10, 12, 20, fill=SKIN, w=3)
    circ(d, c, hx, hy, 80, fill=(70, 46, 32), w=4)
    for i in range(7):  # messy strands at the nape
        bx = hx - 54 + i * 18
        poly(d, c, [(bx - 8, hy + 50), (bx + 2, hy + 86 - (i % 2) * 8), (bx + 10, hy + 50)], (70, 46, 32), w=2)
    cap = [(hx - 82, hy - 6), (hx - 70, hy - 52), (hx - 20, hy - 82), (hx + 30, hy - 80), (hx + 74, hy - 48),
           (hx + 84, hy - 4)]
    poly(d, c, cap + [(hx, hy + 6)], (30, 30, 36), w=4)
    line(d, c, cap, w=2.5, fill=(140, 140, 155))
    rrect(d, c, hx - 22, hy - 30, hx + 22, hy - 8, 8, fill=(70, 46, 32), w=3)  # strap opening
    line(d, c, [(hx - 22, hy - 19), (hx + 22, hy - 19)], w=3, fill=(50, 50, 58))
    circ(d, c, hx - 4, hy - 82, 5, fill=(70, 70, 80), w=2)
    # dust floating in the dashboard light
    for i in range(10):
        px = 80 + (i * 67 + t * 9 * (1 + i % 3)) % 560
        py = 420 + (i * 131 + math.sin(t + i) * 20) % 320
        circ(d, c, px, py, 1.6, fill=(150, 160, 150), w=0)


# ------------------------------------------------------------------ pov_drive: through Nico's eyes
WS_POV = [(-60, 240), (780, 240), (860, 720), (-90, 720)]
SIDE_WIN = [(-860, 330), (-200, 270), (-170, 720), (-860, 760)]


def pov_drive(d, c, t=0.0, moving=1.0, headlights=1.0, dash=1.0, clock="1:12", ufo=0.0, ufo_n=3, ufo_x=None,
              copy=0.0, copy_close=0.0, copy_knock=0.0, mirror="eyes", **_):
    """First person from the driver's seat. Centre (cx 360): windshield + wheel. Left (cx about -380):
    the driver's window. copy 0..1: the double standing outside that window; copy_close 0..1: its face
    pressed against the glass; copy_knock: knuckles tapping (0/1)."""
    _road_ahead(d, c, t, hy=520, moving=moving, headlights=headlights, ufo=ufo, ufo_n=ufo_n,
                ufo_x=ufo_x if ufo_x is not None else 460, ufo_y=330, x_span=(-200, 1300))
    # the view out of the side window: road shoulder and the corn wall next to the car
    rect(d, c, -900, -300, -150, 800, fill=SKY_N, w=0)
    rnd = random.Random(7)
    for i in range(30):
        circ(d, c, -880 + rnd.random() * 700, -100 + rnd.random() * 500, 1.6, fill=(200, 200, 230), w=0)
    off = -moving * t * 300 if moving > 0 else 0
    _row(d, c, t, 640, 330, 0.9, 52, (24, 36, 26), off, seed=12)
    rect(d, c, -900, 640, -150, 800, fill=(30, 30, 34), w=0)
    if copy > 0:
        k = copy
        if copy_close > 0:
            s = 1.6 + 1.4 * copy_close
            ch.copy(d, c, -520, 860 + 520 * copy_close, t, s=s, face=1, pose="idle")
        else:
            ch.copy(d, c, -520 + (1 - k) * -260, 870, t, s=1.6, face=1, pose="reach_up" if copy_knock else "idle")

    def interior(ld):
        rect(ld, c, -900, -300, 1300, 250, fill=(26, 27, 34), w=0)  # roof liner
        for i in range(4):
            line(ld, c, [(-900, 120 + i * 40), (1300, 120 + i * 40)], w=1, fill=(32, 33, 40), round_caps=False)
        poly(ld, c, [(-200, 250), (-60, 250), (-90, 720), (-170, 720)], (22, 23, 28), w=0)  # A-pillar
        poly(ld, c, [(-900, 720), (-90, 720), (-60, 1600), (-900, 1600)], (34, 30, 30), w=0)  # door panel
        rrect(ld, c, -520, 880, -320, 930, 12, fill=(24, 22, 22), w=3)  # door handle recess
        line(ld, c, [(-500, 905), (-340, 905)], w=5, fill=(120, 120, 126))
        rect(ld, c, -780, 980, -260, 1060, fill=(28, 26, 26), w=2)  # armrest
        circ(ld, c, -240, 740, 9, fill=(150, 150, 150), w=2)  # lock knob
        poly(ld, c, [(-90, 700), (1300, 700), (1300, 1600), (-90, 1600)], (18, 18, 22), w=0)  # dashboard
        line(ld, c, [(-90, 720), (1300, 720)], w=4, fill=(42, 42, 50), round_caps=False)
    _cutout(d, c, interior, [WS_POV, SIDE_WIN])
    line(d, c, WS_POV + [WS_POV[0]], w=7, fill=(8, 8, 10))
    line(d, c, SIDE_WIN + [SIDE_WIN[0]], w=7, fill=(8, 8, 10))
    # glass: faint reflections
    glow(d, c, [(120, 244), (180, 244), (90, 716), (30, 716)], col=(210, 220, 245), alpha=0.05)
    glow(d, c, SIDE_WIN, col=(120, 140, 190), alpha=0.06)
    if copy_close > 0.6:  # breath fog on the window where its face touches the glass
        glow(d, c, circle=(-520, 560, 120), col=(220, 225, 235), alpha=0.18 * (copy_close - 0.6) / 0.4, blur=30)
    # gauges + clock
    _dash_gauges(d, c, 360, 800, 1.0, dash, clock)
    _mirror(d, c, 280, 270, 440, 326, show=mirror, t=t)
    _freshener(d, c, 360, 330, t, s=1.05)


def pov_drive_front(d, c, t=0.0, shake=0.0, grip=True, phone=None, phone_k=1.0, copy_close=0.0, glow_k=0.0, **_):
    """The steering wheel and Nico's own hands. shake 0..1 makes them tremble; phone='TEXT' raises the
    right hand with the phone (screen shows TEXT)."""
    jx = lambda i: math.sin(t * 47 + i * 2.3) * 7 * shake
    jy = lambda i: math.cos(t * 53 + i * 1.7) * 5 * shake
    wx, wy = 360, 1210
    ell(d, c, wx, wy, 330, 150, fill=None, outline=OUT, w=40)
    ell(d, c, wx, wy, 330, 150, fill=None, outline=(54, 56, 66), w=28)
    poly(d, c, [(wx - 70, wy - 40), (wx + 70, wy - 40), (wx + 90, wy + 60), (wx - 90, wy + 60)], (36, 36, 44), w=4)
    hands = [(wx - 250 + jx(0), wy - 100 + jy(0)), (wx + 250 + jx(1), wy - 100 + jy(1))]
    if phone:
        hands[1] = (430 + jx(1), 1000 - 120 * phone_k + jy(1))
    for i, (hx, hy) in enumerate(hands):
        side = -1 if i == 0 else 1
        sx = 360 + side * 420
        limb(d, c, (sx, H + 140), (hx + side * 10, hy + 30), 70, HOOD_TOP)
        line(d, c, [(sx - 40, H + 120), (hx + side * 10 - 14, hy + 40)], w=3, fill=HOOD_D)
        poly(d, c, [(hx - 40, hy + 22), (hx + 40, hy + 22), (hx + 46, hy + 56), (hx - 46, hy + 56)], HOOD_D, w=4)  # cuff
        if phone and i == 1:
            props.phone(d, c, hx - 10, hy - 110, s=2.6, t=t, screen=phone)
        circ(d, c, hx, hy, 40, fill=SKIN, w=5)
        for f in range(3):  # knuckle lines
            line(d, c, [(hx - 20 + f * 18, hy - 30), (hx - 18 + f * 18, hy - 18)], w=3)
    if copy_close > 0.95:
        pass
    if glow_k > 0:
        glow(d, c, [(-900, -400), (1300, -400), (1300, 1700), (-900, 1700)], col=(225, 235, 255), alpha=0.3 * glow_k)


SETS = {"car_front": (car_front, car_front_front), "car_rear": (car_rear, None),
        "pov_drive": (pov_drive, pov_drive_front)}
