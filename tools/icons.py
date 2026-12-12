"""アプリのアイコン（ドット絵の剣）を作り直す。使い方: python3 tools/icons.py"""
import os
from PIL import Image,ImageDraw
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
N=32
def icon(pad):
    im=Image.new('RGBA',(N,N),(19,17,46,255));d=ImageDraw.Draw(im);o=pad
    d.rectangle((o,o,N-1-o,N-1-o),outline=(120,110,255,255));d.rectangle((o+1,o+1,N-2-o,N-2-o),outline=(230,230,255,255))
    for i in range(12):
        d.point((22-i,8+i),fill=(235,240,255,255));d.point((23-i,8+i),fill=(170,180,220,255));d.point((22-i,7+i),fill=(255,255,255,255))
    for i in range(-3,4):
        d.point((11+i,19+i),fill=(250,200,60,255));d.point((12+i,19+i),fill=(200,140,30,255))
    for i in range(3):
        d.point((9-i,22+i),fill=(140,80,40,255));d.point((10-i,22+i),fill=(110,60,30,255))
    for p in ((6,25),(7,25),(6,26)):d.point(p,fill=(250,200,60,255))
    return im
for size,pad,name in ((192,2,'icon-192.png'),(512,2,'icon-512.png'),(512,4,'icon-maskable-512.png'),(180,2,'apple-touch-icon.png')):
    im=icon(pad)
    if 'maskable' in name:
        big=Image.new('RGBA',(40,40),(19,17,46,255));big.paste(im,(4,4));im=big
    im.resize((size,size),Image.NEAREST).save(os.path.join(ROOT,name))
