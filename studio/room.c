/* Small path tracer for realistic indoor "camera footage" (case 007). Signed distance fields, real bounced light, soft shadows,
   motion blur, guided denoise. Built by ep7.py with: gcc -Ofast -march=native -shared -fPIC room.c -o room.so -lm */
#include <math.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
typedef struct{float x,y,z;}v3;
#define I static inline __attribute__((always_inline))
I v3 V(float x,float y,float z){v3 a={x,y,z};return a;}
I v3 add(v3 a,v3 b){return V(a.x+b.x,a.y+b.y,a.z+b.z);} I v3 sub(v3 a,v3 b){return V(a.x-b.x,a.y-b.y,a.z-b.z);}
I v3 mul(v3 a,float s){return V(a.x*s,a.y*s,a.z*s);} I v3 had(v3 a,v3 b){return V(a.x*b.x,a.y*b.y,a.z*b.z);}
I float dot(v3 a,v3 b){return a.x*b.x+a.y*b.y+a.z*b.z;} I float len(v3 a){return sqrtf(dot(a,a));} I v3 nrm(v3 a){return mul(a,1/(len(a)+1e-9f));}
I v3 crs(v3 a,v3 b){return V(a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x);} I float cl(float x,float a,float b){return x<a?a:x>b?b:x;}
I v3 mix(v3 a,v3 b,float t){return add(mul(a,1-t),mul(b,t));}
I float mn(float a,float b){return a<b?a:b;} I float mx(float a,float b){return a>b?a:b;}
I float smin(float a,float b,float k){float h=mx(k-fabsf(a-b),0)/k;return mn(a,b)-h*h*k*.25f;} I float smax(float a,float b,float k){return -smin(-a,-b,k);}
I float ell(v3 p,v3 r){float a=len(V(p.x/r.x,p.y/r.y,p.z/r.z)),b=len(V(p.x/(r.x*r.x),p.y/(r.y*r.y),p.z/(r.z*r.z)));return b<1e-6f?-mn(r.x,mn(r.y,r.z)):a*(a-1)/b;}
I float box(v3 p,v3 b,float r){v3 q=V(fabsf(p.x)-b.x+r,fabsf(p.y)-b.y+r,fabsf(p.z)-b.z+r);return len(V(mx(q.x,0),mx(q.y,0),mx(q.z,0)))+mn(mx(q.x,mx(q.y,q.z)),0)-r;}
I float cap(v3 p,v3 a,v3 b,float r1,float r2){v3 pa=sub(p,a),ba=sub(b,a);float h=cl(dot(pa,ba)/(dot(ba,ba)+1e-9f),0,1);return len(sub(pa,mul(ba,h)))-(r1+(r2-r1)*h);}
I float hsh(int x,int y,int z){uint32_t n=x*374761393u+y*668265263u+z*2147483647u;n=(n^(n>>13))*1274126177u;return ((n^(n>>16))&65535)/65535.f;}
static float noi(float x,float y,float z){int i=floorf(x),j=floorf(y),k=floorf(z);x-=i;y-=j;z-=k;x=x*x*(3-2*x);y=y*y*(3-2*y);z=z*z*(3-2*z);float o=0;
 for(int a=0;a<2;a++)for(int b=0;b<2;b++)for(int c=0;c<2;c++)o+=hsh(i+a,j+b,k+c)*(a?x:1-x)*(b?y:1-y)*(c?z:1-z);return o;}
/* ---- figure: joints 22*3, head axes 9, then values ---- */
#define NF 112
enum{PEL,CHE,NEC,HEA,SHL,SHR,ELL,ELR,WRL,WRR,HIL,HIR,KNL,KNR,ANL,ANR,TOL,TOR,FIL,FIR,NOL,NOR_};
typedef struct{v3 j[22];v3 hx,hy,hz;float th,hs,ar,lr,hair,skirt,smile,fl,chestw,collar;v3 top,bot,skin,hcol,shoe;float on;float pad[11];
 v3 c;float R;v3 tx,ty,tz,bx,by,bz;v3 hl[2],hn[2],hs_[2];}Fig;
#define MAXF 3
static __thread Fig G[MAXF];static __thread int nF;
static __thread float S[64];static __thread const float*TEX;static __thread int TW,TH_;
/* S: 0 scene, 1-3 table pos, 4-12 table axes, 13-15 bowl pos, 16-18 pendant pos(opening centre), 19 held grape on, 20-22 grape, 23 chair x, 24 chair z, 25 time, 26 chair tipped */
static void prep(Fig*f){v3 lo=f->j[0],hi=lo;for(int i=0;i<20;i++){v3 a=f->j[i];lo=V(mn(lo.x,a.x),mn(lo.y,a.y),mn(lo.z,a.z));hi=V(mx(hi.x,a.x),mx(hi.y,a.y),mx(hi.z,a.z));}
 f->c=mul(add(lo,hi),.5f);f->R=len(sub(hi,lo))*.5f+.2f*mx(1,f->hs);
 f->tx=nrm(sub(f->j[SHR],f->j[SHL]));v3 u=nrm(sub(f->j[NEC],f->j[CHE]));f->tz=nrm(crs(f->tx,u));f->ty=crs(f->tz,f->tx);
 f->bx=nrm(sub(f->j[HIR],f->j[HIL]));u=nrm(sub(f->j[CHE],f->j[PEL]));f->bz=nrm(crs(f->bx,u));f->by=crs(f->bz,f->bx);
 for(int k=0;k<2;k++){f->hl[k]=nrm(sub(f->j[FIL+k],f->j[WRL+k]));v3 n=f->j[NOL+k];f->hs_[k]=nrm(crs(f->hl[k],n));f->hn[k]=crs(f->hs_[k],f->hl[k]);}}
