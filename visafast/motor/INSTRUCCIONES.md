> **FORMATO RETIRADO (24-dic-2026).** Eduardo pidió los videos en 2D animado. Sigue `visafast/motor/PROCESO_2D_VISAFAST.md`.

# Visa Fast — 3 videos diarios (10:00, 15:00, 19:00, hora de Hermosillo)

Motor para hacer cada día 3 videos verticales (1080x1920) con la voz de Eduardo y publicarlos con Metricool
en la marca **VisaFast** (blogId 9021091), en **TikTok, Instagram (Reel), YouTube (Short) y Facebook (Reel)**.
Negocio: Visa Fast, trámites de visa americana (trámite, asesoría, adelanto de cita, renovación; precio especial
para familias y gestores; +1,500 referencias). WhatsApp 642 109 2078. Redes: IG @visafastmx, FB/YT @VisaFast.

## Los 3 videos del día
| Clave | Hora | Contenido |
|---|---|---|
| `am` | 10:00 | Testimonios y evidencias reales de clientes aprobados (escenas `hook`, `chat`, `grid`, `check`, `cta`). Cambia el gancho cada día. |
| `pm` | 15:00 | **Historia real sacada de internet** sobre visas americanas (negadas, aprobadas, preguntas raras del cónsul, errores, tips de entrevista). Busca una nota distinta cada día (WebSearch + WebFetch), cuéntala con tus palabras, sin copiar frases y sin nombre ni foto de la persona. Anímala con las escenas `hhook`, `hdocs`, `hvisa`, `hconsul`, `hdenied`, `hlesson`, `cta` y pon `src` = "Fuente: <medio>, <mes año>" en cada escena salvo la `cta`. |
| `noche` | 19:00 | Consejos y motivación para hacer el trámite: renovación, familias y gestores (precio especial), qué preguntan, mitos, requisitos, DS-160, adelanto de cita. Usa `question`, `check`, `price`, `chat`, `stamp`, `cta`. |

Revisa `historial.json` para no repetir historias, ganchos ni evidencias de los últimos días, y agrégale lo de hoy al final.

## Guion (dia.json)
`{"fecha": "YYYY-MM-DD", "videos": {"am": {"escenas": [...]}, "pm": {...}, "noche": {...}}}`
Cada escena: `{"type": ..., "text": "lo que dice la voz", ...campos de la escena}`. Total 25-40 s (6-8 escenas, frases de 1-2 oraciones).
- La **primera escena** es el gancho: pregunta o dato fuerte. Ponle `"cap": ""` (sin subtítulo; el título ya lo dice).
- La **última** siempre es `cta`, con `top` (ej. "ESCRÍBENOS", "TE PREPARAMOS"), `cap` corto (ej. "¡Escríbenos por WhatsApp!") y una voz que termine con: "Escríbenos al WhatsApp: sesenta y cuatro, veintiuno, cero nueve, veinte, setenta y ocho." (el número siempre se dice así).
- Los números en la voz van en palabras ("mil quinientas"). Si el subtítulo debe mostrar cifras, pon `cap` con cifras.
- Español mexicano natural, cercano y que motive a hacer el trámite. No prometas que la visa sale aprobada.

