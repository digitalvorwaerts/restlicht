# Hände aus dem freien Körpermodell von MakeHuman/MPFB (CC0). Reihenfolge, jeweils im Ordner "quelle":
#   1. rohmesh() aus basis.py in Blender mit der Erweiterung MPFB ausführen -> build/haende/hand_roh.json
#   2. python3 build/haende/basis.py   neue Abwicklung der Haut (braucht das Python-Modul bpy)
#   3. python3 build/haende/griff.py   legt Finger und Handgelenk an Griff und Handschutz an
#   4. python3 build/haende/haut.py    Farbe, Rauheit und Relief der Haut
#   5. python3 build/haende/bauen.py   Unterarm, Ärmel, Uhr, Kontaktschatten -> site/haende.json
import json,numpy as np
nrm=lambda v:v/np.linalg.norm(v)
def lade():
  H=json.load(open('build/haende/hand_roh.json'));P=np.array(H['p']);F=np.array(H['f']);B={k:np.array(v) for k,v in H['b'].items()}
  par=np.arange(len(P))
  def fi(a):
    while par[a]!=a:par[a]=par[par[a]];a=par[a]
    return a
  for f in F:
    r=[fi(i) for i in f]
    for q in r:par[q]=r[0]
  root=np.array([fi(i) for i in range(len(P))]);u,c=np.unique(root,return_counts=True)
  # Körper = Teil, der Punkte sowohl an Fingern als auch am Unterarm hat
  best=max(u,key=lambda r:(np.linalg.norm(P[root==r]-B['wrist'][0],axis=1).max()>.12)*sum(1 for i in np.where(root==r)[0] if any(k.startswith('finger') for k in H['w'][i])))
  print('Teile',sorted(c)[-6:],'gewählt',(root==best).sum())
  fk=[k for k in range(len(F)) if root[F[k][0]]==best];F=F[fk];uv=np.array(H['uv'])[fk]
  v,i=np.unique(F.ravel(),return_inverse=True);F=i.reshape(-1,4);P=P[v]
  bn=list(B);W=np.zeros((len(v),len(bn)))
  for a,x in enumerate(v):
    for k,z in H['w'][x].items():W[a,bn.index(k[:-2])]=z
  W/=W.sum(1,keepdims=True);nail=np.array(H['nail'])[v]
  # Ruhelage: Handgelenk im Ursprung, y zu den Knöcheln, z zum Handrücken, x zur Daumenseite (rechte Hand)
  w=B['wrist'][0];y=nrm(B['metacarpal3'][1]*.5+B['metacarpal2'][1]*.5-w);a=nrm(B['metacarpal1'][1]-B['metacarpal4'][1]);x=nrm(a-(a@y)*y);z=np.cross(x,y)
  R=np.array([x,y,z]);S=.93;T=lambda q:(q-w)@R.T*S
  return T(P),F,uv,W,bn,{k:T(b) for k,b in B.items()},nail
def cc(P,F,U,W): # Catmull-Clark, Bildkoordinaten je Ecke bleiben erhalten
  n=len(P);A=np.hstack([P,W]);fc=A[F].mean(1);E={};EF=[]
  for f,q in enumerate(F):
    for a in range(4):
      k=(min(q[a],q[(a+1)%4]),max(q[a],q[(a+1)%4]));E.setdefault(k,len(E))
      if E[k]==len(EF):EF.append([])
      EF[E[k]].append(f)
  ev=np.array(list(E));m=len(ev);bd=np.array([len(x)<2 for x in EF]);em=A[ev].mean(1);ep=em.copy()
  for i,x in enumerate(EF):
    if len(x)==2:ep[i]=(A[ev[i,0]]+A[ev[i,1]]+fc[x[0]]+fc[x[1]])/4
  val=np.zeros(n);sf=np.zeros_like(A);se=np.zeros_like(A)
  for k in range(4):np.add.at(sf,F[:,k],fc);np.add.at(val,F[:,k],1)
  ve=np.zeros(n)
  for k in(0,1):np.add.at(se,ev[:,k],em);np.add.at(ve,ev[:,k],1)
  v=val[:,None];NP=(sf/v+2*se/ve[:,None]+(v-3)*A)/v
  sb=np.zeros_like(A);cb=np.zeros(n)
  for k in(0,1):np.add.at(sb,ev[bd,k],em[bd]);np.add.at(cb,ev[bd,k],1)
  b=cb>0;NP[b]=(sb[b]/cb[b][:,None]+A[b])/2
  nf=len(F);Q=np.vstack([NP,ep,fc]);G=[];UU=[]
  for f,q in enumerate(F):
    e=[n+E[min(q[a],q[(a+1)%4]),max(q[a],q[(a+1)%4])] for a in range(4)];c=n+m+f;u=U[f];uc=u.mean(0)
    for a in range(4):p=(a-1)%4;G.append((q[a],e[a],c,e[p]));UU.append((u[a],(u[a]+u[(a+1)%4])/2,uc,(u[a]+u[p])/2))
  return Q[:,:P.shape[1]],np.array(G),np.array(UU),Q[:,P.shape[1]:],None

