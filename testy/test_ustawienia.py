"""Zmiany w ustawieniach: klawisze, przezroczystosc, wielkosc tekstu, kolor, zapis"""
import re,types
src=open('testy/test_okno.py',encoding='utf8').read().replace('testy/_ust.json','testy/_ust2.json').split("F=['")[0]
exec(src)
E=lambda kod:types.SimpleNamespace(keycode=kod)
import json
def t1():
    w.idz('ust',False);w.update();w.lap('cena');w.nowy_klawisz(E(65));assert w.lapie=='cena','sama litera nie moze przejsc'
    w.nowy_klawisz(E(0x78));assert w.lapie=='cena','F9 jest zajety przez widok'
    w.nowy_klawisz(E(0x75));assert w.lapie=='cena','F6 jest zajety przez mape'
    w.nowy_klawisz(E(0x74));assert w.u['klawisze']['cena']=='F5' and w.lapie is None
    w.lap('nowa');w.nowy_klawisz(E(27));assert w.u['klawisze']['nowa']=='F8'
    w.ustaw('tekst',1.38,True);w.ustaw('akcent','Morski',True);w.u['krycie']=70;w.attributes('-alpha',.7);w.zapisz();w.update()
def t2():
    foto(w,'wielki');u=json.load(open('testy/_ust2.json',encoding='utf8'));assert u['klawisze']['cena']=='F5' and u['tekst']==1.38 and u['akcent']=='Morski' and u['krycie']==70;print('ustawienia OK, krycie',w.attributes('-alpha'));w.idz('eksp',False)
w.after(700,t1);w.after(1500,t2);w.after(2200,lambda:foto(w,'wielki2'));w.after(2400,w.koniec);w.mainloop();assert P.klawisz('Ctrl+Alt+F5')==(3,0x74)
