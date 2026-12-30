"""Sekcja Farma i porady w okienku: caly pomiar od poczatku do konca"""
import os;os.environ['POEMOCNIK_FARMA']='testy/_farma2.json'
if os.path.exists('testy/_farma2.json'): os.remove('testy/_farma2.json')
src=open('testy/test_okno.py',encoding='utf8').read().replace('testy/_ust.json','testy/_ust8.json').split("F=['")[0];exec(src)
import time
def sk(**k): return dict(ritual=False,obraz=None,rzeczy=[dict(nazwa=n.replace('_',' '),ile=i,cena=1.,razem=i,obrot=1e9) for n,i in k.items()],nieznane=[],pol=len(k),suma=1.,miniatury=[])
M_="Item Class: Waystones\nRarity: Rare\nGhost Path\nWaystone (Tier 15)\n--------\nRevives Available: %d\nPack Size: +12%%\n--------\nItem Level: 79\n--------\n%s\n--------\nCan be used in a Map Device.\n"
MO=['30% more Monster Life','Monsters are Evasive','Monsters have 32% chance to Poison on Hit','Players gain 31% reduced Flask Charges','46% less effect of Curses on Monsters','Monsters deal 15% of Damage as Extra Cold']
def t1():
    assert w.u['klawisze']['mapa']=='F6';w.ustaw('postac','lich');w.idz('farma',False);foto(w,'farma0');w.q.put(('mapa',None));w.f.zacznij();w.odsw_farma();w.q.put(('skan',sk(Exalted_Orb=300,Vaal_Orb=20)))
def t2(): assert w.f.faza=='przed' and len(w.f.teraz['przed'])==1;foto(w,'farma1');w.f.graj(time.time()-3000);[w.q.put(('mapa',None)) for _ in range(10)]
def t3(): assert w.f.teraz['mapy']==10;foto(w,'farma2');w.f.koniec();w.odsw_farma();w.q.put(('skan',sk(Exalted_Orb=260,Vaal_Orb=15,Divine_Orb=2,Omen_of_Light=1)))
def t4(): assert len(w.f.teraz['po'])==1;foto(w,'farma3');v=w.f.zapisz_wynik(w.c);assert v['zysk']>300,v;w.odsw_farma();w.zad.put(('cena',M_%(0,'\n'.join(MO))))
def t5(): foto(w,'farma4');h=w.u['historia'][0];assert h['porady'] and h['werdykt'];foto(w.wynik,'porada1');w.zad.put(('cena',"Item Class: Tablet\nRarity: Magic\nElevated Breach Tablet of Spirits\n--------\nAdds Breach to a Map\n10 uses remaining\n"))
def t6():
    foto(w.wynik,'porada2');w.ustaw('postac','ogolna');w.zad.put(('cena',M_%(0,'\n'.join(MO[1:4]+['Monster Damage Penetrates 13% Elemental Resistances','-7% maximum Player Resistances','Monsters deal 15% of Damage as Extra Cold']))))
def t65():
    foto(w.wynik,'porada4');assert w.u['historia'][0]['werdykt']=='nie';w.ustaw('postac','lich')
    P.rynek.oferty=lambda q,c:dict(cena=80,ceny=[80,82,90],ile=12,nr=0,link='x');w.zad.put(('cena',M_%(2,'\n'.join(MO[:4]))))
def t7(): foto(w.wynik,'porada3');assert 'sprzeda' in w.u['historia'][0]['porady'][0][1];w.idz('ceny',False);w.ustaw('tekst',1.18,True);w.idz('farma',False)
for t,f in((1500,t1),(2300,t2),(3400,t3),(4200,t4),(5200,t5),(6000,t6),(6900,t65),(7800,t7),(8500,lambda:foto(w,'farma5')),(8700,w.koniec)): w.after(t,f)
w.mainloop();print('farma okno OK')
