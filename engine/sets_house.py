"""The Pratts' house (ep007, 'The Baby Monitor'): living room, Emma's room, the hallway and the entry,
plus the handheld baby monitor and the TV for screen-inside-the-screen shots.

The three rooms are built in 3D (engine/proj.py), so every camera angle of a room - Nico's eye level,
the nanny cams high on the wall, the ceiling dome camera, the crack of a door - shows the same layout,
scale and perspective. World units are metres.
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow
from .proj import Proj
from . import props

# --------------------------------------------------------------- palette (dim night colours)
L_WALL = (70, 82, 74)       # living room: sage wallpaper
L_WALL2 = (64, 75, 68)
L_FLOOR = (86, 62, 46)      # wood floor
L_RUG = (110, 62, 58)
CEIL = (40, 44, 52)
COUCH = (58, 82, 120)       # navy-blue couch
COUCH_D = (46, 66, 98)
WOOD = (110, 78, 54)
WOOD_D = (84, 58, 40)
E_WALL = (150, 122, 150)    # Emma's room: dusty lilac
E_WALL2 = (140, 112, 140)
E_FLOOR = (120, 92, 70)
H_WALL = (96, 92, 84)       # hallway: warm grey
H_FLOOR = (90, 66, 48)
DOOR_RED = (128, 40, 36)
WHITE = (226, 224, 218)


def _circle3(P, cx, y, cz, r, n=22, plane="floor"):
    pts = []
    for i in range(n):
        a = 2 * math.pi * i / n
        if plane == "floor":
            pts.append((cx + math.cos(a) * r, y, cz + math.sin(a) * r))
        elif plane == "wallz":  # on a wall facing -Z
            pts.append((cx + math.cos(a) * r, y + math.sin(a) * r, cz))
        else:  # wall facing x
            pts.append((cx, y + math.sin(a) * r, cz + math.cos(a) * r))
    return pts


def _frame_z(P, d, c, x0, y0, x1, y1, z, fill, frame=(60, 44, 32), pic=None):
    """Picture frame hanging on a wall that faces -Z (slightly off the wall)."""
    P.quad(d, c, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], frame, w=2)
    m = 0.03
    P.quad(d, c, [(x0 + m, y0 + m, z - 0.005), (x1 - m, y0 + m, z - 0.005), (x1 - m, y1 - m, z - 0.005),
                  (x0 + m, y1 - m, z - 0.005)], fill, w=1)
    if pic:
        pic(x0 + m, y0 + m, x1 - m, y1 - m, z - 0.01)


def _family_pic(P, d, c, kind):
    """Tiny figures inside a photo (mum, dad, a little girl with pigtails)."""
    def draw(x0, y0, x1, y1, z):
        n = 3 if kind == 0 else 2
        for i in range(n):
            fx = x0 + (x1 - x0) * (i + 1) / (n + 1)
            hgt = (y1 - y0) * (0.55 if (kind == 0 and i == 2) or kind == 1 and i == 1 else 0.75)
            P.seg(d, c, (fx, y0 + 0.01, z), (fx, y0 + hgt * 0.7, z), w=2.2, fill=(60, 60, 70))
            X, Y = P.p(fx, y0 + hgt * 0.82, z)
            r = max(1.2, P.F * 0.025 / max(0.2, P.depth(fx, y0, z)))
            from .draw import Cam
            circ(d, c, X, Y, r, fill=(240, 230, 220), w=1)
    return draw


def _blinds(P, d, c, x0, y0, x1, y1, z, t, glow_k=1.0):
    P.quad(d, c, [(x0 - 0.06, y0 - 0.06, z), (x1 + 0.06, y0 - 0.06, z), (x1 + 0.06, y1 + 0.06, z), (x0 - 0.06, y1 + 0.06, z)],
           (200, 200, 196), w=2)
    P.quad(d, c, [(x0, y0, z - 0.005), (x1, y0, z - 0.005), (x1, y1, z - 0.005), (x0, y1, z - 0.005)], (34, 44, 70), w=1)
    # orange streetlight glow behind the slats
    gx, gy = P.p(x1 - (x1 - x0) * 0.25, y0 + (y1 - y0) * 0.7, z)
    glow(d, c, circle=(gx, gy, P.F * 0.35 / max(0.5, P.depth(x1, y0, z))), col=(250, 170, 90), alpha=0.35 * glow_k, blur=20)
    n = 11
    for i in range(n):
        yy = y0 + (y1 - y0) * (i + 0.5) / n
        P.quad(d, c, [(x0, yy - 0.025, z - 0.012), (x1, yy - 0.025, z - 0.012), (x1, yy + 0.02, z - 0.012),
                      (x0, yy + 0.02, z - 0.012)], (176, 176, 170), w=1)
    P.seg(d, c, (x0 + 0.08, y1, z - 0.02), (x0 + 0.08, y0 + 0.3, z - 0.02), w=1.5, fill=(150, 150, 150))  # cord


# =============================================================== LIVING ROOM
def _living_cam(view, kw):
    if view == "cam":  # nanny cam high on the wall above the TV, looking down at the couch
        return Proj((0.2, 2.32, 0.12), pitch=31, yaw=-3, F=430)
    return Proj((0.0, kw.get("cam_y", 0.98), kw.get("cam_z", 0.35)), pitch=kw.get("pitch", 3), yaw=kw.get("yaw", 0),
                F=640)


def living(d, c, t=0.0, view="front", lamp=0.0, clock="11:52", tv=0.0, **kw):
    """Back layer: walls, floor, window, wall details, lamp, side table, shelf, rug, coffee table (far side).
    view 'front' = eye level from the TV; 'cam' = the nanny cam above the TV (use with nightvision)."""
    P = _living_cam(view, kw)
    X0, X1, ZB, HY = -2.6, 2.6, 4.6, 2.5
    P.quad(d, c, [(X0, HY, 0), (X1, HY, 0), (X1, HY, ZB), (X0, HY, ZB)], CEIL, w=0)  # ceiling
    P.quad(d, c, [(X0, 0, 0), (X1, 0, 0), (X1, 0, ZB), (X0, 0, ZB)], L_FLOOR, w=0)  # floor
    for i in range(1, 26):  # floorboards
        z = i * 0.18
        P.seg(d, c, (X0, 0, z), (X1, 0, z), w=1.4, fill=shade(L_FLOOR, 0.84))
    for wall in ([(X0, 0, 0), (X0, 0, ZB), (X0, HY, ZB), (X0, HY, 0)], [(X1, 0, 0), (X1, 0, ZB), (X1, HY, ZB), (X1, HY, 0)]):
        P.quad(d, c, wall, L_WALL2, w=2)
    P.quad(d, c, [(X0, 0, ZB), (X1, 0, ZB), (X1, HY, ZB), (X0, HY, ZB)], L_WALL, w=2)  # back wall
    for i in range(-12, 13):  # wallpaper stripes
        x = i * 0.22
        P.quad(d, c, [(x, 0.12, ZB - 0.001), (x + 0.08, 0.12, ZB - 0.001), (x + 0.08, HY, ZB - 0.001),
                      (x, HY, ZB - 0.001)], shade(L_WALL, 1.05), w=0)
    for z in (0.0, 1.0, 2.0, 3.0, 4.0):  # side wall stripes
        for xw, sg in ((X0, 1), (X1, -1)):
            for k in range(4):
                zz = z + k * 0.25
                P.quad(d, c, [(xw + sg * 0.001, 0.12, zz), (xw + sg * 0.001, 0.12, zz + 0.09),
                              (xw + sg * 0.001, HY, zz + 0.09), (xw + sg * 0.001, HY, zz)], shade(L_WALL2, 1.05), w=0)
    # skirting boards
    P.quad(d, c, [(X0, 0, ZB - 0.01), (X1, 0, ZB - 0.01), (X1, 0.12, ZB - 0.01), (X0, 0.12, ZB - 0.01)], WHITE, w=1.5)
    for xw in (X0 + 0.01, X1 - 0.01):
        P.quad(d, c, [(xw, 0, 0), (xw, 0, ZB), (xw, 0.12, ZB), (xw, 0.12, 0)], WHITE, w=1.5)
    # left wall: archway to the hallway (a nightlight glows far down it)
    P.quad(d, c, [(X0 + 0.005, 0, 1.0), (X0 + 0.005, 0, 2.0), (X0 + 0.005, 2.1, 2.0), (X0 + 0.005, 2.1, 1.0)],
           (16, 16, 22), w=3)
    gx, gy = P.p(X0, 0.4, 1.7)
    glow(d, c, circle=(gx, gy, 40 * P.F / 640), col=(240, 170, 200), alpha=0.18, blur=12)
    # right wall: bookshelf
    P.box(d, c, X1 - 0.32, 0, 1.2, X1, 1.8, 2.2, WOOD_D, w=2)
    rnd = random.Random(4)
    for sh_y in (0.4, 0.85, 1.3):
        P.quad(d, c, [(X1 - 0.32, sh_y, 1.22), (X1 - 0.32, sh_y, 2.18), (X1 - 0.32, sh_y + 0.03, 2.18),
                      (X1 - 0.32, sh_y + 0.03, 1.22)], WOOD, w=1)
        z = 1.25
        while z < 2.1:
            wdt = 0.04 + rnd.random() * 0.05
            hgt = 0.22 + rnd.random() * 0.14
            colr = rnd.choice([(150, 60, 50), (60, 90, 130), (190, 170, 90), (80, 120, 80), (200, 200, 190)])
            P.quad(d, c, [(X1 - 0.33, sh_y + 0.03, z), (X1 - 0.33, sh_y + 0.03, z + wdt), (X1 - 0.33, sh_y + 0.03 + hgt, z + wdt),
                          (X1 - 0.33, sh_y + 0.03 + hgt, z)], colr, w=1)
            z += wdt + 0.01
    # back wall: window with blinds (right), three family photos, the wall clock, Emma's crayon drawing
    _blinds(P, d, c, 1.0, 0.95, 2.05, 2.0, ZB - 0.01, t)
    _frame_z(P, d, c, -1.05, 1.45, -0.6, 1.85, ZB - 0.01, (150, 170, 190), pic=_family_pic(P, d, c, 0))
    _frame_z(P, d, c, -0.45, 1.55, -0.12, 1.9, ZB - 0.01, (170, 160, 140), pic=_family_pic(P, d, c, 1))
    _frame_z(P, d, c, 0.02, 1.42, 0.42, 1.74, ZB - 0.01, (120, 150, 120), pic=_family_pic(P, d, c, 0))
    cx_, cy_ = P.p(0.72, 2.15, ZB - 0.01)
    r = P.F * 0.16 / max(0.3, P.depth(0.72, 2.15, ZB))
    circ(d, c, cx_, cy_, r, fill=(236, 232, 220), w=2.5)
    circ(d, c, cx_, cy_, r * 0.08, fill=OUT, w=0)
    hh, mm = (int(x) for x in clock.split(":"))
    for ang, ln, wd in ((((hh % 12) + mm / 60) * 30, 0.5, 3), (mm * 6, 0.78, 2)):
        a = math.radians(ang)
        line(d, c, [(cx_, cy_), (cx_ + math.sin(a) * r * ln, cy_ - math.cos(a) * r * ln)], w=wd)
    # Emma's crayon drawing taped to the wall: her, the house... and someone very tall next to her bed
    x0, x1, y0, y1, z = -2.25, -1.8, 1.05, 1.38, ZB - 0.01
    P.quad(d, c, [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], (240, 238, 228), w=1.5)
    for tx in (x0 + 0.02, x1 - 0.06):
        P.quad(d, c, [(tx, y1 - 0.03, z - 0.003), (tx + 0.05, y1 - 0.03, z - 0.003), (tx + 0.05, y1 + 0.01, z - 0.003),
                      (tx, y1 + 0.01, z - 0.003)], (220, 210, 160), w=0)
    P.seg(d, c, (x0 + 0.08, y0 + 0.05, z - 0.004), (x0 + 0.08, y0 + 0.13, z - 0.004), w=1.6, fill=(190, 80, 200))
    P.seg(d, c, (x0 + 0.3, y0 + 0.04, z - 0.004), (x0 + 0.3, y0 + 0.27, z - 0.004), w=1.6, fill=(70, 70, 70))
    P.seg(d, c, (x0 + 0.26, y0 + 0.2, z - 0.004), (x0 + 0.36, y0 + 0.08, z - 0.004), w=1.2, fill=(70, 70, 70))
    # floor lamp (left of the couch) and side table with a plant (right)
    P.box(d, c, -1.78, 0, 3.42, -1.52, 0.03, 3.68, (40, 40, 44), w=1.5)
    P.seg(d, c, (-1.65, 0.03, 3.55), (-1.65, 1.4, 3.55), w=3, fill=(50, 50, 54))
    sh = [(-1.86, 1.36, 3.55), (-1.44, 1.36, 3.55), (-1.52, 1.64, 3.55), (-1.78, 1.64, 3.55)]
    lamp_col = mix((200, 186, 150), (255, 236, 180), lamp)
    P.quad(d, c, sh, lamp_col, w=2)
    if lamp > 0:
        gx, gy = P.p(-1.65, 1.5, 3.55)
        glow(d, c, circle=(gx, gy, 260 * P.F / 640), col=(255, 210, 140), alpha=0.22 * lamp, blur=60)
    P.box(d, c, 1.32, 0, 3.3, 1.86, 0.56, 3.82, WOOD, w=2)
    P.box(d, c, 1.48, 0.56, 3.46, 1.66, 0.74, 3.62, (176, 90, 64), w=1.5)  # pot
    for i in range(6):
        a = i / 5 * math.pi
        P.seg(d, c, (1.57, 0.74, 3.54), (1.57 + math.cos(a) * 0.22, 0.95 + math.sin(a) * 0.12, 3.54), w=4,
              fill=(60, 110, 60))
    _frame_z(P, d, c, 1.68, 0.56, 1.82, 0.74, 3.42, (180, 170, 150))
    # rug
    P.quad(d, c, [(-1.5, 0.002, 1.4), (1.5, 0.002, 1.4), (1.5, 0.002, 3.3), (-1.5, 0.002, 3.3)], L_RUG, w=2)
    P.quad(d, c, [(-1.38, 0.003, 1.52), (1.38, 0.003, 1.52), (1.38, 0.003, 3.18), (-1.38, 0.003, 3.18)], None,
           w=2, outline=(150, 100, 80))
    # ceiling: dead light fixture + smoke detector with a blinking red LED
    cx_, cy_ = P.p(0, HY, 2.4)
    rr = P.F * 0.22 / max(0.4, P.depth(0, HY, 2.4))
    ell(d, c, cx_, cy_, rr, rr * 0.35, fill=(210, 210, 200), w=2)
    sx, sy = P.p(-1.2, HY, 3.6)
    rr = P.F * 0.07 / max(0.4, P.depth(-1.2, HY, 3.6))
    ell(d, c, sx, sy, rr, rr * 0.4, fill=(236, 236, 230), w=1.5)
    if (t % 2.0) < 0.12:
        circ(d, c, sx, sy, max(1.5, rr * 0.18), fill=(255, 40, 30), w=0)
    if view == "front" and tv > 0:  # the TV (behind the camera) lights the back wall
        pass


def living_couch(d, c, t=0.0, view="front", dent=0.0, **kw):
    """Middle layer: the couch back and seat cushions (sitting characters go in front of this)."""
    P = _living_cam(view, kw)
    x0, x1, z0, z1 = -1.15, 1.15, 3.0, 3.85
    P.box(d, c, x0, 0.06, z1 - 0.28, x1, 0.95, z1, COUCH_D, w=3)  # back
    for i, (a, b) in enumerate(((-0.93, 0.0), (0.0, 0.93))):  # back cushions
        sink = dent * 0.05 if i == 1 else 0.0
        P.box(d, c, a + 0.02, 0.46, z1 - 0.46 + sink, b - 0.02, 0.9 - sink * 0.6, z1 - 0.28, COUCH, w=2.5)
    P.box(d, c, x0, 0.06, z0, x1, 0.3, z1 - 0.28, COUCH_D, w=3)  # base
    for i, (a, b) in enumerate(((-0.93, 0.0), (0.0, 0.93))):  # seat cushions (the right one can sag)
        sag = dent * 0.12 if i == 1 else 0.0
        P.box(d, c, a + 0.01, 0.3, z0 + 0.02, b - 0.01, 0.46 - sag, z1 - 0.46, COUCH, w=2.5)
        if sag > 0.01:  # a deep dent and creases where something is sitting
            dp = [P.p((a + b) / 2 + math.cos(q) * 0.3, 0.46 - sag + 0.003, (z0 + z1 - 0.46) / 2 + math.sin(q) * 0.16)
                  for q in [k_ * math.pi / 8 for k_ in range(16)]]
            glow(d, c, dp, col=(10, 14, 26), alpha=0.45 * dent, blur=6)
            for k in (-0.12, 0.0, 0.12):
                P.seg(d, c, ((a + b) / 2 + k, 0.46 - sag + 0.002, z0 + 0.1), ((a + b) / 2 + k * 0.4, 0.46 - sag + 0.002,
                      z1 - 0.5), w=1.5, fill=shade(COUCH, 0.7))
    # feet
    for xx in (x0 + 0.06, x1 - 0.1):
        P.box(d, c, xx, 0, z0 + 0.04, xx + 0.04, 0.06, z0 + 0.08, (30, 24, 20), w=1)
    # a throw pillow and Emma's stuffed bunny left on the couch
    P.box(d, c, -1.0, 0.46, 3.32, -0.82, 0.68, 3.4, (230, 190, 90), w=2)
    # armrests and the front of the seat (sitting legs are drawn after this, in front of it)
    for a, b in ((-1.15, -0.93), (0.93, 1.15)):
        P.box(d, c, a, 0.06, 3.0, b, 0.64, 3.85, COUCH_D, w=3)
    # seat front panel
    P.quad(d, c, [(-0.93, 0.06, 3.0), (0.93, 0.06, 3.0), (0.93, 0.3, 3.0), (-0.93, 0.3, 3.0)], COUCH_D, w=3)
    sag = dent * 0.12
    for a_, b_, sg in ((-0.92, -0.01, 0.0), (0.01, 0.92, sag)):  # front faces of the seat cushions
        P.quad(d, c, [(a_, 0.3, 3.02), (b_, 0.3, 3.02), (b_, 0.46 - sg, 3.02), (a_, 0.46 - sg, 3.02)], COUCH, w=2.5)


def living_front(d, c, t=0.0, view="front", tv=0.0, glowk=0.0, **kw):
    """Top layer: coffee table with popcorn, juice box, remote, the monitor's charging dock."""
    P = _living_cam(view, kw)
    # coffee table
    for lx, lz in ((-0.7, 1.95), (0.66, 1.95), (-0.7, 2.31), (0.66, 2.31)):
        P.box(d, c, lx, 0, lz, lx + 0.04, 0.38, lz + 0.04, WOOD_D, w=1.5)
    P.box(d, c, -0.75, 0.38, 1.9, 0.75, 0.42, 2.4, WOOD, w=2.5)
    P.box(d, c, -0.42, 0.42, 2.06, -0.16, 0.5, 2.26, (226, 226, 230), w=2)  # popcorn bowl
    for i in range(9):
        px_, py_ = P.p(-0.4 + (i % 5) * 0.055, 0.51 + (i // 5) * 0.012, 2.1 + (i % 3) * 0.05)
        r = P.F * 0.018 / max(0.4, P.depth(-0.3, 0.5, 2.15))
        circ(d, c, px_, py_, r, fill=(250, 240, 200), w=1)
    P.box(d, c, 0.1, 0.42, 2.12, 0.16, 0.54, 2.17, (120, 200, 230), w=1.5)  # juice box
    P.seg(d, c, (0.14, 0.54, 2.14), (0.16, 0.6, 2.14), w=1.5, fill=(240, 240, 240))
    P.box(d, c, 0.3, 0.42, 2.2, 0.5, 0.44, 2.26, (30, 30, 34), w=1.5)  # remote
    P.box(d, c, -0.66, 0.42, 2.24, -0.52, 0.46, 2.34, (236, 236, 232), w=1.5)  # monitor dock
    lx, ly = P.p(-0.59, 0.46, 2.26)
    circ(d, c, lx, ly, max(1.2, P.F * 0.008 / P.depth(-0.59, 0.46, 2.26)), fill=(80, 255, 120), w=0)
    if tv > 0 and view == "front":  # flickering blue TV light over everything (TV is behind the camera)
        k = tv * (0.75 + 0.25 * math.sin(t * 9.0) * math.sin(t * 3.7))
        glow(d, c, [(-400, -400), (W + 400, -400), (W + 400, H + 400), (-400, H + 400)], col=(120, 160, 255),
             alpha=0.16 * k)
    if glowk > 0:  # the monitor's screen lighting Nico's face (small soft cool glow)
        gx, gy = kw.get("glow_x", 330), kw.get("glow_y", 560)
        glow(d, c, circle=(gx, gy, 110), col=(170, 230, 190), alpha=0.22 * glowk, blur=30)


# =============================================================== EMMA'S ROOM
def _room_cam(view, kw):
    if view == "cam":  # nanny cam above the door
        return Proj((0.95, 2.28, 0.08), pitch=36, yaw=-14, F=420)
    return Proj((kw.get("cam_x", 0.95), kw.get("cam_y", 1.28), kw.get("cam_z", -0.1)), pitch=kw.get("pitch", 7),
                yaw=kw.get("yaw", -14), F=kw.get("F", 520))


def emma_room(d, c, t=0.0, view="room", closet=0.0, emma="asleep", emma_sit=0.0, nightlight=1.0, **kw):
    """Emma's bedroom. view 'room' (eye level from the doorway, yaw can pan), 'cam' (the nanny cam above the
    door), 'crack' (seen through the gap of the half-closed door from the hallway). closet 0..1 opens the
    closet door. emma: 'asleep', 'awake', 'none'; emma_sit 0..1 sits her up."""
    from . import chars_house as chh
    P = _room_cam(view, kw)
    X0, X1, ZB, HY = -1.7, 1.7, 3.6, 2.4
    P.quad(d, c, [(X0, HY, -0.5), (X1, HY, -0.5), (X1, HY, ZB), (X0, HY, ZB)], shade(E_WALL, 0.55), w=0)
    P.quad(d, c, [(X0, 0, -0.5), (X1, 0, -0.5), (X1, 0, ZB), (X0, 0, ZB)], E_FLOOR, w=0)
    for i in range(-8, 9):  # floorboards running away from the door
        x = i * 0.2
        P.seg(d, c, (x, 0, -0.5), (x, 0, ZB), w=1.2, fill=shade(E_FLOOR, 0.86))
    P.quad(d, c, [(X0, 0, -0.5), (X0, 0, ZB), (X0, HY, ZB), (X0, HY, -0.5)], E_WALL2, w=2)
    P.quad(d, c, [(X1, 0, -0.5), (X1, 0, ZB), (X1, HY, ZB), (X1, HY, -0.5)], E_WALL2, w=2)
    P.quad(d, c, [(X0, 0, ZB), (X1, 0, ZB), (X1, HY, ZB), (X0, HY, ZB)], E_WALL, w=2)
    for i in range(-7, 8):  # little star pattern on the wallpaper (back wall)
        for j in range(5):
            sx, sy = P.p(i * 0.24 + (j % 2) * 0.12, 0.35 + j * 0.42, ZB - 0.002)
            r = P.F * 0.012 / max(0.4, P.depth(0, 1, ZB))
            circ(d, c, sx, sy, r, fill=shade(E_WALL, 1.12), w=0)
    for xw in (X0 + 0.005, X1 - 0.005):
        P.quad(d, c, [(xw, 0, -0.5), (xw, 0, ZB), (xw, 0.1, ZB), (xw, 0.1, -0.5)], WHITE, w=1.2)
    P.quad(d, c, [(X0, 0, ZB - 0.005), (X1, 0, ZB - 0.005), (X1, 0.1, ZB - 0.005), (X0, 0.1, ZB - 0.005)], WHITE, w=1.2)
    # window with pink curtains and the moon
    wx0, wx1, wy0, wy1, z = -0.55, 0.25, 1.0, 1.9, ZB - 0.01
    P.quad(d, c, [(wx0 - 0.05, wy0 - 0.05, z), (wx1 + 0.05, wy0 - 0.05, z), (wx1 + 0.05, wy1 + 0.05, z),
                  (wx0 - 0.05, wy1 + 0.05, z)], WHITE, w=2)
    P.quad(d, c, [(wx0, wy0, z - 0.003), (wx1, wy0, z - 0.003), (wx1, wy1, z - 0.003), (wx0, wy1, z - 0.003)],
           (20, 28, 54), w=1.5)
    mx, my = P.p(wx1 - 0.2, wy1 - 0.22, z - 0.004)
    rr = P.F * 0.07 / max(0.5, P.depth(wx1, wy1, z))
    circ(d, c, mx, my, rr, fill=(236, 234, 214), w=0)
    P.seg(d, c, ((wx0 + wx1) / 2, wy0, z - 0.006), ((wx0 + wx1) / 2, wy1, z - 0.006), w=3, fill=WHITE)
    P.seg(d, c, (wx0, (wy0 + wy1) / 2, z - 0.006), (wx1, (wy0 + wy1) / 2, z - 0.006), w=3, fill=WHITE)
    sway = math.sin(t * 0.7) * 0.015
    for a, b in ((wx0 - 0.2, wx0 + 0.08), (wx1 - 0.08, wx1 + 0.2)):
        P.quad(d, c, [(a, wy1 + 0.12, z - 0.02), (b, wy1 + 0.12, z - 0.02), (b + sway, wy0 - 0.15, z - 0.02),
                      (a, wy0 - 0.18, z - 0.02)], (226, 150, 176), w=2)
    P.seg(d, c, (wx0 - 0.28, wy1 + 0.13, z - 0.03), (wx1 + 0.28, wy1 + 0.13, z - 0.03), w=3, fill=(200, 200, 200))
    # nightlight (a little moon in the outlet) and its warm pool on the floor
    nx, ny = P.p(0.15, 0.32, ZB - 0.01)
    rr = P.F * 0.045 / max(0.5, P.depth(0.15, 0.32, ZB))
    if nightlight > 0:
        glow(d, c, circle=(nx, ny, rr * 6), col=(255, 210, 150), alpha=0.28 * nightlight, blur=18)
        fp = [P.p(0.15 + math.cos(a) * 0.55, 0.003, ZB - 0.35 + math.sin(a) * 0.3)
              for a in [i * math.pi / 10 for i in range(20)]]
        glow(d, c, fp, col=(255, 200, 140), alpha=0.12 * nightlight, blur=14)
    circ(d, c, nx, ny, rr, fill=(255, 236, 170) if nightlight > 0 else (190, 180, 150), w=1.5)
    # right wall: shelf with a bunny and books, two crayon drawings
    P.box(d, c, X1 - 0.24, 0.98, 1.2, X1, 1.02, 2.2, WOOD, w=1.5)
    for i, colr in enumerate([(200, 80, 80), (80, 140, 200), (240, 200, 80), (120, 190, 120)]):
        P.box(d, c, X1 - 0.2, 1.02, 1.95 + i * 0.05, X1 - 0.04, 1.24 - i * 0.02, 1.99 + i * 0.05, colr, w=1)
    bx, by = P.p(X1 - 0.12, 1.02, 1.45)
    bs = P.F / max(0.5, P.depth(X1, 1.0, 1.45)) / 200  # stuffed bunny (about 25 cm)
    ell(d, c, bx, by - 14 * bs, 11 * bs, 13 * bs, fill=(240, 236, 240), w=1.5)
    circ(d, c, bx, by - 34 * bs, 9 * bs, fill=(240, 236, 240), w=1.5)
    for sx in (-1, 1):
        ell(d, c, bx + sx * 4 * bs, by - 50 * bs, 3 * bs, 9 * bs, fill=(240, 236, 240), w=1.5)
    for z0, colr in ((2.4, (250, 246, 236)), (2.85, (246, 250, 240))):
        P.quad(d, c, [(X1 - 0.01, 1.25, z0), (X1 - 0.01, 1.25, z0 + 0.34), (X1 - 0.01, 1.58, z0 + 0.34),
                      (X1 - 0.01, 1.58, z0)], colr, w=1.2)
        P.seg(d, c, (X1 - 0.012, 1.3, z0 + 0.06), (X1 - 0.012, 1.5, z0 + 0.25), w=1.5, fill=(220, 90, 160))
        P.seg(d, c, (X1 - 0.012, 1.35, z0 + 0.2), (X1 - 0.012, 1.46, z0 + 0.3), w=1.5, fill=(80, 140, 220))
    # round rug, toy blocks, teddy bear
    P.quad(d, c, _circle3(P, 0.25, 0.002, 1.9, 0.7), (196, 160, 200), w=2)
    P.quad(d, c, _circle3(P, 0.25, 0.003, 1.9, 0.5), None, w=1.5, outline=(170, 130, 180))
    for i, (bxx, bzz, colr) in enumerate(((0.35, 1.0, (220, 70, 70)), (0.48, 1.08, (70, 120, 220)),
                                          (0.4, 1.06, (240, 200, 60)))):
        hy = 0.08 if i < 2 else 0.16
        P.box(d, c, bxx, hy - 0.08, bzz, bxx + 0.08, hy, bzz + 0.08, colr, w=1.2)
    tx, ty = P.p(1.4, 0, 1.6)
    ts = P.F / max(0.5, P.depth(1.4, 0.15, 1.6)) / 200
    ell(d, c, tx, ty - 20 * ts, 22 * ts, 22 * ts, fill=(170, 120, 80), w=2)
    circ(d, c, tx, ty - 52 * ts, 16 * ts, fill=(170, 120, 80), w=2)
    for sx in (-1, 1):
        circ(d, c, tx + sx * 12 * ts, ty - 66 * ts, 6 * ts, fill=(170, 120, 80), w=1.5)
    # closet in the back wall (right): dark inside with little dresses hanging
    cx0, cx1, ch = 0.45, 1.35, 2.0
    P.quad(d, c, [(cx0 - 0.05, 0, ZB - 0.005), (cx1 + 0.05, 0, ZB - 0.005), (cx1 + 0.05, ch + 0.06, ZB - 0.005),
                  (cx0 - 0.05, ch + 0.06, ZB - 0.005)], WHITE, w=2)
    P.quad(d, c, [(cx0, 0, ZB - 0.006), (cx1, 0, ZB - 0.006), (cx1, ch, ZB - 0.006), (cx0, ch, ZB - 0.006)],
           (14, 12, 18), w=2)
    if closet > 0.02:
        for i, colr in enumerate([(90, 60, 90), (60, 70, 90), (100, 70, 70)]):
            xx = cx0 + 0.18 + i * 0.25
            P.quad(d, c, [(xx - 0.08, 1.55, ZB + 0.3), (xx + 0.08, 1.55, ZB + 0.3), (xx + 0.12, 1.0, ZB + 0.3),
                          (xx - 0.12, 1.0, ZB + 0.3)], shade(colr, 0.5), w=1)
    # bed along the left wall: frame, mattress, headboard with a heart, footboard, pillow, Emma, blanket
    bx0, bx1, bz0, bz1 = -1.7, -0.8, 1.4, 3.55
    P.box(d, c, bx0 + 0.01, 0, bz1 - 0.06, bx1, 0.98, bz1, WHITE, w=2.5)  # headboard
    hx_, hy_ = P.p((bx0 + bx1) / 2, 0.8, bz1 - 0.065)
    rr = P.F * 0.05 / max(0.5, P.depth((bx0 + bx1) / 2, 0.8, bz1))
    for sx in (-1, 1):
        circ(d, c, hx_ + sx * rr * 0.6, hy_ - rr * 0.3, rr * 0.7, fill=(236, 150, 180), w=0)
    poly(d, c, [(hx_ - rr * 1.25, hy_ - rr * 0.1), (hx_ + rr * 1.25, hy_ - rr * 0.1), (hx_, hy_ + rr * 1.2)],
         (236, 150, 180), w=0)
    P.box(d, c, bx0 + 0.01, 0.08, bz0, bx1, 0.32, bz1 - 0.06, WHITE, w=2.5)  # frame
    P.box(d, c, bx0 + 0.03, 0.32, bz0 + 0.04, bx1 - 0.02, 0.48, bz1 - 0.08, (236, 236, 240), w=2)  # mattress
    P.box(d, c, bx0 + 0.12, 0.48, bz1 - 0.48, bx1 - 0.1, 0.6, bz1 - 0.1, (250, 248, 252), w=2)  # pillow
    if emma != "none":
        k = emma_sit
        hp = P.p(-1.25, 0.66 + 0.38 * k, 3.18 - 0.4 * k)
        hs = P.F / max(0.4, P.depth(-1.25, 0.7, 3.18 - 0.4 * k)) / 200
        if k > 0.05:  # torso in pyjamas, rising up out of the blanket
            tp = P.p(-1.25, 0.5, 3.0 - 0.3 * k)
            poly(d, c, [(tp[0] - 34 * hs, tp[1]), (tp[0] + 34 * hs, tp[1]), (hp[0] + 30 * hs, hp[1] + 40 * hs),
                        (hp[0] - 30 * hs, hp[1] + 40 * hs)], chh.PJ, w=2.5 * hs)
        chh.emma_face(d, c, hp[0], hp[1], hs * 0.95, eyes="closed" if emma == "asleep" else "open",
                      mouth="flat", t=t)
    # blanket (pink with white dots) covering her body
    bl = [(bx0 + 0.02, 0.5, bz0 + 0.02), (bx1 + 0.02, 0.5, bz0 + 0.02), (bx1 + 0.02, 0.62, 3.0 - 0.3 * emma_sit),
          (bx0 + 0.02, 0.62, 3.0 - 0.3 * emma_sit)]
    P.quad(d, c, bl, (236, 160, 186), w=2.5)
    P.quad(d, c, [(bx1 + 0.02, 0.5, bz0 + 0.02), (bx1 + 0.02, 0.62, 3.0 - 0.3 * emma_sit), (bx1 + 0.02, 0.2, 3.0),
                  (bx1 + 0.02, 0.2, bz0 + 0.02)], (216, 140, 166), w=2.5)
    rnd = random.Random(2)
    for i in range(14):
        px_, py_ = P.p(bx0 + 0.1 + rnd.random() * 0.75, 0.6, bz0 + 0.1 + rnd.random() * 1.4)
        circ(d, c, px_, py_, max(1.0, P.F * 0.012 / max(0.5, P.depth(-1.2, 0.6, 2.2))), fill=(250, 240, 244), w=0)
    P.box(d, c, bx0 + 0.01, 0.08, bz0 - 0.06, bx1, 0.66, bz0, WHITE, w=2.5)  # footboard
    if view == "room" and kw.get("doorframe", False):
        pass


def emma_room_front(d, c, t=0.0, view="room", closet=0.0, crack=0.18, **kw):
    """Front layer: the closet door (swings into the room) and, in 'crack' view, the door Nico peeks past."""
    P = _room_cam(view, kw)
    ZB = 3.6
    a = math.radians(105 * closet)
    hx, w_ = 1.35, 0.9
    fx, fz = hx - w_ * math.cos(a), ZB - 0.008 - w_ * math.sin(a)
    P.quad(d, c, [(hx, 0.01, ZB - 0.008), (fx, 0.01, fz), (fx, 1.99, fz), (hx, 1.99, ZB - 0.008)], (232, 228, 236), w=2.5)
    for y0, y1 in ((0.15, 0.9), (1.1, 1.85)):
        k0, k1 = 0.15, 0.85
        P.quad(d, c, [(hx + (fx - hx) * k0, y0, ZB - 0.008 + (fz - ZB) * k0), (hx + (fx - hx) * k1, y0, ZB - 0.008 + (fz - ZB) * k1),
                      (hx + (fx - hx) * k1, y1, ZB - 0.008 + (fz - ZB) * k1), (hx + (fx - hx) * k0, y1, ZB - 0.008 + (fz - ZB) * k0)],
               None, w=1.5, outline=(190, 186, 196))
    kx, ky = P.p(hx + (fx - hx) * 0.9, 1.0, ZB - 0.02 + (fz - ZB) * 0.9)
    circ(d, c, kx, ky, max(1.5, P.F * 0.025 / max(0.5, P.depth(fx, 1.0, fz))), fill=(220, 200, 120), w=1.5)
    if view == "crack":  # the dark door and frame, leaving only a narrow gap of light
        gx = kw.get("gap_x", 360)
        gw = kw.get("gap_w", 64)
        poly(d, c, [(-400, -400), (gx - gw / 2, -400), (gx - gw / 2, H + 400), (-400, H + 400)], (18, 16, 16), w=0)
        poly(d, c, [(gx + gw / 2, -400), (W + 400, -400), (W + 400, H + 400), (gx + gw / 2, H + 400)], (26, 22, 20), w=0)
        line(d, c, [(gx - gw / 2, -400), (gx - gw / 2, H + 400)], w=5, fill=(60, 52, 46))   # door edge (lit)
        line(d, c, [(gx + gw / 2, -400), (gx + gw / 2, H + 400)], w=3, fill=(46, 40, 36))   # frame edge
        for yy in (420, 980):  # hinge plates on the frame
            rect(d, c, gx + gw / 2 + 6, yy, gx + gw / 2 + 22, yy + 70, fill=(120, 110, 80), w=2)
        # wood grain on the door
        for i in range(6):
            xx = gx - gw / 2 - 60 - i * 90
            line(d, c, [(xx, -400), (xx + 10, H + 400)], w=2, fill=(26, 22, 22))


# =============================================================== HALLWAY
def _hall_cam(view, kw):
    if view == "top":  # ceiling dome camera, straight down
        return Proj((0.0, 2.42, 3.2), pitch=90, yaw=0, F=kw.get("F", 330))
    if view == "in":  # from Emma's end looking back towards the living room / front door
        return Proj((kw.get("cam_x", 0.0), kw.get("cam_y", 1.3), kw.get("cam_z", 6.15)), pitch=kw.get("pitch", 2),
                    yaw=180 + kw.get("yaw", 0), F=kw.get("F", 520))
    return Proj((kw.get("cam_x", 0.0), kw.get("cam_y", 1.5), kw.get("cam_z", 0.4)), pitch=kw.get("pitch", 2),
                yaw=kw.get("yaw", 0), F=kw.get("F", 480))


def hall(d, c, t=0.0, view="out", emma_door=0.35, tv=1.0, **kw):
    """The Pratts' hallway (1.3 m wide, 6.4 m long). Z=0: the red front door. Right wall: archway to the
    living room (TV glow) and the bathroom. Left wall: Emma's door (ajar, nightlight glow) near the end.
    view 'out' = looking towards Emma's door (cam_z dollies), 'in' = looking back to the front door,
    'top' = the ceiling dome camera."""
    P = _hall_cam(view, kw)
    X0, X1, ZE, HY = -0.65, 0.65, 6.4, 2.45
    P.quad(d, c, [(X0, HY, 0), (X1, HY, 0), (X1, HY, ZE), (X0, HY, ZE)], shade(H_WALL, 0.55), w=0)
    P.quad(d, c, [(X0, 0, 0), (X1, 0, 0), (X1, 0, ZE), (X0, 0, ZE)], H_FLOOR, w=0)
    for i in range(1, 34):
        P.seg(d, c, (X0, 0, i * 0.19), (X1, 0, i * 0.19), w=1.2, fill=shade(H_FLOOR, 0.85))
    # runner rug
    P.quad(d, c, [(-0.36, 0.003, 0.6), (0.36, 0.003, 0.6), (0.36, 0.003, 6.0), (-0.36, 0.003, 6.0)], (120, 46, 44), w=2)
    P.quad(d, c, [(-0.28, 0.004, 0.7), (0.28, 0.004, 0.7), (0.28, 0.004, 5.9), (-0.28, 0.004, 5.9)], None, w=2,
           outline=(196, 160, 110))
    walls = [([(X0, 0, 0), (X0, 0, ZE), (X0, HY, ZE), (X0, HY, 0)], H_WALL),
             ([(X1, 0, 0), (X1, 0, ZE), (X1, HY, ZE), (X1, HY, 0)], shade(H_WALL, 0.92)),
             ([(X0, 0, ZE), (X1, 0, ZE), (X1, HY, ZE), (X0, HY, ZE)], shade(H_WALL, 1.04)),
             ([(X0, 0, 0), (X1, 0, 0), (X1, HY, 0), (X0, HY, 0)], shade(H_WALL, 1.04))]
    for q, colr in walls:
        P.quad(d, c, q, colr, w=2)
    for xw in (X0 + 0.004, X1 - 0.004):
        P.quad(d, c, [(xw, 0, 0), (xw, 0, ZE), (xw, 0.1, ZE), (xw, 0.1, 0)], WHITE, w=1.2)
    # front door (Z = 0): red, three little windows, brass knob, deadbolt
    z = 0.006
    P.quad(d, c, [(-0.5, 0, z), (0.5, 0, z), (0.5, 2.1, z), (-0.5, 2.1, z)], WHITE, w=2)
    P.quad(d, c, [(-0.44, 0, z + 0.003), (0.44, 0, z + 0.003), (0.44, 2.04, z + 0.003), (-0.44, 2.04, z + 0.003)],
           DOOR_RED, w=2)
    for i in range(3):
        xx = -0.3 + i * 0.22
        P.quad(d, c, [(xx, 1.68, z + 0.005), (xx + 0.16, 1.68, z + 0.005), (xx + 0.16, 1.9, z + 0.005),
                      (xx, 1.9, z + 0.005)], (40, 50, 80), w=1.5)
    for yy in (0.25, 1.0):
        P.quad(d, c, [(-0.32, yy, z + 0.005), (0.32, yy, z + 0.005), (0.32, yy + 0.5, z + 0.005), (-0.32, yy + 0.5, z + 0.005)],
               None, w=1.5, outline=shade(DOOR_RED, 0.75))
    kx, ky = P.p(0.34, 1.0, z + 0.01)
    circ(d, c, kx, ky, max(1.5, P.F * 0.03 / max(0.3, P.depth(0.34, 1.0, z))), fill=(220, 190, 90), w=1.5)
    kx, ky = P.p(0.34, 1.16, z + 0.01)
    circ(d, c, kx, ky, max(1.2, P.F * 0.02 / max(0.3, P.depth(0.34, 1.16, z))), fill=(200, 200, 200), w=1.5)
    # right wall: archway to the living room (blue TV flicker) and the bathroom door
    xr = X1 - 0.004
    P.quad(d, c, [(xr, 0, 0.5), (xr, 0, 1.6), (xr, 2.1, 1.6), (xr, 2.1, 0.5)], (22, 26, 40), w=3)
    if tv > 0:
        k = 0.7 + 0.3 * math.sin(t * 8.0) * math.sin(t * 2.9)
        q = [P.p(xr, 0, 0.5), P.p(xr, 0, 1.6), P.p(xr, 2.1, 1.6), P.p(xr, 2.1, 0.5)]
        glow(d, c, q, col=(110, 150, 255), alpha=0.16 * k * tv, blur=8)
        fq = [P.p(xr, 0.003, 0.5), P.p(xr, 0.003, 1.6), P.p(xr - 0.7, 0.003, 1.5), P.p(xr - 0.7, 0.003, 0.6)]
        glow(d, c, fq, col=(110, 150, 255), alpha=0.1 * k * tv, blur=14)
    P.quad(d, c, [(xr, 0, 3.4), (xr, 0, 4.2), (xr, 2.02, 4.2), (xr, 2.02, 3.4)], WHITE, w=2)
    kx, ky = P.p(xr - 0.01, 1.0, 3.5)
    circ(d, c, kx, ky, max(1.4, P.F * 0.025 / max(0.3, P.depth(xr, 1.0, 3.5))), fill=(200, 200, 200), w=1.5)
    # left wall: photos, light switch, Emma's door ajar with the nightlight glow
    xl = X0 + 0.004
    for z0, z1, y0, y1, colr in ((1.4, 1.9, 1.35, 1.75, (170, 180, 200)), (2.3, 2.62, 1.45, 1.85, (190, 170, 150)),
                                 (2.8, 3.3, 1.3, 1.68, (150, 180, 150))):
        P.quad(d, c, [(xl, y0, z0), (xl, y0, z1), (xl, y1, z1), (xl, y1, z0)], (60, 44, 32), w=2)
        P.quad(d, c, [(xl + 0.003, y0 + 0.03, z0 + 0.03), (xl + 0.003, y0 + 0.03, z1 - 0.03), (xl + 0.003, y1 - 0.03, z1 - 0.03),
                      (xl + 0.003, y1 - 0.03, z0 + 0.03)], colr, w=1)
    P.quad(d, c, [(xl, 1.15, 4.7), (xl, 1.15, 4.78), (xl, 1.27, 4.78), (xl, 1.27, 4.7)], WHITE, w=1.2)
    ez0, ez1 = 4.9, 5.7
    P.quad(d, c, [(xl, 0, ez0 - 0.05), (xl, 0, ez1 + 0.05), (xl, 2.07, ez1 + 0.05), (xl, 2.07, ez0 - 0.05)], WHITE, w=2)
    P.quad(d, c, [(xl + 0.002, 0, ez0), (xl + 0.002, 0, ez1), (xl + 0.002, 2.02, ez1), (xl + 0.002, 2.02, ez0)],
           (30, 22, 30), w=2)
    gap = [(xl + 0.003, 0, ez0), (xl + 0.003, 0, ez0 + 0.8 * emma_door), (xl + 0.003, 2.02, ez0 + 0.8 * emma_door),
           (xl + 0.003, 2.02, ez0)]
    P.quad(d, c, gap, (120, 86, 100), w=0)
    gq = [P.p(*q) for q in gap]
    glow(d, c, gq, col=(255, 190, 170), alpha=0.25, blur=6)
    fl = [P.p(xl, 0.004, ez0), P.p(xl, 0.004, ez0 + 0.8 * emma_door), P.p(xl + 0.6, 0.004, ez0 + 0.9 * emma_door),
          P.p(xl + 0.6, 0.004, ez0 - 0.05)]
    glow(d, c, fl, col=(255, 190, 170), alpha=0.12, blur=10)
    # door leaf swung into Emma's room (we see its edge)
    a = math.radians(90 - 70 * emma_door)
    P.quad(d, c, [(xl, 0, ez1), (xl - 0.8 * math.sin(a) * 0.2, 0, ez1 - 0.8 * math.cos(a) * 0.0 - 0.0),
                  (xl - 0.8 * math.sin(a) * 0.2, 2.02, ez1), (xl, 2.02, ez1)], (200, 190, 196), w=1.5)
    # end wall: little table, lamp (off), a painting
    P.box(d, c, -0.35, 0, ZE - 0.35, 0.35, 0.78, ZE, WOOD, w=2)
    P.box(d, c, -0.2, 0.78, ZE - 0.24, -0.06, 0.82, ZE - 0.1, (60, 60, 60), w=1)
    P.quad(d, c, [(-0.25, 1.05, ZE - 0.17), (-0.01, 1.05, ZE - 0.17), (-0.05, 1.25, ZE - 0.17), (-0.21, 1.25, ZE - 0.17)],
           (210, 200, 170), w=1.5)
    P.seg(d, c, (-0.13, 0.82, ZE - 0.17), (-0.13, 1.05, ZE - 0.17), w=2, fill=(60, 60, 60))
    P.quad(d, c, [(-0.35, 1.35, ZE - 0.01), (0.35, 1.35, ZE - 0.01), (0.35, 1.85, ZE - 0.01), (-0.35, 1.85, ZE - 0.01)],
           (60, 44, 32), w=2)
    P.quad(d, c, [(-0.31, 1.39, ZE - 0.012), (0.31, 1.39, ZE - 0.012), (0.31, 1.81, ZE - 0.012), (-0.31, 1.81, ZE - 0.012)],
           (110, 140, 170), w=1)
    P.seg(d, c, (-0.31, 1.55, ZE - 0.013), (0.31, 1.5, ZE - 0.013), w=2, fill=(90, 120, 90))
    # ceiling: two dead lights and the dome camera (with its red dot)
    for zz in (1.8, 4.6):
        cx_, cy_ = P.p(0, HY, zz)
        rr = P.F * 0.13 / max(0.2, P.depth(0, HY, zz))
        if P.depth(0, HY, zz) > 0.2:
            ell(d, c, cx_, cy_, rr, rr * (0.3 if view != "top" else 1.0), fill=(210, 210, 200), w=1.5)
    if view != "top" and P.depth(0, HY, 3.2) > 0.2:
        cx_, cy_ = P.p(0, HY, 3.2)
        rr = P.F * 0.07 / P.depth(0, HY, 3.2)
        poly(d, c, [(cx_ - rr, cy_), (cx_ + rr, cy_), (cx_ + rr * 0.7, cy_ + rr * 0.6), (cx_ - rr * 0.7, cy_ + rr * 0.6)],
             (20, 20, 24), w=1.5)
        if (t % 1.6) < 0.8:
            circ(d, c, cx_, cy_ + rr * 0.35, max(1.2, rr * 0.12), fill=(255, 40, 30), w=0)


# =============================================================== ENTRY (flat side view of the front door)
def entry(d, c, t=0.0, door=0.0, light=0.0, **_):
    """Inside the front door, seen side-on. Floor y=1080, ceiling y=492 (2.45 m at 240 px/m). Door x 34..250.
    door 0..1 opens it inwards (cold night outside). Nico stands about x=330-380 facing left."""
    rect(d, c, -400, -900, W + 400, 492, fill=shade(H_WALL, 0.55), w=0)  # ceiling area (seen when we tilt up)
    rect(d, c, -400, 480, W + 400, 492, fill=WHITE, w=0)
    rect(d, c, -400, 492, W + 400, 1080, fill=H_WALL, w=0)
    for x in range(-400, W + 400, 52):
        rect(d, c, x, 492, x + 20, 1080, fill=shade(H_WALL, 1.04), w=0)
    rect(d, c, -400, 1052, W + 400, 1080, fill=WHITE, w=0)
    line(d, c, [(-400, 1052), (W + 400, 1052)], w=2, fill=(170, 168, 160), round_caps=False)
    # door frame + door
    rect(d, c, 18, 576, 266, 1080, fill=WHITE, w=3)
    if door > 0:  # outside: snowy porch at night
        rect(d, c, 34, 590, 250, 1080, fill=(14, 20, 40), w=0)
        rect(d, c, 34, 980, 250, 1080, fill=(170, 180, 200), w=0)
        for i in range(12):
            sx = 40 + (i * 37) % 200
            sy = 600 + ((t * 60 + i * 83) % 380)
            circ(d, c, sx, sy, 2.2, fill=(230, 236, 250), w=0)
    dw = 216 * (1 - 0.82 * door)
    poly(d, c, [(34, 590), (34 + dw, 590 - 30 * door), (34 + dw, 1080 + 20 * door), (34, 1080)], DOOR_RED, w=3)
    if door < 0.5:
        for i in range(3):
            xx = 60 + i * 56
            rect(d, c, xx, 618, xx + 42, 668, fill=(40, 50, 80), w=2)
        for yy in (700, 870):
            rect(d, c, 66, yy, 218, yy + 140, fill=None, outline=shade(DOOR_RED, 0.75), w=2)
        circ(d, c, 222, 846, 10, fill=(220, 190, 90), w=2)  # knob
        rrect(d, c, 212, 790, 232, 812, 4, fill=(200, 200, 200), w=2)  # deadbolt
        line(d, c, [(236, 770), (224, 800), (244, 806)], w=3, fill=(170, 170, 170))  # chain
        circ(d, c, 142, 690, 4, fill=(20, 20, 20), w=1)  # peephole
    # coat hooks with Mrs. Pratt's coat and Emma's little pink coat
    rect(d, c, 300, 640, 520, 656, fill=WOOD, w=2)
    for hx in (330, 400, 470):
        line(d, c, [(hx, 656), (hx + 8, 672)], w=4, fill=(200, 190, 140))
    poly(d, c, [(318, 664), (352, 664), (370, 860), (300, 860)], (90, 80, 70), w=2)
    poly(d, c, [(392, 664), (418, 664), (430, 770), (380, 770)], (236, 140, 170), w=2)
    line(d, c, [(405, 670), (405, 768)], w=2, fill=(200, 110, 140))
    # light switch, framed sign, small table with a key bowl, kid boots on a mat
    rrect(d, c, 296, 780, 318, 816, 3, fill=WHITE, w=2)
    rect(d, c, 304, 790, 310, 800 + 4 * (light > 0.5), fill=(200, 200, 200), w=1)
    rect(d, c, 560, 600, 680, 690, fill=(60, 44, 32), w=2)
    rect(d, c, 568, 608, 672, 682, fill=(240, 236, 226), w=1)
    props.fit_text(d, c, "HOME", 574, 618, 666, 672, color=(120, 60, 60), max_px=28)
    rect(d, c, 560, 860, 700, 876, fill=WOOD, w=2)
    for x in (570, 682):
        rect(d, c, x, 876, x + 10, 1080, fill=WOOD_D, w=2)
    ell(d, c, 620, 852, 30, 10, fill=(70, 110, 140), w=2)
    line(d, c, [(612, 846), (628, 850)], w=3, fill=(220, 190, 90))
    rect(d, c, 300, 1070, 520, 1086, fill=(70, 60, 56), w=2)  # door mat
    for bx in (450, 480):
        poly(d, c, [(bx, 1040), (bx + 18, 1040), (bx + 20, 1070), (bx - 6, 1070)], (236, 150, 186), w=2)
    # floor
    rect(d, c, -400, 1080, W + 400, H + 400, fill=H_FLOOR, w=0)
    for i in range(6):
        yy = 1092 + i * (14 + i * 6)
        line(d, c, [(-400, yy), (W + 400, yy)], w=2, fill=shade(H_FLOOR, 0.84), round_caps=False)
    line(d, c, [(-400, 1080), (W + 400, 1080)], w=5, fill=shade(H_FLOOR, 0.6), round_caps=False)
    if door > 0:  # cold blue light spilling in
        glow(d, c, [(250, 1080), (34, 1080), (-60, 1200), (420, 1200)], col=(150, 170, 230), alpha=0.18 * door, blur=20)
    # ceiling: smoke detector + light fixture (seen when the camera tilts up)
    ell(d, c, 470, 486, 60, 12, fill=(210, 210, 200), w=2)
    ell(d, c, 620, 486, 22, 6, fill=(236, 236, 230), w=1.5)
    if (t % 2.0) < 0.12:
        circ(d, c, 620, 488, 2.5, fill=(255, 40, 30), w=0)


# =============================================================== the handheld baby monitor (first person)
MON = (100, 250, 620, 1080)      # device body
SCREEN = (148, 312, 572, 724)    # screen area (where the camera feed is pasted)


def monitor_pov(d, c, t=0.0, bg="living", level=0.0, tv=0.0, **_):
    """Through Nico's eyes: the baby monitor held in both hands, its screen at SCREEN (filled by the shot's
    'inset' feed). bg: 'living' (dark couch room) or 'hall'. level 0..1 lights the sound LEDs (whispers)."""
    if bg == "hall":
        rect(d, c, -400, -400, W + 400, H + 400, fill=(34, 32, 30), w=0)
        poly(d, c, [(-400, 1050), (W + 400, 1050), (W + 400, H + 400), (-400, H + 400)], (50, 38, 30), w=0)
        glow(d, c, [(560, 100), (700, 80), (700, 1050), (560, 1000)], col=(255, 190, 170), alpha=0.18, blur=20)
    else:
        rect(d, c, -400, -400, W + 400, H + 400, fill=(30, 34, 38), w=0)
        rect(d, c, -400, 1000, W + 400, H + 400, fill=(46, 40, 36), w=0)  # coffee table edge, far below
        rrect(d, c, 480, 860, 700, 1000, 30, fill=(34, 44, 62), w=0)  # couch arm, out of focus
        if tv > 0:
            glow(d, c, [(-400, -400), (W + 400, -400), (W + 400, H + 400), (-400, H + 400)], col=(120, 160, 255),
                 alpha=0.08 * tv)
    x0, y0, x1, y1 = MON
    poly(d, c, [(x0 + 70, y0 - 120), (x0 + 100, y0 - 120), (x0 + 106, y0 + 10), (x0 + 64, y0 + 10)], (230, 230, 226), w=3)
    circ(d, c, x0 + 85, y0 - 122, 15, fill=(230, 230, 226), w=3)  # antenna
    rrect(d, c, x0, y0, x1, y1, 60, fill=(238, 238, 234), w=4)
    rrect(d, c, x0 + 14, y0 + 14, x1 - 14, y1 - 14, 50, fill=None, outline=(206, 206, 200), w=2)
    sx0, sy0, sx1, sy1 = SCREEN
    rrect(d, c, sx0 - 14, sy0 - 14, sx1 + 14, sy1 + 14, 14, fill=(22, 22, 26), w=3)
    rect(d, c, sx0, sy0, sx1, sy1, fill=(6, 8, 8), w=0)
    # sound LEDs (react to what the microphone hears)
    for i in range(5):
        on = level * 5 > i + 0.2 and (math.sin(t * 17 + i) > -0.6)
        colr = [(60, 220, 90), (60, 220, 90), (200, 220, 60), (240, 160, 40), (240, 60, 40)][i]
        circ(d, c, 230 + i * 65, 770, 11, fill=colr if on else shade(colr, 0.3), w=2)
    for i in range(7):  # speaker grill
        for j in range(3):
            circ(d, c, 260 + i * 33, 830 + j * 26, 6, fill=(170, 170, 166), w=0)
    props.fit_text(d, c, "LullaView", 280, 900, 440, 930, color=(140, 140, 150), max_px=22)
    for i, lab in enumerate(("-", "+")):
        circ(d, c, 220 + i * 280, 960, 26, fill=(220, 220, 214), w=3)
        props.fit_text(d, c, lab, 200 + i * 280, 940, 240 + i * 280, 980, color=(90, 90, 96), max_px=34)
    circ(d, c, 360, 980, 34, fill=(214, 214, 208), w=3)  # power button
    arc(d, c, 360, 982, 14, -60, 240, w=4, fill=(90, 90, 96))
    line(d, c, [(360, 962), (360, 980)], w=4, fill=(90, 90, 96))


def _silhouette(d, c, shapes, fill, w=4):
    """Draw several overlapping shapes as ONE solid outlined silhouette (a hand with its thumb and finger),
    so no seam or cut shows between the parts. shapes: ('poly', pts) or ('line', pts, width).
    Works on a crop around the shapes only (fast)."""
    from PIL import Image, ImageDraw, ImageFilter
    img = d._image
    k = max(3, int(c.s(w)) | 1)
    pts_all = []
    for sh in shapes:
        pad = c.s(sh[2]) if sh[0] == "line" else 0
        for q in sh[1]:
            X, Y = c.p(*q)
            pts_all += [(X - pad, Y - pad), (X + pad, Y + pad)]
    x0 = int(max(0, min(p[0] for p in pts_all) - k)); y0 = int(max(0, min(p[1] for p in pts_all) - k))
    x1 = int(min(img.size[0], max(p[0] for p in pts_all) + k)); y1 = int(min(img.size[1], max(p[1] for p in pts_all) + k))
    if x1 <= x0 or y1 <= y0:
        return
    m = Image.new("L", (x1 - x0, y1 - y0), 0)
    md = ImageDraw.Draw(m)
    for sh in shapes:
        pts = [(c.p(*q)[0] - x0, c.p(*q)[1] - y0) for q in sh[1]]
        if sh[0] == "poly":
            md.polygon(pts, fill=255)
        else:
            r = c.s(sh[2]) / 2
            md.line(pts, fill=255, width=int(c.s(sh[2])), joint="curve")
            for X, Y in pts:
                md.ellipse([X - r, Y - r, X + r, Y + r], fill=255)
    edge = m.filter(ImageFilter.MaxFilter(k))
    img.paste(OUT, (x0, y0, x1, y1), edge)
    img.paste(fill, (x0, y0, x1, y1), m)


def _pov_hand(d, c, side, press=0.0):
    """One of Nico's hands holding the monitor's lower corner, seen from his eyes: the wrist coming out of the
    sleeve, the palm wrapped round the side (fingers on the back), the long thumb lying on the front face.
    side -1 left, +1 right. press 0..1 swings the right thumb over onto the power button."""
    skin, line_c = (250, 250, 250), (196, 192, 192)
    dx = -40 * press if side > 0 else 0.0

    def X(x):
        return (x if side < 0 else W - x) + dx
    base = (X(150), 1000)
    tip = (X(212), 828)
    if side > 0 and press > 0:
        tip = (tip[0] + (372 - tip[0]) * press, tip[1] + (958 - tip[1]) * press)
    palm = [(X(118 + 92 * math.cos(q)), 1020 + 104 * math.sin(q)) for q in [k_ * math.pi / 10 for k_ in range(20)]]
    wrist = [(X(36), 1330), (X(214), 1330), (X(206), 1060), (X(40), 1080)]
    _silhouette(d, c, [("poly", wrist), ("poly", palm), ("line", [(X(72), 1040), (X(78), 900)], 52),
                       ("line", [base, ((base[0] + tip[0]) / 2, (base[1] + tip[1]) / 2 - 4), tip], 60)], skin)
    # thumb knuckle crease, thumbnail, the crease where the thumb meets the palm, finger joint on the edge
    ang = math.atan2(tip[1] - base[1], tip[0] - base[0])
    mx, my = base[0] + (tip[0] - base[0]) * 0.55, base[1] + (tip[1] - base[1]) * 0.55
    nx, ny = -math.sin(ang), math.cos(ang)
    line(d, c, [(mx - nx * 18, my - ny * 18), (mx + nx * 18, my + ny * 18)], w=2.5, fill=line_c)
    ex, ey = tip[0] - math.cos(ang) * 10, tip[1] - math.sin(ang) * 10
    nail = [(ex + nx * 15, ey + ny * 15), (ex + math.cos(ang) * 14 + nx * 10, ey + math.sin(ang) * 14 + ny * 10),
            (ex + math.cos(ang) * 14 - nx * 10, ey + math.sin(ang) * 14 - ny * 10), (ex - nx * 15, ey - ny * 15)]
    poly(d, c, nail, (232, 226, 226), w=2)
    arc(d, c, X(150), 1060, 46, 200 if side < 0 else 280, 260 if side < 0 else 340, w=2.5, fill=line_c)
    line(d, c, [(X(56), 930), (X(96), 934)], w=2.5, fill=line_c)


def monitor_pov_front(d, c, t=0.0, thumb=0.0, press=0.0, glare=True, **_):
    """Nico's hands holding the monitor's lower corners (orange sleeves at the wrists), screen glare.
    press 0..1 moves his right thumb onto the power button."""
    hood, hood_d = (226, 98, 42), (176, 70, 30)
    if glare:
        glow(d, c, [(SCREEN[0] + 20, SCREEN[1] + 6), (SCREEN[0] + 160, SCREEN[1] + 6), (SCREEN[0] + 60, SCREEN[3] - 6),
                    (SCREEN[0] - 20, SCREEN[3] - 6)], col=(255, 255, 255), alpha=0.05)
    for side in (-1, 1):
        _pov_hand(d, c, side, press)
    for side in (-1, 1):  # sleeves covering the wrists
        dx = -40 * press if side > 0 else 0.0

        def X(x):
            return (x if side < 0 else W - x) + dx
        poly(d, c, [(X(-60), H + 80), (X(260), H + 80), (X(232), 1190), (X(16), 1176)], hood, w=4)
        poly(d, c, [(X(10), 1172), (X(238), 1186), (X(232), 1232), (X(4), 1220)], hood_d, w=3)


# =============================================================== the TV, over Nico's shoulder
TVS = (64, 300, 656, 634)   # TV screen area


def tv_room(d, c, t=0.0, on=1.0, **_):
    """The living room's TV wall (behind the front camera): TV on a low cabinet, screen at TVS."""
    rect(d, c, -400, -400, W + 400, H + 400, fill=shade(L_WALL, 0.6), w=0)
    for x in range(-400, W + 400, 48):
        rect(d, c, x, -400, x + 18, 1000, fill=shade(L_WALL, 0.63), w=0)
    rect(d, c, -400, 1000, W + 400, H + 400, fill=shade(L_FLOOR, 0.7), w=0)
    x0, y0, x1, y1 = TVS
    rect(d, c, x0 - 22, y0 - 22, x1 + 22, y1 + 30, fill=(16, 16, 18), w=4)
    rect(d, c, x0, y0, x1, y1, fill=(4, 5, 6), w=0)
    circ(d, c, x1 - 10, y1 + 16, 3, fill=(255, 60, 40) if on < 0.5 else (60, 220, 90), w=0)
    rect(d, c, 300, y1 + 30, 420, y1 + 60, fill=(20, 20, 22), w=3)  # stand
    rect(d, c, 40, 820, 680, 990, fill=WOOD_D, w=4)  # cabinet
    for xx in (120, 360, 600):
        line(d, c, [(xx, 830), (xx, 980)], w=2, fill=shade(WOOD_D, 0.7))
    rect(d, c, 400, 790, 520, 820, fill=(30, 30, 34), w=2)  # a game console
    rect(d, c, 120, 760, 160, 820, fill=(200, 200, 196), w=2)  # framed photo on the cabinet
    rect(d, c, 126, 766, 154, 798, fill=(150, 170, 190), w=0)
    if on > 0:
        k = 0.8 + 0.2 * math.sin(t * 7.0)
        glow(d, c, [(x0 - 120, y0 - 120), (x1 + 120, y0 - 120), (x1 + 160, y1 + 240), (x0 - 160, y1 + 240)],
             col=(170, 230, 190), alpha=0.06 * on * k, blur=60)


SETS = {
    "living": (living, living_couch, living_front),
    "emma_room": (emma_room, emma_room_front),
    "hall": (hall, None),
    "entry": (entry, None),
    "monitor_pov": (monitor_pov, monitor_pov_front),
    "tv_room": (tv_room, None),
}
