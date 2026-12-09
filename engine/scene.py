"""Turns one shot description (from a story JSON) into a frame."""
from PIL import Image, ImageDraw
from .draw import W, H, SS, Cam, ease, lerp
from . import sets, sets_car, characters as ch, props, fx

sets.SETS.update(sets_car.SETS)


def val(v, p):
    """A value can be a scalar or [start, end] interpolated over the shot (0..1)."""
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return lerp(v[0], v[1], ease(p))
    if isinstance(v, dict) and "ab" in v:  # {"ab": [a, b], "t": [t0, t1]}: move only inside that window
        t0, t1 = v.get("t", [0.0, 1.0])
        return lerp(v["ab"][0], v["ab"][1], ease((p - t0) / max(1e-6, t1 - t0)))
    return v


def resolve(dct, p):
    return {k: val(v, p) for k, v in dct.items()}


def apply_changes(spec, p):
    """'changes': [{"at": 0.5, "actor": 0, "set": {...}}] switch fields mid-shot."""
    actors = [dict(a) for a in spec.get("actors", [])]
    set_kw = dict(spec.get("set_kw", {}))
    overlays = [dict(o) for o in spec.get("overlay", [])]
    for chg in spec.get("changes", []):
        if p >= chg["at"]:
            if "actor" in chg:
                actors[chg["actor"]].update(chg["set"])
            elif "overlay" in chg:
                overlays[chg["overlay"]].update(chg["set"])
            else:
                set_kw.update(chg["set"])
    return actors, set_kw, overlays


def draw_actor(d, c, a, t, p):
    a = resolve(a, p)
    if "from" in a and p < a["from"] or "until" in a and p > a["until"]:
        return
    who = a.pop("who")
    for k in ("from", "until"):
        a.pop(k, None)
    x, y = a.pop("x", 360), a.pop("y", 1100)
    if who == "nico":
        ch.nico(d, c, x, y, t, **a)
    elif who == "landlord":
        ch.landlord(d, c, x, y, t, **a)
    elif who == "nico_bed":
        ch.nico_in_bed(d, c, x, y, t, **a)
    elif who == "shadow_bed":
        ch.shadow_in_bed(d, c, x, y, t, **a)
    elif who == "shadow":
        ch.shadow_figure(d, c, x, y, t, **a)
    elif who == "doorman":
        ch.doorman(d, c, x, y, t, **a)
    elif who == "woman":
        ch.woman(d, c, x, y, t, **a)
    elif who == "copy":
        ch.copy(d, c, x, y, t, **a)
    elif who == "ortiz":
        ch.ortiz(d, c, x, y, t, **a)
    elif who == "santa":
        ch.santa(d, c, x, y, t, **a)
    elif who == "drowned":
        ch.drowned(d, c, x, y, t, **a)
    elif who == "kid":
        ch.kid(d, c, x, y, t, **a)


