"""Characters for 'The Baby Monitor' (ep007): the watcher (only cameras can see it), Emma, and
Nico seen from above (ceiling camera) and from behind (over-the-shoulder shots)."""
import math
from .draw import OUT, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow

SKIN = (250, 250, 250)
GREY = (160, 162, 156)      # the watcher's skin: pale, dusty grey (reads bright on night vision)
GREY_D = (138, 140, 136)
EYE = (255, 255, 246)


def _arm(d, c, sh, hand, length, w, col, bend=1):
    """Two-segment arm from shoulder to hand; the elbow bends outwards (bend = +1 / -1)."""
    dx, dy = hand[0] - sh[0], hand[1] - sh[1]
    dist = math.hypot(dx, dy) or 1.0
    half = length / 2
    off = math.sqrt(max(0.0, half * half - (min(dist, length) / 2) ** 2))
    mx, my = sh[0] + dx / 2, sh[1] + dy / 2
    ex, ey = mx - dy / dist * off * bend, my + dx / dist * off * bend
    if dist > length:  # cannot reach: straight arm pointing at the target
        hand = (sh[0] + dx / dist * length, sh[1] + dy / dist * length)
        ex, ey = (sh[0] + hand[0]) / 2, (sh[1] + hand[1]) / 2
    limb(d, c, sh, (ex, ey), w, col)
    limb(d, c, (ex, ey), hand, w * 0.9, col)
    circ(d, c, ex, ey, w * 0.62, fill=shade(col, 0.92), w=0)  # bony elbow
    return hand


def _hand(d, c, x, y, s, ang=90.0, col=GREY, spread=1.0, curl=0.0):
    """Long four-fingered hand at (x, y); ang = direction the fingers point (degrees, 90 = down)."""
    ell(d, c, x, y, 11 * s, 11 * s, fill=col, w=2.5 * s)
    for i in range(4):
        a = math.radians(ang + (i - 1.5) * 13 * spread)
        L1, L2 = (34 + (i in (1, 2)) * 8) * s, 22 * s
        k = math.radians(ang + (i - 1.5) * 13 * spread + 40 * curl)
        p1 = (x + math.cos(a) * L1, y + math.sin(a) * L1)
        p2 = (p1[0] + math.cos(k) * L2, p1[1] + math.sin(k) * L2)
        line(d, c, [(x, y), p1, p2], w=7 * s, fill=OUT)
        line(d, c, [(x, y), p1, p2], w=4 * s, fill=col)


def _grip_hand(d, c, x, y, s, sx, col, g=1.0):
    """A huge hand gripping the camera from the front: palm towards us, long fingers reaching up and
    curling over the top/side of the lens, the thumb hooked in underneath. sx = -1 left hand, +1 right."""
    ell(d, c, x, y, 26 * s, 30 * s, fill=col, w=3 * s)                      # palm
    for i in range(4):
        base = (x + sx * (-14 + i * 10) * s, y - 22 * s)
        a1 = math.radians(-90 + sx * (8 + i * 14))
        k1 = (base[0] + math.cos(a1) * 34 * s, base[1] + math.sin(a1) * 34 * s)
        a2 = a1 + math.radians(sx * (40 + 30 * g))                         # second joint curling round the lens
        k2 = (k1[0] + math.cos(a2) * 26 * s, k1[1] + math.sin(a2) * 26 * s)
        a3 = a2 + math.radians(sx * (35 + 25 * g))
        tip = (k2[0] + math.cos(a3) * 16 * s, k2[1] + math.sin(a3) * 16 * s)
        line(d, c, [base, k1, k2, tip], w=12 * s, fill=OUT)
        line(d, c, [base, k1, k2, tip], w=8 * s, fill=col)
        circ(d, c, k1[0], k1[1], 4.5 * s, fill=shade(col, 0.92), w=0)      # bony knuckles
        circ(d, c, k2[0], k2[1], 4 * s, fill=shade(col, 0.92), w=0)
    th0 = (x - sx * 22 * s, y + 4 * s)                                       # thumb hooked inwards
    th1 = (x - sx * 46 * s, y - 14 * s)
    th2 = (x - sx * 50 * s, y - 34 * s)
    line(d, c, [th0, th1, th2], w=13 * s, fill=OUT)
    line(d, c, [th0, th1, th2], w=9 * s, fill=col)
    arc(d, c, x, y + 4 * s, 16 * s, 200, 340, w=1.6 * s, fill=shade(col, 0.75))  # palm crease


