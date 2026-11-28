import sys, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H=1080,1350
def make(title, body, mark, out):
    random.seed(1)
    img=Image.new("RGB",(W,H),(236,224,208))
    noise=Image.effect_noise((W,H),18).convert("L").filter(ImageFilter.GaussianBlur(1))
    img=Image.blend(img,Image.merge("RGB",[noise.point(lambda v:v*0.0+236+(v-128)*0.15)]*3).convert("RGB"),0.35)
    img=Image.blend(Image.new("RGB",(W,H),(236,224,208)),img,0.6)
    d=ImageDraw.Draw(img)
    S="/usr/share/fonts/truetype/liberation/LiberationSerif-"
    ft=ImageFont.truetype(S+"Bold.ttf",118); fb=ImageFont.truetype(S+"Regular.ttf",66); fm=ImageFont.truetype(S+"Italic.ttf",36)
    lines=body.split("\n"); lh=84
    total=130+40+lh*len(lines); y=(H-total)//2-20
    d.text((W/2,y),title,font=ft,fill=(20,18,16),anchor="mt"); y+=170
    for l in lines:
        d.text((W/2,y),l,font=fb,fill=(25,22,20),anchor="mt"); y+=lh
    d.text((W-50,H-60),mark,font=fm,fill=(70,62,55),anchor="rs")
    img.save(out,quality=95)
make("Feliz Sábado.","Que hoy no te falte\nuna sonrisa, un buen café\ny gente que te quiera bien.\nDisfruta el día,\nte lo has ganado.","Osielrpowerclips","osiel_sabado.jpg")
make("Feliz Sábado.","Que hoy no te falte\nuna sonrisa, un buen café\ny gente que te quiera bien.\nDisfruta el día,\nte lo has ganado.","Josbel Reacciona","josbel_sabado.jpg")
