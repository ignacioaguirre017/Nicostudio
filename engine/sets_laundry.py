"""Suds & Duds, a 24-hour laundromat at 2 a.m. (ep009, 'Dryer Nine').

Built in 3D (engine/proj.py, metres). The glass storefront is at Z = 0; the dryers fill the right wall
(two tiers of six, fronts at X = DX, numbered 1-6 along the bottom, 7-12 along the top: dryer 9 is the
third one of the top row, centre (DX, 1.38, 5.0)); washers line the left wall; a row of orange plastic chairs
faces the dryers. Views: 'wide' (from the door), 'street' (from the dark street, through the window),
'dryer' (in front of dryer 9; cam_x dollies in), 'room' (from the dryers, looking back across the room),
'low' (on the floor by the dryers). Plus 2D sets: 'drum' (inside dryer 9, looking out through the glass)
and 'panel' (close-up of dryer 9's coin slot and timer).
"""
import math, random
from .draw import OUT, W, H, rect, rrect, poly, circ, ell, line, arc, shade, mix, glow, Cam
from .proj import Proj
from . import props

X0, X1, ZB, HY = -2.6, 2.6, 11.0, 2.8
DX = 1.85                       # fronts of the dryers
D9 = (DX, 1.38, 5.0)            # centre of dryer 9's door
DR = 0.27                       # door radius
WALL = (196, 204, 190)          # pale green-grey tiles
WALL2 = (180, 190, 178)
FLOOR = (176, 170, 156)         # speckled linoleum
FLOOR2 = (150, 146, 134)
STEEL = (196, 200, 206)
STEEL_D = (150, 156, 164)
CHAIR = (232, 120, 40)
CEIL = (214, 216, 210)


def dryer_slot(n):
    """(z centre, y centre) of dryer n (1..12)."""
    col = (n - 1) % 6
    row = (n - 1) // 6
    return 3.0 + 0.4 + col * 0.8, 0.55 + row * 0.83


def lcam(view, kw):
    if view == "street":
        return Proj((kw.get("cam_x", -0.4), kw.get("cam_y", 1.45), kw.get("cam_z", -6.5)), pitch=kw.get("pitch", 2),
                    yaw=kw.get("yaw", 3), F=kw.get("F", 600))
    if view == "dryer":     # facing dryer 9 (looking +X); cam_x dollies towards it
        return Proj((kw.get("cam_x", 0.6), kw.get("cam_y", 1.42), kw.get("cam_z", 5.0)), pitch=kw.get("pitch", 0),
                    yaw=90 + kw.get("yaw", 0), F=kw.get("F", 560))
    if view == "room":      # from the dryers, looking back across the room (-X)
        return Proj((kw.get("cam_x", 1.6), kw.get("cam_y", 1.55), kw.get("cam_z", 5.0)), pitch=kw.get("pitch", 3),
                    yaw=-90 + kw.get("yaw", 0), F=kw.get("F", 460))
    if view == "low":       # on the floor beside the dryers, looking along the room, up at whoever stands there
        return Proj((kw.get("cam_x", 1.55), kw.get("cam_y", 0.18), kw.get("cam_z", kw.get("cz", 2.6))),
                    pitch=kw.get("pitch", -14), yaw=kw.get("yaw", -14), F=kw.get("F", 460))
    return Proj((kw.get("cam_x", -0.6), kw.get("cam_y", 1.6), kw.get("cam_z", 0.5)), pitch=kw.get("pitch", 4),
                yaw=kw.get("yaw", 14), F=kw.get("F", 440))   # 'wide'


def _circ_pts(cx, cy, cz, r, n=28, axis="x"):
    out = []
    for i in range(n):
        a = 2 * math.pi * i / n
        if axis == "x":   # on a plane facing -X (the dryer fronts)
            out.append((cx, cy + math.sin(a) * r, cz + math.cos(a) * r))
        else:             # on a plane facing -Z
            out.append((cx + math.cos(a) * r, cy + math.sin(a) * r, cz))
    return out


def _tumble(d, c, P, n, t, spin, face=None):
    """Clothes tumbling behind a dryer's glass (screen-space, clipped to the window circle by the caller)."""
    cz, cy = dryer_slot(n)
    X, Y = P.p(DX + 0.05, cy, cz)
    sc = P.F / max(0.2, P.depth(DX, cy, cz))
    R = 0.22 * sc
    rect(d, c, X - R, Y - R, X + R, Y + R, fill=(30, 30, 34), w=0)
    rnd = random.Random(n * 7)
    for i in range(9):
        a = rnd.random() * 6.28 + t * spin * (0.9 + 0.2 * rnd.random())
        r = R * (0.2 + 0.7 * rnd.random())
        bx, by = X + math.cos(a) * r, Y + math.sin(a) * r + R * 0.25
        col = rnd.choice([(170, 60, 60), (70, 100, 160), (220, 220, 210), (90, 140, 90), (60, 60, 70), (200, 170, 90)])
        ell(d, c, bx, by, R * (0.25 + 0.2 * rnd.random()), R * (0.18 + 0.12 * rnd.random()), fill=col, w=1)


