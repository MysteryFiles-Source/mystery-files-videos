"""Case 007: the 12 grapes worked. Path-traced colour footage (room.c + room.py), chat, one wedding photo."""
import sys, os, math, subprocess, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import room
from room import v, un, fig, camera, scene, rot, WARM, COOL
W,H,FPS,CF=1080,1920,30,12; OUT=os.environ.get('OUT','/tmp/out7'); NAME=os.environ.get('NAME','/tmp/case-007.mp4'); RW,RH,SPP=432,768,8
ss=lambda x:(lambda x:x*x*(3-2*x))(max(0,min(1,x))); mix=lambda a,b,k:a+(b-a)*k
def wob(t,s,f=1.): return sum(math.sin(t*f*a+s*b)*c for a,b,c in((1.1,1.7,.5),(2.3,2.9,.3),(4.1,.7,.14),(7.3,5.1,.05)))
HIM=dict(hs=1.06,collar=1,smile=1,hair=1,top=(.23,.03,.045),bot=(.34,.28,.19),shoe=(.55,.55,.52),skin=(.53,.335,.235),hcol=(.045,.03,.02))
def him_under(t,give=0.,look=(-.12,-.02,-1),tilt=0.,eye=0.):
    """folded up under the table. give 0..1: right hand leaves the knee and offers a grape"""
    b=.006*math.sin(t*1.9); hr=mix(v(-.25,.33,2.74),v(-.04,.235,2.60),ss(give)); g=ss(give)
    P=fig(v(.08,.13,3.55),v(.08,.33+b,3.43),v(.08,.475+b,3.24),v(.08,.535+b,3.10),v(*look),v(.41,.33,2.74),hr,v(.34,.07,2.74),v(-.18,.07,2.74),v(0,0,-1),hup=v(tilt,1,0),
      sw=.2,arm=(.43,.43),leg=(.69,.69),knp=(v(.62,1,-.1),v(-.62,1,-.1)),elp=(v(1,.0,0),v(-1,-.1,0)),fd=(v(-.5,-.7,-.3),un(mix(v(.5,-.7,-.3),v(.16,-.02,-1),g))),fn=(v(-.6,.3,.6),un(mix(v(.6,.3,.6),v(.05,1,-.12),g))),hl=.25,lr=.84,ar=.84,curl=.55-.4*g,foot=.2,**HIM); return P
def palm(P):
    j=P[:66].reshape(22,3); w,f,n=j[9],j[19],j[21]; return mix(w,f,.47)+un(n)*.030
LAMP=lambda s=1.5,k=.10:[((.1,1.77,3.3),.035,WARM*s),((-1.2,2.4,.4),.25,COOL*k)]
def her(t,x=-.52,z=2.05,look=.1,step=0.):
    s=.008*math.sin(t*1.4); hd=un(v(.28,look,1)); hp=un(v(-.28*look,1.1-.3*look,-look)); hc=v(x+.02+s,1.50,z+.01)-hd*.02
    return fig(v(x,.92,z),v(x+s*.6,1.2,z),v(x+s,1.39,z-.01),hc,hd,v(x-.20,.86,z+.06),v(x+.13,1.10,z+.27),v(x-.09,.075,z),v(x+.11,.075,z+.05+step),un(v(.15,0,1)),hup=hp,sw=.165,arm=(.27,.25),leg=(.43,.43),hl=.165,hem=1,ar=.8,lr=.95,th=.88,hs=.97,hair=2,top=(.42,.42,.44),bot=(.07,.10,.17),skin=(.52,.35,.27),hcol=(.05,.03,.02),shoe=(.5,.33,.25),curl=.7)
EYE=(-.35,1.02,.2)
def table_pts(tp,R,bx=(-.08,.765,-.05),gx=(.32,.765,-.18)): return tp+R@v(*bx),tp+R@v(*gx)
def him_rise(t,k):
    """table on his back: k 0..1"""
    y=ss(k); d=.5*y
    return fig(v(.1,.13+d*.8,3.6),v(.1,.36+d,3.42),v(.1,.50+d*1.02,3.2),v(.1,.52+d*.98,3.04),v(-.15,-.1+.15*y,-1),v(.50,.04+.2*y,2.9),v(-.30,.04+.2*y,2.9),v(.36,.07,3.0),v(-.16,.07,3.0),v(0,-.35,-1),sw=.21,arm=(.46,.45),leg=(.69,.69),knp=(v(.62,1,-.3),v(-.62,1,-.3)),elp=(v(1,.3,0),v(-1,.3,0)),fd=(v(.1,-.5,-.8),v(-.1,-.5,-.8)),fn=(v(0,-1,0),v(0,-1,0)),hl=.25,lr=.84,ar=.84,curl=.5,foot=.2,**HIM)
