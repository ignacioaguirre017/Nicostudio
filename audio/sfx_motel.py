"""ep036 'Is He Asleep?': extra sound effects (registered into sfx.SFX)."""
import numpy as np
from .sfx import SFX, SR, _rng, env, bandpass, lowpass, norm


def snore(n=2, gap=2.6, deep=1.0):
    """A man snoring in the next bed: a slow rattling in-breath, a soft puff out."""
    tot = int(SR * (n * gap + .5))
    out = np.zeros(tot)
    for i in range(n):
        i0 = int(SR * i * gap)
        d_in = int(SR * 1.2)
        tt = np.arange(d_in) / SR
        rattle = (1 + np.sign(np.sin(2 * np.pi * (28 + 4 * _rng.random()) * tt))) * .5   # the soft palate flapping
        body = bandpass(_rng.normal(0, 1, d_in), 90 * deep, 700) * rattle
        e = np.sin(np.pi * tt / 1.2) ** 1.5
        seg = body * e * .9
        d_out = int(SR * .9)
        to = np.arange(d_out) / SR
        puff = bandpass(_rng.normal(0, 1, d_out), 300, 2200) * np.sin(np.pi * to / .9) ** 2 * .35
        j = min(tot, i0 + d_in)
        out[i0:j] += seg[:j - i0]
        k0 = i0 + d_in + int(SR * .15)
        k1 = min(tot, k0 + d_out)
        if k0 < tot:
            out[k0:k1] += puff[:k1 - k0]
    return norm(lowpass(out, 2500), .7)


def paper(d=0.9):
    """A folded sheet of paper pushed over a carpet (a dry, papery hiss with little catches)."""
    m = int(SR * d)
    tt = np.arange(m) / SR
    x = bandpass(_rng.normal(0, 1, m), 1500, 7000)
    catches = (_rng.random(m) < 40 / SR).astype(float)
    catches = np.convolve(catches, np.exp(-np.arange(int(.01 * SR)) / (.002 * SR)), mode="same")
    e = np.sin(np.pi * np.clip(tt / d, 0, 1)) ** .8
    return norm(x * e * (.5 + .5 * np.sin(tt * 23)) + bandpass(catches * _rng.normal(0, 1, m), 900, 5000) * 2, .6)


SFX.update({"snore": snore, "paper": paper})
