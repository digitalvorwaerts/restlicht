# Hautbild: Farbe, Rauheit und Höhenrelief in der Ruhelage der Hand, Bildpunkt für Bildpunkt aus der 3D-Lage berechnet
import numpy as np,cv2,pickle,sys
from scipy.spatial import cKDTree
from scipy.ndimage import distance_transform_edt
P,F,U,W,bn,B,nail,vid=pickle.load(open('build/haende/netz.pkl','rb'));N=int(sys.argv[1]) if len(sys.argv)>1 else 1536
nrm=lambda v:v/np.linalg.norm(v);r=np.random.RandomState(5);S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1));V=lambda *a:np.array(a,float)
from basis import cc
P1,F1,U1,W1,NA=cc(P,F,U,np.column_stack([W,nail.astype(float)]));P2,F2,U2,W2,_=cc(P1,F1,U1,W1)
def normalen(P,F):
  n=np.zeros_like(P);f=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
  for k in range(4):np.add.at(n,F[:,k],f)
  return n/np.linalg.norm(n,axis=1,keepdims=True)
N2=normalen(P2,F2)
# Lagebild: 3D-Punkt und Normale je Bildpunkt
M=np.zeros((N,N,6),np.float32);nl=np.zeros((N,N),np.float32);hit=np.zeros((N,N),bool);A=np.hstack([P2,N2,W2[:,-1:]])
for f in range(len(F2)):
  u=U2[f]*N-.5
  for t in((0,1,2),(0,2,3)):
    a,b,c=u[list(t)];x0,y0=np.floor(np.min([a,b,c],0)).astype(int)-1;x1,y1=np.ceil(np.max([a,b,c],0)).astype(int)+1;x0=max(x0,0);y0=max(y0,0);x1=min(x1,N-1);y1=min(y1,N-1);X,Y=np.meshgrid(np.arange(x0,x1+1),np.arange(y0,y1+1));d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    if abs(d)<1e-12:continue
    v=((X-a[0])*(c[1]-a[1])-(Y-a[1])*(c[0]-a[0]))/d;w=((b[0]-a[0])*(Y-a[1])-(b[1]-a[1])*(X-a[0]))/d;m=(v>=-.02)&(w>=-.02)&(v+w<=1.02);q=F2[f][list(t)];z=A[q[0]]*(1-v-w)[...,None]+A[q[1]]*v[...,None]+A[q[2]]*w[...,None];M[Y[m],X[m]]=z[m][:,:6];nl[Y[m],X[m]]=z[m][:,6];hit[Y[m],X[m]]=1
print('belegt',hit.mean())
idx=np.where(hit);p=M[idx][:,:3].astype(float);n=M[idx][:,3:].astype(float);n/=np.linalg.norm(n,axis=1,keepdims=True);na=nl[idx]
# Rauschen im Raum
def rausch(q,f,o=3,seed=0):
  s=0;a=1;t=0
  for k in range(o):
    g=np.random.RandomState(seed+k*17).rand(64,64,64);x=q*f*2**k+k*7.3;i=np.floor(x).astype(int);u=x-i;u=u*u*(3-2*u);v=0
    for d in range(8):
      e=[(d>>j)&1 for j in range(3)];w=1
      for j in range(3):w=w*(u[:,j] if e[j] else 1-u[:,j])
      v=v+w*g[(i[:,0]+e[0])%64,(i[:,1]+e[1])%64,(i[:,2]+e[2])%64]
    s=s+a*v;t+=a;a*=.55
  return s/t
def zellen(q,d,seed): # Hautfelderung: Abstand zur Zellgrenze (Voronoi)
  lo,hi=q.min(0)-d,q.max(0)+d;rr=np.random.RandomState(seed);G=np.stack(np.meshgrid(*[np.arange(a,b,d) for a,b in zip(lo,hi)],indexing='ij'),-1).reshape(-1,3);G=G+rr.rand(*G.shape)*d*.95;t0=cKDTree(q[::7]);G=G[t0.query(G,k=1,distance_upper_bound=d*2.2)[0]<d*2.2];D=cKDTree(G).query(q,k=2)[0];return (D[:,1]-D[:,0])/d
