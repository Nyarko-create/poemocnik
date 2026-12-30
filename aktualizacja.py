"""Aktualizacja przenosnej kopii z wydan na GitHubie. Sama biblioteka standardowa.
sprawdz() i pobierz() ida do sieci, wiec wolac je poza watkiem tkintera."""
import os,re,json,hashlib,shutil,tempfile,zipfile,subprocess,urllib.request
# adresy i folder mozna podmienic tylko z kodu (testy), nigdy zmienna srodowiskowa ani plikiem
API='https://api.github.com/repos/Nyarko-create/poemocnik/releases/latest'
POBIERANIE='https://github.com/Nyarko-create/poemocnik/releases/download/'
APLIKACJA=os.path.dirname(os.path.abspath(__file__))
PACZKA='aplikacja.zip';KOPIA='kopia_przed';LIMIT=30*1024*1024;LIMIT_PO=150*1024*1024
ROZSZERZENIA=('.py','.pyw','.md','.txt','.bat','.json','.npz','.npy','.png','.webp')
# Start.bat i README.md sa w kopii przenosnej inne niz w repozytorium, wiec tez ich nie ruszamy
CHRONIONE_PLIKI=('dane/ustawienia.json','dane/lupy.json','dane/farma.json','dane/ceny.json','start.bat','readme.md')
CHRONIONE_FOLDERY=('python','dane/ostatnie','.git',KOPIA)
class BladAktualizacji(Exception):
    """tekst wyjatku mozna pokazac uzytkownikowi"""
def wersja(folder=None):
    try: return open(os.path.join(folder or APLIKACJA,'wersja.txt'),encoding='utf-8-sig').read().strip() or '0'
    except (OSError,UnicodeError): return '0'
WERSJA=wersja()
def _numer(w):
    """'v1.10' -> (1,10); zera na koncu nie licza sie, wiec 1.1 == 1.1.0"""
    m=re.fullmatch(r'[vV]?(\d+(?:\.\d+)*)',w.strip())
    if not m: return None
    n=[int(x) for x in m[1].split('.')]
    while n and not n[-1]: n.pop()
    return tuple(n)
def zmiany(od='',folder=None):
    """[(wersja, [(naglowek albo None, tekst albo None)])] z zmiany.txt, od najnowszej. Tylko wersje nowsze niz `od` i nie nowsze niz program"""
    try: l=open(os.path.join(folder or APLIKACJA,'zmiany.txt'),encoding='utf-8-sig').read().splitlines()
    except (OSError,UnicodeError): return []
    o=[];ta=_numer(wersja(folder)) or ()
    for x in l:
        if x.startswith('# '): o.append((x[2:].strip(),[]))
        elif x.strip() and o: o[-1][1].append((x[3:].strip(),None) if x.startswith('## ') else (None,x.lstrip('- ').strip()))
    return [q for q in o if (_numer(od) or ())<(_numer(q[0]) or ())<=ta]
def _adres_ok(url,prefiks):
    return url.startswith(prefiks) and re.fullmatch(r'[A-Za-z0-9._-]+/'+re.escape(PACZKA),url[len(prefiks):]) is not None and '..' not in url
def _otworz(url,czas):
    return urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':'poemocnik'}),timeout=czas)
def sprawdz(api=None,prefiks=None,folder=None,czas=6):
    """dict(wersja,opis,rozmiar,url,sha256) gdy jest nowsze wydanie, inaczej None (takze przy kazdym bledzie)"""
    try:
        with _otworz(api or API,czas) as r: d=json.loads(r.read(1<<20))
        if d.get('draft') or d.get('prerelease'): return None
        nowa=_numer(d['tag_name']);ta=_numer(wersja(folder))
        if nowa is None or nowa<=(ta or ()): return None
        a=next(a for a in d['assets'] if a['name']==PACZKA)
        sha=re.fullmatch(r'sha256:([0-9a-fA-F]{64})',a.get('digest') or '');url=a['browser_download_url']
        if not sha or not _adres_ok(url,prefiks or POBIERANIE): return None
        return dict(wersja=d['tag_name'].strip().lstrip('vV'),opis=d.get('body') or '',rozmiar=int(a['size']),url=url,sha256=sha[1].lower())
    except Exception: return None
def git_kopia(folder=None):
    """True: to kopia z gita, pliki zmienia tylko git"""
    return os.path.exists(os.path.join(folder or APLIKACJA,'.git'))
def pobierz(info,prefiks=None,czas=30):
    """sciezka do sprawdzonego zipa w folderze tymczasowym"""
    if not _adres_ok(info['url'],prefiks or POBIERANIE): raise BladAktualizacji('Zły adres paczki, nic nie pobrano.')
    t=tempfile.mkdtemp(prefix='poemocnik-akt-');p=os.path.join(t,PACZKA)
    try:
        h=hashlib.sha256();n=0
        with _otworz(info['url'],czas) as r,open(p,'wb') as f:
            while k:=r.read(1<<16):
                n+=len(k)
                if n>LIMIT: raise BladAktualizacji('Paczka jest za duża, przerwano pobieranie.')
                h.update(k);f.write(k)
        if h.hexdigest()!=info['sha256'].lower(): raise BladAktualizacji('Pobrany plik jest uszkodzony (suma kontrolna się nie zgadza).')
        return p
    except BaseException as e:
        shutil.rmtree(t,ignore_errors=True)
        if isinstance(e,BladAktualizacji) or not isinstance(e,Exception): raise
        raise BladAktualizacji('Nie udało się pobrać aktualizacji. Sprawdź internet.') from e
