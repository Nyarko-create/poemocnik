"""Elementy interfejsu: wygladzone ksztalty rysowane w PIL, animacje, okna na wierzchu gry."""
import ctypes,os,time,tkinter as tk
from functools import lru_cache
from tkinter import font as tkf
from PIL import Image,ImageDraw,ImageTk
U=ctypes.windll.user32;K=os.path.dirname(os.path.abspath(__file__))
TLO,PAS,KARTA,KARTA2,LINIA='#15141b','#0f0e14','#1f1d28','#2a2736','#363246'
TEKST,SZARY,CIEMNY='#f4f0fa','#a39db4','#6f6980'
ZIELEN,CZERWIEN,ZLOTO='#7fe3a4','#ff8d80','#ffcf66'
AKCENTY={'Fiolet':'#a78bfa','Złoto':'#f2b84b','Morski':'#4fd1c5','Róż':'#f472b6','Niebieski':'#6aa8ff'}
class St: s=1.0;akcent=AKCENTY['Fiolet'];rodzina='Segoe UI';gruba='Segoe UI Semibold';ikony='Segoe MDL2 Assets';ruch=True
def start(root):
    f=set(tkf.families(root))
    if 'Segoe UI Variable Text' in f: St.rodzina='Segoe UI Variable Text'
    if 'Segoe UI Variable Text Semibold' in f: St.gruba='Segoe UI Variable Text Semibold'
    if 'Segoe Fluent Icons' in f: St.ikony='Segoe Fluent Icons'
def px(n): return max(1,round(n*St.s))
def cz(n,g=False): return (St.gruba if g else St.rodzina,-px(n))
def ik(n): return (St.ikony,-px(n))
def rgb(h): return tuple(int(h[i:i+2],16) for i in(1,3,5))
def mix(a,b,t): x,y=rgb(a),rgb(b);return '#%02x%02x%02x'%tuple(round(p+(q-p)*t) for p,q in zip(x,y))
@lru_cache(400)
def _ksz(w,h,r,kol,tlo,obw=None):
    z=4;im=Image.new('RGB',(w*z,h*z),tlo);d=ImageDraw.Draw(im)
    if obw: d.rounded_rectangle((0,0,w*z-1,h*z-1),r*z,fill=obw);d.rounded_rectangle((z,z,w*z-1-z,h*z-1-z),max(0,r-1)*z,fill=kol)
    else: d.rounded_rectangle((0,0,w*z-1,h*z-1),r*z,fill=kol)
    return im.resize((w,h),Image.LANCZOS)
def ksztalt(w,h,r,kol,tlo,obw=None): return ImageTk.PhotoImage(_ksz(max(1,w),max(1,h),r,kol,tlo,obw))
def anim(w,ms,krok,koniec=None):
    """plynne przejscie 0..1"""
    if not St.ruch: krok(1.);koniec and koniec();return
    t0=time.perf_counter()
    def f():
        if not w.winfo_exists(): return
        t=min(1,(time.perf_counter()-t0)*1000/ms);krok(1-(1-t)**3)
        if t<1: w.after(12,f)
        elif koniec: koniec()
    f()
def tekst(p,t,n=13,g=False,kol=TEKST,**k): return tk.Label(p,text=t,font=cz(n,g),fg=kol,bg=p['bg'],bd=0,padx=0,pady=0,**k)
def ikona(p,t,n=16,kol=TEKST): return tk.Label(p,text=t,font=ik(n),fg=kol,bg=p['bg'],bd=0,padx=0,pady=0)
class Karta(tk.Canvas):
    """zaokraglona karta; zawartosc trafia do .w"""
    def __init__(s,p,kol=KARTA,r=14,pad=14,obw=None):
        super().__init__(p,bg=p['bg'],highlightthickness=0,bd=0,height=10);s.kol,s.r,s.pad,s.obw=kol,px(r),px(pad),obw
        s.t=s.create_image(0,0,anchor='nw');s.w=tk.Frame(s,bg=kol);s.o=s.create_window(s.pad,s.pad,anchor='nw',window=s.w);s._roz=None
        s.w.bind('<Configure>',lambda e:s._dop());s.bind('<Configure>',lambda e:s._dop())
    def _dop(s):
        w,h=s.winfo_width(),s.w.winfo_reqheight()+2*s.pad
        if w<20: return
        if int(s['height'])!=h: s.configure(height=h)
        if (w,h,s.kol)!=s._roz: s._roz=(w,h,s.kol);s.im=ksztalt(w,h,s.r,s.kol,s.master['bg'],s.obw);s.itemconfig(s.t,image=s.im);s.itemconfig(s.o,width=w-2*s.pad)
