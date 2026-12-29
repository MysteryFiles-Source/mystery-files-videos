import sys, math, os, subprocess
from multiprocessing import Pool
import numpy as np
from PIL import Image, ImageDraw
import ep1
from ep1 import C,W,H,FPS,S,FB,FM,font,ease,mix,glow,CREAM,INK,YEL,TEAL,RED,raccoon,machine,SN
PINK=(255,92,160); LIME=(180,240,80); PUR=(92,50,190); BLU=(40,90,220); ORG=(255,140,50)
def rays(c,t,a,b,cy=1080):
    c.at(0,0,1); n=18
    for i in range(n):
        q=i*2*math.pi/n+t*.5; w=math.pi/n/1
        c.poly([(540,cy),(540+1900*math.cos(q),cy+1900*math.sin(q)),(540+1900*math.cos(q+w),cy+1900*math.sin(q+w))],b)
def moon(c,x,y,k,bites=1,face='shock',col=YEL,bg=None,t=0):
    c.at(x,y,k); c.ell(0,0,300,300,col)
    for a,b,r in((-150,-120,45),(-190,90,32),(40,190,40),(-20,-210,26)): c.ell(a,b,r,r,mix(col,INK,.18))
    if bites and bg:
        for a,b,r in((250,-170,95),(300,-60,85),(180,-255,75)): c.ell(a,b,r,r,bg)
    for sx in(-1,1):
        c.ell(sx*80-20,-30,48,58,CREAM); c.ell(sx*80-20+8*math.sin(t*9),-24,22,26,INK)
    if face=='shock': c.ell(-20,100,42,56,INK)
    else: c.line([(-80,90),(-20,120),(40,90)],INK,16)
def shades(c,x,y,k):
    c.at(x,y,k); c.rect(-150,-22,300,16,INK); c.rect(-140,-20,120,66,INK,16); c.rect(20,-20,120,66,INK,16); c.line([(-118,0),(-90,28)],CREAM,8); c.line([(42,0),(70,28)],CREAM,8)
def shoe(c,x,y): c.rect(x-40,y,130,56,CREAM,24); c.rect(x-40,y+40,136,20,RED,8); c.line([(x+5,y+8),(x+30,y+34)],PINK,9)
def pigeon(c,x,y,k,t):
    c.at(x,y,k); b=8*math.sin(t*14); G=(140,150,175)
    for sx in(-60,60):
        q=22*math.sin(t*14+(0 if sx<0 else math.pi)); c.line([(sx,190),(sx+q,300),(sx,420)],(240,180,140),44); shoe(c,sx,410)
    c.poly([(-160,60+b),(-330,130+b),(-170,180+b)],mix(G,INK,.3)); c.ell(0,70+b,200,160,G); c.ell(-30,80+b,120,90,mix(G,INK,.25))
    c.rect(60,-170+b,120,220,TEAL,55); c.ell(120,-190+b,98,92,G); c.poly([(205,-215+b),(300,-180+b),(205,-155+b)],ORG)
    c.ell(135,-205+b,36,36,CREAM); c.ell(146+6*math.sin(t*5),-205+b,16,16,INK); c.rect(38,-262+b,170,28,PINK,8)
def legs(c,x,y,k,t):
    c.at(x,y,k)
    for sx in(110,290):
        q=26*math.sin(t*12+sx); c.line([(sx,740),(sx+q,820),(sx,900)],(240,180,140),46); shoe(c,sx,890)
    b=6*math.sin(t*24); machine(c,x+b,y,k,1); c.at(x+b,y,k)
    for sx in(110,215): c.ell(sx,300,48,54,CREAM); c.ell(sx+10*math.sin(t*3),304,22,26,INK)
    c.line([(120,420),(205,420)],INK,14)
def crumbs(c,x,y,k):
    c.at(x,y,k)
    for a,b,r in((-70,105,16),(-25,128,12),(60,110,18),(95,75,11),(-100,70,10),(15,140,14)): c.ell(a,b,r,r,YEL)
# beats: (dur, caption, aura change, draw)
N=(20,18,60)
def b0(t):
    c=C(N); rays(c,t,N,(34,26,92)); moon(c,540,1100,1.15+.1*math.sin(t*6),1,'shock',YEL,N,t); return c
def b1(t):
    c=C(BLU); rays(c,t,BLU,mix(BLU,CREAM,.12)); moon(c,540,1130,1.05,0,'ok',YEL,None,t); ep1.clock(c,540,700,1.0,'9:41'); return c
def b2(t):
    c=C(PINK); moon(c,430,1200,1.75+.5*ease(t/.25),1,'shock',YEL,PINK,t); return c
def b3(t):
    c=C(PUR); rays(c,t,PUR,mix(PUR,PINK,.3)); raccoon(c,540,1060,1.4,1.0,0,False)
    e=ease((t-.35)/.3); shades(c,540,400+670*e,1.55); return c
def b4(t):
    c=C(LIME); rays(c,t,LIME,mix(LIME,CREAM,.35)); pigeon(c,520,1080,1.35,t); return c
