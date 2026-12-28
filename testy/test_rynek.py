"""Bez sieci: wybor ceny i limity. Z argumentem 'zywo' robi 3 prawdziwe zapytania."""
import sys,json;sys.path[:0]=['.','testy'];sys.stdout.reconfigure(encoding='utf8')
import rynek as R
from przedmiot import wycen
c=json.load(open('dane/ceny.json',encoding='utf8'))
assert R.wybierz([1,30,32,33,35])==30 and R.wybierz([5,5,5,7])==5 and R.wybierz([])is None and R.wybierz([10,40])==10
W="Item Class: Waystones\nRarity: Rare\nGhost Navigation\nWaystone (Tier %d)\n--------\nRevives Available: 2\nWaystone Drop Chance: +%d%%\n--------\nMonsters deal 13%% of Damage as Extra Chaos\n"
P="Item Class: Rings\nRarity: Rare\nDamnation Nail\nPrismatic Ring\n--------\nItem Level: 76\n--------\n+8(7-10)% to all Elemental Resistances (implicit)\n--------\n+223(203-233) to Evasion Rating\n+15(15-16)% to all Elemental Resistances\n+11(11-13) to all Attributes\n+25(25-27) to Intelligence\n"
M={'# to evasion rating':'e.ev','# to evasion rating (local)':'e.lev','#% to all elemental resistances':'e.res','# to all attributes':'e.at','# to intelligence':'e.int'}
q=R.rzadki(P,M);assert len(q[0]['query']['stats'][0]['filters'])==4 and q[1]['query']['stats'][0]['value']['min']==3 and q[0]['query']['type']=='Prismatic Ring',q
assert {f['id'] for f in q[0]['query']['stats'][0]['filters']}=={'e.ev','e.res','e.at','e.int'}
if 'zywo' in sys.argv:
    for t in (W%(10,60),W%(11,10),P): w=wycen(t,c);r=R.oferty(R.rzadki(t,R._staty()) if 'rzadki' in w else w['pyt'],c);r and r.pop('link');print(w['tytul'],r)
n=[];R._http=lambda u,d=None:n.append(u) or dict(result=[],id='x')
R._czasy[:]=[];R._pam.clear()
for i in range(2): assert R.oferty([{'a':i},{'b':i}],c) is None
try: R.oferty([{'z':1}],c);assert 0
except R.Limit: print('rynek OK, zapytan',len(n))
