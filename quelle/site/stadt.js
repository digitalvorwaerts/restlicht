// Verlassene Großstadt: Grundriss, Fassaden mit echter Tiefe, Straßenausstattung, Kollision
import * as THREE from 'three';
import {depthMat,share,PUD,SVR,HEAD as UU} from './gfx.js';
let sd=20251;export const rnd=()=>{sd=(Math.imul(sd,1664525)+1013904223)>>>0;return sd/4294967296;};
const R=(a,b)=>a+(b-a)*rnd(),pick=a=>a[Math.floor(rnd()*a.length)],clamp=(v,a,b)=>Math.min(b,Math.max(a,v));
export const AV=13,ROAD=8,SX=78,SH=9,ZH=10,Zs=[-84,0,84],LIM={x:86,z:106}; // Allee, Nebenstraßen, Querstraßen, Grenzen
export const boxes=[]; // Kollision: x0,x1,y0,y1,z0,z1
export const solid=(x0,x1,y0,y1,z0,z1,k)=>{const b={x0:Math.min(x0,x1),x1:Math.max(x0,x1),y0,y1,z0:Math.min(z0,z1),z1:Math.max(z0,z1),k};boxes.push(b);return b;};
export const buildings=[],ivySpots=[],mounds=[];
// ---------- Geometriesammler
export class Mesher{constructor(){this.p=[];this.n=[];this.c=[];this.d=[];this.i=[];}
  quad(a,b,c,d,n,col,m,s=0,e=0){const o=this.p.length/3;for(const v of[a,b,c,d]){this.p.push(v[0],v[1],v[2]);this.n.push(n[0],n[1],n[2]);this.c.push(col[0],col[1],col[2]);this.d.push(m,s,e);}this.i.push(o,o+1,o+2,o,o+2,o+3);}
  // Quader; skip: Seiten weglassen (Zeichen x X y Y z Z für -/+)
  box(x0,x1,y0,y1,z0,z1,col,m,s=0,skip='',e=0){if(x0>x1)[x0,x1]=[x1,x0];if(z0>z1)[z0,z1]=[z1,z0];const h=k=>!skip.includes(k);
    if(h('Z'))this.quad([x0,y0,z1],[x1,y0,z1],[x1,y1,z1],[x0,y1,z1],[0,0,1],col,m,s,e);if(h('z'))this.quad([x1,y0,z0],[x0,y0,z0],[x0,y1,z0],[x1,y1,z0],[0,0,-1],col,m,s,e);
    if(h('X'))this.quad([x1,y0,z1],[x1,y0,z0],[x1,y1,z0],[x1,y1,z1],[1,0,0],col,m,s,e);if(h('x'))this.quad([x0,y0,z0],[x0,y0,z1],[x0,y1,z1],[x0,y1,z0],[-1,0,0],col,m,s,e);
    if(h('Y'))this.quad([x0,y1,z1],[x1,y1,z1],[x1,y1,z0],[x0,y1,z0],[0,1,0],col,m,s,e);if(h('y'))this.quad([x0,y0,z0],[x1,y0,z0],[x1,y0,z1],[x0,y0,z1],[0,-1,0],col,m,s,e);}
  beam(a,b,w,h,col,m,s=0,up){if(!Array.isArray(up))up=[0,1,0];const A=new THREE.Vector3(...a),B=new THREE.Vector3(...b),D=B.clone().sub(A).normalize(),U=new THREE.Vector3(...up);if(Math.abs(D.dot(U))>.95)U.set(1,0,0);const S=D.clone().cross(U).normalize().multiplyScalar(w/2),T=S.clone().normalize().cross(D).multiplyScalar(h/2),P=(q,i,j)=>[q.x+S.x*i+T.x*j,q.y+S.y*i+T.y*j,q.z+S.z*i+T.z*j],n=v=>{const l=Math.hypot(v.x,v.y,v.z);return[v.x/l,v.y/l,v.z/l];},sn=n(S),tn=n(T),dn=n(D),g=v=>v.map(x=>-x);
    this.quad(P(A,1,-1),P(B,1,-1),P(B,1,1),P(A,1,1),sn,col,m,s);this.quad(P(B,-1,-1),P(A,-1,-1),P(A,-1,1),P(B,-1,1),g(sn),col,m,s);this.quad(P(A,1,1),P(B,1,1),P(B,-1,1),P(A,-1,1),tn,col,m,s);this.quad(P(A,-1,-1),P(B,-1,-1),P(B,1,-1),P(A,1,-1),g(tn),col,m,s);this.quad(P(B,1,-1),P(B,-1,-1),P(B,-1,1),P(B,1,1),dn,col,m,s);this.quad(P(A,-1,-1),P(A,1,-1),P(A,1,1),P(A,-1,1),g(dn),col,m,s);}
  cyl(x,y0,y1,z,r0,r1,k,col,m,s=0,cap=true){for(let i=0;i<k;i++){const a=i/k*6.2832,b=(i+1)/k*6.2832,o=this.p.length/3,A=[Math.cos(a),Math.sin(a)],B=[Math.cos(b),Math.sin(b)];for(const[q,y,r]of[[B,y0,r0],[A,y0,r0],[A,y1,r1],[B,y1,r1]]){this.p.push(x+q[0]*r,y,z+q[1]*r);this.n.push(q[0],0,q[1]);this.c.push(...col);this.d.push(m,s,0);}this.i.push(o,o+1,o+2,o,o+2,o+3);if(cap){const c=this.p.length/3;for(const q of[[0,0],B,A]){this.p.push(x+q[0]*r1,y1,z+q[1]*r1);this.n.push(0,1,0);this.c.push(...col);this.d.push(m,s,0);}this.i.push(c,c+1,c+2);}}}
  geo(){const g=new THREE.BufferGeometry(),f=(a,k)=>new THREE.Float32BufferAttribute(a,k);g.setAttribute('position',f(this.p,3));g.setAttribute('normal',new THREE.BufferAttribute(Int8Array.from(this.n,v=>Math.round(v*127)),3,true));g.setAttribute('color',new THREE.BufferAttribute(Uint8Array.from(this.c,v=>Math.round(Math.sqrt(clamp(v,0,1))*255)),3,true));g.setAttribute('dt',f(this.d,3));g.setIndex(this.i);g.computeBoundingSphere();return g;}}
