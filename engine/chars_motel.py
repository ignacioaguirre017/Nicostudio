"""'Is He Asleep?' (ep036): the two things in the motel.

robe     the pale thing in a white motel bathrobe that hides in the bathroom (2.5 m standing). (x, y) = the floor under it.
         mode "stand": face 1 / -1 (profile towards the right / left of the picture) or 0 (towards us); walk 0..1, bend 0..1
           (stooping under the ceiling: the head comes forward), look, smile, hl / hr = (dx, dy) hand offsets in s units
           from the feet (scene's hl_at / hr_at), curl.
         mode "crawl_front": on all fours coming straight at us: elbows bent up above the shoulders, hands flat on the floor,
           knees behind; walk = crawl cycle, lift 0..1 = the head rising.
         mode "rise": kneeling beside a bed, only its upper body above the mattress (clip it with clip_y): rise 0..1 (the head
           comes up from below), lean = how far it leans over (px at s = 1, signed), tilt (head roll, degrees), hand = (dx, dy)
           offset of its raised near hand in s units, hand_k 0..1, curl.
frozen   the frozen man from room 7 (2.35 m): snow-crusted parka with the fur hood up, frost in the brows, milky eyes, bare grey
         feet. mode "stand": face, walk, bend (ducking), look, smile, hl / hr. mode "fold" (fold 0..1): it folds in half from
         the hips until its head hangs upside down at the floor in front of its feet, arms hanging down beside it, looking at
         us (the phone on the carpet); blink.
lhand    one long pale arm from a frame edge (ax, ay = where the arm leaves the picture) to a hand at (x, y); ang = the way
         the fingers point, curl, knock = list of shot-local times (the knuckles jolt forward).
pov_hands  Nico's two hands holding the phone up in front of him (first person); phone_body is drawn by the set (phone_pov).
"""
import math
from PIL import Image, ImageDraw
from .draw import OUT, W, H, limb, poly, circ, ell, line, rect, rrect, arc, shade, mix, glow, lerp, ease
from .chars_perchta import long_hand
from . import characters as ch

SK = (214, 214, 206)       # its skin: pale, bloodless
SK_D = (176, 176, 168)
ROBE = (238, 236, 228)
ROBE_D = (196, 194, 186)
BELT = (220, 218, 208)
PARKA = (48, 58, 78)
PARKA_D = (34, 42, 58)
FUR = (150, 136, 112)
ICE = (226, 238, 250)
FSK = (186, 198, 210)      # frozen skin: blue-grey
FSK_D = (150, 162, 178)
JEANS = (70, 84, 110)


def _lt():
    try:
        from .scene import CUR
        return CUR.get("lt", 0.0)
    except Exception:
        return 0.0


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def _thick(d, c, pts, w, col, ow=5):
    line(d, c, pts, w=w + ow, fill=OUT)
    line(d, c, pts, w=w, fill=col)


