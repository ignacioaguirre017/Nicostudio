"""Sound effects synthesised from scratch (no licences to worry about)."""
import numpy as np
from scipy import signal

SR = 44100
_rng = np.random.default_rng(7)


def _t(d):
    return np.arange(int(d * SR)) / SR


def env(n, a=0.005, r=None, hold=None):
    t = np.arange(n) / SR
    e = np.minimum(1.0, t / max(a, 1e-4))
    if r:
        e = e * np.exp(-t / r)
    return e


def bandpass(x, lo, hi, order=3):
    b, a = signal.butter(order, [lo / (SR / 2), hi / (SR / 2)], btype="band")
    return signal.lfilter(b, a, x)


def lowpass(x, f, order=3):
    b, a = signal.butter(order, f / (SR / 2), btype="low")
    return signal.lfilter(b, a, x)


def norm(x, peak=0.9):
    m = np.max(np.abs(x)) or 1.0
    return x / m * peak


def static(d=1.0):
    n = int(d * SR)
    x = bandpass(_rng.normal(0, 1, n), 800, 6000)
    crack = (_rng.random(n) > 0.9993) * _rng.normal(0, 6, n)
    am = 0.6 + 0.4 * np.sin(2 * np.pi * 3.1 * _t(d)) * np.sin(2 * np.pi * 0.7 * _t(d))
    e = np.minimum(1, _t(d) / 0.05) * np.minimum(1, (d - _t(d)) / 0.1)
    return norm((x * am + crack) * e, 0.5)


def creak(d=1.2, f0=95):
    t = _t(d)
    f = f0 + 25 * np.sin(2 * np.pi * 0.9 * t) + _rng.normal(0, 4, len(t)).cumsum() * 0.02
    ph = 2 * np.pi * np.cumsum(f) / SR
    saw = signal.sawtooth(ph) * (0.6 + 0.4 * (np.sin(2 * np.pi * 13 * t) > 0))
    x = bandpass(saw, 150, 2500)
    e = np.sin(np.pi * t / d) ** 0.6
    return norm(x * e, 0.6)


def step(heavy=1.0):
    n = int(0.25 * SR)
    t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (60 + 40 * np.exp(-t * 30)) * t) * np.exp(-t * 18)
    scuff = lowpass(_rng.normal(0, 1, n), 1500) * np.exp(-t * 40) * 0.4
    return norm(thump + scuff, 0.8 * heavy)


def footsteps(n=4, gap=0.7, heavy=1.0, above=False):
    out = np.zeros(int((n * gap + 0.4) * SR))
    for i in range(n):
        s = step(heavy)
        if above:
            s = lowpass(s, 400)
        i0 = int(i * gap * SR)
        out[i0:i0 + len(s)] += s
    return norm(out, 0.7 * heavy)


def knock(n=3, gap=0.55):
    out = np.zeros(int((n * gap + 0.4) * SR))
    for i in range(n):
        m = int(0.18 * SR)
        t = np.arange(m) / SR
        k = (np.sin(2 * np.pi * 110 * t) + 0.5 * np.sin(2 * np.pi * 230 * t)) * np.exp(-t * 35)
        k += bandpass(_rng.normal(0, 1, m), 300, 3000) * np.exp(-t * 60) * 0.6
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += k
    return norm(out, 0.9)


def slam():
    n = int(1.2 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 50 * t) * np.exp(-t * 6) + lowpass(_rng.normal(0, 1, n), 900) * np.exp(-t * 12)
    return norm(x, 1.0)


def breath(d=2.4, n=2, fast=False):
    """Nico breathing (he never speaks)."""
    out = np.zeros(int(d * SR))
    seg = d / n
    for i in range(n):
        m = int(seg * SR * 0.8)
        t = np.arange(m) / SR
        x = bandpass(_rng.normal(0, 1, m), 400, 2500 if not fast else 3500)
        e = np.sin(np.pi * t / (m / SR)) ** 2
        i0 = int(i * seg * SR)
        out[i0:i0 + m] += x * e * (1.0 if i % 2 == 0 else 0.7)
    return norm(out, 0.35)


def gasp():
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = bandpass(_rng.normal(0, 1, n), 700, 4000) * np.exp(-((t - 0.12) ** 2) / 0.004)
    return norm(x, 0.55)


def heartbeat(n=4, bpm=90):
    gap = 60 / bpm
    out = np.zeros(int((n * gap + 0.5) * SR))
    for i in range(n):
        for off, a in ((0, 1.0), (0.22, 0.7)):
            m = int(0.2 * SR)
            t = np.arange(m) / SR
            b = np.sin(2 * np.pi * 48 * t) * np.exp(-t * 22) * a
            i0 = int((i * gap + off) * SR)
            out[i0:i0 + m] += b
    return norm(out, 0.9)


def buzz(n=2):
    out = np.zeros(int((n * 0.7 + 0.2) * SR))
    for i in range(n):
        m = int(0.4 * SR)
        t = np.arange(m) / SR
        b = np.sin(2 * np.pi * 170 * t) * (signal.square(2 * np.pi * 28 * t) > 0)
        i0 = int(i * 0.7 * SR)
        out[i0:i0 + m] += lowpass(b, 800)
    return norm(out, 0.45)


def click():
    n = int(0.06 * SR)
    t = np.arange(n) / SR
    return norm(_rng.normal(0, 1, n) * np.exp(-t * 200), 0.5)


def sting(d=2.5, low=True):
    t = _t(d)
    fs = (55, 58.3, 82.4, 116.5) if low else (220, 233, 311)
    x = sum(np.sin(2 * np.pi * f * t + np.sin(2 * np.pi * 0.3 * t)) for f in fs)
    x += bandpass(_rng.normal(0, 1, len(t)), 2000, 8000) * 0.2
    e = np.minimum(1, t / 0.01) * np.exp(-t * 1.3)
    return norm(x * e, 0.9)


def riser(d=3.0):
    t = _t(d)
    f = 120 + 900 * (t / d) ** 2
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.5 + bandpass(_rng.normal(0, 1, len(t)), 1000, 7000) * 0.4
    return norm(x * (t / d) ** 1.5, 0.6)


def whoosh(d=0.7):
    t = _t(d)
    x = bandpass(_rng.normal(0, 1, len(t)), 300, 3000) * np.sin(np.pi * t / d) ** 2
    return norm(x, 0.5)


def ladder(n=4, gap=0.45):
    out = np.zeros(int((n * gap + 0.5) * SR))
    for i in range(n):
        s = creak(0.35, 140 + i * 6) * 0.6
        st = step(0.6)
        s[: len(st)] += st[: len(s)]
        i0 = int(i * gap * SR)
        out[i0:i0 + len(s)] += s
    return norm(out, 0.6)


def springs():
    t = _t(1.0)
    x = sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 4) for f in (900, 1310, 1740))
    return norm(bandpass(x + _rng.normal(0, 0.2, len(t)), 500, 4000), 0.4)


def drone(d, dark=1.0):
    t = _t(d)
    x = (np.sin(2 * np.pi * 41.2 * t) + 0.7 * np.sin(2 * np.pi * 41.7 * t) + 0.35 * np.sin(2 * np.pi * 61.7 * t)
         + 0.2 * np.sin(2 * np.pi * 98 * t + np.sin(2 * np.pi * 0.2 * t)))
    wind = lowpass(_rng.normal(0, 1, len(t)), 500) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.07 * t)) * 0.6
    return norm(x * (0.6 + 0.4 * np.sin(2 * np.pi * 0.05 * t)) + wind * dark, 0.25)


