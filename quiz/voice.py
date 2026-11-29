"""Voix anglaises de Ding et Dang (Kokoro v1.0 via sherpa-onnx), effet « voix d'enfant » par lecture accélérée."""
import hashlib, os
from math import gcd
import numpy as np, soundfile as sf
from scipy.signal import resample_poly

K = "/home/claude/voice/sherpa/kokoro-multi-lang-v1_0/"
SR = 44100
# personnage -> (locuteur Kokoro, vitesse de synthèse, accélération de lecture)
CAST = {"ding": (18, 0.9, 1.2),    # am_puck
        "dang": (3, 0.9, 1.18),    # af_heart
        "both": None}
CACHE = "/tmp/quiz_tts"; os.makedirs(CACHE, exist_ok=True)
_t = {}


def _tts():
    if "t" not in _t:
        import sherpa_onnx
        cfg = sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
            kokoro=sherpa_onnx.OfflineTtsKokoroModelConfig(model=K + "model.onnx", voices=K + "voices.bin", tokens=K + "tokens.txt",
                                                           data_dir=K + "espeak-ng-data",
                                                           lexicon=K + "lexicon-us-en.txt," + K + "lexicon-zh.txt", lang="en-us"),
            num_threads=2))
        _t["t"] = sherpa_onnx.OfflineTts(cfg)
    return _t["t"]


RESPELL = {"choo": "chew", "nee": "knee", "grrr": "gur", "grr": "gur", "hoo": "who", "blub": "blob", "pawoo": "pa woo",
           "aah": "ah", "ooh": "ooh", "putt": "putt"}
_lex = set()


def _fix(text):
    import re
    if not _lex:
        for l in open(K + "lexicon-us-en.txt", encoding="utf-8"):
            _lex.add(l.split(" ", 1)[0])
    out = []
    for tok in re.split(r"(\W+)", text):
        w = tok.lower()
        if w in RESPELL:
            r = RESPELL[w]; tok = r.capitalize() if tok[:1].isupper() else r
        elif tok and tok.isalpha() and w not in _lex:
            print("OOV:", tok)
        out.append(tok)
    return "".join(out).replace("-", " ")


def say(who, text):
    if who == "both":
        a, b = say("ding", text), say("dang", text)
        n = max(len(a), len(b)); out = np.zeros(n); out[:len(a)] += a * 0.6; out[:len(b)] += b * 0.6
        return out / (np.abs(out).max() + 1e-9) * 0.9
    sid, speed, play = CAST[who]
    key = hashlib.md5(f"{who}|{text}|{CAST[who]}|q1".encode()).hexdigest()
    fn = f"{CACHE}/{key}.wav"
    if os.path.exists(fn):
        return sf.read(fn)[0]
    a = _tts().generate(_fix(text), sid=sid, speed=speed)
    y = np.asarray(a.samples, dtype=np.float64); sr = a.sample_rate
    src = int(round(sr * play)); g = gcd(SR, src)
    y = resample_poly(y, SR // g, src // g)
    i = np.flatnonzero(np.abs(y) > 0.02 * np.abs(y).max())
    if i.size:
        y = y[max(0, i[0] - 800): i[-1] + 6000]
    y = y / (np.abs(y).max() + 1e-9) * 0.9
    sf.write(fn, y, SR)
    return y
