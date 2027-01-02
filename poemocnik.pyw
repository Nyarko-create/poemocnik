"""Poemocnik: ekspedycje i ceny. Jedno nacisniecie klawisza = jeden odczyt ekranu albo schowka.
Program niczego nie klika i nie wysyla do gry, nie czyta jej pamieci ani plikow."""
import sys,os,re,ctypes,threading,queue,time,json,webbrowser,traceback
os.chdir(os.path.dirname(os.path.abspath(__file__)))
try: ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('Poemocnik')   # na pasku zadan wlasna ikona, a nie Pythona
except Exception: pass
try: ctypes.windll.shcore.SetProcessDpiAwareness(2)
except Exception: pass
import tkinter as tk
from ctypes import wintypes
import numpy as np
from PIL import ImageGrab,ImageTk,Image
import win32gui,win32clipboard
import mapa as M,mala,autostart,ui,rynek,lupy,skrytka,spoils,waystone,aktualizacja,doradca,farma,zasobnik
from ui import *
from nagrody import nagrody
from ceny import ceny
from przedmiot import wycen,_pyt
MUTEX='Poemocnik-jedna-kopia';SLAD='dane/przebieg.txt'
UST=os.environ.get('POEMOCNIK_UST','dane/ustawienia.json')
DOM=dict(duza=False,ile_duza=15,poziom=72,wyspa='inna',dalej=True,zasieg=0,wybuch=0,geo='1040x760+120+80',tier=10,ile=5,boss=True,wierzch=False,krycie=100,krycie_okienek=96,postac='ogolna',klawisze=dict(widok='F9',cena='F10',nowa='F8',skan='F7',mapa='F6'),tekst=1.0,akcent='Fiolet',ruch=True,poz=[24,150],historia=[],widziana='1.5')   # 1.5 nie znala jeszcze tego pola
OPISY=dict(widok=('Dodaj widok ekspedycji','\ue722'),cena=('Pokaż cenę przedmiotu','\ue8ec'),nowa=('Zacznij nową ekspedycję','\ue72c'),skan=('Policz skrytkę, Ritual albo War Spoils','\ue719'),mapa=('Mapa skończona (licznik w Farmie)','\ue707'))
PROFILE=dict(ogolna=waystone.OGOLNY,lich=waystone.PROFIL)
WERDYKT=dict(dobra=('Możesz wchodzić',ZIELEN),uwazaj=('Ostrożnie',ZLOTO),nie=('Nie wchodź',CZERWIEN))
def wczytaj():
    try: u=json.load(open(UST,encoding='utf8'))
    except Exception: u={}
    o={**DOM,**u};m=u.get('klawisze',{})
    if not u: o['widziana']=aktualizacja.WERSJA   # pierwsze uruchomienie: nie ma o czym mowic
    o['klawisze']={**DOM['klawisze'],**m}
    for k in set(DOM['klawisze'])-set(m):   # nowa funkcja nie moze zabrac klawisza, ktory ktos juz sobie ustawil
        if o['klawisze'][k] in m.values(): o['klawisze'][k]=next(n for n in('F6','F5','F4','F3','F11','F2','Ctrl+F6','Ctrl+F5') if n not in o['klawisze'].values())
    return o
def klawisz(n):
    """'Ctrl+F9' -> (modyfikatory, kod)"""
    *m,k=n.split('+');mod=sum({'Alt':1,'Ctrl':2,'Shift':4}[a] for a in m)
    return mod,(0x6F+int(k[1:]) if k[0]=='F' and k[1:].isdigit() else ord(k))
def zlap():
    h=win32gui.FindWindow('POEWindowClass',None)
    if not h: return None,'Nie widzę okna gry'
    if win32gui.GetForegroundWindow()!=h: return None,'Kliknij najpierw w grę'
    # samo wnetrze okna: pasek tytulu i ramki przesunelyby minimape i srodek gry
    x,y=win32gui.ClientToScreen(h,(0,0));_,_,w,g=win32gui.GetClientRect(h)
    if w<800 or g<500: return None,'Okno gry jest za małe albo zminimalizowane'
    return ImageGrab.grab((x,y,x+w,y+g),all_screens=True).convert('RGB'),None
