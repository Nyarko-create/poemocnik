import sys;sys.path[:0]=['.','testy'];import numpy as np,mapa as M,silnik as S;from PIL import Image;from ekran import ekran;from scipy.ndimage import maximum_filter;from concurrent.futures import ProcessPoolExecutor
E=[(1080,16/9),(900,16/9),(768,16/9),(1200,1.6),(1440,16/9)]
def f_(k):
    d=np.load('testy/_kand2.npz');f=d['f'];im=Image.open(f'testy/zywe/{k}.png' if k.startswith('1798') else f'testy/zrzuty/{k}.jpg').convert('RGB');Y=d['y']>0
    try:
        for i in map(int,open('testy/_dodatkowe.txt').read().split()): Y[i]=True
    except OSError: pass
    P=d['xy'][(f==k)&Y];o=[]
    for e,p in enumerate(E):
        n,_,od=M.kadr(ekran(im,*p));g=S.szary(n);a=np.pad(np.asarray(n),((18,18),(18,18),(0,0)));C=[]
        for w in M.WZ: r=w.shape[0]//2;yy,xx=np.mgrid[-r:r+1,-r:r+1];C.append(S.ncc(g,w,np.hypot(yy,xx)<=r+.5))
        m=np.max(C,0)
        for y,x in zip(*np.nonzero((m==maximum_filter(m,11))&(m>.40))):
            if M.widoczne(x,y,od): o.append((a[y:y+36,x:x+36],k,e,bool(len(P) and np.hypot(*(P-[x,y]).T).min()<8)))
    return o
if __name__=='__main__':
    K=[str(k) for k in dict.fromkeys(np.load('testy/_kand2.npz')['f'])]
    with ProcessPoolExecutor(8) as p: o=[q for l in p.map(f_,K) for q in l]
    np.savez_compressed('testy/_kand3.npz',X=np.array([q[0] for q in o]),f=np.array([q[1] for q in o]),e=np.array([q[2] for q in o]),y=np.array([q[3] for q in o]));print(len(o),sum(q[3] for q in o))
