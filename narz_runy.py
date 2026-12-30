"""Jednorazowo: pobiera obrazki run z poe2db i zapisuje tabele kombinacji do dane/kombinacje.json"""
import re,html,json,os,urllib.request
from concurrent.futures import ThreadPoolExecutor
K=os.path.dirname(os.path.abspath(__file__));D=os.path.join(K,'dane')
t=open(os.path.join(D,'kombinacje-poe2db.html'),encoding='utf8').read()
s=t.index('id="RuneshapeCombinations"');t=t[s:t.index('id="Alloys"',s)]
urls={}
for h,u in re.findall(r'<a href="([A-Za-z_]+)_Rune"><img[^>]*?src="([^"]+)"',t): urls[h.lower()]=u
def g(x):
    p=os.path.join(D,'runy',x[0]+'.webp')
    if not os.path.exists(p): open(p,'wb').write(urllib.request.urlopen(urllib.request.Request(x[1],headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read())
with ThreadPoolExecutor(8) as p: list(p.map(g,urls.items()))
P=os.path.join(D,'kombinacje.json');stare={(k['nazwa'],k['ile'],*k['runy']):k.get('zak') for k in json.load(open(P,encoding='utf8'))} if os.path.exists(P) else {}
o=[]
for b in re.split(r'<div class="flex-grow-1 ms-2">',t)[1:]:
    r=[x.lower() for x in re.findall(r'<a href="([A-Za-z_]+)_Rune"><img',b)]
    if not r: continue
    q=re.split(r'<a href="[A-Za-z_]+_Rune"><img',b)[0]
    h=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]+>',' ',q))).strip()
    m=re.match(r'(.*?)(?: x(\d+))?\s*(?:Lv(\d+)(?:-(\d+)|\+)?)?\s*([\d.,]+)?\s*(?:Act.*)?$',h);u=re.search(r'Economy_(\w+)',q)
    o.append(dict(nazwa=m[1].strip(),ile=int(m[2] or 1),od=int(m[3] or 1),do=int(m[4] or 100),runy=r,zapas=[float((m[5] or '0').replace(',','')),u[1] if u else '']))
for k in o:   # dokladne poziomy obszaru sa z rankedboost.com, poe2db podaje tylko jeden przedzial
    if k['nazwa']=='Greater Exalted Orb (Level 20)': k['nazwa']='Greater Exalted Orb'
    z=stare.get((k['nazwa'],k['ile'],*k['runy']))
    if z: k['zak']=z
json.dump(o,open(os.path.join(D,'kombinacje.json'),'w',encoding='utf8'),ensure_ascii=False)
print(len(o),'kombinacji',len(urls),'run',sorted(urls))
