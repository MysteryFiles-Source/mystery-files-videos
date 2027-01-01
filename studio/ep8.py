"""Case 008: the man who faces the wall. AI footage (Runway) + real voices + chat. Clips live outside the repo in CLIPS."""
import sys, os, subprocess, functools, math
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance
import ep6, ep3
from cam import F
W,H,FPS=1080,1920,30; CL=os.environ.get('CLIPS','/home/claude/clips'); OUT=os.environ.get('OUT','/tmp/out8'); NAME=os.environ.get('NAME','/tmp/case-008.mp4'); END=39.6
T=dict(a=0,b=4.35,b2=7.4,c=10.4,d=18.0,e=26.5,f=33.4)
SRC={'cam':('laundromat.mp4',4),'walk':('walk2.mp4',8),'peek':('peek2.mp4',8),'shoes':('shoes.mp4',8)}
def extract():
    for k,(f,_) in SRC.items():
        os.makedirs(f'{OUT}/{k}',exist_ok=True)
        if not os.path.exists(f'{OUT}/{k}/0001.jpg'): subprocess.check_call(['ffmpeg','-y','-loglevel','error','-i',f'{CL}/{f}','-q:v','2',f'{OUT}/{k}/%04d.jpg'])
@functools.lru_cache(6)
def img(k,i): n=len(os.listdir(f'{OUT}/{k}')); return Image.open(f'{OUT}/{k}/{min(max(i,1),n):04d}.jpg').convert('RGB')
def clip(k,t,box=None):
    """frame at clip time t, blended between source frames so slow motion stays smooth"""
    x=t*24+1; i=int(x); f=x-i; a=img(k,i)
    if f>.15: a=Image.blend(a,img(k,i+1),f)
    return a.resize((W,H),Image.LANCZOS,box=box)
def zoom(k,cx,cy,z): w,h=img(k,1).size; bw,bh=w/z,h/z; x=min(max(0,cx*w-bw/2),w-bw); y=min(max(0,cy*h-bh/2),h-bh); return (x,y,x+bw,y+bh)
def ping(t,d): t=t%(2*d); return t if t<d else 2*d-t
def cctv(im,seed,clock):
    im=ImageEnhance.Color(im).enhance(.45); s=im.resize((540,960),Image.BILINEAR); a=np.asarray(s).astype(float); r=np.random.RandomState(seed); a+=r.randn(960,540,1)*7+r.randn(960,1,1)*2.5; a*=np.array([.96,1.02,.98]); im=Image.fromarray(a.clip(0,255).astype('uint8')).resize((W,H),Image.BICUBIC); d=ImageDraw.Draw(im)
    for x,y,s,an,sz in((60,182,'CAM 2  LAUNDRY FLOOR','lm',42),(1020,182,clock,'rm',42)): d.text((x,y),s,font=F('SemiBold',sz),fill=(240,244,240),anchor=an,stroke_width=4,stroke_fill=(0,0,0))
    d.ellipse([60,226,86,252],fill=(230,40,40)); d.text((98,239),'REC',font=F('SemiBold',36),fill=(240,244,240),anchor='lm',stroke_width=4,stroke_fill=(0,0,0)); return im
CAP=[(0,1.85,'my new years resolution'),(1.85,4.35,'stop being scared of|the MAN AT WORK'),(4.35,6.0,'every night at 3'),(6.0,8.2,'he comes in and|faces the wall'),(8.2,9.58,'NO LAUNDRY'),(9.58,10.4,'nothing'),
 (10.45,12.8,'so tonight i got close|enough to hear him'),(12.8,13.72,"he's COUNTING"),(13.75,14.84,'91...'),(14.84,16.02,'92...'),(16.02,17.32,'93...'),(17.32,18.0,'94...'),(26.68,27.65,'99...'),(27.65,29.0,'100'),(30.93,32.6,'READY OR NOT')]
def caption(im,t):
    for a,b,s in CAP:
        if a<=t<b:
            d=ImageDraw.Draw(im); rows=s.split('|'); num=s[0].isdigit(); e=ep3.ease((t-a)/.14) if a>0 else 1; sz=int((150 if num else 84)*(1.12-.12*e)); y=1340-len(rows)*50
            for r in rows:
                ws=r.split(' '); f=F('Black',sz); sp=f.getlength(' '); tot=sum(f.getlength(w) for w in ws)+sp*(len(ws)-1)
                if tot>960: f=F('Black',int(sz*960/tot)); sp=f.getlength(' '); tot=sum(f.getlength(w) for w in ws)+sp*(len(ws)-1)
                x=(W-tot)/2
                for w in ws: hot=num or (w.isupper() and len(w)>1); d.text((x,y),w,font=f,fill=(255,214,74) if hot else (255,255,255),anchor='lm',stroke_width=11,stroke_fill=(8,8,10)); x+=f.getlength(w)+sp
                y+=sz*1.16
    return im
