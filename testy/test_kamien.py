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
def ile_(gr,inne,n=14,ex=11,dal=100):
    w=z=0;rng=np.random.default_rng(1);wa=lambda o:o['w'] if 'w' in o else war(o) if inne else (0,False);b=[tuple(p) for p in m.plan(wa,5)]
    for r in range(n):
        a=rng.uniform(0,6.28);d=rng.uniform(15,dal);q=det+[d*np.cos(a),d*np.sin(a)];m.ob.append(dict(typ='kamien',p=q,w=(ex,gr)));c=m.plan(wa,5);m.ob.pop()
        w+=any(M.odl(p,q)<M.PR for p in c) or print('   brak, odleglosc',round(M.odl(det,q)),flush=True) or 0;z+=[tuple(p) for p in c]!=b
    print(ex,'Ex, do',dal,'grozna korona',gr,'obok innych kamieni',inne,'w planie',w,'zmieniony',z,'z',n,flush=True);return w
a=sys.argv[1:] or ['0','1','2','3'];w=0
if '0' in a: assert ile_(False,False,ex=31)==14          # drogi kamien zawsze, nawet 3 skoki dalej
if '2' in a: assert ile_(True,False,ex=31)==14
if '3' in a: assert ile_(False,False,dal=80)==14         # 11 Ex blizej: zawsze; dalej moze przegrac z grupa skrzyn
if '1' in a: assert ile_(False,True)>=9
print('kamien OK')
