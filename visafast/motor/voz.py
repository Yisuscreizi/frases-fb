# Genera la voz de Eduardo (Chatterbox, en CPU) para cada escena de dia.json -> audio/<video>_<n>.wav
import json, time, sys, os, numpy as np, soundfile as sf, torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
torch.set_num_threads(2)
AQUI = os.path.dirname(os.path.abspath(__file__))
REF = os.environ.get("VF_VOZ", os.path.join(AQUI, "assets", "voz_eduardo.wav"))
dia = json.load(open(sys.argv[1])); os.makedirs("audio", exist_ok=True)
solo = sys.argv[2:]
m = ChatterboxMultilingualTTS.from_pretrained(device="cpu"); print("modelo listo", flush=True)
for v, esc in dia["videos"].items():
    for i, s in enumerate(esc["escenas"]):
        name = f"audio/{v}_{i}.wav"
        if solo and f"{v}_{i}" not in solo: continue
        if not solo and os.path.exists(name): continue
        torch.manual_seed(int(time.time()) % 10000 if solo else 7 + i); t = time.time()
        w = m.generate(s["text"], language_id="es", audio_prompt_path=REF, exaggeration=0.6, cfg_weight=0.5, temperature=0.75)
        y = w.squeeze().cpu().numpy().astype(np.float32); sf.write(name, y, m.sr)
        print(f"{v}_{i}: {len(y)/m.sr:.1f}s en {time.time()-t:.0f}s", flush=True)
print("FIN", flush=True)