I v3 loc(v3 p,v3 o,v3 x,v3 y,v3 z){p=sub(p,o);return V(dot(p,x),dot(p,y),dot(p,z));}
static float headf(const Fig*f,v3 p,int*m){float s=f->hs;v3 q=mul(loc(p,f->j[HEA],f->hx,f->hy,f->hz),1/s);float b=len(q)-.17f;if(b>.12f){*m=0;if(f->hair<1.5f)return b*s;}
 v3 a=V(fabsf(q.x),q.y,q.z);float d=ell(sub(q,V(0,.035f,-.012f)),V(.075f,.09f,.095f));d=smin(d,ell(sub(q,V(0,-.035f,.022f)),V(.056f,.084f,.068f)),.045f);
 d=smin(d,len(sub(q,V(0,-.1f,.06f)))-.018f,.045f);d=smin(d,len(sub(a,V(.044f,-.014f,.052f)))-.02f,.04f);
 d=smin(d,cap(a,V(.012f,.034f,.085f),V(.05f,.032f,.066f),.008f,.006f),.03f);
 d=smax(d,-(ell(sub(a,V(.031f,.012f,.098f)),V(.02f,.013f,.018f))),.02f);
 d=smin(d,cap(q,V(0,.026f,.088f),V(.0008f,-.02f,.1115f),.0062f,.0098f),.016f);d=smin(d,len(sub(a,V(.011f,-.024f,.096f)))-.0075f,.01f);
 float w=.0225f+.0055f*f->smile,ly=q.y+.055f-f->smile*4.2f*q.x*q.x;
 d=smin(d,ell(V(q.x,ly-.006f,q.z-.086f),V(w,.006f,.009f)),.01f);d=smin(d,ell(V(q.x,ly+.007f,q.z-.085f),V(w*.85f,.007f,.009f)),.01f);
 if(a.x<w*1.05f)d+=.005f*expf(-(ly*ly)/(.0016f*.0016f))*(q.z>.05f);
 d=smin(d,ell(sub(a,V(.077f,.0f,-.004f)),V(.009f,.029f,.017f)),.008f);*m=1;
 {float ey=q.y-.0115f+8.f*(a.x-.031f)*(a.x-.031f)*(q.y>.0115f?1:-1);float ld=smax(len(sub(a,V(.031f,.012f,.0750f)))-.0147f,.0044f-fabsf(ey),.002f);d=smin(d,ld,.005f);}
 float e=len(sub(a,V(.031f,.012f,.0755f)))-.0128f;if(e<d){d=e;*m=2;}
 float st=b<-.02f?.0035f*noi(q.x*260,q.y*40,q.z*120)+.006f*noi(q.x*60,q.y*18,q.z*50):0;float h;
 if(f->hair<1.5f){h=ell(sub(q,V(.0f,.048f,-.02f)),V(.084f,.094f,.101f))-st*1.5f;h=smin(h,ell(sub(q,V(-.012f+.5f*(q.y-.11f),.118f,.045f)),V(.062f,.024f,.046f))-st*1.2f,.03f);float jag=b<-.02f?.022f*(noi(q.x*85,1.5f,2)-.5f)+.014f*(noi(q.x*210,4.5f,2)-.5f):0;float fr=q.z-(.064f+jag-.25f*mx(0,.07f-q.y)-.9f*mx(0,.045f-q.y));h=smax(h,mn(fr,.5f),.012f);h=smax(h,-(q.y+.055f),.01f);}
 else{h=ell(sub(q,V(0,.04f,-.022f)),V(.09f,.1f,.108f));h=smin(h,ell(sub(q,V(0,-.12f,-.05f)),V(.088f,.16f,.058f)),.07f);h-=st*1.6f+.004f*sinf(q.x*130+6*noi(q.x*30,q.y*9,q.z*30));float fr=q.z-(.05f+.02f*(q.y>.07f));h=smax(h,fr,.02f);}
 if(h<d){d=h;*m=3;}return d*s;}
static float handf(const Fig*f,int k,v3 p){v3 w=f->j[WRL+k];float L=len(sub(f->j[FIL+k],w));v3 q=mul(loc(p,w,f->hs_[k],f->hl[k],f->hn[k]),1/L);float side=k?1:-1;q.x*=side;
 float fat=f->fl;float d=box(sub(q,V(0,.26f,0)),V(.2f,.24f,.05f),.05f);d=smin(d,cap(q,V(0,-.05f,0),V(0,.12f,0),.125f,.14f),.1f);float c=f->pad[0];
 for(int i=0;i<4;i++){float x=-.155f+i*.103f,l=(i==0?.43f:i==1?.5f:i==2?.47f:.36f);float sp=(x)*.35f;v3 a=V(x,.47f,0),b=V(x+sp*.5f,.47f+l*.5f,c*.14f+.02f),e=V(x+sp*.8f,.47f+l*(1-.35f*c),c*.42f+.03f);d=smin(d,mn(cap(q,a,b,.052f*fat,.046f*fat),cap(q,b,e,.047f*fat,.036f*fat)),.022f);}
 d=smin(d,mn(cap(q,V(-.17f,.14f,.02f),V(-.3f,.38f,.08f+.1f*c),.075f,.056f*fat),cap(q,V(-.3f,.38f,.08f+.1f*c),V(-.27f+.1f*c,.6f,.14f+.25f*c),.055f*fat,.042f*fat)),.05f);return d*L;}