def radio_fx(x):
    """Make a voice sound like it comes out of a walkie-talkie."""
    y = bandpass(x, 400, 3200, order=4)
    y = np.tanh(y * 3) / 1.2
    hiss = bandpass(_rng.normal(0, 1, len(y)), 1000, 6000) * 0.05
    return norm(y + hiss, 0.8)


def phone_fx(x):
    y = bandpass(x, 300, 3400, order=4)
    return norm(y, 0.8)


def ding(d=1.6):
    """Elevator arrival chime."""
    t = _t(d)
    x = sum(a * np.sin(2 * np.pi * f * t) for f, a in ((1318.5, 1.0), (2637, 0.25), (3956, 0.08)))
    return norm(x * np.minimum(1, t / 0.003) * np.exp(-t * 2.6), 0.55)


def hum(d=3.0):
    """Elevator motor: low hum with a slow rumble."""
    t = _t(d)
    x = np.sin(2 * np.pi * 62 * t) + 0.5 * np.sin(2 * np.pi * 124 * t + 0.3) + lowpass(_rng.normal(0, 1, len(t)), 220) * 2
    e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3)
    return norm(x * e, 0.5)


def slide(d=1.1):
    """Elevator doors sliding."""
    t = _t(d)
    x = bandpass(_rng.normal(0, 1, len(t)), 200, 1400) * np.sin(np.pi * t / d) ** 1.5
    thud = np.sin(2 * np.pi * 70 * t) * np.exp(-np.maximum(0, t - d * 0.92) * 40) * (t > d * 0.92)
    return norm(x + thud * 0.8, 0.45)


def typing(n=8, gap=0.13):
    out = np.zeros(int((n * gap + 0.2) * SR))
    for i in range(n):
        m = int(0.03 * SR)
        tt = np.arange(m) / SR
        k = bandpass(_rng.normal(0, 1, m), 1500, 7000) * np.exp(-tt * 260)
        i0 = int((i * gap + _rng.random() * 0.04) * SR)
        out[i0:i0 + m] += k
    return norm(out, 0.4)


def pop():
    """Chat message notification."""
    t = _t(0.25)
    f = 700 + 500 * (t / 0.25)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 18)
    return norm(x, 0.4)


def engine_idle(d=3.0):
    t = _t(d)
    x = signal.sawtooth(2 * np.pi * 28 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * t))
    x = lowpass(x + _rng.normal(0, 0.3, len(t)), 300)
    e = np.minimum(1, t / 0.4) * np.minimum(1, (d - t) / 0.4)
    return norm(x * e, 0.5)


def ufo(d=4.0):
    """The lights: a deep pulsing throb with a thin, high shimmer on top."""
    t = _t(d)
    x = np.sin(2 * np.pi * 38 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 2.5 * t))
    x += 0.5 * np.sin(2 * np.pi * 76.4 * t + 0.5 * np.sin(2 * np.pi * 0.4 * t))
    x += 0.12 * np.sin(2 * np.pi * (2400 + 60 * np.sin(2 * np.pi * 5 * t)) * t)
    e = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.6)
    return norm(x * e, 0.6)


def sputter(d=2.2):
    """A car engine coughing and dying."""
    t = _t(d)
    rate = 28 * np.maximum(0.15, 1 - t / d)
    ph = 2 * np.pi * np.cumsum(rate) / SR
    x = signal.sawtooth(ph) * (np.sin(2 * np.pi * 5 * t) > -0.3 + 0.8 * t / d)
    x = lowpass(x + _rng.normal(0, 0.3, len(t)), 320)
    return norm(x * np.maximum(0, 1 - t / d) ** 0.7, 0.6)


def crickets(d=4.0):
    t = _t(d)
    chirp = (np.sin(2 * np.pi * 4.2 * t) > 0.6) * (np.sin(2 * np.pi * 0.5 * t) > -0.4)
    x = np.sin(2 * np.pi * 4300 * t) * chirp + 0.6 * np.sin(2 * np.pi * 3900 * t) * (np.sin(2 * np.pi * 3.1 * t + 1) > 0.7)
    e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.3)
    return norm(lowpass(x, 6000) * e, 0.18)


def rustle(d=1.5):
    """Corn leaves brushing against something moving."""
    t = _t(d)
    x = bandpass(_rng.normal(0, 1, len(t)), 1500, 7000) * (0.4 + 0.6 * np.abs(np.sin(2 * np.pi * 3.3 * t)))
    return norm(x * np.sin(np.pi * t / d), 0.4)


def birds(d=4.0):
    out = np.zeros(int(d * SR))
    for k in range(int(d * 2)):
        m = int(0.16 * SR)
        tt = np.arange(m) / SR
        f = 2800 + 1400 * np.sin(np.pi * tt / 0.16) + _rng.random() * 600
        tw = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.sin(np.pi * tt / 0.16)
        i0 = int(_rng.random() * (d - 0.2) * SR)
        out[i0:i0 + m] += tw
    return norm(out, 0.25)


def bells(n=8, gap=0.42):
    """Sleigh bells, shaken slowly: each shake is a little cluster of bright metallic jingles."""
    out = np.zeros(int((n * gap + 1.0) * SR))
    for i in range(n):
        for j in range(4):
            m = int(0.5 * SR)
            tt = np.arange(m) / SR
            f0 = 2600 + _rng.random() * 900
            x = sum(a * np.sin(2 * np.pi * f0 * r * tt) for r, a in ((1, 1.0), (1.51, 0.5), (2.37, 0.3), (3.1, 0.15)))
            x *= np.exp(-tt * 14)
            i0 = int((i * gap + j * 0.035 + _rng.random() * 0.02) * SR)
            out[i0:i0 + m] += x * (0.6 + 0.4 * _rng.random())
    return norm(out, 0.5)


def musicbox(tempo=0.42, notes=None):
    """A music box slowly winding down, a little out of tune (Jingle Bells, 1857, public domain)."""
    seq = notes or [659, 659, 659, 0, 659, 659, 659, 0, 659, 784, 523, 587, 659]
    out = np.zeros(int((len(seq) * tempo * 1.6 + 2.0) * SR))
    t0 = 0.0
    for i, f in enumerate(seq):
        dur = tempo * (1 + i * 0.05)  # slowing down
        if f:
            m = int(1.4 * SR)
            tt = np.arange(m) / SR
            ff = f * (1 + (0.012 if i % 3 == 0 else -0.008))
            x = (np.sin(2 * np.pi * ff * tt) + 0.35 * np.sin(2 * np.pi * 2 * ff * tt) + 0.12 * np.sin(2 * np.pi * 5.4 * ff * tt))
            x *= np.exp(-tt * 3.2) * np.minimum(1, tt / 0.002)
            i0 = int(t0 * SR)
            out[i0:i0 + m] += x
        t0 += dur
    return norm(out, 0.45)


def flash():
    """Photo booth flash: a thin rising whine, then a pop."""
    d = 0.9
    t = _t(d)
    whine = np.sin(2 * np.pi * np.cumsum(3000 + 4000 * t / d) / SR) * (t < 0.6) * (t / 0.6) * 0.25
    pop_t = np.maximum(0, t - 0.6)
    pop = (_rng.normal(0, 1, len(t)) * np.exp(-pop_t * 60) + np.sin(2 * np.pi * 90 * pop_t) * np.exp(-pop_t * 20)) * (t >= 0.6)
    return norm(whine + pop, 0.8)