def _sciezka_ok(n):
    """nazwa z zipa, ktora wolno zapisac; uwzglednia sztuczki Windows (wielkosc liter, kropka na koncu, strumienie, 8.3)"""
    cz=n.split('/')
    for c in cz:
        if not c or c[-1] in '. ' or re.search(r'[\x00-\x1f<>:"|?*\\]|~\d',c) or re.fullmatch(r'(?i)(con|prn|aux|nul|com\d|lpt\d)',c.split('.')[0].rstrip()): return False
    m=n.lower()
    if m in CHRONIONE_PLIKI or any(m==f or m.startswith(f+'/') for f in CHRONIONE_FOLDERY): return False
    return m.endswith(ROZSZERZENIA)
def pliki_paczki(z):
    """sprawdza kazdy wpis zipa i zwraca pliki do zapisania; jeden zly odrzuca cala paczke"""
    wyn=[];widziane=set();razem=0
    for i in z.infolist():
        n=i.orig_filename;folder=n.endswith('/')   # filename ma juz zamienione \ na /
        if (i.external_attr>>16)&0o170000==0o120000 or not _sciezka_ok(n[:-1]+'/x.py' if folder else n) or n.lower() in widziane:
            raise BladAktualizacji(f'Paczka zawiera niedozwolony plik: {n!r}')
        widziane.add(n.lower());razem+=i.file_size
        if not folder: wyn.append(i)
    if not wyn or razem>LIMIT_PO: raise BladAktualizacji('Paczka jest pusta albo za duża.')
    return wyn
def _kopiuj(skad,dokad):
    """podmienia plik w jednym ruchu, przez plik .nowy obok"""
    t=dokad+'.nowy'
    try: shutil.copyfile(skad,t);os.replace(t,dokad)
    finally:
        if os.path.exists(t): os.remove(t)
def zainstaluj(zip,folder=None):
    """wszystko albo nic; podmieniane pliki zostaja w kopia_przed/"""
    folder=os.path.abspath(folder or APLIKACJA)
    if git_kopia(folder): raise BladAktualizacji('To kopia z gita. Zaktualizuj ją poleceniem git pull.')
    try:
        with tempfile.TemporaryDirectory(prefix='poemocnik-etap-') as etap:
            with zipfile.ZipFile(zip) as z:
                nazwy=[]
                for i in pliki_paczki(z):
                    cel=os.path.join(folder,*i.filename.split('/'))
                    # dowiazanie w folderze aplikacji nie moze wyprowadzic zapisu gdzie indziej
                    if os.path.normcase(os.path.realpath(cel))!=os.path.normcase(os.path.join(os.path.realpath(folder),*i.filename.split('/'))):
                        raise BladAktualizacji(f'Plik prowadzi przez dowiązanie: {i.filename}')
                    z.extract(i,etap);nazwy.append(i.filename.split('/'))
            _podmien(etap,folder,nazwy)
    except BladAktualizacji: raise
    except Exception as e: raise BladAktualizacji('Nie udało się zainstalować aktualizacji, zostaje poprzednia wersja.') from e
    t=os.path.dirname(os.path.abspath(zip))
    if os.path.basename(t).startswith('poemocnik-akt-'): shutil.rmtree(t,ignore_errors=True)
def _podmien(etap,folder,nazwy):
    kopia=os.path.join(folder,KOPIA)
    if os.path.exists(kopia): shutil.rmtree(kopia)
    stare=[n for n in nazwy if os.path.exists(os.path.join(folder,*n))]
    for n in stare:
        k=os.path.join(kopia,*n);os.makedirs(os.path.dirname(k),exist_ok=True);shutil.copy2(os.path.join(folder,*n),k)
    ruszone=[];nowe_foldery=[]
    try:
        for n in nazwy:
            d=folder
            for c in n[:-1]:
                d=os.path.join(d,c)
                if not os.path.isdir(d): os.mkdir(d);nowe_foldery.append(d)
            ruszone.append(n);_kopiuj(os.path.join(etap,*n),os.path.join(folder,*n))
    except BaseException as e:
        zle=[]
        for n in reversed(ruszone):
            cel=os.path.join(folder,*n)
            try:
                if n in stare:
                    k=os.path.join(kopia,*n)
                    with open(cel,'rb') as a,open(k,'rb') as b: ten_sam=a.read()==b.read()
                    if not ten_sam: _kopiuj(k,cel)
                elif os.path.exists(cel): os.remove(cel)
            except OSError: zle.append('/'.join(n))
        for d in reversed(nowe_foldery):
            try: os.rmdir(d)
            except OSError: pass
        if zle: raise BladAktualizacji(f'Aktualizacja przerwana. Przywróć ręcznie z folderu {KOPIA}: {", ".join(zle)}') from e
        raise
def uruchom_ponownie(folder=None):
    """odpala Start.bat niezaleznie od tego procesu; wolajacy zaraz potem zamyka okno"""
    # wzgledna nazwa: spacje i & w sciezce folderu nie przechodza przez cmd
    subprocess.Popen(['cmd','/c','.\\Start.bat'],cwd=folder or APLIKACJA,close_fds=True,creationflags=subprocess.CREATE_NEW_PROCESS_GROUP|subprocess.CREATE_NO_WINDOW,stdin=subprocess.DEVNULL,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
