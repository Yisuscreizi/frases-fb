#!/usr/bin/env python3
"""Guion -> voz.wav + tiempos.json (tiempo de cada palabra).
  voz.py guion.json salida/ --motor piper --modelo es_MX.onnx
  voz.py guion.json salida/ --motor chatterbox --muestra mi_voz.wav
  voz.py guion.json salida/ --wavs carpeta/      (01.wav, 02.wav... uno por frase)
  voz.py guion.json salida/ --audio narracion.wav (una sola grabacion completa)
guion.json: {"frases":[{"id":"gancho","texto":"lo que se VE","decir":"lo que se DICE (opcional)"}]}
Una palabra entre *asteriscos* sale con recuadro azul en el subtitulo."""
import argparse, difflib, json, pathlib, re, subprocess, sys, unicodedata
import numpy as np
SR = 48000
def cargar(p, vel=1.0):
    f = ["-af", f"atempo={vel}"] if vel != 1 else []
    r = subprocess.run(["ffmpeg","-v","error","-i",str(p),*f,"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True,check=True)
    return np.frombuffer(r.stdout, np.float32).copy()
def recortar(x):
    """Quita silencio de las orillas (deja 30 ms)."""
    n = SR//100; m = len(x)//n
    if not m: return x
    e = np.sqrt((x[:m*n].reshape(m,n)**2).mean(1)); on = np.where(e > max(e.max()*0.02, 1e-4))[0]
    if not len(on): sys.exit("ERROR: una frase salio en silencio")
    x = x[max(0,(on[0]-3)*n):(on[-1]+4)*n].copy(); f = SR//200
    x[:f] *= np.linspace(0,1,f); x[-f:] *= np.linspace(1,0,f); return x
def escuchar(M, y, corta=True):
    """Transcribe y, si corta, quita lo que sobra despues de la ultima palabra (ruidos o silencio de la voz clonada)."""
    r = subprocess.run(["ffmpeg","-v","error","-f","f32le","-ar",str(SR),"-ac","1","-i","-","-ar","16000","-f","f32le","-"],input=y.tobytes(),capture_output=True,check=True)
    z = np.concatenate([np.frombuffer(r.stdout,np.float32),np.zeros(8000,np.float32)])
    ws = [(w.start,w.end,w.word) for s in M.transcribe(z,language="es",word_timestamps=True,condition_on_previous_text=False)[0] for w in s.words]
    d = len(y)/SR; ws = [(min(u,d),min(v,d),p) for u,v,p in ws]
    if corta and ws and d-ws[-1][1] > .3:
        y = y[:int((ws[-1][1]+.22)*SR)].copy(); f = SR//20; y[-f:] *= np.linspace(1,0,f)
    return y, ws
def norm(w):
    w = unicodedata.normalize("NFD", w.lower()); return re.sub(r"[^a-z0-9]","",w)
def sintetizar(a, frases, tmp):
    out = []
    if a.motor == "piper":
        for i,f in enumerate(frases):
            p = tmp/f"{i+1:02d}.wav"
            subprocess.run([sys.executable,"-m","piper","-m",a.modelo,"-f",str(p)],input=f["_decir"].encode(),check=True); out.append(p)
    else:
        import torch, soundfile as sf
        from chatterbox.mtl_tts import ChatterboxMultilingualTTS
        dev = "cuda" if torch.cuda.is_available() else "cpu"
        if dev == "cpu":
            _l = torch.load; torch.load = lambda *x,**k: _l(*x, **{**k,"map_location":"cpu"})
        m = ChatterboxMultilingualTTS.from_pretrained(device=dev)
        for i,f in enumerate(frases):
            p = tmp/f"{i+1:02d}.wav"; q = p.with_suffix(".txt"); firma = f["_decir"]+"|"+str(a.muestra)
            if p.exists() and q.exists() and q.read_text(encoding="utf8")==firma: out.append(p); continue   # ya hecha: sigue donde se quedo
            w = m.generate(f["_decir"], language_id="es", audio_prompt_path=a.muestra, exaggeration=0.55, cfg_weight=0.4)
            sf.write(p, w.squeeze(0).cpu().numpy(), m.sr); q.write_text(firma,encoding="utf8"); out.append(p); print("voz", i+1, "/", len(frases), flush=True)
    return out
def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("guion"); ap.add_argument("salida"); ap.add_argument("--motor",choices=["piper","chatterbox"])
    ap.add_argument("--modelo"); ap.add_argument("--muestra"); ap.add_argument("--wavs"); ap.add_argument("--audio")
    ap.add_argument("--velocidad",type=float,default=1.0); ap.add_argument("--pausa",type=float,default=0.32)
    ap.add_argument("--whisper",default="small"); a = ap.parse_args()
    if sum(map(bool,(a.motor,a.wavs,a.audio))) != 1: ap.error("elige uno: --motor, --wavs o --audio")
    if a.motor=="piper" and not a.modelo: ap.error("falta --modelo")
    if a.motor=="chatterbox" and not a.muestra: ap.error("falta --muestra")
    out = pathlib.Path(a.salida); out.mkdir(parents=True,exist_ok=True); tmp = out/"frases"; tmp.mkdir(exist_ok=True)
    frases = json.load(open(a.guion,encoding="utf8"))["frases"]
    for f in frases: f["_decir"] = (f.get("decir") or f["texto"]).replace("*","")
    lim = []; oido = []; frase_de = []
    from faster_whisper import WhisperModel
    M = WhisperModel(a.whisper,compute_type="int8")
    if a.audio: x = cargar(a.audio, a.velocidad)
    else:
        ws = sorted(pathlib.Path(a.wavs).glob("*.wav")) if a.wavs else sintetizar(a,frases,tmp)
        if len(ws)!=len(frases): sys.exit(f"ERROR: {len(ws)} wavs para {len(frases)} frases")
        ps, t = [np.zeros(int(.12*SR),np.float32)], .12
        for f,w in zip(frases,ws):
            y = recortar(cargar(w,a.velocidad)); y, ws_f = escuchar(M,y)
            oido += [(t+u,t+v,p) for u,v,p in ws_f]; frase_de += [len(lim)]*len(ws_f); lim.append((t,t+len(y)/SR)); ps.append(y); t += len(y)/SR
            g = f.get("pausa",a.pausa); ps.append(np.zeros(int(g*SR),np.float32)); t += int(g*SR)/SR
        ps.append(np.zeros(int(.4*SR),np.float32)); x = np.concatenate(ps)
    crudo = out/"crudo.wav"
    subprocess.run(["ffmpeg","-v","error","-y","-f","f32le","-ar",str(SR),"-ac","1","-i","-",str(crudo)],input=x.tobytes(),check=True)
    subprocess.run(["ffmpeg","-v","error","-y","-i",str(crudo),"-af","loudnorm=I=-14:TP=-1.5:LRA=9","-ar",str(SR),str(out/"voz.wav")],check=True)
    # --- tiempos por palabra ---
    if a.audio:
        _,oido = escuchar(M,x,False); frase_de=[0]*len(oido)
    dic = [(i,w) for i,f in enumerate(frases) for w in f["_decir"].split() if norm(w)]
    A,B = [norm(w) for _,w in dic],[norm(w[2]) for w in oido]
    T = [None]*len(A); malas_f=[]
    for n in range(len(lim) or 1):
        ia=[i for i in range(len(A)) if not lim or dic[i][0]==n]; jb=[j for j in range(len(B)) if frase_de[j]==n]
        sm=difflib.SequenceMatcher(None,[A[i] for i in ia],[B[j] for j in jb],autojunk=False)
        for op,i1,i2,j1,j2 in sm.get_opcodes():
            if op=="equal" or (op=="replace" and i2-i1==j2-j1):
                for i,j in zip(ia[i1:i2],jb[j1:j2]): T[i]=(oido[j][0],oido[j][1])
        ca,cb="".join(A[i] for i in ia),"".join(B[j] for j in jb)
        r=difflib.SequenceMatcher(None,ca,cb,autojunk=False).ratio()
        if r<.9: malas_f.append((n+1,r," ".join(oido[j][2].strip() for j in jb)))
    dur = len(x)/SR; ok = sum(t is not None for t in T)
    if lim:   # descarta tiempos que caen fuera de su frase
        T = [t if t and lim[dic[i][0]][0]-.15<=t[0]<=lim[dic[i][0]][1] else None for i,t in enumerate(T)]
    i = 0
    while i < len(T):              # rellena huecos segun el largo de cada palabra
        if T[i]: i+=1; continue
        j=i
        while j<len(T) and not T[j] and (not lim or dic[j][0]==dic[i][0]): j+=1
        fr=dic[i][0]; t0 = T[i-1][1] if i and (not lim or dic[i-1][0]==fr) else (lim[fr][0] if lim else 0)
        t1 = T[j][0] if j<len(T) and T[j] and (not lim or dic[j][0]==fr) else (lim[fr][1] if lim else dur)
        t1=max(t1,t0+.05*(j-i)); L=[len(A[k])+1 for k in range(i,j)]; c=t0
        for k,l in zip(range(i,j),L): d=(t1-t0)*l/sum(L); T[k]=(c,c+d); c+=d
        i=j
    res=[]
    for n,f in enumerate(frases):
        ts=[T[k] for k in range(len(dic)) if dic[k][0]==n]; ver=[w for w in f["texto"].split() if norm(w)]
        t0,t1 = lim[n] if lim else (ts[0][0],ts[-1][1])
        dec=[A[k] for k in range(len(dic)) if dic[k][0]==n]; nv=[norm(w) for w in ver]
        if nv!=dec:                # se ve "65" y se dice "sesenta y cinco": empareja por bloques
            q=[None]*len(ver)
            for op,i1,i2,j1,j2 in difflib.SequenceMatcher(None,nv,dec,autojunk=False).get_opcodes():
                if i1==i2: continue
                a0=ts[j1][0] if j1<len(ts) else t1; b0=ts[j2-1][1] if j2>j1 else a0+.1*(i2-i1)
                for k in range(i1,i2):
                    q[k]=ts[j1+k-i1] if i2-i1==j2-j1 else (a0+(b0-a0)*(k-i1)/(i2-i1), a0+(b0-a0)*(k-i1+1)/(i2-i1))
            ts=q
        ps=[]; prev=t0
        for w,(s,e) in zip(ver,ts):
            s=max(s,prev); ps.append({"w":w.replace("*",""),"clave":"*" in w,"t0":round(s,3),"t1":round(max(e,s+.05),3)}); prev=s+.03
        if lim: ps[0]["t0"]=round(t0,3)
        res.append({"id":f["id"],"t0":round(t0,3),"t1":round(t1,3),"palabras":ps})
    json.dump({"duracion":round(dur,3),"frases":res},open(out/"tiempos.json","w",encoding="utf8"),ensure_ascii=False,indent=1)
    pct=100*ok/max(1,len(A)); print(f"OK {dur:.1f}s | {len(A)} palabras | coincidencia con el guion {pct:.0f}%")
    for n,r,o in malas_f: print(f"REVISAR frase {n:02d} ({frases[n-1]['id']}) {r:.0%}: se oye -> {o}")
main()
