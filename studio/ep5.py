"""Case 005: the package that ran. Run: ep5.py check | full | thumb"""
import sys, os, math, subprocess, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageChops
W,H,FPS=1080,1920,30; OUT='out5'; NAME='case-005.mp4'; END=44.8
FD='/usr/share/fonts/opentype/inter/'
@functools.lru_cache(None)
def F(w,s): return ImageFont.truetype(f'{FD}Inter-{w}.otf',int(s))
@functools.lru_cache(None)
def D(s): return ImageFont.truetype(f'{FD}InterDisplay-Black.otf',int(s))
cl=lambda x:max(0,min(1,x))
def ease(x): x=cl(x); return 1-(1-x)**3
def io(x): x=cl(x); return x*x*(3-2*x)
def back(x): x=cl(x); c=1.4; return 1+(c+1)*(x-1)**3+c*(x-1)**2
KR=(206,158,104); KRL=(228,186,134); KRD=(150,106,64); INK=(30,20,16); COB=(38,72,226); YEL=(255,214,64); ICE=(222,232,244); WHT=(252,250,246); RED=(226,58,50)
def wrap(t,f,w):
    rows=[]; cur=''
    for x in t.split():
        n=(cur+' '+x).strip()
        if f.getlength(n)>w: rows.append(cur); cur=x
        else: cur=n
    return rows+[cur]
def blur(m,r): return m.filter(ImageFilter.GaussianBlur(r))
def rmask(w,h,r):
    m=Image.new('L',(w*2,h*2),0); ImageDraw.Draw(m).rounded_rectangle([0,0,w*2-1,h*2-1],r*2,fill=255); return m.resize((w,h),Image.LANCZOS)
@functools.lru_cache(None)
def kraft(w,h,seed=1):
    r=np.random.RandomState(seed); y=np.linspace(0,1,h)[:,None]; x=np.linspace(0,1,w)[None]
    a=1.06-.2*y-.06*x+r.randn(h,w)*.018+np.repeat(r.randn(h,1),w,1)*.012+.012*np.sin(np.arange(w)[None]*.55)
    return Image.fromarray((np.array(KR)[None,None]*a[...,None]).clip(0,255).astype('uint8'))
# ---------- the package ----------
def eyes(d,cx,cy,s,look,op,gap=1.0):
    for sx in (-1,1):
        x=cx+sx*34*s*gap; r=22*s; ry=max(1.5*s,r*op); d.ellipse([x-r,cy-ry,x+r,cy+ry],fill=(255,252,238))
        if op>.35: p=9.5*s; px=x+look[0]*10*s; py=cy+look[1]*7*s; d.ellipse([px-p,py-p,px+p,py+p],fill=(14,8,10))
@functools.lru_cache(400)
def pack(ph,label='1 OF 2',op=1.0,lx=0.0,ly=0.0,run=True,feet=True):
    k=2; im=Image.new('RGBA',(560*k,600*k),(0,0,0,0)); d=ImageDraw.Draw(im); P=lambda p:[(x*k,y*k) for x,y in p]
    if feet:
        for i in (0,1):
            a=math.sin(ph*2*math.pi/8+i*math.pi)*(1 if run else 0); hx=185+i*120; fx=hx+a*52; fy=540-max(0,math.cos(ph*2*math.pi/8+i*math.pi))*(34 if run else 0)
            d.line(P([(hx,450),((hx+fx)/2+10*(1 if run else 0),500),(fx,fy)]),fill=(70,44,30),width=20*k,joint='curve')
            d.rounded_rectangle([(fx-26)*k,(fy-18)*k,(fx+50)*k,(fy+22)*k],18*k,fill=RED); d.rounded_rectangle([(fx-28)*k,(fy+12)*k,(fx+52)*k,(fy+26)*k],7*k,fill=WHT); d.line(P([(fx+4,fy-10),(fx+22,fy-6)]),fill=WHT,width=5*k)
    fr=kraft(360*k,320*k,3).convert('RGB'); im.paste(fr,(60*k,150*k)); d=ImageDraw.Draw(im)
    d.polygon(P([(60,152),(140,76),(500,76),(420,152)]),fill=KRL); d.polygon(P([(420,150),(500,76),(500,392),(420,470)]),fill=KRD)
    d.polygon(P([(214,152),(294,76),(352,76),(272,152)]),fill=(244,214,164)); d.rectangle([214*k,150*k,272*k,186*k],fill=(244,214,164)); d.line(P([(60,152),(420,152)]),fill=(240,202,150),width=3*k); d.line(P([(420,152),(420,470)]),fill=(176,128,80),width=3*k)
    d.line(P([(280,114),(462,114)]),fill=KRD,width=3*k); d.line(P([(100,114),(252,114)]),fill=KRD,width=3*k)
    d.polygon(P([(60,440),(60,470),(96,470)]),fill=KRD); d.line(P([(60,436),(100,470)]),fill=(232,196,146),width=4*k)
    d.line(P([(330,440),(352,424),(344,410),(372,392)]),fill=(166,120,74),width=4*k)
    hole=Image.new('L',im.size,0); q=ImageDraw.Draw(hole); q.rounded_rectangle([146*k,212*k,334*k,288*k],38*k,fill=255); inn=Image.new('RGBA',im.size,(26,14,12,255)); eyes(ImageDraw.Draw(inn),240*k,250*k,1.35*k,(lx,ly),op,.92); im.paste(inn,(0,0),hole); d=ImageDraw.Draw(im); d.rounded_rectangle([144*k,210*k,336*k,290*k],40*k,outline=(168,120,74),width=3*k)
    lw=220 if 'OF' in label else 284; d.rectangle([88*k,330*k,(88+lw)*k,424*k],fill=WHT); d.text(((88+lw/2)*k,378*k),label,font=F('Black',50*k),fill=INK,anchor='mm')
    return im.resize((560,600),Image.LANCZOS)
