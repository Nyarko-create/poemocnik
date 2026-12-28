"""Okno poza ekranem, na zapisanych zrzutach: python testy/test_okno.py"""
import sys,os,ctypes,importlib.util,importlib.machinery;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
os.environ['POEMOCNIK_TEST']='1';os.environ.setdefault('POEMOCNIK_LUPY','testy/_lupy.json');os.environ['POEMOCNIK_UST']='testy/_ust.json'
if os.path.exists('testy/_ust.json'): os.remove('testy/_ust.json')
from PIL import Image,ImageGrab;import win32gui,win32ui
l=importlib.machinery.SourceFileLoader('pom','poemocnik.pyw');sp=importlib.util.spec_from_loader('pom',l);P=importlib.util.module_from_spec(sp);l.exec_module(P)
P.DOM['geo']='1040x760+-6000+0';P.Okno.klawisze=lambda s:None;P.Okno.ekran=lambda s:(-4000,0,2000)
P.rynek.oferty=lambda q,c:dict(cena=19,ceny=[19,19,20,22,25],ile=937,nr=0,link='x')
P.Okno.zachowaj=lambda s,i,*a:None
w=P.Okno()
def foto(o,n):
    o.update();h=P.ui.uchwyt(o);a,b,c,d=win32gui.GetWindowRect(h);W,H=c-a,d-b;dc=win32ui.CreateDCFromHandle(win32gui.GetWindowDC(h));m=dc.CreateCompatibleDC();bm=win32ui.CreateBitmap();bm.CreateCompatibleBitmap(dc,W,H);m.SelectObject(bm);ctypes.windll.user32.PrintWindow(h,m.GetSafeHdc(),2);Image.frombuffer('RGB',(W,H),bm.GetBitmapBits(True),'raw','BGRX',0,1).save(f'testy/_o_{n}.png')
w.u['postac']='lich';RIT=Image.open('testy/stash/1798461592.png').convert('RGB');RIT.paste(Image.open('testy/ritual/okno.png'),(1255,120));WAY='Item Class: Waystones\nRarity: Rare\nGhost Navigation\nWaystone (Tier 10)\n--------\nRevives Available: 1\nWaystone Drop Chance: +60%\nItem Rarity: +22%\n--------\n-5% maximum Player Resistances\nMonsters deal 16% of Damage as Extra Chaos\nPlayers are periodically Cursed with Enfeeble\n'
import time
import skrytka,ikonki
F={x[0]:x[1] for x in ikonki.pobierz()};BL=Image.open('testy/stash/1798461592.png').convert('RGB');pp=[p for p in skrytka.pola(skrytka.np.asarray(BL.crop((0,0,890,1100)))) if max(p[2:])<80]
for p,n in zip(pp,('Ancient Rune of Splinters','Ancient Rune of the Titan')): i=Image.open(os.path.join(ikonki.KAT,F[n])).convert('RGBA').resize((70,70));c=Image.new('RGB',(66,66),(10,10,48));BL.paste(c,(p[0]+2,p[1]+2));BL.paste(i,(p[0],p[1]),i)
K=[('runy',lambda:w.zad.put(('skan',BL))),('skan',lambda:w.zad.put(('skan',Image.open('testy/stash/1798461592.png').convert('RGB')))),('way',lambda:w.zad.put(('cena',WAY))),('ritual',lambda:w.zad.put(('skan',RIT)))]
def krok(i=0):
    if i==len(K) and not hasattr(w,'spr'):   # nowe ceny przy otwartym oknie
        w.spr=1;w.c={**w.c,'gielda':{**w.c['gielda'],'An Audience with the King':[777,9999]}};st=w.wynik;w.q.put(('ceny',False));w.after(500,lambda:(print('nowa cena w oknie',w.skan['rzeczy'][0]['razem']==777 and w.wynik is not None),krok(i)));return
    if i==len(K): w.idz('ust');w.after(700,lambda:(foto(w,'ust'),w.koniec()));return
    if w.wynik and w.wynik.winfo_exists(): w.wynik.destroy()
    w.wynik=None;K[i][1]();czekaj(i,time.time())
def czekaj(i,t):
    if w.wynik and w.wynik.winfo_exists(): print(K[i][0],round(time.time()-t,1),'s');w.after(600,lambda:(foto(w.wynik,K[i][0]),krok(i+1)))
    elif time.time()-t>25: print('BRAK OKNA',K[i][0]);w.koniec()
    else: w.after(50,lambda:czekaj(i,t))
w.after(700,krok);w.mainloop();print('koniec')
