"""Ciemniejszy, jasniejszy i mniej kontrastowy ekran ma dawac te same ikony co wzorcowy"""
import sys,os,collections;sys.path[:0]=['.'];import numpy as np,duza as D;from PIL import Image
from concurrent.futures import ProcessPoolExecutor
K='testy/zywe/duza/'
E={'ciemny':lambda a:a*.72,'bardzo ciemny':lambda a:a*.62,'jasny':lambda a:np.minimum(255,a*1.1),'gamma':lambda a:255*(a/255)**1.25}
def f(q):
    im=D.wycinek(Image.open(K+q));t=Image.new('RGB',(2560,1440));C=lambda i:(t.paste(i,(2560-D.MP,0)),collections.Counter(k for k,*_ in D.ikony(t)))[1]
    w=C(im);return q,sum(w.values()),{n:(sum((w-c).values()),sum((c-w).values())) for n,g in E.items() for c in [C(Image.fromarray(g(np.asarray(im,np.float32)).round().astype('uint8')))]}
if __name__=='__main__':
    with ProcessPoolExecutor(6) as p: R=list(p.map(f,sorted(os.listdir(K))))
    n=sum(r[1] for r in R)
    for e in E: b,z=(sum(r[2][e][i] for r in R) for i in(0,1));print(e,'ikon',n,'zgubione',b,'falszywe',z);assert (b+z)/n<=.03,e
    print('ciemny OK')
