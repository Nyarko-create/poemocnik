import sys;sys.path[:0]=['.','testy'];import re,pickle,numpy as np,silnik as S,mapa as M
from PIL import Image;from scipy.ndimage import maximum_filter,zoom;from odpowiedzi import O
K=pickle.load(open('testy/_kand.pkl','rb'));kol=pickle.load(open('testy/_kol.pkl','rb'))
P=eval(re.search(r'^P=(.*)$',open('testy/ucz_skrzynie.py',encoding='utf8').read(),re.M)[1]);pos=[K[kol[k]] for k in P]
W=[M.ZN['maly'],M.ZN['duzy']];b=zoom(M.ZN['duzy'],21/27,order=1);b=b[:21,:21];W.insert(1,(b-b.mean())/b.std())
X=[];I=[]
LV={'1798460270':[(800,353),(551,510)],'1798460297':[(750,62),(859,167),(924,426),(1277,410)],'1798460332':[(411,45),(482,150),(463,400),(795,385),(1105,338),(1254,219)],'1798460350':[(88,69),(255,66),(682,189),(974,95),(1299,480)],'1798460375':[(1003,345)],
'1798460847':[(624,86),(424,168),(499,271),(329,315),(651,383)],'1798460867':[(427,78),(613,28)],'1798460882':[(1067,63),(897,153),(867,367),(1225,5)]}
import json
pos+=[(f,0,x,y,0) for f,x,y in json.load(open('testy/dodatkowe.json'))]
for f,l in LV.items(): pos+=[(f,0,x,y,0) for x,y in l]
for f in list(O)+list(LV):
    n=S.norm(Image.open(f'testy/zrzuty/{f}.jpg' if f in O else f'testy/zywe/{f}.png')).convert('RGB');g=S.szary(n);a=np.pad(np.asarray(n),((18,18),(18,18),(0,0)));C=[]
    for w in W:
        r=w.shape[0]//2;yy,xx=np.mgrid[-r:r+1,-r:r+1];C.append(S.ncc(g,w,np.hypot(yy,xx)<=r+.5))
    m=np.max(C,0);q=(m==maximum_filter(m,11))&(m>.40)
    pp=[(p[2],p[3]) for p in pos if p[0]==f];ok=set()
    for y,x in zip(*np.nonzero(q)):
        if not M.widoczne(x,y): continue
        l=next((i for i,p in enumerate(pp) if np.hypot(p[0]-x,p[1]-y)<8),None)
        if l is not None: ok.add(l)
        X.append(a[y:y+36,x:x+36]);I.append((f,int(x),int(y),l is not None,float(m[y,x])))
    zg=[pp[i] for i in range(len(pp)) if i not in ok]
    if zg: print(f,'zgubione przez kandydatow',zg)
np.savez_compressed('testy/_kand2.npz',X=np.array(X),f=np.array([i[0] for i in I]),xy=np.array([i[1:3] for i in I]),y=np.array([i[3] for i in I]))
print(len(X),sum(i[3] for i in I))