/* material codes per figure: 1 skin 2 eye 3 hair 4 top 5 bottom 6 shoe 7 collar */
static float figd(const Fig*f,v3 p,int*m){const v3*j=f->j;float t=f->th;int hm;float d=headf(f,p,&hm);*m=hm?hm:1;
 float nk=cap(p,j[NEC],add(j[HEA],add(mul(f->hy,-.06f*f->hs),mul(f->hz,-.015f*f->hs))),.056f*t,.05f*f->hs);if(hm<=1)d=smin(d,nk,.03f);else d=mn(d,nk);
 v3 q=loc(p,j[CHE],f->tx,f->ty,f->tz);float c=ell(q,V(.165f*f->chestw,.235f*t,.115f*t));v3 b=loc(p,j[PEL],f->bx,f->by,f->bz);
 float pv=ell(b,V(.165f*t,.13f*t,.125f*t));float ab;{v3 u=sub(j[PEL],j[CHE]);v3 e=add(j[PEL],mul(u,f->collar>1.5f?.30f:-.05f));v3 pa=sub(p,j[CHE]),ba=sub(e,j[CHE]);float h=cl(dot(pa,ba)/dot(ba,ba),0,1);v3 r=sub(pa,mul(ba,h));float x=dot(r,f->bx),y=dot(r,f->by),z=dot(r,f->bz);ab=(len(V(x*.78f,y,z))-(f->collar>1.5f?.125f+.022f*h:.118f+.012f*h)*t)*.95f;}c=smin(c,ab,.12f);
 c=smin(c,cap(p,j[SHL],j[SHR],.062f*t,.062f*t),.1f);c=smin(c,cap(p,mix(j[CHE],j[NEC],.6f),j[NEC],.09f*t,.066f*t),.07f);
 for(int k=0;k<2;k++){float ar=f->ar;float u=cap(p,j[SHL+k],j[ELL+k],.06f*ar,.049f*ar);v3 cu=mix(j[ELL+k],j[WRL+k],.86f);u=smin(u,cap(p,j[ELL+k],cu,.05f*ar,.037f*ar),.03f);c=smin(c,u,.045f);
  float w=cap(p,cu,j[WRL+k],.03f*ar,.026f*ar);float bh=len(sub(p,mix(j[WRL+k],j[FIL+k],.5f)))-.75f*len(sub(j[FIL+k],j[WRL+k]));if(bh<.04f)w=smin(w,handf(f,k,p),.012f);else w=mn(w,bh);if(w<d){d=w;*m=1;}}
 c=smin(c,pv,.08f);
 if(c<.03f){float fold=.0016f*sinf(q.y*60+5*sinf(q.x*17+q.z*9)+7*noi(p.x*7,p.y*7,p.z*7))+.007f*noi(p.x*13,p.y*9,p.z*13);c+=fold;}
 float l=pv+.004f;for(int k=0;k<2;k++){float lr=f->lr;float u=cap(p,j[HIL+k],j[KNL+k],.088f*lr,.066f*lr);u=smin(u,cap(p,j[KNL+k],j[ANL+k],.066f*lr,.05f*lr),.025f);l=smin(l,u,.05f);
  float s=cap(p,j[ANL+k],add(j[ANL+k],V(0,-.02f,0)),.042f*t,.045f*t);s=smin(s,cap(p,add(j[ANL+k],V(0,-.025f,0)),j[TOL+k],.042f*t,.034f*t),.03f);if(s<d){d=s;*m=6;}}
 if(f->skirt>0){v3 r=sub(p,j[PEL]);float y=cl(-r.y/(j[PEL].y),0,1);float rr=.14f*t+f->skirt*y;l=mn(l,mx((sqrtf(r.x*r.x+r.z*r.z)-rr-.012f*sinf(atan2f(r.z,r.x)*11))*.7f,r.y-.05f));}
 if(l<.03f)l+=.0014f*sinf(p.y*44+6*noi(p.x*9,p.y*6,p.z*9))+.008f*noi(p.x*11,p.y*8,p.z*11);
 if(l<d){d=l;*m=5;}if(c<d){d=c;*m=4;}
 if(f->pad[1]>.5f&&(*m==4||*m==5)&&f->skirt<=0){float hem=-.085f+.006f*sinf(b.x*40);if(*m==4&&b.y<hem)*m=5;else if(*m==5&&b.y>hem&&fabsf(b.z)<.17f)*m=4;if(fabsf(b.y-hem)<.006f&&fabsf(b.z)<.17f)d-=.0015f;}
 if(f->collar>0){float r=cap(p,add(j[NEC],mul(f->ty,.0f)),add(j[NEC],mul(f->ty,.028f*t)),.068f*t,.064f*t);if(r<d){d=r;*m=7;}}
 return d;}
