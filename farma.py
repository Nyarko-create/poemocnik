"""Licznik zarobku na mapach i krotkie sciagawki strategii.
Zysk = (stan skrytki po - stan przed) po dzisiejszych cenach + sprzedany sprzet - tablety. Orby zuzyte na mapy licza sie same,
bo znikaja z tej samej zakladki. Zakladki czyta F7, po jednej na nacisniecie."""
import json,os,time
K=os.path.dirname(os.path.abspath(__file__))
PLIK=os.environ.get('POEMOCNIK_FARMA') or (os.path.join(K,'testy','_farma.json') if os.environ.get('POEMOCNIK_TEST') else os.path.join(K,'dane','farma.json'))
CEL=10     # tyle map to sensowna proba, tyle uzyc ma tablet
# nazwa, tablety na mape, kroki. Zrodla i data: ZASADY.md
STRATEGIE={
'abyss':('Abyss',('Irradiated','Abyss','Abyss'),['Mapa T15 z 6 modami, w środku Irradiated i dwa Abyss Tablety.','Zamykaj wszystkie szczeliny, wabiąc potwory w Contagion.','Gdy otworzy się Abyssal Depths, zejdź tam: stamtąd są najlepsze Omeny i zaproszenia.','Zaproszenia sprzedaj, nie musisz bić bossa.']),
'mieszana':('Delirium i Abyss',('Delirium','Abyss','Ritual'),['Mapa T15 z 6 modami, po jednym tablecie Delirium, Abyss i Ritual.','Wejdź w mgłę i idź do przodu, nie wracaj po pojedyncze potwory.','Szczeliny Abyss zamykaj po drodze.','Ritual zostaw na koniec i policz nagrody przez F7.']),
'breach':('Breach',('Breach','Breach','Breach'),['Mapa T15 z 6 modami i trzy Breach Tablety.','Otwórz Breach i biegaj po brzegu, żeby rósł jak najdłużej.','Zbieraj Hiveblood i Katalizatory.','Wykup drzewko Breach, bez niego zysk jest dużo mniejszy.']),
'ritual':('Ritual',('Ritual','Ritual','Ritual'),['Mapa T15 z 6 modami i trzy Ritual Tablety.','Najpierw wyczyść okolicę ołtarza, potem go włącz.','Zrób wszystkie ołtarze, dopiero potem wydaj Tribute.','F7 pokaże najcenniejszą nagrodę. Drogą rzecz odłóż, jeśli Cię nie stać.']),
'ekspedycja':('Ekspedycja',('Expedition','Expedition','Expedition'),['Mapa T15 z 6 modami i trzy Expedition Tablety.','Obejdź teren i naciskaj F9, aż plan będzie pełny.','Postaw ładunki według planu.','Drogie kamienie rób zawsze, groźne korony pomijaj.']),
'inna':('Inna',(),['Graj po swojemu, licznik działa tak samo.','Koszt tabletów dopisz sam przez „Zarobek ze sprzętu”, na minusie.'])}
def nowa(st): return dict(strategia=st,faza='przed',przed=[],po=[],mapy=0,sprzet=0,suma=0.,od=None,ostatnio=None)
def _pod(a,b):
    """podobienstwo zakladek: ta sama zakladka przeczytana drugi raz zastepuje poprzednia"""
    a,b=set(a),set(b);return len(a&b)/max(1,len(a|b))
def koszt_mapy(st,c):
    """tablety na jedna mape w Ex (srednia cena niebieskiego tabletu / 10 uzyc)"""
    c=c or {};s=0.
    for n in STRATEGIE[st][1]:
        v={u[2]:u[3] for u in c.get('unikaty',[]) if u[0]==n+' Tablet'};s+=(v.get('Magic') or (min(v.values()) if v else 0))/CEL
    return s
def cena(n,c):
    g=(c or {}).get('gielda',{}).get(n);k=(c or {}).get('kurs') or {}
    return {'Exalted Orb':1.,'Divine Orb':k.get('divine'),'Chaos Orb':k.get('chaos')}.get(n) or (g[0] if g else 0.)
