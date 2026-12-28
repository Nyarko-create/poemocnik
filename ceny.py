"""Ceny z poe.ninja w Exalted, zapisywane na dysku na 30 minut."""
import json,os,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
K=os.path.dirname(os.path.abspath(__file__));PLIK=os.path.join(K,'dane','ceny.json')
LIGA='Conquerors of Wraeclast'
GIELDA='Currency Fragments Abyss UncutGems LineageSupportGems Essences SoulCores Idols Runes Ritual Expedition Delirium Breach Verisium'.split()
SKRZYNIE='UniqueWeapons UniqueArmours UniqueAccessories UniqueFlasks UniqueCharms UniqueJewels PrecursorTablets'.split()
def _j(sc,t):
    u=f'https://poe.ninja/poe2/api/economy/{sc}/overview?'+urllib.parse.urlencode({'league':LIGA,'type':t})
    try: return json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20))
    except Exception: return None
def _pobierz():
    c,u,kurs={},[],{}
    with ThreadPoolExecutor(8) as p:
        a=[p.submit(_j,'exchange/current',t) for t in GIELDA];b=[p.submit(_j,'stash/current/item',t) for t in SKRZYNIE]
        for f in a:
            d=f.result()
            if not d: continue
            ex=d['core']['rates'].get('exalted',0);kurs=kurs or {'divine':ex,'chaos':ex/max(d['core']['rates'].get('chaos',1),1e-9)}
            n={i['id']:i['name'] for i in d.get('items',[])+d['core']['items']}
            for l in d['lines']: c[n.get(l['id'],l['id'])]=[round(l['primaryValue']*ex,2),round((l.get('volumePrimaryValue') or 0)*ex)]
        for f,t in zip(b,SKRZYNIE):
            d=f.result()
            if not d: continue
            ex=d['core']['rates'].get('exalted',0)
            for l in d['lines']: u.append([l['name'],l.get('baseType') or '',l.get('variant') or l.get('corruptedVariant') or '',round(l['primaryValue']*ex,1),l.get('listingCount') or 0,t])
    return dict(czas=time.time(),gielda=c,unikaty=u,kurs=kurs)
def ceny(wymus=False):
    s=None
    if os.path.exists(PLIK):
        try: s=json.load(open(PLIK,encoding='utf8'))
        except Exception: s=None
    if s and not wymus and time.time()-s['czas']<1800: return s
    n=_pobierz()
    if s:   # dzial, ktory sie nie pobral, zachowuje poprzednie ceny
        d={q[5] for q in n['unikaty']};n=dict(czas=n['czas'],ok=len(n['gielda']),gielda={**s['gielda'],**n['gielda']},unikaty=n['unikaty']+[q for q in s['unikaty'] if q[5] not in d],kurs=n['kurs'] or s['kurs'])
    if n.pop('ok',len(n['gielda']))>200: json.dump(n,open(PLIK,'w',encoding='utf8'));return n
    return s or {**n,'czas':0}   # bez internetu: czas 0, zeby program probowal dalej co 5 minut
if __name__=='__main__':
    d=ceny(True);print(len(d['gielda']),'na gieldzie',len(d['unikaty']),'unikatow i tabletow',d['kurs'])
