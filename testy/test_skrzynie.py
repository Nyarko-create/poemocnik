import sys,time;sys.path[:0]=['.'];import numpy as np,siec,mapa as M,silnik as S;from PIL import Image
d=np.load('testy/_kand2.npz');a=siec.ocen(d['X'][:300]);b=np.load('testy/_kontrola.npy')
one=siec.W;siec.W=one[2:3];print('zgodnosc z torch',float(np.abs(siec.ocen(d['X'][:300])-b).max()));siec.W=one
f=d['f'];sz=fz=n=0
for k in dict.fromkeys(f):
    p=f'testy/zywe/{k}.png' if k.startswith('1798') else f'testy/zrzuty/{k}.jpg';t=time.time();z=M.skrzynie(S.norm(Image.open(p)).convert('RGB'));t=time.time()-t
    P=[tuple(q) for q,y in zip(d['xy'][f==k],d['y'][f==k]) if y and M.widoczne(*q)];Q=[(q[1],q[2]) for q in z];bl=lambda a,L,r:any(np.hypot(a[0]-c[0],a[1]-c[1])<r for c in L)
    br=[tuple(map(int,q)) for q in P if not bl(q,Q,24)];na=[q for q in Q if not bl(q,P,24)];sz+=len(P)-len(br);n+=len(P);fz+=len(na)
    if br or na or k=='yf9u6y': print(k,round(t,2),'s brak',br,'nadmiar',na)
print('znalezione',sz,'/',n,'falszywe',fz)