h=np.zeros(len(p));rot=np.zeros(len(p));dunkel=np.zeros(len(p));adr=np.zeros(len(p))
n1=rausch(p,90,3,1);n2=rausch(p,350,3,2);n3=rausch(p,28,3,3)
handr=np.where(W2[:,:0].sum(1)>=0)[0]
ruecken=S(.15,-.35,n[:,2]);palm=S(-.1,.35,n[:,2]);unterarm=S(.0,-.03,p[:,1])
RAD={1:.0112,2:.0098,3:.0100,4:.0095,5:.0084}
# Daumen-Nagelrichtung
dn1=nrm(np.mean([np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]]) for q in F if nail[q].all() and np.linalg.norm(P[q].mean(0)-B['finger1-3'][1])<.03],0))
Wt=W2[:,:-1];tree=cKDTree(P2);_,near=tree.query(p);fw=np.array([Wt[near][:,[bn.index(f'finger{f}-{k}') for k in(1,2,3)]].sum(1) for f in range(1,6)])
tip=np.zeros(len(p));xi=0
for f in range(1,6):
  g=fw[f-1];g=np.where(g>.35,1,0)
  for k in(1,2,3):
    c,e=B[f'finger{f}-{k}'];pr=B[f'finger{f}-{k-1}'][0] if k>1 else (B[f'metacarpal{f-1}'][0] if f>1 else B['wrist'][0]);d=nrm(nrm(e-c)+nrm(c-pr));dor=dn1 if f==1 else V(0,0,-1);dor=nrm(dor-(dor@d)*d);sd=np.cross(d,dor);q=p-c;l=q@d;s=q@sd;t=n@dor;R=RAD[f];loc=g if k>1 else (S(.028,.018,np.linalg.norm(q,axis=1)))
    up=S(.05,.6,t);un=S(-.05,-.55,t);wob=(n1-.5)*.0030+(n2-.5)*.0009
    if k==1 and f==1:continue
    if k==1: # Knöchel: weiches Relief, feine Querfalten
      e_=np.exp(-(l**2+s**2)/(.0095**2))*up;a=l*1.0+wob*1.6;h-=e_*(np.abs(np.cos(a*1500))**7)*.10e-3;rot+=e_*.75
      u_=np.exp(-((l-.020+wob)/.0011)**2)*S(.020,.012,np.abs(s))*un;h-=u_*.40e-3;dunkel+=u_*.6
      continue
    sp=.0070 if k==2 else .0045;bog=(s/R)**2*(.0022 if k==2 else .0012)*np.sign(l) # Falten bilden Bögen um das Gelenk
    a=l-bog*np.clip(np.abs(l)/.004,0,1)+wob*.9;e_=np.exp(-(l/sp)**2)*up*loc;st=2050 if k==2 else 2700
    fal=(1-np.abs(np.sin(a*st/2+n2*.9)))**3.2*(.55+.9*n2)
    h-=e_*fal*(.34e-3 if k==2 else .20e-3);h+=e_*(.10e-3);rot+=e_*(.95 if k==2 else .6);dunkel+=e_*fal*.75
    u_=0 # Beugefalten auf der Innenseite
    for o in((-.0011,.0013) if k==2 else (0,)):u_=u_+np.exp(-((l-o+wob*.6)/.00048)**2)
    u_=u_*un*loc;h-=u_*.42e-3;dunkel+=u_*.8;rot+=np.exp(-(l/.004)**2)*un*loc*.35
  c,e=B[f'finger{f}-3'];l=(p-e)@nrm(e-c);tip=np.maximum(tip,S(-.018,-.002,l)*fw[f-1])
# Sehnen und Adern auf dem Handrücken
seh=np.zeros(len(p));w0=V(.002,.018,0)
def linie(pts,wd):
  pts=np.array(pts,float);D=np.full(len(p),9.)
  for a,b in zip(pts,pts[1:]):
    u=np.clip(((p[:,:2]-a)@(b-a))/((b-a)@(b-a)),0,1);D=np.minimum(D,np.linalg.norm(p[:,:2]-(a+u[:,None]*(b-a)),axis=1))
  return np.exp(-(D/wd)**2)
