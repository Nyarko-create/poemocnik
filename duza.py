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
RODZAJE={'waluta+':('RewardChestCurrencyRare',22,.70),'losowa':('RewardChestGeneric',22,.62),'mapy':('RewardChestMaps',22,.62),'unikaty':('RewardChestUnique',22,.62),'bizuteria':('RewardChestTrinkets',22,.62),'runy':('RewardChestRunes',22,.78),'gemy':('RewardChestGems',22,.68),'fragmenty':('RewardChestFragment',22,.68),'esencje':('RewardChestEssence',22,.66),'ekspedycja':('RewardChestExpedition',22,.68),'bron':('RewardChestWeapons',22,.66),'zbroja':('RewardChestArmour',22,.66),'abyss':('RewardChestAbyss',22,.66),'breach':('RewardChestBreach',22,.66),'delirium':('RewardChestDelirium',22,.66),'ritual':('RewardChestRitual',22,.66),
 'kamien':('Expedition2RemnantActive',23,.62),'iks':('ExpeditionPOI',23,.62),'jaskinia':('ExpeditionCavernEntrance',26,.70),'boss':('ExpeditionBoss',24,.65),'relikt':('ExpeditionSpecialRemnant',24,.65),'deto':('ExpeditionDetonator',34,.60)}
_W={}
def _pod(a,k,x,y):
    t,m=_W[k];h=t.shape[0];p=np.pad(a,((40,40),(40,40),(0,0)));x0,y0=x+40-(h-1)//2,y+40-(h-1)//2;return p[y0:y0+h,x0:x0+h],t,m>0
def jasnosc(a,k,x,y): p,t,m=_pod(a,k,x,y);return float(p[m].mean()/t[m].mean()),float(p[m].mean(1).std())
TYP={'kamien':1.79,'iks':1.46,'losowa':1.69,'mapy':1.96}   # jasnosc ikon na ekranie, na ktorym dobrano progi
def ekran(a,q):
    """o ile ciemniejszy jest obraz od wzorcowego (gamma, HDR, monitor); pewne ikony sluza za miarke"""
    r=[jasnosc(a,k,x,y)[0]/TYP[k] for w,k,x,y in q if k in TYP and w>=.78];r=[v for v in r if .5<v<1.3]
    return float(np.clip(np.median(r),.55,1.15)) if len(r)>1 else 1.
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
    q.sort(reverse=True);o=[];e=ekran(a,q)
    for w,k,x,y in q:
        # korelacja nie widzi jasnosci: puste tlo ma niski kontrast, a swiecaca waluta jest o 40% jasniejsza od zwyklej
        r,st=jasnosc(a,k,x,y)
        if k=='waluta+': k='waluta+' if r>1.2*e else 'waluta';dobra=r>.8*e and st>35*min(1,e)
        else: dobra=r>1.15*(e if e<.9 else 1) and st>(65 if k=='jaskinia' else 32)*min(1,e)
        if not dobra: continue
        # dwa rodzaje w tym samym miejscu: wygrywa lepiej pasujacy; rozne ikony moga lezec blisko siebie
        if any(np.hypot(x-t[2],y-t[3])<9 for t in o): continue
        o.append((w,k,x,y))
    return [(k,(x-SR[0])/JED,(y-SR[1])/JED,w,max(abs(x-SR[0]),abs(y-SR[1]))/JED>BRZEG) for w,k,x,y in o]

# wyspa -> (podpowiedz, wartosc znaku X, premia X za kazdy pozniejszy ladunek, wartosc relikwii, ladunki); X na kazdej wyspie znaczy co innego
WYSPY={'inna':('',3,.4,0,None),
 'fallen':('Traf wszystkie Runic Henge (X), bo dopiero wtedy otwiera się duży kamień. Zostaw go na koniec',40,2.,300,20),
 'exhumed':('Traf wszystkie trzy X, a odkryjesz nowy obszar bez Logbooka. Sagi włącz przed ostatnim X',15,0.,0,None),
 'frigid':('Vaal Relic wzmacnia potwory do końca ciągu, omijaj. Bossy w lodzie dają dodatkowe łupy',3,.4,-2,None),
 'basin':('X to Oil Derrick: powiększa ten wybuch i wszystkie następne. Traf go wcześnie',5,1.5,0,None),
 'cay':('X to Sulphite Stalagmite: lepsze łupy z następnych potworów. Traf je wcześnie',5,1.,0,None),
 'lush':('X to totemy: więcej doświadczenia albo waluty z następnych potworów. Traf je wcześnie',5,1.,0,None),
 'prairie':('X to uwięzione duchy Azmeri. Traf je wcześnie',4,.6,0,None),
 'shoals':('X to małże z Pearlescent Amulet w środku',8,0.,0,None),
 'atoll':('Szukaj zakopanych Strongboxów, także w jaskini',3,.4,0,None),
 'gully':('Szukaj skrzyń Woodman\'s Locker. Potwory są tu silniejsze',3,.4,0,None),
 'craggy':('Więcej Rarity i dodatkowi Rogue Exiles',3,.4,0,None)}
