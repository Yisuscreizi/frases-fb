> **FORMATO RETIRADO (24-dic-2026).** Eduardo ya no quiere estos videos. Sigue `tiktok/motor2d/PROCESO_2D.md`.

# Proceso diario: 3 videos ANIMADOS (caricatura 2D) con la voz de Eduardo

Formato que SÍ funciona (el del semáforo hizo 895 vistas en 5 h). NO usar HelloGen, ni Higgsfield, ni ElevenLabs.
Nada de "Top 5", ni fotos fijas, ni escenas 3D: SOLO caricatura 2D con este motor.

## Temas
Historias REALES y sorprendentes del día a día, sobre todo carros, calles y tránsito: "el primer X fue…",
"lo inventó… y lo regaló / no le creyeron", inventos, primeras veces, leyes absurdas. Gancho en la primera frase.
Investiga con WebSearch y no inventes datos (fechas, cifras, nombres). Nada de noticias.
Temas ya hechos (no repetir): primer semáforo explotó; primera multa a 13 km/h; cinturón regalado (Volvo);
limpiaparabrisas inventado por una mujer; bolsa de aire (Hetrick); primera atropellada (Bridget Driscoll); Bertha Benz se robó el primer carro; control de crucero inventado por un ciego (Ralph Teetor); el primer parquímetro (Oklahoma 1935).
Ejemplo de script de 2 videos de más de 1 minuto: hoy19.py; de 1 video: bertha.py.
Ve agregando aquí cada tema nuevo que hagas.
PENDIENTES (20, 21, 23 y 24 dic, sin acceso a las carpetas de la PC; el 23 y el 24: "la ventana de Claude desktop no está disponible" al pedir permiso de carpetas, el permiso de Explorador tardó 15 h en aprobarse):
guiones LISTOS en `tiktok/pendientes/guiones_voz_2026-12-20.json` y animación LISTA y probada (con voz de prueba) en `hoy20.py`
(0 = Eno, el del alto que nunca manejó; 1 = Ley de la Bandera Roja PARTE 1; 2 = Florence Lawrence, la actriz que inventó la direccional y nunca la patentó).
Solo falta: voz con Chatterbox → `python3 hoy20.py <json> <idx> voz_<idx>.wav <salida>.mp4 <mini>.jpg` (revisa cuadros con ONLY) → subir y programar.
Úsalos primero y luego pásalos a "ya hechos". (El parquímetro del 19 ya se hizo.)
OJO en los scripts: no llames OUT a la ruta de salida, OUT es el color de contorno del motor (usa OUTP).

## Guion (por video)
OBLIGATORIO: el video final debe durar MÁS DE 65 segundos (TikTok solo paga videos de 1 minuto o más).
Eso son ~170-200 palabras con la voz de Eduardo; si el render sale de menos de 65 s, alarga el guion y repite la voz.
Español mexicano, frases cortas, una historia con giro. Gancho fuerte en los primeros 2 segundos.
Para ganar SEGUIDORES (no solo vistas): cada día, 1 de los 3 videos se divide en "PARTE 1" y la PARTE 2 sale al día
siguiente; la parte 1 se corta en el momento más tenso y termina con "Sígueme para que no te pierdas la parte 2".
Los otros 2 terminan con una pregunta + "Sígueme para más historias así". Pon "PARTE 1" en el título del video y del post.
Mantén la cuenta en un solo tema (historias reales de carros, calles e inventos del día a día); nada de noticias ni temas sueltos.
Las 3 historias van en un solo `guiones_voz.json` (lista de 3 textos).

## Voz (en la PC de Eduardo, Chatterbox)
1. Commit `guiones_voz.json` a `C:\Users\Eduardo Aguilera\Downloads\Videos\TikTok_Virales\<NN_fecha>\guiones_voz.json`.
2. Commit `C:\Users\Eduardo Aguilera\Downloads\ChatterboxVoz\0_VOZ_HOY.bat` (force) con DST apuntando a esa carpeta
   (copia del formato de abajo).
3. Computer use: File Explorer (tier click). Abre una PESTAÑA NUEVA ("Agregar nueva pestaña") para no mover las ventanas
   de Eduardo → Descargas → ChatterboxVoz → doble clic en `0_VOZ_HOY.bat` (app_ax_find título "0_VOZ_HOY").
   Si otro chat de Claude tiene el Explorador, espera y reintenta cada 3-4 min hasta 30 min.
4. Espera `voz\voz_0.wav`, `voz_1.wav`, `voz_2.wav` y `voz\LISTO.txt` (2-6 min). Stage los wav.

```
@echo off
title Generando voz - NO CERRAR
set "DST=%USERPROFILE%\Downloads\Videos\TikTok_Virales\<CARPETA>"
if not exist "%DST%\voz" mkdir "%DST%\voz"
cd /d "%USERPROFILE%\Downloads\ChatterboxVoz"
venv\Scripts\python.exe narrar.py "%DST%\guiones_voz.json" "%DST%\voz\voz" > "%DST%\log.txt" 2>&1
echo LISTO > "%DST%\voz\LISTO.txt"
exit
```
(con fin de línea CRLF)

## Animación
Motor: `caricatura.py` (cairo). Ejemplos completos para copiar el estilo: `semaforo.py`, `multa.py`, `cinturon.py`, `hoy3.py`.
- `pip install cairocffi soundfile` si falta.
- Escribe un script por día (como `hoy3.py`) con 6-9 escenas por video, ancladas a palabras del guion con `T('palabra')`
  (las anclas deben ser únicas; usa `T('palabra', 2)` para la 2ª aparición).
- Cada escena: fondo (sky/ground/road/edificios), monitos `person()` con gorros (top, police, cap, lady, girl, glasses, hard),
  vehículos (benz, oldcar, modcar, carriage, tram, train, firetruck), `badge()` (año/lugar), `card()` con emoji,
  `bubble()` de diálogo, `explosion()` para golpes, `gauge()`, `speed_sign()`, `item_row()` para listas.
- Primera escena: título gancho grande arriba (blanco + amarillo). Última: pregunta grande + card "COMENTA".
- Prueba con `ONLY=1.5,6,11,...` (guarda /tmp/sm_*.png) y MIRA los cuadros antes del render final.
- `render_video(G, S, SC, OUT, THUMB, booms=[...], pops=[...])` hace subtítulos, música (pad.wav), efectos y el mp4.

## Publicar
- Copia los mp4 a `tiktok/` del repo Yisuscreizi/frases-fb, commit, `git pull --rebase` y push. Espera a que
  `https://raw.githubusercontent.com/Yisuscreizi/frases-fb/main/tiktok/<archivo>.mp4` dé 200.
- Metricool blogId 5928916 (America/Hermosillo), providers tiktok + youtube + facebook:
  tiktokData (PUBLIC_TO_EVERYONE, title), youtubeData (type short, madeForKids false, category EDUCATION, title con #shorts),
  facebookData (type REEL, title). Texto con gancho + pregunta + hashtags.
- Horarios: 9:00, 14:00 y 20:00 (si ya pasó la hora, el siguiente hueco libre del día).
- Verifica con getScheduledPosts que queden programados.