for i in(1,2,3,4):k=B[f'metacarpal{i}'][1][:2];seh=np.maximum(seh,linie([w0[:2]*.6+V(k[0]*.12,.006),k*.97],.0026)*S(.012,.045,p[:,1])*S(k[1]+.004,k[1]-.012,p[:,1]))
seh*=ruecken
pf=[[(-.020,-.09),(-.017,-.045),(-.013,-.01),(-.016,.018),(-.010,.040),(-.016,.060),(-.019,.082)],[(-.010,.040),(.000,.055),(.004,.074),(.0225,.092)],[(-.016,.060),(-.004,.066),(.004,.074)],[(.020,-.085),(.021,-.04),(.024,-.005),(.019,.025),(.024,.050),(.019,.072),(.0225,.092)],[(.019,.025),(.006,.030),(-.010,.040)],[(-.016,.018),(-.028,.045),(-.024,.068),(-.030,.08)]]
def glatt(q):
  q=np.array(q);t=np.arange(len(q));T=np.linspace(0,len(q)-1,len(q)*7);from scipy.interpolate import CubicSpline;z=CubicSpline(t,q)(T);return z+np.stack([np.sin(T*5.1+q[0,0]*900),np.cos(T*4.3+q[0,1]*700)],1)*.0007
for i,q in enumerate(pf):adr=np.maximum(adr,linie(glatt(q),.0017 if i in(0,3) else .0013)*(.75+.5*n1))
adr*=ruecken*S(.092,.078,p[:,1])
# Handlinien
for q in ([(.034,.074),(.018,.068),(.004,.050),(.002,.022)],[(.036,.077),(.016,.070),(-.006,.060),(-.026,.050)],[(-.034,.076),(-.012,.082),(.004,.090),(.016,.098)]):
  D=linie(glatt(q)+0,.0009)*palm;h-=D*.35e-3;dunkel+=D*.6
z1=zellen(p*[1,1.25,1],.00105,3);z2=zellen(p,.0021,4)
fein=1-S(0,.20,z1);grob=1-S(0,.13,z2);glat=1-np.clip(na*1.5,0,1)
h-=(fein*.045e-3*(.55+.9*ruecken)+grob*.05e-3*(.3+ruecken))*glat
rl=p[:,1]*0+np.sin((np.linalg.norm(p-0,axis=1)+(n1-.5)*.004)*13500)*palm*.012e-3;h+=rl*glat
weich=dict(seh=seh*.75e-3,adr=adr*.24e-3) # weiches Relief
# --- Farbe (sRGB-nahe Werte, danach linear gerechnet)
C=np.tile(V(.715,.548,.462),(len(p),1));mix=lambda a,b,t:a*(1-t[:,None])+np.asarray(b)*t[:,None]
C=mix(C,V(.760,.570,.495),palm*.75);C=mix(C,V(.675,.490,.395),S(.45,.75,n3)*ruecken*.55)
C=mix(C,V(.735,.440,.380),np.clip(rot,0,1)*.42);C=mix(C,V(.765,.470,.420),np.clip(tip,0,1)*.50)
C=mix(C,V(.560,.480,.440),adr*.17);C=mix(C,V(.76,.44,.35),S(.50,.72,rausch(p,140,3,9))*.22);C=mix(C,V(.62,.41,.29),S(.70,.80,rausch(p,520,2,11))*ruecken*.35)
C*=(.94+.12*n2)[:,None];C=mix(C,V(.50,.27,.20),np.clip(dunkel,0,1)*.52);C*=(1-.10*fein*glat-.05*grob*glat)[:,None]
rau=.50+.10*(n2-.5)+.10*ruecken-.05*tip+.12*np.clip(dunkel,0,1)
# Nägel
for f in range(1,6):
  c,e=B[f'finger{f}-3'];d=nrm(e-c);m=(na>.02)&(fw[f-1]>.3)
  if not m.any():continue
  ctr=p[na>.9][fw[f-1][na>.9]>.3];mid=ctr.mean(0);dor=nrm(n[(na>.9)&(fw[f-1]>.3)].mean(0));d=nrm(d-(d@dor)*dor);sd=np.cross(d,dor);L=np.abs((ctr-mid)@d).max();Q=np.abs((ctr-mid)@sd).max();l=(p-mid)@d/L;s=(p-mid)@sd/Q;loc=(np.linalg.norm(p-mid,axis=1)<.02)&(n@dor>-.2)
  rr=(np.abs(s)**2.6+np.abs(np.where(l<0,l*.98,l))**2.6)**(1/2.6);pl=S(1.02,.93,rr)*loc;rand=np.exp(-((rr-1.06)/.07)**2)*loc
  nc=np.tile(V(.835,.585,.515),(len(p),1));nc=mix(nc,V(.900,.740,.680),S(.16,.0,np.hypot(s*.75,(l+1.12)*.95)-.52)*.8);fr=S(.70,.76,l+.10*s*s+(n1-.5)*.05);nc=mix(nc,V(.86,.80,.70),fr);nc=mix(nc,V(.36,.28,.21),np.exp(-((l+.10*s*s-.93)/.07)**2)*S(.35,.6,n1)*.75);nc*=(.97+.05*np.sin(s*24+n1*3))[:,None]
  C=mix(C,nc,pl);C=mix(C,V(.60,.31,.25),rand*.55);rau=rau*(1-pl)+(.27+.06*n2)*pl;h=h*(1-pl)-rand*.16e-3+pl*(.05e-3+.010e-3*np.sin(s*26))