def printer(d=1.8):
    t = _t(d)
    x = signal.square(2 * np.pi * 120 * t) * 0.3 + bandpass(_rng.normal(0, 1, len(t)), 300, 2000)
    x *= 0.7 + 0.3 * np.sin(2 * np.pi * 9 * t)
    e = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.05)
    return norm(lowpass(x, 2500) * e, 0.4)


def ice_knock(n=3, gap=0.6):
    """A deep, hollow knock coming up through thick ice."""
    out = np.zeros(int((n * gap + 1.2) * SR))
    for i in range(n):
        m = int(0.9 * SR)
        tt = np.arange(m) / SR
        k = (np.sin(2 * np.pi * 70 * tt) + 0.6 * np.sin(2 * np.pi * 143 * tt) + 0.25 * np.sin(2 * np.pi * 410 * tt)) * np.exp(-tt * 9)
        k += lowpass(_rng.normal(0, 1, m), 600) * np.exp(-tt * 40) * 0.8
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += k
    return norm(out, 0.95)


def ice_crack(d=1.2):
    """Lake ice singing as it cracks: a falling, laser-like 'pew' with a sharp crackle."""
    t = _t(d)
    f = 300 + 2800 * np.exp(-t * 5)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3)
    x += bandpass(_rng.normal(0, 1, len(t)), 1500, 7000) * np.exp(-t * 25) * 0.7
    return norm(x, 0.6)


def wind(d=4.0):
    t = _t(d)
    x = bandpass(_rng.normal(0, 1, len(t)), 300, 1200) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.3 * t + 1))
    x += 0.15 * np.sin(2 * np.pi * np.cumsum(700 + 120 * np.sin(2 * np.pi * 0.25 * t)) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.2 * t))
    e = np.minimum(1, t / 0.8) * np.minimum(1, (d - t) / 0.8)
    return norm(x * e, 0.35)


def water(d=2.0):
    """Bubbles and gurgling from the fishing hole."""
    out = np.zeros(int(d * SR))
    for i in range(int(d * 9)):
        m = int(0.08 * SR)
        tt = np.arange(m) / SR
        f = 300 + _rng.random() * 500
        b = np.sin(2 * np.pi * (f + 2500 * tt) * tt) * np.exp(-tt * 50)
        i0 = int(_rng.random() * (d - 0.1) * SR)
        out[i0:i0 + m] += b
    return norm(lowpass(out, 3000), 0.45)


def glass():
    """Glass cracking right in front of the camera."""
    n = int(0.9 * SR)
    t = np.arange(n) / SR
    x = _rng.normal(0, 1, n) * np.exp(-t * 30) + bandpass(_rng.normal(0, 1, n), 4000, 12000) * np.exp(-t * 6) * 0.5
    x += sum(np.sin(2 * np.pi * f * t) * np.exp(-t * 8) * 0.2 for f in (3100, 4700, 6300))
    return norm(x, 0.9)


def chain():
    """A chain rattling against glass doors."""
    out = np.zeros(int(1.2 * SR))
    for i in range(9):
        m = int(0.12 * SR)
        tt = np.arange(m) / SR
        x = sum(np.sin(2 * np.pi * f * tt) for f in (1800 + _rng.random() * 400, 3300, 5100)) * np.exp(-tt * 45)
        i0 = int((i * 0.09 + _rng.random() * 0.03) * SR)
        out[i0:i0 + m] += x
    return norm(out, 0.55)


def tick(n=6, gap=1.0, tock=True):
    """Clock ticks: a short bright click, alternating tick / tock."""
    out = np.zeros(int((n * gap + 0.3) * SR))
    for i in range(n):
        m = int(0.05 * SR)
        t = np.arange(m) / SR
        f = 2600 if (i % 2 == 0 or not tock) else 2000
        b = np.sin(2 * np.pi * f * t) * np.exp(-t * 160) + _rng.normal(0, 1, m) * np.exp(-t * 400) * 0.4
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += b
    return norm(out, 0.6)


def timestop(d=1.4):
    """Time stopping: a whoosh that is sucked backwards, a falling pitch and a deep hit."""
    t = _t(d)
    swell = bandpass(_rng.normal(0, 1, len(t)), 400, 6000) * (t / d) ** 3  # reversed-cymbal swell
    f = 900 * np.exp(-t * 3.2) + 40
    fall = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.2) * 0.5
    x = np.concatenate([swell * 0.7, np.zeros(int(0.02 * SR))])
    hit_t = _t(1.6)
    hit = (np.sin(2 * np.pi * 42 * hit_t) * np.exp(-hit_t * 2.6) + lowpass(_rng.normal(0, 1, len(hit_t)), 300)
           * np.exp(-hit_t * 6) * 0.6)
    out = np.zeros(len(x) + len(hit_t))
    out[:len(x)] += x
    out[len(swell):len(swell) + len(hit_t)] += hit
    out[len(swell):len(swell) + len(fall)] += fall
    return norm(out, 0.9)


def projector(d=4.0, start=0.0):
    """An old film projector running: a dry mechanical clatter at 24 frames a second over a motor hum.
    start > 0: it spins up from silence over that many seconds."""
    t = _t(d)
    n = len(t)
    rate = 24.0 * (np.minimum(1.0, t / start) if start > 0 else np.ones(n))
    ph = np.cumsum(rate) / SR
    tick = np.zeros(n)
    idx = np.where(np.diff(np.floor(ph)) > 0)[0]
    burst = bandpass(_rng.normal(0, 1, int(0.012 * SR)), 1200, 5000) * np.exp(-np.arange(int(0.012 * SR)) / SR * 400)
    for i in idx:
        j = min(n, i + len(burst))
        tick[i:j] += burst[: j - i] * (0.7 + 0.3 * _rng.random())
    hum = np.sin(2 * np.pi * 50 * t) * 0.25 + np.sin(2 * np.pi * 100 * t) * 0.1
    hum *= np.minimum(1.0, t / max(0.05, start or 0.05))
    e = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.2)
    return norm((tick + hum) * e, 0.6)


def scratch(n=5, gap=0.32):
    """Claws dragging down a wooden door: short rasping strokes."""
    out = np.zeros(int((n * gap + 0.6) * SR))
    for i in range(n):
        L = int(_rng.uniform(0.18, 0.3) * SR)
        tt = np.arange(L) / SR
        x = bandpass(_rng.normal(0, 1, L), 1500, 7000)
        am = 0.6 + 0.4 * (np.sin(2 * np.pi * _rng.uniform(35, 60) * tt) > 0)  # the claws catching on the grain
        e = np.sin(np.pi * tt / tt[-1]) ** 0.5
        i0 = int(i * gap * SR + _rng.uniform(0, 0.05) * SR)
        out[i0:i0 + L] += x * am * e * _rng.uniform(0.6, 1.0)
    return norm(out, 0.6)


def jingle(n=3, gap=0.28):
    """Metal tags and a key on a collar clinking."""
    out = np.zeros(int((n * gap + 0.8) * SR))
    for i in range(n):
        for f in (_rng.uniform(3000, 3600), _rng.uniform(4300, 5200)):
            L = int(0.45 * SR)
            tt = np.arange(L) / SR
            x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 14)
            i0 = int(i * gap * SR + _rng.uniform(0, 0.03) * SR)
            out[i0:i0 + L] += x * _rng.uniform(0.4, 0.8)
    return norm(out, 0.5)


