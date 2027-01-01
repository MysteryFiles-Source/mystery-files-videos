"""Python side of room.c: build people from a few joints, call the renderer, give the picture a camera look."""
from scipy.ndimage import gaussian_filter
import numpy as np, ctypes, os, io, subprocess
from PIL import Image, ImageDraw, ImageFilter
from cam import F
HERE=os.path.dirname(os.path.abspath(__file__)); SO=os.environ.get('ROOMSO','/tmp/room.so')
if not os.path.exists(SO) or os.path.getmtime(SO)<os.path.getmtime(f'{HERE}/room.c'): subprocess.check_call(f'$(command -v clang || echo gcc) -w -Ofast -march=native -shared -fPIC {HERE}/room.c -o {SO}.{os.getpid()} -lm && mv {SO}.{os.getpid()} {SO}',shell=True)
L=ctypes.CDLL(SO); NF=112; fp=lambda a: np.ascontiguousarray(a,np.float32).ctypes.data_as(ctypes.POINTER(ctypes.c_float))
v=lambda *a: np.array(a,float); un=lambda a: a/(np.linalg.norm(a)+1e-9); cr=np.cross; UP=v(0,1,0)
def ik(a,b,l1,l2,pole):
    """middle joint of a two-bone limb from a to b, bending toward pole. returns (joint, reachable end)"""
    d=b-a; r=np.linalg.norm(d); m=(l1+l2)*.999
    if r>m: b=a+d/r*m; r=m
    d=un(b-a); x=(l1*l1-l2*l2+r*r)/(2*r); h=np.sqrt(max(0,l1*l1-x*x)); p=pole-d*(pole@d); return a+d*x+un(p)*h,b
def frame_of(f,up=UP): f=un(f); r=un(cr(up,f)); return r,cr(f,r),f
def fig(pel,che,nec,hea,face,hand_l,hand_r,foot_l,foot_r,fwd,hfwd=None,hup=UP,sw=.19,hw=.1,arm=(.29,.27),leg=(.43,.43),elp=None,knp=None,fd=None,fn=None,hl=.18,foot=.17,toes=None,th=1,hs=1,ar=1,lr=1,hair=1,skirt=0,smile=0,fl=1,cw=1,collar=0,curl=.5,top=(.3,.05,.06),bot=(.3,.25,.17),skin=(.5,.34,.26),hcol=(.03,.022,.018),shoe=(.5,.5,.48),shd=0.,hem=0):
    """fwd = chest direction. hands = wrist points. elp/knp = (left,right) pole vectors. fd/fn = finger direction and palm direction (left,right)"""
    ty=un(nec-che); r=un(cr(ty,fwd)); hf=un(hfwd if hfwd is not None else fwd); hr=un(cr(UP,hf)); S=nec-ty*(.045*th+shd); sl,sr=S-r*sw,S+r*sw; pl,pr=pel-hr*hw,pel+hr*hw
    elp=elp or (-r-.6*fwd,r-.6*fwd); knp=knp or (hf,hf); el,wl=ik(sl,hand_l,*arm,elp[0]); er,wr=ik(sr,hand_r,*arm,elp[1]); kl,al=ik(pl,foot_l,*leg,knp[0]); kn,a2=ik(pr,foot_r,*leg,knp[1])
    fd=fd or (un(wl-el),un(wr-er)); fn=fn or (r,-r); toes=toes or (hf,hf); hx,hy,hz=frame_of(face,hup)
    j=[pel,che,nec,hea,sl,sr,el,er,wl,wr,pl,pr,kl,kn,al,a2,al+un(toes[0])*foot-v(0,.03,0),a2+un(toes[1])*foot-v(0,.03,0),wl+un(fd[0])*hl,wr+un(fd[1])*hl,un(fn[0]),un(fn[1])]
    return np.concatenate([np.ravel(j),hx,hy,hz,[th,hs,ar,lr,hair,skirt,smile,fl,cw,collar],top,bot,skin,hcol,shoe,[1,curl,hem],np.zeros(9)]).astype(np.float32)
def camera(pos,at,f,fish=.12,lens=0,focus=2,roll=0):
    r,u,w=frame_of(v(*at)-v(*pos)); c,s=np.cos(roll),np.sin(roll); r,u=r*c+u*s,u*c-r*s; return np.concatenate([pos,r,u,w,[f,fish,lens,focus]]).astype(np.float32)
