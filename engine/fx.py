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


def flashlight(img, x, y, r=260, darkness=0.82):
    """Everything outside a soft circle around (x, y) (logical px) goes dark."""
    size = img.size
    key = ("fl", size, int(r))
    if key not in _cache:
        m = Image.new("L", (int(r * 4 * SS / 2), int(r * 4 * SS / 2)), 0)
        ImageDraw.Draw(m).ellipse([m.size[0] * 0.25, m.size[1] * 0.25, m.size[0] * 0.75, m.size[1] * 0.75], fill=255)
        _cache[key] = m.filter(ImageFilter.GaussianBlur(r * SS * 0.18))
    spot = _cache[key]
    mask = Image.new("L", size, 0)
    mask.paste(spot, (int(x * SS - spot.size[0] / 2), int(y * SS - spot.size[1] / 2)))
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
        if len(cur) >= max_words or w[-1:] in ".,!?:;" and len(cur) >= 2:
            chunks.append(" ".join(cur))
            cur = []
    if cur:
        if chunks and len(cur) == 1:
            chunks[-1] += " " + cur[0]
        else:
            chunks.append(" ".join(cur))
    return chunks
