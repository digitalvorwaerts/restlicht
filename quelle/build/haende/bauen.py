# Fertige Hände: Haltung + Unterarm + Ärmel + Uhr, Kontaktschatten in Blender (Cycles) gebacken, Ausgabe haende.json
import bpy,json,pickle,base64,sys,numpy as np
import griff as g
from basis import cc
# waffen.json: Netze der Waffen aus site/waffen.js (Position, Index), damit sie Schatten auf die Hände werfen
def szene(*a):
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';w=bpy.data.worlds.new('w');s.world=w;return s
P,F,U,W,bn,B,nail,vid=pickle.load(open('build/haende/netz.pkl','rb'));PO=pickle.load(open('build/haende/pose.pkl','rb'));nrm=g.nrm;V=g.V;S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def loft(rings):
  n=len(rings[0]);F=[(k*n+i,k*n+(i+1)%n,(k+1)*n+(i+1)%n,(k+1)*n+i) for k in range(len(rings)-1) for i in range(n)];return np.vstack(rings),np.array(F)
def aussen(P,F,mitte):
  a=P[F];n=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]);return F if (n*(a.mean(1)-mitte)).sum()>0 else F[:,::-1]
def normalen(P,F):
  n=np.zeros_like(P);f=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]])
  for k in range(4):np.add.at(n,F[:,k],f)
  return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-12)