class Guzik(tk.Canvas):
    def __init__(s,p,t='',ikon=None,cmd=None,glowny=False,n=13,wys=34,szer=None,dym=None):
        s.f=cz(n,True);w=(tkf.Font(font=s.f).measure(t) if t else 0)+(px(n+4) if ikon else 0)+(px(7) if t and ikon else 0)+px(26 if t else 18);w=px(szer) if szer else max(w,px(wys));h=px(wys)
        super().__init__(p,width=w,height=h,bg=p['bg'],highlightthickness=0,bd=0,cursor='hand2');s.a=St.akcent if glowny else KARTA2;s.b=mix(s.a,'#ffffff',.14);s.fg='#17141f' if glowny else TEKST;s.wh=(w,h);s.cmd=cmd;s.t=0
        s.i=s.create_image(0,0,anchor='nw');x=w/2
        if ikon and t:
            tw=tkf.Font(font=s.f).measure(t);c=px(n+4)+px(7)+tw;s.create_text((w-c)/2,h/2,text=ikon,font=ik(n+2),fill=s.fg,anchor='w');s.tx=s.create_text((w-c)/2+px(n+4)+px(7),h/2,text=t,font=s.f,fill=s.fg,anchor='w')
        else: s.tx=s.create_text(x,h/2,text=ikon or t,font=ik(n+2) if ikon else s.f,fill=s.fg)
        s._mal(0);s.bind('<Enter>',lambda e:s._do(1));s.bind('<Leave>',lambda e:s._do(0));s.bind('<ButtonRelease-1>',lambda e:s.cmd and s.cmd())
    def _mal(s,t): s.t=t;s.im=ksztalt(*s.wh,px(10),mix(s.a,s.b,round(t*6)/6),s['bg']);s.itemconfig(s.i,image=s.im)
    def _do(s,c): a=s.t;anim(s,110,lambda t:s._mal(a+(c-a)*t))
    def napis(s,t): s.itemconfig(s.tx,text=t)
