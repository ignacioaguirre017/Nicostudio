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
    return re.sub(r"\s+", " ", speakable(text.replace("*", ""))).strip()


def _resample(x, sr):
    if sr == SR:
        return x
    n = int(len(x) * SR / sr)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


# Narrator voice "2A - Americana suave (mezcla)", chosen by the owner on Dec 7, 2026:
# Chatterbox cloning a Kokoro blend of am_onyx + am_michael, then played 8% faster.
NARRATOR = {"ref": os.path.join(os.path.dirname(__file__), "voices", "narrator_ref.wav"),
            "exaggeration": 0.3, "cfg_weight": 0.55, "tempo": 1.08}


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


def _narrator(text):
    if "cb" not in _models:
        import perth
        if getattr(perth, "PerthImplicitWatermarker", None) is None:  # optional dependency missing
            perth.PerthImplicitWatermarker = perth.DummyWatermarker
        from chatterbox.tts import ChatterboxTTS
        _models["cb"] = ChatterboxTTS.from_pretrained(device="cpu")
    m = _models["cb"]
    w = m.generate(text, audio_prompt_path=NARRATOR["ref"], exaggeration=NARRATOR["exaggeration"],
                   cfg_weight=NARRATOR["cfg_weight"])
    return _tempo(_resample(w.squeeze(0).numpy().astype(np.float64), m.sr), NARRATOR["tempo"])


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
    key = hashlib.sha1(f"{voice}|v3|{text}".encode()).hexdigest()[:16]
    path = os.path.join(CACHE, key + ".wav")
    if os.path.exists(path):
        x, _ = sf.read(path)
        return x
    if voice == "narrator":
        x = _narrator(text)
    elif voice == "radio":
        x = radio_fx(_kokoro(text, "am_onyx", 0.92))
    elif voice == "old":
        x = _kokoro(text, "bm_george", 0.88)
    elif voice == "woman":  # soft, breathy whisper for the woman from floor five
        x = _kokoro(text, "af_nicole", 0.82)
    elif voice == "copy":  # Nico's double: the voice Nico never uses, a little too slow and too friendly
        x = _kokoro(text, "am_puck", 0.84)
    elif voice == "phone":
        x = phone_fx(_kokoro(text, "am_puck", 0.9)) * 0.9
    else:
        raise ValueError(voice)
    x = norm(_trim(x), 0.85)
    sf.write(path, x, SR)
    return x