def him_up(t,wave=0.,bend=0.):
    s=.012*math.sin(t*1.1); w=ss(wave); a=.28*math.sin(t*6.5)*w; X=-.02; hr=mix(v(X-.30,1.35,3.28),v(X-.43,2.02,3.02),w)
    return fig(v(X,1.69,3.46),v(X+s,2.12,3.45),v(X+s,2.405,3.31),v(X-.01+s,2.415-.03*bend,3.12-.03*bend),un(v(-.22,-.42-.2*bend,-1)),v(X+.31,1.35,3.28),hr,v(X+.13,.07,3.42),v(X-.13,.07,3.40),v(0,-.05,-1),hup=un(v(.4+.3*bend,1,0)),sw=.215,hw=.1,arm=(.50,.50),leg=(.83,.83),elp=(v(1,0,.3),v(-1,-.5,.2)),fd=(v(.0,-1,-.1),un(mix(v(0,-1,-.1),v(a,1,-.1),w))),fn=(v(-1,0,0),un(mix(v(1,0,0),v(0,.1,-1),w))),hl=.255,lr=.9,ar=.86,th=1.02,curl=mix(.5,.15,w),foot=.21,hem=1,**HIM)
SHOT={'a':(0,2.3),'a2':(2.3,4.2),'b':(0,9.0),'c':(0,7.0)}
def state(k,t):
    """camera, scene values, people, lights"""
    if k=='a': return camera(EYE,(.02,.83,3.3),2.15),scene(),[him_under(t),her(t,-.60,2.55,-.35)],LAMP()
    if k=='a2': return camera(EYE,(.07,.44,3.2),4.3),scene(),[him_under(t,look=(-.12,.06,-1),tilt=.25*ss((t-3.0)/.7))],LAMP(1.5,.13)
    if k=='b':
        g=ss((t-6.0)/1.5); P=him_under(t,g,look=(.0,.0-.02,-1),tilt=.06+.1*ss((t-3)/1)); up=ss((t-7.0)/.6)
        pos=v(.02+.02*wob(t,1),.40+.014*wob(t,2)+.02*up,2.02+.02*wob(t,3,.6)); at=v(.05+.03*wob(t,4),.36+.03*wob(t,5)+.05*up,3.0)
        return camera(pos,at,1.95,.05,.003,.95,.03*wob(t,6)),scene(grape=palm(P) if t>5.9 else None),[P],[((.1,1.77,3.3),.035,WARM*1.5),(tuple(pos+v(.012,.02,0)),.006,v(1,1,1.02)*.022),((-1.2,2.4,.4),.25,COOL*.10)]
    if t<2.2:
        q=ss(t/2.1); tp=v(.1,.47*q,3.3); R=rot(.10*q,0,-.16*q+.03*math.sin(t*9)*q*(1-q)*4); b,g=table_pts(tp,R); b=b+v(.10,-.016,0)*q*1.; sw=.05*q*math.sin(t*3)
        return camera(EYE,(-.05,1.22,3.3),1.62),scene(table=tp,trot=(.10*q,0,-.16*q+.03*math.sin(t*9)*q*(1-q)*4),bowl=b,glass=g,pend=(.1,1.72+.0*q,3.3)),[him_rise(t,q),her(t,-.6,2.15,-.35+.4*q)],LAMP()
    u=t-2.2; sw=.10*math.exp(-u*.35)*math.cos(u*3.1); pd=(.66+sw,1.80,3.12+.3*sw)
    return camera(EYE,(-.05,1.22,3.3),1.62),scene(table=(1.12,0,3.75),trot=(0,.5,0),bowl=(.95,.765,3.6),glass=None,pend=pd,ptop=(.3,3.28),ch2=(1.2,8)),[him_up(t,ss((t-5.0)/.7),ss((t-3.4)/1.6)),her(t,-.66,2.05,.62)],LAMP()
