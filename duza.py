"""Model duzej ekspedycji (Grand Expedition): ikony z minimapy, wartosci celow i dobor nagrody. Zrodla: ZASADY-DUZA.md"""
import os
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve
K=os.path.dirname(os.path.abspath(__file__));IK={}
MP=380;SR=(192.,189.4);JED=1440/656   # wycinek minimapy przy wysokosci 1440, gracz w srodku, piksele na jednostke mapki
BRZEG=66.                             # dalsze ikony gra przykleja do krawedzi
def _wzor(n,bok):
    im=Image.open(os.path.join(K,'dane','duza',n+'.png')).convert('RGBA').resize((bok,bok),Image.LANCZOS);a=np.asarray(im,np.float32);m=(a[...,3]>150).astype(np.float32);return a[...,:3],m
def zgodnosc(a,t,m):
    """zamaskowana korelacja barwnego wzoru z obrazem, -1..1"""
    N=m.sum()*3;tm=(t*m[...,None]).sum()/N;z=(t-tm)*m[...,None];v=(z**2).sum();f=lambda x,k:fftconvolve(x,k[::-1,::-1],'same')
    s=sum(f(a[...,i],m) for i in range(3));q=sum(f(a[...,i]**2,m) for i in range(3));c=sum(f(a[...,i],z[...,i]) for i in range(3))
    return c/np.sqrt(np.maximum(q-s*s/N,N*30)*v)
def wycinek(im):
    im=im.convert('RGB')
    if im.height!=1440: im=im.resize((round(im.width*1440/im.height),1440),Image.LANCZOS)
    return im.crop((im.width-MP,0,im.width,MP))
# rodzaj -> (plik, wielkosc, prog); progi dobrane na widokach z 2026-12-28 (testy/test_ikony.py)
RODZAJE={'waluta+':('RewardChestCurrencyRare',22,.70),'losowa':('RewardChestGeneric',22,.62),'mapy':('RewardChestMaps',22,.62),'unikaty':('RewardChestUnique',22,.62),'bizuteria':('RewardChestTrinkets',22,.62),'runy':('RewardChestRunes',22,.78),'gemy':('RewardChestGems',22,.74),'fragmenty':('RewardChestFragment',22,.74),'esencje':('RewardChestEssence',22,.74),'ekspedycja':('RewardChestExpedition',22,.74),'bron':('RewardChestWeapons',22,.74),'zbroja':('RewardChestArmour',22,.74),'abyss':('RewardChestAbyss',22,.74),'breach':('RewardChestBreach',22,.74),'delirium':('RewardChestDelirium',22,.74),'ritual':('RewardChestRitual',22,.74),
 'kamien':('Expedition2RemnantActive',23,.62),'iks':('ExpeditionPOI',23,.62),'jaskinia':('ExpeditionCavernEntrance',26,.70),'boss':('ExpeditionBoss',24,.72),'relikt':('ExpeditionSpecialRemnant',24,.72),'deto':('ExpeditionDetonator',34,.60)}
_W={}
def _pod(a,k,x,y):
    t,m=_W[k];h=t.shape[0];p=np.pad(a,((40,40),(40,40),(0,0)));x0,y0=x+40-(h-1)//2,y+40-(h-1)//2;return p[y0:y0+h,x0:x0+h],t,m>0
def jasnosc(a,k,x,y): p,t,m=_pod(a,k,x,y);return float(p[m].mean()/t[m].mean()),float(p[m].mean(1).std())
def ikony(im):
    """[(rodzaj,u,v,wynik,przy_krawedzi)] w jednostkach mapki wzgledem gracza"""
    if not _W: _W.update({k:_wzor(n,b) for k,(n,b,_) in RODZAJE.items()})
    a=np.asarray(wycinek(im),np.float32);q=[]
    for k,(t,m) in _W.items():
        c=zgodnosc(a,t,m);p=RODZAJE[k][2]
        while True:
            y,x=np.unravel_index(c.argmax(),c.shape)
            if c[y,x]<p: break
            q.append((float(c[y,x]),k,int(x),int(y)));c[max(0,y-5):y+6,max(0,x-5):x+6]=-1
    q.sort(reverse=True);o=[]
    for w,k,x,y in q:
        # korelacja nie widzi jasnosci: puste tlo ma niski kontrast, a swiecaca waluta jest o 40% jasniejsza od zwyklej
        r,st=jasnosc(a,k,x,y)
        if k=='waluta+': k='waluta+' if r>1.2 else 'waluta';dobra=r>.8 and st>35
        else: dobra=r>1.15 and st>(65 if k=='jaskinia' else 35)
        if not dobra: continue
        # dwa rodzaje w tym samym miejscu: wygrywa lepiej pasujacy; rozne ikony moga lezec blisko siebie
        if any(np.hypot(x-t[2],y-t[3])<9 for t in o): continue
        o.append((w,k,x,y))
    return [(k,(x-SR[0])/JED,(y-SR[1])/JED,w,max(abs(x-SR[0]),abs(y-SR[1]))/JED>BRZEG) for w,k,x,y in o]

