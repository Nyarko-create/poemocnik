"""Caly tok (widoki, laczenie, plan) na udawanych ekranach ma dac to samo, co na 21:9"""
import sys;sys.path[:0]=['.','testy'];import numpy as np,mapa as M;from PIL import Image;from ekran import ekran;from concurrent.futures import ProcessPoolExecutor
E={'21:9':None,'1920x1080':(1080,16/9),'2560x1440':(1440,16/9),'1366x768':(768,16/9),'1920x1200':(1200,1.6),'5120x1440':(1440,32/9)}
G=[['1798460867','1798460847','1798460882'],['1798460332','1798460297','1798460270','1798460350','1798460375']]
def szeroki(im): o=Image.new('RGB',(5120,1440));o.paste(im,(840,0));o.paste(im.crop((3038,0,3440,420)),(4718,0));o.paste((0,0,0),(3878,0,4280,420));return o
def licz(a):
    e,g=a;m=M.Mapa();dok=[];war=lambda o:(8,False)
    for i,f in enumerate(G[g]):
        im=Image.open(f'testy/zywe/{f}.png').convert('RGB');im=im if E[e] is None else szeroki(im) if e[:4]=='5120' else ekran(im,*E[e]);d=m.widok(im);dok+=[d] if i else []
    m.plan(war,5);assert m.kopia().rysuj(372,320) is not None;det=next((o['p'] for o in m.ob if o['typ']=='deto'),None)
    return e,g,dok,{t:[o['p']-det for o in m.ob if o['typ']==t] for t in('kamien','boss','skrzynia')} if det is not None else None,sorted((tuple(o['runy']),o['korona']) for o in m.ob if o.get('runy')) if 0 else {(tuple(o['runy']),o['korona']) for o in m.ob if o.get('runy')},[p-det for p in m.ciag] if det is not None else []
if __name__=='__main__':
    with ProcessPoolExecutor(4) as p: R={(r[0],r[1]):r for r in p.map(licz,[(e,g) for e in E for g in range(len(G))])}
    zle=0
    for (e,g),r in R.items():
        w=R['21:9',g];t=[]
        for k in('kamien','boss','skrzynia'): b=w[3][k];c=r[3][k];t.append(f"{k} {sum(any(np.hypot(*(p-q))<5 for q in c) for p in b)}/{len(b)} nowe {sum(not any(np.hypot(*(p-q))<5 for q in b) for p in c)}")
        ok=all(r[2]) and r[4]<=w[4] and len(r[5])==len(w[5]) and all(any(np.hypot(*(p-q))<5 for q in r[3]['kamien']) for p in w[3]['kamien']);zle+=not ok
        print('OK ' if ok else 'ZLE',f'{e:10}',g,'laczenie',sum(r[2]),'/',len(r[2]),*t,'panele',len(r[4]),'/',len(w[4]),'ladunki',len(r[5]))
    assert not zle;print('ekrany OK')