def _dryer(P, d, c, n, t, spin=0.0, number=True, door=0.0, timer=None, sign=False, window=None, eyes=0.0, coin=0.0):
    """One dryer front (a stainless box in the wall), door with a glass window, control strip, number plate."""
    cz, cy = dryer_slot(n)
    z0, z1 = cz - 0.4, cz + 0.4
    y0, y1 = cy - 0.415, cy + 0.415
    P.quad(d, c, [(DX, y0, z0), (DX, y0, z1), (DX, y1, z1), (DX, y1, z0)], STEEL, w=2.5)
    # control strip on top: number, coin slot, timer
    ys = y1 - 0.12
    P.quad(d, c, [(DX - 0.002, ys, z0 + 0.02), (DX - 0.002, ys, z1 - 0.02), (DX - 0.002, y1 - 0.02, z1 - 0.02),
                  (DX - 0.002, y1 - 0.02, z0 + 0.02)], (60, 64, 72), w=1.5)
    if number:
        nx_, ny_ = P.p(DX - 0.004, ys + 0.05, z0 + 0.1)
        sc = P.F / max(0.2, P.depth(DX, ys, z0 + 0.1))
        props.fit_text(d, c, str(n), nx_ - 0.05 * sc, ny_ - 0.04 * sc, nx_ + 0.05 * sc, ny_ + 0.04 * sc,
                       color=(250, 210, 60), max_px=max(6, 0.07 * sc))
    tx, ty = P.p(DX - 0.004, ys + 0.05, cz + 0.06)
    sc = P.F / max(0.2, P.depth(DX, ys, cz))
    rect(d, c, tx - 0.07 * sc, ty - 0.032 * sc, tx + 0.07 * sc, ty + 0.032 * sc, fill=(12, 8, 8), w=1)
    if timer:
        props.fit_text(d, c, timer, tx - 0.065 * sc, ty - 0.03 * sc, tx + 0.065 * sc, ty + 0.03 * sc,
                       color=(255, 60, 40), max_px=max(6, 0.055 * sc))
    sx_, sy_ = P.p(DX - 0.004, ys + 0.05, z1 - 0.12)
    rect(d, c, sx_ - 0.012 * sc, sy_ - 0.035 * sc, sx_ + 0.012 * sc, sy_ + 0.035 * sc, fill=(30, 30, 34), w=1)
    if 0 < coin < 1.0:  # his grey fingers pushing a quarter into the slot
        k = coin
        cy_ = sy_ - 0.12 * sc * (1 - k)
        if k < 0.75:
            ell(d, c, sx_, cy_, 0.02 * sc, 0.024 * sc, fill=(205, 205, 200), w=2)
        fx_, fy_ = sx_ + 0.012 * sc, cy_ - 0.02 * sc
        arm = [(fx_ + 1.2 * sc, fy_ - 0.55 * sc), (fx_ + 0.32 * sc, fy_ - 0.16 * sc)]
        line(d, c, arm, w=0.075 * sc, fill=OUT)
        line(d, c, arm, w=0.062 * sc, fill=(178, 190, 194))
        ell(d, c, fx_ + 0.27 * sc, fy_ - 0.13 * sc, 0.06 * sc, 0.05 * sc, fill=(178, 190, 194), w=2)
        for j in range(2):
            pts = [(fx_ + 0.24 * sc, fy_ - 0.12 * sc + j * 0.03 * sc), (fx_ + 0.08 * sc, fy_ - 0.04 * sc + j * 0.025 * sc),
                   (fx_ + 0.005 * sc, fy_ + j * 0.02 * sc)]
            line(d, c, pts, w=0.03 * sc, fill=OUT)
            line(d, c, pts, w=0.022 * sc, fill=(178, 190, 194))
    # door ring + glass
    dc = (DX - 0.01, cy - 0.05, cz)
    ring = _circ_pts(*dc, DR)
    hole = _circ_pts(DX - 0.004, dc[1], dc[2], DR - 0.01)
    if door > 0.01:  # open: the dark drum behind, the door swung out towards us on its left hinge
        P.quad(d, c, hole, (10, 10, 12), w=2)
        drum = _circ_pts(DX + 0.5, dc[1], dc[2], DR * 0.95)
        P.quad(d, c, drum, (24, 24, 28), w=1)
        if window:  # whatever was behind the glass is still in there - now in the drum's shadow
            from PIL import Image, ImageDraw
            img = d._image
            hp = [P.p(*q) for q in _circ_pts(DX - 0.02, dc[1], dc[2], DR - 0.05)]
            layer = img.copy()
            window(ImageDraw.Draw(layer), hp, c)
            dark = Image.blend(layer, Image.new("RGB", img.size, (8, 8, 10)), min(0.8, 0.9 * door))
            mask = Image.new("L", img.size, 0)
            ImageDraw.Draw(mask).polygon([c.p(*q) for q in hp], fill=255)
            img.paste(dark, (0, 0), mask)
        if eyes > 0:  # something curled up in the dark drum, its pale eyes and teeth catching the light
            sc = P.F / max(0.2, P.depth(*dc))
            ex, ey = P.p(DX + 0.2, dc[1] + 0.03, dc[2])
            for sx in (-1, 1):
                ell(d, c, ex + sx * 0.045 * sc, ey, 0.022 * sc, 0.02 * sc, fill=mix((10, 10, 12), (230, 234, 228), eyes), w=0)
                circ(d, c, ex + sx * 0.045 * sc, ey, 0.004 * sc, fill=(10, 10, 12), w=0)

        a = math.radians(100 * door)
        hz = dc[2] - DR   # hinge on the -Z side
        pts = []
        for i in range(28):
            u = 2 * math.pi * i / 28
            lz = DR + math.cos(u) * DR       # distance from the hinge along the door
            ly = math.sin(u) * DR
            pts.append((dc[0] - math.sin(a) * lz, dc[1] + ly, hz + math.cos(a) * lz))
        P.quad(d, c, pts, STEEL_D, w=3)
        inner = []
        for i in range(28):
            u = 2 * math.pi * i / 28
            lz = DR + math.cos(u) * (DR - 0.05)
            ly = math.sin(u) * (DR - 0.05)
            inner.append((dc[0] - math.sin(a) * lz - 0.01, dc[1] + ly, hz + math.cos(a) * lz))
        ip = P.quad(d, c, inner, (60, 70, 80), w=2)
        if window and len(ip) > 2:  # the door's glass: we still see through it (the drum, or the dryer front)
            from PIL import Image, ImageDraw
            img = d._image
            hp = [P.p(*q) for q in _circ_pts(DX - 0.02, dc[1], dc[2], DR - 0.05)]
            layer = img.copy()
            lsub = layer.copy()
            window(ImageDraw.Draw(lsub), hp, c)
            m2 = Image.new("L", img.size, 0)
            ImageDraw.Draw(m2).polygon([c.p(*q) for q in hp], fill=255)
            layer.paste(Image.blend(lsub, Image.new("RGB", img.size, (8, 8, 10)), min(0.8, 0.9 * door)), (0, 0), m2)
            layer = Image.blend(layer, Image.new("RGB", img.size, (60, 70, 80)), 0.3 * min(1.0, door * 4))
            mask = Image.new("L", img.size, 0)
            ImageDraw.Draw(mask).polygon([c.p(*q) for q in ip], fill=255)
            img.paste(layer, (0, 0), mask)
            poly(d, c, ip, None, w=2)
        return
    P.quad(d, c, ring, STEEL_D, w=3)
    glass = _circ_pts(DX - 0.02, dc[1], dc[2], DR - 0.05)
    gp = [P.p(*q) for q in glass]
    from PIL import Image, ImageDraw
    img = d._image
    layer = img.copy()
    ld = ImageDraw.Draw(layer)
    if window:
        window(ld, gp, c)
    else:
        _tumble(ld, c, P, n, t, spin)
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).polygon([c.p(*q) for q in gp], fill=255)
    img.paste(layer, (0, 0), mask)
    poly(d, c, gp, None, w=2.5)
    # glass shine
    hx, hy = P.p(DX - 0.03, dc[1] + 0.12, dc[2] - 0.1)
    sc = P.F / max(0.2, P.depth(*dc))
    glow(d, c, [(hx - 0.05 * sc, hy - 0.02 * sc), (hx + 0.02 * sc, hy - 0.06 * sc), (hx + 0.06 * sc, hy + 0.0 * sc),
                (hx - 0.02 * sc, hy + 0.05 * sc)], col=(255, 255, 255), alpha=0.18, blur=2)
    hx, hy = P.p(DX - 0.03, dc[1], dc[2] + DR - 0.02)
    rect(d, c, hx - 0.012 * sc, hy - 0.05 * sc, hx + 0.012 * sc, hy + 0.05 * sc, fill=(60, 60, 66), w=1)  # handle
    if sign:  # the handwritten note taped across the top of the door
        nx_, ny_ = P.p(DX - 0.035, cy + 0.15, cz + 0.15)
        props.note(d, c, nx_, ny_, "DO NOT OPEN. DO NOT LET IT STOP.", s=0.00105 * sc, k=1.0)


