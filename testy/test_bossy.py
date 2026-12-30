"""Boss tylko tam, gdzie na minimapie jest znak X. Falszywe widoki: snieg i duze potwory przeswitujace przez minimape (zgloszenie z 2026-12-29)"""
import sys,os;sys.path[:0]=['.'];import mapa as M,duza as D;from PIL import Image
def b(f): im=Image.open(f).convert('RGB');n,p,_=M.kadr(im);return [(round(float(u)),round(float(v)),round(M.znak_x(p,u,v),2)) for t,u,v in M.minimapa(p,n) if t=='boss'],im
for f in sorted(os.listdir('testy/zywe/bossy')):
    w,im=b('testy/zywe/bossy/'+f);assert not w,(f,w);i={k for k,*_ in D.ikony(im)};print(f,'duza:',i);assert i<={'kamien','deto','iks'},(f,i)
P={'1ufk14':(-2,13),'1x0r4q':(28,8),'6r8zo7':(-52,-61),'7csb4u':(-8,5),'8icmcm':(60,9),'8ucywz':(-6,-49),'97fum5':(46,3),'9dmyn7':(22,1),'df4agu':(48,1),'dqd8mz':(-6,-33),'hnc5r7':(36,-28),'lxs47s':(44,-17),'q9si7m':(-6,-41),'vv93dq':(0,42),'y818yx':(-6,3),'yf9u6y':(-10,-16)}
for f,(u,v) in P.items():
    w,_=b(f'testy/zrzuty/{f}.jpg');print(f,w);assert len(w)==1 and abs(w[0][0]-u)<3 and abs(w[0][1]-v)<3 and w[0][2]>.6,(f,w)
print('bossy OK')