def watcher_head(d, c, hx, hy, s, look=0.0, look_up=0.0, glow_k=0.6, mouth=0.0, tilt=0.0, nv=True):
    """Bald, egg-shaped head; huge round eyes that throw back the camera's infrared light.
    mouth 0..1 opens a long dark mouth and the whole head stretches with it."""
    rx, ry = 30 * s, (40 + 34 * mouth) * s
    cy = hy + 17 * mouth * s
    ell(d, c, hx, cy, rx, ry, fill=GREY, w=3.5 * s)
    # sunken temples and a ridge over the eyes
    arc(d, c, hx - 24 * s, cy - 6 * s, 10 * s, 120, 240, w=2 * s, fill=GREY_D)
    arc(d, c, hx + 24 * s, cy - 6 * s, 10 * s, -60, 60, w=2 * s, fill=GREY_D)
    ex_off = look * 9 * s
    ey = cy - ry * 0.18 - look_up * 6 * s
    for sx in (-1, 1):
        ex = hx + sx * 13 * s + ex_off
        ell(d, c, ex, ey, 10.5 * s, 12 * s, fill=(24, 24, 26), w=2.5 * s)  # deep socket
        if glow_k > 0:
            glow(d, c, circle=(ex, ey, 15 * s * (0.5 + glow_k)), col=EYE, alpha=0.16 * glow_k, blur=6 * s)
        r = 8 * s * (0.75 + 0.35 * glow_k)
        circ(d, c, ex, ey, r, fill=mix((120, 120, 118), EYE, min(1.0, 0.4 + glow_k)), w=0)
        if glow_k < 0.9:
            circ(d, c, ex + look * 2 * s, ey - look_up * 2 * s, 2.4 * s, fill=OUT, w=0)
    # mouth: a thin seam that can open far too long
    my = cy + ry * 0.52
    if mouth < 0.05:
        line(d, c, [(hx - 18 * s + ex_off, my), (hx + 18 * s + ex_off, my + 1 * s)], w=2.5 * s)
    else:
        mh = 6 * s + 40 * s * mouth
        ell(d, c, hx + ex_off, my - 4 * s + mh * 0.3, 15 * s, mh * 0.6, fill=(12, 10, 12), w=2.5 * s)
        for i in range(5):  # small even teeth along the top
            tx = hx + ex_off - 10 * s + i * 5 * s
            poly(d, c, [(tx - 2 * s, my - 4 * s + mh * 0.3 - mh * 0.52), (tx + 2 * s, my - 4 * s + mh * 0.3 - mh * 0.52),
                        (tx, my + mh * 0.3 - mh * 0.4)], (228, 228, 220), w=0)


