"""ep035 'We Won't Go': the carolers' song and the sounds around it (registered into sfx.SFX)."""
import numpy as np
from .sfx import SFX, SR, bandpass, lowpass, norm, _t

# 'We Wish You a Merry Christmas' (traditional English carol, 16th century folk tune, public domain): the verse the carolers
# repeat ("we won't go until we get some") uses the same tune. (freq Hz, beats) in 3/4.
_D4, _E4, _Fs4, _G4, _A4, _B4, _C5 = 293.7, 329.6, 370.0, 392.0, 440.0, 493.9, 523.3
WEWISH = [(_D4, 1), (_G4, 1), (_G4, .5), (_A4, .5), (_G4, .5), (_Fs4, .5), (_E4, 1), (_E4, 1), (_E4, 1),
          (_A4, 1), (_A4, .5), (_B4, .5), (_A4, .5), (_G4, .5), (_Fs4, 1), (_D4, 1), (_D4, 1),
          (_B4, 1), (_B4, .5), (_C5, .5), (_B4, .5), (_A4, .5), (_G4, 1), (_E4, 1), (_D4, .5), (_D4, .5),
          (_E4, 1), (_A4, 1), (_Fs4, 1), (_G4, 3)]


def _voice(f, dur, vowel, vib, seed, breathy=0.0):
    m = int((dur + .3) * SR)
    tt = np.arange(m) / SR
    ff = f * (1 + .007 * np.sin(2 * np.pi * (4.8 + seed % 3 * .3) * tt + seed))
    ph = 2 * np.pi * np.cumsum(ff) / SR
    x = sum(np.sin(k * ph) / k ** 1.5 for k in range(1, 11))
    if vowel == "oo":
        x = bandpass(x, 240, 900, 2) + .3 * bandpass(x, 2200, 2900, 2)
    else:  # "ah"
        x = bandpass(x, 500, 1400, 2) + .45 * bandpass(x, 2300, 3200, 2)
    if breathy > 0:
        x += breathy * bandpass(np.random.default_rng(seed).normal(0, 1, m), 600, 3000) * .15
    e = np.minimum(1, tt / .1) * np.minimum(1, np.maximum(0, dur + .22 - tt) / .22)
    return x * e


def wewish(d=6.0, muffle=0.0, start=0.0, tempo=0.5, voices=5, pitch=1.0, cut=None, hum=False, gain_fall=0.0):
    """The carolers: a small mixed choir (men an octave down) singing the tune on a soft 'oo', a little too slow and perfectly
    together (no breaths between the lines). muffle 0..1 = through walls / glass. start = beat to start from. cut = second where
    every voice stops dead at once (the singing stops mid-note). hum = one old man humming it alone, close. gain_fall 0..1 =
    fades away over the clip (walking off down the street)."""
    n = int(d * SR)
    out = np.zeros(n + SR)
    seq, tt_, i, beat = [], 0.0, 0, 0.0
    L = len(WEWISH)
    while tt_ < d + 1.0:
        f, b = WEWISH[i % L]
        if beat >= start:
            seq.append((tt_, f, b * tempo))
            tt_ += b * tempo
        beat += b
        i += 1
    cfg = [(1.0, "oo", 0), (.5, "oo", 1), (1.0, "oo", 2), (.5, "ah", 3), (1.0, "ah", 4), (.5, "oo", 5)]
    if hum:
        cfg = [(.5, "oo", 7)]
        voices = 1
    for v in range(voices):
        octv, vowel, sd = cfg[v % len(cfg)]
        det = 1.0 + (v - (voices - 1) / 2) * .006
        for at, f, dur in seq:
            x = _voice(f * pitch * det * octv, dur, vowel, 1, sd, breathy=.6 if hum else 0.0)
            i0 = int(at * SR)
            if i0 >= len(out):
                continue
            seg = x[:len(out) - i0]
            out[i0:i0 + len(seg)] += seg
    out = out[:n]
    if hum:
        out = lowpass(out, 1800)
    if muffle > 0:
        out = (1 - muffle) * out + muffle * lowpass(out, 800) * 1.5
    dl = int(.07 * SR)
    out[dl:] += .25 * out[:-dl]
    t = _t(len(out) / SR)
    env = np.minimum(1, t / .25) * np.minimum(1, np.maximum(0, d - t) / .35)
    if gain_fall > 0:
        env *= 1 - gain_fall * np.clip(t / max(.1, d), 0, 1)
    if cut is not None:  # all voices stop dead in the same instant (20 ms)
        env *= np.clip((cut - t) / .02, 0, 1)
    out *= env
    return norm(out, .5)


def breathin(d=1.6, k=1.0):
    """A long, slow, wet inhale through an open mouth (the thing drinking in Nico's breath)."""
    n = int(d * SR)
    t = _t(d)
    rng = np.random.default_rng(31)
    x = bandpass(rng.normal(0, 1, n), 300, 2600)
    x2 = bandpass(rng.normal(0, 1, n), 2500, 6000) * .4
    env = np.sin(np.pi * np.clip(t / d, 0, 1)) ** .7 * (1 + .6 * t / d)
    rattle = 1 + .35 * np.sign(np.sin(2 * np.pi * 38 * t)) * (t / d)
    return norm((x + x2) * env * rattle * k, .6)


def exhale_fog(d=1.6):
    """A long, cold exhale: airy, slow, with a faint hum in it."""
    n = int(d * SR)
    t = _t(d)
    rng = np.random.default_rng(32)
    x = lowpass(bandpass(rng.normal(0, 1, n), 200, 2200), 1800)
    hum = np.sin(2 * np.pi * 98 * t) * .15 + np.sin(2 * np.pi * 147 * t) * .08
    env = np.minimum(1, t / .2) * np.exp(-np.maximum(0, t - .3) * 1.3)
    return norm((x + hum) * env, .6)


SFX.update({"wewish": wewish, "breathin": breathin, "exhale_fog": exhale_fog})
