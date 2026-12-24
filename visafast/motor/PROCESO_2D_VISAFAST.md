# Visa Fast: videos 2D animados con la voz de Eduardo (3 al día)

ÚNICO formato vigente desde el 24-dic-2026 (pedido por Eduardo: "modifícame ese nuevo formato para los videos de publicidad de visa").
El formato viejo (INSTRUCCIONES.md, voz.py, armar.py, render*.py, final.sh) está RETIRADO; no lo uses. Siguen sirviendo `evidencias.json` e `historial.json`.
Motor: `tiktok/motor2d/` (lee su `references/dibujos.md`; el proceso general está en `tiktok/motor2d/PROCESO_2D.md`). Marca y cierre: `visafast/motor2d/comun.js`. Modelos: `visafast/motor2d/ejemplo/`.

## Negocio
Visa Fast, trámites de visa americana: trámite, asesoría, adelanto de cita, renovación; precio especial para familias y gestores; +1,500 referencias.
WhatsApp 642 109 2078. IG @visafastmx, FB y YT @VisaFast. **Nunca prometas que la visa sale aprobada** ni inventes clientes, cifras o testimonios.

## 0. Cuántos videos tocan
getScheduledPosts (brandId 9021091, America/Hermosillo) de hoy a 3 días adelante. Horarios: 10:00 `am`, 15:00 `pm`, 19:00 `noche`.
Cuenta solo `draft: false`. Llena los huecos más próximos (mínimo 20 min en el futuro), máximo 4 videos por corrida. Si no hay huecos, termina en silencio.

## 1. Los 3 tipos (revisa `historial.json` y no repitas tema, historia ni evidencias recientes)
- `am`: evidencias reales de clientes aprobados. 3 fotos con `evid(id, x, y, cuando, {w, rot})`. La voz solo dice lo que la evidencia muestra (`evidencias.json`).
- `pm`: historia real o dato sobre visas, sacado de internet (WebSearch + WebFetch), con palabras propias, sin nombre ni foto del solicitante. Fuente en pantalla: 2.º argumento de `conMarca(escenas, 'Fuente: medio, mes año')`.
- `noche`: consejos para el trámite (renovación, familias, entrevista, requisitos, DS-160, adelanto de cita). Confirma requisitos en travel.state.gov o la embajada.

## 2. Guion
75-115 palabras, 8-10 frases (35-55 s). Gancho en pregunta, de preferencia con 3 opciones ("¿aprobada, negada o pendiente?") → un bloque por opción → "Así que..." → en qué ayuda Visa Fast → `cta`.
La última frase SIEMPRE:
`{"id":"cta","texto":"Escríbenos al WhatsApp: 642 109 2078","decir":"Escríbenos al WhatsApp: sesenta y cuatro, veintiuno, cero nueve, veinte, setenta y ocho."}`
Números y siglas se escriben como suenan en `decir` (DS-160 = "de ese ciento sesenta"; 221(g) = "dos veintiuno ge").

## 3. Archivos privados (SOLO en la PC de Eduardo)
`C:\Users\Eduardo Aguilera\Downloads\ChatterboxVoz`: `voz_eduardo.wav` y la carpeta `visafast_evidencias\` (`<id>-image.jpg`). Tráelos con device_stage_files.
NUNCA subas la muestra de voz ni las fotos sueltas al repositorio ni a ningún lado público; las evidencias solo salen dentro del video y recortadas (tabla `RE` de comun.js: sin encabezado del chat, sin nombres). Si usas una evidencia que no está en `RE`, agrega su recorte y míralo en grande.
Si la PC no responde, no publiques nada y dilo en el resumen.

## 4. Hacerlo
Clona con `git sparse-checkout set --no-cone '/tiktok/motor2d/' '/visafast/motor/' '/visafast/motor2d/'`.
```
M=<repo>/tiktok/motor2d; V=<repo>/visafast/motor2d ; mkdir -p ~/vf && cp $V/comun.js ~/vf/ && cd ~/vf    # una carpeta por video: AAAAMMDD_tipo/{guion.json,escenas.js}
python3 -m venv /tmp/cb && /tmp/cb/bin/pip install -q chatterbox-tts soundfile faster-whisper "setuptools<81"
/tmp/cb/bin/python $M/scripts/voz.py X/guion.json X/out --motor chatterbox --muestra <voz_eduardo.wav> --pausa 0.28   # ~1 min por frase, con nohup
mkdir -p /tmp/n && cd /tmp/n && npm init -y && npm i @napi-rs/canvas; export NODE_PATH=/tmp/n/node_modules ; cd ~/vf
node $M/scripts/render.js X/escenas.js X/out/tiempos.json --fotos <visafast_evidencias> --hoja hoja.jpg --cada 1.4   # MÍRALA: nada encimado, vacío ni cortado
node $M/scripts/render.js X/escenas.js X/out/tiempos.json X/out/voz.wav VF_AAAAMMDD_tipo.mp4 --sfx 0.4 --fotos <visafast_evidencias>
node $M/scripts/render.js X/escenas.js X/out/tiempos.json --fotos <visafast_evidencias> --cuadro SEG VF_AAAAMMDD_tipo.jpg   # portada: el cuadro más llamativo
```
**No termines la corrida mientras la voz se esté haciendo.** Si das tu respuesta final con el proceso en segundo plano, la sesión se apaga y se pierde todo. Espera en primer plano y repite hasta que aparezca `X/out/voz.wav`:
`timeout 580 bash -c 'until [ -f X/out/voz.wav ]; do sleep 10; done'; tail -3 voz.log` (con timeout de 600000 ms). Haz un video completo (voz, render, push y programado) antes de empezar el siguiente, para que lo hecho ya cuente si algo se corta.
Lee las líneas REVISAR de voz.py: palabra repetida, cortada o inventada → borra ese wav y su .txt en `out/frases/` y repite. Revisa siempre el número de WhatsApp.
Sin música. Las escenas se copian de los ejemplos: mismo encabezado, `conMarca([...])`, `cta({linea:'...'})`; una escena por frase y algo nuevo cada 1-1.5 s.

## 5. Publicar
- mp4 y jpg a `visafast/2d/`; guion y escenas a `visafast/motor2d/ejemplo/<slug>/`; lo hecho a `historial.json`. Commit, `git pull --rebase`, push. Espera a que la URL raw dé 200.
- createScheduledPost, blogId 9021091 (NUNCA otra marca), providers tiktok + instagram + youtube + facebook, autoPublish true, draft false,
  media `https://raw.githubusercontent.com/Yisuscreizi/frases-fb/main/visafast/2d/<archivo>.mp4`, videoThumbnailUrl el .jpg.
  instagramData {type REEL, showReelOnFeed true}; tiktokData {title, privacyOption PUBLIC_TO_EVERYONE, commercialContentOwnBrand true}; youtubeData {title + " #shorts", type short, privacy public, madeForKids false, category TRAVEL_EVENTS, tags}; facebookData {type REEL}.
  Texto: gancho + 1-2 frases + "WhatsApp 642 109 2078" + 4-5 hashtags (#visaamericana #tramitedevisa #visafast + 2 del tema).
- Verifica con getScheduledPosts, y mira si las publicaciones de ayer dieron error en alguna red; ponlo en el resumen con el mensaje exacto.