def watcher(d, c, x, y, t=0.0, s=1.0, mode="stand", walk=0.0, face=1, stoop=0.0, bow=0.0, look=0.0,
            look_up=0.0, glow_k=0.6, mouth=0.0, arms="hang", hl_x=None, hl_y=None, hr_x=None, hr_y=None, dim=0.0,
            wave=0.0, sway=1.0, knee_dy=-46.0, foot_dy=160.0, grab=1.0):
    """The watcher: about 2.4 m tall, starved-thin, pale grey, arms to its knees. (x, y) = floor point.
    mode 'stand' (walk > 0 = leg cycle), 'sit' ((x, y) = the seat point, knees up high), 'crouch'
    (folded down to a child's height). stoop 0..1 hunches it under a low ceiling; bow 0..1 bends it
    forwards towards the camera (head comes down and closer). look -1..1 turns the face, look_up raises
    the eyes, glow_k = eye shine. arms: 'hang', 'door' (palms up on a door), 'around' (hand_r over a
    shoulder), or explicit hand_l / hand_r screen points. wave 0..1 = waving its raised hand."""
    if mode == "head":  # close-up right under the camera: (x, y) = head centre. grab 0..1 = its hands come up
        col = mix(GREY, (20, 22, 26), dim)  # and grip the camera itself (big, close to the lens, fingers round it)
        poly(d, c, [(x - 90 * s, y + 200 * s), (x - 70 * s, y + 110 * s), (x + 70 * s, y + 110 * s),
                    (x + 90 * s, y + 200 * s)], col, w=3 * s)
        limb(d, c, (x, y + 30 * s), (x, y + 112 * s), 18 * s, col)
        watcher_head(d, c, x, y, s * 1.6, look=look, look_up=look_up, glow_k=glow_k, mouth=mouth)
        g = max(0.0, min(1.0, grab))
        for sx in (-1, 1):
            sh = (x + sx * 66 * s, y + 130 * s)
            rest = (x + sx * 120 * s, y + 420 * s)           # hanging below the frame
            hold = (x + sx * 205 * s, y - 120 * s)           # gripping the camera's sides
            hx, hy = rest[0] + (hold[0] - rest[0]) * g, rest[1] + (hold[1] - rest[1]) * g
            hs = s * (1.4 + 1.3 * g)                         # nearer the lens = bigger
            el = ((sh[0] + hx) / 2 + sx * 30 * s, (sh[1] + hy) / 2 + 20 * s)
            limb(d, c, sh, el, 20 * s, col)
            limb(d, c, el, (hx, hy), (20 + 16 * g) * s, col)  # forearm swelling as it comes at us
            _grip_hand(d, c, hx, hy, hs, sx, col, g)
        return
    hand_l = (hl_x, hl_y) if hl_x is not None else None
    hand_r = (hr_x, hr_y) if hr_x is not None else None
    col = mix(GREY, (20, 22, 26), dim)
    f = 1 if face >= 0 else -1
    br = math.sin(t * 1.4) * 2 * s * sway
    if mode == "crouch":
        hip = (x, y - 70 * s)
        sh = (x + f * 16 * s, y - 196 * s + br)
        head = (x + f * 24 * s, y - 250 * s + br)
        for side in (-1, 1):  # legs folded: knees up by the shoulders
            kx, ky = x + side * 46 * s, y - 210 * s
            limb(d, c, (x + side * 14 * s, hip[1]), (kx, ky), 15 * s, col)
            limb(d, c, (kx, ky), (x + side * 30 * s, y - 6 * s), 13 * s, col)
            ell(d, c, x + side * 36 * s, y - 2 * s, 22 * s, 7 * s, fill=col, w=2.5 * s)
            circ(d, c, kx, ky, 11 * s, fill=col, w=2.5 * s)
    elif mode == "sit":
        hip = (x, y)
        sh = (x, y - 150 * s * (1 - 0.3 * bow) + br)
        head = (x + look * 4 * s, sh[1] - 66 * s + bow * 30 * s)
        for side in (-1, 1):  # long thighs coming at the camera: bony knees up high, shins down to the floor
            kx, ky = x + side * 34 * s, y + knee_dy * s
            fx_, fy_ = x + side * 40 * s, y + foot_dy * s
            limb(d, c, (kx, ky), (fx_, fy_ - 6 * s), 14 * s, col)
            ell(d, c, fx_ + side * 4 * s, fy_ - 4 * s, 22 * s, 8 * s, fill=col, w=2.5 * s)  # long bare foot
            limb(d, c, (x + side * 18 * s, y - 6 * s), (kx, ky), 18 * s, col)
            circ(d, c, kx, ky, 14 * s, fill=col, w=3 * s)
    else:
        sw = math.sin(t * 6.0) * 30 * s * walk
        leg = 230 * s
        hip = (x, y - leg + abs(math.sin(t * 6.0)) * 6 * s * walk)
        lean_x = f * (60 * stoop) * s
        sh = (x + lean_x, hip[1] - 150 * s * (1 - 0.18 * stoop) * (1 - 0.55 * bow) + 40 * s * stoop + br)
        head = (sh[0] + f * 34 * s * stoop, sh[1] - 66 * s + 50 * s * stoop + 52 * s * bow)
        for side, ph in ((-1, 1), (1, -1)):
            foot = (x + side * 18 * s + ph * sw * f, y - max(0.0, ph * math.sin(t * 6.0)) * 12 * s * walk)
            knee = ((hip[0] + foot[0]) / 2 + f * 12 * s, (hip[1] + foot[1]) / 2 - 4 * s)
            limb(d, c, (hip[0] + side * 10 * s, hip[1]), knee, 15 * s, col)
            limb(d, c, knee, foot, 13 * s, col)
            circ(d, c, knee[0], knee[1], 9 * s, fill=col, w=0)
            poly(d, c, [(foot[0] - 14 * s, foot[1] - 8 * s), (foot[0] + f * 36 * s, foot[1] - 4 * s),
                        (foot[0] + f * 38 * s, foot[1]), (foot[0] - 14 * s, foot[1])], col, w=2.5 * s)
    # torso: narrow, ribs showing
    hs = 1.0 + 0.15 * bow
    shw, hw = 40 * s * hs, 22 * s
    poly(d, c, [(sh[0] - shw, sh[1]), (sh[0] + shw, sh[1]), (hip[0] + hw, hip[1]), (hip[0] - hw, hip[1])], col, w=3 * s)
    for i in range(4):
        yy = sh[1] + (hip[1] - sh[1]) * (0.18 + i * 0.12)
        xx = sh[0] + (hip[0] - sh[0]) * (0.18 + i * 0.12)
        arc(d, c, xx, yy - 6 * s, 26 * s * hs, 30, 150, w=1.8 * s, fill=shade(col, 0.78))
    limb(d, c, (head[0], head[1] + 30 * s), (sh[0], sh[1] + 4 * s), 12 * s, col)  # long neck
    # arms (about 1.25 m each: the hands hang past the knees)
    L = 300 * s
    shl, shr = (sh[0] - shw + 4 * s, sh[1] + 8 * s), (sh[0] + shw - 4 * s, sh[1] + 8 * s)
    if arms == "door":
        dl, dr = hand_l or (sh[0] - 60 * s, sh[1] - 70 * s), hand_r or (sh[0] + 60 * s, sh[1] - 70 * s)
    elif mode == "crouch":
        dl, dr = hand_l or (x - 70 * s, y - 30 * s), hand_r or (x + 70 * s, y - 30 * s)
    elif mode == "sit":
        dl, dr = hand_l or (x - 52 * s, y - 40 * s), hand_r or (x + 52 * s, y - 40 * s)
    else:
        swing = math.sin(t * 6.0) * 26 * s * walk
        dl = hand_l or (sh[0] - 54 * s - swing * f, hip[1] + 110 * s - 60 * s * bow)
        dr = hand_r or (sh[0] + 54 * s + swing * f, hip[1] + 110 * s - 60 * s * bow)
    if wave > 0:
        k = math.sin(t * 7.0) * 26 * s
        dr = (shr[0] + 60 * s + k, shr[1] - 150 * s)
    hl = _arm(d, c, shl, dl, L, 13 * s, col, bend=1)
    hr = _arm(d, c, shr, dr, L, 13 * s, col, bend=-1)
    for hpt, sh_ in ((hl, shl), (hr, shr)):
        ang = math.degrees(math.atan2(hpt[1] - sh_[1], hpt[0] - sh_[0]))
        if arms == "door":
            ang = -90
        _hand(d, c, hpt[0], hpt[1], s, ang=ang, col=col, curl=0.35 if arms == "around" else 0.0)
    watcher_head(d, c, head[0], head[1], s * hs, look=look, look_up=look_up, glow_k=glow_k * (1 - dim * 0.3),
                 mouth=mouth)
    return dict(head=head, hands=(hl, hr))


