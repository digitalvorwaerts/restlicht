# Legt die Hände an die Waffe: Handgelenk und Fingergelenke werden gemeinsam gelöst (Kontakt an Ballen und Kuppen, keine Durchdringung, natürliche Gelenkgrenzen)
import numpy as np,json,sys
from scipy.optimize import least_squares
from basis import *
P,F,uv,W,bn,B,nail=lade();V=lambda *a:np.array(a,float)
ix={n:i for i,n in enumerate(bn)}
def Rv(v):
  t=np.linalg.norm(v)
  if t<1e-9:return np.eye(3)
  a=v/t;K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
Rax=lambda a,t:Rv(nrm(a)*t)
def quat(R):
  from scipy.spatial.transform import Rotation as X
  q=X.from_matrix(R).as_quat();return q if q[3]>=0 else -q
def skin(G,P=P,W=W): # Skinning mit Doppelquaternionen: Gelenke fallen beim Beugen nicht zusammen
  A=np.zeros((len(bn),4));D=np.zeros((len(bn),4));ref=None
  for i,n in enumerate(bn):
    R,t=G[n];q=quat(R)
    if ref is None:ref=q
    if q@ref<0:q=-q
    A[i]=q;x,y,z,w=q;a,b,c=t;D[i]=.5*np.array([a*w+b*z-c*y,-a*z+b*w+c*x,a*y-b*x+c*w,-a*x-b*y-c*z])
  # benachbarte Knochen auf dieselbe Halbkugel bringen
  for f in range(1,6):
    ch=[f'metacarpal{f-1}' if f>1 else 'wrist']+[f'finger{f}-{k}' for k in(1,2,3)]
    for a,b in zip(ch,ch[1:]):
      if A[ix[a]]@A[ix[b]]<0:A[ix[b]]*=-1;D[ix[b]]*=-1
  q=W@A;d=W@D;l=np.linalg.norm(q,axis=1,keepdims=True);q/=l;d/=l;v,w=q[:,:3],q[:,3:];dv,dw=d[:,:3],d[:,3:]
  return P+2*np.cross(v,np.cross(v,P)+w*P)+2*(w*dv-dw*v+np.cross(v,dv))
Z=V(0,0,1)
FX={}
for f in range(1,6):
  ks=[f'finger{f}-{k}' for k in(1,2,3)]
  for k in ks:
    d=nrm(B[k][1]-B[k][0]);FX[k]=nrm(np.cross(d,Z)) if f>1 else None
# Daumen beugt um die Achse quer zum Daumen, in der Nagelebene
dn=nrm(np.mean([np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]]) for q in F if nail[q].all() and np.linalg.norm(P[q].mean(0)-B['finger1-3'][1])<.03],0));print('Daumennagel',dn.round(2))
td=nrm(B['finger1-3'][1]-B['finger1-2'][0]);tx=nrm(np.cross(td,-dn));FX['finger1-2']=FX['finger1-3']=tx;FX['finger1-1']=tx
# Gelenkwinkel -> Bewegungen
def fk(a):
  G={};E=(np.eye(3),np.zeros(3))
  for n in('lowerarm01','lowerarm02','wrist','metacarpal1','metacarpal2'):G[n]=E
  # Mittelhand wölbt sich beim Greifen: Ring- und Kleinfinger kommen etwas nach vorn
  for n,w in(('metacarpal3',a[0]*.5),('metacarpal4',a[0])):Q=Rax(V(1,0,0),w);c=B[n][0];G[n]=(Q,c-Q@c)
  for f in range(2,6):
    R,t=G[f'metacarpal{f-1}'];m,s,p,d=a[1+(f-2)*4:5+(f-2)*4]
    for k,(ang,n) in enumerate(((m,f'finger{f}-1'),(p,f'finger{f}-2'),(d,f'finger{f}-3'))):
      Q=Rax(FX[n],ang)
      if k==0:Q=Q@Rax(-Z,s)
      Q=R@Q@R.T;c=R@B[n][0]+t;R,t=Q@R,Q@t+c-Q@c;G[n]=(R,t)
  R,t=E;r=a[17:20]
  for k,(Q,n) in enumerate(((Rv(r),'finger1-1'),(Rax(FX['finger1-2'],a[20]),'finger1-2'),(Rax(FX['finger1-3'],a[21]),'finger1-3'))):
    Q=R@Q@R.T;c=R@B[n][0]+t;R,t=Q@R,Q@t+c-Q@c;G[n]=(R,t)
  return G