static float figb(const Fig*f,v3 p){const v3*j=f->j;float t=f->th,d=cap(p,j[PEL],j[CHE],.21f*t,.23f*t*mx(1,f->chestw));d=mn(d,cap(p,j[CHE],j[NEC],.22f*t,.14f*t));d=mn(d,len(sub(p,j[HEA]))-.175f*f->hs-(f->hair>1.5f?.08f*f->hs:0));
 for(int k=0;k<2;k++){d=mn(d,cap(p,j[SHL+k],j[ELL+k],.085f,.075f));d=mn(d,cap(p,j[ELL+k],j[WRL+k],.075f,.07f));float h=len(sub(j[FIL+k],j[WRL+k]));d=mn(d,len(sub(p,mix(j[WRL+k],j[FIL+k],.5f)))-.75f*h);
  d=mn(d,cap(p,j[HIL+k],j[KNL+k],.13f,.1f));d=mn(d,cap(p,j[KNL+k],j[ANL+k],.1f,.08f));d=mn(d,cap(p,j[ANL+k],j[TOL+k],.07f,.06f));}
 if(f->skirt>0){v3 r=sub(p,j[PEL]);d=mn(d,mx(sqrtf(r.x*r.x+r.z*r.z)-.16f-f->skirt,r.y-.07f));}return d;}
/* room materials: 10 wall 11 floor 12 ceiling 13 wood(table) 14 white trim 15 glass/ceramic 16 grape 17 shade 18 bulb 19 photo 20 frame 21 curtain 22 sideboard 23 balloon gold 24 chair 25 plant 26 backdrop 27 black */
#define U(D,M) {float _d=(D);if(_d<d){d=_d;*id=M;}}
static const float GR[9][3]={{0,.03,0},{.035,.032,.01},{-.03,.032,.02},{.008,.033,-.035},{-.025,.034,-.022},{.03,.036,-.022},{.005,.056,.005},{-.02,.055,.0},{.022,.056,-.008}};
static float chair(v3 p,int*id){float b=box(sub(p,V(0,.48f,0)),V(.24f,.5f,.24f),0);if(b>.15f)return b;float d=box(sub(p,V(0,.45f,0)),V(.2f,.018f,.2f),.012f);v3 a=V(fabsf(p.x),p.y,p.z);
 d=mn(d,cap(a,V(.17f,.44f,-.17f),V(.19f,.01f,-.19f),.017f,.012f));d=mn(d,cap(a,V(.17f,.94f,.2f),V(.19f,.01f,.19f),.017f,.013f));d=mn(d,box(sub(p,V(0,.86f,.195f)),V(.18f,.05f,.01f),.008f));d=mn(d,box(sub(p,V(0,.68f,.195f)),V(.18f,.025f,.008f),.006f));return d;}
