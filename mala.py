"""Model zwyklej ekspedycji (na mapie): dobor nagrody i oplacalnosc kamienia. Duza ekspedycja ma osobny model w duza.py.
Oba maja te same funkcje: KROTSZE, wybor, wycena, ocena. Zrodla: ZASADY.md"""
KROTSZE=False   # przepis musi zajac wszystkie kolka; sprawdzone w ksiazce w grze 2026-12-29 (testy/test_mala.py)
PROG=2.5;LOTERIA=25.;GROZNA=.65   # Ex: od ilu kamien sie oplaca, wartosc losowej nagrody, ile zostaje z ceny przy groznej koronie
def wybor(n,korona,dalej=True):
    """najdrozsza nagroda; ta z grozna korona musi byc wyraznie drozsza"""
    q=[(a['cena']*(GROZNA if a['uwaga'] else 1),-i) for i,a in enumerate(n) if a['cena'] and not a['loteria']]
    return -max(q)[1] if q else 0
def wycena(a,kor=None,dalej=True):
    """nagroda -> (oplacalna, wartosc w planie)"""
    v=a['cena'] or (LOTERIA if a['loteria'] else 0);d=v>=PROG;return d,v if d else -2
def ocena(*_): return None   # plan liczy skrzynie i bossa wedlug mapa.EX
