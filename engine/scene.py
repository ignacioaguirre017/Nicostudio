"""Turns one shot description (from a story JSON) into a frame."""
from PIL import Image, ImageDraw
from .draw import W, H, SS, Cam, ease, lerp
from . import sets, sets_car, sets_house, sets_camp, sets_laundry, sets_lift, sets_cinema, sets_kitchen, sets_farm, sets_xray, sets_toll, sets_aqua, sets_snow, sets_fun, sets_krampus, sets_paper, sets_yule, sets_pub, sets_xmas, sets_bus, sets_elf, sets_gran, sets_deer, sets_bakery, sets_court, sets_garage, sets_stand, sets_terrace, sets_recap, sets_rink, sets_carol, sets_motel, characters as ch, chars_house as chh, chars_camp as chc, chars_laundry as chl, chars_lift as chli, chars_cinema as chci, chars_dog as chd, chars_farm as chfa, chars_xray as chxr, chars_toll as chto, chars_aqua as chaq, chars_fun as chfu, chars_krampus as chkr, chars_mari as chma, chars_xmas as chxm, chars_bus as chbu, chars_elf as chel, chars_gran as chgr, chars_deer as chde, chars_perchta as chpe, chars_court as chco, chars_stand as chst, chars_nye as chny, chars_rink as chrk, chars_carol as chca, chars_motel as chmo, props, fx

sets.SETS.update(sets_car.SETS)
sets.SETS.update(sets_house.SETS)
sets.SETS.update(sets_camp.SETS)
sets.SETS.update(sets_laundry.SETS)
sets.SETS.update(sets_lift.SETS)
sets.SETS.update(sets_cinema.SETS)
sets.SETS.update(sets_kitchen.SETS)
sets.SETS.update(sets_farm.SETS)
sets.SETS.update(sets_xray.SETS)
sets.SETS.update(sets_toll.SETS)
sets.SETS.update(sets_aqua.SETS)
sets.SETS.update(sets_snow.SETS)
sets.SETS.update(sets_fun.SETS)
sets.SETS.update(sets_krampus.SETS)
sets.SETS.update(sets_paper.SETS)
sets.SETS.update(sets_yule.SETS)
sets.SETS.update(sets_pub.SETS)
sets.SETS.update(sets_xmas.SETS)
sets.SETS.update(sets_bus.SETS)
sets.SETS.update(sets_elf.SETS)
sets.SETS.update(sets_gran.SETS)
sets.SETS.update(sets_deer.SETS)
sets.SETS.update(sets_bakery.SETS)
sets.SETS.update(sets_court.SETS)
sets.SETS.update(sets_garage.SETS)
sets.SETS.update(sets_stand.SETS)
sets.SETS.update(sets_terrace.SETS)
sets.SETS.update(sets_recap.SETS)
sets.SETS.update(sets_rink.SETS)
sets.SETS.update(sets_carol.SETS)
sets.SETS.update(sets_motel.SETS)
WORLD = dict(sets_farm.WORLD)  # sets whose actors can stand at world coordinates (wx, wz, wy)
WORLD.update(sets_xray.WORLD)
WORLD.update(sets_toll.WORLD)
WORLD.update(sets_aqua.WORLD)
WORLD.update(sets_snow.WORLD)
WORLD.update(sets_fun.WORLD)
WORLD.update(sets_krampus.WORLD)
WORLD.update(sets_paper.WORLD)
WORLD.update(sets_yule.WORLD)
WORLD.update(sets_pub.WORLD)
WORLD.update(sets_xmas.WORLD)
WORLD.update(sets_bus.WORLD)
WORLD.update(sets_elf.WORLD)
WORLD.update(sets_gran.WORLD)
WORLD.update(sets_deer.WORLD)
WORLD.update(sets_bakery.WORLD)
WORLD.update(sets_court.WORLD)
WORLD.update(sets_garage.WORLD)
WORLD.update(sets_stand.WORLD)
WORLD.update(sets_terrace.WORLD)
WORLD.update(sets_recap.WORLD)
WORLD.update(sets_rink.WORLD)
WORLD.update(sets_carol.WORLD)
WORLD.update(sets_motel.WORLD)
LIGHTS = dict(sets_xray.LIGHTS, **sets_toll.LIGHTS, **sets_aqua.LIGHTS, **sets_snow.LIGHTS, **sets_fun.LIGHTS, **sets_krampus.LIGHTS, **sets_paper.LIGHTS, **sets_yule.LIGHTS, **sets_pub.LIGHTS, **sets_xmas.LIGHTS, **sets_bus.LIGHTS, **sets_elf.LIGHTS, **sets_gran.LIGHTS, **sets_deer.LIGHTS, **sets_bakery.LIGHTS, **sets_court.LIGHTS, **sets_garage.LIGHTS, **sets_stand.LIGHTS, **sets_terrace.LIGHTS, **sets_recap.LIGHTS, **sets_rink.LIGHTS, **sets_carol.LIGHTS, **sets_motel.LIGHTS)  # sets that light their actors: fn(set_kw) -> fn(x, y, z) -> (r, g, b) factor

