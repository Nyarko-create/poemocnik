"""Przelaczanie na duza ekspedycje w prawdziwym oknie"""
src=open('testy/test_okno.py',encoding='utf8').read().replace('testy/_ust.json','testy/_ust6.json').split("F=['")[0];exec(src)
import os;Z=lambda f:Image.open('testy/zywe/'+f).convert('RGB');F=['duza/'+f for f in sorted(os.listdir('testy/zywe/duza'))]
def t1(): w.tryb(True);w.update();assert (w.ile_,w.poz_)==(15,72);w.ustaw('zasieg',25);w.ustaw('wybuch',25);w.ustaw('poziom',74);[w.zad.put(('widok',Z(f))) for f in F];w.zad.put(('widok',Z('1798460867.png')))
def t2():
    assert len(w.m.tlo)==len(F),('obcy widok ma nie kasowac duzej',len(w.m.tlo));assert abs(w.m.pr-M_.PR*1.25)<1e-6;print(w.stan,'ladunkow',len(w.m.ciag),'kamieni na trasie',sum(bool(o.get('trasa')) for o in w.kam));assert 5<len(w.m.ciag)<=15
    foto(w,'duza');foto(w.wynik,'duza2');w.wyspa('fallen');assert w.ile_==20;w.update();foto(w,'fallen');w.wyspa('basin');assert w.ile_==15;w.update();foto(w,'basin');w.wyspa('inna');assert w.ile_==15;w.ustaw('dalej',False);w.ustaw('dalej',True);w.tryb(False);assert w.ile_==5 and w.poz_==74
def t3(): assert not w.m.ob and w.im is None;print('tryb OK');w.koniec()
import mapa as M_
def czekaj(n):   # przy wlaczonej grze liczenie trwa dluzej, wiec zamiast stalego czasu czekaj na gotowy plan
    if n and (len(w.m.tlo)<len(F) or len(getattr(w.m,'ciag',[]))<6): return w.after(1000,lambda:czekaj(n-1))
    t2();w.after(8000,t3)
w.after(1200,t1);w.after(15000,lambda:czekaj(60));w.after(100000,w.koniec);w.mainloop()