Tipos de escena (campos opcionales entre paréntesis):
- `hook`: `imgs` (2-3 ids de evidencia), `h` (2 líneas cortas, MAYÚSCULAS).
- `chat`: `img`, (`crop` [x0,y0,x1,y1] en ancho 738, `w`, `pill`, `h` [1-2 líneas], `rot`).
- `grid`: `imgs` (8 ids) — contador "+1,500 REFERENCIAS".
- `check`: `h` (2 líneas), `items` (3 textos cortos).
- `price`: precio especial familias y gestores.
- `question`: `q` (pregunta con \n, máx 3 renglones cortos), (`img` + `crop`, `tag`, `qs` tamaño 80-100).
- `stamp`: `img`, (`crop`), `h` [1 línea] — sello verde APROBADA.
- `hhook`: `h` (1-3 líneas), (`tag` = "HISTORIA REAL", `who` = "mujer"/"hombre").
- `hdocs`: `h` [1 línea], `docs` (3 etiquetas cortas).
- `hvisa`: `h` (2 líneas), (`heart` true/false, `who`).
- `hconsul`: `q` (pregunta del cónsul con \n), (`who`). Ponle `"cap": ""`.
- `hdenied`: `result` "DENEGADA" o "APROBADA", `h` [1 línea], (`who`).
- `hlesson`: `h` [1 línea], `bad` (0-1 textos), `good` (1-2 textos), máx 22 letras cada uno.
- `cta`: `top`, `cap`.
Evidencias disponibles: `evidencias.json` (id → qué muestra). Ya vienen con nombres y fotos de perfil difuminados.

## Archivos privados (están en la compu de Eduardo, NO en este repo)
Con `device_stage_files` (carpeta conectada `C:\Users\Eduardo Aguilera\Downloads\ChatterboxVoz`):
- `voz_eduardo.wav` (muestra de su voz)
- las 31 imágenes de `visafast_evidencias\` (lista los nombres con `device_list_dir`).
Quedan en `/mnt/user-data/uploads/ChatterboxVoz/...`. Exporta `VF_VOZ=<ruta del wav>` y `VF_EVID=<carpeta de las imágenes>` antes de correr voz.py y final.sh.
Si la compu no responde, dilo en el resumen de la corrida y no publiques nada ese día.

## Pasos
```bash
pip install --break-system-packages -q chatterbox-tts faster-whisper soundfile cairocffi
M=<ruta del repo>/visafast/motor; mkdir -p ~/vfday && cd ~/vfday   # escribe aquí dia.json
HF_HUB_DISABLE_XET=1 nohup python3 $M/voz.py dia.json > voz.log 2>&1 &   # ~1 min por frase (CPU); revisa voz.log hasta "FIN"
python3 $M/armar.py dia.json          # revisa con Whisper; si "MALAS" no está vacío, regenera esas: python3 $M/voz.py dia.json am_3  (y vuelve a armar)
for v in am pm noche; do bash $M/final.sh $v $(date +%Y%m%d)_$v.mp4; done
```
- Antes de publicar, saca 4-6 cuadros de cada video (`ffmpeg -ss T -i x.mp4 -frames:v 1 f.jpg`) y míralos: texto cortado, encimado o vacío → corrige el guion y vuelve a renderizar ese video.
- No corras voz.py y armar.py al mismo tiempo (se acaba la memoria).
- Sube los MP4 a `visafast/diario/` de este repo (commit y push a main) y usa la URL `https://raw.githubusercontent.com/Yisuscreizi/frases-fb/main/visafast/diario/<archivo>.mp4`.

## Publicar en Metricool (createScheduledPost, blogId 9021091, timezone America/Hermosillo)
- providers: tiktok, instagram, youtube, facebook. `instagramData`: {"type": "REEL", "showReelOnFeed": true}. `autoPublish` true. `videoCoverMilliseconds` 1000 (el primer cuadro ya es el gancho).
- `tiktokData`: `title` (gancho corto), PUBLIC_TO_EVERYONE, `commercialContentOwnBrand` true.
- `youtubeData`: `type` "short", `title` (gancho + " #shorts"), `madeForKids` false, `category` TRAVEL_EVENTS, `tags`.
- `facebookData`: `type` "REEL".
- `text`: gancho + 1-2 frases + "WhatsApp 642 109 2078" + 4-5 hashtags (#visaamericana #tramitedevisa #visafast + 2 del tema, ej. #visaaprobada #entrevistavisa #renovaciondevisa #visafamiliar #hermosillo).
- Si una hora ya pasó cuando termines, programa ese video 20 min después de ahora.