def raw(k,t,w=RW,h=RH,spp=SPP,seed=1,mb=1/40):
    C,s0,f0,li=state(k,t); _,s1,f1,_=state(k,t+mb); return room.render(C,s0,f0,li,w=w,h=h,spp=spp,seed=seed,s1=s1,figs1=f1)
def wedding(w=620,h=720,spp=24):
    M=fig(v(.27,1.55,2.5),v(.27,2.02,2.5),v(.27,2.36,2.5),v(.27,2.55,2.5),v(0,0,-1),v(.53,1.18,2.42),v(-.10,1.36,2.36),v(.40,.07,2.5),v(.16,.07,2.5),v(0,0,-1),sw=.23,arm=(.5,.48),leg=(.76,.76),hl=.25,lr=.95,ar=.95,th=1.1,collar=2,top=(.03,.035,.05),bot=(.03,.035,.05),shoe=(.02,.02,.02),skin=(.5,.35,.27),fn=(v(-1,0,0),v(0,0,1)))
    B=fig(v(-.25,.9,2.45),v(-.25,1.17,2.45),v(-.24,1.36,2.45),v(-.235,1.48,2.44),v(.06,.02,-1),v(-.33,1.0,2.22),v(-.16,1.0,2.22),v(-.34,.07,2.45),v(-.16,.07,2.45),v(.1,0,-1),sw=.16,arm=(.26,.25),hl=.16,ar=.8,th=.86,hs=.97,hair=2,smile=1,skirt=.32,top=(.66,.64,.6),bot=(.66,.64,.6),skin=(.52,.35,.27),hcol=(.05,.03,.02),curl=.8,fd=(v(.8,0,-.2),v(-.8,0,-.2)),fn=(v(0,0,1),v(0,0,1)))
    return room.render(camera((-.0,1.35,-.35),(-.0,1.17,2.5),2.75,.0),scene(studio=1),[M,B],[((-1.6,2.6,-.2),.35,v(1,.95,.88)*5.5),((1.8,1.8,0),.5,v(.9,.95,1)*2.2)],amb=(.03,.03,.033),w=w,h=h,spp=spp)

def camframe(a):
    k,i=a; fn=f'{OUT}/{k}{i:03d}.npy'
    if not os.path.exists(fn): np.save(fn+'.tmp.npy',raw(k,SHOT[k][0]+i/CF,seed=i+1).astype(np.float16)); os.rename(fn+'.tmp.npy',fn)
def hang_photo():
    fn=f'{OUT}/photo.npy'
    if not os.path.exists(fn): np.save(fn,wedding())
    p=np.load(fn); room.TEX=np.asarray(p[::4,::4]*1.0).clip(0,.8).astype(np.float32)
# ---------- edit ----------
import ep3
from cam import F
from scipy.ndimage import zoom as nzoom
T=dict(a2=2.3,c1=4.2,b=11.9,c2=20.9,c=32.1); END=39.3; PLUM=(112,52,104); GRAPE=(178,224,96)
@functools.lru_cache(3)
def load(k,i): return np.load(f'{OUT}/{k}{i:03d}.npy').astype(np.float32)
def n_of(k): return math.ceil((SHOT[k][1]-SHOT[k][0])*CF-1e-6)
def osd(im,name,clock):
    d=ImageDraw.Draw(im); d.text((56,182),name,font=F('SemiBold',42),fill=(244,244,240),anchor='lm',stroke_width=4,stroke_fill=(0,0,0)); d.text((1024,182),clock,font=F('SemiBold',42),fill=(244,244,240),anchor='rm',stroke_width=4,stroke_fill=(0,0,0)); d.ellipse([58,224,84,250],fill=(226,52,44)); d.text((98,238),'REC',font=F('SemiBold',34),fill=(244,244,240),anchor='lm',stroke_width=4,stroke_fill=(0,0,0)); return im
@functools.lru_cache(4)
def roomcam(k,i,clock):
    u=i/CF; ex=3.05; g=0
    if k=='a2': ex=mix(2.6,6.2,ss(u/.7)); g=.8 if i<1 else 0
    if k=='c': ex=3.3 if u<2.2 else mix(5.2,3.5,ss((u-2.2)/.6)); g=1. if 2.0<=u<2.35 else 0
    return osd(room.look(load(k,i),i+hash(k)%97*0+ord(k[0])*100,exp=ex,noise=.026,jpg=48,glitch=g,wb=(.97,1,1.06)),'DINING ROOM',clock)
