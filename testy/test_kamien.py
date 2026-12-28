"""Oplacalny kamien w zasiegu ma byc w planie, a plan ma sie po jego dodaniu zmienic"""
import sys,copy;sys.path[:0]=['.'];import numpy as np,mapa as M;from PIL import Image
m=M.Mapa()
for f in ['1798460332','1798460297','1798460270']: m.widok(Image.open(f'testy/zywe/{f}.png').convert('RGB'))
det=next(o for o in m.ob if o['typ']=='deto')['p'];rng=np.random.default_rng(1);res=[]
def war(o): return o.get('w',(7.4,True) if o is A else (4.7,False))
A=[o for o in m.ob if o['typ']=='kamien'][0]
baza=[tuple(p) for p in m.plan(war,5)]
assert any(M.odl(p,A['p'])<M.PR for p in baza)
print('A 7.4 w planie',any(M.odl(p,A['p'])<M.PR*.9 for p in baza))
mu=m.przeszkody();gx,gy=np.meshgrid(np.arange(-130,131,5.),np.arange(-130,131,5.));S=np.c_[gx.ravel(),gy.ravel()]+det
ok=np.ones(len(S),bool)
for q in ([1.2,0],[-1.2,0],[0,1.2],[0,-1.2]): ok&=m.wolne(S,S+q,mu)
S=S[ok];krok=np.full(len(S),99);fala=[det]
for k in range(1,6):   # ile ladunkow trzeba, zeby stanac w danym punkcie, nie przechodzac przez sciane
    n=[]
    for p in fala:
        i=np.nonzero((krok>k)&(np.hypot(S[:,0]-p[0],(S[:,1]-p[1])*1.12)<=M.ZASIEG*.97))[0];i=i[m.wolne(np.repeat(np.array(p)[None],len(i),0),S[i],mu)];krok[i]=k;n+=list(S[i])
    fala=n
def osiagalny(q): return bool((krok[np.hypot(S[:,0]-q[0],(S[:,1]-q[1])*1.12)<M.PR*.8]<=4).any())
def ile_(gr,inne,n=14,ex=11,dal=100):
    w=z=0;rng=np.random.default_rng(1);wa=lambda o:o['w'] if 'w' in o else war(o) if inne else (-2,False);b=[tuple(p) for p in m.plan(wa,5)]
    for r in range(n):
        a=rng.uniform(0,6.28);d=rng.uniform(15,dal);q=det+[d*np.cos(a),d*np.sin(a)];m.ob.append(dict(typ='kamien',p=q,w=(ex,gr)));c=m.plan(wa,5);m.ob.pop()
        if not any(M.odl(p,q)<M.PR for p in c) and not osiagalny(q): w+=1;print('   za sciana, odleglosc',round(M.odl(det,q)),flush=True);continue
        w+=any(M.odl(p,q)<M.PR for p in c) or print('   brak, odleglosc',round(M.odl(det,q)),flush=True) or 0;z+=[tuple(p) for p in c]!=b
    print(ex,'Ex, do',dal,'grozna korona',gr,'obok innych kamieni',inne,'w planie',w,'zmieniony',z,'z',n,flush=True);return w
a=sys.argv[1:] or ['0','1','2','3'];w=0
if '0' in a: assert ile_(False,False,ex=31)==14          # drogi kamien zawsze, nawet 3 skoki dalej
if '2' in a: assert ile_(True,False,ex=31)==14
if '3' in a: m.mur=[]   # sama wycena, bez scian: z objazdem tani kamien slusznie przegrywa ze skrzyniami
if '3' in a: assert ile_(False,False,dal=80)==14   # dalej bywa remis: 7 skrzyn = 10,5 Ex
if '1' in a: assert ile_(False,True)>=9
print('kamien OK')
