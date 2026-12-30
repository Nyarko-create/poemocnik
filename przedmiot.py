"""Cena przedmiotu ze skopiowanego opisu (Ctrl+C w grze). Na rynek ida tylko nazwa bazy i liczby do porownania."""
import re,json,urllib.parse
import waystone,doradca
from ceny import LIGA
# statystyki, ktore podnosza cene; id ze strony handlu
STATY=[(r'\+(\d+)[^%\n]*to Level of all Spell Skills','explicit.stat_124131830','poziom wszystkich czarów'),
(r'\+(\d+)[^%\n]*% to all Elemental Resistances','explicit.stat_2901986750','wszystkie odporności'),
(r'\+(\d+)[^%\n]*% to Fire Resistance','explicit.stat_3372524247','ogień'),(r'\+(\d+)[^%\n]*% to Cold Resistance','explicit.stat_4220027924','zimno'),
(r'\+(\d+)[^%\n]*% to Lightning Resistance','explicit.stat_1671376347','błyskawice'),(r'\+(\d+)[^%\n]*% to Chaos Resistance','explicit.stat_2923486259','chaos'),
(r'(\d+)[^%\n]*% increased Cast Speed','explicit.stat_2891184298','Cast Speed'),(r'(\d+)[^%\n]*% increased Spell Damage','explicit.stat_2974417149','Spell Damage'),
(r'\+(\d+)[^%\n]*to maximum Life','explicit.stat_3299347043','życie'),(r'\+(\d+)[^%\n]*to maximum Mana','explicit.stat_1050105434','mana'),
(r'\+(\d+)[^%\n]*to Spirit','explicit.stat_3981240776','Spirit'),(r'\+(\d+)[^%\n]*to maximum Energy Shield','explicit.stat_3489782002','Energy Shield'),
(r'(\d+)[^%\n]*% increased maximum Energy Shield','explicit.stat_2482852589','% Energy Shield')]
KLASY={'Rings':'accessory.ring','Amulets':'accessory.amulet','Belts':'accessory.belt','Body Armours':'armour.chest','Gloves':'armour.gloves','Boots':'armour.boots','Helmets':'armour.helmet','Shields':'armour.shield','Foci':'armour.focus','Staves':'weapon.staff','Wands':'weapon.wand',
'One Hand Swords':'weapon.onesword','Two Hand Swords':'weapon.twosword','One Hand Axes':'weapon.oneaxe','Two Hand Axes':'weapon.twoaxe','One Hand Maces':'weapon.onemace','Two Hand Maces':'weapon.twomace','Quarterstaves':'weapon.warstaff','Spears':'weapon.spear','Flails':'weapon.flail','Bows':'weapon.bow','Crossbows':'weapon.crossbow','Sceptres':'weapon.sceptre','Claws':'weapon.claw','Daggers':'weapon.dagger','Talismans':'weapon.talisman',
'Bucklers':'armour.buckler','Quivers':'armour.quiver','Jewels':'jewel','Life Flasks':'flask.life','Mana Flasks':'flask.mana','Charms':'flask.charm'}
def baza(p):
    """baza znana rynkowi albo None. Niebieskie przedmioty maja w opisie tylko pelna nazwe ('Mystic Sapphire of Energy'), a rynek odrzuca ja jako typ"""
    if p['rzad']!='Magic': return p['baza'].replace('Superior ','')
    m=re.search(r"(?:Time-Lost )?\b(?:Ruby|Emerald|Sapphire|Diamond)\b(?! Charm)|\w+ (?:Life|Mana) Flask|\w+ Charm\b",p['nazwa']) if p['klasa'] in('Jewels','Life Flasks','Mana Flasks','Charms') else None
    return m[0] if m else None
