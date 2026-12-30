"""Jakie nagrody da kamien o danych runach, od najdrozszej."""
import json,os
K=os.path.dirname(os.path.abspath(__file__))
KOMB=json.load(open(os.path.join(K,'dane','kombinacje.json'),encoding='utf8'))
# runa w kolku z korona wzmacnia wszystkie potwory odkopane po kamieniu
GROZNE={'bloodletting':'leczenie z ciosów i krwawienie','toxic':'trucizna','vision':'odbija klątwy: bez Despair','arcane':'dodatkowy Energy Shield','momentum':'szybsze potwory','death':'zabite łączą się w silniejsze','rebirth':'potwory mogą wstać po śmierci','time':'zabite wracają jako silniejsze','bond':'więcej silnych potworów'}
DOBRE={'opulent':'więcej rzadkich potworów','wisdom':'więcej doświadczenia'}
LOTERIA=('Unique','Random','Rare Unique','Very Rare Unique','5x Random')
# Boon to stale wzmocnienie postaci, jedno z kazdego rodzaju; nie da sie go sprzedac, wiec nie ma ceny
BOON={"Olroth's Boon":'na stałe: 1 punkt pasywny zestawu broni',"Vorana's Boon":'na stałe: +5% do odporności na żywioły',"Uhtred's Boon":'na stałe: +10 Spirit',"Medved's Boon":'na stałe: 5% więcej życia i many'}
def nagrody(runy,korona,poziom,c,krotsze=False):
    """runy: lista nazw lub None. Zwraca liste slownikow od najdrozszej."""
    g=c['gielda'];ku=c.get('kurs') or {};o=[]
    # zwykla ekspedycja: przepis na wszystkie kolka; duza (krotsze=True): moze miec mniej run, ale kazda wpisana runa musi stac na swoim miejscu
    for k in KOMB:
        r=k['runy']
        if len(r)>len(runy) or not krotsze and len(r)<len(runy) or any(runy[len(r):]) or not any(a<=poziom<=b for a,b in k.get('zak') or [[k['od'],k['do']]]): continue
        if any(a and a!=b and {a,b}!={'bait','power'} for a,b in zip(runy,r)): continue
        p=g.get(k['nazwa']);cena=None;obrot=None
        if p: cena,obrot=p[0]*k['ile'],p[1]
        elif k['zapas'][0]: cena=k['zapas'][0]*{'divine':ku.get('divine',350),'chaos':ku.get('chaos',15),'exalted':1}.get(k['zapas'][1],0)
        kr=r[korona] if korona is not None and korona<len(r) else None
        o.append(dict(nazwa=k['nazwa']+(f" x{k['ile']}" if k['ile']>1 else ''),cena=cena,obrot=obrot,runy=r,fale=len(r)-1,boon=BOON.get(k['nazwa']),loteria=k['nazwa'].startswith(LOTERIA),
            uwaga=GROZNE.get(kr),plus=DOBRE.get(kr)))
    return sorted(o,key=lambda q:-(q['cena'] or (500 if q['boon'] else 0)))   # Boon wysoko, zeby bylo go widac na liscie
