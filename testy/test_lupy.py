"""Licznik lupow: dodawanie, zapis, wagi i wyglad sekcji"""
import os,random;os.environ['POEMOCNIK_LUPY']='testy/_lupy2.json'
if os.path.exists('testy/_lupy2.json'): os.remove('testy/_lupy2.json')
src=open('testy/test_okno.py',encoding='utf8').read().replace('testy/_ust.json','testy/_ust5.json').split("F=['")[0];exec(src)
import lupy as Lu
l=Lu.Lupy();assert l.wagi()==Lu.WZOR
random.seed(3)
for i in range(120):   # swiat, w ktorym skrzynia daje 4 Ex, zlota 40, boss 10
    a,b,c=random.randint(3,12),random.random()<.4,random.random()<.6;l.lista.append(dict(rzeczy=[dict(nazwa='X',cena=max(0,4*a+40*b+10*c+random.gauss(0,8)),ile=1),dict(nazwa='Protective Alloy',cena=500,ile=1)],skrzynie=a,zlote=int(b),boss=int(c),nagrody=['Protective Alloy x2']))
v=l.wagi();print('nauczone',[round(x,1) for x in v]);assert abs(v[0]-4)<.8 and abs(v[1]-40)<8,v
l.lista=l.lista[:1];v=l.wagi();assert v==Lu.WZOR;print('po jednej',[round(x,1) for x in v])
def t1():
    for n in ('Exalted Orb','Exalted Orb','Divine Orb'): w.lup(n)
    assert w.l.teraz['rzeczy'][0]['ile']==2 and w.l.teraz['rzeczy'][1]['cena']>50
    w.zbiera=True;S="Item Class: Stackable Currency\nRarity: Currency\nArmourer's Scrap\n--------\nStack Size: 6/20\n";w.zad.put(('cena',S));w.zad.put(('cena',"Item Class: Waystones\nRarity: Rare\nGhost\nWaystone (Tier 10)\n--------\nWaystone Drop Chance: +60%\n"))
    w.l.teraz.update(skrzynie=6,zlote=1,boss=1,nagrody=['Protective Alloy x2','Uncut Spirit Gem (Level 19)']);w.idz('lupy',False)
def t2():
    r={x['nazwa']:x for x in w.l.teraz['rzeczy']};assert r["Armourer's Scrap"]['ile']==1 and r['Waystone (Tier 10)']['cena']==19,r
    foto(w,'lupy1');w.zakoncz();assert len(w.l.lista)==1 and not w.zbiera and not w.l.teraz['rzeczy'] and len(Lu.Lupy().lista)==1;w.lup('Chaos Orb')
w.after(1500,t1);w.after(4000,t2);w.after(4800,lambda:foto(w,'lupy2'));w.after(5000,w.koniec);w.mainloop();print('lupy OK')