def _window9(P, t, spin, face, fog, write, inside):
    """What is behind dryer 9's glass: tumbling laundry, his face (face = dict(k, ang, fixed, grin, look, hand,
    s)), condensation (fog 0..1) with letters wiped into it from the inside (write 0..1 of 'BEHIND YOU'),
    or Nico himself (inside = dict(ang, ...))."""
    from .chars_laundry import window_face
    from . import characters as ch

    def draw(ld, gp, cc):
        cx = sum(q[0] for q in gp) / len(gp)
        cy = sum(q[1] for q in gp) / len(gp)
        R = max(math.hypot(q[0] - cx, q[1] - cy) for q in gp)
        rect(ld, cc, cx - R, cy - R, cx + R, cy + R, fill=(26, 26, 30), w=0)
        sc = R / 110.0
        rnd = random.Random(19)
        items = []
        for i in range(8):
            a = rnd.random() * 6.28 + t * spin * (0.9 + 0.2 * rnd.random())
            r = R * (0.25 + 0.6 * rnd.random())
            items.append((cx + math.cos(a) * r, cy + math.sin(a) * r + R * 0.2,
                          rnd.choice([(170, 60, 60), (70, 100, 160), (220, 220, 210), (90, 140, 90), (60, 60, 70),
                                      (200, 170, 90)]), R * (0.28 + 0.2 * rnd.random()), a))
        front_n = 5 if not inside else 8
        for bx, by, col, rr, a in items[:front_n]:
            ell(ld, cc, bx, by, rr, rr * 0.62, fill=col, w=1.5)
            arc(ld, cc, bx, by, rr * 0.6, 200, 300, w=1.5, fill=shade(col, 0.75))
        if face.get("k", 0) > 0:
            fa = face.get("ang", 0.0)
            if not face.get("fixed", False):  # it goes round with the clothes
                fa = math.degrees(t * spin) + face.get("ang", 0.0)
            ar = math.radians(fa)
            orb = face.get("orbit", 0.42) * R
            fx_, fy_ = cx + math.sin(ar) * orb + face.get("dx", 0) * sc, cy + math.cos(ar) * orb + face.get("dy", 0) * sc
            window_face(ld, cc, fx_, fy_, sc * face.get("s", 1.0), t=t, ang=fa if not face.get("upright") else 0.0,
                        grin=face.get("grin", 0.6), look=face.get("look", 0.0), press=face.get("press", 1.0),
                        hand=face.get("hand", 0.0))
        if inside:  # Nico tumbling, his face pressed to the glass
            fa = math.degrees(t * spin) + inside.get("ang", 0.0)
            ar = math.radians(fa)
            orb = inside.get("orbit", 0.38) * R
            fx_, fy_ = cx + math.sin(ar) * orb, cy + math.cos(ar) * orb
            from .draw import rotated
            s_ = sc * inside.get("s", 0.9)
            def _nico(dd):  # curled up: his hoodie and one hand pressed on the glass, his scared face
                poly(dd, cc, [(fx_ - 70 * s_, fy_ + 40 * s_), (fx_ + 70 * s_, fy_ + 40 * s_), (fx_ + 90 * s_, fy_ + 190 * s_),
                              (fx_ - 90 * s_, fy_ + 190 * s_)], (226, 98, 42), w=3 * s_)
                ch._head(dd, cc, fx_, fy_, 58 * s_, s_, 1, 0, 0.0, "scared", "o", ch.NICO, t)
                hx_, hy_ = fx_ + 78 * s_, fy_ + 70 * s_
                ell(dd, cc, hx_, hy_, 20 * s_, 22 * s_, fill=(250, 250, 250), w=3 * s_)
                for i in range(4):
                    a_ = math.radians(-120 + i * 25)
                    line(dd, cc, [(hx_, hy_), (hx_ + math.cos(a_) * 30 * s_, hy_ + math.sin(a_) * 30 * s_)], w=11 * s_)
                    line(dd, cc, [(hx_, hy_), (hx_ + math.cos(a_) * 30 * s_, hy_ + math.sin(a_) * 30 * s_)], w=7 * s_,
                         fill=(250, 250, 250))
            rotated(ld, cc, fx_, fy_, -fa * 0.15, _nico)
        for bx, by, col, rr, a in items[front_n:]:
            ell(ld, cc, bx, by, rr, rr * 0.62, fill=col, w=1.5)
        if fog > 0:
            glow(ld, cc, circle=(cx, cy, R), col=(214, 222, 226), alpha=0.55 * fog, blur=4)
        if write > 0:  # letters wiped clear through the fog from the inside, one after another
            text = "BEHIND YOU"
            n = int(len(text) * min(1.0, write) + 0.999)
            shown = text[:n]
            from . import props as _p
            fnt = _p.font(cc.s(R * 0.3))
            lines_ = ["BEHIND", "YOU"]
            done = 0
            for li, word in enumerate(lines_):
                show = shown[done:done + len(word)] if li == 0 else shown[len("BEHIND "):]
                done += len(word) + 1
                tw = ld.textlength(word, font=fnt)
                X, Y = cc.p(cx, cy - R * 0.36 + li * R * 0.4)
                ld.text((X - tw / 2, Y), show, font=fnt, fill=(40, 44, 50))
                if write < 1.0 and show and (li == 1 or n <= len("BEHIND")):
                    ex = X - tw / 2 + ld.textlength(show, font=fnt)
                    fx_, fy_ = (ex - cc.p(0, 0)[0]) / cc.s(1), (Y - cc.p(0, 0)[1]) / cc.s(1)
                    tip = (fx_ + R * 0.04, fy_ + R * 0.18)
                    line(ld, cc, [tip, (tip[0] + R * 0.25, tip[1] + R * 0.45)], w=R * 0.16, fill=OUT)
                    line(ld, cc, [tip, (tip[0] + R * 0.25, tip[1] + R * 0.45)], w=R * 0.12, fill=(178, 190, 194))
                    ell(ld, cc, tip[0], tip[1], R * 0.06, R * 0.06, fill=(160, 172, 176), w=1.5)
    return draw


