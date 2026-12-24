> **FORMATO RETIRADO (24-dic-2026).** Eduardo ya no quiere estos videos. Sigue `tiktok/motor2d/PROCESO_2D.md`.

# Proceso diario: 3 videos virales para TikTok (lalotvoficial)

Todo en español (México). Videos verticales 1080x1920, de 63 a 75 s (TikTok solo paga videos de 1 minuto o más).

## 1. Temas (nicho de la cuenta, pedido por el usuario el 14-dic-2026)
SOLO dos tipos de video, de la vida diaria y que le interesen a cualquiera:
- **"¿Qué pasaría si...?" de la vida diaria**: situaciones reales que le pueden pasar a cualquiera y qué hacer. Ejemplos: si te quedas sin frenos en la carretera, si tu carro cae a un canal o al agua, si se te poncha una llanta a alta velocidad, si te quedas encerrado en un elevador, si te pica un alacrán, si te cae un rayo cerca, si se incendia tu cocina, si te atragantas comiendo solo, si te quedas sin gasolina en la carretera, si tu celular se moja, si no duermes en 3 días, si tomas solo refresco un mes, si te pierdes en el desierto, si te arrastra una corriente en el mar.
- **Datos curiosos del día a día**: cosas cotidianas que casi nadie sabe (carros, casa, cuerpo humano, comida, dinero, tecnología). Ejemplos: por qué no debes calentar el carro 10 minutos, qué significa cada luz del tablero, por qué el aguacate se pone negro, el truco para que no se empañe el parabrisas, qué pasa en tu cuerpo si dejas el azúcar.
- Mezcla cada día: 2 "¿Qué pasaría si...?" + 1 dato curioso (o al revés). Rota los temas: carros/manejo, casa, cuerpo/salud, naturaleza/animales, dinero/tecnología.
- Cuando el tema es de seguridad (frenos, agua, fuego, atragantamiento, picaduras), los pasos que digas tienen que salir de fuentes serias (Cruz Roja, protección civil, manuales de manejo, autoridades de salud). Búscalos con WebSearch y no inventes nada. Cierra con "en una emergencia llama al 911".
- Nada de noticias, violencia, crimen ni política. No repitas temas que ya estén en `tiktok/` del repo NI en las carpetas de `C:\Users\Eduardo Aguilera\Downloads\Videos` (míralas con device_list_dir: el usuario ya tiene videos de llantas que truenan, sin frenos, carro al agua, acelerador pegado, luces del tablero, líneas de carretera, números de llanta, semáforo, gasolina, aviones, barcos, la Luna, etc.).
- Estilo de escenas: bg "news" o "nature" para la vida diaria, "stars" solo para temas de espacio. Tag: "🤯 ¿QUÉ PASARÍA SI...?" o "💡 DATO CURIOSO".

## 2. Guiones
- De 175 a 190 palabras cada uno. Primera frase = gancho fuerte. Cierre = pregunta para comentarios o "sígueme".
- Los números van escritos con letra (dieciséis, no 16) para que la voz los lea bien.
- Solo datos que confirmaste en la búsqueda.

## 3. Proyecto
Crea `proyecto.json` con el formato de `ejemplo_proyecto.json`: slug, titulo, guion, tag, bg (news | stars | nature), c1, c2, acc (colores RGB) y seg.
`seg` es una lista de 8 a 10 escenas [palabra_que_la_activa, emoji, TEXTO CORTO EN MAYÚSCULAS]. La primera escena lleva palabra "". Cada palabra tiene que aparecer en el guion y en orden.

### Escenas 3D en TODO el video (pedido del usuario el 16-dic-2026: los videos con iconos no retenían)
Cada elemento de `seg` lleva un 4.º valor con su escena 3D: `["bombea", "🔁", "BOMBEA EL FRENO", {"preset": "carretera", "hora": "noche", "colores": ["azul"], "extra": ["conos"]}]`.
- Cambia algo en cada escena (preset, hora, lluvia, colores, extra o cámara con "cam"/"mira") para que el video no se vea igual todo el tiempo, pero que cuente la historia (ej. carro que se recalienta → extra humo; lluvia → lluvia true + agua).
- render.py las hace de 2 en 2 (~40 s cada una), con zoom lento y transición suave. Un video de 9 escenas tarda ~4-5 min.
- Si un segmento no lleva escena, sale el fondo viejo con el emoji (evítalo).