# the shot being drawn right now (sets that render a film inside the scene need its progress)
CUR = {"p": 0.0, "lt": 0.0, "dur": 4.0}


def val(v, p):
    """A value can be a scalar or [start, end] interpolated over the shot (0..1)."""
    if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v):
        return lerp(v[0], v[1], ease(p))
    if isinstance(v, dict) and "ab" in v:  # {"ab": [a, b], "t": [t0, t1]}: move only inside that window
        t0, t1 = v.get("t", [0.0, 1.0])
        u = max(0.0, min(1.0, (p - t0) / max(1e-6, t1 - t0)))
        return lerp(v["ab"][0], v["ab"][1], u if v.get("lin") else ease(u))  # lin: constant speed (walks)
    if isinstance(v, dict) and "keys" in v:  # {"keys": [[p, value], ...]}: eased from key to key (up, hold, down...)
        ks = v["keys"]
        if p <= ks[0][0]:
            return ks[0][1]
        for (p0, v0), (p1, v1) in zip(ks, ks[1:]):
            if p < p1:
                u = (p - p0) / max(1e-6, p1 - p0)
                return lerp(v0, v1, u if v.get("lin") else ease(u))  # lin: constant speed from key to key (a path)
        return ks[-1][1]
    if isinstance(v, list) and _has_ab(v):  # e.g. a list of hand positions, some of them animated
        return [val(x, p) if (isinstance(x, dict) and ("ab" in x or "keys" in x)) or (isinstance(x, list) and _has_ab(x)) else x for x in v]
    if isinstance(v, list) and v and all(isinstance(x, dict) for x in v):  # a list of groups (the bodies on an X-ray screen)
        return [val(x, p) for x in v]
    if isinstance(v, dict) and any(isinstance(x, dict) and ("ab" in x or "keys" in x) or isinstance(x, list) and _has_ab(x) for x in v.values()):
        return {k: (val(x, p) if isinstance(x, dict) and ("ab" in x or "keys" in x) or isinstance(x, list) and _has_ab(x) else x) for k, x in v.items()}
    if isinstance(v, dict) and any(isinstance(x, dict) and "ab" in x for x in v.values()):
        # a nested group (e.g. set_kw "legs": {...}): only its {"ab"} windows are animated
        return {k: (val(x, p) if isinstance(x, dict) and "ab" in x else x) for k, x in v.items()}
    return v


def _has_ab(v):
    if isinstance(v, dict):
        return "ab" in v or "keys" in v
    if isinstance(v, list):
        return any(_has_ab(x) for x in v)
    return False


POINT_KEYS = ("hl", "hr", "arm_from", "lookxy", "stem_to", "neck_to", "hand_xy", "reach_xy")  # these hold an (x, y) point, never a [start, end] move


def resolve(dct, p):
    return {k: (v if k in POINT_KEYS and isinstance(v, list) and len(v) == 2 and
                all(isinstance(x, (int, float)) for x in v) else val(v, p)) for k, v in dct.items()}