NAZWY={'waluta+':'świecąca waluta','waluta':'waluta','losowa':'losowa skrzynia','mapy':'mapy','unikaty':'unikaty','bizuteria':'biżuteria','runy':'runy','gemy':'gemy','fragmenty':'fragmenty','esencje':'esencje','ekspedycja':'skrzynia ekspedycji','bron':'broń','zbroja':'zbroja','kamien':'kamień','iks':'bonus','jaskinia':'jaskinia','boss':'boss','relikt':'relikt'}
# wartosci w Ex. Zrodlo ma tylko swiecaca waluta (ok. 40% szansy na Divine, poradnik z 0.5.5); reszta to zalozenia (ZASADY-DUZA.md)
SZANSA=.4
WART={'waluta':17,'losowa':12,'unikaty':10,'bizuteria':8,'mapy':6,'runy':8,'gemy':8,'fragmenty':8,'esencje':8,'ekspedycja':10,'bron':2,'zbroja':2,'abyss':8,'breach':8,'delirium':8,'ritual':8,'iks':3,'relikt':0,'jaskinia':20,'boss':30}
# co dokłada kazdy cel, gdy jest wczesnie w ciagu: Ex za kazdy ladunek, ktory po nim zostaje
WCZESNIE={'iks':.4}
KORONA={'opulent':3.,'power':0.,'wisdom':.3}   # Opulent zawsze warto podac dalej; Power bez Opulent tylko utrudnia walke
def wartosc_skrzyni(r,divine): return SZANSA*divine if r=='waluta+' else WART.get(r,5)
def prog_kamienia(sloty): return 4.+3.*max(0,sloty-3)   # kazda runa ponad trzecia to kolejna, mocniejsza fala
def wybor(n,korona,zostalo_duzo=True):
    """ktora nagrode wziac: cena, minus grozna korona, plus korona warta podania dalej"""
    def w(a):
        k=a['runy'][korona] if korona is not None else None
        return (a['cena'] or 0)*(.65 if a['uwaga'] else 1)+(8*KORONA.get(k,0) if zostalo_duzo else 0)
    q=[(w(a),-i) for i,a in enumerate(n) if not a['loteria']]
    return -max(q)[1] if q else 0
def ocena(divine,bonusy=True):
    """funkcja dla planu: cel -> (wartosc, grozny, premia za wczesne miejsce)"""
    def f(o):
        t=o['typ']
        if t=='kamien': w,g=o.get('war',(0,False));return w,g,KORONA.get(o.get('kor'),0.)
        if t=='skrzynia': return wartosc_skrzyni(o.get('rodzaj'),divine),False,0.
        if t in('iks','relikt') and not bonusy: return 0.,False,0.
        return WART.get(t,0),False,WCZESNIE.get(t,0.)
    return f
def braki(ik,ob,srodek):
    """ikony przyklejone do krawedzi minimapy, ktorych jeszcze nie ma na mapce -> {kierunek: {rodzaj: ile}}"""
    o={}
    for r,u,v,w,b in ik:
        if not b or r=='deto': continue
        t='skrzynia' if 'RewardChest' in RODZAJE.get(r,('RewardChest',))[0] else r;jest=False
        for q in ob:
            if q['typ']!=t: continue
            p=np.clip(q['p']-srodek,-69,69)
            if abs(p[0]-u)<6 and abs(p[1]-v)<6: jest=True;break
        if jest: continue
        k='lewo' if u<-BRZEG else 'prawo' if u>BRZEG else 'góra' if v<0 else 'dół';d=o.setdefault(k,{});d[r]=d.get(r,0)+1
    return o

_O={}
def obrazek(r,b):
    if (r,b) not in _O: _O[r,b]=Image.open(os.path.join(K,'dane','duza',('RewardChestCurrency' if r=='waluta' else RODZAJE[r][0])+'.png')).convert('RGBA').resize((b,b),Image.LANCZOS)
    return _O[r,b]
def podpowiedz(br,divine):
    """w ktore dwie strony najbardziej warto jeszcze pojsc"""
    w=lambda d:sum(n*(wartosc_skrzyni(r,divine) if 'RewardChest' in RODZAJE.get(r,('RewardChest',))[0] else 10 if r=='kamien' else WART.get(r,0)) for r,n in d.items())
    q=sorted(br.items(),key=lambda t:-w(t[1]))[:2];return 'Sprawdź jeszcze: '+', '.join(f"{k}{' (świecąca!)' if 'waluta+' in d else ''}" for k,d in q) if q else ''