def b5(t):
    c=C(BLU); pigeon(c,470,1150,1.45,t); return c
def b6(t):
    c=C(TEAL); rays(c,t,TEAL,mix(TEAL,CREAM,.25)); legs(c,320,700,1.1,t); return c
def b7(t):
    c=C(TEAL); legs(c,100,620,2.0,t); return c
def b8(t):
    c=C(PUR); rays(c,-t,PUR,mix(PUR,INK,.25)); c.at(0,0,1)
    r=np.random.RandomState(2)
    for i in range(26):
        x=r.randint(140,940); y=r.randint(820,1420); c.ell(x,y,*(r.randint(12,46),)*2,YEL)
    x=540+230*math.sin(t*3); y=1110+130*math.cos(t*4); c.line([(x+130,y+130),(x+300,y+330)],INK,60)
    for q,f in((205,INK),(178,(214,232,250))): c.ell(x,y,q,q,f)
    c.ell(x-20,y+10,90,82,YEL); c.ell(x+70,y-70,34,30,YEL); return c
def b9(t):
    z=1.4+1.0*ease(t/1.6); c=C((70,20,40)); raccoon(c,540,1100,z,1.0,math.sin(t*9),False); crumbs(c,540,1100,z); return c
def b10(t):
    c=C((58,26,96)); raccoon(c,540+14*math.sin(t*60),1080,1.75,1.0,0,False); crumbs(c,540,1080,1.75); return c
def b11(t):
    c=C(LIME); rays(c,t*3,LIME,mix(LIME,YEL,.6)); y=1150-abs(math.sin(t*8))*170; raccoon(c,540,y,1.3,1.0,0,False); crumbs(c,540,y,1.3); shades(c,540,y+8,1.45); return c
def b12(t):
    c=C(ORG); on=t<1.25; bg=ORG if on else N; c=C(bg)
    c.at(0,0,1)
    if on:
        for i in range(14):
            q=i*math.pi/7+t; c.line([(540+390*math.cos(q),1100+390*math.sin(q)),(540+500*math.cos(q),1100+500*math.sin(q))],YEL,34)
    moon(c,540,1100,1.1,0 if t<.7 else 1,'ok' if t<.7 else 'shock',(255,222,70) if on else (120,60,90),bg,t); return c
B=[(1.7,'BRO|WHO ATE|THE MOON',0,b0),(1.6,'it was FINE|at 9:41',0,b1),(1.6,'now it has|a BITE',0,b2),
(2.0,'Detective Raccoon|pulls up',500,b3),(1.9,'suspect 1:|pigeon with SHOES',0,b4),(2.1,'his alibi?|"it was LEG DAY"',-200,b5),
(1.9,'suspect 2:|this guy',0,b6),(2.0,'he just HUMS|very sus',-67,b7),(2.1,'then we checked|the CRUMBS',0,b8),
(2.3,'wait...|zoom in on|the detective',0,b9),(2.1,'BRO INVESTIGATED|HIMSELF',-999999,b10),(2.1,'case closed|he is NOT sorry',0,b11),(2.2,'hold on|who ate the SUN',0,b12)]
ST=np.cumsum([0]+[b[0] for b in B])
def aura(i): return sum(b[2] for b in B[:i])
def caption(im,s,t,dur,i):
    d=ImageDraw.Draw(im); rows=s.split('|'); words=sum(len(r.split()) for r in rows); k=0
    size=min(118,int(920/max(d.textlength(r.upper(),font=font(FB,100)) for r in rows)*100))
    y=300+size*.5
    for r in rows:
        ws=r.upper().split(); f=font(FB,size); sp=size*.28; tw=sum(d.textlength(w,font=f) for w in ws)+sp*(len(ws)-1); x=(W-tw)/2
        for w in ws:
            t0=k*.13; k+=1; lw=d.textlength(w,font=f)
            if t>=t0:
                p=ease((t-t0)/.13); g=font(FB,int(size*(1.25-.25*p))); hot=t<t0+.17 and k<=words
                d.text((x+lw/2,y),w,font=g,fill=YEL if hot else (255,255,255),anchor='mm',stroke_width=13,stroke_fill=INK)
            x+=lw+sp
        y+=size*1.15
def frame(i,t):
    dur,s,da,fn=B[i]; im=fn(t).im.reduce(S)
    z=1+.07*(1-ease(t/.18)); sh=(12*math.sin(t*90)*max(0,1-t/.22)) if t<.22 else 0
    if z>1.001 or sh:
        w,h=W/z,H/z; x=(W-w)/2+sh*(1-1/z)*3; y=(H-h)/2; im=im.resize((W,H),Image.BILINEAR,box=(max(0,x),y,min(W,max(0,x)+w),y+h))
    caption(im,s,t,dur,i); d=ImageDraw.Draw(im)
    a=aura(i)+(int(da*ease((t-.5)/.5)) if da and t>.5 else 0); txt=f'AURA {a:,}'
    f=font(FM,50); tw=d.textlength(txt,font=f); d.rounded_rectangle([W/2-tw/2-26,150,W/2+tw/2+26,222],36,fill=INK); d.text((W/2,187),txt,font=f,fill=LIME if a>=0 else (255,110,110),anchor='mm')
    if da and t>.5:
        e=ease((t-.5)/.25); d.text((W/2,1500-60*e),f'{da:+,} AURA',font=font(FB,int(60+36*e)),fill=LIME if da>0 else (255,70,70),anchor='mm',stroke_width=12,stroke_fill=INK)
    return im