@functools.lru_cache(4)
def phone(j):
    """24 fps phone clip, made from the in-between frames, with finer noise than the wall camera"""
    fn=f'{OUT}/mb/{j+1:04d}.png'; x=np.asarray(Image.open(fn)).astype(np.float32)/255; x=(x*1.6)**2.2; u=j/24; ex=6.2*(1+.06*wob(u,9))
    return room.look(x,j,exp=ex,noise=.042,jpg=38,sharp=60,soft=1.5,sat=.84,bloom=.35,vig=.6)
def interp():
    """store the phone frames as gamma-coded pictures and let ffmpeg build smooth in-betweens"""
    os.makedirs(f'{OUT}/ma',exist_ok=True); os.makedirs(f'{OUT}/mb',exist_ok=True)
    for i in range(n_of('b')+2):
        a=load('b',min(i,n_of('b')-1)); a=(np.maximum(a,0)**(1/2.2)/1.6).clip(0,1); Image.fromarray((a*255+.5).astype('uint8')).resize((720,1280),Image.BICUBIC).save(f'{OUT}/ma/{i+1:04d}.png')
    subprocess.check_call(f"ffmpeg -y -loglevel error -framerate 12 -i {OUT}/ma/%04d.png -vf minterpolate=fps=24:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1 {OUT}/mb/%04d.png",shell=True)
# chat, light theme
def bub(who,text):
    k=2; f=F('Medium',60*k); rows=ep3.wrap(text,f,720*k); w=max(f.getlength(r) for r in rows)/k+84; h=len(rows)*74+52; me=who=='me'; im=_rr((w,h),46,(PLUM if me else (255,255,255))+(255,)); d=ImageDraw.Draw(im)
    for i,r in enumerate(rows): d.text((42*k,(26+i*74+37)*k),r,font=f,fill=(255,250,254) if me else (38,30,36),anchor='lm')
    return im.resize((int(w),int(h)),Image.LANCZOS)
_rr=ep3.rr; ep3.rr=lambda size,r,fill,k=2: _rr(size,r,(255,255,255,255) if k==1 else fill,k)
ep3.bubble=functools.lru_cache(None)(bub); ep3.COLS.update(dani=(240,168,120),mom=(160,200,150))
ep3.base=functools.lru_cache(None)(lambda: Image.fromarray((np.random.RandomState(1).randn(H,W,1)*.8+np.array([236,229,233])).clip(0,255).astype('uint8')))
def photo_msg():
    p=room.look(np.load(f'{OUT}/photo.npy'),3,exp=1.75,noise=.03,jpg=70,W=620,H=720,sat=.62,wb=(1.22,1,.74),vig=.9,soft=1.5,sharp=40); p=Image.fromarray((np.asarray(p).astype(float)*.84+np.array([30,22,14])).clip(0,255).astype('uint8')); m=_rr((620,720),46,(255,)*4).resize((620,720),Image.LANCZOS).getchannel('A'); p=p.convert('RGBA'); p.putalpha(m); return p
ep3.photo_b=functools.lru_cache(None)(photo_msg)
@functools.lru_cache(None)
def head(n,sub,clock,bat):
    im=Image.new('RGBA',(W,300),(250,247,249,255)); d=ImageDraw.Draw(im); d.line([(0,299),(W,299)],fill=(214,204,210),width=2); ink=(38,30,36); d.text((64,84),clock,font=F('SemiBold',42),fill=ink,anchor='lm'); d.text((W-150,84),bat,font=F('SemiBold',38),fill=ink,anchor='rm'); d.rounded_rectangle([W-136,66,W-72,102],10,outline=(130,118,126),width=4); d.rounded_rectangle([W-129,73,W-112,95],3,fill=ink)
    d.line([(76,184),(56,206),(76,228)],fill=PLUM,width=8,joint='curve'); im.alpha_composite(ep3.avatar(n,104),(116,154)); d.text((246,184),n,font=F('Bold',52),fill=ink,anchor='lm'); d.text((246,238),sub,font=F('Medium',36),fill=(128,112,122),anchor='lm'); return im
