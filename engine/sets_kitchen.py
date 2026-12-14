"""The new house's kitchen at midnight and the dark back yard (ep012, 'Biscuit'), plus the lost-dog poster
on its pole and a macro of the back door's lock.

The kitchen and the yard are one 3D world (engine/proj.py, metres): X across, Y up, Z from the front of the
kitchen (z = 0) to the back wall (z = 4.8) with the back door (glass window up top, a pet flap at the
bottom), the porch and its light outside, then the yard down to the fence (z = 15).

Views (any takes cam_x / cam_y / cam_z / tx / ty / tz / F overrides):
  wide     the kitchen from the front, eye level
  under    from under the kitchen table, on the floor, looking at the back door
  bowl     low, close on the old dog bowl by the door
  glass    Nico's eyes at the door, looking out through its window into the yard
  phone    facing Nico by the door (the door window behind him)
  flap     outside, at the pet flap, looking in along the floor (the thing's own eyes)
  pov_down / pov_up   Nico's eyes with his back to the fridge, looking down / up
Layers: back = the yard (and the room behind the door), front = the door / walls with their holes, top = the
table top (under view). Actors standing outside go in "actors" (they are hidden by the door around the glass).
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow, rotated
from .proj import Proj
from . import props

X0, X1, ZB, HY = -2.6, 2.6, 4.8, 2.5
DOOR = (0.5, 1.4)           # back door x range
DOOR_H = 2.05
WIN = (0.64, 1.26, 1.08, 1.86)  # door window x0, x1, y0, y1
FLAP = (0.79, 1.11, 0.05, 0.37)  # pet flap x0, x1, y0, y1
SINKWIN = (-1.75, -0.55, 1.12, 1.9)

WALLC = (196, 184, 140)
WALLC2 = (178, 166, 124)
TILE_A = (214, 210, 196)
TILE_B = (150, 150, 150)
CAB = (120, 150, 140)
CAB_D = (92, 118, 110)
TOP = (224, 222, 214)
DOORC = (236, 232, 222)
DOORC_D = (200, 196, 186)
WOOD = (140, 100, 66)
BOX = (176, 136, 90)
FRIDGE = (232, 234, 236)
SKY = (14, 18, 38)
GRASS = (22, 34, 30)
GRASS_L = (44, 60, 46)
FENCE = (40, 38, 40)
PORCH = (70, 60, 54)


def _look(pos, tgt):
    dx, dy, dz = tgt[0] - pos[0], tgt[1] - pos[1], tgt[2] - pos[2]
    return -math.degrees(math.atan2(dy, math.hypot(dx, dz))), math.degrees(math.atan2(dx, dz))


VIEWS = {
    "wide": ((-0.1, 1.55, 0.25), (0.2, 1.05, 4.8), 520),
    "under": ((-0.35, 0.3, 1.45), (0.95, 0.28, 4.8), 520),
    "bowl": ((0.05, 0.42, 3.75), (0.55, 0.1, 4.7), 640),
    "glass": ((0.95, 1.55, 4.15), (0.95, 1.0, 12.0), 520),
    "phone": ((0.2, 1.5, 2.6), (0.9, 1.4, 4.8), 560),
    "flap": ((0.95, 0.2, 5.05), (0.9, 0.35, 2.0), 460),
    "pov_down": ((1.75, 1.55, 3.0), (0.9, 0.2, 2.6), 520),
    "pov_up": ((1.75, 1.5, 3.0), (0.6, 1.9, 2.4), 480),
}


def kcam(view, kw):
    pos, tgt, F = VIEWS.get(view, VIEWS["wide"])
    x, y, z = kw.get("cam_x", pos[0]), kw.get("cam_y", pos[1]), kw.get("cam_z", pos[2])
    tgt = (kw.get("tx", tgt[0]), kw.get("ty", tgt[1]), kw.get("tz", tgt[2]))
    pitch, yaw = _look((x, y, z), tgt)
    return Proj((x, y, z), pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", F))


def place(view, X, Z, Y=0.0, k=1.0, **kw):
    P = kcam(view, kw)
    (sx, sy), s = P.place(X, Z, Y=Y, k=k)
    return sx, sy, s


def _box(P, d, c, x0, y0, z0, x1, y1, z1, col, w=2):
    P.box(d, c, x0, y0, z0, x1, y1, z1, col, w=w)


# ------------------------------------------------------------------ outside: the yard at night
def _yard(P, d, c, t, porch=1.0):
    rect(d, c, -600, -900, W + 600, H + 900, fill=SKY, w=0)
    # the horizon glow and far trees
    rnd = random.Random(5)
    for i in range(40):  # stars
        X, Y, Z = rnd.uniform(-60, 60), rnd.uniform(14, 40), 70
        if P.depth(X, Y, Z) > 1:
            sx, sy = P.p(X, Y, Z)
            circ(d, c, sx, sy, 1.0 + (i % 3 == 0), fill=(150, 160, 200), w=0)
    G = 200
    P.quad(d, c, [(-G, -0.45, 6.2), (G, -0.45, 6.2), (G, -0.45, 60), (-G, -0.45, 60)], GRASS, w=0)
    for i in range(14):  # tree line behind the fence
        X = -14 + i * 2.2
        h = 5 + (i * 37 % 5)
        P.quad(d, c, [(X - 1.6, -0.45, 17), (X + 1.6, -0.45, 17), (X + 0.2, h, 17), (X - 0.2, h, 17)], (10, 16, 20), w=0)
    # fence
    P.quad(d, c, [(-9, -0.45, 15), (9, -0.45, 15), (9, 1.4, 15), (-9, 1.4, 15)], FENCE, w=2)
    for i in range(37):
        X = -9 + i * 0.5
        P.seg(d, c, (X, -0.45, 14.99), (X, 1.45, 14.99), w=1.5, fill=shade(FENCE, 1.4))
    # a shed on the right and a swing set left behind by the old family
    _box(P, d, c, 3.0, -0.45, 10.5, 5.2, 1.6, 12.6, (46, 42, 44))
    for X in (-3.6, -2.0):
        P.seg(d, c, (X, -0.45, 10.2), (X - 0.3, 1.8, 10.6), w=3, fill=(70, 70, 76))
        P.seg(d, c, (X, -0.45, 11.0), (X - 0.3, 1.8, 10.6), w=3, fill=(70, 70, 76))
    P.seg(d, c, (-3.9, 1.8, 10.6), (-2.3, 1.8, 10.6), w=3, fill=(70, 70, 76))
    sw = math.sin(t * 0.9) * 0.08
    for X in (-3.4, -2.6):
        P.seg(d, c, (X, 1.8, 10.6), (X + sw, 0.55, 10.6), w=1.2, fill=(90, 90, 96))
    P.seg(d, c, (-3.4 + sw, 0.55, 10.6), (-2.6 + sw, 0.55, 10.6), w=4, fill=(120, 40, 40))
    # grass texture: light tufts in the porch light, darker further away
    for i in range(160):
        X, Z = rnd.uniform(-6, 7), rnd.uniform(6.3, 14.5)
        dep = P.depth(X, -0.45, Z)
        if dep < 0.5:
            continue
        lit = max(0.0, 1.0 - (math.hypot(X - 0.95, Z - 5.2) - 1.0) / 4.5) * porch
        col = mix(GRASS, GRASS_L, lit)
        a, b = P.p(X, -0.45, Z), P.p(X + 0.03, -0.3, Z)
        line(d, c, [a, b], w=max(1.0, 40 / dep), fill=col)
    # the pool of porch light on the grass
    pts = [P.p(0.95 + math.cos(a) * 3.2, -0.449, 6.9 + math.sin(a) * 2.2) for a in [k * math.pi / 12 for k in range(24)]]
    if all(P.depth(0.95 + math.cos(a) * 3.2, -0.45, 6.9 + math.sin(a) * 2.2) > 0.2 for a in [k * math.pi / 12 for k in range(24)]):
        glow(d, c, pts, col=(220, 190, 120), alpha=0.22 * porch, blur=40)
    # porch: boards, two steps down to the grass, the railing posts
    P.quad(d, c, [(-1.5, 0, 4.8), (3.2, 0, 4.8), (3.2, 0, 6.0), (-1.5, 0, 6.0)], mix(PORCH, (150, 130, 100), 0.4 * porch), w=0)
    for i in range(7):
        P.seg(d, c, (-1.5, 0.002, 4.85 + i * 0.18), (3.2, 0.002, 4.85 + i * 0.18), w=1.2, fill=shade(PORCH, 0.7))
    P.quad(d, c, [(-1.5, -0.22, 6.0), (3.2, -0.22, 6.0), (3.2, 0, 6.0), (-1.5, 0, 6.0)], shade(PORCH, 0.8), w=1.5)
    P.quad(d, c, [(-1.5, -0.22, 6.2), (3.2, -0.22, 6.2), (3.2, -0.22, 6.0), (-1.5, -0.22, 6.0)], shade(PORCH, 0.9), w=1.5)
    P.quad(d, c, [(-1.5, -0.45, 6.2), (3.2, -0.45, 6.2), (3.2, -0.22, 6.2), (-1.5, -0.22, 6.2)], shade(PORCH, 0.7), w=1.5)
    for X in (-1.45, 3.15):
        P.seg(d, c, (X, 0, 5.95), (X, 0.95, 5.95), w=3, fill=(90, 80, 70))


def _porch_light(P, d, c, t, k=1.0):
    X, Y, Z = 1.65, 2.05, 4.86
    if P.depth(X, Y, Z) > 0.3 and k > 0:
        sx, sy = P.p(X, Y, Z)
        r = P.F * 0.06 / P.depth(X, Y, Z)
        circ(d, c, sx, sy, r, fill=(255, 236, 180), w=1)
        glow(d, c, circle=(sx, sy, r * 9), col=(255, 210, 140), alpha=0.25 * k, blur=r * 4)


# ------------------------------------------------------------------ inside
def _room(P, d, c, t, kw):
    # floor tiles (checkerboard), ceiling, walls with holes for the door window, flap and sink window
    P.quad(d, c, [(X0, 0, -0.5), (X1, 0, -0.5), (X1, 0, ZB), (X0, 0, ZB)], TILE_A, w=0)
    n = 0
    for i in range(-9, 9):
        for j in range(-2, 16):
            if (i + j) % 2:
                x, z = i * 0.3, j * 0.3
                if z + 0.3 <= ZB + 1e-6:
                    P.quad(d, c, [(x, 0.001, z), (x + 0.3, 0.001, z), (x + 0.3, 0.001, z + 0.3), (x, 0.001, z + 0.3)], TILE_B, w=0)
    P.quad(d, c, [(X0, HY, -0.5), (X1, HY, -0.5), (X1, HY, ZB), (X0, HY, ZB)], (150, 146, 120), w=0)
    for X, col in ((X0, WALLC2), (X1, WALLC2)):
        P.quad(d, c, [(X, 0, -0.5), (X, 0, ZB), (X, HY, ZB), (X, HY, -0.5)], col, w=2)
    # front wall (behind the camera in most views) with the dark doorway to the hall
    ZF = -0.5
    for q in ([(X0, 0, ZF), (-1.6, 0, ZF), (-1.6, HY, ZF), (X0, HY, ZF)], [(-0.7, 0, ZF), (X1, 0, ZF), (X1, HY, ZF), (-0.7, HY, ZF)],
              [(-1.6, 2.05, ZF), (-0.7, 2.05, ZF), (-0.7, HY, ZF), (-1.6, HY, ZF)]):
        P.quad(d, c, q, WALLC2, w=2)
    P.quad(d, c, [(-1.6, 0, ZF), (-0.7, 0, ZF), (-0.7, 2.05, ZF), (-1.6, 2.05, ZF)], (16, 14, 18), w=3)
    _back_wall(P, d, c, t, kw)
    # ceiling lamp
    lx, ly = P.p(0.0, HY, 2.3)
    if P.depth(0.0, HY, 2.3) > 0.3:
        r = P.F * 0.2 / P.depth(0.0, HY, 2.3)
        ell(d, c, lx, ly + r * 0.2, r, r * 0.35, fill=(255, 240, 200), w=2)
        glow(d, c, circle=(lx, ly, r * 5), col=(255, 226, 170), alpha=0.18 * kw.get("lamp", 1.0), blur=r * 2)
    # counter + cabinets along the back wall left of the door, sink under the window
    _box(P, d, c, X0, 0, ZB - 0.62, 0.3, 0.86, ZB, CAB_D)
    _box(P, d, c, X0, 0.86, ZB - 0.64, 0.32, 0.92, ZB, TOP)
    for i in range(5):
        x = X0 + 0.05 + i * 0.57
        P.quad(d, c, [(x, 0.1, ZB - 0.625), (x + 0.5, 0.1, ZB - 0.625), (x + 0.5, 0.8, ZB - 0.625), (x, 0.8, ZB - 0.625)], CAB, w=2)
        P.seg(d, c, (x + 0.42, 0.62, ZB - 0.63), (x + 0.42, 0.72, ZB - 0.63), w=2.5, fill=(80, 80, 86))
    P.quad(d, c, [(-1.5, 0.921, ZB - 0.5), (-0.8, 0.921, ZB - 0.5), (-0.8, 0.921, ZB - 0.12), (-1.5, 0.921, ZB - 0.12)],
           (150, 156, 164), w=2)  # sink
    P.seg(d, c, (-1.15, 0.92, ZB - 0.06), (-1.15, 1.2, ZB - 0.06), w=3, fill=(170, 170, 180))
    P.seg(d, c, (-1.15, 1.2, ZB - 0.06), (-1.15, 1.18, ZB - 0.28), w=3, fill=(170, 170, 180))
    _box(P, d, c, X0, 1.55, ZB - 0.34, -1.85, 2.3, ZB, CAB)  # upper cabinets either side of the window
    _box(P, d, c, -0.45, 1.55, ZB - 0.34, 0.32, 2.3, ZB, CAB)
    # fridge on the right wall
    _box(P, d, c, 1.9, 0, 2.55, X1, 1.85, 3.3, FRIDGE)
    P.seg(d, c, (1.9, 1.2, 2.56), (1.9, 1.2, 3.3), w=2, fill=(170, 170, 176))
    for yy in (0.9, 1.5):
        P.seg(d, c, (1.89, yy - 0.15, 3.2), (1.89, yy + 0.15, 3.2), w=3, fill=(150, 150, 156))
    # a calendar and the wall clock (on the left wall)
    for X, y0, y1, z0, z1, col in ((X0 + 0.01, 1.1, 1.6, 2.2, 2.6, (240, 240, 236)),):
        P.quad(d, c, [(X, y0, z0), (X, y0, z1), (X, y1, z1), (X, y1, z0)], col, w=1.5)
    # moving boxes stacked by the left wall
    for (bx0, by0, bz0, bx1, by1, bz1) in ((-2.55, 0, 0.6, -1.95, 0.5, 1.2), (-2.5, 0.5, 0.65, -2.0, 0.92, 1.15),
                                           (-2.55, 0, 1.3, -1.95, 0.45, 1.85)):
        _box(P, d, c, bx0, by0, bz0, bx1, by1, bz1, BOX)
        P.seg(d, c, ((bx0 + bx1) / 2, by1 + 0.001, bz0), ((bx0 + bx1) / 2, by1 + 0.001, bz1), w=2, fill=(200, 180, 130))
    # dog bowl by the door, with the old dog's name on it
    _bowl(P, d, c, kw.get("bowl_x", 0.28), kw.get("bowl_z", 4.55), kw.get("bowl_name", "BISCUIT"))


def _bowl(P, d, c, X, Z, name):
    if P.depth(X, 0.05, Z) < 0.15:
        return
    sx, sy = P.p(X, 0.0, Z)
    tx, ty = P.p(X, 0.1, Z)
    dep = P.depth(X, 0.05, Z)
    r = P.F * 0.13 / dep
    hgt = abs(sy - ty)
    rr = r * max(0.2, min(1.0, hgt / (r * 0.6 + 1e-6) * 0.45 + 0.2))
    poly(d, c, [(sx - r * 1.05, sy), (sx - r * 0.92, ty), (sx + r * 0.92, ty), (sx + r * 1.05, sy)], (196, 52, 46), w=2)
    ell(d, c, sx, sy, r * 1.05, rr * 0.5, fill=(196, 52, 46), w=2)
    poly(d, c, [(sx - r * 1.05, sy), (sx - r * 0.92, ty), (sx + r * 0.92, ty), (sx + r * 1.05, sy)], (196, 52, 46), w=0)
    ell(d, c, tx, ty, r * 0.92, rr * 0.45, fill=(150, 36, 34), w=2)
    ell(d, c, tx, ty + rr * 0.06, r * 0.7, rr * 0.3, fill=(60, 30, 30), w=0)  # empty
    if r > 14 and hgt > 8:
        props.fit_text(d, c, name, sx - r * 0.8, ty + 2, sx + r * 0.8, sy - 2, color=(250, 240, 220), max_px=hgt * 0.9)


def _back_wall(P, d, c, t, kw):
    z = ZB
    dx0, dx1 = DOOR
    wx0, wx1, wy0, wy1 = SINKWIN
    # wall pieces around the door and the sink window
    for q in ([(X0, 0, z), (wx0, 0, z), (wx0, HY, z), (X0, HY, z)],
              [(wx0, 0, z), (wx1, 0, z), (wx1, wy0, z), (wx0, wy0, z)],
              [(wx0, wy1, z), (wx1, wy1, z), (wx1, HY, z), (wx0, HY, z)],
              [(wx1, 0, z), (dx0, 0, z), (dx0, HY, z), (wx1, HY, z)],
              [(dx0, DOOR_H, z), (dx1, DOOR_H, z), (dx1, HY, z), (dx0, HY, z)],
              [(dx1, 0, z), (X1, 0, z), (X1, HY, z), (dx1, HY, z)]):
        P.quad(d, c, q, WALLC, w=0)
    P.seg(d, c, (X0, HY, z), (X1, HY, z), w=2)
    # sink window frame + cross
    P.quad(d, c, [(wx0, wy0, z), (wx1, wy0, z), (wx1, wy1, z), (wx0, wy1, z)], None, w=4, outline=(240, 240, 236))
    P.seg(d, c, ((wx0 + wx1) / 2, wy0, z - 0.01), ((wx0 + wx1) / 2, wy1, z - 0.01), w=4, fill=(240, 240, 236))


def _door(P, d, c, t, kw, side="in"):
    """The back door (closed or swung open into the kitchen by `open_` 0..1, hinged on the right) with its
    window and pet flap holes. The flap swings in by `flap` (0..1, can be negative = out)."""
    dx0, dx1 = DOOR
    z = ZB - 0.005
    op = kw.get("door_open", 0.0)
    ang = math.radians(100 * op)

    def dp(x, y):  # point on the door leaf (hinge at dx1)
        u = dx1 - x
        return (dx1 - u * math.cos(ang), y, z - u * math.sin(ang))
    wx0, wx1, wy0, wy1 = WIN
    fx0, fx1, fy0, fy1 = FLAP
    col = DOORC if side == "in" else (118, 64, 52)
    pieces = [
        [(dx0, 0, 0), (fx0, 0, 0), (fx0, DOOR_H, 0), (dx0, DOOR_H, 0)],
        [(fx1, 0, 0), (dx1, 0, 0), (dx1, DOOR_H, 0), (fx1, DOOR_H, 0)],
        [(fx0, fy1, 0), (fx1, fy1, 0), (fx1, wy0, 0), (fx0, wy0, 0)],
        [(fx0, wy1, 0), (fx1, wy1, 0), (fx1, DOOR_H, 0), (fx0, DOOR_H, 0)],
        [(fx0, 0, 0), (fx1, 0, 0), (fx1, fy0, 0), (fx0, fy0, 0)],
    ]
    # the window hole is wider than the flap column: fill its sides
    pieces += [[(fx0, wy0, 0), (wx0, wy0, 0), (wx0, wy1, 0), (fx0, wy1, 0)],
               [(wx1, wy0, 0), (fx1, wy0, 0), (fx1, wy1, 0), (wx1, wy1, 0)]]
    # note: fx0 > wx0, so the two pieces above have negative width; build the leaf properly instead
    pieces = [
        [(dx0, 0), (dx1, 0), (dx1, fy0), (dx0, fy0)],
        [(dx0, fy0), (fx0, fy0), (fx0, fy1), (dx0, fy1)],
        [(fx1, fy0), (dx1, fy0), (dx1, fy1), (fx1, fy1)],
        [(dx0, fy1), (dx1, fy1), (dx1, wy0), (dx0, wy0)],
        [(dx0, wy0), (wx0, wy0), (wx0, wy1), (dx0, wy1)],
        [(wx1, wy0), (dx1, wy0), (dx1, wy1), (wx1, wy1)],
        [(dx0, wy1), (dx1, wy1), (dx1, DOOR_H), (dx0, DOOR_H)],
    ]
    for q in pieces:
        P.quad(d, c, [dp(x, y) for x, y in q], col, w=0)
    P.quad(d, c, [dp(dx0, 0), dp(dx1, 0), dp(dx1, DOOR_H), dp(dx0, DOOR_H)], None, w=3)
    # raised panels on the lower half
    for a, b in ((dx0 + 0.08, (dx0 + dx1) / 2 - 0.04), ((dx0 + dx1) / 2 + 0.04, dx1 - 0.08)):
        P.quad(d, c, [dp(a, 0.5), dp(b, 0.5), dp(b, 0.95), dp(a, 0.95)], shade(col, 0.93), w=1.5)
    # window frame + muntins (4 panes)
    P.quad(d, c, [dp(wx0, wy0), dp(wx1, wy0), dp(wx1, wy1), dp(wx0, wy1)], None, w=4, outline=shade(col, 0.8))
    xm, ym = (wx0 + wx1) / 2, (wy0 + wy1) / 2
    for a_, b_ in (((xm - 0.015, wy0), (xm + 0.015, wy1)), ((wx0, ym - 0.015), (wx1, ym + 0.015))):
        P.quad(d, c, [dp(a_[0], a_[1]), dp(b_[0], a_[1]), dp(b_[0], b_[1]), dp(a_[0], b_[1])], col, w=1.5)
    # glass sheen
    gl = [P.p(*dp(wx0 + 0.04, wy1 - 0.05)), P.p(*dp(wx0 + 0.16, wy1 - 0.05)), P.p(*dp(wx0 + 0.06, ym + 0.05)),
          P.p(*dp(wx0 + 0.02, ym + 0.05))]
    if all(P.depth(*dp(wx0, wy1)) > 0.1 for _ in (0,)):
        glow(d, c, gl, col=(220, 230, 255), alpha=0.08, blur=3)
    # pet flap frame and the flap itself (hinged at the top, swings in or out)
    P.quad(d, c, [dp(fx0, fy0), dp(fx1, fy0), dp(fx1, fy1), dp(fx0, fy1)], None, w=3, outline=(90, 90, 96))
    fa = kw.get("flap", 0.0)
    rattle = kw.get("rattle", 0.0)
    fa += rattle * 0.35 * math.sin(t * 31.0) * (0.5 + 0.5 * math.sin(t * 5.3))
    if op < 0.05:
        L = fy1 - fy0 - 0.01
        a = math.radians(80 * fa)
        pts = [(fx0 + 0.01, fy1, z), (fx1 - 0.01, fy1, z), (fx1 - 0.01, fy1 - L * math.cos(a), z - L * math.sin(a)),
               (fx0 + 0.01, fy1 - L * math.cos(a), z - L * math.sin(a))]
        P.quad(d, c, pts, (70, 74, 84), w=2)
        glow(d, c, [P.p(*q) for q in pts], col=(30, 34, 48), alpha=0.6, blur=0)  # smoked plastic
    # knob + deadbolt (inside)
    if side == "in":
        for (x, y, r, colr) in ((dx0 + 0.08, 0.95, 0.032, (200, 170, 80)), (dx0 + 0.08, 1.12, 0.028, (200, 170, 80))):
            q = dp(x, y)
            q = (q[0], q[1], q[2] - 0.02)
            if P.depth(*q) > 0.1:
                sx, sy = P.p(*q)
                rr = P.F * r / P.depth(*q)
                circ(d, c, sx, sy, rr, fill=colr, w=2)
    if op > 0:  # the dark doorway behind the leaf
        pass


def _doorway_dark(P, d, c, kw):
    op = kw.get("door_open", 0.0)
    if op <= 0:
        return
    dx0, dx1 = DOOR
    z = ZB
    P.quad(d, c, [(dx0, 0, z + 0.01), (dx1, 0, z + 0.01), (dx1, DOOR_H, z + 0.01), (dx0, DOOR_H, z + 0.01)],
           (8, 10, 18), w=0)


def kitchen(d, c, t=0.0, view="wide", **kw):
    P = kcam(view, kw)
    _yard(P, d, c, t, porch=kw.get("porch", 1.0))
    if view == "glass":  # only the yard: the door with its window is the front layer (things outside go between)
        return
    _room(P, d, c, t, kw)
    if view != "flap" and not kw.get("door_front"):  # inside, the door is part of the far wall
        _door(P, d, c, t, kw)


def kitchen_front(d, c, t=0.0, view="wide", **kw):
    P = kcam(view, kw)
    if view == "flap":
        _flap_frame(P, d, c, t, kw)
        return
    if kw.get("door_front") and view != "glass":  # something outside behind the glass: the door goes over it
        _door(P, d, c, t, kw)
    if view == "glass":
        _door(P, d, c, t, kw)
        # the kitchen wall around the door (we are standing right at it) and the door casing
        dx0, dx1 = DOOR
        for q in ([(X0, 0, ZB), (dx0, 0, ZB), (dx0, HY, ZB), (X0, HY, ZB)], [(dx1, 0, ZB), (X1, 0, ZB), (X1, HY, ZB), (dx1, HY, ZB)],
                  [(dx0, DOOR_H, ZB), (dx1, DOOR_H, ZB), (dx1, HY, ZB), (dx0, HY, ZB)]):
            P.quad(d, c, q, WALLC, w=2)
        for a, b in ((dx0 - 0.08, dx0), (dx1, dx1 + 0.08)):
            P.quad(d, c, [(a, 0, ZB - 0.01), (b, 0, ZB - 0.01), (b, DOOR_H + 0.08, ZB - 0.01), (a, DOOR_H + 0.08, ZB - 0.01)],
                   (240, 238, 230), w=1.5)
        P.quad(d, c, [(dx0 - 0.08, DOOR_H, ZB - 0.01), (dx1 + 0.08, DOOR_H, ZB - 0.01), (dx1 + 0.08, DOOR_H + 0.08, ZB - 0.01),
                      (dx0 - 0.08, DOOR_H + 0.08, ZB - 0.01)], (240, 238, 230), w=1.5)


def kitchen_top(d, c, t=0.0, view="wide", **kw):
    P = kcam(view, kw)
    # the table and chairs (in front of whoever stands behind them)
    if view in ("wide", "under", "phone"):
        _table(P, d, c, kw)
    if view != "flap":
        _porch_light(P, d, c, t, kw.get("porch", 1.0) if view == "glass" else 0.0)
    if kw.get("lamp_glow", 0) > 0:
        glow(d, c, [(-200, -200), (W + 200, -200), (W + 200, H + 200), (-200, H + 200)], col=(255, 220, 160),
             alpha=0.05 * kw["lamp_glow"])


def _table(P, d, c, kw):
    tx0, tx1, tz0, tz1, th = -0.75, 0.55, 1.6, 2.5, 0.76

    def chair(cx0, cz0):
        for lx, lz in ((0, 0), (0.38, 0), (0, 0.36), (0.38, 0.36)):
            _box(P, d, c, cx0 + lx, 0, cz0 + lz, cx0 + lx + 0.04, 0.45, cz0 + lz + 0.04, shade(WOOD, 0.85))
        _box(P, d, c, cx0, 0.45, cz0, cx0 + 0.42, 0.49, cz0 + 0.4, WOOD)
        bz = cz0 if cz0 < 2 else cz0 + 0.36
        _box(P, d, c, cx0, 0.49, bz, cx0 + 0.42, 0.95, bz + 0.04, WOOD)
    # the chair on the far side of the table is behind it from the front (drawn first), the near one after
    far_first = P.pos[2] < 2.05
    if far_first:
        chair(-0.4, 2.55)
    else:
        chair(-0.4, 1.15)
    for lx, lz in ((tx0 + 0.04, tz0 + 0.04), (tx1 - 0.08, tz0 + 0.04), (tx0 + 0.04, tz1 - 0.08), (tx1 - 0.08, tz1 - 0.08)):
        _box(P, d, c, lx, 0, lz, lx + 0.05, th - 0.04, lz + 0.05, WOOD)
    _box(P, d, c, tx0, th - 0.04, tz0, tx1, th, tz1, shade(WOOD, 1.1))
    if far_first:
        chair(-0.4, 1.15)
    else:
        chair(-0.4, 2.55)


def _flap_frame(P, d, c, t, kw):
    """Seen from outside at floor level: the outside of the door around the pet-flap hole, and the flap
    pushed in (hinged at the top, swinging into the kitchen) by `flap` 0..1."""
    fx0, fx1, fy0, fy1 = FLAP
    z = ZB + 0.004
    hole = [P.p(fx0, fy0, z), P.p(fx1, fy0, z), P.p(fx1, fy1, z), P.p(fx0, fy1, z)]
    xs = [q[0] for q in hole]; ys = [q[1] for q in hole]
    hx0, hx1, hy0, hy1 = min(xs), max(xs), min(ys), max(ys)
    col = (96, 52, 42)
    BIG = 4000
    for q in ([(-BIG, -BIG), (BIG, -BIG), (BIG, hy0), (-BIG, hy0)], [(-BIG, hy1), (BIG, hy1), (BIG, BIG), (-BIG, BIG)],
              [(-BIG, hy0), (hx0, hy0), (hx0, hy1), (-BIG, hy1)], [(hx1, hy0), (BIG, hy0), (BIG, hy1), (hx1, hy1)]):
        poly(d, c, q, col, w=0)
    # grooves of the door panels and the rubber frame of the flap
    for k in range(1, 6):
        line(d, c, [(hx0 - k * 90, -BIG), (hx0 - k * 90, BIG)], w=2, fill=shade(col, 0.8))
        line(d, c, [(hx1 + k * 90, -BIG), (hx1 + k * 90, BIG)], w=2, fill=shade(col, 0.8))
    rrect(d, c, hx0 - 14, hy0 - 14, hx1 + 14, hy1 + 14, 10, fill=None, outline=(36, 36, 40), w=14)
    # the flap: hinged at the top edge, pushed inwards (it rises away from us)
    fa = kw.get("flap", 0.0)
    L = fy1 - fy0 - 0.01
    a = math.radians(84 * fa)
    zf = ZB - 0.005
    pts = [(fx0 + 0.01, fy1, zf), (fx1 - 0.01, fy1, zf), (fx1 - 0.01, fy1 - L * math.cos(a), zf - L * math.sin(a)),
           (fx0 + 0.01, fy1 - L * math.cos(a), zf - L * math.sin(a))]
    sp = [P.p(*q) for q in pts]
    glow(d, c, sp, col=(40, 44, 58), alpha=0.82, blur=0)
    line(d, c, sp + [sp[0]], w=3, fill=(20, 20, 26))
    # porch light from behind us on the door
    glow(d, c, [(-200, -200), (W + 200, -200), (W + 200, hy0), (-200, hy0)], col=(255, 200, 130), alpha=0.06)


# ------------------------------------------------------------------ the poster on the pole (2D)
def pole(d, c, t=0.0, photo_k=1.0, flutter=1.0, **_):
    rect(d, c, -400, -400, W + 400, H + 400, fill=(10, 12, 24), w=0)
    rnd = random.Random(2)
    for i in range(18):  # far street: blurry house lights
        x, y = rnd.uniform(-200, 920), rnd.uniform(700, 1100)
        glow(d, c, circle=(x, y, rnd.uniform(10, 26)), col=rnd.choice([(255, 200, 120), (255, 170, 90), (200, 210, 255)]),
             alpha=0.35, blur=10)
    glow(d, c, circle=(360, -120, 700), col=(255, 200, 130), alpha=0.25, blur=200)  # the streetlight above
    # wooden pole with old staples and torn paper scraps
    poly(d, c, [(250, -400), (470, -400), (482, H + 400), (238, H + 400)], (92, 70, 54), w=4)
    for i in range(12):
        y = -300 + i * 140
        line(d, c, [(262, y), (266, y + 120)], w=2, fill=(70, 52, 40))
        line(d, c, [(440, y + 50), (446, y + 150)], w=2, fill=(70, 52, 40))
    for (x, y, w_, h_) in ((280, 120, 60, 40), (400, 1110, 50, 70), (300, 1180, 70, 40)):
        poly(d, c, [(x, y), (x + w_, y + 6), (x + w_ - 8, y + h_), (x + 6, y + h_ - 6)], (210, 206, 190), w=2)
    # the poster: hand-made, a bit crooked; the bottom corner lifts in the wind
    fl = flutter * (0.5 + 0.5 * math.sin(t * 3.1)) * (0.6 + 0.4 * math.sin(t * 7.7))

    def draw(dd):
        x0, y0, x1, y1 = 90, 180, 630, 1080
        lift = fl * 34
        poly(dd, c, [(x0 + 10, y0 + 12), (x1 + 10, y0 + 12), (x1 + 10, y1 + 12 - lift), (x0 + 10, y1 + 12)], (6, 6, 10), w=0)
        poly(dd, c, [(x0, y0), (x1, y0), (x1 + lift * 0.2, y1 - lift), (x0, y1)], (244, 240, 226), w=4)
        props.fit_text(dd, c, "LOST DOG", x0 + 30, y0 + 20, x1 - 30, y0 + 120, color=(190, 30, 30), max_px=96)
        # the photo: a dark yard at night, two shining eyes low to the ground and a pale, too-long shape
        px0, py0, px1, py1 = x0 + 60, y0 + 140, x1 - 60, y0 + 470
        rect(dd, c, px0, py0, px1, py1, fill=(16, 18, 22), w=4)
        rect(dd, c, px0, py1 - 90, px1, py1, fill=(26, 32, 28), w=0)
        k = photo_k
        # the shape: long arms and legs folded under a pale body, knees higher than its back
        body = (210, 206, 200)
        bx, by = (px0 + px1) / 2 + 20, py1 - 70
        for sx in (-1, 1):
            line(dd, c, [(bx + sx * 40, by - 20), (bx + sx * 100, by - 110), (bx + sx * 125, by + 10)], w=9, fill=mix((16, 18, 22), body, k))
            line(dd, c, [(bx + sx * 30, by - 30), (bx + sx * 40, by + 14)], w=8, fill=mix((16, 18, 22), body, k))
        ell(dd, c, bx, by - 40, 52, 30, fill=mix((16, 18, 22), body, k), w=0)
        ell(dd, c, bx - 10, by - 62, 26, 22, fill=mix((16, 18, 22), body, k), w=0)
        for ex in (-20, 0):
            circ(dd, c, bx - 10 + ex + 10, by - 66, 6, fill=(230, 255, 230), w=0)
            glow(dd, c, circle=(bx - 10 + ex + 10, by - 66, 16), col=(200, 255, 200), alpha=0.5, blur=6)
        line(dd, c, [(bx + 50, by - 50), (bx + 110, by - 90), (bx + 150, by - 70)], w=4, fill=mix((16, 18, 22), body, k))
        props.fit_text(dd, c, "BISCUIT", x0 + 30, py1 + 16, x1 - 30, py1 + 90, color=(30, 30, 34), max_px=64)
        props.fit_text(dd, c, "$1,000 REWARD", x0 + 40, py1 + 96, x1 - 40, py1 + 150, color=(30, 110, 40), max_px=48)
        props.fit_text(dd, c, "If he scratches at your door,", x0 + 34, py1 + 166, x1 - 34, py1 + 206, color=(40, 40, 44), max_px=34)
        props.fit_text(dd, c, "DO NOT LET HIM IN.", x0 + 34, py1 + 208, x1 - 34, py1 + 268, color=(190, 30, 30), max_px=52)
        props.fit_text(dd, c, "Call 555-0143", x0 + 34, py1 + 276, x1 - 34, py1 + 320, color=(40, 40, 44), max_px=36)
        for sx, sy in ((x0 + 18, y0 + 18), (x1 - 18, y0 + 18), (x0 + 18, y1 - 18)):  # staples
            line(dd, c, [(sx - 8, sy), (sx + 8, sy - 2)], w=3, fill=(180, 180, 190))
    rotated(d, c, 360, 630, 2.5, draw)


# ------------------------------------------------------------------ the lock, from inside (2D macro)
def lock(d, c, t=0.0, turn=0.0, knob=0.0, gap=0.0, **_):
    """turn 0..1: the deadbolt's thumb-turn rotates a quarter turn (a key from outside). knob 0..1 turns the
    knob. gap 0..1: the door opens a crack (darkness, then the yard's cold light) along its left edge."""
    rect(d, c, -400, -400, W + 400, H + 400, fill=WALLC, w=0)
    gx = 40 + gap * 120
    rect(d, c, -400, -400, gx, H + 400, fill=(8, 10, 18), w=0)
    if gap > 0:
        glow(d, c, [(gx - 120 * gap, -400), (gx, -400), (gx, H + 400), (gx - 120 * gap, H + 400)], col=(120, 130, 170), alpha=0.25 * gap)
    rect(d, c, gx, -400, W + 400, H + 400, fill=DOORC, w=5)
    rect(d, c, gx + 140, -400, W + 400, 160, fill=DOORC_D, w=3)  # bottom edge of the glass frame (above)
    # deadbolt
    bx, by = gx + 150, 420
    rrect(d, c, bx - 90, by - 110, bx + 90, by + 110, 30, fill=(200, 170, 80), w=5)
    circ(d, c, bx, by, 70, fill=(222, 192, 100), w=4)

    def thumb(dd):
        rrect(dd, c, bx - 22, by - 78, bx + 22, by + 78, 16, fill=(214, 182, 90), w=5)
        line(dd, c, [(bx, by - 60), (bx, by + 60)], w=3, fill=(160, 130, 60))
    rotated(d, c, bx, by, -90 * turn, thumb)
    # knob
    kx, ky = gx + 150, 860
    rrect(d, c, kx - 70, ky - 150, kx + 70, ky + 150, 30, fill=(200, 170, 80), w=5)
    circ(d, c, kx, ky, 105, fill=(214, 184, 96), w=5)

    def kn(dd):
        circ(dd, c, kx, ky, 72, fill=(230, 204, 120), w=4)
        line(dd, c, [(kx - 60, ky), (kx + 60, ky)], w=3, fill=(180, 150, 70))
        arc(dd, c, kx, ky, 50, 200, 320, w=4, fill=(250, 236, 180))
    rotated(d, c, kx, ky, -60 * knob, kn)


SETS = {
    "kitchen": (kitchen, kitchen_front, kitchen_top),
    "pole": (pole, None),
    "lock": (lock, None),
}
