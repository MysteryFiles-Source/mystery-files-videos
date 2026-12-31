"""Realistic night-vision camera footage: a small 3D renderer (signed distance fields) plus a security-camera look.
render(scene, cam, t) -> grey float image. look(img, ...) -> finished 1080x1920 RGB frame with noise, bloom, blocks and overlay."""
import numpy as np, functools
from PIL import Image, ImageDraw, ImageFont, ImageFilter
RW,RH=432,768
F=lambda w,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',int(s))
A=lambda *v: np.array(v,np.float32)
ln=lambda v: np.sqrt((v*v).sum(-1))
def sphere(p,c,r): return ln(p-A(*c))-r
def ell(p,c,r): q=(p-A(*c))/A(*r); k=ln(q); return (k-1)*min(r)
def box(p,c,b,r=.02): q=np.abs(p-A(*c))-A(*b)+r; return ln(np.maximum(q,0))+np.minimum(q.max(-1),0)-r
def cap(p,a,b,r1,r2=None):
    a,b=A(*a),A(*b); r2=r1 if r2 is None else r2; ba=b-a; h=np.clip(((p-a)@ba)/(ba@ba),0,1); return ln(p-a-h[...,None]*ba)-(r1+(r2-r1)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def noise(p,s,seed=0):
    q=p*s; i=np.floor(q).astype(np.int64); f=q-i; f=f*f*(3-2*f); o=0
    for dx in(0,1):
        for dy in(0,1):
            for dz in(0,1):
                n=(i[...,0]+dx)*374761393+(i[...,1]+dy)*668265263+(i[...,2]+dz)*2147483647+seed*1274126177; n=(n^(n>>13))*1274126177; v=((n^(n>>16))&1023)/1023.
                o=o+v*(f[...,0] if dx else 1-f[...,0])*(f[...,1] if dy else 1-f[...,1])*(f[...,2] if dz else 1-f[...,2])
    return o.astype(np.float32)
def person(p,x,z,h=1.0,lean=0.,turn=0.,arms='down',bag=False):
    """hooded adult standing at x,z facing -z. returns (cloth, dark face, bag, eyes centre list)"""
    q=(p-A(x,0,z)); c,s=np.cos(turn),np.sin(turn); q=np.stack([q[...,0]*c+q[...,2]*s,q[...,1],-q[...,0]*s+q[...,2]*c],-1)/h
    q=q+np.stack([lean*.12*q[...,1],0*q[...,1],lean*.05*q[...,1]],-1)
    d=smin(ell(q,(0,1.2,0),(.215,.34,.15)),ell(q,(0,.96,.0),(.19,.2,.145)),.12)
    d=smin(d,cap(q,(-.17,1.42,0),(.17,1.42,0),.085),.09)
    for k in(-1,1):
        d=smin(d,cap(q,(k*.095,.9,0),(k*.115,.48,.01),.098,.075),.05); d=np.minimum(d,cap(q,(k*.115,.48,.01),(k*.12,.07,.03),.077,.058)); d=np.minimum(d,ell(q,(k*.125,.045,-.05),(.058,.05,.14)))
        if arms=='down': e,w=(k*.29,1.13,.02),(k*.285,.84,-.05)
        else: e,w=(k*.31,1.2,-.05),(k*.2,1.3,-.3)
        d=smin(d,cap(q,(k*.225,1.4,0),e,.072,.06),.05); d=smin(d,cap(q,e,w,.06,.048),.03); d=np.minimum(d,ell(q,(w[0],w[1]-.06,w[2]),(.038,.07,.045)))
    fold=.006*np.sin(q[...,1]*46+7*np.sin(q[...,0]*13)+q[...,2]*18); d=d+fold*(q[...,1]<1.5)*(q[...,1]>.75)
    hood=ell(q,(0,1.655,.015),(.135,.17,.15)); hood=smin(hood,cap(q,(0,1.47,.03),(0,1.55,.03),.1),.07); face=ell(q,(0,1.645,-.095),(.088,.125,.09)); hood=np.maximum(hood,-face)
    d=smin(d,hood,.03); f=ell(q,(0,1.64,-.035),(.082,.115,.08)); b=np.full(d.shape,9.,np.float32)
    if bag:
        b=box(q,(.47,.36,-.06),(.2,.29,.115),.05); b=np.minimum(b,box(q,(.47,.36,-.06),(.205,.02,.12),.005)); b=np.minimum(b,cap(q,(.4,.64,-.06),(.4,.78,-.06),.011)); b=np.minimum(b,cap(q,(.54,.64,-.06),(.54,.78,-.06),.011)); b=np.minimum(b,cap(q,(.39,.78,-.06),(.55,.78,-.06),.016))
        d=np.minimum(d,cap(q,(.285,.84,-.05),(.4,.78,-.06),.036))
    return d*h,f*h,b*h
def eyes(x,z,h=1.0,lean=0.):
    y=1.67*h; return [A(x-lean*.12*1.67*h+k*.034*h,y,z-.115*h) for k in(-1,1)]
def rays(cam):
    v,u=np.mgrid[0:RH,0:RW].astype(np.float32); u=(u-RW/2)/(RH/2); v=-(v-RH/2)/(RH/2); r2=u*u+v*v; k=1+cam.get('fish',.35)*r2; f=cam['f']
    d=np.stack([u*k,v*k,np.full_like(u,f)],-1); d/=ln(d)[...,None]; p,y=cam['pitch'],cam.get('yaw',0.); c,s=np.cos(p),np.sin(p)
    d=np.stack([d[...,0],d[...,1]*c-d[...,2]*s,d[...,1]*s+d[...,2]*c],-1); c,s=np.cos(y),np.sin(y); return np.stack([d[...,0]*c+d[...,2]*s,d[...,1],-d[...,0]*s+d[...,2]*c],-1),(u,v)
def march(sc,o,d,far,steps=90):
    t=np.full(len(d),.15,np.float32); live=np.arange(len(d))
    for _ in range(steps):
        e=sc(o+d[live]*t[live,None])[0]; t[live]+=e*.92; live=live[(e>.0012*t[live])&(t[live]<far)]
        if not len(live): break
    return t
def render(sc,cam,far=16.,power=9.,lights=()):
    """sc(p)->(distance, albedo or None). camera light at the lens, like real infrared, plus optional (pos, strength) lights"""
    D,_=rays(cam); d=D.reshape(-1,3); o=A(*cam['pos']); t=march(sc,o,d,far); hit=t<far; img=np.full(len(d),.012,np.float32); p=o+d[hit]*t[hit,None]
    e=.002; n=np.stack([sc(p+A(*v))[0]-sc(p-A(*v))[0] for v in((e,0,0),(0,e,0),(0,0,e))],-1); n/=ln(n)[...,None]+1e-6; al=sc(p,True)[1]
    dh=d[hit]; th=t[hit]; nd=np.clip(-(n*dh).sum(-1),0,1); occ=np.ones(len(p),np.float32)
    for s in(.04,.12,.3): occ-=np.clip(s-sc(p+n*s)[0],0,s)*(.9 if s>.1 else 1.6)
    l=power*(.12+.88*nd)/(1.2+th*th); spec=np.clip(2*nd*nd-1,0,1)**24*.25; c=al*l+spec*l*al*.5
    for lp,st in lights:
        v=A(*lp)-p; r=ln(v); c+=al*st*np.clip((n*v).sum(-1)/(r+1e-6),0,1)/(.05+r*r)
    img[hit]=c*np.clip(occ,.12,1); return img.reshape(RH,RW),t.reshape(RH,RW)
def project(cam,pt):
    D,_=rays(cam); v=pt-A(*cam['pos']); r=ln(v); a=(D*(v/r)).sum(-1); i=int(a.argmax()); return i%RW,i//RW,r
def shine(img,depth,cam,pts,amount):
    """eye reflections, the way real eyes look in infrared"""
    yy,xx=np.mgrid[0:RH,0:RW]
    for p in pts:
        x,y,r=project(cam,p); s=max(1.0,3.0/r); img=img+amount*np.exp(-((xx-x)**2+(yy-y)**2)/(2*s*s))*1.6+amount*.12*np.exp(-((xx-x)**2+(yy-y)**2)/(2*(s*5)**2))
    return img
def look(img,seed,label,clock,tint=(.93,1.0,.97),gain=1.0,noise_a=.05,glitch=0.,rec=True):
    r=np.random.RandomState(seed); x=1-np.exp(-img*1.7*gain); yy,xx=np.mgrid[0:RH,0:RW]; vg=1-.55*(((xx/RW-.5)*1.7)**2+((yy/RH-.5)*1.6)**2); x=x*np.clip(vg,.1,1)
    x=x+r.randn(RH,RW)*noise_a*(.5+.8*(1-x))+.02*r.randn(RH,1); g=Image.fromarray((x.clip(0,1)*255).astype('uint8'))
    bl=np.asarray(g.point(lambda v:max(0,v-150)).filter(ImageFilter.GaussianBlur(9))).astype(float); x=np.asarray(g.filter(ImageFilter.GaussianBlur(.55))).astype(float)+bl*.9
    import io; b=io.BytesIO(); Image.fromarray(x.clip(0,255).astype('uint8')).save(b,'JPEG',quality=34); x=np.asarray(Image.open(b)).astype(float)
    if glitch>0:
        for _ in range(int(9*glitch)): y=r.randint(0,RH-20); h=r.randint(4,26); x[y:y+h]=np.roll(x[y:y+h],r.randint(-40,40),1)
    im=Image.fromarray(np.stack([x*k for k in tint],-1).clip(0,255).astype('uint8')).resize((1080,1920),Image.BICUBIC).filter(ImageFilter.UnsharpMask(3,70,2)); d=ImageDraw.Draw(im)
    if rec:
        d.rounded_rectangle([54,150,212,212],14,fill=(214,48,48)); d.text((133,181),'LIVE',font=F('Bold',38),fill=(255,255,255),anchor='mm'); d.text((236,181),label,font=F('SemiBold',42),fill=(240,244,242),anchor='lm',stroke_width=3,stroke_fill=(0,0,0)); d.text((1026,181),clock,font=F('Medium',40),fill=(240,244,242),anchor='rm',stroke_width=3,stroke_fill=(0,0,0))
    return im
