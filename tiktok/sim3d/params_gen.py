import json,sys
# uso: params_gen.py carpeta salida.json  id1:nombre id2:nombre ... (id:palabra:nombre para corte en palabra)
d=sys.argv[1]; out=sys.argv[2]
t=json.load(open(d+'/out/tiempos.json')); FPS=30
dur=max(t['duracion']+0.6,61.5); NF=int(dur*FPS)
fr={f['id']:f for f in t['frases']}
def wt(fid,w):
    for p in fr[fid]['palabras']:
        if p['w'].strip('*¿?.,:').lower().startswith(w.lower()): return p['t0']
    return fr[fid]['t0']
cuts=[]
for a in sys.argv[3:]:
    p=a.split(':')
    if len(p)==2: cuts.append((fr[p[0]]['t0'] if p[0]!='0' else 0,p[1]))
    else: cuts.append((wt(p[0],p[1]),p[2]))
cuts.sort()
seg=[]
for i,(c,n) in enumerate(cuts):
    f0=max(1,int(c*FPS)+1); f1=(int(cuts[i+1][0]*FPS) if i+1<len(cuts) else NF)
    seg.append([n,f0,f1])
json.dump({'nf':NF,'seg':seg},open(out,'w')); print(NF,seg)