def link(q): return f'https://www.pathofexile.com/trade2/search/poe2/{urllib.parse.quote(LIGA)}?q='+urllib.parse.quote(json.dumps(q,separators=(',',':')))
def _pyt(typ=None,nazwa=None,kat=None,rzad=None,staty=(),mapa=()):
    q={'status':{'option':'securable'},'stats':[{'type':'and','filters':[{'id':i,'value':{'min':m}} for i,m in staty]}],'filters':{}}
    if typ: q['type']=typ
    if nazwa: q['name']=nazwa
    tf={}
    if kat: tf['category']={'option':kat}
    if rzad: tf['rarity']={'option':rzad}
    if tf: q['filters']['type_filters']={'filters':tf}
    if mapa: q['filters']['map_filters']={'filters':{k:{'min':v} for k,v in mapa}}
    return {'query':q,'sort':{'price':'asc'}}
def _zap(*a,**k): return link(_pyt(*a,**k))
MAPA=[('map_bonus','Waystone Drop Chance'),('map_iir','Item Rarity'),('map_packsize','Pack Size'),('map_rare_monsters','Monster Rarity'),('map_magic_monsters','Monster Effectiveness')]
def czytaj(t):
    t=t.replace('\r','');l=[x.strip() for x in t.split('\n') if x.strip()]
    if not l or not l[0].startswith('Item Class:'): return None
    g=lambda k:next((x.split(':',1)[1].strip() for x in l if x.startswith(k+':')),'')
    i=next((n for n,x in enumerate(l) if x.startswith('Rarity:')),0);nag=[]
    for x in l[i+1:]:
        if x.startswith('---'): break
        nag.append(x)
    st=re.match(r'([\d,.\s]+)/',g('Stack Size'));ile=int(re.sub(r'\D','',st[1])) if st else 1
    return dict(klasa=g('Item Class'),rzad=g('Rarity'),nazwa=nag[0] if nag else '?',baza=nag[1] if len(nag)>1 else (nag[0] if nag else ''),ile=ile,tekst=t,nieznany='Unidentified' in t)