def ring(n=2, gap=3.0):
    """US phone ringback (what you hear while it rings on the other end): 440 + 480 Hz, 2 s on, 4 s off."""
    d = n * gap
    t = _t(d)
    on = ((t % gap) < 2.0).astype(float)
    x = (np.sin(2 * np.pi * 440 * t) + np.sin(2 * np.pi * 480 * t)) * on
    x = bandpass(x, 300, 3400)
    e = np.minimum(1, t / 0.02)
    return norm(x * e, 0.35)


def unlock():
    """A deadbolt turned by a key: a scrape, a heavy clack."""
    n = int(0.7 * SR)
    t = np.arange(n) / SR
    scrape = bandpass(_rng.normal(0, 1, n), 2000, 6000) * np.exp(-((t - 0.15) / 0.08) ** 2) * 0.5
    k0 = int(0.38 * SR)
    clack = np.zeros(n)
    m = n - k0
    tt = np.arange(m) / SR
    clack[k0:] = (np.sin(2 * np.pi * 180 * tt) * np.exp(-tt * 40) + bandpass(_rng.normal(0, 1, m), 900, 4000)
                  * np.exp(-tt * 60))
    return norm(scrape + clack, 0.8)


def stems(d=3.0, n=26, grow=True):
    """Hundreds of dry stems twisting: small woody creaks and crackles, denser and denser."""
    L = int(d * SR)
    out = np.zeros(L + SR)
    for i in range(n):
        u = (i + _rng.random()) / n
        at = (u ** 0.7 if grow else u) * d * 0.94
        ln = _rng.uniform(0.10, 0.34)
        x = creak(ln, f0=_rng.uniform(120, 260)) if i % 3 else bandpass(_rng.normal(0, 1, int(0.03 * SR)), 1500, 6000) * np.exp(-np.arange(int(0.03 * SR)) / SR * 130)
        i0 = int(at * SR)
        x = x[:len(out) - i0]
        out[i0:i0 + len(x)] += x * _rng.uniform(0.25, 0.8)
    return norm(out, 0.6)


def crash(d=2.6):
    """Something heavy shoving through tall stalks, getting closer: snapping stems over a swelling rustle."""
    n = int(d * SR)
    t = np.arange(n) / SR
    gait = 0.55 + 0.45 * np.sin(2 * np.pi * 2.6 * t) ** 2
    x = bandpass(_rng.normal(0, 1, n), 500, 5200) * (0.25 + 0.75 * t / d) * gait
    for i in range(int(d * 7)):
        i0 = int(_rng.random() ** 0.8 * (n - 0.1 * SR))
        m = int(0.05 * SR)
        x[i0:i0 + m] += bandpass(_rng.normal(0, 1, m), 900, 7000) * np.exp(-np.arange(m) / SR * 90) * 2.0
    e = np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.12)
    return norm(x * e, 0.7)


def unfold(d=2.4):
    """Petals peeling open: a leathery stretch that rises, full of small soft pops."""
    n = int(d * SR)
    t = np.arange(n) / SR
    x = bandpass(_rng.normal(0, 1, n), 250, 1800) * (0.4 + 0.6 * np.sin(2 * np.pi * (9 + 9 * t / d) * t) ** 2) * 0.6
    for i in range(18):
        i0 = int((i + _rng.random()) / 19 * (n - 0.08 * SR))
        m = int(0.07 * SR)
        tt = np.arange(m) / SR
        x[i0:i0 + m] += np.sin(2 * np.pi * (170 + 420 * i / 18) * tt * (1 + 3 * tt)) * np.exp(-tt * 55) * 1.6
    e = np.minimum(1, t / 0.15) * np.minimum(1, (d - t) / 0.2)
    return norm(x * e, 0.65)


def slap():
    """A wet hand slapping a window pane."""
    n = int(0.5 * SR)
    t = np.arange(n) / SR
    x = np.sin(2 * np.pi * 95 * t) * np.exp(-t * 18) + bandpass(_rng.normal(0, 1, n), 600, 4500) * np.exp(-t * 60) * 1.3
    x += np.sin(2 * np.pi * 820 * t) * np.exp(-t * 26) * 0.12
    return norm(x, 0.9)


def snowcrunch(d=1.4):
    """Packed snow grinding as something heavy turns inside it: dense, slow, dry crunches."""
    out = np.zeros(int(d * SR))
    k = int(d * 34)
    for i in range(k):
        m = int(0.05 * SR)
        tt = np.arange(m) / SR
        g = bandpass(_rng.normal(0, 1, m), 500, 5000) * np.exp(-tt * 70) * (0.4 + _rng.random())
        i0 = int((i / k) * (d - 0.06) * SR + _rng.random() * 0.01 * SR)
        out[i0:i0 + m] += g
    t = _t(d)
    out += lowpass(_rng.normal(0, 1, len(t)), 300) * 0.6 * np.sin(np.pi * t / d)
    return norm(out * np.sin(np.pi * t / d) ** 0.5, 0.6)


def snowsteps(n=5, gap=0.62, heavy=1.0):
    """Footsteps in fresh snow: a soft squeaky crunch each."""
    out = np.zeros(int((n * gap + 0.4) * SR))
    for i in range(n):
        m = int(0.22 * SR)
        tt = np.arange(m) / SR
        x = bandpass(_rng.normal(0, 1, m), 700, 6000) * np.exp(-tt * 18) * (1 - np.exp(-tt * 200))
        x += np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 30) * 0.4 * heavy
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += x * (0.8 + 0.2 * _rng.random())
    return norm(out, 0.55)


def drip(n=3, gap=0.9):
    """Single water drops falling into a puddle."""
    out = np.zeros(int((n * gap + 0.5) * SR))
    for i in range(n):
        m = int(0.18 * SR)
        tt = np.arange(m) / SR
        f = 900 + 700 * np.exp(-tt * 40) + _rng.random() * 200
        x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 28)
        i0 = int((i * gap + _rng.random() * 0.15) * SR)
        out[i0:i0 + m] += x
    return norm(out, 0.5)


def snowslide(d=1.2):
    """A slab of wet snow sliding off and landing: a soft rush and a heavy thud."""
    t = _t(d)
    x = lowpass(_rng.normal(0, 1, len(t)), 1400) * np.sin(np.pi * np.minimum(1, t / (d * 0.75))) * (t < d * 0.75)
    tt = np.maximum(0, t - d * 0.72)
    x += np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 14) * (t > d * 0.72) * 2.0
    x += bandpass(_rng.normal(0, 1, len(t)), 300, 3000) * np.exp(-tt * 20) * (t > d * 0.72)
    return norm(x, 0.7)


def deepbreath(d=2.6, n=1):
    """A slow, wet, very low breath from something big (in and out)."""
    out = np.zeros(int(d * SR))
    seg = d / n
    for i in range(n):
        m = int(seg * SR)
        tt = np.arange(m) / SR
        x = lowpass(_rng.normal(0, 1, m), 700) + 0.35 * bandpass(_rng.normal(0, 1, m), 900, 2200)
        x += 0.25 * np.sin(2 * np.pi * 52 * tt) * (_rng.random(m) > 0.9)
        e = np.sin(np.pi * tt / seg) ** 2 * (0.6 + 0.4 * np.sin(2 * np.pi * 11 * tt) ** 2)
        i0 = int(i * seg * SR)
        out[i0:i0 + m] += x * e
    return norm(out, 0.6)