def bau(side,elbow,seed,mx):
  R,w,G,_=PO['r' if side=='rechts' else 'l'];el=V(*elbow);G=dict(G)
  e=nrm(R.T@(el-w));ruhe=nrm(B['lowerarm02'][0]-B['lowerarm02'][1]);ax=np.cross(ruhe,e);t0=np.arctan2(np.linalg.norm(ax),ruhe@e);th=min(t0,np.radians(mx));el=w+R@(g.Rax(ax,th)@ruhe)*np.linalg.norm(el-w);print(side,'Beugung Handgelenk Grad',round(np.degrees(t0)),'->',mx);Q=g.Rax(ax,th) if th>1e-3 else np.eye(3);G['lowerarm01']=G['lowerarm02']=(Q,np.zeros(3))
  W3=W.copy();a,b=g.ix['lowerarm02'],g.ix['wrist'];fl=W3[:,[a,b,g.ix['lowerarm01']]].sum(1);s=S(.012,-.034,P[:,1]);m=fl>.9;W3[m]=0;W3[m,a]=s[m];W3[m,b]=1-s[m] # weicher Übergang am Handgelenk
  X=g.skin(G,P,W3);X,F1,U1,A1,_=cc(X,F,U,np.hstack([P,nail[:,None]]));rest=A1[:,:3]
  n=normalen(X,F1);X=X-0
  # Sehnen und Adern ins Netz übernehmen
  z=np.load('build/haende/haut_daten.npz');from scipy.spatial import cKDTree
  d,i=cKDTree(z['p'][::5]).query(rest);X=X+(-n if (n*(X-X.mean(0))).sum()<0 else n)*z['weich'][::5][i][:,None]*.9*(rest[:,1]>-.05)[:,None]
  X=X@R.T+w;F1=F1 if (normalen(X,F1)*0+1).all() else F1
  f=np.cross(P[F[:,2]]-P[F[:,0]],P[F[:,3]]-P[F[:,1]]);flip=(f*(P[F].mean(1)-P.mean(0))).sum()<0
  if flip:F1=F1[:,::-1];U1=U1[:,::-1]
  teile=[(X,F1,normalen(X,F1),rest*2e5,np.zeros(len(X)),U1)]
  u=nrm(el-w);pal=nrm(R@(Q@V(0,0,1)));pal=nrm(pal-(pal@u)*u);tw=nrm(np.cross(u,pal));up=np.cross(tw,u);r=np.random.RandomState(seed)
  arm=X[(rest[:,1]<-.0)];zz=(arm-w)@u
  def schnitt(s):q=arm[np.abs(zz-s)<.007];return q.mean(0),q
  m=72;K=110;st=.052;p0=schnitt(st+.006)[0]-u*.006;L2=np.linalg.norm(el-p0)+.06;t=np.linspace(0,2*np.pi,m,endpoint=False);ph=r.rand(8)*6.28;rg=[];al=[]
  q=arm[np.abs(zz-st-.012)<.012]-p0;hx=np.abs(q@up).max()+.0050;wx=np.abs(q@tw).max()+.0055;print('Ärmelöffnung',round(hx,4),round(wx,4))
  for k in range(K+6):
    if k<6:s=[.020,.010,.0015,-.0008,.0002,.002][k];rr=[-.0040,-.0038,-.0034,-.0018,-.0003,.0][k]
    else:s=.002+(k-5)/K*L2;rr=0
    wd=wx+(.055-wx)*S(.02,.30,s);hg=hx+(.052-hx)*S(.02,.30,s);f_=0
    for i,(fr,am,sp) in enumerate(((58,.0030,1),(97,.0022,-2),(151,.0013,3),(33,.0026,1))):
      w_=np.sin(s*fr*(1-.55*S(0,.35,s))*1.6+sp*t+ph[i]+1.3*np.sin(t*2+ph[i+3]+s*14));f_=f_+am*((1-np.sqrt(w_*w_+.05))*1.25+.05).clip(0)**1.5*1.15
    z_=1.6*np.exp(-((s-.055)/.035)**2)+.9*np.exp(-((s-.20)/.09)**2)+.35;f_=f_*z_*S(.026,.05,s);cu=.0016*S(.024,.021,s) if k>=5 else 0;sag=-V(0,1,0)*.006*S(.03,.12,s)
    rg.append(p0+u*s+np.outer(np.cos(t),up)*(hg+rr+cu+f_)[:,None]+np.outer(np.sin(t),tw)*(wd+rr+cu+f_)[:,None]+sag);al.append(np.column_stack([np.full(m,20.),np.full(m,s),t]))
  P3,F3=loft(rg);a=P3[F3];nn=np.cross(a[:,2]-a[:,0],a[:,3]-a[:,1]);md=a.mean(1)-p0;rd=md-np.outer(md@u,u);F3=F3 if (nn[2000:]*rd[2000:]).sum()>0 else F3[:,::-1]
  teile.append((P3,F3,normalen(P3,F3),np.vstack(al)*[0,1000,1000],np.full(len(P3),2.),None))
  if side=='links':
    c,q=schnitt(.036);d=u;bk=-pal;sd=np.cross(d,bk);an=np.linspace(0,2*np.pi,60,endpoint=False);o=q-c;o=o-np.outer(o@d,d);aq=np.arctan2(o@sd,o@bk);rq=np.linalg.norm(o,axis=1);rad=[]
    for x in an:v=np.cos(x)*bk+np.sin(x)*sd;rad.append((o@v).max()+.0008)
    rad=np.array(rad);pr=[(-.0090,-.0012),(-.0090,.0012),(-.0080,.0021),(.0080,.0021),(.0090,.0012),(.0090,-.0012)]
    BB=[np.array([c+(np.cos(x)*bk+np.sin(x)*sd)*(rr+h)+d*z_ for x,rr in zip(an,rad)]) for z_,h in pr];P5,F5=loft(BB);F5=aussen(P5,F5,c);teile.append((P5,F5,normalen(P5,F5),np.column_stack([np.zeros(len(P5)),np.zeros(len(P5)),np.tile(an,len(pr))*1000]),np.full(len(P5),3.),None))
    top=c+bk*(rad[0]+.0003);pr=[(.0175,-.003),(.0190,.0012),(.0190,.0052),(.0180,.0066),(.0164,.0070),(.0160,.0061),(.0001,.0061)];a2=np.linspace(0,2*np.pi,40,endpoint=False);CC=[np.array([top+(np.cos(x)*d+np.sin(x)*sd)*q_+bk*h for x in a2]) for q_,h in pr];P6,F6=loft(CC);F6=aussen(P6,F6,top);pp=P6[F6].reshape(-1,3);k4=pp.reshape(-1,4,3);nn=np.cross(k4[:,2]-k4[:,0],k4[:,3]-k4[:,1]);nn/=np.maximum(np.linalg.norm(nn,axis=1,keepdims=True),1e-12);gl=(nn@bk>.9)&(np.abs((k4.mean(1)-top)@bk-.0061)<.0004);lo=pp-top
    teile.append((pp,np.arange(len(pp)).reshape(-1,4),np.repeat(nn,4,0),np.column_stack([np.zeros(len(pp)),lo@d*1e6,lo@sd*1e6]),np.repeat(np.where(gl,5.,4.),4),None))
  # Eckpunkte an Bildnähten teilen, Vierecke in Dreiecke
  PP,NN,AA,KK,UV,II=[],[],[],[],[],[];o=0
  for X,F_,N_,A_,K_,U_ in teile:
    if U_ is not None:
      ky=np.column_stack([F_.ravel(),np.round(U_.reshape(-1,2)*1e5)]).astype(np.int64);_,i0,inv=np.unique(ky,axis=0,return_index=True,return_inverse=True);vi=F_.ravel()[i0];uvv=U_.reshape(-1,2)[i0];F_=inv.reshape(-1,4);X,N_,A_,K_=X[vi],N_[vi],A_[vi],K_[vi]
    else:uvv=np.zeros((len(X),2))
    PP.append(X);NN.append(N_);AA.append(A_);KK.append(K_);UV.append(uvv);a=X[F_];kurz=np.linalg.norm(a[:,0]-a[:,2],axis=1)<=np.linalg.norm(a[:,1]-a[:,3],axis=1);T=np.where(kurz[:,None],F_[:,[0,1,2,0,2,3]],F_[:,[0,1,3,1,2,3]]).reshape(-1,3);T=T[np.linalg.norm(np.cross(X[T[:,1]]-X[T[:,0]],X[T[:,2]]-X[T[:,0]]),axis=1)>1e-12];II.append(T+o);o+=len(X)
  return [np.concatenate(x) for x in(PP,NN,AA,KK,UV,II)]
