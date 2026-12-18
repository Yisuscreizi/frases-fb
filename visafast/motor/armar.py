# Revisa cada audio con Whisper (que diga el texto), lo recorta y arma <video>_meta.json + <video>_raw.wav
import json, re, sys, unicodedata, difflib, numpy as np, soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel
dia = json.load(open(sys.argv[1])); vids = sys.argv[2:] or list(dia["videos"])
wm = WhisperModel("small", device="cpu", compute_type="int8", cpu_threads=2)
def norm(s):
    s = unicodedata.normalize("NFD", s.lower()); s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"[^a-z0-9 ]", " ", s).split()
malas = []
for v in vids:
    esc = dia["videos"][v]["escenas"]; parts = []; meta = []
    for i, s in enumerate(esc):
        y, sr = sf.read(f"audio/{v}_{i}.wav")
        segs, _ = wm.transcribe(resample_poly(y, 2, 3).astype(np.float32), language="es", word_timestamps=True)
        ws = [w for sg in segs for w in sg.words]; txt = " ".join(w.word for w in ws)
        sc = difflib.SequenceMatcher(None, norm(s["text"]), norm(txt)).ratio()
        print(v, i, round(sc, 2), "|", txt, flush=True)
        if (sc < 0.75 and not any(ch.isdigit() for ch in txt)) or not ws: malas.append(f"{v}_{i}")
        if ws:
            a = max(0, int((ws[0].start - 0.06) * sr)); b = min(len(y), int((ws[-1].end + 0.16) * sr)); y = y[a:b].copy()
        fi = int(.012 * sr); fo = int(.07 * sr); y[:fi] *= np.linspace(0, 1, fi); y[-fo:] *= np.linspace(1, 0, fo)
        gap = 0.3 if i < len(esc) - 1 else 1.5
        seg = np.concatenate([np.zeros(int(.06 * sr)), y, np.zeros(int(gap * sr))]); parts.append(seg)
        meta.append(dict(s, dur=len(seg) / sr))
    sf.write(f"{v}_raw.wav", np.concatenate(parts), sr); json.dump(meta, open(f"{v}_meta.json", "w"), ensure_ascii=False)
print("MALAS:", malas)