static float map(v3 p,int*id){float d=1e9f;*id=0;int m;
 if(S[0]>.5f){U(p.y,26);U(5.f-p.z,26);d=smin(p.y,5.f-p.z,1.5f);*id=26;}
 else{
 U(p.y,11);U(2.6f-p.y,12);U(4.9f-p.z,10);U(1.95f-p.x,10);U(p.x+1.95f,10);U(p.z+.6f,10);
 float bb=4.9f-p.z;if(bb>.62f)U(bb-.5f,10)else{U(box(sub(p,V(0,.05f,4.9f)),V(2,.05f,.015f),.004f),14);
  U(box(sub(p,V(-.42f,1.62f,4.89f)),V(.215f,.275f,.016f),.004f),20);U(box(sub(p,V(-.42f,1.62f,4.876f)),V(.185f,.245f,.006f),.001f),19);
  float sb=box(sub(p,V(-.55f,.42f,4.66f)),V(.62f,.4f,.22f),.008f);if(sb<.3f){float g=mn(fabsf(p.x+.55f)-.003f,fabsf(p.y-.6f)-.003f);sb=mx(sb,-mx(g,-(p.z-4.445f)));
   U(sb,22);U(box(sub(p,V(-.55f,.825f,4.655f)),V(.64f,.014f,.235f),.005f),13);v3 h=V(fabsf(p.x+.55f)-.07f,p.y-.68f,p.z-4.425f);U(len(h)-.013f,27);}else U(sb,22);
  float vb=box(sub(p,V(-.95f,1.05f,4.62f)),V(.2f,.28f,.2f),0);if(vb<.06f){U(cap(p,V(-.95f,.86f,4.62f),V(-.95f,.98f,4.62f),.06f,.075f),15);
   for(int i=0;i<9;i++){float a=i*2.4f,l=.12f+.03f*(i%3);v3 b=V(-.95f,.98f,4.62f),e=V(-.95f+cosf(a)*l,1.16f+.035f*(i%4),4.62f+sinf(a)*l*.9f);U(cap(p,b,e,.004f,.003f),25);v3 q=sub(p,e);U(ell(q,V(.045f,.03f,.045f)),25);}}else U(vb+.03f,25);
  U(cap(p,V(-.2f,.84f,4.6f),V(-.2f,1.03f,4.6f),.036f,.034f),28);U(cap(p,V(-.2f,1.03f,4.6f),V(-.2f,1.14f,4.6f),.018f,.013f),28);
  float cx=p.x-1.1f;if(cx>-.75f){float w=.02f*sinf(p.x*62)+.012f*sinf(p.x*27+1);float cu=box(sub(p,V(1.18f,1.32f,4.78f+w)),V(.55f,1.22f,.018f),.01f)*.6f;U(cu,21);U(cap(p,V(.5f,2.56f-.0f,4.78f),V(1.9f,2.56f,4.78f),.014f,.014f),27);}}
 float ba=p.y>1.1f?len(sub(p,V(1.05f,2.05f,4.35f)))-.85f:1e3f;if(ba>500);else if(ba<.1f){static const float B[4][3]={{.62,2.38,4.3},{.9,2.34,4.45},{1.22,2.37,4.2},{1.5,2.33,4.45}};for(int i=0;i<4;i++){v3 q=sub(p,V(B[i][0],B[i][1],B[i][2]));U(ell(q,V(.145f,.175f,.145f)),i&1?29:23);U(cap(q,V(0,-.18f,0),V(.03f*sinf(i*2.f),-.95f,.02f),.0022f,.0022f),27);}}else U(ba,23);
 /* table */
 v3 tp=V(S[1],S[2],S[3]);v3 q=loc(p,tp,V(S[4],S[5],S[6]),V(S[7],S[8],S[9]),V(S[10],S[11],S[12]));float tb=box(sub(q,V(0,.38f,0)),V(.74f,.4f,.47f),0);
 if(tb<.2f){U(box(sub(q,V(0,.745f,0)),V(.72f,.018f,.45f),.006f),13);v3 a=V(fabsf(q.x),q.y,fabsf(q.z));U(box(sub(a,V(0,.69f,.38f)),V(.64f,.038f,.011f),.002f),13);U(box(sub(a,V(.64f,.69f,0)),V(.011f,.038f,.38f),.002f),13);U(cap(a,V(.655f,.7f,.39f),V(.67f,.01f,.405f),.027f,.018f),13);}else U(tb,13);
 v3 bp=sub(p,V(S[13],S[14],S[15]));float bo=len(bp)-.16f;if(bo<.08f){float r=sqrtf(bp.x*bp.x+bp.z*bp.z);float sh=fabsf(ell(sub(bp,V(0,.085f,0)),V(.118f,.083f,.118f)))-.004f;U(mx(sh,bp.y-.075f)*.8f,15);U(mx(r-.045f,fabsf(bp.y-.005f)-.006f),15);
  for(int i=0;i<9;i++){U(len(sub(bp,V(GR[i][0]*1.1f,GR[i][1]*1.1f,GR[i][2]*1.1f)))-.0165f,16);}}else U(bo,15);
 if(S[27]>0){v3 g=sub(p,V(S[28],S[29],S[30]));float gb=len(sub(g,V(0,.07f,0)))-.12f;if(gb<.05f){float r=sqrtf(g.x*g.x+g.z*g.z);U(mx(fabsf(r-.031f-.05f*g.y)-.0018f,fabsf(g.y-.062f)-.058f),30);U(mx(r-.032f,fabsf(g.y-.005f)-.005f),30);}else U(gb,30);}
 /* dropped grapes on the floor */
 if(p.y<.3f){static const float D[3][2]={{-.48,2.62},{.31,2.5},{.55,2.9}};for(int i=0;i<3;i++)U(len(sub(p,V(D[i][0],.0155f,D[i][1])))-.0155f,16);}else U(p.y-.1f,16);
 if(S[19]>0)U(len(sub(p,V(S[20],S[21],S[22])))-.0155f*S[19],16);
 /* chairs */
 {v3 c=sub(p,V(S[23],0,S[24]));float a=S[26];c=V(c.x*cosf(a)+c.z*sinf(a),c.y,-c.x*sinf(a)+c.z*cosf(a));U(chair(c,id),24);c=sub(p,V(S[33],0,S[34]));c=V(c.z,c.y,c.x);U(chair(c,id),24);}
 /* pendant */
 {v3 o=V(S[16],S[17],S[18]);v3 top=V(S[31],2.6f,S[32]);v3 ax=nrm(sub(top,o));v3 r=sub(p,o);float h=dot(r,ax),rr=len(sub(r,mul(ax,h)));float bb=mx(rr-.2f,fabsf(h-.07f)-.14f);
  if(bb<.1f){float t=cl(h/.15f,0,1);float R=.175f-.125f*t*t;float s=mx(fabsf(rr-R)*.5f-.0025f,fabsf(h-.075f)-.075f);U(s,17);U(mx(rr-.056f,fabsf(h-.15f)-.005f),17);U(len(sub(r,mul(ax,.055f)))-.036f,18);}else U(bb,17);U(cap(p,add(o,mul(ax,.15f)),top,.004f,.004f),27);}
 }
 for(int i=0;i<nF;i++){float b=len(sub(p,G[i].c))-G[i].R;if(b>.1f){U(b,1);continue;}if(d<.0f)break;b=figb(&G[i],p);if(b>.1f||b>d){U(b,1);continue;}float e=figd(&G[i],p,&m);U(e,100+i*10+m);}
 return d;}