# Schmutz: in Vertiefungen und in Flecken
sm=S(.52,.78,rausch(p,45,4,21));C=mix(C,V(.34,.265,.20),sm*(.16+.22*fein*glat+.30*np.clip(dunkel,0,1)));rau+=sm*.08
h=h+weich['seh']+weich['adr']
np.savez_compressed('build/haende/haut_daten.npz',weich=weich['seh']+weich['adr'],p=p)
# --- in Bilder schreiben, Ränder verbreitern
def bild(v):
  o=np.zeros((N,N)+v.shape[1:]);o[idx]=v;_,(a,b)=distance_transform_edt(~hit,return_indices=True);return o[a,b]
H=bild(h);Pb=bild(p);du=np.linalg.norm(np.gradient(Pb,axis=1),axis=-1);dv=np.linalg.norm(np.gradient(Pb,axis=0),axis=-1);med=np.median(du[hit]);print('mm je Bildpunkt',med*1000)
gx=np.gradient(H,axis=1)/np.clip(du,med*.4,med*2.5);gy=np.gradient(H,axis=0)/np.clip(dv,med*.4,med*2.5);inn=cv2.erode(hit.astype(np.uint8),np.ones((5,5)))>0;gx*=inn;gy*=inn
z=1/np.sqrt(1+gx*gx+gy*gy);print('Steigung p95',np.percentile(np.hypot(gx,gy)[hit],[50,95,99]))
nm=np.stack([-gx*z,-gy*z,z],-1);nm=(nm*.5+.5)
out=lambda a:np.clip(a[::-1]*255+.5,0,255).astype(np.uint8) # v zeigt nach oben
Cb=out(bild(np.clip(C,0,1)));R=out(bild(np.clip(rau,0,1)));Nm=out(nm);Nm[...,2]=R
cv2.imwrite('site/haut.webp',Cb[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,86]);cv2.imwrite('site/haut_n.webp',Nm[...,::-1],[cv2.IMWRITE_WEBP_QUALITY,88])
import os;print([os.path.getsize(x) for x in('site/haut.webp','site/haut_n.webp')]);0 and cv2.imwrite('/tmp/h.jpg',np.hstack([cv2.resize(x,(900,900),interpolation=cv2.INTER_AREA) for x in(Cb[...,::-1],Nm[...,::-1])]))