# ---------- tracking map ----------
MW,MH,HOR=3600,1120,300     # world strip under the headline panel
def bld(im,x,y,w,dp,h,wall,roof,rs,snow=True):
    d=ImageDraw.Draw(im,'RGBA'); d.polygon([(x+w,y),(x+w+h*.45,y-h*.12),(x+w+h*.45,y-dp-h*.12),(x+w,y-dp)],fill=(70,90,140,70))
    d.rectangle([x,y-h,x+w,y],fill=wall); d.rectangle([x,y-h-dp,x+w,y-h],fill=roof); d.rectangle([x+7,y-h-dp+7,x+w-7,y-h-7],outline=tuple(int(c*.93) for c in roof),width=4)
    if snow:
        d.rectangle([x+w*.62,y-h-dp*.7,x+w*.62+30,y-h-dp*.7+26],fill=(170,182,204)); d.rectangle([x+w*.62,y-h-dp*.7+26,x+w*.62+30,y-h-dp*.7+38],fill=(130,142,170))
    for yy in range(int(y-h+20),int(y-26),42):
        for xx in range(int(x+18),int(x+w-28),44): d.rectangle([xx,yy,xx+22,yy+24],fill=(255,214,110) if rs.rand()<.42 else tuple(int(c*.72) for c in wall))
def tree(d,x,y,s=1): d.ellipse([x-6,y-8,x+44*s,y+12],fill=(70,90,140,60)); d.rectangle([x-4,y-18,x+4,y],fill=(110,78,58)); [d.polygon([(x-(30-j*7)*s,y-14-j*22*s),(x+(30-j*7)*s,y-14-j*22*s),(x,y-52*s-j*22*s)],fill=c) for j,c in enumerate(((46,112,96),(58,130,110),(236,244,250)))]
@functools.lru_cache(None)
def world():
    rs=np.random.RandomState(12); g=Image.new('RGB',(MW,MH),(232,239,249)); d=ImageDraw.Draw(g,'RGBA')
    for y in (330,690): d.rectangle([0,y-46,MW,y+46],fill=(182,196,222)); [d.rectangle([x,y-4,x+46,y+4],fill=(240,244,252)) for x in range(0,MW,92)]
    for x in range(420,MW,760): d.rectangle([x-40,0,x+40,MH],fill=(182,196,222)); [d.rectangle([x-4,y,x+4,y+40],fill=(240,244,252)) for y in range(0,MH,80)]
    front=Image.new('RGBA',(MW,MH),(0,0,0,0)); pal=[((226,176,150),(250,240,236)),((198,206,226),(246,249,254)),((214,184,138),(250,244,232)),((186,120,104),(248,238,236)),((150,166,206),(244,247,254))]
    def row(im,y,lo,hi):
        x=30
        while x<MW-120:
            w=int(rs.randint(110,190)); cx=(x-420+w/2)%760
            if min(cx,760-cx)<w/2+62: x+=28; continue
            c=pal[rs.randint(5)]
            if rs.rand()<.16: tree(ImageDraw.Draw(im,'RGBA'),x+30,y-6); tree(ImageDraw.Draw(im,'RGBA'),x+84,y+2,.8); x+=130; continue
            bld(im,x,y,w,70,int(rs.randint(lo,hi)),c[0],c[1],rs); x+=w+22
    row(g,270,60,130); row(front,628,70,150); g2=Image.new('RGBA',(MW,MH),(0,0,0,0)); row(g2,1010,90,170)
    return g,front,g2
@functools.lru_cache(None)
def bigmap(w,open_,tag=True):
    # the second delivery, seen from above; reads as one more building
    h=int(w*.95); dp=int(w*.5); im=Image.new('RGBA',(w+90,h+dp),(0,0,0,0)); d=ImageDraw.Draw(im,'RGBA'); d.polygon([(w,h+dp),(w+80,h+dp-20),(w+80,h-20),(w,h)],fill=(70,90,140,80))
    im.paste(kraft(w,h,5),(0,dp)); d=ImageDraw.Draw(im,'RGBA'); d.rectangle([0,0,w,dp],fill=KRL); d.rectangle([w*.43,0,w*.57,dp+h*.14],fill=(246,220,172)); d.line([(0,dp),(w,dp)],fill=(244,208,156),width=4); d.line([(w,dp),(w,dp+h)],fill=KRD,width=4)
    d.rounded_rectangle([w*.24,dp+h*.24,w*.76,dp+h*.42],int(h*.09),fill=(34,20,16))
    if open_: eyes(d,w*.5,dp+h*.33,w/250,(0,.6),1)
    if tag: d.rectangle([w*.1,dp+h*.58,w*.6,dp+h*.86],fill=WHT); d.text((w*.35,dp+h*.72),'2 OF 2',font=F('Black',w*.13),fill=INK,anchor='mm')
    return im
def bus(t):
    im=Image.new('RGBA',(620,330),(0,0,0,0)); d=ImageDraw.Draw(im); d.rounded_rectangle([10,40,606,280],36,fill=(250,190,50)); d.rounded_rectangle([10,190,606,280],24,fill=(232,164,34)); d.rounded_rectangle([20,28,596,64],16,fill=WHT)
    for i in range(4): d.rounded_rectangle([36+i*140,84,156+i*140,186],14,fill=(74,96,150) if i!=1 else (255,240,190))
    p=pack(0,feet=False,run=False,lx=1.0); p=p.resize((168,180),Image.LANCZOS); w=Image.new('L',im.size,0); ImageDraw.Draw(w).rounded_rectangle([176,84,296,186],14,fill=255); l=Image.new('RGBA',im.size,(255,240,190,255)); l.alpha_composite(p,(164,68)); im.paste(l,(0,0),w); d=ImageDraw.Draw(im)
    for x in (130,480): d.ellipse([x-44,236,x+44,324],fill=(36,34,48)); d.ellipse([x-18,262,x+18,298],fill=(190,196,210)); a=t*9; d.line([(x,280),(x+16*math.cos(a),280+16*math.sin(a))],fill=(70,70,90),width=5)
    d.ellipse([584,206,606,232],fill=(255,250,210)); return im
