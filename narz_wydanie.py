"""Buduje paczke wydania: python narz_wydanie.py 1.1  (niczego nie wysyla)."""
import os,re,sys,hashlib,zipfile,subprocess
import aktualizacja as A
K=os.path.dirname(os.path.abspath(__file__))
def git(*a): return [x for x in subprocess.run(['git',*a,'-z'],cwd=K,capture_output=True,check=True).stdout.decode('utf8').split('\0') if x]
def pomin(n):
    m=n.lower()
    return m.startswith(('testy/','narz_','.git')) or m in('start.bat','readme.md')
def buduj(w):
    if not re.fullmatch(r'\d+(\.\d+)*',w): sys.exit('Podaj numer wersji, np. 1.1')
    open(os.path.join(K,'wersja.txt'),'w',encoding='utf8',newline='\n').write(w+'\n')
    pliki=sorted({n for n in git('ls-files') if not pomin(n)}|{'wersja.txt'})
    os.makedirs(os.path.join(K,'wydanie'),exist_ok=True);p=os.path.join(K,'wydanie',A.PACZKA)
    with zipfile.ZipFile(p,'w',zipfile.ZIP_DEFLATED) as z:
        for n in pliki: z.write(os.path.join(K,n),n)
    # to samo sprawdzenie co u kolegi: paczka, ktorej nie da sie zainstalowac, nie ma prawa wyjsc
    try:
        with zipfile.ZipFile(p) as z: A.pliki_paczki(z)
        if os.path.getsize(p)>A.LIMIT: raise A.BladAktualizacji('Paczka przekracza limit 30 MB.')
    except A.BladAktualizacji as e: os.remove(p);sys.exit(str(e))
    obce=[n for n in git('ls-files','--others','--exclude-standard') if not pomin(n) and n!='wersja.txt']
    if obce: print('UWAGA, nie ma ich w gicie, więc nie trafiły do paczki:',', '.join(obce))
    zmienione=[n for n in git('diff','--name-only','HEAD') if n!='wersja.txt']
    if zmienione: print('UWAGA, niezacommitowane zmiany są w paczce:',', '.join(zmienione))
    print(f'{p}\nplików: {len(pliki)}, rozmiar: {os.path.getsize(p)} B\nsha256: {hashlib.sha256(open(p,"rb").read()).hexdigest()}')
    print('\nNajpierw commit i push (razem z wersja.txt), potem:')
    print(f'gh release create v{w} wydanie/{A.PACZKA} --repo Nyarko-create/poe2-pomocnik --title "v{w}" --notes "Opis zmian"')
if __name__=='__main__': buduj(sys.argv[1] if len(sys.argv)==2 else '')
