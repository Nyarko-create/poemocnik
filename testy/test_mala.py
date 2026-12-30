"""Zwykla ekspedycja: przepis zajmuje wszystkie kolka. Wzor: ksiazka w grze, 2026-12-29, kamien z 4 kolkami i Sky na pierwszym."""
import sys,json,itertools;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
from nagrody import nagrody,KOMB;import mala,duza
c=json.load(open('dane/ceny.json',encoding='utf8'));r=['sky',None,None,None]
for lv in (75,78,80): assert {a['nazwa'] for a in nagrody(r,3,lv,c,mala.KROTSZE)}=={'Ancient Rune of Prowess','Rune of Confrontation','Rune of Consistency','Rune of the Prism'},lv
assert len(nagrody(r,3,78,c,duza.KROTSZE))>4
for n in range(2,7):
    for lv in range(65,81):
        q=nagrody([None]*n,None,lv,c,mala.KROTSZE);assert q and all(len(a['runy'])==n for a in q),(n,lv)
for m in (mala,duza): assert all(callable(getattr(m,f)) for f in('wybor','wycena','ocena'))
print('mala OK')
