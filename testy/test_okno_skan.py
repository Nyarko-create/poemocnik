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
w.u['postac']='lich';WAY='Item Class: Waystones\nRarity: Rare\nGhost Navigation\nWaystone (Tier 10)\n--------\nRevives Available: 1\nWaystone Drop Chance: +60%\nItem Rarity: +22%\n--------\n-5% maximum Player Resistances\nMonsters deal 16% of Damage as Extra Chaos\nPlayers are periodically Cursed with Enfeeble\n'
A=[(700,lambda:w.zad.put(('skan',Image.open('testy/stash/1798461592.png').convert('RGB')))),(9000,lambda:foto(w.wynik,'skan')),(9200,lambda:w.zad.put(('cena',WAY))),(10200,lambda:foto(w.wynik,'way')),(10300,lambda:w.idz('ust')),(10900,lambda:foto(w,'ust')),(11100,w.koniec)]
for t,f in A: w.after(t,f)
w.mainloop();print('koniec')
