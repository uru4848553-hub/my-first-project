import sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONT="/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"
W,H=1080,1920
YEL=(255,214,0); ORG=(255,140,30); WHI=(255,255,255); RED=(220,30,40)
T={
1:dict(l=[("AIで稼げる講座",WHI,120),("相談",WHI,170),("3倍",YEL,330)],badge="国民生活センター調べ",inline=[1,2]),
2:dict(l=[("ChatGPT",WHI,150),("払う人は",WHI,130),("たった5%",YEL,230)],badge="利用者9億人のうち"),
3:dict(l=[("副業の月収",WHI,150),("4割が",WHI,140),("5万円未満",YEL,210)],badge="労働政策研究・研修機構"),
4:dict(l=[("AIを使った人",WHI,140),("日本 58.8%",WHI,170),("中国 93.6%",YEL,170)],badge="総務省 情報通信白書"),
5:dict(l=[("AIで仕事が",WHI,140),("49%消える",YEL,220),("は誤解？",WHI,170)],badge="2015年の試算"),
6:dict(l=[("AIで大成功",WHI,150),("日本 9%",WHI,190),("米国 38%",YEL,190)],badge="PwC 2026年調査"),
7:dict(l=[("副業20万円以下",WHI,130),("申告不要は",WHI,150),("半分まちがい",YEL,200)],badge="住民税は別"),
}
def bold_text(d,xy,s,ft,fill,anchor="mm",outline=16):
    d.text(xy,s,font=ft,fill=(0,0,0),anchor=anchor,stroke_width=outline,stroke_fill=(0,0,0))
    d.text(xy,s,font=ft,fill=fill,anchor=anchor,stroke_width=3,stroke_fill=fill)
def fit(d,s,sz,maxw=1000):
    while True:
        ft=ImageFont.truetype(FONT,sz)
        if d.textlength(s,font=ft)+40<=maxw or sz<40: return ft
        sz-=6
def make(n,src,out):
    im=Image.open(src).convert("RGB").resize((W,H),Image.LANCZOS).convert("RGBA")
    # 上部を暗くして文字を読みやすく
    g=Image.new("L",(1,H))
    for y in range(H): g.putpixel((0,y),int(200*max(0,1-y/1000)))
    shade=Image.new("RGBA",(W,H),(5,12,30,255)); shade.putalpha(g.resize((W,H)))
    im.alpha_composite(shade)
    d=ImageDraw.Draw(im)
    spec=T[n]; y=110
    # バッジ
    bft=ImageFont.truetype(FONT,56); bw=d.textlength(spec["badge"],font=bft)+60
    d.rounded_rectangle([540-bw/2,y-46,540+bw/2,y+46],radius=40,fill=RED)
    d.text((540,y),spec["badge"],font=bft,fill=WHI,anchor="mm",stroke_width=1,stroke_fill=WHI)
    y+=70
    if spec.get("inline"):  # 2行目と3行目を横に並べる
        s,c,sz=spec["l"][0]; ft=fit(d,s,sz); y+=ft.size*0.6; bold_text(d,(540,y),s,ft,c); y+=ft.size*0.6
        (s1,c1,z1),(s2,c2,z2)=spec["l"][1],spec["l"][2]
        f1=ImageFont.truetype(FONT,z1); f2=ImageFont.truetype(FONT,z2)
        w1=d.textlength(s1,font=f1); w2=d.textlength(s2,font=f2); x=540-(w1+w2+20)/2
        yb=y+f2.size*0.85
        bold_text(d,(x,yb),s1,f1,c1,anchor="ls"); bold_text(d,(x+w1+20,yb),s2,f2,c2,anchor="ls")
    else:
        for s,c,sz in spec["l"]:
            ft=fit(d,s,sz); y+=ft.size*0.58; bold_text(d,(540,y),s,ft,c); y+=ft.size*0.62
    im.convert("RGB").save(out,quality=95)
if __name__=="__main__":
    for a in sys.argv[1:]:
        n=int(a); make(n,f"g{n}.img",f"final{n}.png"); print(n)
