# post.py carpeta_frames salida.mp4 modo(under|surface|inside) [seed]
import cv2, numpy as np, glob, sys, subprocess, math
D,OUT,MODE=sys.argv[1:4]; SEED=int(sys.argv[4]) if len(sys.argv)>4 else 1
fs=sorted(glob.glob(D+'/f_*.jpg')); W,H=720,1280
rng=np.random.default_rng(SEED)
P=rng.random((110,4))  # x,y,size,speed
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
vig=(1-0.55*(((xx-W/2)/(W*0.75))**2+((yy-H/2)/(H*0.7))**2)).clip(0.25,1)
vig3=cv2.merge([vig]*3)
grad=np.linspace(1.25,0.55,H,dtype=np.float32)[:,None]; grad3=cv2.merge([np.repeat(grad,W,1)]*3)
def rays(t):
    sm=np.zeros((H//4,W//4),np.float32)
    for k in range(9):
        x=(W//4)*(0.1+0.8*((k*0.137+0.05*math.sin(t*0.6+k))%1)); w=3+4*((k*7)%3)
        pts=np.array([[x-w,0],[x+w,0],[x+w*3+40*math.sin(k),H//4],[x-w*3+40*math.sin(k),H//4]],np.int32)
        a=0.25+0.2*math.sin(t*1.3+k*1.7)
        cv2.fillConvexPoly(sm,pts,a)
    sm*=np.linspace(1,0,H//4,dtype=np.float32)[:,None]**1.5
    sm=cv2.GaussianBlur(sm,(0,0),6); return cv2.resize(sm,(W,H))
lut=np.array([min(255,int(255*((i/255)**0.92)*1.08)) for i in range(256)],np.uint8)
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-',
   '-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',OUT],stdin=subprocess.PIPE)
ims=[cv2.resize(cv2.imread(f),(W,H),interpolation=cv2.INTER_CUBIC) for f in fs]
n=0
for i in range(len(ims)):
    for h in (0,1):
        im=ims[i] if h==0 or i==len(ims)-1 else cv2.addWeighted(ims[i],0.5,ims[i+1],0.5,0)
        t=n/30; f=im.astype(np.float32)/255
        if MODE=='under':
            f=f*grad3; r=rays(t); f+=cv2.merge([r*0.25,r*0.42,r*0.45])
        f*=vig3
        img=(f.clip(0,1)*255).astype(np.uint8)
        if MODE in('under','inside'):
            for (x,y,s,sp) in P:
                py=int(((y+ (-0.02 if MODE=='under' else -0.06)*sp*t*3)%1)*H); px=int((x+0.01*math.sin(t+x*10))*W)
                c=int(70+70*s); cv2.circle(img,(px,py),1+int(s*2.2),(c,c,c-20),-1,cv2.LINE_AA)
        if MODE=='space':
            for (x,y,s_,sp) in P: cv2.circle(img,(int(x*W),int(y*H)),1 if s_<0.8 else 2,(200,200,210),-1,cv2.LINE_AA)
        img=cv2.LUT(img,lut)
        g=rng.normal(0,6,(H//2,W//2)).astype(np.float32); g=cv2.resize(g,(W,H))
        img=cv2.add(img.astype(np.int16),cv2.merge([g]*3).astype(np.int16)).clip(0,255).astype(np.uint8)
        p.stdin.write(img.tobytes()); n+=1
p.stdin.close(); p.wait(); print('ok',OUT,n)
