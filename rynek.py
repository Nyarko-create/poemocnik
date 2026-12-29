"""Oferty podobnych przedmiotow z oficjalnego rynku. Jedno sprawdzenie to najwyzej 2 szukania i 1 pobranie ofert.
Rynek pozwala na 30 szukan w 5 minut, a po przekroczeniu blokuje na pol godziny, dlatego zatrzymujemy sie na 20."""
import json,os,re,math,time,threading,urllib.request,urllib.parse,urllib.error
from ceny import LIGA
from przedmiot import czytaj,link,baza,KLASY
STATY=os.path.join(os.path.dirname(os.path.abspath(__file__)),'dane','staty.json')
A='https://www.pathofexile.com/api/trade2/';UA={'User-Agent':'poemocnik/1.0','Content-Type':'application/json'}
WAL={'alch':'Orb of Alchemy','vaal':'Vaal Orb','regal':'Regal Orb','annul':'Orb of Annulment','chance':'Orb of Chance','aug':'Orb of Augmentation','transmute':'Orb of Transmutation','mirror':'Mirror of Kalandra','greater-exalted-orb':'Greater Exalted Orb','perfect-exalted-orb':'Perfect Exalted Orb','greater-chaos-orb':'Greater Chaos Orb','perfect-chaos-orb':'Perfect Chaos Orb','gcp':"Gemcutter's Prism",'artificers':"Artificer's Orb"}
class Limit(Exception): pass
class Odrzucone(Exception): """rynek nie przyjal zapytania (400): takiego typu albo filtra nie zna"""
_czasy=[];_stop=[0.];_pam={};_l=threading.Lock()
def _http(u,d=None):
    try: return json.load(urllib.request.urlopen(urllib.request.Request(A+u,json.dumps(d).encode() if d else None,UA),timeout=15))
    except urllib.error.HTTPError as e:
        if e.code==429: _stop[0]=time.time()+int(e.headers.get('Retry-After') or 60);raise Limit
        if e.code==400: raise Odrzucone(json.dumps(d,ensure_ascii=False)) from None
        raise
def _szukaj(q):
    t=time.time();_czasy[:]=[x for x in _czasy if t-x<300]
    if t<_stop[0] or len(_czasy)>=20 or len([x for x in _czasy if t-x<10])>=4: raise Limit
    _czasy.append(t);return _http('search/poe2/'+urllib.parse.quote(LIGA),q)
def w_ex(p,c):
    k={'exalted':1,**c['kurs']}.get(p['currency']) or (c['gielda'].get(WAL.get(p['currency'],''),[None])[0])
    return p['amount']*k if k else None
def wybierz(v):
    """cena, przy ktorej stoi kilka ofert: pomija podejrzanie tanie poczatki"""
    v=sorted(v)
    if len(v)<4: return v[0] if v else None
    for i in range(min(3,len(v)-2)):
        if v[i+2]<=v[i]*1.5: return v[i]
    return v[2]
_norm=lambda t:re.sub(r'[+-]?\d+(?:\.\d+)?','#',re.sub(r'\([\d.\-+ ]+\)','',t)).replace('+#','#').strip().lower()
def _staty():
    """opisy statystyk ze strony handlu: tresc -> id, odswiezane co tydzien"""
    try:
        if time.time()-os.path.getmtime(STATY)<7*86400: return json.load(open(STATY,encoding='utf8'))
    except Exception: pass
    m={}
    for g in _http('data/stats')['result']:
        if g['id']!='explicit': continue
        for e in g['entries']: m.setdefault(_norm(re.sub(r'\[([^\]|]*\|)?([^\]]*)\]',r'\2',e['text'])),e['id'])
    json.dump(m,open(STATY,'w',encoding='utf8'));return m
def rzadki(t,m):
    """pytania o rzadki przedmiot: ta sama baza albo rodzaj i wiekszosc jego statystyk"""
    p=czytaj(t);k=p['klasa'];zbroja=KLASY.get(k,'').startswith('armour');bron='weapon' in KLASY.get(k,'') or 'Damage: ' in t;f=[];wid=set();wb=False
    for x in t.replace('\r','').split('\n'):
        x=x.strip()
        wb='Implicit Modifier' in x if x[:1]=='{' else wb and x[:3]!='---'   # cechy wbudowane w baze ma kazdy taki przedmiot
        if wb: continue
        if not x or x[0]=='{' or re.search(r'\((implicit|rune|enchant)\)',x): continue
        x=re.sub(r'\s*\((crafted|fractured|desecrated|augmented)\)','',x);n=_norm(x)
        if zbroja and re.search(r'(armour|evasion rating|energy shield)$|(armour|evasion|energy shield) and ',n): continue   # liczy sie suma na zbroi
        i=(zbroja or bron) and m.get(n+' (local)') or m.get(n);v=re.findall(r'\d+(?:\.\d+)?',re.sub(r'\([\d.\-+ ]+\)','',x))
        if i and v and i not in wid: wid.add(i);a=sum(map(float,v))/len(v);f.append({'id':i,'value':{'min':round(a*.85,1) if a>3 else a}})
    if not f: return []
    fil={'type_filters':{'filters':{'rarity':{'option':p['rzad'].lower()}}}}
    typ=baza(p) if k in('Rings','Amulets','Belts','Jewels','Life Flasks','Mana Flasks','Charms') or k not in KLASY else None
    if not typ and k in KLASY: fil['type_filters']['filters']['category']={'option':KLASY[k]}
    e={}
    for a,o in (('es','Energy Shield'),('ev','Evasion Rating'),('ar','Armour')):
        if zbroja and (x:=re.search('^'+o+r': (\d+)',t,re.M)): e[a]={'min':int(int(x[1])*.85)}
    if e: fil['equipment_filters']={'filters':e}
    def q(ile):
        d={'status':{'option':'securable'},'filters':fil,'stats':[{'type':'and','filters':f} if ile==len(f) else {'type':'count','value':{'min':ile},'filters':f}]}
        if typ: d['type']=typ
        return {'query':d,'sort':{'price':'asc'}}
    n=len(f);return [q(n)]+([q(max(2,math.ceil(n*.65)) if n>2 else 1)] if n>1 else [])
def oferty(pytania,c):
    """pytania: od najdokladniejszego -> dict(cena, ceny, ile, nr) albo None, gdy nic nie ma"""
    kl=json.dumps(pytania,sort_keys=True)
    with _l:
        if kl in _pam and time.time()-_pam[kl][0]<600: return _pam[kl][1]
        w=None
        for nr,q in enumerate(pytania[:2]):
            d=_szukaj(q)
            if d.get('result') and (len(d['result'])>=3 or nr==len(pytania[:2])-1):
                r=_http('fetch/'+','.join(d['result'][:10])+'?query='+d['id'])['result'];kto={}
                for x in r:
                    l=(x or {}).get('listing') or {};p=l.get('price');e=w_ex(p,c) if p else None;a=(l.get('account') or {}).get('name')
                    if e and a not in kto: kto[a]=e
                v=sorted(kto.values())
                if v: w=dict(cena=wybierz(v),ceny=v[:5],ile=d.get('total',len(v)),nr=nr,link=link(q))
                break
        _pam[kl]=(time.time(),w);return w
