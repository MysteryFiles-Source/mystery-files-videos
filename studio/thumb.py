"""Shorts thumbnail maker: 2160x3840 JPG under 2 MB.
make(picture, words, bubble, out, box=None, accent=...) : picture = PIL image of the episode's strongest drawn shot,
words = 1 to 4 huge words split with |, bubble = one short text from the episode. Key content stays in the middle 4:5 area.
Change layout, crop and accent color between episodes so the channel page does not look copy-pasted."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
W,H=2160,3840
F=lambda w,s: ImageFont.truetype(f'/usr/share/fonts/opentype/inter/Inter-{w}.otf',int(s))
def make(pic,words,bubble,out,box=None,accent=(255,160,92),word_y=2560,bub_y=760):
    im=pic.convert('RGB').resize((W,H),Image.LANCZOS,box=box); im=ImageEnhance.Contrast(ImageEnhance.Brightness(im).enhance(1.35)).enhance(1.12)
    sh=Image.new('L',(W,H),0); d=ImageDraw.Draw(sh); d.rectangle([0,word_y-150,W,H],fill=215); im.paste((9,7,18),(0,0),sh.filter(ImageFilter.GaussianBlur(190))); d=ImageDraw.Draw(im)
    rows=words.split('|'); size=min(560,*[int(1880/F('Black',100).getlength(r)*100) for r in rows]); y=word_y
    for i,r in enumerate(rows):
        d.text((W/2,y+size*.5),r,font=F('Black',size),fill=accent if i==len(rows)-1 else (250,248,255),anchor='mm',stroke_width=22,stroke_fill=(9,7,18)); y+=size*.98
    if bubble:
        f=F('SemiBold',118); rows=bubble.split('|'); w=max(f.getlength(r) for r in rows)+150; h=len(rows)*150+110; x=150
        s=Image.new('L',(W,H),0); ImageDraw.Draw(s).rounded_rectangle([x,bub_y+24,x+w,bub_y+h+24],96,fill=170); im.paste((0,0,0),(0,0),s.filter(ImageFilter.GaussianBlur(40))); d=ImageDraw.Draw(im)
        d.rounded_rectangle([x,bub_y,x+w,bub_y+h],96,fill=(122,84,248)); d.rounded_rectangle([x,bub_y+h-110,x+110,bub_y+h],28,fill=(122,84,248))
        for i,r in enumerate(rows): d.text((x+75,bub_y+55+75+i*150),r,font=f,fill=(255,255,255),anchor='lm')
    q=90
    while True:
        im.save(out,quality=q,optimize=True)
        import os
        if os.path.getsize(out)<1_900_000 or q<50: return q
        q-=6
