"""Mapka ekspedycji: polozenie z minimapy i ekranu, skladanie kilku widokow, plan ladunkow jednym ciagiem.
Jednostka = 1 px minimapy przy zrzucie o wysokosci 656. Gracz stoi zawsze w srodku minimapy."""
import os,json,itertools
from functools import lru_cache
import numpy as np
from PIL import Image,ImageDraw,ImageFont
from scipy.ndimage import maximum_filter,uniform_filter,label,find_objects
import silnik as S,siec,duza as DU
from scipy.ndimage import zoom
D=S.D;GR=(1481.5,86.3)
_h=json.load(open(os.path.join(D,'hom.json')));H=np.array([[_h[0],_h[1],_h[2]],[_h[3],_h[4],_h[5]],[_h[6],_h[7],1]]);HI=np.linalg.inv(H)
IK=np.load(os.path.join(D,'ikony.npz'));ZN=np.load(os.path.join(D,'znaki.npz')) if os.path.exists(os.path.join(D,'znaki.npz')) else None
PR=12.6      # promien wybuchu
# wartosci w Ex; skrzynia z ceny Expedition Tablet, zlota i boss to zalozenia (ZASADY.md, punkt 4)
EX=dict(skrzynia=1.5,zlota=14,boss=30);NIEB=2.   # duza niebieska skrzynia liczy sie jak dwie biale (zalozenie)
KR=np.array([(np.cos(k*np.pi/8)*v,np.sin(k*np.pi/8)*v) for v in(1.8,2.4,3.1,4) for k in range(16)])   # gdzie moze stanac numer ladunku
ZASIEG=42.   # najdluzszy sprawdzony odstep ladunkow
def na_plask(x,y): q=HI@[x,y,1];return (q[:2]/q[2])
def na_ekran(u,v): q=H@[u,v,1];return (q[:2]/q[2])
def odl(a,b): return float(np.hypot(a[0]-b[0],(a[1]-b[1])*1.12))

SZER=1568    # wspolrzedne nizej sa dla ekranu 21:9; inne proporcje kadr() uklada na takim samym plotnie
def kadr(im):
    """(widok, prawy, od): gra stoi na srodku ekranu, a minimapa przy prawej krawedzi, wiec kazde ma wlasne ulozenie.
    od = ile pustego miejsca doszlo z kazdej strony (ujemne: ekran szerszy niz 21:9)"""
    n=S.norm(im).convert('RGB');od=round((SZER-n.width)/2)
    if od==0 and n.width in(SZER,SZER-1): n.info['od']=0;return n,n,0
    # 3440 px to po zmniejszeniu 1567, stad -1 przy prawej krawedzi
    a=Image.new('RGB',(SZER,n.height));b=a.copy();a.paste(n,(od,0));b.paste(n,(SZER-1-n.width,0));a.info['od']=od;return a,b,od
def znak_x(n,u,v):
    """czy w tym miejscu minimapy naprawde jest znak X. Prawdziwe bossy maja 0.65-0.84, a snieg i potwory przeswitujace przez minimape najwyzej 0.50"""
    b=DU.MP*n.height/1440;a=np.asarray(n.resize((DU.MP,DU.MP),Image.LANCZOS,box=(n.width-b,0,n.width,b)),np.float32)
    if 'iks' not in _X: _X['iks']=DU._wzor(*DU.RODZAJE['iks'][:2])
    x,y=int(DU.SR[0]+u*DU.JED),int(DU.SR[1]+v*DU.JED);x0,y0=max(0,x-26),max(0,y-26);c=DU.zgodnosc(a[y0:y+27,x0:x+27],*_X['iks'])
    return float(c[max(0,y-10-y0):y+11-y0,max(0,x-10-x0):x+11-x0].max())
_X={};XPROG=.58
def minimapa(n,srodek=None):
    """[(typ,u,v)] wzgledem gracza; ikony przyklejone do krawedzi sa pominiete"""
    a=np.asarray(n,np.float32)[0:180,1385:1568];C={k:sum(S.ncc(a[...,i],IK[k][...,i]) for i in range(3))/3 for k in IK.files};o=[]
    nieb=(a[...,2]>140)&(a[...,2]-a[...,0]>15);nb=S.fftconvolve(nieb.astype(float),np.ones((11,11)),'same')/121
    m=np.maximum(C['kamien'],C['boss']);mx=(m==maximum_filter(m,9))&(m>.62)&(nb>.25)
    for y,x in zip(*np.nonzero(mx)):
        u,v=x+1385-GR[0],y-GR[1]
        if abs(u)>67 or v<-68 or v>66: continue
        w=lambda k:C[k][max(0,y-1):y+2,max(0,x-1):x+2].max();r=w('boss')-w('kamien')
        if r>.06:
            if znak_x(n,u,v)>XPROG: o.append(('boss',u,v))
        elif r<-.08 and (m[y,x]>.72 or r<-.15): o.append(('kamien',u,v))
    d=C['deto'];mx=(d==maximum_filter(d,9))&(d>.8)
    q=[(d[y,x],x+1385-GR[0],y-GR[1]) for y,x in zip(*np.nonzero(mx))];q=[z for z in q if abs(z[1])<=67 and -68<=z[2]<=66]
    if q: _,u,v=max(q);o.append(('deto',u,v))
    c=S.ncc(S.szary(srodek or n),DET);y,x=np.unravel_index(c.argmax(),c.shape)   # podpis DETONATOR na ekranie jest pewniejszy
    if c[y,x]>.54: o=[t for t in o if t[0]!='deto']+[('deto',*na_plask(x+8,y+75))]
    return o
