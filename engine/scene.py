"""Turns one shot description (from a story JSON) into a frame."""
from PIL import Image, ImageDraw
from .draw import W, H, SS, Cam, ease, lerp
from . import sets, characters as ch, props, fx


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


def render_frame(spec, t, p, caption_text=None, caption_k=1.0):
    cam = resolve(spec.get("cam", {}), p)
    shake = cam.get("shake", 0.0)
    for at in spec.get("cam", {}).get("hits", []):  # short violent shakes (a knock, a lunge)
        if 0 <= p - at < 0.08:
            shake += 16.0 * (1 - (p - at) / 0.08)
    c = Cam(zoom=cam.get("zoom", 1.0), cx=cam.get("cx", W / 2), cy=cam.get("cy", H / 2), shake=shake, t=t)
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
    img = fx.vignette(img, spec.get("vignette", 0.55))
    fl_a = 0.0
    for at in spec.get("flash_at", []):  # camera-flash: full white that fades out fast
        if p >= at:
            fl_a = max(fl_a, 1.0 - (p - at) / 0.07)
    if fl_a > 0:
        img = Image.blend(img, Image.new("RGB", img.size, (255, 255, 255)), min(1.0, fl_a) * 0.85)
    d = ImageDraw.Draw(img)
    ov = Cam(1.0)  # overlays ignore the scene camera
    for o in overlays:
        draw_overlay(d, ov, o, t, p)
    if caption_text:
        fx.caption(d, caption_text, caption_k)
    img = fx.grain(img, t, amount=8)
    return img
