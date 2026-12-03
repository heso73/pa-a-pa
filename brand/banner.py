import random, math
from PIL import Image, ImageDraw, ImageFont
W,H=2048,1152
img=Image.new('RGB',(W,H),(6,17,58)); d=ImageDraw.Draw(img,'RGBA')
random.seed(7)
P=[(random.randint(0,W),random.randint(0,H)) for _ in range(230)]
for i,a in enumerate(P):
    for b in P[i+1:]:
        r=math.dist(a,b)
        if r<190: d.line([a,b],fill=(70,150,230,int(90*(1-r/190))+10),width=2)
for x,y in P: d.ellipse([x-3,y-3,x+3,y+3],fill=(110,190,245,150))
def text(t,size,y,color,bold=True):
    f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if bold else ''),size)
    w=d.textlength(t,font=f); assert w<1200,(t,w)   # zone visible sur tous les écrans : 1235x338
    d.text(((W-w)/2,y),t,font=f,fill=color,anchor='lm')
text('Pa a Pa',130,490,(255,255,255))
text('Free tax and business guides',60,602,(80,200,235))
text('Caribbean  ·  France & Outre-mer  ·  World',46,690,(255,255,255))
img.save('brand/youtube-banner.png',optimize=True)
