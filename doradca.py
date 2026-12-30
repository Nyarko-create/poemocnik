"""Co zrobic z mapa (Waystone) albo tabletem ze skopiowanego opisu. Same porady, zadnego klikania.
Zrodla regul: ZASADY.md, punkt "Doradca map". Porada to (ikona, tekst), pierwsza jest najwazniejsza."""
import re
import waystone
ORBY={'alch':'Orb of Alchemy','ex':'Exalted Orb','vaal':'Vaal Orb'}
SPRZEDAJ=40.     # Ex: od tylu mapa jest warta wiecej niz zrobienie kolejnej (szacunek)
UZYC=10          # pelny tablet
# tablet -> do czego pasuje
TABLETY={'Abyss':'Abyss: szczeliny pełne potworów, dobre dla Contagion','Irradiated':'każdej mapy: +1 do poziomu potworów, a na T15 bossowie i rzadkie potwory dają przedmioty 82',
'Breach':'Breach: dużo potworów naraz, liczy się szybkość','Delirium':'Delirium: mgła, trudniejsze potwory i Emocje','Ritual':'Ritual: Omeny, nagrody policzysz przez F7',
'Expedition':'ekspedycji: plan zrobisz przez F9','Overseer':'bossów: robi z bossa mapy mocnego bossa, który daje wyższy Tier','Temple':'świątyni Atziri'}
def _ex(v): return f'{v:.0f} Ex' if v>=10 else f'{v:.1f} Ex'
def orb(k,c):
    if k=='ex': return 1.
    g=(c or {}).get('gielda',{}).get(ORBY[k]);return g[0] if g else 0.
def ile_modow(t,rzad):
    """liczba modow mapy. Opis rozszerzony ma naglowki {...}, zwykly tylko linie, w ktorych jeden mod moze zajac dwie"""
    n=len(re.findall(r'^\s*\{ (?:\w+ )*(?:Prefix|Suffix) Modifier',t,re.M))
    if n: return n
    if rzad in('Normal',''): return 0
    l=[x for x in waystone._linie(t) if not re.search(r'Critical Damage Bonus|^after killing a Rare or Unique|\(enchant\)|Delirious',x,re.I)]
    return min(len(l),8 if re.search(r'^\s*(Twice )?Corrupted\s*$',t,re.M) else 6 if rzad=='Rare' else 2)
def miejsca(n,rzad): return 3 if n>=6 else 2 if rzad=='Rare' else 1 if rzad=='Magic' else 0
def _tablety(m,tier):
    """jak wypelnic miejsca na tablety"""
    if not m: return 'Biała mapa nie ma miejsca na tablety.'
    if tier and tier>=15: return {1:'Włóż Irradiated Tablet.',2:'Włóż Irradiated i jeden Abyss Tablet.',3:'Włóż Irradiated i dwa Abyss Tablety.'}[m]
    return {1:'Włóż jeden tablet.',2:'Włóż dwa tablety tej samej mechaniki.',3:'Włóż trzy tablety tej samej mechaniki.'}[m]