#define a_(x) fabsf(x)
static v3 col(v3 p,v3 n,int id,float*gl){*gl=0;
 if(id>=100){Fig*f=&G[(id-100)/10];int m=id%10;if(m==1){*gl=.03f;v3 q=mul(loc(p,f->j[HEA],f->hx,f->hy,f->hz),1/f->hs);v3 s=mul(f->skin,.90f+.12f*noi(p.x*60,p.y*60,p.z*60)+.1f*noi(p.x*190,p.y*190,p.z*190));s=had(s,mix(V(1.05f,.93f,.9f),V(.97f,1.02f,1.0f),noi(p.x*34,p.y*34,p.z*34)));if(f->hair<1.5f&&len(q)<.17f)s=had(s,mix(V(1,1,1),V(.80f,.80f,.84f),cl((-.03f-q.y)*40,0,1)*cl((q.y+.125f)*40,0,1)*(.6f+.5f*noi(p.x*420,p.y*420,p.z*420))));
   float w=.0225f+.0055f*f->smile,ly=q.y+.055f-f->smile*4.2f*q.x*q.x;if(len(q)<.17f&&q.z>.04f){if(fabsf(q.x)<w*1.1f&&fabsf(ly)<.0125f)s=had(s,V(.88f,.70f,.67f));if(fabsf(q.x)<w*1.1f&&fabsf(ly)<.0018f)s=mul(s,.25f);
    float ex=fabsf(q.x)-.031f,ey=q.y-.012f;float r=sqrtf(ex*ex*.5f+ey*ey);if(r<.02f)s=mul(s,.72f+.28f*(r/.02f));float by=q.y-.037f+ex*ex*9;if(fabsf(ex)<.02f&&fabsf(by)<.0036f)s=mix(s,f->hcol,.45f+.4f*noi(q.x*500,q.y*300,1));{float nx=fabsf(q.x)-.0068f,ny=q.y+.0295f;if(nx*nx+ny*ny*2<.0000085f&&q.z>.09f)s=mul(s,.3f);}s=had(s,mix(V(1,1,1),V(1.06f,.86f,.84f),cl(1-len(V(a_(q.x)-.045f,q.y+.018f,0))/.03f,0,1)));}return s;}
  if(m==2){v3 q=mul(loc(p,f->j[HEA],f->hx,f->hy,f->hz),1/f->hs);float ex=fabsf(q.x)-.031f,ey=q.y-.012f;float r=sqrtf(ex*ex+ey*ey);*gl=.06f;return r<.0026f?V(.01f,.01f,.01f):r<.0062f?V(.09f,.06f,.04f):V(.62f,.58f,.54f);}
  if(m==3){float s=noi(p.x*300,p.y*30,p.z*300);*gl=.03f;*gl=.05f;return mul(f->hcol,.5f+1.3f*s);}
  if(m==4){v3 q=loc(p,f->j[CHE],f->tx,f->ty,f->tz);float k=.5f+.5f*sinf(q.x*420)*sinf(q.y*300);return mul(f->top,.84f+.12f*k+.12f*noi(p.x*30,p.y*30,p.z*30));}
  if(m==5)return mul(f->bot,.85f+.2f*noi(p.x*200,p.y*200,p.z*200)+.08f*noi(p.x*9,p.y*9,p.z*9));if(m==6)return mul(f->shoe,.85f+.25f*noi(p.x*90,p.y*90,p.z*90));return V(.72f,.72f,.7f);}
 switch(id){
 case 10:{float s=.97f+.05f*noi(p.x*2,p.y*2,p.z*2)+.03f*noi(p.x*90,p.y*90,p.z*90);return mul(V(.56f,.55f,.49f),s);}
 case 11:{float w=.13f;int i=floorf(p.x/w);float off=hsh(i,3,1)*1.3f;int k=floorf((p.z+off)/1.3f);float fx=p.x/w-i,fz=(p.z+off)/1.3f-k;float t=hsh(i,k,7);float g=noi(p.x*55,t*50,p.z*3.5f)*.6f+noi(p.x*160,t*9,p.z*7)*.4f;v3 c=mix(V(.25f,.14f,.07f),V(.40f,.25f,.135f),.35f*t+.65f*g);if(fx<.018f||fx>.982f||fz<.002f||fz>.998f)c=mul(c,.35f);*gl=.055f;
   for(int a=0;a<2;a++){float s=a?.11f:.17f;int u=floorf(p.x/s),v=floorf(p.z/s);if(hsh(u,v,40+a)>.8f){float cx=(u+.25f+.5f*hsh(u,v,50))*s,cz=(v+.25f+.5f*hsh(u,v,51))*s;float an=hsh(u,v,52)*6.3f;float x=p.x-cx,z=p.z-cz;float X=x*cosf(an)+z*sinf(an),Z=-x*sinf(an)+z*cosf(an);if(fabsf(X)<.011f&&fabsf(Z)<.006f){float h=hsh(u,v,53);*gl=.1f;return h<.5f?V(.62f,.43f,.12f):h<.75f?V(.62f,.6f,.56f):V(.07f,.07f,.09f);}}}return c;}
 case 12:return V(.68f,.67f,.64f);
 case 13:{float g=noi(p.x*4,p.y*40,p.z*46)*.6f+noi(p.x*9,p.y*90,p.z*140)*.4f;*gl=.05f;return mix(V(.17f,.085f,.04f),V(.33f,.185f,.09f),g);}
 case 14:return V(.66f,.65f,.62f);case 15:*gl=.05f;return V(.62f,.63f,.64f);
 case 16:*gl=.06f;return V(.30f,.42f,.10f);case 17:{*gl=.03f;return V(.05f,.055f,.06f);}
 case 19:{int x=cl((p.x+.605f)/.37f*TW,0,TW-1),y=cl((1.865f-p.y)/.49f*TH_,0,TH_-1);const float*t=TEX+3*(y*TW+x);*gl=.04f;return V(t[0],t[1],t[2]);}
 case 20:*gl=.04f;return V(.10f,.06f,.035f);case 21:return mul(V(.20f,.24f,.27f),.9f+.15f*noi(p.x*200,p.y*200,1));
 case 22:return V(.40f,.42f,.40f);case 23:*gl=.28f;return V(.60f,.40f,.13f);case 29:*gl=.2f;return V(.62f,.6f,.57f);case 24:{float g=noi(p.x*60,p.y*8,p.z*60);*gl=.04f;return mix(V(.20f,.11f,.055f),V(.30f,.17f,.085f),g);}
 case 25:return V(.06f,.13f,.045f);case 26:return mul(V(.30f,.34f,.40f),.8f+.5f*noi(p.x*1.3f,p.y*1.3f,2));case 27:return V(.03f,.03f,.03f);case 28:*gl=.1f;return V(.03f,.07f,.035f);case 30:*gl=.3f;return V(.45f,.47f,.47f);}
 return V(.5f,.5f,.5f);}
