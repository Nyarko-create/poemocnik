"""Pobieranie cen na udawanej sieci: awaria dzialu, brak internetu, okno skrytki po zmianie cen"""
import sys,os,time,json;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8');import ceny as C,skrytka as K
C.PLIK='testy/_ceny.json';pad=set();mn=[1]
def j(sc,t):
    if t in pad or '*' in pad: return None
    if 'exchange' in sc: return dict(core=dict(rates=dict(exalted=100,chaos=10),items=[]),items=[dict(id=f'{t}{i}',name=f'{t} {i}') for i in range(30)],lines=[dict(id=f'{t}{i}',primaryValue=.01*mn[0]) for i in range(30)])
    return dict(core=dict(rates=dict(exalted=100)),lines=[dict(name=t,primaryValue=1)])
C._j=j
def stare(m): d=json.load(open(C.PLIK,encoding='utf8'));d['czas']=time.time()-60*m;json.dump(d,open(C.PLIK,'w',encoding='utf8'))
if os.path.exists(C.PLIK): os.remove(C.PLIK)
pad.add('*');a=C.ceny();assert a['czas']==0 and not os.path.exists(C.PLIK)   # bez internetu probuje dalej
pad.clear();a=C.ceny();assert a['gielda']['Runes 1'][0]==1 and time.time()-a['czas']<5
mn[0]=2;stare(29);assert C.ceny()['gielda']['Runes 1'][0]==1   # 29 minut: jeszcze stare
stare(31);assert C.ceny()['gielda']['Runes 1'][0]==2           # 31 minut: nowe
mn[0]=3;pad.update(('Runes','UniqueArmours'));stare(31);a=C.ceny();assert a['gielda']['Runes 1'][0]==2 and a['gielda']['Ritual 1'][0]==3 and len(a['unikaty'])==7 and set(a)=={'czas','gielda','unikaty','kurs'}
pad.add('*');stare(31);a=C.ceny();assert a['gielda']['Ritual 1'][0]==3 and time.time()-a['czas']>1800   # cala awaria: stare ceny i stary czas
os.remove(C.PLIK)
S,X='Ancient Rune of Splinters','Ancient Rune of Extraction';r=dict(ritual=False,rzeczy=[dict(nazwa=X+' albo '+S,ile=2,cena=1,razem=2,obrot=1,warianty=[1]),dict(nazwa='Regal Orb',ile=3,cena=1,razem=3,obrot=1)],suma=5)
n=K.przecen(r,dict(gielda={S:[10,5],X:[4,5],'Regal Orb':[2,9]}));assert n['suma']==14 and [v['razem'] for v in n['rzeczy'][0]['warianty']]==[20,8] and r['suma']==5
print('ceny OK')
