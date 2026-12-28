"""Udaje inny ekran: srodek gry zostaje, a minimapa i paski przesuwaja sie do krawedzi."""
from PIL import Image
def ekran(im,h=1080,prop=16/9):
    im=im.convert('RGB');s=im.height/656;W=round(im.height*prop);o=im.crop(((im.width-W)//2,0,(im.width-W)//2+W,im.height));r=lambda *b:tuple(round(v*s) for v in b)
    for x0,y0,x1,y1 in((1385,0,1568,190),(1160,500,1568,656)): c=im.crop((im.width-round((1568-x0)*s),round(y0*s),im.width-round((1568-x1)*s),round(y1*s)));o.paste(c,(W-c.width-round((1568-x1)*s),round(y0*s)))
    for b in((0,500,310,656),(0,0,110,56),(0,0,48,105)): o.paste(im.crop(r(*b)),r(*b)[:2])
    return o.resize((round(h*prop),h),Image.LANCZOS)