def box(p,c,h,R,r):
  q=np.abs((p-c)@R)-(np.array(h)-r);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
# Fleisch je Fingerglied (Beugeseite) und Handballen
N0=np.zeros_like(P)
for q in F:
  n=np.cross(P[q[2]]-P[q[0]],P[q[3]]-P[q[1]])
  for i in q:N0[i]+=n
N0/=np.linalg.norm(N0,axis=1,keepdims=True)
if (N0*(P-P.mean(0))).sum()<0:N0=-N0
PAD={}
for f in range(1,6):
  for k in(1,2,3):
    n=f'finger{f}-{k}';d=nrm(B[n][1]-B[n][0]);dirn=nrm(np.cross(FX[n],d));u=((P-B[n][0])@d)/np.linalg.norm(B[n][1]-B[n][0]);PAD[n]=np.where((W[:,ix[n]]>.6)&(N0@dirn>.55)&(u>.2)&(u<(.8 if k<3 else .95)))[0]
hv=W[:,[ix['wrist'],ix['metacarpal1'],ix['metacarpal2'],ix['metacarpal3'],ix['metacarpal4'],ix['finger1-1']]].sum(1)>.6
PAD['ballen_d']=np.where(hv&(N0[:,2]>.5)&(P[:,0]>.01)&(P[:,1]>.025)&(P[:,1]<.075))[0];PAD['ballen_k']=np.where(hv&(N0[:,2]>.5)&(P[:,0]<-.012)&(P[:,1]>.02)&(P[:,1]<.07))[0];PAD['knoechel']=np.where(hv&(N0[:,2]>.5)&(P[:,1]>.075)&(P[:,1]<.1))[0]
print({k:len(v) for k,v in PAD.items()})
smin=lambda x,k=.0012:-k*np.log(np.exp(-(x-x.min())/k).mean())+x.min()
LO=np.array([0]+[-.35,-.16,-.1,-.05]*4+[-1.2,-1.2,-1.2,-.35,-.3]);HI=np.array([.28]+[1.35,.16,1.75,1.1]*4+[1.2,1.2,1.2,.9,1.2])
RAD=[.0098,.0100,.0095,.0084]
def loese(R0,w0,sdf,kont,ziel,a0,name,press=.0012,fix=.004,n=14,streu=(.5,.35),ell=None,seit=12,streck=34):
  def bau(x):R=Rv(x[3:6])@R0;return R,w0+x[:3]*.05,fk(x[6:])
  sub=np.where(P[:,1]>-.03)[0]
  def cost(x):
    R,w,G=bau(x);X=skin(G,P[sub],W[sub])@R.T+w;d=sdf(X);r=[np.maximum(-(d+press),0)*900]
    full=np.full(len(P),1.);full[sub]=d
    for k,g in kont.items():
      z=full[PAD[k]];r.append(np.atleast_1d((smin(z)+press*.6)*g*260));r.append(np.atleast_1d((z.mean()-.002)*g*70))
    for n,e,q,g in ziel:
      c=G[n][0]@B[n][e]+G[n][1];r.append((c@R.T+w-q)*g*120)
    if ell is not None: # Handgelenk: seitlich kaum, nach oben mäßig
      e=R.T@nrm(ell-w);sl=np.degrees(np.arctan2(e[0],-e[1]));bg=np.degrees(np.arctan2(e[2],-e[1]));r.append(np.array([max(0,abs(sl)-seit),max(0,-bg-streck),max(0,bg-15)])*.35)
    a=x[6:]
    for f in range(4):m,s,p,d_=a[1+f*4:5+f*4];r.append(np.array([(d_-.55*p)*.5,s*.9,(m-.6)*.06,(p-.8)*.05]))
    for f in range(3):r.append((a[1+f*4:5+f*4]-a[5+f*4:9+f*4])[[0,2]]*np.array([.18,.18])*(.25 if f==0 else 1))
    # Finger nicht ineinander
    pt=[[G[f'finger{f}-{k}'][0]@(B[f'finger{f}-{k}'][0]*(1-u)+B[f'finger{f}-{k}'][1]*u)+G[f'finger{f}-{k}'][1] for k in(1,2,3) for u in(.1,.4,.7,1)] for f in range(2,6)];pt=np.array(pt)
    for f in range(3):D=np.linalg.norm(pt[f][:,None]-pt[f+1][None],axis=-1).min(1);r.append(np.maximum(RAD[f]+RAD[f+1]-.0025-D,0)*250);r.append(np.maximum(D-RAD[f]-RAD[f+1]-.001,0)*18)
    r.append(a[17:20]*.12);r.append(x[:3]*.05*fix*300);r.append(x[3:6]*fix*30);return np.concatenate(r)
  x0=np.concatenate([np.zeros(6),np.clip(a0,LO+1e-3,HI-1e-3)]);lo=np.concatenate([np.full(3,-1.),np.full(3,-.8),LO]);hi=np.concatenate([np.full(3,1.),np.full(3,.8),HI])
  s=least_squares(cost,x0,bounds=(lo,hi),max_nfev=1,x_scale=.2);best=None;rs=np.random.RandomState(3)
  for k in range(n):
    x1=x0.copy()
    if k:x1[:3]+=rs.randn(3)*streu[0]*.5;x1[3:6]+=rs.randn(3)*streu[1]*.6;x1[6:]=np.clip(x1[6:]+rs.randn(22)*.15,LO+1e-3,HI-1e-3)
    x1[:6]=np.clip(x1[:6],-.75,.75);q=least_squares(cost,x1,bounds=(lo,hi),max_nfev=22,x_scale=.2);print(round(q.cost,2),end=' ',flush=True)
    if best is None or q.cost<best.cost:best=q
  # Daumen: viele Stellungen durchprobieren, beste weiterlösen
  xb=best.x;cb=(cost(xb)**2).sum();x2=xb.copy()
  for k in range(3500):
    y=xb.copy();y[23:26]=rs.uniform(-1.1,1.1,3);y[26]=rs.uniform(-.2,.7);y[27]=rs.uniform(-.1,.9);c=(cost(y)**2).sum()
    if c<cb:cb,x2=c,y
  print('Daumen',round(cb/2,2),x2[23:].round(2))
  for f in (3,2,1,0):
    xb=x2.copy();i=7+f*4
    for k in range(1500):
      y=xb.copy();m,p=rs.uniform(-.1,1.25),rs.uniform(.1,1.6);y[i:i+4]=[m,np.clip(rs.randn()*.07,-.15,.15),p,np.clip(p*rs.uniform(.3,.75),0,1.05)];c=(cost(y)**2).sum()
      if c<cb:cb,x2=c,y
    print('Finger',f+2,round(cb/2,2),end=' ')
  best.x=x2
  s=least_squares(cost,best.x,bounds=(lo,hi),max_nfev=70,x_scale=.2);R,w,G=bau(s.x);X=skin(G)@R.T+w;d=sdf(X)
  print(name,'Kosten',round(s.cost,3),'Schritte',s.nfev,'tiefste Durchdringung mm',round(-d[P[:,1]>-.03].min()*1000,2),'Verschiebung',(s.x[:3]*50).round(1),'Drehung',s.x[3:6].round(2));print('  Abstand mm',{k:round(float(d[v].min()*1000),1) for k,v in PAD.items()});print('  Handgelenk',(lambda e:(round(np.degrees(np.arctan2(e[0],-e[1]))),round(np.degrees(np.arctan2(e[2],-e[1])))))(R.T@nrm(ell-w)) if ell is not None else '');print('  Winkel',s.x[6:].round(2).tolist())
  return R,w,G,X
