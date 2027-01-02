"""War Spoils na zrzucie z gry: python testy/test_spoils.py"""
import sys,glob,json,time;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
from PIL import Image
import skrytka as K,spoils as P
c=json.load(open('dane/ceny.json',encoding='utf8'));g=dict(c['gielda']);g.update({'Exalted Orb':[1,9e6],'Greater Exalted Orb':[4,9e6],'Orb of Annulment':[142,9e6],'Vaal Orb':[3.5,9e6],'Chaos Orb':[18,9e6]});c['gielda']=g
n=Image.open('testy/spoils/gra.png').convert('RGB');W=[('Orb of Annulment',3,2,1),('Chaos Orb',3,4,1),('Chaos Orb',3,5,1),('Greater Exalted Orb',3,1,2),('Vaal Orb',3,3,1),('Exalted Orb',3,1,1)]
for h in 1440,1080,2160:
    t=time.time();r=P.skanuj(n if h==1440 else n.resize((round(3440*h/1440),h),Image.LANCZOS),c);o=[(q['nazwa'],q['ile'],q['wiersz'],q['kol']) for q in r['rzeczy']];print(h,'wziac',r['wziac'],o,'nieznane',r['nieznane'],round(time.time()-t,1),'s');assert o==W and not r['nieznane'] and r['wziac']==2
# "Take 1 item", inne tlo
m=Image.open('testy/spoils/gra2.png').convert('RGB')
for h in 1440,1080,2160: r=P.skanuj(m if h==1440 else m.resize((round(3440*h/1440),h),Image.LANCZOS),c);print(h,'wziac',r['wziac'],r['rzeczy'][0]['nazwa']);assert r['wziac']==1 and r['rzeczy'][0]['nazwa']=='Chaos Orb' and len(r['rzeczy'])==6
# zaslonieta cyfra: program nie zgaduje
i=n.copy();i.paste((60,55,50),(1262,836,1284,874));assert P.skanuj(i,c)['wziac'] is None
# sprzet na czerwonym tle trafia do nieznanych
i=n.copy();i.paste(n.crop((2922,789,3062,999)),(1065,522));z=P.skanuj(i,c)['nieznane'];print('sprzet',z);assert len(z)==1
# gdzie indziej okna nie ma
z=[f for f in sorted(glob.glob('testy/zywe/*.png'))[::6]+['testy/stash/1798461592.png','testy/ritual/favours.png'] if P.okno(K.norm(Image.open(f)))];assert not z,z
print('spoils OK')
