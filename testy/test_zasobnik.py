"""Ikona przy zegarze: menu, klikniecia, wylaczenie. Ikona pojawia sie na chwile, okno jest poza ekranem."""
import sys,os,ctypes,importlib.util,importlib.machinery;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
os.environ['POEMOCNIK_TEST']='1';os.environ['POEMOCNIK_UST']='testy/_ust10.json';os.environ['POEMOCNIK_LUPY']='testy/_lupy10.json'
import win32gui,win32con
l=importlib.machinery.SourceFileLoader('pom','poemocnik.pyw');sp=importlib.util.spec_from_loader('pom',l);P=importlib.util.module_from_spec(sp);l.exec_module(P);Z=P.zasobnik
P.DOM['geo']='1040x760+-6000+0';P.Okno.klawisze=lambda s:None;P.Okno.ekran=lambda s:(-4000,0,2000)
assert os.path.exists(Z.IKONA)
import tempfile;from PIL import Image
with tempfile.TemporaryDirectory() as t:   # swieza instalacja: w paczce nie ma .ico
    p=os.path.join(t,'x.ico');assert Z.zrob_ikone(ico=p) and (16,16) in Image.open(p).info['sizes'] and not Z.zrob_ikone(png='nie_ma.png',ico=os.path.join(t,'y.ico'))
w=P.Okno();w.tacka=t=Z.Zasobnik(w.q,'Poemocnik test');assert t.gotowe.wait(5) and t.h;h=t.h;S={}
class I(ctypes.Structure): _fields_=[('n',ctypes.c_uint32),('h',ctypes.c_void_p),('id',ctypes.c_uint32),('g',ctypes.c_byte*16)]
def jest():
    i=I();i.n=ctypes.sizeof(I);i.h=h;i.id=1;return ctypes.windll.shell32.Shell_NotifyIconGetRect(ctypes.byref(i),ctypes.byref(P.wintypes.RECT()))==0
n=t.menu();b=ctypes.create_unicode_buffer(64);M=[]
for k in range(win32gui.GetMenuItemCount(n)): ctypes.windll.user32.GetMenuStringW(ctypes.c_void_p(n),k,b,64,0x400);M.append(b.value)
win32gui.DestroyMenu(n)
def a(): S['ikona']=jest();w.schowaj();w.update();S['schowane']=w.state();win32gui.PostMessage(h,Z.ZNAK,0,win32con.WM_LBUTTONUP)
def c(): S['po kliknieciu']=w.state();win32gui.SendMessage(h,t.nowy,0,0);S['po restarcie paska']=jest();win32gui.PostMessage(h,win32con.WM_COMMAND,Z.WYLACZ,0)
def e(): S['nie zamknelo sie']=True;w.destroy()
w.after(700,a);w.after(1800,c);w.after(9000,e);w.mainloop();S['ikona po wylaczeniu']=jest();print(M,S)
assert M==['Pokaż okno','','Wyłącz Poemocnika'] and S=={'ikona':True,'schowane':'iconic','po kliknieciu':'normal','po restarcie paska':True,'ikona po wylaczeniu':False}
print('zasobnik OK')
