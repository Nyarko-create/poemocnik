"""Uczy wzorzec kolka i ikony ksiazki na zrzutach testowych (uruchamiac tylko po zmianie wygladu gry)"""
import sys;sys.path.insert(0,'testy')
import numpy as np,silnik as S
from PIL import Image;from odpowiedzi import O
from scipy.ndimage import maximum_filter
kot=[]
for f,o in O.items():
    if not o: continue
    ng=S.szary(Image.open(f'testy/zrzuty/{f}.jpg'));k=S.ncc(ng,S._w['ksiazka']);mx=(k==maximum_filter(k,15))
    for a,y,x in sorted(zip(k[mx],*np.nonzero(mx)),reverse=True)[:len(o)]: kot.append((f,ng,int(x),int(y)))
def st(p): return (p-p.mean())/(p.std()+1e-3)
def wyt(ng,x,y): 
    p=ng[y-17:y+18,x-17:x+18];return p if p.shape==(35,35) else None
# ostatnie dwa kolka kazdego panelu sa na pewno kolkami
wz=S._w['kolko'];m=S._maska_pierscienia()
for it in range(4):
    zb=[];od=[]
    for f,ng,bx,by in kot:
        for i in range(3):
            X=bx-S.DO_KSIAZKI-i*S.KROK;Y=by-.7;b=(-9,)
            for dy in range(-3,4):
                for dx in range(-3,4):
                    p=wyt(ng,round(X)+dx,round(Y)+dy)
                    if p is None: continue
                    c=float((st(p[m])*st(wz[m])).mean());b=max(b,(c,dx,dy,i),key=lambda q:q[0])
            if b[0]>-9: zb.append(st(wyt(ng,round(X)+b[1],round(Y)+b[2])));od.append(b)
    w=np.array([max(b[0],0)**2 for b in od]);wz=np.tensordot(w,np.array(zb),1)/w.sum()
print('sred. przesuniecie',np.mean([b[1] for b in od]),np.mean([b[2] for b in od]),'najslabsze',sorted(round(b[0],2) for b in od)[:12])
np.savez('dane/wzorce.npz',kolko=wz,ksiazka=S._w['ksiazka'])