def _ik(a, b, L1, L2, bend):
    """Elbow / knee between a and b for segment lengths L1, L2; bend +1 / -1 picks the side."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    dd = max(1e-6, math.hypot(dx, dy))
    dd2 = min(dd, L1 + L2 - 1e-3)
    x = (L1 * L1 - L2 * L2 + dd2 * dd2) / (2 * dd2)
    h = math.sqrt(max(0.0, L1 * L1 - x * x))
    ux, uy = dx / dd, dy / dd
    return (a[0] + ux * x - uy * h * bend, a[1] + uy * x + ux * h * bend)


def _limb2(d, c, a, b, L1, L2, w, col, bend, ow=5):
    dd = math.hypot(b[0] - a[0], b[1] - a[1])
    if dd > L1 + L2:  # cannot reach: stretch toward it
        k = (L1 + L2) / dd
        b = (a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k)
    m = _ik(a, b, L1, L2, bend)
    _thick(d, c, [a, m, b], w, col, ow)
    return m, b


# ------------------------------------------------------------------ the robe thing: head
def robe_head(d, c, hx, hy, s, look=0.0, smile=1.0, tilt=0.0, eyes=1.0, talk=0.0, blink=0.0):
    def draw(dd):
        _robe_head(dd, c, hx, hy, s, look, smile, eyes, talk, blink)
    if abs(tilt) < .5:
        draw(d)
    else:
        from .draw import rotated
        rotated(d, c, hx, hy, tilt, draw)


def _robe_head(d, c, hx, hy, s, look, smile, eyes, talk, blink):
    """A gaunt, hairless head: long, narrow at the jaw, hollow temples and cheeks, deep sunken eye sockets with small wet
    black eyes far back in them, no nose but two slits, and a thin lipless mouth that stretches too far round the face."""
    ry = (66 + 6 * smile) * s
    # skull outline: wide temples, narrow long jaw
    pts = []
    for i in range(40):
        a = i / 40 * 2 * math.pi
        cy = math.sin(a)
        w = 44 * s * (1.0 - .32 * max(0.0, cy) ** 1.6)       # the lower half narrows to a pointed jaw
        pts.append((hx + math.cos(a) * w, hy + cy * ry))
    poly(d, c, pts, SK, w=4 * s)
    # hollows: temples and cheeks in soft shadow
    for sg in (-1, 1):
        glow(d, c, circle=(hx + sg * 31 * s, hy - 14 * s, 6 * s), col=SK_D, alpha=.7, blur=3 * s)
        glow(d, c, [(hx + sg * 34 * s, hy + 8 * s), (hx + sg * 19 * s, hy + 20 * s), (hx + sg * 22 * s, hy + 44 * s), (hx + sg * 31 * s, hy + 32 * s)],
             col=SK_D, alpha=.85, blur=4 * s)
    # faint veins on the scalp
    for i in range(3):
        x0 = hx + (-16 + i * 16) * s
        line(d, c, [(x0, hy - ry * .88), (x0 + 5 * s, hy - ry * .6), (x0 + 1 * s, hy - ry * .38)], w=1.3 * s, fill=(170, 180, 198))
    ox = look * 12 * s
    ey = hy - 4 * s
    for sx in (-1, 1):
        ex = hx + ox + sx * 19 * s
        # the socket: a sunken almond hollow under a bony brow, the eye small and wet far back in it
        glow(d, c, circle=(ex, ey + 1 * s, 15 * s), col=(110, 104, 98), alpha=.8, blur=4 * s)
        poly(d, c, [(ex - 13 * s, ey + 1 * s), (ex - 4 * s, ey - 6 * s), (ex + 8 * s, ey - 5 * s), (ex + 13 * s, ey + 2 * s), (ex + 4 * s, ey + 7 * s), (ex - 7 * s, ey + 6 * s)],
             (26, 22, 24), w=0)
        line(d, c, [(ex - 15 * s, ey - 7 * s), (ex - 2 * s, ey - 11 * s), (ex + 13 * s, ey - 8 * s)], w=2.6 * s)
        if blink > .5:
            line(d, c, [(ex - 11 * s, ey + 1 * s), (ex + 11 * s, ey + 1 * s)], w=2.5 * s, fill=SK_D)
            continue
        circ(d, c, ex + look * 2 * s, ey + 1 * s, 3.6 * s * (.7 + .3 * eyes), fill=(2, 2, 4), w=0)
        circ(d, c, ex + look * 2 * s - 1.2 * s, ey - .4 * s, 1.1 * s, fill=(230, 230, 236), w=0)
    for sx in (-1, 1):  # nose slits
        line(d, c, [(hx + ox + sx * 3.5 * s, hy + 16 * s), (hx + ox + sx * 4.5 * s, hy + 21 * s)], w=2.2 * s, fill=(90, 86, 80))
    # the mouth: one thin lipless line, far too long, its corners lifting into the hollow cheeks
    my = hy + 38 * s
    wd = (16 + 14 * smile) * s
    op = 14 * talk * s
    top = [(hx + ox - wd, my - 9 * s * smile), (hx + ox - wd * .55, my - 1 * s), (hx + ox, my), (hx + ox + wd * .55, my - 1 * s), (hx + ox + wd, my - 9 * s * smile)]
    if op > 1:
        bot = [(hx + ox + wd * .7, my + op * .5), (hx + ox, my + op), (hx + ox - wd * .7, my + op * .5)]
        poly(d, c, top + bot, (30, 24, 26), w=2.5 * s)
    line(d, c, top, w=2.6 * s)
    for sg in (-1, 1):  # a crease past each corner
        line(d, c, [(hx + ox + sg * wd, my - 9 * s * smile), (hx + ox + sg * (wd + 6 * s), my - 14 * s * smile)], w=1.6 * s, fill=(120, 116, 110))


def _robe_body(d, c, sh, hip, s, f=0, sway=0.0):
    """Torso in the white motel bathrobe: shoulders sh (centre), hips hip (centre). Shawl collar with the lapels crossing over
    a grey ribbed chest, a tied belt with its knot and hanging ends, soft folds, a patch pocket with PINECREST stitched on it."""
    from . import props
    wsh, whp = (54 * s, 46 * s) if not f else (40 * s, 38 * s)
    hem = hip[1] + 92 * s
    body = [(sh[0] - wsh, sh[1]), (sh[0] + wsh, sh[1]), (hip[0] + whp + 4 * s, hip[1] - 10 * s), (hip[0] + whp + 12 * s, hem),
            (hip[0], hem + 6 * s), (hip[0] - whp - 12 * s, hem), (hip[0] - whp - 4 * s, hip[1] - 10 * s)]
    poly(d, c, body, ROBE, w=4 * s)
    # folds
    for u in (-.55, -.15, .3, .65):
        line(d, c, [(hip[0] + u * whp, hip[1] + 10 * s), (hip[0] + u * (whp + 10 * s), hem - 6 * s)], w=2 * s, fill=ROBE_D)
    # the V of grey ribbed chest between the lapels
    vx = sh[0] + (f or 0) * 6 * s
    poly(d, c, [(vx - 16 * s, sh[1] + 1 * s), (vx + 16 * s, sh[1] + 1 * s), (vx + 3 * s, hip[1] - 30 * s)], SK_D, w=2.5 * s)
    for i in range(3):
        y = sh[1] + 12 * s + i * 11 * s
        line(d, c, [(vx - 8 * s + i * 2 * s, y), (vx + 8 * s - i * 2 * s, y + 2 * s)], w=1.8 * s, fill=(150, 150, 142))
    # shawl collar: two thick lapels crossing, right over left
    for sg in (-1, 1):
        poly(d, c, [(vx + sg * 16 * s, sh[1]), (vx + sg * 30 * s, sh[1] - 4 * s), (vx + sg * 6 * s, hip[1] - 14 * s), (vx - sg * 4 * s, hip[1] - 26 * s)],
             shade(ROBE, .95 if sg > 0 else .9), w=2.5 * s)
    # belt, knot at its side, two hanging ends
    poly(d, c, [(hip[0] - whp - 2 * s, hip[1] - 20 * s), (hip[0] + whp + 2 * s, hip[1] - 20 * s), (hip[0] + whp + 3 * s, hip[1] - 6 * s),
                (hip[0] - whp - 3 * s, hip[1] - 6 * s)], BELT, w=2.5 * s)
    kx = hip[0] + whp * .45
    ell(d, c, kx, hip[1] - 13 * s, 9 * s, 8 * s, fill=BELT, w=2.5 * s)
    for dx_, ln in ((-4, 52), (6, 44)):
        poly(d, c, [(kx + dx_ * s - 5 * s, hip[1] - 8 * s), (kx + dx_ * s + 5 * s, hip[1] - 8 * s), (kx + dx_ * 1.6 * s + 5 * s, hip[1] + ln * s),
                    (kx + dx_ * 1.6 * s - 5 * s, hip[1] + ln * s)], BELT, w=2.5 * s)
    # patch pocket on the chest, PINECREST embroidered on it
    px0, py0 = sh[0] - wsh + 12 * s, sh[1] + 30 * s
    rect(d, c, px0, py0, px0 + 40 * s, py0 + 24 * s, fill=shade(ROBE, .97), w=2 * s)
    if s > .9:
        props.fit_text(d, c, "PINECREST", px0 + 3 * s, py0 + 4 * s, px0 + 37 * s, py0 + 12 * s, color=(70, 120, 100), max_px=10 * s)


def robe(d, c, x, y, t=0.0, s=1.0, mode="stand", face=0, walk=0.0, bend=0.0, look=0.0, smile=1.0, hl=None, hr=None, curl=.2,
         rise=1.0, lean=0.0, tilt=0.0, hand=None, hand_xy=None, hand_k=0.0, lift=0.0, blink=0.0, talk=0.0, spread=1.0, crouch=0.0, **_):
    if mode == "crawl_front":
        return _crawl_front(d, c, x, y, t, s, walk, lift, smile, look, tilt, spread)
    if mode == "rise":
        return _rise(d, c, x, y, t, s, rise, lean, tilt, hand_xy if hand_xy is not None else hand, hand_k, smile, curl, look, blink)
    f = face
    ph = t * 4.2
    sw = walk
    bend = max(bend, .35)                       # it always stoops a little, shoulders rolled forward
    tilt = tilt + 7 * math.sin(t * .7)           # the head keeps tilting, like it is listening
    cr = max(0.0, min(1.0, crouch))          # squatting on its heels: hips low, knees up, back bent over
    bend = max(bend, cr * 1.2)
    hip = (x - (f or 0) * 30 * s * cr, y - 235 * s + 150 * s * cr)
    st = bend * 60 * s
    sh = (x + (f or 0) * st * .5 + (f or 0) * 30 * s * cr, y - 430 * s + st * .6 + 170 * s * cr)
    # legs: thin, bare and grey below the robe's hem; knees show in the stride
    for side in ((-1, 1) if f else (-1, 1)):
        a = math.sin(ph + (0 if side < 0 else math.pi)) * sw
        fx_ = x + side * 16 * s + (f or 0) * a * 60 * s + (0 if f else side * 6 * s)
        lift_ = max(0.0, -math.cos(ph + (0 if side < 0 else math.pi))) * 18 * s * sw
        foot = (fx_, y - 8 * s - lift_)
        top = (x + side * 14 * s, hip[1] + 20 * s)
        col = SK if side > 0 or not f else SK_D
        if f:
            km = _ik(top, foot, 118 * s, 118 * s, -f)
        elif cr > .02:
            km = _ik(top, foot, 118 * s, 118 * s, side)
        else:
            km = ((top[0] + foot[0]) / 2 + side * 3 * s, (top[1] + foot[1]) / 2)
        _thick(d, c, [top, km, foot], 17 * s, col, 4 * s)
        circ(d, c, km[0], km[1], 9 * s, fill=col, w=0)
        # long bare foot, toes spread
        ff = f or 0
        if ff:
            poly(d, c, [(foot[0] - ff * 12 * s, foot[1] - 10 * s), (foot[0] + ff * 44 * s, foot[1] - 4 * s), (foot[0] + ff * 50 * s, foot[1] + 6 * s), (foot[0] - ff * 14 * s, foot[1] + 6 * s)], col, w=3 * s)
        else:
            ell(d, c, foot[0] + side * 4 * s, foot[1], 16 * s, 9 * s, fill=col, w=3 * s)
    # arms: robe sleeves to past the elbow, bony forearms, long hands whose fingers keep moving
    arms = []
    for side in (-1, 1):
        sp = (sh[0] + side * (36 if f else 50) * s, sh[1] + 14 * s)
        a = math.sin(ph + (math.pi if side < 0 else 0)) * sw * (f != 0)
        default = (side * 70 * s + (f or 0) * a * 40 * s, -150 * s)
        off = hl if side < 0 else hr
        tgt = (x + off[0] * s, y + off[1] * s) if off is not None else (x + default[0], y + default[1])
        arms.append((side, sp, tgt))
    def draw_arm(side, sp, tgt):
        fl = math.sin(t * 3.3 + side * 1.7) * .08 + math.sin(t * 5.9 + side) * .04
        bony_arm(d, c, sp, tgt, s, bend=-side if not f else -f, curl=curl + fl,
                 sleeve=ROBE if side > 0 or not f else ROBE_D, length=122 * s)
    far = [a_ for a_ in arms if f and a_[0] == -1]
    near = [a_ for a_ in arms if a_ not in far]
    for a_ in far:
        draw_arm(*a_)
    _robe_body(d, c, sh, hip, s, f)
    for a_ in near:
        draw_arm(*a_)
    # neck + head (stooping: forward)
    hx = sh[0] + (f or 0) * (10 + 50 * bend) * s + look * 4 * s
    hy = sh[1] - 60 * s + bend * 40 * s
    _thick(d, c, [(sh[0], sh[1] + 6 * s), (hx, hy + 40 * s)], 18 * s, SK, 4 * s)
    robe_head(d, c, hx, hy, s, look=look if f == 0 else f * .8, smile=smile, tilt=tilt + (f or 0) * 10 * bend, blink=blink, talk=talk)



def _crawl_front(d, c, x, y, t, s, walk, lift, smile, look, tilt, spread=1.0):
    """On hands and knees, low on the carpet, coming straight at us: the white robe hangs off its back and drags on the floor
    behind it, its knees (bare, grey) on the carpet behind its elbows, its long forearms planted with the hands flat on the
    floor and stepping in turn, its bald head hung low between its shoulders and tilted up at us. (x, y) = the floor under
    its chest."""
    ph = t * 4.0
    # the robe's hem dragging on the floor behind it, wider than the body
    poly(d, c, [(x - 110 * s, y - 24 * s), (x + 110 * s, y - 24 * s), (x + 78 * s, y - 90 * s), (x - 78 * s, y - 90 * s)], ROBE_D, w=4 * s)
    # knees on the carpet (further away than the hands), shins going back under the robe
    for side in (-1, 1):
        a = math.sin(ph + (0 if side > 0 else math.pi)) * walk
        kx, ky = x + side * 62 * s, y - 28 * s - max(0.0, a) * 8 * s
        ell(d, c, kx, ky, 16 * s, 11 * s, fill=SK_D, w=3.5 * s)
        _taper(d, c, (kx, ky - 2 * s), (x + side * 40 * s, y - 78 * s), 24 * s, 30 * s, ROBE_D, ow=4 * s)
    # the back, humped under the robe (belt loosened, the robe hanging down at both sides)
    ell(d, c, x, y - 90 * s, 92 * s, 54 * s, fill=ROBE, w=4 * s)
    for u in (-.5, 0, .5):
        line(d, c, [(x + u * 70 * s, y - 118 * s), (x + u * 86 * s, y - 67 * s)], w=2 * s, fill=ROBE_D)
    poly(d, c, [(x - 80 * s, y - 71 * s), (x - 96 * s, y - 31 * s), (x - 70 * s, y - 36 * s), (x - 60 * s, y - 67 * s)], ROBE_D, w=3 * s)
    poly(d, c, [(x + 80 * s, y - 71 * s), (x + 96 * s, y - 31 * s), (x + 70 * s, y - 36 * s), (x + 60 * s, y - 67 * s)], ROBE_D, w=3 * s)
    # arms: robe sleeves from the shoulders, elbows bent out, bony forearms down to hands flat on the floor; one lifts
    # and reaches forward while the other is planted
    hands = []
    for side in (-1, 1):
        a = math.sin(ph + (0 if side < 0 else math.pi)) * walk
        up = max(0.0, a)
        sh = (x + side * 64 * s, y - 90 * s)
        hand = (x + side * (110 + 24 * spread) * s, y + 6 * s - up * 20 * s + a * 16 * s)
        el = (x + side * (128 + 30 * spread) * s, y - 71 * s - up * 14 * s)
        _taper(d, c, sh, el, 38 * s, 32 * s, ROBE, ow=5 * s)
        _taper(d, c, el, hand, 18 * s, 10 * s, SK, ow=4 * s)
        circ(d, c, el[0], el[1], 17 * s, fill=ROBE, w=0)
        hands.append((hand, side, up))
    # head hung low between the shoulders, face tilted up at us
    hx, hy = x + look * 8 * s, y - 73 * s - lift * 40 * s
    _taper(d, c, (x, y - 101 * s), (hx, hy - 12 * s), 26 * s, 22 * s, SK, ow=4 * s)
    robe_head(d, c, hx, hy, s * .9, look=look, smile=smile, tilt=tilt)
    for hand, side, up in hands:  # flat on the floor, long fingers splayed (curling as the hand lifts)
        long_hand(d, c, hand[0], hand[1] - 6 * s, s * 1.0, 90 - side * 30, curl=.05 + .35 * up, spread=1.25)


def _rise(d, c, x, y, t, s, rise, lean, tilt, hand, hand_k, smile, curl, look, blink):
    """Kneeling beside a bed; (x, y) = the point level with the mattress edge under its chest. The head comes up from
    below (rise 0..1) and leans over (lean px)."""
    up = ease(max(0.0, min(1.0, rise)))
    by = y + (1 - up) * 330 * s
    sh = (x + lean * .35 * s, by - 60 * s)
    poly(d, c, [(x - 60 * s, by + 200 * s), (x + 60 * s, by + 200 * s), (sh[0] + 54 * s, sh[1]), (sh[0] - 54 * s, sh[1])], ROBE, w=4 * s)
    line(d, c, [(sh[0] - 14 * s, sh[1] + 2 * s), (x + 8 * s, by + 200 * s)], w=3 * s, fill=ROBE_D)
    hx, hy = sh[0] + lean * .65 * s, sh[1] - 90 * s + abs(lean) * .12 * s
    _thick(d, c, [(sh[0], sh[1] + 6 * s), (hx, hy + 44 * s)], 18 * s, SK, 4 * s)
    # far arm: hand on the mattress edge beside it
    fa = (sh[0] - 52 * s, sh[1] + 14 * s)
    fh = (x - 120 * s, y + 6 * s + (1 - up) * 330 * s)
    el, wr = _limb2(d, c, fa, fh, 110 * s, 110 * s, 18 * s, ROBE_D, bend=-1)
    robe_head(d, c, hx, hy, s, look=look, smile=smile, tilt=tilt, blink=blink)
    long_hand(d, c, wr[0], wr[1], s * 1.1, 80, curl=.15, col=SK_D)
    # near arm: raised, the hand hovering over whatever it reaches for
    na = (sh[0] + 52 * s, sh[1] + 14 * s)
    if hand is not None:
        rest = (x + 110 * s, y + 20 * s + (1 - up) * 330 * s)
        tgt = (lerp(rest[0], x + hand[0] * s, ease(hand_k)), lerp(rest[1], y + hand[1] * s, ease(hand_k)))
    else:
        tgt = (x + 110 * s, y + 20 * s + (1 - up) * 330 * s)
    el, wr = _limb2(d, c, na, tgt, 125 * s, 120 * s, 20 * s, ROBE, bend=1)
    ang = math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0]))
    _thick(d, c, [(el[0] * .3 + wr[0] * .7, el[1] * .3 + wr[1] * .7), wr], 11 * s, SK, 4 * s)
    long_hand(d, c, wr[0], wr[1], s * 1.15, ang, curl=curl, col=SK)


# ------------------------------------------------------------------ the frozen man
def frozen_head(d, c, hx, hy, s, look=0.0, smile=.6, blink=0.0, rot=0.0, talk=0.0):
    def draw(dd):
        _frozen_head(dd, c, hx, hy, s, look, smile, blink, talk)
    if abs(rot) < .5:
        draw(d)
    else:
        from .draw import rotated
        rotated(d, c, hx, hy, rot, draw)


def _frozen_head(d, c, hx, hy, s, look, smile, blink, talk):
    # the hood: fur ruff round the face (crusted with ice), the parka behind
    ell(d, c, hx, hy + 4 * s, 76 * s, 86 * s, fill=PARKA, w=4 * s)
    for i in range(40):
        a = i / 40 * 2 * math.pi
        r = 62 * s
        px_, py_ = hx + math.cos(a) * r, hy + 4 * s + math.sin(a) * r * 1.1
        col = mix(FUR, ICE, .55 if math.sin(a) < -.2 else .15)
        circ(d, c, px_ + math.cos(a) * 6 * s, py_ + math.sin(a) * 6 * s, (9 + 3 * (i % 3)) * s, fill=col if i % 2 else shade(col, .9), w=0)  # soft matted fur
    ry = 56 * s
    ell(d, c, hx, hy + 6 * s, 44 * s, ry, fill=FSK, w=3.5 * s)
    # frostbite: dark blotches on the cheeks and nose, white rime in the brows and lashes
    for sg in (-1, 1):
        glow(d, c, circle=(hx + sg * 24 * s, hy + 22 * s, 9 * s), col=(110, 118, 150), alpha=.6, blur=4 * s)
    ox = look * 8 * s
    ey = hy - 2 * s
    for sx in (-1, 1):
        ex = hx + ox + sx * 18 * s
        glow(d, c, circle=(ex, ey + 2 * s, 14 * s), col=FSK_D, alpha=.8, blur=4 * s)   # sunken
        line(d, c, [(ex - 13 * s, ey - 13 * s), (ex + 13 * s, ey - 13 * s)], w=5 * s, fill=ICE)   # level frosted brow
        if blink > .5:
            line(d, c, [(ex - 11 * s, ey), (ex + 11 * s, ey)], w=3 * s)
            continue
        ell(d, c, ex, ey, 12 * s, 10 * s, fill=(228, 232, 236), w=2.5 * s)   # milky, no pupil: only a faint grey cloud
        glow(d, c, circle=(ex + look * 3 * s, ey + 1 * s, 4 * s), col=(170, 178, 188), alpha=.7, blur=2 * s)
    line(d, c, [(hx + ox, hy + 4 * s), (hx + ox + 2 * s, hy + 20 * s), (hx + ox - 4 * s, hy + 22 * s)], w=2.5 * s, fill=FSK_D)
    # the mouth: slack, a little open, lips cracked and blue; it opens as he talks
    my = hy + 36 * s
    wd = 17 * s
    op = (4 + 20 * talk) * s
    poly(d, c, [(hx + ox - wd, my), (hx + ox, my - 3 * s), (hx + ox + wd, my), (hx + ox + wd * .6, my + op * .8), (hx + ox, my + op), (hx + ox - wd * .6, my + op * .8)],
         (26, 28, 40), w=3.5 * s)
    for i in range(3):
        xx = hx + ox + (-8 + i * 8) * s
        line(d, c, [(xx, my - 2 * s), (xx + 1 * s, my + 2 * s)], w=1.5 * s, fill=(120, 130, 170))
    # rime in the stubble
    for i in range(12):
        a = math.pi * (.2 + .6 * i / 11)
        circ(d, c, hx + math.cos(a) * 36 * s, hy + 6 * s + math.sin(a) * 46 * s, 1.8 * s, fill=ICE, w=0)


def _parka(d, c, sh, hip, s, f=0):
    w1, w2 = (66 * s, 60 * s) if not f else (46 * s, 44 * s)
    poly(d, c, [(sh[0] - w1, sh[1]), (sh[0] + w1, sh[1]), (hip[0] + w2, hip[1] + 40 * s), (hip[0] - w2, hip[1] + 40 * s)], PARKA, w=4 * s)
    line(d, c, [(sh[0], sh[1] + 4 * s), (hip[0], hip[1] + 38 * s)], w=3 * s, fill=PARKA_D)
    for i in range(5):  # quilt lines
        y = lerp(sh[1], hip[1], (i + 1) / 6)
        line(d, c, [(lerp(sh[0], hip[0], (i + 1) / 6) - w1 * .9, y), (lerp(sh[0], hip[0], (i + 1) / 6) + w1 * .9, y)], w=2 * s, fill=PARKA_D)
    # frost crust: a rough white rime along the shoulders and down the front zip, frozen stiff at the hem, little icicles
    def crust(a_, b_, wd):
        n_ = 9
        pts_up, pts_dn = [], []
        for i in range(n_ + 1):
            u = i / n_
            px_, py_ = lerp(a_[0], b_[0], u), lerp(a_[1], b_[1], u)
            j = (_h(i, 61) - .5) * wd * .8
            pts_up.append((px_, py_ - wd * .5 + j))
            pts_dn.append((px_, py_ + wd * .5 + (_h(i, 62) - .5) * wd * .8))
        poly(d, c, pts_up + pts_dn[::-1], mix(PARKA, ICE, .72), w=0)
    crust((sh[0] - w1, sh[1] + 4 * s), (sh[0] + w1, sh[1] + 4 * s), 14 * s)
    crust((hip[0] - w2, hip[1] + 36 * s), (hip[0] + w2, hip[1] + 36 * s), 10 * s)
    for i in range(7):
        xx = hip[0] - w2 + (i + .5) / 7 * 2 * w2
        ln = (10 + 14 * _h(i, 64)) * s
        poly(d, c, [(xx - 3 * s, hip[1] + 40 * s), (xx + 3 * s, hip[1] + 40 * s), (xx, hip[1] + 40 * s + ln)], ICE, w=1.2 * s)
    line(d, c, [(sh[0], sh[1] + 6 * s), (hip[0], hip[1] + 36 * s)], w=5 * s, fill=mix(PARKA, ICE, .5))


def frozen(d, c, x, y, t=0.0, s=1.0, mode="stand", face=0, walk=0.0, bend=0.0, look=0.0, smile=.6, hl=None, hr=None, fold=0.0,
           blink=0.0, talk=0.0, **_):
    if mode == "fold":
        return _fold(d, c, x, y, t, s, fold, smile, blink, look)
    f = face
    ph = t * 3.6
    hip = (x, y - 210 * s)
    st = bend * 90 * s
    sh = (x + (f or 0) * st * .6, y - 400 * s + st * .7)
    for side in (-1, 1):
        a = math.sin(ph + (0 if side < 0 else math.pi)) * walk
        ff = f or 0
        fx_ = x + side * 18 * s + ff * a * 56 * s
        lift_ = max(0.0, -math.cos(ph + (0 if side < 0 else math.pi))) * 16 * s * walk
        foot = (fx_, y - 8 * s - lift_)
        top = (x + side * 18 * s, hip[1] + 10 * s)
        km = _ik(top, foot, 104 * s, 104 * s, -ff) if ff else ((top[0] + foot[0]) / 2 + side * 2 * s, (top[1] + foot[1]) / 2)
        _thick(d, c, [top, km, (foot[0], foot[1] - 20 * s)], 24 * s, mix(JEANS, ICE, .25), 4 * s)
        # bare frozen foot, long grey toes
        col = FSK if side > 0 else FSK_D
        if ff:
            poly(d, c, [(foot[0] - ff * 14 * s, foot[1] - 18 * s), (foot[0] + ff * 10 * s, foot[1] - 18 * s), (foot[0] + ff * 52 * s, foot[1] - 2 * s), (foot[0] + ff * 50 * s, foot[1] + 6 * s), (foot[0] - ff * 16 * s, foot[1] + 6 * s)], col, w=3 * s)
        else:
            poly(d, c, [(foot[0] - 16 * s, foot[1] - 20 * s), (foot[0] + 16 * s, foot[1] - 20 * s), (foot[0] + 20 * s, foot[1] + 6 * s), (foot[0] - 20 * s, foot[1] + 6 * s)], col, w=3 * s)
            for j in range(5):
                circ(d, c, foot[0] - 14 * s + j * 7 * s, foot[1] + 6 * s, 4 * s, fill=col, w=1.5 * s)
    _parka(d, c, sh, hip, s, f)
    hands = []
    for side in (-1, 1):
        sp = (sh[0] + side * (40 if f else 60) * s, sh[1] + 20 * s)
        a = math.sin(ph + (math.pi if side < 0 else 0)) * walk * (f != 0)
        off = hl if side < 0 else hr
        tgt = (x + off[0] * s, y + off[1] * s) if off is not None else (x + side * 74 * s + (f or 0) * a * 36 * s, y - 140 * s)
        el, wr = _limb2(d, c, sp, tgt, 110 * s, 105 * s, 26 * s, PARKA if side > 0 or not f else PARKA_D, bend=-side)
        hands.append((el, wr))
    hx = sh[0] + (f or 0) * (14 + 40 * bend) * s + look * 4 * s
    hy = sh[1] - 66 * s + bend * 36 * s
    frozen_head(d, c, hx, hy, s, look=look if not f else f * .7, smile=smile, blink=blink, talk=talk)
    for el, wr in hands:
        ang = math.degrees(math.atan2(wr[1] - el[1], wr[0] - el[0]))
        long_hand(d, c, wr[0], wr[1], s * .95, ang, curl=.35, col=FSK, length=.85)


def _fold(d, c, x, y, t, s, fold, smile, blink, look):
    """It folds in half at the hips: the upper body swings down in front of its legs until its head hangs upside down at the
    floor, right in front of its toes (towards us), its arms hanging down on both sides of the head, hands flat on the carpet."""
    k = ease(max(0.0, min(1.0, fold)))
    hip = (x, y - 210 * s)
    # legs straight (locked knees), bare feet towards us
    for side in (-1, 1):
        foot = (x + side * 20 * s, y - 8 * s)
        _thick(d, c, [(x + side * 18 * s, hip[1] + 10 * s), (foot[0], foot[1] - 20 * s)], 24 * s, mix(JEANS, ICE, .25), 4 * s)
        col = FSK if side > 0 else FSK_D
        poly(d, c, [(foot[0] - 16 * s, foot[1] - 20 * s), (foot[0] + 16 * s, foot[1] - 20 * s), (foot[0] + 22 * s, foot[1] + 8 * s), (foot[0] - 22 * s, foot[1] + 8 * s)], col, w=3 * s)
        for j in range(5):
            circ(d, c, foot[0] - 15 * s + j * 7.5 * s, foot[1] + 8 * s, 4.5 * s, fill=col, w=1.5 * s)
    # the torso: from the hips it goes up (k 0), then comes down over the front (seen end-on it shortens and drops)
    a = math.pi * k                                    # 0 = upright, pi = hanging straight down in front
    L_ = 190 * s
    top = (x, hip[1] - math.cos(a) * L_)               # shoulders: up at k 0, down near the floor at k 1
    top = (top[0], min(top[1], y + 60 * s * k))
    sc = 1.0 + .55 * k                                  # coming towards the lens: bigger
    wdt = 66 * s * sc
    poly(d, c, [(hip[0] - 56 * s, hip[1] + 30 * s), (hip[0] + 56 * s, hip[1] + 30 * s), (top[0] + wdt, top[1]), (top[0] - wdt, top[1])], PARKA, w=4 * s)
    # arms hanging down past the head, hands flat on the floor
    hy_floor = y + 70 * s * k
    for side in (-1, 1):
        sp = (top[0] + side * wdt * .8, top[1])
        hand = (x + side * 120 * s * sc, lerp(top[1] + 180 * s, hy_floor + 40 * s, k))
        _thick(d, c, [sp, hand], 24 * s * sc, PARKA_D, 4 * s)
        long_hand(d, c, hand[0], hand[1], s * .95 * sc, 90 - side * 20, curl=.1, col=FSK, length=.85)
    # the head: upside down below the shoulders once folded
    hx = x + look * 4 * s
    hy = top[1] + (math.cos(a) * -70 + 70 * k) * s * sc if k > .5 else top[1] - 66 * s
    hy = top[1] + lerp(-66, 96, k) * s * sc
    frozen_head(d, c, hx, hy, s * sc, look=look, smile=smile, blink=blink, rot=180 * k)


# ------------------------------------------------------------------ parts
def _taper(d, c, a, b, w0, w1, col, ow=4.0):
    """A limb segment that thins from w0 at a to w1 at b (outline first, then fill)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    L = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / L, dx / L
    def quad(e):
        return [(a[0] + nx * (w0 / 2 + e), a[1] + ny * (w0 / 2 + e)), (b[0] + nx * (w1 / 2 + e), b[1] + ny * (w1 / 2 + e)),
                (b[0] - nx * (w1 / 2 + e), b[1] - ny * (w1 / 2 + e)), (a[0] - nx * (w0 / 2 + e), a[1] - ny * (w0 / 2 + e))]
    if ow:
        poly(d, c, quad(ow / 2), OUT, w=0)
        circ(d, c, a[0], a[1], w0 / 2 + ow / 2, fill=OUT, w=0)
        circ(d, c, b[0], b[1], w1 / 2 + ow / 2, fill=OUT, w=0)
    poly(d, c, quad(0), col, w=0)
    circ(d, c, a[0], a[1], w0 / 2, fill=col, w=0)
    circ(d, c, b[0], b[1], w1 / 2, fill=col, w=0)


