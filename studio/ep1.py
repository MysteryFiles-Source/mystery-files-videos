import sys, math, subprocess, os, functools
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,FPS=1080,1920,30
S=2
def fp(q): return subprocess.check_output(['fc-match','-f','%{file}',q]).decode()
FB=fp('Archivo Black'); FM=fp('Anonymous Pro:bold')
@functools.lru_cache(None)
def font(p,s): return ImageFont.truetype(p,s)
NIGHT=(15,27,45); HILL=(24,44,64); HILL2=(19,35,53); ROAD=(34,40,52); CREAM=(250,238,212)
RED=(214,69,52); DRED=(92,38,44); YEL=(255,206,92); TEAL=(86,190,178); INK=(12,16,26)
def ease(x): x=max(0,min(1,x)); return 1-(1-x)**3
def mix(a,b,t): return tuple(int(a[i]+(b[i]-a[i])*t) for i in range(3))
class C:
    """2x canvas using 1080x1920 coordinates, with an origin and scale"""
    def __init__(s,bg):
        s.im=Image.new('RGB',(W*S,H*S),bg); s.d=ImageDraw.Draw(s.im); s.o=(0,0); s.k=1
    def p(s,x,y): return ((s.o[0]+x*s.k)*S,(s.o[1]+y*s.k)*S)
    def rect(s,x,y,w,h,f,r=0):
        a=s.p(x,y); b=s.p(x+w,y+h); s.d.rounded_rectangle([*a,*b],r*s.k*S,fill=f)
    def ell(s,cx,cy,rx,ry,f): s.d.ellipse([*s.p(cx-rx,cy-ry),*s.p(cx+rx,cy+ry)],fill=f)
    def poly(s,pts,f): s.d.polygon([s.p(*q) for q in pts],fill=f)
    def line(s,pts,f,w): s.d.line([s.p(*q) for q in pts],fill=f,width=max(1,int(w*s.k*S)),joint='curve')
    def text(s,x,y,t,size,f,ft=FB,anchor='mm'):
        s.d.text(s.p(x,y),t,font=font(ft,max(4,int(size*s.k*S))),fill=f,anchor=anchor)
    def at(s,x,y,k): s.o=(x,y); s.k=k
