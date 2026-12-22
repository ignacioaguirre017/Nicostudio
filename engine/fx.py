"""Whole-frame effects: lighting, vignette, flashlight, grain, captions."""
import math, random
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from .draw import W, H, SS
from . import props

_cache = {}


def _vig_mask(size):
    if ("vig", size) not in _cache:
        w, h = size
        m = Image.new("L", size, 0)
        ImageDraw.Draw(m).ellipse([-w * 0.3, -h * 0.12, w * 1.3, h * 1.12], fill=255)
        _cache[("vig", size)] = m.filter(ImageFilter.GaussianBlur(w * 0.14))
    return _cache[("vig", size)]


def vignette(img, strength=0.55):
    if strength <= 0:
        return img
    dark = Image.blend(img, Image.new("RGB", img.size, (0, 0, 0)), strength)
    return Image.composite(img, dark, _vig_mask(img.size))


def light(img, k):
    """k < 1 darkens the scene (night), with a blue tint in the shadows."""
    if abs(k - 1.0) < 1e-3:
        return img
    dark = Image.new("RGB", img.size, (4, 6, 14))
    return Image.blend(dark, img, max(0.0, min(1.0, k)))


def flashlight(img, x, y, r=260, darkness=0.82, ss=None):
    """Everything outside a soft circle around (x, y) (logical px) goes dark."""
    ss = ss or SS
    size = img.size
    key = ("fl", size, int(r), ss)
    if key not in _cache:
        m = Image.new("L", (int(r * 4 * ss / 2), int(r * 4 * ss / 2)), 0)
        ImageDraw.Draw(m).ellipse([m.size[0] * 0.25, m.size[1] * 0.25, m.size[0] * 0.75, m.size[1] * 0.75], fill=255)
        _cache[key] = m.filter(ImageFilter.GaussianBlur(r * ss * 0.18))
    spot = _cache[key]
    mask = Image.new("L", size, 0)
    mask.paste(spot, (int(x * ss - spot.size[0] / 2), int(y * ss - spot.size[1] / 2)))
    dark = Image.blend(img, Image.new("RGB", size, (0, 0, 0)), darkness)
    return Image.composite(img, dark, mask)