def bony_arm(d, c, sh, hand, s, bend=1, col=SK, sleeve=ROBE, cuff=ROBE_D, reach=None, curl=.3, hand_ang=None, hand_s=1.15,
             length=None, spread=1.0):
    """The robe thing's long arm from its shoulder to a hand: the bathrobe sleeve over the upper arm ending in a wide
    turned-back cuff past the elbow, a bony forearm thinning to the wrist (elbow knob, wrist bone), and one solid long hand.
    Segment lengths grow with the distance so the elbow always shows a bend. Returns the wrist point."""
    dist = math.hypot(hand[0] - sh[0], hand[1] - sh[1])
    L = max(125 * s, .62 * dist) if length is None else length
    el = _ik(sh, hand, L, L, bend)
    # forearm first (the sleeve's cuff covers where it begins)
    wr = (hand[0] - (hand[0] - el[0]) * 18 * s / max(1.0, L), hand[1] - (hand[1] - el[1]) * 18 * s / max(1.0, L))
    _taper(d, c, el, wr, 17 * s, 9 * s, col, ow=4.5 * s)
    circ(d, c, el[0], el[1], 10 * s, fill=col, w=0)
    # sleeve over the upper arm, a little past the elbow, wide cuff
    ux, uy = (el[0] - sh[0]) / max(1.0, L), (el[1] - sh[1]) / max(1.0, L)
    fx, fy = (wr[0] - el[0]) / max(1.0, L), (wr[1] - el[1]) / max(1.0, L)
    cuffp = (el[0] + fx * 34 * s, el[1] + fy * 34 * s)
    _taper(d, c, sh, el, 32 * s, 27 * s, sleeve, ow=5 * s)
    _taper(d, c, el, cuffp, 29 * s, 33 * s, sleeve, ow=5 * s)
    line(d, c, [(el[0] + fx * 10 * s - fy * 15 * s, el[1] + fy * 10 * s + fx * 15 * s), (el[0] + fx * 10 * s + fy * 15 * s, el[1] + fy * 10 * s - fx * 15 * s)], w=2 * s, fill=cuff)
    line(d, c, [(sh[0] + ux * L * .3 - uy * 6 * s, sh[1] + uy * L * .3 + ux * 6 * s), (el[0] - ux * 20 * s + uy * 8 * s, el[1] - uy * 20 * s - ux * 8 * s)],
         w=2 * s, fill=ROBE_D)   # a fold along the sleeve
    # wrist bone
    circ(d, c, wr[0] - fy * 4 * s, wr[1] + fx * 4 * s, 5 * s, fill=shade(col, .92), w=0)
    a = math.degrees(math.atan2(wr[1] - cuffp[1], wr[0] - cuffp[0])) if hand_ang is None else hand_ang
    long_hand(d, c, wr[0], wr[1], s * hand_s, a, curl=curl, col=col, spread=spread)
    return wr


