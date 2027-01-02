"""Voices. Narrator = Chatterbox (MIT) cloning a soft American reference voice (audio/voices/). The radio/phone voice in the
stories = Kokoro (Apache-2.0) passed through a walkie-talkie filter.
Generated audio is cached by text so re-renders are fast.
"""
import hashlib, os, re
import numpy as np
import soundfile as sf
from .sfx import SR, radio_fx, phone_fx, norm

CACHE = os.environ.get("TTS_CACHE", os.path.join(os.path.dirname(__file__), "..", ".cache", "tts"))
KOKORO_DIR = os.environ.get("KOKORO_DIR", os.path.join(os.path.dirname(__file__), "..", ".cache", "kokoro"))
_models = {}


_ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen " \
        "seventeen eighteen nineteen".split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def num_words(n):
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + ("" if n % 10 == 0 else "-" + _ONES[n % 10])
    if n < 1000:
        return _ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + num_words(n % 100))
    return num_words(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + num_words(n % 1000))


def _time(m):
    h, mm, ap = int(m.group(1)), int(m.group(2)), (m.group(3) or "").lower()
    words = num_words(h) + (" o'clock" if mm == 0 else (" oh " + num_words(mm) if mm < 10 else " " + num_words(mm)))
    if ap.startswith("a"):
        words += " in the morning"
    elif ap.startswith("p"):
        words += " at night" if h >= 8 or h == 12 else " in the afternoon"
    return words


