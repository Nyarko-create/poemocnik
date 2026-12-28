"""Skaner skrytki na prawdziwym zrzucie zakladki z walutami (zrzut zostaje na tym komputerze), takze zmniejszonym do innych ekranow."""
import sys;sys.path[:0]=['.','testy'];sys.stdout.reconfigure(encoding='utf8');import skrytka as K;from ceny import ceny;from PIL import Image
c=ceny();im=Image.open('testy/stash/1798461592.png').convert('RGB')
W={'Divine Orb':4,'Exalted Orb':217,'Greater Exalted Orb':1,'Chaos Orb':9,'Greater Chaos Orb':1,'Orb of Transmutation':54,'Greater Orb of Transmutation':15,'Orb of Augmentation':84,'Greater Orb of Augmentation':19,'Regal Orb':28,'Greater Regal Orb':3,'Verisium':1088,'Scroll of Wisdom':81,"Armourer's Scrap":37,"Gemcutter's Prism":14,'Orb of Alchemy':27,'Breach Splinter':13,'Lesser Essence of Flames':1,'Inscribed Ultimatum':1}
for h in [int(x) for x in sys.argv[1:]] or [1440]:
    q=im if h==1440 else im.resize((round(im.width*h/1440),h),Image.LANCZOS);r=K.skanuj(q,c);m={x['nazwa']:x['ile'] for x in r['rzeczy']};z={n:(i,m.get(n)) for n,i in W.items() if m.get(n)!=i};print(h,'pol',r['pol'],'nieznane',len(r['nieznane']),'rzeczy',len(m),'zle',z)
    if h==1440: assert r['pol']==40 and not r['nieznane'] and not z
print('skrytka OK')
import ikonki
v=K.warianty('Ancient Rune of Extraction albo Ancient Rune of Splinters',2,dict(gielda={'Ancient Rune of Splinters':[10,5],'Ancient Rune of Extraction':[3,5]}));assert [q['razem'] for q in v]==[20,6] and v[0]['do']=='Łuk' and K.warianty('Regal Orb',1,dict(gielda={}))==[]
f={}
for n,p,_ in ikonki.pobierz(): f.setdefault(p,[]).append(n)
z=[n for n in f.values() if len(n)==2 and ' albo ' in (K.nazwa(n,None) or '')];assert z and all(x in K.BLIZNIAKI for n in z for x in n),z   # kazda para ma opis
print('blizniaki OK',len(z))