# chat, blue theme
def bub(who,text):
    k=2; f=F('Medium',60*k); rows=ep3.wrap(text,f,700*k); w=max(f.getlength(r) for r in rows)/k+84; h=len(rows)*74+54; im=ep6._rr((w,h),44,((36,104,214) if who=='me' else (47,49,58))+(255,)); d=ImageDraw.Draw(im)
    for i,r in enumerate(rows): d.text((42*k,(27+i*74+37)*k),r,font=f,fill=(248,249,251),anchor='lm')
    return im.resize((int(w),int(h)),Image.LANCZOS)
ep3.bubble=functools.lru_cache(None)(bub); ep3.COLS['rick']=(120,200,140)
@functools.lru_cache(None)
def head():
    im=Image.new('RGBA',(W,300),(25,26,32,255)); d=ImageDraw.Draw(im); d.line([(0,299),(W,299)],fill=(54,56,66),width=2); d.text((64,84),'3:58',font=F('SemiBold',42),fill=(240,240,242),anchor='lm'); d.text((W-64,84),'21%',font=F('SemiBold',38),fill=(200,202,206),anchor='rm'); d.line([(76,184),(56,206),(76,228)],fill=(84,150,255),width=8,joint='curve'); im.alpha_composite(ep3.avatar('rick',104),(116,154)); d.text((246,184),'rick (manager)',font=F('Bold',52),fill=(246,247,248),anchor='lm'); d.text((246,236),'usually never replies',font=F('Medium',36),fill=(150,154,166),anchor='lm'); return im
CH=[(18.05,'me','t','why is the wall guy counting'),(19.6,'rick','t','what number'),(20.5,'me','t','like 94??'),(21.6,'rick','t','did nobody train you'),(23.0,'me','t','TRAIN ME ON WHAT'),(24.3,'rick','t','hide'),(25.3,'rick','t','greg didnt hide')]
def notif(im,t,t0):
    if t<t0: return im
    e=ep3.ease((t-t0)/.25); y=int(300-330*(1-e)); dx=int(5*math.sin(t*130)) if t-t0<.55 else 0; c=Image.new('L',(W,H),0); ImageDraw.Draw(c).rounded_rectangle([60+dx,y,1020+dx,y+210],48,fill=238); im.paste((34,35,42),(0,0),c); im.paste(ep3.avatar('rick',110),(96+dx,y+50),ep3.avatar('rick',110)); d=ImageDraw.Draw(im); d.text((240+dx,y+66),'rick (manager)',font=F('Bold',44),fill=(246,247,248),anchor='lm'); d.text((984+dx,y+66),'now',font=F('Medium',34),fill=(150,154,166),anchor='rm'); d.text((240+dx,y+136),'did he find you',font=F('Medium',56),fill=(246,247,248),anchor='lm'); return im
def frame(t):
    if t<T['b']: im=cctv(clip('cam',ping(t*.9,3.9),zoom('cam',.5,.47,1.42+.05*t)),int(t*12),'03:02 AM')
    elif t<T['b2']: im=cctv(clip('cam',ping(t*.9,3.9),zoom('cam',.53,.47,2.3+.05*(t-T['b']))),int(t*12),'03:21 AM')
    elif t<T['c']: im=cctv(clip('cam',ping(t*.9,3.9),zoom('cam',.535,.43,3.9+.1*(t-T['b2']))),int(t*12),'03:44 AM')
    elif t<T['d']:
        u=t-T['c']  # skip the middle of the clip, where the generator added a second man
        im=clip('walk',.05+u*.8) if u<2.1 else clip('walk',5.0+(u-2.1)*.8 if u<5.2 else 7.48+ping(u-5.2,.4)*.5,zoom('walk',.5,.42,1+.03*(u-2.1)))
    elif t<T['e']:
        im=ep3.chat(CH,t,head())
        for m in CH:
            if m[3].isupper() and 0<=t-m[0]<.3: q=1-(t-m[0])/.3; dx=8*math.sin(t*95)*q; im=im.resize((W,H),Image.BILINEAR,box=(14+dx,24,W-14+dx,H-24))
    elif t<T['f']: im=clip('peek',PEEK0+(t-T['e'])*PEEK)
    elif t<END-.35: im=notif(clip('shoes',.9+(t-T['f'])*1.1),t,37.5)
    else: return Image.new('RGB',(W,H),(0,0,0))
    return caption(im,t)
