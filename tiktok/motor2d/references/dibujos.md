# Catálogo de dibujos y posiciones

Lienzo 1080x1920. Centro x = 540.

| Zona (y) | Uso |
|---|---|
| 0-225 | libre (botones de la app) |
| 300-470 | subtítulo; no pongas nada ahí |
| 620-700 | píldora o título |
| 780-1500 | acción principal |
| 1500-1600 | segunda píldora |
| 1600-1920 | piso o fondo; la app lo tapa con el nombre y la descripción |

Deja 60 px a cada lado. Con `banda: true` se oscurece detrás del subtítulo: úsalo en escenas con `K.exterior()`.

## Entradas: `K.xxx(x, y, cuando, () => dibujo, {s: escala, rot, d: duración})`
- `pop` brota, para píldoras e iconos. `cae` cae y rebota, para tiendas y objetos pesados. `sube` sube, para filas y barras. `lado` entra de lado (`desde:'der'`). `sello` golpea como sello.
- `K.en(x,y,f,{s,rot,a})` coloca sin animar. `K.ya(t)` dice si ya pasó el momento. `K.p(t,dur,'io')` progreso de 0 a 1. `K.lerp(a,b,p)`.
- `K.flota(f)`, `K.tiembla(t,f)`, `K.gris(0..1,f)`, `K.camara({x,y,z},{x,y,z},t,dur,f)` para acercarse a algo.

## Fondos
cielo, azul, naranja, morado, noche, rojo, verde, rosa, claro, cafe, marino, gris, indigo, nieve, o `['#arriba','#abajo']`. En `claro` y `rosa` usa `banda: true`, porque el subtítulo es blanco. No repitas fondo en escenas seguidas.

## Origen en la base (y = piso)
- `K.persona({ropa, pelo, piel, gorra, gesto:'feliz|triste|sorpresa|piensa', brazos:'nada|abajo|arriba|bolsas|senala', camina, largo, bolsas:[c1,c2]})` mide 570 de alto.
- `K.tienda(nombre, color, {pared, sub, w:330, vitrina})` mide 970 de alto. Tres tiendas caben con x = 190, 540, 890.
- `K.bomba(nombre, color, {num})` 590. `K.carro(color, {anda:1})` 262. `K.casa(color)` 430. `K.laptop(f, ancho)`.

## Origen en el centro
- Texto: `pildora(txt, COL.pVerde|pAmarillo|pCoral|pBlanco, tam)`, `selloTxt(txt, color)`, `letrero(txt, color, {w,h,color})`, `etiqueta('$100', {tachar:0..1, nuevo:'$40'})`, `txt(s,x,y,tam,color,{max,al,f})`, `numero(de,a,t)`.
- Comparar: `fila(placa, color, ['LÍNEA 1','LÍNEA 2'], {resuelta})`, `arbol(raiz, color, [[n,c],...], p)`, `barra(w,h,p,color,etiqueta)`.
- Señales: `signo('='|'≠'|'?')`, `globo('?')`, `equis(r,p)`, `palomita(r)`, `alerta(r)`, `flecha(h,color)`.
- Objetos: `playera(c)`, `moneda()`, `billete()`, `bolsa(c)`, `caja(w)`, `lupa()`, `telefono(f)`, `documento(título, color, {foto,p})`, `pasaporte()`, `calendario(mes,día)`, `reloj(r)`, `gota(c,s)`, `fuego(s)`, `avion()`, `nube(s)`.

## Más dibujos
- Dinero: `tarjeta(nombre, color, {w})`, `saco(txt)`, `boleto()`, `gobierno()`, `ladron()`.
- Compras y comida: `carrito(lleno 0..1)`, `bote()`, `manzana(c)`, `jocho()`, `vaso(c)`, `cerveza()`.
- Carros: `volante(r, giro)`, `pedal(hunde)`, `zapato()`, `palanca(marcas, sel)`, `frenoMano(0..1)`, `llanta(r, giro)`, `trailer(c)`, `medidor(nivel, dibujoExtra)`, `llave(c)`, `control()`, `pila(carga)`, `enchufe()`, `cochera(f)`.
- Viajes y trámites: `maleta(c)`, `edificio(letrero, c)`, `birrete()`, `casco(c)`, `ventanilla(f, {w,h,r})`, `asiento(c)`, `mascarilla()`.
- Cuerpo y noche: `cerebro(apagado)`, `ojo(abierto 0..1)`, `cama(f)`, `luna(r)`, `sol(r)`, `fantasma()`, `trofeo()`.
- Clima: `rayo(s)`, `nubarron(s)`, `arbolito(s)`, `montana()`, `viento(x,y)`.
- Marcas con sonido: `tacha(x,y,t,r,grosor)`, `bien(x,y,t,r)`.

No uses `K.camara` con acercamientos que lleven el dibujo a la zona del subtítulo.

## Pantalla completa
`carretera(y, velocidad)`, `lluvia()`, `estrellas()`, `destello(t)` y también:
`exterior()` (cielo, ciudad y calle; piso en 1560), `calle(y)`, `ciudad(y)`, `lluviaMonedas(t)`, `nieve()`, `confeti(t)`.

## Figuras básicas para dibujos nuevos
`rr(x,y,w,h,r,color,borde,grosor)`, `circ(x,y,r,color)`, `poli([[x,y],...],color)`, `linea([[x,y],...],color,grosor)`, `camino('M0 0 L...',color,borde)`. Colores en `K.COL`.

## Sonidos
pop (aparece), golpe (cae), moneda (dinero), error (malo), bien (acierto), tic, zum. El `zum` de cada corte se agrega solo. Máximo 3 o 4 por escena.
