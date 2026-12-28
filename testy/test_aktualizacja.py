"""Aktualizacja na lokalnym serwerze i folderach tymczasowych; prawdziwego folderu aplikacji nie rusza."""
import os,sys,io,json,time,hashlib,shutil,tempfile,threading,zipfile,http.server
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import aktualizacja as A
TMP=tempfile.mkdtemp(prefix='test-akt-');PLIKI={}
class H(http.server.BaseHTTPRequestHandler):
    def do_GET(s):
        d=PLIKI.get(s.path);H.agent=s.headers['User-Agent']
        s.send_response(404 if d is None else 200);s.send_header('Content-Length',str(len(d or b'')));s.end_headers();s.wfile.write(d or b'')
    def log_message(s,*a): pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
U=f'http://127.0.0.1:{srv.server_port}';A.API=U+'/latest';A.POBIERANIE=U+'/dl/';A.APLIKACJA=os.path.join(TMP,'brak')
def pisz(f,n,t):
    p=os.path.join(f,n);os.makedirs(os.path.dirname(p),exist_ok=True);open(p,'wb').write(t)
def drzewo(f):
    return {os.path.relpath(os.path.join(d,n),f).replace('\\','/'):open(os.path.join(d,n),'rb').read() for d,_,ns in os.walk(f) for n in ns if not os.path.relpath(d,f).startswith(A.KOPIA)}
UZYTKOWNIKA={'dane/ustawienia.json':b'moje','dane/lupy.json':b'lupy','dane/ceny.json':b'ceny','dane/ostatnie/1.jpg':b'foto','python/pythonw.exe':b'exe','Start.bat':b'start'}
_nr=[0]
def apka(w='1.9'):
    _nr[0]+=1;f=os.path.join(TMP,f'apka {_nr[0]} & x');A.APLIKACJA=f
    for n,t in {**UZYTKOWNIKA,'wersja.txt':w.encode(),'pomocnik.pyw':b'stare','mapa.py':b'stara mapa'}.items(): pisz(f,n,t)
    return f
def paczka(pliki,link=None):
    b=io.BytesIO()
    with zipfile.ZipFile(b,'w') as z:
        for n,t in pliki.items():
            i=zipfile.ZipInfo('x');i.filename=n;i.orig_filename=n   # nazwa bez poprawek zipfile
            if n==link: i.external_attr=0o120777<<16
            z.writestr(i,t)
    return b.getvalue()
def wydaj(tag,dane=b'x',**zmiany):
    a=dict(name='aplikacja.zip',size=len(dane),digest='sha256:'+hashlib.sha256(dane).hexdigest(),browser_download_url=f'{U}/dl/{tag}/aplikacja.zip')
    a.update({k:v for k,v in zmiany.items() if k in a})
    PLIKI['/latest']=json.dumps(dict(tag_name=tag,body='Opis',draft=zmiany.get('draft',False),prerelease=zmiany.get('prerelease',False),assets=[a])).encode();PLIKI[f'/dl/{tag}/aplikacja.zip']=dane
def odmowa(f,*a):
    try: f(*a)
    except A.BladAktualizacji as e: return str(e)
    raise AssertionError(f'brak odmowy: {f.__name__} {a}')

# wersje i odpowiedzi serwera
f=apka('1.9')
wydaj('v1.10');i=A.sprawdz();assert i and i['wersja']=='1.10' and i['opis']=='Opis' and i['rozmiar']==1 and H.agent=='poe2-pomocnik',i
for tag in ('v1.9','v1.9.0','v1.8','v0.99','byle-co'): wydaj(tag);assert A.sprawdz() is None,tag
wydaj('v2',draft=True);assert A.sprawdz() is None
wydaj('v2',prerelease=True);assert A.sprawdz() is None
for zmiana in (dict(digest=None),dict(digest='md5:abc'),dict(name='inne.zip'),dict(browser_download_url='https://example.com/aplikacja.zip'),dict(browser_download_url=U+'/dl/../zle/aplikacja.zip')):
    wydaj('v2',**zmiana);assert A.sprawdz() is None,zmiana
PLIKI['/latest']=b'nie json';assert A.sprawdz() is None
del PLIKI['/latest'];assert A.sprawdz() is None   # 404
assert A.sprawdz(api='http://127.0.0.1:1/latest',czas=2) is None   # brak sieci
os.remove(os.path.join(f,'wersja.txt'));assert A.wersja()=='0';wydaj('v0.1');assert A.sprawdz()['wersja']=='0.1'