def draw_overlay(d, c, o, t, p):
    o = resolve(o, p)
    if o.get("from", 0) > p:
        return
    k = ease((p - o.get("from", 0)) / 0.08)
    typ = o["type"]
    if typ == "note":
        props.note(d, c, o.get("x", 360), o.get("y", 560), o["text"], s=o.get("s", 1.4), k=k)
    elif typ == "phone_big":
        s = o.get("s", 4.0)
        props.phone(d, c, o.get("x", 360), o.get("y", 600), s=s * (0.85 + 0.15 * k), t=t, screen=o.get("text"))
    elif typ == "walkie_big":
        props.walkie(d, c, o.get("x", 360), o.get("y", 640), s=o.get("s", 4.0), t=t, on=o.get("on", True))
    elif typ == "clock_big":
        from .draw import rrect
        rrect(d, c, 160, 520, 560, 760, 24, fill=(18, 18, 22), w=6)
        props.fit_text(d, c, o.get("text", "3:33"), 180, 540, 540, 740, color=(255, 50, 40), max_px=170)
    elif typ == "chat":
        msgs = [m for m in o.get("msgs", []) if (m[3] if len(m) > 3 else 0) <= p]
        last = o.get("msgs", [])[len(msgs) - 1] if msgs else None
        nk = ease((p - (last[3] if last and len(last) > 3 else 0)) / 0.06) if last else 1.0
        props.chat_panel(d, c, o.get("x0", 90), o.get("y0", 420), o.get("x1", 630), o.get("y1", 1220),
                         [(m[0], m[1], m[2]) for m in msgs], viewers=int(o.get("viewers", 5)), t=t,
                         preview=resolve(o.get("preview", {}), p), new_k=nk)
    elif typ == "phone_post":
        props.phone_post(d, c, o.get("x", 360), o.get("y", 760), o["head"], o["lines"], s=o.get("s", 1.0),
                         k=o.get("k", 1.0))
    elif typ == "buttons_big":
        from .draw import rrect
        k = o.get("k", 0)
        seq = o.get("seq", [])
        upto = int(k) if isinstance(k, (int, float)) else 0
        pressed = seq[upto - 1] if 0 < upto <= len(seq) else None
        rrect(d, c, 130, 420, 590, 1180, 30, fill=(120, 124, 132), w=6)
        props.floor_display(d, c, 230, 450, 490, 560, o.get("floor", pressed or 1), arrow=o.get("arrow", 0))
        props.elevator_buttons(d, c, 190, 600, 530, 1150, lit=[pressed] if pressed else [], pressed=pressed, w=5)
    elif typ == "texts":
        msgs = [m for m in o.get("msgs", []) if (m[2] if len(m) > 2 else 0) <= p]
        last = msgs[-1] if msgs else None
        nk = ease((p - (last[2] if last and len(last) > 2 else 0)) / 0.06) if last else 1.0
        props.texts(d, c, o.get("x", 360), o.get("y", 700), o.get("name", ""), [(m[0], m[1]) for m in msgs],
                    s=o.get("s", 1.0), t=t, typing=o.get("typing", False), sub=o.get("sub", ""), k=nk)
    elif typ == "strip":
        props.photo_strip(d, c, o.get("x", 360), o.get("y", 300), o["frames"], s=o.get("s", 1.5), t=t,
                          k=o.get("k", 1.0))
    elif typ == "photo":
        x, y, w, h = o.get("x", 360), o.get("y", 640), o.get("w", 560), o.get("h", 540)
        from .draw import rect as _r
        _r(d, c, x - w / 2 - 22, y - h / 2 - 22, x + w / 2 + 22, y + h / 2 + 60, fill=(246, 244, 236), w=4)
        props.photo(d, c, x - w / 2, y - h / 2, x + w / 2, y + h / 2, kind=o.get("kind", "kid"), t=t,
                    stamp=o.get("stamp"), style=o.get("style", 0), eye=o.get("eye", 0.0), smile=o.get("smile", 0.0))
    elif typ == "crack":
        props.cracks(d, c, o.get("impacts", []), p)
    elif typ == "title":
        props.fit_text(d, c, o["text"], 60, o.get("y", 260) - 60, 660, o.get("y", 260) + 60,
                       color=tuple(o.get("color", (255, 255, 255))), max_px=o.get("px", 60))


def _beat(t, bpm):
    """Heartbeat envelope 0..1 (lub-dub) for the camera pulse."""
    ph = (t * bpm / 60.0) % 1.0
    import math as _m
    return _m.exp(-ph * 14) + 0.6 * _m.exp(-max(0.0, ph - 0.22) * 16) * (ph > 0.22)


