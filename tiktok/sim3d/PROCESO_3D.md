# Videos 3D HD (aprobado dic 2026)
1. Guion (guion.json) -> voz en la PC (ChatterboxVoz\0_VOZ_HOY.bat) -> voz.py --audio narr.wav -> out/tiempos.json
2. Escena Blender (*_escena.py + params_*.py) -> se copia a Downloads\Videos\TikTok_Virales\3D_PC\<video>\ y se lanza un .bat
   en Downloads\ChatterboxVoz (doble clic con computer use). Eevee, taa 10, shadow_resolution_scale 0.5 (~0.4 s/cuadro en RTX 3060).
   Esferas grandes con visible_shadow=False. Parent con matrix_parent_inverse (no copiar matrix_world sin update).
3. Bajar fondo_*.mp4 -> kit/sobre.py CARPETA fondo.mp4 [params] -> video.mp4 (subtítulos estilo viral, medidor, letreros, voz limpia).
4. GitHub tiktok/sim/<nombre>.mp4 -> Metricool 5928916 (tiktok+youtube short+facebook REEL), 9:00/14:00/20:00.
NUNCA subir voz_eduardo.wav.