def rot(rx=0,ry=0,rz=0):
    c,s=np.cos,np.sin; X=np.array([[1,0,0],[0,c(rx),-s(rx)],[0,s(rx),c(rx)]]); Y=np.array([[c(ry),0,s(ry)],[0,1,0],[-s(ry),0,c(ry)]]); Z=np.array([[c(rz),-s(rz),0],[s(rz),c(rz),0],[0,0,1]]); return Y@X@Z
def scene(table=(.1,0,3.3),trot=(0,0,0),bowl=(.02,.765,3.25),pend=(.1,1.72,3.3),ptop=(.1,3.3),grape=None,gsize=1,chair=(-.95,2.75),chrot=-2.2,ch2=(1.05,3.95),glass=(.42,.765,3.12),studio=0):
    s=np.zeros(64,np.float32); s[0]=studio; s[1:4]=table; s[4:13]=rot(*trot).T.ravel(); s[13:16]=bowl; s[16:19]=pend; s[31],s[32]=ptop
    if grape is not None: s[19]=gsize; s[20:23]=grape
    s[23],s[24]=chair; s[26]=chrot; s[33],s[34]=ch2
    if glass is not None: s[27]=1; s[28:31]=glass
    return s
WARM=np.array([1.,.72,.44]); COOL=np.array([.8,.95,1.1])
TEX=np.full((4,4,3),.4,np.float32)
def render(C,s0,figs0,lights,amb=(.004,.004,.005),w=540,h=960,spp=12,seed=1,s1=None,figs1=None):
    s1=s0 if s1 is None else s1; figs1=figs1 or figs0; out=np.zeros((h,w,3),np.float32); f0=np.concatenate(figs0) if figs0 else np.zeros(NF,np.float32); f1=np.concatenate(figs1) if figs1 else f0; li=np.array([np.concatenate([p,[r],c]) for p,r,c in lights],np.float32); am=np.array(amb,np.float32); T=TEX.astype(np.float32)
    L.render(out.ctypes.data_as(ctypes.POINTER(ctypes.c_float)),w,h,spp,int(seed),fp(C),fp(s0),fp(s1),fp(f0),fp(f1),len(figs0),fp(li),len(li),fp(am),fp(T),T.shape[1],T.shape[0],0,h); return out
def tone(x): x=np.maximum(x,0); return (x*(2.51*x+.03)/(x*(2.43*x+.59)+.14)).clip(0,1)**(1/2.2)
def look(img,seed,exp=1.,wb=(1,1,1),sat=.85,noise=.03,jpg=42,bloom=.5,soft=.6,vig=.5,sharp=90,glitch=0.,W=1080,H=1920,box=None):
    """linear light -> small-sensor video frame"""
    r=np.random.RandomState(seed); h,w=img.shape[:2]; x=img*exp*np.array(wb); b=gaussian_filter(np.minimum(np.maximum(x-.9,0),5),(w/40,w/40,0)); x=x+b*bloom
    yy,xx=np.mgrid[0:h,0:w]; x=x*np.clip(1-vig*(((xx/w-.5)*1.3)**2+((yy/h-.5)*1.5)**2),.1,1)[...,None]; x=tone(x); l=x@np.array([.3,.59,.11]); x=l[...,None]+(x-l[...,None])*sat
    n=r.randn(h,w,1)*noise+np.stack([np.asarray(Image.fromarray(r.randn(h//3+1,w//3+1).astype(np.float32)).resize((w,h),Image.BICUBIC)) for _ in range(3)],-1)*noise*.55; x=x+n*(.35+1.0*np.exp(-l*3.2))[...,None]+.006*r.randn(h,1,1)
    g=Image.fromarray((x.clip(0,1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(soft)).filter(ImageFilter.UnsharpMask(2,sharp,1)); o=io.BytesIO(); g.save(o,'JPEG',quality=jpg); g=Image.open(o).convert('RGB')
    if glitch>0:
        a=np.asarray(g).copy()
        for _ in range(int(10*glitch)): y=r.randint(0,h-30); k=r.randint(5,34); a[y:y+k]=np.roll(a[y:y+k],r.randint(-50,50),1)
        g=Image.fromarray(a)
    return g.resize((W,H),Image.BICUBIC,box=box)
