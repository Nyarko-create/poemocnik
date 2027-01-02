"""Wycina wzory okna War Spoils ze zrzutow 3440x1440 (testy/spoils) do dane/spoils.npz. Nowa cyfra: dopisz zrzut do CYFRY i numer w spoils.ile_wziac."""
import numpy as np
from PIL import Image
from scipy.ndimage import binary_dilation
CYFRY={1:('gra2',1205),2:('gra',1197)}   # zrzut i lewa krawedz slowa "Take"; napis jest wysrodkowany, wiec sie przesuwa
def napis(f,x0,y0,x1,y1):
    """litery z ciemna obwodka; to, co za nimi, nie liczy sie, bo tlo jest przezroczyste"""
    a=np.asarray(Image.open(f'testy/spoils/{f}.png').convert('RGB'),np.float32)[y0:y1,x0:x1];m=binary_dilation((a[...,0]>150)&(a[...,0]-a[...,2]>30),np.ones((3,3)));return a.mean(2).astype(np.uint8),m
p=np.asarray(Image.open('testy/spoils/gra.png').convert('RGB').resize((1720,720),Image.LANCZOS),np.float32).mean(2);o=dict(tytul=p[199:212,603:674].astype(np.uint8),odstep=[66+8-31,838+14-855])
o['take'],o['take_m']=napis('gra',1197,836,1259,874)
for k,(f,x) in CYFRY.items(): o[f'c{k}'],o[f'c{k}_m']=napis(f,x+66,838,x+83,866)
np.savez_compressed('dane/spoils.npz',**o)
