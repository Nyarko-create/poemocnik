"""Sztuczna zakladka: kazdy znany obrazek na polu, lekko przesuniety, w innej skali, z szumem i liczba. Czy program go nie myli?"""
import sys,time;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8');import skrytka as K,ikonki,os,numpy as np;from PIL import Image
r=np.random.default_rng(1);T,M,N=K._baza();P={}
for a,f,t in ikonki.pobierz(): P.setdefault(tuple([x for x in N if a in x][:1][0]) if any(a in x for x in N) else None,f)
P.pop(None,None);zl=[];pew=[];t0=time.time()
for n,f in P.items():
    b=np.full((90,90,3),(10,10,48),np.float32)+r.normal(0,3,(90,90,3));w=70;i=np.asarray(Image.open(os.path.join(ikonki.KAT,f)).convert('RGBA').resize((w,w),Image.LANCZOS),np.float32);dx,dy=r.integers(8,13,2);al=i[...,3:]/255
    b[dy:dy+w,dx:dx+w]=b[dy:dy+w,dx:dx+w]*(1-al)+i[...,:3]*al*r.uniform(.85,1.1);b[12:26,14:40]=r.integers(0,255,(14,26,1));b=np.clip(b+r.normal(0,4,b.shape),0,255).astype(np.uint8)
    h=int(sys.argv[1]) if len(sys.argv)>1 else 1440
    if h!=1440: b=np.asarray(Image.fromarray(b).resize((round(90*h/1440),)*2,Image.LANCZOS).resize((90,90),Image.LANCZOS))
    q,s,q2,pr=K.przedmiot(b,10,10,70,70);pew.append(s)
    if tuple(q)!=n: zl.append((n[0],q[0],round(s,2)))
print(len(P),'obrazkow, pomylone',len(zl),zl[:12],'najslabszy',round(min(pew),2),'ponizej .75:',sum(x<.75 for x in pew),round(time.time()-t0,1),'s')
assert len(zl)<=3