def apply_changes(spec, p):
    """'changes': [{"at": 0.5, "actor": 0, "set": {...}}] switch fields mid-shot."""
    actors = [dict(a) for a in spec.get("actors", [])]
    fronts = [dict(a) for a in spec.get("front_actors", [])]
    set_kw = dict(spec.get("set_kw", {}))
    overlays = [dict(o) for o in spec.get("overlay", [])]
    for chg in spec.get("changes", []):
        if p >= chg["at"]:
            if "actor" in chg:
                actors[chg["actor"]].update(chg["set"])
            elif "front_actor" in chg:
                fronts[chg["front_actor"]].update(chg["set"])
            elif "overlay" in chg:
                overlays[chg["overlay"]].update(chg["set"])
            else:
                set_kw.update(chg["set"])
    spec["_fronts"] = fronts
    return actors, set_kw, overlays


def world_actor(a, cam, p):
    """An actor given in world metres (wx, wz, wy = height of its feet): returns it resolved, with x / y / s on the
    screen for this camera, plus its (X, Y, Z). None if it is behind the lens."""
    a = resolve(a, p)
    X, Y, Z = a.pop("wx"), a.pop("wy", 0.0), a.pop("wz")
    rh = a.pop("ref_h", 0.9)  # height of the point that decides visibility and scale (0.9 = a person's chest; small things lower)
    if cam.depth(X, Y + rh, Z) < 0.15:
        return None, None
    Yp = Y + a.pop("wh", 0.0)  # height of the drawing's anchor above the feet (top views, busts)
    (x, y), k = cam.place(X, Z, Y=Yp)
    dsc = a.pop("dscale", False)  # scale by straight distance (stays the same while the camera tilts / pans past it)
    if abs(cam.f[1]) < 0.9:  # people are upright cards: one scale for the whole body, taken at chest height
        k = cam.F / (max(cam.depth(X, Y + rh, Z), 0.06) * 200.0)
        if dsc:
            import math as _mm
            k = cam.F / (max(_mm.dist(cam.pos, (X, Y + rh, Z)), 0.06) * 200.0)
        if cam.depth(X, Yp, Z) < 0.3:  # feet behind the lens (extreme close-ups): hang the body from its chest
            hd = cam.p(X, Y + rh, Z)
            x, y = hd[0], hd[1] + (Y + rh - Yp) * 200 * k
        if "anchor" in a:  # pin the drawing at this height above its feet (its head): close, tilted cameras
            an = a.pop("anchor")
            k = cam.F / (max(cam.depth(X, Y + an, Z), 0.06) * 200.0)
            hd = cam.p(X, Y + an, Z)
            x, y = hd[0], hd[1] + (an - (Yp - Y)) * 200 * k
    a["x"], a["y"] = x + a.get("x", 0.0), y + a.get("y", 0.0)
    a["s"] = k * a.get("s", 1.0)
    if "hr_at" in a:  # a hand that holds something in the world: {"x", "y", "z", "k"} (k 0..1 = from hanging to holding)
        h = a.pop("hr_at")
        hx, hy = cam.p(h["x"], h["y"], h["z"])
        q = h.get("k", 1.0)
        a["hr"] = (lerp(70, (hx - a["x"]) / a["s"], q), lerp(-112, (hy - a["y"]) / a["s"] - 4, q))
    if "hl_at" in a:  # the same for the left-of-screen hand (ep026: a hand on somebody's shoulder)
        h = a.pop("hl_at")
        hx, hy = cam.p(h["x"], h["y"], h["z"])
        q = h.get("k", 1.0)
        a["hl"] = (lerp(-70, (hx - a["x"]) / a["s"], q), lerp(-112, (hy - a["y"]) / a["s"] - 4, q))
    a["_resolved"] = True
    return a, (X, Y, Z)


