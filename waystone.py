"""Czy mapa (Waystone) ze skopiowanego opisu (Ctrl+C) jest bezpieczna dla postaci. Lista modow: poe2db.tw/us/Waystones.

Kazdy grozny mod ma wage 1-3 (3 = bardzo grozny) wedlug profilu. Progi werdyktu sa szacunkiem:
  'nie'    - suma wag >= 8 albo co najmniej dwa mody o wadze 3,
  'uwazaj' - jakis mod o wadze >= 2 albo suma >= 3 albo nierozpoznana linia albo mapa niezidentyfikowana,
  'dobra'  - reszta.
Do sumy wchodza tez: malo wskrzeszen (0 -> 2, 1 -> 1) i kilka modow na obrazenia naraz (3 lub wiecej -> +2).

Profil to slownik: klucz reguly -> waga (int) albo progi ((od_wartosci, waga), ...). Brak klucza = mod obojetny.
ocen(t) uzywa PROFIL (Lich, Energy Shield, obrazenia chaosem w czasie), ocen(t, OGOLNY) profilu neutralnego,
profil_z({'klucz': waga}) daje OGOLNY z wlasnymi zmianami."""
import re

# profil ogolny, bez zalozen o buildzie (wszystkie wagi: szacunek)
OGOLNY={'maks_odp':((0,2),(5,3)),'penetracja':((0,2),(12,3)),'ekstra_ogien':((0,1),(15,2)),'ekstra_zimno':((0,1),(15,2)),
'ekstra_blysk':((0,1),(15,2)),'ekstra_chaos':((0,1),(15,2)),'obrazenia':((0,1),(15,2)),'szybkosc':2,'kryt':((0,1),(200,2)),
'zycie_potworow':((20,1),),'odp_potworow':((30,1),),'pancerni':1,'unikajacy':1,'es_potworow':1,'trucizna':((0,1),(27,2)),
'krwawienie':((0,1),(15,2)),'prog_stanow':0,'lamanie_pancerza':1,'celnosc':1,'ogluszenie':1,'stany':1,'pociski':2,'obszar':1,
'enfeeble':2,'temporal':2,'slabosc_zywiolow':3,'plonaca':1,'lodowa':1,'porazajaca':2,'flaszki':1,'odzyskiwanie':((0,2),(30,3)),
'cooldown':1,'mniej_krytow':1,'klatwy':1,'rzadkie_mod':1,'delirium':2,'bez_obrazen':3,'spowolnienie':2,'winorosle':2,
'naznaczenie':2,'mana_ziemia':1,'dusze':1,'abyss_tlum':1,'abyss_boss':1,'abyss_mody':1}

# Lich: ~7000 ES, ~1150 zycia, chaos w czasie, odpornosci 75 prawie bez zapasu, Despair i Temporal Chains
PROFIL={**OGOLNY,
'maks_odp':((0,2),(5,3)),            # zapasu i tak nie ma
'penetracja':((0,2),(9,3)),          # (szacunek)
'ekstra_chaos':((0,2),(15,3)),       # chaos zdejmuje ES podwojnie, odpornosc rowno 75 (szacunek)
'krwawienie':2,                      # krwawienie omija ES, a zycia malo (szacunek)
'slabosc_zywiolow':3,                # zapas odpornosci 0-17, spadnie ponizej limitu
'odzyskiwanie':((0,2),(30,3)),       # ES musi sie odnawiac (szacunek)
'zycie_potworow':((20,1),),          # tylko dluzsze walki (szacunek)
'odp_potworow':0,'pancerni':0,'unikajacy':0,'es_potworow':0,'lamanie_pancerza':0,'celnosc':0,'mniej_krytow':0,   # nie dotyczy chaosu w czasie (szacunek)
'enfeeble':1,                        # (szacunek)
'klatwy':((0,1),(40,2)),             # slabsze Despair i Temporal Chains (szacunek)
'flaszki':1,'ogluszenie':1,'bez_obrazen':2}

