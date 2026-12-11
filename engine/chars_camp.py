"""Characters and props for 'Trail Cam' (ep008): the pale thing in the woods, Nico's sleeping bag and the
trail camera itself."""
import math
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, rotated

SKIN = (232, 230, 220)      # chalk white (burns bright on the infrared camera)
SKIN_D = (196, 194, 184)
EYE_BLACK = (10, 10, 12)
SHINE = (255, 255, 250)


# ------------------------------------------------------------------ helpers
def _ik(sh, hand, l1, l2, bend=1):
    """Elbow / knee point for a two-segment limb from sh to hand (bend = +1 / -1 picks the side)."""
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    dist = math.hypot(dx, dy) or 1.0
    if dist >= l1 + l2 - 0.01:
        k = (l1 + l2 - 0.01) / dist
        hand = (sh[0] + dx * k, sh[1] + dy * k)
        dist = l1 + l2 - 0.01
    a = (l1 * l1 - l2 * l2 + dist * dist) / (2 * dist)
    h = math.sqrt(max(0.0, l1 * l1 - a * a))
    mx, my = sh[0] + dx / dist * a, sh[1] + dy / dist * a
    return (mx - dy / dist * h * bend, my + dx / dist * h * bend), hand


def _bone(d, c, a, b, w, col):
    line(d, c, [a, b], w=w + 5, fill=OUT)
    line(d, c, [a, b], w=w, fill=col)


def _limb2(d, c, a, j, b, w, col, knob=True):
    """Two-segment limb drawn as one piece (no seam at the joint)."""
    line(d, c, [a, j, b], w=w + 5, fill=OUT)
    line(d, c, [a, j, b], w=w, fill=col)
    if knob:
        circ(d, c, j[0], j[1], w * 0.62, fill=shade(col, 0.95), w=0)


def hand5(d, c, x, y, s, ang=90.0, col=SKIN, spread=1.0, curl=0.0, length=1.0):
    """A long five-fingered hand; ang = direction the fingers point (degrees, 90 = down)."""
    ell(d, c, x, y, 10 * s, 10 * s, fill=col, w=2.5 * s)
    for i in range(5):
        thumb = i == 0
        a = math.radians(ang + (i - 2) * 15 * spread + (-30 if thumb else 0))
        L1 = (26 if thumb else 34 + (i in (2, 3)) * 8) * s * length
        L2 = (16 if thumb else 24) * s * length
        k = a + math.radians(45 * curl)
        p0 = (x + math.cos(a) * 6 * s, y + math.sin(a) * 6 * s)
        p1 = (x + math.cos(a) * L1, y + math.sin(a) * L1)
        p2 = (p1[0] + math.cos(k) * L2, p1[1] + math.sin(k) * L2)
        line(d, c, [p0, p1, p2], w=6.5 * s, fill=OUT)
        line(d, c, [p0, p1, p2], w=3.8 * s, fill=col)


