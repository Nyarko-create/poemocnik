"""Kolory skrzyn: biala 0, niebieska 1, zolta 2; etykiety recznie z obrazkow (testy/_kol3.npz)"""
import sys;sys.path[:0]=['.','testy'];import numpy as np,mapa as M,silnik as S;from PIL import Image;from ekran import ekran
z=np.load('testy/_kol3.npz');d=np.load('testy/_kand2.npz');y=d['y']>0;f=d['f'][y];xy=d['xy'][y];o=[]
X=d['X'][y];v=[]
for x in X: k=x[9:28,9:28].reshape(-1,3).astype(float);j=k[k.max(1)>=np.percentile(k.max(1),88)].mean(0);v.append((j[0]-j[2],j[2]))
o=sorted(range(len(X)),key=lambda i:(*v[i],i));L=np.zeros(len(X),int);L[o]=z['L']
for nazwa,p in(('21:9',None),('1920x1080',(1080,16/9))):
    T=np.zeros((3,3),int)
    for k in dict.fromkeys(f):
        im=Image.open(f'testy/zywe/{k}.png' if k.startswith('1798') else f'testy/zrzuty/{k}.jpg');n=M.kadr(im if p is None else ekran(im,*p))[0]
        for w,x,yy,dy,r in M.skrzynie(n):
            q=[i for i in np.nonzero(f==k)[0] if np.hypot(*(xy[i]-[x,yy]))<10]
            if q: T[L[q[0]],r]+=1
    print(nazwa,'(wiersz: prawda B N Z, kolumna: odczyt)',T.tolist());assert T[0,1:].sum()<=1 and T[2,2]==T[2].sum() and T[1,1]>=.85*T[1].sum() and T[1,2]==0
print('kolory OK')
