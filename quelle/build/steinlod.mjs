// Vereinfachte Fassungen der gescannten Steine (gleiche Eckpunkte, weniger Dreiecke) für Entfernung und Schatten
import {MeshoptSimplifier as S} from 'meshoptimizer';import fs from 'fs';await S.ready;
const R=JSON.parse(fs.readFileSync('site/rocks.json')),o=[];for(const k of[0,1]){const r=R[k],[i,e]=S.simplifySloppy(Uint32Array.from(r.i),Float32Array.from(r.p),3,null,270,.25);console.log(k,r.i.length/3,'→',i.length/3,e);o.push([...i]);}
fs.writeFileSync('site/steinlod.js','// Erzeugt von build/steinlod.mjs\nexport const FERN='+JSON.stringify(o)+';\n');