def pale_head(d, c, hx, hy, s, look=0.0, grin=0.0, glow_k=1.0, eyes="shine", col=SKIN):
    """Small bald egg-shaped head, no nose, huge black eyes that throw back light (eyeshine).
    grin 0..1: a lipless smile that opens far too wide - the whole lower face stretches with it."""
    rx = (28 + 7 * grin) * s
    ry = (36 + 9 * grin) * s
    cy = hy + 8 * grin * s
    # long jaw: the bottom of the egg drops as the smile opens
    ell(d, c, hx, cy, rx, ry, fill=col, w=3.5 * s)
    arc(d, c, hx - 15 * s, cy - 12 * s, 9 * s, 150, 250, w=1.6 * s, fill=SKIN_D)   # sunken temples
    arc(d, c, hx + 15 * s, cy - 12 * s, 9 * s, -70, 30, w=1.6 * s, fill=SKIN_D)
    ey = cy - ry * 0.28
    lx = look * 6 * s
    for sx in (-1, 1):
        ex = hx + sx * 11 * s + lx
        pts = [(ex - sx * 3 * s - 8 * s, ey + 1 * s), (ex - 2 * s, ey - 7 * s), (ex + 8 * s, ey - 3 * s),
               (ex + 9 * s, ey + 4 * s), (ex, ey + 7 * s)]
        if sx < 0:
            pts = [(2 * ex - px_, py_) for px_, py_ in pts]
        poly(d, c, pts, EYE_BLACK, w=2 * s)
        if eyes == "shine" and glow_k > 0:
            glow(d, c, circle=(ex + look * 2 * s, ey, 9 * s), col=SHINE, alpha=0.35 * glow_k, blur=4 * s)
            circ(d, c, ex + look * 2 * s, ey, 3.4 * s * (0.6 + 0.4 * glow_k), fill=SHINE, w=0)
        elif eyes == "pupil":
            circ(d, c, ex + look * 3 * s, ey + 1 * s, 2 * s, fill=(200, 200, 196), w=0)
    # two slits for a nose
    for sx in (-1, 1):
        line(d, c, [(hx + sx * 2.5 * s + lx * 0.5, cy + 2 * s), (hx + sx * 3.5 * s + lx * 0.5, cy + 6 * s)], w=1.6 * s,
             fill=SKIN_D)
    my = cy + ry * 0.45
    if grin < 0.04:
        line(d, c, [(hx - 9 * s + lx * 0.5, my), (hx + 9 * s + lx * 0.5, my)], w=2.2 * s)
        return
    mw = (10 + 19 * grin) * s
    dip = (4 + 18 * grin) * s
    cx_ = hx + lx * 0.5
    top = [(cx_ - mw + 2 * mw * i / 14, my - 3 * s * grin + math.sin(math.pi * i / 14) * dip * 0.25) for i in range(15)]
    top[0] = (top[0][0], top[0][1] - 7 * s * grin)
    top[-1] = (top[-1][0], top[-1][1] - 7 * s * grin)
    bot = [(cx_ - mw + 2 * mw * i / 14, my + math.sin(math.pi * i / 14) * dip) for i in range(14, -1, -1)]
    poly(d, c, top + bot, (16, 8, 10), w=2.5 * s)
    n = int(8 + 10 * grin)
    for i in range(1, n):  # rows of small, even, human teeth
        u = i / n
        tx = cx_ - mw + 2 * mw * u
        ty = my - 3 * s * grin + math.sin(math.pi * u) * dip * 0.25
        poly(d, c, [(tx - 2.2 * s, ty), (tx + 2.2 * s, ty), (tx, ty + 5 * s * min(1.0, 0.5 + grin))], (236, 232, 220),
             w=0)
        by = my + math.sin(math.pi * u) * dip
        poly(d, c, [(tx - 2 * s, by), (tx + 2 * s, by), (tx, by - 4 * s * min(1.0, 0.5 + grin))], (226, 222, 210), w=0)


# ------------------------------------------------------------------ the trail camera
CAMO = (92, 84, 62)
CAMO2 = (60, 66, 44)
CAMO3 = (130, 112, 80)


def trailcam(d, c, x, y, s=1.0, t=0.0, led=True, strap=True, ang=0.0, dim=0.0):
    """Camo trail camera seen from the front, centre (x, y): lens on top, infrared LED panel, motion sensor,
    a little red light that blinks while it is armed. s=1 is about 14 x 20 cm at 200 px/m... drawn bigger
    for close-ups. ang rotates it (degrees)."""
    camo, camo2, camo3 = (mix(k, (14, 14, 16), dim) for k in (CAMO, CAMO2, CAMO3))

    def draw(dd):
        if strap:
            rect(dd, c, x - 58 * s, y - 8 * s, x + 58 * s, y + 8 * s, fill=(40, 40, 36), w=2 * s)
        rrect(dd, c, x - 44 * s, y - 64 * s, x + 44 * s, y + 64 * s, 12 * s, fill=camo, w=3 * s)
        for (bx, by, r, col) in ((-22, -30, 16, camo2), (18, 6, 20, camo3), (-14, 40, 14, camo2), (26, -46, 11, camo2),
                                 (-30, 10, 9, camo3)):
            ell(dd, c, x + bx * s, y + by * s, r * s, r * 0.7 * s, fill=col, w=0)
        rrect(dd, c, x - 30 * s, y - 54 * s, x + 30 * s, y + 2 * s, 8 * s, fill=(24, 24, 26), w=2.5 * s)  # LED panel
        for i in range(4):
            for j in range(3):
                circ(dd, c, x - 21 * s + i * 14 * s, y - 40 * s + j * 14 * s, 4 * s, fill=(70, 22, 24), w=0)
        circ(dd, c, x, y - 20 * s, 11 * s, fill=(10, 12, 16), w=2.5 * s)  # lens over the panel
        circ(dd, c, x - 3 * s, y - 23 * s, 3 * s, fill=(120, 140, 170), w=0)
        ell(dd, c, x, y + 26 * s, 16 * s, 12 * s, fill=mix((210, 206, 196), (14, 14, 16), dim), w=2.5 * s)  # sensor
        for k in range(3):
            line(dd, c, [(x - 12 * s, y + 20 * s + k * 6 * s), (x + 12 * s, y + 20 * s + k * 6 * s)], w=1 * s,
                 fill=(170, 166, 156))
        on = led and (t % 1.2) < 0.45
        circ(dd, c, x + 28 * s, y + 50 * s, max(4.5 * s, 3.5), fill=(255, 40, 30) if on else (90, 20, 20), w=1.5 * s)
        if on:
            glow(dd, c, circle=(x + 28 * s, y + 50 * s, max(14 * s, 16)), col=(255, 40, 30), alpha=0.5, blur=max(5 * s, 5))
    if abs(ang) > 0.01:
        rotated(d, c, x, y, ang, draw)
    else:
        draw(d)