KL=np.load(os.path.join(D,'skrzynia.npz')) if os.path.exists(os.path.join(D,'skrzynia.npz')) else None
DET=np.load(os.path.join(D,'detonator.npy'))
def cechy(a,x,y,dy):
    r=17 if dy>50 else 11;yy=np.clip(np.linspace(y-r,y+r,15).round().astype(int),0,a.shape[0]-1);xx=np.clip(np.linspace(x-r,x+r,15).round().astype(int),0,a.shape[1]-1)
    p=a[np.ix_(yy,xx)];g=p.mean(2);z=((g-g.mean())/(g.std()+4)).ravel();j=p.reshape(-1,3)[g.ravel()>=np.percentile(g,85)].mean(0)
    return np.r_[z,[(j[2]-j[0])/60,(j[1]-(j[0]+j[2])/2)/30,j.max()/80,np.log(g.std()+1)]*np.array(2.)]
_b=zoom(ZN['duzy'],21/27,order=1)[:21,:21];WZ=[ZN['maly'],(_b-_b.mean())/_b.std(),ZN['duzy']]
def widoczne(x,y,od=0):
    """czy w tym miejscu widac gre, a nie minimape i paski"""
    if od and not max(od,0)+6<=x<SZER-max(od,0)-6: return False   # brzeg obrazu udaje ksztalt znaku
    l,p=x-od,x+od;return l>=0 and p<1385 and 0<=y<650 and not(y>500 and(l<310 or p>1160)) and not(y<56 and l<110) and not(y<105 and l<48)
def ranga(d,p):
    """0 biala (maly znak), 1 niebieska, 2 zolta (duze znaki). d: o ile lepiej pasuje duzy wzor niz maly, p: wycinek 80x80.
    Sama barwa plotna nie wystarcza: na piasku i w niebieskim swietle bialy znak tez ma kolor, wiec liczy sie tez ziemia obok"""
    b=lambda m:(m[0]-m[2])/(m.mean()+5);yy,xx=np.mgrid[:80,:80];r=np.hypot(yy-40,xx-40);q=p[r<12].astype(float);q=q[np.argsort(q.max(1),kind='stable')]
    k=sum(b(q[int(a*len(q)):int(c*len(q))].mean(0)) for a,c in((.3,.6),(.6,.8)))/2
    if k>.15 and d>-.02: return 2
    if d>.1 or k<-.15 and d>.03 or k<-.45 and d>-.05: return 1
    if k>=-.15 or d<=-.17: return 0
    z=p[(r>24)&(r<36)].astype(float);z=z[z.max(1)>8]   # znak widziany z boku pasuje do malego wzoru, ale plotno odcina sie od ziemi
    return int(len(z)>0 and k-b(np.median(z,0))<-.35)
SLABY=3.5   # ponizej siec zwykle widzi skaly, potwory i ikony z opisow
def poswiata(p):
    """czy w srodku wycinka 80x80 jest jasny symbol z niebieska poswiata: tak wyglada niebieska choragiewka widziana mocno z boku.
    Fioletowe ikony umiejetnosci maja za malo zieleni"""
    yy,xx=np.mgrid[:80,:80];q=p[np.hypot(yy-40,xx-40)<14].astype(float);g=q.mean(1);j=np.percentile(g,95);r,z,b=q[g>=j].mean(0);s=(r+z+b)/3
    return bool(j>210 and j-np.median(g)>105 and .05<(b-r)/s<.2 and (z-(r+b)/2)/s>-.02)
def skrzynie(n,prog=0.):
    """[(wynik,x,y,ile_w_dol_do_ziemi,ranga)]: szybkie sito po ksztalcie, potem siec"""
    ng=S.szary(n);a=np.asarray(n);od=n.info.get('od',0);C=[]
    for w in WZ:
        r=w.shape[0]//2;yy,xx=np.mgrid[-r:r+1,-r:r+1];C.append(S.ncc(ng,w,np.hypot(yy,xx)<=r+.5))
    m=np.max(C,0);p=np.pad(a,((40,40),(40,40),(0,0)))
    q=[(int(x),int(y)) for y,x in zip(*np.nonzero((m==maximum_filter(m,11))&(m>.40))) if widoczne(x,y,od)]
    if not q: return []
    w=siec.ocen(np.stack([p[y+22:y+58,x+22:x+58] for x,y in q]));z=[]
    for i in np.argsort(-w):
        if w[i]<=prog: break
        x,y=q[i]
        if any(np.hypot(x-t[1],y-t[2])<22 for t in z): continue
        d=float(C[2][max(0,y-3):y+4,max(0,x-3):x+4].max()-C[0][max(0,y-3):y+4,max(0,x-3):x+4].max());g=ranga(d,p[y:y+80,x:x+80])
        if w[i]<SLABY:
            if not poswiata(p[y:y+80,x:x+80]): continue
            g=1
        z.append((float(w[i]),x,y,72 if d>0 or g else 36,g))
    return z