// ---------- Material: Putz über Ziegel, Beton, Lack mit Rost, Holz, Schutt; Zuordnung über dt.x
export const MAT={putz:0,ziegel:1,beton:2,metall:3,holz:4,fern:5,wellblech:6,schutt:7,stoff:8};
export function cityMat(tx,o={}){const m=new THREE.MeshStandardMaterial({roughness:.9,envMapIntensity:1,...(o.side?{side:o.side}:{})});m.onBeforeCompile=s=>{for(const[k,v]of Object.entries({tB:tx.beton,tBn:tx.beton_n,tZ:tx.ziegel,tZn:tx.ziegel_n,tP:tx.putz,tPn:tx.putz_n,tR:tx.rost,tN:tx.noise,tW:tx.bark}))s.uniforms[k]={value:v};
  s.vertexShader='attribute vec3 color,dt;varying vec3 vC,vWp,vWn;flat varying vec3 vD;\n'+s.vertexShader.replace('#include <begin_vertex>',`#include <begin_vertex>
    vC=color*color;vD=dt;vWp=position;vWn=normal;
    #ifdef USE_INSTANCING
    {mat3 q=mat3(instanceMatrix);vWp=(instanceMatrix*vec4(position,1.)).xyz;vWn=q*normal/vec3(dot(q[0],q[0]),dot(q[1],q[1]),dot(q[2],q[2])).x;}
    #endif
    ${o.local?'vWp=position;vWn=normal;':''}`);
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec3 vC,vWp,vWn;flat varying vec3 vD;uniform sampler2D tB,tBn,tZ,tZn,tP,tPn,tR,tN,tW;uniform float uWet;float rgh=.9,mtl=0.;vec3 nM=vec3(0.,0.,1.);vec3 T_,B_;
vec3 nm(sampler2D t,vec2 u,float k){vec3 n=texture2D(t,u).xyz;return vec3((n.xy*2.-1.)*k,n.z);}`)
  .replace('#include <map_fragment>',`{vec3 N=normalize(vWn),A=abs(N),w=vWp;float D=length(vViewPosition),mt=floor(vD.x+.5),near=smoothstep(95.,45.,D);vec2 u;
    if(A.y>.7){u=w.xz;T_=vec3(1.,0.,0.);B_=vec3(0.,0.,1.);}else if(A.x>A.z){u=vec2(w.z,w.y);T_=vec3(0.,0.,1.);B_=vec3(0.,1.,0.);}else{u=vec2(w.x,w.y);T_=vec3(1.,0.,0.);B_=vec3(0.,1.,0.);}
    vec3 c=vC;vec4 n1=texture2D(tN,u*.043+vD.y),n2=texture2D(tN,u*.21+vD.y*3.),sk=texture2D(tN,vec2(u.x*.33,u.y*.021)+vD.y);float up=smoothstep(.5,.9,N.y);
    if(mt<1.5){vec3 z=texture2D(tZ,u*vec2(.5,.74)).rgb,zn=near>0.?nm(tZn,u*vec2(.5,.74),1.):vec3(0.,0.,.9);
      if(mt<.5){vec3 p=texture2D(tP,u*.33).rgb*1.72;float f=n1.g*.55+n2.r*.33+n1.b*.18+.09*smoothstep(3.5,0.,w.y)-.02,th=.665-vD.z*.12,pm=smoothstep(th,th+.012,f),ed=smoothstep(th-.022,th,f)*(1.-pm);c=mix(c*p,z*.95,pm);c*=1.-.45*smoothstep(th+.05,th,f)*pm;c=mix(c,vec3(.46,.44,.40),ed*.55);vec3 pn=near>0.?nm(tPn,u*.33,1.):vec3(0.,0.,.9);nM=mix(pn,zn,pm);}
      else{c=z*c*2.6;nM=zn;}rgh=nM.z;}
    else if(mt<2.5){c*=texture2D(tB,u*.29).rgb*2.9*(.85+.3*n1.r);nM=near>0.?nm(tBn,u*.29,1.):vec3(0.,0.,.85);rgh=nM.z;}
    else if(mt<3.5||(mt>5.5&&mt<6.5)){vec3 r=texture2D(tR,u*.41+vD.y).rgb;float ru=smoothstep(.50,.62,r.b*.75+n1.r*.35+vD.z*.35+.05*smoothstep(1.2,0.,w.y));vec3 rc=mix(vec3(.085,.032,.014),vec3(.30,.115,.035),r.g*r.g*1.4)*(.6+.8*n2.g);c=mix(c*(.72+.4*r.r),rc,ru);c=mix(c,vec3(.24,.21,.17),.28*(1.-ru)*n1.g);rgh=mix(.46+.3*n2.r,.93,ru);mtl=(1.-ru)*.25;nM=vec3((r.rg-.5)*ru*.55,rgh);
      if(mt>5.){float q=fract(u.y*9.);nM.y+=(q<.5?1.:-1.)*.55*smoothstep(60.,25.,D);c*=.55+.45*smoothstep(0.,.25,min(q,1.-q)*1.4);}}
    else if(mt<4.5){vec2 q=A.y>.7?u:u;vec3 b=texture2D(tW,vec2(q.x+q.y*.02,q.y*.13)*1.3+vD.y).rgb;float l=dot(b,vec3(.4,.4,.2));c*=mix(b,vec3(l)*vec3(1.05,1.,.9),.6)*2.6;rgh=.88;}
    else if(mt<5.5){ // ferne Häuser: Fensterraster nur gezeichnet
      vec2 g=A.y>.7?vec2(0.):vec2(u.x/3.3+vD.y*7.,w.y/3.5),i=floor(g),f=fract(g)-vec2(.5,.52);vec3 h=fract(vec3(i.xyx)*vec3(.1031,.1030,.0973)+vD.y);h+=dot(h,h.yzx+33.33);float r=fract((h.x+h.y)*h.z);float aa=fwidth(g.x)+fwidth(g.y),wi=A.y>.7?0.:smoothstep(.33+aa,.33-aa,abs(f.x))*smoothstep(.31+aa,.31-aa,abs(f.y))*step(.62,fract(vD.y*13.)+.7);
      c*=(.7+.6*n1.r);c=mix(c,vec3(.022,.024,.026)+r*r*.05,wi*.92);rgh=mix(.9,.25,wi*step(.35,r));}
    else if(mt>7.5){c*=.6+.7*n2.r;rgh=.95;}
    // Verwitterung: Läufer, Sockelschmutz, Moos auf Simsen, Nässe
    if(mt<2.5||mt>4.5&&mt<5.5){float s=smoothstep(.50,.78,sk.r*.7+n1.r*.3)*(1.-up);c*=1.-.58*s;float so=smoothstep(2.4,0.,w.y+(n2.r-.5)*2.4)*(1.-up);c=mix(c,vec3(.085,.075,.055)*(.7+.6*n2.g),so*.55);}
    float ms=up*smoothstep(.36,.60,n1.g*.6+n2.r*.45)+(1.-up)*smoothstep(.60,.74,n2.g*.5+n1.b*.4+.22*smoothstep(1.6,0.,w.y))*.8*step(mt,2.5);if(mt<5.5||mt>6.5){c=mix(c,vec3(.075,.10,.028)*(.5+1.*n2.b),ms*.72);rgh=mix(rgh,.97,ms);}
    float we=uWet*(.45+.55*max(up,sk.g));c*=1.-.42*we;rgh=mix(rgh,rgh*.45,we*(1.-ms));diffuseColor.rgb=c;}`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=clamp(rgh,.08,1.);').replace('#include <metalnessmap_fragment>','float metalnessFactor=mtl;')
  .replace('#include <normal_fragment_maps>',o.local?'':'{vec3 N=normalize(vWn);vec3 q=N+T_*nM.x*1.25+B_*(abs(N.y)>.7?-nM.y:nM.y)*1.25;normal=normalize((viewMatrix*vec4(q*faceDirection,0.)).xyz);}');};m.customProgramCacheKey=()=>'stadt'+(o.local||'')+(o.side||'');return share(m);}
// ---------- Fenster: Räume dahinter per Strahl in einen gedachten Kasten, Glas mit Staub, Sprüngen und Löchern
export function glassMat(tx){const m=new THREE.MeshStandardMaterial({roughness:.1,envMapIntensity:1});m.onBeforeCompile=s=>{s.uniforms.tN={value:tx.noise};
  s.vertexShader='attribute vec4 wd;attribute vec2 uv2;varying vec2 vU;flat varying vec4 vW;varying vec3 vWn;\n'+s.vertexShader.replace('#include <begin_vertex>','#include <begin_vertex>\nvU=uv2;vW=wd;vWn=normal;');
  s.fragmentShader=s.fragmentShader.replace('#include <common>',`#include <common>
varying vec2 vU;flat varying vec4 vW;varying vec3 vWn;uniform sampler2D tN;uniform float uWet;vec3 inC=vec3(0.);float hole=0.,dst=0.;float h1(float n){return fract(sin(n*127.1)*43758.5);}`)
  .replace('#include <map_fragment>',`{float sdv=vW.z,W=vW.x,H=vW.y,kd=floor(vW.w+.5);vec3 N=normalize(vWn),T=vec3(N.z,0.,-N.x),d=normalize(vFogW),q=vec3(dot(d,T),d.y,-dot(d,N));vec2 pm=vU*vec2(W,H);
    float RW=max(3.3,W+.5),RH=max(3.1,H+.7),RD=3.6+2.5*h1(sdv+.7);vec3 p=vec3(pm.x+(RW-W)*.5,pm.y+min(.85,RH-H-.15),0.),R3=vec3(RW,RH,RD);q.z=max(q.z,.02);vec3 t=(step(0.,q)*R3-p)/q;float tm=min(t.x,min(t.y,t.z));vec3 e=p+q*tm;
    vec3 wl=mix(vec3(.30,.27,.22),mix(vec3(.20,.25,.22),vec3(.33,.22,.17),h1(sdv+2.)),h1(sdv+1.));vec3 c;vec2 f;float fa;
    if(tm==t.y){f=e.xz;fa=q.y>0.?.95:.62;c=q.y>0.?vec3(.34,.33,.31):vec3(.16,.13,.10);c*=.5+texture2D(tN,f*.31+sdv).r;if(q.y<0.)c=mix(c,vec3(.25,.23,.20),smoothstep(.56,.66,texture2D(tN,f*.19+sdv*2.).g));}
    else{f=tm==t.z?e.xy:e.zy;fa=tm==t.z?1.:.82;c=wl*(.55+.8*texture2D(tN,f*.23+sdv).r);c*=1.-.5*smoothstep(.45,.75,texture2D(tN,vec2(f.x*.5,f.y*.04)+sdv).r);c=mix(c,vec3(.36,.34,.31),smoothstep(.60,.63,texture2D(tN,f*.13+sdv*3.).b));
      if(tm==t.z&&h1(sdv+4.)>.35){vec2 o=abs(f-vec2(RW*(.3+.4*h1(sdv+5.)),1.02))-vec2(.45,1.02);if(max(o.x,o.y)<0.)c=vec3(.010);else if(max(o.x,o.y)<.07)c*=1.35;}}
    float vis=skyV(vFogW+cameraPosition,N);vec2 of=(e.xy-vec2(RW,RH)*.5)/vec2(RW,RH);float li=exp(-e.z*.62)*(1.05-.5*dot(of,of))*fa;inC=c*li*uLum*vec3(1.0,.98,.94)*(.35+vis)*1.35;
    // Vorhang, halb heruntergerissen
    if(h1(sdv+8.)>.66&&kd<2.5){float n=texture2D(tN,vec2(vU.x*.6+sdv,.3)).r,sd2=h1(sdv+9.)>.5?vU.x:1.-vU.x;float cu=step(sd2,.22+n*.45)*step(.12+n*.35,vU.y+.25*n);float fo=.6+.4*sin(pm.x*42.+n*9.);inC=mix(inC,mix(vec3(.30,.26,.20),vec3(.22,.12,.10),h1(sdv+3.))*fo*uLum*(.25+vis)*.55,cu*.94);}
    float n1=texture2D(tN,vU*.37+sdv).r,n2=texture2D(tN,vU*1.7+sdv).g;dst=clamp(.18+.75*smoothstep(.35,.8,n1)+.5*smoothstep(.25,0.,vU.y),0.,.92);dst*=.55+.6*n2;
    if(kd>.5&&kd<1.5||kd>2.5&&h1(sdv+6.)>.55){vec2 ce=vec2(.25+.5*h1(sdv+10.),.3+.45*h1(sdv+11.))*vec2(W,H),r=pm-ce;float a=atan(r.y,r.x),l=length(r);float k=floor(a*2.7+sdv*9.),ra=(.16+.62*h1(k+sdv))*min(W,H)*(.55+.6*h1(sdv+12.));float rb=(.16+.62*h1(k+1.+sdv))*min(W,H)*(.55+.6*h1(sdv+12.));float ed=mix(ra,rb,fract(a*2.7+sdv*9.));hole=step(l,ed);float cr=smoothstep(.014,.002,abs(fract(a*2.7+sdv*9.+.12*sin(l*7.))-.5)*l*.55)*step(ed,l)*smoothstep(1.4,.3,l);dst=mix(dst,1.,cr*.8);dst=mix(dst,1.,smoothstep(.02,.0,l-ed)*step(ed,l));}
    if(kd>1.5&&kd<2.5)hole=1.;diffuseColor.rgb=vec3(.24,.225,.20)*dst;}`)
  .replace('#include <roughnessmap_fragment>','float roughnessFactor=mix(.07,.75,dst*.8);').replace('#include <opaque_fragment>','outgoingLight=mix(outgoingLight+inC*(1.-dst*.85),inC,hole);\n#include <opaque_fragment>');};return share(m);}
export class Panes{constructor(){this.p=[];this.n=[];this.u=[];this.w=[];this.i=[];}
  add(a,b,c,d,n,w,h,kind){const o=this.p.length/3,s=rnd()*97;this.p.push(...a,...b,...c,...d);for(let k=0;k<4;k++){this.n.push(...n);this.w.push(w,h,s,kind);}this.u.push(0,0,1,0,1,1,0,1);this.i.push(o,o+1,o+2,o,o+2,o+3);}
  geo(){const g=new THREE.BufferGeometry(),f=(a,k)=>new THREE.Float32BufferAttribute(a,k);g.setAttribute('position',f(this.p,3));g.setAttribute('normal',f(this.n,3));g.setAttribute('uv2',f(this.u,2));g.setAttribute('wd',f(this.w,4));g.setIndex(this.i);g.computeBoundingSphere();return g;}}
// ---------- Schilder
const NAMES=['BÄCKEREI','APOTHEKE','KINO ASTRA','HOTEL ZENTRAL','FRISEUR','BUCHHANDLUNG','RADIO & TV','CAFÉ MITTE','REISEBÜRO','BLUMEN','UHREN','FOTOHAUS','MÖBEL','SCHUHE','EISENWAREN','WÄSCHEREI'];
export function signTex(){const c=document.createElement('canvas');c.width=1024;c.height=1024;const g=c.getContext('2d'),bg=['#3a2f22','#1e4a38','#5a1a1c','#23304a','#4c4a42','#6b5a2a','#2b2b2b','#4a2436'];NAMES.forEach((n,i)=>{const x=i%2*512,y=(i>>1)*128;g.fillStyle=bg[i*5%8];g.fillRect(x,y,512,128);g.fillStyle=['#d9cfb4','#e8dcc0','#c9b98a'][i%3];g.font=`${i%3?700:600} ${n.length>11?58:74}px "Barlow Condensed","Arial Narrow",sans-serif`;g.textAlign='center';g.textBaseline='middle';g.fillText(n,x+256,y+68);
    for(let k=0;k<260;k++){g.fillStyle=`rgba(${k%3?'30,22,14':'120,70,35'},${Math.random()*.35})`;const w=Math.random()*46;g.fillRect(x+Math.random()*512-w/2,y+Math.random()*128,w*(k%4?.2:1),k%4?Math.random()*50:2);}});const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.anisotropy=8;return t;}
// ---------- Häuser
const PAL={alt:[[.56,.50,.40],[.50,.45,.42],[.60,.52,.36],[.44,.47,.43],[.55,.42,.34],[.52,.52,.50]],fabrik:[[.42,.40,.38],[.36,.33,.32],[.46,.40,.36]],platte:[[.40,.40,.39],[.46,.44,.40],[.36,.38,.39]],buero:[[.30,.31,.32],[.38,.36,.33],[.24,.25,.26]]};
export function house(o,W,G,Sg){ // o: x0,x1,z0,z1,f(Stockwerke),style,faces,dmg
  const {x0,x1,z0,z1,f,style}=o,GH=4.5,FH=style==='alt'?3.7:style==='fabrik'?4.1:3.35,H=GH+(f-1)*FH,col=pick(PAL[style]),wm=style==='alt'?0:style==='fabrik'?1:2,wear=R(0,1),fr=pick([[.20,.19,.17],[.09,.10,.10],[.30,.28,.23],[.10,.13,.11]]),nx=Math.max(1,Math.round((x1-x0)/3.4)),nz=Math.max(1,Math.round((z1-z0)/3.4)),cx=(x1-x0)/nx,cz=(z1-z0)/nz;
  const dm=o.dmg,gone=(i,k,j)=>{if(!dm)return false;const a=dm.sx>0?nx-1-i:i,b=dm.sz>0?nz-1-k:k;return a+b+(f-1-j)*.62<dm.r+Math.sin(i*2.1+k*1.3+j)*.55;};
  const B={...o,H,top:H};buildings.push(B);solid(x0,x1,-1,H+1,z0,z1,'haus');const s0=rnd()*10;
  const L=[['Z',nx,cx,(r,y,d)=>[x0+r,y,z1+d],[0,0,1]],['z',nx,cx,(r,y,d)=>[x1-r,y,z0-d],[0,0,-1]],['X',nz,cz,(r,y,d)=>[x1+d,y,z1-r],[1,0,0]],['x',nz,cz,(r,y,d)=>[x0-d,y,z0+r],[-1,0,0]]];
  for(const[face,n,cw,P,N]of L){const mode=o.faces[face]||'zu';if(mode==='weg')continue;const len=n*cw,bx=(r0,r1,y0,y1,d0,d1,c,m,s=0,e=0)=>{const a=P(r0,y0,d0),b=P(r1,y1,d1);W.box(a[0],b[0],y0,y1,a[2],b[2],c,m,s,'',e);},wall=(r0,r1,y0,y1,d=0,c=col,m=wm)=>{if(r1-r0<.01||y1-y0<.01)return;W.quad(P(r0,y0,d),P(r1,y0,d),P(r1,y1,d),P(r0,y1,d),N,c,m,s0,wear);};
    const cell=(i,j)=>face==='Z'?[i,nz-1]:face==='z'?[nx-1-i,0]:face==='X'?[nx-1,nz-1-i]:[0,i];
    if(mode==='brand'){wall(0,len,0,H+1,0,col,rnd()<.6?1:wm);for(let j=1;j<f;j++)for(let i=0;i<n;i++)if(rnd()<.13){const y=GH+(j-1)*FH+1,r=i*cw+cw/2;const a=P(r-.45,y,.01),b=P(r+.45,y,.01),c=P(r+.45,y+1.1,.01),d=P(r-.45,y+1.1,.01);G.add(a,b,c,d,N,.9,1.1,pick([0,1,2]));bx(r-.55,r+.55,y-.1,y,0,.1,col,2);}continue;}
    for(let j=0;j<f;j++){const y0=j?GH+(j-1)*FH:0,y1=j?y0+FH:GH;
      for(let i=0;i<n;i++){const r0=i*cw,r1=r0+cw,[ci,ck]=cell(i,j);
        if(gone(ci,ck,j)){continue;}
        const op=(ow,y2,y3,dp,kind,mull)=>{ // Öffnung mit Laibung, Rahmen und Scheibe
          const a=r0+(cw-ow)/2,b=a+ow;wall(r0,a,y0,y1);wall(b,r1,y0,y1);wall(a,b,y0,y2);wall(a,b,y3,y1);const q=(u,v,w2,x,n2)=>W.quad(u,v,w2,x,n2,col.map(v=>v*.92),wm,s0,wear);
          q(P(a,y2,0),P(a,y2,-dp),P(a,y3,-dp),P(a,y3,0),nrm(P,1));q(P(b,y2,-dp),P(b,y2,0),P(b,y3,0),P(b,y3,-dp),nrm(P,-1));q(P(a,y2,0),P(b,y2,0),P(b,y2,-dp),P(a,y2,-dp),[0,1,0]);q(P(a,y3,-dp),P(b,y3,-dp),P(b,y3,0),P(a,y3,0),[0,-1,0]);
          const g=-dp+.02;G.add(P(a,y2,g),P(b,y2,g),P(b,y3,g),P(a,y3,g),N,ow,y3-y2,kind);
          if(mull&&kind!==2||mull&&rnd()<.6){const t=.055,d0=g,d1=g+.05;bx(a,b,y2,y2+t,d0,d1,fr,3,s0,.3);bx(a,b,y3-t,y3,d0,d1,fr,3,s0,.3);bx(a,a+t,y2+t,y3-t,d0,d1,fr,3,s0,.3);bx(b-t,b,y2+t,y3-t,d0,d1,fr,3,s0,.3);for(let k=1;k<mull[0];k++){const x=a+ow*k/mull[0];bx(x-.024,x+.024,y2+t,y3-t,d0,d1-.01,fr,3,s0,.3);}for(let k=1;k<mull[1];k++){const y=y2+(y3-y2)*(mull[1]===2?.70:k/mull[1]);bx(a+t,b-t,y-.024,y+.024,d0,d1-.01,fr,3,s0,.3);}}
          return[a,b,g];};
        const kd=rnd()<.42?0:rnd()<.66?1:2;
        if(j===0){ // Erdgeschoss
          if(mode==='laden'){const rs=rnd();if(rs<.13){const[a,b]=op(1.5,0.02,2.6,.35,2,[1,1]);bx(a+.05,a+.12,.02,2.5,-.32,-.1,[.16,.10,.07],4,rnd());}
            else{const[a,b,g]=op(cw-.55,.45,3.25,.28,rs<.45?3:rnd()<.5?1:2,[2,1]);if(rs>.62){const yo=rnd()<.6?.5:R(.8,2.4);W.quad(P(a,yo,-.06),P(b,yo+R(-.25,.25),-.06),P(b,3.25,-.06),P(a,3.25,-.06),N,pick([[.28,.29,.28],[.22,.26,.28],[.34,.30,.22]]),6,rnd(),.3);bx(a,b,3.12,3.34,-.12,.10,[.22,.22,.21],3,rnd(),.2);}
              else if(rs>.50){for(let k=0;k<4;k++){const y=.7+k*.62+R(-.1,.1);W.beam(P(a-.1,y,.03),P(b+.1,y+R(-.22,.22),.03),.035,.24,[.36,.31,.25],4,rnd());}}}
            if(i%3===1&&n>2&&rnd()<.75){const k=Math.floor(rnd()*NAMES.length),w2=Math.min(3.9,cw*1.15),y=3.48,c=r0+cw/2;bx(c-w2/2,c+w2/2,y,y+.92,.02,.14,[.12,.11,.10],3,rnd(),.4);Sg.push([P(c-w2/2+.03,y+.04,.147),P(c+w2/2-.03,y+.04,.147),P(c+w2/2-.03,y+.88,.147),P(c-w2/2+.03,y+.88,.147),N,k]);}}
          else op(1.25,1.3,3.3,.25,kd,[2,2]);continue;}
        if(style==='alt'){const[a,b]=op(1.28,y0+.78,y0+2.95,.27,kd,[2,2]);bx(a-.12,b+.12,y0+.66,y0+.78,-.02,.15,col.map(v=>v*1.05),2,s0);bx(a-.16,b+.16,y0+2.98,y0+3.14,0,.10,col.map(v=>v*1.08),2,s0);if(j%2)bx(a-.22,b+.22,y0+3.14,y0+3.22,0,.20,col,2,s0);for(const x of[a-.15,b+.02])bx(x,x+.13,y0+.78,y0+2.98,0,.05,col.map(v=>v*1.06),0,s0,wear);
          if(kd===2&&rnd()<.4)for(let k=0;k<2+rnd()*2;k++){const y=y0+1.1+k*.6;W.beam(P(a-.15,y,.05),P(b+.15,y+R(-.35,.35),.05),.03,.22,[.38,.33,.27],4,rnd());}}
        else if(style==='fabrik'){op(cw-.75,y0+.95,y0+3.45,.34,kd,[4,4]);const a=r0+.37;bx(a-.08,r1-.29,y0+.83,y0+.95,-.05,.12,[.40,.39,.37],2,s0);bx(a-.05,r1-.32,y0+3.45,y0+3.68,0,.025,[.40,.39,.37],2,s0);}
        else if(style==='platte'){const bal=(i+(o.x0|0))%3===1;op(bal?2.1:1.7,bal?y0+.08:y0+.85,y0+2.5,.2,kd,[bal?3:2,1]);bx(r0-.012,r0+.012,y0,y1,0,.004,[.10,.10,.09],2);
          if(bal){bx(r0+.15,r1-.15,y0-.10,y0+.05,0,1.25,[.44,.43,.41],2,s0);if(rnd()<.85)bx(r0+.15,r1-.15,y0+.05,y0+1.0,1.17,1.25,pick([[.38,.33,.24],[.26,.33,.34],[.42,.41,.38]]),rnd()<.5?6:2,rnd(),.2);for(const x of[r0+.15,r1-.21])bx(x,x+.06,y0+.05,y0+1.0,.0,1.2,[.3,.3,.29],3,rnd(),.4);}
          else if(rnd()<.16)bx(r0+cw/2-.42,r0+cw/2+.42,y0+.22,y0+.78,0,.38,[.42,.41,.38],3,rnd(),.35);}
        else{op(cw-.22,y0+.62,y1-.06,.12,rnd()<.45?0:rnd()<.62?3:2,[2,1]);bx(r0-.07,r0+.07,y0,y1,0,.20,col.map(v=>v*.8),3,s0,.1);}
      }
      if(style==='alt'&&(j===0||j===f-1)&&!dm)bx(-.12,len+.12,y1-.22,y1,0,.24,col.map(v=>v*1.08),2,s0);else if(style==='buero'&&j)bx(0,len,y0-.06,y0+.10,0,.14,col,3,s0,.1);
    }
    if(!dm){if(style==='alt'){bx(-.35,len+.35,H-.05,H+.22,0,.48,col.map(v=>v*1.08),2,s0);bx(-.2,len+.2,H-.32,H-.05,0,.26,col.map(v=>v*1.02),2,s0);for(let r=.4;r<len;r+=.62)bx(r-.09,r+.09,H-.30,H-.05,.24,.42,col,2,s0);}bx(0,len,H,H+(style==='alt'?.7:1.0),-.3,.02,col.map(v=>v*.95),wm,s0,wear);
      if(style==='alt')for(let i=0;i<=n;i+=n)bx(i*cw-.28*(i?1:0)-.02,i*cw+.28*(i?0:1)+.02,GH,H-.3,0,.09,col.map(v=>v*1.05),2,s0);
      const dr=.35;W.cyl(...(p=>[p[0],.2,H,p[2]])(P(len-dr,0,.11)),.055,.055,6,[.24,.25,.24],3,rnd(),false);}
    if(mode!=='weg'&&rnd()<.62)ivySpots.push({P,N,len,H,r:R(1,len-1),w:R(2.2,5.5),h:R(.35,1)*H});
  }
  // Dach und offene Bruchkante
  const RC=[.20,.19,.18];for(let i=0;i<nx;i++)for(let k=0;k<nz;k++){let t=f;while(t>0&&gone(i,k,t-1))t--;const y=t?GH+(t-1)*FH:.3,a=x0+i*cx,b=a+cx,c=z0+k*cz,d=c+cz;W.quad([a,y,d],[b,y,d],[b,y,c],[a,y,c],[0,1,0],t===f?RC:[.34,.33,.31],t===f?2:7,rnd());
    if(dm){for(const[di,dk,A,B2,N]of[[1,0,[b,d],[b,c],[1,0,0]],[-1,0,[a,c],[a,d],[-1,0,0]],[0,1,[a,d],[b,d],[0,0,1]],[0,-1,[b,c],[a,c],[0,0,-1]]]){const ii=i+di,kk=k+dk,edge=ii<0||kk<0||ii>=nx||kk>=nz;let u=0;if(!edge){u=f;while(u>0&&gone(ii,kk,u-1))u--;}if(edge)continue;
        for(let j=u;j<t;j++){const y0=j?GH+(j-1)*FH:0,y1=j?y0+FH:GH,w=[.40,.37,.31].map(v=>v*R(.75,1.15));G.add([A[0],y0,A[1]],[B2[0],y0,B2[1]],[B2[0],y1,B2[1]],[A[0],y1,A[1]],N,Math.hypot(A[0]-B2[0],A[1]-B2[1]),y1-y0,2);
          const e=.35+rnd()*.9,x2=N[0]*e,z2=N[2]*e;W.box(Math.min(A[0],B2[0],A[0]+x2,B2[0]+x2),Math.max(A[0],B2[0],A[0]+x2,B2[0]+x2),y0-.16,y0+.06,Math.min(A[1],B2[1],A[1]+z2,B2[1]+z2),Math.max(A[1],B2[1],A[1]+z2,B2[1]+z2),[.42,.41,.39],2,rnd());
          for(let q=0;q<4;q++){const s=rnd(),X=A[0]+(B2[0]-A[0])*s,Z=A[1]+(B2[1]-A[1])*s;W.beam([X+x2,y0-.05,Z+z2],[X+x2*1+N[0]*R(.3,1.1)+R(-.2,.2),y0+R(-.7,.25),Z+z2+N[2]*R(.3,1.1)+R(-.2,.2)],.022,.022,[.20,.10,.06],3,rnd());}W.box(A[0]-.14,A[0]+.14,y0,y1,A[1]-.14,A[1]+.14,w,rnd()<.5?1:2,rnd());}}}}
  if(!dm){const n=2+rnd()*4;for(let k=0;k<n;k++){const a=R(x0+2,x1-4),c=R(z0+2,z1-4),w=R(1,2.6),h=R(.8,2.4);W.box(a,a+w,H,H+h,c,c+w*R(.6,1.2),pick([[.36,.35,.33],[.30,.31,.30],[.32,.20,.15]]),pick([2,3,1]),rnd(),'',.3);}
    if(f>6&&rnd()<.6){const a=(x0+x1)/2,c=(z0+z1)/2;for(const[u,v]of[[-1,-1],[1,-1],[1,1],[-1,1]])W.beam([a+u*1.1,H,c+v*1.1],[a+u*.9,H+3,c+v*.9],.12,.12,[.26,.22,.18],3,rnd(),.6);W.cyl(a,H+3,H+5.6,c,1.45,1.45,14,[.34,.27,.21],4,rnd());W.cyl(a,H+5.6,H+6.5,c,1.55,.1,14,[.22,.20,.18],3,rnd());}
    if(rnd()<.7){const a=R(x0+2,x1-2),c=R(z0+2,z1-2),h=R(3,7);W.beam([a,H,c],[a+R(-.4,.4),H+h,c],.05,.05,[.2,.2,.2],3,0,.5);for(let q=1;q<4;q++)W.beam([a-.7/q,H+h*(.6+q*.1),c],[a+.7/q,H+h*(.6+q*.1),c],.025,.025,[.2,.2,.2],3,0,.5);}}
  else mounds.push({x:dm.sx>0?x1+1:x0-1,z:dm.sz>0?z1+1:z0-1,r:R(6.5,8.5),h:R(1.8,2.6)});
  return B;}
const nrm=(P,s)=>{const a=P(0,0,0),b=P(1,0,0);return[(b[0]-a[0])*s,0,(b[2]-a[2])*s];};
// ---------- Untergrundhöhe
export const inBlock=(x,z)=>{const a=Math.abs(x);if(a>AV-5&&a<SX-SH+4.5){const q=Math.abs(z);if(q<ZH+14&&q>ZH-4.5&&a<AV+11)return false;if(q>ZH-4.5&&q<84-ZH+4.5)return true;if(q>84+ZH-4.5)return true;}return a>SX+SH-4.5||a>AV-5&&Math.abs(z)>84+ZH-4.5;};
export const moundH=(x,z)=>{let h=0;for(const m of mounds){const d=Math.hypot(x-m.x,z-m.z)/m.r;if(d<1){const q=1-d*d,b=Math.sin(x*1.9+m.x)*Math.sin(z*2.3+m.z)*.14+Math.sin(x*4.7)*Math.sin(z*4.1)*.05;h=Math.max(h,m.h*q*q*(1+b)*(m.e?1:1));}}return h;};
export const groundH=(x,z)=>Math.max(inBlock(x,z)?.14:0,moundH(x,z)-.05);
