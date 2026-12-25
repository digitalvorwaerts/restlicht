# Prozedurale, kachelbare Materialien: Farbe (sRGB) und Relief (R,G Normale, B Rauheit)
import numpy as np,cv2,sys
from numpy.fft import fft2,ifft2,fftfreq
N=1024;O='site/';rs=np.random.RandomState(7)
fx,fy=np.meshgrid(fftfreq(N)*N,fftfreq(N)*N);fr=np.hypot(fx,fy);fr[0,0]=1
def noise(lo,hi,p=1.6,ax=1.,ay=1.,seed=0): # Bandrauschen, 0..1
  r=np.random.RandomState(seed);f=np.hypot(fx*ax,fy*ay);f[0,0]=1;w=f**-p*(1/(1+(lo/f)**6))*(1/(1+(f/hi)**6));w[0,0]=0
  a=ifft2(fft2(r.randn(N,N))*w).real;a=(a-a.mean())/a.std();return np.clip(a*.18+.5,0,1).astype('f4')
S=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
mix=lambda a,b,t:a+(b-a)*t
def col(*c):return np.array(c,'f4')[None,None]
def warp(im,dx,dy):
  y,x=np.mgrid[0:N,0:N].astype('f4');return cv2.remap(im,((x+dx)%N).astype('f4'),((y+dy)%N).astype('f4'),cv2.INTER_LINEAR,borderMode=cv2.BORDER_WRAP)
def blur(a,s):
  k=int(s*6)|1;p=k;b=np.pad(a,((p,p),(p,p))+((0,0),)*(a.ndim-2),mode='wrap');return cv2.GaussianBlur(b,(k,k),s)[p:-p,p:-p]
def save(n,rgb,h,rough,k): # h in Texeln
  rgb=np.clip(rgb,0,1);s=np.where(rgb<=.0031308,rgb*12.92,1.055*np.maximum(rgb,1e-6)**(1/2.4)-.055)
  cv2.imwrite(O+n+'.jpg',(s[:,:,::-1]*255+rs.rand(N,N,1)).clip(0,255).astype('u1'),[1,88])
  gx=(np.roll(h,-1,1)-np.roll(h,1,1))*.5*k;gy=(np.roll(h,-1,0)-np.roll(h,1,0))*.5*k;l=np.sqrt(gx*gx+gy*gy+1)
  o=np.dstack([-gx/l*.5+.5,gy/l*.5+.5,np.clip(rough,0,1)]);cv2.imwrite(O+n+'_n.jpg',(o[:,:,::-1]*255).round().clip(0,255).astype('u1'),[1,90]);print(n,rgb.mean((0,1)).round(3))
def vor(n,seed,jit=.85): # Voronoi: F1, F2, Nummer (kachelbar)
  r=np.random.RandomState(seed);P=r.rand(n,n,2)*jit+(1-jit)/2;y,x=np.mgrid[0:N,0:N].astype('f4')*n/N;ix=x.astype(int);iy=y.astype(int);a=np.full((N,N),9.,'f4');b=a.copy();d=np.zeros((N,N),int)
  for j in range(-2,3):
    for i in range(-2,3):
      cx=ix+i;cy=iy+j;q=P[cy%n,cx%n];e=np.hypot(cx+q[...,0]-x,cy+q[...,1]-y);m=e<a;b=np.where(m,a,np.minimum(b,e));d=np.where(m,(cy%n)*n+cx%n,d);a=np.where(m,e,a)
  return a,b,d
def cracks(n,seed,w): # Rissnetz mit verzerrten Kanten
  a,b,d=vor(n,seed);e=(b-a).astype('f4');q=26;e=warp(e,(noise(4,40,1.4,seed=seed+1)-.5)*q*3,(noise(4,40,1.4,seed=seed+2)-.5)*q*3);return 1-S(0,w,e),d