def zmiesc(x,y,w,h):
    """przesuwa okno tak, zeby cale bylo widac na monitorze (bez paska zadan)"""
    class I(ctypes.Structure): _fields_=[('n',wintypes.DWORD),('m',wintypes.RECT),('p',wintypes.RECT),('f',wintypes.DWORD)]
    i=I();i.n=ctypes.sizeof(I);f=ctypes.windll.user32.MonitorFromPoint;f.restype=ctypes.c_void_p;f.argtypes=[wintypes.POINT,wintypes.DWORD]
    if not ctypes.windll.user32.GetMonitorInfoW(ctypes.c_void_p(f(wintypes.POINT(int(x+w//2),int(y+20)),2)),ctypes.byref(i)): return x,y
    p=i.p;return max(p.left,min(x,p.right-w)),max(p.top,min(y,p.bottom-h))
def schowek():
    for _ in range(5):
        try:
            win32clipboard.OpenClipboard()
            try: return win32clipboard.GetClipboardData(win32clipboard.CF_UNICODETEXT)
            finally: win32clipboard.CloseClipboard()
        except Exception: time.sleep(.03)
    return ''
def ex(v,kurs):
    if v is None: return ''
    d=kurs.get('divine') or 1e9
    return f'{v/d:.2f} Divine' if v>=d else f'{v:.0f} Ex' if v>=10 else f'{v:.1f} Ex'
_nr=[None]
def nowa_kopia(czekaj=.5):
    """tekst skopiowany od ostatniej ceny albo None. Makro wciska Ctrl+C i klawisz ceny prawie razem,
    a gra kopiuje z opoznieniem, wiec czekamy na nowy numer schowka. Tresc czytamy raz."""
    nr=ctypes.windll.user32.GetClipboardSequenceNumber;k=time.time()+czekaj
    while nr()==_nr[0]:
        if time.time()>k: return None
        time.sleep(.01)
    time.sleep(.03);_nr[0]=nr();return schowek()
class Okno(tk.Tk):
    def __init__(s):
        super().__init__();s.withdraw();s.title('Poemocnik');s.ikona_okna();s.configure(bg=TLO);s.u=wczytaj();[h.update(szuka=False) for h in s.u['historia']];s.ost=None;s.minsize(860,560);s.geometry(s.na_ekran(s.u['geo']));start(s);s.styl()
        s.l=lupy.Lupy();s.f=farma.Farma();s.zbiera=False;s.wagi();s.q=queue.Queue();s.zad=queue.Queue();s.m=M.Mapa();s.c=None;s.wybor={};s.im=None;s.wid={};s.wido={};s.kam=[];s.stan='';s.dym=None;s.wynik=None;s.skan=None;s.rodzaj=None;s.sek=None;s.lapie=None;s.watek=0;s.zajete=[];s.nowsza=None
        s.parametry();s.nowosci=aktualizacja.zmiany(s.u['widziana']) if s.u['widziana']!=aktualizacja.WERSJA else [];s.buduj('zmiany' if s.nowosci else 'eksp')
        if s.u['widziana']!=aktualizacja.WERSJA: s.u['widziana']=aktualizacja.WERSJA;s.zapisz()
        s.tacka=None if os.environ.get('POEMOCNIK_TEST') else zasobnik.Zasobnik(s.q);s.protocol('WM_DELETE_WINDOW',s.schowaj);s.schowany=False;s.bind('<Key>',s.nowy_klawisz)
        threading.Thread(target=s.klawisze,daemon=True).start();threading.Thread(target=s.praca,daemon=True).start();s.zad.put(('ceny',False));s.sprawdz_wersje();s.after(40,s.petla);s.after(60000,s.swieze)
        s.attributes('-alpha',0.,'-topmost',s.u['wierzch']);s.deiconify();s.update_idletasks();ciemna_belka(s);ukryj_na_zrzucie(s);anim(s,220,lambda t:s.attributes('-alpha',t*s.u['krycie']/100))
    # ---------- ustawienia
    def styl(s): St.s=s.u['tekst']*s.winfo_fpixels('1i')/96;St.akcent=AKCENTY.get(s.u['akcent'],AKCENTY['Fiolet']);St.ruch=s.u['ruch'];ui._run.clear()
    def zapisz(s):
        os.makedirs('dane',exist_ok=True);json.dump(s.u,open(UST+'.tmp','w',encoding='utf8'),ensure_ascii=False,indent=1);os.replace(UST+'.tmp',UST)
    def parametry(s):
        """duza ekspedycja: wlasna liczba ladunkow, poziom obszaru i premie do zasiegu oraz wybuchu"""
        u=s.u;d=u['duza'];s.mod=M.DU if d else mala;s.boss_=u['boss'];s.duza_=d;s.ile_=u['ile_duza'] if d else u['ile'];s.poz_=max(70,u['poziom']) if d else 64+u['tier'];s.zas_=M.ZASIEG*(1+u['zasieg']/100*d);s.pr_=M.PR*(1+u['wybuch']/100*d)
    def tryb(s,v):
        if v==s.u['duza']: return
        s.ustaw('duza',v);s.zad.put(('nowa',None));s.sek=None;s.idz('eksp',False)
    def wyspa(s,v):
        """wyspa zmienia znaczenie X; Moor of Fallen Skies ma 20 ladunkow zamiast 15"""
        a,b=(M.DU.WYSPY[q][4] or 15 for q in(s.u['wyspa'],v))
        if a!=b: s.u['ile_duza']=max(1,min(40,s.u['ile_duza']+b-a))
        s.ustaw('wyspa',v);s.sek=None;s.idz('eksp',False)
    def ustaw(s,k,v,od_nowa=False):
        s.u[k]=v;s.zapisz()
        if k in('tier','ile','boss','ile_duza','poziom','zasieg','wybuch','duza','wyspa','dalej'): s.parametry();s.przelicz()
        if od_nowa: s.styl();s.buduj(s.sek)
    def schowaj(s):
        """X tylko chowa okno na pasek zadan: klawisze maja dzialac dalej"""
        s.iconify()
        if not s.schowany: s.schowany=True;s.powiadom('Działam dalej, klawisze też. Wyłączysz mnie prawym przyciskiem na ikonie przy zegarze','\ue73e',ZIELEN,4000)
    def report_callback_exception(s,*a):
        """pythonw nie ma konsoli, wiec blad przycisku znikalby bez sladu"""
        open('blad.txt','a',encoding='utf8').write(''.join(traceback.format_exception(*a))+'\n')
    def koniec(s):
        if s.state()=='normal': s.u['geo']=s.geometry()
        if s.tacka: s.tacka.usun()
        s.zapisz();s.destroy()
    def ikona_okna(s):
        try: s.iconbitmap(default=zasobnik.IKONA)   # okno i pasek zadan
        except tk.TclError: pass
    def pokaz_okno(s): s.deiconify();s.lift();s.focus_force()
    # ---------- uklad
    def buduj(s,sek):
        for w in s.winfo_children():
            if not isinstance(w,tk.Toplevel): w.destroy()
        s.sek=None;p=tk.Frame(s,bg=PAS,width=px(76));p.pack(side='left',fill='y');p.pack_propagate(False);s.pas=p
        c=s.men=tk.Canvas(p,bg=PAS,highlightthickness=0,bd=0);c.pack(fill='both',expand=True);s.wim=ksztalt(px(64),px(58),px(16),mix(PAS,St.akcent,.2),PAS);s.wsk=c.create_image(px(6),0,anchor='nw',image=s.wim);s.nav={}
        for k,ico,n in (('eksp','\ue707','Ekspedycja'),('ceny','\ue8ec','Ceny'),('lupy','\ue7b8','Łupy'),('farma','\ue916','Farma'),('ust','\ue713','Ustawienia')):
            t=c.create_rectangle(0,0,px(76),px(58),fill='',outline='',tags=k);i=c.create_text(px(38),0,text=ico,font=ik(20),tags=k);j=c.create_text(px(38),0,text=n,font=cz(10,True),tags=k);s.nav[k]=(t,i,j)
            c.tag_bind(k,'<Button-1>',lambda e,k=k:s.idz(k));c.tag_bind(k,'<Enter>',lambda e,k=k:(c.config(cursor='hand2'),s.naj(k,1)));c.tag_bind(k,'<Leave>',lambda e,k=k:(c.config(cursor=''),s.naj(k,0)))
        c.bind('<Configure>',lambda e:s.uloz())
        s.kont=tk.Frame(s,bg=TLO);s.kont.pack(side='left',fill='both',expand=True);s.idz(sek,False)
    def wys(s,k): return s.men.winfo_height()-px(72) if k in('ust','zmiany') else px(16+('eksp','ceny','lupy','farma').index(k)*68)
    def naj(s,k,na):
        t,i,j=s.nav[k];w=k==s.sek;s.men.itemconfig(i,fill=St.akcent if w else TEKST if na else SZARY);s.men.itemconfig(j,fill=TEKST if w or na else SZARY)
    def uloz(s):
        for k,(t,i,j) in s.nav.items(): y=s.wys(k);s.men.coords(t,0,y,px(76),y+px(58));s.men.coords(i,px(38),y+px(22));s.men.coords(j,px(38),y+px(44))
        if s.sek: s._wy=s.wys(s.sek);s.men.coords(s.wsk,px(6),s._wy)
    def idz(s,k,ruch=True):
        if k==s.sek: return
        s.sek=k;s.lapie=None
        for n in s.nav: s.naj(n,0)
        cel=s.wys(k);od=getattr(s,'_wy',cel)
        def r(t): s._wy=od+(cel-od)*t;s.men.coords(s.wsk,px(6),s._wy)
        anim(s.men,230 if ruch else 1,r)
        st=s.kont.winfo_children();n=tk.Frame(s.kont,bg=TLO);s.str=n;n.place(x=0,y=px(26) if ruch else 0,relwidth=1,relheight=1)
        {'eksp':s.str_eksp,'ceny':s.str_ceny,'lupy':s.str_lupy,'farma':s.str_farma,'ust':s.str_ust,'zmiany':s.str_zmiany}[k](n)
        for w in st: w.destroy()
        if ruch: anim(n,200,lambda t:n.place(y=round(px(26)*(1-t))))
    def naglowek(s,p,t):
        g=tk.Frame(p,bg=TLO);g.pack(fill='x',padx=px(26),pady=(px(20),px(12)));tekst(g,t,24,True).pack(side='left');return g
    def przewijane(s,p,szer=None):
        o=tk.Frame(p,bg=TLO,**(dict(width=szer) if szer else {}));c=tk.Canvas(o,bg=TLO,highlightthickness=0,bd=0,**(dict(width=szer) if szer else {}));c.pack(fill='both',expand=True);f=tk.Frame(c,bg=TLO);i=c.create_window(0,0,anchor='nw',window=f)
        c.bind('<Configure>',lambda e:c.itemconfig(i,width=e.width));f.bind('<Configure>',lambda e:c.configure(scrollregion=(0,0,1,f.winfo_reqheight())))
        def kol(e):
            if c.winfo_exists() and f.winfo_reqheight()>c.winfo_height(): c.yview_scroll(-e.delta//120*2,'units')
        c.configure(yscrollincrement=px(20));o.bind('<Enter>',lambda e:s.bind_all('<MouseWheel>',kol));o.bind('<Leave>',lambda e:s.unbind_all('<MouseWheel>'));return o,f
    # ---------- sekcja: ekspedycja
    def str_eksp(s,p):
        g=s.naglowek(p,'Ekspedycja');Guzik(g,'Nowa','\ue72c',lambda:s.zad.put(('nowa',None))).pack(side='right',padx=(px(16),0))
        d=s.u['duza'];Wybor(g,((False,'Zwykła'),(True,'Duża')),d,s.tryb).pack(side='left',padx=(px(18),0))
        g=tk.Frame(p,bg=TLO);g.pack(fill='x',padx=px(26),pady=(0,px(12)));L=lambda t,k,od,do,**x:Licznik(g,t,s.u[k],od,do,lambda v:s.ustaw(k,v),**x).pack(side='left',padx=(0,px(16)))
        if d: L('Poziom','poziom',70,90);L('Ładunki','ile_duza',1,40)
        else: L('Tier','tier',1,16);L('Ładunki','ile',1,12)
        tekst(g,'Bonusy' if d else 'Boss',12,kol=SZARY).pack(side='left',padx=(0,px(8)));Przelacznik(g,s.u['boss'],lambda v:s.ustaw('boss',v)).pack(side='left')
        if d:
            tekst(g,'Runy dalej',12,kol=SZARY).pack(side='left',padx=(px(16),px(8)));Przelacznik(g,s.u['dalej'],lambda v:s.ustaw('dalej',v)).pack(side='left')
            g=tk.Frame(p,bg=TLO);g.pack(fill='x',padx=px(26),pady=(0,px(12)));L('Zasięg +','zasieg',0,100,krok=5,kon='%');L('Wybuch +','wybuch',0,100,krok=5,kon='%')   # osobny rzad, bo w waskim oknie z duzym tekstem sie nie miesci
            g=tk.Frame(p,bg=TLO);g.pack(fill='x',padx=px(26),pady=(0,px(12)));tekst(g,'Wyspa',12,kol=SZARY).pack(side='left',anchor='n',padx=(0,px(8)));g=tk.Frame(g,bg=TLO);g.pack(side='left')
            for i in range(0,len(M.DU.NAZWY_WYSP),4): Wybor(g,M.DU.NAZWY_WYSP[i:i+4],s.u['wyspa'],s.wyspa).pack(anchor='w',pady=(0,px(3)))
        s.st=tekst(p,s.stan,12,kol=SZARY,anchor='w');s.st.pack(fill='x',padx=px(26),pady=(0,px(10)));s.cialo=tk.Frame(p,bg=TLO);s.cialo.pack(fill='both',expand=True,padx=px(26),pady=(0,px(20)));s.rys_eksp()
    def rys_eksp(s):
        if s.sek!='eksp' or not s.cialo.winfo_exists(): return
        s.st.config(text=s.stan)
        for w in s.cialo.winfo_children(): w.destroy()
        s.pl=None
        if s.im is None:
            f=tk.Frame(s.cialo,bg=TLO);f.place(relx=.5,rely=.45,anchor='center');ikona(f,'\ue707',46,mix(TLO,St.akcent,.75)).pack();tekst(f,'Stań przy kamieniu w grze',17,True).pack(pady=(px(16),px(8)));r=tk.Frame(f,bg=TLO);r.pack();tekst(r,'i naciśnij',13,kol=SZARY).pack(side='left',padx=(0,px(8)));s.klaw(r,s.u['klawisze']['widok']).pack(side='left');return
        o,f=s.przewijane(s.cialo,px(330));o.pack(side='left',fill='y');o.pack_propagate(False);s.pl=Mapka(s.cialo,s.im,.72*St.s,s.wid,klik=s.klik);s.pl.pack(side='left',fill='both',expand=True,padx=(px(16),0))
        for k in s.kam: s.kamien(f,k)
    def klaw(s,p,n):
        c=tk.Canvas(p,height=px(28),width=tkf.Font(font=cz(12,True)).measure(n)+px(20),bg=p['bg'],highlightthickness=0);c.im=ksztalt(int(c['width']),px(28),px(8),KARTA2,p['bg'],LINIA);c.create_image(0,0,anchor='nw',image=c.im);c.create_text(int(c['width'])/2,px(14),text=n,font=cz(12,True),fill=TEKST);return c
    def kamien(s,p,o,maly=False):
        """karta kamienia; maly = wersja do okienka nad gra"""
        n=o.get('nag') or [];K=Karta(p,pad=10 if maly else 13);K.pack(fill='x',pady=(0,px(7 if maly else 10)));w=K.w;g=tk.Frame(w,bg=KARTA);g.pack(fill='x');dob=o.get('dobry')
        b=tk.Canvas(g,width=px(26),height=px(26),bg=KARTA,highlightthickness=0);b.im=ksztalt(px(26),px(26),px(8),'#28965a' if dob else LINIA,KARTA);b.create_image(0,0,anchor='nw',image=b.im);b.create_text(px(13),px(13),text=o['litera'],font=cz(13,True),fill='white');b.pack(side='left',padx=(0,px(9)))
        if not n: tekst(g,'Podejdź bliżej' if not o.get('runy') else 'Nieznana nagroda',13,kol=SZARY).pack(side='left');return
        a=n[o['j']];c=ex(a['cena'],s.c['kurs']) or ('na stałe' if a['boon'] else 'loteria' if a['loteria'] else '?');tekst(g,c,15,True,ZIELEN if dob else CIEMNY).pack(side='right');tekst(g,a['nazwa'],13,True,TEKST if dob else SZARY,anchor='w',justify='left',wraplength=px(190)).pack(side='left',fill='x')
        r=tk.Frame(w,bg=KARTA);r.pack(anchor='w',pady=(px(9),0));bok=px(30 if maly else 36)
        for i,x in enumerate(a['runy']): l=tk.Label(r,image=runa(x,bok,KARTA,i==o['korona']),bg=KARTA,bd=0);l.pack(side='left',padx=(0,px(5)))
        if dob and s.stan.startswith('Plan') and not o.get('trasa'): tekst(w,'Poza trasą',11,kol=SZARY).pack(anchor='w',pady=(px(8),0))
        if a['boon']: tekst(w,a['boon'],11,kol=ZIELEN,anchor='w',justify='left',wraplength=px(270)).pack(anchor='w',pady=(px(8),0))
        if a['uwaga'] and (s.u['dalej'] or not s.duza_): u=tk.Frame(w,bg=KARTA);u.pack(anchor='w',pady=(px(8),0));ikona(u,'\ue7ba',12,ZLOTO).pack(side='left',padx=(0,px(6)));tekst(u,a['uwaga'],11,kol=ZLOTO).pack(side='left')
        if maly: return
        for i in [i for i in range(min(4,len(n))) if i!=o['j']][:3]:
            f=tk.Frame(w,bg=KARTA,cursor='hand2');f.pack(fill='x',pady=(px(8),0));q=n[i];x=tekst(f,q['nazwa'],12,kol=SZARY,anchor='w');x.pack(side='left');y=tekst(f,ex(q['cena'],s.c['kurs']) or ('na stałe' if q['boon'] else '?'),12,kol=SZARY);y.pack(side='right')
            if q['uwaga']: ikona(f,'\ue7ba',10,ZLOTO).pack(side='right',padx=px(6))
            for z in(f,x,y): z.bind('<Button-1>',lambda e,o=o,i=i:(s.wybor.__setitem__(id(o),i),s.przelicz()));z.bind('<Enter>',lambda e,x=x,y=y:(x.config(fg=TEKST),y.config(fg=TEKST)));z.bind('<Leave>',lambda e,x=x,y=y:(x.config(fg=SZARY),y.config(fg=SZARY)))
    def klik(s,p,ktory):
        p=np.array(p);typ='skrzynia' if ktory=='l' else 'boss'
        bl=[o for o in s.m.ob if o['typ']!='deto' and np.hypot(*(o['p']-p))<4]
        if bl: o=min(bl,key=lambda o:np.hypot(*(o['p']-p)));o['poza']=not o.get('poza')
        else: s.m.ob.append(dict(typ='iks' if s.duza_ and typ=='boss' else typ,p=p,**({'rodzaj':'iks' if typ=='boss' else 'losowa'} if s.duza_ else {})))
        s.przelicz()
    # ---------- sekcja: ceny
    def str_ceny(s,p):
        g=s.naglowek(p,'Ceny');Guzik(g,'Odśwież','\ue72c',lambda:s.zad.put(('ceny',True))).pack(side='right')
        if s.c and s.c['kurs']: tekst(g,f"1 Divine = {s.c['kurs']['divine']:.0f} Ex    {time.strftime('%H:%M',time.localtime(s.c['czas']))}",12,kol=SZARY).pack(side='right',padx=px(16))
        o,f=s.przewijane(p);o.pack(fill='both',expand=True,padx=px(26),pady=(0,px(20)));s.hist=f;h=s.u['historia']
        if not h:
            e=tk.Frame(f,bg=TLO);e.pack(pady=px(120));ikona(e,'\ue8ec',44,mix(TLO,St.akcent,.75)).pack();tekst(e,'Najedź na przedmiot w grze',17,True).pack(pady=(px(16),px(8)));r=tk.Frame(e,bg=TLO);r.pack();s.klaw(r,'Ctrl+C').pack(side='left');tekst(r,'potem',13,kol=SZARY).pack(side='left',padx=px(8));s.klaw(r,s.u['klawisze']['cena']).pack(side='left');return
        for w in h: s.przedmiot(f,w)
    def przedmiot(s,p,w,duzy=False):
        K=Karta(p);K.pack(fill='x',pady=(0,px(8)));g=tk.Frame(K.w,bg=KARTA);g.pack(fill='x');k=s.c['kurs'] if s.c else {}
        c=ex(w['razem'],k)
        if w.get('link'): Guzik(g,ikon='\ue8a7',cmd=lambda:webbrowser.open(w['link']),wys=32).pack(side='right',padx=(px(12),0))
        if c and not duzy: tekst(g,c,17,True,ZIELEN).pack(side='right')
        l=tk.Frame(g,bg=KARTA);l.pack(side='left',fill='x',expand=True);tekst(l,w['tytul'],14,True,anchor='w',justify='left',wraplength=px(300 if duzy else 520)).pack(anchor='w')
        if c and duzy: tekst(l,c,26,True,ZIELEN).pack(anchor='w',pady=(px(4),0))
        if w['ile']>1 and c: tekst(l,f"{w['ile']} × {ex(w['cena'],k)}",12,kol=SZARY).pack(anchor='w',pady=(px(2),0))
        sz=px(300 if duzy else 520)
        if w.get('szuka'): tekst(l,'Sprawdzam rynek…',14,True,St.akcent).pack(anchor='w',pady=(px(4),0))
        if w.get('oferty'): tekst(l,'Oferty: '+', '.join(ex(v,k) for v in w['oferty'])+f"  (razem {w['ofert']}{'+' if w['ofert']>=10000 else ''})",12,anchor='w',justify='left',wraplength=sz).pack(anchor='w',pady=(px(4),0))
        if w.get('rynek'): tekst(l,w['rynek'],12,kol=ZLOTO,anchor='w',justify='left',wraplength=sz).pack(anchor='w',pady=(px(4),0))
        if w.get('werdykt'):
            n,q=WERDYKT[w['werdykt']];tekst(l,n,20,True,q).pack(anchor='w',pady=(px(4),0))
            s.porady(l,w.get('porady'),sz)
            for wg,z in w['zle'][:5 if duzy else 7]: tekst(l,z,12,wg>2,{3:CZERWIEN,2:ZLOTO}.get(wg,SZARY),anchor='w',justify='left',wraplength=sz).pack(anchor='w',pady=(px(2),0))
        if not w.get('werdykt'): s.porady(l,w.get('porady'),sz)
        if w['opis']: tekst(l,w['opis'],12,kol=SZARY,anchor='w',justify='left',wraplength=px(300 if duzy else 520)).pack(anchor='w',pady=(px(4),0))
    def porady(s,l,p,sz):
        """co zrobic z przedmiotem: pierwsza porada jest najwazniejsza"""
        for i,(ico,t) in enumerate(p or []):
            f=tk.Frame(l,bg=KARTA);f.pack(anchor='w',pady=(px(6 if not i else 3),px(4) if i==len(p)-1 else 0));ikona(f,ico,13,St.akcent if not i else SZARY).pack(side='left',anchor='n',padx=(0,px(7)),pady=(px(2),0));tekst(f,t,13 if not i else 12,not i,anchor='w',justify='left',wraplength=sz-px(24)).pack(side='left')
    # ---------- sekcja: lupy
    def wagi(s): a,b,_=s.l.wagi();M.EX.update(skrzynia=a,zlota=b)
    def str_lupy(s,p):
        g=s.naglowek(p,'Łupy');t=s.l.teraz;k=s.c['kurs'] if s.c else {}
        Guzik(g,'Zakończ i zapisz','\ue73e',s.zakoncz,glowny=True).pack(side='right',padx=(px(16),0))
        b=tk.Frame(g,bg=TLO);b.pack(side='right');tekst(b,'Zbieraj z '+s.u['klawisze']['cena'],12,kol=SZARY).pack(side='left',padx=(0,px(8)));Przelacznik(b,s.zbiera,lambda v:setattr(s,'zbiera',v)).pack(side='left')
        o,f=s.przewijane(p);o.pack(fill='both',expand=True,padx=px(26),pady=(0,px(20)))
        K=Karta(f);K.pack(fill='x',pady=(0,px(10)));w=K.w;r=tk.Frame(w,bg=KARTA);r.pack(fill='x');tekst(r,'Wysadzone',12,kol=SZARY).pack(side='left')
        def zm(n): return lambda v:(t.__setitem__(n,int(v)),s.l.zapisz())
        q=tk.Frame(r,bg=KARTA);q.pack(side='right');tekst(q,'Boss',12,kol=SZARY).pack(side='left',padx=(px(14),px(8)));Przelacznik(q,t['boss'],zm('boss')).pack(side='left')
        for n,m in(('Złote','zlote'),('Skrzynie','skrzynie')): Licznik(r,n,t[m],0,40,zm(m)).pack(side='right',padx=(px(14),0))
        r=tk.Frame(w,bg=KARTA);r.pack(fill='x',pady=(px(12),0));szyb=[lupy.baza(x) for x in t['nagrody']]+['Exalted Orb','Chaos Orb','Divine Orb','Orb of Annulment','Expedition Logbook'];rz=None;zaj=0
        for n in dict.fromkeys(szyb):
            G=lambda m:Guzik(m,n.replace(' Orb','').replace('Orb of ',''),'\ue710',lambda n=n:s.lup(n),n=11,wys=30)
            if rz is None: rz=tk.Frame(r,bg=KARTA);rz.pack(anchor='w')
            b=G(rz);sz=b.winfo_reqwidth()+px(6)
            if zaj+sz>px(660): b.destroy();rz=tk.Frame(r,bg=KARTA);rz.pack(anchor='w',pady=(px(6),0));b=G(rz);zaj=0
            b.pack(side='left',padx=(0,px(6)));zaj+=sz
        if t['rzeczy']:
            K=Karta(f);K.pack(fill='x',pady=(0,px(10)));r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x',pady=(0,px(6)));tekst(r,'Ta ekspedycja',13,True).pack(side='left');tekst(r,ex(s.l.suma(t),k) or '0 Ex',17,True,ZIELEN).pack(side='right')
            for x in t['rzeczy']:
                r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x',pady=px(3));tekst(r,x['nazwa'],12,anchor='w').pack(side='left')
                def ile(v,x=x):
                    x['ile']=int(v)
                    if not x['ile']: t['rzeczy'].remove(x)
                    s.l.zapisz();s.after(1,s.odsw_lupy)
                Licznik(r,'',x['ile'],0,999,ile).pack(side='right',padx=(px(12),0));tekst(r,ex((x['cena'] or 0)*x['ile'],k) if x['cena'] is not None else '?',12,True,ZIELEN if x['cena'] else SZARY).pack(side='right')
        else: tekst(f,'Dodaj przyciskiem powyżej albo włącz zbieranie i sprawdzaj przedmioty klawiszem '+s.u['klawisze']['cena']+'.',12,kol=SZARY,wraplength=px(640),justify='left').pack(anchor='w',pady=(px(4),px(14)))
        L=s.l.lista
        if L:
            a,b,c=s.l.wagi();K=Karta(f);K.pack(fill='x',pady=(0,px(10)));r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x');zw=sum(not x.get('duza') for x in L);tekst(r,f'Zapisane ekspedycje: {len(L)}',13,True).pack(side='left');tekst(r,'średnio '+(ex(sum(map(s.l.suma,L))/len(L),k) or '0 Ex'),14,True,ZIELEN).pack(side='right')
            tekst(K.w,f'Plan liczy: skrzynia {a:.1f} Ex, złota {b:.1f} Ex'+('' if zw>=lupy.OD else f'. Z Twoich danych zacznie po {lupy.OD} zwykłych ekspedycjach ({zw}/{lupy.OD}).'),12,kol=SZARY).pack(anchor='w',pady=(px(6),px(6)))
            for x in L[::-1][:15]:
                r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x',pady=px(3));tekst(r,time.strftime('%d.%m  %H:%M',time.localtime(x['czas'])),12,kol=SZARY).pack(side='left');tekst(r,f"{x['skrzynie']+x['zlote']} skrzyń"+(', duża' if x.get('duza') else '')+(', boss' if x['boss'] else ''),12,kol=SZARY).pack(side='left',padx=px(14))
                Guzik(r,ikon='\ue74d',cmd=lambda x=x:(L.remove(x),s.l.zapisz(),s.wagi(),s.odsw_lupy()),n=10,wys=26).pack(side='right',padx=(px(10),0));tekst(r,ex(s.l.suma(x),k) or '0 Ex',12,True).pack(side='right')
    def odsw_lupy(s):
        if s.sek=='lupy': s.sek=None;s.idz('lupy',False)
    def lup(s,n):
        k=s.c or {};p=(k.get('gielda',{}).get(n) or [None])[0];p={'Exalted Orb':1.,'Divine Orb':k.get('kurs',{}).get('divine'),'Chaos Orb':k.get('kurs',{}).get('chaos')}.get(n,p);s.l.dodaj(n,p);s.odsw_lupy()
    def zakoncz(s):
        t=s.l.teraz
        if not(t['rzeczy'] or t['skrzynie'] or t['zlote'] or t['boss']): s.powiadom('Nie ma czego zapisać','\ue7ba',ZLOTO);return
        v=s.l.suma(t);s.l.zakoncz();s.zbiera=False;s.wagi();s.powiadom('Zapisano: '+(ex(v,s.c['kurs'] if s.c else {}) or '0 Ex'),'\ue73e',ZIELEN);s.odsw_lupy()
    # ---------- sekcja: farma
    def str_farma(s,p):
        g=s.naglowek(p,'Farma');F=s.f;x=F.teraz;fz=F.faza;k=s.c['kurs'] if s.c else {};E=lambda v:('-' if v<0 else '')+(ex(abs(v),k) or '0 Ex');st=x['strategia'] if x else F.strategia
        def rob(fn,*a): return lambda *_:(fn(*a),s.odsw_farma())
        o,f=s.przewijane(p);o.pack(fill='both',expand=True,padx=px(26),pady=(0,px(20)));W=px(640)
        if not x:
            Guzik(g,'Zacznij pomiar','\ue768',rob(F.zacznij),glowny=True).pack(side='right');n=[(q,v[0]) for q,v in farma.STRATEGIE.items()]
            for i in range(0,len(n),3): Wybor(f,n[i:i+3],st,lambda v:(F.wybierz(v),s.after(1,s.odsw_farma))).pack(anchor='w',pady=(0,px(4)))
        else:
            K=Karta(f);K.pack(fill='x',pady=(0,px(10)));w=K.w;r=tk.Frame(w,bg=KARTA);r.pack(fill='x');tekst(r,farma.STRATEGIE[st][0],15,True).pack(side='left');Guzik(r,'Przerwij','\ue711',rob(F.przerwij),n=11,wys=30).pack(side='right')
            opis=lambda t,kol=SZARY:tekst(w,t,12,kol=kol,anchor='w',justify='left',wraplength=W-px(40)).pack(anchor='w',pady=(px(6),0))
            if fz in('przed','po'):
                n=len(x[fz]);kl=s.u['klawisze']['skan'];tekst(w,('1. Stan przed graniem' if fz=='przed' else '3. Stan po graniu'),13,True).pack(anchor='w',pady=(px(8),0))
                opis(f'Otwórz w skrytce zakładkę z walutą i wciśnij {kl}. Tak samo każdą zakładkę, do której odkładasz łup.' if fz=='przed' else f'Odłóż łup do tych samych zakładek i przeczytaj każdą przez {kl}.');opis(f'Zapamiętane zakładki: {n}'+(f' z {len(x["przed"])}' if fz=='po' else ''),ZIELEN if n else ZLOTO)
            if fz=='przed': Guzik(w,'Start' if x['przed'] else 'Start bez skrytki','\ue768',rob(F.graj),glowny=bool(x['przed'])).pack(anchor='w',pady=(px(10),0))
            if fz=='gra':
                tekst(w,'2. Graj',13,True).pack(anchor='w',pady=(px(8),0));r=tk.Frame(w,bg=KARTA);r.pack(anchor='w',pady=(px(4),0));tekst(r,f"{x['mapy']} z {farma.CEL} map",26,True,ZIELEN if x['mapy']>=farma.CEL else TEKST).pack(side='left');c=tekst(r,'',14,kol=SZARY);c.pack(side='left',padx=px(16))
                def zegar():
                    if not c.winfo_exists() or F.faza!='gra': return
                    m=int(F.czas()//60);c.config(text=f'{m//60} h {m%60} min' if m>=60 else f'{m} min'+('' if F.teraz['od'] else ', pauza'));s.after(5000,zegar)
                zegar();opis(f"Po każdej mapie wciśnij {s.u['klawisze']['mapa']}. Najpewniejszy wynik da {farma.CEL} map.");r=tk.Frame(w,bg=KARTA);r.pack(anchor='w',pady=(px(10),0))
                Guzik(r,'Mapa skończona','\ue710',rob(F.mapa)).pack(side='left');Guzik(r,'Pauza' if x['od'] else 'Wznów','\ue769' if x['od'] else '\ue768',rob(F.pauza)).pack(side='left',padx=px(8));Guzik(r,'Zakończ','\ue73e',rob(F.koniec),glowny=x['mapy']>=farma.CEL).pack(side='left')
            if fz=='po':
                def sp(v): x['sprzet']=int(v);F.zapisz();s.after(1,s.odsw_farma)
                r=tk.Frame(w,bg=KARTA);r.pack(anchor='w',pady=(px(10),0));Licznik(r,'Zarobek ze sprzętu (Ex)',x['sprzet'],-9990,99990,sp,krok=10).pack(side='left')
                if x['przed'] and F.braki(): opis(f'Brakuje jeszcze zakładek: {F.braki()}. Bez nich wynik będzie za niski.',ZLOTO)
                v=F.wynik(s.c);tekst(w,E(v['na_godz'])+' na godzinę',26,True,ZIELEN if v['zysk']>0 else CZERWIEN).pack(anchor='w',pady=(px(8),0));opis(f"Zysk {E(v['zysk'])} = łup {E(v['lup'])}"+(f" + sprzęt {E(v['sprzet'])}" if v['sprzet'] else '')+f" - tablety {E(v['tablety'])}. Map: {x['mapy']}, czas: {v['godz']*60:.0f} min.")
                for n,i,e in v['co'][:6]: r=tk.Frame(w,bg=KARTA);r.pack(fill='x',pady=(px(3),0));tekst(r,f'{i:+} {n}',12).pack(side='left');((s.c or {}).get('gielda',{}).get(n) or [0,1e9])[1]<1500 and tekst(r,'mały obrót, cena niepewna',11,kol=ZLOTO).pack(side='left',padx=px(8));tekst(r,E(e),12,True,ZIELEN if e>0 else CZERWIEN).pack(side='right')
                Guzik(w,'Zapisz wynik','\ue74e',lambda:(F.zapisz_wynik(s.c),s.odsw_farma()),glowny=True).pack(anchor='w',pady=(px(10),0))
        n,tab,kroki=farma.STRATEGIE[st];K=Karta(f);K.pack(fill='x',pady=(px(6),px(10)));w=K.w;r=tk.Frame(w,bg=KARTA);r.pack(fill='x');tekst(r,'Jak to robić',13,True).pack(side='left')
        if tab and s.c: tekst(r,f'tablety: około {E(farma.koszt_mapy(st,s.c))} na mapę',12,kol=SZARY).pack(side='right')
        for i,t in enumerate(kroki,1): tekst(w,f'{i}. {t}',12,anchor='w',justify='left',wraplength=W-px(40)).pack(anchor='w',pady=(px(5),0))
        por=F.porownanie()
        if por:
            K=Karta(f);K.pack(fill='x',pady=(0,px(10)));tekst(K.w,'Co najlepiej zarabia u Ciebie',13,True).pack(anchor='w',pady=(0,px(4)))
            for q,z,m,n in por: r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x',pady=px(3));tekst(r,farma.STRATEGIE.get(q,(q,))[0],12).pack(side='left');tekst(r,f'{m} map'+(', mała próba' if m<farma.CEL else ''),12,kol=SZARY).pack(side='left',padx=px(12));tekst(r,E(z)+' / h',13,True,ZIELEN if z>0 else CZERWIEN).pack(side='right')
            tekst(K.w,'Ostatnie pomiary',12,kol=SZARY).pack(anchor='w',pady=(px(8),px(2)))
            for e in F.lista[::-1][:10]: r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x',pady=px(2));tekst(r,time.strftime('%d.%m  %H:%M',time.localtime(e['czas']))+f"   {farma.STRATEGIE.get(e['strategia'],(e['strategia'],))[0]}, {e['mapy']} map",12,kol=SZARY).pack(side='left');Guzik(r,ikon='\ue74d',cmd=lambda e=e:(F.lista.remove(e),F.zapisz(),s.odsw_farma()),n=10,wys=26).pack(side='right',padx=(px(10),0));tekst(r,E(e['zysk']),12,True).pack(side='right')
    def odsw_farma(s):
        if s.sek=='farma': s.sek=None;s.idz('farma',False)
    # ---------- sekcja: ustawienia
    def str_ust(s,p):
        s.naglowek(p,'Ustawienia');o,f=s.przewijane(p);o.pack(fill='both',expand=True,padx=px(26),pady=(0,px(16)))
        def grupa(): k=Karta(f,pad=6);k.pack(fill='x',pady=(0,px(12)));return k.w
        def wiersz(g,ico,t):
            r=tk.Frame(g,bg=KARTA,height=px(50));r.pack(fill='x',padx=px(10));r.pack_propagate(False);ikona(r,ico,17,St.akcent).pack(side='left',padx=(0,px(14)));tekst(r,t,13).pack(side='left');return r
        def suwak(g,ico,t,k,fn,od=30):
            r=wiersz(g,ico,t);l=tekst(r,f'{s.u[k]}%',13,True,width=5,anchor='e');l.pack(side='right')
            def zm(v): s.u[k]=v;l.config(text=f'{v}%');fn(v)
            w=Suwak(r,s.u[k],od,100,zm);w.pack(side='right');w.bind('<ButtonRelease-1>',lambda e:s.zapisz())
        g=grupa();suwak(g,'\ue7b3','Widoczność okna','krycie',lambda v:s.attributes('-alpha',v/100));suwak(g,'\ue8bd','Widoczność okienek nad grą','krycie_okienek',s.krycie_okienek)
        def wi(v): s.attributes('-topmost',v);s.ustaw('wierzch',v)
        Przelacznik(wiersz(g,'\ue718','Zawsze na wierzchu'),s.u['wierzch'],wi).pack(side='right')
        g=grupa();s.guz={}
        for k,(t,ico) in OPISY.items(): r=wiersz(g,ico,t);b=Guzik(r,s.u['klawisze'][k],cmd=lambda k=k:s.lap(k),szer=150,wys=32);b.pack(side='right');s.guz[k]=b
        s.info=tekst(g,'',12,kol=ZLOTO,anchor='w');s.info.pack(fill='x',padx=px(10))
        if s.zajete: s.info.config(text='Zajęte przez inny program: '+', '.join(s.zajete))
        g=grupa();Wybor(wiersz(g,'\ue8d2','Wielkość tekstu'),((.88,'Mały'),(1.,'Średni'),(1.18,'Duży'),(1.38,'Wielki')),s.u['tekst'],lambda v:s.ustaw('tekst',v,True)).pack(side='right')
        Kolory(wiersz(g,'\ue790','Kolor'),s.u['akcent'],lambda v:s.ustaw('akcent',v,True)).pack(side='right')
        def ru(v): St.ruch=v;s.ustaw('ruch',v)
        Przelacznik(wiersz(g,'\ue916','Animacje'),s.u['ruch'],ru).pack(side='right')
        g=grupa();Wybor(wiersz(g,'\ue77b','Ocena map dla postaci'),(('ogolna','Każda'),('lich','Lich, ES i chaos')),s.u['postac'],lambda v:s.ustaw('postac',v)).pack(side='right')
        r=wiersz(g,'\ue896',f'Wersja {aktualizacja.WERSJA}')
        if s.nowsza and aktualizacja.git_kopia(): tekst(r,f"Nowa {s.nowsza['wersja']}: użyj git pull",12,kol=ZLOTO).pack(side='right')
        elif s.nowsza: Guzik(r,f"Zaktualizuj do {s.nowsza['wersja']}",'\ue896',s.aktualizuj,glowny=True).pack(side='right')
        else: tekst(r,'Aktualna',12,kol=SZARY).pack(side='right')
        if aktualizacja.zmiany(): Guzik(r,'Co nowego',cmd=lambda:(setattr(s,'nowosci',[]),s.idz('zmiany'))).pack(side='right',padx=px(12))
        g=grupa();r=wiersz(g,'\ue7e8','Start z Windowsem')
        def au(v): threading.Thread(target=lambda:s.q.put(('auto',(v,autostart.ustaw(v)))),daemon=True).start()
        Przelacznik(r,autostart.jest(),au).pack(side='right');Guzik(wiersz(g,'\ue7e8','Wyłącz Poemocnika'),'Wyłącz',cmd=s.koniec,szer=150,wys=32).pack(side='right');tekst(f,"This product isn't affiliated with or endorsed by Grinding Gear Games in any way.",10,kol=CIEMNY).pack(pady=px(6))
    def str_zmiany(s,p):
        """co sie zmienilo: po aktualizacji same nowe wersje, z Ustawien cala lista"""
        g=s.naglowek(p,'Co nowego');Guzik(g,'Gotowe','\ue73e',lambda:s.idz('eksp'),glowny=True).pack(side='right');o,f=s.przewijane(p);o.pack(fill='both',expand=True,padx=px(26),pady=(0,px(20)))
        for w,l in s.nowosci or aktualizacja.zmiany():
            K=Karta(f);K.pack(fill='x',pady=(0,px(10)));tekst(K.w,'Wersja '+w,15,True).pack(anchor='w')
            for n,t in l:
                if n: tekst(K.w,n,12,True,St.akcent).pack(anchor='w',pady=(px(10),px(2)));continue
                r=tk.Frame(K.w,bg=KARTA);r.pack(fill='x',pady=px(3));tekst(r,'•',12,kol=SZARY).pack(side='left',anchor='n',padx=(0,px(8)));x=tekst(r,t,12,anchor='w',justify='left',wraplength=px(620));x.pack(side='left',anchor='w');r.bind('<Configure>',lambda e,x=x:x.config(wraplength=max(px(200),min(px(760),e.width-px(26)))))
    def krycie_okienek(s,v):
        if s.wynik and s.wynik.winfo_exists(): s.wynik.kr=v/100;s.wynik.attributes('-alpha',v/100)
    def lap(s,k): s.lapie=k;s.guz[k].napis('Naciśnij klawisz');s.info.config(text='Klawisz F1–F11 albo skrót z Ctrl lub Alt. Esc anuluje.');s.focus_force()
    def nowy_klawisz(s,e):
        if not s.lapie: return
        kod=e.keycode
        if kod in(16,17,18,91,92): return
        k=s.lapie;U_=ctypes.windll.user32;tr=lambda v:U_.GetAsyncKeyState(v)&0x8000;mod=[n for n,v in(('Ctrl',17),('Alt',18),('Shift',16)) if tr(v)]
        n=f'F{kod-0x6F}' if 0x70<=kod<=0x7A else chr(kod) if 48<=kod<=57 or 65<=kod<=90 else None
        if kod==27: s.lapie=None;s.guz[k].napis(s.u['klawisze'][k]);s.info.config(text='');return
        if not n or (n[0]!='F' or len(n)==1) and not {'Ctrl','Alt'}&set(mod): s.info.config(text='Sam ten klawisz przeszkadzałby w grze. Użyj F1–F11 albo Ctrl/Alt z literą.');return
        n='+'.join(mod+[n])
        if n=='Ctrl+C' or n in [v for x,v in s.u['klawisze'].items() if x!=k]: s.info.config(text=f'{n} jest już zajęty.');return
        s.lapie=None;s.u['klawisze'][k]=n;s.zapisz();s.guz[k].napis(n);s.info.config(text='');ctypes.windll.user32.PostThreadMessageW(s.watek,0x8001,0,0)
    # ---------- okienka nad gra
    def powiadom(s,t,ico='\ue722',kol=None,ms=1700):
        if s.dym and s.dym.winfo_exists(): s.dym.destroy()
        d=s.dym=Dymek(s,s.u['krycie_okienek']/100);f=tk.Frame(d,bg=TLO);f.pack(padx=px(16),pady=px(11));ikona(f,ico,17,kol or St.akcent).pack(side='left',padx=(0,px(10)));tekst(f,t,13,True).pack(side='left');d.update_idletasks()
        x,y,w=s.ekran();d.pokaz(x+(w-d.winfo_reqwidth())//2,y+px(56));d.after(ms,d.zamknij)
    def ekran(s):
        h=win32gui.FindWindow('POEWindowClass',None)
        if h and not win32gui.IsIconic(h): a,b,c,_=win32gui.GetWindowRect(h);return a,b,c-a
        return 0,0,s.winfo_screenwidth()
    def na_ekran(s,geo):
        try: w,h,x,y=map(int,re.fullmatch(r'(\d+)x(\d+)\+(-?\d+)\+(-?\d+)',geo).groups())
        except AttributeError: return DOM['geo']
        w=max(860,min(w,s.winfo_screenwidth()-20));h=max(560,min(h,s.winfo_screenheight()-90));x,y=zmiesc(x,y,w+16,h+40);return f'{w}x{h}+{x}+{y}'
    def okienko(s,rodzaj,rob):
        """okienko z wynikiem: zostaje, az uzytkownik je zamknie"""
        nowe=not(s.wynik and s.wynik.winfo_exists())
        def po(x,y): a=s.ekran();s.u['poz']=[x-a[0],y-a[1]];s.zapisz()
        if nowe: s.wynik=Dymek(s,s.u['krycie_okienek']/100,po_ruchu=po)
        d=s.wynik;s.rodzaj=rodzaj
        for w in d.winfo_children(): w.destroy()
        g=tk.Frame(d,bg=TLO,width=px(372),height=px(38));g.pack(padx=px(12),pady=(px(8),px(4)));g.pack_propagate(False);Guzik(g,ikon='\ue711',cmd=d.zamknij,n=10,wys=28).pack(side='right');b=tk.Frame(d,bg=TLO);b.pack(fill='x',padx=px(12),pady=(0,px(10)));rob(g,b);d.przesuwny(d)
        d.update_idletasks()
        a=s.ekran();x,y=(a[0]+s.u['poz'][0],a[1]+s.u['poz'][1]) if nowe else (d.winfo_x(),d.winfo_y());q=zmiesc(x,y,d.winfo_reqwidth(),d.winfo_reqheight())
        if nowe: d.pokaz(*q)
        elif q!=(x,y): d.geometry(f'+{q[0]}+{q[1]}')
    def ok_cena(s,g,b,x): ikona(g,'\ue8ec',15,St.akcent).pack(side='left',padx=(px(2),px(9)));tekst(g,'Cena',12,True).pack(side='left');s.przedmiot(b,x,True)
    def ok_skan(s,g,b,r):
        """wartosc otwartego okna: najpierw to, co warto sprzedac, waluta do handlu osobno"""
        if r.get('spoils'): return s.ok_spoils(g,b,r)
        k=s.c['kurs'];ikona(g,'\ue719',15,St.akcent).pack(side='left',padx=(px(2),px(9)));tekst(g,'Ritual' if r['ritual'] else 'Wartość',12,True).pack(side='left');W=('Divine Orb','Exalted Orb','Chaos Orb');K=Karta(b);K.pack(fill='x',pady=(0,px(8)));tekst(K.w,ex(r['suma'],k) or '0 Ex',26,True,ZIELEN).pack(anchor='w')
        if r['ritual']:   # kosztu w Tribute nie widac bez najechania, wiec program ocenia sama wartosc
            d=[q for q in r['rzeczy'] if q['razem']>=10];tekst(K.w,('Bierz albo odłóż: '+d[0]['nazwa']) if d else 'Nic drogiego, możesz losować dalej',12,kol=ZLOTO if d else SZARY,justify='left',wraplength=px(300)).pack(anchor='w');W=()
        w=sum(q['razem'] for q in r['rzeczy'] if q['nazwa'] in W)
        if not r['ritual']: tekst(K.w,f"Waluta {ex(w,k) or '0 Ex'}, reszta {ex(r['suma']-w,k) or '0 Ex'}",12,kol=SZARY).pack(anchor='w')
        l=[q for q in r['rzeczy'] if q['nazwa'] not in W and q['razem']>=1 and not q.get('warianty')][:10]
        if l:
            K=Karta(b);K.pack(fill='x',pady=(0,px(8)));tekst(K.w,'Najcenniejsze',12,kol=SZARY).pack(anchor='w',pady=(0,px(4)))
            for q in l:
                f=tk.Frame(K.w,bg=KARTA);f.pack(fill='x',pady=px(2));tekst(f,('od ' if q.get('od') else '')+ex(q['razem'],k),13,True,ZIELEN).pack(side='right');tekst(f,(f"{q['ile']} × " if q['ile']>1 else '')+q['nazwa'],12,anchor='w').pack(side='left')
                if q['obrot']<1500: ikona(f,'\ue7ba',10,ZLOTO).pack(side='right',padx=px(6))
            if any(q['obrot']<1500 for q in l): tekst(K.w,'Znak ostrzeżenia: mały obrót, cena niepewna.',11,kol=SZARY).pack(anchor='w',pady=(px(4),0))
        b.foto=[]
        for q in [q for q in r['rzeczy'] if q.get('warianty')]:   # jeden obrazek, dwie runy: decyduje gracz
            K=Karta(b);K.pack(fill='x',pady=(0,px(8)));f=tk.Frame(K.w,bg=KARTA);f.pack(fill='x',pady=(0,px(4)));m=q['mini'].copy();m.thumbnail((px(36),px(36)));b.foto.append(ImageTk.PhotoImage(m));tk.Label(f,image=b.foto[-1],bg=KARTA,bd=0).pack(side='left',padx=(0,px(8)))
            tekst(f,(f"{q['ile']} × " if q['ile']>1 else '')+'Jedna z dwóch run',12,True,kol=ZLOTO).pack(anchor='w');tekst(f,'Gra daje im ten sam obrazek',11,kol=SZARY).pack(anchor='w')
            for v in q['warianty']:
                f=tk.Frame(K.w,bg=KARTA);f.pack(fill='x',pady=(px(4),0));tekst(f,ex(v['razem'],k) or 'brak ceny',13,True,ZIELEN if v['cena'] else SZARY).pack(side='right')
                if v['cena'] and v['obrot']<1500: ikona(f,'\ue7ba',10,ZLOTO).pack(side='right',padx=px(6))
                tekst(f,v['nazwa'],12,anchor='w').pack(side='left');tekst(K.w,f"{v['do']}: {v['daje']}",11,kol=SZARY,justify='left',wraplength=px(300)).pack(anchor='w')
            if any(v['cena'] and v['obrot']<1500 for v in q['warianty']): tekst(K.w,'Znak ostrzeżenia: mały obrót, cena niepewna.',11,kol=SZARY).pack(anchor='w',pady=(px(4),0))
            tekst(K.w,f"Najedź, Ctrl+C i {s.u['klawisze']['cena']}, wtedy zobaczysz, którą masz. Do sumy liczę tańszą.",11,kol=SZARY,justify='left',wraplength=px(300)).pack(anchor='w',pady=(px(4),0))
        bc=[q['nazwa'] for q in r['rzeczy'] if q['cena'] is None]
        if r['ritual']: tekst(b,f"Sprzęt sprawdź osobno: Ctrl+C i {s.u['klawisze']['cena']}. Koszt w Tribute zobaczysz po najechaniu.",11,kol=SZARY,justify='left',wraplength=px(340)).pack(anchor='w',padx=px(4))
        elif r['nieznane'] or bc:
            K=Karta(b);K.pack(fill='x');tekst(K.w,f"Bez ceny: {len(r['nieznane'])+len(bc)}. Najedź, Ctrl+C i {s.u['klawisze']['cena']}",12,kol=ZLOTO).pack(anchor='w')
            if bc: tekst(K.w,', '.join(bc),11,kol=SZARY,justify='left',wraplength=px(300)).pack(anchor='w')
            f=tk.Frame(K.w,bg=KARTA);f.pack(anchor='w',pady=(px(6),0))
            for m in r['miniatury']: m=m.copy();m.thumbnail((px(36),px(72)));b.foto.append(ImageTk.PhotoImage(m));tk.Label(f,image=b.foto[-1],bg=KARTA,bd=0).pack(side='left',padx=(0,px(5)))
    def ok_spoils(s,g,b,r):
        """War Spoils: co wziac, od najdrozszego; kazde pole to osobny wybor"""
        k=s.c['kurs'];n=r['wziac'];R=r['rzeczy'];ikona(g,'\ue719',15,St.akcent).pack(side='left',padx=(px(2),px(9)));tekst(g,'War Spoils',12,True).pack(side='left');b.foto=[]
        T=[q for q in R if q['cena'] is not None];B=T[:n] if n else [];C=T[len(B):]
        def wiersz(K,q,duzy,nr=None):
            f=tk.Frame(K.w,bg=KARTA);f.pack(fill='x',pady=px(3));m=q['mini'].copy();m.thumbnail((px(44 if duzy else 28),)*2);b.foto.append(ImageTk.PhotoImage(m));tk.Label(f,image=b.foto[-1],bg=KARTA,bd=0).pack(side='left',padx=(0,px(8)))
            tekst(f,('od ' if q.get('od') else '')+ex(q['razem'],k),15 if duzy else 12,True,ZIELEN if duzy else SZARY).pack(side='right')
            if q['obrot']<1500: ikona(f,'\ue7ba',10,ZLOTO).pack(side='right',padx=px(6))
            o=tk.Frame(f,bg=KARTA);o.pack(side='left');tekst(o,(f'{nr}. ' if nr else '')+(f"{q['ile']} × " if q['ile']>1 else '')+q['nazwa'],13 if duzy else 12,duzy,anchor='w',justify='left',wraplength=px(190)).pack(anchor='w')
            if duzy: tekst(o,f"rząd {q['wiersz']}, kolumna {q['kol']}",11,kol=SZARY).pack(anchor='w')
        if B:
            K=Karta(b);K.pack(fill='x',pady=(0,px(8)));tekst(K.w,f"Weź {'te '+str(len(B)) if len(B)>1 else 'to'}, razem {ex(sum(q['razem'] for q in B),k)}",14,True,ZIELEN).pack(anchor='w',pady=(0,px(4)))
            for q in B: wiersz(K,q,True)
        if C:
            K=Karta(b);K.pack(fill='x',pady=(0,px(8)));tekst(K.w,'Zostaw' if B else 'Bierz od góry, tyle pozycji, ile pisze pod oknem',12,kol=SZARY if B else ZLOTO,justify='left',wraplength=px(300)).pack(anchor='w',pady=(0,px(4)))
            for i,q in enumerate(C[:10],1): wiersz(K,q,not B and i<3,None if B else i)
        if any(q['obrot']<1500 for q in T): tekst(b,'Znak ostrzeżenia: mały obrót, cena niepewna.',11,kol=SZARY).pack(anchor='w',padx=px(4))
        bc=[q['nazwa'] for q in R if q['cena'] is None]
        if r['nieznane'] or bc:   # nieznana rzecz moze byc drozsza niz polecane
            K=Karta(b);K.pack(fill='x');tekst(K.w,f"Bez ceny: {len(r['nieznane'])+len(bc)}. Zanim wybierzesz, najedź na nie, Ctrl+C i {s.u['klawisze']['cena']}",12,kol=ZLOTO,justify='left',wraplength=px(300)).pack(anchor='w')
            if bc: tekst(K.w,', '.join(bc),11,kol=SZARY,justify='left',wraplength=px(300)).pack(anchor='w')
            f=tk.Frame(K.w,bg=KARTA);f.pack(anchor='w',pady=(px(6),0))
            for m in r['miniatury']: m=m.copy();m.thumbnail((px(36),px(72)));b.foto.append(ImageTk.PhotoImage(m));tk.Label(f,image=b.foto[-1],bg=KARTA,bd=0).pack(side='left',padx=(0,px(5)))
    def sprawdz_wersje(s):
        if not os.environ.get('POEMOCNIK_TEST'): threading.Thread(target=lambda:s.q.put(('wersja',aktualizacja.sprawdz())),daemon=True).start()
    def aktualizuj(s):
        """tylko po kliknieciu: pobiera, sprawdza sume kontrolna, podmienia pliki i uruchamia program ponownie"""
        def r():
            try: aktualizacja.zainstaluj(aktualizacja.pobierz(s.nowsza));e=None
            except aktualizacja.BladAktualizacji as x: e=str(x)
            except Exception: open('blad.txt','a',encoding='utf8').write(traceback.format_exc()+'\n');e='Aktualizacja się nie udała'
            s.q.put(('akt',e))
        s.powiadom('Pobieram nową wersję…','\ue896',None,8000);threading.Thread(target=r,daemon=True).start()
    def ok_eksp(s,g,b):
        ikona(g,'\ue707',15,St.akcent).pack(side='left',padx=(px(2),px(9)));tekst(g,s.stan or 'Ekspedycja',12,True,anchor='w').pack(side='left')
        for o in sorted((o for o in s.kam if o.get('runy')),key=lambda o:(-bool(o.get('trasa')),-o['war'][0]))[:4]: s.kamien(b,o,True)
        if s.im is not None and getattr(s.m,'ciag',None): Mapka(b,s.im.kopia(),(.5 if s.duza_ else .6)*St.s,s.wido,px(372),px(420 if s.duza_ else 320)).pack()
    # ---------- praca w tle
    def klawisze(s):
        s.watek=ctypes.windll.kernel32.GetCurrentThreadId();K=['widok','cena','nowa','skan','mapa'];R=ctypes.windll.user32
        def rej():
            z=[]
            for i,k in enumerate(K,1):
                R.UnregisterHotKey(None,i);n=s.u['klawisze'][k];m,v=klawisz(n)
                if not R.RegisterHotKey(None,i,0x4000|m,v): z.append(n)
            s.q.put(('zajete',z))
        rej();m=wintypes.MSG()
        while R.GetMessageW(ctypes.byref(m),None,0,0)>0:
            if m.message==0x8001: rej()
            if m.message!=0x312: continue
            if m.wParam==1:
                im,b=zlap();s.q.put(('dym',(b,'\ue7ba',ZLOTO) if b else ('Zrzut zrobiony','\ue722',None)))
                if im: s.zad.put(('widok',im))
            elif m.wParam==2: s.zad.put(('cena',nowa_kopia()))
            elif m.wParam==4:
                im,b=zlap();s.q.put(('dym',(b,'\ue7ba',ZLOTO) if b else ('Liczę…','\ue719',None)))
                if im: s.zad.put(('skan',im))
            elif m.wParam==5: s.q.put(('mapa',None))
            else: s.zad.put(('nowa',None));s.q.put(('dym',('Nowa ekspedycja','\ue72c',None)))
    def swieze(s,co=60000,proba=300):
        """ceny starsze niz 30 minut pobiera w tle; po nieudanej probie czeka 5 minut"""
        def pob():
            stare=s.c['czas']
            try: n=ceny()
            except Exception: return
            if n['czas']>stare and n['czas']>s.c['czas']: s.c=n;s.q.put(('ceny',False))
        t=time.time()
        if s.c and t-s.c['czas']>1800 and t-getattr(s,'_proba',0)>proba: s._proba=t;threading.Thread(target=pob,daemon=True).start()
        s.after(co,s.swieze)
    def praca(s):
        while True:
            co,x=s.zad.get()
            try:
                if co=='ceny': s.c=ceny(x);s.q.put(('ceny',x))
                elif co=='nowa': s.m=M.Mapa();s.wybor={};s.q.put(('plan',(None,[],'',False)))
                elif co=='cena':
                    if s.c is None: s.c=ceny()
                    w=wycen(x or '',s.c,PROFILE.get(s.u['postac']),farma.STRATEGIE[s.f.teraz['strategia'] if s.f.teraz else s.f.strategia][1])
                    if w and (w.get('pyt') or w.get('rzadki')) and not w['cena']: w['szuka']=True;w['nr']=time.time();w['lup']=s.zbiera
                    s.q.put(('cena',w))   # najpierw okienko, dopiero potem szukanie
                    if w and w.get('szuka'): threading.Thread(target=s.rynek,args=(dict(w),),daemon=True).start()
                elif co=='skan':
                    if s.c is None: s.c=ceny()
                    r=spoils.skanuj(x,s.c) or skrytka.skanuj(x,s.c);s.zachowaj(r['obraz'] if r['pol'] else x,8,'dane/skany');s.q.put(('skan',r))
                    for q in [q for q in r['rzeczy'] if q['nazwa'] in skrytka.ikonki.BILETY and q['cena'] is None]:   # bilety do Ascendancy: najtansza oferta z rynku
                        try: w=rynek.oferty([_pyt(q['nazwa'])],s.c)
                        except Exception: break
                        if w: q.update(cena=w['cena'],razem=w['cena']*q['ile'],obrot=1e9,od=True);r['suma']+=q['razem'];r['rzeczy'].sort(key=lambda q:-q['razem']);s.q.put(('skan+',r))
                elif co=='widok':
                    s.zachowaj(x);mial=bool(s.m.ob);dok=s.m.widok(x,trzymaj=s.duza_)
                    if mial and not dok and s.duza_: s.q.put(('dym',('Nie łączę tego widoku. Cofnij się bliżej',  '\ue7ba',ZLOTO,3500)));continue
                    if mial and not dok: s.wybor={};s.q.put(('dym',('Wracam do poprzedniej mapki','\ue72c',None) if s.m.wrocil else ('Nowa ekspedycja','\ue72c',None)))
                    s.licz(True)
                elif co=='licz' and s.m.ob and not any(q[0] in('licz','nowa') for q in list(s.zad.queue)): s.licz(False)   # kilka klikniec pod rzad liczy sie raz
            except Exception as e:
                open('blad.txt','a',encoding='utf8').write(traceback.format_exc()+'\n');s.q.put(('dym',(f'Coś nie wyszło: {type(e).__name__}','\ue7ba',CZERWIEN)))
    def zachowaj(s,im,ile=12,k='dane/ostatnie'):
        """ostatnie widoki tylko na tym komputerze, zeby dalo sie odtworzyc blad"""
        try:
            os.makedirs(k,exist_ok=True);im.save(f'{k}/{int(time.time()*1000)}.jpg',quality=92)
            for f in sorted(os.listdir(k))[:-ile]: os.remove(f'{k}/{f}')
        except Exception: pass
    def rynek(s,w):
        w['szuka']=False
        try:
            rz=w.get('rzadki');pyt=rynek.rzadki(rz,rynek._staty()) if rz else w['pyt'];r=rynek.oferty(pyt,s.c) if pyt else None
            if r:
                w.update(cena=r['cena'],razem=r['cena'],oferty=r['ceny'],ofert=r['ile'],link=r['link']);w['rynek']=(w.get('luz') or 'To cena najtańszych podobnych. Twój może być wart więcej.') if r['nr'] or rz else ''
                if w.get('werdykt') and (p:=doradca.sprzedac(r['cena'])): w['porady']=[p]+list(w.get('porady') or [])
            else: w['rynek']='Podobnych nikt teraz nie wystawia.' if pyt else 'Nie ma w nim statystyk do porównania.'
        except rynek.Odrzucone as e: open('blad.txt','a',encoding='utf8').write(f'Rynek odrzucił: {e}\n');w['rynek']='Rynek nie zna takiego przedmiotu.'
        except rynek.Limit: w['rynek']='Rynek prosi o przerwę. Spróbuj za kilka minut.'
        except Exception: open('blad.txt','a',encoding='utf8').write(traceback.format_exc()+'\n');w['rynek']='Rynek nie odpowiedział.'
        s.q.put(('cena2',w))
    def licz(s,z_gry):
        if s.c is None: s.c=ceny()
        k=[o for o in s.m.ob if o['typ']=='kamien'];mod=s.mod
        for i,o in enumerate(k):
            o.update(litera='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i%26],nag=[],kolor=(110,110,110),dobry=False,opis='',war=(0,False))
            if not o.get('runy'): continue
            n=nagrody(o['runy'],o['korona'],s.poz_,s.c,mod.KROTSZE);o['nag']=n;j=s.wybor.get(id(o))
            if j is None or j>=len(n): j=mod.wybor(n,o['korona'],s.u['dalej'])
            o['j']=j;o['kor']=n[j]['runy'][o['korona']] if n and o['korona'] is not None and o['korona']<len(n[j]['runy']) else None
            if n: a=n[j];d,v=mod.wycena(a,o['kor'],s.u['dalej']);o.update(dobry=d,opis=(ex(a['cena'],s.c['kurs']) if a['cena'] else 'na stałe' if a['boon'] else 'loteria') if d else 'pomiń',kolor=(40,150,90) if d else (110,110,110),war=(v,bool(a['uwaga'])))
        dv=(s.c.get('kurs') or {}).get('divine',350);c=s.m.plan(lambda o:o['war'],s.ile_,zasieg=s.zas_,boss=s.boss_,pr=s.pr_,ocena=mod.ocena(dv,s.boss_,s.u['wyspa'],s.u['dalej']));det=any(o['typ']=='deto' for o in s.m.ob)
        if not s.m.ob:
            s.q.put(('dym',('Nie widzę tu ekspedycji','\ue7ba',ZLOTO)));s.q.put(('plan',(None,[],'',False)));return
        t=f'Plan: {len(c)} ładunków' if c and len(c)>4 else f'Plan: {len(c)} ładunki' if len(c)>1 else 'Plan: 1 ładunek' if c else 'Poszukaj detonatora' if not det else 'Brak planu'
        if s.duza_ and s.m.braki: t+='. '+M.DU.podpowiedz(s.m.braki,dv)
        if s.duza_ and M.DU.WYSPY[s.u['wyspa']][0]: t+='. '+M.DU.WYSPY[s.u['wyspa']][0]
        s.q.put(('plan',(s.m.kopia(),k,t,z_gry)))
    def przelicz(s): s.zad.put(('licz',None))
    def petla(s):
        try:
            while True:
                co,x=s.q.get_nowait()
                if co=='dym': s.powiadom(*x)
                elif co=='okno': s.pokaz_okno()
                elif co=='wylacz': s.koniec();return
                elif co=='ceny':
                    if x: s.powiadom('Ceny odświeżone','\ue73e',ZIELEN)
                    if s.rodzaj=='skan' and s.wynik and s.wynik.winfo_exists() and s.skan: s.skan=y=skrytka.przecen(s.skan,s.c);s.okienko('skan',lambda g,b:s.ok_skan(g,b,y))
                    if s.sek=='ceny': s.sek=None;s.idz('ceny',False)
                elif co=='zajete':
                    s.zajete=x
                    if x: s.powiadom('Klawisz zajęty: '+', '.join(x),'\ue7ba',ZLOTO,3500)
                elif co=='auto': s.powiadom('Zapisane' if x[1] else 'Nie udało się zmienić startu','\ue73e' if x[1] else '\ue7ba',ZIELEN if x[1] else CZERWIEN)
                elif co=='skan':
                    if not x['pol']: s.powiadom('Nie widzę tu przedmiotów. Otwórz skrytkę, Ritual albo War Spoils','\ue7ba',ZLOTO,2500)
                    else:
                        s.ost=None;s.skan=x;s.okienko('skan',lambda g,b:s.ok_skan(g,b,x));n=None if x['ritual'] or x.get('spoils') or not x['rzeczy'] else s.f.skan(x['rzeczy'])
                        if n: s.powiadom(f"Farma: stan {s.f.faza}, zakładek {n}",'\ue73e',ZIELEN);s.odsw_farma()
                elif co=='mapa':
                    n=s.f.mapa();m=int(s.f.czas()//60) if n else 0;s.powiadom(f'Mapa {n} z {farma.CEL}, {m} min' if n else 'Najpierw zacznij pomiar w sekcji Farma','\ue73e' if n else '\ue7ba',ZIELEN if n else ZLOTO,1700 if n else 3000);s.odsw_farma()
                elif co=='skan+':
                    if s.rodzaj=='skan' and s.wynik and s.wynik.winfo_exists(): s.skan=x;s.okienko('skan',lambda g,b:s.ok_skan(g,b,x))
                elif co=='wersja':
                    s.nowsza=x
                    if x: s.powiadom(f"Jest nowa wersja {x['wersja']}. Zobacz Ustawienia",'\ue896',ZIELEN,5000)
                    if s.sek=='ust': s.sek=None;s.idz('ust',False)
                elif co=='akt':
                    if x: s.powiadom(x,'\ue7ba',CZERWIEN,6000);s.sek=='ust' and (setattr(s,'sek',None),s.idz('ust',False))
                    else: aktualizacja.uruchom_ponownie();s.koniec();return
                elif co=='cena2':
                    # dopisz wynik z rynku; okienka juz zamknietego albo z innym przedmiotem nie ruszaj
                    s.u['historia']=[x if h.get('nr')==x['nr'] else h for h in s.u['historia']];s.zapisz()
                    if x.get('lup'): s.l.cena(x['nr'],x['cena']);s.odsw_lupy()
                    if s.rodzaj=='cena' and s.ost==x['nr'] and s.wynik and s.wynik.winfo_exists(): s.okienko('cena',lambda g,b:s.ok_cena(g,b,x))
                    if s.sek=='ceny': s.sek=None;s.idz('ceny',False)
                elif co=='cena':
                    if not x: s.powiadom('Najedź na przedmiot i skopiuj go (Ctrl+C)','\ue7ba',ZLOTO,2500);continue
                    s.u['historia']=[x]+[h for h in s.u['historia'] if h['tytul']!=x['tytul']][:29];s.zapisz()
                    if s.zbiera:
                        # stos w ekwipunku moze miec starsze sztuki, dlatego jedno sprawdzenie to jedna sztuka
                        if x.get('nr'): s.l.dodaj(x['tytul'],x['cena'],nr=x['nr'])
                        else: s.l.dodaj(x['tytul'],x['cena'])
                        s.powiadom('Dodano do łupów','\ue7b8',ZIELEN);s.odsw_lupy()
                    s.ost=x.get('nr');s.okienko('cena',lambda g,b:s.ok_cena(g,b,x))
                    if s.sek=='ceny': s.sek=None;s.idz('ceny',False)
                else:
                    s.im,s.kam,s.stan,gra=x
                    if gra or s.im is None: s.wid.clear();s.wido.clear()   # nowy widok z gry: pokaz calosc
                    s.rys_eksp()
                    if s.im is not None and getattr(s.im,'ciag',None) and not s.l.teraz['rzeczy']: s.l.z_planu(s.im.ob,s.u['duza'])   # po pierwszym lupie liczby juz sie nie zmieniaja
                    zyje=s.wynik and s.wynik.winfo_exists() and s.rodzaj=='eksp'
                    if s.im is not None and (s.kam or s.duza_) and (gra or zyje): s.okienko('eksp',s.ok_eksp)
                    elif s.im is None and zyje: s.wynik.zamknij()
        except queue.Empty: pass
        except Exception: open('blad.txt','a',encoding='utf8').write(traceback.format_exc()+'\n')
        s.after(40,s.petla)
def jedyny(czekaj=3000):
    """False, gdy Poemocnik juz dziala: wtedy tylko pokazuje jego okno. Chwile czeka, bo po aktualizacji stara kopia dopiero sie zamyka"""
    k=ctypes.WinDLL('kernel32');k.CreateMutexW.restype=ctypes.c_void_p;k.WaitForSingleObject.argtypes=[ctypes.c_void_p,wintypes.DWORD];jedyny.h=k.CreateMutexW(None,False,MUTEX)
    if not jedyny.h or k.WaitForSingleObject(jedyny.h,czekaj)!=0x102: return True
    h=win32gui.FindWindow('TkTopLevel','Poemocnik')
    if h: win32gui.ShowWindow(h,9 if win32gui.IsIconic(h) else 5);ctypes.windll.user32.SetForegroundWindow(h)
    return False
def slad(t):
    """krotki dziennik startow i zamkniec: start bez zamkniecia oznacza, ze program padl"""
    try:
        w=(open(SLAD,encoding='utf8').read().splitlines() if os.path.exists(SLAD) else [])[-60:]+[time.strftime('%Y-%m-%d %H:%M:%S ')+t];open(SLAD,'w',encoding='utf8').write('\n'.join(w)+'\n')
    except OSError: pass
if __name__=='__main__' and jedyny():
    import faulthandler
    os.makedirs('dane',exist_ok=True);awaria=open('dane/awaria.txt','a',encoding='utf8');faulthandler.enable(awaria)   # twarda awaria biblioteki tez zostawi slad
    slad('start '+aktualizacja.WERSJA)
    try: Okno().mainloop();slad('zamknięcie')
    except BaseException: open('blad.txt','a',encoding='utf8').write(traceback.format_exc()+'\n');slad('błąd, szczegóły w blad.txt');raise
