"""Kamien z 3 kolkami na poziomie 75+ ma pokazac wybor"""
import sys,json;sys.path[:0]=['.'];from nagrody import nagrody
c=json.load(open('dane/ceny.json',encoding='utf8'))
for r,k in ((['momentum',None,None],0),([None,'sky',None],2)):
    for lv in (75,80,90): assert nagrody(r,k,lv,c) and nagrody(r,k,lv,c)==nagrody(r,k,74,c),(r,lv)
assert nagrody([None]*4,0,60,c);print('poziom OK')