def frost(d=2.0):
    """Ice crystals growing over glass: a rising field of tiny crackles and a thin glassy whine."""
    t = _t(d)
    dens = (t / d) ** 1.2
    clicks = (_rng.random(len(t)) < 0.002 + 0.02 * dens) * _rng.normal(0, 1, len(t))
    x = bandpass(clicks, 2500, 12000) * 3
    x += 0.12 * np.sin(2 * np.pi * np.cumsum(2400 + 1800 * t / d) / SR) * dens
    return norm(x * np.minimum(1, (d - t) / 0.15), 0.6)


def tubethump(n=4, gap=0.35, heavy=1.0):
    """Hands and knees banging inside a hollow plastic tube: a boomy, ringing thump each."""
    out = np.zeros(int((n * gap + 0.6) * SR))
    for i in range(n):
        m = int(0.4 * SR)
        tt = np.arange(m) / SR
        f = 110 + 30 * _rng.random()
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 9) + 0.5 * np.sin(2 * np.pi * f * 2.7 * tt) * np.exp(-tt * 14)
        x += lowpass(_rng.normal(0, 1, m), 2000) * np.exp(-tt * 60) * 0.6
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += x * heavy * (0.75 + 0.25 * _rng.random())
    return norm(out, 0.7)


def balls(d=1.5, n=60):
    """Hundreds of hollow plastic balls rolling and clacking against each other."""
    out = np.zeros(int(d * SR))
    for i in range(n):
        m = int(0.03 * SR)
        tt = np.arange(m) / SR
        f = 1800 + 1800 * _rng.random()
        x = np.sin(2 * np.pi * f * tt) * np.exp(-tt * 160)
        i0 = int(_rng.random() * (d - 0.04) * SR)
        out[i0:i0 + m] += x * (0.3 + 0.7 * _rng.random())
    t = _t(d)
    out += bandpass(_rng.normal(0, 1, len(t)), 1200, 5000) * 0.08
    return norm(out * np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2), 0.5)


def squeak(d=0.5):
    """Skin dragging on plastic."""
    t = _t(d)
    f = 900 + 500 * np.sin(2 * np.pi * 3 * t)
    x = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 40 * t))
    return norm(bandpass(x, 600, 4000) * np.sin(np.pi * t / d), 0.35)


def buzzer(d=1.0):
    """A play-centre closing buzzer / fluorescent lights clunking off."""
    t = _t(d)
    x = signal.square(2 * np.pi * 120 * t) * 0.4 + signal.sawtooth(2 * np.pi * 241 * t) * 0.3
    return norm(lowpass(x, 2500) * np.minimum(1, t / 0.01) * np.minimum(1, (d - t) / 0.05), 0.45)



def cowbell(n=1, gap=0.5, accel=1.0, low=1.0):
    """A big iron cowbell on a belt: a hollow, slightly out-of-tune clank (n of them, gap shrinking by accel)."""
    tot, g = 0.0, gap
    times = []
    for i in range(n):
        times.append(tot)
        tot += g
        g *= accel
    out = np.zeros(int((tot + 1.6) * SR))
    for i, at in enumerate(times):
        m = int(1.4 * SR)
        tt = np.arange(m) / SR
        f0 = (520 + _rng.random() * 60) * low
        x = sum(a * np.sin(2 * np.pi * f0 * r * tt + _rng.random()) * np.exp(-tt * dk) for r, a, dk in
                ((1.0, 1.0, 3.2), (1.48, .6, 4.5), (2.12, .45, 6.0), (2.9, .25, 9.0), (4.1, .15, 14.0)))
        x += _rng.normal(0, 1, m) * np.exp(-tt * 60) * .5  # the clapper hit
        i0 = int(at * SR)
        out[i0:i0 + m] += x * (0.7 + 0.3 * _rng.random())
    return norm(out, 0.6)


def hooves(n=4, gap=0.55, wood=False):
    """Hooves on concrete (or wooden stairs): a hard, dry double clop each."""
    out = np.zeros(int((n * gap + 0.5) * SR))
    for i in range(n):
        for j, dt in enumerate((0.0, 0.045)):
            m = int(0.12 * SR)
            tt = np.arange(m) / SR
            f = 900 if not wood else 260
            x = bandpass(_rng.normal(0, 1, m), f * .6, f * 3) * np.exp(-tt * (70 if not wood else 35))
            if wood:
                x += np.sin(2 * np.pi * 140 * tt) * np.exp(-tt * 30) * .8
            i0 = int((i * gap + dt + _rng.random() * .02) * SR)
            out[i0:i0 + m] += x * (1.0 if j == 0 else .6)
    return norm(out, 0.6)


def claw(n=3, gap=0.6):
    """A long claw tapping a hard carved mask: a sharp little tock."""
    out = np.zeros(int((n * gap + 0.4) * SR))
    for i in range(n):
        m = int(0.08 * SR)
        tt = np.arange(m) / SR
        x = (np.sin(2 * np.pi * 1350 * tt) + .5 * np.sin(2 * np.pi * 2900 * tt)) * np.exp(-tt * 90)
        x += bandpass(_rng.normal(0, 1, m), 2000, 6000) * np.exp(-tt * 200) * .4
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += x
    return norm(out, 0.55)


def tube(d=3.0):
    """An old fluorescent tube: a 120 Hz buzz that stutters and clicks."""
    t = _t(d)
    x = signal.sawtooth(2 * np.pi * 120 * t) * .25 + np.sin(2 * np.pi * 240 * t) * .2
    gate = (np.sin(2 * np.pi * 7.3 * t) * np.sin(2 * np.pi * 2.1 * t + 1) > -.2).astype(float)
    gate = np.convolve(gate, np.ones(200) / 200, mode="same")
    x = lowpass(x * gate, 3000)
    return norm(x * np.minimum(1, t / .05) * np.minimum(1, (d - t) / .1), 0.3)


def purr(d=4.0, stop=None):
    """A purr far too big and too low: a 24 Hz flutter of breathy noise over a sub-bass hum, in and out like breathing.
    stop = second at which it suddenly dies."""
    t = _t(d)
    fl = np.clip(signal.sawtooth(2 * np.pi * 24 * t, 0.35), -0.4, 1.0) * 0.5 + 0.35
    x = lowpass(_rng.normal(0, 1, len(t)), 420) * fl * 2.2 + 0.5 * np.sin(2 * np.pi * 48 * t) * fl + 0.35 * np.sin(2 * np.pi * 96 * t) * fl
    e = 0.75 + 0.25 * np.sin(2 * np.pi * 0.55 * t)
    e = e * np.minimum(1, t / 0.35) * np.minimum(1, (d - t) / 0.35)
    if stop is not None:
        e = e * np.clip((stop - t) / 0.12, 0, 1)
    return norm(x * e, 0.6)