def laundromat(d, c, t=0.0, view="wide", spin=6.0, spin9=None, flicker=0.0, lights_out=0.0, timer="0:10",
               door9=0.0, face9=None, sign=True, cup=1, glare=1.0, window9=None, fog9=0.0, write9=0.0, inside9=None,
               eyes9=0.0, coin9=0.0, **kw):
    """Back layer: the whole room in 3D. spin = how fast the drums tumble; spin9 for dryer 9 (0 = stopped).
    door9 0..1 opens dryer 9. lights_out 0..1 kills the far ceiling lights."""
    P = lcam(view, kw)
    if face9 is not None or fog9 > 0 or inside9 is not None:
        window9 = _window9(P, t, spin if spin9 is None else spin9, face9 or {}, fog9, write9, inside9)
    if view == "street":  # the night outside first (seen around the storefront)
        rect(d, c, -400, -900, W + 400, H + 900, fill=(10, 12, 22), w=0)
    else:
        rect(d, c, -400, -900, W + 400, H + 900, fill=(20, 20, 24), w=0)
    P.quad(d, c, [(X0, HY, 0), (X1, HY, 0), (X1, HY, ZB), (X0, HY, ZB)], CEIL, w=2)
    P.quad(d, c, [(X0, 0, 0), (X1, 0, 0), (X1, 0, ZB), (X0, 0, ZB)], FLOOR, w=0)
    rnd = random.Random(3)
    for i in range(140):  # linoleum speckles
        X, Z = rnd.uniform(X0, X1), rnd.uniform(0, ZB)
        if P.depth(X, 0, Z) < 0.3:
            continue
        px_, py_ = P.p(X, 0.001, Z)
        circ(d, c, px_, py_, max(0.8, P.F * 0.012 / P.depth(X, 0, Z)), fill=FLOOR2, w=0)
    for z in range(1, 11):  # floor tiles seams
        P.seg(d, c, (X0, 0.001, z), (X1, 0.001, z), w=1, fill=shade(FLOOR, 0.9))
    for x in (-1.6, -0.6, 0.4, 1.4):
        P.seg(d, c, (x, 0.001, 0), (x, 0.001, ZB), w=1, fill=shade(FLOOR, 0.9))
    walls = [([(X0, 0, 0), (X0, 0, ZB), (X0, HY, ZB), (X0, HY, 0)], WALL2),
             ([(X1, 0, 0), (X1, 0, ZB), (X1, HY, ZB), (X1, HY, 0)], WALL2),
             ([(X0, 0, ZB), (X1, 0, ZB), (X1, HY, ZB), (X0, HY, ZB)], WALL)]
    for q, colr in walls:
        P.quad(d, c, q, colr, w=2)
    for y in (0.4, 0.8, 1.2, 1.6, 2.0, 2.4):  # tile lines
        P.seg(d, c, (X0 + 0.001, y, 0), (X0 + 0.001, y, ZB), w=1, fill=shade(WALL2, 0.92))
        P.seg(d, c, (X0, y, ZB - 0.001), (X1, y, ZB - 0.001), w=1, fill=shade(WALL, 0.92))
    # ---- back wall: change machine, vending machine, clock, bulletin board, restroom door
    P.box(d, c, -2.3, 0, ZB - 0.5, -1.5, 1.9, ZB, (40, 44, 52), w=2)                # vending machine
    P.quad(d, c, [(-2.22, 0.75, ZB - 0.505), (-1.58, 0.75, ZB - 0.505), (-1.58, 1.8, ZB - 0.505), (-2.22, 1.8, ZB - 0.505)],
           (120, 170, 210), w=1.5)
    for i in range(4):
        for j in range(3):
            P.box(d, c, -2.18 + j * 0.2, 0.85 + i * 0.24, ZB - 0.52, -2.04 + j * 0.2, 1.0 + i * 0.24, ZB - 0.51,
                  [(220, 60, 60), (240, 200, 60), (80, 160, 220), (90, 200, 120)][(i + j) % 4], w=1)
    P.box(d, c, -1.2, 0.0, ZB - 0.35, -0.6, 1.5, ZB, (150, 150, 156), w=2)             # change machine
    P.quad(d, c, [(-1.1, 1.0, ZB - 0.355), (-0.7, 1.0, ZB - 0.355), (-0.7, 1.35, ZB - 0.355), (-1.1, 1.35, ZB - 0.355)],
           (40, 40, 46), w=1.5)
    if P.depth(-0.9, 1.2, ZB) > 0.5:
        (ax, ay), (bx, by) = P.p(-1.08, 1.33, ZB - 0.36), P.p(-0.72, 1.03, ZB - 0.36)
        if bx > ax and by > ay:
            props.fit_text(d, c, "CHANGE", ax, ay, bx, by, color=(250, 210, 60), max_px=20)
    P.quad(d, c, [(0.6, 0, ZB - 0.005), (1.5, 0, ZB - 0.005), (1.5, 2.05, ZB - 0.005), (0.6, 2.05, ZB - 0.005)],
           (120, 128, 140), w=2)                                                        # restroom door
    kx, ky = P.p(0.7, 1.0, ZB - 0.01)
    circ(d, c, kx, ky, max(1.2, P.F * 0.025 / max(0.4, P.depth(0.7, 1.0, ZB))), fill=(200, 200, 200), w=1)
    cx_, cy_ = P.p(0.0, 2.3, ZB - 0.01)                                                 # wall clock: 2:00
    r = P.F * 0.18 / max(0.4, P.depth(0.0, 2.3, ZB))
    circ(d, c, cx_, cy_, r, fill=(240, 238, 230), w=2.5)
    line(d, c, [(cx_, cy_), (cx_ + r * 0.5 * math.sin(math.radians(60)), cy_ - r * 0.5 * math.cos(math.radians(60)))], w=3)
    line(d, c, [(cx_, cy_), (cx_, cy_ - r * 0.8)], w=2)
    P.quad(d, c, [(-0.4, 1.2, ZB - 0.005), (0.4, 1.2, ZB - 0.005), (0.4, 1.8, ZB - 0.005), (-0.4, 1.8, ZB - 0.005)],
           (170, 130, 90), w=2)                                                         # cork board + flyers
    for i, colr in enumerate([(250, 250, 240), (250, 230, 120), (180, 220, 250), (250, 250, 240)]):
        xx = -0.33 + i * 0.18
        P.quad(d, c, [(xx, 1.3 + (i % 2) * 0.12, ZB - 0.01), (xx + 0.14, 1.3 + (i % 2) * 0.12, ZB - 0.01),
                      (xx + 0.14, 1.5 + (i % 2) * 0.12, ZB - 0.01), (xx, 1.5 + (i % 2) * 0.12, ZB - 0.01)], colr, w=1)
    # ---- left wall: front-load washers, a shelf with detergent, signs
    for i in range(8):
        z0 = 1.6 + i * 0.85
        P.box(d, c, X0, 0, z0, X0 + 0.7, 0.95, z0 + 0.8, (236, 236, 232), w=2)
        pts = _circ_pts(X0 + 0.701, 0.5, z0 + 0.4, 0.24, axis="x")
        P.quad(d, c, [(q[0], q[1], q[2]) for q in pts], (170, 176, 186), w=2)
        pts = _circ_pts(X0 + 0.703, 0.5, z0 + 0.4, 0.18, axis="x")
        P.quad(d, c, pts, (40, 46, 56), w=1.5)
    P.box(d, c, X0, 1.5, 1.6, X0 + 0.3, 1.54, 8.4, (200, 200, 200), w=1.5)               # shelf
    for i in range(9):
        z = 1.8 + i * 0.7
        P.box(d, c, X0 + 0.05, 1.54, z, X0 + 0.2, 1.78, z + 0.14, [(240, 120, 40), (60, 120, 220), (240, 220, 60)][i % 3], w=1)
    # ---- right wall: the bank of dryers
    P.quad(d, c, [(DX, 0, 2.9), (DX, 0, 8.0), (DX, 1.95, 8.0), (DX, 1.95, 2.9)], (120, 124, 130), w=2)
    P.quad(d, c, [(DX, 0, 2.9), (DX, 0, 8.0), (X1, 0, 8.0), (X1, 0, 2.9)], (70, 70, 74), w=0)
    P.box(d, c, DX - 0.01, 1.95, 2.9, X1, 2.15, 8.0, (230, 232, 228), w=2)               # bulkhead over the dryers
    for n in range(1, 13):
        if n == 9:
            sp = spin if spin9 is None else spin9
            _dryer(P, d, c, n, t, spin=sp, door=door9, timer=timer, sign=sign, window=window9, eyes=eyes9, coin=coin9)
        else:
            _dryer(P, d, c, n, t, spin=spin if n in (2, 4, 11) else 0.0, timer="--" if n not in (2, 4, 11) else "14")
    sx_, sy_ = P.p(DX - 0.015, 2.05, 5.4)
    if P.depth(DX, 2.05, 5.4) > 0.4:
        sc = P.F / P.depth(DX, 2.05, 5.4)
        props.fit_text(d, c, "DRYERS", sx_ - 0.6 * sc, sy_ - 0.06 * sc, sx_ + 0.6 * sc, sy_ + 0.06 * sc,
                       color=(60, 60, 70), max_px=max(6, 0.08 * sc))
    # ---- the folding table and the row of plastic chairs facing the dryers
    P.box(d, c, -1.1, 0.85, 3.2, -0.4, 0.9, 7.8, (226, 226, 220), w=2)
    for zz in (3.3, 7.6):
        for xx in (-1.05, -0.48):
            P.box(d, c, xx, 0, zz, xx + 0.04, 0.85, zz + 0.04, (120, 120, 126), w=1)
    rnd = random.Random(9)
    for i in range(3):  # a basket of folded laundry on the table
        P.box(d, c, -0.95, 0.9, 5.6 + i * 0.25, -0.55, 0.98 + 0.03 * i, 5.8 + i * 0.25,
              [(120, 160, 220), (230, 230, 230), (220, 120, 120)][i], w=1.5)
    for i in range(4):  # orange plastic chairs facing the dryers (seat 0.45 m, back on the -X side)
        z = 1.1 + i * 0.58
        for lx in (0.42, 0.84):
            for lz in (z - 0.2, z + 0.2):
                P.seg(d, c, (lx, 0.0, lz), (lx, 0.44, lz), w=2, fill=(90, 90, 96))
        P.box(d, c, 0.4, 0.42, z - 0.24, 0.86, 0.47, z + 0.24, CHAIR, w=2)
        P.box(d, c, 0.36, 0.47, z - 0.24, 0.42, 0.9, z + 0.24, CHAIR, w=2)
    # ---- ceiling: fluorescent panels (the far ones can die)
    for xr in (-1.0, 1.0):
        for i in range(5):
            z = 1.4 + i * 2.0
            on = 1.0
            if lights_out > 0 and z > 11.0 - lights_out * 12:
                on = 0.0
            if flicker > 0 and (i + int(xr > 0)) % 3 == 1:
                on *= 0.35 + 0.65 * (1.0 if (int(t * 13 + i) % 5) else 0.0) ** 1
            colr = mix((90, 92, 96), (248, 250, 240), on)
            P.quad(d, c, [(xr - 0.3, HY - 0.01, z - 0.6), (xr + 0.3, HY - 0.01, z - 0.6), (xr + 0.3, HY - 0.01, z + 0.6),
                          (xr - 0.3, HY - 0.01, z + 0.6)], colr, w=2)
    # ---- the storefront (Z = 0): glass, door, the neon sign seen backwards from inside
    if view != "street":
        P.quad(d, c, [(X0, 0, 0.002), (X1, 0, 0.002), (X1, HY, 0.002), (X0, HY, 0.002)], (12, 16, 26), w=2)
        for xx in (-1.4, -0.2, 1.0):
            P.seg(d, c, (xx, 0, 0.003), (xx, HY, 0.003), w=6, fill=(150, 150, 156))
        P.seg(d, c, (X0, 2.2, 0.003), (X1, 2.2, 0.003), w=6, fill=(150, 150, 156))
        glow(d, c, [P.p(-2.4, 2.0, 0.004), P.p(-1.6, 2.0, 0.004), P.p(-1.6, 2.6, 0.004), P.p(-2.4, 2.6, 0.004)],
             col=(255, 60, 120), alpha=0.25, blur=10)


