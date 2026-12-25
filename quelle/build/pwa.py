# Baut aus site/ die fertige Web-App: eigene Schriften, three.js lokal, Symbol, Manifest und Offline-Speicher
import shutil,os,re,json,hashlib,cv2,numpy as np
S='site/';O='Restlicht-App/';shutil.rmtree(O,ignore_errors=True);shutil.copytree(S,O);T='node_modules/three/';os.makedirs(O+'lib');os.makedirs(O+'fonts')
for f in('three.module.js','three.core.js'):shutil.copy(T+'build/'+f,O+'lib/'+f)
shutil.copy(T+'LICENSE',O+'lib/LICENSE-three.txt');css=''
for fam,p,w in(('Barlow','barlow',(400,500,600)),('Barlow Condensed','barlow-condensed',(500,600,700))):
  shutil.copy(f'node_modules/@fontsource/{p}/LICENSE',O+f'fonts/LICENSE-{p}.txt')
  for x in w:
    n=f'{p}-latin-{x}-normal.woff2';shutil.copy(f'node_modules/@fontsource/{p}/files/{n}',O+'fonts/'+n);css+=f"@font-face{{font-family:'{fam}';font-weight:{x};font-display:swap;src:url(fonts/{n}) format('woff2')}}"
# App-Symbol: dunkle Häuserzeile, ein einziges Fenster leuchtet noch
N=1024;y,x=np.mgrid[:N,:N].astype('f4')/N;c=lambda *v:np.array(v[::-1],'f4');mix=lambda a,b,t:a+(b-a)*np.clip(t,0,1)[...,None]
im=mix(c(16,24,38),c(66,78,90),y/.55);im=mix(im,c(190,164,126),(y-.42)/.45)
def haus(k,L):
  global im
  for a,b,h in L:im=mix(im,c(*k),np.minimum(np.minimum((x-a)*N,(b-x)*N),(y-h)*N)+.5)
haus((74,82,88),[(0,.16,.46),(.18,.33,.38),(.36,.5,.5),(.53,.68,.40),(.72,.86,.47),(.88,1,.41)]);haus((40,47,54),[(0,.24,.58),(.30,.44,.52),(.62,.78,.56),(.82,1,.50)]);haus((17,20,24),[(0,.12,.70),(.20,.27,.30),(.20,.62,.25),(.68,1,.72)])
for j in range(7):
  for i in range(4):
    a,b=.25+i*.09,.32+j*.095
    if (i,j)!=(2,3):haus((29,34,39),[]);m=np.minimum(np.minimum((x-a)*N,(a+.05-x)*N),np.minimum((y-b)*N,(b+.058-y)*N))+.5;im=mix(im,c(33,39,45),m)
a,b=.43,.605;d=np.hypot(np.maximum(abs(x-a-.025)-.025,0),np.maximum(abs(y-b-.029)-.029,0));im=im+c(255,190,95)*(.62*np.exp(-(d/.10)**1.1))[...,None];im=mix(im,c(255,226,158),.5-d*N)
im=cv2.GaussianBlur(im.astype('f4'),(0,0),1.1).clip(0,255).astype('u1')
for z,f in((180,'icon-180.png'),(192,'icon-192.png'),(512,'icon-512.jpg')):cv2.imwrite(O+f,cv2.resize(im,(z,z),interpolation=cv2.INTER_AREA))
p=open(O+'index.html').read();q=re.sub(r'<link rel="stylesheet" href="https://fonts[^\n]+',lambda m:f'''<link rel="manifest" href="manifest.webmanifest"><link rel="apple-touch-icon" href="icon-180.png"><link rel="icon" href="icon-192.png">
<meta name="description" content="Egoshooter im Browser: eine verlassene Großstadt, drei Störsender und Wachmaschinen außer Kontrolle.">
<meta name="apple-mobile-web-app-capable" content="yes"><meta name="mobile-web-app-capable" content="yes"><meta name="apple-mobile-web-app-title" content="Restlicht"><meta name="apple-mobile-web-app-status-bar-style" content="black-translucent"><meta name="theme-color" content="#14171a">
<style>{css}</style>''',p);assert q!=p
p=re.sub(r'<script type="importmap">.*?</script>','<script type="importmap">{"imports":{"three":"./lib/three.module.js"}}</script>',q)
p=p.replace('</body>','<script>if("serviceWorker" in navigator)addEventListener("load",()=>navigator.serviceWorker.register("sw.js"));</script>\n</body>');open(O+'index.html','w').write(p)
json.dump({"name":"Restlicht","short_name":"Restlicht","description":"Egoshooter in einer verlassenen Großstadt","lang":"de","start_url":"./","scope":"./","display":"fullscreen","orientation":"landscape","background_color":"#14171a","theme_color":"#14171a","icons":[{"src":"icon-192.png","sizes":"192x192","type":"image/png"},{"src":"icon-512.jpg","sizes":"512x512","type":"image/jpeg"}]},open(O+'manifest.webmanifest','w'),ensure_ascii=False,indent=1)
F=sorted(os.path.relpath(os.path.join(d,f),O) for d,_,fs in os.walk(O) for f in fs);H=hashlib.sha1(b''.join(open(O+f,'rb').read() for f in F)).hexdigest()[:10]
open(O+'sw.js','w').write(f'''// Offline-Speicher: lädt beim ersten Besuch alle Dateien
const V='restlicht-{H}',F={json.dumps(['./']+[f for f in F if 'LICENSE' not in f])};
addEventListener('install',e=>e.waitUntil(caches.open(V).then(c=>c.addAll(F)).then(()=>skipWaiting())));
addEventListener('activate',e=>e.waitUntil(caches.keys().then(k=>Promise.all(k.filter(x=>x.startsWith('restlicht-')&&x!==V).map(x=>caches.delete(x)))).then(()=>clients.claim())));
addEventListener('fetch',e=>{{if(e.request.method==='GET'&&new URL(e.request.url).origin===location.origin)e.respondWith(caches.open(V).then(c=>c.match(e.request,{{ignoreSearch:true}})).then(r=>r||fetch(e.request)));}});
''');print('fremde Adressen:',re.findall(r'(?:src|href)="https?://[^"]+',p),len(F),'Dateien')
