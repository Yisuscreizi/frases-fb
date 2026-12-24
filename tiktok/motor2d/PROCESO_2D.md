# Proceso diario: videos explicativos 2D con la voz de Eduardo

ÚNICO formato vigente desde el 24-dic-2026 (pedido por Eduardo; modelo: reel "¿Marshalls, Ross o Burlington?").
Ya NO se usan: caricatura.py, escenas 3D "cómo funciona", Top 5, fotos fijas, HelloGen, Higgsfield ni ElevenLabs.

## 0. Cuántos videos tocan
Con getScheduledPosts (brandId 5928916, America/Hermosillo) mira de hoy a 5 días adelante los horarios 09:00, 14:00 y 20:00.
Cuenta solo publicaciones con `draft: false`. Llena los huecos más próximos, máximo 4 videos por corrida (3 del día y 1 para ir juntando días de reserva), siempre al menos 20 min en el futuro.
Si no hay huecos en esos días, termina en silencio.

## 1. Tema
Eduardo pidió este formato para TODO 2027, sin fecha de fin. Toma el tema del mes en `TEMAS_2027.md` y completa con temas libres del mismo estilo.
Los lunes mira en Metricool qué videos de la semana tuvieron más vistas y haz más temas parecidos.
Comparaciones "¿A, B o C?", "¿por qué...?", "¿qué pasa si...?" y "N secretos de..." de la vida diaria que le sirvan a un latino en México o Estados Unidos:
compras, dinero, carros, casa, viajes, salud cotidiana, tecnología. Mezcla: 2 de 3 deben ser comparaciones.
Investiga con WebSearch cada cifra, precio, ley o consejo; lo que no se confirme, no va. En seguridad o salud, solo fuentes serias. Nada de noticias, política ni crimen.
Marcas: solo su nombre como texto normal, sin copiar logos.

Temas ya hechos (no repetir; agrega aquí los nuevos): Walmart/Costco/Sam's; visas turista/trabajo/estudiante; quedarse sin frenos; hoyito de la ventana del avión;
efectivo/débito/crédito; gasolina/híbrido/eléctrico; no dormir 3 días; 5 secretos del carro; dónde esconderse de un rayo; lotería junto o en pagos; Magna/Premium/Diésel.

## 2. Guion
185-200 palabras (más de 62 s; TikTok solo paga videos de 1 minuto o más). 12-14 frases. Formato de `ejemplo/compras/guion.json`:
`id`, `texto` (lo que se ve, `*clave*` con recuadro) y `decir` (cuando se pronuncia distinto: números en letra, marcas como suenan).
Estructura: pregunta con opciones → "parecen iguales, pero..." → un bloque por opción con su truco → "Así que: ..." → "Mándaselo a ese amigo que...".

## 3. Voz (la de Eduardo, en la nube)
La muestra `voz_eduardo.wav` está SOLO en su PC, en `C:\Users\Eduardo Aguilera\Downloads\Videos\TikTok_Virales` (original en `Downloads\ChatterboxVoz`). Tráela con device_stage_files.
Nunca la subas al repositorio ni a ningún lado público. Si la PC no responde, no publiques con otra voz: avisa y termina.
```
python3 -m venv /tmp/cb && /tmp/cb/bin/pip install -q chatterbox-tts soundfile faster-whisper "setuptools<81"
/tmp/cb/bin/python scripts/voz.py guion.json out --motor chatterbox --muestra /ruta/voz_eduardo.wav --pausa 0.28
```
Tarda ~1 min por frase; córrelo en segundo plano (nohup) y escribe las escenas mientras. Si se corta, el mismo comando sigue donde se quedó.
**No termines la corrida mientras la voz se esté haciendo.** Si das tu respuesta final con el proceso en segundo plano, la sesión se apaga y se pierde todo. Espera en primer plano y repite hasta que aparezca `out/voz.wav`:
`timeout 580 bash -c 'until [ -f out/voz.wav ]; do sleep 10; done'; tail -3 voz.log` (con timeout de 600000 ms). Haz un video completo (voz, render, push y programado) antes de empezar el siguiente, para que lo hecho ya cuente si algo se corta.
Lee las líneas REVISAR: "65" por "sesenta y cinco" está bien; palabras repetidas, cortadas o inventadas no: borra ese wav y su .txt en `out/frases/` y repite.

## 4. Escenas
Copia `ejemplo/compras/escenas.js` y mira los demás ejemplos. `ejemplo/comun.js` trae píldora, tabla y cierre. Catálogo: `references/dibujos.md`.
Una escena por frase, otro fondo en cada una, algo nuevo cada 1-1.5 s, todo amarrado con T('frase','palabra').
```
mkdir -p /tmp/n && cd /tmp/n && npm init -y && npm i @napi-rs/canvas ; export NODE_PATH=/tmp/n/node_modules
node scripts/render.js escenas.js out/tiempos.json --hoja hoja.jpg --cada 1.4     # MÍRALA y corrige vacíos, encimados y faltas
node scripts/render.js escenas.js out/tiempos.json out/voz.wav video.mp4 --sfx 0.45
node scripts/render.js escenas.js out/tiempos.json --cuadro SEG portada.jpg       # el cuadro más llamativo
```
Sin música. Comprueba con ffprobe que dure más de 61 s y tenga audio.

## 5. Publicar
- Copia mp4 y jpg a `tiktok/2d/`, y guion y escenas a `tiktok/motor2d/ejemplo/<slug>/`. Agrega el tema a la lista de arriba. Commit, `git pull --rebase`, push. Espera a que la URL raw dé 200.
- Metricool blogId 5928916, una publicación con facebook + tiktok + youtube:
  media `https://raw.githubusercontent.com/Yisuscreizi/frases-fb/main/tiktok/2d/<slug>.mp4`, videoThumbnailUrl el .jpg, autoPublish true, draft false.
  facebookData {type REEL, title}; tiktokData {title, privacyOption PUBLIC_TO_EVERYONE, isAigc true}; youtubeData {title + " #shorts", type short, privacy public, madeForKids false, category, tags}.
  Texto: gancho + pregunta + 4 hashtags.
- Verifica con getScheduledPosts. No toques las publicaciones de otras marcas ni las que ya estén programadas.
