import sys,time;sys.path[:0]=['.']
import mapa as M,silnik as S;from PIL import Image
L=lambda f:M.sciany(S.norm(Image.open(f'testy/zywe/{f}.png' if f[0:4]=='1798' else f'testy/zrzuty/{f}.jpg')).convert('RGB'))
P=[('1798460867','1798460847','70,32'),('1798460867','1798460882','-86,62'),('1798460332','1798460297','-34,-2'),('1798460332','1798460270','40,-12?'),('1798460332','1798460350','-76,-43'),('1798460350','1798460375','-70,-29'),('9dmyn7','8icmcm','?'),('6r8zo7','q9si7m','?'),('8ucywz','1ufk14','?'),('vv93dq','en6olj','?'),('1x0r4q','9dmyn7','?'),
 ('1798460867','1798460332','ROZNE'),('6r8zo7','8ucywz','ROZNE'),('9dmyn7','vv93dq','ROZNE'),('1ufk14','en6olj','ROZNE'),('1798460882','1798460375','ROZNE'),('q9si7m','8icmcm','ROZNE'),('yf9u6y','rr50of','ROZNE')]
for a,b,o in P: t=time.time();print(a,b,'oczekiwane',o,[(round(w,2),x,y) for w,x,y in M.dopasuj(L(a),L(b),2)],round(time.time()-t,2))