# ------------------------------------------------------------------ the pale thing
def pale(d, c, x, y, t=0.0, s=1.0, mode="stand", walk=0.0, face=1, look=0.0, tilt=0.0, grin=0.0, glow_k=1.0,
         hold=None, cam_led=True, lean=0.0, part=None, hand_x=None, hand_y=None, dim=0.0, eyes="shine",
         head_dx=0.0, head_dy=0.0, cam_ang=0.0, raise_k=1.0, press=0.0, rise=1.0):
    """The thing in the woods: about 2.6 m tall, starved, chalk-white, arms down to its knees, a small egg head
    with shining black eyes. (x, y) = the floor point under it.
    mode 'stand' (walk > 0 = leg cycle seen side-on; lean bends it forward), 'crouch' (folded up small: knees
    jutting up beside its shoulders), 'face' ((x, y) = head centre, a close-up right in front of the lens, its
    long fingers gripping the frame), 'hug' (crouched beside someone: hand_x/hand_y = where its far hand rests;
    part 'hand' = only that hand, drawn in front of the person), 'pov' (its own hands holding the camera we
    look through: two long hands coming up from the bottom corners; press 0..1 = a finger on the shutter).
    tilt = head tilt in degrees. hold 'cam' = holding the trail camera (in front of its face when raise_k = 1).
    rise 0..1 (crouch): unfolds from fully folded (0) to crouched (1)."""
    col = mix(SKIN, (20, 22, 26), dim)
    cold = shade(col, 0.88)
    f = 1 if face >= 0 else -1
    if mode == "pov":  # its long fingers curling up into the frame from the bottom edge, holding the camera
        for side in (-1, 1):
            for k in range(3):
                bx = W / 2 + side * (270 - k * 44)
                by = H + 80
                kn1 = (bx + side * 24, by - 230 + k * 30)
                kn2 = (kn1[0] - side * 46, kn1[1] - 96 + k * 14)
                tip = (kn2[0] - side * 62, kn2[1] - 14 + k * 10)
                if side == 1 and k == 2:  # the finger that presses the shutter, rising and dropping
                    tip = (kn2[0] - side * 54, kn2[1] - 56 + 80 * press)
                pts = [(bx, by), kn1, kn2, tip]
                line(d, c, pts, w=52 - k * 4, fill=OUT)
                line(d, c, pts, w=41 - k * 4, fill=col)
                for q in (kn1, kn2):
                    circ(d, c, q[0], q[1], 17 - k, fill=shade(col, 0.93), w=0)
                    arc(d, c, q[0], q[1], 15 - k, 200, 340, w=2.5, fill=SKIN_D)
                ang = math.atan2(tip[1] - kn2[1], tip[0] - kn2[0])
                nx, ny = math.cos(ang), math.sin(ang)
                ell(d, c, tip[0] - nx * 8, tip[1] - ny * 8, 12, 9, fill=shade(col, 0.9), w=1.5)  # long nail
        return
    if mode == "face":
        hx, hy = x, y
        poly(d, c, [(hx - 150 * s, hy + 260 * s), (hx - 70 * s, hy + 120 * s), (hx + 70 * s, hy + 120 * s),
                    (hx + 150 * s, hy + 260 * s)], col, w=3 * s)
        limb(d, c, (hx, hy + 20 * s), (hx, hy + 130 * s), 24 * s, col)
        _tilted_head(d, c, hx, hy, s * 3.0, look, grin, glow_k, tilt, col, eyes)
        for sx in (-1, 1):  # long fingers curling round the sides of the lens
            bx, by = hx + sx * 330 * s, hy + 40 * s
            limb(d, c, (bx + sx * 120 * s, by + 260 * s), (bx, by), 34 * s, col)
            hand5(d, c, bx, by, s * 2.4, ang=-90 + sx * -40, col=col, curl=0.5 * -sx, spread=0.8)
        return
    if mode == "stand":
        leg = 250 * s
        ph = t * 4.2
        hip = (x, y - leg + abs(math.sin(ph)) * 5 * s * walk)
        sh = (x + f * 70 * lean * s, hip[1] - 160 * s + 40 * lean * s)
        head = (sh[0] + f * 30 * lean * s + head_dx * s, sh[1] - 88 * s + 30 * lean * s + head_dy * s)
        for side, phase in ((-f, 0.0), (f, math.pi)):  # far leg first
            sw = math.sin(ph + phase) * 50 * s * walk
            lift = max(0.0, math.cos(ph + phase)) * 18 * s * walk
            hp_ = (hip[0] + side * 12 * s, hip[1])
            foot = (x + side * 18 * s + f * sw, y - lift)
            kn = ((hp_[0] + foot[0]) / 2 + f * 8 * s * (0.4 + walk), (hp_[1] + foot[1]) / 2)
            _limb2(d, c, hp_, kn, foot, 19 * s, cold if side == -f else col)
            poly(d, c, [(foot[0] - 12 * s, foot[1] - 9 * s), (foot[0] + f * 34 * s, foot[1] - 4 * s),
                        (foot[0] + f * 36 * s, foot[1]), (foot[0] - 12 * s, foot[1])], col, w=2.5 * s)
        _torso(d, c, sh, hip, s, col)
        limb(d, c, (head[0], head[1] + 30 * s), (sh[0], sh[1] + 6 * s), 12 * s, col)  # long neck
        swing = math.sin(ph) * 34 * s * walk
        for side in (-1, 1):
            shp = (sh[0] + side * 38 * s, sh[1] + 10 * s)
            if hold == "cam" and side == f:
                tgt = (head[0] + f * 14 * s, head[1] + (16 if raise_k > 0.5 else 130) * s)
                el, hp = _ik(shp, tgt, 140 * s, 140 * s, bend=side)
            else:
                hp = (shp[0] + side * 24 * s + side * swing * f, shp[1] + 262 * s - 30 * lean * s)
                el = ((shp[0] + hp[0]) / 2 + side * 14 * s, (shp[1] + hp[1]) / 2)
            _limb2(d, c, shp, el, hp, 15 * s, col)
            hand5(d, c, hp[0], hp[1], s, ang=math.degrees(math.atan2(hp[1] - el[1], hp[0] - el[0])), col=col)
        _tilted_head(d, c, head[0], head[1], s, look, grin, glow_k, tilt, col, eyes)
        if hold == "cam":
            trailcam(d, c, head[0] + f * 14 * s, head[1] + (22 if raise_k > 0.5 else 136) * s, s=0.3 * s, t=t,
                     led=cam_led, strap=False)
        return
    # ---- crouch / hug: folded down small, its knees jutting up beside its shoulders
    r = max(0.0, min(1.0, rise))
    hip = (x, y - 56 * s)
    sh = (x + f * 16 * s, y - (120 + 90 * r) * s)
    head = (sh[0] + f * 10 * s + head_dx * s, sh[1] - 78 * s + head_dy * s)
    knees = [(x + side * 78 * s, y - (170 + 70 * r) * s) for side in (-1, 1)]
    if part != "hand":
        _torso(d, c, sh, hip, s * 0.95, col)
        limb(d, c, (head[0], head[1] + 28 * s), (sh[0], sh[1] + 6 * s), 12 * s, col)
        for side, kn in zip((-1, 1), knees):  # thighs (short: coming at us) + long shins down to big flat feet
            foot = (x + side * 66 * s, y)
            limb(d, c, (hip[0] + side * 16 * s, hip[1]), kn, 24 * s, cold)
            limb(d, c, kn, (foot[0], foot[1] - 10 * s), 19 * s, col)
            circ(d, c, kn[0], kn[1], 15 * s, fill=shade(col, 1.0), w=3 * s)   # bony knee
            poly(d, c, [(foot[0] - side * 16 * s, foot[1] - 12 * s), (foot[0] + side * 34 * s, foot[1] - 6 * s),
                        (foot[0] + side * 38 * s, foot[1]), (foot[0] - side * 18 * s, foot[1])], col, w=2.5 * s)
            for k in range(3):  # long toes
                tx = foot[0] + side * (12 + k * 9) * s
                line(d, c, [(tx, foot[1] - 4 * s), (tx + side * 6 * s, foot[1])], w=1.6 * s, fill=SKIN_D)
    if mode == "hug":
        if part == "hand":  # its hand comes over the top of the person's far shoulder from behind, fingers draping down
            hp = (hand_x, hand_y)
            _bone(d, c, (hp[0] + f * 18 * s, hp[1] - 34 * s), hp, 14 * s, col)
            hand5(d, c, hp[0], hp[1], s, ang=90 + f * 15, col=col, curl=-0.6 * f, spread=0.75, length=0.8)
            return
        shp = (sh[0] + f * 38 * s, sh[1] + 10 * s)   # far arm goes behind the person's neck
        hp = (hand_x - f * 50 * s, hand_y - 24 * s)
        el = ((shp[0] + hp[0]) / 2, min(shp[1], hp[1]) - 40 * s)
        _limb2(d, c, shp, el, hp, 14 * s, col)
        shn = (sh[0] - f * 38 * s, sh[1] + 10 * s)   # near arm reaching out towards us: the selfie
        el = (shn[0] - f * 70 * s, shn[1] + 120 * s)
        _limb2(d, c, shn, el, (el[0] - f * 10 * s, el[1] + 30 * s), 18 * s, col, knob=False)
        # the forearm comes straight at the lens, getting much wider (perspective), its hand out of frame
        ex_, ey_ = el[0] - f * 10 * s, el[1] + 30 * s
        poly(d, c, [(ex_ - 14 * s, ey_ - 6 * s), (ex_ + 14 * s, ey_ - 6 * s), (ex_ - f * 260 * s + 110 * s, ey_ + 520 * s),
                    (ex_ - f * 260 * s - 110 * s, ey_ + 520 * s)], col, w=3.5 * s)
        circ(d, c, el[0], el[1], 13 * s, fill=col, w=0)
        _tilted_head(d, c, head[0], head[1], s, look, grin, glow_k, tilt, col, eyes)
        return
    if hold == "cam":
        cx_, cy_ = head[0] + f * 4 * s, head[1] + (10 * raise_k + 110 * (1 - raise_k)) * s
    for side in (-1, 1):
        shp = (sh[0] + side * 36 * s, sh[1] + 10 * s)
        if hold == "cam":
            hp = (cx_ + side * 24 * s, cy_ + 8 * s)
            el = (shp[0] + side * 64 * s, (shp[1] + hp[1]) / 2 + 40 * s)  # elbows sticking out sideways
        elif hand_x is not None and side == f:
            hp = (hand_x, hand_y)
            el = ((shp[0] + hp[0]) / 2 + side * 30 * s, (shp[1] + hp[1]) / 2)
        else:
            hp = (x + side * 44 * s, y - 40 * s)   # hands hanging down between its knees
            el = (shp[0] + side * 50 * s, (shp[1] + hp[1]) / 2)
        _limb2(d, c, shp, el, hp, 15 * s, col)
        if hold != "cam":
            hand5(d, c, hp[0], hp[1], s, ang=math.degrees(math.atan2(hp[1] - el[1], hp[0] - el[0])), col=col)
    _tilted_head(d, c, head[0], head[1], s, look, grin, glow_k, tilt, col, eyes)
    if hold == "cam":
        trailcam(d, c, cx_, cy_, s=0.36 * s, t=t, led=cam_led, strap=False, ang=cam_ang, dim=dim)
        for side in (-1, 1):  # long fingers wrapped round the camera's sides, thumbs on the front
            gx = cx_ + side * 17 * s
            for k in range(3):
                pts = [(gx + side * 8 * s, cy_ - 12 * s + k * 9 * s), (gx - side * 1 * s, cy_ - 16 * s + k * 9 * s),
                       (gx - side * 9 * s, cy_ - 13 * s + k * 9 * s)]
                line(d, c, pts, w=7 * s, fill=OUT)
                line(d, c, pts, w=4.2 * s, fill=col)
            ell(d, c, gx + side * 8 * s, cy_ + 9 * s, 10 * s, 12 * s, fill=col, w=2.5 * s)


