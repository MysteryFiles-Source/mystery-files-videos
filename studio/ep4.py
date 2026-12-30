"""Case 004: the year-in-review that was not hers. Run: ep4.py check | full | thumb"""
import sys, os, math, subprocess, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1080,1920,30; OUT='out4'; NAME='case-004.mp4'; END=44.8
FD='/usr/share/fonts/opentype/inter/Inter-'
@functools.lru_cache(None)
def F(w,s): return ImageFont.truetype(f'{FD}{w}.otf',int(s))
@functools.lru_cache(None)
def S(s): return ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSerifCJK-Black.ttc',int(s))
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def io(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def back(x): x=max(0,min(1,x)); c=1.4; return 1+(c+1)*(x-1)**3+c*(x-1)**2
CREAM=(250,240,220); INK=(34,24,30); TOM=(196,58,42); TEAL=(14,84,84); NAVY=(20,30,54); MUS=(240,180,64); PALE=(196,214,208)
def wrap(t,f,w):
    rows=[]; cur=''
    for x in t.split():
        n=(cur+' '+x).strip()
        if f.getlength(n)>w: rows.append(cur); cur=x
        else: cur=n
    return rows+[cur]
def rr(size,r,fill,k=2):
    im=Image.new('RGBA',(int(size[0]*k),int(size[1]*k)),(0,0,0,0)); ImageDraw.Draw(im).rounded_rectangle([0,0,size[0]*k-1,size[1]*k-1],r*k,fill=fill); return im
# ---------- drawn picture: bedroom at 3:12 ----------
def curve(p,n=60):
    # smooth curve through 4 bezier control points
    t=np.linspace(0,1,n)[:,None]; p=np.array(p,float); return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
def blanket_top(x):
    # contour of the body under the blanket
    a=np.interp(x,[350,420,520,640,760,880,950],[1262,1200,1192,1172,1212,1250,1262]); return a
@functools.lru_cache(None)
def bedroom(eyes=True):
    k=2; w,h=W*k,H*k; P=lambda pts:[(x*k,y*k) for x,y in pts]; R=lambda *b:[v*k for v in b]
    im=Image.new('RGB',(w,h)); d=ImageDraw.Draw(im); rng=np.random.RandomState(7)
    blur=lambda m,r:m.filter(ImageFilter.GaussianBlur(r*k))
    # walls, ceiling, floor
    d.rectangle([0,0,w,h],fill=(30,46,62)); d.polygon(P([(0,0),(1080,0),(970,430),(110,430)]),fill=(24,34,48)); d.polygon(P([(0,0),(110,430),(110,1300),(0,1420)]),fill=(20,32,46)); d.polygon(P([(1080,0),(970,430),(970,1300),(1080,1420)]),fill=(24,38,52))
    for x in range(140,970,46): d.line(P([(x,436),(x,1300)]),fill=(34,51,68),width=5*k)
    d.line(P([(0,0),(110,430),(970,430),(1080,0)]),fill=(46,62,78),width=6*k,joint='curve')
    d.polygon(P([(110,1300),(970,1300),(1080,1420),(1080,1920),(0,1920),(0,1420)]),fill=(34,28,34))
    for i in range(-9,20): d.line(P([(540+(i-5)*70,1300),(540+(i-5)*190,1920)]),fill=(26,21,28),width=3*k)
    d.polygon(P([(110,1282),(970,1282),(970,1302),(110,1302)]),fill=(44,58,72))
    # window with moon and snow roofs
    win=Image.new('RGB',(250*k,340*k)); q=ImageDraw.Draw(win)
    for y in range(340*k): t=y/(340*k); q.line([(0,y),(250*k,y)],fill=(int(34+50*t),int(62+66*t),int(98+62*t)))
    g=Image.new('RGB',win.size); gd=ImageDraw.Draw(g); gd.ellipse(R(120,40,210,130),fill=(120,130,130)); win=ImageChops.add(win,blur(g,24)); q=ImageDraw.Draw(win); q.ellipse(R(136,56,194,114),fill=(238,240,226))
    for x,y in ((20,40),(60,90),(90,30),(40,150),(220,170),(230,30)): q.ellipse(R(x,y,x+3,y+3),fill=(220,230,240))
    q.polygon([(v[0]*k,v[1]*k) for v in [(0,270),(60,225),(125,270),(125,340),(0,340)]],fill=(24,38,56)); q.polygon([(v[0]*k,v[1]*k) for v in [(110,290),(190,240),(250,280),(250,340),(110,340)]],fill=(18,30,46)); q.rectangle(R(180,290,196,308),fill=(236,190,96))
    im.paste(win,(165*k,540*k)); d=ImageDraw.Draw(im); d.rectangle(R(157,532,423,888),outline=(82,92,100),width=11*k); d.line(P([(290,540),(290,884)]),fill=(82,92,100),width=8*k); d.line(P([(162,700),(418,700)]),fill=(82,92,100),width=8*k); d.rectangle(R(146,884,434,904),fill=(94,104,110))
    for x0,x1,s in ((112,180,1),(400,470,-1)):
        for i in range(5): u=x0+(x1-x0)*i/5; d.polygon(P([(u,500),(u+16,500),(u+16+s*3,1080),(u-2+s*3,1080)]),fill=(74-i%2*16,42-i%2*10,48-i%2*8))
    d.line(P([(100,500),(486,500)]),fill=(120,96,70),width=9*k)
    # pictures on the wall
    for a,b,c,e,col in ((600,560,730,720,(120,62,48)),(760,520,900,640,(66,92,86)),(770,670,880,810,(150,112,52))):
        d.rectangle(R(a+8,b+10,c+8,e+10),fill=(18,28,40)); d.rectangle(R(a,b,c,e),fill=(100,92,84)); d.rectangle(R(a+10,b+10,c-10,e-10),fill=tuple(v//2 for v in col)); d.ellipse(R((a+c)/2-24,(b+e)/2-24,(a+c)/2+24,(b+e)/2+24),fill=col)
    # hatch
    d.polygon(P([(424,104),(776,104),(752,346),(448,346)]),fill=(78,88,94)); d.polygon(P([(444,122),(756,122),(734,328),(466,328)]),fill=(5,6,10))
    d.polygon(P([(448,346),(752,346),(742,448),(458,448)]),fill=(60,70,78)); d.polygon(P([(474,362),(726,362),(719,432),(481,432)]),fill=(48,57,66)); d.line(P([(600,448),(600,520)]),fill=(110,104,92),width=3*k); d.ellipse(R(593,518,607,534),fill=(170,150,110))
    hd=Image.new('L',(w,h),0); q=ImageDraw.Draw(hd); q.ellipse(R(520,130,680,330),fill=62); q.polygon(P([(480,328),(520,270),(680,270),(720,328)]),fill=52); hd=blur(hd,9); im.paste((150,164,164),(0,0),hd); d=ImageDraw.Draw(im); d.polygon(P([(448,330),(752,330),(752,346),(448,346)]),fill=(88,98,104))
    # headboard and bed
    sh=Image.new('L',(w,h),0); ImageDraw.Draw(sh).ellipse(R(100,1500,1020,1690),fill=210); im.paste((10,9,14),(0,0),blur(sh,26)); d=ImageDraw.Draw(im)
    d.rounded_rectangle(R(168,1040,226,1590),24*k,fill=(92,56,42)); d.rounded_rectangle(R(178,1050,196,1580),9*k,fill=(118,74,54))
    d.rounded_rectangle(R(940,1200,984,1590),18*k,fill=(84,50,38)); d.rectangle(R(210,1440,950,1520),fill=(74,44,36)); d.rounded_rectangle(R(206,1300,950,1450),30*k,fill=(168,172,170))
    pil=Image.new('L',(w,h),0); ImageDraw.Draw(pil).rounded_rectangle(R(214,1222,430,1322),46*k,fill=255); pil=blur(pil,4); im.paste((196,202,200),(0,0),pil); d=ImageDraw.Draw(im); d.arc(R(230,1250,420,1330),20,160,fill=(160,168,170),width=4*k)
    # sleeper: hair, face, closed eyes
    hair=Image.new('L',(w,h),0); q=ImageDraw.Draw(hair); q.ellipse(R(246,1150,376,1290),fill=255); q.ellipse(R(222,1200,300,1296),fill=255); q.ellipse(R(222,1146,282,1204),fill=255); im.paste((44,26,28),(0,0),blur(hair,1.5)); d=ImageDraw.Draw(im)
    for i in range(6): d.arc(R(250+i*7,1156+i*5,372,1290),190,300,fill=(66,42,42),width=2*k)
    fc=Image.new('L',(w,h),0); q=ImageDraw.Draw(fc); q.ellipse(R(286,1172,386,1284),fill=255); q.ellipse(R(362,1212,394,1238),fill=255); im.paste((186,142,122),(0,0),blur(fc,1.2)); d=ImageDraw.Draw(im)
    d.pieslice(R(276,1160,384,1262),180,292,fill=(44,26,28)); d.arc(R(336,1204,364,1226),20,160,fill=(48,28,30),width=4*k); d.arc(R(352,1238,378,1256),30,150,fill=(120,60,58),width=4*k); d.arc(R(336,1192,364,1212),200,330,fill=(60,36,34),width=3*k)
    ck=Image.new('L',(w,h),0); ImageDraw.Draw(ck).ellipse(R(322,1230,350,1252),fill=90); im.paste((214,112,96),(0,0),blur(ck,5)); d=ImageDraw.Draw(im)
    # blanket with woven stripes following the body
    xs=np.arange(372,951,3); tops=blanket_top(xs); bot=1476+6*np.sin(xs*.045); bl=Image.new('L',(w,h),0); ImageDraw.Draw(bl).polygon([(x*k,y*k) for x,y in zip(xs,tops)]+[(x*k,y*k) for x,y in zip(xs[::-1],bot[::-1])],fill=255)
    cl=Image.new('RGB',(w,h),(186,72,46)); q=ImageDraw.Draw(cl)
    for j,(o,wd,c) in enumerate(((26,12,(240,186,84)),(60,7,(246,226,190)),(104,20,(126,40,38)),(150,8,(240,186,84)),(196,24,(150,50,40)),(232,8,(246,226,190)))):
        q.line([(x*k,(t+(b-t)*o/262)*k) for x,t,b in zip(xs,tops,bot)],fill=c,width=wd*k,joint='curve')
    a=np.asarray(cl).astype(float); yy,xx=np.mgrid[0:h,0:w]/k; X=np.clip(xx,372,950); top=blanket_top(X); v=np.clip((yy-top)/262,0,1)
    fold=.80+.17*np.sin(xx*.048+v*2.4)*v+.42*np.exp(-v*7); a*=np.clip(fold*(1.02-.5*v),0,1.5)[...,None]; im.paste(Image.fromarray(a.clip(0,255).astype('uint8')),(0,0),bl); d=ImageDraw.Draw(im)
    # turned-back hem
    hem=[(x,blanket_top(x)) for x in range(366,480,6)]; d.line(P([(372,1262),(378,1300),(388,1360),(392,1440)]),fill=(232,218,192),width=26*k,joint='curve')
    # cat at the foot, sitting, watching the hatch
    c=Image.new('L',(w,h),0); q=ImageDraw.Draw(c); q.ellipse(R(806,1116,916,1254),fill=255); q.ellipse(R(796,1056,876,1130),fill=255); q.polygon(P([(800,1086),(800,1036),(832,1062)]),fill=255); q.polygon(P([(842,1060),(872,1034),(874,1088)]),fill=255); q.line(P([(904,1232),(956,1226),(966,1170),(944,1150)]),fill=255,width=17*k,joint='curve'); q.ellipse(R(814,1220,860,1254),fill=255)
    c=blur(c,1.2); im.paste((22,20,26),(0,0),c); rim=ImageChops.subtract(c,ImageChops.offset(blur(c,3),7*k,5*k)); im.paste((112,138,150),(0,0),ImageChops.multiply(rim,c)); d=ImageDraw.Draw(im)
    for x in (814,844): d.ellipse(R(x,1078,x+15,1096),fill=(214,206,92)); d.ellipse(R(x+4,1078,x+10,1090),fill=(16,16,20))
    # nightstand, clock, glass
    d.rounded_rectangle(R(18,1330,150,1600),10*k,fill=(66,42,36)); d.rectangle(R(8,1316,158,1336),fill=(98,64,50)); d.rounded_rectangle(R(32,1384,136,1450),8*k,fill=(54,34,30)); d.ellipse(R(78,1410,92,1424),fill=(150,120,80)); d.rounded_rectangle(R(22,1250,136,1316),12*k,fill=(16,14,18)); d.text((79*k,1283*k),'3:12',font=F('Bold',40*k),fill=(255,96,72),anchor='mm')
    # rug and slippers
    d.ellipse(R(250,1640,860,1800),fill=(58,60,66)); d.ellipse(R(290,1656,820,1784),outline=(104,92,80),width=7*k)
    for x in (470,560): d.rounded_rectangle(R(x,1672,x+72,1730),28*k,fill=(170,92,86)); d.ellipse(R(x+12,1674,x+60,1704),fill=(70,34,38))
    # the arms: far too long, very careful
    arm=Image.new('L',(w,h),0); q=ImageDraw.Draw(arm); shade=Image.new('L',(w,h),0)
    def limb(a,b,hand,flip):
        pts=np.vstack([curve(a),curve(b)]); n=len(pts)
        for i,(x,y) in enumerate(pts):
            r=17-6*i/n+5*math.exp(-((i-n/2)/7)**2); q.ellipse(R(x-r,y-r,x+r,y+r),fill=255)
        x,y=hand; q.ellipse(R(x-22,y-28,x+22,y+22),fill=255)
        for i,(dx,dy) in enumerate(((-30,58),(-10,72),(11,74),(31,60))): q.line(P([(x+(i-1.5)*9,y),(x+dx*1.15,y+dy*.55),(x+dx,y+dy)]),fill=255,width=9*k,joint='curve'); q.ellipse(R(x+dx-5,y+dy-6,x+dx+5,y+dy+6),fill=255)
        q.line(P([(x+flip*16,y-6),(x+flip*42,y+18),(x+flip*40,y+38)]),fill=255,width=10*k,joint='curve')
    limb([(530,300),(500,430),(440,560),(330,730)],[(330,730),(350,900),(400,1050),(432,1150)],(436,1168),-1)
    limb([(672,300),(720,430),(800,560),(850,740)],[(850,740),(790,880),(660,1010),(604,1128)],(600,1146),1)
    q.rectangle(R(440,90,760,322),fill=0); arm=blur(arm,1)
    sd=ImageChops.offset(blur(arm,9),16*k,22*k).point(lambda v:int(v*.5)); im.paste((8,10,16),(0,0),sd)
    a=np.zeros((h,w,3)); g=np.clip((yy-300)/900,0,1)[...,None]; a[:]=np.array([72,86,92])*(1-g)+np.array([150,166,164])*g; body=Image.fromarray(a.astype('uint8'))
    im.paste(body,(0,0),arm); rim=ImageChops.multiply(ImageChops.subtract(arm,ImageChops.offset(blur(arm,4),8*k,3*k)),arm); im.paste((226,238,232),(0,0),rim.point(lambda v:min(255,int(v*1.5))))
    # moonlight across the bed, warm clock glow
    lt=Image.new('RGB',(w,h)); q=ImageDraw.Draw(lt); q.polygon(P([(175,545),(415,545),(800,1480),(330,1520)]),fill=(34,50,58)); q.ellipse(R(-60,1160,240,1420),fill=(70,18,10)); q.ellipse(R(130,470,450,930),fill=(16,26,34)); im=ImageChops.add(im,blur(lt,34))
    V=np.linspace(-1,1,h)[:,None]**2*.5+np.linspace(-1,1,w)[None]**2*.5; a=np.asarray(im).astype(float)*(1.12-.62*V)[...,None]; a+=np.repeat(np.repeat(rng.randn(H,W,1),k,0),k,1)*6
    im=Image.fromarray(a.clip(0,255).astype('uint8'))
    if eyes:
        g=Image.new('RGB',(w,h)); q=ImageDraw.Draw(g)
        for x in (566,634): q.ellipse(R(x-20,206,x+20,246),fill=(150,160,140))
        im=ImageChops.add(im,blur(g,12)); d=ImageDraw.Draw(im)
        for x in (566,634): d.ellipse(R(x-15,211,x+15,241),fill=(244,246,226)); d.ellipse(R(x-6,222,x+6,236),fill=(10,10,14))
        d.arc(R(572,246,628,284),25,155,fill=(206,212,196),width=4*k)
    return im
# ---------- recap slides ----------
@functools.lru_cache(None)
def paper(col):
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]; v=(1.10-.26*y-.12*(x-.5)**2)[...,None]; a=np.array(col)[None,None]*v+np.random.RandomState(4).randn(H,W,1)*3.2; return Image.fromarray(a.clip(0,255).astype('uint8'))
def dots(d,n,t,on,off,y0,cell=36):
    for i in range(365):
        x=108+(i%25)*cell; y=y0+(i//25)*cell; s=(t-i/365*1.1)/.18; lit=i<n
        d.ellipse([x-10,y-10,x+10,y+10],fill=off)
        if lit and s>0: r=12*back(s); d.ellipse([x-r,y-r,x+r,y+r],fill=on)
def line(im,s,y,f,col,p=1,x=90):
    # text rising out of a clean edge
    if p<=0: return
    if p>=1: ImageDraw.Draw(im).text((x,y),s,font=f,fill=col,anchor='ls'); return
    h=int(f.size*1.35); l=Image.new('L',(W,h),0); ImageDraw.Draw(l).text((x,f.size+(1-ease(p))*f.size*1.2),s,font=f,fill=255,anchor='ls'); im.paste(col,(0,int(y-f.size)),l)
def bars(im,i,t,dur,col):
    d=ImageDraw.Draw(im,'RGBA')
    for j in range(5):
        x=90+j*183; d.rounded_rectangle([x,150,x+165,160],5,fill=col+(80,)); q=1 if j<i else (t/dur if j==i else 0)
        if q>.03: d.rounded_rectangle([x,150,x+165*min(1,q),160],5,fill=col+(255,))
    d.text((90,218),'your year at home',font=F('Bold',46),fill=col+(255,),anchor='lm'); d.text((990,218),'2026',font=F('Bold',46),fill=col+(255,),anchor='rm')
@functools.lru_cache(None)
def sticker():
    f=F('Black',96*2); w=int(f.getlength('i live alone'))+150; im=Image.new('RGBA',(w+60,380),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([34,64,w+34,334],60,fill=(20,6,8,120)); im=im.filter(ImageFilter.GaussianBlur(12)); d=ImageDraw.Draw(im); d.rounded_rectangle([20,40,w+20,310],60,fill=(255,250,238,255)); d.text((20+w/2,170),'i live alone',font=f,fill=INK,anchor='mm'); return im.rotate(5,Image.BICUBIC,expand=True)
def slide(i,t):
    if i==0:
        im=paper(TOM).copy(); d=ImageDraw.Draw(im); bars(im,0,t,2.9,CREAM); line(im,'You had',430,S(150),CREAM); line(im,'1 guest.',610,S(190),(255,206,96)); line(im,'She stayed 298 nights.',748,F('ExtraBold',78),CREAM)
        dots(d,298,t-.1,(255,206,96),(158,40,30),860)
        if t>1.15: k=back((t-1.15)/.3)*.5; s=sticker(); s=s.resize((max(1,int(s.width*k)),max(1,int(s.height*k))),Image.LANCZOS); im.paste(s,(W//2-s.width//2+20,1120-s.height//2),s)
    elif i==1:
        im=paper(TEAL).copy(); d=ImageDraw.Draw(im); bars(im,1,t,2.5,CREAM); line(im,'You were home',430,S(108),CREAM,(t+.1)/.4); line(im,'365 days.',610,S(190),(255,206,96),t/.4); line(im,'Perfect attendance!',748,F('ExtraBold',78),CREAM,(t-.6)/.4); dots(d,365,t-.1,(255,206,96),(8,62,64),860)
    elif i==2:
        im=paper(NAVY).copy(); d=ImageDraw.Draw(im); bars(im,2,t,3.7,CREAM)
        for j,s in enumerate(('Your guest','talks in','her sleep.')): line(im,s,430+j*160,S(150),CREAM,(t+.1-j*.1)/.4)
        for b in range(46):
            x=100+b*19.4; env=max(0,math.sin(b*.47+.5))*math.exp(-((b%13-6)/5)**2); a=6+70*env*abs(math.sin(b*2.3+t*6))*ease((t-.4)/.4); d.rounded_rectangle([x,930-a,x+10,930+a],5,fill=(255,206,96))
        if t>1.7:
            e=ease((t-1.7)/.5)
            for b in range(int(46*e)):
                x=100+b*19.4; a=12+92*(.55+.45*math.sin(b*.30-t*2.2))*(.75+.25*math.sin(b*1.7+t*3)); d.rounded_rectangle([x,1130-a,x+12,1130+a],6,fill=(178,214,206))
            line(im,'You answered.',1365,S(112),(178,214,206),(t-1.7)/.4); line(im,'41 times.',1480,F('ExtraBold',84),CREAM,(t-2.2)/.4)
    else:
        im=paper(MUS).copy(); d=ImageDraw.Draw(im,'RGBA'); bars(im,4,t,2.3,INK); line(im,'Your favorite room:',375,F('ExtraBold',84),INK,(t+.2)/.4); line(im,'the attic.',598,S(190),TOM,(t+.05)/.4)
        d=ImageDraw.Draw(im,'RGBA'); d.ellipse([110,1395,970,1455],fill=(150,96,20,120)); d.polygon([(540,690),(170,985),(910,985)],fill=INK+(255,)); d.rectangle([225,985,855,1425],fill=INK+(255,)); d.rectangle([700,720,760,860],fill=INK+(255,))
        d.polygon([(540,752),(290,955),(790,955)],fill=(12,6,10,255))
        for x,y in ((265,1020),(565,1020),(265,1230),(565,1230)): d.rectangle([x,y,x+250,y+175],fill=(250,226,170,255)); d.rectangle([x,y+150,x+250,y+175],fill=(222,186,120,255))
        d.rectangle([300,1095,455,1170],fill=(150,70,50,255)); d.rounded_rectangle([285,1070,310,1170],8,fill=(110,48,40,255)); d.ellipse([318,1076,352,1106],fill=(60,34,34,255)); d.rounded_rectangle([335,1085,452,1130],16,fill=(196,58,42,255))
        d.rectangle([600,1130,790,1170],fill=(14,84,84,255)); d.rectangle([690,1060,770,1112],fill=INK+(255,)); d.rectangle([300,1300,380,1380],fill=(196,206,196,255)); d.line([(300,1335),(380,1335)],fill=(140,150,140,255),width=5); d.rectangle([610,1290,690,1380],fill=(130,70,46,255)); d.ellipse([672,1334,682,1344],fill=(250,206,96,255))
        if t>.75:
            o=0 if 1.55<t<1.67 else 1; s=back((t-.75)/.25)
            for x in (500,580): d.ellipse([x-21*s,885-21*s*o-2,x+21*s,885+21*s*o+2],fill=(250,248,226,255)); (d.ellipse([x-7,878,x+7,896],fill=(10,8,12,255)) if o and s>.9 else None)
            d.arc([512,900,568,936],20,160,fill=(250,248,226,255),width=6)
    return im
# ---------- chat, light theme ----------
THEM=(255,252,244); ME=TEAL
@functools.lru_cache(None)
def bubble(me,text):
    k=2; f=F('SemiBold',62*k); rows=wrap(text,f,720*k); w=max(f.getlength(r) for r in rows)/k+80; h=len(rows)*76+50; g=20
    im=Image.new('RGBA',(int((w+2*g)*k),int((h+2*g)*k)),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([g*k,(g+7)*k,(w+g)*k,(h+g+5)*k],44*k,fill=(96,64,36,70)); im=im.filter(ImageFilter.GaussianBlur(6*k)); d=ImageDraw.Draw(im); c=ME if me else THEM; d.rounded_rectangle([g*k,g*k,(w+g)*k,(h+g)*k],44*k,fill=c)
    d.rounded_rectangle([(w+g-56)*k,(h+g-56)*k,(w+g)*k,(h+g)*k] if me else [g*k,(h+g-56)*k,(g+56)*k,(h+g)*k],12*k,fill=c)
    for i,r in enumerate(rows): d.text(((g+40)*k,(g+25+i*76+38)*k),r,font=f,fill=CREAM if me else INK,anchor='lm')
    return im.resize((int(w+2*g),int(h+2*g)),Image.LANCZOS)
@functools.lru_cache(None)
def photo_b():
    p=bedroom().resize((620,900),Image.LANCZOS,box=(120,80,2100,2954)); o=Image.new('RGBA',(660,940),(0,0,0,0)); m=rr((620,900),44,(255,)*4).resize((620,900),Image.LANCZOS).getchannel('A'); o.paste(p,(20,20),m); return o
CH=[(2.9,'me','t','my house app did a year in review'),(4.6,'me','t','theo who stayed here 298 NIGHTS'),(6.6,'th','t','not me'),(7.4,'th','t','your couch is terrible'),
 (11.7,'th','t','you were in portugal all june'),(13.5,'me','t','i KNOW i was in portugal'),
 (18.9,'me','t','i did WHAT'),(20.1,'th','t','nora'),(20.95,'th','t','YOU talk in your sleep'),(22.7,'th','t','i think youre the guest'),
 (29.7,'me','p',None),(30.6,'me','t','WHY ARE THE ARMS SO LONG'),(32.3,'th','t','212 times though'),(33.7,'th','t','your ex never did that once'),
 (37.4,'me','t','i have an ATTIC??'),(38.7,'th','t','in this economy')]
CUTS_IN=[2.9,11.6,18.8,29.6,37.3]
@functools.lru_cache(None)
def cbase():
    im=paper((238,226,204)).copy(); d=ImageDraw.Draw(im); r=np.random.RandomState(3)
    for _ in range(70):
        x,y,s=r.randint(0,W),r.randint(300,H),r.randint(16,30); c=(228,213,188); d.polygon([(x,y-s),(x+s,y),(x-s,y)],outline=c,width=4); d.rectangle([x-s*.7,y,x+s*.7,y+s],outline=c,width=4)
    return im
@functools.lru_cache(None)
def header(clock):
    im=Image.new('RGBA',(W,300),(252,245,232,255)); d=ImageDraw.Draw(im); d.line([(0,298),(W,298)],fill=(216,200,174),width=3); d.text((64,84),clock,font=F('Bold',42),fill=INK,anchor='lm'); d.text((W-150,84),'31%',font=F('Bold',38),fill=INK,anchor='rm'); d.rounded_rectangle([W-136,66,W-72,102],10,outline=INK,width=4); d.rounded_rectangle([W-129,73,W-112,95],3,fill=INK)
    d.line([(76,184),(56,206),(76,228)],fill=TOM,width=8,joint='curve'); d.ellipse([116,154,220,258],fill=TOM); d.text((168,206),'T',font=F('Black',56),fill=CREAM,anchor='mm'); d.text((246,184),'theo',font=F('Bold',54),fill=INK,anchor='lm'); d.text((246,238),'owes me a cheesecake',font=F('Medium',38),fill=(128,108,96),anchor='lm'); return im
def chat(t):
    im=cbase().copy(); vis=[m for m in CH if m[0]<=t]; start=max(c for c in CUTS_IN if c<=t+1e-6); nxt=next((m for m in CH if m[0]>t),None); typing=nxt and nxt[1]=='th' and nxt[0]-t<.7 and vis and t-vis[-1][0]>.26 and nxt[0]-start<9
    G=20; it=lambda m: photo_b() if m[2]=='p' else bubble(m[1]=='me',m[3]); tot=0; ys=[]
    for i,m in enumerate(vis):
        gap=0 if not i else 18 if vis[i-1][1]==m[1] else 40; e=ease((t-m[0])/.22); ys.append(tot+gap*e); tot+=(gap+it(m).height-2*G)*e
    if typing: tot+=140*ease((.7-(nxt[0]-t))/.2)
    top=350; lim=1430; off=min(0,lim-top-tot)
    for m,y in zip(vis,ys):
        s=it(m); yy=top+off+y-G
        if yy+s.height<290: continue
        fw,fh=s.size; p=(t-m[0])/.24
        if p<1: k=.72+.28*back(p); s=s.resize((max(1,int(fw*k)),max(1,int(fh*k))),Image.BILINEAR)
        im.paste(s,(int(W-54+G-s.width if m[1]=='me' else 54-G),int(yy+fh-s.height)),s)
    if typing:
        y=int(top+off+tot-96); d=ImageDraw.Draw(im); d.rounded_rectangle([54,y,214,y+92],44,fill=THEM)
        for i in range(3): o=8*math.sin(t*11-i*.9); d.ellipse([92+i*32-10,y+46-o-10,92+i*32+10,y+46-o+10],fill=(176,150,130))
    c='11:41' if t<18 else '11:44' if t<29 else '11:52'; hd=header(c); im.paste(hd,(0,0)); 
    for m in CH:
        if m[3]=='WHY ARE THE ARMS SO LONG' and 0<=t-m[0]<.35: q=1-(t-m[0])/.35; z=1+.035*q; dx=9*math.sin(t*95)*q; w,h=W/z,H/z; im=im.resize((W,H),Image.BILINEAR,box=((W-w)/2+dx*.5,(H-h)/2,(W+w)/2+dx*.5,(H+h)/2))
    return im
# ---------- photo of the year: the tender part, then the tilt up ----------
def photo(t):
    p=io((t-2.5)/1.15); z=1.42+.05*t+.75*p; cx=(520*(1-p)+600*p); cy=1240*(1-p)+470*p; w,h=W/z,H/z; x=min(max(0,cx-w/2),W-w); y=min(max(0,cy-h/2),H-h); b=tuple(v*2 for v in (x,y,x+w,y+h))
    im=bedroom(False).resize((W,H),Image.BICUBIC,box=b); e=ease((t-3.95)/.12)
    if e>0: im=Image.blend(im,bedroom(True).resize((W,H),Image.BICUBIC,box=b),e)
    a=1-ease((t-2.4)/.3)
    if a>0:
        o=im.copy(); bars(o,3,t,5.0,CREAM); d=ImageDraw.Draw(o)
        def cap(s,y,f,c): d.text((90,y),s,font=f,fill=c,anchor='ls',stroke_width=7,stroke_fill=(12,16,24))
        cap('Your photo of the year',360,F('ExtraBold',76),CREAM)
        if t>.75: cap('You fixed her',490,S(104),(255,206,96)); cap('blanket 212 times.',612,S(92),(255,206,96))
        im=Image.blend(im,o,a)
    return im
# ---------- lock screen at midnight ----------
@functools.lru_cache(None)
def wall():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]; g=np.exp(-((x-.5)**2*2+(y-1)**2*7)); a=np.stack([10+76*g,20+44*g,34+34*g],-1); a+=np.random.RandomState(2).randn(H,W,1)*2; im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im); r=np.random.RandomState(5)
    x=-40
    while x<W: w=r.randint(120,220); h0=r.randint(180,330); d.rectangle([x,H-h0,x+w,H],fill=(9,13,22)); d.polygon([(x-14,H-h0),(x+w/2,H-h0-r.randint(50,100)),(x+w+14,H-h0)],fill=(9,13,22)); [d.rectangle([x+22+i*48,H-h0+44,x+44+i*48,H-h0+76],fill=(236,178,84)) for i in range(int((w-30)//48)) if r.rand()<.45]; x+=w+r.randint(8,30)
    return im
@functools.lru_cache(None)
def card(a,b,hot):
    k=2; f=F('SemiBold',58*k); rows=wrap(b,f,740*k); h=134+len(rows)*72; im=rr((960,h),46,(250,241,224,255) if not hot else (240,180,64,255)); d=ImageDraw.Draw(im); d.rounded_rectangle([34*k,30*k,112*k,108*k],22*k,fill=TOM+(255,)); d.polygon([(73*k,44*k),(98*k,68*k),(48*k,68*k)],fill=CREAM); d.rectangle([56*k,68*k,90*k,92*k],fill=CREAM)
    d.text((136*k,70*k),a,font=F('Bold',46*k),fill=(120,84,64) if not hot else (90,50,20),anchor='lm'); d.text((920*k,70*k),'now',font=F('Medium',38*k),fill=(140,108,88) if not hot else (90,50,20),anchor='rm')
    for i,r in enumerate(rows): d.text((136*k,(150+i*72)*k),r,font=f,fill=INK,anchor='lm')
    return im.resize((960,h),Image.LANCZOS)
MID=2.75
def lock(t):
    im=wall().copy(); d=ImageDraw.Draw(im)
    if t>MID:
        g=Image.new('RGB',(W//2,H//2)); q=ImageDraw.Draw(g)
        for t0,x,y,c in ((MID+.05,170,1470,(255,190,90)),(MID+.6,820,1410,(230,96,70)),(MID+1.15,500,1500,(130,210,196))):
            u=(t-t0)/1.3
            if 0<u<1:
                R0=150*ease(u); f=(1-u)**1.2
                for i in range(18): a=i*math.pi/9; q.line([((x+math.cos(a)*R0*.72)/2,(y+math.sin(a)*R0*.72+40*u*u)/2),((x+math.cos(a)*R0)/2,(y+math.sin(a)*R0+50*u*u)/2)],fill=tuple(int(v*f) for v in c),width=3)
        g=g.resize((W,H),Image.BILINEAR); im=ImageChops.add(ImageChops.add(im,g),g.filter(ImageFilter.GaussianBlur(14))); d=ImageDraw.Draw(im)
    new=t>=MID; d.text((W/2,360),'12:00' if new else '11:59',font=S(250),fill=CREAM,anchor='mm'); d.text((W/2,540),'Friday, January 1' if new else 'Thursday, December 31',font=F('SemiBold',54),fill=(214,200,178),anchor='mm')
    y=650
    for t0,a,b,hot in ((.35,'2027 goal saved',"Say hi to my guest while she's awake",0),(MID+.55,'Attic door','Open',1)):
        if t>=t0: e=ease((t-t0)/.3); c=card(a,b,hot); m=c.getchannel('A'); im.paste(c,(60,int(y+60*(1-e))),m if e>=1 else m.point(lambda v:int(v*e))); y+=c.height+26
    return im
# segments: start, end, kind, slide index
SEG=[(0,2.9,'s',0),(2.9,9.0,'c',0),(9.0,11.6,'s',1),(11.6,15.0,'c',0),(15.0,18.8,'s',2),(18.8,24.4,'c',0),(24.4,29.6,'p',0),(29.6,35.2,'c',0),(35.2,37.3,'s',3),(37.3,39.8,'c',0),(39.8,END,'l',0)]
def raw(j,t):
    a,b,k,i=SEG[j]; return slide(i,t-a) if k=='s' else chat(t) if k=='c' else photo(t-a) if k=='p' else lock(t-a)
def frame(t):
    j=max(i for i,s in enumerate(SEG) if s[0]<=t); im=raw(j,t); a=SEG[j][0]; u=(t-a)/.22
    if j and u<1 and SEG[j][2]!='l':
        # slides push up over the chat, chat pushes back down
        e=ease(u); old=raw(j-1,a-.001); o=Image.new('RGB',(W,H)); up=SEG[j][2] in 'sp'; dy=int(H*(1-e))
        o.paste(old,(0,-H+dy if up else H-dy)); o.paste(im,(0,dy if up else -dy)); im=o
    elif j and u<1.6 and SEG[j][2]=='l': im=Image.blend(raw(j-1,a-.001).convert('RGB'),im,io(u/1.6))
    if t>END-.2: im=Image.blend(im,paper(TOM),(t-END+.2)/.2*.5)
    return im
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter
    sr=44100; n=int(END*sr); a=np.zeros(n); r=np.random.RandomState(5); q=lambda d:np.arange(int(d*sr))/sr
    def add(x,t,g):
        i=int(t*sr); x=x[:max(0,n-i)]; a[i:i+len(x)]+=x*g
    lp=lambda x,f:lfilter(*butter(2,f/22050),x); N=lambda m:440*2**((m-69)/12)
    def box(f,d=1.6): x=q(d); return (np.sin(2*np.pi*f*x)*np.exp(-x*3.4)+.42*np.sin(2*np.pi*f*3.01*x)*np.exp(-x*9)+.16*np.sin(2*np.pi*f*6.2*x)*np.exp(-x*22))*np.minimum(1,x*900)
    def bass(f,d): x=q(d); return (np.sin(2*np.pi*f*x)+.3*np.sin(4*np.pi*f*x))*np.exp(-x*3.2)*np.minimum(1,x*200)
    def knock(): x=q(.16); return np.sin(2*np.pi*(150*x+4*(1-np.exp(-x*50))))*np.exp(-x*34)+lp(r.randn(len(x)),1800)*np.exp(-x*70)*.5
    def pop(f): x=q(.12); return np.sin(2*np.pi*(f*x+f*1.8*x*x))*np.exp(-x*28)*np.minimum(1,x*900)
    def swish(): x=q(.3); return lp(r.randn(len(x)),3200)*np.sin(np.pi*x/.3)**2
    def boom(): x=q(2.4); return np.tanh(2.5*np.sin(2*np.pi*(40*x+5*(1-np.exp(-x*9)))))*np.exp(-x*1.8)+lp(r.randn(len(x)),600)*np.exp(-x*4)
    # original music-box waltz in D minor, 138 bpm, thins out when it gets strange
    b=60/138; tune=[74,77,81, 79,77,76, 77,74,69, 70,72,74, 76,79,82, 81,79,77, 76,73,76, 74,0,69]; roots=[38,45,38,46,43,41,45,38]; j=0
    while j*b<END-.6:
        t=j*b; bar=(j//3)%8; m=tune[j%24]; quiet=16.6<=t<18.9 or 26.8<=t<29.6 or 39.7<=t<42.4; late=t>=24.4
        if not quiet:
            if m: add(box(N(m+(0 if not late or r.rand()<.85 else 1))),t,.17); (add(box(N(m+12),.8),t+b/2,.05) if j%3==0 else None)
            if j%3==0: add(bass(N(roots[bar]),b*2.6),t,.30)
            else: add(knock(),t,.10 if j%3==1 else .07); add(box(N(roots[bar]+(27 if bar!=3 else 28)),.5),t,.045)
        elif t<30 and j%3==0: add(bass(N(38 if t<20 else 37),2.0),t,.22)
        j+=1
    # low room tone
    x=np.arange(n)/sr; a+=.018*np.sin(2*np.pi*73.4*x)*(1+.5*np.sin(2*np.pi*.21*x))+lp(r.randn(n),240)*.02
    for m in CH:
        if m[1]=='me': add(pop(420),m[0],.34); [add(r.randn(260)*np.exp(-np.arange(260)/45),m[0]-.5+k*.08+.02*r.rand(),.06) for k in range(5)]
        else: add(pop(700),m[0],.28); add(pop(1050),m[0]+.07,.2)
    for s in SEG[1:-1]: add(swish(),s[0]-.06,.28)
    add(pop(300),1.15,.4); add(knock(),1.15,.4)
    for t0,cnt in ((.15,298),(9.15,365)): [add(box(N(86+(i*5)%12),.12),t0+i*1.1/18,.035) for i in range(18)]
    # sleep murmur, then something low answering it
    def voice(f,d,form,w): x=q(d); v=np.cumsum(f*(1+.05*np.sin(2*np.pi*w*x)+.08*np.sin(2*np.pi*.9*x)))/sr; s=sum(np.sin(2*np.pi*v*h)/h for h in range(1,14)); y=sum(lfilter(*butter(2,[c*.85/22050,c*1.15/22050],'band'),s) for c in form); return y*np.sin(np.pi*x/d)**.6*(.55+.45*np.sin(2*np.pi*w*x))
    add(voice(196,.9,(420,1100),4.5),15.5,.30); add(voice(52,1.5,(260,620),2.6),16.75,.75)
    # hatch creak, rise, reveal
    x=q(1.1); add(np.tanh(2*lfilter(*butter(2,[500/22050,1500/22050],'band'),((np.cumsum(38+30*x)/sr*1.0)%1<.06).astype(float)-.06))*np.sin(np.pi*x/1.1),26.95,.5); x=q(1.35); add(lp(r.randn(len(x)),2200)*(x/1.35)**3,27.0,.4); add(boom(),28.35,.62); x=q(1.2); add((np.sin(2*np.pi*880*x)+np.sin(2*np.pi*932*x)+np.sin(2*np.pi*1318*x))*np.exp(-x*3),28.35,.07)
    add(boom(),30.6,.22); add(box(N(74)),35.95,.25); add(box(N(75)),36.0,.2)
    L=39.8
    for i in range(6): add(knock(),L+.0+i*.45,.28)
    for t0 in (L+.35,L+MID+.55): add(box(N(81)),t0,.28); add(box(N(86)),t0+.12,.22)
    for t0 in (L+MID+.05,L+MID+.6,L+MID+1.15): x=q(1.2); add(lp(r.randn(len(x)),420)*np.exp(-x*5),t0,1.0)
    x=q(.7); add(np.tanh(2*lfilter(*butter(2,[400/22050,1200/22050],'band'),((np.cumsum(30+34*x)/sr)%1<.07).astype(float)-.07))*np.sin(np.pi*x/.7),L+MID+.75,.5)
    a=np.tanh(a*1.5); a[:200]*=np.linspace(0,1,200); a[-5000:]*=np.linspace(1,0,5000); a*=.86/np.abs(a).max(); wf.write(f'{OUT}/a.wav',sr,(a*32767).astype('int16'))
def render(i):
    a,b=round(SEG[i][0]*FPS),round(SEG[i][1]*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'{OUT}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(f/FPS+1e-4).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'{OUT}/tmp{i}.mp4',f'{OUT}/s{i}.mp4')
def thumb(out):
    from PIL import ImageEnhance
    w,h=2160,3840; im=bedroom().resize((w,h),Image.LANCZOS,box=(150,560,1990,560+1840*16/9)); im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.2)).enhance(1.12)
    m=Image.new('L',(w,h),0); ImageDraw.Draw(m).rectangle([0,0,w,1400],fill=150); im.paste((9,16,26),(0,0),m.filter(ImageFilter.GaussianBlur(200))); d=ImageDraw.Draw(im)
    for s,y,c in (('I LIVE',930,CREAM),('ALONE',1360,MUS)): d.text((w/2,y),s,font=F('Black',500),fill=c,anchor='mm',stroke_width=24,stroke_fill=(9,12,20))
    im.save(out,quality=86,optimize=True)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True)
    if sys.argv[1]=='check':
        T=[0,2.6,8.7,11.3,14.8,16.4,18.5,24.2,26.4,29.3,31.5,35.0,37.0,39.6,41.8,43.7]; sh=Image.new('RGB',(8*300,2*533))
        for i,t in enumerate(T): sh.paste(frame(t+1e-4).convert('RGB').resize((300,533),Image.LANCZOS),(i%8*300,i//8*533))
        sh.save(f'{OUT}/sheet.png'); bedroom().resize((1080,1920),Image.LANCZOS).save(f'{OUT}/room.png')
    elif sys.argv[1]=='thumb': thumb(sys.argv[2])
    else:
        with Pool(2) as p: p.map(render,range(len(SEG)),chunksize=1)
        open(f'{OUT}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(len(SEG)))); audio()
        subprocess.check_call(f'ffmpeg -y -loglevel error -f concat -i {OUT}/l.txt -i {OUT}/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart {OUT}/{NAME}',shell=True)
