// Bausatz für harte Oberflächen: gefaste Quader, gefaste Profile, Drehteile; Kanten tragen Abrieb
import * as THREE from 'three';
import {share,HEAD as UU} from './gfx.js';
export const K={metall:0,polymer:1,stahl:2,gummi:3,leucht:4,messing:5,lack:6};
export class Bau{constructor(){this.p=[];this.n=[];this.c=[];this.k=[];this.i=[];}
  tri(a,b,c,n,col,k,e){const o=this.p.length/3;for(const v of[a,b,c]){this.p.push(...v);this.n.push(...n);this.c.push(...col);this.k.push(k,e);}this.i.push(o,o+1,o+2);}
  poly(P,col,k,e,ref){const A=new THREE.Vector3(...P[0]),n=new THREE.Vector3(...P[1]).sub(A).cross(new THREE.Vector3(...P[2]).sub(A)).normalize();if(ref&&n.dot(ref)<0){P=[...P].reverse();n.negate();}const o=this.p.length/3;for(const v of P){this.p.push(...v);this.n.push(n.x,n.y,n.z);this.c.push(...col);this.k.push(k,e);}for(let j=1;j<P.length-1;j++)this.i.push(o,o+j,o+j+1);}
  // Quader mit Fase f
  box(x0,x1,y0,y1,z0,z1,col,k=0,f=.002){const m=[(x0+x1)/2,(y0+y1)/2,(z0+z1)/2],h=[(x1-x0)/2,(y1-y0)/2,(z1-z0)/2];f=Math.min(f,...h.map(v=>v*.9));const P=(s,ax)=>s.map((q,i)=>m[i]+q*(i===ax?h[i]:h[i]-f)),V=(...a)=>new THREE.Vector3(...a);
    for(let a=0;a<3;a++)for(const s of[-1,1]){const b=(a+1)%3,c=(a+2)%3,q=[];for(const[u,v]of[[-1,-1],[1,-1],[1,1],[-1,1]]){const t=[0,0,0];t[a]=s;t[b]=u;t[c]=v;q.push(P(t,a));}const r=[0,0,0];r[a]=s;this.poly(q,col,k,0,V(...r));}
    for(let a=0;a<3;a++){const b=(a+1)%3,c=(a+2)%3;for(const u of[-1,1])for(const v of[-1,1]){const t=w=>{const q=[0,0,0];q[a]=w;q[b]=u;q[c]=v;return q;};const r=[0,0,0];r[b]=u;r[c]=v;this.poly([P(t(-1),b),P(t(1),b),P(t(1),c),P(t(-1),c)],col,k,1,V(...r));}}
    for(const s of[-1,1])for(const t of[-1,1])for(const u of[-1,1])this.poly([P([s,t,u],0),P([s,t,u],1),P([s,t,u],2)],col,k,1,V(s,t,u));return this;}
  // Profil in (z,y), entlang x ausgezogen; Löcher als weitere Profile
  prof(pts,x0,x1,col,k=0,f=.002,holes=[]){const s=new THREE.Shape(pts.map(([z,y])=>new THREE.Vector2(z,y)));for(const h of holes)s.holes.push(new THREE.Path(h.map(([z,y])=>new THREE.Vector2(z,y))));const g=new THREE.ExtrudeGeometry(s,{depth:Math.max(.0001,x1-x0-2*f),bevelEnabled:f>0,bevelThickness:f,bevelSize:f,bevelOffset:-f,bevelSegments:1,curveSegments:8});g.computeVertexNormals();const P=g.attributes.position,N=g.attributes.normal;
    for(let i=0;i<P.count;i+=3){const v=j=>[P.getZ(i+j)+x0+f,P.getY(i+j),P.getX(i+j)],n=[N.getZ(i),N.getY(i),N.getX(i)],e=Math.abs(n[0])>.15&&Math.abs(n[0])<.95?1:0;this.poly([v(0),v(1),v(2)],col,k,e,new THREE.Vector3(...n));}return this;}
  // Drehteil: Profil [(Position entlang Achse, Radius)], Achse x|y|z
  dreh(pr,ax,o,col,k=0,seg=20,glatt=false){const pt=(a,t,r)=>{const c=Math.cos(t)*r,s=Math.sin(t)*r;return ax==='z'?[o[0]+c,o[1]+s,o[2]+a]:ax==='y'?[o[0]+c,o[1]+a,o[2]+s]:[o[0]+a,o[1]+c,o[2]+s];};
    for(let j=0;j<pr.length-1;j++){const[a0,r0]=pr[j],[a1,r1]=pr[j+1],dl=Math.hypot(a1-a0,r1-r0)||1,na=-(r1-r0)/dl,nr=(a1-a0)/dl,e=Math.abs(na)>.3&&Math.abs(na)<.95?1:0,b=this.p.length/3,sg=a1>=a0?1:1;for(let i=0;i<=seg;i++){const t=i/seg*6.28318;for(const[a,r]of[[a0,r0],[a1,r1]]){this.p.push(...pt(a,t,r));const q=pt(na,t,nr),z=[o[0],o[1],o[2]];this.n.push(q[0]-z[0],q[1]-z[1],q[2]-z[2]);this.c.push(...col);this.k.push(k,e);}}
      for(let i=0;i<seg;i++){const q=b+i*2;ax==='z'?this.i.push(q,q+2,q+1,q+1,q+2,q+3):this.i.push(q,q+1,q+2,q+1,q+3,q+2);}}return this;}
  geo(){const g=new THREE.BufferGeometry(),f=(a,k)=>new THREE.Float32BufferAttribute(a,k);g.setAttribute('position',f(this.p,3));g.setAttribute('normal',f(this.n,3));g.setAttribute('col',f(this.c,3));g.setAttribute('kd',f(this.k,2));g.setIndex(this.i);g.computeBoundingSphere();return g;}
  static mirror(b){const n=b.p.length/3,m=new Bau();m.p=b.p.map((v,i)=>i%3?v:-v);m.n=b.n.map((v,i)=>i%3?v:-v);m.c=[...b.c];m.k=[...b.k];for(let i=0;i<b.i.length;i+=3)m.i.push(b.i[i],b.i[i+2],b.i[i+1]);return m;}
  add(b,x=0,y=0,z=0){const o=this.p.length/3;b.p.forEach((v,i)=>this.p.push(v+(i%3===0?x:i%3===1?y:z)));this.n.push(...b.n);this.c.push(...b.c);this.k.push(...b.k);for(const i of b.i)this.i.push(i+o);return this;}}