### Portada 3D (obligatoria, pedida por el usuario el 14-dic-2026: estilo de la página "Mundo Motor")
Cada video del proyecto.json lleva un campo `portada`:
```
"portada": {"escena": {"preset": "carretera", "hora": "tarde", "lluvia": true, "colores": ["azul","rojo"], "extra": ["agua"]},
            "kicker": "Sin pánico · Frenos", "linea1": "Te quedaste", "linea2": "sin frenos", "franja": "Haz esto en 10 segundos"}
```
- render.py la arma sola con `escena3d.py` (Blender, `pip install bpy --break-system-packages`, ~1-2 min por escena) y `portada.py`, la guarda como miniatura y la pone como el primer medio segundo del video (así TikTok, Reels y Shorts la muestran de portada).
- Presets de escena: `calle` (ciudad con edificios), `carretera` (campo y cerros), `estacionamiento`, `elevador`, `cocina` (con extra `fuego`). Opciones: hora dia|tarde|noche, lluvia true/false, colores de los carros (azul, rojo, blanco, gris, amarillo, negro, verde, naranja; el 2.º color pone otro carro atrás), tipo sedan|suv, extra: semaforo, camion, humo (carro recalentado), agua (charco), conos.
- Elige la escena que mejor cuente el tema. Si el tema no tiene preset, usa el más cercano (casi todo lo de carros va en calle o carretera).
- Textos: kicker corto ("Sin pánico · Tema", "¿Qué harías? · Tema", "Dato curioso · Tema"); linea1 blanca de 2-3 palabras; linea2 amarilla de 2-3 palabras (lo más llamativo); franja = promesa corta ("Haz esto antes de parar", "Nunca hagas esto").
- Revisa la miniatura y el primer cuadro antes de publicar.

## 4. Voz (en la PC del usuario, gratis)
- Escribe `guiones_voz.json` (lista de los guiones) y `GENERAR_VOCES.bat` en `C:\Users\Eduardo Aguilera\Downloads\Videos\TikTok_Virales\AAAA-MM-DD\` con device_commit_files. Usa el .bat de esta carpeta, cambiando la ruta DST a esa carpeta del día.
- Ejecútalo con computer use: abre el Explorador de archivos, navega a esa carpeta y haz doble clic en GENERAR_VOCES.bat.
- Revisa con device_list_dir hasta que aparezca `voz\LISTO.txt` (unos 100 s por video). Sube los wav con device_stage_files.

## 5. Render (en la nube)
`python3 render.py proyecto.json N voz_(N-1).wav video.mp4 miniatura.jpg` (pip: soundfile, opencv, pillow, bpy). Revisa 2 o 3 cuadros de cada video.

## 6. Publicar
- Copia el mp4 y el jpg a `tiktok/` del repo (Yisuscreizi/frases-fb) con el nombre del slug, haz commit y push.
- Programa en Metricool (blogId 5928916, red tiktok, zona America/Hermosillo) a las 10:00, 15:00 y 18:00 del día siguiente.
  - media = https://raw.githubusercontent.com/Yisuscreizi/frases-fb/main/tiktok/SLUG.mp4
  - videoThumbnailUrl = el .jpg
  - texto = descripción corta + 7 u 8 hashtags
  - tiktokData.title = título, isAigc = true
  - En la MISMA publicación agrega YouTube (canal laloplus, ya conectado en la marca): providers [tiktok, youtube] y youtubeData {title: título + " #shorts", type "short", privacy "public", madeForKids false, isAiGeneratedContent true, category (EDUCATION, SCIENCE_TECHNOLOGY o AUTOS_VEHICLES según el tema), tags: 5 palabras clave}.
  - Y también Facebook (página Josbel Reacciona, ya conectada en la marca): agrega {network: facebook} a providers y facebookData {type: "REEL", title: título}. Así cada video sale a la misma hora en TikTok, YouTube y Facebook.
- Deja una copia en la carpeta del día en la PC: video, miniatura y titulo_y_descripcion.txt.