SFX = {"purr": purr, "stems": stems, "crash": crash, "unfold": unfold, "slap": slap, "static": static, "creak": creak, "footsteps": footsteps, "steps_above": lambda **k: footsteps(above=True, **k),
       "knock": knock, "slam": slam, "breath": breath, "gasp": gasp, "heartbeat": heartbeat, "buzz": buzz,
       "click": click, "sting": sting, "riser": riser, "whoosh": whoosh, "ladder": ladder, "springs": springs,
       "ding": ding, "hum": hum, "slide": slide, "typing": typing, "pop": pop, "engine": engine_idle,
       "ufo": ufo, "sputter": sputter, "crickets": crickets, "rustle": rustle, "birds": birds,
       "run": lambda n=6, gap=0.3, **k: footsteps(n=n, gap=gap, heavy=0.6, **k),
       "bells": bells, "musicbox": musicbox, "flash": flash, "printer": printer, "ice_knock": ice_knock,
       "ice_crack": ice_crack, "wind": wind, "water": water, "glass": glass, "chain": chain, "tick": tick,
       "timestop": timestop, "projector": projector, "scratch": scratch, "jingle": jingle, "ring": ring,
       "unlock": unlock, "snowcrunch": snowcrunch, "snowsteps": snowsteps, "drip": drip, "snowslide": snowslide,
       "deepbreath": deepbreath, "frost": frost, "tubethump": tubethump, "balls": balls, "squeak": squeak, "buzzer": buzzer,
       "cowbell": cowbell, "hooves": hooves, "claw": claw, "tube": tube}


def carol(d=6.0, muffle=1.0, start=0.0, tempo=0.62, voices=3, pitch=1.0):
    """Voices singing an old Welsh carol tune without words ('Nos Galan', 1700s, public domain), slow and a little out of
    tune - several men, an 'ooh' vowel, through a closed door (muffle 1) or right here (0). start = where in the tune."""
    tune = [(392, 1.5), (349, .5), (330, 1), (294, 1), (262, 1), (294, 1), (330, 1), (262, 1),
            (294, .5), (330, .5), (349, .5), (294, .5), (330, 1.5), (294, .5), (262, 1), (247, 1), (262, 2)]
    n = int(d * SR)
    out = np.zeros(n + SR)
    # unroll the tune (looping) from `start` beats
    seq, tt_ = [], 0.0
    i, beat = 0, 0.0
    while tt_ < d + 1.0:
        f, b = tune[i % len(tune)]
        if beat >= start:
            seq.append((tt_, f, b * tempo))
            tt_ += b * tempo
        beat += b
        i += 1
    rng = np.random.default_rng(22)
    for v in range(voices):
        det = 1.0 + (v - (voices - 1) / 2) * 0.012 + rng.normal(0, .004)
        oct_ = 0.5 if v == voices - 1 and voices > 2 else 1.0
        for at, f, dur in seq:
            m = int((dur + 0.25) * SR)
            tt = np.arange(m) / SR
            ff = f * pitch * det * oct_ * (1 + 0.006 * np.sin(2 * np.pi * 5.2 * tt + v))
            ph = 2 * np.pi * np.cumsum(ff) / SR
            x = sum(np.sin(k * ph) / k ** 1.4 for k in range(1, 12))
            x = bandpass(x, 220, 1100, 2) + .4 * bandpass(x, 2300, 3000, 2)  # 'ooh'
            e = np.minimum(1, tt / .09) * np.minimum(1, np.maximum(0, dur + .2 - tt) / .2)
            i0 = int((at + v * .03) * SR)
            if i0 >= len(out):
                continue
            seg = (x * e)[:len(out) - i0]
            out[i0:i0 + len(seg)] += seg
    out = out[:n]
    if muffle > 0:
        out = (1 - muffle) * out + muffle * lowpass(out, 900) * 1.4
    # a little room echo
    dl = int(0.09 * SR)
    out[dl:] += 0.3 * out[:-dl]
    t = _t(len(out) / SR)
    out *= np.minimum(1, t / .3) * np.minimum(1, (d - t) / .4)
    return norm(out, 0.5)


def clack(n=4, gap=0.42, jitter=0.0):
    """An old bony jaw snapping shut: a dry hollow clack (wood on wood with a bony rattle)."""
    out = np.zeros(int((n * gap + 0.4) * SR))
    rng = np.random.default_rng(5)
    for i in range(n):
        m = int(0.09 * SR)
        tt = np.arange(m) / SR
        x = (np.sin(2 * np.pi * 620 * tt) + .7 * np.sin(2 * np.pi * 1530 * tt) + .4 * np.sin(2 * np.pi * 2480 * tt)) * np.exp(-tt * 75)
        x += bandpass(rng.normal(0, 1, m), 1200, 5000) * np.exp(-tt * 160) * .6
        i0 = int((i * gap + rng.random() * jitter) * SR)
        out[i0:i0 + m] += x * (.8 + .2 * rng.random())
    return norm(out, 0.6)


SFX["carol"] = carol
SFX["clack"] = clack


def elfbell(n=1, gap=0.5, soft=1.0):
    """The one small brass bell on the tip of a felt hat: a single thin, bright tinkle per step (n of them), a little uneven."""
    rng = np.random.default_rng(25)
    out = np.zeros(int((n * gap + 1.4) * SR))
    for i in range(n):
        m = int(1.2 * SR)
        tt = np.arange(m) / SR
        f0 = 3150 * (1 + rng.normal(0, .01))
        x = sum(a * np.sin(2 * np.pi * f0 * r * tt + rng.random()) * np.exp(-tt * dk) for r, a, dk in
                ((1, 1.0, 5.5), (2.32, .45, 9.0), (3.98, .22, 14.0), (5.2, .1, 20.0)))
        x *= np.minimum(1.0, tt / .002)
        x2 = np.zeros_like(x)  # the clapper hits twice
        k = int((0.06 + 0.03 * rng.random()) * SR)
        x2[k:] = x[:-k] * .45
        i0 = int((i * gap + rng.random() * 0.06) * SR)
        out[i0:i0 + m] += (x + x2) * (0.7 + 0.3 * rng.random())
    return norm(out, 0.42 * soft)


SFX["elfbell"] = elfbell


def bootslap(n=4, gap=0.62, start="boot", snow=False):
    """Her walk (ep028): one heavy old boot, then one wet, fleshy slap of a big webbed foot, again and again.
    snow=True muffles both into packed snow."""
    out = np.zeros(int((n * gap + 0.6) * SR))
    first_boot = start == "boot"
    for i in range(n):
        boot = (i % 2 == 0) == first_boot
        m = int(0.4 * SR)
        tt = np.arange(m) / SR
        if boot:
            x = np.sin(2 * np.pi * (58 + 50 * np.exp(-tt * 40)) * tt) * np.exp(-tt * 16)
            x += bandpass(_rng.normal(0, 1, m), 300, 2200) * np.exp(-tt * 50) * 0.5   # hard heel on tiles
            x += bandpass(_rng.normal(0, 1, m), 2000, 6000) * np.exp(-tt * 120) * 0.25
        else:
            x = np.sin(2 * np.pi * 85 * tt) * np.exp(-tt * 22) * 0.7
            x += bandpass(_rng.normal(0, 1, m), 500, 4000) * np.exp(-tt * 45) * 1.1    # wet skin flattening
            x += bandpass(_rng.normal(0, 1, m), 1500, 3500) * np.exp(-((tt - .06) / .025) ** 2) * .5  # the toes peeling off
        if snow:
            x = lowpass(x, 900) + bandpass(_rng.normal(0, 1, m), 700, 5000) * np.exp(-tt * 22) * .3
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += x * (0.9 + 0.1 * _rng.random())
    return norm(out, 0.8)


SFX["bootslap"] = bootslap