class Mapka(tk.Canvas):
    """mapka do ogladania: kolko przybliza w miejscu kursora, przeciaganie przesuwa, przyciski w rogu.
    Rysuje sie od nowa przy kazdym widoku. pam = slownik z zapamietanym widokiem, klik(punkt,'l'|'p') = klikniecie bez przeciagania"""
    def __init__(s,p,m,zn,pam,w=10,h=10,klik=None):
        super().__init__(p,width=w,height=h,bg=TLO,highlightthickness=0,bd=0,cursor='fleur');s.m,s.zn,s.pam,s.kl=m,zn,pam,klik;s.o=s.create_image(0,0,anchor='nw');s.cz=None;s.wh=(0,0);s.od=None
        s.g=[Guzik(s,ikon=i,cmd=c,n=10,wys=28) for i,c in(('\ue710',lambda:s.zoom(1.5)),('\ue738',lambda:s.zoom(1/1.5)),('\ue9a6',s.calosc))]
        s.bind('<Configure>',lambda e:s.rozmiar(e.width,e.height));s.bind('<MouseWheel>',lambda e:s.zoom(1.25**(e.delta/120),e.x,e.y))
        s.bind('<Button-1>',s._l);s.bind('<B1-Motion>',s._c);s.bind('<ButtonRelease-1>',s._p);s.bind('<Button-3>',lambda e:s.kl and s.kl(s.punkt(e.x,e.y),'p'))
        if w>10: s.rozmiar(w,h)
    def rozmiar(s,w,h):
        if w<50 or h<50 or (w,h)==s.wh: return
        s.wh=(w,h)
        for i,g in enumerate(s.g): g.place(x=w-px(8),y=px(8+34*i),anchor='ne')
        s.rys()
    def rys(s):
        s.cz=None;w,h=s.wh;im=s.m.rysuj(w,h,zn=s.zn,wid=s.pam.get('wid'));s.xy=((w-im.width)//2,(h-im.height)//2);im.paste(TLO,(0,0),_rogi(im.width,im.height,px(14)));s.im=ImageTk.PhotoImage(im);s.itemconfig(s.o,image=s.im);s.coords(s.o,*s.xy)
    def odswiez(s):
        if s.cz is None: s.cz=s.after(8,s.rys)
    def punkt(s,x,y): l,g,k=s.m.uklad;return (x-s.xy[0])/k+l,(y-s.xy[1])/k+g
    def ustaw(s,x,y,k):
        """nie dalej niz calosc i nie poza mapke"""
        X,Y,K=s.m.calosc
        if k<=K*1.02: s.pam.pop('wid',None)
        else: a,b=s.wh[0]/2,s.wh[1]/2;s.pam['wid']=(min(X+a/K,max(X-a/K,x)),min(Y+b/K,max(Y-b/K,y)),min(k,max(45*St.s,K)))
        s.odswiez()
    def zoom(s,f,x=None,y=None):
        """miejsce pod kursorem zostaje pod kursorem"""
        w,h=s.wh;x,y=(w/2,h/2) if x is None else (x,y);W=s.pam.get('wid') or s.m.calosc;k=min(W[2]*f,max(45*St.s,s.m.calosc[2]));px_,py_=W[0]+(x-w/2)/W[2],W[1]+(y-h/2)/W[2];s.ustaw(px_-(x-w/2)/k,py_-(y-h/2)/k,k)
    def calosc(s): s.pam.pop('wid',None);s.odswiez()
    def _l(s,e): s.od=(e.x,e.y,s.pam.get('wid'),False)
    def _c(s,e):
        if not s.od: return
        x,y,W,r=s.od
        if not r and abs(e.x-x)+abs(e.y-y)<px(6): return
        s.od=(x,y,W,True)
        if W: s.ustaw(W[0]-(e.x-x)/W[2],W[1]-(e.y-y)/W[2],W[2])
    def _p(s,e):
        o,s.od=s.od,None
        if o and not o[3] and s.kl: s.kl(s.punkt(e.x,e.y),'l')
@lru_cache(4)
def _rogi(w,h,r): m=Image.new('L',(w*3,h*3),255);ImageDraw.Draw(m).rounded_rectangle((0,0,w*3-1,h*3-1),r*3,fill=0);return m.resize((w,h),Image.LANCZOS)
class Przelacznik(tk.Canvas):
    def __init__(s,p,v,cmd=None):
        s.W,s.H=px(44),px(24);super().__init__(p,width=s.W,height=s.H,bg=p['bg'],highlightthickness=0,bd=0,cursor='hand2');s.v=bool(v);s.cmd=cmd;s.i=s.create_image(0,0,anchor='nw');s._mal(float(s.v));s.bind('<ButtonRelease-1>',s._klik)
    def _mal(s,t):
        z=4;im=Image.new('RGB',(s.W*z,s.H*z),s['bg']);d=ImageDraw.Draw(im);d.rounded_rectangle((0,0,s.W*z-1,s.H*z-1),s.H*z/2,fill=mix(LINIA,St.akcent,t));m=s.H*z*.14;q=s.H*z-2*m;x=m+t*(s.W*z-s.H*z);d.ellipse((x,m,x+q,m+q),fill=mix('#c9c3d8','#ffffff',t));s.im=ImageTk.PhotoImage(im.resize((s.W,s.H),Image.LANCZOS));s.itemconfig(s.i,image=s.im)
    def _klik(s,e): s.v=not s.v;a,b=1-s.v,float(s.v);anim(s,170,lambda t:s._mal(a+(b-a)*t));s.cmd and s.cmd(s.v)
class Suwak(tk.Canvas):
    def __init__(s,p,v,od,do,cmd,szer=230):
        s.W,s.H=px(szer),px(26);super().__init__(p,width=s.W,height=s.H,bg=p['bg'],highlightthickness=0,bd=0,cursor='hand2');s.od,s.do,s.v,s.cmd=od,do,v,cmd;s.i=s.create_image(0,0,anchor='nw');s._mal();s.bind('<Button-1>',s._r);s.bind('<B1-Motion>',s._r)
    def _mal(s):
        z=4;w,h=s.W*z,s.H*z;t=(s.v-s.od)/(s.do-s.od);r=h*.32;x=r+t*(w-2*r);g=h*.10;im=Image.new('RGB',(w,h),s['bg']);d=ImageDraw.Draw(im);d.rounded_rectangle((0,h/2-g,w,h/2+g),g,fill=LINIA);d.rounded_rectangle((0,h/2-g,x,h/2+g),g,fill=St.akcent);d.ellipse((x-r,h/2-r,x+r,h/2+r),fill='#ffffff');s.im=ImageTk.PhotoImage(im.resize((s.W,s.H),Image.LANCZOS));s.itemconfig(s.i,image=s.im)
    def _r(s,e): r=s.H*.32;s.v=round(s.od+min(1,max(0,(e.x-r)/(s.W-2*r)))*(s.do-s.od));s._mal();s.cmd(s.v)
class Licznik(tk.Frame):
    def __init__(s,p,t,v,od,do,cmd,krok=1,kon=''):
        super().__init__(p,bg=p['bg']);s.v,s.od,s.do,s.cmd,s.krok,s.kon=v,od,do,cmd,krok,kon;tekst(s,t,12,kol=SZARY).pack(side='left',padx=(0,px(8)));Guzik(s,ikon='\ue738',cmd=lambda:s.zm(-1),n=9,wys=28).pack(side='left');s.l=tekst(s,f'{v}{kon}',15,True,width=4 if kon else 3);s.l.pack(side='left');Guzik(s,ikon='\ue710',cmd=lambda:s.zm(1),n=9,wys=28).pack(side='left')
    def zm(s,d): s.v=min(s.do,max(s.od,s.v+d*s.krok));s.l.config(text=f'{s.v}{s.kon}');s.cmd(s.v)
class Wybor(tk.Frame):
    """segmenty: jeden z kilku"""
    def __init__(s,p,op,v,cmd):
        super().__init__(p,bg=p['bg'])
        for o,n in op: Guzik(s,n,cmd=lambda o=o:cmd(o),glowny=o==v,n=12,wys=30).pack(side='left',padx=(0,px(6)))
class Kolory(tk.Canvas):
    def __init__(s,p,v,cmd):
        r=px(28);super().__init__(p,width=(r+px(8))*len(AKCENTY),height=r,bg=p['bg'],highlightthickness=0,bd=0,cursor='hand2');s.im=[]
        for i,(n,k) in enumerate(AKCENTY.items()):
            z=4;im=Image.new('RGB',(r*z,r*z),p['bg']);d=ImageDraw.Draw(im)
            if n==v: d.ellipse((0,0,r*z-1,r*z-1),fill='#ffffff');d.ellipse((8,8,r*z-9,r*z-9),fill=p['bg'])
            d.ellipse((18,18,r*z-19,r*z-19),fill=k);s.im.append(ImageTk.PhotoImage(im.resize((r,r),Image.LANCZOS)));t=s.create_image(i*(r+px(8)),0,anchor='nw',image=s.im[-1]);s.tag_bind(t,'<ButtonRelease-1>',lambda e,n=n:cmd(n))
_run={}
def runa(n,bok,tlo,korona=False,znana=True):
    """krazek z runa; zlota obwodka = korona, przygaszone = trzeba dolozyc"""
    k=(n,bok,tlo,korona,znana)
    if k not in _run:
        z=3;q=bok*z;im=Image.new('RGB',(q,q),tlo);d=ImageDraw.Draw(im);d.ellipse((0,0,q-1,q-1),fill=ZLOTO if korona else LINIA);m=z*2;d.ellipse((m,m,q-1-m,q-1-m),fill='#100f16')
        try: i=Image.open(os.path.join(K,'dane','runy',n+'.webp')).convert('RGBA').resize((int(q*.86),)*2,Image.LANCZOS);im.paste(i,((q-i.width)//2,)*2,i)
        except Exception: pass
        _run[k]=ImageTk.PhotoImage(im.resize((bok,bok),Image.LANCZOS))
    return _run[k]
def uchwyt(w): return U.GetAncestor(w.winfo_id(),2)
def ukryj_na_zrzucie(w):
    if not os.environ.get('POEMOCNIK_TEST'): U.SetWindowDisplayAffinity(uchwyt(w),0x11)   # nasze okna nie wchodza na zrzut gry
def ciemna_belka(w):
    h=uchwyt(w);D=ctypes.windll.dwmapi
    for a,v in((20,1),(35,rgb(PAS)[0]|rgb(PAS)[1]<<8|rgb(PAS)[2]<<16)): x=ctypes.c_int(v);D.DwmSetWindowAttribute(h,a,ctypes.byref(x),4)
class Dymek(tk.Toplevel):
    """male okno nad gra, nie zabiera jej fokusu"""
    def __init__(s,root,krycie=.96,poz=None,po_ruchu=None):
        super().__init__(root,bg=TLO);s.overrideredirect(True);s.attributes('-topmost',True,'-alpha',0.);s.kr=krycie;s.poz=poz;s.po=po_ruchu;s.geometry('+-9000+0');s.update_idletasks();h=uchwyt(s);U.SetWindowLongW(h,-20,U.GetWindowLongW(h,-20)|0x08000080);x=ctypes.c_int(2);ctypes.windll.dwmapi.DwmSetWindowAttribute(h,33,ctypes.byref(x),4);ukryj_na_zrzucie(s)
    def pokaz(s,x,y,ms=160): s.geometry(f'+{x}+{y}');anim(s,ms,lambda t:s.attributes('-alpha',s.kr*t))
    def zamknij(s,ms=160):
        if s.winfo_exists(): anim(s,ms,lambda t:s.attributes('-alpha',s.kr*(1-t)),s.destroy)
    def przesuwny(s,w):
        """przeciaganie za dowolne miejsce bez wlasnej akcji"""
        if not isinstance(w,(Guzik,Mapka)):
            w.bind('<Button-1>',s._l,add='+');w.bind('<B1-Motion>',s._c,add='+');w.bind('<ButtonRelease-1>',lambda e:s.po and s.po(s.winfo_x(),s.winfo_y()),add='+')
            for d in w.winfo_children(): s.przesuwny(d)
    def _l(s,e): s.d=(e.x_root-s.winfo_x(),e.y_root-s.winfo_y())
    def _c(s,e): s.geometry(f'+{e.x_root-s.d[0]}+{e.y_root-s.d[1]}')