def lhand(d, c, x, y, t=0.0, s=1.0, ax=None, ay=None, ang=None, curl=.2, knock=(), col=None, sleeve=True, bend=1, **_):
    """The robe thing's arm from its shoulder at (ax, ay) (usually just outside the picture) to the hand at (x, y),
    with a bent elbow. knock = shot-local times: the knuckles jolt forward."""
    lt = _lt()
    j = 0.0
    for at in knock or ():
        u = lt - at
        if 0 <= u < .18:
            j = max(j, math.sin(u / .18 * math.pi))
    ax = x - 400 if ax is None else ax
    ay = y + 300 if ay is None else ay
    dx, dy = x - ax, y - ay
    L = math.hypot(dx, dy) or 1.0
    x, y = x + dx / L * 14 * j * s, y + dy / L * 14 * j * s
    fl = math.sin(t * 3.1) * .06 + math.sin(t * 5.3) * .04     # the long fingers never stop moving
    bony_arm(d, c, (ax, ay), (x, y), s, bend=bend, col=col or SK, curl=curl + fl, hand_ang=ang)


def holding_hand(d, c, rect_, sg, s, gy, tint=1.0):
    """One of Nico's hands holding a flat thing (phone, sheet of paper) by its side edge, first person.
    rect_ = (x0, y0, x1, y1) of the thing; sg -1 = left hand (left edge), +1 = right hand; gy = height of the grip.
    The palm and the sleeve are behind the thing (only what sticks out past its edge shows), three fingertips curl over
    the edge, the thumb lies on the front pointing up and inwards. One consistent skin colour, outlined once."""
    x0, y0, x1, y1 = rect_
    ex = x1 if sg > 0 else x0
    skin = tuple(int(v * tint) for v in ch.SKIN)
    top = tuple(int(v * tint) for v in ch.NICO["top"])
    topd = tuple(int(v * tint) for v in ch.NICO["top_d"])
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    # sleeve from the bottom of the picture up to the wrist, behind the thing's edge
    wr = (ex + sg * 40 * s, gy + 120 * s)
    limb(ld, c, (ex + sg * 260 * s, H + 240), wr, 118 * s, top)
    line(ld, c, [(wr[0] + sg * 70 * s, wr[1] + 120 * s), (wr[0] - sg * 30 * s, wr[1] + 96 * s)], w=6 * s, fill=topd)
    # palm
    ell(ld, c, ex + sg * 10 * s, gy + 40 * s, 62 * s, 80 * s, fill=skin, w=4 * s)
    # cut away what is behind the thing
    X0, Y0 = c.p(x0, y0)
    X1, Y1 = c.p(x1, y1)
    ImageDraw.Draw(layer).rectangle([X0, Y0, X1, Y1], fill=(0, 0, 0, 0))
    img.paste(layer, (0, 0), layer)
    # in front of the thing: three fingertips curling over its edge and the thumb lying on it, one silhouette
    base = (ex + sg * 6 * s, gy + 70 * s)
    tip = (ex - sg * 70 * s, gy + 10 * s)
    fingers = [((ex + sg * 34 * s, gy - 40 * s + j * 36 * s), (ex - sg * 12 * s, gy - 46 * s + j * 36 * s)) for j in range(3)]
    for a_, b_ in fingers:
        line(d, c, [a_, b_], w=34 * s, fill=OUT)
    line(d, c, [base, tip], w=40 * s, fill=OUT)
    # fill pass (no seams between them), including the bit of palm they grow from
    X0c, X1c = (x1, x1 + 80 * s) if sg > 0 else (x0 - 80 * s, x0)
    for a_, b_ in fingers:
        line(d, c, [a_, b_], w=26 * s, fill=skin)
    line(d, c, [base, tip], w=32 * s, fill=skin)
    for a_, b_ in fingers[1:]:  # the creases between the fingers
        line(d, c, [(b_[0] + sg * 10 * s, b_[1] - 17 * s), (b_[0] + sg * 24 * s, b_[1] - 17 * s)], w=2 * s, fill=(150, 150, 156))
    ell(d, c, tip[0] + sg * 4 * s, tip[1] + 3 * s, 10 * s, 8 * s, fill=(236, 230, 228), w=1.5 * s)   # the thumbnail