def wycen(t,c,profil=None,moja=()):
    """-> dict(tytul, cena, razem, opis, link) albo None"""
    p=czytaj(t)
    if not p: return None
    n=p['nazwa'];g=c['gielda'].get(n)
    if g:
        o='Sprzedasz na Currency Exchange u Ange.'
        if g[1]<1500: o+=' Mały obrót, cena niepewna.'
        return dict(tytul=n,cena=g[0],razem=g[0]*p['ile'],ile=p['ile'],opis=o,link=None)
    if p['rzad']=='Unique':
        w=[u for u in c['unikaty'] if u[0]==n and u[1]==p['baza']] or [u for u in c['unikaty'] if u[0]==n]
        if p['nieznany'] or not w:
            w=[u for u in c['unikaty'] if u[1]==p['baza'].replace('Superior ','') or u[1]==n]
            if w: return dict(tytul=f'Niezidentyfikowany unikat: {n}',cena=None,razem=None,ile=1,opis='Możliwe: '+', '.join(f'{u[0]} {u[3]:g} Ex' for u in sorted(w,key=lambda u:-u[3])[:5]),link=None)
            return dict(tytul=n,cena=None,razem=None,ile=1,opis='Unikat.',link=_zap(p['baza'],n),pyt=[_pyt(p['baza'],n)])
        w.sort(key=lambda u:u[3]);x=w[0]
        return dict(tytul=n,cena=x[3],razem=x[3],ile=1,opis=f'Ofert: {x[4]}.'+(' Tani, oddaj handlarzowi.' if x[3]<=1.5 else ' Merchant\'s Tab, sprawdź jeszcze statystyki.')+(f' Są warianty do {w[-1][3]:g} Ex.' if len(w)>1 and w[-1][3]>x[3]*1.5 else ''),link=_zap(p['baza'],n))
    m=re.search(r'(\w+ Tablet)\b',n+' '+p['baza']) if 'Tablet' in p['klasa'] or 'Tablet' in p['baza'] else None
    if m:
        w=[u for u in c['unikaty'] if u[0]==m[1]];uz=re.search(r'(\d+)\D*uses? remaining',t)
        ex=[u for u in w if u[2]==p['rzad']] or w
        if ex: return dict(tytul=f'{m[1]} ({p["rzad"]})',cena=min(u[3] for u in ex),razem=min(u[3] for u in ex),ile=1,opis='Średnia dla pełnych tabletów.'+(f' Zostało użyć: {uz[1]}.' if uz else ''),link=_zap(m[1],rzad=p['rzad'].lower()),porady=doradca.tablet(m[1].split()[0],p['rzad'],t,c,moja))
    w=re.search(r'Waystone \(Tier (\d+)\)',t)
    if w:
        ma=[(k,int(int(x[1])*.85)) for k,o in MAPA if (x:=re.search(o+r': \+?(\d+)',t))];r=p['rzad'].lower()
        return dict(tytul=w[0],cena=None,razem=None,ile=1,**_waystone(t,profil,p['rzad'],c),link=_zap(w[0],rzad=r,mapa=ma),pyt=[_pyt(w[0],rzad=r,mapa=ma)]+([_pyt(w[0],rzad=r)] if ma else []),luz='Zwykła cena tego Tier, takich samych nie ma.')
    if p['baza'] in('Inscribed Ultimatum','Djinn Barya') or n in('Inscribed Ultimatum','Djinn Barya'):   # cena zalezy od poziomu obszaru
        q=_pyt(p['baza'] if 'Ultimatum' in p['baza'] or 'Barya' in p['baza'] else n);l=re.search(r'Area Level: (\d+)',t)
        if l: q['query']['filters']['misc_filters']={'filters':{'area_level':{'min':int(l[1]),'max':int(l[1])}}}
        return dict(tytul=n,cena=None,razem=None,ile=1,opis='Bilet do Ascendancy.'+(f' Poziom {l[1]}.' if l else ''),link=link(q),pyt=[q])
    # rzadkie i magiczne: 3 najlepsze znane statystyki, 85% wartosci
    zn=[]
    for r,i,o in STATY:
        x=[int(v) for v in re.findall(r,'\n'.join(q for q in t.split('\n') if '(rune)' not in q and 'Requires' not in q))]
        if x:
            tier=re.search(r'Tier: (\d+)[^\n]*\n[^\n]*'+r,t);zn.append((int(tier[1]) if tier else 5,i,max(1,int(max(x)*.85)),o,max(x)))
    zn.sort();zn=zn[:3]
    if zn and p['klasa'] in KLASY:
        return dict(tytul=f'{n} ({p["baza"]})',cena=None,razem=None,ile=1,opis='Najlepsze: '+', '.join(f'{z[3]} {z[4]}' for z in zn)+'.',link=_zap(kat=KLASY[p['klasa']],staty=[(z[1],z[2]) for z in zn]),rzadki=t)
    if p['rzad']=='Normal': return dict(tytul=n,cena=None,razem=None,ile=1,opis='Biała baza.',link=_zap(p['baza'].replace('Superior ',''),rzad='normal'),pyt=[_pyt(p['baza'].replace('Superior ',''),rzad='normal')])
    return dict(tytul=f'{n} ({p["baza"]})',cena=None,razem=None,ile=1,opis='Nie ma w nim znanych cennych statystyk.',link=_zap(p['baza']) if p['rzad']=='Rare' else None,**({'rzadki':t} if p['rzad'] in('Rare','Magic') and not p['nieznany'] else {}))
def _waystone(t,profil,rzad='Rare',c=None):
    r=waystone.ocen(t,profil) or dict(werdykt='uwazaj',opis='Nie umiem przeczytać tej mapy.',zle=[],dobre=[],nieznane=[],wskrzeszenia=None);w=r['wskrzeszenia']
    return dict(porady=doradca.mapa(t,r,rzad,c),werdykt=r['werdykt'],zle=[list(z) for z in r['zle']],opis=' '.join(filter(None,[f'Wskrzeszenia: {w}.' if w is not None and w>1 else 'Brak wskrzeszeń.' if w==0 and not any('wskrzesze' in z[1] for z in r['zle']) else '','Zyskujesz: '+', '.join(r['dobre'])+'.' if r['dobre'] else '','Nie znam: '+'; '.join(r['nieznane'])+'.' if r['nieznane'] else '','' if r['zle'] else r['opis']])))
