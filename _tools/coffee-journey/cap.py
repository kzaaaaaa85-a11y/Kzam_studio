"""Draws Arabic captions as a transparent overlay sequence, one PNG per video frame."""
from PIL import Image, ImageDraw, ImageFont
import os,math
def F(s,w): f=ImageFont.truetype('../fonts/Cairo.ttf',s); f.set_variation_by_axes([w,0]); return f
S=[(4,72,'١','الحبوب الخضرا'),(88,148,'٢','التحميص'),(160,206,'٣','التبريد'),(218,266,'٤','الطحن'),(284,334,'٥','التعبئة'),(346,382,'٦','القفل')]
G,C,K=(22,70,60),(250,238,214),(217,132,82)
def pill(num,txt):
    f=F(92,800); n=F(72,900); w=int(f.getlength(txt,direction='rtl')); W,H=w+250,170
    im=Image.new('RGBA',(W+40,H+60)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,24,20+W,24+H),85,fill=(0,0,0,50)); d.rounded_rectangle((20,14,20+W,14+H),85,fill=G)
    cx=20+W-85; cy=14+85; d.ellipse((cx-62,cy-62,cx+62,cy+62),fill=K); d.text((cx,cy-4),num,font=n,fill=G,anchor='mm'); d.text((cx-88,cy-6),txt,font=f,fill=C,anchor='rm',direction='rtl'); return im
def end():
    im=Image.new('RGBA',(1080,420)); d=ImageDraw.Draw(im)
    d.text((540,120),'من الحبّة',font=F(130,900),fill=G,anchor='mm',direction='rtl',stroke_width=10,stroke_fill=C)
    d.text((540,290),'لحد الكيس',font=F(130,900),fill=G,anchor='mm',direction='rtl',stroke_width=10,stroke_fill=C); return im
os.makedirs('ov',exist_ok=True); P=[(a,b,pill(n,t)) for a,b,n,t in S]; E=end()
ease=lambda u:1+2.2*(u-1)**3+1.2*(u-1)**2
for f in range(1,481):
    fr=Image.new('RGBA',(1080,1920))
    for a,b,im in P+[(410,999,E)]:
        if a<=f<=b:
            i=min(1,(f-a+1)/9); o=min(1,(b-f+1)/6); s=.6+.4*ease(i); al=min(1,i*2)*o
            q=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); q.putalpha(q.getchannel('A').point(lambda v:int(v*al)))
            fr.alpha_composite(q,((1080-q.width)//2,int((250 if im is not E else 330)-q.height/2-30*(1-o))+(60 if im is E else 0)))
    fr.save(f'ov/{f-1:05d}.png',compress_level=1)