def draw_actor(d, c, a, t, p):
    if a.get("_resolved"):  # already resolved by the caller (a layer drawn for a shadow / clip / tint)
        a = dict(a)
        a.pop("_resolved")
    else:
        a = resolve(a, p)
    if "from" in a and p < a["from"] or "until" in a and p > a["until"]:
        return
    if a.get("shade_k", 0) > 0:  # a silhouette in the dusk: the whole figure darkened towards night blue
        from PIL import Image as _I, ImageDraw as _D, ImageChops as _C
        k = a.pop("shade_k")
        img = d._image
        layer = _I.new("RGBA", img.size, (0, 0, 0, 0))
        draw_actor(_D.Draw(layer), c, dict(a, _resolved=True), t, p)
        r, g, b, al = layer.split()
        dark = _I.merge("RGB", (r, g, b))
        tint = _I.new("RGB", img.size, (10, 12, 26))
        dark = _I.blend(dark, tint, min(1.0, k))
        img.paste(dark, (0, 0), al)
        return
    a.pop("shade_k", None)
    tint = a.pop("tint", None)
    if tint is not None and min(tint) < 0.985:  # the light of the place falls on the figure (multiplied colour)
        from PIL import Image as _I, ImageDraw as _D
        img = d._image
        layer = _I.new("RGBA", img.size, (0, 0, 0, 0))
        draw_actor(_D.Draw(layer), c, dict(a, _resolved=True), t, p)
        bb = layer.getbbox()
        if bb:
            part = layer.crop(bb)
            r, g, b, al = part.split()
            r, g, b = (q.point(lambda v, k=k: int(v * min(1.0, k))) for q, k in zip((r, g, b), tint))
            img.paste(_I.merge("RGB", (r, g, b)), bb[:2], al)
        return
    if "silhouette" in a and a["silhouette"] <= 0:
        return
    if a.get("silhouette", 0) > 0:  # a shadow cast on a wall: the figure as a soft dark shape
        from PIL import Image as _I, ImageDraw as _D, ImageFilter as _F
        k = a.pop("silhouette")
        blur = a.pop("sil_blur", 3.0)
        col = tuple(a.pop("sil_col", (14, 6, 8)))
        img = d._image
        layer = _I.new("RGBA", img.size, (0, 0, 0, 0))
        draw_actor(_D.Draw(layer), c, dict(a, _resolved=True), t, p)
        al = layer.split()[3]
        if blur > 0:
            al = al.filter(_F.GaussianBlur(c.s(blur)))
        img.paste(col, (0, 0), al.point(lambda v: int(v * min(1.0, k))))
        return
    for k_ in ("silhouette", "sil_blur", "sil_col"):
        a.pop(k_, None)
    if a.get("_sil_hidden"):
        return
    if "clip_below_y" in a:  # only the part below this line shows (something coming down from under a seat)
        from PIL import Image as _I, ImageDraw as _D
        cy_ = a.pop("clip_below_y")
        img = d._image
        layer = _I.new("RGBA", img.size, (0, 0, 0, 0))
        draw_actor(_D.Draw(layer), c, dict(a, _resolved=True), t, p)
        Y = int(max(0, min(img.size[1], c.p(0, cy_)[1])))
        if Y < img.size[1]:
            part = layer.crop((0, Y, img.size[0], img.size[1]))
            img.paste(part, (0, Y), part)
        return
    if "clip_y" in a:  # only the part above this line shows (someone sitting behind a seat back)
        from PIL import Image as _I, ImageDraw as _D
        cy_ = a.pop("clip_y")
        img = d._image
        layer = _I.new("RGBA", img.size, (0, 0, 0, 0))
        draw_actor(_D.Draw(layer), c, dict(a, _resolved=True), t, p)
        Y = int(max(0, min(img.size[1], c.p(0, cy_)[1])))
        if Y > 0:
            img.paste(layer.crop((0, 0, img.size[0], Y)), (0, 0), layer.crop((0, 0, img.size[0], Y)))
        return
    who = a.pop("who")
    for k in ("from", "until", "over_bar", "refl", "zbias", "noshadow", "sink"):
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
    elif who in chfu.ACTORS:
        chfu.ACTORS[who](d, c, x, y, t, **a)
    elif who in chkr.ACTORS:
        chkr.ACTORS[who](d, c, x, y, t, **a)
    elif who in chel.ACTORS:
        chel.ACTORS[who](d, c, x, y, t, **a)
    elif who in chgr.ACTORS:
        chgr.ACTORS[who](d, c, x, y, t, **a)
    elif who in chco.ACTORS:
        chco.ACTORS[who](d, c, x, y, t, **a)
    elif who in chca.ACTORS:
        chca.ACTORS[who](d, c, x, y, t, **a)
    elif who in chmo.ACTORS:
        chmo.ACTORS[who](d, c, x, y, t, **a)
    elif who in chrk.ACTORS:
        chrk.ACTORS[who](d, c, x, y, t, **a)
    elif who in chny.ACTORS:
        chny.ACTORS[who](d, c, x, y, t, **a)
    elif who in chst.ACTORS:
        chst.ACTORS[who](d, c, x, y, t, **a)
    elif who in chpe.ACTORS:
        chpe.ACTORS[who](d, c, x, y, t, **a)
    elif who in chde.ACTORS:
        chde.ACTORS[who](d, c, x, y, t, **a)
    elif who in chbu.ACTORS:
        chbu.ACTORS[who](d, c, x, y, t, **a)
    elif who == "nico_tab":
        chxm.nico_tab(d, c, x, y, t, **a)
    elif who in chma.ACTORS:
        chma.ACTORS[who](d, c, x, y, t, **a)
    elif who == "kid":
        ch.kid(d, c, x, y, t, **a)
    elif who == "watcher":
        chh.watcher(d, c, x, y, t, **a)
    elif who == "watcher_top":
        chh.watcher_top(d, c, x, y, t, **a)
    elif who == "nico_top":
        chh.nico_top(d, c, x, y, t, **a)
    elif who == "nico_back":
        chh.nico_back(d, c, x, y, t, **a)
    elif who == "emma":
        chh.emma(d, c, x, y, t, **a)
    elif who == "pale":
        chc.pale(d, c, x, y, t, **a)
    elif who == "sleepbag":
        chc.sleepbag(d, c, x, y, t, **a)
    elif who == "dryer_man":
        chl.dryer_man(d, c, x, y, t, **a)
    elif who == "trailcam":
        chc.trailcam(d, c, x, y, t=t, **a)
    elif who == "mimic":
        chli.mimic(d, c, x, y, t, **a)
    elif who == "grip":
        chli.grip(d, c, x, y, **a)
    elif who == "breath":
        chli.breath(d, c, x, y, t, **a)
    elif who == "reel":
        chci.reel(d, c, x, y, t, **a)
    elif who == "nico_rear":
        chci.nico_rear(d, c, x, y, t, **a)
    elif who == "biscuit":
        chd.biscuit(d, c, x, y, t, **a)
    elif who in chfa.ACTORS:
        chfa.ACTORS[who](d, c, x, y, t, **a)
    elif who in chto.ACTORS:
        chto.ACTORS[who](d, c, x, y, t, **a)
    elif who in chxr.ACTORS:
        chxr.ACTORS[who](d, c, x, y, t, **a)
    elif who in chaq.ACTORS:
        chaq.ACTORS[who](d, c, x, y, t, **a)

    elif who == "pov_feet":
        chd.pov_feet(d, c, x, y, t, **a)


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
    elif typ == "band":  # a solid strip (the divider of a split screen)
        from .draw import rect as _r
        _r(d, c, o.get("x0", 0), o["y0"], o.get("x1", 720), o["y1"], fill=tuple(o.get("color", (8, 8, 12))), w=0)
    elif typ == "morse":  # ep029: letters read off blinking lights
        sets_court.morse_overlay(d, c, o, p)
    elif typ == "title":
        props.fit_text(d, c, o["text"], 60, o.get("y", 260) - 60, 660, o.get("y", 260) + 60,
                       color=tuple(o.get("color", (255, 255, 255))), max_px=o.get("px", 60))


