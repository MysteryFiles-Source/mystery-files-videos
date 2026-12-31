"""Case 006: old self on the porch. Realistic night-vision footage (cam.py) + chat + activity log."""
import sys, os, math, subprocess, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import ep3, cam
from cam import A, F, box, cap, ell, noise, person, eyes
W,H,FPS=1080,1920,30; OUT=os.environ.get('OUT','/tmp/out6'); NAME=os.environ.get('NAME','/tmp/case-006.mp4'); END=37.4; CF=12
# ---------- 3D scenes ----------
def porch(px,pz,h,lean,bag,arms='down'):
    def sc(p,al=False):
        x,y,z=p[...,0],p[...,1],p[...,2]; fl=np.where(z<2.9,y,y+.32); fl=np.maximum(fl,-9); step=box(p,(0,-.21,2.95),(1.3,.12,.25)); d=np.minimum(np.minimum(np.where(z<2.75,y,np.maximum(y+.0,0)*0+np.minimum(y+.36,9)),box(p,(0,-.25,1.2),(2.2,.25,1.7),.01)),step)
        post=np.minimum(box(p,(-1.55,1.3,2.6),(.075,1.4,.075)),box(p,(1.55,1.3,2.6),(.075,1.4,.075))); rail=np.minimum(box(p,(-1.75,.85,1.4),(.04,.035,1.2)),box(p,(1.75,.85,1.4),(.04,.035,1.2)))
        for i in range(6): rail=np.minimum(rail,np.minimum(box(p,(-1.75,.42,.4+i*.4),(.018,.42,.018),.004),box(p,(1.75,.42,.4+i*.4),(.018,.42,.018),.004)))
        mat=box(p,(0,.012,1.15),(.45,.014,.27),.008); pot=np.minimum(cap(p,(-1.15,.05,2.2),(-1.15,.3,2.2),.13,.17),ell(p,(-1.15,.62,2.2),(.24,.3,.24))+.05*np.sin(x*31)*np.sin(y*29)*np.sin(z*27))
        car=np.minimum(box(p,(2.4,.25,10.5),(1.9,.36,.8),.2),box(p,(2.3,.75,10.5),(1.05,.34,.7),.25)); tree=np.minimum(cap(p,(-2.9,-.4,8),(-2.7,3.4,8),.17,.1),cap(p,(-2.75,2,8),(-1.6,3.6,7.6),.08,.03))
        w=np.minimum.reduce([post,rail]); c,f,b=person(p,px,pz,h,lean,0,arms,bag); parts=[d,w,mat,pot,car,tree,c,f,b]; dd=np.minimum.reduce(parts)
        if not al: return dd.astype(np.float32),None
        k=np.argmin(np.stack(parts),0); pl=(np.abs((x*7)%1-.5)>.46); g=noise(p,A(6,6,60),1); wood=np.where(pl,.12,.36+.16*g); lawn=.2+.35*noise(p,22.,2)*noise(p,60.,3); path=np.where(np.abs(x+.1)<.62,.42+.12*noise(p,14.,4),lawn)
        ground=np.where(z<3.2,wood,path); cloth=.2+.07*noise(p,90.,5); a=np.choose(k,[ground,np.full(x.shape,.62),.16+.1*noise(p,70.,6),.3+.2*noise(p,24.,7),np.full(x.shape,.45),.3*np.ones(x.shape),np.where(y<.93*h,.17+.05*noise(p,80.,8),cloth),np.full(x.shape,.03),.22+.05*noise(p,40.,9)]); return dd,a.astype(np.float32)
    return sc
