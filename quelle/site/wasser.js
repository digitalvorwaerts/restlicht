// Spritzwasser: Schritte, Landungen, Einschläge und Maschinenbeine werfen in Pfützen Tropfen auf und schicken Wellenringe über das Wasser.
// Die Flugbahnen rechnet die Grafikkarte aus Startpunkt, Startgeschwindigkeit und Zeit.
import * as THREE from 'three';
import {HEAD as UU,ENV} from './gfx.js';
import {groundH,moundH} from './stadt.js';
let px,PN,N,g,mesh,U,cur=0,lo=1e9,hi=-1,alive=-9,dens=1,rk=0;
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x);},R=Math.random;
// Rauschbild wie im Straßenshader abtasten (wiederholt, geglättet)
function tap(u,v,c){u=(u-Math.floor(u))*PN-.5;v=(1-(v-Math.floor(v)))*PN-.5;const i=Math.floor(u),j=Math.floor(v),a=u-i,b=v-j,m=PN-1,q=(x,y)=>px[(((y&m)*PN+(x&m))<<2)+c];return((q(i,j)*(1-a)+q(i+1,j)*a)*(1-b)+(q(i,j+1)*(1-a)+q(i+1,j+1)*a)*b)/255;}
// Wassertiefe 0..1 mit derselben Formel wie die sichtbaren Pfützen (PUD in gfx.js). Auf Hügeln und in der Höhe steht kein Wasser
export function nass(x,z,y){const b=groundH(x,z);if(y!==undefined&&Math.abs(y-b)>.25||moundH(x,z)>.03||!(Math.abs(b)<.022||Math.abs(b-.14)<.016))return 0;
  const a=tap(x*.021,z*.021,0)*.6+tap(x*.073,z*.073,0)*0+tap(x*.073,z*.073,1)*.4,th=.655+(.44-.655)*ENV.wet+(b>=.07?.05:0);return Math.max(sm(th,th+.055,a),ENV.wet>.9?.22:0);}
export function initWasser(scene,noise){const c=document.createElement('canvas');PN=c.width=c.height=noise.image.width;const x=c.getContext('2d',{willReadFrequently:true});x.drawImage(noise.image,0,0);px=x.getImageData(0,0,PN,PN).data;
  N=matchMedia('(pointer:coarse)').matches?900:2000;g=new THREE.InstancedBufferGeometry();g.setAttribute('position',new THREE.Float32BufferAttribute([-1,-1,0,1,-1,0,1,1,0,-1,1,0],3));g.setIndex([0,1,2,0,2,3]);
  for(const a of['a0','a1','a2'])g.setAttribute(a,new THREE.InstancedBufferAttribute(new Float32Array(N*4),4).setUsage(THREE.DynamicDrawUsage));
  U={now:{value:0},lum:{value:1},cv:{value:new THREE.Vector3()},tN:{value:noise},uSun:UU.uSun,uSunC:UU.uSunC,uFP:UU.uFP,uFD:UU.uFD};
  const m=new THREE.ShaderMaterial({uniforms:U,transparent:true,depthWrite:false,side:THREE.DoubleSide,vertexShader:`
attribute vec4 a0,a1,a2;uniform float now;uniform vec3 cv;varying vec2 q;varying vec4 k;varying vec3 w;varying float gy;
void main(){float t=now-a0.w,L=a1.w;if(t<0.||t>=L){gl_Position=vec4(2.,2.,2.,1.);return;}
  bool f=a2.y>.5;float a=t/L,D=f?2.6:1.15,x=exp(-D*t),e=(1.-x)/D;vec3 p=a0.xyz+a1.xyz*e;p.y-=9.81/D*(t-e);vec3 v=a1.xyz*x;v.y-=9.81/D*(1.-x);
  vec3 c=p-cameraPosition;float d=length(c),al;vec3 ax,si;
  if(f){float S=a2.x*(.45+2.3*sqrt(a));ax=normalize(v+vec3(0.,.4,0.));si=normalize(cross(c,ax));p+=si*position.x*S*.8+ax*position.y*S*1.15;al=smoothstep(0.,.10,a)*pow(1.-a,1.25)*.60;}
  else{vec3 r=v-cv;float l=length(r),s=a2.x*(1.-.35*a),W=max(s,.0009*d);ax=l>.01?r/l:vec3(0.,1.,0.);si=normalize(cross(c,ax)+vec3(1e-5));p+=si*position.x*W+ax*position.y*(W+min(l*.0024,.055));al=min(1.,s/W+.10)*smoothstep(1.,.70,a)*.8;}
  al*=smoothstep(.25,.7,d)*smoothstep(75.,45.,d);q=position.xy;k=vec4(al,f?1.:0.,a2.z,a);w=p;gy=a2.w;gl_Position=projectionMatrix*viewMatrix*vec4(p,1.);}`,
   fragmentShader:`uniform sampler2D tN;uniform float lum;uniform vec3 uSun,uSunC,uFD;uniform vec4 uFP;varying vec2 q;varying vec4 k;varying vec3 w;varying float gy;
void main(){float a,r=length(q);if(k.y>.5){ // Wasserfahne: Schleier aus Strähnen, der mit der Zeit in Tropfen zerreißt
    vec2 u=q*vec2(.21,.045)+k.z*vec2(7.3,3.1);float n=texture2D(tN,u).r*.5+texture2D(tN,q*vec2(.55,.16)+k.z*5.7).g*.5,h=.40+.17*k.w+.20*r*r,fn=texture2D(tN,q*vec2(1.7,.9)+k.z*2.3).b;
    a=smoothstep(h,h+.13,n)*smoothstep(1.,.30,r);a*=mix(1.,smoothstep(.42,.62,fn)*1.5,smoothstep(.15,.7,k.w));}
  else a=smoothstep(1.,.25,length(vec2(q.x,q.y*q.y*q.y)));
  a*=k.x*smoothstep(-.01,.04,w.y-gy);if(a<.008)discard;
  vec3 V=normalize(w-cameraPosition),c=vec3(.44,.49,.54)*lum;c+=uSunC*lum*(.10+.85*pow(max(dot(V,uSun),0.),7.));if(k.y<.5)c*=1.15;
  if(uFP.w>0.){vec3 o=w-uFP.xyz;float d2=dot(o,o),z=dot(o,uFD)/sqrt(d2);c+=vec3(1.,.955,.87)*uFP.w*.10*smoothstep(.86,.97,z)/(1.+d2*.05);}
  gl_FragColor=vec4(c,a);}`});
  mesh=new THREE.Mesh(g,m);mesh.frustumCulled=false;mesh.renderOrder=11;mesh.layers.set(1);mesh.visible=false;scene.add(mesh);}