def pov_hands_flat(d, c, x=360, y=700, t=0.0, s=1.0, rec=None, **_):
    """First person looking down at the phone lying flat on the carpet: his two hands hold its bottom end - the sleeves come
    up from the bottom of the picture, the palms lie on the carpet just below the phone and the fingertips press on its
    bottom bezel near the corners (nothing over the screen)."""
    yb = y + 256 * s                       # bottom edge of the phone
    if rec:  # the camera app's own big REC badge and clock across the top of the screen
        from . import props
        rrect(d, c, x - 112 * s, y - 234 * s, x + 112 * s, y - 196 * s, 10 * s, fill=(10, 10, 14), w=0)
        if (t % 1.0) < .6:
            circ(d, c, x - 92 * s, y - 215 * s, 9 * s, fill=(255, 50, 40), w=0)
        props.fit_text(d, c, "REC", x - 78 * s, y - 230 * s, x - 20 * s, y - 200 * s, color=(255, 255, 255), max_px=26 * s)
        props.fit_text(d, c, rec, x - 10 * s, y - 230 * s, x + 104 * s, y - 200 * s, color=(255, 255, 255), max_px=24 * s)
    for sg in (-1, 1):
        hx = x + sg * 92 * s
        _taper(d, c, (x + sg * 300 * s, H + 260), (hx + sg * 20 * s, yb + 150 * s), 190 * s, 110 * s, ch.NICO["top"], ow=6 * s)
        line(d, c, [(hx + sg * 10 * s, yb + 190 * s), (hx + sg * 100 * s, yb + 260 * s)], w=4 * s, fill=ch.NICO["top_d"])
        # palm (back of the hand up), then four fingers reaching up onto the bezel, one outlined silhouette
        palm = [(hx - 46 * s, yb + 30 * s), (hx + 46 * s, yb + 30 * s), (hx + 52 * s, yb + 120 * s), (hx - 52 * s, yb + 120 * s)]
        fingers = [((hx + (-33 + j * 22) * s, yb + 40 * s), (hx + (-33 + j * 22) * s + sg * 2 * s, yb - (16 + 5 * (j in (1, 2))) * s)) for j in range(4)]  # tips on the bottom bezel
        thumb = ((hx - sg * 44 * s, yb + 90 * s), (hx - sg * 66 * s, yb + 44 * s))
        poly(d, c, palm, OUT, w=9 * s)
        for a_, b_ in fingers + [thumb]:
            line(d, c, [a_, b_], w=30 * s, fill=OUT)
        poly(d, c, palm, ch.SKIN, w=0)
        for a_, b_ in fingers + [thumb]:
            line(d, c, [a_, b_], w=22 * s, fill=ch.SKIN)
        for a_, b_ in fingers:
            ell(d, c, b_[0], b_[1] + 2 * s, 6 * s, 5 * s, fill=(236, 230, 228), w=1.2 * s)   # nails
        _taper(d, c, (hx + sg * 14 * s, yb + 200 * s), (hx, yb + 110 * s), 110 * s, 96 * s, ch.NICO["top"], ow=5 * s)