def living(sz,lean,h):
    def sc(p,al=False):
        x,y,z=p[...,0],p[...,1],p[...,2]; wall=np.minimum(np.minimum(6.2-z,2.6-x),x+2.6); door=box(p,(.75,1.1,6.4),(.48,1.12,1.0),.01); wall=np.maximum(wall,-door); back=8.6-z; fl=y; ce=2.9-y
        frame=np.maximum(box(p,(.75,1.12,6.18),(.57,1.2,.05),.01),-box(p,(.75,1.08,6.18),(.48,1.14,.3),.01)); pic=box(p,(-1.2,1.75,6.16),(.42,.3,.03),.01)
        sofa=np.minimum.reduce([box(p,(-.1,.24,3.5),(1.2,.22,.45),.08),box(p,(-.1,.6,3.9),(1.2,.4,.14),.09),box(p,(-1.3,.42,3.5),(.14,.34,.48),.09),box(p,(1.1,.42,3.5),(.14,.34,.48),.09)]); tab=np.minimum(box(p,(-.1,.4,2.25),(.65,.025,.33),.01),np.minimum(cap(p,(-.6,0,2.05),(-.6,.4,2.05),.025),cap(p,(.4,0,2.05),(.4,.4,2.05),.025))); mug=cap(p,(.2,.45,2.2),(.2,.5,2.2),.045)
        lamp=np.minimum(cap(p,(-2.05,0,4.6),(-2.05,1.4,4.6),.02),cap(p,(-2.05,1.42,4.6),(-2.05,1.68,4.6),.2,.13))
        # seated person holding a phone
        q=p-A(-.35,0,3.42); b=cam.smin(ell(q,(0,.78,.08),(.2,.32,.15)),cap(q,(-.15,.98,.06),(.15,.98,.06),.08),.08)
        for k in(-1,1):
            b=cam.smin(b,cap(q,(k*.1,.52,.05),(k*.13,.54,-.42),.09,.075),.05); b=np.minimum(b,cap(q,(k*.13,.54,-.42),(k*.13,.08,-.45),.07,.055)); b=np.minimum(b,ell(q,(k*.13,.05,-.53),(.055,.05,.13))); b=cam.smin(b,cap(q,(k*.21,.97,.05),(k*.25,.72,-.1),.062,.055),.04); b=cam.smin(b,cap(q,(k*.25,.72,-.1),(k*.05,.82,-.29),.052,.042),.03)
        head=cam.smin(ell(q,(0,1.2,-.02),(.088,.118,.1)),cap(q,(0,1.0,.05),(0,1.12,.01),.052),.04); hair=np.maximum(ell(q,(0,1.235,.015),(.1,.115,.108)),-(q[...,1]-1.21+.5*(q[...,2]+.02))); ph=box(q,(0,.86,-.33),(.04,.075,.006),.004)
        c,f,g=person(p,.72,sz,h,lean); parts=[np.minimum(wall,back),fl,ce,np.minimum(frame,pic),sofa,np.minimum(tab,mug),lamp,b,head,hair,ph,c,f]; dd=np.minimum.reduce(parts)
        if not al: return dd.astype(np.float32),None
        k=np.argmin(np.stack(parts),0); o=np.ones(x.shape,np.float32); rug=(np.abs(x+.1)<1.7)&(np.abs(z-2.7)<1.25); floor=np.where(rug,.3+.22*noise(p,60.,3)+.08*np.sin(x*9)*np.sin(z*9),np.where(np.abs((x*5)%1-.5)>.47,.1,.3+.12*noise(p,A(40,1,4),2)))
        inpic=(np.abs(x+1.2)<.36)&(np.abs(y-1.75)<.24); a=np.choose(k,[np.where(z>6.3,.13,.46+.03*noise(p,30.,1)),floor,.5*o,np.where((z<6.3)&inpic,.12+.3*noise(p,6.,4),.6),.3+.07*noise(p,80.,5),.33*o,.62*o,.36+.07*noise(p,90.,6),.6*o,.1+.05*noise(p,120.,7),.9*o,np.where(y<.93*h,.16*o,.34+.09*noise(p,90.,8)),.02*o]); return dd,a.astype(np.float32)
    return sc
CAMA=dict(pos=(0.,1.38,.0),pitch=.17,f=1.02,fish=.42); CAML=dict(pos=(-.5,2.1,.75),pitch=.235,yaw=.13,f=1.42,fish=.25)
SHOT={'a':(0,3.2),'b':(12.7,19.5),'c':(30.6,37.0)}
def state(k,t):
    sway=.05*math.sin(t*1.3)
    if k=='a': return porch(.05,2.25,1.02,sway,True),CAMA,.0
    if k=='b':
        z=1.5 if t<2.1 else 1.12 if t<4.2 else .72; return porch(.02,z,1.02,(.5 if t>=4.2 else 0)+sway,t<4.2),CAMA,(.0 if t<2.1 else .55 if t<4.2 else 1.)
    z=7.2 if t<1.5 else 6.0 if t<3.0 else 4.45; return living(z,sway+(.25 if t>=3 else 0),1.16),CAML,(0 if t<3.0 else 1.)
