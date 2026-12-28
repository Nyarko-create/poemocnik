"""Samo odswiezanie cen, na udawanym pobieraniu"""
src=open('testy/test_okno.py',encoding='utf8').read().replace('testy/_ust.json','testy/_ust3.json').split("F=['")[0]
exec(src)
import time
n=[];praw=P.ceny
def start():
    base=w.c;czas=time.time()
    def nowe(wymus=False): n.append('ok');return {**base,'czas':time.time()}
    def zle(wymus=False): n.append('zle');return w.c
    w.c={**base,'czas':czas-600};P.ceny=nowe;w.swieze(10**8);assert not n,'10-minutowe ceny sa jeszcze dobre'
    w.c={**base,'czas':czas-1900};P.ceny=zle;w.swieze(10**8);w.after(300,lambda:dalej(nowe))
def dalej(nowe):
    assert n==['zle'];w.swieze(10**8);time.sleep(.1);assert n==['zle'],'po bledzie ma poczekac'
    w._proba=0;P.ceny=nowe;w.swieze(10**8);w.after(400,koniec)
def koniec(): assert n==['zle','ok'] and time.time()-w.c['czas']<5;print('odswiezanie OK');w.koniec()
w.after(2500,start);w.after(9000,w.koniec);w.mainloop()
