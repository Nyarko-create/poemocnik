"""Kamien przyjmuje tez krotsze przepisy. Wzor: tabela "What the lit rune can lead to" z raidrelay.com i "Which Remnant" z rankedboost.com (29.12.2026)"""
import sys,json;sys.path[:0]=['.'];sys.stdout.reconfigure(encoding='utf8')
from nagrody import nagrody;import duza as D
c=json.load(open('dane/ceny.json',encoding='utf8'));c['gielda'].setdefault('Divine Orb',[368,1e6]);J=lambda r,i,n:[r if k==i-1 else None for k in range(n)]
T=[('power',3,4,'Divine Orb'),('power',3,5,'Divine Orb x2'),('power',3,6,'Divine Orb x3'),('power',3,9,'Divine Orb x10'),('power',3,10,"Aldur's Legacy"),('power',1,9,'Mirror of Kalandra'),('power',2,9,"Hinekora's Lock"),('power',4,6,'Perfect Chaos Orb'),('power',4,9,'Perfect Chaos Orb'),('power',6,9,'Perfect Chaos Orb x3'),('power',7,9,'Perfect Exalted Orb x3'),('power',9,9,'Orb of Annulment x3'),('lightning',8,8,'Perfect Flux'),
 ('adaptive',1,4,'Chaos Orb x2'),('adaptive',1,5,'Chaos Orb x3'),('adaptive',1,6,'Perfect Chaos Orb'),('adaptive',1,8,'Perfect Chaos Orb'),('adaptive',1,9,'Perfect Chaos Orb x3'),('adaptive',4,7,"Astrid's Creativity"),('momentum',1,6,'Uncut Skill Gem (Level 20)'),('fire',2,7,'Uncut Skill Gem (Level 20)'),('soul',6,7,'Uncut Skill Gem (Level 20)'),('wisdom',1,7,"Astrid's Creativity"),('cyclonic',1,6,'Orb of Annulment'),('cyclonic',1,7,'Orb of Annulment x2'),('cyclonic',1,9,'Orb of Annulment x3'),('vision',6,8,'Orb of Annulment'),('vision',2,7,'Chaos Orb x10'),
 ('prismatic',1,5,"Perfect Jeweller's Orb"),('death',3,5,"Perfect Jeweller's Orb"),('oath',1,4,'Greater Chaos Orb'),('oath',1,6,'Greater Chaos Orb x3'),('oath',2,4,'Chaos Orb x2'),('time',6,6,'Greater Chaos Orb x3'),('bond',3,6,'Greater Exalted Orb x3'),('oath',1,10,"Olroth's Boon"),('death',1,10,"Vorana's Boon"),('ward',1,10,"Uhtred's Boon"),('rage',1,10,"Medved's Boon")]
zle=0
for r,i,n,o in T:
    q=nagrody(J(r,i,n),i-1,79,c,True);w=q[D.wybor(q,i-1,dalej=False)]
    assert any(a['nazwa']==o for a in q),(r,i,n,o,[a['nazwa'] for a in q])
    if w['nazwa']!=o: a=next(a for a in q if a['nazwa']==o);print('inny wybor',r,i,n,o,round(a['cena'] or 0),'->',w['nazwa'],round(w['cena'] or 0));assert (w['cena'] or D.BOON)-D.TRUD*w['fale']>=(a['cena'] or 0)-D.TRUD*a['fale'];zle+=1
print(len(T),'kamieni z poradnika, taka sama nagroda w',len(T)-zle)
# wpisana runa poza krotszym przepisem go wyklucza, a poziom obszaru liczy sie dokladnie
assert all(len(a['runy'])>=8 for a in nagrody(J('lightning',8,8),7,79,c,True));z=lambda lv:{a['nazwa'] for a in nagrody(J('vision',2,7),1,lv,c,True)};assert 'Chaos Orb x10' in z(78) and 'Chaos Orb x10' not in z(77)
assert not any(a['nazwa'].startswith('Perfect Chaos') for a in nagrody([None]*6,None,69,c,True))
# walczyc czy pominac: progi z tej samej tabeli
for cena,fale,tak in((357,3,1),(262,6,1),(161,4,1),(153,6,1),(134,5,1),(131,5,1),(46,4,1),(45,3,1),(31,3,0),(19,5,0),(3,3,0)): assert (cena>=D.prog_kamienia(fale))==bool(tak),(cena,fale)
print('krotsze OK')