# (klucz, regex, opis); {n} = liczba z linii. Klucz None = linia znana, nic nie zmienia.
REGULY=[(k,re.compile(r,re.I),o) for k,r,o in [
('maks_odp',r'maximum (Player )?Resistances','Maksymalne odporności -{n}%'),
('penetracja',r'Penetrates .*Resistances','Potwory przebijają odporności o {n}%'),
('ekstra_ogien',r'Extra Fire','Dodatkowe obrażenia od ognia {n}%'),
('ekstra_zimno',r'Extra Cold','Dodatkowe obrażenia od zimna {n}%'),
('ekstra_blysk',r'Extra Lightning','Dodatkowe obrażenia od błyskawic {n}%'),
('ekstra_chaos',r'Extra Chaos','Dodatkowe obrażenia chaosem {n}%'),
('obrazenia',r'increased Monster Damage','Obrażenia potworów +{n}%'),
('szybkosc',r'increased Attack, Cast and Movement Speed','Szybsze potwory +{n}%'),
('kryt',r'increased Critical Hit Chance','Szansa potworów na Crity +{n}%'),
('kryt_bonus',r'Critical Damage Bonus','Mocniejsze Crity potworów +{n}%'),
('zycie_potworow',r'more Monster Life','Życie potworów +{n}%'),
('odp_potworow',r'Monster Elemental Resistances','Odporności potworów +{n}%'),
('pancerni',r'Monsters are Armoured','Potwory opancerzone'),
('unikajacy',r'Monsters are Evasive','Potwory z unikami'),
('es_potworow',r'as Extra maximum Energy Shield','Potwory z Energy Shield {n}% życia'),
('trucizna',r'chance to Poison','Trucizna przy trafieniu {n}%'),
('krwawienie',r'chance to inflict Bleeding','Krwawienie przy trafieniu {n}%'),
('prog_stanow',r'increased (Ailment|Stun) Threshold','Potwory trudniej ogłuszyć i nałożyć stany'),
('lamanie_pancerza',r'Break Armour','Potwory łamią pancerz ({n}%)'),
('celnosc',r'increased Accuracy','Celność potworów +{n}%'),
('ogluszenie',r'increased Stun Buildup','Łatwiej Cię ogłuszyć (+{n}%)'),
('stany',r'Ailment Application','Częstsze podpalenie, zamrożenie, porażenie (+{n}%)'),
('pociski',r'additional Projectiles?','Dodatkowe pociski potworów: {n}'),
('obszar',r'Monsters have .*increased Area of Effect','Większy obszar ataków potworów +{n}%'),
('enfeeble',r'Cursed with Enfeeble','Klątwa Enfeeble: zadajesz mniej obrażeń'),
('temporal',r'Cursed with Temporal Chains','Klątwa Temporal Chains: spowolnienie'),
('slabosc_zywiolow',r'Cursed with Elemental Weakness','Klątwa Elemental Weakness: niższe odporności'),
('plonaca',r'Ignited Ground','Płonąca ziemia'),
('lodowa',r'Chilled Ground','Lodowa ziemia'),
('porazajaca',r'Shocked Ground','Porażająca ziemia: więcej otrzymywanych obrażeń'),
('flaszki',r'reduced Flask Charges','Mniej ładunków flaszek -{n}%'),
('odzyskiwanie',r'less Recovery Rate','Wolniejsze odzyskiwanie życia i ES -{n}%'),
('cooldown',r'less Cooldown Recovery','Wolniejsze odnawianie umiejętności -{n}%'),
('mniej_krytow',r'reduced Extra Damage from Critical','Słabsze Twoje Crity -{n}%'),
('klatwy',r'less effect of Curses','Słabsze klątwy na potworach -{n}%'),
('rzadkie_mod',r'Rare Monsters have \d+ additional Modifier','Rzadkie potwory mają o {n} mod więcej'),
('delirium',r'Delirious','Delirium {n}%: mocniejsze potwory'),
('bez_obrazen',r'deal no damage','Ty i miniony nie zadajecie obrażeń przez część czasu'),
('spowolnienie',r'less Movement and Skill Speed','Spowolnienie za każdą użytą umiejętność'),
('winorosle',r'Grasping Vines','Trafienia nakładają Grasping Vines'),
('naznaczenie',r'Marked for Death','Naznaczenie po zabiciu rzadkiego potwora'),
(None,r'^after killing a Rare or Unique',''),
('mana_ziemia',r'Siphoning Ground','Ziemia wysysająca manę'),
('dusze',r'Eat the Souls|Eaten Souls','Rzadkie potwory zjadają dusze'),
('abyss_tlum',r'overrun by the Abyssal','Teren opanowany przez Abyss'),
('abyss_boss',r'lead to an Abyssal Boss','Abyss kończy się bossem'),
('abyss_mody',r'extra Abyssal Modifiers?','Rzadkie potwory z modem Abyss'),
# same nagrody i tresc mapy
(None,r'more Effectiveness|Magic and Rare Monsters|chance of Monster Modifiers|increased Rare Monsters|increased Magic Monsters',''),
(None,r'Waystones (found|dropped)|Rarity of Items|Pack [Ss]ize',''),
(None,r'additional Abyss|Abyss(es|al)? .*(Monsters|Experience|Depths|Rewards|Pits|Cracks)|Abyss (Pits|Cracks)|Incubator Queens|spawned from Abysses','')]]
OBRAZENIA={'maks_odp','penetracja','ekstra_ogien','ekstra_zimno','ekstra_blysk','ekstra_chaos','obrazenia','kryt','szybkosc'}
NAGRODY=[('Waystone Drop Chance','Szansa na Waystone'),('Item Rarity','Rzadkość przedmiotów'),('Pack Size','Wielkość grup'),
('Monster Rarity','Rzadkie potwory'),('Monster Effectiveness','Siła potworów')]
# linie opisu, ktore nie sa modami
INNE=re.compile(r"^([A-Za-z' ]+:( |$)|Waystone \(Tier|Corrupted$|Twice Corrupted$|Mirrored$|Split$|Unidentified$|Can be used|Travel to)|Map Device|only be used once")

