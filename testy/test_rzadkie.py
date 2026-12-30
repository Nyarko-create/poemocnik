"""Rzadkie ikony: wzory z gry wklejone na prawdziwe minimapy (rozna jasnosc, wielkosc, szum); na zywo ich jeszcze nie widzielismy"""
import sys,os,collections;sys.path[:0]=['.'];import numpy as np,duza as D;from PIL import Image
r=np.random.default_rng(int(sys.argv[1]) if len(sys.argv)>1 else 0);ILE=int(sys.argv[2]) if len(sys.argv)>2 else 12
F=sorted(os.listdir('testy/zywe/duza'));KL=[k for k in D.RODZAJE if k!='deto'];n=0;zle=collections.Counter();obce=collections.Counter()
wyc=D.wycinek;D.wycinek=lambda im:im if im.size==(D.MP,D.MP) else wyc(im)
for t in range(ILE):
    im=wyc(Image.open('testy/zywe/duza/'+F[r.integers(len(F))]));a=np.asarray(im,np.float32).copy();ma=D.ikony(im);dod=[];j0=r.uniform(.8,1.05)
    for k in r.permutation(KL)[:7]:
        for _ in range(80):
            u,v=r.uniform(-60,60,2)
            if np.hypot(u,v)>12 and all(np.hypot(u-q[1],v-q[2])>13 for q in ma+dod): break
        else: continue
        nz,b,_=D.RODZAJE[k];b=b*r.uniform(.97,1.03);x,y=D.SR[0]+u*D.JED,D.SR[1]+v*D.JED;x0,y0=int(x-15),int(y-15);w=int(b+.5)
        i=np.asarray(Image.open('dane/duza/'+nz+'.png').convert('RGBA').resize((w,w),Image.LANCZOS).transform((30,30),Image.AFFINE,(1,0,x0-x+w/2,0,1,y0-y+w/2),Image.BICUBIC),np.float32)
        al=i[...,3:]/255;p=a[y0:y0+30,x0:x0+30];p[:]=p*(1-al)+np.minimum(i[...,:3]*r.uniform(1.5,1.95),255)*al;dod.append((str(k),u,v))
    w=D.ikony(Image.fromarray(np.clip(a*j0+r.normal(0,3,a.shape),0,255).astype(np.uint8)))
    for k,u,v in dod:
        q=[q[0] for q in w if np.hypot(q[1]-u,q[2]-v)<5];n+=1
        if not q or q[0]!=k: zle[k,q[0] if q else 'brak']+=1
    for q in w:
        if not any(np.hypot(q[1]-c[1],q[2]-c[2])<6 for c in ma+dod): obce[q[0]]+=1
print(n,'wklejonych, zle',dict(zle),'falszywe',dict(obce));assert sum(zle.values())<=max(1,n*.03) and not sum(obce.values()),'za duzo bledow'