def watcher_top(d, c, x, y, t=0.0, s=1.0, walk=0.0, ang=0.0, look_up=0.6, glow_k=0.8):
    """Seen from straight above (ceiling camera). (x, y) = between its feet; ang = travel direction
    (0 = up the screen). Its head is tipped back so its face looks up into the lens."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):  # u = sideways, v = forwards (screen up when ang = 0)
        return (x + u * ca + v * sa, y - v * ca + u * sa)
    ph = math.sin(t * 6.0) * walk
    for side, k in ((-1, 1), (1, -1)):  # long feet stepping
        fx_, fy_ = P(side * 16 * s, k * ph * 46 * s)
        tip = P(side * 16 * s, k * ph * 46 * s + 34 * s)
        line(d, c, [(fx_, fy_), tip], w=14 * s, fill=OUT)
        line(d, c, [(fx_, fy_), tip], w=10 * s, fill=GREY_D)
    for side, k in ((-1, -1), (1, 1)):  # arms swinging, hands far below the shoulders
        a0 = P(side * 46 * s, 0)
        a1 = P(side * 56 * s, k * ph * 60 * s - 20 * s)
        a2 = P(side * 52 * s, k * ph * 90 * s - 10 * s)
        line(d, c, [a0, a1, a2], w=17 * s, fill=OUT)
        line(d, c, [a0, a1, a2], w=12 * s, fill=GREY)
        _hand(d, c, a2[0], a2[1], s * 0.8, ang=math.degrees(math.atan2(a2[1] - a1[1], a2[0] - a1[0])))
    sh = [P(-48 * s, -6 * s), P(-40 * s, 14 * s), P(40 * s, 14 * s), P(48 * s, -6 * s), P(30 * s, -18 * s),
          P(-30 * s, -18 * s)]
    poly(d, c, sh, GREY, w=3 * s)
    line(d, c, [P(0, -16 * s), P(0, 8 * s)], w=2 * s, fill=GREY_D)  # spine
    hx, hy = P(0, 10 * s)
    ell(d, c, hx, hy, 26 * s, 30 * s, fill=GREY, w=3 * s)
    if look_up > 0:  # the face, turned up at the camera
        for sx in (-1, 1):
            ex, ey = P(sx * 11 * s, 18 * s)
            ell(d, c, ex, ey, 8 * s, 9 * s, fill=(24, 24, 26), w=2 * s)
            glow(d, c, circle=(ex, ey, 18 * s), col=EYE, alpha=0.3 * glow_k * look_up, blur=8 * s)
            circ(d, c, ex, ey, 6 * s * look_up, fill=EYE, w=0)
        mx, my = P(0, 34 * s)
        line(d, c, [(mx - 12 * s, my), (mx + 12 * s, my)], w=2 * s)


HOOD = (226, 98, 42)
HOOD_D = (176, 70, 30)
HAIR = (70, 46, 32)


def nico_top(d, c, x, y, t=0.0, s=1.0, walk=0.0, ang=0.0, hold="monitor"):
    """Nico from straight above. (x, y) = between his feet, ang = direction he walks (0 = up the screen)."""
    ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))

    def P(u, v):
        return (x + u * ca + v * sa, y - v * ca + u * sa)
    ph = math.sin(t * 9.0) * walk
    for side, k in ((-1, 1), (1, -1)):  # sneakers peeking out ahead / behind the shoulders
        a, b = P(side * 14 * s, k * ph * 34 * s - 4 * s), P(side * 14 * s, k * ph * 34 * s + 22 * s)
        line(d, c, [a, b], w=17 * s, fill=OUT)
        line(d, c, [a, b], w=12 * s, fill=(240, 240, 240))
    if hold == "monitor":  # both forearms forward holding the monitor in front of him
        for side in (-1, 1):
            line(d, c, [P(side * 40 * s, 0), P(side * 16 * s, 34 * s)], w=19 * s, fill=OUT)
            line(d, c, [P(side * 40 * s, 0), P(side * 16 * s, 34 * s)], w=14 * s, fill=HOOD)
        mx, my = P(0, 44 * s)
        rrect(d, c, mx - 18 * s, my - 13 * s, mx + 18 * s, my + 13 * s, 5 * s, fill=(236, 236, 232), w=2.5 * s)
        rect(d, c, mx - 12 * s, my - 8 * s, mx + 12 * s, my + 8 * s, fill=(170, 210, 170), w=0)
        for side in (-1, 1):
            circ(d, c, *P(side * 16 * s, 36 * s), 6 * s, fill=SKIN, w=2 * s)
    elif hold != "free":  # "free": the caller draws the arms (ep034: both hands on a scraper pole)
        for side, k in ((-1, -1), (1, 1)):
            a0, a1 = P(side * 44 * s, 0), P(side * 48 * s, k * ph * 30 * s)
            line(d, c, [a0, a1], w=19 * s, fill=OUT)
            line(d, c, [a0, a1], w=14 * s, fill=HOOD)
    poly(d, c, [P(-48 * s, -4 * s), P(-42 * s, 16 * s), P(42 * s, 16 * s), P(48 * s, -4 * s), P(36 * s, -20 * s),
                P(-36 * s, -20 * s)], HOOD, w=3 * s)
    hx, hy = P(0, -16 * s)
    ell(d, c, hx, hy, 24 * s, 12 * s, fill=HOOD_D, w=2.5 * s)  # the hood lying on his back
    cx_, cy_ = P(0, 2 * s)
    circ(d, c, cx_, cy_, 30 * s, fill=HAIR, w=3 * s)
    circ(d, c, cx_, cy_, 24 * s, fill=(30, 30, 36), w=2.5 * s)  # cap crown
    bx, by = P(26 * s, 14 * s)  # brim to the side, like always
    ell(d, c, bx, by, 14 * s, 9 * s, fill=(70, 70, 80), w=2.5 * s)
    px_, py_ = P(-8 * s, 10 * s)
    rect(d, c, px_ - 6 * s, py_ - 5 * s, px_ + 6 * s, py_ + 5 * s, fill=(255, 205, 40), w=1.5 * s)
    circ(d, c, cx_, cy_, 4 * s, fill=(70, 70, 80), w=1.5 * s)


def nico_back(d, c, x, y, t=0.0, s=1.0, shiver=False, look=0.0, hand_xy=None):
    """Nico's head and shoulders from behind (over-the-shoulder shots). (x, y) = the back of his neck."""
    jit = math.sin(t * 55) * 2.5 * s if shiver else 0.0
    hx, hy = x + jit + look * 10 * s, y - 60 * s
    limb(d, c, (hx, y - 10 * s), (hx, y + 40 * s), 24 * s, SKIN)
    poly(d, c, [(hx - 200 * s, y + 120 * s), (hx - 120 * s, y + 70 * s), (hx + 120 * s, y + 70 * s),
                (hx + 200 * s, y + 120 * s), (hx + 240 * s, y + 500 * s), (hx - 240 * s, y + 500 * s)], HOOD, w=4 * s)
    poly(d, c, [(hx - 96 * s, y + 50 * s), (hx - 60 * s, y + 36 * s), (hx + 60 * s, y + 36 * s), (hx + 96 * s, y + 50 * s),
                (hx + 108 * s, y + 130 * s), (hx + 60 * s, y + 160 * s), (hx - 60 * s, y + 160 * s),
                (hx - 108 * s, y + 130 * s)], HOOD_D, w=4 * s)
    line(d, c, [(hx - 70 * s, y + 70 * s), (hx, y + 94 * s), (hx + 70 * s, y + 70 * s)], w=3 * s, fill=shade(HOOD_D, 0.8))
    for sx in (-1, 1):
        ell(d, c, hx + sx * 78 * s, hy + 10 * s, 12 * s, 20 * s, fill=SKIN, w=3 * s)
    circ(d, c, hx, hy, 80 * s, fill=HAIR, w=4 * s)
    ell(d, c, hx, hy + 44 * s, 60 * s, 34 * s, fill=HAIR, w=0)  # hair down to the nape in one piece (no gaps)
    for i in range(5):
        bx = hx - 40 * s + i * 20 * s
        arc(d, c, bx, hy + 56 * s, 12 * s, 20, 160, w=3 * s, fill=shade(HAIR, 0.7))
    cap = [(hx - 82 * s, hy - 6 * s), (hx - 70 * s, hy - 52 * s), (hx - 20 * s, hy - 82 * s), (hx + 30 * s, hy - 80 * s),
           (hx + 74 * s, hy - 48 * s), (hx + 84 * s, hy - 4 * s)]
    poly(d, c, cap + [(hx, hy + 6 * s)], (30, 30, 36), w=4 * s)
    line(d, c, cap, w=2.5 * s, fill=(140, 140, 155))
    rrect(d, c, hx - 22 * s, hy - 30 * s, hx + 22 * s, hy - 8 * s, 8 * s, fill=HAIR, w=3 * s)
    line(d, c, [(hx - 22 * s, hy - 19 * s), (hx + 22 * s, hy - 19 * s)], w=3 * s, fill=(50, 50, 58))
    circ(d, c, hx - 4 * s, hy - 82 * s, 5 * s, fill=(70, 70, 80), w=2 * s)
    hand = hand_xy
    if hand is not None:  # one arm reaching forward to a point on screen (a lock, a door handle)
        sh = (hx - 110 * s, y + 96 * s)
        limb(d, c, sh, (hand[0], hand[1] + 14 * s), 44 * s, HOOD)
        circ(d, c, hand[0], hand[1], 20 * s, fill=SKIN, w=3 * s)