# ------------------------------------------------------------------ ep031 'Keep It Dancing' (fireworks stand, tube man)
def firework(far=1.0, whistle=True, boom_at=1.0, crackle=1.0):
    """A firework: a thin rising whistle, the boom, then crackling stars falling. far 0 = right here .. 1 = over the town."""
    d = boom_at + 2.6
    t = _t(d)
    out = np.zeros(len(t))
    if whistle:
        m = int(boom_at * SR)
        tt = t[:m]
        f = 900 + 1700 * (tt / boom_at) ** 1.3
        w = np.sin(2 * np.pi * np.cumsum(f) / SR) * (0.3 + 0.7 * tt / boom_at) * 0.25
        w += bandpass(_rng.normal(0, 1, m), 2000, 7000) * 0.12 * (tt / boom_at)
        out[:m] += w * (1 - 0.6 * far)
    i0 = int(boom_at * SR)
    n = len(t) - i0
    tb = np.arange(n) / SR
    boom = np.sin(2 * np.pi * (48 + 60 * np.exp(-tb * 25)) * tb) * np.exp(-tb * (5 + 3 * far))
    boom += lowpass(_rng.normal(0, 1, n), 900) * np.exp(-tb * (9 + 4 * far)) * 1.4
    out[i0:] += boom
    if crackle > 0:
        cr = np.zeros(n)
        k = int(140 * crackle)
        for _ in range(k):
            j = int((0.15 + _rng.random() * 1.9) * SR)
            if j + 300 < n:
                cr[j:j + 300] += _rng.normal(0, 1, 300) * np.exp(-np.arange(300) / 40) * (0.5 + _rng.random())
        cr = bandpass(cr, 1500, 8000) * np.exp(-tb * 1.2)
        out[i0:] += cr * 0.35
    if far > 0:  # far away: duller, with a slap of echo off the land
        dull = lowpass(out, 5000 - 3800 * far)
        echo = np.zeros(len(out))
        j = int(0.32 * SR)
        echo[j:] = dull[:-j] * 0.35 * far
        out = dull + echo
    return norm(out, 0.85)


def nylon(d=1.5, n=8, heavy=1.0):
    """Big nylon fabric flapping and dragging: irregular snaps and rustles."""
    t = _t(d)
    out = bandpass(_rng.normal(0, 1, len(t)), 300, 3000) * (0.25 + 0.25 * np.abs(np.sin(2 * np.pi * 1.3 * t + np.sin(t * 5))))
    for i in range(n):
        j = int(_rng.random() * (d - 0.2) * SR)
        m = int(0.12 * SR)
        tt = np.arange(m) / SR
        snap = bandpass(_rng.normal(0, 1, m), 200 + 300 * heavy, 2500) * np.exp(-tt * 30) * (0.8 + _rng.random())
        out[j:j + m] += snap
    e = np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2)
    return norm(out * e, 0.6)


def blower(d=4.0, start=None, stop=None):
    """The tube man's fan: a steady wind roar with a motor hum. start / stop = seconds where it spins up / winds down."""
    t = _t(d)
    k = np.ones(len(t))
    if start is not None:
        k = np.clip((t - start) / 0.9, 0, 1) ** 1.5
    if stop is not None:
        k = k * np.clip(1 - (t - stop) / 1.6, 0, 1) ** 1.5
    x = lowpass(_rng.normal(0, 1, len(t)), 700) * 1.2 + bandpass(_rng.normal(0, 1, len(t)), 800, 2500) * 0.3
    hum = np.sin(2 * np.pi * np.cumsum(60 + 60 * k) / SR) * 0.25
    e = np.minimum(1, t / 0.1) * np.minimum(1, (d - t) / 0.2)
    return norm((x + hum) * k * e, 0.5)


def gen(d=4.0, stop=None, start=None):
    """The generator: a small two-stroke chugging. stop = second it coughs and dies, start = second it catches."""
    t = _t(d)
    rate = np.full(len(t), 32.0)
    k = np.ones(len(t))
    if stop is not None:
        u = np.clip((t - stop) / 1.6, 0, 1)
        rate = 32 * (1 - 0.8 * u)
        k = (1 - u) * (np.sin(2 * np.pi * 4 * t) > -0.6 + 1.4 * u * u)
    if start is not None:
        u = np.clip((t - start) / 0.5, 0, 1)
        rate = rate * (0.3 + 0.7 * u)
        k = k * (t > start)
    ph = 2 * np.pi * np.cumsum(rate) / SR
    x = signal.sawtooth(ph) * (0.7 + 0.3 * np.sin(ph * 0.5))
    x = lowpass(x + _rng.normal(0, 0.4, len(t)), 700)
    e = np.minimum(1, t / 0.05) * np.minimum(1, (d - t) / 0.15)
    return norm(x * k * e, 0.55)


def pullcord(catch=False):
    """Yanking a recoil starter: the rope zips out, the engine turns over (and coughs, or catches and roars)."""
    d = 2.6 if catch else 1.4
    t = _t(d)
    out = np.zeros(len(t))
    m = int(0.32 * SR)
    tt = np.arange(m) / SR
    zipn = bandpass(_rng.normal(0, 1, m), 900, 5000) * np.sin(np.pi * tt / 0.32) ** 0.5
    out[:m] += zipn * 0.7
    j = int(0.08 * SR)
    m2 = int(0.5 * SR)
    t2 = np.arange(m2) / SR
    turn = signal.sawtooth(2 * np.pi * np.cumsum(14 + 30 * t2) / SR) * np.exp(-t2 * 5)
    out[j:j + m2] += lowpass(turn, 500) * 0.8
    if catch:
        g = gen(d - 0.35)
        out[int(0.35 * SR):int(0.35 * SR) + len(g)] += g * 1.2
    else:
        m3 = int(0.4 * SR)
        t3 = np.arange(m3) / SR
        cough = lowpass(_rng.normal(0, 1, m3), 400) * np.exp(-t3 * 9) * 1.2
        out[int(0.42 * SR):int(0.42 * SR) + m3] += cough
    return norm(out, 0.8)


def truck(d=4.0, pass_at=2.0):
    """A semi truck coming down the highway and blowing past: rising engine, the roar and wind at pass_at, then gone."""
    t = _t(d)
    u = t - pass_at
    amp = 1.0 / (1.0 + (u / 0.55) ** 2)
    f = 48 * (1 + 0.08 * np.tanh(-u * 3))  # a little doppler drop
    eng = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * 0.5 + lowpass(_rng.normal(0, 1, len(t)), 400)
    wind = bandpass(_rng.normal(0, 1, len(t)), 200, 4000) * np.exp(-(u / 0.35) ** 2) * 1.6
    x = lowpass(eng, 900) * amp + wind
    e = np.minimum(1, t / 0.3) * np.minimum(1, (d - t) / 0.4)
    return norm(x * e, 0.9)


def horn(d=1.4):
    """A truck's air horn: two low brassy tones together."""
    t = _t(d)
    x = signal.sawtooth(2 * np.pi * 155 * t) + signal.sawtooth(2 * np.pi * 196 * t) * 0.8
    x = bandpass(x, 120, 2500)
    e = np.minimum(1, t / 0.04) * np.minimum(1, (d - t) / 0.12)
    return norm(x * e, 0.8)


def inhale(d=2.0, big=1.0):
    """Air being sucked in hard through a big opening (the tube man breathing in)."""
    t = _t(d)
    k = np.clip(t / d, 0, 1)
    lo = bandpass(_rng.normal(0, 1, len(t)), 150, 1200)
    hi = bandpass(_rng.normal(0, 1, len(t)), 600, 3800)
    x = (lo * (1 - k) + hi * k) * (k ** 1.5)
    x += lowpass(_rng.normal(0, 1, len(t)), 250) * k * big
    e = np.minimum(1, (d - t) / 0.08)
    return norm(x * e, 0.8)