def camframe(a):
    k,i=a; fn=f'{OUT}/{k}{i:03d}.npy'
    if os.path.exists(fn): return
    sc,c,e=state(k,i/CF); img,dep=cam.render(sc,c,far=17 if k!='c' else 12,power=9. if k=='a' else (7.5 if i/CF<2.1 else 5. if i/CF<4.2 else 3.1) if k=='b' else 17.,lights=[((-.35,.93,3.0),.09)] if k=='c' else [])
    if e:
        t=i/CF; h=1.02
        P=eyes(.02,1.12 if t<4.2 else .72,h,(.5 if t>=4.2 else 0)) if k=='b' else eyes(.72,4.45,1.16,.25); img=cam.shine(img,dep,c,P,e)
    if k=='c': x,y,r=cam.project(c,A(-.35,.86,3.08)); yy,xx=np.mgrid[0:cam.RH,0:cam.RW]; img=img+.5*np.exp(-((xx-x)**2+(yy-y)**2)/(2*13**2))
    np.save(fn,img.astype(np.float32))
@functools.lru_cache(4)
def load(k,i): return np.load(f'{OUT}/{k}{i:03d}.npy')
def footage(k,t,label,clock):
    a,b=SHOT[k]; i=min(int((t-a)*CF),int((b-a)*CF)-1); cuts={'a':[],'b':[2.1,4.2],'c':[1.5,3.0]}[k]; g=max([0]+[1-abs(t-a-x)/.13 for x in cuts]); return cam.look(load(k,i),int(t*FPS),label,clock,gain=1.05,glitch=max(0,g))