PJ = (186, 156, 222)
PJ_D = (150, 120, 190)
EMMA_HAIR = (122, 78, 44)


def emma_face(d, c, hx, hy, s, eyes="open", mouth="flat", look=0.0, grin=0.0, flip=False, t=0.0):
    """Emma's head: brown hair with two pigtails and yellow ties. grin 0..1 = a smile that keeps widening
    (the head stretches with it). flip = upside down."""
    g = 1 if not flip else -1
    ry = (46 + 30 * grin) * s
    cy = hy
    for sx in (-1, 1):  # pigtails
        px_, py_ = hx + sx * 50 * s, cy - g * 14 * s
        poly(d, c, [(px_, py_ - 8 * s * g), (px_ + sx * 34 * s, py_ + 4 * s * g), (px_ + sx * 30 * s, py_ + 40 * s * g),
                    (px_ + sx * 8 * s, py_ + 22 * s * g)], EMMA_HAIR, w=2.5 * s)
        circ(d, c, px_ + sx * 4 * s, py_, 7 * s, fill=(255, 205, 40), w=2 * s)
    ell(d, c, hx, cy, 46 * s, ry, fill=SKIN, w=3 * s)
    top = cy - g * ry
    poly(d, c, [(hx - 47 * s, cy - g * ry * 0.12), (hx - 40 * s, cy - g * ry * 0.7), (hx, top - g * 4 * s),
                (hx + 40 * s, cy - g * ry * 0.7), (hx + 47 * s, cy - g * ry * 0.12), (hx + 22 * s, cy - g * ry * 0.5),
                (hx + 4 * s, cy - g * ry * 0.38), (hx - 20 * s, cy - g * ry * 0.52)], EMMA_HAIR, w=2.5 * s)
    ey = cy - g * ry * 0.02
    for sx in (-1, 1):
        ex = hx + sx * 16 * s + look * 5 * s
        if eyes == "closed":
            arc(d, c, ex, ey - g * 3 * s, 8 * s, 20 if g > 0 else 200, 160 if g > 0 else 340, w=3 * s)
        elif eyes == "black":  # the thing wearing her: all black, a pin of light in the middle
            ell(d, c, ex, ey, 9 * s, 11 * s, fill=(8, 8, 10), w=2 * s)
            circ(d, c, ex, ey, 1.8 * s, fill=(255, 255, 246), w=0)
        else:
            ell(d, c, ex, ey, 7 * s, 9 * s, fill=(255, 255, 255), w=2.5 * s)
            circ(d, c, ex + look * 2 * s, ey + g * 1 * s, 4 * s, fill=OUT, w=0)
    for sx in (-1, 1):  # rosy cheeks
        ell(d, c, hx + sx * 28 * s, ey + g * 18 * s, 7 * s, 4 * s, fill=(246, 196, 200), w=0)
    my = cy + g * (ry * 0.5)
    if grin > 0.02 or mouth == "grin":
        gw = (14 + 24 * grin) * s
        gh = (6 + 22 * grin) * s
        if g > 0:
            pts = [(hx - gw, my - gh * 0.3), (hx + gw, my - gh * 0.3), (hx + gw * 0.7, my + gh * 0.4), (hx, my + gh * 0.7),
                   (hx - gw * 0.7, my + gh * 0.4)]
        else:
            pts = [(hx - gw, my + gh * 0.3), (hx + gw, my + gh * 0.3), (hx + gw * 0.7, my - gh * 0.4), (hx, my - gh * 0.7),
                   (hx - gw * 0.7, my - gh * 0.4)]
        poly(d, c, pts, (255, 255, 255), w=2.5 * s)
        line(d, c, [(hx - gw * 0.9, my), (hx + gw * 0.9, my)], w=1.6 * s, round_caps=False)
        for k in range(-3, 4):
            line(d, c, [(hx + k * gw * 0.24, my - gh * 0.25), (hx + k * gw * 0.24, my + gh * 0.25)], w=1.2 * s,
                 round_caps=False)
    elif mouth == "smile":
        arc(d, c, hx, my - g * 8 * s, 10 * s, 25 if g > 0 else 205, 155 if g > 0 else 335, w=3 * s)
    elif mouth == "o":
        ell(d, c, hx, my, 6 * s, 7 * s, fill=OUT, w=0)
    else:
        line(d, c, [(hx - 7 * s, my), (hx + 7 * s, my)], w=3 * s)