def profil_z(zmiany=None):
    """profil ogolny z wlasnymi wagami"""
    return {**OGOLNY,**(zmiany or {})}

def _waga(profil,k,n):
    w=profil.get(k,0)
    if isinstance(w,int): return w
    return next((waga for od,waga in reversed(w) if n>=od),0)

def _linie(t):
    """linie modow: bez naglowka przedmiotu, {..}, przypisow w nawiasach, zakresow i dopiskow"""
    l=[x.strip() for x in t.replace('\r','').split('\n') if x.strip()]
    sep=[i for i,x in enumerate(l) if x.startswith('---')]
    if sep: l=l[sep[0]+1:]
    else: l=[x for x in l if not x.startswith(('Item Class','Rarity:'))]
    przypis=False
    for x in l:
        if przypis or re.match(r'\((?=[A-Za-z])',x) and not re.match(r'\((augmented|enchant)',x):
            przypis=not x.endswith(')');continue
        if x.startswith(('---','{')) or INNE.search(x): continue
        x=re.sub(r'(?<=\d)\(-?[\d.]+\s*[-–—]+\s*-?[\d.]+\)','',x)
        yield re.sub(r'\s*(\((augmented|enchant|implicit|desecrated|crafted|fractured|rune)\)|[—-] Unscalable Value)','',x).strip()

def ocen(tekst,profil=None):
    """-> dict(werdykt, zle, dobre, wskrzeszenia, tier, nieznane, opis) albo None, gdy to nie Waystone"""
    t=(tekst or '').replace('\r','')
    klasa=re.search(r'^\s*Item Class: (.+)$',t,re.M)
    tm=re.search(r'Waystone \(Tier (\d+)\)|Waystone Tier: (\d+)',t)
    if (klasa and klasa[1].strip()!='Waystones') or not (klasa or tm): return None
    profil=PROFIL if profil is None else profil
    licz=lambda nazwa:re.search(r'^\s*'+nazwa+r': \+?(\d+)',t,re.M)
    r=licz('Revives Available')
    wyn=dict(werdykt='uwazaj',zle=[],dobre=[f'{o} +{m[1]}%' for k,o in NAGRODY if (m:=licz(k))],
        wskrzeszenia=int(r[1]) if r else None,tier=int(tm[1] or tm[2]) if tm else None,nieznane=[],opis='')
    if re.search(r'^\s*Unidentified\s*$',t,re.M):
        wyn['opis']='Mapa niezidentyfikowana – najpierw ją zidentyfikuj.';return wyn
    zle=wyn['zle'];kryt={};obr=set()
    for x in _linie(t):
        regula=next(((k,o,m) for k,rx,o in REGULY if (m:=rx.search(x))),None)
        if not regula: wyn['nieznane'].append(x);continue
        k,o,_=regula
        if k is None:
            if 'increased Rare Monsters' in x and not licz('Monster Rarity'):
                wyn['dobre'].append('Rzadkie potwory +'+re.search(r'\d+',x)[0]+'%')
            continue
        m=re.search(r'\d+',x);n=int(m[0]) if m else 0
        if k in('kryt','kryt_bonus'): kryt[k]=n;continue
        w=_waga(profil,k,n)
        opis=o.format(n=n or 1) if m or '{n}' not in o else o.split(' {n}')[0].rstrip(' -+(:')
        if w and (w,opis) not in zle:
            zle.append((w,opis))
            if k in OBRAZENIA: obr.add(k)
    if kryt:   # dwie linie jednego moda liczone raz
        w=_waga(profil,'kryt',kryt.get('kryt',0))
        if w:
            zle.append((w,'Mocne Crity potworów:'+''.join([f' szansa +{kryt["kryt"]}%' if 'kryt' in kryt else '',
                f' bonus +{kryt["kryt_bonus"]}%' if 'kryt_bonus' in kryt else ''])));obr.add('kryt')
    if len(obr)>=3: zle.append((2,f'Kilka modów na obrażenia naraz ({len(obr)})'))
    rv=wyn['wskrzeszenia']
    if rv is not None and rv<2: zle.append((2-rv,'Brak wskrzeszeń' if rv==0 else 'Tylko 1 wskrzeszenie'))
    zle.sort(key=lambda z:-z[0])
    suma=sum(w for w,_ in zle)
    if suma>=8 or sum(w==3 for w,_ in zle)>=2: wyn['werdykt']='nie'
    elif suma>=3 or any(w>=2 for w,_ in zle) or wyn['nieznane']: wyn['werdykt']='uwazaj'
    else: wyn['werdykt']='dobra'
    top=', '.join(o for _,o in zle[:2])
    if wyn['werdykt']=='nie': wyn['opis']=f'Nie wchodź: {top}.'
    elif wyn['nieznane'] and not any(w>=2 for w,_ in zle): wyn['opis']='Uważaj: są mody, których nie znam – przeczytaj je sam.'
    elif wyn['werdykt']=='uwazaj': wyn['opis']=f'Uważaj: {top}.'
    else: wyn['opis']=f'Można wchodzić, drobiazgi: {top}.' if zle else 'Można wchodzić, nic groźnego.'
    return wyn