n1=noise(2,400,1.15,seed=1);n2=noise(3,60,1.3,seed=2);n3=noise(30,500,.7,seed=3);n4=noise(1,14,1.3,seed=4);n5=noise(120,512,.2,seed=5);st=noise(1.5,300,1.2,.10,1.,seed=6)
def concrete():
  pits=np.zeros((N,N),'f4');r=np.random.RandomState(3)
  for _ in range(420):
    x,y=r.randint(0,N,2);q=r.rand()**3*5+1
    for ox in(-N,0,N):
      for oy in(-N,0,N):cv2.circle(pits,(int(x+ox),int(y+oy)),int(q),float(.4+.6*r.rand()),-1,cv2.LINE_AA)
  cr,_=cracks(3,11,.018);cr*=S(.45,.62,n4);board=np.abs(((np.arange(N)/N*8)%1)-.5)*2;bd=S(.975,1.,board)[:,None]*S(.35,.6,n2)
  h=n1*2.2+n3*.9-pits*1.5-cr*3-bd*1.2;v=.72+.38*n1+.22*(n4-.5)+.12*(n5-.5);c=col(.36,.352,.335)*v[...,None];c=mix(c,col(.27,.235,.18),(S(.52,.75,st)*.5)[...,None]);c*=(1-.55*pits*.7-.75*cr-.35*bd)[...,None]
  save('beton',c,h,.80+.16*n3-.1*S(.6,.8,n4),1.5)
def brick():
  rows,cols=16,8;y,x=np.mgrid[0:N,0:N].astype('f4');x=x+(n2-.5)*3;y=y+(noise(3,60,1.3,seed=22)-.5)*3;v=y/N*rows;ro=np.floor(v).astype(int);u=x/N*cols+.5*(ro%2);co=np.floor(u).astype(int);fu=(u-co)*N/cols;fv=(v-ro)*N/rows
  r=np.random.RandomState(5);R=r.rand(rows,cols,4)[ro%rows,co%cols];ed=np.minimum(np.minimum(fu,N/cols-fu),np.minimum(fv,N/rows-fv));ed=ed+(n3-.5)*5+(n5-.5)*2
  m=S(3.2,6.2,ed);chip=S(.63,.70,n2+(R[...,3]-.5)*.25)*S(16,4,ed);m=m*(1-chip*.8);bow=S(4,17,ed)
  a=mix(col(.30,.105,.062),col(.40,.17,.105),R[...,:1]);a=mix(a,col(.16,.075,.06),(R[...,1:2]>.84)*.8);a=mix(a,col(.42,.27,.19),(R[...,2:3]>.88)*.6);a=a*(.66+.62*n1[...,None])*(.9+.25*(n5[...,None]-.5))
  mo=col(.36,.335,.30)*(.6+.7*n3[...,None]);c=mix(mo,a,m[...,None]);soot=S(.5,.78,st)[...,None];c=mix(c,c*.45,soot*.7);eff=S(.62,.8,noise(2,30,1.2,seed=31))[...,None];c=mix(c,col(.48,.45,.42),eff*.28)
  h=m*5+bow*m*2.0+R[...,0]*1.6*m+n1*2.4*m+n3*1.3;save('ziegel',c,h,mix(.95,.84+.1*n3,m),1.15)
def plaster():
  cr,_=cracks(4,41,.013);cr2,_=cracks(13,43,.03);cr=np.maximum(cr*S(.38,.55,n4),cr2*S(.60,.72,noise(2,12,1.3,seed=44))*.7);tr=noise(12,220,1.0,1.3,1.,seed=45)
  v=.80+.18*n1+.12*(n4-.5);c=col(.60,.585,.55)*v[...,None];c=mix(c,col(.36,.31,.245),(S(.5,.8,st)*.55)[...,None]);c*=(1-.72*cr)[...,None];h=tr*2.4+n3*.8+n1*1.2-cr*3.;save('putz',c,h,.86+.1*n3,1.1)
