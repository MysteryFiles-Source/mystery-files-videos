import sys, os, math, subprocess, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1080,1920,30; OUT='out3'; NAME='Mystery_Files_Case_003.mp4'; END=41.4
FD='/usr/share/fonts/opentype/inter/Inter-'
@functools.lru_cache(None)
def F(w,s): return ImageFont.truetype(f'{FD}{w}.otf',int(s))
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def back(x): x=max(0,min(1,x)); c=1.4; return 1+(c+1)*(x-1)**3+c*(x-1)**2
BG=(16,14,24); THEM=(46,42,64); ME=(122,84,248); TXT=(244,241,252); DIM=(150,143,176); RED=(255,86,92); GRN=(92,220,150)
def wrap(t,f,w):
    rows=[]; cur=''
    for x in t.split():
        n=(cur+' '+x).strip()
        if f.getlength(n)>w: rows.append(cur); cur=x
        else: cur=n
    return rows+[cur]
def rr(size,r,fill,k=2):
    im=Image.new('RGBA',(int(size[0]*k),int(size[1]*k)),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle([0,0,size[0]*k-1,size[1]*k-1],r*k,fill=fill); return im
def grad(im,a,b):
    w,h=im.size; g=np.linspace(0,1,h)[:,None,None]; arr=(np.array(a)*(1-g)+np.array(b)*g).repeat(w,1).astype('uint8')
    o=Image.fromarray(arr,'RGB').convert('RGBA'); o.putalpha(im.getchannel('A')); return o
# ---------- drawn picture: the kitchen ----------
@functools.lru_cache(None)
def kitchen():
    w,h=1080,1920; im=Image.new('RGB',(w,h),(12,14,22)); d=ImageDraw.Draw(im)
    for y in range(h):
        t=y/h; d.line([(0,y),(w,y)],fill=(int(16+12*t),int(18+8*t),int(30+4*t)))
    for y in range(560,1130,95):
        for x in range(-60,w,190):
            o=95 if (y//95)%2 else 0; d.rectangle([x+o+3,y+3,x+o+187,y+92],fill=(27,29,42))
    for x in (30,790):
        d.rectangle([x,180,x+260,520],fill=(30,27,36)); d.rectangle([x+14,194,x+122,506],outline=(44,40,52),width=4); d.rectangle([x+138,194,x+246,506],outline=(44,40,52),width=4)
    # window
    win=Image.new('RGB',(430,470)); q=ImageDraw.Draw(win)
    for y in range(470): q.line([(0,y),(430,y)],fill=(int(24+20*y/470),int(38+30*y/470),int(70+34*y/470)))
    r=np.random.RandomState(3)
    for _ in range(26): x,y=r.randint(0,430),r.randint(0,470); q.rectangle([x,y,x+8,y+12],fill=(196,170,104) if r.rand()<.4 else (52,64,96))
    win=win.filter(ImageFilter.GaussianBlur(5)); q=ImageDraw.Draw(win)
    face=Image.new('L',(430,470),0); f=ImageDraw.Draw(face); f.ellipse([128,120,302,360],fill=165); face=face.filter(ImageFilter.GaussianBlur(9))
    win.paste((178,176,190),(0,0),face); f=ImageDraw.Draw(win)
    for x in (176,254): f.ellipse([x-17,206,x+17,240],fill=(8,8,14)); f.ellipse([x-3,217,x+4,224],fill=(235,235,245))
    f.arc([158,214,272,322],18,162,fill=(12,10,18),width=8); win=win.filter(ImageFilter.GaussianBlur(1.6))
    im.paste(win,(325,180)); d=ImageDraw.Draw(im); d.rectangle([317,172,763,658],outline=(58,52,60),width=14); d.line([(540,180),(540,250)],fill=(58,52,60),width=10)
    # counter, stove
    d.rectangle([0,1130,w,1180],fill=(66,56,58)); d.rectangle([0,1180,w,h],fill=(24,22,32))
    for x in range(20,w,265): d.rectangle([x,1210,x+245,1640],fill=(31,28,40)); d.rectangle([x+100,1235,x+145,1245],fill=(84,76,86))
    d.rectangle([690,1100,1010,1136],fill=(36,34,42))
    d.rounded_rectangle([735,955,965,1104],18,fill=(74,74,86)); d.rectangle([720,945,980,965],fill=(98,98,112)); d.rectangle([965,990,1050,1008],fill=(50,48,56))
    for i in range(9): d.polygon([(752+i*24,1106),(764+i*24,1072),(776+i*24,1106)],fill=(70,130,255))
    glow=Image.new('RGB',(w,h),0); g=ImageDraw.Draw(glow); g.ellipse([560,820,1180,1420],fill=(150,78,30)); g.ellipse([700,1040,1000,1160],fill=(60,90,220)); glow=glow.filter(ImageFilter.GaussianBlur(120)); im=ImageChops.add(im,glow)
    st=Image.new('RGB',(w,h),0); g=ImageDraw.Draw(st)
    for i in range(16): g.ellipse([770+50*math.sin(i*.9)-20-i*3,920-i*38,880+50*math.sin(i*.9)+i*4,1000-i*38],fill=(max(0,62-i*4),)*3)
    im=ImageChops.add(im,st.filter(ImageFilter.GaussianBlur(28)))
    # figure from behind, hoodie
    m=Image.new('L',(w,h),0); g=ImageDraw.Draw(m)
    g.ellipse([395,640,645,930],fill=255); g.polygon([(330,960),(420,870),(620,870),(715,960),(750,1420),(290,1420)],fill=255); g.rounded_rectangle([285,935,755,1500],120,fill=255)
    g.line([(700,1010),(790,1120),(850,985)],fill=255,width=92,joint='curve'); g.ellipse([808,940,892,1024],fill=255); g.rectangle([350,1450,500,1920],fill=255); g.rectangle([540,1450,690,1920],fill=255)
    m=m.filter(ImageFilter.GaussianBlur(3)); body=Image.new('RGB',(w,h),(30,24,48));
    rim=ImageChops.subtract(m,ImageChops.offset(m.filter(ImageFilter.GaussianBlur(14)),-16,6)); body.paste((236,140,70),(0,0),rim.point(lambda v:min(255,int(v*1.5))))
    g=ImageDraw.Draw(body); g.arc([400,800,640,1000],10,170,fill=(20,16,34),width=12); g.line([(520,1000),(520,1440)],fill=(24,19,40),width=8)
    for y,wd in ((1130,150),(1165,110)): g.rounded_rectangle([520-wd//2,y,520+wd//2,y+18],6,fill=(92,78,140))
    im.paste(body,(0,0),m); d=ImageDraw.Draw(im); d.line([(850,985),(858,900)],fill=(120,84,56),width=14)
    v=np.linspace(-1,1,h)[:,None]**2*.55+np.linspace(-1,1,w)[None]**2*.45; a=np.asarray(im).astype(float)*(1-.72*v)[...,None]; a+=r.randn(h,w,1)*7
    return Image.fromarray(a.clip(0,255).astype('uint8'))
# ---------- chat ----------
COLS={'dex':(255,150,84),'jules':(80,200,214)}
@functools.lru_cache(None)
def avatar(n,s):
    k=3; im=Image.new('RGBA',(s*k,s*k),(0,0,0,0)); d=ImageDraw.Draw(im); d.ellipse([0,0,s*k-1,s*k-1],fill=COLS.get(n,(84,74,120)))
    if n=='kitchen':
        d.ellipse([s*k*.32,s*k*.2,s*k*.68,s*k*.6],fill=(22,18,34)); d.pieslice([s*k*.16,s*k*.52,s*k*.84,s*k*1.3],180,360,fill=(22,18,34))
    else: d.text((s*k/2,s*k/2),n[0].upper(),font=F('Bold',s*k*.5),fill=(24,18,32),anchor='mm')
    return im.resize((s,s),Image.LANCZOS)
@functools.lru_cache(None)
def bubble(who,text):
    k=2; f=F('Medium',56*k); rows=wrap(text,f,690*k); w=max(f.getlength(r) for r in rows)/k+76; h=len(rows)*70+50
    im=rr((w,h),46,(255,)*3+(255,)); im=grad(im,(146,96,255),(104,70,236)) if who=='me' else grad(im,(56,51,78),(46,42,64)); d=ImageDraw.Draw(im)
    if who=='me': d.rounded_rectangle([im.width-60,im.height-60,im.width-1,im.height-1],14,fill=(104,70,236))
    else: d.rounded_rectangle([0,im.height-60,60,im.height-1],14,fill=(46,42,64))
    for i,r in enumerate(rows): d.text((38*k,(25+i*70+35)*k),r,font=f,fill=TXT,anchor='lm')
    return im.resize((int(w),int(h)),Image.LANCZOS)
@functools.lru_cache(None)
def photo_b():
    p=kitchen().crop((90,420,1010,1300)).resize((620,594),Image.LANCZOS); m=rr((620,594),46,(255,)*4).resize((620,594),Image.LANCZOS).getchannel('A'); p=p.convert('RGBA'); p.putalpha(m); return p
@functools.lru_cache(None)
def poll(p):
    k=2; w,h=850,520; im=rr((w,h),46,(46,42,64,255)); d=ImageDraw.Draw(im); d.text((48*k,66*k),'who gets the room',font=F('Bold',54*k),fill=TXT,anchor='lm')
    for i,(n,v,tot) in enumerate((('you',0,2),('kitchen guy',2,2))):
        y=140+i*180; q=v/tot*p/20; d.text((48*k,(y+26)*k),n,font=F('SemiBold',48*k),fill=TXT,anchor='lm'); d.text(((w-48)*k,(y+26)*k),str(round(v*p/20)),font=F('Bold',48*k),fill=TXT,anchor='rm')
        d.rounded_rectangle([48*k,(y+68)*k,(w-48)*k,(y+104)*k],18*k,fill=(74,68,98))
        if q>.05: d.rounded_rectangle([48*k,(y+68)*k,(48+(w-96)*q)*k,(y+104)*k],18*k,fill=(255,150,84))
    return im.resize((w,h),Image.LANCZOS)
# (time, who, kind, content)
DM=[(.15,'dex','t','why are you cooking in the dark'),(2.1,'me','t','im at work'),(3.4,'dex','t','no youre not'),(4.7,'dex','t','im looking at you'),(6.3,'me','t','dex. i am AT WORK'),(7.8,'dex','p',None),
 (11.7,'me','t','THAT IS NOT ME'),(13.1,'dex','t','hes wearing your hoodie'),(19.0,'me','t','GET OUT OF THERE'),(20.4,'dex','t','wait'),(21.4,'dex','t','he did the dishes'),(23.0,'me','t','DEX'),(24.0,'dex','t','he paid rent'),(25.5,'me','t','HE PAID RENT??'),(27.0,'dex','t','for march too')]
GR=[(28.5,'dex','t','ok dont be mad'),(29.6,'dex','v',None),(32.4,'jules','t','sorry. he made pasta'),(34.0,'','s','kitchen guy joined the group'),(35.1,'','s','you were removed')]
def item(m,t):
    if m[2]=='t': return bubble('me' if m[1]=='me' else 'x',m[3])
    if m[2]=='p': return photo_b()
    if m[2]=='v': return poll(int(20*ease((t-m[0]-.5)/1.1)))
    f=F('SemiBold',46); w=int(f.getlength(m[3]))+70; im=Image.new('RGBA',(w,84),(0,0,0,0)); d=ImageDraw.Draw(im); red='removed' in m[3]
    d.rounded_rectangle([0,0,w-1,83],42,fill=(92,30,44,255) if red else (36,32,52,255)); d.text((w/2,42),m[3],font=f,fill=(255,170,174) if red else (190,182,216),anchor='mm'); return im
@functools.lru_cache(None)
def base():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]; g=np.exp(-((x-.85)**2*3+(y-.12)**2*5)); g2=np.exp(-((x-.05)**2*3+(y-.8)**2*5))
    a=np.stack([18+34*g+8*g2,15+16*g+10*g2,28+52*g+26*g2],-1)+np.random.RandomState(1).randn(H,W,1)*1.6; return Image.fromarray(a.clip(0,255).astype('uint8'))
@functools.lru_cache(None)
def header(n,sub,clock,av):
    im=Image.new('RGBA',(W,300),(0,0,0,0)); d=ImageDraw.Draw(im); d.rectangle([0,0,W,299],fill=(24,20,38,255)); d.line([(0,299),(W,299)],fill=(62,55,88,255),width=2)
    d.text((64,84),clock,font=F('SemiBold',42),fill=TXT,anchor='lm'); d.text((W-150,84),'9%',font=F('SemiBold',38),fill=(255,120,120),anchor='rm'); d.rounded_rectangle([W-136,66,W-72,102],10,outline=DIM,width=4); d.rounded_rectangle([W-129,73,W-120,95],3,fill=(255,100,100))
    d.line([(76,184),(56,206),(76,228)],fill=(170,140,255),width=8,joint='curve'); im.alpha_composite(avatar(av,104),(116,154)); d.text((246,184),n,font=F('Bold',52),fill=TXT,anchor='lm'); d.text((246,236),sub,font=F('Medium',36),fill=DIM,anchor='lm'); return im
def chat(L,t,hd,group=False):
    im=base().copy(); vis=[m for m in L if m[0]<=t]; nxt=next((m for m in L if m[0]>t),None); typing=nxt and nxt[1] not in('me','') and nxt[0]-t<.75 and t>.1
    def hgt(m): return item(m,t).height+(26 if m[2]!='s' else 40)
    tot=0; ys=[]
    for i,m in enumerate(vis):
        gap=0 if i and vis[i-1][1]==m[1] else 18; e=ease((t-m[0])/.22); ys.append(tot+gap*e); tot+=(gap+hgt(m))*e
    if typing: tot+=120*ease((.75-(nxt[0]-t))/.2)
    top=340; lim=1390; off=min(0,lim-top-tot)
    for m,y in zip(vis,ys):
        s=item(m,t); yy=top+off+y
        if yy>H or yy+s.height<200: continue
        p=(t-m[0])/.24; k=.72+.28*back(p)
        if p<1: s=s.resize((max(1,int(s.width*k)),max(1,int(s.height*k))),Image.BILINEAR)
        x=W-54-s.width if m[1]=='me' else (W-s.width)//2 if m[2]=='s' else (150 if group else 54)
        im.paste(s,(int(x),int(yy)),s)
        if group and m[2] in 'tv': a=avatar(m[1],78); im.paste(a,(48,int(yy+s.height-78)),a)
    if typing:
        y=int(top+off+tot-104); b=rr((150,88),44,(46,42,64,255),1); x=150 if group else 54; im.paste(b,(x,y),b); d=ImageDraw.Draw(im)
        for i in range(3): o=8*math.sin(t*11-i*.9); d.ellipse([x+36+i*30-9,y+44-o-9,x+36+i*30+9,y+44-o+9],fill=(176,168,206))
    im.paste(hd,(0,0),hd); return im
def big(im,s,y,size=78,fill=(255,255,255)):
    d=ImageDraw.Draw(im)
    for i,r in enumerate(s.split('|')): d.text((W/2,y+i*size*1.18),r,font=F('Black',size),fill=fill,anchor='mm',stroke_width=8,stroke_fill=(10,8,16))
def photo_full(t):
    z=1.0+.10*t/3.5+(1.15*ease((t-1.75)/.4) if t>1.75 else 0); cx=540; cy=960+(400-960)*(ease((t-1.75)/.4) if t>1.75 else 0)
    w,h=W/z,H/z; x=min(max(0,cx-w/2),W-w); y=min(max(0,cy-h/2),H-h); im=kitchen().resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
    if t<1.75: big(im,"who is that",1450,86)
    else: big(im,"check the|window",1330,96)
    return im
@functools.lru_cache(None)
def mapbase():
    im=Image.new('RGB',(W*1,H),(26,28,42)); d=ImageDraw.Draw(im); r=np.random.RandomState(8)
    for x in range(-200,W+300,150):
        for y in range(-200,H+200,130):
            c=int(r.randint(34,46)); d.polygon([(x+y*.12,y),(x+128+y*.12,y+8),(x+124+(y+108)*.12,y+112),(x-2+(y+108)*.12,y+104)],fill=(c,c+3,c+18))
    d.line([(-50,1330),(420,1020),(780,980),(1150,640)],fill=(62,62,92),width=42,joint='curve'); d.line([(180,-20),(420,1020),(560,1940)],fill=(54,54,82),width=30,joint='curve')
    d.line([(-20,560),(300,640),(700,470),(1100,420)],fill=(30,52,88),width=90,joint='curve'); d.polygon([(640,1090),(930,1040),(960,1290),(700,1330)],fill=(28,58,52)); return im
def mapscr(t):
    im=mapbase().copy(); d=ImageDraw.Draw(im,'RGBA')
    def pin(x,y,lab,sub,t0,col):
        if t<t0: return
        p=((t-t0)*.8)%1; d.ellipse([x-50-120*p,y-50-120*p,x+50+120*p,y+50+120*p],fill=col+(int(90*(1-p)),)); s=back((t-t0)/.3)
        d.ellipse([x-46*s,y-46*s,x+46*s,y+46*s],fill=(255,255,255)); d.ellipse([x-34*s,y-34*s,x+34*s,y+34*s],fill=col)
        if t-t0>.15:
            w=max(F('Bold',50).getlength(lab),F('Medium',38).getlength(sub))+70; d.rounded_rectangle([x-w/2,y-222,x+w/2,y-76],30,fill=(20,16,32,240)); d.text((x,y-178),lab,font=F('Bold',50),fill=(255,255,255),anchor='mm'); d.text((x,y-116),sub,font=F('Medium',38),fill=(200,194,224),anchor='mm')
    pin(740,800,'You','work, right now',.35,(122,84,248)); pin(400,1210,'You','home, right now',1.75,(255,86,92))
    big(im,'so i checked|my location',250,82)
    if t>2.3: big(im,'both of them',1450,86,(255,150,150))
    return im
@functools.lru_cache(None)
def wall():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]; g=np.exp(-((x-.5)**2*5+(y-.95)**2*4)); a=np.stack([12+70*g,10+34*g,24+60*g],-1)+np.random.RandomState(2).randn(H,W,1)*2; return Image.fromarray(a.clip(0,255).astype('uint8'))
@functools.lru_cache(None)
def card(a,b,kind):
    k=2; f=F('Medium',50*k); rows=wrap(b,f,700*k); h=112+len(rows)*64; im=rr((940,h),44,(52,46,72,236)); d=ImageDraw.Draw(im); c={'lock':(92,220,150),'unk':(255,150,84)}[kind]
    d.rounded_rectangle([34*k,34*k,130*k,130*k],26*k,fill=c)
    if kind=='lock': d.arc([62*k,50*k,102*k,96*k],180,360,fill=(20,16,30),width=9*k); d.rounded_rectangle([54*k,76*k,110*k,114*k],8*k,fill=(20,16,30))
    else: d.text((82*k,82*k),'?',font=F('Black',64*k),fill=(20,16,30),anchor='mm')
    d.text((164*k,54*k),a,font=F('Bold',44*k),fill=(208,200,232),anchor='lm'); d.text((904*k,54*k),'now',font=F('Medium',36*k),fill=DIM,anchor='rm')
    for i,r in enumerate(rows): d.text((164*k,(114+i*64)*k),r,font=f,fill=TXT,anchor='lm')
    return im.resize((940,h),Image.LANCZOS)
CARDS=[(.7,'Front door','Locked by You','lock'),(2.0,'Unknown number','first time?','unk'),(3.3,'Unknown number','he got me in 4B','unk'),(4.6,'Unknown number','you like pasta?','unk')]
def lock(t):
    im=wall().copy(); d=ImageDraw.Draw(im); d.text((W/2,300),'1:58',font=F('SemiBold',220),fill=(236,230,250),anchor='mm'); d.text((W/2,450),'Tuesday',font=F('Medium',50),fill=(180,172,208),anchor='mm')
    y=570
    for t0,a,b,k in CARDS:
        if t>=t0: e=ease((t-t0)/.3); c=card(a,b,k); im.paste(c,(70,int(y+60*(1-e))),c.point(lambda v:v) if e>=1 else Image.eval(c.getchannel('A'),lambda v:int(v*e))); y+=c.height+24
    return im
def frame(t):
    if t<9.0 or 11.5<=t<14.7 or 18.8<=t<28.3:
        im=chat(DM,t,header('dex (roommate)','typing in all lowercase','1:47' if t<9 else '1:49' if t<18 else '1:52','dex'))
        if .25<t<3.2: big(im,'my roommate|texted me at 1:47',1210,84)
        for m in DM:
            if m[3] and m[3].isupper() and 0<=t-m[0]<.35: q=1-(t-m[0])/.35; z=1+.035*q; dx=9*math.sin(t*95)*q; w,h=W/z,H/z; im=im.resize((W,H),Image.BILINEAR,box=((W-w)/2+dx*.5,(H-h)/2,(W+w)/2+dx*.5,(H+h)/2))
        if 8.55<t<9.0: z=1+1.1*((t-8.55)/.45)**2; w,h=W/z,H/z; x=max(0,364-w/2); y=min(max(0,1080-h/2),H-h); im=im.resize((W,H),Image.BILINEAR,box=(x,y,x+w,y+h))
        return im
    if t<11.5: return photo_full(t-9.0)
    if t<18.8: return mapscr(t-14.7)
    if t<36.2: return chat(GR,t,header('apartment 6','dex, jules, you' if t<34 else 'dex, jules, kitchen guy' if t>=35.1 else 'dex, jules, you, kitchen guy','1:56','jules' if t<34 else 'kitchen'),True)
    im=lock(t-36.2)
    if t>END-.25: im=Image.blend(im,Image.new('RGB',(W,H),BG),(t-END+.25)/.25*.8)
    return im
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter
    sr=44100; n=int(END*sr); a=np.zeros(n); r=np.random.RandomState(5); q=lambda d:np.arange(int(d*sr))/sr
    def add(x,t,g):
        i=int(t*sr); x=x[:max(0,n-i)]; a[i:i+len(x)]+=x*g
    lp=lambda x,f:lfilter(*butter(2,f/22050),x)
    def pluck(f,d=.9): x=q(d); return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x)*np.exp(-x*6)+.12*np.sin(6*np.pi*f*x)*np.exp(-x*9))*np.exp(-x*4.2)*np.minimum(1,x*400)
    def kick(): x=q(.35); return np.sin(2*np.pi*(44*x+5*(1-np.exp(-x*28))))*np.exp(-x*9)
    def pop(f): x=q(.13); return np.sin(2*np.pi*(f*x+f*2.2*x*x))*np.exp(-x*26)*np.minimum(1,x*900)
    def hit(): x=q(2.2); return np.tanh(3*np.sin(2*np.pi*(38*x+6*(1-np.exp(-x*9)))))*np.exp(-x*1.9)+lp(r.randn(len(x)),900)*np.exp(-x*5)*1.2
    def rise(d): x=q(d); return lp(r.randn(len(x)),2600)*(x/d)**3
    b=60/96; seq=[220,261.6,329.6,261.6,207.7,261.6,329.6,311.1]; j=0; quiet=[(8.6,11.5),(35.1,38.0)]
    while j*b/2<END:
        t=j*b/2
        if not any(u<=t<v for u,v in quiet):
            hot=18.8<=t<35.1
            if j%2==0 or hot: add(pluck(seq[(j//(1 if hot else 2))%8]),t,.10)
            if j%16==0: x=q(b*8); add(np.sin(2*np.pi*(55 if j%32 else 51.9)*x)*np.minimum(1,x*3)*np.minimum(1,(x[-1]-x)*3),t,.13)
            if t>4.7 and j%8 in((0,3,6) if hot else (0,)): add(kick(),t,.5)
            if hot and j%4==2: add(lfilter(*butter(2,.3,'high'),r.randn(3000))*np.exp(-np.arange(3000)/500),t,.09)
        j+=1
    for m in DM+GR:
        if m[1]=='me': add(pop(420),m[0],.32); [add(r.randn(260)*np.exp(-np.arange(260)/45),m[0]-.55+k*.085+.02*r.rand(),.07) for k in range(6) if m[0]>.6]
        elif m[2]=='s': add(pluck(146.8,.6),m[0],.3)
        else: add(pop(760),m[0],.26); add(pop(1140),m[0]+.07,.2)
    add(rise(1.0),8.0,.5); add(hit(),9.0,.42); add(rise(.5),10.25,.4); add(hit(),10.75,.6); x=q(1.0); add((np.sin(2*np.pi*932*x)+np.sin(2*np.pi*988*x)+np.sin(2*np.pi*1047*x))*np.exp(-x*3.2),10.75,.10)
    add(pluck(523),15.05,.25); add(hit(),16.45,.4); add(hit(),35.1,.35)
    for t0,*_ in CARDS: x=q(.25); add(sum(np.sin(2*np.pi*f*x) for f in(82,123))*(np.sin(2*np.pi*24*x)>0)*np.exp(-x*5),36.2+t0,.22); add(pluck(660,.5),36.2+t0,.16)
    a=np.tanh(a*1.5); a[-4000:]*=np.linspace(1,0,4000); a*=.89/np.abs(a).max(); wf.write(f'{OUT}/a.wav',sr,(a*32767).astype('int16'))
CUT=[0,9.0,14.7,18.8,28.3,36.2,END]
def render(i):
    a,b=round(CUT[i]*FPS),round(CUT[i+1]*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'{OUT}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(f/FPS+1e-4).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'{OUT}/tmp{i}.mp4',f'{OUT}/s{i}.mp4')
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if sys.argv[1]=='check':
        T=[1.5,5.5,8.4,10.4,11.4,14.3,15.8,18.3,22.6,27.9,31.6,35.8,38.4,41.1]; sh=Image.new('RGB',(7*300,2*533))
        for i,t in enumerate(T): sh.paste(frame(t).convert('RGB').resize((300,533),Image.LANCZOS),(i%7*300,i//7*533))
        sh.save(f'{OUT}/sheet.png')
    else:
        with Pool(2) as p: p.map(render,range(6),chunksize=1)
        open(f'{OUT}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(6))); audio()
        subprocess.check_call(f'ffmpeg -y -loglevel error -f concat -i {OUT}/l.txt -i {OUT}/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart {NAME}',shell=True)
