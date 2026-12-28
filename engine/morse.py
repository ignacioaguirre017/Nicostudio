"""Morse code timing shared by the blinking lights (sets_court) and the decoding overlay (ep029).

A message spec is {"text": "HELP", "unit": 0.1, "t0": 0.3, "loop": true, "gap": 10}:
  unit  seconds per Morse unit (dot = 1 on, dash = 3 on, 1 off between symbols, 3 between letters, 7 between words)
  t0    local shot time (s) where the message starts; before that the lights are off (or `pre` 0..1)
  loop  start again after `gap` units of darkness
The engine keeps the shot's local time in scene.CUR["lt"], so the lights and the letters always agree.
"""
import math

CODE = {"A": ".-", "B": "-...", "C": "-.-.", "D": "-..", "E": ".", "F": "..-.", "G": "--.", "H": "....", "I": "..",
        "J": ".---", "K": "-.-", "L": ".-..", "M": "--", "N": "-.", "O": "---", "P": ".--.", "Q": "--.-", "R": ".-.",
        "S": "...", "T": "-", "U": "..-", "V": "...-", "W": ".--", "X": "-..-", "Y": "-.--", "Z": "--.."}


def schedule(text):
    """(on intervals in units, [(letter index, unit where the letter ends)], total units)."""
    ons, ends, u = [], [], 0.0
    words = text.upper().split()
    li = 0
    for wi, w in enumerate(words):
        for ci, ch in enumerate(w):
            code = CODE.get(ch, "")
            for si, sym in enumerate(code):
                ln = 1 if sym == "." else 3
                ons.append((u, u + ln, li, si))
                u += ln
                if si < len(code) - 1:
                    u += 1
            ends.append((li, u))
            li += 1
            if ci < len(w) - 1:
                u += 3
        if wi < len(words) - 1:
            u += 7
    return ons, ends, u


def _local(spec, tt):
    """Units since the start of the current loop (None before the message starts)."""
    ons, ends, tot = schedule(spec["text"])
    x = (tt - spec.get("t0", 0.0)) / max(1e-4, spec.get("unit", 0.1))
    if x < 0:
        return None, ons, ends, tot
    if spec.get("loop", True):
        x = x % (tot + spec.get("gap", 10))
    return x, ons, ends, tot


def level(spec, tt, attack=0.025, decay=0.07):
    """Brightness 0..1 of the lights at local time tt (an incandescent bulb: quick rise, softer fade)."""
    if spec is None:
        return 0.0
    x, ons, ends, tot = _local(spec, tt)
    if x is None:
        return spec.get("pre", 0.0)
    unit = max(1e-4, spec.get("unit", 0.1))
    a, dcy = attack / unit, decay / unit
    best = 0.0
    for u0, u1, _, _ in ons:
        if x < u0 or x > u1 + dcy * 3:
            continue
        up = min(1.0, (x - u0) / max(1e-4, a))
        down = 1.0 if x <= u1 else math.exp(-(x - u1) / max(1e-4, dcy))
        best = max(best, up * down)
    if not spec.get("loop", True) and x > tot + dcy * 3:
        return spec.get("post", 0.0)
    return best


def decoded(spec, tt):
    """(letters fully received so far as a string with spaces, symbols of the letter being received now)."""
    if spec is None:
        return "", ""
    x, ons, ends, tot = _local(spec, tt)
    text = spec["text"].upper()
    letters = [ch for ch in text if ch != " "]
    if x is None:
        return "", ""
    if spec.get("loop", True) and spec.get("keep", True):
        # after the first pass the full message stays on screen
        raw = (tt - spec.get("t0", 0.0)) / max(1e-4, spec.get("unit", 0.1))
        if raw >= tot:
            return text, ""
    done = sum(1 for li, ue in ends if x >= ue)
    cur = ""
    if done < len(letters):
        cur = "".join(CODE.get(letters[done], "")[si] for u0, u1, li, si in ons if li == done and x >= u0)
    # rebuild with the spaces of the original text
    out, n = "", 0
    for ch in text:
        if n >= done:
            break
        out += ch
        if ch != " ":
            n += 1
    return out, cur


def duration(text, unit):
    return schedule(text)[2] * unit
