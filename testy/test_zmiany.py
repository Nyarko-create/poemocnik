"""Co nowego: raz po aktualizacji, nigdy przy pierwszym uruchomieniu, drugi raz z Ustawien"""
import os,json,sys;sys.path[:0]=['.']
import aktualizacja as A
A.WERSJA='1.6';A.wersja=lambda f=None:'1.6'
assert [q[0] for q in A.zmiany()]==['1.6','1.5'] and [q[0] for q in A.zmiany('1.5')]==['1.6'] and not A.zmiany('1.6') and not A.zmiany('',folder='testy')
A.wersja=lambda f=None:'1.5';assert [q[0] for q in A.zmiany()]==['1.5'],'program nie chwali sie wersja, ktorej jeszcze nie ma';A.wersja=lambda f=None:'1.6'
src=open('testy/test_okno.py',encoding='utf8').read().replace('testy/_ust.json','testy/_ust9.json').split("F=['")[0].replace('w=P.Okno()','w=START()')
def START():
    U='testy/_ust9.json';assert P.wczytaj()['widziana']=='1.6','pierwsze uruchomienie nic nie pokazuje'
    json.dump(dict(tier=9),open(U,'w'));return P.Okno()   # ustawienia z wersji 1.5, bez pola "widziana"
exec(src)
def t1():
    assert w.sek=='zmiany' and w.u['tier']==9 and [q[0] for q in w.nowosci]==['1.6'],w.nowosci
    assert json.load(open('testy/_ust9.json',encoding='utf8'))['widziana']=='1.6';foto(w,'zmiany1');w.idz('ust',False);w.update();foto(w,'zmiany_ust')
def t2(): w.nowosci=[];w.idz('zmiany',False);w.ustaw('tekst',1.38,True);foto(w,'zmiany2');w.idz('eksp',False);w.koniec()
w.after(900,t1);w.after(1800,t2);w.mainloop();print('co nowego OK')
