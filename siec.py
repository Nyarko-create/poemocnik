"""Mala siec rozpoznajaca znak skrzyni, liczona samym numpy."""
import os,numpy as np
import silnik as S
_f=os.path.join(S.D,'siec.npz');W=[{k.split('/')[1]:z[k] for k in z.files if k.startswith(f'{i}/')} for z in [np.load(_f)] for i in range(int(z['ile']))] if os.path.exists(_f) else None
def _conv(x,w,b):
    n,c,h,q=x.shape;k=w.shape[2];v=np.lib.stride_tricks.sliding_window_view(x,(k,k),(2,3)).transpose(0,2,3,1,4,5).reshape(n*(h-k+1)*(q-k+1),-1)
    return np.maximum((v@w.reshape(w.shape[0],-1).T+b).reshape(n,h-k+1,q-k+1,-1).transpose(0,3,1,2),0)
def _pool(x): h,q=x.shape[2]//2*2,x.shape[3]//2*2;x=x[:,:,:h,:q];return x.reshape(*x.shape[:2],h//2,2,q//2,2).max((3,5))
def ocen(X):
    """X: (n,36,36,3) uint8 -> wynik, >0 to skrzynia"""
    o=[]
    for i in range(0,len(X),256):
        x=X[i:i+256].astype(np.float32).transpose(0,3,1,2)/255;x=(x-x.mean((1,2,3),keepdims=True))/(x.std((1,2,3),keepdims=True,ddof=1)+.04);r=0
        for w in W:
            y=x
            for c in('c1','c2','c3'): y=_pool(_conv(y,w[c+'.weight'],w[c+'.bias']))
            y=np.maximum(y.reshape(len(y),-1)@w['l1.weight'].T+w['l1.bias'],0);r=r+(y@w['l2.weight'].T+w['l2.bias'])[:,0]
        o.append(r/len(W))
    return np.concatenate(o) if o else np.zeros(0)