def mapa(t,ocena,rzad,c=None):
    """-> [(ikona, tekst)] dla mapy"""
    tier=ocena.get('tier') or 0;w=ocena['werdykt'];kor=bool(re.search(r'^\s*(Twice )?Corrupted\s*$',t,re.M));o=[]
    if re.search(r'^\s*Unidentified\s*$',t,re.M): return [('\ue721','Zidentyfikuj, bez tego jej nie otworzysz.')]
    n=ile_modow(t,rzad);m=miejsca(n,rzad)
    if kor:
        if w=='nie': return [('\ue711','Omiń albo sprzedaj. Skorumpowanej już nie zmienisz.')]
        if tier>=16: o.append(('\ue734','Zostaw na mocnego bossa, najlepiej w skorumpowanym albo oczyszczonym obszarze.'))
        o.append(('\ue768',_tablety(m,tier)));return o
    if w=='nie':
        o.append(('\ue711','Nie dokładaj do niej Exalted.' if n<6 else 'Omiń albo sprzedaj.'))
        if tier==15 and n>=6: o.append(('\ue945',f'Możesz zaryzykować Vaal Orb ({_ex(orb("vaal",c))}): czasem zmienia mody albo robi T16.'))
        return o
    if tier and tier<14:
        if rzad in('Normal','Magic'): o.append(('\ue710',f'Orb of Alchemy ({_ex(orb("alch",c))}) da 4 mody i dwa miejsca na tablety.'))
        else: o.append(('\ue768','Graj tak, Exalted szkoda na niski Tier.'))
        o.append(('\ue74a',f'Niepotrzebną połącz: trzy T{tier} dają T{tier+1} (Forgemaster\'s Bench).'));return o
    if rzad in('Normal','Magic'):
        o.append(('\ue710',f'Orb of Alchemy, potem 2 × Exalted (razem {_ex(orb("alch",c)+2)}): 6 modów i trzy miejsca na tablety.'))
    elif n<6:
        o.append(('\ue710',f'Dorzuć {6-n} × Exalted, będzie 6 modów i trzy miejsca na tablety. Przy 6 nie ma wskrzeszeń.'))
    else:
        o.append(('\ue768',_tablety(m,tier)))
        if tier==15: o.append(('\ue945',f'Masz zapas takich map? Vaal Orb ({_ex(orb("vaal",c))}): szansa na T16 albo 8 modów, ale może spaść do T14.'))
    if tier==14: o.append(('\ue74a','Trzy T14 dają T15 (Forgemaster\'s Bench). Najlepszą T14 zużyj na mocnego bossa, daje T15.'))
    if rzad!='Rare' or n<6: o.append(('\ue7ba','Potem sprawdź ją jeszcze raz, nowe mody mogą być groźne.'))
    return o
def sprzedac(cena,ocena_opis=None):
    """porada po poznaniu ceny z rynku albo None"""
    return ('\ue7bf',f'Rozważ sprzedaż: oferty od {_ex(cena)}, a zrobienie kolejnej to kilka Exalted.') if cena and cena>=SPRZEDAJ else None
def tablet(typ,rzad,t,c,moja=()):
    """typ: 'Abyss'...; moja: tablety strategii wybranej w sekcji Farma -> [(ikona, tekst)]"""
    ceny={u[2]:u[3] for u in (c or {}).get('unikaty',[]) if u[0]==typ+' Tablet'};cena=ceny.get(rzad) or (min(ceny.values()) if ceny else None);o=[]
    m=re.search(r'(\d+)\D*uses? remaining',t);uz=int(m[1]) if m else UZYC
    if typ in TABLETY: o.append(('\ue8ec','Pasuje do '+TABLETY[typ]+'.' if typ in('Irradiated','Expedition','Overseer','Temple') else 'Do farmienia '+TABLETY[typ]+'.'))
    if cena: o.append(('\ue8c7',f'Jedno użycie kosztuje około {_ex(cena/UZYC)}.'))
    if moja:
        if typ in moja: o.insert(0,('\ue768','Użyj, pasuje do Twojej strategii.'))
        elif uz>=UZYC and cena: o.insert(0,('\ue7bf',f'Sprzedaj (około {_ex(cena)}), nie pasuje do Twojej strategii.'))
        else: o.insert(0,('\ue768','Zużyj, gdy zostanie wolne miejsce. Niepełny trudniej sprzedać.'))
    r=ceny.get('Rare')
    if rzad in('Normal','Magic') and r and cena and r-cena>=30: o.append(('\ue710',f'Rzadki kosztuje średnio {_ex(r)}. Regal i Exalted działają na tablety dopiero po odblokowaniu węzłów Arbiterów na drzewku Atlasu.'))
    return o