def _beat(t, bpm):
    """Heartbeat envelope 0..1 (lub-dub) for the camera pulse."""
    ph = (t * bpm / 60.0) % 1.0
    import math as _m
    return _m.exp(-ph * 14) + 0.6 * _m.exp(-max(0.0, ph - 0.22) * 16) * (ph > 0.22)


def choice_clock(d, o, t_live, p, ss=None):
    """Time-freeze A/B card: A above, a ticking clock in the middle, B below."""
    import math as _m
    from .draw import rrect, circ, line, ell, poly, OUT
    c = Cam(1.0, ss=ss)
    k_a = ease((p - o.get("a_from", 0.05)) / 0.08)
    k_b = ease((p - o.get("b_from", 0.3)) / 0.08)
    k_c = ease((p - o.get("clock_from", 0.0)) / 0.06)
    yellow = (255, 214, 60)
    # clock
    if k_c > 0:
        cx, cy, r = 360, o.get("clock_y", 620), 118 * (0.6 + 0.4 * k_c)
        circ(d, c, cx, cy, r + 14, fill=(20, 20, 26), w=6)
        circ(d, c, cx, cy, r, fill=(242, 240, 232), w=5)
        total = o.get("seconds", 10)
        el = max(0.0, t_live - o.get("_t0", 0.0))
        left = max(0.0, 1.0 - el / total)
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
    card(o.get("b_y", 910), "B", o["b"], k_b, False)
    k_t = ease((p - o.get("cta_from", 0.6)) / 0.08)
    if k_t > 0 and o.get("cta"):
        cy_ = o.get("cta_y", 1155)
        props.fit_text(d, c, o["cta"], 60, cy_ - 45, 660, cy_ + 45, color=yellow, max_px=58)


