# labels the placeholders on two pictures of the finished video
import json,subprocess,os;from PIL import Image,ImageDraw,ImageFont
ff=os.environ.get('FFMPEG','ffmpeg');L=json.load(open('../Work/labels.json'));F=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
T={'octopus':'1  Octopus / squid','seahorse':'2  Seahorse','crab':'3  Crab'};W,H=720,1280;S=Image.new('RGB',(W*2+20,H+150),(16,20,32));d=ImageDraw.Draw(S)
d.text((24,18),'PLACEHOLDERS: replace with real, rigged 3D models',font=F(44),fill=(255,214,70));d.text((24,80),'Every blue shape here is a stand-in. Keep place, size and timing. Details: Furina Ultimate v05 for vfx.md',font=F(25),fill='white')
for i,f in enumerate((40,63)):
 p=f'../Work/mark{f}.png';subprocess.run([ff,'-loglevel','error','-y','-i','../Furina Ultimate v05.mp4','-vf',f'select=eq(n\\,{f})','-frames:v','1',p],check=True)
 im=Image.open(p).convert('RGB').resize((W,H));e=ImageDraw.Draw(im);fish=0
 for n,k,x,y in L[str(f)]:
  X,Y=x*W,y*H
  if k=='fish' and .78<x<.95 and .55<y<.68 and not fish:fish=1;t='4  Fish (18)'
  elif k in T:t=T[k]
  else:continue
  r=46 if k=='fish' else 95;e.ellipse((X-r,Y-r,X+r,Y+r),outline=(255,214,70),width=5)
  b=e.textbbox((0,0),t,font=F(28));w=b[2]+20;tx=min(max(6,X-w/2),W-w-6);ty=Y-r-48 if Y-r-48>6 else Y+r+8;e.rectangle((tx,ty,tx+w,ty+42),fill=(255,214,70));e.text((tx+10,ty+5),t,font=F(28),fill=(16,20,32))
 S.paste(im,(i*(W+20),150))
S.save('../Placeholders to replace.jpg',quality=90)
