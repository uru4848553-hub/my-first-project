import sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import render as R
from spec import SPEC
from PIL import Image
SP=R.SP
hiro=Image.open(f"{SP}/build/hiro2b_fr/f060.png").convert("RGBA")
hiro=hiro.resize((int(hiro.width*780/hiro.height),780))
for v in SPEC:
    a=SPEC[v]["scenes"][0][2]
    im,d=R.base()
    ex=R.hook(d,a)
    if ex:
        st,(x,y)=ex; im.paste(st,(x,y),st)
    d.rounded_rectangle([50,1300,560,1640],radius=40,fill=R.OR)
    R.text(d,(305,1470),"なぜ？",R.f(135),R.WHITE,stroke=10)
    im=im.convert("RGBA"); im.alpha_composite(hiro,(1080-hiro.width-10,1920-hiro.height))
    im.convert("RGB").save(f"{v}/thumb.png")
    print(v)
