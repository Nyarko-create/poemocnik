"""Jakie nagrody da kamien o danych runach, od najdrozszej."""
import json,os
K=os.path.dirname(os.path.abspath(__file__))
KOMB=json.load(open(os.path.join(K,'dane','kombinacje.json'),encoding='utf8'))
# runa w kolku z korona wzmacnia wszystkie potwory odkopane po kamieniu
GROZNE={'bloodletting':'leczenie z ciosów i krwawienie','toxic':'trucizna','vision':'odbija klątwy: bez Despair','arcane':'dodatkowy Energy Shield','momentum':'szybsze potwory','death':'zabite łączą się w silniejsze','rebirth':'potwory mogą wstać po śmierci','time':'zabite wracają jako silniejsze','bond':'więcej silnych potworów'}
DOBRE={'opulent':'więcej rzadkich potworów','wisdom':'więcej doświadczenia'}
LOTERIA=('Unique','Random','Rare Unique')
def nagrody(runy,korona,poziom,c):
    """runy: lista nazw lub None. Zwraca liste slownikow od najdrozszej."""
    g=c['gielda'];ku=c.get('kurs') or {};o=[]
    # kamien z 3 kolkami ma w tabeli nagrody tylko do poziomu 74, a w duzej trafia sie i wyzej: wtedy najblizszy znany poziom
    z=[(k['od'],k['do']) for k in KOMB if len(k['runy'])==len(runy)]
    if z: poziom=min(max(poziom,min(a for a,_ in z)),max(b for _,b in z))
    for k in KOMB:
        r=k['runy']
        if len(r)!=len(runy) or not k['od']<=poziom<=k['do']: continue
        if any(a and a!=b and {a,b}!={'bait','power'} for a,b in zip(runy,r)): continue
        p=g.get(k['nazwa']);cena=None;obrot=None
        if p: cena,obrot=p[0]*k['ile'],p[1]
        elif k['zapas'][0]: cena=k['zapas'][0]*{'divine':ku.get('divine',350),'chaos':ku.get('chaos',15),'exalted':1}.get(k['zapas'][1],0)
        kr=r[korona] if korona is not None else None
        o.append(dict(nazwa=k['nazwa']+(f" x{k['ile']}" if k['ile']>1 else ''),cena=cena,obrot=obrot,runy=r,loteria=k['nazwa'].startswith(LOTERIA),
            uwaga=GROZNE.get(kr),plus=DOBRE.get(kr)))
    return sorted(o,key=lambda q:-(q['cena'] or 0))