def rohmesh(): # Teil für Blender: Mann erzeugen, rechte Hand samt Knochen und Gewichten ablegen
  import bpy
  from bl_ext.blender_org.mpfb.services.humanservice import HumanService
  from bl_ext.blender_org.mpfb.services.targetservice import TargetService
  m=TargetService.get_default_macro_info_dict();m.update(gender=1.0,age=.55,muscle=.78,weight=.42,proportions=.6,height=.55);m['race']={'asian':0.0,'caucasian':1.0,'african':0.0}
  h=HumanService.create_human(macro_detail_dict=m);TargetService.bake_targets(h);rig=HumanService.add_builtin_rig(h,'default');me=h.data;gn={g.index:g.name for g in h.vertex_groups}
  ok=lambda n:n.endswith('.R') and any(k in n for k in('finger','metacarpal','wrist','lowerarm'))
  W=[{gn[g.group]:g.weight for g in v.groups if ok(gn[g.group])} for v in me.vertices];F=[p for p in me.polygons if all(sum(W[i].values())>.5 for i in p.vertices)];ix={};V=[]
  for p in F:
    for i in p.vertices:
      if i not in ix:ix[i]=len(V);V.append(i)
  uv=me.uv_layers[0].data;nail=[g.index for g in h.vertex_groups if 'nail' in g.name.lower()]
  json.dump({'p':[list(h.matrix_world@me.vertices[i].co) for i in V],'w':[W[i] for i in V],'f':[[ix[i] for i in p.vertices] for p in F],'uv':[[list(uv[l].uv) for l in p.loop_indices] for p in F],'nail':[any(g.group in nail and g.weight>.5 for g in me.vertices[i].groups) for i in V],
   'b':{b.name[:-2]:[list(rig.matrix_world@b.head_local),list(rig.matrix_world@b.tail_local)] for b in rig.data.bones if ok(b.name)}},open('build/haende/hand_roh.json','w'))
if __name__=='__main__':
  import bpy,numpy as np,pickle
  P,F,uv,W,bn,B,nail=lade()
  keep=[k for k,f in enumerate(F) if P[f][:,1].max()>-.092];F=F[keep];uv0=uv[keep];v,i=np.unique(F.ravel(),return_inverse=True);F=i.reshape(-1,4);P=P[v];W=W[v];nail=nail[v]
  bpy.ops.wm.read_factory_settings(use_empty=True);m=bpy.data.meshes.new('h');m.from_pydata(P.tolist(),[],F.tolist());o=bpy.data.objects.new('h',m);bpy.context.scene.collection.objects.link(o);bpy.context.view_layer.objects.active=o;o.select_set(True)
  # Nähte: wo die alte Abwicklung getrennt war
  E={}
  for f in range(len(F)):
    for a in range(4):
      x,y=F[f][a],F[f][(a+1)%4];E.setdefault((min(x,y),max(x,y)),[]).append({x:tuple(uv0[f][a].round(5)),y:tuple(uv0[f][(a+1)%4].round(5))})
  s={e for e,l in E.items() if len(l)==2 and l[0]!=l[1]}
  for e in m.edges:e.use_seam=tuple(sorted(e.vertices)) in s
  print('Nahtkanten',len(s));m.uv_layers.new(name='u');bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.unwrap(method='MINIMUM_STRETCH',iterations=200,margin=.006);bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(rotate=True,margin=.008);bpy.ops.object.mode_set(mode='OBJECT')
  U=np.empty(len(m.loops)*2);m.uv_layers[0].data.foreach_get('uv',U);U=U.reshape(-1,4,2)
  pickle.dump((P,F,U,W,bn,B,nail,v),open('build/haende/netz.pkl','wb'));print(len(P),len(F),U.min(),U.max())
