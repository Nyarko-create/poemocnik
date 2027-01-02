"""Okno nagrod Ritual (publiczny obrazek z poradnika) wklejone w rozne miejsca ekranu gry."""
import sys,glob,time;sys.path[:0]=['.','testy'];sys.stdout.reconfigure(encoding='utf8');import skrytka as K;from ceny import ceny;from PIL import Image
c=ceny();o=Image.open('testy/ritual/okno.png').convert('RGB');tlo=Image.open('testy/stash/1798461592.png').convert('RGB');W={'An Audience with the King':1,'Orb of Augmentation':2,'Orb of Transmutation':1,'Regal Orb':1}
for (x,y),h in [((1255,120),1440),((3,200),1440),((1255,120),1080),((900,60),2160),((1255,120),900)]:
    i=tlo.copy();i.paste(o,(x,y));i=i if h==1440 else i.resize((round(i.width*h/1440),h),Image.LANCZOS);t=time.time();r=K.skanuj(i,c);m={q['nazwa']:q['ile'] for q in r['rzeczy']};print(h,(x,y),r['ritual'],m,'nieznane',len(r['nieznane']),round(time.time()-t,1),'s');assert r['ritual'] and m==W,m
# na zwyklych widokach okna Ritual nie ma
z=[f for f in sorted(glob.glob('testy/zywe/*.png'))[::6]+['testy/stash/1798461592.png'] if K.okno_ritual(K.norm(Image.open(f).convert('RGB')))];assert not z,z
# okno z gry 1.0.1: sam tytul "Favours", bez napisu "Tribute Remaining"; Resurgence rozni sie od Sinistral Erasure tylko kolorem iskier
n=Image.open('testy/ritual/favours.png').convert('RGB')
for h in 1440,1080,2160:
    r=K.skanuj(n if h==1440 else n.resize((round(3440*h/1440),h),Image.LANCZOS),c);m={q['nazwa']:q['ile'] for q in r['rzeczy']};print('favours',h,r['ritual'],m);assert r['ritual'] and m=={'Omen of Bartering':1,'Omen of Resurgence':1},m
print('ritual OK')