C1=[(4.25,'me','t','did you do the 12 grapes under the table'),(6.1,'dani','t','yeah nothing happened'),(7.3,'me','t','mine worked'),(8.2,'dani','t','SHUT UP'),(9.1,'dani','t','is he tall'),(10.0,'me','t','cant tell'),(10.6,'me','t','hes still under the table')]
C2=[(20.95,'me','t','theres a man under my table'),(22.6,'mom','t','did you do the grapes'),(24.0,'mom','t','thats how i met your dad'),(25.0,'mom','p',None),(27.3,'me','t','he gave me the last one'),(28.6,'me','t','it felt rude not to eat it'),(30.2,'mom','t','how high are your ceilings')]
def say(im,who,s,y=1330,size=76):
    d=ImageDraw.Draw(im); rows=s.split('|'); f=F('Bold',size); w=max(f.getlength(r) for r in rows)+84; h=len(rows)*size*1.22+(56 if who else 0)+46; x=(W-w)/2; o=Image.new('L',(W,H),0); ImageDraw.Draw(o).rounded_rectangle([x,y,x+w,y+h],32,fill=200); im.paste((12,8,11),(0,0),o); d=ImageDraw.Draw(im); yy=y+23
    if who: d.text((W/2,yy+24),who,font=F('SemiBold',38),fill=GRAPE if who=='him' else (226,178,218),anchor='mm'); yy+=56
    for i,r in enumerate(rows): d.text((W/2,yy+size*.62+i*size*1.22),r,font=f,fill=(255,255,255),anchor='mm')
def hook(im,s,y,size,col=(255,255,255)):
    d=ImageDraw.Draw(im)
    for i,r in enumerate(s.split('|')): d.text((W/2,y+i*size*1.14),r,font=F('Black',size),fill=col,anchor='mm',stroke_width=11,stroke_fill=(10,7,9))
LINES=[(0,1.7,'me','do you want to come out'),(1.75,3.05,'him','no thank you'),(3.1,4.6,'me','so what do you do'),(4.65,6.0,'him','mostly tables'),(6.5,9.0,'him','you only ate 11')]
def notif(im,u):
    e=ep3.ease(u/.25); y=int(1340+60*(1-e)); c=Image.new('L',(W,H),0); ImageDraw.Draw(c).rounded_rectangle([60,y,1020,y+210],48,fill=244); im.paste((250,247,249),(0,0),c); a=ep3.avatar('dani',110); im.paste(a,(96,y+50),a); d=ImageDraw.Draw(im); d.text((240,y+66),'dani',font=F('Bold',44),fill=(38,30,36),anchor='lm'); d.text((984,y+66),'now',font=F('Medium',34),fill=(128,112,122),anchor='rm'); d.text((240,y+138),'ok but IS he tall',font=F('Medium',58),fill=(38,30,36),anchor='lm')