@functools.lru_cache(None)
def glowmask(cx,cy,rx,ry):
    m=Image.new('L',(W//8,H//8),0); ImageDraw.Draw(m).ellipse([(cx-rx)/8,(cy-ry)/8,(cx+rx)/8,(cy+ry)/8],fill=255)
    m=m.filter(ImageFilter.GaussianBlur(min(rx,ry)/18)).resize((W*S,H*S),Image.BICUBIC); return m
def glow(c,cx,cy,rx,ry,col,a):
    if a<=0: return
    c.im.paste(Image.new('RGB',c.im.size,col),(0,0),glowmask(cx,cy,rx,ry).point(lambda v:int(v*a))); c.d=ImageDraw.Draw(c.im)
STARS=[(int(x),int(y),r) for x,y,r in zip(np.random.RandomState(4).randint(0,W,70),np.random.RandomState(5).randint(0,1150,70),np.random.RandomState(6).choice([1.5,2,3],70))]
def sky(c,t,horizon=1320):
    c.at(0,0,1)
    for i,(x,y,r) in enumerate(STARS):
        c.ell(x,y,r,r,mix(NIGHT,CREAM,.45+.3*math.sin(t*2+i)))
    c.ell(880,760,62,62,CREAM); c.ell(906,744,54,54,NIGHT)
    c.poly([(0,horizon-110)]+[(x,horizon-120-60*math.sin(x/170)) for x in range(0,W+1,30)]+[(W,H),(0,H)],HILL2)
    c.poly([(0,horizon)]+[(x,horizon-30-28*math.sin(x/230+2)) for x in range(0,W+1,30)]+[(W,H),(0,H)],HILL)
def road(c,y=1560):
    c.at(0,0,1); c.rect(0,y,W,H-y,ROAD)
    for x in range(-60,W,260): c.rect(x,y+130,150,14,YEL)
SN=[TEAL,YEL,(232,120,92),(170,140,210)]
def machine(c,x,y,k,on,drop=None):
    """400x760 machine; on 0..1"""
    c.at(x,y,k)
    c.rect(20,745,60,30,INK); c.rect(320,745,60,30,INK)
    c.rect(0,0,400,760,mix(DRED,RED,on),26)
    c.rect(24,24,352,84,mix((60,34,40),CREAM,on),12)
    c.text(200,67,'SNACKS',54,mix((95,60,62),RED,on))
    c.rect(24,128,258,470,mix((20,26,38),(255,236,178),on),10)
    for r in range(4):
        for q in range(3):
            col=SN[(r*3+q*2)%4]; col=mix(mix(INK,col,.3),col,on)
            if drop is not None and (r,q)==(1,1): continue
            c.rect(44+q*78,146+r*112,60,80,col,8)
        c.rect(24,230+r*112,258,8,mix((34,42,56),(170,120,80),on))
    if drop is not None and drop<1:
        c.rect(122,258+drop*drop*330,60,80,SN[(3+2)%4],8)
    c.rect(300,150,60,44,mix((26,30,40),TEAL,on),6)
    for r in range(4):
        for q in range(2): c.rect(302+q*32,214+r*32,24,24,mix((58,40,46),CREAM,on),4)
    c.rect(24,630,258,90,INK,10); c.rect(318,390,24,70,INK,8)
def cable(c,x,y,k):
    c.at(x,y,k)
    pts=[(400+i*8,690+70*math.sin(i/16*math.pi/2)+(0 if i<14 else (i-14)*1) ) for i in range(18)]
    c.line(pts,INK,12); ex,ey=pts[-1]
    c.rect(ex-4,ey-22,46,44,CREAM,8); c.rect(ex+42,ey-14,24,8,(190,190,190)); c.rect(ex+42,ey+6,24,8,(190,190,190))
def clock(c,cx,cy,k,s,colon=True):
    c.at(cx,cy,k); c.rect(-170,-70,340,140,INK,22)
    c.text(0,4,s if colon else s.replace(':',' '),110,(255,110,84),FM)
def raccoon(c,x,y,k,t,look=0,maker=True):
    c.at(x,y,k); G=(128,134,146); D=(44,48,60)
    c.ell(0,330,150,190,G); c.ell(0,360,95,140,(176,180,188))
    for sx in(-1,1):
        c.poly([(sx*130,-60),(sx*150,-175),(sx*50,-120)],G); c.poly([(sx*118,-80),(sx*133,-145),(sx*70,-112)],D)
    c.ell(0,0,165,140,G);
    c.ell(-72,8,78,52,D); c.ell(72,8,78,52,D); c.ell(0,62,66,50,(226,226,226)); c.rect(-12,-130,24,110,D,10)
    bl=(t%2.6)<.12
    for sx in(-1,1):
        if bl: c.rect(sx*66-28,4,56,7,CREAM,3)
        else: c.ell(sx*66,6,30,30,CREAM); c.ell(sx*66+look*10,8,15,15,INK)
    c.ell(0,44,20,14,INK); c.line([(-22,80),(0,88),(22,80)],INK,6)
    if maker:
        c.rect(-95,235,190,120,YEL,20); c.rect(-70,255,100,40,INK,6); c.text(-20,276,'HI',30,TEAL,FM)
        for q in range(4): c.rect(-70+q*36,310,26,26,CREAM,6)
        c.rect(95,268,90,46,CREAM); c.text(140,291,'SNK',26,INK,FM)
    c.ell(-108,300,38,34,D); c.ell(92,340 if maker else 300,38,34,D)
def pim(c,x,y,k,t):
    c.at(x,y,k); COAT=(196,150,92); SK=(232,184,150)
    c.line([(-110,420),(90,250)],(120,130,140),14); c.line([(100,420),(-90,250)],(120,130,140),14)
    c.rect(-120,235,240,22,TEAL,8); c.rect(-135,20,20,230,(120,130,140),6)
    c.rect(-85,20,170,225,COAT,40); c.poly([(-30,20),(30,20),(0,90)],CREAM)
    c.rect(-70,225,170,50,INK,20); c.rect(62,235,44,170,INK,16); c.rect(56,392,90,34,(80,50,40),14)
    c.ell(0,-50,78,82,SK)
    c.rect(-120,-105,240,24,COAT,12); c.rect(-72,-175,144,80,COAT,30); c.rect(-72,-120,144,18,INK)
    bl=(t%1.9)<.14
    for sx in(-20,40):
        if bl: c.rect(sx-9,-48,18,5,INK,2)
        else: c.ell(sx,-46,9,11,INK)
    c.line([(0,-2),(26,-2)],INK,6)
    c.line([(60,70),(105,130),(150,110)],COAT,40); c.rect(138,74,46,58,CREAM,8)
def packet(c,x,y,k,name,sub=None,col=TEAL):
    c.at(x,y,k)
    c.rect(-230,-300,460,600,col,24)
    for s0 in(-300,268):
        c.rect(-230,s0,460,32,mix(col,INK,.35),8)
    c.ell(0,-150,105,90,YEL); c.ell(-30,-170,14,14,mix(YEL,INK,.4)); c.ell(35,-125,16,16,mix(YEL,INK,.4)); c.ell(15,-190,10,10,mix(YEL,INK,.4))
    h=200 if sub else 140
    c.rect(-200,20,400,h,CREAM,8)
    sz=100 if len(name)<6 else 78 if len(name)<8 else 54
    c.text(0,92,name,sz,INK,FM)
    if sub: c.text(0,178,sub,40,RED,FM)
def caption(im,lines,t,y=300,size=76):
    """lines: (start,end,text)"""
    d=ImageDraw.Draw(im)
    for a,b,tx in lines:
        if a<=t<b:
            f=font(FB,size); rows=tx.split('\n'); off=int((1-ease((t-a)/.22))*26)
            for i,r in enumerate(rows):
                d.text((W//2,y+i*int(size*1.16)+off),r,font=f,fill=CREAM,anchor='mm',stroke_width=9,stroke_fill=INK)
def tag(im,s='CASE 001'):
    d=ImageDraw.Draw(im); d.rounded_rectangle([W//2-135,160,W//2+135,216],8,fill=YEL); d.text((W//2,189),s,font=font(FM,46),fill=INK,anchor='mm')
def s1(t):
    c=C(NIGHT); k=.62+.06*t/5.5; sky(c,t); road(c)
    x=540-200*k; y=1570-770*k; machine(c,x,y,k,0); cable(c,x,y,k); return c,[(0,2.7,"There's a vending\nmachine on Route 9."),(2.7,9,"It isn't\nplugged in.")]
def s2(t):
    on=0 if t<1.9 else (1 if int(t*22)%3 else .25) if t<2.4 else 1
    c=C(NIGHT); sky(c,t); road(c); glow(c,540,1130,420,560,(150,110,70),.55*on)
    dr=None if t<3.3 else min(1,(t-3.3)/.4)
    sh=6*math.sin(t*70)*(1 if 3.7<t<3.95 else 0)
    machine(c,320+sh,790,1.05,on,dr); clock(c,540,690,.75,'3:07',t%1<.6)
    if dr==1: c.at(320+sh,790,1.05); c.rect(60,660,90,56,SN[1],8)
    return c,[(0,2.4,"But every night,\nat 3:07..."),(2.4,9,"...it lights up and\ndrops one snack.")]
def s3(t):
    c=C((38,30,52)); glow(c,540,1080,430,430,(110,80,90),.8)
    i=0 if t<2.9 else 1 if t<4.4 else 2
    t0=[0,2.9,4.4][i]; e=ease((t-t0)/.3)
    packet(c,540,1090+(1-e)*500,1.12,['DENISE','GARY',"GARY'S MOM"][i],col=[TEAL,(232,120,92),(170,140,210)][i])
    return c,[(0,2.7,"Each snack has\na name on it."),(2.7,9,"The next person to\nwalk by? Always them.")]
def s4(t):
    c=C(NIGHT); sky(c,t); road(c); machine(c,90,800,1.0,0); pim(c,740,1150,1.0,t)
    clock(c,290,700,.7,'3:06' if t<4 else '3:07',t%1<.6)
    return c,[(0,2.8,"So Detective Pim\nsat down to watch."),(2.8,9,"She brought coffee.\nShe did not blink. Much.")]
def s5(t):
    c=C((38,30,52)); glow(c,540,1080,430,430,(150,110,70),.8); e=ease(t/.3)
    packet(c,540,1090+(1-e)*500,1.12,'PIM','LOOK BEHIND ME' if t>1.9 else ' ',col=YEL if 0 else TEAL)
    return c,[(0,1.9,"This one was\nfor her."),(1.9,9,"And it had\ninstructions.")]
def s6(t):
    c=C(NIGHT); sky(c,t); road(c); glow(c,400,1130,420,560,(150,110,70),.55)
    e=ease((t-.5)/.45); raccoon(c,480+270*e,1190,.95,t,-1 if t>2.4 else 0)
    machine(c,110,790,1.05,1)
    return c,[(0,.9,"Behind it..."),(.9,3.2,"...a raccoon with\na label maker."),(3.2,9,"Case closed.")]
def s7(t):
    dark=t>5.3; c=C(INK if dark else (30,38,58))
    if not dark:
        glow(c,540,1080,430,430,(70,84,110),.7); raccoon(c,540,1060,1.45,t+.5,(1 if t>2.9 else 0))
        L=[(0,2.8,"\"I only do the labels,\"\nsaid the raccoon."),(2.8,5.3,"\"So... who does\nthe lights?\"")]
    else:
        u=t-5.3; on=0 if u<.7 else (1 if int(u*22)%3 else .2) if u<1.15 else 1
        glow(c,540,1130,380,520,(120,88,60),.6*on)
        if on>.1: machine(c,340,800,1.0,on); c.at(0,0,1)
        L=[(6.45,99,"CASE 001:\nSTILL OPEN")]
    return c,L
SC=[(s1,5.4),(s2,5.6),(s3,6),(s4,5.6),(s5,4.2),(s6,5.2),(s7,8.6)]
def frame(i,t):
    c,L=SC[i][0](t); im=c.im.reduce(S)
    if not(i==6 and t>5.3): tag(im)
    caption(im,L,t,size=72); return im
def render(i):
    n=round(SC[i][1]*FPS); out=f'out/s{i}.mp4'
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'out/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(frame(i,f/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'out/tmp{i}.mp4',out); return out
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter
    sr=44100; st=np.cumsum([0]+[s[1] for s in SC]); N=int(st[-1]*sr); T=np.arange(N)/sr; r=np.random.RandomState(1); a=np.zeros(N)
    def add(x,t,g): i=int(t*sr); x=x[:max(0,N-i)]; a[i:i+len(x)]+=x*g
    def tone(f,d,dec,h=(1,.4,.15)): q=np.arange(int(d*sr))/sr; return sum(g*np.sin(2*np.pi*f*(j+1)*q) for j,g in enumerate(h))*np.exp(-q*dec)*np.minimum(1,q*300)
    # crickets
    a+=.012*np.sin(2*np.pi*4300*T)*(np.sin(2*np.pi*28*T)>0)*((T%1.1)<.45)
    # sneaky plucked bass, 100 bpm; stops when the lights go out
    seq=[73.4,0,87.3,0,110,103.8,0,87.3,73.4,0,65.4,0,69.3,0,73.4,0]; b=.3; end=st[6]+5.3; j=0
    while j*b<end-.1:
        f=seq[j%16]
        if f: add(tone(f*1.0,.5,7,(1,.7,.4,.2)),j*b,.22)
        if j%4==2: add(r.randn(2200)*np.exp(-np.arange(2200)/350),j*b,.035)
        if j%32 in(20,23,26): add(tone({20:587,23:554,26:440}[j%32],.6,6),j*b,.05)
        j+=1
    def clunk(t):
        add(tone(62,.4,14),t,.7); n=r.randn(9000)*np.exp(-np.arange(9000)/1500); add(lfilter(*butter(2,900/22050),n),t,.6)
    def hum(t0,t1):
        q=np.arange(int((t1-t0)*sr))/sr; add((np.sin(2*np.pi*120*q)+.5*np.sin(2*np.pi*240*q))*np.minimum(1,np.minimum(q*20,(q[-1]-q)*20)),t0,.035)
    def buzz(t):
        for k in range(5): add(np.sign(np.sin(2*np.pi*120*np.arange(1800)/sr))*1.0,t+k*.1,.06)
    buzz(st[1]+1.9); hum(st[1]+2.4,st[2]); clunk(st[1]+3.7)
    for t in(st[2],st[2]+2.9,st[2]+4.4,st[4]): add(tone(330,.15,30),t+.05,.18)
    for t in(st[3]+4,): buzz(t); clunk(t+1)
    for k in range(6): add(r.randn(500)*np.exp(-np.arange(500)/90),st[4]+1.9+k*.07,.14)
    hum(st[5],st[6]); add(tone(220,.5,6),st[5]+.6,.12); add(tone(311,.5,6),st[5]+.75,.12)
    add(tone(294,.7,5),st[5]+3.2,.12); add(tone(440,.9,4),st[5]+3.4,.12)
    buzz(st[6]+6.0); hum(st[6]+6.45,st[7]); clunk(st[6]+7.3)
    a*=.89/np.abs(a).max(); wf.write('out/a.wav',sr,(a*32767).astype('int16'))
if __name__=='__main__':
    os.makedirs('out',exist_ok=True)
    if sys.argv[1]=='check':
        P=[(0,1),(0,4),(1,3.5),(1,5),(2,1),(2,5.5),(3,4.5),(4,3),(5,2),(6,1),(6,4),(6,8)]
        sh=Image.new('RGB',(6*360,2*640))
        for q,(i,t) in enumerate(P): sh.paste(frame(i,t).resize((360,640)),(q%6*360,q//6*640))
        sh.save('out/sheet.png')
    else:
        with Pool(2) as p: fs=p.map(render,range(7),chunksize=1)
        open('out/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(7))); audio()
        subprocess.check_call('ffmpeg -y -loglevel error -f concat -i out/l.txt -i out/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Mystery_Files_Case_001.mp4',shell=True)
