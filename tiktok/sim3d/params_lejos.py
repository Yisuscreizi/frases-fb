import json
d='/home/claude/v3d/20_lejos'
t=json.load(open(d+'/out/tiempos.json')); FPS=30
dur=max(t['duracion']+0.6,61.5); NF=int(dur*FPS)
fr={f['id']:f for f in t['frases']}
def wt(fid,w):
    for p in fr[fid]['palabras']:
        if p['w'].strip('*¿?.,:').lower().startswith(w.lower()): return p['t0']
    return fr[fid]['t0']
cuts=[(0,'tierra'),(fr['promesa']['t0'],'alejarse'),(fr['estacion']['t0'],'iss'),(fr['luna']['t0'],'luna'),(fr['apolo']['t0'],'apolo'),
 (fr['marte']['t0'],'marte'),(fr['sol']['t0'],'sol'),(fr['voyager']['t0'],'voyager'),(fr['voyager3']['t0'],'disco'),(fr['estrella']['t0'],'estrella'),
 (fr['resumen']['t0'],'luna'),(wt('resumen','robots'),'marte'),(wt('resumen','voyager'),'voyager'),(fr['cierre']['t0'],'tierra')]
seg=[]
for i,(c,n) in enumerate(cuts):
    f0=max(1,int(c*FPS)+1); f1=(int(cuts[i+1][0]*FPS) if i+1<len(cuts) else NF)
    seg.append([n,f0,f1])
json.dump({'nf':NF,'seg':seg},open('lejos_params.json','w')); print(NF,seg)
