"""Porady dla map i tabletow, lagodniejszy profil Licha, licznik zarobku"""
import sys,os,random;sys.path.insert(0,os.path.join(os.path.dirname(__file__),'..'));sys.stdout.reconfigure(encoding='utf8')
P_=os.path.join(os.path.dirname(__file__),'_farma_t.json');os.environ['POEMOCNIK_FARMA']=P_
if os.path.exists(P_): os.remove(P_)
import doradca,farma,waystone
from przedmiot import wycen
C=dict(kurs=dict(divine=350.,chaos=25.),gielda={'Orb of Alchemy':[1.2,9e5],'Vaal Orb':[3.5,9e5],'Omen of Light':[100.,9e5]},
 unikaty=[['Abyss Tablet','Abyss Tablet',r,v,999,'PrecursorTablets'] for r,v in(('Normal',180.),('Magic',180.),('Rare',340.))]+[['Irradiated Tablet','Irradiated Tablet','Magic',90.,999,'PrecursorTablets'],['Breach Tablet','Breach Tablet','Magic',40.,999,'PrecursorTablets']])
D=['30% more Monster Life','Monsters are Evasive','Monsters have 35% increased Accuracy Rating','Players gain 31% reduced Flask Charges','Area has patches of Chilled Ground','Monsters deal 15% of Damage as Extra Cold']
def m(tier=15,mody=(),rzad='Rare',rv=2,kon=''):
    return f'Item Class: Waystones\nRarity: {rzad}\nGhost Path\nWaystone (Tier {tier})\n--------\nRevives Available: {rv}\nPack Size: +12%\n--------\nItem Level: 79\n--------\n'+'\n'.join(mody)+kon+'\n--------\nCan be used in a Map Device.\n'
def por(t): w=wycen(t,C,waystone.PROFIL);return w['werdykt'],' | '.join(x for _,x in w['porady'])
v,p=por(m(mody=D[:4]));assert v!='nie' and 'Dorzuć 2 × Exalted' in p,p
v,p=por(m(mody=D[:5],rv=1));assert 'Dorzuć 1 × Exalted' in p,p
v,p=por(m(mody=D,rv=0));assert v!='nie' and 'Irradiated i dwa Abyss' in p and 'Vaal Orb (3.5 Ex)' in p,(v,p)
assert 'Brak wskrzeszeń' in wycen(m(mody=D,rv=0),C,waystone.PROFIL)['opis']
v,p=por(m(mody=D,rv=0,kon='\n--------\nCorrupted'));assert 'Vaal' not in p and 'Exalted' not in p and 'Irradiated' in p,p
v,p=por(m(16,D,rv=0,kon='\n--------\nCorrupted'));assert 'mocnego bossa' in p and 'Vaal' not in p,p
v,p=por(m(10,D[:4]));assert 'trzy T10 dają T11' in p and 'Dorzuć' not in p,p
v,p=por(m(14,D[:4]));assert 'Trzy T14 dają T15' in p,p
v,p=por(m(rzad='Normal',rv=5));assert 'Orb of Alchemy, potem 2' in p,p
v,p=por(m(kon='Unidentified'));assert p.startswith('Zidentyfikuj') and '|' not in p,p
Z=['-10% maximum Player Resistances','Monster Damage Penetrates 15% Elemental Resistances','Players have 55% less Recovery Rate of Life and Energy Shield']
v,p=por(m(mody=Z));assert v=='nie' and 'Nie dokładaj' in p and 'Dorzuć' not in p,(v,p)
v,p=por(m(mody=Z,kon='\n--------\nCorrupted'));assert v=='nie' and 'Omiń' in p,p
# liczenie modow: naglowki, dwie linie jednego moda
assert doradca.ile_modow(m(mody=['Monsters have 220% increased Critical Hit Chance','Monsters have +23% Critical Damage Bonus','Players are Marked for Death for 10 seconds','after killing a Rare or Unique monster']),'Rare')==2
assert doradca.ile_modow(m(mody=['{ Prefix Modifier "A" (Tier: 1) }',D[0],'{ Desecrated Suffix Modifier "B" (Tier: 1) }',D[1]]),'Rare')==2
# pelna lista modow T15 z poe2db (14 przedrostkow, 16 grup przyrostkow): udzial "Nie wchodz" jak w symulacji z 2026-12-30
random.seed(1);PR=[D[0],D[2],'Monsters deal 15% of Damage as Extra Cold','Monsters deal 16% of Damage as Extra Fire','Monsters deal 15% of Damage as Extra Lightning','Monsters deal 17% of Damage as Extra Chaos',
 '17% increased Monster Damage','Monsters have 12% increased Attack, Cast and Movement Speed','Monsters have 220% increased Critical Hit Chance\nMonsters have +23% Critical Damage Bonus','Monsters have 32% chance to Poison on Hit',
 'Monsters have 17% chance to inflict Bleeding on Hit','Monsters Break Armour equal to 28% of Physical Damage dealt','Monsters have 95% increased Stun Buildup','Monster Damage Penetrates 13% Elemental Resistances']