def slabs():
  n=4;y,x=np.mgrid[0:N,0:N].astype('f4');gx=x/N*n;gy=y/N*n;ix=np.floor(gx).astype(int);iy=np.floor(gy).astype(int);fu=(gx-ix)*N/n;fv=(gy-iy)*N/n;ed=np.minimum(np.minimum(fu,N/n-fu),np.minimum(fv,N/n-fv))+(n3-.5)*4;R=np.random.RandomState(8).rand(n,n,4)[iy%n,ix%n]
  cr,_=cracks(5,51,.022);cr*=(R[...,0]>.45);g=1-S(2.5,7,ed);ag=np.zeros((N,N),'f4');a,b,d=vor(110,52);ag=S(.42,.25,a)*np.random.RandomState(1).rand(110*110)[d]
  v=.62+.3*n1+.28*ag+(R[...,1]-.5)*.25;c=col(.31,.30,.285)*v[...,None];c=mix(c,col(.10,.085,.06),np.maximum(g,cr)[...,None]*.9);mo=S(.52,.7,n2)*S(40,2,ed);c=mix(c,col(.075,.10,.03)*(.6+.8*n3[...,None]),(mo*.85)[...,None])
  tilt=(R[...,2]-.5)*(fu/N*n-.5)+(R[...,3]-.5)*(fv/N*n-.5);h=n1*1.8+ag*1.1-g*7-cr*4+tilt*7+mo*1.5;save('platten',c,h,.82+.12*n3,1.1)
def rust(): # R: Lack abgeplatzt, G: Rosttiefe, B: Kratzer/Staub -- Farbe entsteht im Shader
  a=noise(2,200,1.35,seed=61);run=noise(2,200,1.3,.10,1.,seed=62);b=np.clip(a*.62+run*.38,0,1);sp=S(.60,.72,noise(20,300,.9,seed=63))
  y=np.zeros((N,N),'f4');r=np.random.RandomState(6)
  for _ in range(170):
    x0,y0=r.randint(0,N,2);t=r.rand()*6.28;l=r.rand()**2*180+12;cv2.line(y,(x0,y0),(int(x0+np.cos(t)*l),int(y0+np.sin(t)*l)),float(.3+.7*r.rand()),1,cv2.LINE_AA)
  cv2.imwrite(O+'rost.jpg',(np.dstack([np.clip(.5*y+.5*n3,0,1),np.clip(n1*.7+n3*.3,0,1),np.clip(b*.86+sp*.14,0,1)])*255).astype('u1'),[1,90]);print('rost')
def road(): # R: Risse, G: Flicken, B: Schlagloch-/Abnutzungsfeld
  c1,_=cracks(5,71,.020);c2,_=cracks(22,72,.045);al=S(.56,.66,noise(1.5,10,1.3,seed=73));c3,d=cracks(4,75,.012);p=np.random.RandomState(9).rand(16)[d%16]
  cv2.imwrite(O+'risse.jpg',(np.dstack([noise(1.5,40,1.3,seed=74),(p>.7)*.7+.3*c3,np.clip(np.maximum(c1*S(.3,.5,n4),c2*al),0,1)])*255).astype('u1'),[1,90]);print('risse')
def rubble():
  H=np.zeros((N,N),'f4');C=np.zeros((N,N,3),'f4')+.5;r=np.random.RandomState(12);base=n1*8;H+=base;C[:]=col(.20,.18,.155)*(.5+n1[...,None])
  for k in range(2600):
    q=int(4+60*(1-k/2600)**2.2*r.rand()+3);x,y=r.randint(0,N,2);t=r.rand()*3.14;m=r.randint(4,7);an=np.sort(r.rand(m))*6.28;P=np.stack([np.cos(an),np.sin(an)*(.55+.45*r.rand())],1)*q;ro=np.array([[np.cos(t),-np.sin(t)],[np.sin(t),np.cos(t)]]);P=P@ro.T
    s=q+3;ms=np.zeros((2*s,2*s),'f4');cv2.fillPoly(ms,[(P+s).astype('i4')],1,cv2.LINE_AA);yy,xx=np.mgrid[-s:s,-s:s];gx,gy=(r.rand(2)-.5)*.9;hh=(q*.55+gx*xx+gy*yy+4)*1.;bev=np.minimum(cv2.distanceTransform((ms>.5).astype('u1'),2,3),4)
    I=np.ix_((y+yy[:,0])%N,(x+xx[0])%N);cur=H[I];nh=hh*.6+bev*1.2+cur.mean()*.55;w=ms*(nh>cur-2);H[I]=mix(cur,np.maximum(nh,cur*.2),w)
    kd=r.rand();cc=(col(.36,.35,.33) if kd<.62 else col(.33,.13,.085) if kd<.86 else col(.46,.44,.40))*(.55+.7*r.rand());C[I]=mix(C[I],cc*(.75+.5*n3[I][...,None]),w[...,None])
  ao=np.clip(1-(blur(H,14)-H)*.030,.25,1.15);save('schutt',C*ao[...,None]*(.75+.5*n1[...,None]),blur(H,.8),.9+.08*n3,.42)
