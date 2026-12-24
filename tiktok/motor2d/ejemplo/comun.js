module.exports = (K, T) => {
  const C = K.COL, t = (i, w, n) => T(i, w, n) - .08;
  const P = (s, c, at, y = 1560, tam = 56) => K.pop(540, y, at, () => K.pildora(s, C[c], tam));
  const latido = q => 1 + .14 * Math.sin(Math.PI * K.cl((K.t - q) / .35));
  /** tabla final: filas [nombre,color,[lineas],cuandoAparece,cuandoSeResuelve] */
  const tabla = (id, tit, filas) => ({ desde: id, fondo: 'noche', dibuja() { K.pop(540, 640, T(id), () => K.txt(tit, 0, 0, 72, C.pAmarillo, { max: 940 })); filas.forEach(([n, c, l, a, b], i) => K.sube(540, 850 + i * 250, i ? a : T(id) + .15, () => K.en(0, 0, () => K.fila(n, c, l, { resuelta: K.ya(b) }), { s: latido(b) }))); } });
  /** cierre con personaje que entra caminando */
  const cierre = (id, esc, o = {}) => ({ desde: id, banda: true, dibuja(q, t0) { esc(); const p = K.p(t0, 1.1); K.en(K.lerp(1250, o.x || 540, p), 1810, () => K.persona({ ropa: '#2c9a63', ...o.per, camina: p < .97, brazos: p < .97 && o.br !== 'bolsas' ? 'nada' : o.br || 'arriba' }), { s: .95 }); K.pop(540, 640, t0 + .15, () => K.flota(() => K.pildora(o.txt || 'ENVÍASELO', C.pBlanco, 66), 6, 5)); o.extra && o.extra(p); } });
  return { C, t, P, latido, tabla, cierre, CX: 540, nunca: -9 };
};