NAZWY_WYSP=(('inna','Inna'),('fallen','Moor of Fallen Skies'),('exhumed','Exhumed Ruins'),('frigid','Frigid Bluffs'),('basin','Stagnant Basin'),('cay','Scorched Cay'),('lush','Lush Isle'),('prairie','Grazed Prairie'),('shoals','Bleached Shoals'),('atoll','Barren Atoll'),('gully','Sloughed Gully'),('craggy','Craggy Peninsula'))
NAZWY={'waluta+':'świecąca waluta','waluta':'waluta','losowa':'losowa skrzynia','mapy':'mapy','unikaty':'unikaty','bizuteria':'biżuteria','runy':'runy','gemy':'gemy','fragmenty':'fragmenty','esencje':'esencje','ekspedycja':'skrzynia ekspedycji','bron':'broń','zbroja':'zbroja','kamien':'kamień','iks':'bonus','jaskinia':'jaskinia','boss':'boss','relikt':'relikt'}
# wartosci w Ex. Zrodlo ma tylko swiecaca waluta (ok. 40% szansy na Divine, poradnik z 0.5.5); reszta to zalozenia (ZASADY-DUZA.md)
SZANSA=.4
WART={'waluta':17,'losowa':12,'unikaty':10,'bizuteria':8,'mapy':6,'runy':8,'gemy':8,'fragmenty':8,'esencje':8,'ekspedycja':10,'bron':2,'zbroja':2,'abyss':8,'breach':8,'delirium':8,'ritual':8,'iks':3,'relikt':0,'jaskinia':20,'boss':30}
KORONA={'opulent':3.,'power':0.,'wisdom':.3}   # Opulent zawsze warto podac dalej; Power bez Opulent tylko utrudnia walke
def wartosc_skrzyni(r,divine): return SZANSA*divine if r=='waluta+' else WART.get(r,5)
FALA=11.;TRUD=5.;BOON=500.   # Ex: od ilu za fale warto walczyc (dobrane do tabeli "fight or skip" z raidrelay.com), koszt fali w planie, wartosc stalego wzmocnienia
def prog_kamienia(fale): return FALA*fale
KROTSZE=True   # kamien przyjmuje tez przepisy krotsze niz liczba kolek (testy/test_krotsze.py)
def wycena(a,kor=None,dalej=True):
    """nagroda -> (oplacalna, wartosc w planie)"""
    v=a['cena'] or (BOON if a['boon'] else 25 if a['loteria'] else 0);d=v>=prog_kamienia(a['fale']) or dalej and kor=='opulent'
    return d,max(1,v-TRUD*a['fale']) if d else -2
def wybor(n,korona,dalej=True,zostalo_duzo=True):
    """ktora nagrode wziac: cena, minus grozna korona, plus korona warta podania dalej"""
    def w(a):
        k=a['runy'][korona] if korona is not None and korona<len(a['runy']) else None
        return (BOON if a.get('boon') else a['cena'] or 0)*(.65 if a['uwaga'] and dalej else 1)-TRUD*a.get('fale',0)+(8*KORONA.get(k,0) if zostalo_duzo and dalej else 0)
    q=[(w(a),-i) for i,a in enumerate(n) if not a['loteria']]
    return -max(q)[1] if q else 0
def ocena(divine,bonusy=True,wyspa='inna',dalej=True):
    """funkcja dla planu: cel -> (wartosc, grozny, premia za wczesne miejsce)"""
    _,xw,xp,rw,_=WYSPY[wyspa]
    def f(o):
        t=o['typ']
        if t=='kamien': w,g=o.get('war',(0,False));return w,g and dalej or wyspa=='fallen' and len(o.get('runy') or ())>7,KORONA.get(o.get('kor'),0.)*dalej
        if t=='skrzynia': return wartosc_skrzyni(o.get('rodzaj'),divine),False,0.
        if t in('iks','relikt') and not bonusy: return 0.,False,0.
        if t=='iks': return xw,False,xp
        if t=='relikt': return rw,wyspa=='fallen',0.
        return WART.get(t,0),False,0.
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