function put(x,y,z,vx,vy,vz,life,size,art,born,gy){const A=g.attributes,i=cur;cur=(cur+1)%N;A.a0.array.set([x,y,z,born],i*4);A.a1.array.set([vx,vy,vz,life],i*4);A.a2.array.set([size,art,R(),gy],i*4);if(i<lo)lo=i;if(i>hi)hi=i;alive=Math.max(alive,born+life);}
export const setDichte=d=>dens=d;
export const stat=()=>({n:cur,rest:alive-U.now.value});
// st: Wucht (Schritt .3, Landung 1, Koloss 1.7); steil: 0 flach zur Seite, 1 als Säule nach oben; dx,dz: Mitnahme in Laufrichtung
export function platsch(x,z,st,steil=0,dx=0,dz=0){const k=nass(x,z);if(k<.05)return 0;const y=groundH(x,z),t0=U.now.value,film=k<.3,q=Math.sqrt(st),n=Math.min(220,(film?7:26+85*st)*dens*(steil?.8:1))|0,f=film?0:Math.min(20,(3+8*st)*dens+R())|0;
  if(!film){const r=UU.uRG.value[rk=(rk+1)%8];r.set(x,z,UU.uT.value,Math.min(1.4,.35+st*.7));}
  for(let i=0;i<n+f;i++){const F=i>=n,a=R()*6.2832,e=R(),s=(F?.35+.8*q*e:.35+2.3*q*Math.pow(e,.7))*(steil?.45:1),up=(F?.5+1.0*q*R():.6+2.5*q*Math.pow(R(),.8))*(steil?1.45:1),r0=.03+.08*q*R(),ca=Math.cos(a),sa=Math.sin(a);
    put(x+ca*r0,y+.01+.03*R(),z+sa*r0,ca*s+dx*(.45+.5*R()),up,sa*s+dz*(.45+.5*R()),F?.22+.22*R():.30+.45*R(),F?(.07+.11*q)*(.7+.6*R()):.0026+.0066*R()*R()*R()+.0016*q,F?1:0,t0-.004*R(),y);}
  return k;}
const lc=new THREE.Vector3(),cvn=new THREE.Vector3();
export function tick(dt,cam,lum){U.now.value+=dt;U.lum.value=lum;if(dt>0){cvn.copy(cam.position).sub(lc).divideScalar(dt);if(cvn.lengthSq()<14400)U.cv.value.copy(cvn);lc.copy(cam.position);}mesh.visible=U.now.value<alive;
  if(hi>=0){for(const n of['a0','a1','a2']){const a=g.attributes[n];if(a.updateRanges.length>40){a.clearUpdateRanges();a.addUpdateRange(0,N*4);}else a.addUpdateRange(lo*4,(hi-lo+1)*4);a.needsUpdate=true;}lo=1e9;hi=-1;}}