def ivy():
  import cairocffi as ca
  W=512;s=ca.ImageSurface(ca.FORMAT_ARGB32,W,W);g=ca.Context(s);r=np.random.RandomState(21)
  def leaf(x,y,q,a,c):
    g.save();g.translate(x,y);g.rotate(a);g.scale(q,q);pts=[(0,0),(.32,.10),(.52,-.05),(.44,.28),(.50,.52),(.24,.52),(0,1.0)];g.move_to(0,.04)
    g.curve_to(.16,-.10,.40,-.10,.50,.02);g.curve_to(.40,.16,.40,.24,.62,.40);g.curve_to(.42,.46,.30,.48,.20,.60);g.curve_to(.14,.76,.06,.90,0,1.02);g.curve_to(-.06,.90,-.14,.76,-.20,.60);g.curve_to(-.30,.48,-.42,.46,-.62,.40);g.curve_to(-.40,.24,-.40,.16,-.50,.02);g.curve_to(-.40,-.10,-.16,-.10,0,.04);g.close_path()
    p=ca.LinearGradient(-.5,0,.5,.6);p.add_color_stop_rgba(0,*[v*.72 for v in c],1);p.add_color_stop_rgba(.5,*c,1);p.add_color_stop_rgba(1,*[v*.84 for v in c],1);g.set_source(p);g.fill_preserve();g.set_source_rgba(*[v*.45 for v in c],.8);g.set_line_width(.022);g.stroke()
    g.set_source_rgba(*[min(1,v*1.65) for v in c],.75);g.set_line_width(.026)
    for ex,ey in((0,.95),(.5,.38),(-.5,.38),(.40,.04),(-.40,.04)):g.move_to(0,.08);g.line_to(ex,ey);g.stroke()
    g.restore()
  g.set_source_rgba(.17,.12,.07,1);g.set_line_width(5)
  for q in range(5):
    g.move_to(W*(.2+.15*q),W);g.curve_to(W*r.rand(),W*.7,W*r.rand(),W*.35,W*(.1+.8*r.rand()),W*.05);g.stroke()
  for k in range(62):
    x=W*(.09+.82*((k*.618034)%1));y=W*(.10+.78*((k*.754878+.3)%1));
    if np.sin(x*.021+1)*np.sin(y*.024)>.62:continue
    v=r.rand();c=(.13+.10*v,.24+.14*v,.05+.05*v) if v<.9 else (.42,.24,.07)
    q=W*(.095+.055*r.rand());leaf(x,y-q*.4,q,(r.rand()-.5)*1.5,c)
  a=np.frombuffer(s.get_data(),'u1').reshape(W,W,4).copy();al=a[...,3:].astype('f4')/255;rgb=np.where(al>0,a[...,:3]/np.maximum(al,1e-3),0).clip(0,255)
  m=(al[...,0]>.5).astype('f4');acc=rgb*m[...,None];w=m.copy()
  for sgm in(3,9,30,80):ba=cv2.GaussianBlur(acc,(0,0),sgm);bw=cv2.GaussianBlur(w,(0,0),sgm);rgb=np.where((m<.5)[...,None]&(bw>1e-3)[...,None],ba/np.maximum(bw,1e-3)[...,None],rgb);m=np.maximum(m,(bw>1e-3)*1.)
  cv2.imwrite(O+'efeu.webp',np.dstack([rgb,al[...,0]*255]).astype('u1'),[cv2.IMWRITE_WEBP_QUALITY,88]);print('efeu',al.mean())
for f in(concrete,brick,plaster,slabs,rust,road,rubble,ivy):
  if len(sys.argv)<2 or f.__name__ in sys.argv[1:]:f()