def choice_clock(d, o, t_live, p):
    """Time-freeze A/B card: A above, a ticking clock in the middle, B below."""
    import math as _m
    from .draw import rrect, circ, line, ell, poly, OUT
    c = Cam(1.0)
    k_a = ease((p - o.get("a_from", 0.05)) / 0.08)
    k_b = ease((p - o.get("b_from", 0.3)) / 0.08)
    k_c = ease((p - o.get("clock_from", 0.0)) / 0.06)
    yellow = (255, 214, 60)
    # clock
    if k_c > 0:
        cx, cy, r = 360, o.get("clock_y", 640), 118 * (0.6 + 0.4 * k_c)
        circ(d, c, cx, cy, r + 14, fill=(20, 20, 26), w=6)
        circ(d, c, cx, cy, r, fill=(242, 240, 232), w=5)
        total = o.get("seconds", 10)
        el = max(0.0, t_live - o.get("_t0", 0.0))
        left = max(0.0, 1.0 - el / total)
        # red countdown wedge
        from PIL import ImageDraw as _ID
        bx = [c.p(cx - r * 0.86, cy - r * 0.86), c.p(cx + r * 0.86, cy + r * 0.86)]
        d.pieslice([bx[0], bx[1]], -90, -90 + 360 * left, fill=(232, 70, 60))
        for i in range(12):
            a = _m.radians(i * 30)
            r0 = r * (0.78 if i % 3 else 0.7)
            line(d, c, [(cx + _m.sin(a) * r0, cy - _m.cos(a) * r0), (cx + _m.sin(a) * r * 0.92, cy - _m.cos(a) * r * 0.92)],
                 w=6 if i % 3 == 0 else 4)
        a = _m.radians(int(el) * 36)  # the hand jumps once per second (10 ticks = one turn)
        line(d, c, [(cx, cy), (cx + _m.sin(a) * r * 0.8, cy - _m.cos(a) * r * 0.8)], w=8)
        circ(d, c, cx, cy, 12, fill=OUT, w=0)
        for sx in (-1, 1):  # bells on top
            circ(d, c, cx + sx * r * 0.62, cy - r * 0.95, 26, fill=(20, 20, 26), w=5)
    def card(y, letter, text, k, from_left):
        if k <= 0:
            return
        x_off = (1 - k) * (-520 if from_left else 520)
        x0, x1 = 50 + x_off, 670 + x_off
        rrect(d, c, x0, y - 74, x1, y + 74, 26, fill=(14, 14, 20), w=6)
        rrect(d, c, x0 + 6, y - 68, x1 - 6, y + 68, 22, fill=None, outline=yellow, w=3)
        circ(d, c, x0 + 78, y, 48, fill=yellow, w=5)
        props.fit_text(d, c, letter, x0 + 40, y - 40, x0 + 116, y + 40, color=(14, 14, 20), max_px=64)
        props.fit_text(d, c, text, x0 + 140, y - 56, x1 - 26, y + 56, color=(255, 255, 255), max_px=44)
    card(o.get("a_y", 330), "A", o["a"], k_a, True)
    card(o.get("b_y", 950), "B", o["b"], k_b, False)
    k_t = ease((p - o.get("cta_from", 0.6)) / 0.08)
    if k_t > 0 and o.get("cta"):
        props.fit_text(d, c, o["cta"], 60, 1110, 660, 1200, color=yellow, max_px=58)


