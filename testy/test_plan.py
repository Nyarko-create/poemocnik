import sys,time;sys.path[:0]=['.','testy'];sys.stdout.reconfigure(encoding='utf8');import mapa as M;from PIL import Image;from _mapa_w import wart
for k,F in enumerate([['1798460867','1798460847','1798460882'],['1798460332','1798460297','1798460270','1798460350','1798460375']]):
    m=M.Mapa();[print(f,m.widok(Image.open(f'testy/zywe/{f}.png'))) for f in F];t=time.time();c=m.plan(wart,5);print('plan',round(time.time()-t,2),'s');d=next(o for o in m.ob if o['typ']=='deto')['p']
    for a,p in zip([d]+c,c): print('  skok',round(M.odl(a,p),1),[(o['typ'],(o.get('runy') and round(wart(o)[0]))) for o in m.ob if o['typ']!='deto' and M.odl(o['p'],p)<M.PR])
    m.rysuj().save(f'testy/_pl{k}.png')