static __thread uint32_t sd;I float rnd(){sd^=sd<<13;sd^=sd>>17;sd^=sd<<5;return (sd>>8)*(1.f/16777216);}
static float march(v3 o,v3 d,float mxd,int*id,int st){float t=.002f;int i;for(int k=0;k<st;k++){float e=map(add(o,mul(d,t)),&i);if(e<.0004f+.0006f*t){*id=i;return t;}t+=e*.93f;if(t>mxd)break;}*id=0;return t>mxd?1e9f:(*id=i,t);}
static int occl(v3 o,v3 d,float mxd){float t=.004f;int i;for(int k=0;k<70;k++){float e=map(add(o,mul(d,t)),&i);if(e<.0008f&&i!=18&&i!=30)return 1;if(i==18||i==30)e=mx(e,.02f);t+=mx(e,.0025f);if(t>mxd)return 0;}return 0;}
static v3 norm_(v3 p,float e){int i;float a=map(add(p,V(e,-e,-e)),&i),b=map(add(p,V(-e,-e,e)),&i),c=map(add(p,V(-e,e,-e)),&i),d=map(add(p,V(e,e,e)),&i);return nrm(V(a-b-c+d,-a-b+c+d,-a+b-c+d));}
typedef struct{v3 p;float r;v3 c;}Li;static __thread Li LI[4];static __thread int nL;static __thread v3 AMB,FWD;
static v3 direct(v3 p,v3 n,v3 v,float gl,int all){v3 o=V(0,0,0);int a=0,b=nL;float w=1;if(!all&&nL>1){a=(int)(rnd()*nL);if(a>=nL)a=nL-1;b=a+1;w=nL;}
 for(int i=a;i<b;i++){v3 r=V(rnd()-.5f,rnd()-.5f,rnd()-.5f);v3 q=add(LI[i].p,mul(nrm(r),LI[i].r));v3 l=sub(q,p);float D=len(l);l=mul(l,1/D);float c=dot(n,l);if(c<=0)continue;if(occl(add(p,mul(n,.003f)),l,D-.045f))continue;float k=c/(D*D+.02f)*w;if(LI[i].r<.01f)k*=.25f+.75f*expf(-6.f*(1-mx(0,-dot(l,FWD))));v3 h=nrm(sub(l,v));float s=gl>0?powf(mx(dot(n,h),0),90)*gl*14:0;o=add(o,mul(LI[i].c,k*(1+s)));}return o;}
