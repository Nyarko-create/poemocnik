"""Plan nie moze stawiac ladunku w scianie ani prowadzic polaczenia przez sciane czy lodke."""
import sys;sys.path[:0]=['.','testy'];import mapa as M,numpy as np;from PIL import Image,ImageDraw
def mapka(mur,cele,deto=(0,0)):
    m=M.Mapa();k=np.zeros((165,164),bool);o=lambda p:(round(p[0]+M.GR[0]-1400),round(p[1]+M.GR[1]-4))
    i=Image.new('L',(164,165));d=ImageDraw.Draw(i);[d.line([o(p) for p in l],fill=1) for l in mur];m.mur=[((np.asarray(i)>0),np.zeros(2))]
    m.mur=[((m.mur[0][0],np.zeros((165,164),bool)),np.zeros(2))];m.ob=[dict(typ='deto',p=np.array(deto,float))]+[dict(typ='kamien',p=np.array(p,float)) for p in cele];return m
def czyste(m,c):
    L=[m.ob[0]['p']]+c;return bool(m.wolne(L[:-1],L[1:],m.przeszkody()).all())
w=lambda o:(20.,False)
m=mapka([],[(35,0)]);assert len(m.plan(w,5))==1
# lodka na wprost: trzeba ja objechac
m=mapka([[(18,-10),(24,-10),(24,10),(18,10),(18,-10)]],[(40,0)]);c=m.plan(w,5);assert c and m.ob[1]['trasa'] and czyste(m,c),c;print('lodka: objazd,',len(c),'ladunki')
# zamkniety pokoj: cel nieosiagalny, zaden ladunek nie idzie przez sciane
m=mapka([[(25,-20),(60,-20),(60,20),(25,20),(25,-20)]],[(45,0),(0,30)]);c=m.plan(w,5);assert c and czyste(m,c) and not m.ob[1]['trasa'] and m.ob[2]['trasa']
# nieodkryta sciana pojawia sie dopiero na ostatnim widoku
m=mapka([[(25,-60),(25,60)]],[(45,0)]);pusty=((np.zeros((165,164),bool),)*2,np.zeros(2));m.mur=[pusty]*5+m.mur;assert czyste(m,m.plan(w,5)) and not m.ob[1]['trasa']
# nick gracza to nie sciana
im=Image.new('RGB',(3440,1440),(14,16,20));d=ImageDraw.Draw(im)
from PIL import ImageFont
d.text((3250,150),'przykladowynick',fill=(150,146,220),font=ImageFont.truetype('segoeui.ttf',17));d.line([(3130,250),(3380,300)],fill=(160,157,185),width=4);x=M.mury(im)[0];assert x[60:85].sum()==0 and x[95:145].sum()>40,(x[60:85].sum(),x[95:145].sum())
print('mury OK')
