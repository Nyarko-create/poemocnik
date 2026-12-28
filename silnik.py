"""Rozpoznawanie paneli z runami na zrzucie z PoE 2. Bez AI: porownanie z obrazkami run."""
import os,glob
import numpy as np
from PIL import Image
from scipy.signal import fftconvolve
from scipy.ndimage import maximum_filter
K=os.path.dirname(os.path.abspath(__file__));D=os.path.join(K,'dane')
WYS=656          # wszystkie liczby ponizej sa dla zrzutu o tej wysokosci
KROK=34.45       # odstep miedzy kolkami
DO_KSIAZKI=36.4  # od ostatniego kolka do ikony ksiazki
FIOLET={'bait','bond','death','life','oath','power','soul','time'}

def szary(im): return np.asarray(im.convert('L'),np.float32)
def norm(im):
    s=WYS/im.height
    return (im if abs(s-1)<.002 else im.resize((round(im.width*s),WYS),Image.LANCZOS)).convert('RGB')

def ncc(obraz,wz,maska=None):
    """znormalizowana korelacja z maska, wynik ma rozmiar obrazu (srodek wzorca)"""
    m=np.ones_like(wz) if maska is None else maska.astype(np.float32)
    n=m.sum();t=(wz-(wz*m).sum()/n)*m;te=np.sqrt((t*t).sum())
    f=lambda a,k:fftconvolve(a,k[::-1,::-1],'same')
    s=f(obraz,m);s2=f(obraz*obraz,m);v=np.maximum(s2-s*s/n,1)
    return f(obraz,t)/(np.sqrt(v)*te)

_w=np.load(os.path.join(D,'wzorce.npz')) if os.path.exists(os.path.join(D,'wzorce.npz')) else None

def _maska_pierscienia(r=17):
    y,x=np.mgrid[-r:r+1,-r:r+1];q=np.hypot(x,y)
    return ((q>9.5)&(y>-4)&(y<=12)&(abs(x)<=15))   # dolna polowa kolka, bez korony i bez tla pod panelem

def _wzorce_run(bok):
    o={}
    for p in glob.glob(os.path.join(D,'runy','*.webp')):
        i=Image.open(p).convert('RGBA').resize((bok,bok),Image.LANCZOS);a=np.asarray(i,np.float32)
        o[os.path.basename(p)[:-5]]=a[...,:3].max(2)*a[...,3]/255
    return o
_cache={}
def _kolo(b): y,x=np.mgrid[:b,:b];return np.hypot(x-(b-1)/2,y-(b-1)/2)<b*.47
def rozpoznaj(im,x,y):
    """runa w kolku o srodku (x,y) w skali znormalizowanej; im = oryginalny zrzut"""
    s=im.height/WYS;R=15
    c=im.crop([round(v*s) for v in (x-R,y-R,x+R,y+R)]).convert('RGB').resize((90,90),Image.LANCZOS)
    a=np.asarray(c,np.float32);g=a.max(2);yy,xx=np.mgrid[:90,:90];g=g*(np.hypot(xx-44.5,yy-44.5)<33)
    fiol=(a[...,0]*(g>120)).sum()/max((a[...,2]*(g>120)).sum(),1)
    wyn=[]
    for bok in (60,66,72):
        if bok not in _cache: _cache[bok]=_wzorce_run(bok)
        for n,t in _cache[bok].items():
            w=ncc(g,t,_kolo(bok))[39:51,39:51].max()
            if (fiol>.78)!=(n in FIOLET): w-=.08
            wyn.append((w,n))
    b={}
    for w,n in wyn: b[n]=max(b.get(n,-1),w)
    r=sorted(((w,n) for n,w in b.items()),reverse=True)
    return r[0][1],float(r[0][0]),r[1][1],float(r[1][0])

def pewnosc_kolka(ng,x,y):
    r=17;xi,yi=round(x),round(y);m=_maska_pierscienia();best=-1
    for dy in(-2,-1,0,1,2):
        for dx in(-2,-1,0,1,2):
            p=ng[yi+dy-r:yi+dy+r+1,xi+dx-r:xi+dx+r+1]
            if p.shape!=(35,35): continue
            a=p[m]-p[m].mean();b=_w['kolko'][m]-_w['kolko'][m].mean()
            best=max(best,float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum()+1)))
    return best

def uciety(ng,x,y):
    """czy lewej koncowki ramki NIE widac za pierwszym kolkiem (x,y)? Krawedz albo portret mogly zaslonic czesc kolek"""
    x,y=round(x),round(y);z=max(0,29-x)
    if z>5 or y<17 or y+18>ng.shape[0]: return True
    p=ng[y-17:y+18,x-29+z:x-13];p=(p-p.mean())/(p.std()+3);w=lambda q:(q-q.mean())/(q.std()+1e-6)
    return float((p*(w(_w['lewo'][:,z:])-w(_w['srodek'][:,z:]))).mean())<(.06 if z else .13)

def panele(im,prog=.72):
    n=norm(im);na=np.asarray(n,np.float32);ng=szary(n)
    k=ncc(ng,_w['ksiazka']);mx=(k==maximum_filter(k,15))&(k>prog);wyn=[]
    for by,bx in sorted(zip(*np.nonzero(mx)),key=lambda q:-k[q]):
        x=bx-DO_KSIAZKI;y=by-.7;sl=[]
        while x>16 and len(sl)<10:
            p=pewnosc_kolka(ng,x,y)
            c=na[max(0,round(y)-9):round(y)+10,max(0,round(x)-9):round(x)+10]
            if not c.size: break
            jest=np.percentile(c.max(2),85)>150 and p>.2
            if p<.6 and not(jest and p>.45): break
            g=na[round(y)-19:round(y)-12,round(x)-9:round(x)+10]
            zl=float(((g[...,0]>150)&(g[...,1]>110)&(g[...,0]-g[...,2]>60)).mean()) if g.size else 0
            sl.append(dict(x=float(x),y=float(y),jest=bool(jest),zloto=zl,kolko=p));x-=KROK
        if len(sl)<2 or uciety(ng,sl[-1]['x'],y): continue
        sl.reverse()
        for s in sl:
            s['runa']=None
            if s['jest']: s['runa'],s['wynik'],s['druga'],s['wynik2']=rozpoznaj(im,s['x'],s['y'])
        z=[s['zloto'] for s in sl];kor=int(np.argmax(z)) if max(z)>.12 else None
        wyn.append(dict(x=float(np.mean([s['x'] for s in sl])),y=float(y),sloty=sl,runy=[s['runa'] for s in sl],korona=kor,pewnosc=float(k[by,bx])))
    return wyn