TR=[('Your package|is now on foot.','The driver is still in the truck.','5:41 PM',0),('It is now|on the bus.','It had exact change.','5:52 PM',1),('It is now at|your door.','Please hurry.','6:03 PM',2),('It ran here|to warn you.','Look behind it.','6:09 PM',3),('Package 2 of 2|is here.','Contents: none yet.','6:10 PM',4)]
def pin(d,x,y,lab='you'):
    d.polygon([(x-30,y-54),(x+30,y-54),(x,y)],fill=COB); d.ellipse([x-54,y-146,x+54,y-38],fill=COB); d.text((x,y-94),lab,font=F('Black',44),fill=WHT,anchor='mm')
def track(i,t,dur):
    head,sub,clock,_=TR[i]; g,front,near=world(); im=Image.new('RGB',(W,H),COB); my=840
    ox=[260+t*95,1080+t*230,2050,2050,2050][i]; ox=int(ox); vw=g.crop((ox,0,ox+W,1080)).convert('RGBA')
    # the second delivery, always there
    if i==0: b=bigmap(170,False,False); vw.alpha_composite(b,(int(60+t*34),328-b.height+20))
    if i==1: b=bigmap(200,False,False); vw.alpha_composite(b,(int(-90+t*62),328-b.height+20))
    if i==2: b=bigmap(230,False,False); vw.alpha_composite(b,(int(20+t*46),330-b.height+22))
    vw.alpha_composite(front.crop((ox,0,ox+W,1080)))
    d=ImageDraw.Draw(vw,'RGBA'); hx=720
    if i>=2:
        d.rectangle([hx-160,470,hx+170,640],fill=(232,239,249)); d.rectangle([hx-120,480,hx+120,640],fill=(240,234,226)); d.polygon([(hx-150,490),(hx,370),(hx+150,490)],fill=(252,253,255)); d.line([(hx-150,492),(hx,372),(hx+150,492)],fill=(178,190,216),width=8,joint='curve'); d.rectangle([hx-32,548,hx+32,640],fill=COB); d.ellipse([hx+14,594,hx+24,604],fill=YEL); d.rectangle([hx-96,530,hx-52,580],fill=(255,214,110)); d.rectangle([hx+52,530,hx+96,580],fill=(255,214,110)); pin(d,hx,372+8*math.sin(t*5))
    if i==3:
        b=bigmap(400,t>.9); vw.alpha_composite(b,(int(-300+280*io((t-.2)/1.6)),724-b.height))
    if i==4:
        b=bigmap(620,True); vw.alpha_composite(b.crop((0,0,b.width,b.height)),(int(200-40*(1-ease(t/.5))),790-b.height))
    if i==0:
        px=470
        for j in range(12):
            xx=px-60-j*52-(ox%52); d.ellipse([xx,706+(j%2)*16,xx+18,718+(j%2)*16],fill=(120,136,176))
    vw.alpha_composite(near.crop((ox,0,ox+W,1080)))
    if i in(0,2,3):
        sz=300 if i==0 else 210; run=i!=3; ph=int(t*24)%8; p=pack(ph if run else 0,lx=1.0 if i==0 else -.9 if i==3 else .2,ly=0 if i!=2 else -.6,run=run).resize((sz,int(sz*600/560)),Image.LANCZOS); bob=abs(math.sin(t*3*2*math.pi))*(12 if run else 0); x,y=(330,742) if i==0 else (hx-120,712)
        if i==3: x+=int(3*math.sin(t*60))
        e=ImageDraw.Draw(vw,'RGBA'); e.ellipse([x+sz*.14,y-22,x+sz*.88,y+10],fill=(158,174,208)); vw.alpha_composite(p,(int(x),int(y-p.height+18-bob)))
    if i==1: b=bus(t); e=ImageDraw.Draw(vw,'RGBA'); x=int(250+30*io(t/2)); e.ellipse([x+10,730,x+620,764],fill=(158,174,208)); vw.alpha_composite(b,(x,int(430+3*math.sin(t*22))))
    r=np.random.RandomState(6); d=ImageDraw.Draw(vw,'RGBA')
    for _ in range(60): sx,sy,sp,q=r.rand()*W,r.rand()*1080,r.randint(90,190),r.randint(4,9); y=(sy+t*sp)%1080; x=(sx+20*math.sin(t*1.5+sy))%W; d.ellipse([x-q,y-q,x+q,y+q],fill=(255,255,255,210))
    im.paste(vw.convert('RGB'),(0,my)); d=ImageDraw.Draw(im)
    d.rectangle([0,my-10,W,my],fill=(24,46,160))
    # panel
    d.text((64,84),clock,font=F('Bold',42),fill=WHT,anchor='lm'); d.text((W-64,84),'61%',font=F('Bold',38),fill=WHT,anchor='rm')
    d.text((72,226),'package tracker',font=F('Bold',46),fill=(190,206,255),anchor='lm'); lab='1 of 2' if i<4 else '2 of 2'; d.rounded_rectangle([W-248,186,W-72,266],40,fill=(24,46,160) if i<4 else YEL); d.text((W-160,226),lab,font=F('Bold',44),fill=WHT if i<4 else INK,anchor='mm')
    rows=head.split('|'); sz=min(150,*[int(936/D(100).getlength(r)*100) for r in rows])
    for j,s in enumerate(rows):
        p=1 if i==0 else ease((t-.04-j*.12)/.3); yy=402+j*sz*1.06
        if p>0:
            l=Image.new('L',(W,int(sz*1.3)),0); ImageDraw.Draw(l).text((68,sz*.62+(1-p)*sz*1.2),s,font=D(sz),fill=255,anchor='lm'); im.paste(YEL if j==1 else WHT,(0,int(yy-sz*.62)),l)
    q=1 if i==0 else cl((t-.7)/.2)
    if q>0: l=Image.new('L',(W,120),0); ImageDraw.Draw(l).text((72,60),sub,font=F('Bold',60),fill=int(255*q),anchor='lm'); im.paste(WHT,(0,680),l)
    if i==1: d.rounded_rectangle([72,790,72+936,802],6,fill=(24,46,160)); d.rounded_rectangle([72,790,72+936*(.5+.06*t),802],6,fill=YEL)
    elif i in(0,2): d.rounded_rectangle([72,790,1008,802],6,fill=(24,46,160)); d.rounded_rectangle([72,790,72+936*((.2+.03*t) if i==0 else 1),802],6,fill=YEL)
    return im