def pov_hands(d, c, x=360, y=700, t=0.0, s=1.0, shake=1.0, **_):
    """Both of Nico's hands holding the phone up in front of him (the phone itself is drawn by the set's phone_pov)."""
    rect_ = (x - 132 * s, y - 256 * s, x + 132 * s, y + 256 * s)
    for sg in (-1, 1):
        holding_hand(d, c, rect_, sg, s, y + 175 * s)


def robe_over(d, c, x, y, t=0.0, s=1.0, rot=0.0, ax=-200, ay=None, smile=1.0, blink=0.0, talk=0.0, look=0.0, hand_xy=None,
              hfx=None, hfy=None, hand_k=1.0, curl=.3, hs=1.0, bend=1, hang=None, breath=0.0, smile_=None, **_):
    """Seen from above (or from below): its head leaning in over someone, the long neck and the robe's shoulders going off
    the picture towards (ax, ay). Its near arm starts at its own shoulder beside the neck and reaches, elbow bent, to
    hand_xy (fingers over his eyes); hand_k 0 = resting at the shoulder, 1 = there."""
    ay = y if ay is None else ay
    dx, dy = x - ax, y - ay
    L = math.hypot(dx, dy) or 1.0
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    # the robe's shoulders: rounded, running off the picture towards (ax, ay), the shawl collar open round the neck
    base = (x - ux * 150 * s, y - uy * 150 * s)
    far = (ax - ux * 200, ay - uy * 200)
    def P(a_, b_):  # a_ along the body (0 = base, 1 = far), b_ across (-1..1)
        m = (lerp(base[0], far[0], a_), lerp(base[1], far[1], a_))
        wdt = lerp(105 * s, 160 * s, min(1.0, a_ * 2.5))
        return (m[0] + nx * wdt * b_, m[1] + ny * wdt * b_)
    outline = [P(0, -.55), P(.02, -.85), P(.1, -1.0), P(1, -1.0), P(1, 1.0), P(.1, 1.0), P(.02, .85), P(0, .55)]
    poly(d, c, outline, ROBE, w=4 * s)
    for b_ in (-.6, .62):  # sleeve seams / folds
        line(d, c, [P(.12, b_), P(1, b_ * 1.05)], w=2.5 * s, fill=ROBE_D)
    # grey chest in the V between the lapels, the lapels themselves
    poly(d, c, [P(0, -.28), P(0, .28), P(.55, .02)], SK_D, w=2.5 * s)
    for sg in (-1, 1):
        poly(d, c, [P(0, sg * .28), P(0, sg * .5), P(.6, sg * .1), P(.55, sg * -.02)], shade(ROBE, .93 if sg > 0 else .88), w=2.5 * s)
    _taper(d, c, (base[0] + ux * 20 * s, base[1] + uy * 20 * s), (x - ux * 40 * s, y - uy * 40 * s), 34 * s, 26 * s, SK, ow=5 * s)
    robe_head(d, c, x, y, s, look=look, smile=smile, tilt=rot, blink=blink, talk=talk)
    if breath > 0:  # a slow cold breath out of its mouth, drifting the way it faces (bx, by = towards his face)
        lt = _lt()
        ph = (lt % 2.2) / 2.2
        k = (.55 + .45 * math.sin(ph * math.pi)) * breath
        ra = math.radians(rot)
        mx, my = x - math.sin(ra) * 40 * s, y + math.cos(ra) * 40 * s     # the mouth, turned with the head
        dx_, dy_ = -math.sin(ra), math.cos(ra)                              # straight out of the mouth (towards his face)
        for j in range(5):
            u = ph * .8 + j * .12
            r = (10 + 28 * u) * s
            glow(d, c, circle=(mx + dx_ * u * 150 * s, my + dy_ * u * 150 * s, r), col=(236, 242, 252), alpha=.55 * k * (1 - u * .7), blur=r * .5)
    if hand_xy is not None:
        sg = 1 if (hand_xy[0] - x) * nx + (hand_xy[1] - y) * ny > 0 else -1
        sh = (base[0] + nx * 95 * s * sg, base[1] + ny * 95 * s * sg)
        rest = (sh[0] + ux * 90 * s + nx * 60 * s * sg, sh[1] + uy * 90 * s + ny * 60 * s * sg)
        k = ease(max(0.0, min(1.0, hand_k)))
        tgt = (lerp(rest[0], hand_xy[0], k), lerp(rest[1], hand_xy[1], k))
        fl = math.sin(t * 3.1) * .06 + math.sin(t * 5.3) * .04
        bony_arm(d, c, sh, tgt, s * hs, bend=bend * sg, curl=curl + fl, hand_ang=hang)


