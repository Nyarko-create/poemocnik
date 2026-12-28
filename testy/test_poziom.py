"""Kamien z 3 kolkami na poziomie 75+ ma pokazac wybor; bonus w duzej ma isc wczesniej niz rownie bliska skrzynia"""
import sys,json;sys.path[:0]=['.'];import numpy as np,mapa as M;from nagrody import nagrody
c=json.load(open('dane/ceny.json',encoding='utf8'))
for r,k in ((['momentum',None,None],0),([None,'sky',None],2)):
    for lv in (75,80,90): assert nagrody(r,k,lv,c) and nagrody(r,k,lv,c)==nagrody(r,k,74,c),(r,lv)
assert nagrody([None]*4,0,60,c)
m=M.Mapa();m.ob=[dict(typ='deto',p=np.zeros(2)),dict(typ='boss',p=np.array([35.,0])),dict(typ='skrzynia',zloto=True,p=np.array([-35.,0]))]
t=m.plan(lambda o:(0,False),6,zlota=10,premia=10);assert t[0][0]>0 and m.kopia().iks=='BONUS'
m.plan(lambda o:(0,False),6);assert m.iks=='BOSS';print('poziom OK')
