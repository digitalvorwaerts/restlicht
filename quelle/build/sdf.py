# Hände und Autokarosserien als Abstandsfelder -> Netz (Marching Cubes), danach vereinfacht build/pack.mjs
import numpy as np,json
from skimage.measure import marching_cubes
V=lambda *a:np.array(a,'f4')
def cap(p,a,b,r0,r1=None):
  r1=r0 if r1 is None else r1;pa=p-a;ba=b-a;h=np.clip((pa@ba)/(ba@ba),0,1);return np.linalg.norm(pa-h[...,None]*ba,axis=-1)-(r0+(r1-r0)*h)
def box(p,c,h,r,R=None):
  q=p-c
  if R is not None:q=q@R
  q=np.abs(q)-(np.array(h,'f4')-r);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def smin(a,b,k):h=np.clip(.5+.5*(b-a)/k,0,1);return b+(a-b)*h-k*h*(1-h)
def rot(ax,t):
  c,s=np.cos(t),np.sin(t);return np.array({'x':[[1,0,0],[0,c,-s],[0,s,c]],'y':[[c,0,s],[0,1,0],[-s,0,c]],'z':[[c,-s,0],[s,c,0],[0,0,1]]}[ax],'f4')
def grid(f,lo,hi,h):
  ax=[np.arange(l,u,h,'f4') for l,u in zip(lo,hi)];D=np.empty([len(a) for a in ax],'f4')
  for i in range(0,len(ax[0]),24):
    P=np.stack(np.meshgrid(ax[0][i:i+24],ax[1],ax[2],indexing='ij'),-1);D[i:i+24]=f(P)
  v,t,_,_=marching_cubes(D,0,spacing=(h,)*3);v=v+np.array(lo,'f4');return v.astype('f4'),t[:,::-1].astype('u4')
def fold(p,a,b,amp,n,ph): # Stofffalten quer zum Ärmel
  ba=b-a;L=np.linalg.norm(ba);u=ba/L;s=(p-a)@u;q=p-a-s[...,None]*u;an=np.arctan2(q@np.cross(u,V(0,1,0)),q[...,1]);return amp*(np.sin(s*n+1.7*np.sin(an*1.+ph)+ph)*.6+.4*np.sin(s*n*1.83+2.3*np.sin(an*2+ph*2)))*np.clip(s/.06,0,1)
def finger(P,p,r):
  d=None
  for a,b,ra,rb in zip(P[:-1],P[1:],r[:-1],r[1:]):
    e=cap(p,V(*a),V(*b),ra,rb);d=e if d is None else smin(d,e,.004)
  for a,ra in zip(P[1:-1],r[1:-1]):d=np.minimum(d,0*d+d)-0 if 0 else smin(d,np.linalg.norm(p-V(*a),axis=-1)-ra*1.06,.003) # Gelenkwulst
  return d
def arm(p,w,e,ph):
  w=V(*w);e=V(*e);u=(e-w)/np.linalg.norm(e-w);c=w+u*.055;cuff=cap(p,c,c+u*.030,.0385,.040);sl=cap(p,c+u*.012,e,.0395,.056)-fold(p,c,e,.0021,120,ph);return smin(cuff,sl,.004),cap(p,w-u*.01,c+u*.02,.0275,.031)