# ---------- phone screens, neutral dark theme ----------
def bub(who,text):
    k=2; f=F('Medium',58*k); rows=ep3.wrap(text,f,700*k); w=max(f.getlength(r) for r in rows)/k+80; h=len(rows)*72+52; col=(0,128,112) if who=='me' else (44,46,50); im=ep3.rr((w,h),40,col+(255,)); d=ImageDraw.Draw(im); q=16
    d.rounded_rectangle([im.width-50*k//2,im.height-50,im.width-1,im.height-1] if who=='me' else [0,im.height-50,50,im.height-1],q,fill=col)
    for i,r in enumerate(rows): d.text((40*k,(26+i*72+36)*k),r,font=f,fill=(246,247,248),anchor='lm')
    return im.resize((int(w),int(h)),Image.LANCZOS)
ep3.bubble=functools.lru_cache(None)(bub); ep3.COLS['mads']=(226,186,92)
@functools.lru_cache(None)
def bg(): return Image.fromarray((np.random.RandomState(1).randn(H,W,1)*1.1+np.array([14,15,17])).clip(0,255).astype('uint8'))
ep3.base=bg
_rr=ep3.rr
ep3.rr=lambda size,r,fill,k=2: _rr(size,r,(44,46,50,255) if k==1 else fill,k)
@functools.lru_cache(None)
def head(clock):
    im=Image.new('RGBA',(W,300),(22,23,26,255)); d=ImageDraw.Draw(im); d.line([(0,299),(W,299)],fill=(50,52,57),width=2); d.text((64,84),clock,font=F('SemiBold',42),fill=(240,240,242),anchor='lm'); d.text((W-150,84),'38%',font=F('SemiBold',38),fill=(200,202,206),anchor='rm'); d.rounded_rectangle([W-136,66,W-72,102],10,outline=(150,152,158),width=4); d.rounded_rectangle([W-129,73,W-108,95],3,fill=(220,222,226))
    d.line([(76,184),(56,206),(76,228)],fill=(0,190,166),width=8,joint='curve'); im.alpha_composite(ep3.avatar('mads',104),(116,154)); d.text((246,184),'mads',font=F('Bold',52),fill=(246,247,248),anchor='lm'); d.text((246,236),'online',font=F('Medium',36),fill=(0,190,166),anchor='lm'); return im
C1=[(3.0,'me','t','did you do the leaving your old self in 2026 trend'),(5.3,'mads','t','yeah why'),(6.4,'me','t','mine is on my porch'),(7.9,'mads','t','lol'),(8.7,'mads','t','does he have a suitcase'),(10.3,'me','t','HOW DO YOU KNOW THAT'),(11.5,'mads','t','mine rang twice')]
C2=C1+[(19.3,'me','t','he wants to come in'),(20.8,'mads','t','let him'),(21.8,'me','t','WHAT'),(22.7,'mads','t','mine says the new me'),(24.2,'mads','t','isnt me')]
LOG=[(26.1,'12:00 AM','You left',(150,152,158)),(27.3,'12:00 AM','Someone came in',(255,98,88)),(28.8,'12:04 AM','You rang the doorbell',(0,190,166))]
def log(t):
    im=bg().copy(); d=ImageDraw.Draw(im); d.text((64,84),'12:06',font=F('SemiBold',42),fill=(240,240,242),anchor='lm'); d.text((64,230),'Front door',font=F('Bold',84),fill=(246,247,248),anchor='lm'); d.text((64,316),'tonight',font=F('Medium',46),fill=(150,152,158),anchor='lm'); y=430
    for i,(t0,c,s,col) in enumerate(LOG):
        if t<t0: break
        e=ep3.ease((t-t0)/.25); x=54+int(50*(1-e)); th=thumb(i); d.rounded_rectangle([x,y,W-54,y+270],38,fill=(30,32,36)); im.paste(th,(x+28,y+28)); d.text((x+230,y+92),c,font=F('Medium',44),fill=(160,162,168),anchor='lm'); f=F('Bold',58); rows=ep3.wrap(s,f,680)
        for j,r in enumerate(rows): d.text((x+230,y+(172 if len(rows)==1 else 146+j*64)),r,font=f,fill=col if i else (246,247,248),anchor='lm')
        y+=300
    return im
@functools.lru_cache(None)
def thumb(i):
    k,j=[('a',5),('b',40),('a',20)][i]; m=cam.look(load(k,j),i,'','',rec=False); m=m.resize((380,676)).crop((100,190,280,404)); return m
def say(im,who,s,y,size=74):
    """spoken line as a subtitle"""
    d=ImageDraw.Draw(im); f=F('Bold',size); rows=s.split('|'); w=max(f.getlength(r) for r in rows)+80; h=len(rows)*size*1.22+(54 if who else 0)+48; x=(W-w)/2
    o=Image.new('L',(W,H),0); ImageDraw.Draw(o).rounded_rectangle([x,y,x+w,y+h],30,fill=205); im.paste((8,9,10),(0,0),o); d=ImageDraw.Draw(im); yy=y+24
    if who: d.text((W/2,yy+22),who,font=F('SemiBold',38),fill=(0,214,186),anchor='mm'); yy+=54
    for i,r in enumerate(rows): d.text((W/2,yy+size*.62+i*size*1.22),r,font=f,fill=(255,255,255),anchor='mm')
def frame(t):
    if t<3.0:
        im=footage('a',t,'Front door','12:04 AM'); say(im,None,'i left my old self in 2026' if t<1.55 else 'he came back',1290,74 if t<1.55 else 104); return im
    if 12.7<=t<19.3:
        im=footage('b',t,'Front door','12:05 AM'); u=t-12.7; say(im,'visitor speaking','you left me in 2026' if u<2.1 else 'with the gym membership' if u<4.2 else 'please let me in',1330); return im
    if 26.0<=t<30.6: return log(t)
    if 30.6<=t<37.0:
        im=footage('c',t,'Living room','12:06 AM'); u=t-30.6; say(im,'front door visitor','thats not|the new you' if u<3.0 else 'turn around',1330,74 if u<3 else 96); return im
    if t>=37.0: return Image.new('RGB',(W,H),(4,4,5))
    im=ep3.chat(C1 if t<12.7 else C2,t,head('12:04' if t<12.7 else '12:05'))
    for m in C2:
        if m[3].isupper() and 0<=t-m[0]<.3: q=1-(t-m[0])/.3; dx=8*math.sin(t*95)*q; im=im.resize((W,H),Image.BILINEAR,box=(14+dx,24,W-14+dx,H-24))
    return im
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter
    sr=44100; n=int(END*sr); a=np.zeros(n); r=np.random.RandomState(9); q=lambda d:np.arange(int(d*sr))/sr
    lp=lambda x,f:lfilter(*butter(2,f/22050),x); bp=lambda x,l,h:lfilter(*butter(2,[l/22050,h/22050],'band'),x)
    def add(x,t,g): i=int(t*sr); x=x[:max(0,n-i)]; a[i:i+len(x)]+=x*g
    def env(x,f=.03): k=int(f*sr); x=x.copy(); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); return x
    for s,e in((0,3.0),(12.7,19.3),(30.6,37.0)): # outdoor camera microphone: wind, hiss, mains hum
        x=q(e-s); w=lp(r.randn(len(x)),260)*(1+.6*np.sin(2*np.pi*.31*x)+.3*np.sin(2*np.pi*.83*x)); add(env(w),s,1.1 if s<30 else .35); add(env(bp(r.randn(len(x)),2500,7000)),s,.05); add(env(np.sin(2*np.pi*60*x)+.4*np.sin(2*np.pi*180*x)),s,.03)
    def bell(t):
        for f0,o in((659.3,0),(523.3,.42)): x=q(1.5); add((np.sin(2*np.pi*f0*x)+.4*np.sin(2*np.pi*f0*2.01*x)*np.exp(-x*3)+.18*np.sin(2*np.pi*f0*3.9*x)*np.exp(-x*8))*np.exp(-x*2.6)*np.minimum(1,x*300),t+o,.34)
    bell(.25); bell(17.6)
    def drone(s,e,f,g): x=q(e-s); add(env((np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.006*x)+.35*np.sin(2*np.pi*f*1.5*x))*(.8+.2*np.sin(2*np.pi*.4*x)),.6),s,g)
    drone(2.0,12.9,49,.11); drone(12.2,26.2,46.2,.15); drone(25.6,37.0,43.7,.21)
    def thump(t,g): x=q(.5); add(np.sin(2*np.pi*(46*x+4*(1-np.exp(-x*30))))*np.exp(-x*10)+lp(r.randn(len(x)),500)*np.exp(-x*22)*1.5,t,g)
    b=60/72; t=3.2
    while t<30.4: thump(t,.22); thump(t+.24,.14); t+=b
    for u in(14.8,16.9): [thump(u-.25+.12*k,.35) for k in range(2)]
    for u in(32.1,33.6): thump(u,.8)
    x=q(1.5); add(bp(r.randn(len(x)),300,3000)*(x/1.5)**3,32.1,.5); x=q(3.2); add((sum(np.sin(2*np.pi*f*x) for f in(311,329.6,349.2,622))*.25)*np.exp(-x*.7)*np.minimum(1,x*30),33.6,.32)
    def pop(f): x=q(.12); return np.sin(2*np.pi*(f*x+f*1.8*x*x))*np.exp(-x*28)*np.minimum(1,x*900)
    for m in C2:
        if m[1]=='me': add(pop(380),m[0],.36); [add(r.randn(240)*np.exp(-np.arange(240)/40),max(0,m[0]-.5)+k*.08,.06) for k in range(5)]
        else: add(pop(700),m[0],.3); add(pop(1050),m[0]+.07,.22)
    for t0,*_ in LOG: add(pop(520),t0,.3)
    # visitor voice: breathy, wordless murmur under the subtitle, one pulse per syllable
    def murmur(t,k,f):
        for i in range(k): x=q(.17); s=np.sign(np.sin(2*np.pi*(f*(1+.08*r.randn()))*x))*.4+r.randn(len(x))*.5; add(bp(s,350+250*r.rand(),1500+500*r.rand())*np.sin(np.pi*x/.17)**1.2,t+i*.19,.3)
    murmur(12.95,6,92); murmur(15.0,7,92); murmur(17.05,4,86); murmur(30.9,5,88); murmur(33.9,3,74)
    a[int(37.0*sr):]=0; a=np.tanh(a*1.3); a*=.89/np.abs(a).max(); wf.write(f'{OUT}/a.wav',sr,(a*32767).astype('int16'))