def emma(d, c, x, y, t=0.0, s=1.0, face=0, eyes="open", mouth="flat", walk=0.0, hand_x=None, hand_y=None, neck=0.0,
         bend=0.0, grin=0.0, look=0.0, bend_dir=-1, glow_k=0.0, bend_r=150):
    """Emma (six) in lavender pyjamas. (x, y) = feet. hand_to: screen point her raised hand holds (Nico's hand).
    neck = how far (px at s=1) her neck has stretched up; bend 0..1 = the head arcs over and comes down
    upside down in direction bend_dir."""
    hand_to = (hand_x, hand_y) if hand_x is not None else None
    sw = math.sin(t * 10.0) * 16 * s * walk
    for side, ph in ((-1, 1), (1, -1)):
        lift = max(0.0, ph * math.sin(t * 10.0)) * 8 * s * walk
        fx_ = x + side * 12 * s + ph * sw
        limb(d, c, (x + side * 10 * s, y - 70 * s), (fx_, y - 10 * s - lift), 15 * s, PJ)
        ell(d, c, fx_ + face * 4 * s, y - 5 * s - lift, 13 * s, 6 * s, fill=(246, 200, 214), w=2 * s)  # socks
    body = [(x - 32 * s, y - 150 * s), (x + 32 * s, y - 150 * s), (x + 36 * s, y - 60 * s), (x - 36 * s, y - 60 * s)]
    poly(d, c, body, PJ, w=3 * s)
    for i in range(3):  # little star print
        sx, sy = x - 14 * s + i * 14 * s, y - 120 * s + (i % 2) * 24 * s
        poly(d, c, [(sx, sy - 5 * s), (sx + 2 * s, sy - 1 * s), (sx + 6 * s, sy), (sx + 2 * s, sy + 2 * s),
                    (sx, sy + 6 * s), (sx - 2 * s, sy + 2 * s), (sx - 6 * s, sy), (sx - 2 * s, sy - 1 * s)],
             (255, 236, 150), w=0)
    shl, shr = (x - 30 * s, y - 140 * s), (x + 30 * s, y - 140 * s)
    arm_sw = math.sin(t * 10.0) * 12 * s * walk
    hl = (x - 44 * s - arm_sw, y - 84 * s)
    hr = hand_to or (x + 44 * s + arm_sw, y - 84 * s)
    if hand_to and hand_to[0] < x:
        hl, hr = hand_to, (x + 44 * s + arm_sw, y - 84 * s)
    for shp, hp in ((shl, hl), (shr, hr)):
        limb(d, c, shp, hp, 13 * s, PJ)
        circ(d, c, hp[0], hp[1] + 3 * s, 8 * s, fill=SKIN, w=2 * s)
    # neck + head: the neck can keep going
    base = (x, y - 150 * s)
    stretch = neck * s
    if stretch < 1 and bend <= 0:
        emma_face(d, c, x + look * 2 * s, y - 196 * s, s, eyes=eyes, mouth=mouth, look=look, grin=grin, t=t)
        return
    # spine of the neck: straight up, then arcing over towards bend_dir
    pts = []
    top = (x + math.sin(t * 1.1) * 6 * s * min(1.0, stretch / 200), base[1] - 6 * s - stretch)
    n = 14
    for i in range(n + 1):
        k = i / n
        pts.append((x + (top[0] - x) * k, base[1] - (6 * s + stretch) * k))
    head_ang = 0.0
    if bend > 0:
        R = bend_r * s
        a_end = math.pi * min(1.0, bend)
        cx_ = top[0] + bend_dir * R
        m = 18
        for i in range(1, m + 1):
            a = a_end * i / m
            pts.append((cx_ - bend_dir * R * math.cos(a), top[1] - R * math.sin(a)))
        drop = 220 * s * max(0.0, bend - 1.0)
        if drop > 0:
            pts.append((pts[-1][0], pts[-1][1] + drop))
        head_ang = math.degrees(a_end) * (-bend_dir)
    last = pts[-1]
    ar = math.radians(head_ang)
    # head centre sits 40 px beyond the end of the neck, along the neck's direction
    head = (last[0] + math.sin(-ar) * 40 * s, last[1] - math.cos(ar) * 40 * s)
    line(d, c, pts, w=19 * s, fill=OUT)
    line(d, c, pts, w=13 * s, fill=SKIN)
    for i in range(2, len(pts) - 1, 3):  # faint rings along the stretched neck
        qx, qy = pts[i]
        line(d, c, [(qx - 5 * s, qy), (qx + 5 * s, qy + 1 * s)], w=1.5 * s, fill=(210, 206, 204))
    from .draw import rotated
    rotated(d, c, head[0], head[1], head_ang,
            lambda ld: emma_face(ld, c, head[0], head[1], s, eyes=eyes, mouth=mouth, look=look, grin=grin, t=t))