def render_frame(spec, t, p, caption_text=None, caption_k=1.0, lt=None, dur=None, ss=None, only_actor=None):
    """only_actor=("actors"|"front_actors"|"top_actors", i): draw just that actor on black (tools/qc.py masks)."""
    ss = ss or SS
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
    c = Cam(zoom=zoom, cx=cx, cy=cy, shake=shake, t=t, ss=ss)
    img = Image.new("RGB", (W * ss, H * ss), (0, 0, 0))
    d = ImageDraw.Draw(img)
    actors, set_kw, overlays = apply_changes(spec, p)
    prev_cur = dict(CUR)
    CUR.update(p=p, lt=lt if lt is not None else 0.0, dur=dur or 4.0, ss=ss, t=t)
    tops = spec.get("top_actors", [])
    cast, wcam = [], None
    if spec["set"] in WORLD:  # actors standing in the 3D world
        wcam = WORLD[spec["set"]](resolve(set_kw, p))
        lit = LIGHTS[spec["set"]](resolve(set_kw, p)) if spec["set"] in LIGHTS and only_actor is None else None

        def _to_screen(lst):
            out = []
            for a in lst:
                if "wx" in a:
                    b, pos = world_actor(a, wcam, p)
                    if b and lit and "tint" not in b:
                        b["tint"] = lit(pos[0], pos[1] + 1.2, pos[2])
                    out.append(dict(b, _world=pos) if b else {"who": "nico", "until": -1.0, "_resolved": True})
                else:
                    out.append(a)
            return out
        actors, spec["_fronts"], tops = _to_screen(actors), _to_screen(spec["_fronts"]), _to_screen(tops)
    if only_actor is not None:
        group, idx = only_actor
        lst = {"actors": actors, "front_actors": spec.get("_fronts", [])}.get(group, tops)
        if idx < len(lst):
            a = dict(lst[idx])
            a.pop("_world", None)
            draw_actor(d, c, a, t, p)
        CUR.clear()
        CUR.update(prev_cur)
        return img
    layers = sets.SETS[spec["set"]]
    back, front = layers[0], layers[1]
    top = layers[2] if len(layers) > 2 else None
    if wcam is not None:
        def _drawer(a):
            fn = lambda: draw_actor(d, c, a, t, p)
            fn._draw = lambda dd: draw_actor(dd, c, dict(a), t, p)  # the same actor drawn onto another layer (sets_pub)
            fn._actor = a
            return fn
        cast = [(*a["_world"], _drawer({k: v for k, v in a.items() if k != "_world"})) for a in actors if a.get("_world")]
        actors = [a for a in actors if not a.get("_world")]
        back(d, c, t, _cast=cast, **resolve(set_kw, p))
    else:
        back(d, c, t, **resolve(set_kw, p))
    insets = spec.get("inset")
    if insets:
        lt_in = lt
        if fr is not None and lt is not None and dur and p >= fr.get("from", 0.0):
            lt_in = fr.get("from", 0.0) * dur  # frozen: the camera clock stops too
        for ins in (insets if isinstance(insets, list) else [insets]):
            _paste_inset(img, c, ins, t, p, lt_in, dur)
        d = ImageDraw.Draw(img)
    for a in actors:
        draw_actor(d, c, a, t, p)
    if front:
        front(d, c, t, **resolve(set_kw, p))
    for a in spec.get("_fronts", spec.get("front_actors", [])):
        draw_actor(d, c, {k: v for k, v in a.items() if k != "_world"}, t, p)
    if top:
        top(d, c, t, **resolve(set_kw, p))
    for a in tops:
        draw_actor(d, c, {k: v for k, v in a.items() if k != "_world"}, t, p)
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
        img = fx.flashlight(img, sx / ss, sy / ss, r=fl.get("r", 260) * c.z, darkness=fl.get("dark", 0.85), ss=ss)
    img = fx.vignette(img, spec.get("vignette", 0.55) + 0.25 * beat)
    fl_ = spec.get("film")  # old black-and-white film look (the movie on the screen)
    if fl_ is not None:
        img = fx.film(img, t, k=val(fl_.get("k", 1.0), p), scratches=fl_.get("scratches", 1.0), seed=fl_.get("seed", 0))
    nv = spec.get("nightvision")
    if nv:
        gl = _glitch_k(nv.get("glitch", []), p, dur)
        img = fx.nightvision(img, 0.0 if nv.get("still") else t, fisheye=nv.get("fisheye", 0.16), glitch=gl)
        if nv.get("hud") and not spec.get("_inner"):
            h = nv["hud"]
            fx.hud(img, (0, 0, img.size[0], img.size[1]), h.get("label", ""), h.get("time", "11:52:00 PM"),
                   0.0 if h.get("still") else (lt or 0.0) + h.get("t0", 0.0), style=h.get("style", "cam"),
                   extra=h.get("extra", ""))
    ph = spec.get("peephole")  # looking out through the front door's viewer (ep026)
    if ph:
        img = sets_gran.peephole(img, k=val(ph.get("k", 1.0), p))
    ge = spec.get("glasseye")  # looking through the skull's old green glass eye
    if ge:
        img = fx.glasseye(img, t, k=ge.get("k", 1.0), r=ge.get("r", .44))
    if frozen_k > 0:  # frozen time: colour drains to a cold blue-grey
        from PIL import ImageOps
        g = ImageOps.grayscale(img).convert("RGB")
        g = Image.blend(g, Image.new("RGB", g.size, (40, 60, 110)), 0.18)
        fdim = fr.get("dim", 1.0)
        img = Image.blend(img, g, 0.85 * frozen_k * fdim)
        img = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), 0.3 * frozen_k * fdim)  # cards stay readable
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
    ov = Cam(1.0, ss=ss)  # overlays ignore the scene camera
    for o in overlays:
        if o.get("type") == "choice_clock":
            o = dict(o)
            o["_t0"] = t_live - (lt or 0.0) + o.get("clock_from", 0.0) * (dur or 0.0)
            choice_clock(d, o, t_live, p, ss)
            continue
        draw_overlay(d, ov, o, t, p)
    if caption_text:
        fx.caption(d, caption_text, caption_k, y=spec.get("cap_y", 0.25))
    if not spec.get("_inner"):
        img = fx.grain(img, t, amount=8)
    CUR.clear()
    CUR.update(prev_cur)
    return img


