import sys, json, numpy as np, soundfile as sf
SR=44100
def kick():
    n=int(.3*SR); t=np.arange(n)/SR; f=45+70*np.exp(-t*35)
    return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*12)*.9
def tone(fr,dur,dec,amp):
    n=int(dur*SR); t=np.arange(n)/SR
    e=np.minimum(1,t/.008)*np.exp(-t/dec); return (np.sin(2*np.pi*fr*t)+.3*np.sin(4*np.pi*fr*t))*e*amp
def pad(fs,dur):
    n=int(dur*SR); t=np.arange(n)/SR
    s=sum(np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.003*t) for f in fs)/len(fs)
    return s*np.minimum(1,t/.4)*np.minimum(1,(dur-t)/.4)*.18
def add(b,x,at):
    i=int(at*SR); j=min(len(b),i+len(x)); 
    if i<len(b): b[i:j]+=x[:j-i]
total=float(sys.argv[1]); starts=json.loads(sys.argv[2])
b=np.zeros(int((total+1)*SR)); beat=60/118
ch=[[220,261.6,329.6],[174.6,220,261.6],[261.6,329.6,392],[196,246.9,293.7]]
ro=[110,87.3,130.8,98]; mel=[659.3,587.3,523.3,587.3,659.3,784,659.3,587.3]
k=0;t=0
while t<total:
    bar=(k//4)%4
    if k%4==0: add(b,pad(ch[bar],beat*4),t)
    add(b,kick()*(1 if k%2==0 else .6),t)
    add(b,tone(ro[bar]/2,beat*.9,.25,.35),t+beat/2)
    add(b,tone(mel[k%8]/2*2,beat*.5,.12,.07),t+beat*.25)
    k+=1;t=k*beat
for s0 in starts[1:]: add(b,tone(1318.5,.18,.05,.12),s0)  # "ding" suave al cambiar de escena
b=b/np.abs(b).max()*.9; n=int(total*SR); b=b[:n]; f=int(1.5*SR); b[-f:]*=np.linspace(1,0,f)
sf.write(sys.argv[3],np.stack([b,b],1).astype(np.float32),SR)
