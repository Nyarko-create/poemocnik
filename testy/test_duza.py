"""Duza ekspedycja: 15 ladunkow, wiele celow, czas i poprawnosc trasy"""
import sys,time;sys.path[:0]=['.'];import numpy as np,mapa as M
for ziarno in range(3):
    r=np.random.default_rng(ziarno);m=M.Mapa();P=lambda:np.array([r.uniform(-170,170),r.uniform(-130,130)])
    m.ob=[dict(typ='deto',p=np.zeros(2))]+[dict(typ='skrzynia',p=P(),zloto=i<4) for i in range(55)]+[dict(typ='boss',p=P())]
    ceny=[60,31,31,26,17,11,9,7,.5,.5]
    for v in ceny: m.ob.append(dict(typ='kamien',p=P(),w=(v,v==26) if v>2.5 else (-2,False)))
    wa=lambda o:o['w'];w={}
    for n in (5,15):
        t=time.time();c=m.plan(wa,n);t=time.time()-t;q=[np.zeros(2)]+c;sk=max(M.odl(a,b) for a,b in zip(q,q[1:]));tr=[o for o in m.ob if o.get('trasa')]
        w[n]=sum(o['w'][0] if o['typ']=='kamien' else {'boss':30}.get(o['typ'],14 if o.get('zloto') else 1.5) for o in tr if o['typ']!='deto')
        print(ziarno,n,'ladunkow',len(c),f'{t:.1f} s najdluzszy skok {sk:.0f} wartosc {w[n]:.0f}','kamienie',sorted((o['w'][0] for o in tr if o['typ']=='kamien'),reverse=True),'zlote',sum(bool(o.get('zloto')) for o in tr),flush=True)
        assert len(c)<=n and sk<=M.ZASIEG+.01 and t<6
    assert w[15]>w[5]*1.4
c=m.plan(wa,15,zasieg=M.ZASIEG*1.4,pr=M.PR*1.4);assert sum(bool(o.get('trasa')) for o in m.ob)>0 and m.kopia().pr==M.PR*1.4;print('duza OK')