def _torso(d, c, sh, hip, s, col):
    shw, hw = 42 * s, 22 * s
    poly(d, c, [(sh[0] - shw, sh[1]), (sh[0] + shw, sh[1]), (sh[0] + shw * 0.7, sh[1] + 40 * s),
                (hip[0] + hw, hip[1]), (hip[0] - hw, hip[1]), (sh[0] - shw * 0.7, sh[1] + 40 * s)], col, w=3 * s)
    for i in range(4):  # ribs
        k = 0.14 + i * 0.1
        xx = sh[0] + (hip[0] - sh[0]) * k
        yy = sh[1] + (hip[1] - sh[1]) * k
        arc(d, c, xx, yy - 6 * s, 26 * s, 30, 150, w=1.6 * s, fill=SKIN_D)
    line(d, c, [((sh[0] + hip[0]) / 2, (sh[1] + hip[1]) / 2 + 10 * s), (hip[0], hip[1] - 8 * s)], w=1.4 * s,
         fill=SKIN_D)


def _tilted_head(d, c, hx, hy, s, look, grin, glow_k, tilt, col, eyes):
    if abs(tilt) > 0.5:
        rotated(d, c, hx, hy + 26 * s, -tilt,
                lambda ld: pale_head(ld, c, hx, hy, s, look=look, grin=grin, glow_k=glow_k, eyes=eyes, col=col))
    else:
        pale_head(d, c, hx, hy, s, look=look, grin=grin, glow_k=glow_k, eyes=eyes, col=col)


