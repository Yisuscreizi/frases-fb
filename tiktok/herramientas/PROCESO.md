# Proceso diario: 3 videos virales para TikTok (lalotvoficial)

Todo en español (México). Videos verticales 1080x1920, de 63 a 75 s (TikTok solo paga videos de 1 minuto o más).

## 1. Temas
- Busca en la web lo más viral de HOY en TikTok y en noticias (México / mundo): noticias impactantes, gaming, ciencia, curiosidades.
- Mezcla 1 o 2 noticias del momento con 1 o 2 de "¿Qué pasaría si...?".
- No repitas temas que ya estén en `tiktok/` del repo.
- No uses temas de violencia, crimen, narco ni política partidista.

## 2. Guiones
- De 175 a 190 palabras cada uno. Primera frase = gancho fuerte. Cierre = pregunta para comentarios o "sígueme".
- Los números van escritos con letra (dieciséis, no 16) para que la voz los lea bien.
- Solo datos que confirmaste en la búsqueda.

## 3. Proyecto
Crea `proyecto.json` con el formato de `ejemplo_proyecto.json`: slug, titulo, guion, tag, bg (news | stars | nature), c1, c2, acc (colores RGB) y seg.
`seg` es una lista de 8 a 10 escenas [palabra_que_la_activa, emoji, TEXTO CORTO EN MAYÚSCULAS]. La primera escena lleva palabra "". Cada palabra tiene que aparecer en el guion y en orden.

## 4. Voz (en la PC del usuario, gratis)
- Escribe `guiones_voz.json` (lista de los guiones) y `GENERAR_VOCES.bat` en `C:\Users\Eduardo Aguilera\Downloads\Videos\TikTok_Virales\AAAA-MM-DD\` con device_commit_files. Usa el .bat de esta carpeta, cambiando la ruta DST a esa carpeta del día.
- Ejecútalo con computer use: abre el Explorador de archivos, navega a esa carpeta y haz doble clic en GENERAR_VOCES.bat.
- Revisa con device_list_dir hasta que aparezca `voz\LISTO.txt` (unos 100 s por video). Sube los wav con device_stage_files.

## 5. Render (en la nube)
`python3 render.py proyecto.json N voz_(N-1).wav video.mp4 miniatura.jpg` (pip: soundfile, opencv, pillow). Revisa 2 o 3 cuadros de cada video.

## 6. Publicar
- Copia el mp4 y el jpg a `tiktok/` del repo (Yisuscreizi/frases-fb) con el nombre del slug, haz commit y push.
- Programa en Metricool (blogId 5928916, red tiktok, zona America/Hermosillo) a las 10:00, 15:00 y 18:00 del día siguiente.
  - media = https://raw.githubusercontent.com/Yisuscreizi/frases-fb/main/tiktok/SLUG.mp4
  - videoThumbnailUrl = el .jpg
  - texto = descripción corta + 7 u 8 hashtags
  - tiktokData.title = título, isAigc = true
- Deja una copia en la carpeta del día en la PC: video, miniatura y titulo_y_descripcion.txt.