# ---------- drawn picture: the porch ----------
SL=(560,640)  # centre of the slit on the big box, in screen units
@functools.lru_cache(None)
def porch(bigbox=True,seen=True):
    k=2; w,h=W*k,H*k; rs=np.random.RandomState(9); P=lambda pts:[(x*k,y*k) for x,y in pts]; R=lambda *b:[v*k for v in b]
    y=np.linspace(0,1,h)[:,None]; x=np.linspace(-1,1,w)[None]; t=(y/.5).clip(0,1); a=np.stack([18+62*t+12*np.exp(-x**2*3)*t,24+58*t+0*x,58+74*t+0*x],-1); im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im)
    for _ in range(90): sx,sy=rs.randint(0,W),rs.randint(0,520); q=rs.rand()*1.8+.6; d.ellipse(R(sx-q,sy-q,sx+q,sy+q),fill=(190,200,230))
    # far roofs
    for i in range(9): bx=i*135-40; hh=rs.randint(60,120); d.polygon(P([(bx,900),(bx,900-hh),(bx+68,850-hh),(bx+136,900-hh),(bx+136,900)]),fill=(52,56,98)); d.polygon(P([(bx-6,900-hh),(bx+68,846-hh),(bx+142,900-hh),(bx+136,908-hh),(bx+68,862-hh),(bx,908-hh)]),fill=(126,138,186))
    if bigbox:
        x0,x1,y0,y1=330,760,470,980; f=np.asarray(kraft((x1-x0)*k,(y1-y0)*k,5)).astype(float)*np.array([.36,.37,.56]); yy=np.linspace(0,1,f.shape[0])[:,None,None]; f=f*(1-.25*yy)+np.array([58,62,112])*.34*(1+yy*.5); im.paste(Image.fromarray(f.clip(0,255).astype('uint8')),(x0*k,y0*k)); d=ImageDraw.Draw(im)
        d.polygon(P([(x1,y0),(x1+74,y0-52),(x1+74,y1-30),(x1,y1)]),fill=(52,46,80)); d.polygon(P([(x0,y0),(x0+74,y0-52),(x1+74,y0-52),(x1,y0)]),fill=(156,164,204)); d.line(P([(x0,y0),(x1,y0)]),fill=(214,222,246),width=8*k)
        d.rectangle(R(512,y0,582,y0+64),fill=(132,120,132)); d.rounded_rectangle(R(SL[0]-105,SL[1]-38,SL[0]+105,SL[1]+38),38*k,fill=(16,12,26)); (d.rectangle(R(382,742,600,838),fill=(146,148,178)),d.text((491*k,791*k),'2 OF 2',font=F('Black',50*k),fill=(44,38,62),anchor='mm')) if seen else None
        d.line(P([(690,980),(690,900),(712,872)]),fill=(64,54,82),width=5*k)
        if not seen: o=Image.new('RGB',im.size,(50,52,98)); m=Image.new('L',im.size,0); ImageDraw.Draw(m).rectangle(R(x0,y0-60,x1+80,y1),fill=158); im.paste(o,(0,0),m); d=ImageDraw.Draw(im)
    # street and snow ground
    d.rectangle(R(0,900,W,H),fill=(150,164,208)) if not bigbox else (d.polygon(P([(0,900),(330,900),(330,975),(834,975),(834,900),(1080,900),(1080,1920),(0,1920)]),fill=(150,164,208)))
    d.rectangle(R(0,1000,W,1062),fill=(74,80,124)); [d.rectangle(R(q,1028,q+60,1034),fill=(170,180,214)) for q in range(0,W,120)]
    d.rectangle(R(0,1062,W,1072),fill=(206,216,242))
    # side houses
    def house(x0,x1,top,wall,fl):
        d.rectangle(R(x0,top,x1,1000),fill=wall)
        for yy in range(top+14,1000,22): d.line(P([(x0,yy),(x1,yy)]),fill=tuple(int(c*.86) for c in wall),width=3*k)
        m=(x0+x1)/2; ww=(x1-x0)/2+34; d.polygon(P([(m-ww,top+8),(m,top-190),(m+ww,top+8)]),fill=tuple(int(c*.8) for c in wall)); d.line(P([(m-ww,top+4),(m,top-194),(m+ww,top+4)]),fill=(214,224,248),width=30*k,joint='curve')
    house(-90,250,690,(96,60,84),0); house(850,1190,650,(56,84,116),1)
    for bx,by,on in ((40,740,1),(150,740,0),(40,870,0),(900,710,1),(1000,710,1),(900,860,0)): d.rectangle(R(bx-6,by-6,bx+72,by+86),fill=(196,204,232)); d.rectangle(R(bx,by,bx+66,by+80),fill=(255,206,112) if on else (36,38,70)); d.line(P([(bx+33,by),(bx+33,by+80)]),fill=(120,104,110),width=4*k); d.rectangle(R(bx-10,by+80,bx+76,by+92),fill=(222,230,250))
    d.ellipse(R(1014,732,1052,776),fill=(232,226,214)); d.ellipse(R(1023,748,1028,755),fill=INK); d.ellipse(R(1038,748,1043,755),fill=INK); d.arc(R(1021,744,1045,768),20,160,fill=INK,width=2*k)
    # lamp post
    d.rectangle(R(266,640,276,1000),fill=(30,30,54)); d.line(P([(271,644),(271,612),(300,600)]),fill=(30,30,54),width=10*k,joint='curve'); d.polygon(P([(284,600),(326,600),(338,632),(272,632)]),fill=(30,30,54)); d.ellipse(R(286,622,324,648),fill=(255,240,190))
    # front path and yard
    gy=np.linspace(0,1,(H-1072)*k)[:,None]; gx=np.linspace(-1,1,w)[None]; g=np.stack([126+0*gx+70*gy+46*np.exp(-(gx**2*4+(gy-.5)**2*7)),140+58*gy+22*np.exp(-(gx**2*4+(gy-.5)**2*7)),196+26*gy-14*np.exp(-(gx**2*4+(gy-.5)**2*7))],-1)+rs.randn((H-1072)*k,w,1)*3; im.paste(Image.fromarray(g.clip(0,255).astype('uint8')),(0,1072*k)); d=ImageDraw.Draw(im)
    d.polygon(P([(500,1072),(600,1072),(880,1560),(200,1560)]),fill=(176,176,208))
    for i in range(16): u=i/15; yy=1080+u**1.5*250; s=3+u*7; xx=556+(-1 if i%2 else 1)*(8+u*22)-u*14; d.ellipse(R(xx-s,yy-s*.55,xx+s,yy+s*.55),fill=(104,104,152))
    for x0 in list(range(-20,440,58))+list(range(690,1100,58)): d.rectangle(R(x0,1084,x0+34,1186),fill=(216,222,242)); d.polygon(P([(x0,1086),(x0+17,1062),(x0+34,1086)]),fill=(240,244,254)); d.rectangle(R(x0+28,1090,x0+34,1186),fill=(150,158,196))
    for yy in (1108,1154): d.rectangle(R(-20,yy,430,yy+13),fill=(196,204,232)); d.rectangle(R(690,yy,1100,yy+13),fill=(196,204,232))
    # porch boards, mat, posts
    d.polygon(P([(110,1500),(970,1500),(1180,1920),(-100,1920)]),fill=(116,74,58))
    for i in range(11): d.line(P([(110+i*86,1500),(-100+i*128,1920)]),fill=(82,50,44),width=5*k)
    d.polygon(P([(110,1486),(970,1486),(976,1512),(104,1512)]),fill=(236,238,248))
    d.polygon(P([(290,1590),(790,1590),(850,1740),(230,1740)]),fill=(52,64,66)); d.polygon(P([(306,1602),(774,1602),(824,1728),(256,1728)]),outline=(150,164,150),width=5*k); d.text((540*k,1668*k),'oh. you.',font=F('Black',76*k),fill=(214,220,196),anchor='mm')
    for x0 in (-30,1010): d.rectangle(R(x0,0,x0+100,1700),fill=(128,96,96)); d.rectangle(R(x0+(76 if x0<0 else 0),0,x0+(100 if x0<0 else 24),1700),fill=(198,146,118))
    d.rectangle(R(0,0,W,150),fill=(92,64,70)); d.rectangle(R(0,150,W,170),fill=(204,150,116))
    # light
    gl=Image.new('RGB',(W//2,H//2),0); q=ImageDraw.Draw(gl); q.ellipse([40,480,500,960],fill=(96,56,20)); q.ellipse([90,270,205,360],fill=(150,116,60)); q.ellipse([0,340,80,410],fill=(90,58,20)); q.ellipse([430,340,540,410],fill=(80,52,20)); im=ImageChops.add(im,blur(gl,46).resize((w,h),Image.BICUBIC))
    v=np.linspace(-1,1,h)[:,None]**2*.45+x**2*.5; a=np.asarray(im).astype(float)*(1-.5*v)[...,None]+rs.randn(h,w,1)*5; return Image.fromarray(a.clip(0,255).astype('uint8'))
@functools.lru_cache(None)
def shadow():
    m=Image.new('L',(560,120),0); ImageDraw.Draw(m).ellipse([60,30,500,100],fill=190); return blur(m,14)
def photo(t,box=(0,0,W,H),small=True,big=True,bigeye=0,pos=(540,1575,1.0),ph=None,label='1 OF 2',blink=1.0,look=(0,-.3),snow=True,seen=1):
    x0,y0,x1,y1=box; z=W/(x1-x0); T=lambda x,y:((x-x0)*z,(y-y0)*z); bx=tuple(v*2 for v in box); im=porch(big,seen>0).resize((W,H),Image.BICUBIC,box=bx); im=Image.blend(porch(big,False).resize((W,H),Image.BICUBIC,box=bx),im,seen) if 0<seen<1 else im
    if big and bigeye>0:
        cx,cy=T(*SL); m=Image.new('L',(W,H),0); ImageDraw.Draw(m).rounded_rectangle([cx-105*z,cy-38*z,cx+105*z,cy+38*z],38*z,fill=255); l=Image.new('RGB',(W*1,H),(16,12,26)); eyes(ImageDraw.Draw(l),cx,cy,1.28*z,(0,.55),bigeye,1.15); im.paste(blur(l,1.2),(0,0),m)
    if small:
        px,py,s=pos; q=s*z; p=pack(ph if ph is not None else 0,label,blink,look[0],look[1],ph is not None); wd=max(4,int(560*q)); X,Y=T(px,py); sh=shadow().resize((wd,max(2,int(120*q)))); im.paste((24,18,44),(int(X-wd*.5),int(Y-66*q)),sh); p=p.resize((wd,int(600*q)),Image.LANCZOS); im.paste(p,(int(X-wd*.5+(2*math.sin(t*70) if ph is None else 0)),int(Y-575*q)),p)
    if snow:
        r=np.random.RandomState(4); l=Image.new('L',(W,H),0); d=ImageDraw.Draw(l)
        for _ in range(110): a,b,c,e=r.rand()*W,r.rand()*H,r.randint(120,300),r.randint(2,8); y=(b+t*c)%H; x=(a+30*math.sin(t*1.2+b))%W; d.ellipse([x-e,y-e,x+e,y+e],fill=int(100+e*17))
        im.paste((244,247,255),(0,0),blur(l,1.4))
    return im
# ---------- chat ----------
@functools.lru_cache(None)
def cbase():
    y=np.linspace(0,1,H)[:,None]; x=np.linspace(0,1,W)[None]; g=np.exp(-((x-.1)**2*4+(y-.95)**2*5)); a=np.stack([40+38*g,27+20*g,24+8*g],-1)+np.random.RandomState(1).randn(H,W,1)*1.8; im=Image.fromarray(a.clip(0,255).astype('uint8')); d=ImageDraw.Draw(im,'RGBA')
    for y in range(300,H,26): d.line([(0,y),(W,y)],fill=(255,210,160,7),width=9)
    return im
@functools.lru_cache(None)
def bubble(me,text):
    k=2; f=F('SemiBold',64*k); rows=wrap(text,f,730*k); w=int(max(f.getlength(r) for r in rows)/k+84); h=len(rows)*78+52; im=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(im); c=COB if me else KRL
    d.rounded_rectangle([0,0,w*k-1,h*k-1],30*k,fill=c)
    if not me: d.rectangle([w*k-94*k,0,w*k-62*k,18*k],fill=(248,222,176))
    d.rounded_rectangle([(w-50)*k,(h-50)*k,w*k-1,h*k-1] if me else [0,(h-50)*k,50*k,h*k-1],8*k,fill=c)
    for i,r in enumerate(rows): d.text((42*k,(26+i*78+39)*k),r,font=f,fill=WHT if me else INK,anchor='lm')
    return im.resize((w,h),Image.LANCZOS)
@functools.lru_cache(None)
def photo_b():
    src=photo(0,snow=True,seen=0); src=src.crop((130,420,950,1640)).resize((560,833),Image.LANCZOS).convert('RGBA'); src.putalpha(rmask(560,833,34)); return src
CH=[(3.1,1,'mom did you send me something'),(5.0,0,'No. Why?'),(6.3,1,'my package got out of the truck'),(8.35,0,'Good for it.'),
 (13.1,1,'ITS TAKING THE BUS'),(14.8,0,'Smart. Parking there is awful.'),
 (22.6,1,None),(23.4,1,'WHY DOES IT HAVE SHOES'),(25.3,0,'It looks cold.'),(26.6,0,'Let it in, honey.'),(28.3,0,'Is that building new?'),(30.2,1,'what building')]
@functools.lru_cache(None)
def header(clock):
    im=Image.new('RGBA',(W,300),(54,37,32,255)); d=ImageDraw.Draw(im); d.line([(0,298),(W,298)],fill=(94,66,52),width=3); d.text((64,84),clock,font=F('Bold',42),fill=WHT,anchor='lm'); d.text((W-64,84),'61%',font=F('Bold',38),fill=WHT,anchor='rm'); d.line([(78,186),(58,208),(78,230)],fill=KRL,width=8,joint='curve')
    a=Image.new('RGBA',(312,312),(0,0,0,0)); q=ImageDraw.Draw(a); q.ellipse([0,0,311,311],fill=(236,112,92)); q.ellipse([84,50,228,190],fill=(110,66,52)); q.ellipse([102,80,210,206],fill=(250,212,178)); q.ellipse([62,214,250,420],fill=(250,226,150)); q.arc([128,140,184,184],20,160,fill=INK,width=8); q.ellipse([124,126,138,142],fill=INK); q.ellipse([174,126,188,142],fill=INK)
    m=Image.new('L',(312,312),0); ImageDraw.Draw(m).ellipse([0,0,311,311],fill=255); a.putalpha(ImageChops.multiply(a.getchannel('A'),m)); im.alpha_composite(a.resize((104,104),Image.LANCZOS),(116,156)); d.text((248,186),'Mom',font=F('Bold',54),fill=WHT,anchor='lm'); d.text((248,240),'types with one finger',font=F('Medium',36),fill=(206,176,150),anchor='lm'); return im
def spr(m): return photo_b() if m[2] is None else bubble(m[1],m[2])
def chat(t,t0,clock):
    im=cbase().copy(); vis=[m for m in CH if m[0]<=t]; nxt=next((m for m in CH if m[0]>t),None); typing=nxt and not nxt[1] and nxt[0]-t<.8
    tot=0; ys=[]
    for i,m in enumerate(vis):
        gap=0 if i and vis[i-1][1]==m[1] else 16; e=ease((t-m[0])/.22); ys.append(tot+gap*e); tot+=(gap+spr(m).height+22)*e
    if typing: tot+=122*ease((.8-(nxt[0]-t))/.2)
    top=340; off=min(0,1420-top-tot)
    for m,y in zip(vis,ys):
        s=spr(m); yy=top+off+y
        if yy+s.height<290: continue
        p=(t-m[0])/.24; dx=0
        if p<1: k=.72+.28*back(p); s=s.resize((max(1,int(s.width*k)),max(1,int(s.height*k))),Image.BILINEAR)
        if m[2] and m[2].isupper() and 0<t-m[0]<.4: dx=9*math.sin(t*90)*(1-(t-m[0])/.4)
        im.paste(s,(int((W-50-s.width if m[1] else 50)+dx),int(yy)),s)
    if typing:
        y=int(top+off+tot-106); b=Image.new('RGBA',(156,90),KRL+(255,)); b.putalpha(rmask(156,90,30)); im.paste(b,(50,y),b); d=ImageDraw.Draw(im)
        for i in range(3): o=8*math.sin(t*11-i*.9); d.ellipse([50+38+i*30-10,y+45-o-10,50+38+i*30+10,y+45-o+10],fill=(120,82,54))
    hd=header(clock); im.paste(hd,(0,0),hd); return im
# ---------- ending: packed ----------
@functools.lru_cache(None)
def note():
    w,h=960,250; im=Image.new('RGBA',(w,h),(252,248,240,250)); im.putalpha(rmask(w,h,48)); a=header('6:10 PM').crop((116,156,220,260)); a.putalpha(rmask(104,104,52)); im.paste(a,(36,36),a); d=ImageDraw.Draw(im); d.text((166,64),'Mom',font=F('Bold',48),fill=(110,84,70),anchor='lm'); d.text((w-40,64),'now',font=F('Medium',38),fill=(150,126,110),anchor='rm'); f=F('Bold',62)
    for i,r in enumerate(['Did you send me','something?']): d.text((166,126+i*70),r,font=f,fill=INK,anchor='lm')
    return im
def flaps(im,t):
    # side flaps, then top and bottom flaps, then tape
    kv=kraft(W,H,11); e=io(t/.45); w=int(W/2*e)
    def shade(a,g): return Image.eval(a,lambda v:int(v*g))
    if w>0: s=shade(kv,.62+.16*e); im.paste(s.crop((0,0,w,H)),(0,0)); im.paste(s.crop((0,0,w,H)),(W-w,0)); d=ImageDraw.Draw(im); d.rectangle([w-5,0,w,H],fill=(90,60,36)); d.rectangle([W-w,0,W-w+5,H],fill=(90,60,36))
    e=io((t-.4)/.45); h=int(H/2*e)
    if h>0: s=shade(kv,.8+.2*e); im.paste(s.crop((0,0,W,h)),(0,0)); im.paste(s.crop((0,H//2,W,H//2+h)),(0,H-h)); d=ImageDraw.Draw(im); d.rectangle([0,h-6,W,h],fill=(120,82,48)); d.rectangle([0,H-h,W,H-h+6],fill=(150,106,64))
    e=ease((t-.9)/.4)
    if e>0: l=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(l); x=W*e; d.rectangle([0,H/2-90,x,H/2+90],fill=(246,222,176,235)); d.polygon([(x,H/2-90)]+[(x+(16 if j%2 else -4),H/2-90+j*15) for j in range(13)]+[(x,H/2+90)],fill=(246,222,176,235)); d.rectangle([0,H/2-90,x,H/2-80],fill=(255,240,206,255)); im.paste(l,(0,0),l)
    return im
FL=39.75; EN=41.35
def frame(t):
    if t<3.0: return track(0,t,3)
    if t<9.8: return chat(t,3,'5:42 PM')
    if t<13.0: return track(1,t-9.8,3.2)
    if t<16.9: return chat(t,13,'5:53 PM')
    if t<19.5: return track(2,t-16.9,2.6)
    if t<22.5:
        u=t-19.5; z=.05*u/3; b=0.08 if 1.5<u<1.62 else 1; im=photo(u,(540*z,1200*z,W-540*z,H-720*z),blink=b,look=(0,-.3) if u<1.9 else (.9,-.7),seen=0); d=ImageDraw.Draw(im); d.rounded_rectangle([238,232,842,332],50,fill=COB); d.text((540,282),'delivery photo',font=F('Black',66),fill=WHT,anchor='mm'); return im
    if t<31.4: return chat(t,22.5,'6:05 PM')
    if t<34.2:
        u=t-31.4; e=io(u/.95); q=.04*ease((u-1)/2); a=(0,0,W,H); b=(290+270*q,240+430*q,830-270*q,1200-530*q); box=tuple(a[j]+(b[j]-a[j])*e for j in range(4)); op=ease((u-1.25)/.22); op*=0.06 if 2.2<u<2.3 else 1; return photo(u,box,bigeye=op,look=(-.2,-1),blink=1,seen=cl((u-.35)/.7))
    if t<37.0: return track(3,t-34.2,2.8)
    if t<FL: return track(4,t-37.0,2.75)
    if t<EN: return flaps(track(4,t-37.0,2.75),t-FL)
    u=t-EN; mv=cl((u-2.35)/1.1); s=1.0-.72*mv; pos=(540+16*mv,1575-430*mv,s); e=ease(u/.5)
    im=photo(u,big=False,pos=pos,ph=(int(t*24)%8) if u>2.35 else None,label='TO: MOM',look=(0,-.2) if u<.9 else (0,-1),blink=.08 if .75<u<.85 else 1)
    if u<.45: k=flaps(Image.new('RGB',(W,H)),2); e=ease(u/.45); wd=int(W+(360-W)*e); ht=int(H+(320-H)*e); im.paste(k.resize((wd,ht)),(int(320*e),int(1150*e)))
    if u>.7: n=note(); q=back((u-.7)/.3); im.paste(n,(60,int(320-380*(1-q))),n)
    if t>END-.15: im=Image.blend(im,Image.new('RGB',(W,H),COB),(t-END+.15)/.15*.5)
    return im
CUT=[0,3.0,9.8,13.0,16.9,19.5,22.5,31.4,34.2,37.0,EN,END]
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter
    sr=44100; n=int(END*sr); a=np.zeros(n); r=np.random.RandomState(5); q=lambda d:np.arange(int(d*sr))/sr
    def add(x,t,g):
        i=int(t*sr); x=x[:max(0,n-i)]; a[i:i+len(x)]+=x*g
    lp=lambda x,f:lfilter(*butter(2,f/22050),x); hp=lambda x,f:lfilter(*butter(2,f/22050,'high'),x); bp=lambda x,f,g:lfilter(*butter(2,[f/22050,g/22050],'band'),x)
    def pizz(f,d=.5): x=q(d); return (np.sin(2*np.pi*f*x)+.5*np.sin(4*np.pi*f*x)*np.exp(-x*14)+.25*np.sin(6*np.pi*f*x)*np.exp(-x*22))*np.exp(-x*9)*np.minimum(1,x*600)
    def bell(f,d=1.6): x=q(d); return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*2.76*f*x)*np.exp(-x*5)+.15*np.sin(2*np.pi*5.4*f*x)*np.exp(-x*12))*np.exp(-x*3)*np.minimum(1,x*900)
    def pop(f): x=q(.13); return np.sin(2*np.pi*(f*x+f*2.2*x*x))*np.exp(-x*26)*np.minimum(1,x*900)
    def hit(): x=q(2.4); return np.tanh(3*np.sin(2*np.pi*(41*x+6*(1-np.exp(-x*9)))))*np.exp(-x*1.7)+lp(r.randn(len(x)),700)*np.exp(-x*5)*1.3
    def rise(d): x=q(d); return lp(r.randn(len(x)),2400)*(x/d)**3
    def step(): x=q(.07); return bp(r.randn(len(x)),300,1700)*np.exp(-x*60)
    def knock(): x=q(.2); return (np.sin(2*np.pi*170*x)+.6*np.sin(2*np.pi*310*x))*np.exp(-x*32)+lp(r.randn(len(x)),1500)*np.exp(-x*80)
    # sneaky tiptoe tune, minor, 3 against a walking bass
    b=60/126; mel=[293.7,0,349.2,440,0,415.3,440,0,349.2,293.7,0,277.2,293.7,0,0,220, 293.7,0,349.2,466.2,0,440,392,0,349.2,329.6,0,277.2,293.7,0,146.8,0]; bass=[73.4,110,73.4,110,58.3,87.3,55,82.4]
    j=0; quiet=[(19.4,22.4),(31.3,34.3),(FL,END)]
    while j*b/2<END:
        t=j*b/2
        if not any(u<=t<v for u,v in quiet):
            f=mel[j%32]; late=34<t
            if f: add(pizz(f*(1 if not late else .944)),t,.15)
            if f and 13<t<19: add(pizz(f*2),t,.05)
            if j%2==0: add(pizz(bass[(j//4)%8]*(1 if (j//2)%2==0 else 1.5),.8),t,.28)
            if j%4==2: add(hp(r.randn(1800),6000)*np.exp(-np.arange(1800)/300),t,.05)
        j+=1
    x=q(END); add(lp(r.randn(n),420)*(.5+.5*np.sin(2*np.pi*.11*x)),0,.05)  # wind
    for a0,a1,g in ((0,3.0,.8),(16.9,19.5,.6),(EN+2.35,END,.8)):
        t=a0
        while t<a1-.05: add(step(),t,g*(1 if a0<40 else cl(1.15-(t-a0)*.7))); t+=1/6
    x=q(3.2); add((np.sin(2*np.pi*62*x)+.5*np.sin(2*np.pi*93*x)+.3*lp(r.randn(len(x)),300)*4)*np.minimum(1,x*4)*np.minimum(1,(3.2-x)*4),9.8,.12); add(bell(880),10.0,.13); add(bell(660),10.3,.13)
    for m in CH:
        if m[1]: add(pop(420),m[0],.3); [add(r.randn(260)*np.exp(-np.arange(260)/45),m[0]-.5+k*.08+.02*r.rand(),.05) for k in range(5) if m[0] not in(3.1,13.1,22.6,23.4)]
        else: add(bell(1047,.5),m[0],.12); add(bell(1319,.5),m[0]+.07,.1)
    for t in (18.0,18.22,18.44,20.9,21.05): add(knock(),t,.6)
    add(r.randn(500)*np.exp(-np.arange(500)/60),19.5,.4); add(r.randn(700)*np.exp(-np.arange(700)/90),19.62,.25); add(bell(587,2),19.6,.1)
    add(rise(1.2),31.4,.45); add(hit(),32.65,.75); x=q(1.6); add(sum(np.sin(2*np.pi*f*x) for f in(622,659,698))*np.exp(-x*2.4),32.65,.08)
    add(bell(440),34.25,.12); x=q(2.6); add(np.sin(2*np.pi*46*x)*np.minimum(1,x)*np.minimum(1,(2.6-x)*3),34.3,.3)
    for t in (34.6,35.1,35.6): add(hit()[:18000]*np.linspace(1,0,18000),t,.3)
    add(hit(),37.0,.6); x=q(2.7); add((np.sin(2*np.pi*55*x)+np.sin(2*np.pi*58.3*x))*np.minimum(1,x*2),37.05,.16)
    for t in (FL+.4,FL+.82): add(lp(r.randn(9000),900)*np.exp(-np.arange(9000)/1800),t,1.0); add(knock(),t,.8)
    x=q(.42); add(bp(r.randn(len(x)),1500,6500)*(.5+.5*np.sign(np.sin(2*np.pi*(60+90*x)*x)))*np.minimum(1,x*40),FL+.88,.55)
    add(bell(1047,1.2),EN+.7,.2); add(bell(1319,1.6),EN+.78,.18)
    for k,f in enumerate((293.7,349.2,440,415.3,293.7)): add(bell(f*2,2),EN+1.15+k*b,.09)
    a=np.tanh(a*1.5); a[-5000:]*=np.linspace(1,0,5000); a*=.86/np.abs(a).max(); wf.write(f'{OUT}/a.wav',sr,(a*32767).astype('int16'))
def render(i):
    a,b=round(CUT[i]*FPS),round(CUT[i+1]*FPS); p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'{OUT}/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(a,b): p.stdin.write(frame(f/FPS+1e-4).convert('RGB').tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'{OUT}/tmp{i}.mp4',f'{OUT}/s{i}.mp4')
def thumb():
    from thumb import make
    make(photo(.4,(90,300,990,1900),bigeye=1,look=(.2,-.9),snow=False),'IT WALKED|HERE',None,'../thumbs/case-005.jpg',accent=(255,214,64),word_y=2510)
if __name__=='__main__':
    os.makedirs(OUT,exist_ok=True); m=sys.argv[1]
    if m=='check':
        T=[float(x) for x in sys.argv[2:]] or [0,2.8,9.5,11.6,16.6,19,21.2,24.9,31.2,32.2,33.6,36.4,38.8,40.2,41.2,41.6,43.2,44.4]; n=min(6,len(T)); sh=Image.new('RGB',(n*360,-(-len(T)//n)*640))
        for i,t in enumerate(T): sh.paste(frame(t).convert('RGB').resize((360,640),Image.LANCZOS),(i%n*360,i//n*640))
        sh.save(f'{OUT}/sheet.png')
    elif m=='thumb': thumb()
    elif m=='audio': audio()
    else:
        N=len(CUT)-1
        with Pool(2) as p: p.map(render,range(N),chunksize=1)
        open(f'{OUT}/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(N))); audio()
        subprocess.check_call(f'ffmpeg -y -loglevel error -f concat -i {OUT}/l.txt -i {OUT}/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart {OUT}/{NAME}',shell=True)
