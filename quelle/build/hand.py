# Legt die Hände um Griff und Handschutz: Finger schließen sich Gelenk für Gelenk, bis sie anliegen; dazu Unterarm, Ärmel und Uhr
import json,numpy as np,base64
H=json.load(open('/tmp/hand.json'));V=lambda *a:np.array(a,float);nrm=lambda v:v/np.linalg.norm(v)
FN=['thumb','index-finger','middle-finger','ring-finger','pinky-finger'];SEG={'thumb':['metacarpal','phalanx-proximal','phalanx-distal','tip'],'f':['metacarpal','phalanx-proximal','phalanx-intermediate','phalanx-distal','tip']}
def Rax(a,t):a=nrm(a);K=np.array([[0,-a[2],a[1]],[a[2],0,-a[0]],[-a[1],a[0],0]]);return np.eye(3)+np.sin(t)*K+(1-np.cos(t))*K@K
def box(p,c,h,R,r):
  q=np.abs((p-c)@R)-(np.array(h)-r);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(q.max(-1),0)-r
def loop(P,F,A): # eine Runde Loop-Unterteilung, Zusatzwerte laufen mit
  E={};n=len(P);X=np.hstack([P,A]);nb=[set() for _ in range(n)];bd=[set() for _ in range(n)]
  for t in F:
    for a,b,c in((t[0],t[1],t[2]),(t[1],t[2],t[0]),(t[2],t[0],t[1])):E.setdefault((min(a,b),max(a,b)),[]).append(c);nb[a].add(b);nb[b].add(a)
  for(a,b),o in E.items():
    if len(o)==1:bd[a].add(b);bd[b].add(a)
  O=np.empty_like(X)
  for i in range(n):
    if bd[i]:O[i]=.75*X[i]+.25*X[list(bd[i])].mean(0) if len(bd[i])==2 else X[i]
    else:
      k=len(nb[i]);b=3/16 if k==3 else 3/(8*k);O[i]=X[i]*(1-k*b)+b*X[list(nb[i])].sum(0) if k else X[i]
  ix={};N=[]
  for(a,b),o in E.items():ix[a,b]=n+len(N);N.append(.5*(X[a]+X[b]) if len(o)==1 else .375*(X[a]+X[b])+.125*(X[o[0]]+X[o[1]]))
  e=lambda a,b:ix[min(a,b),max(a,b)];G=[]
  for a,b,c in F:x,y,z=e(a,b),e(b,c),e(c,a);G+=[(a,x,z),(x,b,y),(z,y,c),(x,y,z)]
  X=np.vstack([O,N]);return X[:,:3],np.array(G),X[:,3:]
def weld(P,F,A):
  k=np.round(P*1e5).astype(int);u,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();F=inv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])];return P[i],F,A[i]
def ring(F): # offener Rand (Handgelenk) als geordnete Schleife
  D={}
  c={}
  for t in F:
    for a,b in((t[0],t[1]),(t[1],t[2]),(t[2],t[0])):c[a,b]=1
  for a,b in c:
    if (b,a) not in c:D[a]=b
  best=[];seen=set()
  for s in D:
    if s in seen:continue
    L=[];x=s
    while x in D and x not in seen:seen.add(x);L.append(x);x=D[x]
    if len(L)>len(best):best=L
  return best
def schnitt(X,F,A,y0): # am Handgelenk gerade abschneiden
  Q=np.hstack([X,A]);y=A[:,1];Q=list(Q);ix={};G=[]
  def m(a,b):
    k=(min(a,b),max(a,b))
    if k not in ix:u=(y0-y[a])/(y[b]-y[a]);ix[k]=len(Q);Q.append(Q[a]*(1-u)+Q[b]*u)
    return ix[k]
  for t in F:
    i=[v for v in range(3) if y[t[v]]<=y0]
    if len(i)==3:G.append(tuple(t))
    elif len(i)==1:a,b,c=t[i[0]],t[(i[0]+1)%3],t[(i[0]+2)%3];G.append((a,m(a,b),m(a,c)))
    elif len(i)==2:
      o=({0,1,2}-set(i)).pop();c,a,b=t[o],t[(o+1)%3],t[(o+2)%3];G+=[(a,b,m(b,c)),(a,m(b,c),m(a,c))]
  Q=np.array(Q);G=np.array(G);u,inv=np.unique(G.ravel(),return_inverse=True);Q=Q[u];return Q[:,:3],inv.reshape(-1,3),Q[:,3:]