_kr=lambda a,b:S.fftconvolve(a,b[::-1,::-1],'full')
def sciany(n):
    a=np.asarray(n,np.float32)[4:169,1400:1564];g=a.mean(2);m=np.ones(g.shape)
    m[79:86,78:86]=0   # znacznik gracza
    l=((a[...,2]>125)&(a[...,0]>95)&(a[...,2]-a[...,1]>15)&(a[...,0]>=a[...,1]-8)).astype(float);l=maximum_filter(l,3)
    return g,m,l
def dopasuj(A,B,k=3):
    """przesuniecie minimapy B wzgledem A po ksztalcie scian -> [(wynik,dx,dy)]"""
    g1,m1,l1=A;g2,m2,l2=B;n=np.maximum(_kr(m1,m2),1);s1,s2=_kr(g1*m1,m2),_kr(m1,g2*m2)
    v1=_kr(g1*g1*m1,m2)-s1**2/n;v2=_kr(m1,g2*g2*m2)-s2**2/n;c=(_kr(g1*m1,g2*m2)-s1*s2/n)/np.sqrt(np.maximum(v1,n*60)*np.maximum(v2,n*60))
    a,b=_kr(l1,m2),_kr(m1,l2);d=_kr(l1,l2)/np.sqrt(np.maximum(a,40)*np.maximum(b,40));w=np.where(n>3500,c+d,-9);h,q=g2.shape;o=[]
    for _ in range(k):
        y,x=np.unravel_index(w.argmax(),w.shape);o.append((float(w[y,x]),int(x)-q+1,int(y)-h+1));w[max(0,y-6):y+7,max(0,x-6):x+7]=-9
    return o

def mury(im):
    """kontury scian z minimapy (takze lodki i skaly w srodku) -> maska 165x164 jak w sciany(). Liczone z pelnej rozdzielczosci,
    zeby odroznic linie od podpisow: nick gracza ma ten sam fiolet, tylko mocniejszy"""
    k=im.height/656;w,h=round(168*k),round(169*k);a=np.asarray(im.convert('RGB').crop((im.width-w,0,im.width,h)),np.float32);r,g,b=a[...,0],a[...,1],a[...,2];ja=a.mean(2)
    tlo=uniform_filter(ja,max(5,round(9*k)));f=(b>118)&(b-r>9)&(b-r<62)&(abs(r-g)<9)&(ja>tlo+14)
    nap=uniform_filter(((b-r>44)&(b>170)&(abs(r-g)<9)).astype(np.float32),(max(3,round(5*k)),max(5,round(13*k))));nap=maximum_filter(nap,(max(3,round(5*k)),max(5,round(13*k))))>=.13;f&=~nap
    def siatka(f): y,x=np.nonzero(f);m=np.zeros((165,164));u=(x/k+(SZER-1-w/k)-1400).round().astype(int);v=(y/k-4).round().astype(int);z=(u>=0)&(u<164)&(v>=0)&(v<165);np.add.at(m,(v[z],u[z]),1);return m>=max(1,.5*k)
    m=siatka(f);nap=siatka(nap)
    m&=uniform_filter(m.astype(np.float32),13)<.27   # jasna podloga pod minimapa daje gesta kasze, a nie linie
    L,n=label(maximum_filter(m,3),np.ones((3,3)))   # krotkie kawalki to blyski i ikony
    for i,q in enumerate(find_objects(L),1):
        if max(q[0].stop-q[0].start,q[1].stop-q[1].start)<13: L[q][L[q]==i]=0
    return m&(L>0),nap   # pod nickiem nic nie wiadomo, sciane dopowiedza inne widoki

