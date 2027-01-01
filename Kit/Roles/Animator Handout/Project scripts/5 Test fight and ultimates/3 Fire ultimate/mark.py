# labels the placeholders on four pictures of the finished video
import json,subprocess,os;from PIL import Image,ImageDraw,ImageFont
ff=os.environ.get('FFMPEG','ffmpeg');L=json.load(open('../Work/labels.json'));F=lambda s:ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf',s)
PICK={38:[('Realm | meteorite','1  Meteorites (16)',0),('Realm | throne','2  Throne',0),('BIG METEORITE','3  BIG METEORITE, waiting',0),('Flame in her hand','4  Flame',60)],50:[('BIG METEORITE','3  BIG METEORITE',0),('Floating stone','5  Floating stones (3)',60),('Fire on the staff','6  Fire on the staff',45)],64:[('Thrown meteorite','7  Thrown meteorites (3)',90)],113:[('Arena | pillar of fire','8  Pillar of fire',0),('Arena | broken piece','9  Broken pieces (14)',0),('Arena | crater','10  Crater',0),('Arena | shock ring','11  Shock ring',0)]}
FIX={'1  Meteorites (16)':(.3,.235),'9  Broken pieces (14)':(.74,.62),'2  Throne':(.5,.27),'3  BIG METEORITE, waiting':(.5,.05),'8  Pillar of fire':(.72,.25),'10  Crater':(.5,.83),'11  Shock ring':(.2,.68)}
W,H=540,960;S=Image.new('RGB',(W*4+60,H+150),(28,16,16));d=ImageDraw.Draw(S)
d.text((24,18),'PLACEHOLDERS: replace with real 3D models and effects',font=F(44),fill=(255,214,70));d.text((24,80),'Every simple shape here is a stand-in. Keep place, size and timing. Details: Femme Ultimate v03 for vfx.md',font=F(27),fill='white')
for i,f in enumerate(PICK):
 p=f'../Work/mark{f}.png';subprocess.run([ff,'-loglevel','error','-y','-i','../Femme Ultimate v03.mp4','-vf',f'select=eq(n\\,{f})','-frames:v','1',p],check=True)
 im=Image.open(p).convert('RGB').resize((W,H));e=ImageDraw.Draw(im)
 for pre,t,r in PICK[f]:
  c=sorted([(x,y) for n,k,x,y in L[str(f)] if n.startswith(pre) and .1<x<.9 and .04<y<.95],key=lambda c:abs(c[0]-.5)+abs(c[1]-.3))
  if t in FIX:X,Y=FIX[t][0]*W,FIX[t][1]*H
  elif c:X,Y=c[0][0]*W,c[0][1]*H
  else:print('no label for',t);continue
  if r:e.ellipse((X-r,Y-r,X+r,Y+r),outline=(255,214,70),width=4)
  b=e.textbbox((0,0),t,font=F(24));w=b[2]+16;tx=min(max(6,X-w/2),W-w-6);ty=(Y-r-40 if Y-r-40>6 else Y+r+6);e.rectangle((tx,ty,tx+w,ty+34),fill=(255,214,70));e.text((tx+8,ty+3),t,font=F(24),fill=(28,16,16))
 S.paste(im,(i*(W+20),150))
S.save('../Placeholders to replace.jpg',quality=90)