def robe_face_pov(d, c, t, k=1.0, smile=1.0, talk=0.0, tilt=22.0, look=.5, grab=0.0, **_):
    """From the pillow: its head leans in over him from the left, its neck and robe going off the bottom-left corner.
    grab 0..1: its near arm comes up from its own shoulder and its long hand grips the left edge of the lens."""
    u = ease(k)
    hx, hy = lerp(-260, 185, u), lerp(760, 580, u)
    g = ease(max(0.0, min(1.0, grab)))
    robe_over(d, c, hx, hy, t, s=3.0, rot=tilt, ax=-120, ay=H + 260, smile=smile, talk=talk, look=look,
              smile_=None)
    if g > 0:  # its arm from its own shoulder at the bottom-left, up along the edge, the hand curling over the top-left corner
        fl = math.sin(t * 4.0) * .05
        bony_arm(d, c, (-40, 1060), (lerp(-80, 70, g), lerp(1160, 240, g)), 2.3, bend=-1, curl=.2 + .5 * g + fl, hand_ang=lerp(-80, -60, g), hand_s=1.25, length=470)


def frozen_face_pov(d, c, t, k=1.0, smile=.8, talk=0.0, tilt=-20.0, look=-.5, grab=0.0, **_):
    """... and the frozen man from the right, his parka going off the bottom-right corner; grab: his arm comes up from his
    shoulder and his grey hand grips the right edge."""
    u = ease(k)
    hx, hy = lerp(1000, 548, u), lerp(820, 730, u)
    s = 2.7
    poly(d, c, [(hx - 150, hy + 120), (hx + 170, hy + 60), (W + 300, H + 200), (hx - 60, H + 300)], PARKA, w=8)
    line(d, c, [(hx + 10, hy + 160), (hx + 160, H + 100)], w=4, fill=PARKA_D)
    frozen_head(d, c, hx, hy, s, look=look, smile=smile, rot=tilt, talk=talk)
    g = ease(max(0.0, min(1.0, grab)))
    if g > 0:  # his arm from his shoulder at the bottom-right, up along the edge, the grey hand curling over the top-right corner
        fl = math.sin(t * 4.3) * .05
        bony_arm(d, c, (W + 40, 1100), (lerp(W + 80, W - 95, g), lerp(1200, 250, g)), 2.3, bend=1, col=FSK, sleeve=PARKA, cuff=PARKA_D,
                 curl=.2 + .5 * g + fl, hand_ang=lerp(-100, -128, g), hand_s=1.25, length=470)


