"""Licznik lupow z ekspedycji i wagi skrzyn liczone z wlasnych danych gracza."""
import json,os,re,time
import numpy as np
PLIK=os.environ.get('POEMOCNIK_LUPY') or os.path.join(os.path.dirname(os.path.abspath(__file__)),'dane','lupy.json')
WZOR=(1.5,14.,30.)   # skrzynia, zlota, boss w Ex: zalozenia, od ktorych zaczynamy
OD=10                # tyle zapisanych ekspedycji trzeba, zeby plan uzyl danych gracza
SILA=10              # zalozenia waza tyle, co 10 ekspedycji
baza=lambda n:re.sub(r' x\d+$','',n)
zl=lambda o:bool(o.get('zloto')) or o.get('rodzaj')=='waluta+'
def nowa(): return dict(rzeczy=[],skrzynie=0,zlote=0,boss=0,nagrody=[])
class Lupy:
    def __init__(s):
        try: d=json.load(open(PLIK,encoding='utf8'))
        except Exception: d={}
        s.lista=d.get('lista',[]);s.teraz={**nowa(),**d.get('teraz',{})}
    def zapisz(s):
        os.makedirs(os.path.dirname(PLIK),exist_ok=True);json.dump(dict(lista=s.lista,teraz=s.teraz),open(PLIK+'.tmp','w',encoding='utf8'),ensure_ascii=False,indent=1);os.replace(PLIK+'.tmp',PLIK)
    def dodaj(s,nazwa,cena,ile=1,nr=None):
        """ta sama rzecz drugi raz zwieksza liczbe; rzadkie przedmioty (nr) sa osobno"""
        for r in s.teraz['rzeczy']:
            if r['nazwa']==nazwa and nr is None and r.get('nr') is None: r['ile']+=ile;r['cena']=cena if cena is not None else r['cena'];break
        else: s.teraz['rzeczy'].append(dict(nazwa=nazwa,cena=cena,ile=ile,nr=nr))
        s.zapisz()
    def cena(s,nr,cena):
        for e in [s.teraz]+s.lista[-3:]:
            for r in e['rzeczy']:
                if r.get('nr')==nr: r['cena']=cena
        s.zapisz()
    def z_planu(s,ob,duza=False):
        """ile skrzyn i jakie nagrody byly na trasie"""
        t=[o for o in ob if o.get('trasa')];s.teraz.update(duza=bool(duza),skrzynie=sum(o['typ']=='skrzynia' and not zl(o) for o in t),zlote=sum(o['typ']=='skrzynia' and zl(o) for o in t),boss=int(not duza and any(o['typ']=='boss' for o in t)),
            nagrody=[o['nag'][o['j']]['nazwa'] for o in t if o['typ']=='kamien' and o.get('nag')]);s.zapisz()
    def zakoncz(s): s.lista.append({**s.teraz,'czas':time.time()});s.teraz=nowa();s.zapisz()
    @staticmethod
    def suma(e): return sum((r['cena'] or 0)*r['ile'] for r in e['rzeczy'])
    @staticmethod
    def reszta(e):
        """lup bez nagrod z kamieni"""
        n={baza(x) for x in e['nagrody']};return sum((r['cena'] or 0)*r['ile'] for r in e['rzeczy'] if r['nazwa'] not in n)
    def wagi(s):
        """srednia wartosc skrzyni, zlotej i bossa: zalozenia poprawiane kazda zapisana ekspedycja"""
        w=np.array(WZOR);e=[x for x in s.lista if not x.get('duza') and (x['skrzynie'] or x['zlote'] or x['boss'])]
        if len(e)<OD: return tuple(w)   # jeden szczesliwy Divine nie moze zmienic planu
        X=np.array([[x['skrzynie'],x['zlote'],x['boss']] for x in e],float);y=np.array([s.reszta(x) for x in e]);t=np.array([10.,1.,1.])
        K=np.diag(SILA*t**2);w=np.linalg.solve(X.T@X+K,X.T@y+K@w);return tuple(float(max(0,v)) for v in w)
