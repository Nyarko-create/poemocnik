import sys,time,os;sys.path[:0]=[os.path.join(os.path.dirname(__file__),'..'),os.path.dirname(__file__)]
from PIL import Image;from silnik import panele;from odpowiedzi import O
ok=zle=0
for f,o in O.items():
    if f=='yf9u6y': o=[q for q in o if 'sky' not in q]   # lewy koniec panelu za krawedzia: celowo pomijany (test_uciety.py)
    t=time.time();p=panele(Image.open(os.path.join(os.path.dirname(__file__),'zrzuty',f+'.jpg')));t=time.time()-t
    m=[tuple(q['runy']) for q in p];brak=[x for x in o if x not in m];nad=[x for x in m if x not in o];ok+=len(o)-len(brak);zle+=len(brak)+len(nad)
    print('OK ' if not brak and not nad else 'ZLE',f,f'{t:.1f}s','brak',brak,'nadmiar',nad)
    if '-v' in sys.argv or brak or nad:
        for q in p: print('     ',round(q['x']),round(q['y']),round(q['pewnosc'],2),'kor',q['korona'],[(s['runa'],round(s.get('wynik',0),2),s.get('druga'),round(s.get('wynik2',0),2)) if s['runa'] else round(s['kolko'],2) for s in q['sloty']])
print('trafione',ok,'bledy',zle)