def laundromat_front(d, c, t=0.0, view="wide", **kw):
    """Front layer. Seen from the street: the brick front around the big window, the neon sign, glass glare,
    the wet sidewalk. Inside views: nothing."""
    if view != "street":
        return
    P = lcam(view, kw)
    brick = (70, 40, 36)
    # wall around the window opening (window: X -2.3..2.3, Y 0.35..2.45 on the Z = 0 plane)
    for q in ([(-6, -0.2, 0), (-2.3, -0.2, 0), (-2.3, 4, 0), (-6, 4, 0)], [(2.3, -0.2, 0), (6, -0.2, 0), (6, 4, 0), (2.3, 4, 0)],
              [(-2.3, 2.45, 0), (2.3, 2.45, 0), (2.3, 4, 0), (-2.3, 4, 0)], [(-2.3, -0.2, 0), (2.3, -0.2, 0), (2.3, 0.35, 0),
                                                                              (-2.3, 0.35, 0)]):
        P.quad(d, c, q, brick, w=2)
    for y in [0.1 * k for k in range(-2, 40)]:
        P.seg(d, c, (-6, y, -0.002), (-2.3, y, -0.002), w=1, fill=shade(brick, 0.8))
        P.seg(d, c, (2.3, y, -0.002), (6, y, -0.002), w=1, fill=shade(brick, 0.8))
        if y > 2.45 or y < 0.35:
            P.seg(d, c, (-2.3, y, -0.002), (2.3, y, -0.002), w=1, fill=shade(brick, 0.8))
    # window frames
    for xx in (-2.3, -0.2, 2.3):
        P.seg(d, c, (xx, 0.35, -0.01), (xx, 2.45, -0.01), w=7, fill=(60, 62, 66))
    for yy in (0.35, 2.45):
        P.seg(d, c, (-2.3, yy, -0.01), (2.3, yy, -0.01), w=7, fill=(60, 62, 66))
    # glass glare (streetlight reflections)
    for x0_, w_ in ((-1.9, 0.5), (0.6, 0.8)):
        q = [P.p(x0_, 2.4, -0.01), P.p(x0_ + w_ * 0.4, 2.4, -0.01), P.p(x0_ + w_, 0.4, -0.01), P.p(x0_ + w_ * 0.6, 0.4, -0.01)]
        glow(d, c, q, col=(200, 220, 255), alpha=0.07, blur=8)
    # neon sign: OPEN 24 HRS (pink) and the name above the window
    nx_, ny_ = P.p(-1.4, 2.05, -0.02)
    sc = P.F / max(0.5, P.depth(-1.4, 2.05, 0))
    glow(d, c, circle=(nx_, ny_, 0.6 * sc), col=(255, 60, 140), alpha=0.25, blur=20)
    props.fit_text(d, c, "OPEN 24 HRS", nx_ - 0.5 * sc, ny_ - 0.12 * sc, nx_ + 0.5 * sc, ny_ + 0.12 * sc,
                   color=(255, 120, 190), max_px=0.22 * sc)
    sx_, sy_ = P.p(0.0, 3.0, -0.02)
    rrect(d, c, sx_ - 1.6 * sc, sy_ - 0.3 * sc, sx_ + 1.6 * sc, sy_ + 0.3 * sc, 0.06 * sc, fill=(20, 40, 70), w=3)
    props.fit_text(d, c, "SUDS & DUDS LAUNDROMAT", sx_ - 1.5 * sc, sy_ - 0.22 * sc, sx_ + 1.5 * sc, sy_ + 0.22 * sc,
                   color=(120, 220, 255), max_px=0.3 * sc)
    # sidewalk + curb + wet street with reflections
    P.quad(d, c, [(-8, -0.2, 0), (8, -0.2, 0), (8, -0.2, -3.2), (-8, -0.2, -3.2)], (70, 70, 76), w=0)
    for z in (-0.8, -1.6, -2.4):
        P.seg(d, c, (-8, -0.199, z), (8, -0.199, z), w=1.5, fill=(56, 56, 62))
    P.quad(d, c, [(-8, -0.2, -3.2), (8, -0.2, -3.2), (8, -0.35, -3.25), (-8, -0.35, -3.25)], (90, 90, 96), w=1.5)
    P.quad(d, c, [(-8, -0.35, -3.25), (8, -0.35, -3.25), (8, -0.35, -9), (-8, -0.35, -9)], (16, 16, 22), w=0)
    q = [P.p(-2.0, -0.34, -3.4), P.p(2.0, -0.34, -3.4), P.p(1.5, -0.34, -6.4), P.p(-1.5, -0.34, -6.4)]
    glow(d, c, q, col=(230, 240, 220), alpha=0.12, blur=20)   # the window's light on the wet road
    q = [P.p(-1.8, -0.34, -3.6), P.p(-1.0, -0.34, -3.6), P.p(-1.0, -0.34, -5.5), P.p(-1.8, -0.34, -5.5)]
    glow(d, c, q, col=(255, 60, 140), alpha=0.12, blur=16)