gr=np.arctan2(.031,.092);Gx=Rax(V(1,0,0),-gr)
def griff(p):return np.minimum.reduce([box(p,V(0,-.079,.0560),(.0140,.058,.0205),Gx,.010),box(p,V(0,-.013,-.0),(.0150,.020,.14),np.eye(3),.003),box(p,V(0,-.0455,-.0165),(.0034,.012,.0035),np.eye(3),.003)])
def vorn(p):return box(p,V(0,-.0070,-.335),(.0285,.0345,.14),np.eye(3),.014)
ER=V(.200,-.200,.450);EL=V(.300,-.300,.060) # Ellbogen (links gespiegelt gerechnet)
def rechts():
  u=nrm(V(0,-.092,.031));y=nrm(V(.30,-.12,-1));x=nrm(-u-(-u@y)*y);z=np.cross(x,y);R0=np.array([x,y,z]).T
  a0=[.1]+[.5,0,.6,.3]+[.8,0,1.2,.6]*3+[0,0,0,.1,.2]
  return loese(R0,V(.022,-.066,.125),griff,{'finger3-1':.6,'finger3-2':1,'finger3-3':1,'finger4-1':.6,'finger4-2':1,'finger4-3':1,'finger5-1':.6,'finger5-2':1,'finger5-3':1,'ballen_d':1,'ballen_k':.4,'finger1-3':1,'finger1-2':.5},[('finger2-3',1,V(.002,-.044,-.0270),.8),('metacarpal1',1,V(.034,-.037,.020),.35),('metacarpal4',1,V(.032,-.098,.046),.35),('wrist',0,V(.022,-.066,.122),.15),('finger1-3',1,V(-.025,-.030,.028),1.2),('finger1-2',1,V(-.024,-.027,.055),.8)],np.array(a0),'rechts',streu=(.25,.25),n=int(sys.argv[1]) if len(sys.argv)>1 else 12,ell=ER,seit=18,streck=28)
