import json, math, sys
d='/home/claude/v3d/15_alto'
t=json.load(open(d+'/out/tiempos.json')); e=json.load(open(d+'/escena.json'))
FPS=30; dur=max(t['duracion']+0.6, 61.5); NF=int(dur*FPS)
fr={f['id']:f for f in t['frases']}
def wt(fid,w):
    f=fr[fid]
    if w:
        for p in f['palabras']:
            if p['w'].strip('*¿?.,').startswith(w): return p['t0']
    return f['t0']
kp=[(0.0,2.0)]
for fid,w,v in e['claves']:
    kp.append((wt(fid,w), max(2.0,v)))
kp.sort()
# llegar al valor justo cuando se dice; transición 1.6 s antes
def alt(tt):
    if tt<=kp[0][0]: return kp[0][1]
    for (a,va),(b,vb) in zip(kp,kp[1:]):
        if tt<b:
            s=max(a, b-2.2); 
            if tt<s: return va
            x=(tt-s)/(b-s); x=x*x*(3-2*x)
            return math.exp(math.log(va)+(math.log(vb)-math.log(va))*x)
    return kp[-1][1]
alts=[alt(i/FPS) for i in range(NF)]
av=fr['avion']; P={'alt':alts,'globo_max':38969,'avion_f':[int(av['t0']*FPS),int(av['t1']*FPS)]}
json.dump(P,open('alto_params.json','w'))
print(NF, kp, P['avion_f'])
