"""'Year in Review' (ep033): Nico's bedroom on New Year's Eve, and the phone's 2026 Recap.

Set `recroom` (one 3D world, metres, y up): the bedroom x -1.8 .. 1.8, z 0 .. 4.2, ceiling 2.45. Bed against the right
wall (x .55 .. 1.78, z 2.05 .. 4.18, mattress top .52, pillow at the back), the night window over the bed head (back wall,
x .45 .. 1.65, y 1.05 .. 2.0), the attic hatch in the ceiling over the bed (x .8 .. 1.5, z 2.6 .. 3.3) with its pull cord,
desk + lamp + chair on the left wall, dresser at the front right, the bedroom door in the left wall (z .5 .. 1.4) open onto
the dark hall (x -3.1 .. -1.8). The camera can be in the room or in the hall (looking in through the door).
kw: ex ey ez / tx ty tz (or pitch, yaw) / F; sleeper = {"mode": "sleep" | "sit", "eyes", "look", "blanket": colour index,
"turn" (sit: 0 = looking at his phone .. 1 = looking back over his shoulder at the window), "phone" (sit: the lit phone)};
phone = {"x", "y", "z", "k"} (a phone screen's light), flash = {"x", "y", "z", "k"} (a camera flash), cord (how much the hatch
cord swings), fw = 0..1 (a distant firework colouring the window), refl = [world actors] drawn faintly in the window glass
(give them the mirrored z: 8.4 - z), lamp 0..1 (desk lamp), dark (0..1 extra darkness), hallglow (the hall's faint light).
Set `recap`: Nico's phone held in both hands showing the 2026 Recap (slide = {"kind": "title" | "stat" | "time" | "grid" |
"photo" | "notif", ...}); photos are real renders of the room (PHOTOS) or the drawn close-up of the thumb ("thumb").
"""
import math, json
from PIL import Image, ImageDraw, ImageFilter
from .draw import OUT, W, H, Cam, rect, rrect, poly, circ, ell, line, shade, mix, glow, lerp, ease
from .proj import Proj
from .sets_xray import Lamps, _grid, _q, _box, _look
from . import props
from . import characters as ch

CEIL = 2.45
RX0, RX1, RZ1 = -1.8, 1.8, 4.2
HX0 = -3.1
DOORZ = (.5, 1.4)
BED = (.55, 1.78, 2.05, 4.18)
WIN = (.45, 1.65, 1.05, 2.0)
HATCH = (.8, 1.5, 2.6, 3.3)
WALL = (92, 104, 140)
FLOORC = (110, 82, 62)
BLANKETS = [(60, 110, 170), (170, 70, 60), (90, 140, 90), (200, 180, 110), (120, 90, 150), (70, 70, 80)]


