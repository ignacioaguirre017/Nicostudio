"""Voices. Narrator = Chatterbox (MIT, calm style). The radio/phone voice in the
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


def clean(text):
    return re.sub(r"\s+", " ", text.replace("*", "")).strip()


def _resample(x, sr):
    if sr == SR:
        return x
    n = int(len(x) * SR / sr)
    return np.interp(np.linspace(0, len(x) - 1, n), np.arange(len(x)), x)


def _narrator(text):
    if "cb" not in _models:
        import perth
        if getattr(perth, "PerthImplicitWatermarker", None) is None:  # optional dependency missing
            perth.PerthImplicitWatermarker = perth.DummyWatermarker
        from chatterbox.tts import ChatterboxTTS
        _models["cb"] = ChatterboxTTS.from_pretrained(device="cpu")
    m = _models["cb"]
    w = m.generate(text, exaggeration=0.4, cfg_weight=0.5)
    return _resample(w.squeeze(0).numpy().astype(np.float64), m.sr)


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
    key = hashlib.sha1(f"{voice}|{text}".encode()).hexdigest()[:16]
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
    elif voice == "phone":
        x = phone_fx(_kokoro(text, "am_puck", 0.9)) * 0.9
    else:
        raise ValueError(voice)
    x = norm(_trim(x), 0.85)
    sf.write(path, x, SR)
    return x