MX=V(-1,1,1);D={}
r=bau('rechts',g.ER,4,40);l=bau('links',g.EL,9,40);l[0]=l[0]*MX;l[1]=l[1]*MX;l[5]=l[5][:,::-1];D={'rechts':r,'links':l}
if __name__=='__main__':
  sc=szene(64,64);sc.cycles.samples=96;wa=json.load(open('build/haende/waffen.json'))['gewehr'];sc.world.light_settings.distance=.05
  def ob(n,p,i):
    m=bpy.data.meshes.new(n);m.from_pydata(np.asarray(p).tolist(),[],np.asarray(i).tolist());o=bpy.data.objects.new(n,m);sc.collection.objects.link(o)
    for q in m.polygons:q.use_smooth=True
    t=bpy.data.materials.new(n);t.use_nodes=True;m.materials.append(t);return o
  for k,(p,i,c) in enumerate(wa):ob(f'w{k}',np.array(p).reshape(-1,3),np.array(i).reshape(-1,3))
  AO={};HB={n:ob(n,x[0],x[5]) for n,x in D.items()}
  for n,o in HB.items():
    a=o.data.color_attributes.new('ao','FLOAT_COLOR','POINT');o.data.color_attributes.active_color=a;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.bake(type='AO',target='VERTEX_COLORS')
    v=np.empty(len(o.data.vertices)*4,np.float32);a.data.foreach_get('color',v);v=v.reshape(-1,4)[:,0]
    # Doppelpunkte an Nähten angleichen, leicht glätten
    x=D[n];_,inv=np.unique(np.round(x[0]*1e5).astype(int),axis=0,return_inverse=True);inv=inv.ravel()
    for _ in range(2):
      s=np.bincount(inv,v)/np.bincount(inv);T=inv[x[5]];q=np.zeros(len(s));c=np.zeros(len(s))
      for a_,b_ in((0,1),(1,2),(2,0)):np.add.at(q,T[:,a_],s[T[:,b_]]);np.add.at(c,T[:,a_],1)
      v=(.6*s+.4*q/np.maximum(c,1))[inv]
    AO[n]=np.clip(v,0,1);print(n,'AO',v.min().round(2),np.median(v).round(2),v.max().round(2),'Punkte',len(x[0]),'Dreiecke',len(x[5]))
  ch=[];off=0;out={}
  def put(x):
    global off
    b=x.tobytes();q=(4-len(b)%4)%4;ch.append(b+b'\0'*q);o=off;off+=len(b)+q;return [o,int(x.size)]
  for n,(p,N,A,K,UV,I) in D.items():
    s=float(np.abs(p).max());out[n]={'s':s,'p':put(np.round(p/s*32767).astype('<i2')),'n':put(np.round(np.clip(N,-1,1)*32767).astype('<i2')),'a':put(np.clip(np.round(A),-32767,32767).astype('<i2')),'u':put(np.round(np.clip(UV,0,1)*65535).astype('<u2')),'k':put(K.astype('u1')),'o':put(np.round(AO[n]*255).astype('u1')),'i':put(I.astype('<u2'))}
  json.dump({'m':out,'b64':base64.b64encode(b''.join(ch)).decode()},open('site/haende.json','w'),separators=(',',':'));print('KB',off*4//3//1024)