@lru_cache(64)
def _czc(n): return ImageFont.truetype('seguisb.ttf',n)
class Mapa:
    def __init__(s): s.ob=[];s.tlo=[];s.sc=[];s.srodek=np.zeros(2);s.nr=0;s.pr=PR;s.stara=None;s.wrocil=False;s.braki={};s.mur=[]
    def _dodaj(s,typ,p,**k):
        prog={'skrzynia':4.5,'deto':8}.get(typ,6)
        for o in s.ob:
            if o['typ']==typ and np.hypot(*(o['p']-p))<prog:
                if k.get('pew',0)>o.get('pew',0): o.update(k)
                if k.get('runy') and not o.get('runy') : o.update(k)
                if k.get('ranga',0)>o.get('ranga',0): o.update(k)   # z innego miejsca znak bywal zasloniety
                return o
        o=dict(typ=typ,p=np.array(p,float),**k);s.ob.append(o);return o
    def widok(s,im,pan=None,trzymaj=False):
        """dodaje jeden zrzut; zwraca True, gdy udalo sie go dokleic do poprzednich"""
        n,pr,od=kadr(im);sc=sciany(pr);mu=mury(im);ik=minimapa(pr,n);pan=[{**q,'x':q['x']+od} for q in (S.panele(im) if pan is None else pan)];iw=[];dok=True
        if trzymaj:   # duza: rodzaj i miejsce kazdego celu podaje sama minimapa, sieci od choragiewek nie trzeba
            iw=DU.ikony(im);sk=[];dw=[t for t in ik if t[0]=='deto'];ik=dw+[('skrzynia' if 'RewardChest' in DU.RODZAJE.get(k,('RewardChest',))[0] else k,u,v,dict(rodzaj=k,pew=w)) for k,u,v,w,b in iw if not b and k!='deto']
        else: sk=skrzynie(n)
        ik=[(*t,{}) if len(t)==3 else t for t in ik];s.wrocil=False
        if s.ob:
            # decyduja tylko sciany z minimapy: ikony i kamienie w roznych ekspedycjach czesto wygladaja tak samo
            naj=lambda w:max(((w_,c0+[dx,dy]) for q,c0 in w for w_,dx,dy in dopasuj(q,sc,1)),key=lambda q:q[0],default=(0,None))
            wz=naj(s.sc[-6:])
            if wz[0]<=1.05 and len(s.sc)>6: wz=max(wz,naj(s.sc[:-6]),key=lambda q:q[0])   # powrot do wczesniejszej czesci duzej ekspedycji
            s.pewnosc=wz[0]
            if wz[0]<=1.05 and trzymaj: return False   # duza ekspedycja: nie kasuj, popros o blizszy widok
            if wz[0]<=1.05:
                dok=False;st=s.stara;ob=(s.ob,s.tlo,s.sc,s.nr,s.mur);wz=naj(st[2][-6:]) if st else (0,None)
                if wz[0]>1.05: s.ob,s.tlo,s.sc,s.nr,s.mur=st;s.stara=ob;s.wrocil=True   # gracz wrocil do poprzedniej czesci
                else: s.__init__();s.stara=ob
            if wz[0]>1.05:
                d=np.array(wz[1],float);par=[o['p']-[u,v] for t,u,v,z in ik for o in s.ob if t==o['typ'] and z.get('rodzaj')==o.get('rodzaj') and np.hypot(*(o['p']-d-[u,v]))<3];s.srodek=np.mean(par,0) if par else d
        c=s.srodek;s.nr+=1
        for t,u,v,z in ik: s._dodaj(t,c+[u,v],**z)
        for q in pan:
            p=na_plask(q['x'],q['y']+100);kam=[o for o in s.ob if o['typ']=='kamien' and np.hypot(*(o['p']-c-p))<7]
            o=min(kam,key=lambda o:np.hypot(*(o['p']-c-p))) if kam else s._dodaj('kamien',c+p)
            o.update(runy=q['runy'],korona=q['korona'])
        for w,x,y,dy,zl in sk:
            if any(abs(x-q['x'])<30*len(q['runy']) and abs(y-q['y'])<20 for q in pan): continue
            s._dodaj('skrzynia',c+na_plask(x,y+dy),zloto=zl==2,ranga=zl)
        s.tlo.append((n,c.copy()));s.sc.append((sc,c.copy()));s.mur.append((mu,c.copy()));s.braki=DU.braki(iw,s.ob,c);return dok
    def przeszkody(s):
        """mapa scian ze wszystkich widokow -> (maska,x0,y0) we wspolrzednych mapki albo None"""
        if not s.mur: return None
        q=[(m,int(round(c[0]+1400-GR[0])),int(round(c[1]+4-GR[1]))) for m,c in s.mur];x0,y0=min(a[1] for a in q)-2,min(a[2] for a in q)-2
        t=np.zeros((max(a[2] for a in q)-y0+169,max(a[1] for a in q)-x0+168),np.float32);ile=t.copy();ost=t.astype(bool)
        for (m,nap),x,y in q: g=np.s_[y-y0:y-y0+165,x-x0:x-x0+164];m=maximum_filter(m,3);t[g]+=m&~nap;ile[g]+=~nap;ost[g]=np.where(nap,ost[g],m)
        # nieodkryty kawalek mapy nie ma jeszcze scian, wiec liczy sie najnowszy widok albo dwa dowolne; blyski i podpisy sie ruszaja
        m=ost|(t>=np.maximum(2,.15*ile));d=next((o['p'] for o in s.ob if o['typ']=='deto'),None)
        for p in [d] if d is not None else []:   # ikona detonatora lezy na linii tylko z pozoru
            yy,xx=np.ogrid[:m.shape[0],:m.shape[1]];m[(xx+x0-p[0])**2+(yy+y0-p[1])**2<9]=False
        return m,x0,y0
    def wolne(s,A,B,mu):
        """czy odcinki A[i]-B[i] nie przecinaja sciany"""
        A,B=np.asarray(A,np.float32).reshape(-1,2),np.asarray(B,np.float32).reshape(-1,2)
        if mu is None or not len(A): return np.ones(len(A),bool)
        m,x0,y0=mu;n=max(2,int(np.hypot(*(B-A).T).max()/.45)+1);t=np.linspace(0,1,n,dtype=np.float32)[None,:,None];P=A[:,None]*(1-t)+B[:,None]*t
        x=np.rint(P[...,0]-x0).astype(int);y=np.rint(P[...,1]-y0).astype(int);w=(x>=0)&(y>=0)&(x<m.shape[1])&(y<m.shape[0]);return ~(m[np.clip(y,0,m.shape[0]-1),np.clip(x,0,m.shape[1]-1)]&w).any(1)
    def siatka(s,mu,P,zasieg):
        """punkty co 5 jednostek, w ktorych da sie postawic ladunek, i ktore sa ze soba polaczone bez sciany"""
        l,g=P.min(0)-32;r,b=P.max(0)+32;k=max(5.,np.sqrt((r-l)*(b-g)/900));gx,gy=np.meshgrid(np.arange(l,r,k),np.arange(g,b,k));S=np.c_[gx.ravel(),gy.ravel()];z=np.ones(len(S),bool)
        for q in ([1.2,0],[-1.2,0],[0,1.2],[0,-1.2]): z&=s.wolne(S,S+q,mu)
        S=S[z];i,j=np.nonzero(np.triu(np.hypot(S[:,None,0]-S[None,:,0],(S[:,None,1]-S[None,:,1])*1.12)<=zasieg*.98,1));A=np.zeros((len(S),)*2,bool)
        for q in range(0,len(i),40000): I,J=i[q:q+40000],j[q:q+40000];w=s.wolne(S[I],S[J],mu);A[I[w],J[w]]=A[J[w],I[w]]=True
        return S,A
    def objazd(s,mu,siat,x,cele,zasieg,pr,ile):
        """punkty najkrotszych (w ladunkach) drog od x do celow"""
        S,A=siat
        if not len(S): return []
        k=np.full(len(S),99);sk=np.full(len(S),-1);d=np.hypot(S[:,0]-x[0],(S[:,1]-x[1])*1.12);f=(d<=zasieg*.98)&s.wolne(np.repeat(np.array(x,float)[None],len(S),0),S,mu);k[f]=1;o=[]
        for i in range(2,ile+1):
            n=np.nonzero(k==i-1)[0];z=np.nonzero(k==99)[0]
            if not len(n) or not len(z): break
            q=A[np.ix_(z,n)];t=q.any(1);k[z[t]]=i;sk[z[t]]=n[q[t].argmax(1)]
        for y in cele:   # kilka roznych punktow przy celu, zeby plan mial z czego wybierac
            e=np.hypot(S[:,0]-y[0],(S[:,1]-y[1])*1.12);c=np.nonzero((e<pr*.86)&(k<99))[0]
            for j in c[np.lexsort((e[c],k[c]))][:3]:
                while j>=0: o.append(S[j].copy());j=sk[j]
        return o
    def plan(s,wartosc,ile=5,zasieg=ZASIEG,boss=True,pr=PR,ocena=None):
        """wartosc(kamien)->(Ex,grozny). Ciag od detonatora; kamien z grozna korona raczej pozniej."""
        # ocena: model duzej ekspedycji (duza.py), cel -> (wartosc, grozny, premia za kazdy pozniejszy ladunek)
        s.pr=pr;det=next((o for o in s.ob if o['typ']=='deto'),None);s.ciag=[]
        if det is None: return []
        cel=[]
        for o in s.ob:
            if o['typ']=='deto' or o.get('poza'): continue
            if ocena: cel.append((o['p'],*ocena(o)[:2],o['typ'],ocena(o)[2]));continue
            if o['typ']=='kamien': w,gr=wartosc(o)
            elif o['typ']=='boss': w,gr=(EX['boss'] if boss else -30),False
            else: w,gr=(EX['zlota'] if o.get('zloto') else EX['skrzynia']*(NIEB if o.get('ranga') else 1)),False
            cel.append((o['p'],w,gr,o['typ'],0.))
        P=[c[0] for c in cel if c[1]>0];kan=list(P)
        # srodek dwoch i trzech bliskich celow; liczone na tablicach, bo duza ekspedycja ma ich dziesiatki
        A=np.array(P).reshape(-1,2);bl=np.hypot(A[:,None,0]-A[None,:,0],(A[:,None,1]-A[None,:,1])*1.12)<2*pr*.88
        for a in range(len(P)):
            q=[b for b in range(a+1,len(P)) if bl[a,b]];kan+=[(P[a]+P[b])/2 for b in q]+[(P[a]+P[b]+P[c])/3 for b,c in itertools.combinations(q[:14],2) if bl[b,c]]
        # przesuniecia wokol pojedynczych celow, zeby ominac niechciany kamien albo skrocic skok
        kan+=[p+[8*np.cos(t),7*np.sin(t)] for p in P for t in np.arange(0,6.28,.785)]
        # punkty posrednie: skok do dalekiego celu przez puste miejsce
        for a,b in itertools.combinations([det['p']]+P,2):
            q=odl(a,b)
            if zasieg*.7<q<zasieg*3.6:
                for k in (2,3,4):
                    if q/k<=zasieg: kan+=[a+(b-a)*i/k for i in range(1,k)];break
        if not kan: return []
        # dojscie do kazdego oplacalnego kamienia i bossa nie moze wypasc przy przerzedzaniu
        waz=[];D=[c[0] for c in sorted(cel,key=lambda c:-c[1])[:99 if ile<8 else 16] if c[1]>=2.5]
        for x,y in [(det['p'],p) for p in D]+list(itertools.combinations(D,2)):
            k=int(np.ceil(odl(x,y)/(zasieg*.98)));waz+=[x+(y-x)*i/k for i in range(1,k)] if 1<k<6 else []
        mu=s.przeszkody();ob_=[]
        # objazd: gdy prosta droga idzie przez sciane, dolacz punkty najkrotszej drogi dookola
        if mu is not None:
            C=[p for p in D if any(p is c[0] for c in cel)];dal=[p for p in C if odl(p,det['p'])<zasieg*(ile+.5)]
            zr=[det['p']]+[p for p in dal][:6 if ile<8 else 10];wol=lambda x,y:s.wolne([x],[y],mu)[0]
            siat=s.siatka(mu,np.array([det['p']]+P),zasieg)
            for i,x in enumerate(zr):
                cele=[y for y in dal if y is not x and (i==0 or odl(x,y)<zasieg*3) and not(odl(x,y)<=zasieg and wol(x,y))]
                if cele: ob_+=s.objazd(mu,siat,x,cele,zasieg,pr,ile)
            u={};[u.setdefault((round(p[0]/2),round(p[1]/2)),p) for p in ob_];ob_=list(u.values())[:250]
        lim=420 if ile<8 else 900
        if len(kan)>lim: kan=kan[:len(P)]+[kan[i] for i in np.linspace(len(P),len(kan)-1,max(0,lim-len(P))).astype(int)]
        nw=len(waz);kan=waz+ob_+kan
        kan=np.array(kan);T=np.array([c[0] for c in cel]);W=np.array([c[1] for c in cel],float);gr=np.array([c[2] for c in cel]);kam=np.array([c[3]=='kamien' for c in cel]);bon=np.array([c[4] for c in cel],np.float32)
        obj=np.zeros(len(kan),bool);obj[nw:nw+len(ob_)]=True
        if mu is not None:   # punkt w scianie albo tuz przy niej odpada od razu
            z=np.ones(len(kan),bool)
            for q in ([1.2,0],[-1.2,0],[0,1.2],[0,-1.2]): z&=s.wolne(kan,kan+q,mu)
            kan,obj=kan[z],obj[z]
            if not len(kan): return []
        d=np.hypot(kan[:,None,0]-T[None,:,0],(kan[:,None,1]-T[None,:,1])*1.12)
        zas=(d<pr*.88);zas[:,W<0]=(d<pr*1.12)[:,W<0]   # chciane z zapasem, niechciane z marginesem
        kk=np.hypot(kan[:,None,0]-kan[None,:,0],(kan[:,None,1]-kan[None,:,1])*1.12);kd=np.array([odl(k,det['p']) for k in kan])
        # obietnica: cenny cel, do ktorego starczy jeszcze ladunkow; tylko do wyboru sciezek wartych dalszego liczenia
        cen=np.nonzero(W>=2.5)[0];hop=np.ceil(np.maximum(d[:,cen]-pr*.88,0)/zasieg);ob=W[cen]*.9**hop;dal=.05*np.minimum(kk,1e3)/10;sas=[np.nonzero(r<=zasieg)[0] for r in kk]
        if mu is not None:
            sas=[J[s.wolne(np.repeat(kan[i][None],len(J),0),kan[J],mu)] for i,J in enumerate(sas)];kd=np.where((kd<=zasieg)&~s.wolne(np.repeat(det['p'][None],len(kan),0),kan,mu),1e9,kd)
            # ile ladunkow brakuje do celu, liczone po prawdziwych polaczeniach, a nie w linii prostej
            B=np.zeros((len(kan),)*2,np.float32)
            for i,J in enumerate(sas): B[i,J]=1
            f=zas[:,cen].copy();hop=np.where(f,0,99)
            for i in range(1,ile):
                f=(B@f.astype(np.float32)>.5)&(hop==99)
                if not f.any(): break
                hop[f]=i
            ob=W[cen]*.9**hop
        zf=zas.astype(np.float32);Wf=W.astype(np.float32);kam_=(zas&kam).any(1);sze=500 if ile<8 else 900
        st=[(0.,(),np.zeros(len(cel),bool))];naj=(0,())
        for i in range(ile):
            zost=ile-1-i;nowe=[]
            for w,c,z in st:
                if c: J=sas[c[-1]];dd=kk[c[-1]][J]
                else: J=np.nonzero(kd<=zasieg)[0];dd=kd[J]
                if not len(J): continue
                nz=(~z).astype(np.float32);zy=zf[J]@(Wf*nz);cos=zf[J]@nz>.5;groz=zf[J]@(gr*nz).astype(np.float32)>.5
                q=w+zy-.4*~cos-.005*dd-.5*zost*groz+zost*(zf[J]@(bon*nz));ok=cos|((zost>0)&((dd>=zasieg*.5)|obj[J]));J,q=J[ok],q[ok]
                if not len(J): continue
                r=q+(np.where(hop[J]<=zost,ob[J],0)*nz[cen]).max(1,initial=0) if zost and len(cen) else q
                for k in (np.argpartition(-r,40)[:40] if len(r)>40 else range(len(r))): nowe.append((r[k],q[k],c,J[k],z))
            if not nowe: break
            nowe.sort(key=lambda q:-q[0]);u={}
            for r,q,c,j,z in nowe:
                m=z|zas[j];kl=(int(j),m.tobytes())
                if kl not in u: u[kl]=(float(q),c+(int(j),),m)
                if len(u)>=sze: break
            st=list(u.values())
            for w,c,z in st:
                k=w-(.5 if kam_[c[-1]] else 0)
                if k>naj[0]+1e-6: naj=(k,c)
        c=list(naj[1])
        while len(c)>1 and not (zas[c[-1]]&~zas[c[:-1]].any(0)&(W>0)).any(): c.pop()   # ostatni ladunek musi cos dawac
        s.ciag=[kan[j] for j in c]
        for o in s.ob: o['trasa']=any(odl(p,o['p'])<pr for p in s.ciag)
        return s.ciag
    def kopia(s):
        """migawka do rysowania w innym watku"""
        m=Mapa();m.ob=[dict(o) for o in s.ob];m.ciag=list(getattr(s,'ciag',[]));m.tlo=list(s.tlo);m.pr=s.pr;m.braki=dict(s.braki);m.mur=list(s.mur);return m
    def rysuj(s,mw=1300,mh=900,skala=11.,zn=1.,wid=None):
        """wid = (x,y,skala): srodek i przyblizenie w jednostkach mapki; bez niego widac calosc.
        Znaki rosna wolniej niz mapka, wiec po przyblizeniu sie rozsuwaja"""
        pk=[o['p'] for o in s.ob]+list(getattr(s,'ciag',[]))
        if not pk: return None
        a=np.array(pk);l,g=a.min(0)-[17,20];r,b=a.max(0)+[17,17];skala=min(skala,mw/(r-l),mh/(b-g))
        # wypelnij cale miejsce, zamiast zostawiac puste pasy
        dx,dy=max(0,min(mw/skala-(r-l),(r-l)*.6)),max(0,min(mh/skala-(b-g),(b-g)*.6));l,r,g,b=l-dx/2,r+dx/2,g-dy/2,b+dy/2;w,h=int((r-l)*skala),int((b-g)*skala);s.calosc=((l+r)/2,(g+b)/2,skala)
        if wid: zn*=min(1.6,max(1,wid[2]/skala)**.35);x,y,skala=wid;w,h=int(mw),int(mh);l,g=x-w/skala/2,y-h/skala/2
        im=Image.new('RGB',(w,h),(26,24,30))
        if not hasattr(s,'_kaf'):   # przyciemnione widoki bez interfejsu gry i ich rogi na mapce: raz na migawke
            s._kaf=[]
            for n,c in s.tlo:
                A=Image.new('L',n.size,0);dd=ImageDraw.Draw(A);od=n.info.get('od',0);l_,p_=max(od,0),min(1384-od,1567-max(od,0));dd.rectangle((l_,30,p_,500),fill=255);dd.rectangle((312+od,500,1158-od,640),fill=255);115+od>0 and dd.rectangle((0,0,115+od,100),fill=0)
                q=n.convert('RGB').point(lambda v:int(v*.72)).convert('RGBA');q.putalpha(A);R=np.array([na_plask(*z)+c for z in((l_,30),(p_,30),(l_,640),(p_,640))]);s._kaf.append((q,c,R.min(0),R.max(0)))
        for q,c,a0,a1 in s._kaf:
            x0,y0=max(0,int((a0[0]-l)*skala)-1),max(0,int((a0[1]-g)*skala)-1);x1,y1=min(w,int((a1[0]-l)*skala)+2),min(h,int((a1[1]-g)*skala)+2)
            if x0>=x1 or y0>=y1: continue
            M=H@np.array([[1/skala,0,x0/skala+l-c[0]],[0,1/skala,y0/skala+g-c[1]],[0,0,1]]);M=M/M[2,2];z=q.transform((x1-x0,y1-y0),Image.PERSPECTIVE,M.ravel()[:8],Image.BILINEAR);im.paste(z,(x0,y0),z)
        d=ImageDraw.Draw(im,'RGBA');f=lambda n:_czc(max(9,round(n*zn)));X=lambda p:((p[0]-l)*skala,(p[1]-g)*skala)
        t=lambda q,x,k='white',n=17,an='mm':d.text(q,x,fill=k,font=f(n),anchor=an,stroke_width=max(2,round(3*zn)),stroke_fill='black')
        ci=getattr(s,'ciag',[]);rx,ry=s.pr*skala,s.pr/1.12*skala;det=next((o for o in s.ob if o['typ']=='deto'),None)
        for p in ci: q=X(p);d.ellipse((q[0]-rx,q[1]-ry,q[0]+rx,q[1]+ry),fill=(255,90,40,55),outline=(255,130,60),width=3)
        if ci and det is not None:
            L=[X(det['p'])]+[X(p) for p in ci];d.line(L,fill=(255,205,0),width=max(3,round(5*zn)))
        nr=0
        if not hasattr(s,'_mu'): s._mu=s.przeszkody()   # rysuje sie tylko migawka, wiec sciany sa juz stale
        mu=s._mu
        if mu is not None and mu[0].any():
            y,x=np.nonzero(mu[0]);e=max(1.5,skala*.32)
            for a_,b_ in zip(x+mu[1],y+mu[2]):
                q=X((a_,b_))
                if -5<q[0]<w+5 and -5<q[1]<h+5: d.ellipse((q[0]-e,q[1]-e,q[0]+e,q[1]+e),fill=(200,190,255,130))
        for o in s.ob:
            q=X(o['p'])
            if o.get('poza'): d.ellipse((q[0]-9*zn,q[1]-9*zn,q[0]+9*zn,q[1]+9*zn),fill=(70,70,70),outline=(150,150,150),width=2);t(q,'–',(180,180,180),13);continue
            if o.get('rodzaj') and o['typ']!='kamien':
                b=max(18,round((40 if o['rodzaj']=='waluta+' else 32)*zn));g_=DU.obrazek(o['rodzaj'],b);im.paste(g_,(int(q[0]-b/2),int(q[1]-b/2)),g_);continue
            if o['typ']=='skrzynia': d.rectangle((q[0]-10*zn,q[1]-10*zn,q[0]+10*zn,q[1]+10*zn),fill=(200,150,0) if o.get('zloto') else (40,90,215) if o.get('ranga') else (95,95,100),outline='white',width=2);t(q,'S',n=13)
            elif o['typ']=='boss': d.ellipse((q[0]-16*zn,q[1]-16*zn,q[0]+16*zn,q[1]+16*zn),fill=(140,50,200),outline='white',width=3);t(q,'X');t((q[0],q[1]+27*zn),'BOSS',(220,150,255),15)
            elif o['typ']=='deto': d.rectangle((q[0]-12*zn,q[1]-12*zn,q[0]+12*zn,q[1]+12*zn),fill=(230,150,0),outline='white',width=3);t((q[0],q[1]+24*zn),'DETONATOR',(255,205,0),14)
            else: d.polygon([(q[0],q[1]-18*zn),(q[0]+16*zn,q[1]),(q[0],q[1]+18*zn),(q[0]-16*zn,q[1])],fill=o.get('kolor',(110,110,110)),outline='white',width=3);t(q,o.get('litera','?'));t((q[0],q[1]-30*zn),o.get('opis',''),(130,255,160) if o.get('dobry') else 'white',14)
        # numer staje obok, gdy zaslonilby znak; kropka i kreska pokazuja dokladne miejsce ladunku
        zaj=[]
        for o in s.ob:
            q=X(o['p']);R=(9 if o.get('poza') else 20 if o.get('rodzaj') and o['typ']!='kamien' else {'skrzynia':12,'deto':15}.get(o['typ'],18))*zn;zaj.append((q[0]-R,q[1]-R,q[0]+R,q[1]+R))
            if o.get('poza') or o.get('rodzaj') and o['typ']!='kamien': continue
            n,dy,m=('BOSS',27,15) if o['typ']=='boss' else ('DETONATOR',24,14) if o['typ']=='deto' else (o.get('opis',''),-30,14) if o['typ']=='kamien' else ('',0,0)
            if n: k=f(m).getlength(n)/2+3*zn;zaj.append((q[0]-k,q[1]+(dy-10)*zn,q[0]+k,q[1]+(dy+10)*zn))
        R=16*zn;P=[X(p) for p in ci];kr=[(a-5*zn,b-5*zn,a+5*zn,b+5*zn) for a,b in P]
        for i,q in enumerate(P):
            C=np.vstack([[q],np.array(q)+R*KR]);E=np.array(zaj+kr[:i]+kr[i+1:])[None];x,y=C[:,:1],C[:,1:]
            k=(np.clip(np.minimum(x+R,E[...,2])-np.maximum(x-R,E[...,0]),0,None)*np.clip(np.minimum(y+R,E[...,3])-np.maximum(y-R,E[...,1]),0,None)).sum(1)/R/R+.25*np.hypot(*(C-q).T)/R
            if 0<=q[0]<=w and 0<=q[1]<=h: k+=5*((C<R)|(C>[w-R,h-R])).any(1)
            n=int(k.argmin());c=tuple(C[n]);zaj.append((c[0]-R,c[1]-R,c[0]+R,c[1]+R))
            if n: d.line([c,q],fill='white',width=max(2,round(4*zn)));d.ellipse(kr[i],fill=(215,30,30),outline='white',width=max(1,round(2*zn)))
            d.ellipse((c[0]-R,c[1]-R,c[0]+R,c[1]+R),fill=(215,30,30),outline='white',width=max(2,round(3*zn)));d.text(c,str(i+1),fill='white',font=f(20),anchor='mm')
        s.uklad=(l,g,skala);return im
