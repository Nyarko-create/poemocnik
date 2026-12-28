"""Panel uciety lewa krawedzia ma byc pominiety albo odczytany w calosci, nigdy skrocony"""
import sys;sys.path[:0]=['.','testy'];import silnik as S;from PIL import Image;from odpowiedzi import O
zle=dob=pom=0
for k in('1x0r4q','9dmyn7','df4agu','6r8zo7','3xbcgw','8ucywz'):
    i=Image.open(f'testy/zrzuty/{k}.jpg').convert('RGB')
    for a in S.panele(i):
        n=len(a['runy'])
        for c in range(-24,int(17.225*n)+20,5):   # ile pikseli panelu znika za krawedzia
            x0=int(a['x']-17.225*(n-1)-17+c)
            if x0<0: continue
            b=[q for q in S.panele(i.crop((x0,0,i.width,i.height))) if abs(q['y']-a['y'])<5 and q['x']<17.3*n+30]
            if not b: pom+=1;zle+=(c<-14);c<-14 and print('zgubiony pelny',k,a['runy'],c)
            elif b[0]['runy']==a['runy'] and b[0]['korona']==a['korona']: dob+=1
            else: zle+=1;print('SKROCONY',k,a['runy'],'->',b[0]['runy'],'uciete',c)
print('caly',dob,'pominiety',pom,'zle',zle);assert zle==0