def _glitch_k(ps, p, dur):
    """Strength of a camera-switch glitch: 1 right at each listed p, gone after about 0.25 s."""
    k = 0.0
    span = 0.25 / max(0.5, dur or 4.0)
    for at in ps:
        if 0 <= p - at < span:
            k = max(k, 1.0 - (p - at) / span)
    return k


def _paste_inset(img, c, ins, t, p, lt, dur):
    """Screen inside the screen: render another shot (a camera feed) and paste it into rect (logical coords of
    this shot, moved by its camera). crop = part of the inner frame to show. off_at = p where the screen
    is switched off (the picture collapses into a line, then black)."""
    if ins.get("from", 0.0) > p or ins.get("until", 2.0) < p:
        return
    x0, y0, x1, y1 = ins["rect"]
    X0, Y0 = c.p(x0, y0)
    X1, Y1 = c.p(x1, y1)
    bw, bh = int(X1 - X0), int(Y1 - Y0)
    if bw < 4 or bh < 4:
        return
    off = ins.get("off_at")
    lt_ = lt or 0.0
    if off is not None and p >= off:
        k = (p - off) * (dur or 4.0) / 0.18  # collapse lasts 0.18 s
        if k >= 1.0:
            return
    inner = dict(ins["shot"])
    inner["_inner"] = True
    sub = render_frame(inner, t, p, lt=lt, dur=dur, ss=1)
    cx0, cy0, cx1, cy1 = ins.get("crop") or _cover_crop(bw / bh)
    sub = sub.crop((int(cx0), int(cy0), int(cx1), int(cy1))).resize((bw, bh), Image.BILINEAR)
    if ins.get("flip"):  # a mirror shows the world reversed (ep030's rear-view mirror)
        from PIL import ImageOps
        sub = ImageOps.mirror(sub)
    nv = inner.get("nightvision") or {}
    h = ins.get("hud") or nv.get("hud")
    if h:
        fx.hud(sub, (0, 0, bw, bh), h.get("label", ""), h.get("time", "11:52:00 PM"),
               0.0 if h.get("still") else lt_ + h.get("t0", 0.0), style=h.get("style", "cam"), extra=h.get("extra", ""))
    if off is not None and p >= off:
        k = (p - off) * (dur or 4.0) / 0.18
        from PIL import ImageEnhance
        sq = max(2, int(bh * (1 - min(1.0, k * 1.4))))
        sw = max(2, int(bw * (1 - max(0.0, k - 0.6) / 0.4)))
        sub2 = ImageEnhance.Brightness(sub.resize((sw, sq))).enhance(1 + 2 * k)
        canvas = Image.new("RGB", (bw, bh), (6, 8, 8))
        canvas.paste(sub2, ((bw - sw) // 2, (bh - sq) // 2))
        sub = canvas
    img.paste(sub, (int(X0), int(Y0)))


def _cover_crop(aspect):
    """Centre crop of the 720x1280 inner frame with the given width/height aspect."""
    if aspect >= W / H:
        h = W / aspect
        return (0, (H - h) / 2, W, (H + h) / 2)
    w = H * aspect
    return ((W - w) / 2, 0, (W + w) / 2, H)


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
        shift = int(w * 0.35 * k * k) * (1 if kind == "whip" else -1)
        from PIL import ImageOps as _IO
        small = img.resize((max(1, int(w / (1 + 46 * k))), h)).resize((w, h), Image.BILINEAR)  # horizontal smear, one picture (no ghost)
        moved = Image.new("RGB", img.size)
        moved.paste(_IO.mirror(small), (shift - w if shift > 0 else shift + w, 0))  # it goes on past its edges (no black bar)
        moved.paste(small, (shift, 0))
        return moved
    if kind == "fade" and lt < 0.4:
        return Image.blend(Image.new("RGB", img.size, (0, 0, 0)), img, ease(lt / 0.4))
    return img