def pose(side,Rh,wrist,sdf,spread,mcp,extra):
  h=H[side];N=h['n'];P=np.array(h['p']);W=np.array(h['w']);J=np.array(h['j']).astype(int);M=[np.array(m).reshape(4,4).T for m in h['m']];pos={n:m[:3,3] for n,m in zip(N,M)}
  for m,b in zip(M,h['b']):assert np.abs(m@np.array(b).reshape(4,4).T-np.eye(4)).max()<2e-3,np.abs(m@np.array(b).reshape(4,4).T-np.eye(4)).max()
  sx=1 if side=='right' else -1;palm=V(-sx,0,0) # Handfläche in Ruhelage
  G={n:(np.eye(3),np.zeros(3)) for n in N} # Bewegung in Ruhelage je Knochen: x -> R x + t
  w0=pos['wrist'];T=lambda x:(x-w0)@Rh.T+wrist
  rad={'thumb':[.0125,.0108,.0092],'index-finger':[.0098,.0086,.0076],'middle-finger':[.0100,.0088,.0078],'ring-finger':[.0094,.0082,.0072],'pinky-finger':[.0084,.0073,.0064]}
  info={}
  for f in FN:
    S=[f+'-'+s for s in(SEG['thumb'] if f=='thumb' else SEG['f'])];p=[pos[s] for s in S];st=0 if f=='thumb' else 1
    ax0=nrm(np.cross(p[-1]-p[st],palm)) if f!='thumb' else nrm(np.cross(p[-1]-p[0],V(-sx*.35,-.25,.9))) # Beugeachse
    R,t=np.eye(3),np.zeros(3);opt=extra.get(f,{});ang=[]
    pre=opt.get('pre')
    if pre is not None: # Daumen gegenüberstellen
      Q=Rax(V(*pre[0]) if side=='right' else V(pre[0][0],-pre[0][1],-pre[0][2]),pre[1]);c=p[st];R,t=Q,c-Q@c
    if f!='thumb':
      Q=Rax(palm,spread.get(f,0)*sx);c=p[st];R,t=Q@R,Q@t+c-Q@c
    for s in S[:st]:G[s]=(np.eye(3),np.zeros(3))
    zi=opt.get('ziel')
    if zi: # Knochen nacheinander auf Zielpunkte richten
      for q in range(st,len(S)-1):
        c=R@p[q]+t;d0=nrm(R@(p[q+1]-p[q]));d1=nrm(Rh.T@(V(*zi[q-st])-T(c)));x=np.cross(d0,d1);l=np.linalg.norm(x)
        Q=Rax(x,np.arctan2(l,d0@d1)) if l>1e-6 else np.eye(3);R,t=Q@R,Q@t+c-Q@c;G[S[q]]=(R,t)
      G[S[-1]]=(R,t);info[f]=[T(R@z+t).round(3).tolist() for z in p];continue
    k=0
    for q in range(st,len(S)-1):
      lim=opt.get('lim',[1.45,1.75,1.05] if f!='thumb' else [.6,.9,1.0])[k];mn=opt.get('min',[0,0,0])[k];best=mn
      ax=nrm(R@ax0);c=R@p[q]+t
      for a in np.arange(mn,lim+.001,.02):
        Q=Rax(ax,a);R2,t2=Q@R,Q@t+c-Q@c;ok=True
        for z in range(q,len(S)-1):
          for u in(.25,.5,.75,1.):
            x=T(R2@(p[z]*(1-u)+p[z+1]*u)+t2);r=rad[f][min(2,z-st)]
            if sdf(x[None])[0]<r-.0012:ok=False
        if not ok:break
        best=a
      Q=Rax(ax,best);R,t=Q@R,Q@t+c-Q@c;G[S[q]]=(R,t);ang.append(round(float(best),2));k+=1
    G[S[-1]]=(R,t);info[f]=(ang,[round(float(sdf(T(R@p[-1]+t)[None])[0])*1000,1)])
  print(side,info);[print('  ',n,T(G[n][0]@pos[n]+G[n][1]).round(3)) for n in N if 'middle' in n or 'pinky' in n]
  RR=np.array([G[n][0] for n in N]);TT=np.array([G[n][1] for n in N]);X=np.einsum('vj,vjab,vb->va',W,RR[J],P)+np.einsum('vj,vja->va',W,TT[J]);W2=W
  return T(X),P,np.array(h['i']).reshape(-1,3),{n:T(G[n][0]@pos[n]+G[n][1]) for n in N},pos
