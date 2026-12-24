#!/usr/bin/env node
/* node render.js escenas.js tiempos.json voz.wav salida.mp4 [--sfx 0.5] [--musica pista.mp3]
   node render.js escenas.js tiempos.json --hoja hoja.jpg [--cada 1]      hoja de contacto (revisar antes de renderizar)
   node render.js escenas.js tiempos.json --cuadro 12.5 foto.jpg          un cuadro (tambien sirve para la portada)
   --fotos carpeta   carga las fotos de una carpeta local para K.foto('nombre') */
const fs = require('fs'), path = require('path'), { spawn, spawnSync } = require('child_process');
const { createCanvas, GlobalFonts, loadImage } = require('@napi-rs/canvas');
for (const f of ['FigB', 'FigX']) GlobalFonts.registerFromPath(path.join(__dirname, '..', 'assets', f + '.ttf'), f);
const A = process.argv.slice(2), op = (n, d) => { const i = A.indexOf(n); return i < 0 ? d : A[i + 1]; };
const W = 1080, H = 1920, FPS = 30, cv = createCanvas(W, H), x = cv.getContext('2d'), K = require('./kit.js')(x);
const Ti = JSON.parse(fs.readFileSync(A[1], 'utf8')), F = Object.fromEntries(Ti.frases.map(f => [f.id, f]));
const lim = s => s.normalize('NFD').toLowerCase().replace(/[^a-z0-9]/g, '');
/** T('frase') = inicio; T('frase','palabra') = cuando se dice; T('frase','palabra',2) = segunda vez */
const T = (id, w, n = 1) => { const f = F[id]; if (!f) throw Error(`No existe la frase "${id}"`); if (!w) return f.t0; const r = f.palabras.filter(p => lim(p.w) === lim(w)); if (!r[n - 1]) throw Error(`La frase "${id}" no dice "${w}" (x${n}). Dice: ${f.palabras.map(p => p.w).join(' ')}`); return r[n - 1].t0; };
const E = require(path.resolve(A[0]))(K, T); if (!E.length) throw Error('No hay escenas');
E.forEach((e, i) => { e.t0 = i ? T(e.desde, e.palabra) - .08 : 0; }); E.forEach((e, i) => { e.t1 = E[i + 1] ? E[i + 1].t0 : Ti.duracion; if (e.t1 <= e.t0) throw Error(`Escena ${i + 1} (${e.desde}) fuera de orden`); });
E.forEach((e, i) => { if (e.t1 - e.t0 > 8) console.error(`AVISO: la escena ${i + 1} (${e.desde}) dura ${(e.t1 - e.t0).toFixed(1)}s; partela en dos`); });
function cuadro(t) { K.t = t; const e = E.find(q => t < q.t1) || E[E.length - 1]; x.reset ? x.reset() : x.setTransform(1, 0, 0, 1, 0, 0); if (e.fondo) K.fondo(e.fondo); x.save(); e.dibuja(t - e.t0, e.t0, e.t1); x.restore(); x.globalAlpha = 1; x.filter = 'none'; K.subs(Ti, e.banda); }
// sin "sonidos" en la escena se deducen solos de lo que aparece
const sons = e => { if (e.sonidos) return e.sonidos; const r = []; for (let t = e.t0 + .02; t < e.t1; t += .12) { K.t = t; K.reg = []; x.save(); e.dibuja(t - e.t0, e.t0, e.t1); x.restore(); r.push(...K.reg); } K.reg = null; const o = []; r.filter(([, t]) => t >= e.t0 && t < e.t1).sort((a, b) => a[1] - b[1]).forEach(q => { if (!o.length || q[1] - o[o.length - 1][1] > .15) o.push(q); }); return o; };
// ---------- efectos sintetizados (propios, sin derechos) ----------
const SR = 48000;
const FX = { pop: [.09, (t, r) => Math.sin(6.283 * (420 + 5200 * t) * t) * Math.exp(-t * 38)], zum: [.28, (t, r) => r * Math.sin(Math.PI * t / .28) ** 2 * .55, .12], golpe: [.22, (t, r) => Math.sin(6.283 * 95 * t * (1 - t)) * Math.exp(-t * 18) + r * .5 * Math.exp(-t * 70)], moneda: [.4, t => (Math.sin(6.283 * (t < .07 ? 1319 : 1760) * t)) * .5 * Math.exp(-t * 9)], error: [.3, t => Math.sign(Math.sin(6.283 * 150 * t)) * .3 * Math.exp(-t * 7)], bien: [.45, t => (Math.sin(6.283 * 784 * t) + (t > .1 ? Math.sin(6.283 * 1175 * t) : 0)) * .32 * Math.exp(-t * 7)], tic: [.03, (t, r) => r * Math.exp(-t * 180)] };
function sonidos(vol, out) { const b = new Float32Array(Math.ceil((Ti.duracion + 1) * SR)); const pon = (n, t0) => { const f = FX[n]; if (!f) throw Error(`Sonido "${n}" no existe: ${Object.keys(FX)}`); let s = 7, lp = 0; for (let i = 0; i < f[0] * SR; i++) { s = (s * 16807) % 2147483647; let r = s / 1073741823.5 - 1; if (f[2]) { lp += (r - lp) * f[2]; r = lp * 2.2; } const k = Math.round(t0 * SR) + i; if (k >= 0 && k < b.length) b[k] += f[1](i / SR, r) * vol * .5; } }; E.forEach((e, i) => { if (i) pon('zum', e.t0 - .1); sons(e).forEach(([n, t]) => pon(n, t)); }); const h = Buffer.alloc(44); h.write('RIFF', 0); h.writeUInt32LE(36 + b.length * 4, 4); h.write('WAVEfmt ', 8); h.writeUInt32LE(16, 16); h.writeUInt16LE(3, 20); h.writeUInt16LE(1, 22); h.writeUInt32LE(SR, 24); h.writeUInt32LE(SR * 4, 28); h.writeUInt16LE(4, 32); h.writeUInt16LE(32, 34); h.write('data', 36); h.writeUInt32LE(b.length * 4, 40); fs.writeFileSync(out, Buffer.concat([h, Buffer.from(b.buffer)])); }
(async () => {
  if (op('--fotos')) { const d = op('--fotos'); for (const f of fs.readdirSync(d)) if (/\.(jpe?g|png|webp)$/i.test(f)) K.fotos[path.parse(f).name] = await loadImage(path.join(d, f)); }
  if (A.includes('--cuadro')) { const i = A.indexOf('--cuadro'); cuadro(+A[i + 1]); fs.writeFileSync(A[i + 2], cv.toBuffer('image/jpeg', 92)); return; }
  if (A.includes('--hoja')) { const paso = +op('--cada', 1), ts = []; for (let t = +op('--de', 0) + .01; t < Math.min(Ti.duracion, +op('--a', 1e9)); t += paso) ts.push(t); const n = Math.min(8, ts.length), w = 240, h = 427, S = createCanvas(n * w, Math.ceil(ts.length / n) * h), s = S.getContext('2d'); ts.forEach((t, i) => { cuadro(t); s.drawImage(cv, i % n * w, Math.floor(i / n) * h, w, h); s.fillStyle = '#000'; s.fillRect(i % n * w, Math.floor(i / n) * h, 52, 22); s.fillStyle = '#ff0'; s.font = '17px FigB'; s.fillText(t.toFixed(1), i % n * w + 4, Math.floor(i / n) * h + 16); }); fs.writeFileSync(op('--hoja'), S.toBuffer('image/jpeg', 85)); console.log(`${E.length} escenas, ${ts.length} cuadros`); return; }
  const [voz, sal] = [A[2], A[3]], vol = +op('--sfx', .5), mus = op('--musica'), tmp = sal + '.sfx.wav'; sonidos(vol, tmp);
  const N = Math.ceil(Ti.duracion * FPS), mez = mus ? '[3:a]volume=0.10[m];[1:a][2:a][m]amix=inputs=3:duration=first:normalize=0' : '[1:a][2:a]amix=inputs=2:duration=first:normalize=0';
  const ff = spawn('ffmpeg', ['-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba', '-s', `${W}x${H}`, '-r', FPS, '-i', '-', '-i', voz, '-i', tmp, ...(mus ? ['-stream_loop', '-1', '-i', mus] : []), '-filter_complex', mez + ',alimiter=limit=0.84:level=false[a]', '-map', '0:v', '-map', '[a]', '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '19', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', String(N / FPS), '-movflags', '+faststart', sal], { stdio: ['pipe', 'inherit', 'inherit'] });
  const fin = new Promise((r, j) => ff.on('close', c => c ? j(Error('ffmpeg fallo')) : r()));
  for (let i = 0; i < N; i++) { cuadro(i / FPS); const im = Buffer.from(x.getImageData(0, 0, W, H).data.buffer); if (!ff.stdin.write(im)) await new Promise(r => ff.stdin.once('drain', r)); if (i % 300 === 0) console.log(`${Math.round(i / N * 100)}%`); }
  ff.stdin.end(); await fin; fs.unlinkSync(tmp); console.log('LISTO', sal, (N / FPS).toFixed(1) + 's');
})().catch(e => { console.error('ERROR:', e.message); process.exit(1); });