SFX.update({"firework": firework, "nylon": nylon, "blower": blower, "gen": gen, "pullcord": pullcord, "truck": truck,
            "horn": horn, "inhale": inhale})


def churchbell(n=3, gap=2.2, far=1.0, f0=220.0):
    """A church bell tolling across the town (ep032): inharmonic bell partials, long decay, softened by distance."""
    d = n * gap + 5.0
    out = np.zeros(int(d * SR))
    m = int(5.0 * SR)
    t = np.arange(m) / SR
    one = np.zeros(m)
    for ratio, amp, dec in ((0.5, .5, 3.5), (1.0, 1.0, 2.6), (1.19, .55, 1.8), (1.5, .4, 1.5), (2.0, .45, 1.1), (2.74, .22, .7), (3.0, .15, .5)):
        one += amp * np.sin(2 * np.pi * f0 * ratio * t + ratio) * np.exp(-t / dec)
    one += bandpass(_rng.normal(0, 1, m), 1500, 5000) * np.exp(-t * 40) * .4  # the clapper's strike
    if far > 0:
        one = lowpass(one, 4000 - 2600 * far)
    for i in range(n):
        i0 = int(i * gap * SR)
        out[i0:i0 + m] += one
    return norm(out, 0.8)


def flap(open_=True):
    """A brass letterbox flap pushed open (a squeal of the hinge, a small metal knock) or snapping shut."""
    d = .7
    t = _t(d)
    f = 1400 + 700 * np.sin(2 * np.pi * 1.3 * t) if open_ else 900 + 0 * t
    sq = signal.sawtooth(2 * np.pi * np.cumsum(f) / SR) * np.exp(-((t - .25) / .16) ** 2) * (.5 if open_ else .1)
    m = int(.12 * SR)
    tk = np.arange(m) / SR
    clink = (np.sin(2 * np.pi * 1900 * tk) + .6 * np.sin(2 * np.pi * 3150 * tk)) * np.exp(-tk * 45)
    x = bandpass(sq, 700, 5000)
    i0 = int((.45 if open_ else .02) * SR)
    x[i0:i0 + m] += clink
    return norm(x, .5)


SFX["churchbell"] = churchbell
SFX["flap"] = flap


def skate(n=3, gap=0.8, d=0.55, close=1.0):
    """Ice skate blades (ep034): each stroke is a long, hissing carve that bites in and fades, with the faint crunch of shavings.
    close 0 = far across the ice (duller, softer) .. 1 = right here."""
    out = np.zeros(int((n * gap + d + .3) * SR))
    for i in range(n):
        m = int(d * SR)
        tt = np.arange(m) / SR
        ev = np.sin(np.pi * np.minimum(1, tt / d)) ** .7 * (1 - .25 * (i % 2))
        x = _rng.normal(0, 1, m)
        x = bandpass(x, 1800 + 600 * close, 7500 if close > .5 else 4200)
        grit = (_rng.random(m) > .985) * _rng.normal(0, 3, m)
        sweep = np.sin(2 * np.pi * np.cumsum(2600 - 900 * tt / d) / SR) * .12
        y = (x + bandpass(grit, 1500, 6000) * .6 + sweep) * ev
        if close < .5:
            y = lowpass(y, 3200)
        i0 = int(i * gap * SR * (1 + .06 * np.sin(i * 1.7)))
        out[i0:i0 + m] += y
    return norm(out, .55 * (.5 + .5 * close))


def waltz(d=10.0, start=0.0, wow=1.0, fade_out=0.8):
    """An old record of a slow, sad waltz (an original tune in A minor) played through the rink's tinny loudspeakers, with
    crackle and a warble. start = seconds into the tune."""
    beat = .58
    # melody (note, beats): A minor, 3/4
    mel = [("E5", 3), ("C5", 2), ("D5", 1), ("E5", 2), ("A4", 1), ("B4", 3), ("C5", 2), ("B4", 1), ("A4", 3), ("E4", 3),
           ("F4", 3), ("A4", 2), ("C5", 1), ("E5", 2), ("D5", 1), ("C5", 3), ("B4", 2), ("G#4", 1), ("A4", 6)]
    bass = ["A2", "A2", "E2", "E2", "A2", "A2", "D3", "D3", "A2", "E2", "A2", "A2"]
    names = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}

    def hz(nm):
        k = names[nm[0]] + (1 if "#" in nm else 0)
        octv = int(nm[-1])
        return 440.0 * 2 ** ((k + (octv - 4) * 12) / 12)
    tot = int((d + 1) * SR)
    out = np.zeros(tot)
    tune_len = sum(b for _, b in mel) * beat
    def note(t0, f, dur, amp, bright):
        if t0 + dur < 0 or t0 > d:
            return
        m = int(dur * SR)
        tt = np.arange(m) / SR
        w = 1 + .004 * wow * np.sin(2 * np.pi * .55 * (t0 + tt))     # the record warbles
        ph = 2 * np.pi * f * np.cumsum(w) / SR
        x = np.sin(ph) + bright * .5 * np.sin(2 * ph) + bright * .25 * np.sin(3 * ph)
        x *= np.minimum(1, tt / .02) * np.exp(-tt / max(.25, dur * .7))
        i0 = int(t0 * SR)
        if i0 < 0:
            x = x[-i0:]
            i0 = 0
        j = min(tot, i0 + len(x))
        out[i0:j] += x[: j - i0] * amp
    loops = int((d + start) / tune_len) + 2
    for L in range(loops):
        t = L * tune_len - start
        for nm, b in mel:
            note(t, hz(nm), b * beat * .95, .5, .8)
            t += b * beat
        t = L * tune_len - start
        for bar, bn in enumerate(bass * 2):
            if bar * 3 * beat >= tune_len:
                break
            t0 = t + bar * 3 * beat
            note(t0, hz(bn), beat * .9, .45, .4)
            for k in (1, 2):  # oom-pah-pah
                for chord in (2 ** (3 / 12), 2 ** (7 / 12)):
                    note(t0 + k * beat, hz(bn) * 2 * chord, beat * .5, .12, .3)
    x = bandpass(out, 380, 3400)                                  # a tinny old horn speaker
    x += bandpass(_rng.normal(0, 1, tot), 1000, 8000) * .02       # hiss
    x += (_rng.random(tot) > .9994) * _rng.normal(0, 1.2, tot)    # crackle
    x = x[: int(d * SR)]
    fade = np.minimum(1, np.arange(len(x)) / (.4 * SR))
    if fade_out:
        fade = fade * np.minimum(1, (len(x) - np.arange(len(x))) / (fade_out * SR))
    return norm(x * fade, .5)


def thud(heavy=1.0):
    """A body slamming into the rink boards: a hollow wooden boom and a rattle."""
    m = int(1.0 * SR)
    tt = np.arange(m) / SR
    boom = np.sin(2 * np.pi * (70 + 30 * np.exp(-tt * 20)) * tt) * np.exp(-tt * 7)
    knock = bandpass(_rng.normal(0, 1, m), 150, 1200) * np.exp(-tt * 18)
    rattle = bandpass(_rng.normal(0, 1, m), 2000, 6000) * np.exp(-tt * 9) * .25
    return norm(boom * heavy + knock * .8 + rattle, .8)


SFX.update({"skate": skate, "waltz": waltz, "thud": thud})


# ------------------------------------------------------------------ ep035 / ep036 (separate modules, they add to SFX)
from . import sfx_carol, sfx_motel  # noqa: E402,F401