# =============================================================== inside the drum, looking out
def drum(d, c, t=0.0, spin=1.0, fog=0.0, outside=1.0, rot=0.0, **_):
    """Inside dryer 9: the perforated steel drum turning around the camera, laundry flying past, and the round
    glass door in the middle with the laundromat (and whoever looks in) beyond it. Actors drawn with this set
    are 'outside' the glass; the set's front layer draws the clothes and the drum over them."""
    rect(d, c, -400, -400, W + 400, H + 400, fill=(200, 204, 196), w=0)   # the bright room beyond the glass
    # the room, blurred: the far wall tiles, the folding table, a ceiling light
    rect(d, c, -400, -400, W + 400, 520, fill=(214, 216, 210), w=0)
    for x in range(-400, W + 400, 70):
        line(d, c, [(x, 520), (x, 1100)], w=2, fill=(184, 192, 180))
    rect(d, c, -400, 520, W + 400, 1100, fill=(196, 204, 190), w=0)
    for y in range(560, 1100, 70):
        line(d, c, [(-400, y), (W + 400, y)], w=2, fill=(184, 192, 180))
    rect(d, c, -400, 900, W + 400, 960, fill=(226, 226, 220), w=2)            # folding table edge
    rect(d, c, 80, 300, 640, 340, fill=(250, 252, 240), w=2)                  # fluorescent light
    glow(d, c, circle=(360, 320, 300), col=(255, 255, 240), alpha=0.25, blur=60)


