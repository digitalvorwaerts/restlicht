#!/bin/bash
# Baut Restlicht aus den Quellen: im Ordner "quelle" ausführen, Ergebnis liegt in Restlicht-App/
# Nötig: Node, Python mit numpy, opencv-python-headless, scikit-image, cairocffi
set -e
cat > build/pack.mjs <<'ENDE'
import fs from 'fs';import {execSync} from 'child_process';import {MeshoptSimplifier as S} from 'meshoptimizer';await S.ready;
const Z={rechts:9500,links:9500,limousine:9000,kombi:9000,transporter:9000},M={};
for(const[n,z]of Object.entries(Z)){const r=f=>{const b=fs.readFileSync(f);return b.buffer.slice(b.byteOffset,b.byteOffset+b.length)},v=new Float32Array(r(`/tmp/sdf_${n}.v`)),t=new Uint32Array(r(`/tmp/sdf_${n}.t`));
  const[i,e]=S.simplify(t,v,3,z*3,.02);const map=new Map(),p=[],ix=[];for(const k of i){if(!map.has(k)){map.set(k,p.length/3);p.push(v[k*3],v[k*3+1],v[k*3+2]);}ix.push(map.get(k));}fs.writeFileSync(`/tmp/dez_${n}.v`,Buffer.from(new Float32Array(p).buffer));M[n]={p,ix};console.log(n,ix.length/3,p.length/3,e.toFixed(4));}
execSync('python3 build/sdf.py normalen',{stdio:'inherit'});
const ch=[];let off=0;const put=a=>{const b=Buffer.from(a.buffer,a.byteOffset,a.byteLength),q=(4-b.length%4)%4,o=off;ch.push(b,Buffer.alloc(q));off+=b.length+q;return[o,a.length]},out={};
for(const n in M){const b=fs.readFileSync(`/tmp/dez_${n}.n`),g=new Float32Array(b.buffer.slice(b.byteOffset,b.byteOffset+b.length)),{p,ix}=M[n],s=Math.max(...p.map(Math.abs));out[n]={s,p:put(Int16Array.from(p,v=>Math.round(v/s*32767))),n:put(Int8Array.from(g,(v,i)=>i%4===3?Math.round(v):Math.max(-127,Math.min(127,Math.round(v*127))))),i:put(Uint16Array.from(ix))};}
fs.writeFileSync('site/formen.json',JSON.stringify({m:out,b64:Buffer.concat(ch).toString('base64')}));console.log(off);
ENDE
# --- Bibliotheken
[ -f package.json ] || npm init -y >/dev/null
npm i --no-audit --no-fund three@0.187.0 meshoptimizer @fontsource/barlow @fontsource/barlow-condensed >/dev/null
# --- gemeinsame Dateien aus dem Schwesterspiel Morgenring (Himmel, Bäume, Blätter, Boden)
R=https://raw.githubusercontent.com/digitalvorwaerts/morgenring/a49efe2bfe23f64b78a9d54b6598d967d1aa1e1e
for f in asphalt.jpg asphalt_n.jpg bark.jpg dirt.jpg env.png grass.jpg leaf_ash.webp leaf_aspen.webp leaf_oak.webp noise.png sky.jpg trees.json trees_data.json; do curl -sfL -o site/$f $R/$f; done
# --- Asphalt etwas heller und wärmer als auf der Rennstrecke
python3 -c "
import cv2,numpy as np
a=cv2.imread('site/asphalt.jpg').astype('f4')*np.array([1.16,1.24,1.30],'f4');cv2.imwrite('site/asphalt.jpg',a.clip(0,255).astype('u1'),[1,88])"
# --- Baustoffe berechnen, Hände und Autos als Abstandsfelder formen
for t in concrete brick plaster slabs rust road rubble ivy; do python3 build/tex.py $t; done
python3 build/sdf.py; node build/pack.mjs
python3 build/pwa.py
