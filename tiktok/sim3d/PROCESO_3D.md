# Videos 3D HD (aprobado dic 2026)
1. Guion (guion.json) -> voz en la PC (ChatterboxVoz\0_VOZ_HOY.bat) -> voz.py --audio narr.wav -> out/tiempos.json
2. Escena Blender (*_escena.py + params_*.py) -> se copia a Downloads\Videos\TikTok_Virales\3D_PC\<video>\ y se lanza un .bat
   en Downloads\ChatterboxVoz (doble clic con computer use). Eevee, taa 10, shadow_resolution_scale 0.5 (~0.4 s/cuadro en RTX 3060).
   Esferas grandes con visible_shadow=False. Parent con matrix_parent_inverse (no copiar matrix_world sin update).
3. Bajar fondo_*.mp4 -> kit/sobre.py CARPETA fondo.mp4 [params] -> video.mp4 (subtítulos estilo viral, medidor, letreros, voz limpia).
4. GitHub tiktok/sim/<nombre>.mp4 -> Metricool 5928916 (tiktok+youtube short+facebook REEL), 9:00/14:00/20:00.
NUNCA subir voz_eduardo.wav.

## Notas (30-dic)
- Escenas nuevas: header (de rapido_escena.py) + kit3d_base.py + comun.py + <tema>_parte.py. params_gen.py arma los segmentos.
- clip_start de la cámara NUNCA menor a 0.1 en Eevee (con 0.02 todo sale negro).
- Niebla/vapor con esferas transparentes se ve como bolas grises en Eevee: no usar.
- Para arreglar partes: params con f_ini/f_fin, render del rango y kit/empalmar.py base.mp4 out.mp4 parche.mp4:f0.
- Si la voz de Chatterbox se salta frases (alineación <90%), volver a grabar ese texto.

## Capas de realismo (31-dic) — realismo.py
Activar con "real": {"muestras": 16} en params (y "real": true en escena.json para el posproceso de sobre.py).
1 r_detalle_geom (bisel)  2 r_pbr (rugosidad/suciedad/micro relieve)  3 r_cielo_fisico (cielo MULTIPLE_SCATTERING, fuerza 0.07)
4 r_render (raytracing + GI rápida)  5 r_nubes_vol (volumen)  6 r_oceano (modificador Ocean, sin espuma)
7 r_camara_cine (motion blur, DOF, vibración)  8 post_real en sobre.py/post.py (bloom, aberración, viñeta, grano).
Costo: ~2.8 s/cuadro en la RTX 3060 (un video de 70 s ≈ 1.6 h). "stills": [frames] en params renderiza fotos de prueba.
No usar neblina en el mundo (en Cycles pone todo negro): r_neblina usa una caja.