def loft(rings):
  n=len(rings[0]);P=np.vstack(rings);F=[]
  for k in range(len(rings)-1):
    for i in range(n):j=(i+1)%n;a,b,c,d=k*n+i,k*n+j,k*n+n+j,k*n+n+i;F+=[(a,b,c),(a,c,d)]
  return P,np.array(F)
def orient(P,F,c0,c1): # Außenseite nach außen
  a=c1-c0;m=P[F].mean(1);n=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]]);r=(m-c0)-((m-c0)@a)[:,None]*a/(a@a);return F if (n*r).sum()>0 else F[:,::-1]
def normals(P,F):
  n=np.zeros_like(P);f=np.cross(P[F[:,1]]-P[F[:,0]],P[F[:,2]]-P[F[:,0]])
  for k in range(3):np.add.at(n,F[:,k],f)
  return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bau(side,Rh,wrist,elbow,sdf,spread,extra,seed):
  X,rest,F,J,pos=pose(side,Rh,V(*wrist),sdf,spread,0,extra);X,F,A=weld(X,F,rest)if 0 else (X,F,rest)
  # nach Ruhelage verschweißen (UV-Nähte), dann glätten
  k=np.round(rest*1e5).astype(int);u,i,inv=np.unique(k,axis=0,return_index=True,return_inverse=True);inv=inv.ravel();F=inv[F];F=F[(F[:,0]!=F[:,1])&(F[:,1]!=F[:,2])&(F[:,2]!=F[:,0])];X,A=X[i],rest[i]
  
  X,F,A=schnitt(X,F,A,.0600);L=ring(F);print('Rand',len(L),len(X),len(F))
  X,F,A=loop(X,F,A);L=ring(F);R0=X[L];c0=R0.mean(0);el=V(*elbow);n=len(L)
  hd=nrm(J['middle-finger-metacarpal']-J['wrist']);w=J['wrist'];axis=nrm(el-c0)
  # Querschnitt des Unterarms: Breite quer zur Handfläche
  pal=Rh@V(-1 if side=='right' else 1,0,0);prev=-hd;rings=[R0];AL=[A[L]];Ln=.088;SK=.16;c=c0.copy()
  M=26
  o0=R0-c0;tw=nrm(np.cross(axis,pal));up=np.cross(tw,axis);an=np.arctan2(o0@tw,o0@up)
  for q in range(1,M+1):
    s=q/M*Ln/SK;d=nrm(-hd*(1-S(0,.45,s))+axis*S(0,.45,s));c=c+d*Ln/M;e=S(0,.42,s);wd=.0275+.0135*S(.1,1,s);th=.0195+.0165*S(.05,1,s);o=np.outer(np.cos(an),up)*th+np.outer(np.sin(an),tw)*wd
    o1=o0-np.outer(o0@d,d);rings.append(c+o1*(1-e)+o*e);AL.append(np.column_stack([np.full(n,9.),np.full(n,s*SK),an]))
  P2,F2=loft(rings);F2=orient(P2,F2,c0,el);cE=c.copy()
  hm=len(X);X2=np.vstack([X,P2]);F3=np.vstack([F,F2+hm]);A2=np.vstack([A,np.vstack(AL)])
  # gemeinsame Normalen über die Naht
  Nn=normals(X2,F3)
  for a,b in zip(L,range(hm,hm+n)):v=nrm(Nn[a]+Nn[b]);Nn[a]=Nn[b]=v
  kind=np.zeros(len(X2));kind[hm:]=1
  parts=[(X2,F3,Nn,A2,kind)]
  # Ärmel: weiter Stoff mit Falten, Bündchen vorn
  r=np.random.RandomState(seed);m=72;K=110;start=.060;path=[]
  p0=rings[int(start/Ln*M)].mean(0);u=nrm(el-p0);L2=np.linalg.norm(el-p0)+.06;tw=nrm(np.cross(u,pal));up=np.cross(tw,u);th=np.linspace(0,2*np.pi,m,endpoint=False);rg=[];al=[];ph=r.rand(8)*6.28
  for q in range(K+6):
    if q<6: # Saum: innen nach vorn, umgeschlagen
      s=[.020,.010,.0015,-.0008,.0002,.002][q];rr=[-.0052,-.0050,-.0042,-.0022,-.0004,.0][q]
    else:s=.002+(q-5)/K*L2;rr=0
    b=S(.0,.05,s);wd=.0370+.018*S(.02,.30,s);hg=.0325+.0195*S(.02,.30,s)
    f=0
    for i,(fr,am,sp) in enumerate(((58,.0030,1),(97,.0022,-2),(151,.0013,3),(33,.0026,1))):
      w_=np.sin(s*fr*(1-.55*S(0,.35,s))*1.6+sp*th+ph[i]+1.3*np.sin(th*2+ph[i+3]+s*14));f=f+am*(1-np.abs(w_))**1.6*1.5
    z=1.6*np.exp(-((s-.055)/.035)**2)+.9*np.exp(-((s-.20)/.09)**2)+.35;f=f*z*S(.026,.05,s)
    cu=.0016*S(.024,.021,s) if q>=5 else 0 # Bündchen etwas dicker
    sag=-V(0,1,0)*.006*S(.03,.12,s)
    o=np.outer(np.cos(th),up)*(hg+rr+cu+f)[:,None]+np.outer(np.sin(th),tw)*(wd+rr+cu+f)[:,None];rg.append(p0+u*s+o+sag);al.append(np.column_stack([np.full(m,20.),np.full(m,s),th]))
  P3,F4=loft(rg);F4=orient(P3,F4[len(F4)//2:],p0,el);F4=np.vstack([loft(rg)[1]]);a=P3[F4];nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);mid=a.mean(1)-p0;rad=mid-np.outer(mid@u,u);F4=F4 if (nn[2000:]*rad[2000:]).sum()>0 else F4[:,::-1]
  parts.append((P3,F4,normals(P3,F4),np.vstack(al),np.full(len(P3),2.)))
  if side=='left': # Armbanduhr
    q=int(.030/Ln*M);c=rings[q].mean(0);d=nrm(rings[q+1].mean(0)-rings[q-1].mean(0));o=rings[q]-c;bk=-pal-((-pal)@d)*d;bk=nrm(bk);sd=np.cross(d,bk)
    an=np.linspace(0,2*np.pi,60,endpoint=False);rad=[]
    for t in an:v=np.cos(t)*bk+np.sin(t)*sd;rad.append(max(o@v)+.0010)
    rad=np.array(rad);prof=[(-.0095,-.0010),(-.0095,.0012),(-.0085,.0021),(.0085,.0021),(.0095,.0012),(.0095,-.0010)]
    B=[np.array([c+(np.cos(t)*bk+np.sin(t)*sd)*(rr+h)+d*z for t,rr in zip(an,rad)]) for z,h in prof];P5,F5=loft(B);a=P5[F5];nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);mid=a.mean(1)-c;F5=F5 if (nn*mid).sum()>0 else F5[:,::-1];parts.append((P5,F5,normals(P5,F5),np.column_stack([np.full(len(P5),30.),np.zeros(len(P5)),np.tile(an,len(prof))]),np.full(len(P5),3.)))
    top=c+bk*(rad[0]+.0005);pr=[(.0195,-.002),(.0200,.0015),(.0200,.0058),(.0190,.0072),(.0172,.0076),(.0168,.0066),(.0001,.0066)];an2=np.linspace(0,2*np.pi,40,endpoint=False)
    C=[np.array([top+(np.cos(t)*d+np.sin(t)*sd)*q_+bk*h for t in an2]) for q_,h in pr];P6,F6=loft(C);a=P6[F6];nn=np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]);mid=a.mean(1)-(top+bk*.003);F6=F6 if (nn*mid).sum()>0 else F6[:,::-1]
    fl=F6;P6=P6[fl].reshape(-1,3);nn=np.cross(P6[1::3]-P6[0::3],P6[2::3]-P6[0::3]);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12);loc=P6-top;A6=np.column_stack([np.full(len(P6),40.),loc@d*1000,loc@sd*1000]);kd=np.where(np.repeat((nn@bk>.9)&(np.abs((P6.reshape(-1,3,3).mean(1)-top)@bk-.0066)<.0004),3),5.,4.);parts.append((P6,np.arange(len(P6)).reshape(-1,3),np.repeat(nn,3,0),A6,kd))
  o=0;Q=[[],[],[],[],[]]
  for p,f,nn,a,kk in parts:
    for z,v in zip(Q,(p,f+o,nn,a,kk)):z.append(v)
    o+=len(p)
  return [np.concatenate(z) for z in Q]
