"""Nowa ekspedycja ma czyscic stara, a widoki jednej ekspedycji maja sie laczyc"""
import sys,itertools;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
import mapa as M,silnik as S;from PIL import Image
G=[['1798460867','1798460847','1798460882'],['1798460332','1798460297','1798460270','1798460350','1798460375'],['_nowa'],['9dmyn7','8icmcm'],['6r8zo7','q9si7m'],['8ucywz','1ufk14'],['vv93dq','en6olj']]
im={f:Image.open(f'testy/zywe/{f}.png' if f[0] in'1_' and f!='1ufk14' else f'testy/zrzuty/{f}.jpg').convert('RGB') for g in G for f in g}
pan={f:S.panele(i) for f,i in im.items()}
mm,mp,ms={},M.minimapa,M.skrzynie   # te same obrazy wiele razy: pamietaj wyniki
def pam(fn,d):
    def f(n,*r):
        k=(fn.__name__,hash(n.tobytes()));d[k]=d[k] if k in d else fn(n,*r);return d[k]
    return f
M.minimapa=pam(mp,mm);M.skrzynie=pam(ms,mm);M.sciany=pam(M.sciany,mm)
zle=0;n=0
for a,b in itertools.permutations(G,2):
    m=M.Mapa();[m.widok(im[f],pan[f]) for f in a]
    for f in b:
        q=M.Mapa();q.ob=[dict(o) for o in m.ob];q.sc=list(m.sc);q.tlo=list(m.tlo);q.srodek=m.srodek.copy();n+=1
        if q.widok(im[f],pan[f]): zle+=1;print('ZLE doklejone',a[0],f,round(q.pewnosc,2))
print('rozne ekspedycje: zle',zle,'z',n);ok=t=0
for g in G:
    m=M.Mapa()
    for i,f in enumerate(g):
        d=m.widok(im[f],pan[f])
        if i: t+=1;ok+=d;d or print('NIE polaczone',f,round(m.pewnosc,2))
print('ta sama: polaczone',ok,'z',t)
m=M.Mapa();[m.widok(im[f],pan[f]) for f in G[0]];ile=len(m.ob)
assert not m.widok(im['_nowa'],pan['_nowa']) and not m.wrocil and len(m.tlo)==1,'stara mapka ma zniknac'
assert not m.widok(im[G[0][0]],pan[G[0][0]]) and m.wrocil and len(m.ob)>=ile,'powrot do poprzedniej'
assert zle==0 and ok==t;print('nowa ekspedycja OK')
