# Genera clips de video con Wan2.1 1.3B en la RTX 3060.  python wan_clips.py clips.json carpeta
import json, os, sys, time, torch
from diffusers import AutoencoderKLWan, WanPipeline
from diffusers.utils import export_to_video
src, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
items = json.load(open(src, encoding='utf-8'))
MID = "Wan-AI/Wan2.1-T2V-1.3B-Diffusers"
print("WAN cargando (la primera vez descarga ~20 GB)...", flush=True)
vae = AutoencoderKLWan.from_pretrained(MID, subfolder="vae", torch_dtype=torch.float32)
pipe = WanPipeline.from_pretrained(MID, vae=vae, torch_dtype=torch.bfloat16)
pipe.enable_model_cpu_offload()
NEG = "cartoon, anime, illustration, text, watermark, logo, subtitles, blurry, low quality, distorted, static, still frame, deformed, ugly, jpeg artifacts"
for i, it in enumerate(items):
    f = os.path.join(out, f"clip_{i:02d}.mp4")
    if os.path.exists(f): continue
    t = time.time()
    g = torch.Generator("cpu").manual_seed(500 + i)
    fr = pipe(prompt=it["prompt"], negative_prompt=NEG, height=832, width=480, num_frames=81,
              guidance_scale=5.0, num_inference_steps=25, generator=g).frames[0]
    export_to_video(fr, f + ".tmp.mp4", fps=16); os.replace(f + ".tmp.mp4", f)
    print(f"WAN {i+1}/{len(items)} ({time.time()-t:.0f}s)", flush=True)
print("WAN LISTO", flush=True)
