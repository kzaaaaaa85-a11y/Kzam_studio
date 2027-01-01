"""Draws Arabic captions as a transparent overlay sequence, one PNG per video frame."""
from PIL import Image, ImageDraw, ImageFont
import os,math
def F(s,w): f=ImageFont.truetype('../fonts/Cairo.ttf',s); f.set_variation_by_axes([w,0]); return f
HOOK=60  # frames of the opening shot; main-shot frames below count from its first frame
S=[(20,64,'١','نطحن البسكوت'),(86,146,'٢','الجبنة الكريمي'),(170,214,'٣','على الفرن'),(238,280,'٤','صوص الفراولة'),(302,334,'٥','كريمة وفراولة'),(356,384,'٦','أول قطعة')]
G,C,K=(166,18,54),(255,245,230),(255,200,110)
def pill(num,txt):
    f=F(92,800); n=F(72,900); w=int(f.getlength(txt,direction='rtl')); W,H=w+250,170
    im=Image.new('RGBA',(W+40,H+60)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,24,20+W,24+H),85,fill=(0,0,0,50)); d.rounded_rectangle((20,14,20+W,14+H),85,fill=G)
    cx=20+W-85; cy=14+85; d.ellipse((cx-62,cy-62,cx+62,cy+62),fill=K); d.text((cx,cy-4),num,font=n,fill=G,anchor='mm'); d.text((cx-88,cy-6),txt,font=f,fill=C,anchor='rm',direction='rtl'); return im
def end():
    im=Image.new('RGBA',(1080,420)); d=ImageDraw.Draw(im)
    d.text((540,120),'طبقة طبقة',font=F(130,900),fill=G,anchor='mm',direction='rtl',stroke_width=10,stroke_fill=C)
    d.text((540,290),'لحد آخر لقمة',font=F(130,900),fill=G,anchor='mm',direction='rtl',stroke_width=10,stroke_fill=C); return im
def big(txt,fill,edge,size):
    f=F(size,900); w=int(f.getlength(txt,direction='rtl')); im=Image.new('RGBA',(w+80,int(size*1.7))); ImageDraw.Draw(im).text((im.width/2,im.height/2-size*.08),txt,font=f,fill=fill,anchor='mm',direction='rtl',stroke_width=14,stroke_fill=edge); return im
def sub(txt):
    f=F(64,800); w=int(f.getlength(txt,direction='rtl')); im=Image.new('RGBA',(w+90,120)); d=ImageDraw.Draw(im); d.rounded_rectangle((0,0,w+89,119),60,fill=C); d.text((im.width/2,54),txt,font=f,fill=(94,42,16),anchor='mm',direction='rtl'); return im
def sign():
    lg=Image.open('../motion-reel/logo.png').convert('RGBA'); lg=lg.resize((640,int(640*lg.height/lg.width)),Image.LANCZOS)
    im=Image.new('RGBA',(860,440)); d=ImageDraw.Draw(im); d.rounded_rectangle((20,30,840,420),70,fill=(0,0,0,50)); d.rounded_rectangle((20,18,840,408),70,fill=G)
    im.alpha_composite(lg,(430-320,213-lg.height//2)); return im
os.makedirs('ov',exist_ok=True); P=[(a,b,pill(n,t)) for a,b,n,t in S]; E=end(); Z=sign()
DK,GOLD,BL=(70,16,34),(200,20,52),(13,84,165)
H=[(-59,-37,big('التشيز كيك',DK,C,120),165,0),(-59,-37,big('مش أمريكاني!',GOLD,C,138),325,0),(-36,13,big('ده أصله',DK,C,110),165,0),(-35,13,big('من اليونان!',BL,C,160),305,1),(100,146,sub('وصفته مكتوبة من 1800 سنة'),400,0)]
ease=lambda u:1+2.2*(u-1)**3+1.2*(u-1)**2
for f in range(1-HOOK,481):
    fr=Image.new('RGBA',(1080,1920))
    for a,b,im in P+[(402,436,E),(438,999,Z)]:
        if a<=f<=b:
            i=min(1,(f-a+1)/9); o=min(1,(b-f+1)/6); s=.6+.4*ease(i); al=min(1,i*2)*o
            q=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); q.putalpha(q.getchannel('A').point(lambda v:int(v*al)))
            fr.alpha_composite(q,((1080-q.width)//2,int((330 if im in (E,Z) else 250)-q.height/2-30*(1-o))+(60 if im in (E,Z) else 0)))
    for a,b,im,y,slam in H:
        if a<=f<=b:
            i=min(1,(f-a+1)/(5 if a<20 else 8)); o=min(1,(b-f+1)/4); s=(1.9-.9*(1-(1-i)**3)) if slam else .75+.25*ease(i)
            if a==-59: i=s=1                                   # readable from the very first frame
            q=im.resize((int(im.width*s),int(im.height*s)),Image.LANCZOS); q.putalpha(q.getchannel('A').point(lambda v:int(v*min(1,i*2)*o)))
            x=(1080-q.width)//2; fr.alpha_composite(q,(max(0,x),max(0,int(y-q.height/2))),(max(0,-x),0))
    fr.save(f'ov/{f-1+HOOK:05d}.png',compress_level=1)