WALK=float(os.environ.get('WALK','1.0')); PEEK0=float(os.environ.get('PEEK0','0')); PEEK=float(os.environ.get('PEEK','1.1'))
def load(f,tempo=1.0): x=subprocess.check_output(['ffmpeg','-loglevel','error','-i',f'{CL}/{f}','-af',f'silenceremove=start_periods=1:start_threshold=-45dB,atempo={tempo}','-ac','1','-ar','44100','-f','f32le','-']); return np.frombuffer(x,np.float32).astype(float)
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter,fftconvolve
    sr=44100; n=int(END*sr); v=np.zeros(n); a=np.zeros(n); r=np.random.RandomState(4); q=lambda d:np.arange(int(d*sr))/sr; lp=lambda x,f:lfilter(*butter(2,f/22050),x); bp=lambda x,l,h:lfilter(*butter(2,[l/22050,h/22050],'band'),x)
    def put(b,x,t,g): i=int(t*sr); x=x[:max(0,n-i)]; b[i:i+len(x)]+=x*g
    nm=lambda x:x/np.abs(x).max()
    ir=r.randn(int(.7*sr))*np.exp(-np.arange(int(.7*sr))/(.16*sr)); ir/=np.sqrt((ir**2).sum()); room=lambda x,w: np.concatenate([x,np.zeros(len(ir)-1)])*(1-w)+fftconvolve(x,ir)*w
    put(v,nm(load('v1.mp3')),.05,.8); put(v,nm(load('v2.mp3',1.1)),4.4,.8); put(v,nm(load('v3.mp3')),10.45,.8)
    for f,t,g in(('m1.mp3',13.75,.62),('m2.mp3',26.7,.6),('m3.mp3',30.95,.85)): put(v,nm(room(bp(load(f),110,5200),.45)),t,g)
    am=nm(load('amb.mp3')); am=am[:int(11.5*sr)]; k=int(.5*sr); am[:k]*=np.linspace(0,1,k); am[-k:]*=np.linspace(1,0,k); t=0
    while t<END: put(a,am,t,.2); t+=11
    i0,i1=int(18.0*sr),int(26.5*sr); a[i0:i1]*=.35
    st=nm(load('steps.mp3')); put(a,st,33.4,.75); k=int(37.3*sr); a[k:k+int(.1*sr)]*=np.linspace(1,.3,int(.1*sr)); a[k+int(.1*sr):]*=.3
    def dr(s,e,f,g): x=q(e-s); w=(np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.007*x)+.3*np.sin(2*np.pi*f*1.5*x))*np.minimum(1,x/1.2)*np.minimum(1,(x[-1]-x)/.6); put(a,w,s,g)
    dr(3.5,18.2,46,.09); dr(17.5,26.7,52,.08); dr(26,33.6,43.7,.15); dr(33,37.4,41.2,.2)
    def hit(t,g): x=q(1.8); put(a,np.tanh(3*np.sin(2*np.pi*(36*x+6*(1-np.exp(-x*9)))))*np.exp(-x*2.2)+lp(r.randn(len(x)),700)*np.exp(-x*7),t,g)
    hit(12.85,.3); hit(24.3,.3); hit(27.75,.35); hit(33.4,.3)
    x=q(1.9); put(a,bp(r.randn(len(x)),300,2600)*(x/1.9)**3,29.0,.3)
    pop=lambda f:(lambda x:np.sin(2*np.pi*(f*x+f*1.8*x*x))*np.exp(-x*28)*np.minimum(1,x*900))(q(.12))
    for m in CH:
        if m[1]=='me': put(a,pop(380),m[0],.3); [put(a,r.randn(240)*np.exp(-np.arange(240)/40),m[0]-.45+j*.08,.05) for j in range(5) if m[0]>18.4]
        else: put(a,pop(700),m[0],.26); put(a,pop(1050),m[0]+.07,.18)
    x=q(.55); put(a,bp(np.sign(np.sin(2*np.pi*158*x)),120,900)*(np.sin(2*np.pi*3.6*x)>-.2)*np.minimum(1,(x[-1]-x)*40),37.5,.75)
    env=lp(np.abs(v),6); a*=1-.45*np.clip(env/.08,0,1); y=np.tanh((v+a)*1.1); y[int((END-.35)*sr):]=0; y*=.89/np.abs(y).max(); wf.write(f'{OUT}/a.wav',sr,(y*32767).astype('int16'))
CUT=[0,7.4,13.5,18.0,26.5,33.4,END]
def seg(i):
    a,b=round(CUT[i]*FPS),round(CUT[i+1]*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','20','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'{OUT}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(f/FPS+1e-4).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'{OUT}/tmp{i}.mp4',f'{OUT}/s{i}.mp4')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); extract()
    if sys.argv[1]=='check':
        S=[0,3,5.5,9.5,11.5,13.2,17.5,22.5,26.0,27.2,30,31.8,35.5,38.6]; sh=Image.new('RGB',(7*300,2*533)); [sh.paste(frame(t).convert('RGB').resize((300,533),Image.LANCZOS),(i%7*300,i//7*533)) for i,t in enumerate(S)]; sh.save(f'{OUT}/sheet.png')
    else:
        with Pool(2) as p: p.map(seg,range(6),chunksize=1)
        open(f'{OUT}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(6))); audio()
        subprocess.check_call(f'ffmpeg -y -loglevel error -f concat -i {OUT}/l.txt -i {OUT}/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart {NAME}',shell=True)
