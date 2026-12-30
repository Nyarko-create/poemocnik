"""Mapka: przyblizanie w miejscu kursora, przesuwanie, klikniecie, granice i czas rysowania"""
import sys,time,glob,os;sys.path[:0]=['.'];import tkinter as tk,numpy as np,mapa as M,ui;from PIL import Image
from types import SimpleNamespace as N
OUT=os.environ.get('MAPKA_OUT')
def zbuduj(pl,duza):
    m=M.Mapa()
    for f in pl: m.widok(Image.open(f).convert('RGB'),trzymaj=duza)
    for i,o in enumerate(o for o in m.ob if o['typ']=='kamien'): o.update(litera='ABCDEFGHIJKLMNOPQRSTUVWXYZ'[i%26],opis='12 Ex',dobry=True,kolor=(40,150,90))
    m.plan(lambda o:(8,False),15 if duza else 5,ocena=M.DU.ocena(350,True) if duza else None);return m.kopia()
r=tk.Tk();r.withdraw();ui.start(r)
for n,pl,du in(('zwykla',[f'testy/zywe/{k}.png' for k in('1798460332','1798460297','1798460270','1798460350','1798460375')],False),('duza',sorted(glob.glob('testy/zywe/duza/*.jpg')),True)):
    m=zbuduj(pl,du);assert m.ciag;kl=[];pam={};w=ui.Mapka(r,m,.72,pam,900,640,klik=lambda p,k:kl.append((p,k)));cal=w.im
    if OUT: m.rysuj(900,640,zn=.72).save(f'{OUT}/{n}_0.png');m.kopia().rysuj(372,420 if du else 320,zn=.5 if du else .6).save(f'{OUT}/{n}_okienko.png')
    a=w.punkt(600,200);w.zoom(3,600,200);w.rys();b=w.punkt(600,200);assert np.hypot(a[0]-b[0],a[1]-b[1])<.6,(a,b)
    if OUT: q=m.ciag[len(m.ciag)//2];w.ustaw(q[0],q[1],m.calosc[2]*3);w.rys();m.rysuj(900,640,zn=.72,wid=pam['wid']).save(f'{OUT}/{n}_3.png')
    # przeciaganie niesie mapke za kursorem i nie jest kliknieciem
    a=w.punkt(300,300);w._l(N(x=300,y=300));w._c(N(x=340,y=320));w.rys();w._p(N(x=340,y=320));b=w.punkt(340,320);assert not kl and np.hypot(a[0]-b[0],a[1]-b[1])<.6
    w._l(N(x=300,y=300));w._c(N(x=302,y=300));w._p(N(x=302,y=300));assert len(kl)==1 and kl[0][1]=='l'
    w.ustaw(9999,9999,pam['wid'][2]);assert pam['wid'][0]<=m.calosc[0]+450/m.calosc[2]+.01   # nie ucieka poza mapke
    t=time.time()
    for i in range(10): w.zoom(1.05);w.rys()
    t=(time.time()-t)/10;print(n,'znakow',len(m.ob),'ladunkow',len(m.ciag),f'jedna klatka {t*1000:.0f} ms',flush=True);assert t<.15
    for i in range(20): w.zoom(.5);
    assert 'wid' not in pam;w.rys();w.destroy()
r.destroy();print('mapka OK')