def speakable(text):
    """Write times and numbers out as words so the voice never reads '3:33' as 'three thousand...'."""
    text = re.sub(r"\b(\d{1,2}):(\d{2})\s*([ap]\.?\s?m\.?)?", _time, text, flags=re.I)
    text = re.sub(r"\$(\d+)", lambda m: num_words(int(m.group(1))) + " dollars", text)
    def _n(m):
        n = int(m.group(0))
        if 1100 <= n < 2000:  # years: 1987 -> nineteen eighty-seven
            return num_words(n // 100) + " " + (num_words(n % 100) if n % 100 >= 10 else "oh " + num_words(n % 100))
        return num_words(n)
    text = re.sub(r"\b\d+\b", _n, text)
    return text


def clean(text):
    # spelled out: "Mr." must never look like the end of a sentence (the splitter would cut the name off)
    text = re.sub(r"\bMr\.", "Mister", text)
    text = re.sub(r"\bMrs\.", "Missus", text)
    return re.sub(r"\s+", " ", speakable(text.replace("*", ""))).strip()


def _resample(x, sr):
    if sr == SR:
        return x
    n = int(len(x) * SR / sr)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


# Narrator voice "2A - Americana suave (mezcla)", chosen by the owner on Dec 7, 2026:
# Chatterbox cloning a Kokoro blend of am_onyx + am_michael, then played 8% faster.
# Dec 9: owner asked for clear, steady delivery (no mumbled/faded sentence endings, no pitch jumps)
# and a bit more energy -> sentence-by-sentence generation, lower temperature, best of up to 3 takes,
# and a leveler that keeps the end of every sentence as loud as the start.
NARRATOR = {"ref": os.path.join(os.path.dirname(__file__), "voices", "narrator_ref.wav"),
            "exaggeration": 0.42, "cfg_weight": 0.5, "temperature": 0.6, "tempo": 1.0, "takes": 3}
# Jan 1, 2027: owner asked for more variety. A story picks ONE narrator for all of its videos with the top-level
# story field "narrator"; every shot without a "voice" uses it. Same engine and quality checks, other reference voice.
NARRATORS = {"narrator": "narrator_ref.wav",       # the original: soft American man
             "narrator_deep": "deep_ref.wav",      # low, grave man: creatures, folklore, lonely roads
             "narrator_woman": "woman_ref.wav",    # warm, close woman: homes, families, intimate dread
             "narrator_british": "british_ref.wav"}  # dry British man: old places, rules, cursed objects


def _tempo(x, factor):
    """Speed up without changing pitch (ffmpeg atempo)."""
    if abs(factor - 1) < 1e-3:
        return x
    import subprocess, tempfile
    with tempfile.TemporaryDirectory() as d:
        a, b = os.path.join(d, "a.wav"), os.path.join(d, "b.wav")
        sf.write(a, x, SR)
        subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", a, "-af", f"atempo={factor}", b], check=True)
        y, _ = sf.read(b)
    return y


def _frames_rms(x, win=0.05):
    n = max(1, int(win * SR))
    k = len(x) // n
    if k == 0:
        return np.array([np.sqrt(np.mean(x ** 2) + 1e-12)])
    return np.sqrt(np.mean(x[:k * n].reshape(k, n) ** 2, axis=1) + 1e-12)


def _take_score(x, words, voice="narrator"):
    """Higher is better. Penalises faded endings, odd speed (babbling / swallowed words) and long gaps."""
    x = _trim(x, 0.02)
    r = _frames_rms(x)
    voiced = r[r > 0.08 * r.max()]
    if len(voiced) < 4:
        return -99.0
    med = np.median(voiced)
    tail = r[-6:]  # last ~0.3 s of speech
    tail_ratio = float(np.max(tail) / med)
    spw = len(x) / SR / max(words, 1)  # seconds per word, before tempo
    gaps = np.sum(r < 0.05 * r.max()) * 0.05
    score = 0.0
    score -= max(0.0, 0.55 - tail_ratio) * 6  # sentence ends fading out / mumbled
    score -= abs(spw - 0.36) * 4  # too slow = babbling, too fast = swallowed words
    score -= max(0.0, gaps - 0.6) * 2  # strange silences inside the sentence
    ref, f0 = _ref_pitch(voice), _pitch(x)
    if ref and f0:  # Dec 10: owner heard the tone jump between sentences -> keep every take on the same pitch
        score -= max(0.0, abs(np.log(f0 / ref)) - 0.06) * 12
    return score


def _pitch(x):
    """Median speaking pitch in Hz (autocorrelation on the loud frames). Used to keep every sentence of the
    narration on the same tone: takes that drift up or down are rejected."""
    n = int(0.04 * SR)
    k = len(x) // n
    if k < 3:
        return None
    fr = x[:k * n].reshape(k, n)
    e = np.sqrt(np.mean(fr ** 2, axis=1))
    lo, hi = int(SR / 300), int(SR / 65)
    f0s = []
    for f in fr[e > 0.35 * e.max()]:
        f = f - f.mean()
        ac = np.correlate(f, f, mode="full")[n - 1:]
        if ac[0] <= 0 or hi >= len(ac):
            continue
        lag = lo + int(np.argmax(ac[lo:hi]))
        if ac[lag] / ac[0] > 0.45:
            f0s.append(SR / lag)
    return float(np.median(f0s)) if len(f0s) >= 3 else None


# the pitch each cloned voice really speaks at (measured Jan 1, 2027; the clone is a little off its reference)
_REF_F0 = {"narrator_deep": 86.0, "narrator_woman": 191.0, "narrator_british": 125.0}


def _ref_path(voice="narrator"):
    return os.path.join(os.path.dirname(__file__), "voices", NARRATORS[voice])


def _ref_pitch(voice="narrator"):
    if voice not in _REF_F0:
        try:
            y, sr = sf.read(_ref_path(voice))
            if y.ndim > 1:
                y = y.mean(axis=1)
            _REF_F0[voice] = _pitch(_resample(y.astype(np.float64), sr))
        except Exception:
            _REF_F0[voice] = None
    return _REF_F0[voice]


def _level(x):
    """Gentle leveler: lifts quiet syllables (sentence endings) toward the average loudness, no pumping."""
    n = int(0.03 * SR)
    r = _frames_rms(x, 0.03)
    if len(r) < 3:
        return x
    target = np.median(r[r > 0.1 * r.max()])
    g = np.clip((target / r) ** 0.5, 0.8, 2.2)
    g[r < 0.04 * r.max()] = 1.0  # leave silence alone
    g = np.convolve(g, np.ones(5) / 5, mode="same")
    gain = np.interp(np.arange(len(x)), np.arange(len(g)) * n + n / 2, g)
    return np.tanh(x * gain * 1.1) / np.tanh(1.1)


def _sentences(text):
    """Split into sentences, but keep very short ones (1-3 words, e.g. 'Click.') glued to a neighbour:
    generated alone they come out with a strange, different tone."""
    parts = [p for p in re.split(r"(?<=[.!?])\s+", text.strip()) if p]
    out = []
    for p in parts:
        if out and (len(p.split()) <= 3 or len(out[-1].split()) <= 3):
            out[-1] = out[-1] + " " + p
        else:
            out.append(p)
    return out


def _narrator(text, voice="narrator"):
    if "cb" not in _models:
        import perth
        if getattr(perth, "PerthImplicitWatermarker", None) is None:  # optional dependency missing
            perth.PerthImplicitWatermarker = perth.DummyWatermarker
        from chatterbox.tts import ChatterboxTTS
        _models["cb"] = ChatterboxTTS.from_pretrained(device="cpu")
    import torch
    m = _models["cb"]
    pieces = []
    for sent in _sentences(text):
        if sent[-1] not in ".!?":
            sent += "."
        words = len(sent.split())
        best, best_score = None, -1e9
        for take in range(NARRATOR["takes"]):
            torch.manual_seed(int(hashlib.sha1(f"{sent}|{take}".encode()).hexdigest()[:8], 16))
            w = m.generate(sent, audio_prompt_path=_ref_path(voice), exaggeration=NARRATOR["exaggeration"],
                           cfg_weight=NARRATOR["cfg_weight"], temperature=NARRATOR["temperature"])
            x = _resample(w.squeeze(0).numpy().astype(np.float64), m.sr)
            sc = _take_score(x, words, voice)
            if sc > best_score:
                best, best_score = x, sc
            if sc > -0.8:  # good enough, no need for more takes
                break
        x = _trim(best, 0.02)
        x = x / (np.sqrt(np.mean(x ** 2)) + 1e-9) * 0.12  # same loudness for every sentence
        pieces += [_level(x), np.zeros(int(0.26 * SR))]
    out = np.concatenate(pieces[:-1]) if pieces else np.zeros(1)
    return _tempo(out, NARRATOR["tempo"])


def _kokoro(text, voice="am_onyx", speed=0.95):
    if "ko" not in _models:
        from kokoro_onnx import Kokoro
        _models["ko"] = Kokoro(os.path.join(KOKORO_DIR, "kokoro-v1.0.onnx"), os.path.join(KOKORO_DIR, "voices-v1.0.bin"))
    s, sr = _models["ko"].create(text, voice=voice, speed=speed, lang="en-us")
    return _resample(np.asarray(s, dtype=np.float64), sr)


def _trim(x, thr=0.01):
    idx = np.where(np.abs(x) > thr)[0]
    if len(idx) == 0:
        return x
    return x[max(0, idx[0] - int(0.03 * SR)): idx[-1] + int(0.08 * SR)]


def speak(text, voice="narrator"):
    """Returns mono float audio at SR for the line."""
    text = clean(text)
    os.makedirs(CACHE, exist_ok=True)
    key = hashlib.sha1(f"{voice}|v4|{text}".encode()).hexdigest()[:16]
    path = os.path.join(CACHE, key + ".wav")
    if os.path.exists(path):
        x, _ = sf.read(path)
        return x
    if voice in NARRATORS:
        x = _narrator(text, voice)
    elif voice == "radio":
        x = radio_fx(_kokoro(text, "am_onyx", 0.92))
    elif voice == "old":
        x = _kokoro(text, "bm_george", 0.88)
    elif voice == "woman":  # soft, breathy whisper for the woman from floor five
        x = _kokoro(text, "af_nicole", 0.82)
    elif voice == "copy":  # Nico's double: the voice Nico never uses, a little too slow and too friendly
        x = _kokoro(text, "am_puck", 0.84)
    elif voice == "santa":  # the thing in the Santa suit: slow, deep, too calm (pitched down)
        x = _resample(_kokoro(text, "am_onyx", 0.86), int(SR * 0.84))
    elif voice == "dryer":  # the man from dryer nine: slow, low, a little hoarse
        x = _resample(_kokoro(text, "bm_lewis", 0.8), int(SR * 0.9))
    elif voice == "child":  # the thing in the play tubes: a little girl's whisper, pitched up, a bit too slow
        x = _resample(_kokoro(text, "af_nicole", 0.8), int(SR * 1.18))
    elif voice == "phone":
        x = phone_fx(_kokoro(text, "am_puck", 0.9)) * 0.9
    else:
        raise ValueError(voice)
    x = norm(_trim(x), 0.85)
    sf.write(path, x, SR)
    return x


def unload():
    """Free the voice models (about 3 GB) before the frames are drawn, so the GitHub runner does not run out of memory."""
    import gc
    _models.clear()
    gc.collect()
