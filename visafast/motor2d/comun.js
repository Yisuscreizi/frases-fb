// Visa Fast: marca, fuente, evidencias y cierre. Uso: require('./comun.js')(K,T)
const RE = { // recortes SIN encabezado del chat (ni nombre ni foto de perfil)
  '861c2ffd': [0, 420, 738, 1310], 'b40e12d8': [0, 640, 738, 1420], '34e455d8': [0, 520, 738, 1470], '8741a1c5': [0, 420, 738, 1190], 'd83dc533': [0, 770, 738, 1440], 'a7d494b1': [0, 400, 738, 1210], '72c44acd': [0, 410, 738, 1240], '9476857e': [0, 205, 738, 1020], '59eabea9': null, 'ab95e505': null };
module.exports = (K, T) => {
  const { x } = K, C = K.COL, t = (i, w, n) => T(i, w, n) - .08, NAVY = '#0a163c', ROJO = '#dc1e2d';
  const P = (s, c, at, y = 1560, tam = 56) => K.pop(540, y, at, () => K.pildora(s, C[c], tam));
  const latido = q => 1 + .14 * Math.sin(Math.PI * K.cl((K.t - q) / .35));
  const bandera = (w = 90) => { const h = w * .56; K.rr(-w / 2, -h / 2, w, h, 5, '#fff'); for (let i = 0; i < 7; i += 2) K.rr(-w / 2, -h / 2 + i * h / 7, w, h / 7, 0, ROJO); K.rr(-w / 2, -h / 2, w * .44, h * 4 / 7, 0, '#25408f'); for (let i = 0; i < 6; i++) K.circ(-w / 2 + w * (.08 + (i % 3) * .14), -h / 2 + h * (.16 + (i > 2) * .26), w * .022, '#fff'); };
  const logo = (s = 1) => K.en(0, 0, () => { const a = K.ancho('VISA ', 58), b = K.ancho('FAST', 58), w = a + b + 24 + 88; K.rr(-w / 2 - 28, -44, w + 56, 88, 22, '#fff'); K.txt('VISA', -w / 2, 3, 58, NAVY, { al: 'left' }); K.txt('FAST', -w / 2 + a, 3, 58, ROJO, { al: 'left' }); K.en(w / 2 - 44, 0, () => bandera(88)); }, { s });
  const fuente = s => { const a = K.ancho(s, 32); K.en(540, 1880, () => { K.rr(-a / 2 - 22, -28, a + 44, 56, 14, 'rgba(10,22,60,.72)'); K.txt(s, 0, 2, 32, '#fff'); }); };
  const evid = (id, X, Y, at, o = {}) => K.cae(X, Y, at, () => K.foto(id + '-image', { recorte: RE[id] || undefined, ...o }), { rot: o.rot || 0, alto: 1400, d: .45 });
  const nums = ['642', '109', '2078'];
  /** cierre: WhatsApp grande, redes y referencias */
  const cta = (o = {}) => ({ desde: 'cta', fondo: ['#0a163c', '#1d3a8f'], dibuja(q, t0) {
    if (o.nieve) K.nieve(50);
    K.pop(540, 690, t0, () => logo(1.75));
    K.pop(540, 910, t0 + .25, () => K.en(0, 0, () => K.whatsapp(120), { s: latido(t0 + 1) }));
    const w = [[225, 0], [500, 1], [828, 2]];
    w.forEach(([X, i]) => K.pop(X, 1130, t('cta', nums[i]), () => K.txt(nums[i], 0, 0, 130, '#5dfb98')));
    K.sube(540, 1290, t0 + .5, () => K.pildora(o.linea || 'ESCRÍBENOS POR WHATSAPP', C.pAmarillo, 54));
    K.sube(540, 1420, t0 + .8, () => K.pildora('+1,500 REFERENCIAS', C.pBlanco, 48));
    K.sube(540, 1545, t0 + 1.1, () => K.txt('IG @visafastmx  ·  FB y YT @VisaFast', 0, 0, 40, '#fff'));
  } });
  const conMarca = (E, f) => E.map(e => ({ ...e, dibuja(q, a, b) { e.dibuja(q, a, b); if (e.desde !== 'cta') { K.en(540, 215, () => logo(.72)); if (f && !['oferta', 'renovar'].includes(e.desde)) fuente(f); } } }));
  const tabla = (id, tit, filas) => ({ desde: id, fondo: 'noche', dibuja() { K.pop(540, 640, T(id), () => K.txt(tit, 0, 0, 72, C.pAmarillo, { max: 940 })); filas.forEach(([n, c, l, a, b], i) => K.sube(540, 850 + i * 250, i ? a : T(id) + .15, () => K.en(0, 0, () => K.fila(n, c, l, { resuelta: K.ya(b) }), { s: latido(b) }))); } });
  /** consulado con ventanilla y oficial */
  const consulado = () => { K.fondo('azul'); K.en(540, 1560, () => K.gobierno(), { s: 1.55 }); K.calle(1560); };
  const ventana = (gesto = 'piensa') => { K.fondo(['#3f5c8c', '#8fa6c8']); K.rr(500, 760, 500, 800, 20, '#4d6a96'); K.rr(530, 790, 440, 560, 10, '#dff0fb'); x.save(); x.beginPath(); x.rect(530, 790, 440, 560); x.clip(); K.en(750, 1560, () => K.persona({ ropa: '#22386e', gesto, pelo: '#4b2f1c' }), { s: 1.05 }); x.restore(); K.rr(470, 1350, 560, 50, 10, '#7a4a2a'); K.rr(600, 700, 300, 70, 12, NAVY); K.txt('CÓNSUL', 750, 737, 46, '#fff'); x.fillStyle = '#6f7f9d'; x.fillRect(0, 1700, 1080, 220); };
  return { C, t, P, latido, bandera, logo, fuente, evid, cta, conMarca, tabla, consulado, ventana, NAVY, ROJO, nunca: -9 };
};
