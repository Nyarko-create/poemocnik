"""Model duzej ekspedycji: kolejnosc i wybor celow wedlug poradnikow"""
import sys,time;sys.path[:0]=['.'];import numpy as np,mapa as M,duza as D
P=lambda x,y:np.array([float(x),float(y)]);f=D.ocena(350)
def nr(m,o): return next((i for i,p in enumerate(m.ciag) if M.odl(p,o['p'])<m.pr),None)
sk=lambda r,x,y:dict(typ='skrzynia',rodzaj=r,p=P(x,y))
# swiecaca waluta daleko wygrywa z dwiema tanimi blisko, gdy ladunkow jest malo
m=M.Mapa();a=sk('waluta+',100,0);m.ob=[dict(typ='deto',p=P(0,0)),a,sk('zbroja',-30,0),sk('bron',-60,0)];m.plan(None,3,ocena=f);assert a['trasa'],m.ciag
# Opulent podany dalej ma isc przed reszta, choc nic nie jest wart
m=M.Mapa();o=dict(typ='kamien',p=P(0,30),war=(6,False),kor='opulent');m.ob=[dict(typ='deto',p=P(0,0)),o]+[sk('waluta',30*i,-30) for i in range(-2,3)];m.plan(None,10,ocena=f);assert nr(m,o)==0,(nr(m,o),m.ciag)
# grozny kamien idzie na koniec
o.update(war=(40,True),kor='death');m.plan(None,10,ocena=f);assert nr(m,o)>=2,(nr(m,o),m.ciag)
# kamien do pominiecia nie zostaje wysadzony
o.update(war=(-2,False),kor=None);m.plan(None,10,ocena=f);assert not o['trasa']
# wybor nagrody: Opulent w koronie bije odrobine drozsza nagrode, ale nie duzo drozsza
n=lambda c,r,u=None:dict(cena=c,runy=[r],uwaga=u,loteria=False)
assert D.wybor([n(20,'fire'),n(15,'opulent')],0)==1 and D.wybor([n(90,'fire'),n(15,'opulent')],0)==0 and D.wybor([n(20,'death','x'),n(15,'fire')],0)==1
# duzo celow: czas i zasieg
for z in range(3):
    r=np.random.default_rng(z);m=M.Mapa();R=list(D.WART)[:9]+['waluta']*6;m.ob=[dict(typ='deto',p=P(0,0))]+[sk('waluta+' if i<3 else R[r.integers(len(R))],r.uniform(-170,170),r.uniform(-130,130)) for i in range(45)]+[dict(typ='iks',rodzaj='iks',p=P(r.uniform(-170,170),r.uniform(-130,130))) for i in range(15)]
    t=time.time();c=m.plan(None,15,ocena=f);t=time.time()-t;q=[P(0,0)]+c;print(len(c),'ladunkow',f'{t:.1f} s','swiecace',sum(o.get('trasa',False) and o.get('rodzaj')=='waluta+' for o in m.ob),'skrzynie',sum(o.get('trasa',False) and o['typ']=='skrzynia' for o in m.ob));assert t<6 and max(M.odl(a,b) for a,b in zip(q,q[1:]))<=M.ZASIEG+.01
print('model OK')
