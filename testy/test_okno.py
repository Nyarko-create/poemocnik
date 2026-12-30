"""Okno poza ekranem, na zapisanych zrzutach: python testy/test_okno.py"""
import sys,os,ctypes,importlib.util,importlib.machinery;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
os.environ['POEMOCNIK_TEST']='1';os.environ.setdefault('POEMOCNIK_LUPY','testy/_lupy.json');os.environ['POEMOCNIK_UST']='testy/_ust.json'
if os.path.exists('testy/_ust.json'): os.remove('testy/_ust.json')
from PIL import Image,ImageGrab;import win32gui,win32ui
l=importlib.machinery.SourceFileLoader('pom','poemocnik.pyw');sp=importlib.util.spec_from_loader('pom',l);P=importlib.util.module_from_spec(sp);l.exec_module(P)
P.DOM['geo']='1040x760+-6000+0';P.Okno.klawisze=lambda s:None;P.Okno.ekran=lambda s:(-4000,0,2000)
P.rynek.oferty=lambda q,c:dict(cena=19,ceny=[19,19,20,22,25],ile=937,nr=0,link='x')
P.Okno.zachowaj=lambda s,i,*a:None
w=P.Okno();bledy=[];
def pad(*a): import traceback;traceback.print_exception(*a);sys.stderr.flush();os._exit(1)   # inaczej blad w oknie przeszedlby po cichu
w.report_callback_exception=pad
def foto(o,n):
    o.update();h=P.ui.uchwyt(o);a,b,c,d=win32gui.GetWindowRect(h);W,H=c-a,d-b;dc=win32ui.CreateDCFromHandle(win32gui.GetWindowDC(h));m=dc.CreateCompatibleDC();bm=win32ui.CreateBitmap();bm.CreateCompatibleBitmap(dc,W,H);m.SelectObject(bm);ctypes.windll.user32.PrintWindow(h,m.GetSafeHdc(),2);Image.frombuffer('RGB',(W,H),bm.GetBitmapBits(True),'raw','BGRX',0,1).save(f'testy/_o_{n}.png')
def kolko(m): m.update();[m.event_generate('<MouseWheel>',delta=120,x=m.winfo_width()//2,y=m.winfo_height()//2) for _ in range(5)];assert m.pam.get('wid')
def mapka_okienka():
    st=[w.wynik]
    while st:
        q=st.pop();st+=q.winfo_children()
        if isinstance(q,P.Mapka): return q
F=['1798460867','1798460847','1798460882']
A=[(600,lambda:foto(w,'pusty')),(800,lambda:[w.zad.put(('widok',Image.open(f'testy/zywe/{f}.png').convert('RGB'))) for f in F]),(9000,lambda:foto(w,'eksp')),(9200,lambda:foto(w.wynik,'wynik')),(9210,lambda:kolko(w.pl)),(9220,lambda:kolko(mapka_okienka())),(9300,lambda:(foto(w,'eksp_blisko'),foto(w.wynik,'wynik_blisko'))),(9400,lambda:w.q.put(('dym',('Zrzut zrobiony','\ue722',None)))),(9900,lambda:foto(w.dym,'dymek')),
 (10000,lambda:w.zad.put(('cena',"Item Class: Stackable Currency\nRarity: Currency\nArmourer's Scrap\n--------\nStack Size: 6/20\n"))),(10600,lambda:foto(w.wynik,'cena')),(10700,lambda:w.idz('ceny')),(11300,lambda:foto(w,'ceny')),(11320,lambda:w.zad.put(('cena','Item Class: Waystones\nRarity: Rare\nGhost Navigation\nWaystone (Tier 10)\n--------\nWaystone Drop Chance: +60%\n'))),(11900,lambda:foto(w.wynik,'rynek')),(11950,lambda:w.idz('ust')),(12500,lambda:foto(w,'ust')),(12700,w.koniec)]
for t,f in A: w.after(t,f)
w.mainloop();assert not bledy,bledy;print('koniec')
