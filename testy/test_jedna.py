"""X tylko chowa okno, 'Wylacz' konczy, a druga kopia nie startuje. Okna sa poza ekranem i maja wlasna nazwe blokady."""
import sys,os,time,ctypes,importlib.util,importlib.machinery,subprocess;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
os.environ['POEMOCNIK_UST']='testy/_ust9.json';os.environ['POEMOCNIK_LUPY']='testy/_lupy9.json';os.environ['POEMOCNIK_TEST']='1'
for f in('testy/_ust9.json','testy/_lupy9.json','testy/_slad.txt'):
    if os.path.exists(f): os.remove(f)
l=importlib.machinery.SourceFileLoader('pom','poemocnik.pyw');sp=importlib.util.spec_from_loader('pom',l);P=importlib.util.module_from_spec(sp);l.exec_module(P)
P.MUTEX='Poemocnik-test-kopia';P.SLAD='testy/_slad.txt';P.DOM['geo']='1040x760+-6000+0';P.Okno.klawisze=lambda s:None;P.Okno.ekran=lambda s:(-4000,0,2000);P.Okno.sprawdz_wersje=lambda s:None
if 'druga' in sys.argv: P.win32gui.FindWindow=lambda *a:0;print('START' if P.jedyny(300) else 'ODMOWA');sys.exit()
druga=lambda:subprocess.run([sys.executable,__file__,'druga'],capture_output=True,text=True,encoding='utf8').stdout.strip()
assert P.jedyny(300) and druga()=='ODMOWA'
w=P.Okno();S={}
def a(): w.schowaj();w.update();S['x']=w.state();S['dymek']=bool(w.dym and w.dym.winfo_exists())
def b(): w.zad.put(('cena',"Item Class: Stackable Currency\nRarity: Currency\nArmourer's Scrap\n--------\nStack Size: 6/20\n"))
def c(): S['okienko']=bool(w.wynik and w.wynik.winfo_exists() and w.wynik.winfo_viewable());S['po']=w.state();w.deiconify();w.idz('ust',False);w.update();S['ust']=w.state()
def d():
    g=[];st=[w]
    while st: q=st.pop();st+=q.winfo_children();isinstance(q,P.Guzik) and getattr(q,'cmd',None)==w.koniec and g.append(q)
    S['guzik']=len(g);g[0].cmd()
for t,f in((900,a),(1500,b),(4500,c),(5200,d)): w.after(t,f)
w.after(20000,w.destroy);w.mainloop();print(S)
assert S=={'x':'iconic','dymek':True,'okienko':True,'po':'iconic','ust':'normal','guzik':1},S
P.slad('start');P.slad('zamkniecie');assert len(open('testy/_slad.txt',encoding='utf8').read().splitlines())==2
print('jedna kopia OK')