// scale: Texturgröße; grob: 1 für Maschinen (mehr Rost und Dreck), 0 für die gepflegte Waffe
export function hartMat(tx,scale=1,grob=0){const glow={value:1},hit={value:0},m=new THREE.MeshStandardMaterial({roughness:.5,side:THREE.DoubleSide});m.userData={glow,hit};m.onBeforeCompile=s=>{Object.assign(s.uniforms,{tR:{value:tx.rost},tN:{value:tx.noise},glow,hit});
  s.vertexShader='attribute vec3 col;attribute vec2 kd;varying vec3 vC,vO,vL;flat varying float vK;varying float vE;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvC=col;vK=kd.x;vE=kd.y;vO=position;vL=normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>','#include <common>\nvarying vec3 vC,vO,vL;flat varying float vK;varying float vE;uniform sampler2D tR,tN;uniform float glow,hit,uWet;float rgh=.5,mtl=0.,hg=0.;')
  .replace('#include <map_fragment>',`{vec3 A=abs(vL);vec2 u=(A.y>A.x&&A.y>A.z?vO.xz:A.x>A.z?vO.zy:vO.xy)*${scale.toFixed(2)};vec3 r=texture2D(tR,u*2.1).rgb;vec4 n=texture2D(tN,u*.7),n2=texture2D(tN,u*5.3);vec3 c=vC;float k=floor(vK+.5);float sc=smoothstep(.70,.86,r.r);
    float we=vE*smoothstep(.30,.62,n.g*.6+n2.r*.5+.1*sc);
    if(k<.5){rgh=.42+.22*n2.g;mtl=.55;we=max(we,sc*.35);c=mix(c*(.8+.4*n.r),vec3(.42,.41,.39),we*.85);rgh=mix(rgh,.30,we);mtl=mix(mtl,1.,we);hg=n2.b*.15;}
    else if(k<1.5){rgh=.62+.18*n.g;c*=.82+.36*n2.r;c=mix(c,c*1.9+.02,we*.5);hg=n2.b*.5;}
    else if(k<2.5){mtl=1.;rgh=.24+.30*n.g+.15*r.g;c*=.75+.45*n2.g;hg=r.g*.1;}
    else if(k<3.5){rgh=.88;c*=.7+.6*n2.r;hg=n2.b*.6;}
    else if(k<4.5){rgh=.3;}
    else if(k<5.5){mtl=1.;rgh=.28+.2*n.r;}
    else{float ru=smoothstep(${grob?'.47,.60':'.62,.74'},r.b*.7+n.r*.35+vE*.10);vec3 rc=mix(vec3(.080,.030,.013),vec3(.26,.10,.034),r.g*r.g*1.5);rgh=.40+.25*n2.g;mtl=.15;float ch=max(we,sc*.5);c=mix(c*(.78+.4*n.r),vec3(.30,.29,.28),ch*.8);mtl=mix(mtl,.9,ch);c=mix(c,rc,ru);rgh=mix(rgh,.92,ru);mtl*=1.-ru;hg=r.g*ru*.8;}
    if(k<3.5||k>5.5){float d=smoothstep(.45,.8,n.b*.7+n2.g*.3)*${grob?'.55':'.16'};c=mix(c,vec3(.13,.11,.085),d*(1.-vE*.6));rgh=mix(rgh,.9,d);}rgh=mix(rgh,rgh*.6,uWet*.6);diffuseColor.rgb=c;if(k>3.5&&k<4.5){totalEmissiveRadiance+=vC*glow;diffuseColor.rgb=vec3(.02);}totalEmissiveRadiance+=vec3(1.,.55,.3)*hit*.6;}`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(rgh,.06,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=mtl;')
  .replace('#include <normal_fragment_maps>','{vec3 sx=dFdx(-vViewPosition),sy=dFdy(-vViewPosition);float hx=dFdx(hg),hy=dFdy(hg);vec3 r1=cross(sy,normal),r2=cross(normal,sx);float dt=dot(sx,r1);normal=normalize(abs(dt)*normal-sign(dt)*(hx*r1+hy*r2)*'+(grob?'.004':'.0007')+');}');
  s.fragmentShader=s.fragmentShader.replace('vec3 totalEmissiveRadiance = emissive;','vec3 totalEmissiveRadiance=emissive;');};m.customProgramCacheKey=()=>'hart'+scale+grob;return share(m);}