# ------------------------------------------------------------------ Nico's sleeping bag
BAG = (54, 92, 120)
BAG_D = (40, 70, 94)


def sleepbag(d, c, x, y, t=0.0, s=1.0, view="front"):
    """Puffy sleeping bag pulled up to Nico's waist while he sits on the tent floor. (x, y) = floor point under
    his hips. Drawn in front of Nico (front_actors) so it covers his folded legs."""
    if view == "front":  # facing us: the bag mounds over his crossed legs towards the camera
        pts = [(x - 70 * s, y - 70 * s), (x + 70 * s, y - 70 * s), (x + 108 * s, y - 50 * s), (x + 130 * s, y - 6 * s),
               (x + 126 * s, y + 18 * s), (x - 126 * s, y + 18 * s), (x - 130 * s, y - 6 * s), (x - 108 * s, y - 50 * s)]
        poly(d, c, pts, BAG, w=3 * s)
        for k in (-60, -20, 20, 60):  # quilting
            line(d, c, [(x + k * s, y - 66 * s), (x + k * 1.35 * s, y + 14 * s)], w=2 * s, fill=BAG_D)
        line(d, c, [(x - 108 * s, y - 30 * s), (x + 108 * s, y - 30 * s)], w=1.6 * s, fill=BAG_D)
        # rolled top edge at his waist + zipper pull
        rrect(d, c, x - 74 * s, y - 84 * s, x + 74 * s, y - 62 * s, 10 * s, fill=shade(BAG, 1.12), w=3 * s)
        line(d, c, [(x + 58 * s, y - 70 * s), (x + 64 * s, y - 50 * s)], w=3 * s, fill=(200, 200, 205))
    else:  # side view: a long tube on the floor, from his hips towards his feet (direction f = 1 right)
        f = 1 if view == "right" else -1
        poly(d, c, [(x - f * 40 * s, y - 70 * s), (x + f * 60 * s, y - 64 * s), (x + f * 220 * s, y - 40 * s),
                    (x + f * 250 * s, y - 10 * s), (x + f * 240 * s, y + 4 * s), (x - f * 50 * s, y + 4 * s)], BAG, w=3 * s)
        for k in (40, 100, 160, 210):
            line(d, c, [(x + f * k * s, y - 60 * s + k * 0.1 * s), (x + f * k * s, y + 2 * s)], w=2 * s, fill=BAG_D)