def lens_frost(d, c, k, t):
    """Frost growing over the lens from the edges: a white haze with fine crystals in it."""
    for side in range(4):
        for j in range(3):
            dep = (60 + 90 * j) * k
            if side == 0:
                pts = [(-60, -60), (W + 60, -60), (W + 60, dep), (-60, dep * .7)]
            elif side == 1:
                pts = [(-60, H + 60), (W + 60, H + 60), (W + 60, H - dep * .8), (-60, H - dep)]
            elif side == 2:
                pts = [(-60, -60), (dep, -60), (dep * .8, H + 60), (-60, H + 60)]
            else:
                pts = [(W + 60, -60), (W - dep * .8, -60), (W - dep, H + 60), (W + 60, H + 60)]
            glow(d, c, pts, col=(226, 238, 252), alpha=.1, blur=40)
    for i in range(int(260 * k)):
        side = i % 4
        u = _h(i, 81)
        dd_ = (10 + 150 * _h(i, 82) ** 2) * k
        x, y = ((u * W, dd_) if side == 0 else (u * W, H - dd_) if side == 1 else (dd_, u * H) if side == 2 else (W - dd_, u * H))
        r = 3 + 5 * _h(i, 83)
        for j in range(3):
            a = j * math.pi / 3 + _h(i, 84) * 3
            line(d, c, [(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)], w=1.5, fill=(240, 248, 255), round_caps=False)


def pov_grab(d, c, k, t):
    """Both of them grab the lens: from the left edge the robe thing's long pale hand, from the right edge the frozen man's
    grey hand. The wrists stay outside the picture; the long bony fingers curl in over the top corners, the thumbs press
    on the glass below them. The faces in the middle stay clear."""
    for side in (-1, 1):
        u = ease(max(0.0, min(1.0, k * 1.35 - (.35 if side > 0 else 0))))
        if u <= 0:
            continue
        col = SK if side < 0 else FSK
        slv = ROBE if side < 0 else PARKA
        cf = ROBE_D if side < 0 else PARKA_D
        ex = -10 if side < 0 else W + 10                 # wrist right at the side edge
        wy = 60 if side < 0 else 100
        wx = lerp(ex + side * 260, ex, u)
        sh = (ex + side * 520, wy + 420)                 # its shoulder far outside, lower down
        s_ = 2.0
        fl = math.sin(t * 4.0 + side) * .05
        # the arm reaches up to the corner from outside the picture (only the wrist and hand come in)
        bony_arm(d, c, sh, (wx - side * 20 * s_, wy), s_, bend=-side, col=col, sleeve=slv, cuff=cf,
                 curl=.3 + .3 * u + fl, hand_ang=(0 if side < 0 else 180) - side * 20, hand_s=1.75, length=360)


ACTORS = {"pov_hands_flat": pov_hands_flat, "robe_over": robe_over, "robe": robe, "frozen": frozen, "lhand": lhand, "pov_hands": pov_hands}