def frame(t):
    if t<T['a2']: im=roomcam('a',min(int(t*CF),n_of('a')-1),'12:09 AM').copy(); hook(im,'i ate 12 grapes|under the table|for a boyfriend',612,90); return im
    if t<T['c1']: im=roomcam('a2',min(int((t-T['a2'])*CF),n_of('a2')-1),'12:09 AM').copy(); hook(im,'it worked',1400,132,GRAPE); return im
    if t<T['b'] or T['c2']<=t<T['c']:
        im=ep3.chat(C1,t,head('dani','online','12:10','44%')) if t<T['b'] else ep3.chat(C2,t,head('mom','awake for some reason','12:16','41%'))
        for m in C1:
            if m[3]=='SHUT UP' and 0<=t-m[0]<.3: q=1-(t-m[0])/.3; dx=8*math.sin(t*95)*q; im=im.resize((W,H),Image.BILINEAR,box=(14+dx,24,W-14+dx,H-24))
        return im
    if t<T['c2']:
        u=t-T['b']; im=phone(min(int(u*24),n_of('b')*2-1)).copy()
        for a,b,w,s in LINES:
            if a<=u<b: say(im,w,s,1040)
        return im
    u=t-T['c']
    if t>=END-.25: return Image.new('RGB',(W,H),(0,0,0))
    im=roomcam('c',min(int(u*CF),n_of('c')-1),'12:17 AM').copy()
    if 2.5<=u<4.3: say(im,'him','much better')
    if u>=4.75: notif(im,u-4.75)
    return im
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter,fftconvolve
    sr=44100; n=int(END*sr); a=np.zeros(n); dry=np.zeros(n); r=np.random.RandomState(7); q=lambda d:np.arange(int(d*sr))/sr
    lp=lambda x,f:lfilter(*butter(2,f/22050),x); bp=lambda x,l,h:lfilter(*butter(2,[l/22050,h/22050],'band'),x)
    def add(x,t,g,b=None): b=a if b is None else b; i=int(max(0,t)*sr); x=x[:max(0,n-i)]; b[i:i+len(x)]+=x*g
    def env(x,f=.04): k=int(f*sr); x=x.copy(); x[:k]*=np.linspace(0,1,k); x[-k:]*=np.linspace(1,0,k); return x
    FT=[(0,4.2,.8),(11.9,20.9,1.),(32.1,END-.25,.8)]
    for s,e,g in FT: # room tone: fridge hum, hiss, clock
        x=q(e-s); add(env(np.sin(2*np.pi*60*x)*.5+.5*np.sin(2*np.pi*120*x+.4)+.15*np.sin(2*np.pi*240*x)),s,.035*g); add(env(bp(r.randn(len(x)),180,1800)),s,.02*g); add(env(bp(r.randn(len(x)),3000,8000)),s,.012*g)
        for k in range(int(e-s)): c=q(.03); add(bp(r.randn(len(c)),1800,5200)*np.exp(-c*260),s+k+.3,.5 if k%2 else .36)
    # a small sweet waltz on a tired music box, slightly out of tune
    def box(f,d=1.6): x=q(d); return (np.sin(2*np.pi*f*x)+.35*np.sin(2*np.pi*f*3.01*x)*np.exp(-x*7)+.14*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*14))*np.exp(-x*3.0)*np.minimum(1,x*700)
    N=lambda m:440*2**((m-69)/12); CH=[(57,64,69),(53,60,65),(50,57,62),(52,59,68)]; ME=[76,72,69,77,76,72,74,77,81,80,76,71]
    def waltz(s,e,bt,g,det=0.):
        k=0; t=s
        while t<e-.2:
            c=CH[(k//3)%4]; w=det*math.sin(t*1.7)
            if k%3==0: add(box(N(c[0]+w),2.2),t,.17*g)
            else: add(box(N(c[1]+w)),t,.055*g); add(box(N(c[2]+w)),t,.055*g)
            add(box(N(ME[k%12]+w)),t+.012,.10*g); k+=1; t+=bt*(1+.03*math.sin(k))
    waltz(2.35,11.8,.40,.9,.06); waltz(20.95,30.1,.44,.8,.14); waltz(34.6,38.8,.62,.75,.34)
    def drone(s,e,f,g): x=q(e-s); add(env((np.sin(2*np.pi*f*x)+.6*np.sin(2*np.pi*f*1.008*x)+.3*np.sin(2*np.pi*f*1.5*x))*(.8+.2*np.sin(2*np.pi*.37*x)),.5),s,g)
    drone(0,2.6,55,.08); drone(15.5,21.0,46.2,.11); drone(30.1,39.0,41.2,.14)
    def thump(t,g): x=q(.6); add(np.sin(2*np.pi*(44*x+5*(1-np.exp(-x*26))))*np.exp(-x*9)+lp(r.randn(len(x)),420)*np.exp(-x*18)*1.6,t,g)
    def creak(t,d,g,f0,f1): x=q(d); f=np.linspace(f0,f1,len(x))*(1+.05*lp(r.randn(len(x)),9)*6); p=np.cumsum(f)/sr; s=(np.mod(p,1)<.12).astype(float)-.12; add(env(bp(s,350,2600)*(.5+.5*np.abs(np.sin(2*np.pi*1.7*x))),.05),t,g)
    add(lp(r.randn(int(.25*sr)),900)*np.exp(-q(.25)*16),.02,.7); thump(2.3,.5); x=q(1.4); add(sum(np.sin(2*np.pi*f*x) for f in(207.7,220,311.1))*np.exp(-x*2.6)*np.minimum(1,x*60),2.3,.07)
    creak(17.9,1.3,.5,38,62); add(box(N(88),.5),19.0,.12)
    creak(32.2,1.9,1.0,26,70); creak(32.9,1.2,.7,60,36)
    for k,(t,g) in enumerate(((32.9,.25),(33.25,.2),(33.6,.3))): x=q(.5); add(np.sin(2*np.pi*(1900+330*k)*x)*np.exp(-x*16)+.5*np.sin(2*np.pi*(3100+210*k)*x)*np.exp(-x*22),t,g*.35) # bowl and glass
    thump(34.28,1.1); thump(34.5,.55); creak(34.6,1.6,.45,18,24)
    x=q(1.5); add(bp(r.randn(len(x)),250,2400)*(x/1.5)**3,32.78,.35)
    def pop(f): x=q(.12); return np.sin(2*np.pi*(f*x+f*1.8*x*x))*np.exp(-x*28)*np.minimum(1,x*900)
    for m in C1+C2:
        if m[1]=='me': add(pop(400),m[0],.34); [add(r.randn(240)*np.exp(-np.arange(240)/40),m[0]-.5+k*.08,.06) for k in range(5) if m[0] not in(4.25,20.95)]
        else: add(pop(720),m[0],.28); add(pop(1080),m[0]+.07,.2)
    add(pop(720),36.85,.36); add(pop(1080),36.92,.28); x=q(.35); add(bp(np.sign(np.sin(2*np.pi*150*x)),110,900)*np.minimum(1,(x[-1]-x)*40),36.85,.3)
    # wordless muffled voices under the subtitles, one pulse per syllable
    def mur(t,syl,f0,g,sp=.175,form=(500,1400)):
        for i in range(syl): d=sp*(.95+.3*r.rand()); x=q(d); f=f0*(1+.10*math.sin(i*1.9)-.03*i/syl); ph=2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*5.5*x)))/sr; s=sum(np.sin(h*ph)/h for h in range(1,14)); o=form[0]*(.8+.5*r.rand()); w=form[1]*(.8+.4*r.rand()); y=bp(s,o*.75,o*1.3)+.45*bp(s,w*.85,w*1.2)+.05*bp(r.randn(len(x)),1500,4000); add(lp(y,1700)*np.sin(np.pi*x/d)**.8,t+i*sp,g,dry)
    mur(12.0,6,205,.34); mur(13.75,4,82,.5,.2); mur(15.1,5,210,.34); mur(16.65,4,80,.5,.2); mur(18.5,6,76,.55,.21); mur(34.7,3,70,.6,.26)
    ir=r.randn(int(.35*sr))*np.exp(-q(.35)*16); ir/=np.sqrt((ir**2).sum()); a+=dry*.75+fftconvolve(dry,ir)[:n]*.3
    a[int((END-.25)*sr):]=0; a=np.tanh(a*2.4); a*=.86/np.abs(a).max(); wf.write(f'{OUT}/a.wav',sr,(a*32767).astype('int16'))
