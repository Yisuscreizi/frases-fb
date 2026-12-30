import json
d='/home/claude/v3d/16_rapido'
t=json.load(open(d+'/out/tiempos.json')); FPS=30
dur=max(t['duracion']+0.6,61.5); NF=int(dur*FPS)
fr={f['id']:f for f in t['frases']}
def wt(fid,w):
    for p in fr[fid]['palabras']:
        if p['w'].strip('*¿?.,:').lower().startswith(w.lower()): return p['t0']
    return fr[fid]['t0']
cuts=[(0,'peaton'),(wt('caminar','Usain'),'bolt'),(fr['guepardo']['t0'],'guepardo'),(fr['f1']['t0'],'f1'),(fr['avion']['t0'],'avion'),
 (fr['concorde']['t0'],'concorde'),(fr['estacion']['t0'],'estacion'),(fr['apolo']['t0'],'apolo'),(fr['sonda']['t0'],'parker'),
 (fr['resumen']['t0'],'peaton'),(wt('resumen','avión'),'avion'),(wt('resumen','sonda'),'parker'),(fr['cierre']['t0'],'f1')]
cuts=[(c,'iss' if n=='estacion' else n) for c,n in cuts]
seg=[]
for i,(c,n) in enumerate(cuts):
    f0=max(1,int(c*FPS)+1); f1=(int(cuts[i+1][0]*FPS) if i+1<len(cuts) else NF)
    seg.append([n,f0,f1])
json.dump({'nf':NF,'seg':seg},open('rapido_params.json','w')); print(NF,seg)
