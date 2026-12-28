"""Ikony na minimapie duzej ekspedycji: porownanie z recznie sprawdzonymi widokami i brak falszywych na zwyklych"""
import sys,os,collections;sys.path[:0]=['.'];import duza as D;from PIL import Image
F=sorted(os.listdir('testy/zywe/duza'));C=lambda f:collections.Counter(k for k,*_ in D.ikony(Image.open(f)))
w=C('testy/zywe/duza/'+F[0]);print(w);assert w['waluta+']==1 and w['waluta']==7 and w['kamien']==5 and w['jaskinia']==1 and w['mapy']==1 and w['unikaty']==1 and w['losowa']==2 and w['deto']==1,w
w=C('testy/zywe/duza/'+F[10]);print(w);assert w['mapy']==2 and w['bizuteria']==1 and w['unikaty']==1 and w['jaskinia']==1 and w['waluta+']==0,w
for f in F: assert not set(C('testy/zywe/duza/'+f))&{'runy','gemy','esencje','fragmenty','abyss','breach','ritual','delirium','boss','relikt','bron','zbroja','ekspedycja'},f
for f in os.listdir('testy/zywe'):
    if f.endswith('.png') and f[0]!='_': w=C('testy/zywe/'+f);assert not any('RewardChest' in D.RODZAJE.get(k,('RewardChest',))[0] for k in w),(f,w)
print('ikony OK')