# --- Waffenformen, an die sich die Finger legen
gr=np.arctan2(.031,.092);Gx=Rax(V(1,0,0),-gr)
def griff(p):return np.minimum.reduce([box(p,V(0,-.079,.0560),(.0140,.058,.0205),Gx,.010),box(p,V(0,-.016,-.0),(.0150,.020,.14),np.eye(3),.003)])
def abzug(p):return np.minimum(griff(p),box(p,V(0,-.046,-.0165),(.0036,.013,.0035),np.eye(3),.003))
def vorn(p):return box(p,V(0,-.0070,-.335),(.0280,.0350,.14),np.eye(3),.014)
import sys
Rr=Rax(V(1,0,0),.10+gr*0)@Rax(V(0,1,0),.10)@np.array([[1,0,0],[0,0,-1],[0,1,0]],float)
rechts=bau('right',Rr,(.0385,-.062,.153),(.150,-.300,.430),griff,{'index-finger':-.06,'pinky-finger':.05},{'index-finger':{'ziel':[(.0275,-.037,.020),(.0165,-.0445,-.007),(.0030,-.0465,-.0215)]},'thumb':{'ziel':[(.006,-.020,.100),(-.0235,-.0225,.072),(-.0275,-.0235,.046)]}},4)
a=.72;p_=nrm(V(.10,1,.05));f_=V(np.sin(a),0,-np.cos(a));f_=nrm(f_-(f_@p_)*p_);t_=np.cross(p_,f_)
Rl=np.column_stack([p_,-f_,-t_]);assert np.linalg.det(Rl)>.99
links=bau('left',Rl,(-.054,-.0665,-.278),(-.235,-.330,.085),vorn,{'index-finger':-.05,'pinky-finger':.06},{'thumb':{'ziel':[(-.036,-.047,-.325),(-.0415,-.022,-.347),(-.0385,-.004,-.366)]}},9)
out={};ch=[];off=0
def put(x):
  global off
  b=x.tobytes();q=(4-len(b)%4)%4;ch.append(b+b'\0'*q);o=off;off+=len(b)+q;return [o,int(x.size)]
for n,(P,F,N,A,K) in(('rechts',rechts),('links',links)):
  s=float(np.abs(P).max());out[n]={'s':s,'p':put(np.round(P/s*32767).astype('<i2')),'n':put(np.clip(np.round(N*127),-127,127).astype('i1')),'a':put(np.round(np.where((K<.5)[:,None],A*[2e5*(1 if n=='rechts' else -1),2e5,2e5],A*[0,1000,1000])).astype('<i2')),'k':put(K.astype('u1')),'i':put(F.astype('<u2'))};print(n,len(P),len(F))
# Lage von Nägeln und Gelenkfalten in Ruhelage (rechte Hand; links wird gespiegelt)
h=H['right'];ps={n:np.array(m).reshape(4,4).T[:3,3] for n,m in zip(h['n'],h['m'])};out['g']={f:[[round(float(v),5) for v in ps[f+'-'+s]] for s in(SEG['thumb'] if f=='thumb' else SEG['f'])] for f in FN}
json.dump({'m':out,'b64':base64.b64encode(b''.join(ch)).decode()},open('site/haende.json','w'),separators=(',',':'));print(off)