def render(i):
    n=round(ST[i+1]*FPS)-round(ST[i]*FPS)
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','19','-preset','veryfast','-threads','1','-pix_fmt','yuv420p',f'out2/tmp{i}.mp4'],stdin=subprocess.PIPE)
    for f in range(n): p.stdin.write(frame(i,f/FPS).tobytes())
    p.stdin.close(); assert p.wait()==0; os.rename(f'out2/tmp{i}.mp4',f'out2/s{i}.mp4')
def audio():
    import scipy.io.wavfile as wf
    from scipy.signal import butter,lfilter
    sr=44100; T=ST[-1]; n=int(T*sr); a=np.zeros(n); r=np.random.RandomState(3)
    def add(x,t,g):
        i=int(t*sr)
        if i<n: x=x[:n-i]; a[i:i+len(x)]+=x*g
    q=lambda d:np.arange(int(d*sr))/sr
    def kick(): x=q(.28); return np.tanh(2.5*np.sin(2*np.pi*(48*x+9*(1-np.exp(-x*32))))*np.exp(-x*11))
    def bass(f,d): x=q(d); return np.tanh(3*np.sin(2*np.pi*f*x)*np.exp(-x*3.5))
    def hat(): return lfilter(*butter(2,7000/22050,'high'),r.randn(2600))*np.exp(-np.arange(2600)/420)
    def clap(): return lfilter(*butter(2,[900/22050,5000/22050],'band'),r.randn(7000))*np.exp(-np.arange(7000)/1300)
    def bell(f): x=q(.3); return (np.sin(2*np.pi*f*x)+.4*np.sin(2*np.pi*f*2.76*x))*np.exp(-x*13)
    b=60/150; mute=(ST[9]+.0,ST[10]); mel=[440,523,440,659,622,523,440,392]; j=0
    while j*b/2<T:
        t=j*b/2
        if not(mute[0]<=t<mute[1]):
            if j%8 in(0,3,6): add(kick(),t,.55); add(bass([55,55,65.4,49][(j//16)%4],.4),t,.3)
            if j%8==4: add(clap(),t,.6)
            add(hat(),t,.09 if j%2 else .15)
            if j%2==0: add(bell(mel[(j//2)%8]),t,.09)
        j+=1
    def blip(f,t):  # original gibberish voice, one syllable per word
        x=q(.115); s=np.sign(np.sin(2*np.pi*(f*x+18*x*x)))*.5+np.sin(2*np.pi*f*x); w=700+500*(r.rand()); s=lfilter(*butter(2,[w*.6/22050,w*2.4/22050],'band'),s); add(s*np.sin(np.pi*x/.115)**.5,t,.5)
    for i,(d,s,da,_) in enumerate(B):
        base={5:330,6:150,7:120}.get(i,215)
        for k,w in enumerate(s.replace('|',' ').split()): blip(base*(1+.25*r.rand()),ST[i]+k*.13+.01)
        x=q(.16); add(r.randn(len(x))*np.sin(np.pi*x/.16)*.5,max(0,ST[i]-.08),.12)
        if da>0: [add(bell(f),ST[i]+.5+k*.07,.25) for k,f in enumerate((660,880,1320))]
        if da<0: x=q(.5); add(np.tanh(2*np.sin(2*np.pi*(300*x-240*x*x)))*np.exp(-x*4),ST[i]+.5,.22)
    x=q(ST[10]-ST[9]); add(np.sin(2*np.pi*(120*x+90*x*x))*(x/x[-1])**2,ST[9],.3)
    add(np.tanh(4*bass(41,1.2)),ST[10],.5)
    for u in(.7,): add(clap(),ST[12]+u,1.0)
    a=np.tanh(a*1.1); a*=.89/np.abs(a).max(); wf.write('out2/a.wav',sr,(a*32767).astype('int16'))
if __name__=='__main__':
    os.makedirs('out2',exist_ok=True)
    if sys.argv[1]=='check':
        sh=Image.new('RGB',(7*300,2*533))
        for i in range(len(B)): sh.paste(frame(i,B[i][0]-.15).resize((300,533)),(i%7*300,i//7*533))
        sh.save('out2/sheet.png')
    else:
        with Pool(2) as p: p.map(render,range(len(B)),chunksize=1)
        open('out2/l.txt','w').write(''.join(f"file 's{i}.mp4'\n" for i in range(len(B)))); audio()
        subprocess.check_call('ffmpeg -y -loglevel error -f concat -i out2/l.txt -i out2/a.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 192k -shortest -movflags +faststart Mystery_Files_Case_002.mp4',shell=True)