# pobieranie
wydaj('v2',b'dane');i=A.sprawdz();p=A.pobierz(i);assert open(p,'rb').read()==b'dane';shutil.rmtree(os.path.dirname(p))
assert 'suma' in odmowa(A.pobierz,{**i,'sha256':'0'*64})
odmowa(A.pobierz,{**i,'url':'https://example.com/v2/aplikacja.zip'})
odmowa(A.pobierz,{**i,'url':U+'/dl/nie-ma/aplikacja.zip'})
A.LIMIT,stary=3,A.LIMIT;assert 'za duża' in odmowa(A.pobierz,i);A.LIMIT=stary

# zle paczki: nic nie moze sie zmienic
for zla in ('../x.py','a/../../x.py','/x.py','C:/x.py','C:x.py','..\\x.py','dane\\x.json','python/x.py','Python/x.py','python./x.py','PYTHON~1/x.py',
            'dane/ustawienia.json','DANE/Lupy.json','dane/ceny.json','dane/ostatnie/x.png','.git/config.txt','kopia_przed/x.py','a.exe','a.dll','x.py::$DATA','NUL.txt','Start.bat','MAPA.PY'):
    f=apka();przed=drzewo(f);pisz(TMP,'z.zip',paczka({'mapa.py':b'nowa',zla:b'zlo'}))
    odmowa(A.zainstaluj,os.path.join(TMP,'z.zip'));assert drzewo(f)==przed and not os.path.exists(os.path.join(TMP,'x.py')),zla
pisz(TMP,'z.zip',paczka({'mapa.py':b'nowa','l.py':b'cel'},link='l.py'));f=apka();przed=drzewo(f);odmowa(A.zainstaluj,os.path.join(TMP,'z.zip'));assert drzewo(f)==przed
pisz(TMP,'z.zip',b'to nie zip');odmowa(A.zainstaluj,os.path.join(TMP,'z.zip'));assert drzewo(f)==przed

# udana aktualizacja przez cala droge
NOWE={'pomocnik.pyw':b'nowe','mapa.py':b'nowa mapa','wersja.txt':b'2','dane/runy/nowa.webp':b'obraz','nowy/modul.py':b'm'}
f=apka();wydaj('v2',paczka(NOWE));p=A.pobierz(A.sprawdz());A.zainstaluj(p)
assert drzewo(f)=={**UZYTKOWNIKA,**NOWE} and not os.path.exists(p) and A.sprawdz() is None
k=os.path.join(f,A.KOPIA);assert open(os.path.join(k,'mapa.py'),'rb').read()==b'stara mapa' and sorted(os.listdir(k))==['mapa.py','pomocnik.pyw','wersja.txt']

# blad w srodku: wraca wszystko, takze nowe pliki i foldery znikaja
pisz(TMP,'z.zip',paczka(NOWE));prawdziwy=os.replace
for ktory in range(1,len(NOWE)+1):
    f=apka();przed=drzewo(f);licz=[0]
    def psuj(a,b):
        licz[0]+=1
        if licz[0]==ktory: raise OSError('plik zajęty')
        prawdziwy(a,b)
    os.replace=psuj
    try: assert 'poprzednia wersja' in odmowa(A.zainstaluj,os.path.join(TMP,'z.zip'))
    finally: os.replace=prawdziwy
    assert drzewo(f)==przed and not os.path.exists(os.path.join(f,'nowy')),ktory

# kopia z gita
f=apka();os.mkdir(os.path.join(f,'.git'));przed=drzewo(f);assert A.git_kopia() and 'git' in odmowa(A.zainstaluj,os.path.join(TMP,'z.zip')) and drzewo(f)==przed
assert not A.git_kopia(apka())

# restart ze sciezki ze spacja i &
f=apka();pisz(f,'Start.bat',b'@echo off\r\necho ok> uruchomione.txt\r\n');A.uruchom_ponownie()
for _ in range(100):
    if os.path.exists(os.path.join(f,'uruchomione.txt')): break
    time.sleep(.1)
assert os.path.exists(os.path.join(f,'uruchomione.txt'))
srv.shutdown();time.sleep(.3);shutil.rmtree(TMP,ignore_errors=True)
print('aktualizacja OK')
