"""Obrazki przedmiotow, ktore maja cene na poe.ninja. Pobierane raz i trzymane tylko na tym komputerze (dane/ikonki)."""
import os,json,time,urllib.request,urllib.parse
from concurrent.futures import ThreadPoolExecutor
from ceny import K,LIGA,GIELDA
KAT=os.path.join(K,'dane','ikonki');SPIS=os.path.join(KAT,'spis.json');SKAD='https://assets.poe.ninja/poe2/items/'
# bilety do Ascendancy: nie ma ich na poe.ninja, cena zalezy od poziomu
BILETY={'Inscribed Ultimatum':'https://cdn.poe2db.tw/image/Art/2DItems/Maps/UltimatumTrialItem.webp','Djinn Barya':'https://cdn.poe2db.tw/image/Art/2DItems/Currency/Sanctum/BalbalaCoin1.webp'}
def _get(u): return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read()
def _spis(t):
    try: return [(i['name'],i['image'],t) for i in json.loads(_get('https://poe.ninja/poe2/api/economy/exchange/current/overview?'+urllib.parse.urlencode({'league':LIGA,'type':t}))).get('items',[]) if str(i.get('image','')).startswith(SKAD)]
    except Exception: return []
def _plik(u): return (u[len(SKAD):] if u.startswith(SKAD) else 'bilet_'+u.split('/')[-1]).replace('/','_').replace('..','_')
def pobierz(wymus=False):
    """-> [(nazwa, plik, dzial)]; spis odswiezany raz na dobe, obrazki tylko nowe"""
    os.makedirs(KAT,exist_ok=True)
    try: s=json.load(open(SPIS,encoding='utf8'))
    except Exception: s=None
    if s and not wymus and time.time()-s['czas']<86400: return s['co']
    with ThreadPoolExecutor(8) as p: q=[x for l in p.map(_spis,GIELDA) for x in l]
    if len(q)<200: return s['co'] if s else []
    q+=[(n,u,'Bilety') for n,u in BILETY.items()]
    def jeden(x):
        f=os.path.join(KAT,_plik(x[1]))
        if not os.path.exists(f):
            try:
                b=_get(x[1])
                if len(b)<500_000: open(f,'wb').write(b)
            except Exception: return None
        return [x[0],_plik(x[1]),x[2]]
    u={x[1]:x for x in q}
    with ThreadPoolExecutor(8) as p: list(p.map(jeden,u.values()))
    co=[r for x in q if (r:=[x[0],_plik(x[1]),x[2]]) and os.path.exists(os.path.join(KAT,r[1]))]
    json.dump(dict(czas=time.time(),co=co),open(SPIS,'w',encoding='utf8'),ensure_ascii=False);return co
