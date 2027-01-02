"""War Spoils: gra daje kilka rzeczy i pozwala wziac tylko czesc z nich. Jeden zrzut -> co wziac wedlug cen z gieldy.
Obrazki, ilosci i stopnie czyta skrytka.py; tutaj jest tylko szukanie okna, odczyt "Take 2 items" i kolejnosc."""
import os
import numpy as np
from PIL import Image
import skrytka as S
from silnik import ncc
WZ=os.path.join(S.K,'dane','spoils.npz');KOL,WIE,POLE=8,5,70.1
_W=None
def _wzory():
    global _W
    if _W is None: d=np.load(WZ);_W={k:d[k].astype(np.float32) for k in d.files}
    return _W
def okno(n):
    """lewy gorny rog siatki 8x5 albo None; szuka tytulu "War Spoils" na calym ekranie"""
    t=_wzory()['tytul'];c=ncc(np.asarray(n.resize((n.width//2,n.height//2),Image.LANCZOS),np.float32).mean(2),t);y,x=np.unravel_index(c.argmax(),c.shape)
    return (int(2*(x-t.shape[1]//2)-211),int(2*(y-t.shape[0]//2)+54)) if c[y,x]>.7 else None
def ile_wziac(n,x,y):
    """liczba z napisu "Take 2 items" pod siatka; None, gdy to nie jest pewna jedynka ani dwojka (wzorow innych cyfr jeszcze nie mamy)"""
    w=_wzory();g=np.asarray(n.crop((x+130,y+360,x+430,y+430)),np.float32).mean(2);c=ncc(g,w['take'],w['take_m']);j,i=np.unravel_index(c.argmax(),c.shape)
    if c[j,i]<.7: return None
    o=[]
    for k in 1,2:
        t=w[f'c{k}'];h,b=t.shape;y0,x0=j+int(w['odstep'][1])-h//2,i+int(w['odstep'][0])-b//2;q=g[max(y0-3,0):y0+h+3,max(x0-3,0):x0+b+3]
        if q.shape[0]>=h and q.shape[1]>=b: o.append((float(ncc(q,t,w[f'c{k}_m'])[h//2:q.shape[0]-h//2,b//2:q.shape[1]-b//2].max()),k))
    return max(o)[1] if o and max(o)[0]>.8 else None
def _reszta(a,P,x0,y0):
    """pola z czyms, czego nie widac po granatowym tle, np. sprzet na czerwonym; puste pola sa szare"""
    s=a.max(2).astype(int)-a.min(2);z=np.zeros(s.shape,bool);o=[]
    for x,y,w,h in P: z[y:y+h,x:x+w]=True
    for j in range(WIE):
        for i in range(KOL):
            x,y=round(x0+i*POLE),round(y0+j*POLE);k=np.s_[y+6:y+64,x+6:x+64]
            if z[k].mean()<.5 and s[k].mean()>30: o.append((x,y,69,69))
    return o
def _co(a,p):
    """-> (nazwa albo None, wynik, przewaga) jednego pola"""
    q,w,_,r=S.przedmiot(a,*p);return S.nazwa(q,S.poziom(a,*p)) if w>=.75 else None,w,r
def _rozdziel(a,P,x0,y0):
    """w malej rozdzielczosci sasiednie pola potrafia sie zlac; duze pole dzielimy po siatce, gdy w kazdej czesci jest znana rzecz (sprzet zostaje caly)"""
    o=[]
    for p in P:
        x,y,w,h=p;C=[(round(x0+(round((x-x0)/POLE)+i)*POLE),round(y0+(round((y-y0)/POLE)+j)*POLE),69,69) for j in range(round(h/POLE)) for i in range(round(w/POLE))]
        o+=C if len(C)>1 and all(_co(a,q)[0] for q in C) else [p]
    return o
def skanuj(im,ceny):
    """-> to samo co skrytka.skanuj, z dodatkowym spoils=True i wziac=liczba albo None; None, gdy nie ma okna War Spoils.
    Te same rzeczy z dwoch pol zostaja osobno, bo kazde pole to jeden wybor."""
    n=S.norm(im);R=okno(n)
    if not R: return None
    x0=y0=10;c=n.crop((R[0]-x0,R[1]-y0,R[0]+575,R[1]+365));a=np.asarray(c);P=_rozdziel(a,S.pola(a),x0,y0);o=[];z=[]
    for p in P:
        m=None
        if max(p[2:])<80: m,w,r=_co(a,p)
        if m is None: z.append(p);continue
        g=min((v for k in m.split(' albo ') if (v:=ceny['gielda'].get(k))),default=None);i=S.liczba(a,*p) or 1
        o.append(dict(nazwa=m,ile=i,cena=g[0] if g else None,razem=g[0]*i if g else 0,obrot=g[1] if g else 0,x=p[0],y=p[1],kol=round((p[0]-x0)/POLE)+1,wiersz=round((p[1]-y0)/POLE)+1,mini=c.crop((p[0],p[1],p[0]+69,p[1]+69)),pewnosc=round(w,2),przewaga=round(r,3)))
    z=S._zlacz(z+_reszta(a,P,x0,y0));o.sort(key=lambda q:-q['razem'])
    return dict(ritual=False,spoils=True,wziac=ile_wziac(n,*R),obraz=c,rzeczy=o,nieznane=z,pol=len(o)+len(z),suma=sum(q['razem'] for q in o),miniatury=[c.crop((x,y,x+w,y+h)) for x,y,w,h in z[:8]])
