"""Skaner skrytki: jeden zrzut otwartej zakladki -> co w niej lezy, ile tego jest i ile jest warte.
Bez AI: pola po granatowym tle, przedmioty przez porownanie z obrazkami z poe.ninja (ikonki.py), liczby ze wzorow cyfr."""
import os,re
import numpy as np
from PIL import Image
from scipy.ndimage import label,find_objects,binary_opening,binary_dilation
import ikonki
from silnik import ncc
K=os.path.dirname(os.path.abspath(__file__));WZ=os.path.join(K,'dane','cyfry.npz')
WYS=1440;BOK=70     # wielkosci sa dla ekranu o wysokosci 1440
def norm(im): im=im.convert('RGB');return im if im.height==WYS else im.resize((round(im.width*WYS/im.height),WYS),Image.LANCZOS)
def pola(a):
    """[(x,y,w,h)] pol z przedmiotem: gra daje im granatowe tlo, puste sa ciemne albo zlotawe"""
    r,g,b=(a[...,i].astype(int) for i in range(3));m=binary_opening((b-r>18)&(r<48)&(abs(r-g)<10)&(b<90),np.ones((2,2)));L,_=label(m);o=[]
    for s in find_objects(L):
        h,w=s[0].stop-s[0].start,s[1].stop-s[1].start
        k=lambda v:any(-8<=v-70*i<=6 for i in(1,2,3,4))   # sprzet zajmuje kilka pol; srodkowe pole zakladki z walutami ma 108x216
        if k(h) and k(w) or 100<=w<=116 and 200<=h<=230: o.append((s[1].start,s[0].start,w,h))
    # blask runy potrafi zakryc tlo: na przecieciach znanych kolumn i wierszy wystarcza trzy granatowe rogi
    zaj=np.zeros(m.shape,bool)
    for x,y,w,h in o: zaj[y+4:y+h-4,x+4:x+w-4]=True
    K_=sorted({(x,w) for x,y,w,h in o if w<80});W_=sorted({(y,h) for x,y,w,h in o if h<80});c=np.pad(m.astype(np.int32).cumsum(0).cumsum(1),((1,0),(1,0)));su=lambda x,y,w,h:c[y+h,x+w]-c[y,x+w]-c[y+h,x]+c[y,x]
    X=[];Y=[]
    for T,Q in((X,K_),(Y,W_)):
        for p,d in Q:
            if not T or p-T[-1][0]>4: T.append((p,d))
        for p,d in list(T):   # dziura w siatce o staly krok
            T+=[(p+k*70,d) for k in(-1,1) if any(abs(p+k*140-q)<4 for q,_ in T) and not any(abs(p+k*70-q)<8 for q,_ in T)]
    for x,w in X:
        for y,h in Y:
            if x<0 or y<0 or x+w>=m.shape[1] or y+h>=m.shape[0] or zaj[y:y+h,x:x+w].any(): continue
            if sum(su(x+i,y+j,9,9)>45 for i in(3,w-12) for j in(3,h-12))>=3: o.append((x,y,w,h));zaj[y+4:y+h-4,x+4:x+w-4]=True
    return sorted(o,key=lambda q:(q[1]//20,q[0]))
# ---------- obrazki
_B=None;ROZM=70     # szerokosc obrazka 108 px w grze
def _baza():
    """obrazki zlozone na tle pola; kazdy plik raz, a nazwy z tym samym obrazkiem razem"""
    global _B
    if _B is None:
        n={}
        for a,f,t in ikonki.pobierz(): n.setdefault(f,[]).append(a)
        T=[];M=[];N=[]
        for f,a in n.items():
            i=Image.open(os.path.join(ikonki.KAT,f)).convert('RGBA')
            if max(i.size)>120: continue
            q=np.asarray(i.resize((ROZM,ROZM),Image.LANCZOS),np.float32);al=q[...,3:]/255;T.append(q[...,:3]*al+np.array([10,10,48],np.float32)*(1-al));M.append(al[...,0]>.5);N.append(a)
        _B=(np.array(T),np.array(M),N)
    return _B
_KS={}
def _ksztalt(f):
    if f not in _KS: i=Image.open(os.path.join(ikonki.KAT,f)).convert('RGBA');_KS[f]=(i,i.getchannel('A').point(lambda v:255*(v>60)).getbbox())
    return _KS[f]
def duze_pole(a,x,y,w,h):
    """srodkowe pole zakladki z walutami: przedmiot 1x1 lezy na srodku, pomniejszony i bez liczby -> (nazwy, wynik) albo None"""
    c=a[y+h//2-56:y+h//2+56,x:x+w].astype(np.float32);r,g,b=c[...,0],c[...,1],c[...,2];v=~((b-r>18)&(r<48)&(abs(r-g)<10));v[:,:7]=v[:,-7:]=False;v=binary_opening(v,np.ones((3,3)));yy,xx=np.nonzero(v)
    if len(yy)<200: return None
    H,W=yy.max()-yy.min()+1,xx.max()-xx.min()+1;y0,x0=yy.min(),xx.min()
    def proba(i,bb,D,R,co):
        o=-1.
        for dw in D:
            z=np.asarray(i.crop(bb).resize((W+dw,round((W+dw)*(bb[3]-bb[1])/(bb[2]-bb[0]))),Image.LANCZOS),np.float32)[::co,::co];al=z[...,3:]/255;k,l=round((W+dw)*(bb[3]-bb[1])/(bb[2]-bb[0])),W+dw
            P=[c[y0+dy:y0+dy+k:co,x0+dx:x0+dx+l:co] for dy in R for dx in R if y0+dy>=0 and x0+dx>=0 and y0+dy+k<=c.shape[0] and x0+dx+l<=c.shape[1]]
            if P: o=max(o,float(_Wzory((z[...,:3]*al+np.array([10,10,48],np.float32)*(1-al))[None],(al[...,0]>.3)[None])(np.stack(P)).max()))
        return o
    n={}
    for q,f,_ in ikonki.pobierz(): n.setdefault(f,[]).append(q)
    K1=[]
    for f,q in n.items():
        i,bb=_ksztalt(f)
        if bb and abs((bb[2]-bb[0])/(bb[3]-bb[1])*H/W-1)<=.15: K1.append((proba(i,bb,(0,4),(-3,-1,1),3),f,q))
    o=[(proba(*_ksztalt(f),(0,2,4),range(-4,3),1),q) for _,f,q in sorted(K1,key=lambda r:-r[0])[:12]]
    if not o: return None
    b=max(o,key=lambda r:r[0]);return (b[1],b[0]) if b[0]>.7 else None
def _zakryte():
    m=np.ones((ROZM,ROZM),bool);m[:22,:46]=False;m[48:,30:]=False;return m   # liczba i poziom
def _zgod(P,T,M):
    """zamaskowana korelacja: P (h,w,3), T (n,h,w,3), M (n,h,w)"""
    m=M[...,None].astype(np.float32);n=m.sum((1,2,3))*3+1e-6;p=P[None]*m;t=T*m;sp,st=p.sum((1,2,3)),t.sum((1,2,3))
    c=(p*t).sum((1,2,3))-sp*st/n;vp=(p*p).sum((1,2,3))-sp*sp/n;vt=(t*t).sum((1,2,3))-st*st/n;return c/np.sqrt(np.maximum(vp,n*60)*np.maximum(vt,1))
class _Wzory:
    """to samo co _zgod, ale wiele wycinkow naraz przez mnozenie macierzy"""
    def __init__(s,T,M):
        m=M.reshape(len(M),-1).astype(np.float32);t=T.reshape(len(T),-1,3);s.m=m;s.n=m.sum(1)*3+1e-6;t=(t-((t*m[...,None]).sum((1,2))/s.n)[:,None,None])*m[...,None];s.t=t.reshape(len(T),-1);s.v=(s.t*s.t).sum(1)
    def __call__(s,P):   # P (k,h,w,3) -> (wzory,k)
        p=P.reshape(len(P),-1,3);sp=s.m@p.sum(2).T;vp=s.m@(p*p).sum(2).T-sp*sp/s.n[:,None];return s.t@p.reshape(len(P),-1).T/np.sqrt(np.maximum(vp,s.n[:,None]*60)*np.maximum(s.v,1)[:,None])
_G=None
def przedmiot(a,x,y,w,h):
    """-> (nazwy z tym obrazkiem, wynik, nazwy drugiego, przewaga)"""
    global _G
    T,M,N=_baza();z=_zakryte();cx,cy=x+(w-ROZM)//2,y+(h-ROZM)//2;p=np.pad(a[max(cy-8,0):cy+ROZM+8,max(cx-8,0):cx+ROZM+8].astype(np.float32),((max(8-cy,0),max(cy+ROZM+8-a.shape[0],0)),(max(8-cx,0),max(cx+ROZM+8-a.shape[1],0)),(0,0)),mode='edge');wy=lambda dx,dy:p[dy+8:dy+8+ROZM,dx+8:dx+8+ROZM]
    k=slice(1,None,3)
    if _G is None: _G=_Wzory(T[:,k,k],(M&z)[:,k,k])
    s=_G(np.stack([wy(*d)[k,k] for d in((i,j) for i in(-2,0,2) for j in(-2,0,2))])).max(1);j=np.argsort(-s)[:32]
    s=_Wzory(T[j],(M&z)[j])(np.stack([wy(dx,dy) for dx in range(-3,4) for dy in range(-3,4)])).max(1)
    o=np.argsort(-s);return N[j[o[0]]],float(s[o[0]]),N[j[o[1]]],float(s[o[0]]-s[o[1]])   # nazwy, wynik, drugie nazwy, przewaga
def _iskry(p,m):
    """sredni kolor nasyconych punktow obrazka, bez szarego poroza i granatowego tla -> kat barwy albo None"""
    p=p.reshape(-1,3)[m.reshape(-1)].astype(np.float32);g=p.max(1);s=g-p.min(1);w=s*(g>70)*(s>45)
    if (w>0).sum()<25: return None
    r,g,b=(p*w[:,None]).sum(0)/w.sum();return float(np.degrees(np.arctan2(1.732*(g-b),2*r-g-b)))
def _kat(a,b): return abs((a-b+180)%360-180)
def omen(a,x,y,w,h,q,d):
    """Omen z pewnoscia tuz pod progiem: kilka ma ten sam ksztalt, a rozni je tylko kolor iskier (Resurgence ok. 6 Ex, Sinistral Erasure ok. 2750 Ex)"""
    T,M,N=_baza();m=_zakryte();i,j=(next(k for k,n in enumerate(N) if n==v) for v in(q,d));cx,cy=x+(w-ROZM)//2,y+(h-ROZM)//2;p=a[cy:cy+ROZM,cx:cx+ROZM]
    if p.shape[:2]!=(ROZM,ROZM): return False
    k,b,c=_iskry(p,M[i]&m),_iskry(T[i],M[i]&m),_iskry(T[j],M[j]&m);return None not in(k,b,c) and _kat(k,b)<30 and _kat(k,c)>45
# ---------- liczby (lewy gorny rog) i poziomy rzymskie (prawy dolny rog)
def _jasne(a): return np.clip((a.min(2).astype(np.float32)-130)/90,0,1)
_C=None
def _cyfry():
    global _C
    if _C is None: d=np.load(WZ);_C={k[1:]:d[k] for k in d.files}
    return _C
def _pas(g,t,x,y):
    h,w=t.shape
    if x<0 or y<0 or y+h>g.shape[0] or x+w>g.shape[1]: return -1.
    p=g[y:y+h,x:x+w];a=t-t.mean();b=p-p.mean();return float((a*b).sum()/np.sqrt(max((a*a).sum(),1e-6)*max((b*b).sum(),2.5)))
def _czytaj(g,zn,x0,y0,ile,prog,luz=2,dy0=1,dalej=5):
    """kolejne znaki od lewej; wzor ma 1 px ciemnej obwodki z kazdej strony, a odstepy miedzy znakami sa rozne"""
    st=[(0.,'',x0,y0)]
    for i in range(ile):
        n=[]
        for s,t,x,y in st:
            if len(t)!=i: continue
            for c,q in zn.items():
                if i==0 and c=='0': continue
                v,dx,dy=max(((_pas(g,q,x+dx,y+dy),dx,dy) for dx in (range(-luz,luz+1) if i==0 else range(-2,dalej)) for dy in (range(-dy0,dy0+1) if i==0 else (0,))),key=lambda r:r[0])
                if v>prog: n.append((s+v-prog,t+c,x+dx+q.shape[1]-2,y+dy))
        st+=sorted(n,reverse=True)[:12]
    return max(st)
def liczba(a,x,y,w,h):
    g=_jasne(a[y:y+24,x:x+50]);s=_czytaj(g,{k:v for k,v in _cyfry().items() if k.isdigit()},6,1,4,.54);return int(s[1]) if s[1] else None
RZYM={r:i for i,r in enumerate('I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX'.split(),1)}
def poziom(a,x,y,w,h):
    """napis przylega do prawej krawedzi, wiec czytamy go od konca, na lustrzanym obrazie"""
    g=_jasne(a[y+h-24:y+h,x:x+w])[:,::-1];s=_czytaj(g,{k:_cyfry()[k][:,::-1] for k in 'IVX'},7,3,5,.73,luz=4,dy0=3);r=s[1][::-1];return r if r in RZYM else None
# ---------- wynik
# runy, ktorych nie da sie odroznic po obrazku: (do czego, co daje); zrodlo poe2db
BLIZNIAKI={'Ancient Rune of Blades':('Miecz','20% mniejsza kara do szybkości ruchu w gotowości'),
 'Ancient Rune of Dueling':('Puklerz','30% silniejszy efekt parowania'),
 'Ancient Rune of Mechanism':('Pułapka','15% szans, że pułapka uzbroi się ponownie'),
 'Ancient Rune of the Titan':('Buława dwuręczna','10% szans na wstrząs wtórny po Slamie'),
 'Ancient Rune of Splinters':('Łuk','+50% szans na dodatkowy pocisk'),
 'Ancient Rune of Extraction':('Sztylet','30% szans na wyciągnięcie dodatkowego Impale')}
def przecen(r,ceny):
    """nowe ceny w juz odczytanym oknie, bez nowego zrzutu"""
    o=[]
    for q in r['rzeczy']:
        q=dict(q);g=min((x for n in q['nazwa'].split(' albo ') if (x:=ceny['gielda'].get(n))),default=None)
        if g: q.update(cena=g[0],razem=g[0]*q['ile'],obrot=g[1]);q.pop('od',None)
        if q.get('warianty'): q['warianty']=warianty(q['nazwa'],q['ile'],ceny)
        o.append(q)
    return dict(r,rzeczy=sorted(o,key=lambda q:-q['razem']),suma=sum(q['razem'] for q in o))
def warianty(nazwa,ile,ceny):
    """"A albo B" -> [dict(nazwa,cena,razem,obrot,do,daje)] od najdrozszej; dla zwyklej rzeczy []"""
    o=[]
    for n in nazwa.split(' albo ') if ' albo ' in nazwa else []:
        g=ceny['gielda'].get(n) or (None,0);d=BLIZNIAKI.get(n,('',''));o.append(dict(nazwa=n,cena=g[0],razem=(g[0] or 0)*ile,obrot=g[1],do=d[0],daje=d[1]))
    return sorted(o,key=lambda q:-q['razem'])
STOPNIE={None:'',"I":'','II':'Greater ','III':'Perfect '}
def nazwa(n,r):
    """jeden obrazek, kilka nazw: rozstrzyga poziom z rogu pola -> nazwa albo None"""
    if len(n)==1: return n[0]
    if 'Level' in n[0]: k=[x for x in n if r and x.endswith(f'(Level {RZYM[r]})')];return k[0] if k else None
    b=min(n,key=len);k=STOPNIE.get(r,'?')+b
    if not all(x.endswith(b) for x in n): return ' albo '.join(sorted(n)) if len(n)==2 else None   # dwie rozne runy z tym samym obrazkiem
    return k if k in n else None
def okno_ritual(n):
    """lewy gorny rog siatki nagrod Ritual (12x10 pol) albo None; szuka tytulu "Favours" albo starszego napisu "Tribute Remaining" na calym ekranie"""
    d=np.load(os.path.join(K,'dane','ritual.npz'));g=np.asarray(n.resize((n.width//2,n.height//2),Image.LANCZOS),np.float32).mean(2)
    for k,dx,dy,prog in(('favours',-419,154,.7),('napis',-281,71,.7)):
        t=d[k].astype(np.float32);c=ncc(g,t);y,x=np.unravel_index(c.argmax(),c.shape)
        if c[y,x]>prog: return int(2*(x-(0 if k=='favours' else t.shape[1]//2))+dx),int(2*(y-(0 if k=='favours' else t.shape[0]//2))+dy)
    return None
def pola_ritual(a):
    """siatka 12x10 stoi zawsze tak samo; granatowe pola to rzeczy, ktorych postac moze uzyc, w tym cala waluta"""
    r,g,b=(a[...,i].astype(int) for i in range(3));m=(b-r>18)&(r<48)&(abs(r-g)<10)&(b<90);o=[]
    for j in range(10):
        for i in range(12):
            x,y=round(4+70.2*i),round(4+70.1*j)
            if m[y:y+69,x:x+69].mean()>.08: o.append((x,y,69,69))
    return o
def _zlacz(z):
    """sprzet zajmuje kilka pol: stykajace sie nieznane pola to jedna rzecz"""
    o=[]
    for x,y,w,h in z:
        q=[a for a in o if x<=a[2]+4 and x+w>=a[0]-4 and y<=a[3]+4 and y+h>=a[1]-4];n=[min([x]+[a[0] for a in q]),min([y]+[a[1] for a in q]),max([x+w]+[a[2] for a in q]),max([y+h]+[a[3] for a in q])]
        o=[a for a in o if a not in q]+[n]
    return [(a,b,c-a,d-b) for a,b,c,d in o]
def skanuj(im,ceny,prawa=890):
    """-> dict(rzeczy=[dict(nazwa,ile,cena,razem,x,y,obrot)], nieznane=[(x,y,w,h)], suma) dla lewego okna gry"""
    n=norm(im);R=okno_ritual(n);n=n.crop((R[0]-4,R[1]-4,R[0]+846,R[1]+706) if R else (0,0,prawa,1100));a=np.asarray(n);o=[];z=[]
    for p in (pola_ritual(a) if R else pola(a)):
        if max(p[2:])>80:   # sprzet: cena tylko przez Ctrl+C
            d=duze_pole(a,*p) if 100<=p[2]<=116 else None;m=nazwa(d[0],None) if d else None;g=ceny['gielda'].get(m)
            if m: o.append(dict(nazwa=m,ile=1,cena=g[0] if g else None,razem=g[0] if g else 0,obrot=g[1] if g else 0,x=p[0],y=p[1],pewnosc=round(d[1],2),przewaga=0))
            else: z.append(p)
            continue
        q,w,d,r=przedmiot(a,*p);m=nazwa(q,poziom(a,*p)) if w>=.75 or w>=.68 and 'Omen' in q[0] and 'Omen' in d[0] and omen(a,*p,q,d) else None
        if m is None: z.append(p);continue
        g=min((q for x in m.split(' albo ') if (q:=ceny['gielda'].get(x))),default=None);i=liczba(a,*p) or 1;o.append(dict(nazwa=m,ile=i,cena=g[0] if g else None,razem=g[0]*i if g else 0,obrot=g[1] if g else 0,x=p[0],y=p[1],pewnosc=round(w,2),przewaga=round(r,3)))
    if R: z=_zlacz(z)
    s={}
    for q in o:   # te same rzeczy z kilku pol razem
        if q['nazwa'] in s: s[q['nazwa']]['ile']+=q['ile'];s[q['nazwa']]['razem']+=q['razem']
        else: s[q['nazwa']]=dict(q)
    for q in s.values():
        if v:=warianty(q['nazwa'],q['ile'],ceny): q['warianty']=v;q['mini']=n.crop((q['x'],q['y'],q['x']+69,q['y']+69))
    return dict(ritual=bool(R),obraz=n,rzeczy=sorted(s.values(),key=lambda q:-q['razem']),nieznane=z,pol=len(o)+len(z),suma=sum(q['razem'] for q in o),miniatury=[n.crop((x,y,x+w,y+h)) for x,y,w,h in z[:8]])