SU=['+32% Monster Elemental Resistances','Monsters are Armoured','Monsters are Evasive','Monsters gain 20% of maximum Life as Extra maximum Energy Shield','Monsters have 75% increased Ailment Threshold','Monster have 110% increased Elemental Ailment Application',
 'Players are periodically Cursed with Enfeeble','Players are periodically Cursed with Temporal Chains','Players are periodically Cursed with Elemental Weakness','Area has patches of Shocked Ground','-7% maximum Player Resistances','Players gain 31% reduced Flask Charges',
 'Players have 38% less Recovery Rate of Life and Energy Shield','Players have 27% less Cooldown Recovery Rate','Monsters take 28% reduced Extra Damage from Critical Hits','46% less effect of Curses on Monsters']
L=[m(mody=random.sample(PR,3)+random.sample(SU,3),rv=0) for _ in range(4000)]
nie=lambda p:sum(waystone.ocen(t,p)['werdykt']=='nie' for t in L)/len(L);a,b=nie(waystone.PROFIL),nie(waystone.OGOLNY);print(f'"Nie wchodz" przy 6 typowych modach: Lich {a:.0%}, ogolny {b:.0%}');assert .01<a<.08 and .17<b<.32
# tablety
def tab(n,rz='Magic',uz=10,moja=()): return ' | '.join(x for _,x in wycen(f'Item Class: Tablet\nRarity: {rz}\nElevated {n} Tablet of Spirits\n--------\nAdds X to a Map\n{uz} uses remaining\n',C,None,moja)['porady'])
A=('Irradiated','Abyss','Abyss')
p=tab('Abyss',moja=A);assert p.startswith('Użyj') and '18 Ex' in p and 'Rzadki kosztuje średnio 340' in p,p
p=tab('Breach',moja=A);assert p.startswith('Sprzedaj'),p
p=tab('Breach',uz=4,moja=A);assert p.startswith('Zużyj'),p
assert 'Sprzedaj' not in tab('Breach')
assert doradca.sprzedac(53) and not doradca.sprzedac(5) and not doradca.sprzedac(None)
# licznik
f=farma.Farma();assert f.faza is None and f.mapa() is None and f.skan([]) is None
R=lambda **k:[dict(nazwa=n.replace('_',' '),ile=i) for n,i in k.items()]
f.zacznij();assert f.skan(R(Exalted_Orb=100,Vaal_Orb=10,Divine_Orb=1))==1 and f.skan(R(Exalted_Orb=100,Vaal_Orb=12,Divine_Orb=1))==1 and f.skan(R(Omen_of_Light=1,Omen_X=2))==2
f.graj(1000.);assert f.mapa(1600.)==1;f.pauza(1600.);assert f.czas(9999.)==600;f.pauza(5000.)
for i in range(9): f.mapa(5000.+300*(i+1))
assert f.teraz['mapy']==10 and f.czas(7700.)==600+2700
g=farma.Farma();assert g.teraz['od'] is None and g.czas()==3300,g.czas()   # zamkniety program nie liczy czasu
f.koniec(8000.);assert f.braki()==2;f.skan(R(Exalted_Orb=80,Vaal_Orb=12,Divine_Orb=2));assert f.braki()==1;f.skan(R(Omen_of_Light=3,Omen_X=2));assert f.braki()==0
f.teraz['sprzet']=50;w=f.wynik(C);tabl=9+18+18
assert abs(w['lup']-(-20+350+200))<1e-6 and abs(w['tablety']-10*tabl)<1e-6 and abs(w['zysk']-(530+50-450))<1e-6 and abs(w['godz']-1)<1e-9 and abs(w['na_godz']-130)<1e-6,w
f.zapisz_wynik(C);assert f.teraz is None and f.porownanie()[0][:1]==('abyss',) and farma.Farma().lista
for s in farma.STRATEGIE: farma.koszt_mapy(s,None)
os.remove(P_);print('doradca i farma OK')