class Farma:
    def __init__(s):
        try: d=json.load(open(PLIK,encoding='utf8'))
        except Exception: d={}
        s.lista=d.get('lista',[]);s.teraz=d.get('teraz');s.strategia=d.get('strategia','abyss')
        if s.strategia not in STRATEGIE: s.strategia='abyss'
        t=s.teraz
        if t and t.get('od'): t['suma']+=max(0,(t.get('ostatnio') or t['od'])-t['od']);t['od']=None   # program byl wylaczony: ta przerwa sie nie liczy
    def zapisz(s):
        os.makedirs(os.path.dirname(PLIK),exist_ok=True);json.dump(dict(lista=s.lista,teraz=s.teraz,strategia=s.strategia),open(PLIK+'.tmp','w',encoding='utf8'),ensure_ascii=False,indent=1);os.replace(PLIK+'.tmp',PLIK)
    @property
    def faza(s): return s.teraz['faza'] if s.teraz else None
    def wybierz(s,st): s.strategia=st;s.zapisz()
    def zacznij(s): s.teraz=nowa(s.strategia);s.zapisz()
    def przerwij(s): s.teraz=None;s.zapisz()
    def skan(s,rzeczy):
        """zakladka z F7 -> liczba zapamietanych zakladek albo None, gdy teraz nie zbieramy"""
        if s.faza not in('przed','po'): return None
        z={}
        for q in rzeczy: z[q['nazwa']]=z.get(q['nazwa'],0)+q['ile']
        l=s.teraz[s.faza];j=next((i for i,x in enumerate(l) if _pod(x,z)>=.6),None)
        if j is None: l.append(z)
        else: l[j]=z
        s.zapisz();return len(l)
    def graj(s,t=None): x=s.teraz;x['faza']='gra';x['od']=x['ostatnio']=t or time.time();s.zapisz()
    def pauza(s,t=None):
        x=s.teraz;t=t or time.time()
        if x['od']: x['suma']+=t-x['od'];x['od']=None
        else: x['od']=x['ostatnio']=t
        s.zapisz()
    def mapa(s,t=None):
        """kolejna skonczona mapa -> liczba albo None, gdy licznik nie dziala"""
        if s.faza!='gra': return None
        x=s.teraz;t=t or time.time()
        if x['od'] is None: x['od']=t   # mapa konczy pauze
        x['mapy']+=1;x['ostatnio']=t;s.zapisz();return x['mapy']
    def koniec(s,t=None):
        x=s.teraz
        if x['od']: x['suma']+=(t or time.time())-x['od'];x['od']=None
        x['faza']='po';s.zapisz()
    def czas(s,t=None): x=s.teraz;return x['suma']+((t or time.time())-x['od'] if x['od'] else 0)
    def braki(s):
        """ile zakladek sprzed grania nie ma jeszcze w stanie po"""
        x=s.teraz;return sum(max((_pod(a,b) for b in x['po']),default=0)<.3 for a in x['przed'])
    def wynik(s,c):
        """-> dict(zysk, lup, tablety, godz, na_godz)"""
        x=s.teraz;r={}
        for z,l in((-1,x['przed']),(1,x['po'])):
            for q in l:
                for n,i in q.items(): r[n]=r.get(n,0)+z*i
        if not x['po'] or not x['przed']: r={}
        lup=sum(i*cena(n,c) for n,i in r.items());tab=x['mapy']*koszt_mapy(x['strategia'],c);z=lup+x['sprzet']-tab;g=s.czas()/3600
        return dict(zysk=z,lup=lup,sprzet=x['sprzet'],tablety=tab,godz=g,na_godz=z/g if g>.01 else 0.,co=sorted(((n,i,i*cena(n,c)) for n,i in r.items() if i),key=lambda q:-abs(q[2])))
    def zapisz_wynik(s,c):
        w=s.wynik(c);x=s.teraz;s.lista.append(dict(strategia=x['strategia'],mapy=x['mapy'],godz=w['godz'],zysk=w['zysk'],czas=time.time()));s.teraz=None;s.zapisz();return w
    def porownanie(s):
        """[(strategia, Ex na godzine, mapy, pomiary)] od najlepszej"""
        d={}
        for e in s.lista: q=d.setdefault(e['strategia'],[0,0,0,0]);q[0]+=e['zysk'];q[1]+=e['godz'];q[2]+=e['mapy'];q[3]+=1
        return sorted(((k,z/g if g>.01 else 0.,m,n) for k,(z,g,m,n) in d.items()),key=lambda q:-q[1])