def drum_front(d, c, t=0.0, spin=1.0, fog=0.0, rot=0.0, cloth=1.0, hand=1.0, **_):
    kw_hand = hand > 0
    from PIL import Image, ImageDraw, ImageFilter
    img = d._image
    cx, cy, R = 360, 640, 300
    # glass edge: a slight green tint, fog (condensation) over the glass
    if fog > 0:
        glow(d, c, circle=(cx, cy, R), col=(220, 226, 230), alpha=0.35 * fog, blur=30)
    # the drum: everything outside the glass circle is steel, perforated, turning
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ang = t * spin * 2.2 + rot
    rect(ld, c, -400, -400, W + 400, H + 400, fill=(96, 100, 108), w=0)
    for ring in range(6):
        rr = R + 60 + ring * 90
        n = 18 + ring * 6
        for i in range(n):
            a = ang * (1.0) + 2 * math.pi * i / n + ring * 0.2
            hx, hy = cx + math.cos(a) * rr, cy + math.sin(a) * rr
            circ(ld, c, hx, hy, 9 + ring * 1.5, fill=(40, 42, 48), w=0)
    for i in range(3):  # baffles (the ridges that lift the clothes)
        a = ang + 2 * math.pi * i / 3
        p0 = (cx + math.cos(a) * (R + 40), cy + math.sin(a) * (R + 40))
        p1 = (cx + math.cos(a) * (R + 900), cy + math.sin(a) * (R + 900))
        line(ld, c, [p0, p1], w=70, fill=(120, 124, 132))
        line(ld, c, [p0, p1], w=8, fill=(70, 72, 80))
    m = Image.new("L", img.size, 255)
    X, Y = c.p(cx, cy)
    Rr = c.s(R)
    ImageDraw.Draw(m).ellipse([X - Rr, Y - Rr, X + Rr, Y + Rr], fill=0)
    img.paste(layer, (0, 0), Image.composite(layer.split()[3], Image.new("L", img.size, 0), m))
    if kw_hand:
        hx, hy = cx - 190, cy + 150
        ell(d, c, hx, hy, 70, 80, fill=(178, 190, 194), w=4)
        for i in range(5):
            a = math.radians(-150 + i * 28) if i else math.radians(160)
            L = 120 if i else 80
            line(d, c, [(hx, hy), (hx + math.cos(a) * L, hy + math.sin(a) * L)], w=34, fill=OUT)
            line(d, c, [(hx, hy), (hx + math.cos(a) * L, hy + math.sin(a) * L)], w=26, fill=(178, 190, 194))
    # rubber door seal round the glass
    circ(d, c, cx, cy, R + 26, fill=None, outline=(30, 30, 34), w=44)
    circ(d, c, cx, cy, R, fill=None, outline=OUT, w=5)
    # glass shine
    glow(d, c, [(cx - 200, cy - 150), (cx - 120, cy - 230), (cx - 60, cy - 200), (cx - 150, cy - 110)], col=(255, 255, 255),
         alpha=0.18, blur=6)
    # laundry flying round, right in front of the lens (big, soft, folded cloth)
    if cloth > 0:
        rnd = random.Random(5)
        for i in range(6):
            a = ang * (0.8 + 0.3 * rnd.random()) + rnd.random() * 6.28
            rr = rnd.uniform(400, 600)
            bx, by = cx + math.cos(a) * rr, cy + math.sin(a) * rr * 1.25
            col = rnd.choice([(170, 60, 60), (70, 100, 160), (230, 230, 222), (90, 140, 90), (60, 60, 70), (200, 170, 90)])
            sz = rnd.uniform(150, 230)
            pts = []
            for q in range(14):
                u = 2 * math.pi * q / 14
                wob = 1 + 0.18 * math.sin(3 * u + i * 2.1 + t * 2) + 0.1 * math.sin(5 * u + i)
                pts.append((bx + math.cos(u + a) * sz * wob, by + math.sin(u + a) * sz * 0.62 * wob))
            poly(d, c, pts, col, w=4)
            for q in (-0.4, 0.0, 0.4):  # folds
                line(d, c, [(bx + math.cos(a + q) * sz * 0.2, by + math.sin(a + q) * sz * 0.1),
                            (bx + math.cos(a + q + 0.4) * sz * 0.75, by + math.sin(a + q + 0.4) * sz * 0.45)],
                     w=4, fill=shade(col, 0.78))


