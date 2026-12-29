"""Niebieskie przedmioty: rynek nie moze dostac pelnej nazwy jako typu. Z argumentem 'zywo' robi 2 prawdziwe zapytania."""
import sys,json;sys.path[:0]=['.','testy'];sys.stdout.reconfigure(encoding='utf8')
import rynek as R
from przedmiot import baza,czytaj,wycen
T=lambda k,n,*s,rz='Magic',b='':f'Item Class: {k}\r\nRarity: {rz}\r\n{n}\r\n{b}--------\r\nItem Level: 75\r\n--------\r\n'+'\r\n'.join(s)+'\r\n'
K=T('Jewels','Mystic Sapphire of Energy','{ Prefix Modifier "Mystic" (Tier: 1) }','12(8-12)% increased Spell Damage','{ Suffix Modifier "of Energy" (Tier: 1) }','11(8-12)% increased Mana Regeneration Rate')
M={'#% increased spell damage':'e.sd','#% increased mana regeneration rate':'e.mr','#% reduced attribute requirements':'e.ar','#% to fire resistance':'e.fi'}
q=R.rzadki(K,M);assert q[0]['query']['type']=='Sapphire' and 'category' not in q[0]['query']['filters']['type_filters']['filters'],q[0]
G=T('Two Hand Swords','Greatsword of the Talented','{ Suffix Modifier "of the Talented" (Tier: 3) }','25% reduced Attribute Requirements')
q=R.rzadki(G,M)[0]['query'];assert 'type' not in q and q['filters']['type_filters']['filters']=={'rarity':{'option':'magic'},'category':{'option':'weapon.twosword'}},q
q=R.rzadki(T('Rings','Smoldering Ruby Ring of Flame','+30% to Fire Resistance'),M)[0]['query'];assert 'type' not in q and q['filters']['type_filters']['filters']['category']['option']=='accessory.ring',q
q=R.rzadki(T('Nieznane','Dziwna Rzecz of Flame','+30% to Fire Resistance'),M)[0]['query'];assert 'type' not in q and 'category' not in q['filters']['type_filters']['filters'],q
for n,k,o in (('Time-Lost Diamond of Energy','Jewels','Time-Lost Diamond'),('Ample Ultimate Life Flask of the Doctor','Life Flasks','Ultimate Life Flask'),('Chemist\'s Ruby Charm of Flame','Charms','Ruby Charm'),('Sapphire Charm of X','Charms','Sapphire Charm')): assert baza(czytaj(T(k,n)))==o,(n,baza(czytaj(T(k,n))))
assert baza(czytaj(T('Jewels','Foe Spark',rz='Rare',b='Sapphire\r\n')))=='Sapphire'
W=T('Two Hand Swords','Greatsword of Flame','{ Implicit Modifier — Attack }','25% reduced Attribute Requirements','--------','{ Suffix Modifier "of Flame" (Tier: 3) }','+30% to Fire Resistance')
q=R.rzadki(W,M);assert [f['id'] for f in q[0]['query']['stats'][0]['filters']]==['e.fi'],q
c=json.load(open('dane/ceny.json',encoding='utf8'));w=wycen(K,c);assert w['rzadki'] and w['link'],w
if 'zywo' in sys.argv:
    R.oferty([R.rzadki(t,R._staty())[-1] for t in (K,)],c);print('klejnot przyjety')
    R._szukaj(R.rzadki(W,R._staty())[0]);print('miecz przyjety')
print('magiczne OK')