def right(p,mat=False):
  F=[]
  for k,y in enumerate((-.058,-.080,-.101)):
    s=(y+.035)*.39;r=(.0112,.0108,.0100,.0092);r=[q*(1-.06*k) for q in r];F.append(finger([(.034,y+.004,.050+s),(.0325,y,.004+s),(.010,y-.002,-.0265+s),(-.0215,y-.001,-.010+s)],p,r))
  F.append(finger([(.036,-.036,.052),(.0335,-.030,.006),(.0215,-.027,-.026),(.004,-.030,-.040)],p,(.0114,.0106,.0098,.0088)))
  d=F[0]
  for f in F[1:]:d=smin(d,f,.0035)
  palm=box(p,V(.030,-.072,.073),(.0155,.043,.031),.013,rot('x',-.34)@rot('y',-.18));d=smin(d,palm,.011)
  th=finger([(.022,-.052,.094),(.001,-.030,.088),(-.0225,-.0235,.058),(-.0265,-.0245,.026)],p,(.0165,.0135,.0112,.0098));d=smin(d,th,.010)
  sl,wr=arm(p,(.040,-.098,.110),(.135,-.300,.420),.4);d=smin(d,wr,.020)
  pl=np.minimum.reduce([box(p,V(.0455,-.037-.0215*k,.040+(.0215*k)*.39),(.0035,.0088,.0125),.003,rot('x',-.34)) for k in range(4)]);st=cap(p,V(.043,-.105,.118),V(.050,-.120,.140),.0315,.0325)
  return combine(p,d,sl,pl,st,mat)
def left(p,mat=False):
  F=[]
  for k,z in enumerate((-.318,-.341,-.364,-.386)):
    r=[q*(1-.03*k) for q in(.0112,.0108,.0100,.0090)];F.append(finger([(.013,-.061,z+.006),(.0375,-.050,z),(.0425,-.021,z-.003),(.0300,.002,z-.004)],p,r))
  d=F[0]
  for f in F[1:]:d=smin(d,f,.0035)
  palm=box(p,V(-.008,-.0585,-.350),(.032,.0145,.044),.013,rot('z',-.10));d=smin(d,palm,.011)
  th=finger([(-.022,-.063,-.312),(-.040,-.047,-.326),(-.0445,-.020,-.350),(-.0375,.002,-.372)],p,(.0160,.0132,.0112,.0098));d=smin(d,th,.010)
  sl,wr=arm(p,(-.034,-.082,-.290),(-.215,-.330,.090),1.9);d=smin(d,wr,.022)
  pl=np.minimum.reduce([box(p,V(.0365,-.0640,-.318-.0226*k),(.0118,.0035,.0085),.003,rot('z',.62)) for k in range(4)]);u=V(-.40,-.55,.84);u=u/np.linalg.norm(u);c=V(-.034,-.082,-.290)+u*.016;st=cap(p,c,c+u*.022,.0315,.0325)
  return combine(p,d,sl,pl,st,mat)
def combine(p,d,sl,pl,st,mat):
  g=.00045*np.sin(p[...,0]*2600)*np.sin(p[...,1]*2600+p[...,2]*2600);d=d+g*0
  if mat:
    q=np.stack([d,sl,pl,st],-1);return q.argmin(-1)
  return np.minimum(np.minimum(smin(d,sl,.002),pl),st)
def grad(f,v,e):return np.stack([f(v+V(*(e if i==k else 0 for i in range(3))))-f(v-V(*(e if i==k else 0 for i in range(3)))) for k in range(3)],-1)
# --- Fahrzeuge: Seitenprofil (z nach vorn negativ), Breite je Höhe, Radkästen
def poly(p,P): # 2D-Abstand zu Vieleck
  P=np.array(P,'f4');d=((p-P[0])**2).sum(-1);s=np.ones(p.shape[:-1],'f4');n=len(P)
  for i in range(n):
    j=(i-1)%n;e=P[j]-P[i];w=p-P[i];t=np.clip((w@e)/(e@e),0,1);b=w-t[...,None]*e;d=np.minimum(d,(b**2).sum(-1));c=np.stack([p[...,1]>=P[i][1],p[...,1]<P[j][1],e[0]*w[...,1]>e[1]*w[...,0]]);s=np.where(c.all(0)|(~c).all(0),-s,s)
  return s*np.sqrt(d)