# =============================================================== dryer 9's control panel, close up
def panel(d, c, t=0.0, timer="0:10", blink=True, quarters=1, coin=0.0, cup=True, **_):
    """Close-up of dryer 9's top strip: the number, the red LED timer, the coin slot and its START button,
    with the paper cup of quarters taped beside it. coin 0..1: a quarter sliding into the slot."""
    rect(d, c, -400, -400, W + 400, H + 400, fill=STEEL, w=0)
    for x in range(-400, W + 400, 6):
        line(d, c, [(x, -400), (x + 40, H + 400)], w=1, fill=shade(STEEL, 0.97))  # brushed steel
    rect(d, c, -400, 330, W + 400, 760, fill=(60, 64, 72), w=4)                  # control strip
    props.fit_text(d, c, "9", 40, 400, 170, 690, color=(250, 210, 60), max_px=240)
    rrect(d, c, 210, 430, 520, 660, 16, fill=(10, 6, 6), w=4)                     # timer display
    show = not blink or (t % 1.0) < 0.6
    if show:
        glow(d, c, circle=(365, 545, 120), col=(255, 40, 30), alpha=0.25, blur=20)
        props.fit_text(d, c, timer, 225, 450, 505, 640, color=(255, 60, 40), max_px=150)
    rrect(d, c, 560, 400, 640, 690, 12, fill=(40, 40, 46), w=4)                   # coin slot plate
    rect(d, c, 590, 450, 610, 600, fill=(8, 8, 10), w=2)
    circ(d, c, 600, 650, 22, fill=(60, 200, 90), w=3)                             # start button
    props.fit_text(d, c, "25¢", 566, 404, 634, 444, color=(220, 220, 220), max_px=30)
    if 0 < coin < 1.0:  # Nico's fingers pushing a quarter into the slot
        k = min(1.0, coin)
        cy_ = 300 + 230 * k
        if cy_ < 470:
            ell(d, c, 600, cy_, 46, 46, fill=(200, 200, 196), w=3)
            circ(d, c, 600, cy_, 32, fill=None, outline=(160, 160, 156), w=2)
        from .sets_house import _silhouette
        fy = cy_ - 40
        _silhouette(d, c, [("line", [(668, fy - 210), (632, fy - 60), (614, fy + 6)], 42),
                           ("line", [(700, fy - 170), (664, fy - 30), (652, fy + 26)], 40),
                           ("poly", [(640, fy - 330), (820, fy - 330), (820, fy - 60), (680, fy - 110)])], (250, 250, 250))
        poly(d, c, [(604, fy - 4), (622, fy - 10), (626, fy + 6), (608, fy + 12)], (232, 226, 226), w=2)  # fingernail
        poly(d, c, [(660, fy - 520), (900, fy - 520), (900, fy - 300), (690, fy - 290)], (226, 98, 42), w=4)  # sleeve
    rect(d, c, -400, 760, W + 400, H + 400, fill=STEEL, w=3)
    # the door's top edge, below the strip
    arc(d, c, 360, 1400, 560, 215, 325, w=10, fill=STEEL_D)
    if cup:  # paper cup taped to the side with 'FOR NO. 9' written on it
        poly(d, c, [(10, 820), (170, 820), (156, 1060), (24, 1060)], (240, 236, 222), w=4)
        for ty_ in (860, 1010):  # tape holding it to the dryer
            poly(d, c, [(-20, ty_ - 14), (200, ty_ - 8), (200, ty_ + 14), (-20, ty_ + 8)], (230, 220, 170), w=2)
        ell(d, c, 90, 820, 80, 18, fill=(60, 56, 52), w=4)
        rect(d, c, 60, 870, 120, 900, fill=(220, 210, 160), w=0)
        props.fit_text(d, c, "FOR No. 9", 24, 930, 156, 990, color=(40, 40, 60), max_px=26)
        for i in range(quarters):
            ell(d, c, 80 + i * 22, 818 - i * 4, 26, 8, fill=(200, 200, 196), w=2)


SETS = {
    "laundromat": (laundromat, laundromat_front),
    "drum": (drum, drum_front),
    "panel": (panel, None),
}