def render_frame(spec, t, p, caption_text=None, caption_k=1.0, lt=None, dur=None):
    t_live = t
    fr = spec.get("freeze")  # {"from": p}: from that point the world stops (time freezes)
    frozen_k = 0.0
    if fr is not None and lt is not None and dur:
        f0 = fr.get("from", 0.0)
        if p >= f0:
            t = t - (lt - f0 * dur)
            frozen_k = ease((p - f0) / max(1e-6, fr.get("ramp", 0.08)))
    cam = resolve(spec.get("cam", {}), p)
    shake = cam.get("shake", 0.0)
    for at in spec.get("cam", {}).get("hits", []):  # short violent shakes (a knock, a lunge)
        if 0 <= p - at < 0.08:
            shake += 16.0 * (1 - (p - at) / 0.08)
    import math as _m
    sway = cam.get("sway", 0.0)  # handheld / breathing (first-person shots)
    cx = cam.get("cx", W / 2) + _m.sin(t * 1.3) * 9 * sway + _m.sin(t * 3.1) * 3 * sway
    cy = cam.get("cy", H / 2) + _m.sin(t * 0.9 + 1) * 7 * sway
    zoom = cam.get("zoom", 1.0)
    pulse = spec.get("pulse")  # {"bpm": 120, "k": 1}: the picture throbs with the heartbeat
    beat = 0.0
    if pulse:
        beat = _beat(t, pulse.get("bpm", 110)) * pulse.get("k", 1.0)
        zoom *= 1.0 + 0.035 * beat
    c = Cam(zoom=zoom, cx=cx, cy=cy, shake=shake, t=t)
    img = Image.new("RGB", (W * SS, H * SS), (0, 0, 0))
    d = ImageDraw.Draw(img)
    actors, set_kw, overlays = apply_changes(spec, p)
    back, front = sets.SETS[spec["set"]]
    back(d, c, t, **resolve(set_kw, p))
    for a in actors:
        draw_actor(d, c, a, t, p)
    if front:
        front(d, c, t, **resolve(set_kw, p))
    for a in spec.get("front_actors", []):
        draw_actor(d, c, a, t, p)
    # lighting
    lk = val(spec.get("light", 1.0), p)
    if "light_keys" in spec:  # [[p, value], ...] piecewise linear (blackouts, flickers)
        ks = spec["light_keys"]
        lk = ks[-1][1] if p >= ks[-1][0] else ks[0][1]
        for (p0, v0), (p1, v1) in zip(ks, ks[1:]):
            if p0 <= p < p1:
                lk = lerp(v0, v1, (p - p0) / max(1e-6, p1 - p0))
                break
    lk = 0.3 + 0.7 * lk if lk > 0.02 else lk  # keep night scenes readable on a phone
    if spec.get("flicker"):
        lk *= fx.flicker(t, strength=0.45)
    img = fx.light(img, lk)
    fl = spec.get("flashlight")
    if fl:
        fl = resolve(fl, p)
        sx, sy = c.p(fl["x"], fl["y"])
        img = fx.flashlight(img, sx / SS, sy / SS, r=fl.get("r", 260) * c.z, darkness=fl.get("dark", 0.85))
    img = fx.vignette(img, spec.get("vignette", 0.55) + 0.25 * beat)
    if frozen_k > 0:  # frozen time: colour drains to a cold blue-grey
        from PIL import ImageOps
        g = ImageOps.grayscale(img).convert("RGB")
        g = Image.blend(g, Image.new("RGB", g.size, (40, 60, 110)), 0.18)
        img = Image.blend(img, g, 0.85 * frozen_k)
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.3 * frozen_k)  # cards stay readable
        img = fx.vignette(img, 0.35 * frozen_k)
    tilt = cam.get("tilt", 0.0)  # dutch angle in degrees
    if abs(tilt) > 0.01:
        sc = 1.0 + abs(_m.sin(_m.radians(tilt))) * 1.9
        big = img.resize((int(img.size[0] * sc), int(img.size[1] * sc)))
        big = big.rotate(tilt, resample=Image.BICUBIC)
        ox, oy = (big.size[0] - img.size[0]) // 2, (big.size[1] - img.size[1]) // 2
        img = big.crop((ox, oy, ox + img.size[0], oy + img.size[1]))
    trans = spec.get("trans")
    if trans and lt is not None:
        img = _transition(img, trans, lt)
    fl_a = 0.0
    for at in spec.get("flash_at", []):  # camera-flash: full white that fades out fast
        if p >= at:
            fl_a = max(fl_a, 1.0 - (p - at) / 0.07)
    if fl_a > 0:
        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), min(1.0, fl_a) * 0.85)
    d = ImageDraw.Draw(img)
    ov = Cam(1.0)  # overlays ignore the scene camera
    for o in overlays:
        if o.get("type") == "choice_clock":
            o = dict(o)
            o["_t0"] = t_live - (lt or 0.0) + o.get("clock_from", 0.0) * (dur or 0.0)
            choice_clock(d, o, t_live, p)
            continue
        draw_overlay(d, ov, o, t, p)
    if caption_text:
        fx.caption(d, caption_text, caption_k)
    img = fx.grain(img, t, amount=8)
    return img


def _transition(img, kind, lt):
    """Shot entrances. blink: eyelids open (first person); whip: fast sideways blur; fade: from black."""
    from PIL import ImageFilter, ImageDraw as _ID
    if kind == "blink" and lt < 0.45:
        k = ease(lt / 0.45)
        w, h = img.size
        lid = int(h * 0.5 * (1 - k))
        d = _ID.Draw(img)
        d.rectangle([0, 0, w, lid], fill=(0, 0, 0))
        d.rectangle([0, h - lid, w, h], fill=(0, 0, 0))
        return img.filter(ImageFilter.GaussianBlur(10 * (1 - k))) if k < 1 else img
    if kind in ("whip", "whip_left") and lt < 0.22:
        k = 1 - lt / 0.22
        w, h = img.size
        shift = int(w * 0.35 * k) * (1 if kind == "whip" else -1)
        small = img.resize((max(1, w // 8), h)).resize((w, h))  # horizontal smear
        moved = Image.new("RGB", img.size)
        moved.paste(small, (shift, 0))
        return Image.blend(img, moved, k)
    if kind == "fade" and lt < 0.4:
        return Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease(lt / 0.4))
    return img