def grain(img, t, amount=10):
    size = img.size
    k = int(t * 12) % 4
    key = ("gr", size, k)
    if key not in _cache:
        rnd = random.Random(k)
        n = Image.effect_noise((size[0] // 4, size[1] // 4), 40).resize(size)
        _cache[key] = n.convert("RGB")
    noise = _cache[key]
    return Image.blend(img, ImageChops.add(img, noise, scale=1.0, offset=-128), amount / 255.0)


def flicker(t, seed=0, strength=0.5):
    r = random.Random(int(t * 14) + seed * 1000)
    return 1.0 if r.random() > 0.2 else 1.0 - strength


# ------------------------------------------------------------------ captions
YELLOW = (255, 214, 60)


def caption(d, text, k=1.0, y=0.25):
    """Draw one caption chunk. Words wrapped in *stars* are highlighted."""
    if not text:
        return
    toks, hl = [], False
    for w in text.split():
        start = w.startswith("*")
        if start:
            hl = True
        toks.append((w.replace("*", ""), YELLOW if hl else (255, 255, 255)))
        if w.rstrip(".,!?:;'\"").endswith("*"):
            hl = False
    px = 52 * SS
    f = props.font(px)
    sp = 16 * SS
    maxw = (W - 70) * SS
    while True:
        widths = [d.textlength(w, font=f) for w, _ in toks]
        lines, cur, cw = [], [], 0
        for tok, wd in zip(toks, widths):
            if cur and cw + wd + sp > maxw:
                lines.append(cur)
                cur, cw = [], 0
            cur.append((tok, wd))
            cw += wd + sp
        lines.append(cur)
        if len(lines) <= 2 or px < 34 * SS:
            break
        px *= 0.9
        f = props.font(px)
    y0 = H * y * SS - (1 - k) * 12 * SS - (len(lines) - 1) * px * 0.6
    for li, ln in enumerate(lines):
        tw = sum(wd for _, wd in ln) + sp * (len(ln) - 1)
        x = (W * SS - tw) / 2
        for (w, col), wd in ln:
            d.text((x, y0 + li * px * 1.15), w, font=f, fill=col, stroke_width=int(7 * SS), stroke_fill=(0, 0, 0))
            x += wd + sp


def chunk_line(text, max_words=4):
    """Split a narration line into short caption chunks, preferring punctuation."""
    words = text.split()
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if w.strip("*") in ("Mr.", "Mrs.", "Dr."):  # never leave a title hanging without its name
            continue
        if len(cur) >= max_words or w[-1:] in ".,!?:;" and len(cur) >= 2:
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        if chunks and len(cur) == 1:
            chunks[-1] += " " + cur[0]
        else:
            chunks.append(" ".join(cur))
    out, open_ = [], False  # a *highlight* that runs over several chunks stays highlighted in all of them
    for ch in chunks:
        n = ch.count("*")
        out.append(("*" if open_ else "") + ch)
        if n % 2:
            open_ = not open_
    return out


# ------------------------------------------------------------------ night vision (nanny cams, ep007)
def _fisheye_map(size, k):
    import numpy as np
    key = ("fish", size, round(k, 3))
    if key not in _cache:
        w, h = size
        ys, xs = np.mgrid[0:h, 0:w].astype(np.float32)
        R = math.hypot(w / 2, h / 2)  # corners stay put, the middle bulges towards the lens
        u = (xs - w / 2) / R
        v = (ys - h / 2) / R
        r2 = u * u + v * v
        f = 1 + k * (r2 - 1)
        sx = (u * f) * R + w / 2
        sy = (v * f) * R + h / 2
        valid = (sx >= 0) & (sx < w - 1) & (sy >= 0) & (sy < h - 1)
        _cache[key] = (np.clip(sx, 0, w - 1).astype(np.int32), np.clip(sy, 0, h - 1).astype(np.int32), valid)
    return _cache[key]


def nightvision(img, t, fisheye=0.16, glitch=0.0, seed=0):
    """Infrared nanny-cam look: grey-green monochrome, bright eye-shine bloom, scanlines, noise, fisheye.
    glitch 0..1 tears the picture into shifted bands with static (camera switching)."""
    import numpy as np
    from PIL import ImageOps
    g = ImageOps.grayscale(img)
    a = np.asarray(g).astype(np.float32) / 255.0
    a = np.clip((a ** 0.72) * 1.12 - 0.02, 0, 1)
    bright = Image.fromarray((np.clip((a - 0.9) / 0.1, 0, 1) * 255).astype(np.uint8))
    bl = np.asarray(bright.filter(ImageFilter.GaussianBlur(img.size[0] / 70))).astype(np.float32) / 255.0
    a = np.clip(a + bl * 0.8, 0, 1)
    h, w = a.shape
    rows = (np.arange(h) // max(1, h // 640)) % 2 == 0
    a[rows] *= 0.9  # scanlines
    rnd = np.random.default_rng(abs(int(t * 15) + seed))
    noise = rnd.normal(0, 0.045, (h // 4, w // 4)).astype(np.float32)
    a = np.clip(a + np.kron(noise, np.ones((4, 4), np.float32)), 0, 1)
    if glitch > 0:
        nb = 6
        for i in range(nb):
            y0 = int(rnd.random() * h)
            y1 = min(h, y0 + int(rnd.random() * h * 0.08 * glitch + 4))
            a[y0:y1] = np.roll(a[y0:y1], int((rnd.random() - 0.5) * w * 0.3 * glitch), axis=1)
        a = np.clip(a * (1 - 0.5 * glitch) + rnd.random((h, w)).astype(np.float32) * 0.5 * glitch, 0, 1)
    rgb = np.stack([a * 0.80, a * 1.0, a * 0.82], axis=-1)
    if fisheye > 0:
        sx, sy, valid = _fisheye_map((w, h), fisheye)
        rgb = rgb[sy, sx] * valid[..., None]
    out = Image.fromarray((rgb * 255).astype(np.uint8))
    return vignette(out, 0.45)


def hud(img, box, label="CAM 1", time_str="11:52:00 PM", lt=0.0, rec=True, style="cam", extra=""):
    """Camera overlay inside box (pixel coords): REC dot, battery, camera name, running clock.
    style 'trail': a trail-camera photo stamp instead (black info bar along the bottom: name, temperature,
    moon, date, time)."""
    d = ImageDraw.Draw(img)
    if style == "trail":
        x0, y0, x1, y1 = [int(v) for v in box]
        bw, bh = x1 - x0, y1 - y0
        px = max(9, int(bw * 0.032))
        f = props.font(px)
        barh = int(px * 1.9)
        d.rectangle([x0, y1 - barh, x1, y1], fill=(0, 0, 0))
        col = (236, 236, 236)
        m = int(px * 0.6)
        ty = y1 - barh + (barh - px) // 2 - 1
        d.text((x0 + m, ty), label, font=f, fill=col)
        tw = d.textlength(time_str, font=f)
        d.text((x1 - m - tw, ty), time_str, font=f, fill=col)
        if extra:
            lw = d.textlength(label, font=f)
            d.text((x0 + m + lw + px * 1.2, ty), extra, font=f, fill=col)
        return
    x0, y0, x1, y1 = [int(v) for v in box]
    bw = x1 - x0
    px = max(10, int(bw * 0.045))
    f = props.font(px)
    m = int(bw * 0.04)
    col = (225, 240, 225)
    if rec and (lt % 1.0) < 0.6:
        r = px * 0.38
        d.ellipse([x0 + m, y0 + m + px * 0.15, x0 + m + 2 * r, y0 + m + px * 0.15 + 2 * r], fill=(255, 40, 40))
    d.text((x0 + m + px * 0.95, y0 + m), "REC", font=f, fill=col, stroke_width=max(1, px // 10), stroke_fill=(0, 0, 0))
    bx = x1 - m - px * 2.2  # battery
    d.rectangle([bx, y0 + m + px * 0.15, bx + px * 1.9, y0 + m + px * 0.95], outline=col, width=max(1, px // 8))
    d.rectangle([bx + px * 1.9, y0 + m + px * 0.4, bx + px * 2.1, y0 + m + px * 0.7], fill=col)
    d.rectangle([bx + px * 0.2, y0 + m + px * 0.32, bx + px * 1.2, y0 + m + px * 0.78], fill=col)
    d.text((x0 + m, y1 - m - px * 1.1), label, font=f, fill=col, stroke_width=max(1, px // 10), stroke_fill=(0, 0, 0))
    try:
        hms, ap = time_str.split()
        hh, mm, ss = (int(v) for v in hms.split(":"))
        tot = hh * 3600 + mm * 60 + ss + int(lt)
        hh, mm, ss = (tot // 3600 - 1) % 12 + 1, (tot // 60) % 60, tot % 60
        txt = f"{hh}:{mm:02d}:{ss:02d} {ap}"
    except ValueError:
        txt = time_str
    tw = d.textlength(txt, font=f)
    d.text((x1 - m - tw, y1 - m - px * 1.1), txt, font=f, fill=col, stroke_width=max(1, px // 10), stroke_fill=(0, 0, 0))


# ------------------------------------------------------------------ old black-and-white film (ep011)
def film(img, t, k=1.0, scratches=1.0, seed=0, weave=True):
    """An old black-and-white print: grey with a faint silver tone, hard contrast, a gentle projector
    flicker, thin vertical scratches and dust that change 12 times a second, heavy grain and a dark gate."""
    import numpy as np
    from PIL import ImageOps
    if k <= 0:
        return img
    step = int(t * 12)
    rnd = random.Random(step * 7 + seed)
    g = np.asarray(ImageOps.grayscale(img)).astype(np.float32) / 255.0
    g = np.clip((g - 0.5) * 1.25 + 0.52, 0, 1)
    g *= 0.94 + 0.06 * rnd.random()  # flicker (small: it must read as film, not as a glitch)
    h, w = g.shape
    nz = np.random.default_rng(step + seed).normal(0, 0.05, (h // 3 + 1, w // 3 + 1)).astype(np.float32)
    g = np.clip(g + np.kron(nz, np.ones((3, 3), np.float32))[:h, :w], 0, 1)
    out = Image.fromarray((g * 255).astype(np.uint8))
    d = ImageDraw.Draw(out)
    if scratches > 0:
        for i in range(rnd.randint(1, 3)):
            x = rnd.random() * w
            col = 235 if rnd.random() < 0.6 else 20
            y0 = rnd.random() * h * 0.3
            d.line([(x, y0), (x + rnd.uniform(-3, 3), y0 + h * rnd.uniform(0.4, 0.9))], fill=col,
                   width=max(1, int(w / 700)))
        for i in range(rnd.randint(2, 6)):
            x, y = rnd.random() * w, rnd.random() * h
            r = rnd.uniform(1, 3.5) * w / 720
            d.ellipse([x - r, y - r, x + r, y + r * rnd.uniform(0.6, 2.2)], fill=12 if rnd.random() < 0.7 else 240)
    rgb = Image.merge("RGB", (out, out.point(lambda v: int(v * 0.985)), out.point(lambda v: int(v * 0.95))))
    rgb = vignette(rgb, 0.5)
    if k < 1:
        rgb = Image.blend(img, rgb, k)
    return rgb


def glasseye(img, t, k=1.0, r=0.44, seed=0):
    """Looking out through the old green bottle-glass eye of the skull: the world bulges and turns bottle green,
    a little bubbly and blurred, inside a round socket of bone (r = radius as a fraction of the width)."""
    import numpy as np
    from PIL import ImageDraw
    w, h = img.size
    a = np.asarray(img).astype(np.float32) / 255.0
    sx, sy, valid = _fisheye_map((w, h), 0.32)
    a = a[sy, sx] * valid[..., None]
    lum = a.mean(axis=2, keepdims=True)
    green = np.concatenate([lum * .55 + a[..., :1] * .15, lum * 1.05 + a[..., 1:2] * .2, lum * .6 + a[..., 2:3] * .1], axis=2)
    a = a * (1 - .85 * k) + green * .85 * k
    out = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w / 900))
    # bubbles in the glass
    d = ImageDraw.Draw(out, "RGBA")
    rng = np.random.default_rng(seed)
    for i in range(18):
        bx, by = rng.random() * w, h * .2 + rng.random() * h * .6
        br = w * (.004 + .012 * rng.random())
        d.ellipse([bx - br, by - br, bx + br, by + br], outline=(200, 255, 210, 70), width=max(1, int(w / 700)))
    # the socket: everything outside a wobbly round hole is the dark inside of the skull, rimmed with bone
    m = Image.new("L", (w, h), 0)
    md = ImageDraw.Draw(m)
    cx, cy, R = w / 2, h * .47, w * r
    pts = [(cx + math.cos(q) * R * (1 + .05 * math.sin(q * 5 + 1)) * 1.08, cy + math.sin(q) * R * (1 + .05 * math.sin(q * 3)) * 1.25)
           for q in [i / 48 * 2 * math.pi for i in range(48)]]
    md.polygon(pts, fill=255)
    m = m.filter(ImageFilter.GaussianBlur(w / 160))
    dark = Image.new("RGB", (w, h), (14, 10, 8))
    res = Image.composite(out, dark, m)
    d2 = ImageDraw.Draw(res)
    d2.line(pts + [pts[0]], fill=(150, 136, 108), width=int(w / 40))
    d2.line(pts + [pts[0]], fill=(60, 50, 40), width=int(w / 160))
    return vignette(res, .3)