CUT=[0,3.0,12.7,19.3,26.0,30.6,END]
def seg(i):
    a,b=round(CUT[i]*FPS),round(CUT[i+1]*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','26','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'{OUT}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(f/FPS+1e-4).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'{OUT}/tmp{i}.mp4',f'{OUT}/s{i}.mp4')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if sys.argv[1]=='look':
        S=[('a',4),('b',4),('b',30),('b',60),('c',4),('c',24),('c',50)]
        with Pool(2) as p: p.map(camframe,S,chunksize=1)
        sh=Image.new('RGB',(7*300,533)); [sh.paste(cam.look(load(*s),1,'Front door','12:04 AM',gain=1.05).resize((300,533)),(i*300,0)) for i,s in enumerate(S)]; sh.save(f'{OUT}/look.png'); sys.exit()
    J=[(k,i) for k,(a,b) in SHOT.items() for i in range(int((b-a)*CF))]
    with Pool(2) as p: p.map(camframe,J,chunksize=2)
    if sys.argv[1]=='check':
        T=[.05,2.4,4.6,12.3,13.5,15.6,18.5,25.6,30.2,31.4,32.8,35]; sh=Image.new('RGB',(6*350,2*622)); [sh.paste(frame(t).convert('RGB').resize((350,622),Image.LANCZOS),(i%6*350,i//6*622)) for i,t in enumerate(T)]; sh.save(f'{OUT}/sheet.png')
    else:
        with Pool(2) as p: p.map(seg,range(6),chunksize=1)
        open(f'{OUT}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(6))); audio()
        subprocess.check_call(f'ffmpeg -y -loglevel error -f concat -i {OUT}/l.txt -i {OUT}/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart {NAME}',shell=True)