CUT=[0,4.2,11.9,16.4,20.9,32.1,END]
def seg(i):
    a,b=round(CUT[i]*FPS),round(CUT[i+1]*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','23','-preset','fast','-threads','1','-pix_fmt','yuv420p','-video_track_timescale','15360',f'{OUT}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(f/FPS+1e-4).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'{OUT}/tmp{i}.mp4',f'{OUT}/s{i}.mp4')
if __name__=='__main__' and sys.argv[1]=='frames':
    os.makedirs(OUT,exist_ok=True); hang_photo(); J=[(k,i) for k in('a','a2','c','b') for i in range(math.ceil((SHOT[k][1]-SHOT[k][0])*CF-1e-6))]
    J=J[::6]+[j for n,j in enumerate(J) if n%6]
    with Pool(2) as p: p.map(camframe,J,chunksize=1)
if __name__=='__main__' and sys.argv[1]=='check':
    S=[float(x) for x in sys.argv[2:]]; sh=Image.new('RGB',(len(S)*360,640)); [sh.paste(frame(t).convert('RGB').resize((360,640),Image.LANCZOS),(i*360,0)) for i,t in enumerate(S)]; sh.save(f'{OUT}/sheet.png')
if __name__=='__main__' and sys.argv[1]=='full':
    if not os.path.exists(f'{OUT}/mb/0200.png'): interp()
    with Pool(2) as p: p.map(seg,range(6),chunksize=1)
    open(f'{OUT}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(6))); audio()
    subprocess.check_call(f'ffmpeg -y -loglevel error -f concat -i {OUT}/l.txt -i {OUT}/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart {NAME}',shell=True)
if __name__=='__main__' and sys.argv[1]=='thumb':
    import thumb
    im=room.look(load('a2',20),5,exp=3.7,noise=.014,jpg=75,wb=(.97,1,1.06),W=2160,H=3840); thumb.make(im,'IT|WORKED',None,sys.argv[2],accent=GRAPE,word_y=2330,box=(130,300,2030,3678))