def links(): # gespiegelt gerechnet
  a=.70;y=nrm(V(-np.sin(a),.10,-np.cos(a)));z=nrm(V(-.45,1,.0));z=nrm(z-(z@y)*y);x=np.cross(y,z);R0=np.array([x,y,z]).T
  a0=[.1]+[.5,0,.7,.35]*4+[0,0,0,.1,.1]
  return loese(R0,V(.050,-.062,-.262),vorn,{'finger2-1':.5,'finger2-2':.8,'finger2-3':1,'finger3-1':.5,'finger3-2':.8,'finger3-3':1,'finger4-1':.5,'finger4-2':.8,'finger4-3':1,'finger5-1':.4,'finger5-2':.6,'finger5-3':1,'ballen_d':1,'ballen_k':.5,'knoechel':.6,'finger1-3':1,'finger1-2':.6},[('finger1-3',1,V(.037,.004,-.375),.5)],np.array(a0),'links',ell=EL,streu=(.35,.2))
if __name__=='__main__':
  import pickle;
  try:q=pickle.load(open('build/haende/pose.pkl','rb'))
  except Exception:q={}
  w=sys.argv[2] if len(sys.argv)>2 else 'rl'
  if 'r' in w:q['r']=rechts()
  if 'l' in w:q['l']=links()
  pickle.dump(q,open('build/haende/pose.pkl','wb'))