static v3 cosd(v3 n){float a=rnd()*6.28318f,z=rnd()*2-1,s=sqrtf(mx(0,1-z*z));return nrm(add(n,mul(V(s*cosf(a),s*sinf(a),z),.999f)));}
#define EM V(9.f,6.6f,4.1f)
/* C: 0-2 pos,3-11 axes right up fwd,12 focal,13 fish,14 lens radius,15 focus dist; figs for shutter open and close; out: rgb irradiance, albedo, normal+depth */
void render(float*out,int W,int H,int spp,int seed,const float*C,const float*s0,const float*s1,const float*f0,const float*f1,int nf,const float*L,int nl,const float*amb,const float*tex,int tw,int th,int y0,int y1){
 TEX=tex;TW=tw;TH_=th;nF=nf;nL=nl;AMB=V(amb[0],amb[1],amb[2]);
 float*irr=calloc(W*H*3,4),*alb=calloc(W*H*3,4),*nd=calloc(W*H*4,4),*var=calloc(W*H,4);
 for(int s=0;s<spp;s++){float u=(s+.5f)/spp;for(int i=0;i<64;i++)S[i]=s0[i]+(s1[i]-s0[i])*u;
  for(int k=0;k<nf;k++){float*g=(float*)&G[k];for(int i=0;i<NF;i++)g[i]=f0[k*NF+i]+(f1[k*NF+i]-f0[k*NF+i])*u;prep(&G[k]);}
  for(int i=0;i<nl;i++){LI[i].p=V(L[i*7],L[i*7+1],L[i*7+2]);LI[i].r=L[i*7+3];LI[i].c=V(L[i*7+4],L[i*7+5],L[i*7+6]);}
  if(S[0]<.5f){v3 o=V(S[16],S[17],S[18]);v3 ax=nrm(sub(V(S[31],2.6f,S[32]),o));LI[0].p=add(o,mul(ax,.05f));}
  const float*c=C;v3 o0=V(c[0],c[1],c[2]),R=V(c[3],c[4],c[5]),UP=V(c[6],c[7],c[8]),F=V(c[9],c[10],c[11]);FWD=nrm(sub(F,mul(UP,.22f)));
  for(int y=0;y<H;y++)for(int x=0;x<W;x++){int q=y*W+x;sd=(uint32_t)(q*9781u+s*6271u*131u+seed*26699u)|1;for(int k=0;k<4;k++)rnd();
   float px=(x+rnd()-W*.5f)/(H*.5f),py=-(y+rnd()-H*.5f)/(H*.5f);float r2=px*px+py*py,k=1+c[13]*r2;v3 d=nrm(add(add(mul(R,px*k),mul(UP,py*k)),mul(F,c[12])));v3 o=o0;
   if(c[14]>0){float a=rnd()*6.283f,r=sqrtf(rnd())*c[14];v3 fp=add(o,mul(d,c[15]/mx(dot(d,F),.2f)));o=add(o,add(mul(R,r*cosf(a)),mul(UP,r*sinf(a))));d=nrm(sub(fp,o));}
   int id;float t=march(o,d,12,&id,140);v3 I_=V(0,0,0),A=V(1,1,1),n=V(0,0,0);
   if(t<1e8f){if(id==18){I_=EM;}else{v3 p=add(o,mul(d,t));n=norm_(p,.0007f+.0004f*t);if(dot(n,d)>0)n=mul(n,-1);float gl;A=col(p,n,id,&gl);I_=direct(p,n,d,gl,1);I_=add(I_,AMB);
     v3 po=add(p,mul(n,.004f));float fr=gl>0?gl+(1-gl)*powf(1-mx(-dot(n,d),0),5)*.55f:0;v3 w;int spec=0;
     /* diffuse bounce, plus a separate blurred reflection for glossy things */
     for(int pass=0;pass<(fr>.02f?2:1);pass++){spec=pass;if(spec){w=sub(d,mul(n,2*dot(n,d)));w=nrm(add(w,mul(V(rnd()-.5f,rnd()-.5f,rnd()-.5f),id==23||id==29?.06f:.16f)));if(dot(w,n)<=0)continue;}else w=cosd(n);
      int i2;float t2=march(po,w,9,&i2,70);if(t2>1e8f)continue;v3 e;if(i2==18)e=spec?EM:V(0,0,0);else{v3 p2=add(po,mul(w,t2));v3 n2=norm_(p2,.002f);if(dot(n2,w)>0)n2=mul(n2,-1);float g2;v3 a2=col(p2,n2,i2,&g2);v3 l=direct(p2,n2,w,0,0);e=had(a2,add(l,AMB));
        if(!spec&&rnd()<.5f){v3 w3=cosd(n2);int i3;v3 p3o=add(p2,mul(n2,.004f));float t3=march(p3o,w3,7,&i3,45);if(t3<1e8f&&i3!=18){v3 p3=add(p3o,mul(w3,t3));v3 n3=norm_(p3,.003f);if(dot(n3,w3)>0)n3=mul(n3,-1);float g3;v3 a3=col(p3,n3,i3,&g3);e=add(e,mul(had(a2,had(a3,add(direct(p3,n3,w3,0,0),AMB))),2));}}}
      float m=mx(e.x,mx(e.y,e.z));if(m>4)e=mul(e,4/m);if(spec){I_=add(I_,V(e.x*fr/(A.x+.02f),e.y*fr/(A.y+.02f),e.z*fr/(A.z+.02f)));}else I_=add(I_,e);}
    }}else A=V(0,0,0);
   irr[q*3]+=I_.x;irr[q*3+1]+=I_.y;irr[q*3+2]+=I_.z;alb[q*3]+=A.x;alb[q*3+1]+=A.y;alb[q*3+2]+=A.z;nd[q*4]+=n.x;nd[q*4+1]+=n.y;nd[q*4+2]+=n.z;nd[q*4+3]+=mn(t,20);}}
 float k=1.f/spp;for(int i=0;i<W*H*3;i++){irr[i]*=k;alb[i]*=k;}for(int i=0;i<W*H*4;i++)nd[i]*=k;
 /* edge-aware a-trous denoise of the light only, so textures stay sharp */
 float*tmp=malloc(W*H*12);static const float K[3]={.375f,.25f,.0625f};for(int it=0;it<4;it++){int st=1<<it;float sc=spp>=24?2.2f:1.3f;for(int y=0;y<H;y++)for(int x=0;x<W;x++){int q=y*W+x;float lq=irr[q*3]*.3f+irr[q*3+1]*.6f+irr[q*3+2]*.1f;float w=0,a=0,b=0,c=0;for(int j=-2;j<=2;j++)for(int i=-2;i<=2;i++){int X=x+i*st,Y=y+j*st;if(X<0||Y<0||X>=W||Y>=H)continue;int r=Y*W+X;
     float dn=nd[q*4]*nd[r*4]+nd[q*4+1]*nd[r*4+1]+nd[q*4+2]*nd[r*4+2];float dz=fabsf(nd[q*4+3]-nd[r*4+3]);float lr=irr[r*3]*.3f+irr[r*3+1]*.6f+irr[r*3+2]*.1f;float e=fabsf(lq-lr)/(.25f*sqrtf(lq+.002f)+.01f)*sc*(1+it*.5f)*.5f;
     float g=K[abs(i)]*K[abs(j)]*expf(-e-mx(0,1-dn)*18-dz*14/(.3f+st*.25f));w+=g;a+=g*irr[r*3];b+=g*irr[r*3+1];c+=g*irr[r*3+2];}w=1/(w+1e-9f);tmp[q*3]=a*w;tmp[q*3+1]=b*w;tmp[q*3+2]=c*w;}memcpy(irr,tmp,W*H*12);}
 for(int i=0;i<W*H*3;i++)out[i]=irr[i]*alb[i];free(irr);free(alb);free(nd);free(var);free(tmp);}
int figsize(){return NF;}