CARS={
 'limousine':dict(L=[(-2.22,.34),(-2.24,.62),(-2.12,.74),(-1.15,.93),(-.95,.95),(1.45,.98),(2.12,.96),(2.22,.80),(2.22,.36),(2.1,.24),(-2.1,.22)],C=[(-1.02,.90),(-.28,1.40),(.05,1.445),(.75,1.43),(1.02,1.36),(1.62,.94)],w=.885,ax=(-1.38,1.32),top=.62),
 'kombi':dict(L=[(-2.16,.40),(-2.18,.74),(-2.04,.92),(-1.12,1.08),(-.9,1.10),(1.9,1.13),(2.12,1.10),(2.18,.9),(2.18,.42),(2.06,.30),(-2.04,.28)],C=[(-1.0,1.05),(-.36,1.62),(-.05,1.68),(1.45,1.66),(1.74,1.60),(2.02,1.08)],w=.915,ax=(-1.36,1.36),top=.68),
 'transporter':dict(L=[(-2.50,.38),(-2.53,.80),(-2.42,1.02),(-1.92,1.20),(-1.7,1.22),(2.45,1.22),(2.5,1.1),(2.5,.42),(2.4,.32),(-2.4,.30)],C=[(-2.02,1.12),(-1.30,1.98),(-1.05,2.08),(2.32,2.10),(2.46,2.02),(2.49,1.12)],w=.97,ax=(-1.62,1.52),top=.84)}
def car(c):
  def f(p):
    x=np.abs(p[...,0]);y=p[...,1];z=p[...,2];q=np.stack([z,y],-1);zl=c['L'][1][0];zr=c['L'][7][0]
    e=np.maximum(0,np.maximum((zl+.55-z)/.55,(z-(zr-.45))/.45));w=c['w']-.16*e**2.2-.035*np.clip((y-.72)/.4,0,1)**2-.05*np.clip((.5-y)/.3,0,1)**2
    lo=poly(q,c['L'])-.0;lo=-smin(-(lo),-(x-w),.09);h=np.clip((y-.95)/(c['C'][3][1]-.95),0,1);wc=c['w']-.045-(c['w']-.045-c['top'])*h**1.25
    up=poly(q,c['C'])-.0;up=-smin(-up,-(x-wc),.085);d=smin(lo,up,.05)
    for a in c['ax']:
      r=np.hypot(z-a,y-.33);d=-smin(-d,np.maximum(r-.385,.52-x),.022);d=smin(d,np.maximum(np.abs(r-.405)-.012,np.abs(x-(w-.012))-.016),.03) # Radlauf
    ch=np.abs(y-(.70 if c['w']<.95 else .86));d=d-.010*np.exp(-(ch/.03)**2)*(x>w-.12) # Sicke
    return d
  return f
import sys
out={}
def add(n,f,lo,hi,h,mat=None):
  v,t=grid(f,lo,hi,h);print(n,len(v),len(t));v.tofile(f'/tmp/sdf_{n}.v');t.tofile(f'/tmp/sdf_{n}.t');out[n]=1
if __name__=='__main__' and len(sys.argv)<2:
  add('rechts',right,(-.06,-.36,-.07),(.21,.02,.47),.0021);add('links',left,(-.29,-.40,-.42),(.07,.03,.15),.0021)
  for n,c in CARS.items():add(n,car(c),(-1.1,.1,-2.7),(1.1,2.3,2.7),.017)
elif len(sys.argv)>1: # Normalen nach dem Vereinfachen exakt aus dem Feld
  F={'rechts':(right,.0008),'links':(left,.0008),**{n:(car(c),.012) for n,c in CARS.items()}}
  for n,(f,e) in F.items():
    v=np.fromfile(f'/tmp/dez_{n}.v','f4').reshape(-1,3);g=grad(f,v,e);g/=np.maximum(np.linalg.norm(g,axis=1,keepdims=True),1e-9);m=f(v,True) if n in('rechts','links') else np.zeros(len(v));np.concatenate([g,m[:,None]],1).astype('f4').tofile(f'/tmp/dez_{n}.n')