def _h(i, k=0):
    return (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0


def rcam(kw):
    e = (kw.get("ex", 0.0), kw.get("ey", 1.5), kw.get("ez", 0.5))
    pitch, yaw = _look(e, (kw.get("tx", 0.8), kw.get("ty", .8), kw.get("tz", 3.5)))
    return Proj(e, pitch=kw.get("pitch", pitch), yaw=kw.get("yaw", yaw), F=kw.get("F", 520))


def lights(kw):
    dk = kw.get("dark", 0.0)
    amb = (.17 * (1 - dk), .19 * (1 - dk), .3 * (1 - dk))
    L = [(1.05, 1.5, 4.0, .25 * (1 - dk), (.6, .7, 1.0), 2.0)]  # moonlight through the window
    ph = kw.get("phone")
    if ph and ph.get("k", 0) > 0:
        L.append((ph["x"], ph["y"], ph["z"], .9 * ph["k"], (.75, .9, 1.25), .7))
    fl = kw.get("flash")
    if fl and fl.get("k", 0) > 0:
        L.append((fl["x"], fl["y"], fl["z"], 2.4 * fl["k"], (1.25, 1.22, 1.15), 1.6))
        amb = tuple(a * (1 - .7 * fl["k"]) for a in amb)
    if kw.get("lamp", 0) > 0:
        L.append((-1.45, 1.1, 3.3, .7 * kw["lamp"], (1.2, .95, .65), 1.6))
    fw = kw.get("fw", 0.0)
    if fw > 0:
        L.append((1.05, 1.5, 4.6, .3 * fw, (1.2, .5, .7), 2.0))
    if kw.get("hallglow", 0) > 0:
        L.append((-2.5, 1.0, 1.0, .25 * kw["hallglow"], (.7, .8, 1.1), 1.0))
    return Lamps(amb, L)


def actor_light(kw):
    L = lights(kw)
    return lambda x, y, z: L.mul(x, y, z)


# ------------------------------------------------------------------ the room
def _window_view(P, d, c, L, kw, t):
    x0, x1, y0, y1 = WIN
    z = RZ1
    q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    fw = kw.get("fw", 0.0)
    sky = mix((14, 18, 40), (90, 40, 80), fw * .6)
    P.quad(d, c, q, sky, w=0)
    # roofs of the houses behind, a few lit windows, distant snow on them
    pts = [(x0, y0 + .32, z), (x0 + .3, y0 + .45, z), (x0 + .55, y0 + .3, z), (x0 + .8, y0 + .5, z), (x1, y0 + .36, z), (x1, y0, z), (x0, y0, z)]
    P.quad(d, c, pts, (12, 12, 20), w=0)
    for i in range(5):
        wx = x0 + .1 + i * .24
        P.quad(d, c, [(wx, y0 + .12, z), (wx + .05, y0 + .12, z), (wx + .05, y0 + .18, z), (wx, y0 + .18, z)],
               (200, 160, 90) if _h(i, 3) > .4 else (30, 30, 40), w=0)
    if fw > 0:  # a firework far over the town
        cx, cy = P.p(x0 + .78, y1 - .32, z)
        r = P.F * .22 / max(.3, P.depth(x0 + .78, y1 - .3, z)) * (.6 + .4 * fw)
        for k in range(14):
            a = k * math.pi / 7
            line(d, c, [(cx + math.cos(a) * r * .2, cy + math.sin(a) * r * .2), (cx + math.cos(a) * r, cy + math.sin(a) * r)],
                 w=max(1, r * .04), fill=mix(sky, (255, 120, 170), fw))
        glow(d, c, circle=(cx, cy, r * 1.4), col=(255, 140, 180), alpha=.25 * fw, blur=r * .4)
    # the glass: dark and reflective (a faint sheen); things in the room show in it
    glow(d, c, [P.p(x0 + .1, y1 - .05, z), P.p(x0 + .35, y1 - .05, z), P.p(x0 + .2, y0 + .05, z), P.p(x0 - .02, y0 + .05, z)],
         col=(180, 190, 230), alpha=.06)
    refl = kw.get("refl") or []
    if refl:
        _reflections(P, d, c, kw, t, refl, q)
    fc = L.tone((220, 220, 226), (x0 + x1) / 2, y0, z)
    for a, b in (((x0, y0), (x1, y0)), ((x0, y1), (x1, y1)), ((x0, y0), (x0, y1)), ((x1, y0), (x1, y1)), (((x0 + x1) / 2, y0), ((x0 + x1) / 2, y1))):
        P.seg(d, c, (a[0], a[1], z - .01), (b[0], b[1], z - .01), w=max(1.5, P.F * .04 / max(.3, P.depth(a[0], a[1], z))), fill=fc)
    P.box(d, c, x0 - .08, y0 - .05, z - .14, x1 + .08, y0, z, L.tone((220, 220, 226), (x0 + x1) / 2, y0, z), w=1)


def _reflections(P, d, c, kw, t, refl, quad):
    """People in the room seen faintly in the black glass (drawn mirrored behind it, clipped to the pane)."""
    from . import scene
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    for a in refl:
        b, pos = scene.world_actor(dict(a), P, scene.CUR.get("p", .5))
        if b is None:
            continue
        b.pop("_resolved", None)
        k = b.pop("alpha", .42)
        scene.draw_actor(ld, c, dict(b), t, scene.CUR.get("p", .5))
    m = Image.new("L", img.size, 0)
    sp = P._clip(quad)
    if len(sp) >= 3:
        ImageDraw.Draw(m).polygon([c.p(*q) for q in sp], fill=255)
    al = layer.split()[3]
    from PIL import ImageChops
    al = ImageChops.multiply(al, m).point(lambda v: int(v * .62))
    rgb = layer.convert("RGB")
    rgb = Image.blend(rgb, Image.new("RGB", rgb.size, (40, 50, 90)), .12)
    img.paste(rgb, (0, 0), al)


def _bed(P, d, c, L, kw, t):
    x0, x1, z0, z1 = BED
    sl = kw.get("sleeper") or {}
    bc = BLANKETS[int(sl.get("blanket", 0)) % len(BLANKETS)]
    _box(P, d, c, L, x0, 0, z0, x1, .3, z1, (120, 86, 60), w=1.4)               # frame
    _box(P, d, c, L, x0 + .02, .3, z0 + .02, x1 - .02, .5, z1 - .02, (226, 226, 232), w=1.2)  # mattress
    _box(P, d, c, L, x0, 0, z1 - .06, x1, 1.0, z1, (110, 78, 54), w=1.4)       # headboard
    # pillow
    P.box(d, c, x0 + .12, .5, z1 - .5, x1 - .12, .64, z1 - .12, L.tone((236, 236, 240), (x0 + x1) / 2, .6, z1 - .3), w=1.2)
    mode = sl.get("mode", "sleep")
    hx, hz = (x0 + x1) / 2, z1 - .32
    if mode in ("sit", "pov"):  # pov: the camera is his eyes (only the blanket over his legs)
        if mode == "sit":
            _sitter(P, d, c, L, kw, t)
        prof = [(z1 - .62, .62), (z1 - .9, .74), (z1 - 1.5, .72), (z0 + .5, .66), (z0 + .05, .56)]
        _blanket(P, d, c, L, bc, x0, x1, prof)
        return
    if mode == "sleep":
        _head_on_pillow(P, d, c, L, hx, .74, hz + .02, sl, t)
        top = .5 + .2
        # the blanket over him: a soft mound from his shoulders to the foot of the bed
        prof = [(z1 - .6, .58), (z1 - .85, top), (z1 - 1.2, top - .03), (z0 + .5, top - .06), (z0 + .05, .56)]
        _blanket(P, d, c, L, bc, x0, x1, prof)
    elif mode == "none":  # he is out of bed: the blanket thrown back
        prof = [(z1 - 1.0, .56), (z1 - 1.1, .7), (z1 - 1.45, .64), (z0 + .5, .6), (z0 + .05, .56)]
        _blanket(P, d, c, L, bc, x0, x1, prof)


def _blanket(P, d, c, L, bc, x0, x1, prof):
    for (za, ya), (zb, yb) in zip(prof, prof[1:]):
        P.quad(d, c, [(x0 - .03, ya, za), (x1 + .03, ya, za), (x1 + .03, yb, zb), (x0 - .03, yb, zb)], L.tone(bc, (x0 + x1) / 2, (ya + yb) / 2, (za + zb) / 2), w=1.4)
    # the side hanging down
    for za, ya in prof[:1]:
        pass
    pts = [(x0 - .03, p[1], p[0]) for p in prof] + [(x0 - .03, .25, prof[-1][0]), (x0 - .03, .25, prof[0][0])]
    P.quad(d, c, pts, L.tone(shade(bc, .8), x0, .45, (prof[0][0] + prof[-1][0]) / 2), w=1.4)
    pts = [(prof[-1][0], .56)]
    P.quad(d, c, [(x0 - .03, prof[-1][1], prof[-1][0]), (x1 + .03, prof[-1][1], prof[-1][0]), (x1 + .03, .25, prof[-1][0] - .02), (x0 - .03, .25, prof[-1][0] - .02)],
           L.tone(shade(bc, .85), (x0 + x1) / 2, .4, prof[-1][0]), w=1.4)


def _head_on_pillow(P, d, c, L, x, y, z, sl, t):
    if P.depth(x, y, z) < .15:
        return
    sx, sy = P.p(x, y, z)
    s = P.F / (P.depth(x, y, z) * 200.0) * .85
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ch._head(ld, c, sx, sy, 58 * s, s, 1, 0, sl.get("look", 0.0), sl.get("eyes", "closed"), sl.get("mouth", "flat"), ch.NICO, t)
    tint = L.mul(x, y + .1, z)
    r, g, b, a = layer.split()
    r, g, b = (q.point(lambda v, k=k: int(v * min(1.0, k))) for q, k in zip((r, g, b), tint))
    img.paste(Image.merge("RGB", (r, g, b)), (0, 0), a)


def _sitter(P, d, c, L, kw, t):
    """Nico sitting up against the headboard, the blanket over his legs, the lit phone in his hands."""
    sl = kw.get("sleeper") or {}
    x0, x1, z0, z1 = BED
    hx, hz = (x0 + x1) / 2, z1 - .45
    if P.depth(hx, .9, hz) < .2:
        return
    (sx, sy), k = P.place(hx, hz, Y=.5)
    s = P.F / (P.depth(hx, 1.1, hz) * 200.0)
    img = d._image
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    turn = sl.get("turn", 0.0)
    look = sl.get("look", .3 - 1.3 * turn)
    if sl.get("rear"):  # turned round, looking back at the window over the bed head
        from .chars_cinema import nico_rear
        nico_rear(ld, c, sx, sy + 95 * s, t, s=s, look=sl.get("rlook", 0.0), shiver=sl.get("shiver", False))
    else:
        hands = None
        if sl.get("to_cam"):  # both arms reaching towards the camera (he is holding it: the phone's own view)
            hands = [(sx - 150 * s, sy + 420 * s), (sx + 150 * s, sy + 420 * s)]
        ch.person(ld, c, sx, sy + 95 * s, t, s=s, face=sl.get("face", 0), pose="hold2", hold=None, eyes=sl.get("eyes", "normal"), look=look,
                  sit_knee=40, sit_foot=60, legs=False, shiver=sl.get("shiver", False), mouth=sl.get("mouth", "flat"), hands=hands)
    tint = L.mul(hx, 1.0, hz)
    r, g, b, a = layer.split()
    r, g, b = (q.point(lambda v, k=k: int(v * min(1.0, k))) for q, k in zip((r, g, b), tint))
    img.paste(Image.merge("RGB", (r, g, b)), (0, 0), a)
    if sl.get("phone", 1.0) > 0 and not sl.get("rear"):  # the phone in his hands, screen towards him (we see its back) and its light on his face
        px, py = sx, sy + 95 * s - 95 * s - 115 * s + 52 * s + 6 * s
        rrect(d, c, px - 18 * s, py - 30 * s, px + 18 * s, py + 30 * s, 5 * s, fill=(34, 36, 44), w=2.5 * s)
        glow(d, c, circle=(px, py - 120 * s, 90 * s), col=(150, 190, 255), alpha=.16 * sl.get("phone", 1.0), blur=30 * s)
        for side in (-1, 1):
            circ(d, c, px + side * 20 * s, py + 14 * s, 11 * s, fill=L.tone((250, 250, 250), hx, 1.0, hz), w=3 * s)


def _hatch(P, d, c, L, kw, t):
    x0, x1, z0, z1 = HATCH
    y = CEIL - .005
    P.quad(d, c, [(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], L.tone((176, 180, 196), (x0 + x1) / 2, y, (z0 + z1) / 2), w=1.6)
    P.quad(d, c, [(x0 + .04, y - .002, z0 + .04), (x1 - .04, y - .002, z0 + .04), (x1 - .04, y - .002, z1 - .04), (x0 + .04, y - .002, z1 - .04)],
           None, w=1)
    cr = kw.get("crack", 0.0)
    if cr > 0:  # the hatch is open a finger's width: a black line along its far edge
        P.quad(d, c, [(x0 + .02, y - .003, z1 - .02 - .05 * cr), (x1 - .02, y - .003, z1 - .02 - .05 * cr), (x1 - .02, y - .003, z1 - .02), (x0 + .02, y - .003, z1 - .02)], (4, 4, 6), w=0)
    # the pull cord with its little wooden bob, swinging
    sw = kw.get("cord", 0.0)
    lt = 0.0
    try:
        from .scene import CUR
        lt = CUR.get("lt", 0.0)
    except Exception:
        pass
    a = sw * .45 * math.exp(-lt * .18) * math.sin(lt * 3.2)
    top = ((x0 + x1) / 2, y, z0 + .03)
    bot = (top[0] + math.sin(a) * .5 * .3, y - .5 * math.cos(a), top[2] - math.sin(a) * .5 * .95)
    P.seg(d, c, top, bot, w=max(1.5, P.F * .012 / max(.2, P.depth(*top))), fill=(230, 230, 230))
    if P.depth(*bot) > .1:
        sx, sy = P.p(*bot)
        ell(d, c, sx, sy, max(1.5, P.F * .025 / P.depth(*bot)), max(2, P.F * .04 / P.depth(*bot)), fill=L.tone((190, 140, 80), *bot), w=1.5)


def _desk(P, d, c, L, kw):
    _box(P, d, c, L, RX0, .72, 2.5, RX0 + .62, .77, 3.9, (150, 112, 80), w=1.2)
    for zz in (2.55, 3.85):
        _box(P, d, c, L, RX0 + .52, 0, zz - .04, RX0 + .58, .72, zz + .04, (120, 90, 64), w=1)
    _box(P, d, c, L, RX0 + .05, .77, 2.8, RX0 + .4, .8, 3.3, (60, 62, 70), w=1)    # closed laptop
    P.box(d, c, RX0 + .1, .77, 3.55, RX0 + .2, 1.1, 3.65, L.tone((60, 60, 66), RX0, 1, 3.6), w=1)
    P.quad(d, c, [(RX0 + .05, 1.1, 3.5), (RX0 + .3, 1.1, 3.5), (RX0 + .25, 1.28, 3.55), (RX0 + .1, 1.28, 3.55)],
           (255, 226, 160) if kw.get("lamp", 0) > .5 else L.tone((200, 190, 160), RX0, 1.2, 3.5), w=1)


def _chair(P, d, c, L):
    _box(P, d, c, L, RX0 + .55, .42, 2.85, RX0 + 1.0, .47, 3.3, (40, 42, 50), w=1.2)
    _box(P, d, c, L, RX0 + .95, .47, 2.85, RX0 + 1.0, 1.0, 3.3, (40, 42, 50), w=1.2)
    for (a, b) in ((RX0 + .6, 2.9), (RX0 + .95, 2.9), (RX0 + .6, 3.25), (RX0 + .95, 3.25)):
        _box(P, d, c, L, a - .02, 0, b - .02, a + .02, .42, b + .02, (30, 30, 34), w=1)


def _dresser(P, d, c, L):
    _box(P, d, c, L, 1.3, 0, .15, RX1, 1.0, 1.15, (130, 96, 70), w=1.2)
    for k in range(3):
        P.quad(d, c, [(1.295, .1 + k * .3, .25), (1.295, .1 + k * .3, 1.05), (1.295, .34 + k * .3, 1.05), (1.295, .34 + k * .3, .25)],
               L.tone((150, 112, 82), 1.3, .3 + k * .3, .65), w=1)


def _hall(P, d, c, L, kw, from_hall):
    """The dark hall outside the bedroom door."""
    hc = (34, 36, 48)
    _grid(P, d, c, L, (70, 58, 48), "y", 0.0, HX0, RX0, -1.5, 5.5, 2, 6, w=0)
    _grid(P, d, c, L, (150, 154, 170), "y", CEIL, HX0, RX0, -1.5, 5.5, 2, 4, w=0)
    _grid(P, d, c, L, hc if False else (80, 84, 104), "x", HX0, -1.5, 5.5, 0, CEIL, 6, 2, w=0)
    for zz in (-1.5, 5.5):
        _grid(P, d, c, L, (60, 62, 80), "z", zz, HX0, RX0, 0, CEIL, 2, 2, w=0)
    # a picture frame on the far hall wall
    P.quad(d, c, [(HX0 + .01, 1.2, .55), (HX0 + .01, 1.2, 1.25), (HX0 + .01, 1.7, 1.25), (HX0 + .01, 1.7, .55)], L.tone((90, 80, 60), HX0, 1.4, .9), w=1.4)


def _room_shell(P, d, c, L, kw, t):
    z0, z1 = DOORZ
    _grid(P, d, c, L, FLOORC, "y", 0.0, RX0, RX1, 0, RZ1, 4, 6, pat=lambda u, v: shade(FLOORC, .92 + .1 * _h(int(u * 5), 7)), w=0)
    P.quad(d, c, [(-1.1, .004, 1.2), (.4, .004, 1.2), (.4, .004, 3.2), (-1.1, .004, 3.2)], L.tone((70, 80, 120), -.3, 0, 2.2), w=1)
    _grid(P, d, c, L, WALL, "z", RZ1, RX0, RX1, 0, CEIL, 4, 3, holes=[(WIN[0], WIN[1], WIN[2], WIN[3])], w=0)
    _grid(P, d, c, L, WALL, "x", RX1, 0, RZ1, 0, CEIL, 5, 3, w=0)
    _grid(P, d, c, L, WALL, "z", 0.0, RX0, RX1, 0, CEIL, 4, 3, w=0)
    _grid(P, d, c, L, (176, 180, 196), "y", CEIL, RX0, RX1, 0, RZ1, 4, 5, holes=[(HATCH[0], HATCH[1], HATCH[2], HATCH[3])], w=0)
    _hatch(P, d, c, L, kw, t)
    _window_view(P, d, c, L, kw, t)
    # posters + skirting
    P.quad(d, c, [(RX1 - .01, 1.3, 1.4), (RX1 - .01, 1.3, 1.95), (RX1 - .01, 2.0, 1.95), (RX1 - .01, 2.0, 1.4)], L.tone((180, 60, 50), RX1, 1.6, 1.6), w=1.4)
    P.quad(d, c, [(-1.4, 1.2, RZ1 - .01), (-.6, 1.2, RZ1 - .01), (-.6, 1.8, RZ1 - .01), (-1.4, 1.8, RZ1 - .01)], L.tone((60, 120, 100), -1, 1.5, RZ1), w=1.4)


def _left_wall(P, d, c, L):
    z0, z1 = DOORZ
    _grid(P, d, c, L, WALL, "x", RX0, 0, RZ1, 0, CEIL, 5, 3, holes=[(z0, z1, 0, 2.05)], w=0)
    # door frame + the door standing open against the wall inside the room
    fc = L.tone((220, 220, 226), RX0, 1, (z0 + z1) / 2)
    for a, b in (((z0, 0), (z0, 2.05)), ((z1, 0), (z1, 2.05)), ((z0, 2.05), (z1, 2.05))):
        P.seg(d, c, (RX0 + .005, a[1], a[0]), (RX0 + .005, b[1], b[0]), w=max(1.5, P.F * .04 / max(.3, P.depth(RX0, a[1], a[0]))), fill=fc)


def recroom(d, c, t=0.0, _cast=(), **kw):
    P = rcam(kw)
    L = lights(kw)
    in_hall = P.pos[0] < RX0
    hall_cast = [q for q in _cast if q[0] < RX0]
    room_cast = [q for q in _cast if q[0] >= RX0]
    rect(d, c, -900, -900, W + 900, H + 900, fill=(6, 6, 10), w=0)
    if not in_hall:
        _hall(P, d, c, L, kw, False)
        for q in sorted(hall_cast, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
            q[3]()
        _room_shell(P, d, c, L, kw, t)
        _left_wall(P, d, c, L)
    else:
        _room_shell(P, d, c, L, kw, t)
    items = [(P.depth(*[(BED[0] + BED[1]) / 2, .4, (BED[2] + BED[3]) / 2]), lambda: _bed(P, d, c, L, kw, t)),
             (P.depth(RX0 + .3, .8, 3.2), lambda: _desk(P, d, c, L, kw)),
             (P.depth(RX0 + .78, .5, 3.07), lambda: _chair(P, d, c, L)),
             (P.depth(1.55, .5, .65), lambda: _dresser(P, d, c, L))]
    for q in room_cast:
        items.append((P.depth(q[0], q[1] + .9, q[2]), q[3]))
    for _, fn in sorted(items, key=lambda v: -v[0]):
        fn()
    if in_hall:
        _left_wall(P, d, c, L)
        _hall(P, d, c, L, kw, True)
        for q in sorted(hall_cast, key=lambda q: -P.depth(q[0], q[1] + .9, q[2])):
            q[3]()


# ------------------------------------------------------------------ photos (real renders of the room) and the phone
PHOTOS = {
    # the hook / title photo: asleep, from beside the bed, flash
    "side": {"ex": .45, "ey": 1.55, "ez": 3.0, "tx": 1.15, "ty": .62, "tz": 3.86, "F": 980, "flash": {"x": .45, "y": 1.55, "z": 3.0, "k": 1}},
    "top": {"ex": 1.15, "ey": 2.4, "ez": 3.25, "pitch": 89.0, "yaw": 0, "F": 700, "flash": {"x": 1.15, "y": 2.4, "z": 3.2, "k": 1}},
    "foot": {"ex": .9, "ey": 1.55, "ez": 1.25, "tx": 1.05, "ty": 1.05, "tz": 4.2, "F": 620, "flash": {"x": .95, "y": 1.6, "z": 1.3, "k": 1}},
    "door": {"ex": -1.2, "ey": 1.75, "ez": 1.0, "tx": 1.1, "ty": .6, "tz": 3.6, "F": 560, "flash": {"x": -1.2, "y": 1.75, "z": 1.0, "k": 1}},
    "corner": {"ex": .1, "ey": 2.1, "ez": 2.6, "tx": 1.15, "ty": .65, "tz": 3.75, "F": 900, "flash": {"x": -.4, "y": 2.2, "z": 2.3, "k": 1}},
    "close": {"ex": .7, "ey": 1.4, "ez": 3.3, "tx": 1.16, "ty": .74, "tz": 3.88, "F": 1500, "flash": {"x": .7, "y": 1.4, "z": 3.3, "k": 1}},
    "hall": {"ex": -2.55, "ey": 1.55, "ez": .95, "tx": .2, "ty": 1.05, "tz": 1.9, "F": 560, "flash": {"x": -2.4, "y": 1.6, "z": .95, "k": 1}},
}
_PCACHE = {}


def photo_spec(name, extra=None):
    kw = dict(PHOTOS.get(name, PHOTOS["side"]))
    kw.update(extra or {})
    kw.setdefault("sleeper", {"mode": "sleep", "eyes": "closed"})
    return kw


def photo_img(name, wpx, hpx, extra=None, actors=None):
    key = json.dumps([name, int(wpx), int(hpx), extra, actors], sort_keys=True)
    if key in _PCACHE:
        return _PCACHE[key]
    if len(_PCACHE) > 80:
        _PCACHE.clear()
    from . import scene
    spec = {"set": "recroom", "set_kw": photo_spec(name, extra), "actors": actors or [], "vignette": .7, "_inner": True}
    im = scene.render_frame(spec, 0.0, .5, lt=0.0, dur=1.0, ss=1)
    # crop the centre to the photo's aspect
    aw = wpx / max(1, hpx)
    if aw >= W / H:
        hh = W / aw
        im = im.crop((0, int((H - hh) / 2), W, int((H + hh) / 2)))
    else:
        ww = H * aw
        im = im.crop((int((W - ww) / 2), 0, int((W + ww) / 2), H))
    im = im.resize((max(2, int(wpx)), max(2, int(hpx))), Image.LANCZOS)
    _PCACHE[key] = im
    return im


def _paste_photo(d, c, x0, y0, x1, y1, name, extra=None, actors=None, radius=0):
    X0, Y0 = c.p(x0, y0)
    X1, Y1 = c.p(x1, y1)
    if X1 - X0 < 3 or Y1 - Y0 < 3:
        return
    if name == "thumb":
        im = thumb_img(int(X1 - X0), int(Y1 - Y0))
    else:
        im = photo_img(name, X1 - X0, Y1 - Y0, extra, actors)
    m = None
    if radius:
        m = Image.new("L", im.size, 0)
        ImageDraw.Draw(m).rounded_rectangle([0, 0, im.size[0] - 1, im.size[1] - 1], radius=int(c.s(radius)), fill=255)
    d._image.paste(im, (int(X0), int(Y0)), m)


def thumb_img(wpx, hpx):
    """The close-up flash photo: Nico asleep (his face on the pillow at the top), his hand on the blanket, and a long pale hand
    coming in from the side, its fingers pressing his sleeping thumb onto this phone's fingerprint circle."""
    key = ("thumb", wpx, hpx)
    if key in _PCACHE:
        return _PCACHE[key]
    h = int(W * hpx / max(1, wpx))
    im = Image.new("RGB", (W, h), (0, 0, 0))
    dd = ImageDraw.Draw(im)
    cc = Cam(ss=1)
    cc.cy = H / 2 - (H / 2 - h / 2) if False else H / 2
    cc = Cam(ss=1, cy=H / 2 + (H - h) / 2 * 0)
    from .draw import Cam as _C
    cc = _C(ss=1)
    cc.cy = H / 2 - (H - h) / 2 * 0
    # use a camera whose logical (0..720, 0..h) maps onto the image
    cc.cx, cc.cy = W / 2, H / 2 - (H - h) / 2
    rect(dd, cc, -10, -10, W + 10, h + 10, fill=(60, 110, 170), w=0)
    for i in range(6):  # blanket folds
        line(dd, cc, [(-20, 60 + i * h / 6), (W + 20, 40 + i * h / 6 + 30 * math.sin(i))], w=6, fill=(46, 90, 146))
    # the pillow and his sleeping face at the top
    rrect(dd, cc, -60, -80, W + 60, h * .3, 40, fill=(236, 236, 240), w=4)
    ch._head(dd, cc, 250, h * .13, 58 * 1.5, 1.5, 1, 0, 0.0, "closed", "flat", ch.NICO, 0.0)
    # his arm (sleeve) and relaxed hand on the blanket
    poly(dd, cc, [(-60, h * .55), (150, h * .5), (200, h * .66), (-40, h * .8)], (226, 98, 42), w=4)
    px, py = 400, h * .66
    rrect(dd, cc, px - 85, py - 150, px + 85, py + 150, 20, fill=(24, 26, 32), w=4)
    rect(dd, cc, px - 72, py - 132, px + 72, py + 132, fill=(70, 120, 200), w=0)
    from .draw import arc
    for k in range(4):
        arc(dd, cc, px, py + 70, 8 + k * 6, 200, 340, w=2, fill=(200, 220, 255))
    ell(dd, cc, 215, h * .62, 62, 48, fill=(250, 250, 250), w=4)                      # his palm
    for i in range(3):
        a0 = (215 + 20, h * .6 + i * 16)
        b0 = (260 + i * 6, h * .55 + i * 26)
        line(dd, cc, [a0, b0], w=26, fill=OUT)
        line(dd, cc, [a0, b0], w=19, fill=(250, 250, 250))
    th = [(230, h * .66), (300, py + 50), (px - 6, py + 70)]                              # his thumb, on the sensor
    line(dd, cc, th, w=32, fill=OUT)
    line(dd, cc, th, w=24, fill=(250, 250, 250))
    # the long pale hand: its arm in a faded orange sleeve from the right edge, fingers pressing down on his thumb
    from .chars_perchta import long_hand
    poly(dd, cc, [(W + 80, py + 260), (W + 80, py + 420), (560, py + 210), (540, py + 120)], (206, 112, 70), w=4)
    line(dd, cc, [(600, py + 190), (470, py + 110)], w=60, fill=OUT)
    line(dd, cc, [(600, py + 190), (470, py + 110)], w=50, fill=(226, 224, 216))
    long_hand(dd, cc, 462, py + 104, 2.9, ang=-150, curl=.45, col=(226, 224, 216))
    glow(dd, cc, circle=(330, h * .4, 460), col=(255, 255, 255), alpha=.16, blur=120)
    out = im.resize((max(2, wpx), max(2, hpx)), Image.LANCZOS)
    _PCACHE[key] = out
    return out


PHONE = (110, 90, 610, 1170)
SCR = (126, 108, 594, 1152)
PURPLE = (40, 24, 80)


def _bars(d, c, n, cur, k):
    x0, y0, x1, y1 = SCR
    w = (x1 - x0 - 40 - (n - 1) * 6) / n
    for i in range(n):
        a = x0 + 20 + i * (w + 6)
        rrect(d, c, a, y0 + 16, a + w, y0 + 22, 3, fill=(110, 100, 140), w=0)
        f = 1.0 if i < cur else (k if i == cur else 0.0)
        if f > 0:
            rrect(d, c, a, y0 + 16, a + w * f, y0 + 22, 3, fill=(255, 255, 255), w=0)


def _slide(d, c, sl, t, p):
    x0, y0, x1, y1 = SCR
    kind = sl.get("kind", "title")
    if kind == "notif":  # the lock screen with the memory notification
        rect(d, c, x0, y0, x1, y1, fill=(16, 20, 40), w=0)
        glow(d, c, circle=(360, 1000, 420), col=(80, 50, 140), alpha=.5, blur=120)
        props.fit_text(d, c, sl.get("date", "Friday, January 1"), x0, y0 + 70, x1, y0 + 110, color=(220, 220, 236), max_px=28)
        props.fit_text(d, c, sl.get("clock", "12:07"), x0, y0 + 110, x1, y0 + 260, color=(240, 240, 250), max_px=130)
        k = ease(min(1.0, max(0.0, (p - sl.get("at", .1)) / .08)))
        if k > 0:
            by = y0 + 300 + (1 - k) * -60
            rrect(d, c, x0 + 18, by, x1 - 18, by + 210, 26, fill=(236, 236, 242), w=0)
            rrect(d, c, x0 + 36, by + 20, x0 + 76, by + 60, 10, fill=(255, 190, 60), w=0)
            props.fit_text(d, c, "PHOTOS", x0 + 88, by + 22, x0 + 260, by + 58, color=(110, 110, 120), max_px=22, align="left")
            props.fit_text(d, c, "now", x1 - 120, by + 22, x1 - 36, by + 58, color=(110, 110, 120), max_px=22)
            props.fit_text(d, c, "New memory", x0 + 36, by + 70, x1 - 170, by + 112, color=(20, 20, 26), max_px=32, align="left")
            props.fit_text(d, c, sl.get("text", "First photo of 2027"), x0 + 36, by + 114, x1 - 170, by + 186, color=(40, 40, 50), max_px=30, align="left", bold=False)
            _paste_photo(d, c, x1 - 156, by + 64, x1 - 36, by + 190, sl.get("photo", "hall"), sl.get("extra"), sl.get("actors"), radius=10)
        return
    rect(d, c, x0, y0, x1, y1, fill=PURPLE, w=0)
    glow(d, c, circle=(x0 + 60, y0 + 120, 380), col=(120, 60, 180), alpha=.45, blur=120)
    glow(d, c, circle=(x1 - 40, y1 - 100, 360), col=(230, 90, 120), alpha=.28, blur=120)
    _bars(d, c, sl.get("n", 6), sl.get("i", 0), min(1.0, p * 1.1))
    if kind == "title":
        props.fit_text(d, c, "Your 2026", x0 + 30, y0 + 60, x1 - 30, y0 + 160, color=(255, 255, 255), max_px=72)
        props.fit_text(d, c, "Recap", x0 + 30, y0 + 150, x1 - 30, y0 + 250, color=(255, 214, 90), max_px=80)
        fx0, fy0, fx1, fy1 = x0 + 60, y0 + 280, x1 - 60, y0 + 760
        rrect(d, c, fx0 - 10, fy0 - 10, fx1 + 10, fy1 + 10, 22, fill=(250, 250, 250), w=0)
        _paste_photo(d, c, fx0, fy0, fx1, fy1, sl.get("photo", "side"), sl.get("extra"), sl.get("actors"), radius=16)
        props.fit_text(d, c, sl.get("sub", "365 photos \u00b7 12 months"), x0 + 30, y0 + 780, x1 - 30, y0 + 830, color=(230, 220, 250), max_px=30, bold=False)
    elif kind == "stat":
        props.fit_text(d, c, "Your most photographed person", x0 + 40, y0 + 80, x1 - 40, y0 + 200, color=(255, 255, 255), max_px=40)
        cx, cy, r = 360, y0 + 370, 160
        m = Image.new("L", d._image.size, 0)
        X, Y = c.p(cx, cy)
        R = c.s(r)
        ImageDraw.Draw(m).ellipse([X - R, Y - R, X + R, Y + R], fill=255)
        tmp = d._image.copy()
        _paste_photo(ImageDraw.Draw(tmp), c, cx - r, cy - r, cx + r, cy + r, "close")
        d._image.paste(tmp, (0, 0), m)
        circ(d, c, cx, cy, r, fill=None, outline=(255, 214, 90), w=6)
        props.fit_text(d, c, "Nico", x0 + 40, cy + r + 20, x1 - 40, cy + r + 100, color=(255, 255, 255), max_px=68)
        props.fit_text(d, c, "365 photos", x0 + 40, cy + r + 100, x1 - 40, cy + r + 170, color=(255, 214, 90), max_px=54)
    elif kind == "time":
        props.fit_text(d, c, "Your favorite time to take photos", x0 + 40, y0 + 90, x1 - 40, y0 + 230, color=(255, 255, 255), max_px=40)
        circ(d, c, 360, y0 + 470, 150, fill=(24, 16, 50), outline=(255, 214, 90), w=6)
        a1, a2 = math.radians(3 * 30 + .2 * 30), math.radians(12 * 6)
        line(d, c, [(360, y0 + 470), (360 + math.sin(a1) * 80, y0 + 470 - math.cos(a1) * 80)], w=10, fill=(255, 255, 255))
        line(d, c, [(360, y0 + 470), (360 + math.sin(a2) * 120, y0 + 470 - math.cos(a2) * 120)], w=6, fill=(255, 255, 255))
        props.fit_text(d, c, "3:12 AM", x0 + 40, y0 + 650, x1 - 40, y0 + 790, color=(255, 214, 90), max_px=110)
        props.fit_text(d, c, "every single night", x0 + 40, y0 + 800, x1 - 40, y0 + 860, color=(230, 220, 250), max_px=34, bold=False)
    elif kind == "grid":
        props.fit_text(d, c, sl.get("head", "Best moments"), x0 + 30, y0 + 50, x1 - 30, y0 + 120, color=(255, 255, 255), max_px=44)
        names = ["side", "top", "close", "corner", "side", "close", "top", "corner", "side", "close", "top", "side"]
        months = ["JAN", "FEB", "MAR", "APR", "MAY", "JUN", "JUL", "AUG", "SEP", "OCT", "NOV", "DEC"]
        cw = (x1 - x0 - 40 - 2 * 10) / 3
        chh = cw * 1.25
        scroll = sl.get("scroll", 0.0)
        from PIL import ImageDraw as _D
        img = d._image
        clip_top = y0 + 130
        lay = img.copy()
        ld = _D.Draw(lay)
        for i, nm in enumerate(names):
            r_, col_ = divmod(i, 3)
            gx = x0 + 20 + col_ * (cw + 10)
            gy = clip_top + 10 + r_ * (chh + 10) - scroll
            if gy > y1 or gy + chh < clip_top:
                continue
            _paste_photo(ld, c, gx, gy, gx + cw, gy + chh, nm, {"sleeper": {"mode": "sleep", "eyes": "closed", "blanket": 0, "look": (i % 3 - 1) * .4}})
            rect(ld, c, gx, gy + chh - 30, gx + cw, gy + chh, fill=(20, 14, 40), w=0)
            props.fit_text(ld, c, months[i] + " 3:12", gx + 8, gy + chh - 28, gx + cw - 8, gy + chh - 4, color=(255, 255, 255), max_px=18)
        m = Image.new("L", img.size, 0)
        A, B = c.p(x0, clip_top)
        C, D_ = c.p(x1, y1)
        _D.Draw(m).rectangle([A, B, C, D_], fill=255)
        img.paste(lay, (0, 0), m)
    elif kind == "photo":
        props.fit_text(d, c, sl.get("head", ""), x0 + 30, y0 + 46, x1 - 30, y0 + 110, color=(255, 255, 255), max_px=36)
        props.fit_text(d, c, sl.get("date", ""), x0 + 30, y0 + 104, x1 - 30, y0 + 150, color=(255, 214, 90), max_px=30, bold=False)
        _paste_photo(d, c, x0 + 24, y0 + 165, x1 - 24, y0 + 830, sl.get("photo", "side"), sl.get("extra"), sl.get("actors"), radius=14)


def recap(d, c, t=0.0, slide=None, shake=0.0, **kw):
    from .sets_house import _pov_hand
    from .scene import CUR
    p = CUR.get("p", .5)
    rect(d, c, -900, -900, W + 900, H + 900, fill=(8, 8, 14), w=0)
    # the dark bedroom behind the phone (blanket and knees, out of focus)
    poly(d, c, [(-200, 1000), (920, 980), (920, 1500), (-200, 1500)], (24, 40, 64), w=0)
    ell(d, c, 200, 1010, 220, 90, fill=(28, 46, 72), w=0)
    ell(d, c, 540, 1000, 220, 90, fill=(28, 46, 72), w=0)
    jx = math.sin(t * 31) * 5 * shake
    cc = Cam(zoom=c.z, cx=c.cx - jx / max(c.z, 1e-3), cy=c.cy, ss=c.ss)
    cc.sx, cc.sy = c.sx, c.sy
    x0, y0, x1, y1 = PHONE
    glow(d, cc, circle=(360, 600, 520), col=(110, 90, 200), alpha=.18, blur=120)
    rrect(d, cc, x0, y0, x1, y1, 56, fill=(26, 28, 34), w=5)
    rrect(d, cc, x0 + 8, y0 + 8, x1 - 8, y1 - 8, 50, fill=None, outline=(56, 58, 66), w=2)
    img = d._image
    lay = Image.new("RGB", img.size, (0, 0, 0))
    ld = ImageDraw.Draw(lay)
    _slide(ld, cc, slide or {}, t, p)
    m = Image.new("L", img.size, 0)
    A, B = cc.p(SCR[0], SCR[1])
    C, D_ = cc.p(SCR[2], SCR[3])
    ImageDraw.Draw(m).rounded_rectangle([A, B, C, D_], radius=int(cc.s(42)), fill=255)
    img.paste(lay, (0, 0), m)
    rrect(d, cc, 300, y0 + 22, 420, y0 + 52, 15, fill=(10, 10, 12), w=0)  # the camera island
    skin = (250, 250, 250)
    for side in (-1, 1):  # his hands round the bottom corners: palm under the corner, thumb along the screen's edge
        def X(x, side=side):
            return x if side < 0 else W - x
        palm = [(X(-60), H + 60), (X(-60), 1040), (X(30), 985), (X(112), 975), (X(150), 1010), (X(196), 1090), (X(240), 1160),
                (X(300), 1230), (X(300), H + 60)]
        thumb = [(X(170), 1110), (X(215), 1050), (X(262), 1004)]
        poly(d, cc, palm, OUT, w=9)
        line(d, cc, thumb, w=62, fill=OUT)
        poly(d, cc, palm, skin, w=0)
        line(d, cc, thumb, w=52, fill=skin)
        tx, ty = thumb[-1]
        ell(d, cc, tx - 4 + side * 0, ty + 6, 15, 12, fill=(236, 230, 230), w=2)   # thumbnail
        line(d, cc, [(X(196), 1080), (X(222), 1100)], w=3, fill=(196, 192, 192))     # knuckle crease
        line(d, cc, [(X(40), 1060), (X(110), 1120)], w=3, fill=(214, 210, 210))      # palm line
        sleeve = [(X(-80), H + 60), (X(320), H + 60), (X(300), 1250), (X(-40), 1200)]
        poly(d, cc, sleeve, (226, 98, 42), w=4)


def recap_top(d, c, t=0.0, **kw):
    pass


# ------------------------------------------------------------------ first person: the phone in his hands, looking down at it
def pov_phone(d, c, x=360, y=1150, t=0.0, s=1.0, glow_k=1.0, **_):
    """A screen-sized actor: his two hands holding the lit phone low in front of him (seen from his eyes), (x, y) = phone centre."""
    from .sets_house import _pov_hand
    rrect(d, c, x - 120 * s, y - 220 * s, x + 120 * s, y + 220 * s, 26 * s, fill=(26, 28, 34), w=4)
    rrect(d, c, x - 108 * s, y - 206 * s, x + 108 * s, y + 206 * s, 20 * s, fill=PURPLE, w=0)
    glow(d, c, circle=(x, y, 300 * s), col=(140, 110, 220), alpha=.2 * glow_k, blur=80 * s)
    props.fit_text(d, c, "11:58 PM", x - 90 * s, y - 170 * s, x + 90 * s, y - 120 * s, color=(255, 214, 90), max_px=40 * s)
    _paste_photo(d, c, x - 90 * s, y - 100 * s, x + 90 * s, y + 140 * s, "top", radius=8)
    skin = (250, 250, 250)
    for side in (-1, 1):  # his hands round the phone's bottom corners (palm under the corner, thumb along the edge)
        def X(u, side=side):
            return x + side * u * s
        by = y + 200 * s
        palm = [(X(60), by + 260 * s), (X(200), by + 260 * s), (X(200), by + 10 * s), (X(150), by - 50 * s), (X(108), by - 64 * s),
                (X(84), by - 30 * s), (X(60), by + 40 * s)]
        thumb = [(X(112), by - 40 * s), (X(92), by - 90 * s), (X(70), by - 130 * s)]
        sleeve = [(X(40), by + 400 * s), (X(230), by + 400 * s), (X(220), by + 200 * s), (X(50), by + 190 * s)]
        poly(d, c, palm, OUT, w=8 * s)
        line(d, c, thumb, w=46 * s, fill=OUT)
        poly(d, c, palm, skin, w=0)
        line(d, c, thumb, w=38 * s, fill=skin)
        ell(d, c, thumb[-1][0], thumb[-1][1] + 6 * s, 10 * s, 8 * s, fill=(236, 230, 230), w=2 * s)
        poly(d, c, sleeve, (226, 98, 42), w=4 * s)


SETS = {"recroom": (recroom, None), "recap": (recap, None, recap_top)}
WORLD = {"recroom": rcam}
LIGHTS = {"recroom": actor_light}
